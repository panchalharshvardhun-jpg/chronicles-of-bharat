"""3D clips for reels (Blender, module bpy). Usage: python3 pipeline/clips3d.py <shot> <frames_dir> [frame,frame]
Shots: vasco_sea vasco_calicut (da Gama) xz_route xz_india (Xuanzang) | kargil_map kargil_tiger (Kargil relief) | bose_sea1 bose_sea2 (Netaji's submarines) wwi_map (Indian Army WWI) calico_map (EIC cotton ships) | pepper_fleet pepper_coast temple_map ww2_map jhansi_map maurya_map (living map) | temple_fly temple_rise (Big Temple) | taj_fly taj_rise (Taj Mahal) | pepper_jar.
New shots: add a duration to DUR and a camera/route branch. Then smooth to 30 fps with the ffmpeg line in RUNBOOK.md."""
import bpy,math,random,sys,time,pickle,os
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
random.seed(5);var=sys.argv[1];outd=sys.argv[2]
FPS3=int(os.environ.get("FPS3","12"));DUR=dict(pepper_fleet=6.92,pepper_coast=5.01,pepper_jar=7.77,temple_fly=5.58,temple_map=3.13,temple_rise=6.22,taj_fly=6.97,taj_rise=5.51,ww2_map=5.13,jhansi_map=8.5,maurya_map=7.4,bose_sea1=6.1,bose_sea2=7.0,wwi_map=7.2,calico_map=6.8,wwi_flanders=7.67,calico_india=6.51,vasco_sea=6.93,vasco_calicut=6.69,xz_route=6.6,xz_india=6.36,kargil_map=5.44,kargil_tiger=7.25)[var];N=int(DUR*FPS3)+1
J=('bose_sea1','bose_sea2','wwi_map','calico_map','wwi_flanders','calico_india','vasco_sea','vasco_calicut','xz_route','xz_india')
which='map' if var in('pepper_fleet','pepper_coast','temple_map','ww2_map','jhansi_map','maurya_map')+J else 'peaks' if 'kargil' in var else 'temple' if 'temple' in var else 'taj' if 'taj' in var else 'jar'
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;L=S.collection.objects.link
def mat(n,c,c2=None,scale=3,bump=.3,rough=.6,metal=0,em=0,dist=.05):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if em:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=em
    if c2:
        g=t.nodes.new('ShaderNodeNewGeometry');no=t.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=scale;no.inputs['Detail'].default_value=8;r=t.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.35;r.color_ramp.elements[1].position=.68
        r.color_ramp.elements[0].color=(*c2,1);r.color_ramp.elements[1].color=(*c,1);t.links.new(g.outputs['Position'],no.inputs['Vector']);t.links.new(no.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],b.inputs['Base Color'])
        u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=dist;t.links.new(no.outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],b.inputs['Normal'])
    return m
def fin(o,m,par=None,sm=False):
    o.data.materials.append(m)
    if sm:
        for p in o.data.polygons:p.use_smooth=True
    if par:o.parent=par
    return o
def box(loc,sc,m,bev=.02,par=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc,rotation=rot);o=bpy.context.object;o.scale=[s/2 for s in sc];bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bev:d=o.modifiers.new('b','BEVEL');d.width=bev;d.segments=2
    return fin(o,m,par)
