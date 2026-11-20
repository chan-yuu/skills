"""二维输入平面几何：输入方框 ∩ 安全半平面 a·u ≥ b（第 0、2、3、5 章共用）。"""
import numpy as np
from manim import *  # noqa: F401,F403

from .style import *  # noqa: F401,F403


def clip_poly(poly, a, b):
    """Sutherland–Hodgman：用 a·u ≥ b 裁剪多边形（二维点列表）。"""
    out = []
    n = len(poly)
    for i in range(n):
        P, Q = np.array(poly[i]), np.array(poly[(i + 1) % n])
        fp, fq = a @ P - b, a @ Q - b
        if fp >= 0:
            out.append(P)
        if fp * fq < 0:
            t = fp / (fp - fq)
            out.append(P + t * (Q - P))
    return out


class InputPlane(VGroup):
    """输入平面坐标系 + 方框（输入上下界）。坐标单位：u_v、u_θ。"""

    def __init__(self, lim=3.0, size=4.6, box=(2.0, 2.0), **kw):
        super().__init__(**kw)
        self.lim = lim
        self.ax = Axes(x_range=[-lim, lim, 1], y_range=[-lim, lim, 1], x_length=size, y_length=size, tips=False,
                       axis_config=dict(color=DIM, stroke_width=1.5))
        self.xl = M(r'u_v', size=30, color=SUB).next_to(self.ax.x_axis.get_end(), RIGHT, buff=0.1)
        self.yl = M(r'u_\theta', size=30, color=SUB).next_to(self.ax.y_axis.get_end(), UP, buff=0.1)
        self.box = self.make_box(*box)
        self.add(self.ax, self.xl, self.yl, self.box)

    def make_box(self, bx, by):
        ax = self.ax
        r = Polygon(ax.c2p(-bx, -by), ax.c2p(bx, -by), ax.c2p(bx, by), ax.c2p(-bx, by), stroke_color=SUB,
                    stroke_width=3, fill_color=SUB, fill_opacity=0.12)
        return r

    def halfplane(self, a, b, color=SAFE, opacity=0.18):
        a = np.array(a, float)
        L = self.lim
        sq = [np.array(p, float) for p in [(-L, -L), (L, -L), (L, L), (-L, L)]]
        pts = clip_poly(sq, a, b)
        if len(pts) < 3:      # 不与视窗相交：退化成零面积三角形（避免空对象导致 become 对齐失败）
            c = self.ax.c2p(L, L)
            fill = Polygon(c, c + RIGHT * 1e-4, c + UP * 1e-4, stroke_width=0, fill_color=color, fill_opacity=0)
        else:
            fill = Polygon(*[self.ax.c2p(*p) for p in pts], stroke_width=0, fill_color=color, fill_opacity=opacity)
        # 边界线 a·u = b
        d = np.array([-a[1], a[0]]) / np.linalg.norm(a)
        p0 = a * b / (a @ a)
        line = Line(self.ax.c2p(*(p0 - 6 * d)), self.ax.c2p(*(p0 + 6 * d)), color=color, stroke_width=4)
        line = self._clip_line(line)
        return VGroup(fill, line)

    def _clip_line(self, line):
        # 把直线裁到坐标区内
        L = self.lim
        p, q = [np.array(self.ax.p2c(x)) for x in (line.get_start(), line.get_end())]
        ts = [0.0, 1.0]
        d = q - p
        t0, t1 = 0.0, 1.0
        for k in range(2):
            if abs(d[k]) < 1e-9:
                continue
            ta, tb = (-L - p[k]) / d[k], (L - p[k]) / d[k]
            t0, t1 = max(t0, min(ta, tb)), min(t1, max(ta, tb))
        if t0 >= t1:
            c = self.ax.c2p(L, L)
            return Line(c, c + RIGHT * 1e-4, color=line.get_color(), stroke_width=0)
        return Line(self.ax.c2p(*(p + t0 * d)), self.ax.c2p(*(p + t1 * d)), color=line.get_color(), stroke_width=4)

    def pt(self, u, color=ACC, r=0.09):
        return Dot(self.ax.c2p(*u), radius=r, color=color)


def project(u0, a, b):
    a = np.array(a, float)
    u0 = np.array(u0, float)
    if a @ u0 >= b:
        return u0
    return u0 + (b - a @ u0) / (a @ a) * a


def safe_dash(p, q, color=ACC):
    """零长度时退化为不可见短线（DashedLine 零长度会产生空对象，导致 always_redraw 的 become 失败）。"""
    p, q = np.array(p), np.array(q)
    if np.linalg.norm(q - p) < 0.05:
        return Line(p, p + RIGHT * 1e-3, stroke_width=0, color=color)
    return DashedLine(p, q, color=color)
