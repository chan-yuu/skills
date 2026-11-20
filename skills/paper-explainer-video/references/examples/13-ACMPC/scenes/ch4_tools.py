import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common.base import *  # noqa: F401,F403,E402
from common.kit import *  # noqa: F401,F403,E402
from common import dint as D  # noqa: E402
from common.dviz import xmark  # noqa: E402


class Ch4Tools(VScene):
    CH = 4
    CH_TITLE = '必要工具'

    def construct(self):
        self.chapter_card('演员—评论家 · 可微 MPC · 价值扩展')
        self.nav([4])
        self.s41()
        self.s42()
        self.s43()
        self.clear_stage()

    def s41(self):
        set_heading(self, '4.1  演员—评论家与 PPO')
        self.src('§III-E 式 5–6')
        e5 = M(r'R(\tau)=\sum_{k=0}^{\infty}\gamma^k r(s_k,a_k)', size=42).move_to([-3.4, 1.6, 0])
        terms = VGroup(*[M(rf'\gamma^{k}r_{k}', size=34, color=ACC).set_opacity(0.95 ** (k * 3)) for k in range(5)])
        terms.arrange(RIGHT, buff=0.35).next_to(e5, DOWN, buff=0.35)
        t5 = T('式 5', size=22, color=SUB).next_to(e5, RIGHT, buff=0.3)
        with self.say('4.1.1') as v:
            v.until('折扣回报')
            self.play(Write(e5), FadeIn(t5), run_time=1.0)
            self.play(LaggedStart(*[FadeIn(tt, shift=0.1 * RIGHT) for tt in terms], lag_ratio=0.2), run_time=0.9)
            self.play(*[tt.animate.set_opacity(max(0.15, 0.8 ** (k * 2))) for k, tt in enumerate(terms)], run_time=0.5)
        e6 = M(r'\nabla_\theta J=\frac1N\sum_i\sum_k', r'\nabla_\theta\log\pi_\theta(a_k|s_k)', r'\,A_\omega(s_k,a_k)',
               size=40).move_to([0.3, -0.5, 0])
        e6[2].set_color(ACC)
        ea = M(r'A=r+\gamma V_\omega(s_{k+1})-V_\omega(s_k)', size=36, color=ACC).next_to(e6, DOWN, buff=0.3)
        t6 = T('式 6', size=22, color=SUB).next_to(e6, RIGHT, buff=0.3)
        actor = flow_box('演员 π_θ', color=POL, w=2.2, h=0.8, size=24).move_to([3.8, 1.9, 0])
        critic = flow_box('评论家 V_ω', color=KIN, w=2.2, h=0.8, size=24).move_to([3.8, 0.95, 0])
        with self.say('4.1.2') as v:
            self.play(FadeIn(actor), FadeIn(critic), run_time=0.5)
            v.until('式六')
            self.play(Write(e6), FadeIn(t6), run_time=1.3)
            v.until('优势就是')
            self.play(Indicate(e6[2], color=ACC), Write(ea), run_time=1.1)
        # 高斯采样：均值 = 演员输出
        ax = NumberLine(x_range=[-3, 3, 1], length=4.6, color=DIM, include_ticks=False).move_to([-3.3, -2.3, 0])
        curve = FunctionGraph(lambda x: 0.9 * np.exp(-x ** 2 / 0.6), x_range=[-2.3, 2.3], color=POL)
        curve.stretch_to_fit_width(4.0).move_to(ax.n2p(0) + UP * 0.45)
        mean = DashedLine(ax.n2p(0), ax.n2p(0) + UP * 1.0, color=ACC)
        ml = T('均值 = 演员输出（可导）', size=22, color=ACC).next_to(curve, RIGHT, buff=0.3)
        rng = np.random.default_rng(1)
        smp = VGroup(*[Dot(ax.n2p(float(np.clip(rng.normal(0, 0.55), -2.2, 2.2))), radius=0.05, color=TXT) for _ in range(14)])
        with self.say('4.1.3') as v:
            v.until('高斯')
            self.play(Create(ax), Create(curve), run_time=0.6)
            v.until('均值')
            self.play(Create(mean), FadeIn(ml), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(d, scale=2) for d in smp], lag_ratio=0.08), run_time=0.8)
        self.play(FadeOut(VGroup(e5, terms, t5, e6, ea, t6, actor, critic, ax, curve, mean, ml, smp)), run_time=0.5)

    def s42(self):
        set_heading(self, '4.2  可微 MPC：对“求解”求导')
        self.src('§III-F · 文献 [31] · 示意仿真（非论文数据）')
        x0 = np.array([-0.5, 0.0])
        S = np.linspace(0, 1.5, 151)
        sols = D.u0_of_scale(x0, S)
        U0 = np.array([u for u, _ in sols])
        PR = [p for _, p in sols]
        # 左：相平面（局部放大）
        pa = Axes(x_range=[-0.52, -0.46, 0.02], y_range=[-0.02, 0.22, 0.1], x_length=5.0, y_length=3.4, tips=False,
                  axis_config=dict(color=DIM, stroke_width=1.2)).move_to([-3.6, 0.0, 0])
        pl = VGroup(T('位置', size=20, color=SUB).next_to(pa.x_axis.get_end(), DOWN, buff=0.08),
                    T('速度', size=20, color=SUB).next_to(pa.c2p(-0.52, 0.22), RIGHT, buff=0.1))
        st = ValueTracker(0.0)

        def k_of():
            return int(np.clip(round(st.get_value() / 0.01), 0, len(S) - 1))

        cur = Dot(pa.c2p(*x0), color=TXT, radius=0.08)
        cl = T('当前状态', size=20, color=TXT).next_to(cur, DOWN, buff=0.1)

        def pred():
            P = PR[k_of()]
            pts = [pa.c2p(*p) for p in P]
            line = VMobject(stroke_color=ACC, stroke_width=3).set_points_as_corners(pts)
            return VGroup(DashedVMobject(line, num_dashes=10), *[xmark(ACC, s=0.08).move_to(p) for p in pts[1:]])
        pr = always_redraw(pred)
        prl = T('两步预测 ✕', size=20, color=ACC).move_to(pa.c2p(-0.47, 0.2))
        # 右：u0*(s)
        ua = Axes(x_range=[0, 1.5, 0.5], y_range=[0, 1.2, 0.5], x_length=5.0, y_length=3.0, tips=False,
                  axis_config=dict(color=DIM, stroke_width=1.2, include_numbers=False)).move_to([3.0, 0.1, 0])
        ul = VGroup(M(r'u_0^*', size=34, color=KIN).next_to(ua.y_axis.get_end(), LEFT, buff=0.1),
                    T('终端权重 s', size=22, color=SUB).next_to(ua.x_axis.get_end(), DOWN, buff=0.1))
        lim = DashedLine(ua.c2p(0, 1), ua.c2p(1.5, 1), color=VIOL, stroke_width=2)
        liml = T('输入上限', size=18, color=VIOL).next_to(ua.c2p(0, 1), UP, buff=0.05).shift(RIGHT * 0.5)
        ucurve = VMobject(stroke_color=KIN, stroke_width=4).set_points_as_corners([ua.c2p(s, u) for s, u in zip(S, U0)])
        drawn = always_redraw(lambda: VMobject(stroke_color=KIN, stroke_width=4).set_points_as_corners(
            [ua.c2p(s, u) for s, u in zip(S[:k_of() + 2], U0[:k_of() + 2])]))
        dot = always_redraw(lambda: Dot(ua.c2p(S[k_of()], U0[k_of()]), color=ACC, radius=0.08))

        def tangent():
            k = k_of()
            a, b = max(0, k - 3), min(len(S) - 1, k + 3)
            g = (U0[b] - U0[a]) / (S[b] - S[a])
            p = np.array([S[k], U0[k]])
            d = np.array([1.0, g]) / np.hypot(1.0, g) * 0.35
            return Line(ua.c2p(*(p - d)), ua.c2p(*(p + d)), color=ACC, stroke_width=4)
        tg = always_redraw(tangent)
        sv = VGroup(T('s =', size=24, color=SUB), DecimalNumber(0, num_decimal_places=2, font_size=30, color=ACC))
        sv.arrange(RIGHT, buff=0.12).next_to(ua, DOWN, buff=0.45).shift(LEFT * 1.3)
        sv[1].add_updater(lambda m: m.set_value(S[k_of()]))
        gv = VGroup(M(r'\partial u_0^*/\partial s =', size=30, color=SUB), DecimalNumber(0, num_decimal_places=2, font_size=30, color=ACC))
        gv.arrange(RIGHT, buff=0.12).next_to(sv, RIGHT, buff=0.6)

        def grad():
            k = k_of()
            a, b = max(0, k - 3), min(len(S) - 1, k + 3)
            return (U0[b] - U0[a]) / (S[b] - S[a])
        gv[1].add_updater(lambda m: m.set_value(grad()))
        with self.say('4.2.1') as v:
            mp = flow_box('MPC 求解', color=KIN, w=2.4, h=0.9, size=26).move_to([0, 0.4, 0])
            inp = T('参数 Q, p', size=24, color=ACC).next_to(mp, LEFT, buff=1.0)
            out = M(r'u^*', size=40, color=KIN).next_to(mp, RIGHT, buff=1.0)
            a1 = Arrow(inp.get_right(), mp.get_left(), buff=0.1, color=SUB)
            a2 = Arrow(mp.get_right(), out.get_left(), buff=0.1, color=SUB)
            q = M(r'\frac{\partial u^*}{\partial (Q,p)}\ ?', size=40, color=ACC).next_to(mp, DOWN, buff=0.5)
            self.play(FadeIn(VGroup(inp, mp, out, a1, a2)), run_time=0.7)
            v.until('能不能')
            self.play(Write(q), run_time=0.8)
        with self.say('4.2.2') as v:
            self.play(FadeOut(VGroup(inp, mp, out, a1, a2, q)), run_time=0.4)
            self.play(Create(pa), FadeIn(pl), FadeIn(cur), FadeIn(cl), Create(ua), FadeIn(ul), Create(lim), FadeIn(liml),
                      run_time=0.8)
            self.add(pr, drawn, dot, tg)
            self.play(FadeIn(prl), FadeIn(sv), FadeIn(gv), run_time=0.4)
            v.until('从小往大')
            self.play(st.animate.set_value(0.75), run_time=3.2, rate_func=linear)
        with self.say('4.2.3') as v:
            v.until('存在导数')
            self.play(Circumscribe(gv, color=ACC), run_time=0.8)
            v.until('反向传播')
            back = Arrow(ua.c2p(0.9, 0.2), ua.c2p(0.2, 0.2), color=ACC, buff=0, stroke_width=5)
            bl = T('梯度回传给代价网络', size=22, color=ACC).next_to(back, DOWN, buff=0.08)
            self.play(GrowArrow(back), FadeIn(bl), run_time=0.7)
        with self.say('4.2.4') as v:
            self.play(FadeOut(VGroup(back, bl)), run_time=0.3)
            v.until('顶到上限')
            self.play(st.animate.set_value(1.45), run_time=2.0, rate_func=linear)
            v.until('梯度为零')
            z = SurroundingRectangle(VGroup(Dot(ua.c2p(1.0, 1.0)), Dot(ua.c2p(1.5, 1.0))), color=VIOL, buff=0.15)
            zl = T('约束激活：梯度 = 0', size=22, color=VIOL).next_to(z, UP, buff=0.08)
            self.play(Create(z), FadeIn(zl), run_time=0.6)
        for m in (pr, drawn, dot, tg):
            m.clear_updaters()
        sv[1].clear_updaters()
        gv[1].clear_updaters()
        self.clear_stage(keep=[self._heading])

    def s43(self):
        set_heading(self, '4.3  基于模型的价值扩展')
        self.src('§III-H 式 8 · 文献 [123]')
        e8 = M(r'\hat V_H(s)=', r'\sum_{t=0}^{H-1}\gamma^t\hat r_t', r'+', r'\gamma^H\hat V(s_H)', size=44).move_to([0, 1.9, 0])
        e8[1].set_color(ACC)
        e8[3].set_color(KIN)
        t8 = T('式 8', size=22, color=SUB).next_to(e8, RIGHT, buff=0.3)
        traj = [np.array([-5.0 + 1.6 * k, -1.2 + 0.5 * np.sin(0.7 * k), 0]) for k in range(7)]
        tl = VMobject(stroke_color=TXT, stroke_width=4).set_points_smoothly(traj)
        tdots = VGroup(*[Dot(p, color=TXT, radius=0.07) for p in traj])
        branches = VGroup()
        for k in (0, 2, 4):
            p = traj[k]
            pts = [p + np.array([0.45 * j, 0.55 * j - 0.04 * j * j, 0]) for j in range(1, 4)]
            br = VGroup(DashedVMobject(VMobject(stroke_color=ACC, stroke_width=3).set_points_as_corners([p] + pts), num_dashes=9),
                        *[xmark(ACC, s=0.08).move_to(q) for q in pts],
                        T('V', size=22, color=KIN, weight=BOLD).next_to(pts[-1], UR, buff=0.05))
            branches.add(br)
        rl = T('H 步模型推演', size=22, color=ACC).next_to(branches[0], UP, buff=0.1)
        with self.say('4.3.1') as v:
            self.play(Create(tl), FadeIn(tdots), run_time=0.8)
        with self.say('4.3.2') as v:
            v.until('推演 H 步')
            self.play(LaggedStart(*[Create(b) for b in branches], lag_ratio=0.3), FadeIn(rl), run_time=1.4)
            v.until('预测奖励')
            self.play(Write(e8[:2]), FadeIn(t8), run_time=0.9)
            v.until('末端状态')
            self.play(Write(e8[2:]), *[Indicate(b[-1], color=KIN) for b in branches], run_time=0.9)
        dist = Ellipse(width=11.5, height=2.0, stroke_width=0, fill_color=SAFE, fill_opacity=0.10).move_to([-0.2, -1.05, 0])
        dl = T('训练时见过的状态分布', size=20, color=SAFE).next_to(dist, DOWN, buff=0.05).align_to(dist, LEFT).shift(RIGHT * 0.6)
        with self.say('4.3.3') as v:
            v.until('分布不匹配')
            self.play(FadeIn(dist), FadeIn(dl), run_time=0.6)
            self.play(*[b[3].animate.set_color(VIOL) for b in branches], run_time=0.5)
            v.until('T D k')
            tk = tag('TD k 技巧 [123]：用多步回报对齐分布', color=ACC, size=24).move_to([3.6, 0.9, 0])
            self.play(FadeIn(tk), run_time=0.5)
        self.play(FadeOut(VGroup(e8, t8, tl, tdots, branches, rl, dist, dl, tk)), run_time=0.5)