def ball(loc,sc,m,par=None,seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,location=loc);o=bpy.context.object;o.scale=sc;return fin(o,m,par,True)
def cyl(loc,r,h,m,par=None,v=20,r2=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r,radius2=r if r2 is None else r2,depth=h,location=loc,rotation=rot);return fin(bpy.context.object,m,par,v>10 and r2 is None)
def mesh(n,v,f,m,par=None,sm=True):
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(n,me);L(o);return fin(o,m,par,sm)
def empty(loc=(0,0,0)):e=bpy.data.objects.new('e',None);L(e);e.location=loc;return e
def sun(rot,en,col,ang):l=bpy.data.lights.new('s','SUN');l.energy=en;l.color=col;l.angle=ang;o=bpy.data.objects.new('s',l);L(o);o.rotation_euler=rot
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;wt=W.node_tree;bg=next(x for x in wt.nodes if x.type=='BACKGROUND')
C=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',C);L(cam);S.camera=cam;C.sensor_fit='VERTICAL';C.sensor_height=24
def look(a,b):cam.location=a;cam.rotation_euler=(Vector(b)-Vector(a)).to_track_quat('-Z','Y').to_euler()
ez=lambda x:x*x*(3-2*x)
wood=mat('wood',(.32,.15,.06),(.14,.06,.025),8,.4,.5)
if which=='map':
    from shapely.geometry import Polygon,box as sb
    from shapely.ops import unary_union
    d=pickle.load(open(ROOT+'/assets/world.pkl','rb'));P=lambda lo,la:((lo-85)*.3,(la-12)*.3)
    u=unary_union([Polygon(r).buffer(.03) for c in d['countries'] for r in c['rings'] if len(r)>3]).intersection(sb(-25 if var in J else -20 if var=='ww2_map' else 8,-42 if var in J else -30,150,74))
    land=mat('land',(.86,.66,.38),(.68,.47,.24),1.6,.5,.75);edge=mat('edge',(.5,.27,.11));sea=mat('sea',(.05,.24,.28),(.03,.15,.2),1.2,.6,.28,dist=.12)
    for g in getattr(u,'geoms',[u]):
        if g.area<.15:continue
        cu=bpy.data.curves.new('l','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.extrude=.1;cu.bevel_depth=.025;cu.bevel_resolution=2
        for ring in[g.exterior]+list(g.interiors):
            pts=[P(*q) for q in ring.coords[:-1]];s=cu.splines.new('POLY');s.points.add(len(pts)-1);s.use_cyclic_u=True
            for a,q in zip(s.points,pts):a.co=(*q,0,1)
        o=bpy.data.objects.new('land',cu);L(o);o.location.z=.1;cu.materials.append(land)
    bpy.ops.mesh.primitive_plane_add(size=80);fin(bpy.context.object,sea)
    stone=mat('mt',(.62,.5,.4),(.36,.26,.2),4,.8,.8);snow=mat('sn',(.95,.93,.88))
    def mount(lo,la,h):
        x,y=P(lo,la);r=h*.75;cyl((x,y,.22+h/2),r,h,stone,None,7,.0,(0,0,random.random()*3))
        if h>.6:cyl((x,y,.22+h*.83),r*.36,h*.37,snow,None,7,0,(0,0,random.random()*3))
    for i in range(0 if var=='jhansi_map' else 34):
        t=i/33;lo=73.5+t*22;la=35.3-12.5*t+6.2*(t**2)-.6*math.sin(t*3.14)*2;mount(lo+random.uniform(-.3,.3),la+random.uniform(-.2,.9),random.uniform(.65,1.15))
    for i in range(0 if var=='jhansi_map' else 13):mount(73.9+i*.27+random.uniform(-.1,.1),20-i*.85,random.uniform(.26,.42))
    cloth=mat('cl',(.93,.86,.7));saf=mat('saf',(.85,.27,.03));gold=mat('gold',(1,.62,.14),rough=.25,metal=1);glow=mat('glow',(1,.55,.12),em=3.5);ink=mat('ink',(.75,.62,.4))
    f=bpy.data.fonts.load(ROOT+'/assets/fonts/Cardo-Italic.ttf')
    def txt(s,lo,la,sz,m,rot=0,z=.03):
        c=bpy.data.curves.new('t','FONT');c.body=s;c.font=f;c.size=sz;c.align_x='CENTER';c.extrude=.008;c.space_character=1.1;o=bpy.data.objects.new('t',c);L(o);o.location=(*P(lo,la),z);o.rotation_euler=(0,0,rot);c.materials.append(m)
    def ship(s):
        e=empty();e.scale=(s,)*3;v=[];fa=[];n=13
        for i in range(n):
            t=i/(n-1)*2-1;w=.34*(1-abs(t)**2.6)+.012;k=.12+.36*abs(t)**2.6
            for j in range(9):a=math.pi*j/8;v.append((t*1.15,-w*math.cos(a),k+.22-(.42)*math.sin(a)*(1-.45*abs(t)**2)))
        for i in range(n-1):
            for j in range(8):q=i*9+j;fa.append((q,q+1,q+10,q+9))
        for i in range(n-1):fa.append((i*9,i*9+9,i*9+17,i*9+8))
        mesh('hull',v,fa,wood,e)
        for x,h,wd in((-.38,1.5,.75),(.3,1.95,1.0)):
            cyl((x,0,.1+h/2),.035,h,wood,e);sv=[];sf=[]
            for i in range(9):
                for j in range(9):
                    a,b=i/8*2-1,j/8;sv.append((x+.05+.3*(1-a*a)*math.sin(math.pi*(.15+.75*b)),a*wd*(.62+.0*b)*(1-.18*b),.48+b*(h-.55)))
            for i in range(8):
                for j in range(8):q=i*9+j;sf.append((q,q+1,q+10,q+9))
            o=mesh('sail',sv,sf,cloth,e);o.data.materials.append(saf)
            for p in o.data.polygons:p.material_index=1 if 3<=p.index%8<=4 else 0
            mesh('fl',[(x,0,h+.1),(x,0,h+.32),(x-.42,0.03,h+.2)],[(0,1,2)],saf,e)
        return e
    rom=mat('rom',(.55,.05,.04));col=rom if var in('pepper_fleet','pepper_coast') else saf
    tk=mat('tk',(.28,.1,.04))
    if col is rom:saf_old=saf;saf=rom
    def path(pts,n=200):
        pts=[P(*p) for p in pts];o=[]
        for i in range(len(pts)-1):
            g=lambda k:pts[max(0,min(len(pts)-1,k))]
            for j in range(n//(len(pts)-1)):
                t=j/(n//(len(pts)-1));p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2)
                o.append(tuple(.5*(2*p1[k]+(p2[k]-p0[k])*t+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t*t+(3*p1[k]-p0[k]-3*p2[k]+p3[k])*t**3) for k in(0,1)))
        return o+[pts[-1]]
    def at(L,t):
        x=max(0,min(1,t))*(len(L)-1);i=min(len(L)-2,int(x));u=x-i;return L[i][0]*(1-u)+L[i+1][0]*u,L[i][1]*(1-u)+L[i+1][1]*u
    def flag(lo,la,m,h=1.1,w=1.0):
        x,y=P(lo,la);cyl((x,y,.2+h/2),.022*w,h,wood);mesh('flag',[(x+.55*w*i/8,y+.05*w*math.sin(i*.9),z) for i in range(9) for z in(h-.15*w,h+.18*w)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(8)],m);ball((x,y,h+.22*w),(.045*w,)*3,gold)
    F=[];dots=[]
    if var=='ww2_map':
        R3=path([(77.2,28.6),(82,26.6),(87,25.2),(91,25.4),(94.1,25.7)]);R1=path([(72.8,18.9),(66,15.5),(57,13.6),(48,12.4),(43.4,12.7),(39,18.5),(35,25.5),(32.6,29.8),(30.5,30.6),(28.95,30.83)])
        R2=path([(32.3,31.3),(27,33.3),(21,34.6),(16.5,37.2),(15.2,39.5),(14.2,40.8),(13.81,41.49)])
        RT=[(R3,0,.38),(R1,.12,.72),(R2,.58,.97)]
        for R,a0,a1 in RT:
            for i in range(55):x,y=at(R,i/54);dots.append((ball((x,y,.25),(.05,.05,.035),glow,None,10),a0+(a1-a0)*i/54))
        so=bpy.data.materials['saf']
        for lo,la in((28.95,30.83),(13.81,41.49),(94.11,25.67),(72.8,18.9)):flag(lo,la,so,1.5)
        lb=mat('lb',(.95,.85,.6))
        txt('INDIA',79,21,1.1,tk,0,.24);txt('EGYPT',29.5,26,.9,tk,0,.24);txt('ITALY',13.5,44.2,.8,tk,0,.24);txt('BURMA',96.5,21,.8,tk,0,.24)
        txt('El Alamein',27.5,33.0,.55,lb,0,.06);txt('Monte Cassino',11,39.6,.55,lb,0,.06);txt('Kohima',94.1,28.4,.55,lb,0,.06);txt('Arabian Sea',63.5,15.8,.8,ink,0)
    elif var=='jhansi_map':
        R1=path([(78.57,25.45),(78.95,25.62),(79.35,25.92),(79.75,26.12)]);R2=path([(79.75,26.12),(79.3,26.35),(78.75,26.35),(78.18,26.22)])
        for R,a0,a1 in((R1,.05,.5),(R2,.5,.85)):
            for i in range(40):x,y=at(R,i/39);dots.append((ball((x,y,.22),(.016,.016,.012),glow,None,10),a0+(a1-a0)*i/39))
        so=bpy.data.materials['saf'];lb=mat('lb',(.95,.85,.6))
        FL=[]
        for lo,la,nm,dx,dy,u in((78.57,25.45,'Jhansi',-.45,-.2,0),(79.75,26.12,'Kalpi',.45,-.12,.5),(78.18,26.22,'Gwalior',-.55,.05,.85)):
            n0=set(bpy.data.objects);flag(lo,la,so,.3,.3);FL.append(([(o,tuple(o.scale),o.location.z) for o in set(bpy.data.objects)-n0],u))
            txt(nm,lo+dx,la+dy,.12,tk,0,.24)
        txt('INDIA',79.3,24.5,.2,edge,0,.24)
    elif var=='maurya_map':
        R1=path([(85.14,25.6),(81.8,25.4),(77.2,28.6),(74.3,31.5),(72.8,33.7)]);R2=path([(72.8,33.7),(70.5,33.0),(68.2,32.2),(65.7,31.6)])
        for R,a0,a1 in((R1,.02,.55),(R2,.55,.88)):
            for i in range(55):x,y=at(R,i/54);dots.append((ball((x,y,.24),(.045,.045,.03),glow,None,10),a0+(a1-a0)*i/54))
        so=bpy.data.materials['saf'];lb=mat('lb',(.95,.85,.6));FL=[]
        for lo,la,nm,dx,dy,u in((85.14,25.6,'Pataliputra',0,-1.3,0),(72.8,33.7,'Taxila',-1.2,-1.6,.55),(65.7,31.6,'Kandahar',0,-1.5,.88)):
            n0=set(bpy.data.objects);flag(lo,la,so,1.2);FL.append(([(o,tuple(o.scale),o.location.z) for o in set(bpy.data.objects)-n0],u))
            txt(nm,lo+dx,la+dy,.6,tk,0,.24)
        txt('MAGADHA',86.8,22.3,.75,edge,0,.24);txt('Arabian Sea',64.5,17.5,.8,ink,0)
    elif var in J:
        so=bpy.data.materials['saf'];lb=mat('lb',(.95,.85,.6));FL=[];VE=[]
        def sub(s,m):
            e=empty();e.scale=(s,)*3;ball((0,0,0),(1,.13,.11),m,e,32);box((.12,0,.15),(.34,.09,.2),m,.02,e);box((-.86,0,.06),(.05,.32,.04),m,0,e);box((-.86,0,.1),(.05,.04,.18),m,0,e)
            cyl((.2,0,.3),.012,.16,tk,e,8);return e
        def flagu(lo,la,u,h=1.1,w=1.0):
            n0=set(bpy.data.objects);flag(lo,la,so,h,w);FL.append(([(o,tuple(o.scale),o.location.z) for o in set(bpy.data.objects)-n0],u))
        def route(pts,a0,a1,n=60,r=.05):
            R=path(pts,300)
            for i in range(n):x,y=at(R,i/(n-1));dots.append((ball((x,y,.2),(r,r,r*.7),glow,None,10),a0+(a1-a0)*i/(n-1)))
            return R
        def monk(s):
            e=empty();e.scale=(s,)*3;cyl((0,0,.32),.16,.64,saf,e,16,.07);ball((0,0,.74),(.09,.09,.1),mat('skin',(.62,.4,.25)),e,16)
            cyl((.17,.02,.45),.012,.95,wood,e,8);box((-.14,0,.42),(.12,.2,.3),mat('pack',(.42,.26,.12)),.02,e);return e
        if var=='vasco_sea':
            RT=route([(-9.2,38.7),(-14,28),(-20,15),(-24,0),(-21,-16),(-10,-30),(6,-37.5),(19,-36.5),(29,-32),(36.5,-24),(42.6,-14),(42.0,-3.6)],.0,1.0,90)
            VE=[(ship(.6),RT,0,0,1),(ship(.5),RT,-.03,0,1),(ship(.5),RT,-.06,0,1)]
            flagu(-9.2,38.7,-.1,1.0);flagu(40.1,-3.2,.97,1.0)
            txt('Lisbon',-14.5,40.5,.6,lb,0,.06);txt('AFRICA',20,6,1.4,tk,0,.24);txt('Atlantic Ocean',-31,12,.8,ink,0);txt('Cape of Good Hope',22,-40.5,.5,lb,0,.06);txt('Malindi',45.5,-4.5,.6,lb,0,.06)
        elif var=='vasco_calicut':
            RT=route([(42.0,-3.6),(47,0.5),(55,4),(63,7.5),(70,10),(75.4,11.25)],.08,1.0,70)
            VE=[(ship(.6),RT,0,.08,1),(ship(.5),RT,-.035,.08,1),(ship(.5),RT,-.07,.08,1)]
            flagu(40.1,-3.2,-.1,1.0);flagu(75.78,11.25,.97,1.0)
            txt('Malindi',45.5,-6.0,.6,lb,0,.06);txt('AFRICA',33,4,1.2,tk,0,.24);txt('INDIA',79,21,1.2,tk,0,.24);txt('Arabian Sea',62,14,.8,ink,0);txt('Calicut',70.5,8.6,.65,lb,0,.06);txt('Indian Ocean',57,-5,.8,ink,0)
        elif var=='xz_route':
            RT=route([(108.9,34.3),(103.8,36.1),(98.5,39.8),(94.7,40.1),(89.2,42.9),(83,41.7),(75.3,42.8),(70.5,40.8),(67,39.65),(66.9,36.75),(67.8,34.8),(70,34.4),(71.6,34.0),(73.5,34.2),(74.8,34.1)],.0,1.0,100,.045)
            VE=[(monk(1.15),RT,0,0,1)]
            for lo,la,u in((108.9,34.3,-.1),(89.2,42.9,.3),(67,39.65,.6),(67.8,34.8,.76),(71.6,34.0,.88)):flagu(lo,la,u,1.0,.85)
            txt("Chang'an",108.9,31.6,.8,lb,0,.24);txt('Turfan',89.2,45.3,.8,lb,0,.24);txt('Samarkand',67,42.0,.8,lb,0,.24);txt('Bamiyan',64.5,33.2,.75,lb,0,.24);txt('Gandhara',71.6,31.9,.75,lb,0,.24)
            txt('Taklamakan Desert',83,38.6,.6,ink,0,.24);txt('CHINA',104,40,1.1,tk,0,.24)
        elif var=='xz_india':
            RT=route([(74.8,34.1),(75.6,31.5),(77.2,28.9),(78.8,27.6),(79.9,27.05),(81.85,25.45),(83,25.3),(85.44,25.13)],.05,.95,70,.04)
            VE=[(monk(.85),RT,0,.05,.95)]
            flagu(74.8,34.1,-.1,.9,.8);flagu(79.92,27.05,.42,.9,.8);flagu(85.44,25.13,.9,1.1,.9)
            txt('Kashmir',72.3,34.8,.55,lb,0,.24);txt('Kanauj',78.6,25.7,.55,lb,0,.24);txt('Nalanda',86.2,23.4,.65,lb,0,.24);txt('INDIA',80,21.5,1.0,tk,0,.24);txt('Ganga',83.5,26.4,.45,ink,0,.24)
        elif var=='bose_sea1':
            RT=route([(10.1,54.4),(7.5,57.6),(1,59.8),(-8,58.5),(-16,50),(-21,35),(-22,18),(-14,2),(-1,-9),(8,-22),(14,-34),(20,-38),(31,-36),(41,-31.5),(48.5,-28.5)],.0,1.0,90)
            dk2=mat('ub',(.16,.17,.18),rough=.45,metal=.3);VE=[(sub(1.0,dk2),RT,0,0,1)]
            flagu(10.1,54.4,-.1,.9,.8);flagu(48.5,-28.5,.97,.9,.8)
            txt('Kiel',12.5,56.3,.6,lb,0,.06);txt('AFRICA',20,8,1.2,tk,0,.24);txt('EUROPE',18,49,1.0,tk,0,.24);txt('Atlantic Ocean',-31,15,.75,ink,0);txt('Madagascar',47,-18.5,.55,lb,0,.24);txt('Cape of Good Hope',24,-40.5,.5,lb,0,.06)
        elif var=='bose_sea2':
            RT=route([(48.5,-28.5),(56,-24),(64,-17),(73,-9),(82,-2),(90,3.5),(95.3,5.9)],.08,1.0,70)
            dk2=mat('ub',(.16,.17,.18),rough=.45,metal=.3);jp=mat('ij',(.12,.14,.17),rough=.45,metal=.3)
            u1=sub(1.0,dk2);x,y=P(50.8,-32.3);u1.location=(x,y,.04);u1.rotation_euler=(0,0,.55)
            VE=[(sub(1.05,jp),RT,0,.08,1)]
            flagu(48.5,-28.5,-.1,.9,.8);flagu(95.3,5.9,.97,.9,.8)
            txt('Madagascar',47,-18.5,.55,lb,0,.24);txt('Indian Ocean',70,-22,.8,ink,0);txt('INDIA',79,21,1.1,tk,0,.24);txt('Sabang',96.5,8.6,.6,lb,0,.06);txt('SUMATRA',101,-1,.75,tk,0,.24)
        elif var=='wwi_map':
            B=(72.8,18.9)
            R1=route([B,(62,14.5),(50,12.6),(43.6,12.6),(39,18.5),(34.5,26),(32.5,30.2),(30,32.6),(22,34.5),(12,38),(7,42.2),(5.4,43.3),(4.6,46.5),(3.5,49.2),(2.9,50.8)],.0,.72,90)
            R3=route([B,(63,22.5),(57.5,25.8),(52,27.6),(48.8,29.6),(47.8,30.5)],.08,.38,40)
            R4=route([B,(62,9),(50,1),(43,-3.8),(39.1,-5.1)],.18,.5,40)
            R2=route([(30,32.6),(27.5,35.5),(25.6,38.6),(26.3,40.2)],.5,.72,30)
            VE=[(ship(.75),R1,0,0,.72)]
            for lo,la,u in((2.9,50.8,.72),(26.3,40.2,.72),(32.3,30.4,.45),(47.8,30.5,.38),(39.1,-5.1,.5)):flagu(lo,la,u,1.3)
            txt('INDIA',79,22,1.3,tk,0,.24);txt('FRANCE',-2,46,1.0,tk,0,.24);txt('EGYPT',29,25,1.0,tk,0,.24);txt('EAST AFRICA',33,-1,.85,tk,0,.24)
            txt('Flanders',2.9,54.3,1.0,lb,0,.24);txt('Gallipoli',26.3,43.8,1.0,lb,0,.24);txt('Mesopotamia',47.5,34.5,1.0,lb,0,.24);txt('Arabian Sea',63.5,14.5,.9,ink,0);txt('Mediterranean',18,35.8,.7,ink,0)
        elif var=='wwi_flanders':
            route([(4.4,44.5),(4.3,46.5),(3.6,48.6),(2.9,50.8)],.0,.3,40,.02)
            flagu(2.9,50.8,.3,.6,.55)
            txt('Hollebeke',2.9,50.3,.24,tk,0,.24);txt('BELGIUM',5.7,51.0,.26,tk,0,.24);txt('FRANCE',2.4,48.55,.3,tk,0,.24);txt('31 October 1914',2.9,49.72,.17,tk,0,.24);txt('North Sea',2.0,52.6,.22,ink,0)
        elif var=='calico_india':
            route([(78.4,17.4),(79.6,16.9),(81.2,16.2)],.42,.58,20,.03)
            RT=route([(81.2,16.2),(82.6,11),(82.6,7.5),(80.5,4.6),(76,1)],.62,1.0,30,.03)
            VE=[(ship(.42),RT,0,.62,1.05)]
            flagu(88.3,22.6,.1,.8,.7);flagu(78.4,17.4,.32,.8,.7);flagu(81.2,16.2,.52,.8,.7)
            txt('Bengal',90.6,24.2,.45,lb,0,.24);txt('Golconda',80.0,18.9,.45,lb,0,.24);txt('Coromandel Coast',84.8,14.3,.4,lb,0,.06);txt('Bay of Bengal',88.5,15.5,.55,ink,0)
        else:
            RT=route([(81.2,16.2),(82.6,7.5),(80.5,4.6),(70,-8),(52,-28),(33,-37.5),(19,-37),(9,-26),(0,-11),(-14,4),(-24,20),(-21,37),(-11,47),(-5,49.7),(0.5,51)],.0,1.0,100)
            R2=route([(88.3,21.6),(86,14.5),(82.6,7.5)],.0,.06,14)
            VE=[(ship(.6),RT,0,0,1),(ship(.5),RT,-.012,0,1),(ship(.5),RT,-.024,0,1)]
            flagu(81.2,16.2,-.1,1.1);flagu(0.5,51.2,.97,1.1)
            txt('INDIA',78.5,22,1.2,tk,0,.24);txt('AFRICA',20,6,1.4,tk,0,.24);txt('ENGLAND',-5,55.3,.75,tk,0,.24);txt('Coromandel',78.2,15.6,.5,lb,0,.24);txt('London',2.0,53.6,.6,lb,0,.06)
            txt('Indian Ocean',68,-20,.9,ink,0);txt('Atlantic Ocean',-31,10,.9,ink,0);txt('Cape of Good Hope',24,-40.5,.5,lb,0,.06)
    elif var!='temple_map':
        LP=path([(43.4,12.4),(46.5,12.0),(51.8,12.9),(60,13.2),(68,12.2),(75.7,10.2)])
        form=[(0,0,.46),(-.05,.62,.36),(-.055,-.62,.36),(-.11,.12,.34),(-.125,1.1,.3),(-.12,-1.1,.3)]
        if var=='pepper_coast':form=[(0,0,.42),(-.06,.5,.32),(-.065,-.5,.32)]
        F=[(ship(z),d,o) for d,o,z in form]
        K=60
        for i in range(K):
            x,y=at(LP,i/(K-1));dots.append((ball((x,y,.04),(.04,.04,.03),glow,None,10),i/(K-1)))
        txt('Arabian Sea',63.5,16.6,.62,ink,0);txt('ARABIA',48.5,20,.6,tk,0,.24);txt('INDIA',79,20,.7,tk,0,.24)
        so=bpy.data.materials['saf'];flag(76.5,10.25,so,1.0);txt('Muziris',73.0,7.6,.4,mat('lb',(.95,.85,.6)),0,.06)
    else:
        flag(79.15,10.8,saf,1.0);txt('INDIA',78.6,18.5,.75,tk,0,.24);txt('Thanjavur',84.3,10.6,.42,mat('lb',(.95,.85,.6)),0,.06)
        LP=path([(83,13.2),(86,14.6),(91,15.5)]);F=[(ship(.3),0,0),(ship(.24),-.1,.45)]
    bg.inputs[0].default_value=(.5,.55,.65,1);bg.inputs[1].default_value=.35;sun((.75,-.65,.2),3.3,(1,.8,.56),.06);C.lens=33;C.dof.use_dof=True;C.dof.aperture_fstop=.4
    def pose(f):
        t=f/(N-1);k=ez(t)
        if var in J:
            for o,u in dots:o.hide_render=not(u<t*1.02)
            for obs,u in FL:
                g=max(0,min(1,(t-u+.04)/.1))
                for o,sc,z0 in obs:o.hide_render=g<=0;o.scale=(sc[0],sc[1],sc[2]*max(.001,g));o.location.z=.2+(z0-.2)*max(.001,g)
            for e,R,dt,a0,a1 in VE:
                u=max(.003,min(.997,(t-a0)/(a1-a0)+dt))
                x,y=at(R,u);x2,y2=at(R,min(1,u+.01));a=math.atan2(y2-y,x2-x);ff=f*12/FPS3;e.location=(x,y,.04+.015*math.sin(ff*.5+dt*40));e.rotation_euler=(.04*math.sin(ff*.4+dt*30),.03*math.sin(ff*.45),a)
            if var=='wwi_map':X,Y=P(70-40*k,20+10*k);look((X,Y-10-7*k,12+12*k),(X,Y+1,0))
            elif var=='wwi_flanders':X,Y=P(2.9,50.6);a=-.35+.5*k;r=3.6-.6*k;look((X+r*math.sin(a),Y-r*math.cos(a),3.6-.8*k),(X,Y+.1,0));C.dof.aperture_fstop=2
            elif var=='calico_india':X,Y=P(81.5-1*k,18.5-2*k);look((X+.8-1.6*k,Y-6.5+.8*k,7.5-1.2*k),(X,Y+.4,0))
            elif var=='xz_india':X,Y=P(77.3+5.7*k,29.5-3.5*k);look((X-1.2+1.8*k,Y-6.8+.6*k,7.0-.8*k),(X,Y+.4,0))
            else:
                R=VE[0][1];g=lambda v:at(R,max(0,min(1,v)))
                tt=max(0,min(1,(t-.08)/.92)) if var in('bose_sea2','vasco_calicut') else t
                X,Y=[sum(c)/5 for c in zip(*[g(tt+d) for d in(-.06,-.03,0,.03,.06)])]
                hh={'bose_sea1':11,'bose_sea2':10,'calico_map':11,'vasco_sea':11,'vasco_calicut':10,'xz_route':10}[var]
                look((X,Y-hh*.75,hh),(X,Y+.4,0))
            C.dof.focus_distance=(Vector((X,Y,0))-cam.location).length;return
        if var in('jhansi_map','maurya_map'):
            for o,u in dots:o.hide_render=not(u<t*1.02)
            for obs,u in FL:
                g=max(0,min(1,(t-u+.04)/.1))
                for o,sc,z0 in obs:o.hide_render=g<=0;o.scale=(sc[0],sc[1],sc[2]*max(.001,g));o.location.z=.2+(z0-.2)*max(.001,g)
            if var=='jhansi_map':X,Y=P(78.75+.25*k,25.55+.4*k);look((X+.15-.15*k,Y-1.25+.15*k,1.35-.15*k),(X,Y+.05,0));C.dof.aperture_fstop=2.2
            else:X,Y=P(84.5-16*k,25.5+5.5*k);look((X+1-1*k,Y-7+.5*k,6+2*k),(X,Y+.5,0))
            C.dof.focus_distance=(Vector((X,Y,0))-cam.location).length;return
        if var=='ww2_map':
            for o,u in dots:o.scale=((.05,.05,.035) if u<t*1.05 else (0,0,0))
            X,Y=P(84-54*k,24+8*k);look((X,Y-8.5-3.5*k,10.5+5*k),(X,Y+1.2,0));C.dof.focus_distance=(Vector((X,Y,0))-cam.location).length;return
        q={'pepper_fleet':.54+.28*t,'pepper_coast':.74+.13*(1-(1-t)**2),'temple_map':.2+.3*t}[var]
        for e,dt,off in F:
            u=max(.01,q+dt);x,y=at(LP,u);x2,y2=at(LP,u+.02);a=math.atan2(y2-y,x2-x);e.location=(x-math.sin(a)*off,y+math.cos(a)*off,.06+.02*math.sin(f*.5+off*5));e.rotation_euler=(.06*math.sin(f*.4+off*4),.04*math.sin(f*.45+off),a)
        for o,u in dots:o.scale=((.045,.045,.03) if u<q-.02 else (0,0,0))
        x,y=at(LP,q)
        if var=='pepper_fleet':ca=(x-2.6+1.2*k,y-4.6+.5*k,2.4+1.7*k);tg=(x+.5+.5*k,y+.5,.3)
        elif var=='pepper_coast':X,Y=P(75.6,10.8);ca=(X-2.6+1.0*k,Y-4.6+.9*k,4.0-1.0*k);tg=(X-.35+.2*k,Y+.3,.3);x,y=X,Y
        else:X,Y=P(80.4,11.6);ca=(X+.8-.5*k,Y-5.4+1.6*k,4.8-1.2*k);tg=(X,Y+.35,.3);x,y=X,Y
        look(ca,tg);C.dof.focus_distance=(Vector((x,y,.3))-cam.location).length
elif which=='peaks':
    X=lambda lo:(lo-75.92)*16.4;Y=lambda la:(la-34.5)*20
    RD=[(X(a),Y(b)) for a,b in((75.35,34.27),(75.55,34.35),(75.76,34.43),(75.9,34.46),(76.02,34.52),(76.13,34.55),(76.3,34.56),(76.55,34.6))]
    TOL=(X(75.79),Y(34.49));TIG=(X(75.70),Y(34.555));DRAS=(X(75.76),Y(34.43));KAR=(X(76.13),Y(34.55))
    def droad(x,y):
        b=9
        for (x1,y1),(x2,y2) in zip(RD,RD[1:]):
            dx,dy=x2-x1,y2-y1;u=max(0,min(1,((x-x1)*dx+(y-y1)*dy)/(dx*dx+dy*dy)));b=min(b,math.hypot(x-x1-u*dx,y-y1-u*dy))
        return b
    HL=[(random.uniform(-11,11),random.uniform(-8,10),random.uniform(.4,1.0),random.uniform(.5,1.2)) for i in range(90)]
    NP=[(TOL[0],TOL[1],1.1,.42),(TIG[0],TIG[1],1.5,.45)]
    def H(x,y):
        g=sum(a*math.exp(-((x-hx)**2+(y-hy)**2)/(2*s*s)) for hx,hy,a,s in HL);v=min(1,droad(x,y)/1.4);v=v*v*(3-2*v)
        from mathutils import noise as mn
        r=mn.ridged_multi_fractal(Vector((x*.42,y*.42,3.7)),.9,2.1,5,1.0,2.2)
        g=.18+(g*.55+.42*r)*(.1+.9*v)
        return g+sum(a*math.exp(-((x-hx)**2+(y-hy)**2)/(2*s*s)) for hx,hy,a,s in NP)
    n=170;v=[];fa=[]
    for j in range(n):
        for i in range(n):x=-12+24*i/(n-1);y=-9+20*j/(n-1);v.append((x,y,H(x,y)))
    for j in range(n-1):
        for i in range(n-1):q=j*n+i;fa.append((q,q+1,q+n+1,q+n))
    rk=bpy.data.materials.new('rk');rk.use_nodes=True;t_=rk.node_tree;b=next(x for x in t_.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Roughness'].default_value=.85
    g=t_.nodes.new('ShaderNodeNewGeometry');sx=t_.nodes.new('ShaderNodeSeparateXYZ');no=t_.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=2.5;no.inputs['Detail'].default_value=8
    ad=t_.nodes.new('ShaderNodeMath');ad.operation='MULTIPLY_ADD';ad.inputs[1].default_value=.55
    mr=t_.nodes.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=.1;mr.inputs['From Max'].default_value=3.4
    cr_=t_.nodes.new('ShaderNodeValToRGB');e=cr_.color_ramp.elements;e[0].position=.12;e[0].color=(.3,.22,.15,1);e[1].position=.68;e[1].color=(.95,.95,.97,1);m_=e.new(.4);m_.color=(.5,.4,.31,1);m_=e.new(.55);m_.color=(.6,.55,.5,1);m_=e.new(.62);m_.color=(.88,.87,.86,1)
    t_.links.new(g.outputs['Position'],sx.inputs[0]);t_.links.new(g.outputs['Position'],no.inputs['Vector']);t_.links.new(no.outputs[0],ad.inputs[0]);t_.links.new(sx.outputs[2],ad.inputs[2])
    t_.links.new(ad.outputs[0],mr.inputs['Value']);t_.links.new(mr.outputs[0],cr_.inputs[0]);t_.links.new(cr_.outputs[0],b.inputs['Base Color'])
    bu=t_.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.35;t_.links.new(no.outputs[0],bu.inputs['Height']);t_.links.new(bu.outputs[0],b.inputs['Normal'])
    mesh('terrain',v,fa,rk)
    glow=mat('glow',(1,.55,.12),em=3.5);RP=[]
    for (x1,y1),(x2,y2) in zip(RD,RD[1:]):
        L_=math.hypot(x2-x1,y2-y1)
        for k_ in range(int(L_/.12)):u=k_/int(L_/.12);x,y=x1+u*(x2-x1),y1+u*(y2-y1);ball((x,y,H(x,y)+.03),(.035,.035,.025),glow,None,8)
    f_=bpy.data.fonts.load(ROOT+'/assets/fonts/Cardo-Bold.ttf');lab=mat('lab',(.98,.92,.75),em=.6);tk=mat('tk',(.28,.1,.04))
    def tx(s_,x,y,z,sz,m=lab):
        c=bpy.data.curves.new('t','FONT');c.body=s_;c.font=f_;c.size=sz;c.align_x='CENTER';c.extrude=.01;o=bpy.data.objects.new('t',c);L(o);o.location=(x,y,z);o.rotation_euler=(math.pi/2-.35,0,0);c.materials.append(m);return o
    sf=mat('sf',(.95,.45,.08));wh=mat('wh',(.96,.95,.92));gr=mat('gr',(.08,.45,.12));nv=mat('nv',(.05,.08,.4),em=.5);FL=[]
    def tri(x,y,u,h=.75):
        n0=set(bpy.data.objects);z0=H(x,y);cyl((x,y,z0+h/2),.014,h,wood)
        for k_,m in enumerate((sf,wh,gr)):
            zz=z0+h-.03-k_*.09;mesh('fl',[(x+.4*i/8,y+.03*math.sin(i*.9),z) for i in range(9) for z in(zz-.09,zz)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(8)],m)
        ball((x+.2,y-.025,z0+h-.165),(.032,.006,.032),nv,None,12)
        FL.append(([(o,tuple(o.scale),o.location.z,z0) for o in set(bpy.data.objects)-n0],u))
    tx('Dras',DRAS[0],DRAS[1]-.35,H(*DRAS)+.5,.42);tx('Kargil',KAR[0],KAR[1]-.35,H(*KAR)+.5,.42);tx('to Leh',X(76.5),Y(34.58)-.3,H(X(76.5),Y(34.58))+.4,.24)
    tx('Tololing',TOL[0]+.1,TOL[1],H(*TOL)+(.85 if var=='kargil_tiger' else .35),.4);tx('Tiger Hill',TIG[0],TIG[1],H(*TIG)+(.85 if var=='kargil_tiger' else .35),.42)
    if var=='kargil_tiger':tri(TOL[0],TOL[1],.18);tri(TIG[0],TIG[1],.62)
    tc=wt.nodes.new('ShaderNodeTexCoord');sp=wt.nodes.new('ShaderNodeSeparateXYZ');rp=wt.nodes.new('ShaderNodeValToRGB');e=rp.color_ramp.elements;e[0].position=0;e[0].color=(.98,.78,.55,1);e[1].position=.62;e[1].color=(.08,.22,.55,1);m_=e.new(.3);m_.color=(.55,.66,.85,1)
    wt.links.new(tc.outputs['Generated'],sp.inputs[0]);wt.links.new(sp.outputs[2],rp.inputs[0]);wt.links.new(rp.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.7
    sun((1.05,.15,-.75),4.2,(1,.82,.62),.05);C.lens=30;C.dof.use_dof=False
    def pose(f):
        t=f/(N-1);k=ez(t)
        for obs,u in FL:
            g_=max(0,min(1,(t-u+.04)/.1))
            for o,sc,z0,zb in obs:o.hide_render=g_<=0;o.scale=(sc[0],sc[1],sc[2]*max(.001,g_));o.location.z=zb+(z0-zb)*max(.001,g_)
        if var=='kargil_map':x=-3.0+4.6*k;y=-.3+.6*k;look((x-1.4+.8*k,y-7.6+1.0*k,7.6-.9*k),(x+.3,y+1.2,.6))
        else:
            w=ez(max(0,min(1,(t-.32)/.36)));x=TOL[0]+(TIG[0]-TOL[0])*w;y=TOL[1]+(TIG[1]-TOL[1])*w;a=-.35+.55*k
            look((x+3.9*math.sin(a),y-3.9*math.cos(a),H(x,y)+2.4-.3*k),(x,y+.3,H(x,y)+.1))
elif which=='temple':
    gr=mat('granite',(.72,.46,.27),(.45,.25,.14),2.6,.6,.8);gr2=mat('granite2',(.6,.35,.2),(.32,.16,.09),4,.7,.85);dk=mat('dark',(.05,.025,.02));gold=mat('gold',(1,.6,.15),rough=.22,metal=1);sand=mat('sand',(.62,.4,.23),(.42,.25,.14),1.2,.5,.9)
    bpy.ops.mesh.primitive_plane_add(size=300);fin(bpy.context.object,sand)
    kb=ball((0,0,-50),(1,1,.8),gr,None,12);km=kb.data
    def kuta(x,y,z,s):
        box((x,y,z+s*.4),(s*1.1,s*1.1,s*.8),gr2,0);o=bpy.data.objects.new('k',km);L(o);o.location=(x,y,z+s*.85);o.scale=(s*.6,s*.6,s*.55)
    box((0,0,.35),(6.4,6.4,.7),gr2,.05);box((0,0,.8),(6,6,.3),gr,.05)
    z=.9;w=5.2
    for k in range(2):
        box((0,0,z+.65),(w,w,1.3),gr,.03);box((0,0,z+1.32),(w+.35,w+.35,.14),gr2,.04)
        for sx in(0,1,2,3):
            for i in range(6):
                q=-w/2+.43+i*(w-.86)/5;p=(q,-w/2-.02) if sx==0 else(q,w/2+.02) if sx==1 else(-w/2-.02,q) if sx==2 else(w/2+.02,q)
                box((*p,z+.62),(.17,.17,1.2),gr2,.02)
                if i<5:
                    q+=(w-.86)/10;p=(q,-w/2-.0) if sx==0 else(q,w/2) if sx==1 else(-w/2,q) if sx==2 else(w/2,q);box((*p,z+.55),(.36 if sx<2 else .05,.05 if sx<2 else .36,.75),dk,0)
        z+=1.4
    for k in range(13):
        w=4.75*(1-k/13)+1.35*k/13;h=.5;box((0,0,z+h/2),(w,w,h),gr,.02);box((0,0,z+h-.02),(w+.16,w+.16,.08),gr2,.02)
        s=.34-.012*k;n=max(3,int((w)/(s*1.55)))
        for i in range(n):
            q=-w/2+s*.35+i*(w-s*.7)/(n-1)
            for p in((q,-w/2+.02),(q,w/2-.02),(-w/2+.02,q),(w/2-.02,q)):kuta(*p,z+.04,s*.8)
        z+=h
    cyl((0,0,z+.18),.62,.36,gr,None,8);ball((0,0,z+.55),(.95,.95,.62),gr2);cyl((0,0,z+1.2),.16,.2,gold);ball((0,0,z+1.42),(.2,.2,.2),gold);cyl((0,0,z+1.75),.08,.45,gold,None,16,0)
    for i in range(8):
        a=i*math.pi/4;o=ball((.86*math.cos(a),.86*math.sin(a),z+.45),(.2,.2,.24),gr,None,12)
    # front hall
    box((0,-5.2,.35),(5,4.6,.7),gr2,.05);box((0,-5.2,2.75),(4.9,4.5,.32),gr,.04);box((0,-5.2,3.0),(4.3,3.9,.25),gr2,.04);box((0,-4.4,1.7),(3.6,2.4,2),dk,0)
    for i in range(6):
        q=-2.15+i*.86
        if i in(2,3):q*=1.25
        for y in(-7.2,-6.2):box((q,y,1.65),(.26,.26,1.9),gr,.03);box((q,y,2.5),(.44,.44,.16),gr2,.03)
    for i in range(7):kuta(-1.95+i*.65,-7.15,3.1,.3)
    for i in range(5):box((0,-7.7-i*.28,.6-i*.14-.2),(2,.3,.45),gr,.02)
    leaf=mat('leaf',(.07,.16,.05),rough=.5);tr=mat('trunk',(.2,.12,.07))
    def palm(x,y,h):
        for i in range(8):cyl((x+.05*i*i*.12,y,h*(i+.5)/8),.13-.006*i,h/8+.05,tr,None,12)
        tx=x+.05*7*7*.12+.05
        for k in range(13):
            a=k*T/13+random.random()*.3;up=random.uniform(.2,.9);v=[];fa=[]
            for i in range(9):
                u=i/8;r=u*1.9;zz=h+up*u*1.5-1.9*u*u;wd=.2*math.sin(math.pi*(.08+.9*u))
                for s in(-1,1):v.append((tx+r*math.cos(a)-s*wd*math.sin(a),y+r*math.sin(a)+s*wd*math.cos(a),zz-.08))
            mesh('f',v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(8)],leaf)
    T=2*math.pi
    for x,y,h in () if var=='temple_rise' else ((-6.6,-3,5.6),(6.6,-2,5.2),(8,1.5,6),(-9.5,-5,5.2),(9.5,-4,5)):palm(x,y,h)
    birds=[]
    for i in range(9):
        o=mesh('b',[(-.24,0,.1),(0,.05,0),(0,-.05,0),(.24,0,.1)],[(0,1,2),(1,2,3)],dk,None,False);birds.append((o,random.uniform(-3,0),random.uniform(9,12.5),random.random()*6))
    tc=wt.nodes.new('ShaderNodeTexCoord');sp=wt.nodes.new('ShaderNodeSeparateXYZ');rp=wt.nodes.new('ShaderNodeValToRGB');e=rp.color_ramp.elements;e[0].position=0;e[0].color=(1,.52,.2,1);e[1].position=.75;e[1].color=(.13,.2,.42,1);m=e.new(.28);m.color=(.95,.42,.25,1);m=e.new(.48);m.color=(.45,.3,.42,1)
    wt.links.new(tc.outputs['Generated'],sp.inputs[0]);wt.links.new(sp.outputs[2],rp.inputs[0]);wt.links.new(rp.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.75
    sun((1.18,0,-.95),5.5,(1,.6,.3),.03);C.lens=24
    def pose(f):
        t=ez(f/(N-1))
        if var=='temple_fly':a=-.62+.42*t;r=19-4.2*t;look((r*math.sin(a),-r*math.cos(a),.8+4.6*t),(0,-1,5.0+.6*t))
        else:a=-.75+.5*t;r=10.5-1.6*t;h=4.4+6.4*t;look((r*math.sin(a),-r*math.cos(a),h+.5),(0,0,h-.7))
        for o,x,z,p in birds:
            o.location=(x-4+f*.07,-2+p*.3,z+.2*math.sin(f*.1+p));k=.1+.16*math.sin(f*.9+p);o.data.vertices[0].co.z=k;o.data.vertices[3].co.z=k;o.data.update()
if which=='taj':
    mar=mat('marble',(.93,.9,.85),(.83,.79,.73),6,.06,.3);mar2=mat('marble2',(.88,.84,.78),(.76,.71,.64),5,.1,.4);dk=mat('dark',(.07,.055,.05),rough=.85)
    red=mat('redsand',(.5,.2,.12),(.35,.13,.08),3,.3,.8);grass=mat('grass',(.13,.26,.07),(.08,.17,.04),2,.3,.9);water=mat('water',(.03,.08,.11),rough=.03)
    gold=mat('gold',(1,.62,.16),rough=.25,metal=1);cyp=mat('cyp',(.04,.12,.04),(.02,.07,.02),8,.5,.8)
    bpy.ops.mesh.primitive_plane_add(size=400);fin(bpy.context.object,grass)
    box((0,-26,.03),(6,36,.06),red,0);box((0,-26,.07),(1.8,36,.06),water,0);box((0,-26,.04),(36,4,.06),red,0);box((0,-26,.08),(3.4,3.4,.08),water,0)
    for y in range(-43,-9,2):
        for x in(-2.3,2.3):cyl((x,y,1.35),.36,2.7,cyp,None,10,.02)
    def prism(pts,z0,z1,m):
        n=len(pts);v=[(x,y,z0) for x,y in pts]+[(x,y,z1) for x,y in pts];fa=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))];return mesh('pr',v,fa,m,None,False)
    def lathe(prof,z0,m,cx=0,cy=0,sc=1,n=48):
        v=[(cx+sc*r*math.cos(a*2*math.pi/n),cy+sc*r*math.sin(a*2*math.pi/n),z0+sc*z) for r,z in prof for a in range(n)]
        fa=[(i*n+a,i*n+(a+1)%n,(i+1)*n+(a+1)%n,(i+1)*n+a) for i in range(len(prof)-1) for a in range(n)];return mesh('la',v,fa,m)
    DOME=[(1.0,0),(1.16,.31),(1.22,.69),(1.16,1.06),(.94,1.44),(.62,1.75),(.31,2.0),(.11,2.19),(.03,2.34),(0,2.38)]
    def arch(cx,cy,ang,w,z0,h,m=dk,off=.03):
        sp=h-w*.62;pts=[(-w/2,0),(-w/2,sp)]+[(-w/2*(1-u/8),sp+w*.62*(u/8)**.55) for u in range(1,9)]+[(w/2*(1-u/8),sp+w*.62*(u/8)**.55) for u in range(8,0,-1)]+[(w/2,sp),(w/2,0)]
        ca,sa=math.cos(ang),math.sin(ang);nx,ny=sa,-ca
        v=[(cx+ca*x+nx*off,cy+sa*x+ny*off,z0+z) for x,z in pts]+[(cx+nx*off,cy+ny*off,z0+sp*.5)];c=len(pts)
        return mesh('ar',v,[(i,i+1,c) for i in range(c-1)]+[(c-1,0,c)],m,None,False)
    box((0,0,.45),(10.4,10.4,.9),mar2,.03)
    for i in range(4):
        a=i*math.pi/2;ca,sa=math.cos(a),math.sin(a)
        for j in range(7):
            q=-4.4+j*1.47;arch(ca*q-sa*(-5.2),sa*q+ca*(-5.2),a,.7,.12,.62,dk,.01)
    A,Cc=2.9,1.9;oct=[(Cc,-A),(A,-Cc),(A,Cc),(Cc,A),(-Cc,A),(-A,Cc),(-A,-Cc),(-Cc,-A)]
    prism(oct,.9,4.45,mar);prism([(x*1.02,y*1.02) for x,y in oct],4.45,4.65,mar2)
    for i in range(4):
        a=i*math.pi/2;ca,sa=math.cos(a),math.sin(a)
        P2=lambda x,y:(ca*x-sa*y,sa*x+ca*y)
        x,y=P2(0,-A-.08);box((x,y,2.95),(2.5 if i%2==0 else .16,.16 if i%2==0 else 2.5,4.1),mar,.02)
        x,y=P2(0,-A-.18);arch(x,y,a,1.95,.95,3.55,mar2,0)
        x,y=P2(0,-A-.19);arch(x,y,a,1.7,1.05,3.25,dk,0)
        for sx in(-1,1):
            for z0 in(1.05,2.75):x,y=P2(sx*1.55,-A);arch(x,y,a,.48,z0,1.35)
        d=a+math.pi/4;cd,sd=math.cos(d),math.sin(d);mx,my=(A+Cc)/2,-(A+Cc)/2;x,y=ca*mx-sa*my,sa*mx+ca*my
        for z0 in(1.05,2.75):arch(x,y,a-math.pi/4+math.pi/2 if False else a+math.pi/4,.8,z0,1.45)
    cyl((0,0,5.3),1.72,1.3,mar,None,64);cyl((0,0,5.98),1.8,.08,mar2,None,64)
    lathe(DOME,5.95,mar,0,0,1.78,64);z=5.95+2.38*1.78
    for zz,r,h in((0,.12,.2),(.2,.06,.15)):cyl((0,0,z+zz+h/2),r,h,gold,None,16)
    ball((0,0,z+.45),(.13,.13,.13),gold);ball((0,0,z+.68),(.1,.1,.1),gold);cyl((0,0,z+.95),.03,.5,gold,None,8,.005)
    def chhatri(cx,cy,z0,s):
        cyl((cx,cy,z0+.1*s),.6*s,.2*s,mar2,None,24)
        for k in range(8):b=k*math.pi/4;cyl((cx+.45*s*math.cos(b),cy+.45*s*math.sin(b),z0+.2*s+.35*s),.05*s,.7*s,mar,None,8)
        cyl((cx,cy,z0+.95*s),.6*s,.12*s,mar2,None,24);lathe(DOME,z0+1.0*s,mar,cx,cy,.5*s,24);ball((cx,cy,z0+(1.0+2.38*.5)*s+.06*s),(.06*s,)*3,gold)
    for sx in(-1,1):
        for sy in(-1,1):chhatri(sx*2.05,sy*2.05,4.65,1.0)
    for sx in(-1,1):
        for sy in(-1,1):
            x,y=sx*4.75,sy*4.75;cyl((x,y,.9+3.75),.42,7.5,mar,None,24,.3)
            for zz in(3.3,5.8,8.2):cyl((x,y,zz),.6,.16,mar2,None,24);cyl((x,y,zz+.12),.62,.08,mar,None,24)
            chhatri(x,y,8.4,.82)
    for sx in(-1,1):
        x=sx*14;box((x,0,1.4),(4,9,2.8),red,.03);box((x,0,2.9),(4.3,9.3,.2),red,.02)
        for yy in(-3,0,3):lathe(DOME,3.0,mar,x,yy,.75 if yy else 1.0,32)
        for yy in(-3.6,-1.2,1.2,3.6):arch(x-sx*2.0,yy,math.pi/2 if sx<0 else -math.pi/2,.9,.3,1.9,dk,.01)
    birds=[]
    for i in range(8):
        o=mesh('b',[(-.24,0,.1),(0,.05,0),(0,-.05,0),(.24,0,.1)],[(0,1,2),(1,2,3)],dk,None,False);birds.append((o,random.uniform(-6,2),random.uniform(11,14),random.random()*6))
    tc=wt.nodes.new('ShaderNodeTexCoord');sp=wt.nodes.new('ShaderNodeSeparateXYZ');rp=wt.nodes.new('ShaderNodeValToRGB');e=rp.color_ramp.elements;e[0].position=0;e[0].color=(1,.68,.42,1);e[1].position=.7;e[1].color=(.2,.36,.66,1);m=e.new(.25);m.color=(.98,.6,.48,1);m=e.new(.45);m.color=(.55,.5,.66,1)
    wt.links.new(tc.outputs['Generated'],sp.inputs[0]);wt.links.new(sp.outputs[2],rp.inputs[0]);wt.links.new(rp.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.8
    sun((1.2,0,-.62),4.6,(1,.74,.5),.04);C.lens=28
    def pose(f):
        t=ez(f/(N-1))
        if var=='taj_fly':look((-.7+1.4*t,-44+16*t,1.9+1.6*t),(0,0,5.8))
        else:a=-.68+.38*t;r=23-4.5*t;h=2.8+6.5*t;look((r*math.sin(a),-r*math.cos(a),h),(0,0,5.0+1.2*t))
        for o,x,z,p in birds:
            o.location=(x-4+f*.08,-6+p*.4,z+.2*math.sin(f*.1+p));k=.1+.16*math.sin(f*.9+p);o.data.vertices[0].co.z=k;o.data.vertices[3].co.z=k;o.data.update()
if which=='jar':
    sand=mat('sand',(.66,.45,.27),(.46,.29,.16),1.6,.6,.9);ter=mat('ter',(.52,.2,.08),(.34,.12,.05),3.5,.5,.7);st=mat('st',(.62,.5,.36),(.42,.31,.2),2.2,.8,.9);pep=mat('pep',(.055,.03,.018),(.02,.01,.007),40,.9,.55,dist=.01)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=160,y_subdivisions=160,size=40);o=bpy.context.object
    for v in o.data.vertices:
        d=math.hypot(v.co.x,v.co.y);v.co.z=.07*math.sin(v.co.x*1.3+.6*v.co.y)+.05*math.sin(v.co.y*2.1-v.co.x*.4);v.co.z*=min(1,d/3)
    fin(o,sand,None,True)
    prof=[(1.5,-.6),(1.75,0),(1.86,.5),(1.8,1.0),(1.5,1.5),(1.12,1.78),(1.02,1.92),(1.2,2.05),(1.3,2.14),(1.27,2.24),(1.12,2.26),(.98,2.16),(.9,1.95),(1.0,1.75),(1.0,1.3)]
    fi=[]
    for i in range(len(prof)-1):
        g=lambda k:prof[max(0,min(len(prof)-1,k))]
        for j in range(5):
            t=j/5;p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2);fi.append(tuple(.5*(2*p1[k]+(p2[k]-p0[k])*t+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t*t+(3*p1[k]-p0[k]-3*p2[k]+p3[k])*t**3) for k in(0,1)))
    n=72;v=[(r*math.cos(a*2*math.pi/n),r*math.sin(a*2*math.pi/n),z) for r,z in fi for a in range(n)];fa=[(i*n+a,i*n+(a+1)%n,(i+1)*n+(a+1)%n,(i+1)*n+a) for i in range(len(fi)-1) for a in range(n)]
    mesh('jar',v,fa,ter)
    for z,r in((.75,1.87),(1.25,1.71)):
        bpy.ops.mesh.primitive_torus_add(location=(0,0,z),major_radius=r-.02,minor_radius=.035,major_segments=72);fin(bpy.context.object,ter,None,True)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1,location=(0,0,-30));pb=fin(bpy.context.object,pep,None,True);pm=pb.data
    for w in pm.vertices:w.co*=1+.07*math.sin(w.co.x*9+w.co.y*5)*math.sin(w.co.z*8+w.co.y*6)
    def pc(x,y,z,s):o=bpy.data.objects.new('p',pm);L(o);o.location=(x,y,z);o.scale=(s,)*3;o.rotation_euler=[random.random()*6 for _ in range(3)]
    for lay in range(3):
        for i in range(26):
            for j in range(26):
                x=(i-12.5)*.082+(j%2)*.041+random.uniform(-.015,.015);y=(j-12.5)*.074+random.uniform(-.015,.015);d=math.hypot(x,y)
                if d<.93:pc(x,y,1.9+.14*(1-d*d)-lay*.065+random.uniform(-.015,.015),random.uniform(.04,.047))
    cyl((0,0,1.65),.97,.1,pep)
    for i in range(150):
        a=random.gauss(-1.3,.7);d=1.95+abs(random.gauss(0,.7));pc(d*math.cos(a),d*math.sin(a),.05,random.uniform(.04,.047))
    for lay in range(5):
        for i in range(9):
            if lay>=[5,5,4,4,3,3,3,4,4][i]:continue
            box((-7+i*1.75+(lay%2)*.8,4.6,.35+lay*.72),(1.68,1.1,.69),st,.07,None,(0,0,random.uniform(-.02,.02)))
    for x,h in((-4.2,5.2),(3.6,3.0),(6.2,4.3)):
        cyl((x,2.9,h/2),.46,h,st,None,24);box((x,2.9,.15),(1.3,1.3,.4),st,.06)
        if h>4:box((x,2.9,h+.15),(1.3,1.3,.34),st,.06)
    for i in range(14):box((random.uniform(-6,6),random.uniform(.5,3.4)+ (0 if i%2 else 1),.1),[random.uniform(.25,.7) for _ in range(3)],st,.05,None,[random.uniform(-.4,.4) for _ in range(3)])
    bg.inputs[0].default_value=(.42,.55,.78,1);bg.inputs[1].default_value=.55;sun((.95,.1,-.75),4.6,(1,.72,.42),.04);C.lens=34;C.dof.use_dof=True;C.dof.aperture_fstop=.5
    def pose(f):
        t=ez(f/(N-1));a=-.55+.5*t;r=7.4-3.3*t;look((r*math.sin(a),-r*math.cos(a),1.3+3.6*t),(0,0,1.25+.65*t));C.dof.focus_distance=(Vector((0,-.6,2.0))-cam.location).length
S.render.engine='CYCLES';S.cycles.samples=10;S.cycles.use_denoising=True;S.cycles.max_bounces=3;S.render.use_motion_blur=False
S.render.resolution_x=700;S.render.resolution_y=658;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - High Contrast';S.view_settings.exposure=.1
S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=95;S.render.use_persistent_data=False
os.makedirs(outd,exist_ok=True)
for f in ([int(v) for v in sys.argv[3].split(',')] if len(sys.argv)>3 else range(N)):
    if os.path.exists(f'{outd}/{f:04d}.jpg'):continue
    t=time.time();pose(f);S.render.filepath=os.path.abspath(f'{outd}/{f:04d}.jpg');bpy.ops.render.render(write_still=True);print('FR',f,round(time.time()-t,1),flush=True)
