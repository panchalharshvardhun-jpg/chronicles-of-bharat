"""Chronicles of Bharat reel renderer: illustrated-atlas style, Fenrir voice, word-timed captions."""
import sys, os, re, math, json, pickle, hashlib, subprocess
import numpy as np, cairo, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.signal import resample_poly
from scipy.ndimage import zoom as ndzoom, gaussian_filter

W, H, FPS = 1080, 1920, 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out"); CACHE = os.path.join(ROOT, "cache")
os.makedirs(OUT, exist_ok=True); os.makedirs(CACHE, exist_ok=True)

# palette
def hx(h, a=1.0):
    h = h.lstrip('#'); return (int(h[0:2],16)/255, int(h[2:4],16)/255, int(h[4:6],16)/255, a)
INK = hx('2b1d14'); SAF = hx('e07b1a'); SAF_D = hx('b35a0c'); IND_ = hx('22306b'); TEAL = hx('0f6b6b')
PAPER = hx('f1e4c6'); PAPER_L = hx('f7eed9'); SEA = hx('d6c7a1'); LAND = hx('efe1bf'); RIVER = hx('6f8fa8')
PANEL = (40, 420, 1000, 940)          # x, y, w, h
CAP_Y = 1470
# accent theme per reel (layout stays parchment/ink; accents change per topic)
THEMES = {
  'saffron': ('e07b1a', 'b35a0c'),   # ancient science
  'crimson': ('c0392b', '8e1b1b'),   # empires & wars
  'indigo':  ('4a56c8', '26308a'),   # freedom struggle & politics
  'emerald': ('16a37f', '0b6b54'),   # economy & tech
  'cosmic':  ('7b5be0', '4a2fa6'),   # space & science
  'peacock': ('0e94a8', '0a5f6e'),   # culture
  'lotus':   ('d1497f', '962457'),   # culture alt
}
PILLAR_THEME = {'Ancient science':'saffron','Empires':'crimson','Wars':'crimson','History':'crimson','Freedom struggle':'indigo',
  'Politics':'indigo','Independence':'indigo','Economy':'emerald','Tech':'emerald','Modern':'cosmic','Space':'cosmic','Culture':'peacock'}
ACC = hx('e07b1a'); ACC_D = hx('b35a0c')
def set_theme(reel):
    global ACC, ACC_D
    name = reel.get('theme') or PILLAR_THEME.get(reel.get('pillar',''), None)
    if name is None:
        pl = reel.get('pillar','').lower()
        name = next((v for k, v in PILLAR_THEME.items() if k.lower() in pl), 'saffron')
    a, d = THEMES[name]; ACC = hx(a); ACC_D = hx(d); return name

# ---------- helpers ----------
def ease(x): x = min(max(x,0),1); return 1-(1-x)**3
def ease_io(x): x = min(max(x,0),1); return x*x*(3-2*x)
def back(x):
    x = min(max(x,0),1); c1=1.70158; c3=c1+1; return 1+c3*(x-1)**3+c1*(x-1)**2
def setc(cr, c, a=None): cr.set_source_rgba(c[0],c[1],c[2], c[3] if a is None else a)

def font(cr, fam, size, bold=False):
    cr.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)

def text_c(cr, s, x, y, fam, size, col, bold=False, stroke=None, sw=0, maxw=None, alpha=1.0):
    font(cr, fam, size, bold)
    e = cr.text_extents(s)
    if maxw and e.x_advance > maxw:
        size = size*maxw/e.x_advance; font(cr, fam, size, bold); e = cr.text_extents(s)
    x0 = x - e.x_advance/2; y0 = y - (e.y_bearing + e.height/2)
    cr.move_to(x0, y0); cr.text_path(s)
    if stroke:
        setc(cr, stroke, stroke[3]*alpha); cr.set_line_width(sw); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
    setc(cr, col, col[3]*alpha); cr.fill()
    return e

def rrect(cr, x, y, w, h, r):
    cr.new_sub_path(); cr.arc(x+w-r, y+r, r, -math.pi/2, 0); cr.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    cr.arc(x+r, y+h-r, r, math.pi/2, math.pi); cr.arc(x+r, y+r, r, math.pi, 1.5*math.pi); cr.close_path()

def wrap(cr, s, fam, size, bold, maxw):
    font(cr, fam, size, bold); words = s.split(); lines = []; cur = ''
    for w_ in words:
        t = (cur+' '+w_).strip()
        if cr.text_extents(t).x_advance > maxw and cur: lines.append(cur); cur = w_
        else: cur = t
    if cur: lines.append(cur)
    return lines

