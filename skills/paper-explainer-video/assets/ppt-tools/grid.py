import json, sys, os
from PIL import Image, ImageDraw
d = sys.argv[1]; key = sys.argv[2] if len(sys.argv) > 2 else 'poster'
S = json.load(open(os.path.join(d, 'shots.json')))
ims = []
for s in S:
    im = Image.open(os.path.join('/home/cyun/Project/claude_project/w4/汇报PPT', s[key])).convert('RGB').resize((427, 240))
    ImageDraw.Draw(im).text((6, 4), f"{s['id']} {s['dur']}s {'OPN' if s['opinion'] else ''}", fill=(200, 0, 0))
    ims.append(im)
cols = 4
for p in range(0, len(ims), 16):
    ch = ims[p:p + 16]; rows = (len(ch) + cols - 1) // cols
    c = Image.new('RGB', (427 * cols + 3 * cols, 243 * rows), (120, 120, 120))
    for i, im in enumerate(ch): c.paste(im, ((i % cols) * 430, (i // cols) * 243))
    c.save(os.path.join(d, f'grid_{key}_{p // 16}.png'))
print(len(ims))
