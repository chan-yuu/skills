import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common.base import *  # noqa: F401,F403,E402
from common.kit import *  # noqa: F401,F403,E402
from common.dviz import drone_icon, xmark  # noqa: E402


def ytraj(t):
    return 0.9 * np.sin(0.55 * t) + 0.25 * np.sin(1.4 * t + 0.6)


class Ch1Status(VScene):
    CH = 1
    CH_TITLE = '现状'

    def construct(self):
        self.chapter_card('模型预测控制 与 强化学习')
        self.nav([0])
        self.s11()
        self.s12()
        self.s13()
        self.clear_stage()

    def s11(self):
        set_heading(self, '1.1  模型预测控制（MPC）')
        self.src('§III-A 式 1 · §I')
        ax = Axes(x_range=[0, 10, 1], y_range=[-1.5, 1.5, 1], x_length=10.5, y_length=2.6, tips=False,
                  axis_config=dict(color=DIM, stroke_width=1.2)).move_to([0, 0.75, 0])
        tl = T('时间', size=20, color=DIM).next_to(ax.x_axis.get_end(), DOWN, buff=0.08)
        sl = T('状态', size=20, color=DIM).next_to(ax.c2p(0, 1.5), RIGHT, buff=0.1)
        N, dt = 5, 0.45

        def horizon(t0):
            ts = [t0 + dt * k for k in range(N + 1)]
            bias = 0.18 * np.sin(3 * t0)
            pts = [ax.c2p(t, ytraj(t) + bias * (k / N)) for k, t in enumerate(ts)]
            curve = DashedVMobject(VMobject(stroke_color=ACC, stroke_width=3).set_points_smoothly(pts), num_dashes=14)
            xs = VGroup(*[xmark(ACC, s=0.07).move_to(p) for p in pts[1:]])
            band = Rectangle(width=ax.c2p(t0 + dt * N, 0)[0] - ax.c2p(t0, 0)[0], height=2.6, stroke_width=0,
                             fill_color=ACC, fill_opacity=0.08).move_to(ax.c2p(t0 + dt * N / 2, 0))
            first = Line(pts[0], pts[1], color=SAFE, stroke_width=6)
            return VGroup(band, curve, xs, first)

        t0 = 1.0
        past = VMobject(stroke_color=TXT, stroke_width=4).set_points_smoothly([ax.c2p(t, ytraj(t)) for t in np.linspace(0, t0, 20)])
        dot = Dot(ax.c2p(t0, ytraj(t0)), color=TXT, radius=0.08)
        hz = horizon(t0)
        hl = VGroup(T('预测 N 步', size=22, color=ACC), T('只执行第一步', size=22, color=SAFE)).arrange(DOWN, buff=0.1)
        hl.next_to(ax, DOWN, buff=0.2).align_to(ax, RIGHT)
        with self.say('1.1.1') as v:
            self.play(Create(ax), FadeIn(tl), FadeIn(sl), Create(past), FadeIn(dot), run_time=0.9)
        with self.say('1.1.2') as v:
            v.until('预测')
            self.play(FadeIn(hz[0]), Create(hz[1]), LaggedStart(*[FadeIn(x, scale=1.5) for x in hz[2]], lag_ratio=0.2),
                      FadeIn(hl[0]), run_time=1.0)
            v.until('只执行')
            self.play(Create(hz[3]), FadeIn(hl[1]), run_time=0.5)
            v.until('重新算')
            for _ in range(3):
                t1 = t0 + dt
                seg = VMobject(stroke_color=TXT, stroke_width=4).set_points_smoothly(
                    [ax.c2p(t, ytraj(t)) for t in np.linspace(t0, t1, 6)])
                nh = horizon(t1)
                self.play(Create(seg), dot.animate.move_to(ax.c2p(t1, ytraj(t1))), FadeOut(hz), FadeIn(nh), run_time=0.55)
                past.append_vectorized_mobject(seg)
                self.remove(seg)
                self.add(past)
                hz, t0 = nh, t1
            rp = tag('在线重规划', color=SAFE, size=24).next_to(ax, DOWN, buff=0.2).align_to(ax, LEFT)
            self.play(FadeIn(rp), run_time=0.4)
        e1 = M(r'\pi(\boldsymbol x)=\arg\min_{\boldsymbol u}\ J(\boldsymbol x)', r'\quad\text{s.t.}\ ',
               r'\boldsymbol x_0=\boldsymbol x,', r'\ \boldsymbol x_{k+1}=f(\boldsymbol x_k,\boldsymbol u_k),',
               r'\ \boldsymbol u_k\in\mathcal U', size=38).move_to([0, -1.75, 0])
        e1[3].set_color(KIN)
        e1[4].set_color(DYN)
        t1 = T('式 1', size=22, color=SUB).next_to(e1, RIGHT, buff=0.3)
        with self.say('1.1.3') as v:
            self.play(FadeOut(hl), run_time=0.3)
            v.until('式一')
            self.play(Write(e1), FadeIn(t1), run_time=1.4)
            v.until('J 怎么选')
            self.play(Circumscribe(e1[0][-4:], color=ACC), run_time=0.8)
        self.play(FadeOut(VGroup(ax, tl, sl, past, dot, hz, rp, e1, t1)), run_time=0.5)

    def s12(self):
        set_heading(self, '1.2  跟踪 MPC：先规划，再跟踪')
        self.src('§III-B 式 2 · §II')
        names = ['任务', '规划器', '参考轨迹', '跟踪 MPC', '无人机']
        cols = [SUB, KIN, ACC, DYN, TXT]
        boxes = VGroup(*[flow_box(n, color=c, w=2.0, h=0.9, size=26) for n, c in zip(names, cols)]).arrange(RIGHT, buff=0.45)
        boxes.move_to([0, 1.3, 0])
        arrs = VGroup(*[flow_arrow(boxes[i], boxes[i + 1]) for i in range(4)])
        e2 = M(r'J_{MPC}=\sum_{k=0}^{N-1}', r'\|\Delta\boldsymbol x_k\|_{Q}^2', r'+', r'\|\Delta\boldsymbol u_k\|_{R}^2',
               r'+', r'\|\Delta\boldsymbol x_N\|_{P}^2', size=46).move_to([0, -0.45, 0])
        e2[1].set_color(KIN)
        e2[3].set_color(DYN)
        e2[5].set_color(VIOL)
        de = M(r'\Delta\boldsymbol x_k=\boldsymbol x_k-\boldsymbol x_{k,\mathrm{ref}}', size=32, color=SUB).next_to(e2, DOWN, buff=0.3)
        t2 = T('式 2', size=22, color=SUB).next_to(e2, RIGHT, buff=0.3)
        with self.say('1.2.1') as v:
            v.until('规划器')
            self.play(LaggedStart(*[FadeIn(b, shift=0.1 * RIGHT) for b in boxes[:3]], lag_ratio=0.3),
                      GrowArrow(arrs[0]), GrowArrow(arrs[1]), run_time=1.0)
            v.until('跟踪它')
            self.play(GrowArrow(arrs[2]), FadeIn(boxes[3]), GrowArrow(arrs[3]), FadeIn(boxes[4]), run_time=0.8)
        with self.say('1.2.2') as v:
            v.until('预测状态')
            self.play(Write(e2[:2]), FadeIn(t2), FadeIn(de), run_time=1.0)
            v.until('输入之差')
            self.play(Write(e2[2:4]), run_time=0.7)
            v.until('终端项')
            self.play(Write(e2[4:]), run_time=0.7)
        with self.say('1.2.3') as v:
            v.until('跟住')
            lbl = tag('任务目标 → “跟住这条线”', color=ACC, size=26).move_to([0, -2.35, 0])
            self.play(FadeIn(lbl, shift=0.15 * UP), Indicate(boxes[2], color=ACC), run_time=0.7)
        self.play(FadeOut(VGroup(boxes, arrs, e2, de, t2, lbl)), run_time=0.5)

    def s13(self):
        set_heading(self, '1.3  强化学习：直接优化任务')
        self.src('§I · §II · §III-E')
        actor = flow_box('演员（策略）', color=POL, w=2.8, h=0.95, size=26).move_to([-3.6, 1.2, 0])
        critic = flow_box('评论家（值函数）', color=KIN, w=2.8, h=0.95, size=26).move_to([-3.6, -0.3, 0])
        env = flow_box('仿真环境', color=SUB, w=2.4, h=0.95, size=26).move_to([0.6, 0.45, 0])
        a1 = Arrow(actor.get_right(), env.get_left() + UP * 0.25, buff=0.1, color=SUB)
        a2 = Arrow(env.get_left() + DOWN * 0.25, critic.get_right(), buff=0.1, color=SUB)
        chips = VGroup(tag('撞了 −10', color=VIOL), tag('过门 +10', color=SAFE), tag('圈速', color=ACC),
                       tag('不可微也行', color=SUB)).arrange(DOWN, buff=0.18).next_to(env, RIGHT, buff=0.6)
        with self.say('1.3.1') as v:
            self.play(FadeIn(actor), FadeIn(critic), FadeIn(env), GrowArrow(a1), GrowArrow(a2), run_time=0.8)
            v.until('奖励')
            for i, k in enumerate(['圈速', '撞', '可微']):
                v.until(k)
                self.play(FadeIn(chips[[2, 0, 3][i]], shift=0.1 * LEFT), *( [FadeIn(chips[1], shift=0.1 * LEFT)] if i == 1 else []),
                          run_time=0.4)
            v.until('参考轨迹')
            nr = VGroup(T('参考轨迹', size=24, color=DIM), cross_mark(s=0.22)).arrange(RIGHT, buff=0.15)
            nr.next_to(chips, DOWN, buff=0.35)
            self.play(FadeIn(nr), run_time=0.4)
        card = VGroup(drone_icon(ACC, s=0.4), T('竞速：真机超越人类冠军 [14]', size=26, color=ACC, weight=BOLD)
                      ).arrange(RIGHT, buff=0.3)
        card = VGroup(SurroundingRectangle(card, buff=0.2, color=ACC, corner_radius=0.1), card).move_to([1.5, -2.1, 0])
        with self.say('1.3.2') as v:
            v.until('文献十四')
            self.play(FadeIn(card, shift=0.2 * UP), run_time=0.6)
            self.sfx('ding', db=-8)
            v.until('工程量')
            less = T('工程量更少', size=24, color=SAFE).next_to(card, RIGHT, buff=0.3)
            self.play(FadeIn(less), run_time=0.4)
        self.play(FadeOut(VGroup(actor, critic, env, a1, a2, chips, nr, card, less)), run_time=0.5)
