#!/usr/bin/env python3
"""从论文 PDF 裁剪原文图 / 表 / 算法框（300 dpi PNG）。

两种用法：
  1) 列出 MinerU 识别到的图表位置（帮助写裁剪清单）：
       python crop_figs.py list <content_list.json>
     输出：类型、页码 page_idx（从 0 开始）、bbox（0–1000 归一化坐标）、图注前 60 字。

  2) 按清单裁剪：
       python crop_figs.py crop <paper.pdf> <figs.json> <输出目录>
     figs.json 形如 {"fig1": [3, [92, 78, 863, 352]], "alg1": [4, [150, 224, 508, 650]]}
     含义：名字 -> [页码(从0开始), [x0, y0, x1, y1]]，坐标为 0–1000 的页面比例。

裁剪经验（务必目检 contact sheet）：
  - MinerU 的 bbox 常常切掉图例、坐标轴标签或子图标题：上下各放宽 5–20。
  - 跨两栏的算法框只取算法所在的那一栏，否则会混进正文。
  - 同一张图被拆成多个子图块时，取它们的并集。
  - 裁剪后运行 `python crop_figs.py sheet <输出目录>` 生成 contact.jpg，逐张检查。
需要：pymupdf、pillow
"""
import json
import os
import sys


def cmd_list(path):
    data = json.load(open(path))
    for b in data:
        if b.get('type') in ('image', 'chart', 'table', 'code'):
            cap = b.get('image_caption') or b.get('chart_caption') or b.get('table_caption') or b.get('code_caption') or ['']
            print(b['type'], b['page_idx'], b.get('bbox'), str(cap[:1])[:60])


def cmd_crop(pdf, spec, outdir):
    import pymupdf
    os.makedirs(outdir, exist_ok=True)
    doc = pymupdf.open(pdf)
    for name, (page, box) in json.load(open(spec)).items():
        pg = doc[page]
        W, H = pg.rect.width, pg.rect.height
        r = pymupdf.Rect(box[0] / 1000 * W, box[1] / 1000 * H, box[2] / 1000 * W, box[3] / 1000 * H)
        pg.get_pixmap(dpi=300, clip=r).save(os.path.join(outdir, f'{name}.png'))
        print('saved', name)


def cmd_sheet(outdir):
    from PIL import Image, ImageDraw
    fs = sorted(f for f in os.listdir(outdir) if f.endswith('.png'))
    tiles = []
    for f in fs:
        im = Image.open(os.path.join(outdir, f)).convert('RGB')
        im.thumbnail((600, 420))
        c = Image.new('RGB', (610, 450), 'white')
        c.paste(im, (5, 25))
        ImageDraw.Draw(c).text((5, 5), f, fill='red')
        tiles.append(c)
    rows = (len(tiles) + 3) // 4
    sheet = Image.new('RGB', (610 * 4, 450 * max(rows, 1)), 'white')
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % 4) * 610, (i // 4) * 450))
    out = os.path.join(outdir, 'contact.jpg')
    sheet.save(out, quality=80)
    print('wrote', out)


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    {'list': lambda: cmd_list(sys.argv[2]),
     'crop': lambda: cmd_crop(sys.argv[2], sys.argv[3], sys.argv[4]),
     'sheet': lambda: cmd_sheet(sys.argv[2])}[sys.argv[1]]()
