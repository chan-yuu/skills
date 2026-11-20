"""每章 12 帧联系表：~/.venvs/manim/bin/python build/qa_sheets.py [Scene ...] → build/check/sheet_<Scene>.png"""
import json, subprocess, sys, os
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common.project import chapters
mod = {c['scene']: c['module'] for c in chapters()}
names = sys.argv[1:] or list(mod)
os.makedirs('build/check', exist_ok=True)
for sc in names:
    d = json.load(open(f'build/timeline/{sc}_15fps.json'))
    vs = [e for e in d['events'] if e['type']=='voice']
    n = 12
    pick = [vs[round(i*(len(vs)-1)/(n-1))] for i in range(n)] if len(vs) >= n else vs
    ts = sorted(set(round(e['t']+e['dur']-0.4,2) for e in pick))
    v = f'build/media_ql/{sc}/videos/{mod[sc]}/480p15/{sc}.mp4'
    ims = []
    for t in ts:
        out = f'build/check/{sc}_{t}.png'
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',v,'-frames:v','1',out])
        im = Image.open(out); ImageDraw.Draw(im).text((5,460), f'{t}', fill='yellow'); ims.append(im)
    w,h = ims[0].size; cols = 3; rows = (len(ims)+cols-1)//cols
    c = Image.new('RGB',(w*cols,h*rows))
    for i,im in enumerate(ims): c.paste(im,((i%cols)*w,(i//cols)*h))
    c.save(f'build/check/sheet_{sc}.png')
