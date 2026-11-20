import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common.base import *  # noqa: F401,F403,E402
from common.kit import *  # noqa: F401,F403,E402


def rel_rect(im, x0, y0, x1, y1, color=ACC, sw=4):
    ul = im.get_corner(UL)
    w, h = im.width, im.height
    r = Rectangle(width=(x1 - x0) * w, height=(y1 - y0) * h, color=color, stroke_width=sw)
    r.move_to(ul + np.array([(x0 + x1) / 2 * w, -(y0 + y1) / 2 * h, 0]))
    return r


def track_icon(kind, color=SUB, s=0.9):
    if kind == 'h':
        g = VGroup(*[Rectangle(width=0.08, height=0.45, color=color).move_to([x, 0, 0]) for x in (-0.6, 0, 0.6)])
        p = Line([-1.0, 0, 0], [1.0, 0, 0], color=ACC, stroke_width=2)
    elif kind == 'v':
        g = VGroup(*[Rectangle(width=0.45, height=0.08, color=color).move_to([0, y, 0]) for y in (-0.6, 0, 0.6)])
        p = Line([0, 1.0, 0], [0, -1.0, 0], color=ACC, stroke_width=2)
    elif kind == 'c':
        p = Circle(radius=0.7, color=ACC, stroke_width=2)
        g = VGroup(*[Rectangle(width=0.08, height=0.3, color=color).move_to(p.point_at_angle(a)).rotate(a)
                     for a in np.linspace(0, 2 * PI, 7)[:-1]])
    else:
        p = VMobject(stroke_color=ACC, stroke_width=2).set_points_smoothly(
            [[-1, -0.5, 0], [-0.2, 0.6, 0], [0.5, 0.2, 0], [0.9, 0.7, 0], [0.4, -0.6, 0], [-0.6, -0.2, 0]])
        g = VGroup(*[Rectangle(width=0.08, height=0.28, color=color).move_to(p.point_from_proportion(t)) for t in (0.15, 0.4, 0.6, 0.85)])
    return VGroup(p, g).scale(s)


