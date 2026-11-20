import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common.base import *  # noqa: F401,F403,E402
from common.kit import *  # noqa: F401,F403,E402
from common.dviz import *  # noqa: F401,F403,E402


def run_track(scene, nl, uax, r, color, t_end, drone, run_time=None, wind_arrow=None, extra=()):
    """按仿真时间推进：无人机沿赛道移动，同时画出输入曲线。"""
    t, p, u = r['t'], r['p'], r['u']
    tr = ValueTracker(0.0)

    def idx():
        return min(int(tr.get_value() / 0.01), len(t) - 1)

    drone.add_updater(lambda m: m.move_to(nl.n2p(p[idx()]) + UP * 0.35))
    curve = always_redraw(lambda: series(uax, t[:idx() + 2], u[:idx() + 2], color, every=2))
    scene.add(curve)
    if wind_arrow is not None:
        wind_arrow.add_updater(lambda m: m.set_opacity(1.0 if r['d'][idx()] > 0 else 0.0))
        scene.add(wind_arrow)
    scene.play(tr.animate.set_value(t_end), *extra, run_time=run_time or t_end, rate_func=linear)
    drone.clear_updaters()
    curve.clear_updaters()
    if wind_arrow is not None:
        wind_arrow.clear_updaters()
    return curve


class Ch0Hook(VScene):
    CH = 0
    CH_TITLE = '开场'

    def construct(self):
        self.s01()
        self.s02()
        self.s03()

    def s01(self):
        self.events.append(dict(type='chapter', ch=0, t=self.now))
        self.src('示意仿真（我们自己的，非论文数据）· §II', animate=False)
        W, nl = track_world(width=11.5)
        W.move_to([0, 1.55, 0])
        drone = drone_icon(TXT).move_to(nl.n2p(0) + UP * 0.35)
        U, uax = u_axes(w=6.4, h=1.9, tmax=6.0)
        U.move_to([-1.2, -1.55, 0])
        with self.say('0.1.1') as v:
            self.play(FadeIn(W), FadeIn(drone, shift=0.2 * RIGHT), run_time=1.0)
            v.until('墙')
            self.play(Indicate(W[3], color=VIOL), run_time=0.6)
        r1 = track_run(1.0)
        ref = series(uax, r1['t'], r1['ur'], ACC, sw=3, every=1)
        ref = DashedVMobject(ref, num_dashes=90)
        rl = T('满推力规划的参考输入', size=22, color=ACC).next_to(U, RIGHT, buff=0.3).shift(UP * 0.5)
        with self.say('0.1.2') as v:
            self.play(FadeIn(U), run_time=0.5)
            v.until('先满推力')
            self.play(Create(ref, rate_func=linear), FadeIn(rl), run_time=1.6)
            v.until('跟踪')
            al = T('实际输入', size=22, color=KIN).next_to(rl, DOWN, buff=0.25).align_to(rl, LEFT)
            self.play(FadeIn(al), run_time=0.4)
        wind = VGroup(Arrow(LEFT * 0.8, RIGHT * 0.8, color=CYAN, stroke_width=6, buff=0),
                      T('顺风', size=22, color=CYAN)).arrange(UP, buff=0.05).move_to(nl.n2p(2.6) + UP * 1.45)
        wind.set_opacity(0)
        with self.say('0.1.3') as v:
            v.until('顺风', lead=0.6)
            t_crash = float(np.argmax(r1['p'] > WALL_X + 0.05) * 0.01)
            c1 = run_track(self, nl, uax, r1, KIN, t_crash, drone, run_time=t_crash * 0.85, wind_arrow=wind)
            x = cross_mark(s=0.4).move_to(drone)
            crash = T('冲过终点 → 撞墙', size=26, color=VIOL).next_to(W, DOWN, buff=0.15).align_to(W[3], RIGHT)
            self.sfx('buzz', db=-4)
            self.play(FadeIn(x, scale=1.5), FadeIn(crash), run_time=0.5)
            v.until('上限')
            sat = SurroundingRectangle(VGroup(*[Dot(uax.c2p(2.0, -1)), Dot(uax.c2p(t_crash, -1))]), color=VIOL,
                                       buff=0.12, stroke_width=3)
            sl = T('顶在下限，没有余量', size=22, color=VIOL).next_to(sat, LEFT, buff=0.15)
            self.play(Create(sat), FadeIn(sl), run_time=0.5)
        r7 = track_run(0.7)
        with self.say('0.1.4') as v:
            self.play(FadeOut(VGroup(x, crash, sat, sl, c1, ref, wind)), drone.animate.move_to(nl.n2p(0) + UP * 0.35),
                      rl.animate.become(T('70% 推力规划的参考输入', size=22, color=ACC).move_to(rl, aligned_edge=LEFT)),
                      run_time=0.6)
            ref7 = DashedVMobject(series(uax, r7['t'], r7['ur'], ACC, sw=3, every=1), num_dashes=90)
            self.play(Create(ref7, rate_func=linear), run_time=0.8)
            wind7 = wind.copy()
            c7 = run_track(self, nl, uax, r7, SAFE, 5.4, drone, run_time=3.4, wind_arrow=wind7)
            ok = VGroup(check_mark(), T('跟住了，但慢了约 0.8 秒', size=24, color=SAFE)).arrange(RIGHT, buff=0.15)
            ok.next_to(W, DOWN, buff=0.15).align_to(W[3], RIGHT)
            self.sfx('ding', db=-8)
            self.play(FadeIn(ok), run_time=0.4)
            v.until('真实的')
            hist = tag('真实竞速：最大推力降低多达 30%（原文 §II）', color=ACC, size=24).move_to([3.0, -0.2, 0])
            self.play(FadeIn(hist, shift=0.15 * UP), run_time=0.5)
        self.clear_stage()

    def s02(self):
        self.src('摘要 · §I · 表 I')
        q = T('既要 MPC 的结构与在线重规划，', size=40, color=ACC, weight=BOLD)
        q2 = T('又要强化学习直接优化任务的灵活性？', size=40, color=ACC, weight=BOLD)
        qq = VGroup(q, q2).arrange(DOWN, buff=0.3).move_to([0, 0.6, 0])
        with self.say('0.2.1') as v:
            self.sfx('riser', db=-12)
            self.play(Write(q), run_time=1.1)
            v.until('又有')
            self.play(Write(q2), run_time=1.1)
        title = VGroup(T('Actor-Critic Model Predictive Control', size=40, weight=BOLD),
                       T('Romero · Aljalbout · Song · Scaramuzza ｜ 苏黎世大学 RPG ｜ 文献 [30] 的扩展版', size=22, color=SUB)
                       ).arrange(DOWN, buff=0.15).move_to([0, 2.15, 0])
        ax = Axes(x_range=[0, 3, 1], y_range=[0, 100, 25], x_length=6.0, y_length=2.9, tips=False,
                  axis_config=dict(color=DIM, stroke_width=1.2)).move_to([0, -0.85, 0])
        names = ['AC-MLP', 'MPC', 'AC-MPC']
        vals = [6.5, 0.0, 83.33]
        cols = [POL, DYN, ACC]
        bars = VGroup()
        labs = VGroup()
        for i, (n, val, c) in enumerate(zip(names, vals, cols)):
            h = max(ax.c2p(0, val)[1] - ax.c2p(0, 0)[1], 0.03)
            b = Rectangle(width=1.0, height=h, fill_color=c, fill_opacity=0.85, stroke_width=0)
            b.move_to(ax.c2p(i + 0.5, 0), aligned_edge=DOWN)
            bars.add(b)
            labs.add(VGroup(T(n, size=22, color=SUB).next_to(ax.c2p(i + 0.5, 0), DOWN, buff=0.12),
                            T(f'{val:g}%', size=26, color=c, weight=BOLD).next_to(b, UP, buff=0.08)))
        cap = T('竖直赛道 + 1.5 倍机重的强风：成功率（表 I）', size=24, color=SUB).next_to(ax, UP, buff=0.25)
        with self.say('0.2.2') as v:
            v.until('苏黎世')
            self.play(ReplacementTransform(qq, title), run_time=0.9)
            v.until('强风')
            self.play(FadeIn(cap), Create(ax.x_axis), run_time=0.5)
            for i, k in enumerate(['纯强化学习', '传统', '他们的方法']):
                v.until(k)
                self.sfx('pop', db=-8, step=i)
                self.play(GrowFromEdge(bars[i], DOWN), FadeIn(labs[i]), run_time=0.5)
            self.sfx('ding', db=-6)
            self.play(Circumscribe(VGroup(bars[2], labs[2]), color=ACC), run_time=0.8)
        self.clear_stage()

    def s03(self):
        if self._src is not None:
            self.play(FadeOut(self._src), run_time=0.3)
            self._src = None
        ld = loop_diagram().move_to([0, 0.3, 0])
        cells, arrows, back, lbl = ld
        with self.say('0.3.1') as v:
            self.play(FadeIn(cells[0], scale=0.9), run_time=0.4)
            for i, k in enumerate(['痛点', '现有方法', '关键洞察', '设计', '实验证据', '局限'], 1):
                v.until(k)
                self.play(GrowArrow(arrows[i - 1]), FadeIn(cells[i], shift=0.15 * RIGHT), run_time=0.4)
            v.until('回扣')
            self.play(Create(back), FadeIn(lbl), run_time=1.0)
            self.sfx('ding', db=-6)
        self.clear_stage()
