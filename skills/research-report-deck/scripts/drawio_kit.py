#!/usr/bin/env python3
"""生成 .drawio 示意图并导出 PNG / SVG，直接放进 PPT。

按 draw-science skill 的做法画图：先写“图的约定”（一句话要说明什么、读图方向、网格、
连线走廊、每条边的含义），再放节点，最后连线；连线先试直连，其次一折、两折。详见 references/media.md 第 3 节。

配色与 PPT 正文一致（只用三种主色 + 灰）：
  深蓝 #072C7F：主流程、关键模块（hero 用浅蓝底 + 粗深蓝边 + 深蓝粗体字）；
  红   #C00000：本页要强调的位置（加约束的地方、出问题的假设），一张图里最多两处；
  黑   #000000：普通文字；灰 #7F7F7F / #F2F2F2：输入、环境、反馈等次要元素。
字体：'Microsoft YaHei,Noto Sans CJK SC'。本机已装微软雅黑（~/.local/share/fonts/microsoft-yahei）时导出直接用雅黑，
与 PPT 正文一致；没装时回退到 Noto Sans CJK SC（只写 Microsoft YaHei 而本机没装时，西文会落到衬线体）。
公式用 MathJax：\\( ... \\)，save() 自动打开 math。

尺寸：画布像素 = PPT 上的摆放英寸 × 96，1:1 摆放时 22 px ≈ 16.5 磅（正文最小 16 磅）。整页宽 1140 px，
半页宽约 520 px。所有坐标、宽高取 10 的倍数。

用法：
    import sys; sys.path.insert(0, '<skill>/scripts'); from drawio_kit import *
    cells = [band('b', 0, 0, 1140, 110), lane_label('lt', '训练', 0, 0, 80, 110),
             node('a', '策略', 100, 30, 160, 60, 'hero'), node('b', 'PD 控制', 300, 30, 160, 60),
             edge('e', 'a', 'b')]
    p = save('d1.drawio', '示意图', cells, 1140, 120); qa(p); export(p, 'assets/dia')
"""
import os
import subprocess
from xml.sax.saxutils import escape

FONT = 'Microsoft YaHei,Noto Sans CJK SC'
CORES = os.environ.get('ERD_CORES', '0-7,10,11,14-29')
BLUE, RED, BLACK, GREY, LINE = '#072C7F', '#C00000', '#000000', '#7F7F7F', '#404040'
BAND_FILL = '#F3F6FB'

# 节点种类：(填充, 边框, 边框宽, 字色, 粗体)
KIND = {
    'step': ('#FFFFFF', BLUE, 1.5, BLACK, 0),        # 普通处理步骤
    'hero': ('#E6ECF7', BLUE, 2.5, BLUE, 1),         # 本图的主角
    'key': ('#FFFFFF', RED, 2.5, RED, 1),            # 本页强调：加约束的位置、出问题的假设
    'data': ('#F2F2F2', GREY, 1.25, BLACK, 0),       # 输入、环境、数据
}
QA_SCRIPT = os.path.expanduser('~/.claude/skills/draw-science/scripts/qa_drawio.py')


def _lab(s):
    return escape(s.replace('\n', '<br>'))


def _cell(i, label, style, x, y, w, h, parent='1'):
    return (f'<mxCell id="{i}" value="{_lab(label)}" style="{style}" vertex="1" parent="{parent}">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')


def node(i, label, x, y, w, h, kind='step', size=22, dashed=False, extra=''):
    """流程节点。一个框最多两行字（用 \\n 换行）；放不下就加宽框或缩短文字，不要靠自动折行。"""
    fill, stroke, sw, fc, bold = KIND[kind]
    st = (f'rounded=1;arcSize=10;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};strokeWidth={sw};'
          f'fontFamily={FONT};fontSize={size};fontColor={fc};fontStyle={bold};spacing=6;'
          f'{"dashed=1;dashPattern=8 5;" if dashed else ""}{extra}')
    return _cell(i, label, st, x, y, w, h)


