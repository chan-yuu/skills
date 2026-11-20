import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common.base import *  # noqa: F401,F403,E402
from common.kit import *  # noqa: F401,F403,E402
from common.dviz import track_run, u_axes, series  # noqa: E402


def card(title, body, color=SUB, w=4.0, h=1.9, size=24):
    b = RoundedRectangle(width=w, height=h, corner_radius=0.14, stroke_color=color, stroke_width=2.5,
                         fill_color=PANEL, fill_opacity=1)
    t = T(title, size=size + 2, color=color, weight=BOLD)
    body_t = VGroup(*[T(s, size=size - 2, color=TXT) for s in body]).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
    g = VGroup(t, body_t).arrange(DOWN, buff=0.18, aligned_edge=LEFT)
    if g.width > w - 0.3:
        g.scale_to_fit_width(w - 0.3)
    g.move_to(b)
    return VGroup(b, g)


class Ch2Pain(VScene):
    CH = 2
    CH_TITLE = '痛点与现有方法'

    def construct(self):
        self.chapter_card('MPC 的代价谁来设计 · RL 的先验从哪来')
        self.nav([1])
        self.s21()
        self.s22()
        self.nav([1, 2])
        self.s23()
        self.s24()
        self.clear_stage()

    def s21(self):
        set_heading(self, '2.1  痛点 A：MPC 的代价要人来设计')
        self.src('§I · §II · §III-B/C')
        c1 = card('① 代理目标', ['参考轨迹 ≠ 任务目标', '推到极限时，跟住 ≠ 完成'], color=KIN)
        c2 = card('② 时间最优 → 满饱和', ['任何扰动都会坠机', '推力降低多达 30%'], color=VIOL)
        c3 = card('③ 轮廓控制 MPCC', ['每条赛道在真机上', '反复调进度/误差权重'], color=DYN)
        cards = VGroup(c1, c2, c3).arrange(RIGHT, buff=0.35).move_to([0, 1.0, 0])
        # 第 0 章示意仿真的小回放
        U, uax = u_axes(w=3.2, h=1.0, tmax=6.0)
        r1 = track_run(1.0)
        uc = series(uax, r1['t'], r1['u'], KIN, every=3)
        mini = VGroup(U, uc).scale(0.9).next_to(c2, DOWN, buff=0.25)
        mt = T('示意仿真：输入一直顶在边界', size=18, color=SUB).next_to(mini, DOWN, buff=0.05)
        with self.say('2.1.1') as v:
            pass
        with self.say('2.1.2') as v:
            v.until('代理目标')
            self.play(FadeIn(c1, shift=0.2 * DOWN), run_time=0.6)
        with self.say('2.1.3') as v:
            v.until('时间最优')
            self.play(FadeIn(c2, shift=0.2 * DOWN), run_time=0.6)
            v.until('饱和')
            self.play(FadeIn(mini), FadeIn(mt), run_time=0.6)
            v.until('百分之三十')
            self.play(Indicate(c2[1][1][1], color=VIOL), run_time=0.7)
        with self.say('2.1.4') as v:
            v.until('轮廓控制')
            self.play(FadeIn(c3, shift=0.2 * DOWN), FadeOut(VGroup(mini, mt)), run_time=0.6)
            v.until('反复调节')
            self.play(Indicate(c3[1][1][1], color=DYN), run_time=0.7)
        e3 = M(r'J_{EMPC}(\boldsymbol x)=\sum_{k=0}^{N-1}', r'l(x_k,u_k)', size=46).move_to([-1.4, -1.55, 0])
        e3[1].set_color(ACC)
        t3 = T('式 3 · 经济 MPC', size=22, color=SUB).next_to(e3, UP, buff=0.15).align_to(e3, LEFT)
        bad = VGroup(T('稀疏 · 不可微', size=26, color=VIOL), cross_mark(s=0.25)).arrange(RIGHT, buff=0.15)
        bad.next_to(e3, RIGHT, buff=0.6)
        with self.say('2.1.5') as v:
            v.until('式三')
            self.play(cards.animate.scale(0.85).shift(UP * 0.25), FadeIn(t3), Write(e3), run_time=1.0)
            v.until('稀疏')
            self.play(Indicate(e3[1], color=ACC), run_time=0.6)
            v.until('撞没撞')
            self.play(FadeIn(bad, shift=0.1 * LEFT), run_time=0.5)
            self.sfx('buzz', db=-8)
        self.play(FadeOut(VGroup(cards, e3, t3, bad)), run_time=0.5)

    def s22(self):
        set_heading(self, '2.2  痛点 B：端到端 RL 没有先验')
        self.src('§I 第 5 段 · §II')
        rng = np.random.default_rng(3)
        grid = VGroup(*[Square(0.22, stroke_width=0, fill_color=interpolate_color(ManimColor(BG), ManimColor(POL), rng.random()),
                               fill_opacity=1) for _ in range(64)]).arrange_in_grid(8, 8, buff=0.03)
        mlp = VGroup(SurroundingRectangle(grid, buff=0.12, color=POL, corner_radius=0.1), grid)
        ml = T('随机初始化的 MLP', size=24, color=SUB).next_to(mlp, UP, buff=0.15)
        g = VGroup(mlp, ml).move_to([-4.0, 0.4, 0])
        cnt = DecimalNumber(0, num_decimal_places=0, group_with_commas=True, font_size=44, color=ACC)
        cl = T('次交互', size=26, color=SUB)
        cg = VGroup(cnt, cl).arrange(RIGHT, buff=0.15).next_to(g, DOWN, buff=0.4)
        cl.add_updater(lambda m: m.next_to(cnt, RIGHT, buff=0.15))
        # 分布外：训练区小方框 + 轨迹
        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 2, 1], x_length=5.6, y_length=3.7, tips=False,
                  axis_config=dict(color=DIM, stroke_width=1)).move_to([2.6, -0.1, 0])
        tr = Rectangle(width=ax.c2p(1, 0)[0] - ax.c2p(-1, 0)[0], height=ax.c2p(0, 0.8)[1] - ax.c2p(0, -0.8)[1],
                       color=SAFE, stroke_width=2, fill_color=SAFE, fill_opacity=0.12).move_to(ax.c2p(0, 0))
        trl = T('训练分布', size=20, color=SAFE).next_to(tr, UP, buff=0.06)
        goal = Star(n=5, outer_radius=0.13, color=ACC, fill_opacity=1).move_to(ax.c2p(2.6, 0))
        ins, outs = VGroup(), VGroup()
        for k in range(5):
            y0 = -0.6 + 0.3 * k
            pts = [ax.c2p(-0.8 + s * 3.4, y0 * (1 - s) ** 1.5) for s in np.linspace(0, 1, 12)]
            ins.add(VMobject(stroke_color=SAFE, stroke_width=3).set_points_smoothly(pts))
        for k, (x0, y0) in enumerate([(-2.6, 1.6), (-2.7, -1.5), (-2.2, 1.8)]):
            pts = [ax.c2p(x0 + s * 2.2, y0 + (1.2 if y0 > 0 else -0.6) * np.sin(3 * s) * s + 0.2 * s) for s in np.linspace(0, 1, 12)]
            outs.add(VMobject(stroke_color=VIOL, stroke_width=3).set_points_smoothly(pts))
        with self.say('2.2.1') as v:
            v.until('随机初始化')
            self.play(FadeIn(g), run_time=0.6)
            v.until('一切')
            self.play(FadeIn(cg), run_time=0.3)
            v.until('数百万')
            self.play(ChangeDecimalToValue(cnt, 3000000), run_time=1.6, rate_func=rush_into)
        with self.say('2.2.2') as v:
            self.play(Create(ax), FadeIn(tr), FadeIn(trl), FadeIn(goal), run_time=0.6)
            self.play(*[Create(c) for c in ins], run_time=0.8)
            v.until('训练分布以外')
            self.play(*[Create(c) for c in outs], run_time=1.0)
            xs = VGroup(*[cross_mark(s=0.16).move_to(c.get_end()) for c in outs])
            self.sfx('buzz', db=-8)
            self.play(FadeIn(xs), run_time=0.4)
            v.until('不太敢用')
            warn = tag('安全攸关：不敢用', color=VIOL, size=24).next_to(ax, DOWN, buff=0.15)
            self.play(FadeIn(warn), run_time=0.4)
        cl.clear_updaters()
        self.play(FadeOut(VGroup(g, cg, ax, tr, trl, goal, ins, outs, xs, warn)), run_time=0.5)

    def s23(self):
        set_heading(self, '2.3  现有的结合方式')
        self.src('§II 第 3–5 段')
        c1 = card('黑盒调参', ['贝叶斯优化 [42][63] · 策略搜索 [64]', 'MPC 当黑盒，梯度靠采样估计'], color=SUB, w=5.6, h=1.7)
        c2 = card('可微 MPC [31]', ['梯度直接穿过求解器，端到端学代价', '但在 [30] 之前：只用于模仿学习'], color=KIN, w=5.6, h=1.7)
        cards = VGroup(c1, c2).arrange(RIGHT, buff=0.5).move_to([0, 0.7, 0])
        with self.say('2.3.1') as v:
            pass
        with self.say('2.3.2') as v:
            v.until('贝叶斯')
            self.play(FadeIn(c1, shift=0.2 * DOWN), run_time=0.6)
            v.until('黑盒')
            box = Square(0.9, fill_color=BG, fill_opacity=1, stroke_color=SUB).move_to([-3.05, -1.4, 0])
            q = T('?', size=40, color=SUB).move_to(box)
            dots = VGroup(*[Dot(box.get_left() + LEFT * (0.9 + 0.25 * np.sin(k)) + UP * (0.3 * np.cos(2 * k)), radius=0.05,
                                color=ACC) for k in range(7)])
            self.play(FadeIn(box), FadeIn(q), LaggedStart(*[FadeIn(d, scale=2) for d in dots], lag_ratio=0.15), run_time=1.0)
            sl = T('采样估计梯度', size=22, color=SUB).next_to(box, RIGHT, buff=0.3)
            self.play(FadeIn(sl), run_time=0.3)
        with self.say('2.3.3') as v:
            v.until('可微')
            self.play(FadeIn(c2, shift=0.2 * DOWN), run_time=0.6)
            v.until('穿过')
            mp = flow_box('MPC', color=KIN, w=1.4, h=0.8).move_to([2.6, -1.4, 0])
            g1 = Arrow(mp.get_right() + RIGHT * 1.3, mp.get_right(), buff=0.05, color=ACC)
            g2 = Arrow(mp.get_left(), mp.get_left() + LEFT * 1.3, buff=0.05, color=ACC)
            gl = T('解析梯度', size=22, color=ACC).next_to(mp, UP, buff=0.1)
            self.play(FadeIn(mp), GrowArrow(g1), GrowArrow(g2), FadeIn(gl), run_time=0.8)
            v.until('模仿学习')
            self.play(Indicate(c2[1][1][1], color=VIOL), run_time=0.6)
            v.until('专家示范')
            ex = VGroup(T('需要专家示范 → 不能自己探索', size=24, color=VIOL), cross_mark(s=0.22)).arrange(RIGHT, buff=0.15)
            ex.next_to(mp, DOWN, buff=0.3)
            self.sfx('buzz', db=-8)
            self.play(FadeIn(ex), run_time=0.5)
        self.play(FadeOut(VGroup(cards, box, q, dots, sl, mp, g1, g2, gl, ex)), run_time=0.5)

    def s24(self):
        set_heading(self, '2.4  作者的批评公平吗？')
        self.src('§II · §V-C')
        self.opinion(True)
        pivot = Triangle(color=SUB, fill_opacity=1, fill_color=PANEL).scale(0.35).move_to([0, -1.9, 0])
        post = Line([0, -1.7, 0], [0, 0.6, 0], color=SUB, stroke_width=5)
        beam = Line([-3.6, 0.6, 0], [3.6, 0.6, 0], color=SUB, stroke_width=6)
        pans = VGroup(*[VGroup(Line([x, 0.6, 0], [x, -0.2, 0], color=DIM),
                               Arc(radius=1.1, start_angle=PI, angle=PI, color=SUB, stroke_width=4).move_to([x, -0.55, 0]))
                        for x in (-3.6, 3.6)])
        lt = VGroup(T('跟踪 MPC 依赖代理目标、要大量调参', size=22, weight=BOLD), T('成立 ✓（竞速史为证）', size=22, color=SAFE)
                    ).arrange(DOWN, buff=0.1).next_to(pans[0], DOWN, buff=0.25)
        rt = VGroup(T('实验中的 MPC 基线跟踪时间最优轨迹', size=22, weight=BOLD), T('作者也承认几乎无法跟踪 → 基线偏弱', size=22, color=ACC)
                    ).arrange(DOWN, buff=0.1).next_to(pans[1], DOWN, buff=0.25)
        scale = VGroup(beam, pans)
        with self.say('2.4.1') as v:
            self.play(FadeIn(pivot), Create(post), Create(scale), run_time=0.9)
            v.until('这一点成立')
            self.play(FadeIn(lt, shift=0.2 * DOWN), run_time=0.6)
            self.sfx('ding', db=-8)
        with self.say('2.4.2') as v:
            v.until('后面实验')
            self.play(FadeIn(rt, shift=0.2 * DOWN), run_time=0.6)
            v.until('偏弱')
            grp = VGroup(scale, lt, rt)
            self.play(Rotate(grp, angle=-0.07, about_point=[0, 0.6, 0]), run_time=1.0)
        self.opinion(False)
        tags = VGroup(tag('痛点 A：MPC 的代价要手工设计', color=ACC, size=26),
                      tag('痛点 B：端到端 RL 没有先验、分布外脆弱', color=ACC, size=26),
                      tag('痛点 C：MPC 的预测被浪费；短期与长期如何衔接', color=ACC, size=26)
                      ).arrange(DOWN, buff=0.3).move_to([0, 0.2, 0])
        with self.say('2.4.3') as v:
            self.play(FadeOut(VGroup(pivot, post, grp)), run_time=0.5)
            for i, k in enumerate(['A，', 'B，', 'C，']):
                v.until(k)
                self.play(FadeIn(tags[i], shift=0.2 * UP), run_time=0.4)
