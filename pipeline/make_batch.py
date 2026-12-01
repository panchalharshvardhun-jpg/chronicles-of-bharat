"""Render a batch, add the first-frame cover, and write finished reels to media/.

Usage:  python3 pipeline/make_batch.py batches/batchNN.py [id1,id2,...|all] [--skip-render]

Each reel dict in the batch file must have:
  id, title, music, moff, scenes            (used by render.py)
  cover: ["LINE ONE", "LINE TWO"]           (banner on the first frame; keep each line <= 18 chars)
Output: media/<id>.mp4 (full quality) and media/<id>.jpg (cover image, for reference)
"""
import sys, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cairo
import render as R

ROOT = R.ROOT; MEDIA = os.path.join(ROOT, "media"); os.makedirs(MEDIA, exist_ok=True)
PAR = None

def cover(rid, l1, l2, t=2.0):
    global PAR
    if PAR is None: PAR = R.parchment()
    src = os.path.join(R.OUT, f"{rid}.mp4"); bg = os.path.join(R.CACHE, f"bg_{rid}.png"); cv = os.path.join(R.CACHE, f"cover_{rid}.png")
    subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(t),'-i',src,'-frames:v','1',bg], check=True)
    s = cairo.ImageSurface.create_from_png(bg); cr = cairo.Context(s); W, H = R.W, R.H
    cr.save(); cr.rectangle(0,1425,W,H-1425); cr.clip(); cr.set_source_surface(PAR,0,0); cr.paint(); cr.restore()
    R.rrect(cr,50,1010,W-100,420,36); R.setc(cr,R.INK,1.0); cr.fill()
    R.rrect(cr,50,1010,W-100,420,36); cr.set_line_width(8); R.setc(cr,R.SAF); cr.stroke()
    R.text_c(cr,l1,W/2,1135,"Anton",118,R.PAPER_L,maxw=900)
    R.text_c(cr,l2,W/2,1290,"Anton",118,R.SAF,maxw=900)
    R.text_c(cr,"WATCH TILL THE END",W/2,1520,"Montserrat",40,R.INK,True)
    s.write_to_png(cv)
    out = os.path.join(MEDIA, f"{rid}.mp4")
    subprocess.run(['ffmpeg','-loglevel','error','-y','-loop','1','-framerate','30','-t','0.1','-i',cv,'-i',src,
      '-filter_complex','[0:v]format=yuv420p,setsar=1[c];[1:v]setsar=1[v];[c][v]concat=n=2:v=1:a=0[vo];anullsrc=r=48000:cl=stereo,atrim=0:0.1[s];[s][1:a]concat=n=2:v=0:a=1[ao]',
      '-map','[vo]','-map','[ao]','-c:v','libx264','-preset','veryfast','-crf','19','-r','30','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',out], check=True)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',cv,'-q:v','2',os.path.join(MEDIA,f"{rid}.jpg")], check=True)
    return out

if __name__ == "__main__":
    reels = R.load_batch(sys.argv[1])
    ids = sys.argv[2].split(',') if len(sys.argv) > 2 and sys.argv[2] != 'all' else [r['id'] for r in reels]
    skip = '--skip-render' in sys.argv
    for r in reels:
        if r['id'] not in ids: continue
        if not skip or not os.path.exists(os.path.join(R.OUT, f"{r['id']}.mp4")):
            R.render(r, None)
        l1, l2 = r['cover']
        print(r['id'], '->', cover(r['id'], l1, l2), flush=True)