def label(i, s, x, y, w, h, size=20, color=BLACK, bold=False, italic=False, align='center', valign='middle', extra=''):
    """独立的文字格（连线说明、注释、强调标签）。长连线、折线的说明一律用它，不写在连线上。"""
    style_bits = (1 if bold else 0) + (2 if italic else 0)
    st = (f'text;html=1;whiteSpace=wrap;strokeColor=none;fillColor=none;align={align};verticalAlign={valign};'
          f'fontFamily={FONT};fontSize={size};fontColor={color};fontStyle={style_bits};spacing=2;{extra}')
    return _cell(i, s, st, x, y, w, h)


def band(i, x, y, w, h, fill=BAND_FILL):
    """浅色分区底（例如“训练”“执行”两条泳道），无边框。"""
    # align=left;verticalAlign=top 让 draw-science 的 qa_drawio.py 把它识别为背景容器（宽 ≥ 220、高 ≥ 140 时）
    st = f'rounded=1;arcSize=3;whiteSpace=wrap;html=1;fillColor={fill};strokeColor=none;align=left;verticalAlign=top;'
    return _cell(i, '', st, x, y, w, h)


def lane_label(i, s, x, y, w, h, size=24):
    return label(i, s, x, y, w, h, size=size, color=BLUE, bold=True)


def edge(i, s, t, dashed=False, color=LINE, width=1.75, exit=None, entry=None, points=None, extra=''):
    """连线：正交、实心箭头、不带文字（说明用 label()）。points 只在必须绕开障碍时给，最多两折。"""
    st = (f'edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;endArrow=block;endFill=1;'
          f'endSize=7;strokeColor={color};strokeWidth={width};{"dashed=1;dashPattern=6 4;" if dashed else ""}')
    if exit:
        st += f'exitX={exit[0]};exitY={exit[1]};exitDx=0;exitDy=0;'
    if entry:
        st += f'entryX={entry[0]};entryY={entry[1]};entryDx=0;entryDy=0;'
    st += extra
    pts = ''
    if points:
        pts = '<Array as="points">' + ''.join(f'<mxPoint x="{px}" y="{py}"/>' for px, py in points) + '</Array>'
    return (f'<mxCell id="{i}" value="" style="{st}" edge="1" parent="1" source="{s}" target="{t}">'
            f'<mxGeometry relative="1" as="geometry">{pts}</mxGeometry></mxCell>')


def save(path, name, cells, page_w, page_h):
    body = '\n'.join(cells)
    xml = (f'<mxfile host="drawio"><diagram name="{escape(name)}" id="d{abs(hash(name)) % 10**8}">'
           f'<mxGraphModel dx="{page_w}" dy="{page_h}" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" '
           f'page="1" pageScale="1" pageWidth="{page_w}" pageHeight="{page_h}" math="1" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>\n'
           f'{body}\n</root></mxGraphModel></diagram></mxfile>')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(xml)
    import xml.dom.minidom
    xml.dom.minidom.parse(path)
    return path


def qa(path):
    """跑 draw-science 的 qa_drawio.py（网格、端点、穿线、标签长度）；返回输出文字。没有该脚本时跳过。"""
    if not os.path.exists(QA_SCRIPT):
        return '（未找到 draw-science 的 qa_drawio.py，跳过）'
    r = subprocess.run(['taskset', '-c', CORES, 'python3', QA_SCRIPT, path], capture_output=True, text=True)
    return (r.stdout + r.stderr).strip()


def export(path, out_dir, scale=2):
    """导出 PNG（scale 倍）和 SVG；返回 PNG 路径。PPT 里按“画布宽 / 96”英寸摆放。"""
    os.makedirs(out_dir, exist_ok=True)
    name = os.path.splitext(os.path.basename(path))[0]
    png, svg = os.path.join(out_dir, name + '.png'), os.path.join(out_dir, name + '.svg')
    for fmt, out, extra in (('png', png, ['-s', str(scale)]), ('svg', svg, [])):
        subprocess.run(['taskset', '-c', CORES, 'drawio', '-x', '-f', fmt, *extra, '-b', '8', '-o', out, path],
                       check=True, capture_output=True)
    return png
