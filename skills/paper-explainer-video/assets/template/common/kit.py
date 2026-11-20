"""各章共用的小部件：镜头标题、聚光灯、流水线方块、表格、公式着色等。"""
from manim import *  # noqa: F401,F403

from .style import *  # noqa: F401,F403

HEAD_Y = 2.88


def heading(text, color=TXT):
    t = T(text, size=36, color=color, weight=BOLD)
    t.move_to([0, HEAD_Y, 0]).to_edge(LEFT, buff=0.55)
    return t


def set_heading(scene, text, color=TXT):
    """切换镜头标题（标题间对象变形，不硬切）。"""
    new = heading(text, color)
    if PPT:
        scene.events.append(dict(type='heading', text=text, t=scene.now))
        scene._heading = new
        return new
    old = getattr(scene, '_heading', None)
    if old is None:
        scene.play(FadeIn(new, shift=0.15 * RIGHT), run_time=0.5)
    else:
        scene.play(ReplacementTransform(old, new), run_time=0.6)
    scene._heading = new
    return new


def spotlight(group, focus, dim=0.3):
    """同一时刻只有一个主角：focus 正常，其余降到 dim 透明度。返回动画列表。"""
    focus_ids = set()
    for f in (focus if isinstance(focus, (list, tuple)) else [focus]):
        for m in f.get_family():
            focus_ids.add(id(m))
    anims = []
    for m in group:
        if id(m) in focus_ids:
            anims.append(m.animate.set_opacity(1))
        else:
            anims.append(m.animate.set_opacity(dim))
    return anims


def flow_box(text, color=SUB, w=2.3, h=1.0, size=28, fill=PANEL, sub=None):
    t = T(text, size=size, color=TXT)
    b = RoundedRectangle(width=w, height=h, corner_radius=0.16, stroke_color=color, stroke_width=3,
                         fill_color=fill, fill_opacity=1)
    g = VGroup(b, t)
    if sub:
        s = T(sub, size=20, color=SUB)
        VGroup(t, s).arrange(DOWN, buff=0.08).move_to(b)
        g.add(s)
    else:
        t.move_to(b)
    return g


def flow_arrow(a, b, color=SUB, buff=0.08, sw=3):
    return Arrow(a.get_right(), b.get_left(), buff=buff, stroke_width=sw, color=color,
                 max_tip_length_to_length_ratio=0.25, tip_length=0.18)


def packet(path_start, path_end, color=ACC, r=0.07):
    return Dot(path_start, radius=r, color=color)


def tbl(rows, col_w, row_h=0.62, size=24, header_color=ACC, first_col_color=SUB):
    """简单表格：rows 为字符串二维列表，第一行是表头。返回 (VGroup 表格, cells[r][c])。"""
    g = VGroup()
    cells = []
    y = 0
    for r, row in enumerate(rows):
        x = 0
        crow = []
        for c, txt in enumerate(row):
            w = col_w[c]
            col = header_color if r == 0 else (first_col_color if c == 0 else TXT)
            if txt and txt.startswith('$'):
                t = M(txt.strip('$'), size=size + 8, color=col)
            else:
                t = T(txt, size=size, color=col, weight=BOLD if r == 0 else NORMAL) if txt else VGroup()
            rect = Rectangle(width=w, height=row_h, stroke_width=1, stroke_color=DIM, fill_opacity=0)
            rect.move_to([x + w / 2, -y - row_h / 2, 0])
            if txt:
                if t.width > w - 0.15:
                    t.scale_to_fit_width(w - 0.15)
                t.move_to(rect)
            cell = VGroup(rect, t)
            crow.append(cell)
            g.add(cell)
            x += w
        cells.append(crow)
        y += row_h
    return g.move_to(ORIGIN), cells


def nail(color=SUB, s=0.35):
    head = Rectangle(width=0.5 * s * 2, height=0.12 * s * 2, fill_color=color, fill_opacity=1, stroke_width=0)
    body = Polygon([-0.08 * s, 0, 0], [0.08 * s, 0, 0], [0, -0.9 * s, 0], fill_color=color, fill_opacity=1,
                   stroke_width=0)
    body.next_to(head, DOWN, buff=0)
    return VGroup(head, body)


def ground(x0=-3, x1=3, y=0, color=SUB):
    line = Line([x0, y, 0], [x1, y, 0], color=color, stroke_width=3)
    ticks = VGroup(*[Line([x, y, 0], [x - 0.18, y - 0.18, 0], color=DIM, stroke_width=2)
                     for x in np.arange(x0 + 0.2, x1, 0.3)])
    return VGroup(line, ticks)


def tag(text, color=ACC, size=22, fill=None):
    t = T(text, size=size, color=BG if fill else color, weight=BOLD)
    b = RoundedRectangle(width=t.width + 0.3, height=t.height + 0.2, corner_radius=0.08,
                         stroke_color=color, stroke_width=2, fill_color=fill or BG, fill_opacity=1)
    t.move_to(b)
    return VGroup(b, t)


