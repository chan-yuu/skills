#!/usr/bin/env python3
"""把公式渲染成 PNG（matplotlib mathtext，Computer Modern 字体）。

用法：
  python render_eq.py <eqs.json> <输出目录>
  eqs.json 形如 {"eq5": "$V^{*}_R(s)=\\max_{a\\in A}\\left[R(s,a)+\\gamma\\sum_{s'}P(s'|s,a)V^{*}_R(s')\\right]\\qquad(5)$"}
  （JSON 里反斜杠要写两遍；也可以写成 Python 文件后 json.dump。）

固定参数：fontsize=22、dpi=200。build_deck.py 按「像素/200 × 1.05」英寸放置，
这样公式字号约 23 pt，与 18 号正文协调——不要改这两个数，除非同时改 build_deck.py 的 EQS。

mathtext 不支持、会直接报错的写法（用替代写法）：
  \\Big( \\Big| \\bigg     -> \\left( ... \\right)，单独的竖线用 \\vert
  \\begin{cases}            -> 拆成两张图（如 eq6a / eq6b），每张写一种情况
  \\underbrace \\text       -> 去掉 underbrace，在讲解里说明；\\text{} 改成 \\mathrm{}
  \\operatorname            -> \\mathrm
  \\middle|                 -> \\vert
公式末尾写上原文编号 \\qquad(5)，便于讲解时引用；按正文含义整理过的公式，在讲解和附录里说明。
渲染后把所有 PNG 拼起来目检一次：python render_eq.py --sheet <输出目录>
需要：matplotlib、pillow
"""
import json
import os
import sys


def render(spec, outdir):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams['mathtext.fontset'] = 'cm'
    os.makedirs(outdir, exist_ok=True)
    eqs = json.load(open(spec, encoding='utf-8'))
    bad = []
    for k, v in eqs.items():
        fig = plt.figure(figsize=(0.01, 0.01))
        fig.text(0, 0, v, fontsize=22)
        try:
            fig.savefig(os.path.join(outdir, f'{k}.png'), dpi=200, bbox_inches='tight', pad_inches=0.06, facecolor='white')
        except Exception as e:  # mathtext 语法错误
            bad.append((k, str(e).splitlines()[-1]))
        plt.close(fig)
    print(f'rendered {len(eqs) - len(bad)}/{len(eqs)}')
    for k, e in bad:
        print('  FAILED', k, e)


def sheet(outdir):
    from PIL import Image
    fs = sorted(f for f in os.listdir(outdir) if f.endswith('.png'))
    ims = [Image.open(os.path.join(outdir, f)) for f in fs]
    W = max(i.width for i in ims)
    H = sum(i.height + 10 for i in ims)
    s = Image.new('RGB', (W, H), 'white')
    y = 0
    for i in ims:
        s.paste(i, (0, y))
        y += i.height + 10
    s.thumbnail((1600, 4000))
    out = os.path.join(outdir, 'eqsheet.png')
    s.save(out)
    print('wrote', out)


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--sheet':
        sheet(sys.argv[2])
    elif len(sys.argv) == 3:
        render(sys.argv[1], sys.argv[2])
    else:
        print(__doc__)
        sys.exit(1)