class Ch6Evidence(VScene):
    CH = 6
    CH_TITLE = '实验链'

    def construct(self):
        self.chapter_card('性能 · 鲁棒性 · MPVE · 可解释性 · 真机')
        self.nav([5])
        self.s60()
        self.s61()
        self.s62()
        self.s63()
        self.s64()
        self.s65()
        self.s66()
        self.s67()
        self.s68()
        self.clear_stage()

    def s60(self):
        set_heading(self, '6.0  实验设置')
        self.src('§IV · 式 10')
        icons = VGroup()
        for k, n in zip('hvcs', ['水平', '竖直', '圆形', 'SplitS']):
            icons.add(VGroup(track_icon(k), T(n, size=22, color=SUB)).arrange(DOWN, buff=0.15))
        icons.arrange(RIGHT, buff=0.9).move_to([0, 1.5, 0])
        with self.say('6.0.1') as v:
            v.until('赛道')
            self.play(LaggedStart(*[FadeIn(i, shift=0.1 * UP) for i in icons], lag_ratio=0.25), run_time=1.4)
        obs = VGroup(tag('观测：速度 + 旋转矩阵（12 维）', color=KIN, size=22), tag('下两个门的四个角（2 × 12 维）', color=KIN, size=22),
                     tag('动作：总推力 + 三轴角速度', color=DYN, size=22)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        obs.move_to([-4.2, -0.9, 0])
        with self.say('6.0.2') as v:
            self.play(icons.animate.scale(0.75).move_to([0, 2.05, 0]), run_time=0.5)
            v.until('观测')
            self.play(FadeIn(obs[0]), run_time=0.4)
            v.until('两个门')
            self.play(FadeIn(obs[1]), run_time=0.4)
            v.until('动作')
            self.play(FadeIn(obs[2]), run_time=0.4)
        e10 = M(r'r(k)=\begin{cases}-10 & \text{collision}\\ +10 & \text{gate passed}\\ +10 & \text{race finished}\\'
                r'\|g_k-p_{k-1}\|-\|g_k-p_k\|-b\|\omega_k\| & \text{otherwise}\end{cases}', size=30).move_to([3.3, -0.8, 0])
        t10 = T('式 10（b = 0.01）', size=20, color=SUB).next_to(e10, UP, buff=0.12)
        with self.say('6.0.3') as v:
            v.until('式十')
            self.play(Write(e10), FadeIn(t10), run_time=1.6)
        sim = tag('训练：简单仿真器  →  评估：高保真 BEM 仿真器', color=ACC, size=22).move_to([0, -2.45, 0])
        with self.say('6.0.4') as v:
            self.play(FadeIn(sim), run_time=0.5)
        self.play(FadeOut(VGroup(icons, obs, e10, t10, sim)), run_time=0.5)

    def s61(self):
        set_heading(self, '6.1  性能与样本效率')
        self.src('§V-A 图 2 · 图 3 · 图 5')
        f2 = self.fig('fig2p1.jpg', height=4.4).move_to([-2.4, -0.15, 0])
        ff2 = framed(f2)
        with self.say('6.1.1') as v:
            self.play(FadeIn(ff2), run_time=0.6)
            v.until('高值区域')
            r = rel_rect(f2, 0.62, 0.05, 0.98, 0.6, color=ACC)
            self.play(Create(r), run_time=0.6)
            v.until('下一个门')
            arr = Arrow(f2.get_corner(UR) + RIGHT * 0.3 + DOWN * 0.8, f2.get_corner(UR) + RIGHT * 0.3 + DOWN * 2.6, color=ACC)
            al = T('过门后高值区\n跳向下一个门', size=22, color=ACC).next_to(arr, RIGHT, buff=0.15)
            self.play(GrowArrow(arr), FadeIn(al), run_time=0.6)
            v.until('模式切换')
            ms = tag('离散模式切换：传统 MPC 很难做到', color=KIN, size=22).move_to([3.6, -2.2, 0])
            self.play(FadeIn(ms), run_time=0.5)
        f3 = self.fig('fig3.jpg', height=4.4).move_to([0, -0.2, 0])
        ff3 = framed(f3)
        with self.say('6.1.2') as v:
            self.play(FadeOut(Group(ff2, r, arr, al, ms)), FadeIn(ff3), run_time=0.7)
            v.until('稳定地')
            r1 = rel_rect(f3, 0.08, 0.09, 0.99, 0.55, color=ACC)
            self.play(Create(r1), run_time=0.6)
            v.until('不规则')
            r2 = rel_rect(f3, 0.08, 0.55, 0.99, 0.9, color=POL)
            self.play(Create(r2), run_time=0.6)
        f5 = self.fig('fig5.jpg', width=12.4).move_to([0, 0.0, 0])
        ff5 = framed(f5)
        with self.say('6.1.3') as v:
            self.play(FadeOut(Group(ff3, r1, r2)), FadeIn(ff5), run_time=0.7)
            v.until('竖直')
            rv = rel_rect(f5, 0.34, 0.03, 0.665, 0.98, color=ACC)
            rs = rel_rect(f5, 0.665, 0.03, 0.995, 0.98, color=ACC)
            self.play(Create(rv), Create(rs), run_time=0.7)
            v.until('水平赛道')
            rh = rel_rect(f5, 0.005, 0.03, 0.335, 0.98, color=SUB)
            eq = T('持平：先验作用被稀释', size=22, color=SUB).next_to(rh, DOWN, buff=0.15)
            self.play(Create(rh), FadeIn(eq), run_time=0.6)
        self.play(FadeOut(Group(ff5, rv, rs, rh, eq)), run_time=0.5)

    def s62(self):
        set_heading(self, '6.2  为什么是对角矩阵')
        self.src('§V-B 图 4')
        f4 = self.fig('fig4.jpg', width=8.6).move_to([0, -0.55, 0])
        ff4 = framed(f4)
        counts = VGroup(T('对角：n 个', size=24, color=DYN), T('Cholesky：N(N+1)/2 个', size=24, color=SAFE),
                        T('满矩阵：N² 个', size=24, color=KIN), M(r'Q=AA^T', size=32, color=SUB)).arrange(RIGHT, buff=0.6)
        counts.move_to([0, 1.95, 0])
        with self.say('6.2.1') as v:
            self.play(FadeIn(ff4), run_time=0.7)
        with self.say('6.2.2') as v:
            v.until('对角')
            self.play(LaggedStart(*[FadeIn(c) for c in counts], lag_ratio=0.25), run_time=1.0)
            v.until('只有对角')
            r = VGroup(rel_rect(f4, 0.04, 0.38, 0.33, 0.62, color=DYN), rel_rect(f4, 0.36, 0.38, 0.65, 0.62, color=DYN),
                       rel_rect(f4, 0.67, 0.38, 0.97, 0.62, color=DYN))
            self.play(Create(r), run_time=0.7)
            v.until('参数太多')
            self.play(Indicate(counts[2], color=VIOL), run_time=0.7)
        self.play(FadeOut(Group(ff4, counts, r)), run_time=0.5)

    def s63(self):
        set_heading(self, '6.3  抗外部扰动（分布外）')
        self.src('§V-C 图 6 · 表 I')
        f6 = self.fig('fig6.jpg', height=4.5).move_to([0, -0.2, 0])
        ff6 = framed(f6)
        with self.say('6.3.1') as v:
            self.play(FadeIn(ff6), run_time=0.7)
            v.until('跟踪时间最优')
            rm = rel_rect(f6, 0.5, 0.01, 0.99, 0.73, color=DYN)
            self.play(Create(rm), run_time=0.6)
        rows = [['', '水平 SR', '水平 v', '竖直 SR', '竖直 v', '竖直+风 SR', '竖直+风 v'],
                ['AC-MLP', '74.78', '7.74', '53.61', '10.56', '6.5', '10.67'],
                ['MPC', '64.94', '4.15', '72.27', '4.25', '0.0', '6.44'],
                ['L1-MPC', '80.0', '5.24', '100.0', '4.61', '41.66', '8.69'],
                ['AC-MPC', '90.37', '6.51', '64.47', '10.05', '83.33', '10.76']]
        tb, cells = tbl(rows, [1.7, 1.45, 1.25, 1.45, 1.25, 1.75, 1.6], row_h=0.62, size=22)
        tb.move_to([0, -0.4, 0])
        cap = T('表 I：成功率 SR（%）与平均速度 v（m/s）', size=22, color=SUB).next_to(tb, UP, buff=0.15)

        def hl(r, c, col=ACC):
            return cells[r][c][0].animate.set_fill(col, 0.35)
        with self.say('6.3.2') as v:
            v.until('十一点五')
            wl = tag('11.5 N 恒定风力 = 1.5 倍机重（z 从 10 m 到 8 m）', color=CYAN, size=22).move_to([0, 2.25, 0])
            ra = rel_rect(f6, 0.01, 0.01, 0.99, 0.73, color=CYAN)
            self.play(FadeOut(rm), Create(ra), FadeIn(wl), run_time=0.6)
            v.until('都没能恢复')
            self.play(FadeOut(Group(ff6, ra)), FadeIn(tb), FadeIn(cap), run_time=0.7)
            self.play(hl(1, 5, VIOL), hl(2, 5, VIOL), run_time=0.5)
            v.until('L 一')
            self.play(hl(3, 5, SUB), run_time=0.4)
            v.until('八十三')
            self.play(hl(4, 5), run_time=0.4)
            v.until('速度')
            self.play(hl(4, 6), run_time=0.4)
        with self.say('6.3.3') as v:
            v.until('三米')
            cube = tag('起点扰动：训练 1 m 立方体 → 测试 3 m 立方体', color=CYAN, size=22).move_to(wl)
            self.play(ReplacementTransform(wl, cube), run_time=0.5)
            v.until('九十点三七')
            self.play(hl(4, 1), run_time=0.5)
        with self.say('6.3.4') as v:
            v.until('六十四')
            self.play(hl(4, 3, VIOL), run_time=0.4)
            v.until('低于')
            self.play(hl(2, 3, SUB), hl(3, 3, SUB), run_time=0.4)
            v.until('速度一列')
            self.play(*[hl(r, 4, KIN) for r in range(1, 5)], run_time=0.6)
            note = T('MPC / L1-MPC 竖直：慢（≈4.3 m/s）但安全', size=22, color=KIN).next_to(tb, DOWN, buff=0.2)
            self.play(FadeIn(note), run_time=0.4)
        self.play(FadeOut(VGroup(tb, cap, cube, note)), run_time=0.5)

    def s64(self):
        set_heading(self, '6.4  动力学参数变化')
        self.src('§V-D 图 7')
        f7 = self.fig('fig7.jpg', width=12.4).move_to([0, 0.75, 0])
        ff7 = framed(f7)
        labs = VGroup(T('质量：最多 +27%', size=24), T('XY 惯量：±80%', size=24), T('角速度上限：±40%', size=24)
                      ).arrange(RIGHT, buff=1.3).next_to(f7, DOWN, buff=0.3).shift(RIGHT * 1.2)
        with self.say('6.4.1') as v:
            self.play(FadeIn(ff7), run_time=0.6)
            for i, k in enumerate(['质量', '惯量', '角速度']):
                v.until(k)
                self.play(FadeIn(labs[i], shift=0.1 * UP), run_time=0.35)
            v.until('不重新训练')
            nr = tag('不重新训练', color=ACC, size=22).next_to(labs, DOWN, buff=0.2)
            self.play(FadeIn(nr), run_time=0.4)
        with self.say('6.4.2') as v:
            v.until('更宽')
            rs = VGroup(rel_rect(f7, 0.2, 0.08, 0.45, 0.35, color=KIN), rel_rect(f7, 0.46, 0.08, 0.7, 0.35, color=KIN),
                        rel_rect(f7, 0.7, 0.08, 0.96, 0.35, color=KIN))
            self.play(Create(rs), run_time=0.7)
            v.until('归功于')
            q = tag('（MPC 内部模型是否用了真实参数？见第 7 章）', color=OPN, size=20).next_to(nr, DOWN, buff=0.15)
            self.play(FadeIn(q), run_time=0.4)
        self.play(FadeOut(Group(ff7, labs, nr, rs, q)), run_time=0.5)

    def s65(self):
        set_heading(self, '6.5  MPVE 的收益')
        self.src('§V-E 图 8 · 图 9')
        f8 = self.fig('fig8.jpg', height=4.1).move_to([-3.4, -0.2, 0])
        f9 = self.fig('fig9.jpg', width=6.0).move_to([3.4, -0.35, 0])
        ff8, ff9 = framed(f8), framed(f9)
        setup = tag('悬停任务 · N = H = 3 · 约 125 万样本 · 3 个种子', color=SUB, size=22).move_to([0, 2.25, 0])
        with self.say('6.5.1') as v:
            self.play(FadeIn(setup), run_time=0.5)
            self.play(FadeIn(ff8), run_time=0.6)
        with self.say('6.5.2') as v:
            v.until('越小')
            r1 = rel_rect(f8, 0.1, 0.13, 0.45, 0.92, color=DYN)
            self.play(Create(r1), run_time=0.6)
            v.until('接近一')
            r2 = rel_rect(f8, 0.84, 0.13, 0.97, 0.35, color=SUB)
            self.play(Create(r2), run_time=0.6)
        with self.say('6.5.3') as v:
            v.until('单步')
            t0 = tag('适合 TD(0)：内存受限 · 非回合制', color=ACC, size=22).next_to(f8, DOWN, buff=0.15)
            self.play(FadeIn(t0), run_time=0.4)
            v.until('图九')
            self.play(FadeIn(ff9), run_time=0.6)
        self.play(FadeOut(Group(ff8, ff9, setup, r1, r2, t0)), run_time=0.5)

    def s66(self):
        set_heading(self, '6.6  评论家与代价的关系')
        self.src('§V-F 图 10')
        f10 = self.fig('fig10.jpg', height=4.2).move_to([0, -0.05, 0])
        ff10 = framed(f10)
        with self.say('6.6.1') as v:
            self.play(FadeIn(ff10), run_time=0.7)
            v.until('五十多万')
            dt = tag('2¹⁹ = 524288 组样本', color=SUB, size=22).move_to([0, 2.25, 0])
            self.play(FadeIn(dt), run_time=0.4)
        with self.say('6.6.2') as v:
            v.until('线性层')
            ra = rel_rect(f10, 0.005, 0.01, 0.665, 0.99, color=ACC)
            self.play(Create(ra), run_time=0.6)
            self.cam(center=f10.get_left() + RIGHT * 3.0 + UP * 0.2, width=9.0, run_time=1.6)
            v.until('随机数据')
            ctl = tag('对照：随机数据 → 预测不出来', color=SUB, size=22).next_to(ra, DOWN, buff=0.1)
            self.play(FadeIn(ctl), run_time=0.4)
        with self.say('6.6.3') as v:
            self.cam_reset(run_time=1.2)
            rb = rel_rect(f10, 0.675, 0.01, 0.995, 0.99, color=KIN)
            self.play(FadeOut(ra), FadeOut(ctl), Create(rb), run_time=0.6)
            v.until('曲率')
            cc = tag('结论：评论家学到了 MPC 代价曲面的曲率', color=KIN, size=22).next_to(f10, DOWN, buff=0.1)
            self.play(FadeIn(cc), run_time=0.4)
        self.play(FadeOut(Group(ff10, dt, rb, cc)), run_time=0.5)

    def s67(self):
        set_heading(self, '6.7  探索参数与真机')
        self.src('§V-G/H 图 11 · 表 II · 图 13 · 表 IV')
        f11 = self.fig('fig11.jpg', height=4.2).move_to([-3.2, -0.3, 0])
        ff11 = framed(f11)
        ls = VGroup(T('表 II 初始对数标准差', size=22, color=SUB), T('AC-MPC：−1.2', size=26, color=DYN),
                    T('AC-MLP：−0.5', size=26, color=KIN)).arrange(DOWN, buff=0.15, aligned_edge=LEFT).move_to([3.0, 0.3, 0])
        with self.say('6.7.1') as v:
            self.play(FadeIn(ff11), run_time=0.6)
            v.until('不敏感')
            self.play(Create(rel_rect(f11, 0.12, 0.15, 0.95, 0.75, color=DYN)), run_time=0.6)
            v.until('表')
            self.play(FadeIn(ls), run_time=0.5)
        steps = VGroup(*[label_box(s, color=SUB, h=0.6, size=20) for s in
                         ['粗糙仿真器训练', '上真机采数据', '改进仿真器', '训练最终策略']]).arrange(RIGHT, buff=0.35)
        steps.move_to([0, 1.6, 0])
        sar = VGroup(*[Arrow(steps[i].get_right(), steps[i + 1].get_left(), buff=0.05, color=DIM, stroke_width=3)
                       for i in range(3)])
        extra = T('+ 大量域随机化 + 动作平滑奖励项', size=22, color=SUB).next_to(steps, DOWN, buff=0.2)
        with self.say('6.7.2') as v:
            self.play(FadeOut(Group(*[m for m in self.mobjects if m not in self.hud_mobs() and m is not self._heading])),
                      run_time=0.5)
            v.until('先在')
            for i, k in enumerate(['先在', '上真机', '再训练']):
                v.until(k)
                if i == 0:
                    self.play(FadeIn(steps[0]), run_time=0.35)
                elif i == 1:
                    self.play(GrowArrow(sar[0]), FadeIn(steps[1]), GrowArrow(sar[1]), FadeIn(steps[2]), run_time=0.6)
                else:
                    self.play(GrowArrow(sar[2]), FadeIn(steps[3]), run_time=0.4)
            v.until('域随机化')
            self.play(FadeIn(extra), run_time=0.4)
        f13 = self.fig('fig13.jpg', height=3.4).move_to([-3.5, -0.8, 0])
        ff13 = framed(f13)
        rows = [['', 'AC-MLP', 'AC-MPC (N=2)'], ['仿真·标称', '5.09 s · 100%', '5.13 s · 100%'],
                ['仿真·真实感', '5.179 s · 100%', '5.24 s · 100%'], ['真机', '5.39 s · 85.7%', '5.4 s · 87.5%']]
        tb, cells = tbl(rows, [1.9, 2.2, 2.4], row_h=0.58, size=21)
        tb.move_to([3.0, -0.8, 0])
        cap = T('表 IV：SplitS 圈速 · 成功率', size=20, color=SUB).next_to(tb, UP, buff=0.12)
        with self.say('6.7.3') as v:
            self.play(FadeOut(VGroup(steps, sar, extra)), FadeIn(ff13), run_time=0.6)
            v.until('二十一米')
            sp = tag('最高 21 m/s', color=ACC, size=26).next_to(f13, UP, buff=0.15)
            self.play(FadeIn(sp, scale=1.1), run_time=0.5)
            self.sfx('ding', db=-8)
            v.until('表四')
            self.play(FadeIn(tb), FadeIn(cap), run_time=0.6)
            v.until('圈速')
            self.play(cells[3][1][0].animate.set_fill(SUB, 0.3), cells[3][2][0].animate.set_fill(ACC, 0.3), run_time=0.5)
            v.until('基本持平')
            eq = T('基本持平', size=26, color=ACC, weight=BOLD).next_to(cap, UP, buff=0.15)
            self.play(FadeIn(eq), run_time=0.4)
        self.play(FadeOut(Group(ff13, sp, tb, cap, eq)), run_time=0.5)

    def s68(self):
        set_heading(self, '6.8  计算代价')
        self.src('§V-I 表 V')
        rows = [['', '训练时间', '推理时间'], ['AC-MLP', '21 分钟', '0.5 ms'], ['AC-MPC N=2', '11 小时 30 分', '13.5 ms'],
                ['AC-MPC N=5', '22 小时 6 分', '37.5 ms'], ['AC-MPC N=10', '39 小时 36 分', '69.9 ms'], ['AC-MPC N=50', '—', '210.32 ms']]
        tb, cells = tbl(rows, [2.4, 2.6, 2.0], row_h=0.58, size=22)
        tb.move_to([-2.6, -0.3, 0])
        ax = Axes(x_range=[0, 80, 20], y_range=[0, 4, 1], x_length=4.2, y_length=2.6, tips=False,
                  axis_config=dict(color=DIM, stroke_width=1.2)).move_to([4.0, -0.4, 0])
        vals = [0.5, 13.5, 37.5, 69.9]
        bars = VGroup(*[Rectangle(width=ax.c2p(v, 0)[0] - ax.c2p(0, 0)[0], height=0.42, fill_color=(SAFE if v < 20 else VIOL),
                                  fill_opacity=0.8, stroke_width=0).move_to(ax.c2p(0, 3.5 - i), aligned_edge=LEFT)
                        for i, v in enumerate(vals)])
        red = DashedLine(ax.c2p(20, 0), ax.c2p(20, 4), color=VIOL, stroke_width=3)
        rl = T('20 ms 控制周期（50 Hz）', size=20, color=VIOL).next_to(red, UP, buff=0.08)
        bl = VGroup(*[T(s, size=18, color=SUB).next_to(b, LEFT, buff=0.1) for s, b in zip(['MLP', 'N=2', 'N=5', 'N=10'], bars)])
        with self.say('6.8.1') as v:
            self.play(FadeIn(tb), run_time=0.6)
            v.until('二十一分钟')
            self.play(cells[1][1][0].animate.set_fill(SAFE, 0.3), run_time=0.4)
            v.until('十一个半小时')
            self.play(cells[2][1][0].animate.set_fill(VIOL, 0.3), run_time=0.4)
            v.until('三十倍')
            x30 = tag('≈ 30 倍', color=VIOL, size=24).next_to(tb, UP, buff=0.15).align_to(tb, RIGHT)
            self.play(FadeIn(x30), run_time=0.4)
        with self.say('6.8.2') as v:
            self.play(Create(ax), Create(red), FadeIn(rl), run_time=0.6)
            v.until('十三点五')
            self.play(GrowFromEdge(bars[0], LEFT), GrowFromEdge(bars[1], LEFT), FadeIn(bl[:2]), run_time=0.6)
            v.until('时域取五')
            self.play(GrowFromEdge(bars[2], LEFT), GrowFromEdge(bars[3], LEFT), FadeIn(bl[2:]), run_time=0.6)
            self.sfx('buzz', db=-8)
            v.until('只看两步')
            only = tag('实际只用 N = 2', color=ACC, size=24).next_to(tb, DOWN, buff=0.25)
            self.play(FadeIn(only), Indicate(cells[2][0], color=ACC), run_time=0.6)
