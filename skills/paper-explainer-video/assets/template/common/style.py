"""视觉规范（方案 §4.1）：配色、字体、字号、安全区。"""
import os

from manim import *  # noqa: F401,F403

BG = "#0e1217"
PANEL = "#171d25"
PANEL2 = "#1f2731"
TXT = "#e9edf2"
SUB = "#aab4bf"
DIM = "#5d6976"
SAFE = "#3ddc84"      # 绿 = 安全（配 ✓ / 实线）
VIOL = "#ff5f5f"      # 红 = 违反（配 ✗ / 斜线）
KIN = "#4da3ff"       # 蓝 = 运动学层
DYN = "#ffa94d"       # 橙 = 动力学层
POL = "#9aa5b1"       # 灰 = RL 策略
ACC = "#ffd166"       # 强调黄
OPN = "#c792ea"       # “我们的观点”标签
CYAN = "#5ee0e6"

# 本片专用的深色填充（PPT 亮色模式下自动换成浅色）
KIN_FILL = "#16273a"
DYN_FILL = "#33240f"
KIN_LIGHT = "#9fc9ff"
BLACKBOX = "#05070a"

# ---- PPT 模式（PPT=1）：正式汇报用亮色主题，画面内不画标题 / 角标，由 PPT 原生文字显示
PPT = os.environ.get('PPT') == '1'
if PPT:
    BG = "#ffffff"
    PANEL = "#f2f4f7"
    PANEL2 = "#e6eaf0"
    TXT = "#1b2430"
    SUB = "#4a5565"
    DIM = "#9aa3ae"
    SAFE = "#2e7d32"
    VIOL = "#c62828"
    KIN = "#1f5fad"
    DYN = "#d9730d"
    POL = "#6b7785"
    ACC = "#a67c00"
    OPN = "#7b3fa0"
    CYAN = "#00838f"
    KIN_FILL = "#e3edf9"
    DYN_FILL = "#fbeedd"
    KIN_LIGHT = "#5b8fd1"
    BLACKBOX = "#2a3340"

FONT = "Noto Sans CJK SC"
FS_BODY = 34
FS_SMALL = 28
FS_HUD = 24
FS_TITLE = 52
FS_MATH = 44

# 安全区（Manim 单位，画面 14.22 × 8）
SUB_TOP = -2.98          # 字幕区上沿：内容不得低于此
HUD_Y = 3.62             # 顶部导航中心
CONTENT_TOP = 3.15


def T(s, size=FS_BODY, color=TXT, weight=NORMAL, **kw):
    return Text(s, font=FONT, font_size=size, color=color, weight=weight, **kw)


def M(*s, size=FS_MATH, color=TXT, **kw):
    return MathTex(*s, font_size=size, color=color, **kw)


def box(w, h, color=SUB, fill=PANEL, r=0.14, sw=2, op=1.0):
    return RoundedRectangle(width=w, height=h, corner_radius=r, stroke_color=color, stroke_width=sw,
                            fill_color=fill, fill_opacity=op)


def label_box(text, color=SUB, w=None, h=0.8, size=FS_SMALL, fill=PANEL, tcolor=TXT, sw=2.5):
    t = T(text, size=size, color=tcolor)
    ww = w or t.width + 0.5
    b = box(ww, h, color=color, fill=fill, sw=sw)
    t.move_to(b)
    return VGroup(b, t)


def check_mark(color=SAFE, s=0.32):
    return VMobject(stroke_color=color, stroke_width=7).set_points_as_corners(
        [[-0.5 * s, 0, 0], [-0.15 * s, -0.38 * s, 0], [0.55 * s, 0.45 * s, 0]])


def cross_mark(color=VIOL, s=0.3):
    return VGroup(Line([-s / 2, -s / 2, 0], [s / 2, s / 2, 0], color=color, stroke_width=7),
                  Line([-s / 2, s / 2, 0], [s / 2, -s / 2, 0], color=color, stroke_width=7))


def hatch(mob, color=VIOL, spacing=0.16, sw=2, opacity=0.55):
    """斜线填充（违反区域的冗余编码，色盲友好）。mob 为矩形类对象。"""
    x0, y0 = mob.get_corner(DL)[:2]
    x1, y1 = mob.get_corner(UR)[:2]
    w, h = x1 - x0, y1 - y0
    lines = VGroup()
    k = -h
    while k < w:
        a = np.array([x0 + max(k, 0), y0 + max(-k, 0), 0])
        L = min(w - max(k, 0), h - max(-k, 0))
        if L > 0:
            lines.add(Line(a, a + np.array([L, L, 0]), stroke_width=sw, color=color, stroke_opacity=opacity))
        k += spacing
    return lines