# ---------- parchment ----------
def parchment():
    rng = np.random.default_rng(7)
    def noise(sc): return ndzoom(rng.random((H//sc+2, W//sc+2)), sc, order=3)[:H,:W]
    n = 0.55*noise(160) + 0.3*noise(40) + 0.15*noise(8)
    n = (n - n.mean())/n.std()
    yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx-W/2)/(W*0.62))**2 + ((yy-H/2)/(H*0.62))**2)
    vig = np.clip(r-0.55, 0, None)**1.6
    base = np.array([241,228,198], float)
    img = base[None,None,:] + n[...,None]*np.array([6,6,5]) - vig[...,None]*np.array([70,80,90])
    fib = gaussian_filter(rng.random((H,W)), 0.6); img -= (fib>0.62)[...,None]*4
    img = np.clip(img,0,255).astype(np.uint8)
    buf = np.zeros((H,W,4), np.uint8); buf[...,0]=img[...,2]; buf[...,1]=img[...,1]; buf[...,2]=img[...,0]; buf[...,3]=255
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); arr = np.ndarray((H, s.get_stride()//4, 4), np.uint8, s.get_data())
    arr[:, :W] = buf; s.mark_dirty(); return s

# ---------- map ----------
WORLD = pickle.load(open(os.path.join(ROOT,'assets','world.pkl'),'rb'))
# Historical map eras (Harsh's decision, 3 Dec 2026): the map shows India as it was at the time of the event.
# Reel key "era" (or per-scene "era") applies to every map scene that highlights IND. No era = today's borders.
ERAS = {
  'akhand':    (('IND', 'PAK', 'BGD', 'AFG'), 'Akhand Bharat',   [58, 99, 5, 39]),   # before 1739 (Mughals lose Kabul)
  'undivided': (('IND', 'PAK', 'BGD'),        'Undivided India', [62, 98, 4, 37]),   # 1739-1886 and 1937-1947
  'british':   (('IND', 'PAK', 'BGD', 'MMR'), 'British India',   [62, 102, 4, 37]),  # 1886-1937 (Burma part of British India)
}
INDIA_BOX = [67, 98, 6, 37]
def apply_era(reel):
    for _, sc in reel['scenes']:
        if sc.get('t') != 'map' or 'IND' not in sc.get('hl', []): continue
        era = sc.get('era', reel.get('era'))
        if era not in ERAS: continue
        sc['era'] = era
        if list(sc['box']) == INDIA_BOX: sc['box'] = ERAS[era][2]
class MapProj:
    def __init__(self, box, w, h, pad=0):
        lon0, lon1, lat0, lat1 = box; self.k = math.cos(math.radians((lat0+lat1)/2))
        bw = (lon1-lon0)*self.k; bh = (lat1-lat0); s = min(w/bw, h/bh)
        self.s = s; self.cx = (lon0+lon1)/2; self.cy = (lat0+lat1)/2; self.w, self.h = w, h
    def __call__(self, lon, lat): return (self.w/2 + (lon-self.cx)*self.k*self.s, self.h/2 - (lat-self.cy)*self.s)

def draw_map_base(sc, scale):
    w, h = int(PANEL[2]*scale), int(PANEL[3]*scale)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); cr = cairo.Context(surf)
    pj = MapProj(sc['box'], PANEL[2], PANEL[3]); cr.scale(scale, scale)
    setc(cr, SEA); cr.paint()
    # sea hatching
    cr.set_line_width(1.0); setc(cr, INK, 0.06)
    for yy in range(0, PANEL[3], 14):
        cr.move_to(0, yy);
        for xx in range(0, PANEL[2]+20, 20): cr.line_to(xx, yy + 3*math.sin(xx/38 + yy/50))
        cr.stroke()
    # graticule
    cr.set_line_width(1.2); cr.set_dash([6,8]); setc(cr, INK, 0.13)
    for lon in range(-180, 181, 10):
        x,_ = pj(lon, 0); cr.move_to(x, 0); cr.line_to(x, PANEL[3]); cr.stroke()
    for lat in range(-80, 81, 10):
        _,y = pj(0, lat); cr.move_to(0, y); cr.line_to(PANEL[2], y); cr.stroke()
    cr.set_dash([])
    hl = set(sc.get('hl', [])); hl2 = set(sc.get('hl2', []))
    era = sc.get('era')                      # None = today's borders; see ERAS
    merged = set()
    if era in ERAS:
        merged = set(ERAS[era][0]) if ('IND' in hl or not hl) else set(); hl |= merged; hl2 -= merged
    narrow = (sc['box'][1]-sc['box'][0]) < 20
    for c in WORLD['countries']:
        for ring in c['rings']:
            for i,(lo,la) in enumerate(ring):
                x,y = pj(lo,la); (cr.move_to if i==0 else cr.line_to)(x,y)
            cr.close_path()
        on = c['a3'] in hl or c['a3'] in hl2
        if c['a3'] in hl2: setc(cr, TEAL, 0.7)
        elif c['a3'] in hl: setc(cr, ACC, 0.45 if narrow else 0.82)
        else: setc(cr, LAND)
        if c['a3'] in merged: cr.fill(); continue          # no modern internal borders
        cr.fill_preserve(); cr.set_line_width(1.6 if on else 1.1)
        setc(cr, INK, 0.75 if on else 0.45); cr.stroke()
    if merged:
        from shapely.geometry import Polygon
        from shapely.ops import unary_union
        polys = [Polygon(r).buffer(0.02) for c in WORLD['countries'] if c['a3'] in merged for r in c['rings'] if len(r) > 3]
        u = unary_union(polys); geoms = getattr(u, 'geoms', [u])
        for g in geoms:
            for ring_ in [g.exterior] + list(g.interiors):
                for i, (lo, la) in enumerate(ring_.coords):
                    x, y = pj(lo, la); (cr.move_to if i == 0 else cr.line_to)(x, y)
                cr.close_path()
        cr.set_line_width(2.2); setc(cr, INK, 0.8); cr.stroke()
    tag = sc.get('tag') or (ERAS[era][1] if merged else None)
    if tag:
        font(cr, "Montserrat", 26, True); e = cr.text_extents(tag)
        rrect(cr, 28, 28, e.x_advance+36, 52, 26); setc(cr, PAPER_L, 0.92); cr.fill_preserve(); cr.set_line_width(2); setc(cr, ACC_D); cr.stroke()
        setc(cr, ACC_D); cr.move_to(46, 54 - (e.y_bearing + e.height/2)); cr.show_text(tag)
    setc(cr, RIVER, 0.75); cr.set_line_width(2.0)
    for ln in WORLD['rivers']:
        for i,(lo,la) in enumerate(ln):
            x,y = pj(lo,la); (cr.move_to if i==0 else cr.line_to)(x,y)
        cr.stroke()
    # compass rose
    cx, cy, r = PANEL[2]-90, PANEL[3]-100, 46
    cr.set_line_width(2); setc(cr, INK, 0.55); cr.arc(cx, cy, r, 0, 2*math.pi); cr.stroke()
    for a in range(4):
        ang = a*math.pi/2; cr.move_to(cx+math.cos(ang)*r*1.15, cy+math.sin(ang)*r*1.15)
        cr.line_to(cx+math.cos(ang+0.35)*r*0.3, cy+math.sin(ang+0.35)*r*0.3); cr.line_to(cx, cy); cr.close_path()
        setc(cr, SAF_D if a==3 else INK, 0.6); cr.fill()
    text_c(cr, "N", cx, cy-r-22, "Montserrat", 22, INK, True, alpha=0.7)
    return surf, pj

def catmull(pts, n=16):
    if len(pts) < 3: return pts
    P = [pts[0]] + pts + [pts[-1]]; out = []
    for i in range(1, len(P)-2):
        p0,p1,p2,p3 = P[i-1],P[i],P[i+1],P[i+2]
        for j in range(n):
            t = j/n; t2=t*t; t3=t2*t
            out.append(tuple(0.5*((2*p1[k]) + (-p0[k]+p2[k])*t + (2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t2 + (-p0[k]+3*p1[k]-3*p2[k]+p3[k])*t3) for k in (0,1)))
    out.append(pts[-1]); return out

def poly_partial(pts, frac):
    d = [0]
    for i in range(1,len(pts)): d.append(d[-1]+math.dist(pts[i-1],pts[i]))
    L = d[-1]*frac; out=[pts[0]]
    for i in range(1,len(pts)):
        if d[i] <= L: out.append(pts[i])
        else:
            f = (L-d[i-1])/max(d[i]-d[i-1],1e-6); out.append((pts[i-1][0]+(pts[i][0]-pts[i-1][0])*f, pts[i-1][1]+(pts[i][1]-pts[i-1][1])*f)); break
    return out

def label_box(cr, s, x, y, alpha, side, bounds):
    font(cr, "Montserrat", 30, True); e = cr.text_extents(s); pw, ph = e.x_advance+30, 50
    bx = x+26 if side>0 else x-26-pw; by = y-ph/2
    bx = min(max(bx, 12), bounds[0]-pw-12); by = min(max(by, 12), bounds[1]-ph-12)
    cr.save(); rrect(cr, bx+3, by+5, pw, ph, 12); setc(cr, INK, 0.25*alpha); cr.fill()
    rrect(cr, bx, by, pw, ph, 12); setc(cr, INK, 0.92*alpha); cr.fill()
    setc(cr, PAPER_L, alpha); cr.move_to(bx+15, by+ph/2 - (e.y_bearing+e.height/2)); cr.show_text(s); cr.restore()

class MapScene:
    def __init__(self, sc, dur):
        self.sc, self.dur = sc, dur; self.SC = 1.3
        self.base, self.pj = draw_map_base(sc, self.SC)
        self.pins = [(self.pj(p[0],p[1]), p[2], (p[3] if len(p) > 3 else 0)) for p in sc.get('pins',[])]
        self.routes = [catmull([self.pj(lo,la) for lo,la in sc[k]]) for k in ('route','route2') if k in sc]
    def draw(self, cr, t):
        w, h = PANEL[2], PANEL[3]; z = 1.0 + 0.07*ease_io(t/max(self.dur,0.1))
        cr.save(); cr.translate(w/2, h/2); cr.scale(z, z); cr.translate(-w/2, -h/2)
        cr.save(); cr.scale(1/self.SC, 1/self.SC); cr.set_source_surface(self.base, 0, 0); cr.paint(); cr.restore()
        rdur = min(2.6, max(1.2, 0.65*self.dur)); rfrac = ease_io((t-0.35)/rdur)
        for ri, rt in enumerate(self.routes):
            if rfrac <= 0: continue
            part = poly_partial(rt, rfrac)
            cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
            for i,(x,y) in enumerate(part): (cr.move_to if i==0 else cr.line_to)(x,y)
            cr.set_line_width(11); setc(cr, PAPER_L, 0.85); cr.stroke_preserve()
            cr.set_dash([18, 12], -t*40); cr.set_line_width(6); setc(cr, ACC_D if ri==0 else IND_); cr.stroke(); cr.set_dash([])
            hx_, hy_ = part[-1]; cr.arc(hx_, hy_, 11 + 3*math.sin(t*8), 0, 2*math.pi); setc(cr, ACC_D if ri==0 else IND_); cr.fill_preserve()
            cr.set_line_width(3); setc(cr, PAPER_L); cr.stroke()
        if self.sc.get('km') and rfrac > 0.6:
            mx, my = self.routes[0][len(self.routes[0])//2]
            label_box(cr, self.sc['km'], mx+20, my, ease((rfrac-0.6)/0.3), 1, (w,h))
        n = len(self.pins)
        for i, ((x,y), lab, fside) in enumerate(self.pins):
            if self.routes and n > 1: ta = 0.25 if i == 0 else 0.35 + rdur*(i/(n-1))
            else: ta = 0.3 + i*0.5
            p = (t-ta)/0.45
            if p <= 0: continue
            a = ease(p); rr = 14*back(p)
            if p < 2.2:
                rp = (p % 1.1)/1.1; cr.arc(x, y, 14+46*rp, 0, 2*math.pi); cr.set_line_width(4); setc(cr, ACC_D, 0.55*(1-rp)*a); cr.stroke()
            cr.arc(x, y+3, rr+2, 0, 2*math.pi); setc(cr, INK, 0.3*a); cr.fill()
            cr.arc(x, y, rr, 0, 2*math.pi); setc(cr, ACC_D if i % 2 else IND_, a); cr.fill_preserve(); cr.set_line_width(4); setc(cr, PAPER_L, a); cr.stroke()
            side = fside or (1 if x < w*0.55 else -1)
            label_box(cr, lab, x, y - (34 if i % 2 else 0), a, side, (w,h))
        cr.restore()

# ---------- extra motion ----------
def sunburst(cr, cx, cy, r, t, alpha=1.0, n=24):
    cr.save(); cr.translate(cx, cy); cr.rotate(-t*0.08)
    for i in range(n):
        a0 = i*2*math.pi/n; a1 = a0 + math.pi/n*0.55
        cr.move_to(0, 0); cr.arc(0, 0, r, a0, a1); cr.close_path()
    setc(cr, ACC, 0.10*alpha); cr.fill(); cr.restore()

_MOTES = np.random.default_rng(11).random((26, 4))
def motes(cr, t, w, h, alpha=1.0):
    for (u, v, sp, ph) in _MOTES:
        y = (v*h - t*(18+30*sp)) % h; x = u*w + 14*math.sin(t*0.7 + ph*6)
        tw = 0.5 + 0.5*math.sin(t*2 + ph*9)
        cr.arc(x, y, 2.5 + 3*sp, 0, 2*math.pi); setc(cr, ACC, (0.12 + 0.25*tw)*alpha); cr.fill()

def burst(cr, cx, cy, t, alpha=1.0):
    p = ease(t/0.6)
    if p >= 1 or p <= 0: return
    for i in range(14):
        a = i*2*math.pi/14; r0 = 120 + 220*p; r1 = r0 + 60*(1-p)
        cr.move_to(cx+math.cos(a)*r0, cy+math.sin(a)*r0); cr.line_to(cx+math.cos(a)*r1, cy+math.sin(a)*r1)
    cr.set_line_width(8); cr.set_line_cap(cairo.LINE_CAP_ROUND); setc(cr, ACC, (1-p)*0.8*alpha); cr.stroke()

# ---------- motif ring ----------
def ring(cr, cx, cy, r, t, alpha=1.0):
    cr.save(); cr.translate(cx, cy); cr.rotate(t*0.12)
    cr.set_line_width(3); setc(cr, ACC, 0.55*alpha); cr.arc(0,0,r,0,2*math.pi); cr.stroke()
    cr.set_line_width(1.5); setc(cr, INK, 0.25*alpha); cr.arc(0,0,r+16,0,2*math.pi); cr.stroke(); cr.arc(0,0,r-16,0,2*math.pi); cr.stroke()
    for i in range(48):
        a = i*2*math.pi/48; cr.arc(math.cos(a)*(r+16), math.sin(a)*(r+16), 3.2 if i%4 else 5.5, 0, 2*math.pi); setc(cr, ACC_D if i%4==0 else INK, 0.5*alpha); cr.fill()
    cr.rotate(-t*0.24)
    for i in range(16):
        a = i*2*math.pi/16; cr.save(); cr.rotate(a); cr.move_to(r-16, 0)
        cr.curve_to(r-34, -12, r-50, -6, r-58, 0); cr.curve_to(r-50, 6, r-34, 12, r-16, 0)
        setc(cr, SAF, 0.28*alpha); cr.fill(); cr.restore()
    cr.restore()

# ---------- icons (drawn around 0,0 within ~ +-170) ----------
def stroke_fill(cr, fill, lw=7, fa=1.0):
    if fill: setc(cr, fill, fill[3]*fa); cr.fill_preserve()
    cr.set_line_width(lw); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND); setc(cr, INK); cr.stroke()

def ic_scroll(cr, t):
    rrect(cr, -120, -150, 240, 300, 10); stroke_fill(cr, PAPER_L)
    for y in (-150, 150):
        rrect(cr, -150, y-20, 300, 40, 20); stroke_fill(cr, SAF)
    for i in range(7):
        y = -105 + i*36; ln = 180 if i % 3 else 120
        cr.move_to(-90, y); cr.line_to(-90+ln, y); cr.set_line_width(6); setc(cr, INK, 0.55); cr.stroke()
    for i in range(3):
        cr.arc(-60+i*55, 120-30, 7, 0, 2*math.pi); setc(cr, SAF_D); cr.fill()
def ic_tablet(cr, t):
    rrect(cr, -140, -150, 280, 300, 30); stroke_fill(cr, hx('dcc79a'))
    for r_ in range(3):
        for c in range(4):
            x, y = -95+c*62, -90+r_*85
            if r_ == 1 and c == 2: cr.rectangle(x-14, y-14, 28, 28); cr.set_line_width(4); cr.set_dash([6,5]); setc(cr, SAF_D); cr.stroke(); cr.set_dash([]); continue
            cr.move_to(x-14, y-16); cr.line_to(x+14, y); cr.line_to(x-14, y+16); cr.close_path(); setc(cr, INK, 0.75); cr.fill()
def ic_nose(cr, t):
    cr.move_to(-40, -170); cr.curve_to(-30, -110, 40, -40, 70, 30); cr.curve_to(80, 55, 55, 70, 20, 62)
    cr.curve_to(10, 80, 0, 95, 15, 110); cr.curve_to(-10, 140, -20, 160, -10, 175); stroke_fill(cr, None, 9)
    cr.move_to(-120, -170); cr.curve_to(-170, -60, -170, 80, -110, 175); stroke_fill(cr, None, 5)
    a = 0.5+0.5*math.sin(t*3)
    cr.arc(-75, 60, 38, 0, 2*math.pi); setc(cr, SAF, 0.5+0.3*a); cr.fill()
    cr.move_to(-60, 25); cr.curve_to(-30, -20, 10, -20, 35, 5); cr.set_line_width(6); cr.set_dash([12,9]); setc(cr, SAF_D); cr.stroke(); cr.set_dash([])
    cr.move_to(35, 5); cr.line_to(12, -2); cr.line_to(26, 22); cr.close_path(); setc(cr, SAF_D); cr.fill()
def ic_earth(cr, t):
    cr.save(); cr.rotate(-0.4)
    cr.arc(0, 0, 150, 0, 2*math.pi); stroke_fill(cr, hx('9fb7c4'))
    cr.arc(0,0,150,0,2*math.pi); cr.clip()
    off = (t*40) % 300
    for k in (-1, 0, 1):
        x = -150 + off + k*300
        cr.move_to(x-40, -90); cr.curve_to(x+40, -120, x+80, -40, x+30, 0); cr.curve_to(x+60, 60, x, 110, x-30, 60); cr.curve_to(x-80, 20, x-90, -60, x-40, -90)
        setc(cr, SAF, 0.85); cr.fill_preserve(); cr.set_line_width(4); setc(cr, INK, 0.6); cr.stroke()
    cr.reset_clip()
    for i in range(-2, 3):
        cr.save(); cr.scale(abs(math.cos((i*0.5+t*0.5)%math.pi))+0.05, 1); cr.arc(0,0,150,0,2*math.pi); cr.restore(); cr.set_line_width(2); setc(cr, INK, 0.25); cr.stroke()
    cr.move_to(0, -200); cr.line_to(0, 200); cr.set_line_width(5); cr.set_dash([14,10]); setc(cr, INK, 0.7); cr.stroke(); cr.set_dash([])
    cr.arc(0,0,150,0,2*math.pi); cr.set_line_width(7); setc(cr, INK); cr.stroke()
    cr.restore()
    cr.arc(0, 0, 185, -2.2, -0.9); cr.set_line_width(6); setc(cr, SAF_D); cr.stroke()
    a = -0.9; cr.move_to(185*math.cos(a)+14, 185*math.sin(a)-4); cr.line_to(185*math.cos(a)-18, 185*math.sin(a)-14); cr.line_to(185*math.cos(a)-4, 185*math.sin(a)+16); cr.close_path(); setc(cr, SAF_D); cr.fill()
def ic_eclipse(cr, t):
    cr.arc(-110, 0, 70, 0, 2*math.pi); stroke_fill(cr, hx('f2b33a'))
    for i in range(12):
        a = i*math.pi/6 + t*0.3; cr.move_to(-110+math.cos(a)*88, math.sin(a)*88); cr.line_to(-110+math.cos(a)*110, math.sin(a)*110); cr.set_line_width(5); setc(cr, SAF_D); cr.stroke()
    cr.move_to(-60, -50); cr.line_to(150, -25); cr.line_to(150, 25); cr.line_to(-60, 50); setc(cr, INK, 0.12); cr.fill()
    cr.arc(60, 0, 48, 0, 2*math.pi); stroke_fill(cr, hx('9fb7c4'))
    mx = 150 + 8*math.sin(t*1.5); cr.arc(mx, 0, 24, 0, 2*math.pi); stroke_fill(cr, hx('5a4a3a'), 5)
def ic_satellite(cr, t):
    cr.save(); cr.scale(1, 0.42); cr.arc(0, 0, 175, 0, 2*math.pi); cr.restore(); cr.set_line_width(3); cr.set_dash([10,10]); setc(cr, INK, 0.45); cr.stroke(); cr.set_dash([])
    cr.arc(0, 0, 70, 0, 2*math.pi); stroke_fill(cr, hx('9fb7c4'))
    a = t*0.9; sx, sy = 175*math.cos(a), 175*0.42*math.sin(a)
    cr.save(); cr.translate(sx, sy); cr.rotate(0.3)
    for d in (-1, 1): cr.rectangle(d*28 - (40 if d<0 else 0), -14, 40, 28); stroke_fill(cr, IND_, 4)
    cr.rectangle(-22, -22, 44, 44); stroke_fill(cr, SAF, 5); cr.restore()
def ic_city(cr, t):
    rrect(cr, -160, -150, 320, 300, 14); stroke_fill(cr, hx('d9b884'))
    for i in range(1, 4):
        cr.move_to(-160+i*80, -150); cr.line_to(-160+i*80, 150); cr.move_to(-160, -150+i*75); cr.line_to(160, -150+i*75)
    cr.set_line_width(12); setc(cr, PAPER_L); cr.stroke()
    for i in range(4):
        for j in range(4):
            x, y = -150+i*80, -140+j*75
            for k in range(3):
                cr.rectangle(x+8+(k%2)*16, y+10+k*16, 30, 12); setc(cr, hx('a5592e'), 0.55); cr.fill()
    cr.rectangle(-160, -150, 320, 300); cr.set_line_width(7); setc(cr, INK); cr.stroke()
def ic_drain(cr, t):
    cr.rectangle(-170, -40, 340, 40); stroke_fill(cr, hx('d9b884'))
    for i in range(8): cr.rectangle(-170+i*42.5, -40, 42.5, 20);
    cr.set_line_width(2); setc(cr, INK, 0.4); cr.stroke()
    rrect(cr, -170, 30, 340, 90, 20); stroke_fill(cr, hx('a5592e'), 7, 0.6)
    for i in range(6):
        x = -150 + ((i*60 + t*80) % 300)
        cr.move_to(x, 75); cr.curve_to(x+10, 65, x+20, 85, x+30, 75); cr.set_line_width(5); setc(cr, RIVER); cr.stroke()
    cr.rectangle(-60, -150, 120, 110); stroke_fill(cr, PAPER_L)
    cr.move_to(0, -40); cr.line_to(0, 30); cr.set_line_width(14); setc(cr, RIVER, 0.8); cr.stroke()
def ic_reservoir(cr, t):
    cr.move_to(-170, -60); cr.line_to(-120, 120); cr.line_to(120, 120); cr.line_to(170, -60); stroke_fill(cr, hx('d9b884'))
    lvl = -20 + 6*math.sin(t*1.2)
    cr.move_to(-155, lvl); cr.line_to(-123, 108); cr.line_to(123, 108); cr.line_to(155, lvl); cr.close_path(); setc(cr, RIVER, 0.8); cr.fill()
    for i in range(5):
        cr.move_to(-150+i*12, -60-i*0); cr.rel_line_to(0,0)
    for k in range(3):
        y = 10 + k*30; cr.move_to(-100, y); cr.curve_to(-50, y-10, 50, y+10, 100, y); cr.set_line_width(4); setc(cr, PAPER_L, 0.7); cr.stroke()
    cr.arc(110, -140, 40, 0, 2*math.pi); stroke_fill(cr, hx('f2b33a'), 5)
def ic_seal(cr, t):
    rrect(cr, -150, -150, 300, 300, 22); stroke_fill(cr, hx('e6d6ae'))
    rrect(cr, -128, -128, 256, 256, 14); cr.set_line_width(4); setc(cr, INK, 0.5); cr.stroke()
    glyphs = [lambda x,y: (cr.move_to(x-12,y-18), cr.line_to(x,y+18), cr.line_to(x+12,y-18)),
              lambda x,y: (cr.arc(x,y,14,0,2*math.pi),), lambda x,y: (cr.move_to(x-14,y), cr.line_to(x+14,y), cr.move_to(x,y-18), cr.line_to(x,y+18)),
              lambda x,y: (cr.move_to(x-14,y-18), cr.line_to(x+14,y-18), cr.line_to(x+14,y+18)), lambda x,y: (cr.move_to(x,y-18), cr.line_to(x,y+18), cr.move_to(x-12,y-6), cr.line_to(x+12,y-6))]
    for i in range(5):
        glyphs[i](-96+i*48, -80); cr.set_line_width(6); setc(cr, INK, 0.8); cr.stroke()
    # stylised animal
    cr.move_to(-90, 60); cr.curve_to(-70, 0, 60, 0, 80, 40); cr.line_to(80, 90); cr.move_to(-70, 70); cr.line_to(-70, 110); cr.move_to(-20, 70); cr.line_to(-20, 110); cr.move_to(40, 70); cr.line_to(40, 110)
    cr.move_to(80, 40); cr.curve_to(110, 20, 120, 0, 100, -20)
    cr.set_line_width(8); setc(cr, INK, 0.8); cr.stroke()
def ic_university(cr, t):
    cr.move_to(-180, -60); cr.line_to(0, -160); cr.line_to(180, -60); cr.close_path(); stroke_fill(cr, SAF)
    cr.rectangle(-170, -60, 340, 26); stroke_fill(cr, PAPER_L)
    for i in range(5):
        x = -140 + i*70; cr.rectangle(x-14, -34, 28, 150); stroke_fill(cr, PAPER_L, 5)
    cr.rectangle(-185, 116, 370, 34); stroke_fill(cr, hx('d9b884'))
    for i in range(3):
        a = t*1.2 + i*2.1; cr.arc(-60+i*60, -100 + 4*math.sin(a), 6, 0, 2*math.pi); setc(cr, INK, 0.6); cr.fill()
def ic_book(cr, t):
    cr.move_to(0, -110); cr.curve_to(-60, -140, -130, -140, -175, -115); cr.line_to(-175, 130); cr.curve_to(-130, 105, -60, 105, 0, 135); cr.close_path(); stroke_fill(cr, PAPER_L)
    cr.move_to(0, -110); cr.curve_to(60, -140, 130, -140, 175, -115); cr.line_to(175, 130); cr.curve_to(130, 105, 60, 105, 0, 135); cr.close_path(); stroke_fill(cr, PAPER_L)
    for side in (-1, 1):
        for i in range(6):
            y = -80 + i*34; cr.move_to(side*30, y); cr.line_to(side*(30+110 - (30 if i%3==2 else 0)), y-6); cr.set_line_width(5); setc(cr, INK, 0.45); cr.stroke()
    cr.move_to(0, -110); cr.line_to(0, 135); cr.set_line_width(5); setc(cr, SAF_D); cr.stroke()
def ic_sword(cr, t):
    cr.save(); cr.rotate(-0.75)
    cr.move_to(-20, -40); cr.line_to(-14, -230); cr.curve_to(0, -260, 12, -250, 20, -230); cr.line_to(20, -40); cr.close_path(); stroke_fill(cr, hx('c9cfd2'))
    cr.save(); cr.move_to(-20, -40); cr.line_to(-14, -230); cr.curve_to(0, -260, 12, -250, 20, -230); cr.line_to(20, -40); cr.close_path(); cr.clip()
    for i in range(14):
        y = -50 - i*14; ph = t*2
        cr.move_to(-25, y); cr.curve_to(-8, y-8+4*math.sin(ph+i), 8, y+8, 25, y-4); cr.set_line_width(2.5); setc(cr, INK, 0.35); cr.stroke()
    cr.restore()
    cr.rectangle(-70, -42, 140, 22); stroke_fill(cr, SAF)
    cr.rectangle(-14, -20, 28, 110); stroke_fill(cr, hx('5a3a22'))
    cr.arc(0, 104, 20, 0, 2*math.pi); stroke_fill(cr, SAF)
    cr.restore()
def ic_crucible(cr, t):
    cr.rectangle(-170, 20, 340, 130); stroke_fill(cr, hx('a5592e'))
    for i in range(3):
        x = -100 + i*100; cr.move_to(x-35, 20); cr.curve_to(x-40, -60, x-30, -110, x, -110); cr.curve_to(x+30, -110, x+40, -60, x+35, 20); stroke_fill(cr, hx('d9b884'))
    for i in range(7):
        x = -150 + i*50; h_ = 40 + 18*math.sin(t*6 + i*1.7)
        cr.move_to(x-16, 20); cr.curve_to(x-10, 20-h_*0.6, x+6, 20-h_*0.8, x, 20-h_); cr.curve_to(x+10, 20-h_*0.6, x+16, 10, x+16, 20); cr.close_path(); setc(cr, SAF, 0.85); cr.fill()
    cr.rectangle(-170, 20, 340, 130); cr.set_line_width(7); setc(cr, INK); cr.stroke()
def ic_atom(cr, t):
    for i in range(3):
        cr.save(); cr.rotate(i*math.pi/3 + t*0.3); cr.scale(1, 0.35); cr.arc(0, 0, 160, 0, 2*math.pi); cr.restore(); cr.set_line_width(5); setc(cr, IND_, 0.8); cr.stroke()
        a = t*2 + i*2; cr.save(); cr.rotate(i*math.pi/3 + t*0.3); x, y = 160*math.cos(a), 56*math.sin(a); cr.arc(x, y, 12, 0, 2*math.pi); setc(cr, SAF_D); cr.fill(); cr.restore()
    for k in range(6):
        cr.rectangle(-70+k*24, -14, 18, 28); setc(cr, INK, 0.75); cr.fill()
    cr.arc(0, 0, 38, 0, 2*math.pi); stroke_fill(cr, SAF, 5, 0.6)
def ic_ship(cr, t):
    bob = 6*math.sin(t*2.2); cr.save(); cr.translate(0, bob); cr.rotate(0.03*math.sin(t*2.2))
    cr.move_to(-180, 40); cr.line_to(180, 40); cr.line_to(130, 110); cr.line_to(-140, 110); cr.close_path(); stroke_fill(cr, hx('8a5a34'))
    cr.move_to(-10, 40); cr.line_to(-10, -170); cr.set_line_width(8); setc(cr, INK); cr.stroke()
    cr.move_to(0, -160); cr.curve_to(110, -120, 120, -20, 0, 20); cr.close_path(); stroke_fill(cr, SAF)
    cr.move_to(-20, -140); cr.curve_to(-110, -100, -110, -20, -20, 10); cr.close_path(); stroke_fill(cr, PAPER_L)
    cr.move_to(-10, -170); cr.line_to(40, -185); cr.line_to(-10, -200); setc(cr, IND_); cr.fill()
    cr.restore()
    for k in range(3):
        y = 130 + k*22; cr.move_to(-200, y)
        for x in range(-200, 210, 40): cr.curve_to(x+10, y-10 + 3*math.sin(t*2+k), x+30, y+10, x+40, y)
        cr.set_line_width(4); setc(cr, RIVER, 0.8 - k*0.2); cr.stroke()
def ic_temple(cr, t):
    tiers = 7
    for i in range(tiers):
        w_ = 300 - i*36; y = 130 - i*40; cr.rectangle(-w_/2, y-40, w_, 40); stroke_fill(cr, hx('d9b884') if i % 2 else hx('cfa66b'), 5)
    cr.move_to(-50, -150); cr.curve_to(-50, -205, 50, -205, 50, -150); cr.close_path(); stroke_fill(cr, SAF)
    cr.move_to(0, -200); cr.line_to(0, -235); cr.set_line_width(6); setc(cr, INK); cr.stroke()
    cr.rectangle(-30, 70, 60, 60); stroke_fill(cr, INK, 4, 0.8)
def ic_chess(cr, t):
    # 8x8 ashtapada board with a pawn and an elephant-headed piece, same flat style
    n = 8; s = 300/n
    for i in range(n):
        for j in range(n):
            cr.rectangle(-150+i*s, -150+j*s, s, s); setc(cr, SAF if (i+j)%2 else PAPER_L, 0.7 if (i+j)%2 else 1); cr.fill()
    cr.rectangle(-150, -150, 300, 300); cr.set_line_width(7); setc(cr, INK); cr.stroke()
    b = math.sin(t*2)*4
    for (x, h, r) in ((-55, 120, 26), (55, 160, 32)):
        y0 = 110 + b*(1 if x < 0 else -1)
        cr.move_to(x-48, y0); cr.line_to(x+48, y0); cr.line_to(x+30, y0-22); cr.line_to(x+16, y0-h+r); cr.line_to(x-16, y0-h+r); cr.line_to(x-30, y0-22); cr.close_path()
        setc(cr, IND_); cr.fill_preserve(); cr.set_line_width(6); setc(cr, INK); cr.stroke()
        cr.arc(x, y0-h, r, 0, 2*math.pi); setc(cr, IND_); cr.fill_preserve(); cr.set_line_width(6); setc(cr, INK); cr.stroke()
    cr.move_to(55+28, 110-b-160); cr.curve_to(55+60, 110-b-140, 55+58, 110-b-100, 55+40, 110-b-90)
    cr.set_line_width(12); setc(cr, IND_); cr.stroke_preserve(); cr.set_line_width(4); setc(cr, INK); cr.stroke()

def ic_board(cr, t):
    n = 6; s = 300/n
    for i in range(n):
        for j in range(n):
            cr.rectangle(-150+i*s, -150+j*s, s, s); setc(cr, SAF if (i+j)%2 else PAPER_L, 0.7 if (i+j)%2 else 1); cr.fill()
    cr.rectangle(-150, -150, 300, 300); cr.set_line_width(7); setc(cr, INK); cr.stroke()
    # ladder
    for d in (-14, 14): cr.move_to(-90+d, 110); cr.line_to(30+d, -110);
    cr.set_line_width(6); setc(cr, hx('7a4a24')); cr.stroke()
    for k in range(1, 8):
        f = k/8; x = -90 + 120*f; y = 110 - 220*f; cr.move_to(x-14, y); cr.line_to(x+14, y); cr.set_line_width(5); cr.stroke()
    # snake
    w_ = math.sin(t*2)*6
    cr.move_to(110, -120); cr.curve_to(40+w_, -60, 140-w_, 0, 60, 40); cr.curve_to(0+w_, 80, 90, 110, 40, 130)
    cr.set_line_width(18); setc(cr, TEAL); cr.stroke_preserve(); cr.set_line_width(6); cr.set_dash([4,10]); setc(cr, hx('e3d27a')); cr.stroke(); cr.set_dash([])
    cr.arc(110, -122, 16, 0, 2*math.pi); setc(cr, TEAL); cr.fill()
def ic_ladder(cr, t):
    for d in (-60, 60): cr.move_to(d, 180); cr.line_to(d, -180)
    cr.set_line_width(12); setc(cr, hx('7a4a24')); cr.stroke()
    for k in range(7):
        y = 150 - k*50; cr.move_to(-60, y); cr.line_to(60, y); cr.set_line_width(9); cr.stroke()
    y = 150 - ((t*90) % 330); cr.arc(0, y-20, 22, 0, 2*math.pi); setc(cr, SAF); cr.fill_preserve(); cr.set_line_width(5); setc(cr, INK); cr.stroke()
def ic_loom(cr, t):
    cr.rectangle(-160, -150, 320, 300); stroke_fill(cr, hx('d9b884'))
    for i in range(13):
        x = -140 + i*23.3; cr.move_to(x, -140); cr.line_to(x, 140); cr.set_line_width(4); setc(cr, IND_ if i%2 else SAF_D, 0.8); cr.stroke()
    rows = int(((t*1.5) % 1) * 10) + 3
    for j in range(rows):
        y = 130 - j*24; cr.move_to(-145, y); cr.line_to(145, y); cr.set_line_width(10); setc(cr, SAF if j%2 else hx('c43d2e'), 0.7); cr.stroke()
    cr.move_to(-160, 160); cr.line_to(160, 160); cr.set_line_width(14); setc(cr, INK); cr.stroke()
def ic_growth(cr, t):
    vals = [20, 35, 30, 50, 65, 80, 100]
    for i, v in enumerate(vals):
        h_ = v*2.6*ease(t*1.2 - i*0.12); x = -165 + i*50; cr.rectangle(x, 150-h_, 36, h_); stroke_fill(cr, SAF if i == len(vals)-1 else IND_, 4, 0.85)
    p = ease(t*0.9)
    cr.move_to(-170, 110); cr.line_to(-170 + 340*p, 110 - 270*p); cr.set_line_width(10); setc(cr, SAF_D); cr.stroke()
    x, y = -170 + 340*p, 110 - 270*p; cr.move_to(x+18, y-18); cr.line_to(x-30, y-8); cr.line_to(x+8, y+30); cr.close_path(); setc(cr, SAF_D); cr.fill()
def ic_salt(cr, t):
    cr.move_to(-170, 140); cr.curve_to(-120, -40, -40, -120, 0, -120); cr.curve_to(40, -120, 120, -40, 170, 140); cr.close_path(); stroke_fill(cr, PAPER_L)
    rng = np.random.default_rng(3)
    for _ in range(60):
        x, y = rng.uniform(-140, 140), rng.uniform(-90, 130)
        if abs(x) < 150 - (130-y)*0.4: cr.rectangle(x, y, 6, 6); setc(cr, INK, 0.25); cr.fill()
    for k in range(3):
        y = 160 + k*16; cr.move_to(-200, y)
        for x in range(-200, 210, 40): cr.curve_to(x+10, y-8 + 3*math.sin(t*2+k), x+30, y+8, x+40, y)
        cr.set_line_width(4); setc(cr, RIVER, 0.8-k*0.2); cr.stroke()
def ic_walk(cr, t):
    for i in range(6):
        x = -150 + i*60; y = 120 - i*48 + (16 if i % 2 else -16); a = ease((t*1.4) - i*0.25)
        if a <= 0: continue
        cr.save(); cr.translate(x, y); cr.rotate(-0.7)
        cr.save(); cr.scale(0.6, 1); cr.arc(0, 0, 30, 0, 2*math.pi); cr.restore(); setc(cr, INK, 0.8*a); cr.fill()
        for k in range(5): cr.arc(-14+k*7, -38 - (3 if k in (1,2) else 0), 5, 0, 2*math.pi); setc(cr, INK, 0.8*a); cr.fill()
        cr.restore()
def ic_clock(cr, t):
    cr.arc(0, 0, 160, 0, 2*math.pi); stroke_fill(cr, PAPER_L, 9)
    for i in range(12):
        a = i*math.pi/6; r1 = 130 if i % 3 else 115; cr.move_to(math.cos(a)*r1, math.sin(a)*r1); cr.line_to(math.cos(a)*148, math.sin(a)*148); cr.set_line_width(6 if i%3==0 else 3); setc(cr, INK); cr.stroke()
    m = -math.pi/2 + min(t*0.4, 0.0) ; cr.move_to(0, 0); cr.line_to(0, -125); cr.set_line_width(9); setc(cr, INK); cr.stroke()
    cr.move_to(0, 0); cr.line_to(0, -90); cr.set_line_width(13); setc(cr, SAF_D); cr.stroke()
    sa = -math.pi/2 + (t*2*math.pi/60*6) % (2*math.pi); cr.move_to(0, 0); cr.line_to(math.cos(sa)*135, math.sin(sa)*135); cr.set_line_width(3); setc(cr, hx('c43d2e')); cr.stroke()
    cr.arc(0, 0, 12, 0, 2*math.pi); setc(cr, INK); cr.fill()
def ic_mic(cr, t):
    rrect(cr, -55, -170, 110, 190, 55); stroke_fill(cr, IND_)
    for i in range(4): cr.move_to(-55, -130+i*30); cr.line_to(55, -130+i*30);
    cr.set_line_width(3); setc(cr, PAPER_L, 0.5); cr.stroke()
    cr.arc(0, -40, 95, 0, math.pi); cr.set_line_width(8); setc(cr, INK); cr.stroke()
    cr.move_to(0, 55); cr.line_to(0, 140); cr.move_to(-70, 140); cr.line_to(70, 140); cr.set_line_width(9); cr.stroke()
    for k in range(3):
        r_ = 130 + k*26 + 8*math.sin(t*3 - k); cr.arc(0, -80, r_, -0.5, 0.5); cr.set_line_width(5); setc(cr, SAF_D, 0.8 - k*0.25); cr.stroke()
        cr.arc(0, -80, r_, math.pi-0.5, math.pi+0.5); cr.stroke()
def ic_sunrise(cr, t):
    cr.save(); cr.rectangle(-200, -200, 400, 290); cr.clip()
    r_ = 110; y = 80 - 40*ease(t*0.6)
    for i in range(16):
        a = math.pi + i*math.pi/15; cr.move_to(math.cos(a)*(r_+20), y+math.sin(a)*(r_+20)); cr.line_to(math.cos(a)*(r_+60), y+math.sin(a)*(r_+60)); cr.set_line_width(6); setc(cr, SAF_D); cr.stroke()
    cr.arc(0, y, r_, 0, 2*math.pi); stroke_fill(cr, hx('f2b33a'))
    cr.restore()
    cr.move_to(-200, 90); cr.line_to(200, 90); cr.set_line_width(8); setc(cr, INK); cr.stroke()
    for k in range(3): cr.move_to(-150+k*30, 120+k*22); cr.line_to(150-k*30, 120+k*22); cr.set_line_width(5); setc(cr, INK, 0.5-k*0.12); cr.stroke()
def ic_moon(cr, t):
    cr.arc(0, 0, 160, 0, 2*math.pi); stroke_fill(cr, hx('d8d2c2'))
    for (x, y, r_) in [(-60, -50, 30), (50, 30, 40), (-20, 80, 22), (70, -80, 18), (-100, 40, 16)]:
        cr.arc(x, y, r_, 0, 2*math.pi); stroke_fill(cr, hx('bdb4a0'), 4)
    cr.arc(0, 0, 160, 0.3*math.pi, 0.7*math.pi); cr.set_line_width(10); setc(cr, SAF_D); cr.stroke()
    p = 0.5+0.5*math.sin(t*3); cr.arc(10, 145, 10+6*p, 0, 2*math.pi); setc(cr, SAF_D); cr.fill()
def ic_lander(cr, t):
    cr.move_to(-200, 140); cr.curve_to(-60, 120, 60, 130, 200, 140); cr.line_to(200, 200); cr.line_to(-200, 200); cr.close_path(); setc(cr, hx('cfc8b6')); cr.fill()
    y = -60 + 60*ease(t*0.5)
    cr.save(); cr.translate(0, y)
    for d in (-1, 1): cr.move_to(d*50, 40); cr.line_to(d*95, 130); cr.move_to(d*110, 130); cr.line_to(d*80, 130)
    cr.set_line_width(7); setc(cr, INK); cr.stroke()
    rrect(cr, -75, -60, 150, 110, 10); stroke_fill(cr, hx('e0b04a'))
    cr.rectangle(-40, -110, 80, 50); stroke_fill(cr, IND_, 5)
    cr.restore()
def ic_rover(cr, t):
    cr.move_to(-200, 110); cr.line_to(200, 110); cr.set_line_width(6); setc(cr, INK, 0.5); cr.stroke()
    x = -40 + 60*math.sin(t*0.6)
    cr.save(); cr.translate(x, 0)
    rrect(cr, -110, -30, 220, 70, 10); stroke_fill(cr, hx('e0b04a'))
    cr.rectangle(-120, -80, 150, 36); stroke_fill(cr, IND_, 5)
    for k in range(3): cr.arc(-80+k*80, 70, 30, 0, 2*math.pi); stroke_fill(cr, hx('5a4a3a'), 5)
    cr.move_to(70, -30); cr.line_to(90, -110); cr.set_line_width(6); setc(cr, INK); cr.stroke(); cr.arc(90, -118, 14, 0, 2*math.pi); setc(cr, SAF); cr.fill()
    cr.restore()
def ic_sun(cr, t):
    for i in range(16):
        a = i*math.pi/8 + t*0.25; r1, r2 = 125, 185 if i % 2 else 165
        cr.move_to(math.cos(a)*r1, math.sin(a)*r1); cr.line_to(math.cos(a)*r2, math.sin(a)*r2); cr.set_line_width(9); setc(cr, SAF_D); cr.stroke()
    cr.arc(0, 0, 110, 0, 2*math.pi); stroke_fill(cr, hx('f2b33a'))
    a = t*0.8; cr.arc(220*math.cos(a)*0.0 + 150, -150, 16, 0, 2*math.pi); setc(cr, IND_); cr.fill()
def ic_ballot(cr, t):
    # paper sliding into a ballot box
    k = (t*0.6) % 1.0; y = -200 + 150*ease_io(min(k/0.7, 1))
    cr.save(); cr.rectangle(-200, -260, 400, 200); cr.clip()
    rrect(cr, -70, y, 140, 170, 8); stroke_fill(cr, PAPER_L, 6)
    cr.move_to(-40, y+40); cr.line_to(40, y+40); cr.move_to(-40, y+75); cr.line_to(20, y+75); cr.set_line_width(5); setc(cr, INK, 0.5); cr.stroke()
    cr.move_to(-25, y+120); cr.line_to(-5, y+140); cr.line_to(35, y+100); cr.set_line_width(8); setc(cr, ACC_D); cr.stroke()
    cr.restore()
    rrect(cr, -170, -70, 340, 230, 16); stroke_fill(cr, ACC)
    rrect(cr, -110, -82, 220, 24, 10); stroke_fill(cr, hx('5a3a22'))
    rrect(cr, -110, 10, 220, 90, 10); stroke_fill(cr, PAPER_L, 5)
    cr.arc(0, 55, 28, 0, 2*math.pi); setc(cr, INK, 0.75); cr.set_line_width(6); cr.stroke()
def ic_qr(cr, t):
    rrect(cr, -170, -170, 340, 340, 24); stroke_fill(cr, PAPER_L)
    rng = np.random.default_rng(11); n = 21; s = 260/n
    for i in range(n):
        for j in range(n):
            corner = (i < 7 and j < 7) or (i > 13 and j < 7) or (i < 7 and j > 13)
            if corner:
                ii, jj = i % 14 if i > 13 else i, j % 14 if j > 13 else j
                on = ii in (0, 6) or jj in (0, 6) or (2 <= ii <= 4 and 2 <= jj <= 4)
            else: on = rng.random() < 0.48
            if on: cr.rectangle(-130+i*s, -130+j*s, s+0.5, s+0.5)
    setc(cr, INK); cr.fill()
    y = -130 + (math.sin(t*2.5)*0.5+0.5)*260; cr.rectangle(-150, y-3, 300, 6); setc(cr, SAF, 0.9); cr.fill()
def ic_phone(cr, t):
    rrect(cr, -95, -180, 190, 360, 30); stroke_fill(cr, INK)
    rrect(cr, -80, -150, 160, 290, 12); setc(cr, PAPER_L); cr.fill()
    p = ease((t % 2.2)/1.0)
    cr.arc(0, -40, 50, -math.pi/2, -math.pi/2 + 2*math.pi*p); cr.set_line_width(10); setc(cr, TEAL); cr.stroke()
    if p > 0.95:
        cr.move_to(-22, -40); cr.line_to(-5, -22); cr.line_to(25, -60); cr.set_line_width(10); setc(cr, TEAL); cr.stroke()
    text_c(cr, "₹ 20", 0, 60, "Montserrat", 44, INK, True)
    rrect(cr, -60, 95, 120, 30, 15); setc(cr, SAF); cr.fill()
def ic_yoga(cr, t):
    br = 1 + 0.03*math.sin(t*1.6)
    cr.save(); cr.scale(br, br)
    cr.arc(0, -125, 30, 0, 2*math.pi); stroke_fill(cr, SAF)
    cr.move_to(0, -90); cr.line_to(0, 20); cr.set_line_width(14); setc(cr, INK); cr.stroke()
    cr.move_to(0, -60); cr.curve_to(-50, -30, -80, 0, -60, 40); cr.move_to(0, -60); cr.curve_to(50, -30, 80, 0, 60, 40); cr.set_line_width(11); cr.stroke()
    cr.move_to(-150, 80); cr.curve_to(-80, 20, -20, 30, 0, 40); cr.curve_to(20, 30, 80, 20, 150, 80); cr.curve_to(80, 110, -80, 110, -150, 80); stroke_fill(cr, IND_, 7, 0.85)
    cr.restore()
    for i in range(8):
        a = i*math.pi/4 - math.pi/2; cr.save(); cr.translate(0, 120); cr.rotate(a*0.0)
        cr.restore()
def ic_globe(cr, t):
    cr.arc(0, 0, 150, 0, 2*math.pi); stroke_fill(cr, hx('9fb7c4'))
    for i in range(-2, 3):
        cr.save(); cr.scale(abs(math.cos((i*0.55 + t*0.4) % math.pi))+0.04, 1); cr.arc(0, 0, 150, 0, 2*math.pi); cr.restore(); cr.set_line_width(3); setc(cr, INK, 0.5); cr.stroke()
    for y in (-90, -45, 0, 45, 90):
        r_ = math.sqrt(150**2 - y**2); cr.move_to(-r_, y); cr.line_to(r_, y); cr.set_line_width(3); setc(cr, INK, 0.5); cr.stroke()
    for side in (-1, 1):
        for k in range(8):
            a = math.pi/2 + side*(0.35 + k*0.22); x, y = math.cos(a)*190*side*-1, math.sin(a)*190
            cr.save(); cr.translate(side*abs(x), y); cr.rotate(side*(k*0.22)); cr.scale(0.5, 1); cr.arc(0, 0, 18, 0, 2*math.pi); cr.restore(); setc(cr, TEAL, 0.8); cr.fill()

def ic_rocket(cr, t):
    lift = -min(t*18, 60)
    for i in range(5):
        a = (t*3 + i*0.37) % 1
        cr.arc((i-2)*14, 150 + lift + a*90, 18*(1-a)+6, 0, 2*math.pi); setc(cr, hx('c9b28a'), 0.55*(1-a)); cr.fill()
    cr.save(); cr.translate(0, lift)
    cr.move_to(0, -190); cr.curve_to(45, -140, 45, -60, 40, 110); cr.line_to(-40, 110); cr.curve_to(-45, -60, -45, -140, 0, -190); cr.close_path()
    stroke_fill(cr, PAPER_L)
    cr.move_to(-30, -120); cr.line_to(30, -120); cr.set_line_width(6); setc(cr, ACC_D); cr.stroke()
    cr.arc(0, -60, 20, 0, 2*math.pi); stroke_fill(cr, hx('9fb7c4'), 5)
    for d in (-1, 1):
        cr.move_to(d*40, 40); cr.line_to(d*85, 125); cr.line_to(d*40, 110); cr.close_path(); stroke_fill(cr, ACC, 5)
    fl = 30 + 12*math.sin(t*25)
    cr.move_to(-26, 112); cr.line_to(0, 112 + fl + 30); cr.line_to(26, 112); cr.close_path(); stroke_fill(cr, SAF, 4)
    cr.restore()
def ic_bicycle(cr, t):
    rot = t*4
    for cx in (-110, 110):
        cr.arc(cx, 70, 75, 0, 2*math.pi); cr.set_line_width(9); setc(cr, INK); cr.stroke()
        for k in range(6):
            a = rot + k*math.pi/3; cr.move_to(cx, 70); cr.line_to(cx + 72*math.cos(a), 70 + 72*math.sin(a))
        cr.set_line_width(2.5); setc(cr, INK, 0.6); cr.stroke()
    cr.move_to(-110, 70); cr.line_to(-20, 70); cr.line_to(60, -30); cr.line_to(-55, -30); cr.close_path()
    cr.move_to(-20, 70); cr.line_to(-65, -55); cr.move_to(110, 70); cr.line_to(55, -75); cr.line_to(85, -90)
    cr.set_line_width(10); cr.set_line_cap(cairo.LINE_CAP_ROUND); setc(cr, ACC_D); cr.stroke()
    cr.move_to(-90, -58); cr.line_to(-40, -58); cr.set_line_width(14); setc(cr, INK); cr.stroke()
    rrect(cr, -45, -150, 120, 70, 10); stroke_fill(cr, hx('d9b884'), 6)
    cr.move_to(-45, -115); cr.line_to(75, -115); cr.set_line_width(3); setc(cr, INK, 0.5); cr.stroke()
def ic_wheel(cr, t):
    cr.save(); cr.rotate(t*0.25)
    cr.arc(0, 0, 175, 0, 2*math.pi); stroke_fill(cr, hx('c9a777'), 9)
    cr.arc(0, 0, 145, 0, 2*math.pi); cr.set_line_width(5); setc(cr, INK); cr.stroke()
    for k in range(8):
        a = k*math.pi/4; cr.move_to(30*math.cos(a), 30*math.sin(a)); cr.line_to(145*math.cos(a), 145*math.sin(a))
        cr.set_line_width(16 if k % 2 == 0 else 8); setc(cr, INK); cr.stroke()
    for k in range(16):
        a = k*math.pi/8 + math.pi/16; cr.arc(160*math.cos(a), 160*math.sin(a), 6, 0, 2*math.pi); setc(cr, ACC_D); cr.fill()
    cr.arc(0, 0, 32, 0, 2*math.pi); stroke_fill(cr, ACC, 6)
    cr.restore()
def ic_cave(cr, t):
    cr.move_to(-190, 160); cr.curve_to(-190, -60, -120, -170, 0, -170); cr.curve_to(120, -170, 190, -60, 190, 160); cr.close_path()
    stroke_fill(cr, hx('b8875a'))
    for x in (-110, 0, 110):
        cr.move_to(x-38, 150); cr.line_to(x-38, -10); cr.curve_to(x-38, -70, x+38, -70, x+38, -10); cr.line_to(x+38, 150); cr.close_path()
        stroke_fill(cr, hx('3a2a1e'), 6)
    a = ease(t*0.8)
    for x in (-110, 0, 110):
        cr.arc(x, 20, 16, 0, 2*math.pi); setc(cr, SAF, 0.85*a); cr.fill()
    cr.move_to(-190, 160); cr.line_to(190, 160); cr.set_line_width(8); setc(cr, INK); cr.stroke()
def ic_plant(cr, t):
    g = ease(t*0.7)
    rrect(cr, -80, 80, 160, 90, 12); stroke_fill(cr, hx('a5592e'))
    h = 60 + 150*g
    cr.move_to(0, 80); cr.curve_to(-10, 40, 10, 0, 0, 80 - h); cr.set_line_width(9); setc(cr, hx('2f7a45')); cr.stroke()
    for k in range(3):
        y = 60 - (k+1)*h/4; d = -1 if k % 2 else 1; s = g*(1 - k*0.15)
        cr.move_to(0, y); cr.curve_to(d*40*s, y-40*s, d*100*s, y-30*s, d*110*s, y-5*s); cr.curve_to(d*80*s, y+10*s, d*30*s, y+10*s, 0, y); cr.close_path()
        stroke_fill(cr, hx('5fae6e'), 5)
    for k in range(3):
        r = 40 + k*30 + (t*60 % 30)
        cr.arc(150, -60, r, -0.6, 0.6); cr.set_line_width(4); setc(cr, ACC, 0.6); cr.stroke()
def ic_diamond(cr, t):
    s = 1 + 0.03*math.sin(t*2)
    cr.save(); cr.scale(s, s)
    top, gird, tip = -110, -40, 170
    cr.move_to(-90, top); cr.line_to(90, top); cr.line_to(170, gird); cr.line_to(0, tip); cr.line_to(-170, gird); cr.close_path()
    stroke_fill(cr, hx('dfe9ee'), 8)
    cr.move_to(-170, gird); cr.line_to(170, gird)
    for x in (-90, 90): cr.move_to(x, top); cr.line_to(x*0.45, gird); cr.line_to(0, tip)
    cr.move_to(-45, gird); cr.line_to(0, top); cr.line_to(45, gird); cr.line_to(0, tip); cr.move_to(-45, gird); cr.line_to(0, tip)
    cr.set_line_width(4); setc(cr, INK, 0.7); cr.stroke()
    cr.move_to(-90, top); cr.line_to(-45, gird); cr.line_to(-170, gird); cr.close_path(); setc(cr, hx('9fc3d4'), 0.6); cr.fill()
    cr.restore()
    for k in range(4):
        a = (t*0.9 + k*0.25) % 1; x, y = [(-120, -150), (140, -120), (150, 60), (-140, 80)][k]
        r = 22*math.sin(a*math.pi)
        cr.move_to(x-r, y); cr.line_to(x+r, y); cr.move_to(x, y-r); cr.line_to(x, y+r); cr.set_line_width(5); setc(cr, ACC, 0.9); cr.stroke()
def ic_fort(cr, t):
    for k in range(3):
        y = 120 + k*22; ph = t*2 + k
        cr.move_to(-200, y)
        for i in range(9): cr.curve_to(-200 + i*50 + 12, y - 10*math.sin(ph), -200 + i*50 + 38, y + 10*math.sin(ph), -200 + (i+1)*50, y)
        cr.set_line_width(6); setc(cr, TEAL, 0.8 - k*0.2); cr.stroke()
    cr.move_to(-180, 110); cr.line_to(-180, -30)
    for i in range(9):
        x = -180 + i*40; cr.line_to(x, -60); cr.line_to(x+20, -60); cr.line_to(x+20, -30); cr.line_to(x+40, -30)
    cr.line_to(180, 110); cr.close_path(); stroke_fill(cr, hx('b8875a'))
    for bx in (-120, 120):
        cr.move_to(bx-45, 110); cr.line_to(bx-45, -80); cr.line_to(bx+45, -80); cr.line_to(bx+45, 110); cr.close_path(); stroke_fill(cr, hx('a5754a'))
    cr.move_to(-30, 110); cr.line_to(-30, 30); cr.curve_to(-30, -10, 30, -10, 30, 30); cr.line_to(30, 110); cr.close_path(); stroke_fill(cr, hx('3a2a1e'), 6)
    cr.move_to(0, -30); cr.line_to(0, -170); cr.set_line_width(6); setc(cr, INK); cr.stroke()
    w = 8*math.sin(t*4)
    cr.move_to(0, -170); cr.curve_to(40, -170 + w, 60, -150 - w, 95, -150); cr.line_to(0, -125); cr.close_path(); stroke_fill(cr, SAF, 4)
def ic_peak(cr, t):
    # snowy Himalayan peaks with a tricolour planted on the summit
    cr.move_to(-210, 150); cr.line_to(-90, -40); cr.line_to(10, 150); cr.close_path(); stroke_fill(cr, hx('a5754a'))
    cr.move_to(-120, 150); cr.line_to(30, -150); cr.line_to(200, 150); cr.close_path(); stroke_fill(cr, hx('b8875a'))
    cr.move_to(30, -150); cr.line_to(-14, -62); cr.line_to(8, -76); cr.line_to(28, -56); cr.line_to(50, -78); cr.line_to(74, -62); cr.close_path(); stroke_fill(cr, PAPER_L, 5)
    cr.move_to(-90, -40); cr.line_to(-118, 16); cr.line_to(-96, 6); cr.line_to(-72, 18); cr.close_path(); stroke_fill(cr, PAPER_L, 5)
    cr.move_to(30, -150); cr.line_to(30, -250); cr.set_line_width(6); setc(cr, INK); cr.stroke()
    w = 6*math.sin(t*4)
    for k, c in enumerate((SAF, PAPER_L, hx('2f7a3a'))):
        y = -248 + k*20; cr.move_to(32, y); cr.curve_to(60, y - w, 85, y + w, 112, y); cr.line_to(112, y + 20); cr.curve_to(85, y + 20 + w, 60, y + 20 - w, 32, y + 20); cr.close_path(); setc(cr, c); cr.fill()
    cr.rectangle(32, -248, 80, 60); cr.set_line_width(4); setc(cr, INK); cr.stroke()
def ic_gate(cr, t):
    # memorial arch (India Gate style): plinth, arch body with opening, cornice, shallow dome bowl, glowing flame
    cr.move_to(-190, 150); cr.line_to(190, 150); cr.line_to(190, 125); cr.line_to(-190, 125); cr.close_path(); stroke_fill(cr, hx('a5754a'))
    cr.move_to(-150, 125); cr.line_to(-150, -110); cr.line_to(150, -110); cr.line_to(150, 125); cr.close_path(); stroke_fill(cr, hx('c99a6a'))
    cr.move_to(-62, 125); cr.line_to(-62, -10); cr.curve_to(-62, -80, 62, -80, 62, -10); cr.line_to(62, 125); cr.close_path(); stroke_fill(cr, hx('3a2a1e'), 6)
    for y in (-110, -140): cr.move_to(-170, y); cr.line_to(170, y); cr.line_to(170, y-30); cr.line_to(-170, y-30); cr.close_path(); stroke_fill(cr, hx('b8875a'))
    cr.move_to(-70, -170); cr.curve_to(-60, -215, 60, -215, 70, -170); cr.close_path(); stroke_fill(cr, hx('a5754a'))
    for x in (-110, 110): cr.rectangle(x-14, -60, 28, 150); stroke_fill(cr, hx('b8875a'), 4)
    f = 1 + 0.12*math.sin(t*7)
    cr.move_to(-14, 125); cr.curve_to(-22, 95, -4, 85*f + 0, 0, 60 - 30*f); cr.curve_to(6, 85, 22, 95, 14, 125); cr.close_path(); stroke_fill(cr, SAF, 4)
def ic_sub(cr, t):
    for k in range(3):
        y = 70 + k*28; ph = t*2 + k
        cr.move_to(-210, y)
        for i in range(10): cr.curve_to(-210 + i*42 + 10, y - 9*math.sin(ph), -210 + i*42 + 32, y + 9*math.sin(ph), -210 + (i+1)*42, y)
        cr.set_line_width(6); setc(cr, TEAL, 0.8 - k*0.2); cr.stroke()
    cr.save(); cr.translate(0, 8*math.sin(t*1.5))
    cr.move_to(-190, 20); cr.curve_to(-190, -30, -120, -45, 0, -45); cr.curve_to(130, -45, 200, -25, 200, 15); cr.curve_to(200, 45, 130, 55, 0, 55); cr.curve_to(-120, 55, -190, 50, -190, 20); cr.close_path(); stroke_fill(cr, hx('6f7a78'))
    cr.move_to(-30, -45); cr.line_to(-20, -110); cr.line_to(55, -110); cr.line_to(70, -45); cr.close_path(); stroke_fill(cr, hx('5c6664'))
    cr.move_to(20, -110); cr.line_to(20, -165); cr.line_to(50, -165); cr.set_line_width(8); setc(cr, INK); cr.stroke()
    for x in (-110, -60, 90, 140): cr.arc(x, 5, 11, 0, 2*math.pi); stroke_fill(cr, hx('e8c77a'), 4)
    cr.move_to(-190, 10); cr.line_to(-225, -20); cr.line_to(-225, 40); cr.close_path(); stroke_fill(cr, hx('5c6664'))
    cr.restore()
def ic_tiffin(cr, t):
    b = 6*math.sin(t*3)
    cr.move_to(-40, -150 + b); cr.curve_to(-40, -220 + b, 40, -220 + b, 40, -150 + b); cr.set_line_width(12); setc(cr, INK); cr.stroke()
    cols = [ACC, hx('c9d3d8'), hx('c9d3d8'), hx('c9d3d8')]
    for k in range(4):
        y = -150 + k*75 + b
        rrect(cr, -110, y, 220, 70, 16); stroke_fill(cr, cols[k], 7)
        cr.move_to(-110, y + 35); cr.line_to(110, y + 35); cr.set_line_width(3); setc(cr, INK, 0.35); cr.stroke()
    cr.move_to(-125, -150 + b); cr.line_to(-125, 150 + b); cr.move_to(125, -150 + b); cr.line_to(125, 150 + b); cr.set_line_width(9); setc(cr, INK); cr.stroke()
    for i, (c, s) in enumerate([(SAF, 'B'), (TEAL, '9'), (IND_, 'E3')]):
        text_c(cr, s, -60 + i*60, -100 + b, "Montserrat", 34, c, True)
def ic_cane(cr, t):
    g = ease(t*0.7)
    for k, x in enumerate((-90, 0, 90)):
        h = (260 + k*20)*g
        cr.move_to(x, 170); cr.line_to(x, 170 - h); cr.set_line_width(22); setc(cr, hx('7da34f')); cr.stroke()
        for j in range(1, 6):
            y = 170 - j*55
            if 170 - y < h: cr.move_to(x-13, y); cr.line_to(x+13, y); cr.set_line_width(5); setc(cr, INK, 0.6); cr.stroke()
        if h > 200:
            cr.move_to(x, 170 - h); cr.curve_to(x+40, 140 - h, x+80, 150 - h, x+100, 175 - h); cr.set_line_width(8); setc(cr, hx('5fae6e')); cr.stroke()
    a = ease(t*0.6 - 0.6)
    for i in range(5):
        x, y = 130 + (i % 2)*35, 60 + i*24
        cr.save(); cr.translate(x, y); cr.rotate(0.6); cr.rectangle(-12*a, -12*a, 24*a, 24*a); cr.restore(); stroke_fill(cr, hx('f3e6c8'), 3)
def ic_train(cr, t):
    for k in range(3):
        a = (t*0.5 + k/3) % 1
        cr.arc(105 - 150*a, -165 - 75*a, 16 + 30*a, 0, 2*math.pi); setc(cr, INK, 0.28*(1-a)); cr.fill()
    cr.move_to(-215, 152); cr.line_to(215, 152); cr.set_line_width(10); setc(cr, INK, 0.8); cr.stroke()
    off = (t*60) % 43
    for i in range(10):
        x = -205 + i*43 - off + 21
        if -212 < x < 205: cr.move_to(x, 158); cr.line_to(x, 174); cr.set_line_width(9); setc(cr, INK, 0.5); cr.stroke()
    b = 2.5*math.sin(t*9)
    cr.move_to(85, -65+b); cr.line_to(92, -135+b); cr.line_to(76, -152+b); cr.line_to(134, -152+b); cr.line_to(118, -135+b); cr.line_to(125, -65+b); cr.close_path(); stroke_fill(cr, hx('4a3a30'))
    cr.move_to(0, -65+b); cr.curve_to(0, -110+b, 50, -110+b, 50, -65+b); cr.close_path(); stroke_fill(cr, SAF)
    rrect(cr, -60, -68+b, 240, 125, 26); stroke_fill(cr, ACC)
    for x in (10, 70, 130): cr.move_to(x, -66+b); cr.line_to(x, 55+b); cr.set_line_width(5); setc(cr, INK, 0.5); cr.stroke()
    cr.rectangle(-185, -120+b, 130, 178); stroke_fill(cr, ACC_D)
    rrect(cr, -160, -92+b, 78, 62, 8); stroke_fill(cr, PAPER_L, 6)
    cr.rectangle(-205, -146+b, 170, 26); stroke_fill(cr, hx('4a3a30'))
    cr.rectangle(-190, 56+b, 375, 26); stroke_fill(cr, hx('4a3a30'))
    cr.move_to(185, 70+b); cr.line_to(222, 142); cr.line_to(165, 142); cr.close_path(); stroke_fill(cr, SAF, 6)
    def wheel(x, y, r):
        cr.new_sub_path(); cr.arc(x, y, r, 0, 2*math.pi); stroke_fill(cr, PAPER_L)
        for i in range(6):
            a = t*3 + i*math.pi/3; cr.move_to(x, y); cr.line_to(x + r*math.cos(a), y + r*math.sin(a))
        cr.set_line_width(4); setc(cr, INK, 0.7); cr.stroke()
    wheel(-125, 94, 52); wheel(-5, 94, 52); wheel(88, 112, 34)
def ic_pen(cr, t):
    rrect(cr, -170, -190, 290, 370, 12); stroke_fill(cr, PAPER_L)
    rrect(cr, -152, -172, 254, 334, 8); cr.set_line_width(5); setc(cr, ACC, 0.85); cr.stroke()
    n = 6; prog = (t*0.45) % 1.25*n; tx, ty = -120, -120
    for i in range(n):
        f = min(max(prog - i, 0), 1)
        if f <= 0: break
        y = -120 + i*46; L = 190 if i != n-1 else 120
        cr.move_to(-120, y)
        for k in range(1, int(L*f/6)+1): cr.line_to(-120 + k*6, y + 6*math.sin(k*1.5))
        cr.set_line_width(5); setc(cr, INK, 0.75); cr.stroke(); tx, ty = -120 + L*f, y
    cr.save(); cr.translate(tx, ty); cr.rotate(0.62)
    cr.move_to(0, 0); cr.line_to(-18, -52); cr.line_to(-12, -78); cr.line_to(12, -78); cr.line_to(18, -52); cr.close_path(); stroke_fill(cr, hx('e0b34a'), 5)
    cr.move_to(0, -4); cr.line_to(0, -46); cr.set_line_width(3); setc(cr, INK, 0.8); cr.stroke()
    rrect(cr, -15, -238, 30, 162, 12); stroke_fill(cr, ACC_D, 6)
    cr.restore()
def ic_warship(cr, t):
    cr.save(); cr.rotate(0.02*math.sin(t*1.6)); cr.translate(0, 4*math.sin(t*1.6))
    cr.move_to(20, -60); cr.line_to(20, -175); cr.move_to(-8, -135); cr.line_to(48, -135); cr.move_to(2, -158); cr.line_to(38, -158); cr.set_line_width(8); setc(cr, INK); cr.stroke()
    a = t*1.8; cr.move_to(20 - 34*math.cos(a), -178); cr.line_to(20 + 34*math.cos(a), -178); cr.set_line_width(11); setc(cr, ACC_D); cr.stroke()
    cr.move_to(-30, 30); cr.line_to(-30, -20); cr.line_to(0, -20); cr.line_to(0, -62); cr.line_to(62, -62); cr.line_to(76, -20); cr.line_to(104, 30); cr.close_path(); stroke_fill(cr, hx('c9d3d8'))
    for x in (12, 36): cr.rectangle(x, -50, 16, 18); stroke_fill(cr, hx('9fc3d4'), 4)
    for x in (-165, -100):
        cr.save(); cr.translate(x, 22); cr.rotate(-0.3); rrect(cr, -8, -42, 92, 34, 10); stroke_fill(cr, ACC, 6); cr.restore()
    cr.move_to(-205, 28); cr.line_to(225, 18); cr.line_to(165, 105); cr.line_to(-185, 105); cr.close_path(); stroke_fill(cr, hx('7f8f99'))
    cr.move_to(-196, 68); cr.line_to(190, 68); cr.set_line_width(4); setc(cr, INK, 0.4); cr.stroke()
    cr.restore()
    for k in range(3):
        y = 112 + k*22; ph = t*2 + k
        cr.move_to(-220, y)
        for i in range(9): cr.curve_to(-220 + i*49 + 12, y - 10*math.sin(ph), -220 + i*49 + 37, y + 10*math.sin(ph), -220 + (i+1)*49, y)
        cr.set_line_width(6); setc(cr, TEAL, 0.8 - k*0.2); cr.stroke()
def ic_nucleus(cr, t):
    for k in range(3):
        cr.save(); cr.rotate(k*math.pi/3 + t*0.15); cr.save(); cr.scale(1, 0.36); cr.new_sub_path(); cr.arc(0, 0, 185, 0, 2*math.pi); cr.restore()
        cr.set_line_width(6); setc(cr, IND_, 0.85); cr.stroke()
        a = t*2 + k*2.1; cr.new_sub_path(); cr.arc(185*math.cos(a), 185*0.36*math.sin(a), 15, 0, 2*math.pi); stroke_fill(cr, ACC, 5); cr.restore()
    for i in range(7):
        a = i*math.pi/3; r = 0 if i == 6 else 30
        cr.new_sub_path(); cr.arc(r*math.cos(a), r*math.sin(a), 22, 0, 2*math.pi); stroke_fill(cr, SAF if i % 2 else PAPER_L, 5)
ICONS = {k[3:]: v for k, v in globals().items() if k.startswith('ic_')}

class IconScene:
    def __init__(self, sc, dur): self.sc, self.dur = sc, dur
    def draw(self, cr, t):
        w, h = PANEL[2], PANEL[3]; cx, cy = w/2, 395
        motes(cr, t, w, h, ease(t/0.6))
        sunburst(cr, cx, cy, 470, t, ease(t/0.6))
        cr.arc(cx, cy, 270 + 8*math.sin(t*1.5), 0, 2*math.pi); setc(cr, ACC, 0.10*ease(t/0.5)); cr.fill()
        ring(cr, cx, cy, 300, t, ease(t/0.5))
        p = back(t/0.5); cr.save(); cr.translate(cx, cy + 6*math.sin(t*1.3)); cr.scale(max(p, 0.01)*1.05, max(p, 0.01)*1.05)
        ICONS[self.sc['icon']](cr, t); cr.restore()
        a = ease((t-0.2)/0.4)
        text_c(cr, self.sc['head'], cx, 780 + 20*(1-a), "Cardo", 70, INK, True, maxw=900, alpha=a)
        a2 = ease((t-0.4)/0.4)
        text_c(cr, self.sc['sub'], cx, 860 + 20*(1-a2), "Montserrat", 38, ACC_D, True, maxw=880, alpha=a2)

NUM = re.compile(r'\d[\d,]*(?:\.\d+)?')
class BigScene:
    def __init__(self, sc, dur): self.sc, self.dur = sc, dur
    def draw(self, cr, t):
        w, h = PANEL[2], PANEL[3]; cx, cy = w/2, 420
        motes(cr, t, w, h, ease(t/0.6))
        sunburst(cr, cx, cy, 500, t, ease(t/0.6), n=32)
        ring(cr, cx, cy, 330, t, ease(t/0.5))
        burst(cr, cx, cy, t - (1.4 if self.sc.get('count') is not None else 0.35))
        s = self.sc['text']; c = self.sc.get('count')
        if c is not None:
            m = NUM.search(s); num = m.group(0); dec = len(num.split('.')[1]) if '.' in num else 0
            v = c*ease((t-0.1)/1.3); fs = f"{v:,.{dec}f}" if ',' in num else f"{v:.{dec}f}"
            s = s[:m.start()] + fs + s[m.end():]
        p = back(t/0.45); size = (150 if self.sc.get('small') else 250)*max(p, 0.01)
        text_c(cr, s, cx+8, cy+10, "Anton", size, ACC, maxw=860)
        text_c(cr, s, cx, cy, "Anton", size, IND_, maxw=860, stroke=PAPER_L, sw=6)
        a = ease((t-0.3)/0.4)
        for i, ln in enumerate(wrap(cr, self.sc['sub'], "Montserrat", 40, True, 860)[:2]):
            text_c(cr, ln, cx, 820 + i*54 + 20*(1-a), "Montserrat", 40, INK, True, alpha=a)

class BarsScene:
    def __init__(self, sc, dur): self.sc, self.dur = sc, dur
    def draw(self, cr, t):
        w, h = PANEL[2], PANEL[3]; a = ease(t/0.4)
        text_c(cr, self.sc['head'], w/2, 120, "Cardo", 54, INK, True, maxw=900, alpha=a)
        items = self.sc['items']; mx = max(v for _, v in items); n = len(items)
        bh = 120; gap = (h - 300 - n*bh)/(n+1)
        for i, (lab, v) in enumerate(items):
            y = 230 + gap + i*(bh+gap); p = ease((t-0.3-i*0.25)/1.2)
            font(cr, "Montserrat", 40, True); setc(cr, INK, a); cr.move_to(60, y-14); cr.show_text(lab)
            bw = (w-260)*v/mx*p
            rrect(cr, 60, y, w-260, bh-30, 14); setc(cr, INK, 0.08); cr.fill()
            if bw > 2:
                rrect(cr, 60, y, max(bw, 30), bh-30, 14); setc(cr, ACC if i == 0 else IND_, 0.92); cr.fill_preserve(); cr.set_line_width(4); setc(cr, INK, 0.8); cr.stroke()
            unit = self.sc.get('unit', '%'); dec = self.sc.get('dec', 0) if v != int(v) or self.sc.get('dec', 0) > 1 else 0; lbl = f"{v*p:,.{dec}f}{unit}"
            fs = 70 if len(lbl) <= 4 else 56
            text_c(cr, lbl, min(60+max(bw, 30)+90, w-150), y+(bh-30)/2, "Anton", fs, INK, alpha=min(1, p*3), stroke=PAPER_L, sw=5)
        src = self.sc.get('source', 'Angus Maddison')
        if src: text_c(cr, f"Source: {src}", w/2, h-50, "Montserrat", 26, INK, alpha=0.55*a)

class TimelineScene:
    """{"t":"timeline","head":"...","items":[["499","Aryabhatiya"],["1975","Satellite"]],"hi":1}"""
    def __init__(self, sc, dur): self.sc, self.dur = sc, dur
    def draw(self, cr, t):
        w, h = PANEL[2], PANEL[3]; a = ease(t/0.4)
        motes(cr, t, w, h, a)
        text_c(cr, self.sc['head'], w/2, 110, "Cardo", 64, INK, True, maxw=900, alpha=a)
        items = self.sc['items']; n = len(items); x0, x1 = 80, w-80; y = 520
        step = (len(items) and 1.6/max(n,1)) or 0.5
        lp = ease((t-0.2)/(0.4+step*n))
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(x0, y); cr.line_to(x1, y); cr.set_line_width(10); setc(cr, INK, 0.12); cr.stroke()
        cr.move_to(x0, y); cr.line_to(x0+(x1-x0)*lp, y); cr.set_line_width(10); setc(cr, ACC_D); cr.stroke()
        hi = self.sc.get('hi', n-1)
        for i, (yr, lab) in enumerate(items):
            x = x0 + (x1-x0)*(i+0.5)/n; p = (t - 0.3 - i*step)/0.5
            if p <= 0: continue
            q = ease(p); rr = (26 if i == hi else 18)*back(min(p, 1))
            if i == hi:
                rp = (t % 1.2)/1.2; cr.arc(x, y, rr+40*rp, 0, 2*math.pi); cr.set_line_width(4); setc(cr, ACC, 0.6*(1-rp)); cr.stroke()
            cr.arc(x, y, rr, 0, 2*math.pi); setc(cr, ACC if i == hi else IND_, q); cr.fill_preserve(); cr.set_line_width(5); setc(cr, PAPER_L, q); cr.stroke()
            up = (i % 2 == 0)
            yy = y - 290 if up else y + 100
            cr.move_to(x, y + (-rr if up else rr)); cr.line_to(x, y - 70 if up else y + 70); cr.set_line_width(3); setc(cr, INK, 0.4*q); cr.stroke()
            text_c(cr, yr, x, yy + 15*(1-q), "Anton", 84 if i == hi else 70, ACC_D if i == hi else INK, alpha=q, maxw=(x1-x0)/n+40)
            for k, ln in enumerate(wrap(cr, lab, "Montserrat", 32, True, (x1-x0)/n + 40)[:3]):
                text_c(cr, ln, x, yy + 78 + k*40, "Montserrat", 32, INK, True, alpha=q*0.9)

INDIA_RINGS = [r for c in WORLD['countries'] if c['a3'] == 'IND' for r in c['rings']]

class EndScene:
    def __init__(self, sc, dur): self.sc, self.dur = sc, dur
    def draw(self, cr, t):
        w, h = PANEL[2], PANEL[3]; cx, cy = w/2, 390
        ring(cr, cx, cy, 300, t, ease(t/0.5))
        pj = MapProj([67, 98, 6, 37], 440, 440); p = back(t/0.6)
        cr.save(); cr.translate(cx-220*p, cy-220*p); cr.scale(p, p)
        for ring_ in INDIA_RINGS:
            for i, (lo, la) in enumerate(ring_):
                x, y = pj(lo, la); (cr.move_to if i == 0 else cr.line_to)(x, y)
            cr.close_path()
        setc(cr, SAF, 0.9); cr.fill_preserve(); cr.set_line_width(5); setc(cr, INK); cr.stroke(); cr.restore()
        a = ease((t-0.25)/0.4)
        text_c(cr, "Chronicles of Bharat", cx, 790, "Cardo", 80, INK, True, maxw=920, alpha=a)
        a2 = ease((t-0.45)/0.4)
        rrect(cr, cx-230, 845, 460, 76, 38); setc(cr, SAF_D, a2); cr.fill()
        text_c(cr, "FOLLOW FOR MORE", cx, 883, "Montserrat", 36, PAPER_L, True, alpha=a2)

class ClipScene:
    """{"t":"clip","clip":"name"}: pre-rendered 3D frames in clips/<name>/NNNN.jpg (1000x940 aspect), stretched over the scene."""
    def __init__(self, sc, dur):
        self.dur = dur + 0.3; d = os.path.join(ROOT, 'clips', sc['clip']); self.files = sorted(os.path.join(d, f) for f in os.listdir(d)) if os.path.isdir(d) else []
        self.last = (None, None)
    def draw(self, cr, t):
        if not self.files: setc(cr, INK); cr.paint(); return
        i = min(len(self.files)-1, max(0, int(t/self.dur*len(self.files))))
        if self.last[0] != i:
            from PIL import Image
            a = np.asarray(Image.open(self.files[i]).convert('RGB').resize((PANEL[2], PANEL[3]), Image.LANCZOS)); b = np.full((PANEL[3], PANEL[2], 4), 255, np.uint8); b[..., :3] = a[..., ::-1]
            self.buf = b.copy(); self.last = (i, cairo.ImageSurface.create_for_data(self.buf, cairo.FORMAT_ARGB32, PANEL[2], PANEL[3]))
        cr.set_source_surface(self.last[1], 0, 0); cr.paint()

KINDS = {'clip': ClipScene, 'map': MapScene, 'icon': IconScene, 'big': BigScene, 'bars': BarsScene, 'end': EndScene, 'timeline': TimelineScene}

# ---------- text & voice ----------
TOK = re.compile(r'\{([^|}]*)\|([^}]*)\}|(\S+)')
def parse(line):
    words = []
    for m in TOK.finditer(line):
        if m.group(3) is not None:
            raw = m.group(3); words.append((raw, raw))
        else:
            disp, spk = m.group(1), m.group(2)
            # attach trailing punctuation that follows the brace directly
            words.append((disp, spk))
    # merge punctuation-only tokens and handle "}," cases
    fixed = []
    for d, s in words:
        if fixed and re.fullmatch(r'[,.;:!?]+', d): fixed[-1] = (fixed[-1][0]+d, fixed[-1][1]+d); continue
        fixed.append((d, s))
    return fixed

def spoken_text(line): return re.sub(r'\{([^|}]*)\|([^}]*)\}', r'\2', line)

def syl(w):
    w = re.sub(r'[^a-z]', '', w.lower());
    if not w: return 1
    n = len(re.findall(r'[aeiouy]+', w));
    if w.endswith('e') and n > 1: n -= 1
    return max(1, n)

_K = None
def tts(text):
    global _K
    key = hashlib.md5(("fenrir-us-indlex2|"+text).encode()).hexdigest()
    p = f"{CACHE}/{key}.wav"
    if not os.path.exists(p):
        if _K is None:
            from kokoro_onnx import Kokoro
            _K = Kokoro(os.path.join(ROOT,"models","kokoro-v1.0.onnx"), os.path.join(ROOT,"models","voices-v1.0.bin"))
        from indvoice import to_phonemes
        ph = to_phonemes(_K.tokenizer, text, accent=False)
        s, sr = _K.create(ph, voice="am_fenrir", speed=1.0, is_phonemes=True); sf.write(p, s, sr)
    a, sr = sf.read(p); return a.astype(np.float32), sr

def trim(a, sr, thr=0.012):
    env = np.convolve(np.abs(a), np.ones(int(sr*0.01))/int(sr*0.01), 'same'); idx = np.where(env > thr*np.abs(a).max()/0.3)[0]
    if len(idx) == 0: return a
    s = max(0, idx[0]-int(0.02*sr)); e = min(len(a), idx[-1]+int(0.06*sr)); return a[s:e]

def pauses(a, sr):
    hop = int(sr*0.01); fr = np.sqrt(np.convolve(a**2, np.ones(hop)/hop, 'same')[::hop]); thr = 0.06*fr.max()
    sil = fr < thr; out = []; i = 0
    while i < len(sil):
        if sil[i]:
            j = i
            while j < len(sil) and sil[j]: j += 1
            if (j-i) >= 12 and i > 5 and j < len(sil)-5: out.append(((i+j)/2)*0.01)
            i = j
        else: i += 1
    return out

def word_times(words, dur, ps):
    weights = [syl(s)*1.0 + 0.3 for _, s in words]
    breaks = [i for i, (d, _) in enumerate(words[:-1]) if re.search(r'[,.;:!?]$', d)]
    segs = []
    if breaks and len(ps) == len(breaks):
        bounds = [0.0] + ps + [dur]; idx = [0] + [b+1 for b in breaks] + [len(words)]
        for k in range(len(idx)-1): segs.append((idx[k], idx[k+1], bounds[k] + (0.05 if k else 0), bounds[k+1] - (0.05 if k < len(idx)-2 else 0)))
    else:
        segs.append((0, len(words), 0.0, dur))
    times = [None]*len(words)
    for a_, b_, t0, t1 in segs:
        tot = sum(weights[a_:b_]); c = t0
        for i in range(a_, b_):
            d = (t1-t0)*weights[i]/tot; times[i] = (c, c+d); c += d
    return times

def chunks(words, times):
    out = []; cur = []
    for i, (d, _) in enumerate(words):
        cur.append(i); txt = ' '.join(words[j][0] for j in cur)
        end = bool(re.search(r'[,.;:!?]$', d))
        if len(cur) >= 3 or len(txt) >= 15 or end: out.append(cur); cur = []
    if cur: out.append(cur)
    return out

# ---------- audio beds ----------
SR = 48000
def tanpura(dur):
    cyc = 3.6; n = int(cyc*SR); t = np.arange(int(SR*4.2))/SR; loop = np.zeros(n + len(t))
    def pluck(f0, amp):
        y = np.zeros_like(t)
        for k in range(1, 26):
            dec = 0.55 + 0.07*k; a = amp*(1/k**0.85)*np.exp(-t*dec)
            y += a*(np.sin(2*np.pi*f0*k*t) + 0.5*np.sin(2*np.pi*(f0*k+0.35)*t))
        att = np.minimum(t/0.012, 1); return y*att
    sa = 146.83; notes = [(sa*2/3, 1.0), (sa, 0.9), (sa, 0.9), (sa/2, 1.1)]
    for i, (f, a) in enumerate(notes):
        s = int(i*cyc/4*SR); loop[s:s+len(t)] += pluck(f, a)
    loop = loop[:n] + np.pad(loop[n:], (0, max(0, n-len(loop[n:]))))[:n]
    reps = int(np.ceil(dur*SR/n)) + 1; y = np.tile(loop, reps)[:int(dur*SR)]
    y += 0.25*np.sin(2*np.pi*sa/2*np.arange(len(y))/SR)*(0.6+0.4*np.sin(2*np.pi*0.07*np.arange(len(y))/SR))
    y = y/np.abs(y).max(); fade = np.minimum(1, np.arange(len(y))/(SR*1.5)); fade = np.minimum(fade, (len(y)-np.arange(len(y)))/(SR*2.0))
    return (y*fade).astype(np.float32)

def whoosh():
    n = int(0.45*SR); rng = np.random.default_rng(5); x = rng.standard_normal(n)
    from scipy.signal import butter, sosfilt
    out = np.zeros(n); seg = 512
    for i in range(0, n, seg):
        f = 400 + 3500*math.sin(math.pi*i/n); sos = butter(2, [max(f*0.6, 60), min(f*1.4, 20000)], 'bandpass', fs=SR, output='sos')
        out[i:i+seg] = sosfilt(sos, x[i:i+seg])
    env = np.sin(np.pi*np.arange(n)/n)**2; out = out*env; return (out/np.abs(out).max()).astype(np.float32)

MUSIC_DEFAULT = None
MUSIC_DIR = os.path.join(ROOT, "assets", "music")
def music_bed(name, N, voice, moff=None):
    if not name: return np.zeros(N, np.float32)
    p = f"{CACHE}/bed_{name}.wav"
    if not os.path.exists(p):
        subprocess.run(["ffmpeg","-loglevel","error","-y","-i",f"{MUSIC_DIR}/{name}","-ac","1","-ar",str(SR),"-af","highpass=f=60,lowpass=f=8000,loudnorm=I=-18:TP=-2",p], check=True)
    m, _ = sf.read(p); m = m.astype(np.float32)
    off = int((moff if moff is not None else 4) * SR) % max(1, len(m) - N) if len(m) > N else 0; m = m[off:]
    if len(m) < N: m = np.tile(m, int(np.ceil(N/len(m))))
    m = m[:N]
    env = np.convolve(np.abs(voice), np.ones(int(SR*0.3))/(SR*0.3), 'same'); env = np.clip(env/ (env.max()+1e-9) * 4, 0, 1)
    gain = 0.30 - 0.14*env
    fi, fo = int(1.0*SR), int(2.0*SR); f = np.ones(N, np.float32); f[:fi] = np.linspace(0,1,fi); f[-fo:] = np.linspace(1,0,fo)
    return (m*gain*f).astype(np.float32)

# ---------- build ----------
def build(reel):
    rid = reel['id']; scenes = []; t = 0.3; GAP = 0.3
    set_theme(reel); apply_era(reel)
    voice = []
    for i, (line, sc) in enumerate(reel['scenes']):
        a, sr = tts(spoken_text(line)); a = trim(a, sr); a48 = resample_poly(a, 2, 1).astype(np.float32) if sr == 24000 else a
        dur = len(a)/sr; words = parse(line); tm = word_times(words, dur, pauses(a, sr))
        scenes.append(dict(line=line, sc=sc, start=t, vdur=dur, words=words, times=[(t+x, t+y) for x, y in tm]))
        voice.append((t, a48)); t += dur + GAP
    total = t + 1.4
    for i, s in enumerate(scenes):
        s['vstart'] = 0.0 if i == 0 else s['start'] - 0.12
        s['vend'] = scenes[i+1]['start'] - 0.12 if i+1 < len(scenes) else total
        s['obj'] = KINDS[s['sc']['t']](s['sc'], s['vend'] - s['vstart'])
        s['idx'] = i
        TR = ['iris', 'wipe', 'slide', 'zoom', 'fade']
        seed = sum(map(ord, rid))
        s['tr'] = s['sc'].get('tr') or TR[(seed + i) % len(TR)]
    # audio
    N = int(total*SR)+SR; mix = np.zeros(N, np.float32); v = np.zeros(N, np.float32)
    for st, a in voice: s0 = int(st*SR); v[s0:s0+len(a)] += a
    v = v/ (np.abs(v).max()+1e-6) * 0.9
    mix += v + music_bed(reel.get('music', MUSIC_DEFAULT), N, v, reel.get('moff'))
    wh = whoosh()
    for s in scenes[1:]:
        s0 = int((s['vstart']-0.15)*SR); mix[s0:s0+len(wh)] += 0.035*wh
    mix = mix[:int(total*SR)]
    wav = f"{CACHE}/{rid}_mix.wav"; sf.write(wav, mix, SR)
    return scenes, total, wav

def render(reel, preview_times=None):
    scenes, total, wav = build(reel); rid = reel['id']
    bg = parchment(); nfr = int(total*FPS)
    # header pre-render
    hdr = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, 400); hc = cairo.Context(hdr)
    text_c(hc, "CHRONICLES  OF  BHARAT", W/2, 236, "Montserrat", 28, SAF_D, True)
    hc.move_to(W/2-300, 236); hc.line_to(W/2-200, 236); hc.move_to(W/2+200, 236); hc.line_to(W/2+300, 236); hc.set_line_width(3); setc(hc, SAF_D); hc.stroke()
    lines = wrap(hc, reel['title'], "Cardo", 64, True, 920)
    if len(lines) == 1: text_c(hc, lines[0], W/2, 302, "Cardo", 64, INK, True)
    else:
        lines = wrap(hc, reel['title'], "Cardo", 50, True, 900)
        for i, ln in enumerate(lines[:2]): text_c(hc, ln, W/2, 292 + i*56, "Cardo", 50, INK, True)
    pan = cairo.ImageSurface(cairo.FORMAT_ARGB32, PANEL[2], PANEL[3]); frame = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    out = f"{OUT}/{rid}.mp4"
    if preview_times is None:
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-i", wav, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                               "-pix_fmt", "yuv420p", "-g", "60", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out],
                              stdin=subprocess.PIPE)
    frames = range(nfr) if preview_times is None else [int(x*FPS) for x in preview_times]
    caps = []
    for s in scenes:
        for ch in chunks(s['words'], s['times']):
            st = s['times'][ch[0]][0]; caps.append((st, ch, s))
    for k, (st, ch, s) in enumerate(caps):
        nxt = caps[k+1][0] if k+1 < len(caps) else total
        end_ = s['times'][ch[-1]][1] + 0.25
        caps[k] = (st, min(nxt, end_) if nxt - end_ < 0.4 else end_, ch, s)
    for fi in frames:
        t = fi/FPS; cr = cairo.Context(frame); cr.set_source_surface(bg, 0, 0); cr.paint()
        cr.set_source_surface(hdr, 0, 0); cr.paint()
        # plate
        x0, y0, pw, ph = PANEL
        rrect(cr, x0-10, y0-10, pw+20, ph+20, 26); setc(cr, INK, 0.18); cr.set_line_width(2); cr.stroke()
        active = [s for s in scenes if s['vstart'] - 0.001 <= t < s['vend'] + 0.3]
        rrect(cr, x0, y0, pw, ph, 20); cr.save(); cr.clip()
        setc(cr, PAPER_L, 0.55); cr.paint()
        for s in active:
            if t < s['vstart'] or t > s['vend'] + 0.3: continue
            alpha = 1.0
            if t > s['vend']: alpha = 1 - (t - s['vend'])/0.3
            pc = cairo.Context(pan); pc.set_operator(cairo.OPERATOR_CLEAR); pc.paint(); pc.set_operator(cairo.OPERATOR_OVER)
            s['obj'].draw(pc, t - s['vstart'])
            q = (t - s['vstart'])/0.5; tr = s.get('tr', 'fade')
            if s['idx'] > 0 and 0 <= q < 1 and t <= s['vend']:
                e_ = ease(q); cr.save()
                if tr == 'iris':
                    cr.arc(x0+pw/2, y0+ph/2, 40 + e_*math.hypot(pw, ph)/2, 0, 2*math.pi); cr.clip()
                    cr.set_source_surface(pan, x0, y0); cr.paint()
                    cr.arc(x0+pw/2, y0+ph/2, 40 + e_*math.hypot(pw, ph)/2, 0, 2*math.pi); cr.set_line_width(14); setc(cr, ACC, 0.9*(1-e_)); cr.stroke()
                elif tr == 'wipe':
                    cr.rectangle(x0, y0, pw*e_, ph); cr.clip(); cr.set_source_surface(pan, x0, y0); cr.paint(); cr.reset_clip()
                    cr.rectangle(x0+pw*e_-14, y0, 28, ph); setc(cr, ACC, 0.95*(1-e_*0.6)); cr.fill()
                elif tr == 'slide':
                    cr.set_source_surface(pan, x0, y0 + (1-e_)*160); cr.paint_with_alpha(e_)
                elif tr == 'zoom':
                    zz = 0.82 + 0.18*e_; cr.translate(x0+pw/2, y0+ph/2); cr.scale(zz, zz); cr.translate(-pw/2, -ph/2)
                    cr.set_source_surface(pan, 0, 0); cr.paint_with_alpha(e_)
                else:
                    cr.set_source_surface(pan, x0, y0); cr.paint_with_alpha(e_)
                cr.restore(); continue
            cr.set_source_surface(pan, x0, y0); cr.paint_with_alpha(max(0, min(1, alpha)))
        cr.restore()
        rrect(cr, x0, y0, pw, ph, 20); cr.set_line_width(5); setc(cr, INK, 0.85); cr.stroke()
        rrect(cr, x0+12, y0+12, pw-24, ph-24, 12); cr.set_line_width(1.5); setc(cr, INK, 0.35); cr.stroke()
        # captions
        for st, en, ch, s in caps:
            if st <= t < en:
                p = min(1, (t-st)/0.12); sc_ = 0.9 + 0.1*back(p)
                words = [s['words'][j][0] for j in ch]; cur = None
                for j in ch:
                    if s['times'][j][0] <= t: cur = j
                disp = [re.sub(r'[,.;:]+$', '', w_).upper() for w_ in words]
                font(cr, "Anton", 96); spw = cr.text_extents(" ").x_advance
                wd = [cr.text_extents(d).x_advance for d in disp]; tot = sum(wd) + spw*(len(wd)-1)
                fsz = 96 * min(1, 860/max(tot, 1)) * sc_; font(cr, "Anton", fsz)
                wd = [cr.text_extents(d).x_advance for d in disp]; spw = cr.text_extents(" ").x_advance; tot = sum(wd) + spw*(len(wd)-1)
                x = W/2 - tot/2
                for d, wv, j in zip(disp, wd, ch):
                    e = cr.text_extents(d); y = CAP_Y - (e.y_bearing + e.height/2) if d.strip() else CAP_Y
                    fe = cr.font_extents(); y = CAP_Y + (fe[0]-fe[1])/2
                    cr.move_to(x, y); cr.text_path(d); cr.set_line_join(cairo.LINE_JOIN_ROUND)
                    cr.set_line_width(14); setc(cr, INK); cr.stroke_preserve()
                    setc(cr, ACC if j == cur else PAPER_L); cr.fill(); x += wv + spw
                break
        # progress
        cr.rectangle(80, 1640, W-160, 8); setc(cr, INK, 0.15); cr.fill()
        cr.rectangle(80, 1640, (W-160)*t/total, 8); setc(cr, ACC_D); cr.fill()
        frame.flush()
        if preview_times is None: ff.stdin.write(bytes(frame.get_data()))
        else: frame.write_to_png(f"{OUT}/prev_{rid}_{t:05.2f}.png")
    if preview_times is None:
        ff.stdin.close(); ff.wait()
    return out, total

def load_batch(path):
    import importlib.util
    spec = importlib.util.spec_from_file_location("batch", path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.REELS

if __name__ == "__main__":
    # python3 pipeline/render.py batches/batchNN.py [id1,id2] [preview_t1,preview_t2]
    REELS = load_batch(sys.argv[1])
    ids = sys.argv[2].split(',') if len(sys.argv) > 2 and sys.argv[2] != 'all' else [r['id'] for r in REELS]
    prev = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
    for r in REELS:
        if r['id'] in ids:
            o, tot = render(r, prev); print(r['id'], round(tot, 1), o, flush=True)