def ken_burns(scene, img, dur, scale=1.06):
    """静态原图缓慢推近（每 10 s ≤ 8%），与台词并行时用 rate_func=linear。"""
    scale = min(scale, 1 + 0.08 * dur / 10)
    return img.animate(run_time=dur, rate_func=linear).scale(scale)


# ---------------------------------------------------------------- 原图裁剪
def fig_crop(name, box, height=None, width=None):
    """裁剪论文原图的局部（像素框 x0,y0,x1,y1），缓存为 png。"""
    import os
    from PIL import Image
    root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'figures')
    od = os.path.join(root, 'crops')
    os.makedirs(od, exist_ok=True)
    out = os.path.join(od, f"{name.split('.')[0]}_{'_'.join(map(str, box))}.png")
    if not os.path.exists(out):
        Image.open(os.path.join(root, name)).crop(box).save(out)
    im = ImageMobject(out)
    if height:
        im.height = height
    if width:
        im.width = width
    return im


def framed(im, color=SUB, buff=0.04):
    return Group(im, SurroundingRectangle(im, buff=buff, corner_radius=0.05, stroke_color=color, stroke_width=2))


# ---------------------------------------------------------------- 闭环总图
LOOP = ['现状', '痛点', '现有方法\n为何不行', '关键洞察', '设计决策', '实验证据', '局限\n（回扣痛点）']


def loop_diagram(w=1.62, h=1.05, size=24):
    cells = VGroup()
    for name in LOOP:
        t = T(name, size=size, color=TXT, line_spacing=0.8)
        b = RoundedRectangle(width=w, height=h, corner_radius=0.14, stroke_color=DIM, stroke_width=2.5,
                             fill_color=PANEL, fill_opacity=1)
        t.move_to(b)
        cells.add(VGroup(b, t))
    cells.arrange(RIGHT, buff=0.3)
    arrows = VGroup(*[Arrow(cells[i].get_right(), cells[i + 1].get_left(), buff=0.03, stroke_width=3, color=DIM,
                            max_tip_length_to_length_ratio=0.4, tip_length=0.14) for i in range(len(cells) - 1)])
    a = cells[-1].get_bottom()
    b = cells[0].get_bottom()
    back = VMobject(stroke_color=DIM, stroke_width=3).set_points_as_corners(
        [a, a + DOWN * 0.55, b + DOWN * 0.55, b + DOWN * 0.04])
    tip = ArrowTriangleFilledTip(color=DIM, length=0.16, width=0.16).rotate(PI / 2).move_to(b + DOWN * 0.1)
    lbl = T('闭环', size=22, color=SUB).move_to((a + b) / 2 + DOWN * 0.8)
    return VGroup(cells, arrows, VGroup(back, tip), lbl)


def light_cell(cell, color=ACC):
    return [cell[0].animate.set_stroke(color, 4).set_fill(color, 0.22), cell[1].animate.set_color(TXT)]


# ---------------------------------------------------------------- 四单元表（方案 §2.2）
# TODO(每篇论文改)：与 方案.md §2.2 的单元表一致；列宽之和 ≈ 13
UNIT_ROWS = [
    ['', '痛点', '现有方法为何不行', '洞察', '设计', '证据'],
    ['A', '…', '…', '…', '…', '图 …'],
    ['B', '…', '…', '…', '…', '图 …'],
    ['C', '…', '…', '…', '…', '表 …'],
]
UNIT_W = [0.7, 2.6, 3.0, 2.6, 2.3, 2.1]


def unit_table(size=22):
    g, cells = tbl(UNIT_ROWS, UNIT_W, row_h=0.66, size=size)
    for r in range(1, len(UNIT_ROWS)):
        for c in range(1, 6):
            cells[r][c][1].set_opacity(0.0)
    return g, cells


def unit_reveal(cells, col, color):
    """点亮四单元表的一列。"""
    anims = []
    for r in range(1, len(UNIT_ROWS)):
        anims += [cells[r][col][1].animate.set_opacity(1).set_color(TXT),
                  cells[r][col][0].animate.set_fill(color, 0.16)]
    anims.append(cells[0][col][0].animate.set_fill(color, 0.35))
    return anims


def rel_rect(im, x0, y0, x1, y1, color=ACC, sw=4):
    """论文原图上的相对框：x 从左、y 从上，取值 0–1（框选局部用）。"""
    ul = im.get_corner(UL)
    w, h = im.width, im.height
    r = Rectangle(width=(x1 - x0) * w, height=(y1 - y0) * h, color=color, stroke_width=sw)
    r.move_to(ul + np.array([(x0 + x1) / 2 * w, -(y0 + y1) / 2 * h, 0]))
    return r
