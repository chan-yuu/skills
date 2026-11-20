"""示意仿真（common/dint.py）的绘制：一维赛道、输入曲线、相平面、值函数等高线。"""
import numpy as np
from manim import *  # noqa: F401,F403

from . import dint as D
from .style import *  # noqa: F401,F403

_C = {}


def cached(key, fn):
    if key not in _C:
        _C[key] = fn()
    return _C[key]


def track_run(plan_umax=1.0, wind=0.35):
    return cached(('track', plan_umax, wind), lambda: D.track(plan_umax=plan_umax, wind=wind))


def mpc_run(N=2, terminal=False):
    return cached(('mpc', N, terminal), lambda: D.mpc(QN=D.P_INF if terminal else None, N=N))


# ---------------------------------------------------------------- 赛道
GATE_X, WALL_X = 4.0, 4.3


def drone_icon(color=TXT, s=0.32):
    body = RoundedRectangle(width=s * 1.2, height=s * 0.32, corner_radius=0.04, fill_color=color, fill_opacity=1,
                            stroke_width=0)
    arms = VGroup(*[Line([-s * 0.9, 0, 0], [s * 0.9, 0, 0], stroke_width=3, color=color)])
    rot = VGroup(*[Ellipse(width=s * 0.75, height=s * 0.14, color=color, stroke_width=2).move_to([x, s * 0.16, 0])
                   for x in (-s * 0.9, s * 0.9)])
    return VGroup(arms, body, rot)


def track_world(width=11.0):
    """一维赛道：x ∈ [-0.3, 4.8]，门在 4.0，墙在 4.3。返回 (VGroup, NumberLine)。"""
    nl = NumberLine(x_range=[-0.3, 4.8, 1], length=width, color=DIM, stroke_width=2, include_ticks=False)
    start = Line(nl.n2p(0) + UP * 0.5, nl.n2p(0) + DOWN * 0.1, color=SUB, stroke_width=3)
    gate = VGroup(Line(nl.n2p(GATE_X) + UP * 0.05, nl.n2p(GATE_X) + UP * 1.0, color=ACC, stroke_width=5),
                  Line(nl.n2p(GATE_X) + UP * 1.0 + LEFT * 0.12, nl.n2p(GATE_X) + UP * 1.0 + RIGHT * 0.12,
                       color=ACC, stroke_width=5))
    wall = Rectangle(width=0.22, height=1.3, fill_color=SUB, fill_opacity=0.5, stroke_color=SUB, stroke_width=2)
    wall.move_to(nl.n2p(WALL_X) + RIGHT * 0.11 + UP * 0.6)
    hatch = VGroup(*[Line(wall.get_corner(DL) + UP * k * 0.2, wall.get_corner(DL) + UP * (k * 0.2 + 0.22) + RIGHT * 0.22,
                          stroke_width=1.5, color=DIM) for k in range(6)])
    lab = VGroup(T('起点', size=20, color=SUB).next_to(start, DOWN, buff=0.12),
                 T('终点门', size=20, color=ACC).next_to(gate, UP, buff=0.08),
                 T('墙', size=20, color=SUB).next_to(wall, UP, buff=0.08))
    return VGroup(nl, start, gate, wall, hatch, lab), nl


def u_axes(w=5.0, h=1.7, tmax=6.0):
    ax = Axes(x_range=[0, tmax, 1], y_range=[-1.5, 1.5, 1], x_length=w, y_length=h, tips=False,
              axis_config=dict(color=DIM, stroke_width=1.2))
    lim = VGroup(DashedLine(ax.c2p(0, 1), ax.c2p(tmax, 1), color=VIOL, stroke_width=2, dash_length=0.08),
                 DashedLine(ax.c2p(0, -1), ax.c2p(tmax, -1), color=VIOL, stroke_width=2, dash_length=0.08))
    lab = VGroup(M(r'u', size=30, color=SUB).next_to(ax.y_axis, LEFT, buff=0.1),
                 T('上限', size=18, color=VIOL).next_to(ax.c2p(tmax, 1), RIGHT, buff=0.08),
                 T('下限', size=18, color=VIOL).next_to(ax.c2p(tmax, -1), RIGHT, buff=0.08),
                 T('时间', size=18, color=DIM).next_to(ax.x_axis.get_end(), DOWN, buff=0.08))
    return VGroup(ax, lim, lab), ax


def series(ax, t, y, color, sw=3, every=2, ymin=-9, ymax=9):
    pts = [ax.c2p(a, np.clip(b, ymin, ymax)) for a, b in zip(t[::every], y[::every])]
    return VMobject(stroke_color=color, stroke_width=sw).set_points_as_corners(pts)


# ---------------------------------------------------------------- 相平面
PX, PV = (-3.3, 0.7), (-0.4, 1.8)


def phase_axes(w=6.0, h=3.6):
    ax = Axes(x_range=[PX[0], PX[1], 1], y_range=[PV[0], PV[1], 0.5], x_length=w, y_length=h, tips=False,
              axis_config=dict(color=DIM, stroke_width=1.2))
    lab = VGroup(T('位置', size=20, color=SUB).next_to(ax.x_axis.get_end(), DOWN, buff=0.1),
                 T('速度', size=20, color=SUB).next_to(ax.c2p(PX[0], PV[1]), RIGHT, buff=0.1))
    goal = Star(n=5, outer_radius=0.12, color=ACC, fill_opacity=1).move_to(ax.c2p(0, 0))
    return VGroup(ax, lab, goal), ax


def value_contours(ax, levels=(2, 8, 20, 40, 70, 105), color=CYAN):
    """值函数 V(x) = xᵀPx 的等高椭圆（无限时域代价到终点）。"""
    P = D.P_INF
    w, U = np.linalg.eigh(P)
    g = VGroup()
    for i, c in enumerate(levels):
        th = np.linspace(0, 2 * np.pi, 120)
        pts = []
        for a in th:
            z = np.array([np.cos(a) / np.sqrt(w[0] / c), np.sin(a) / np.sqrt(w[1] / c)])
            x = U @ z
            x = np.clip(x, [PX[0], PV[0]], [PX[1], PV[1]])
            pts.append(ax.c2p(*x))
        g.add(VMobject(stroke_color=color, stroke_width=1.5, stroke_opacity=0.55 - 0.06 * i).set_points_smoothly(pts))
    return g


def phase_path(ax, X, color, sw=4, every=1):
    pts = [ax.c2p(*np.clip(x, [PX[0], PV[0]], [PX[1], PV[1]])) for x in X[::every]]
    return VMobject(stroke_color=color, stroke_width=sw).set_points_as_corners(pts)


def xmark(color=TXT, s=0.09, sw=3):
    return VGroup(Line([-s, -s, 0], [s, s, 0], stroke_width=sw, color=color),
                  Line([-s, s, 0], [s, -s, 0], stroke_width=sw, color=color))
