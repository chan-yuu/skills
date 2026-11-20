import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common.base import *  # noqa: F401,F403,E402
from common.kit import *  # noqa: F401,F403,E402
from common.dviz import *  # noqa: F401,F403,E402


def rel_rect(im, x0, y0, x1, y1, color=ACC, sw=4):
    """图片上的相对框（x 从左、y 从上，0–1）。"""
    ul = im.get_corner(UL)
    w, h = im.width, im.height
    r = Rectangle(width=(x1 - x0) * w, height=(y1 - y0) * h, color=color, stroke_width=sw)
    r.move_to(ul + np.array([(x0 + x1) / 2 * w, -(y0 + y1) / 2 * h, 0]))
    return r


def algo_block(lines, size=22, hl=()):
    g = VGroup()
    for i, (indent, s) in enumerate(lines):
        t = T(s, size=size, color=ACC if i in hl else TXT)
        g.add(t)
    g.arrange(DOWN, aligned_edge=LEFT, buff=0.14)
    for (indent, _), t in zip(lines, g):
        t.shift(RIGHT * 0.45 * indent)
    bg = SurroundingRectangle(g, buff=0.25, color=DIM, corner_radius=0.1, fill_color=PANEL, fill_opacity=1)
    return VGroup(bg, g)


class Ch5Method(VScene):
    CH = 5
    CH_TITLE = '方法'

    def construct(self):
        self.chapter_card('AC-MPC：可微 MPC 做演员的最后一层')
        self.nav([4])
        self.s51()
        self.s52()
        self.s53()
        self.s54()
        self.s55()
        self.s56()
        self.clear_stage()

    # ------------------------------------------------------------------ 5.1
    def s51(self):
        set_heading(self, '5.1  架构：AC-MLP 对比 AC-MPC')
        self.src('§III-F 图 1')
        a = self.fig('fig1a.jpg', width=6.0)
        b = self.fig('fig1b.jpg', width=6.0)
        Group(a, b).arrange(RIGHT, buff=0.35).move_to([0, -0.25, 0])
        fa, fb = framed(a), framed(b)
        la = T('AC-MLP（基线）', size=24, color=SUB).next_to(a, UP, buff=0.1)
        lb = T('AC-MPC（本文）', size=24, color=ACC).next_to(b, UP, buff=0.1)
        with self.say('5.1.1') as v:
            self.play(FadeIn(fa), FadeIn(la), run_time=0.7)
            v.until('多层感知机')
            ra = rel_rect(a, 0.34, 0.56, 0.71, 0.97, color=POL)
            self.play(Create(ra), run_time=0.6)
            v.until('A C M L P')
            self.play(FadeIn(fb), FadeIn(lb), run_time=0.7)
        with self.say('5.1.2') as v:
            v.until('代价图')
            rc = rel_rect(b, 0.11, 0.56, 0.47, 0.98, color=ACC)
            self.play(FadeOut(ra), Create(rc), run_time=0.5)
            self.cam(center=b.get_center() + DOWN * 0.8 + RIGHT * 0.2, width=8.0, run_time=1.6)
            v.until('可微 M P C')
            rd = rel_rect(b, 0.49, 0.6, 0.93, 0.94, color=KIN)
            self.play(Create(rd), run_time=0.5)
            v.until('当前状态')
            rs = rel_rect(b, 0.63, 0.45, 0.72, 0.62, color=SAFE)
            self.play(Create(rs), run_time=0.5)
        with self.say('5.1.3') as v:
            self.cam_reset(run_time=1.2)
            rcr = rel_rect(b, 0.1, 0.12, 0.43, 0.5, color=SUB)
            rca = rel_rect(a, 0.1, 0.12, 0.43, 0.5, color=SUB)
            self.play(Create(rcr), Create(rca), run_time=0.6)
        self.play(FadeOut(Group(fa, fb, la, lb, rc, rd, rs, rcr, rca)), run_time=0.5)

    # ------------------------------------------------------------------ 5.2
    def s52(self):
        set_heading(self, '5.2  训练与部署')
        self.src('§III-F 式 7 · 算法 1')
        e7 = M(r'u_k\sim\mathcal N\{', r'\mathrm{diffMPC}(x_k,Q(s_k),p(s_k))', r',\ ', r'\Sigma', r'\}', size=42)
        e7.move_to([0, 2.0, 0])
        e7[1].set_color(KIN)
        e7[3].set_color(POL)
        t7 = T('式 7', size=22, color=SUB).next_to(e7, RIGHT, buff=0.3)
        ctr = np.array([-3.6, -0.3, 0])
        mean = Dot(ctr, color=KIN, radius=0.1)
        ml = T('MPC 的解', size=22, color=KIN).next_to(mean, UP, buff=0.15)
        rng = np.random.default_rng(5)
        cloud = VGroup(*[Dot(ctr + np.array([*rng.normal(0, 0.45, 2), 0]), radius=0.04, color=POL) for _ in range(40)])
        tl = T('训练：加高斯噪声探索', size=24, color=POL).next_to(cloud, DOWN, buff=0.35)
        dl = T('部署：直接用 MPC 的解', size=24, color=SAFE).move_to(tl)
        with self.say('5.2.1') as v:
            v.until('高斯')
            self.play(Write(e7), FadeIn(t7), run_time=1.2)
            v.until('均值')
            self.play(FadeIn(mean, scale=2), FadeIn(ml), Indicate(e7[1], color=KIN), run_time=0.7)
            v.until('方差')
            self.play(LaggedStart(*[FadeIn(d) for d in cloud], lag_ratio=0.02), Indicate(e7[3], color=POL),
                      FadeIn(tl), run_time=0.9)
        with self.say('5.2.2') as v:
            v.until('不再采样')
            self.play(FadeOut(cloud), ReplacementTransform(tl, dl), mean.animate.set_color(SAFE), run_time=0.8)
        alg = algo_block([
            (0, '算法 1  AC-MPC'),
            (0, 'for i = 0, 1, 2, …'),
            (1, '按式 7 采集轨迹 D_i'),
            (1, '计算回报 R̂_k、优势 Â_k（用 V）'),
            (1, 'PPO 策略梯度 + diffMPC 反向传播 → 更新代价图'),
            (1, '均方误差回归 → 更新值函数 V'),
        ], size=22).move_to([2.6, 0.05, 0])
        with self.say('5.2.3') as v:
            self.play(FadeIn(alg), run_time=0.6)
            v.until('只是')
            self.play(alg[1][4].animate.set_color(ACC), run_time=0.4)
            self.play(Circumscribe(alg[1][4], color=ACC), run_time=0.8)
            v.until('代价是')
            cost = tag('每次前向 / 反向都要解一次优化问题', color=VIOL, size=22).next_to(alg, DOWN, buff=0.2)
            self.play(FadeIn(cost), run_time=0.5)
        self.play(FadeOut(VGroup(e7, t7, mean, ml, dl, alg, cost)), run_time=0.5)

    # ------------------------------------------------------------------ 5.3
    def s53(self):
        set_heading(self, '5.3  神经代价图')
        self.src('§III-G')
        eq = M(r'Q(s_k)=\mathrm{diag}\big(Q(s_k)_{x_1},\ldots,R(s_k)_{u_1},\ldots\big)', size=36).move_to([-2.6, 2.0, 0])
        eqp = M(r'p(s_k)=\big[p(s_k)_{x_1},\ldots,p(s_k)_{u_1},\ldots\big]', size=36).next_to(eq, DOWN, buff=0.2).align_to(eq, LEFT)
        n = 6
        cells = VGroup(*[Square(0.42, stroke_width=1, stroke_color=DIM) for _ in range(n * n)]).arrange_in_grid(n, n, buff=0)
        cells.move_to([-4.0, -1.0, 0])
        diag = VGroup(*[cells[i * n + i] for i in range(n)])
        zeros = VGroup(*[T('0', size=16, color=DIM).move_to(cells[i * n + j]) for i in range(n) for j in range(n) if i != j])
        cl = T('Q：只学对角线', size=22, color=ACC).next_to(cells, UP, buff=0.12)
        with self.say('5.3.1') as v:
            v.until('对角矩阵')
            self.play(Write(eq), FadeIn(cells), FadeIn(cl), run_time=1.0)
            self.play(LaggedStart(*[c.animate.set_fill(ACC, 0.7) for c in diag], lag_ratio=0.15), FadeIn(zeros), run_time=1.0)
            v.until('p 是')
            self.play(Write(eqp), run_time=0.8)
        sa = Axes(x_range=[-6, 6, 2], y_range=[0, 1.1, 0.5], x_length=4.2, y_length=2.2, tips=False,
                  axis_config=dict(color=DIM, stroke_width=1.2)).move_to([0.6, -0.9, 0])
        sg = sa.plot(lambda z: 1 / (1 + np.exp(-z)) * 0.9 + 0.05, color=KIN, stroke_width=4)
        lo = DashedLine(sa.c2p(-6, 0.05), sa.c2p(6, 0.05), color=VIOL, stroke_width=2)
        hi = DashedLine(sa.c2p(-6, 0.95), sa.c2p(6, 0.95), color=VIOL, stroke_width=2)
        lol = T('下界 0.1', size=20, color=VIOL).next_to(lo, RIGHT, buff=0.1)
        hil = T('上界 100000', size=20, color=VIOL).next_to(hi, RIGHT, buff=0.1)
        sl = T('sigmoid 输出层', size=22, color=KIN).next_to(sa, UP, buff=0.1)
        with self.say('5.3.2') as v:
            v.until('降低')
            self.play(Indicate(diag, color=ACC), run_time=0.7)
            v.until('sigmoid')
            self.play(Create(sa), Create(sg), FadeIn(sl), run_time=0.9)
            v.until('下界')
            self.play(Create(lo), Create(hi), FadeIn(lol), FadeIn(hil), run_time=0.7)
        net = VGroup(flow_box('观测 s_k', color=SUB, w=1.8, h=0.7, size=22), flow_box('512', color=POL, w=1.0, h=0.7, size=22),
                     flow_box('512', color=POL, w=1.0, h=0.7, size=22), flow_box('sigmoid', color=KIN, w=1.4, h=0.7, size=22),
                     flow_box('2T(n_x + n_u) 个系数', color=ACC, w=3.0, h=0.7, size=22)).arrange(RIGHT, buff=0.3)
        net.move_to([0, -2.45, 0])
        if net.width > 12.6:
            net.scale_to_fit_width(12.6)
        nar = VGroup(*[flow_arrow(net[i], net[i + 1], buff=0.04, sw=2) for i in range(4)])
        with self.say('5.3.3') as v:
            v.until('两层')
            self.play(LaggedStart(*[FadeIn(b) for b in net], lag_ratio=0.15), *[GrowArrow(a) for a in nar], run_time=1.0)
            v.until('对角这个')
            k = tag('对角 = 能学起来的关键（见 6.2）', color=ACC, size=22).move_to([4.8, 0.3, 0])
            self.play(FadeIn(k), Indicate(diag, color=ACC), run_time=0.7)
        self.play(FadeOut(VGroup(eq, eqp, cells, zeros, cl, sa, sg, lo, hi, lol, hil, sl, net, nar, k)), run_time=0.5)

    # ------------------------------------------------------------------ 5.4
    def s54(self):
        set_heading(self, '5.4  模型预测价值扩展 MPVE')
        self.src('§III-H 式 9 · 算法 2 · 表 III')
        pts = [np.array([-5.4 + 1.5 * k, 1.35 + 0.25 * np.sin(1.1 * k), 0]) for k in range(5)]
        cur = Dot(pts[0], color=TXT, radius=0.09)
        xs = VGroup(*[xmark(ACC, s=0.11, sw=4).move_to(p) for p in pts[1:]])
        lab = VGroup(*[M(rf'\hat s_{k}', size=28, color=ACC).next_to(p, UP, buff=0.12) for k, p in enumerate(pts[1:], 1)])
        vend = T('V̂(ŝ_H)', size=22, color=KIN).next_to(pts[-1], RIGHT, buff=0.25)
        with self.say('5.4.1') as v:
            self.play(FadeIn(cur), run_time=0.4)
        e9 = M(r'\frac1H\sum_{t=0}^{H-1}\Big(V(\hat s_t)-\big(', r'\sum_{k=t}^{H-1}\gamma^{k-t}\hat r_k', r'+',
               r'\gamma^H\hat V(\hat s_H)', r'\big)\Big)^2', size=40).move_to([0, -0.3, 0])
        e9[1].set_color(ACC)
        e9[3].set_color(KIN)
        t9 = T('式 9', size=22, color=SUB).next_to(e9, RIGHT, buff=0.3)
        with self.say('5.4.2') as v:
            v.until('H 步')
            self.play(LaggedStart(*[FadeIn(x, scale=1.6) for x in xs], lag_ratio=0.2), FadeIn(lab), run_time=1.0)
            v.until('式九')
            self.play(Write(e9), FadeIn(t9), run_time=1.6)
            v.until('预测奖励之和')
            br = Brace(VGroup(*xs[1:]), DOWN, color=ACC)
            self.play(Indicate(e9[1], color=ACC), GrowFromCenter(br), run_time=0.8)
            v.until('末端')
            self.play(Indicate(e9[3], color=KIN), FadeIn(vend), run_time=0.7)
        with self.say('5.4.3') as v:
            v.until('T D k')
            tk = tag('TD k 技巧：每个预测点都给一个多步目标', color=ACC, size=22).next_to(e9, DOWN, buff=0.3)
            self.play(FadeIn(tk), run_time=0.5)
            v.until('免费')
            free = tag('不需要额外推演：预测是免费的', color=SAFE, size=22).next_to(tk, DOWN, buff=0.15)
            self.play(FadeIn(free), run_time=0.5)
        tb, cells = tbl([['方法（2M 步）', '训练时间', '推理时间'], ['AC-MPC', '50 分钟', '不变'], ['AC-MPC-MPVE', '1 小时 19 分钟', '不变']],
                        [3.0, 2.8, 2.0], row_h=0.5, size=22)
        tb.move_to([-1.6, -1.8, 0])
        with self.say('5.4.4') as v:
            self.play(FadeOut(VGroup(tk, free)), VGroup(e9, t9).animate.shift(UP * 0.3), run_time=0.5)
            v.until('训练时间')
            self.play(FadeIn(tb), run_time=0.6)
            v.until('推理时间')
            self.play(*[cells[r][2][0].animate.set_fill(SAFE, 0.25) for r in (1, 2)], run_time=0.5)
        self.play(FadeOut(VGroup(cur, xs, lab, vend, br, e9, t9, tb)), run_time=0.5)

    # ------------------------------------------------------------------ 5.5
    def s55(self):
        set_heading(self, '5.5  评论家和代价是什么关系？')
        self.src('§V-F 式 11–13')
        l1 = M(r'\pi^*(x_0)=\arg\min_u', r'\sum_{k=0}^{\infty} l(x_k,u_k)', size=38)
        l2 = M(r'=\arg\min_u', r'\sum_{k=0}^{N-1} l(x_k,u_k)', r'+', r'\sum_{k=N}^{\infty} l(x_k,u_k)', size=38)
        l3 = M(r'=\arg\min_u', r'\sum_{k=0}^{N-1} l(x_k,u_k)', r'-', r'V^*(x_N)', size=38)
        l2[3].set_color(VIOL)
        l3[3].set_color(KIN)
        stack = VGroup(l1, l2).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([-1.5, 1.05, 0])
        l3.move_to(l2, aligned_edge=LEFT)
        with self.say('5.5.1') as v:
            self.play(Write(l1), run_time=1.2)
        with self.say('5.5.2') as v:
            v.until('拆成两段')
            self.play(Write(l2), run_time=1.2)
            v.until('尾巴')
            self.play(Indicate(l2[3], color=VIOL), run_time=0.7)
            v.until('恰好就是')
            self.play(TransformMatchingTex(l2, l3), run_time=1.2)
        ty = M(r'V(f(\tau_{N-1}))\approx V(f(d))', r'+', r'\tau_{N-1}^T H_V\tau_{N-1}', r'+', r'\Delta_V\tau_{N-1}', size=36)
        ty.move_to([0, -0.65, 0])
        ty[2].set_color(ACC)
        ty[4].set_color(SAFE)
        e12 = M(r'\Delta_V=\frac{\partial V}{\partial x_N}\,[A_{N-1},B_{N-1}]', size=34, color=SAFE)
        e13 = M(r'H_V=\begin{bmatrix}A_{N-1}^T\\B_{N-1}^T\end{bmatrix}\frac{\partial^2V}{\partial x_N^2}[A_{N-1},B_{N-1}]', size=34, color=ACC)
        eqs = VGroup(e12, e13).arrange(RIGHT, buff=0.8).move_to([0, -1.85, 0])
        l12 = T('式 12', size=20, color=SUB).next_to(e12, DOWN, buff=0.08)
        l13 = T('式 13', size=20, color=SUB).next_to(e13, DOWN, buff=0.08)
        with self.say('5.5.3') as v:
            v.until('泰勒')
            self.play(Write(ty), run_time=1.3)
            v.until('一阶项')
            self.play(Indicate(ty[4], color=SAFE), FadeIn(e12), FadeIn(l12), run_time=0.9)
            v.until('二阶项')
            self.play(Indicate(ty[2], color=ACC), FadeIn(e13), FadeIn(l13), run_time=0.9)
        hyp = VGroup(M(r'Q_N\ \leftrightarrow\ H_V', size=40, color=ACC), M(r'p_N\ \leftrightarrow\ \Delta_V', size=40, color=SAFE)
                     ).arrange(RIGHT, buff=1.2)
        hb = SurroundingRectangle(hyp, buff=0.25, color=ACC, corner_radius=0.1)
        hg = VGroup(hb, hyp).move_to([0, 0.15, 0])
        note = T('推导假设：动力学二阶导 = 0', size=22, color=SUB).next_to(hg, DOWN, buff=0.15)
        with self.say('5.5.4') as v:
            v.until('假说')
            self.play(FadeOut(VGroup(l1, l3)), ty.animate.move_to([0, 1.6, 0]), run_time=0.6)
            self.play(FadeIn(hg, scale=1.05), run_time=0.7)
            self.sfx('ding', db=-8)
            v.until('假设')
            self.play(FadeIn(note), run_time=0.5)
        self.play(FadeOut(VGroup(ty, eqs, l12, l13, hg, note)), run_time=0.5)

    # ------------------------------------------------------------------ 5.6
    def s56(self):
        set_heading(self, '5.6  示意：短时域 + 终端价值')
        self.src('示意仿真（非论文数据）· §V-I 末段')
        P, ax = phase_axes(w=6.6, h=4.2)
        P.move_to([-2.6, -0.3, 0])
        vc = value_contours(ax)
        vl = T('值函数等高线', size=20, color=CYAN).next_to(ax.c2p(-3.0, -0.3), UP, buff=0.05)
        runs = [(mpc_run(2, False), POL, 'N=2，无终端代价'), (mpc_run(2, True), ACC, 'N=2 + 终端价值'),
                (mpc_run(5, False), KIN, 'N=5，无终端代价')]
        paths = [phase_path(ax, r['X'], c) for r, c, _ in runs]
        start = Dot(ax.c2p(-3, 0), color=TXT, radius=0.08)
        bx = Axes(x_range=[0, 3, 1], y_range=[0, 600, 200], x_length=3.6, y_length=2.6, tips=False,
                  axis_config=dict(color=DIM, stroke_width=1.2)).move_to([4.4, 0.35, 0])
        bt = T('累计代价（越低越好）', size=20, color=SUB).next_to(bx, UP, buff=0.12)
        bars, bl = VGroup(), VGroup()
        for i, (r, c, name) in enumerate(runs):
            h = bx.c2p(0, r['J'])[1] - bx.c2p(0, 0)[1]
            b = Rectangle(width=0.7, height=h, fill_color=c, fill_opacity=0.85, stroke_width=0).move_to(bx.c2p(i + 0.5, 0), aligned_edge=DOWN)
            bars.add(b)
            bl.add(VGroup(T(f"{r['J']:.0f}", size=22, color=c, weight=BOLD).next_to(b, UP, buff=0.05),
                          T(['N=2', 'N=2+V', 'N=5'][i], size=18, color=c).next_to(bx.c2p(i + 0.5, 0), DOWN, buff=0.1)))
        leg = VGroup(*[T(name, size=20, color=c) for _, c, name in runs]).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
        leg.move_to(ax.c2p(-3.2, 1.75), aligned_edge=UL)
        with self.say('5.6.1') as v:
            self.play(Create(ax), FadeIn(P[1:]), FadeIn(start), FadeIn(vc), FadeIn(vl), run_time=0.9)
            v.until('没有终端代价')
            self.play(Create(paths[0], rate_func=linear), FadeIn(leg[0]), run_time=2.2)
            self.play(Create(bx), FadeIn(bt), GrowFromEdge(bars[0], DOWN), FadeIn(bl[0]), run_time=0.7)
        with self.say('5.6.2') as v:
            v.until('海森')
            self.play(Create(paths[1], rate_func=linear), FadeIn(leg[1]), run_time=2.4)
            v.until('完全一样')
            self.play(GrowFromEdge(bars[1], DOWN), FadeIn(bl[1]), run_time=0.6)
            same = T('N=2+V = 无限时域最优（LQR）', size=20, color=ACC).next_to(bx, DOWN, buff=0.45)
            self.play(FadeIn(same), run_time=0.4)
        with self.say('5.6.3') as v:
            v.until('拉长时域')
            self.play(Create(paths[2], rate_func=linear), FadeIn(leg[2]), GrowFromEdge(bars[2], DOWN), FadeIn(bl[2]), run_time=2.0)
            v.until('计算量')
            cc = tag('但计算量随时域上升（见表 V）', color=VIOL, size=22).next_to(same, DOWN, buff=0.2)
            self.play(FadeIn(cc), run_time=0.5)
            v.until('这就是')
            self.play(Circumscribe(VGroup(bars[1], bl[1]), color=ACC), run_time=0.9)
