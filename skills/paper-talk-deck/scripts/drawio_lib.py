#!/usr/bin/env python3
"""生成 .drawio 示意图的小工具（用户自己在 draw.io 里打开、调整、导出后放进 PPT）。

在 PPT 里，需要自绘的示意图只留一行灰色提示「此处插入：<文件名>.drawio」（spec 中用 PH(file, h)），
图本身用这个工具生成 .drawio 文件，放在输出目录的 drawio/ 子文件夹。

用法示例（见 references/example_PIGDreamer/drawio/ 里的 4 个成品）：

    from drawio_lib import box, edge, txt, line, save, BLUE, PURP, GREY, ORNG
    cells = [box('o', '观测 o_t', 40, 80, color=GREY), box('wm', '朴素世界模型', 260, 80),
             edge('e1', 'o', 'wm')]
    save('d1_示例.drawio', '示例', cells)

约定：字体 Microsoft YaHei 18 号；蓝色 = 只看观测 / 部署时可用，紫色 = 特权 / 只在训练时用，
灰色 = 输入数据，橙色 = 输出 / 重建。保存后用 python -c "import xml.dom.minidom as m; m.parse('x.drawio')" 校验 XML。
"""
from xml.sax.saxutils import escape

F = 'fontFamily=Microsoft YaHei;fontSize=18;'
BLUE = 'fillColor=#dae8fc;strokeColor=#6c8ebf;'
PURP = 'fillColor=#e1d5e7;strokeColor=#9673a6;'
GREY = 'fillColor=#f5f5f5;strokeColor=#666666;'
ORNG = 'fillColor=#ffe6cc;strokeColor=#d79b00;'


def box(i, label, x, y, w=150, h=60, color=BLUE, extra=''):
    return (f'<mxCell id="{i}" value="{escape(label)}" style="rounded=1;whiteSpace=wrap;html=1;{color}{F}{extra}" vertex="1" parent="1">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')


def txt(i, label, x, y, w=200, h=40, extra=''):
    return (f'<mxCell id="{i}" value="{escape(label)}" style="text;html=1;align=center;verticalAlign=middle;{F}{extra}" vertex="1" parent="1">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')


def edge(i, s, t, label='', extra=''):
    return (f'<mxCell id="{i}" value="{escape(label)}" style="endArrow=classic;html=1;rounded=0;{F}{extra}" edge="1" parent="1" source="{s}" target="{t}">'
            f'<mxGeometry relative="1" as="geometry"/></mxCell>')


def line(i, x1, y1, x2, y2, extra='endArrow=none;'):
    return (f'<mxCell id="{i}" value="" style="html=1;{extra}" edge="1" parent="1"><mxGeometry relative="1" as="geometry">'
            f'<mxPoint x="{x1}" y="{y1}" as="sourcePoint"/><mxPoint x="{x2}" y="{y2}" as="targetPoint"/></mxGeometry></mxCell>')


def group(i, x, y, w, h, color='#9673a6'):
    """虚线框，用来圈出「只在训练时使用」之类的区域。"""
    return (f'<mxCell id="{i}" value="" style="rounded=1;whiteSpace=wrap;html=1;fillColor=none;dashed=1;strokeColor={color};" vertex="1" parent="1">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')


def save(path, name, cells):
    body = '\n'.join(cells)
    xml = (f'<mxfile host="drawio"><diagram name="{escape(name)}" id="d{abs(hash(name)) % 10**8}">'
           '<mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" '
           'page="1" pageScale="1" pageWidth="1100" pageHeight="700" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>\n'
           f'{body}\n</root></mxGraphModel></diagram></mxfile>')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(xml)
    import xml.dom.minidom
    xml.dom.minidom.parse(path)
    print('wrote', path)
