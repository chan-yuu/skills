import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common.base import *  # noqa: F401,F403,E402
from common.kit import *  # noqa: F401,F403,E402


class Ch7Critique(VScene):
    CH = 7
    CH_TITLE = '批判与谱系'

    def construct(self):
        self.chapter_card('作者承认的局限 · 我们的批判 · 文献谱系 · 我的课题')
        self.nav([6])
        self.s71()
        self.s72()
        self.s73()
        self.s74()
        self.clear_stage()

    def s71(self):
        set_heading(self, '7.1  作者自己承认的局限')
        self.src('§VI')
        cards = VGroup(
            label_box('① 只支持输入约束\n没有状态约束', color=VIOL, w=3.8, h=1.4, size=26),
            label_box('② iLQR：随维度\n三次方增长', color=DYN, w=3.8, h=1.4, size=26),
            label_box('③ 需要解析、可微\n的动力学模型', color=KIN, w=3.8, h=1.4, size=26)).arrange(RIGHT, buff=0.35).move_to([0, 0.8, 0])
        sub = T('避障、限速只能写进奖励 → 部署时没有保证', size=26, color=VIOL).next_to(cards, DOWN, buff=0.5)
        with self.say('7.1.1') as v:
            v.until('输入约束')
            self.play(FadeIn(cards[0], shift=0.2 * DOWN), run_time=0.6)
            v.until('避障')
            self.play(FadeIn(sub), run_time=0.5)
        with self.say('7.1.2') as v:
            v.until('迭代')
            self.play(FadeIn(cards[1], shift=0.2 * DOWN), run_time=0.6)
            v.until('第三')
            self.play(FadeIn(cards[2], shift=0.2 * DOWN), run_time=0.6)
        self.play(FadeOut(VGroup(cards, sub)), run_time=0.5)

    def s72(self):
        set_heading(self, '7.2  我们的批判')
        self.src('§V-C/D/E/F/H · §III-G · 我们的观点')
        self.opinion(True)
        items = ['① 图 7 的公平性', '② 评论家≈代价：不意外', '③ 证据规模', '④ 只看两步的消融', '⑤ p 的上下界']
        lst = VGroup(*[T(s, size=26, color=DIM) for s in items]).arrange(DOWN, aligned_edge=LEFT, buff=0.45).move_to([-4.5, -0.2, 0])
        panel = box(8.4, 4.5, color=DIM, fill=PANEL).move_to([2.2, -0.1, 0])
        pc = panel.get_center()
        with self.say('7.2.1') as v:
            self.play(FadeIn(lst), FadeIn(panel), run_time=0.7)
            nl = T('原文没有这些讨论，以下均为我们的观点', size=24, color=OPN).move_to(pc)
            self.play(FadeIn(nl), run_time=0.4)

        def focus(i):
            return [lst[j].animate.set_color(TXT if j == i else (SUB if j < i else DIM)) for j in range(5)]

        # ⑤ 的小图：Q x² + p x，最低点 −p/(2Q) < 0
        def parab():
            ax = Axes(x_range=[-2, 1.5, 1], y_range=[-1.2, 2, 1], x_length=3.4, y_length=2.0, tips=False,
                      axis_config=dict(color=DIM, stroke_width=1.2))
            c = ax.plot(lambda x: x * x + 1.4 * x, x_range=[-2, 0.9], color=ACC, stroke_width=4)
            d = Dot(ax.c2p(-0.7, -0.49), color=VIOL)
            lab = M(r'x^*=-\tfrac{p}{2Q}<0', size=28, color=VIOL).next_to(d, DOWN, buff=0.15)
            return VGroup(ax, c, d, lab)

        details = {
            0: VGroup(T('测试时 MPC 内部模型用了真实参数？', size=26, weight=BOLD),
                      VGroup(T('是 →', size=24, color=ACC), T('AC-MLP 拿不到这份信息：不对等', size=24)).arrange(RIGHT, buff=0.15),
                      VGroup(T('否 →', size=24, color=ACC), T('“模型可改参数”的解释站不住', size=24)).arrange(RIGHT, buff=0.15),
                      T('原文没有说明是哪一种', size=24, color=VIOL)),
            1: VGroup(T('经典 MPC：理想终端代价 = 值函数', size=26, weight=BOLD),
                      T('对照组：随机数据 → 太弱', size=24, color=VIOL),
                      T('更好的对照：直接用状态 x 的特征预测 Q N', size=24, color=SAFE),
                      T('（式 13 还假设动力学二阶导为零）', size=22, color=SUB)),
            2: VGroup(M(r'85.7\%=6/7\qquad 87.5\%=7/8', size=36, color=ACC),
                      T('真机次数很少（我们的推算）', size=24, color=VIOL),
                      T('图 9：只比 AC-MLP 与 AC-MPC(MPVE)', size=24),
                      T('→ 分不清收益来自架构还是 MPVE', size=24, color=VIOL)),
            3: VGroup(T('N = 2：MPC 只看两步', size=26, weight=BOLD),
                      T('收益来自“预测与重规划”？', size=24, color=ACC),
                      T('还是“动力学 + 输入约束放进最后一层”？', size=24, color=ACC),
                      T('缺少只保留结构、不做预测的消融', size=24, color=VIOL)),
            4: VGroup(M(r'Q,\ p\in[0.1,\ 10^5]', size=36, color=ACC),
                      T('按字面：p 只能为正', size=24),
                      parab(),
                      T('需要查代码确认', size=24, color=VIOL)),
        }
        keys = {0: ['公平性', '真实参数', '没有更新', '没有说清楚'], 1: ['并不意外', '随机数据', '状态本身', '状态本身'],
                2: ['八十五点七', '推算', '图九', '分不清'], 3: ['只看两步', '预测和重规划', '把动力学', '消融'],
                4: ['上下界', '只能为正', '负半轴', '要么']}
        cur = nl
        for i, lid in zip(range(5), ('7.2.2', '7.2.3', '7.2.4', '7.2.5', '7.2.6')):
            d = details[i].arrange(DOWN, aligned_edge=LEFT, buff=0.3)
            if d.width > 7.8:
                d.scale_to_fit_width(7.8)
            if d.height > 4.1:
                d.scale_to_fit_height(4.1)
            d.move_to(pc)
            with self.say(lid) as v:
                self.play(*focus(i), FadeOut(cur), run_time=0.5)
                for j, k in enumerate(keys[i]):
                    try:
                        v.until(k)
                    except KeyError:
                        pass
                    self.play(FadeIn(d[j], shift=0.1 * RIGHT), run_time=0.45)
            cur = d
        self.play(FadeOut(VGroup(lst, panel, cur)), run_time=0.5)
        self.opinion(False)

    def s73(self):
        set_heading(self, '7.3  文献谱系')
        self.src('引用 [9][10][14][24][30][31][43][106][123][129]')
        a = VGroup(*[label_box(s, color=SUB, h=0.62, size=22) for s in
                     ['可微 MPC [31]', '模仿学习学代价 [106]', 'AC-MPC [30]']]).arrange(RIGHT, buff=0.5).move_to([-1.3, 1.9, 0])
        aa = VGroup(*[Arrow(a[i].get_right(), a[i + 1].get_left(), buff=0.06, color=DIM, stroke_width=3) for i in range(2)])
        b = VGroup(*[label_box(s, color=SUB, h=0.62, size=21) for s in
                     ['时间最优规划 [9]', 'MPCC [10][43]', 'RL 超越人类 [14][24]']]).arrange(RIGHT, buff=0.5).move_to([-1.3, 0.75, 0])
        ba = VGroup(*[Arrow(b[i].get_right(), b[i + 1].get_left(), buff=0.06, color=DIM, stroke_width=3) for i in range(2)])
        mve = label_box('价值扩展 MVE [123]', color=KIN, h=0.62, size=22).move_to([4.9, 1.3, 0])
        me = label_box('本文：AC-MPC + MPVE + 可解释性分析', color=ACC, h=0.8, size=26, tcolor=ACC).move_to([0.6, -0.5, 0])
        m_ar = VGroup(Arrow(a[2].get_bottom(), me.get_top() + RIGHT * 0.8, buff=0.08, color=DIM),
                      Arrow(b[2].get_bottom(), me.get_top() + LEFT * 0.4, buff=0.08, color=DIM),
                      Arrow(mve.get_bottom(), me.get_right(), buff=0.08, color=KIN))
        fut = VGroup(*[label_box(s, color=DIM, h=0.62, size=21, w=3.6) for s in
                       ['支持状态约束的可微 MPC', '更快的求解器（C/C++）', '学到的动力学模型']]).arrange(RIGHT, buff=0.25).move_to([0, -1.9, 0])
        fut[0][0].set_stroke(ACC)
        far = VGroup(*[Arrow(me.get_bottom(), f.get_top(), buff=0.06, color=DIM, stroke_width=2) for f in fut])
        with self.say('7.3.1') as v:
            v.until('文献三十一')
            self.play(FadeIn(a[0], shift=0.1 * RIGHT), run_time=0.4)
            v.until('模仿学习')
            self.play(GrowArrow(aa[0]), FadeIn(a[1], shift=0.1 * RIGHT), run_time=0.4)
            v.until('文献三十第一次')
            self.play(GrowArrow(aa[1]), FadeIn(a[2], shift=0.1 * RIGHT), run_time=0.4)
            v.until('本文')
            self.play(GrowArrow(m_ar[0]), FadeIn(me, scale=1.1), run_time=0.5)
            v.until('无人机竞速')
            self.play(FadeIn(b[0]), run_time=0.35)
            v.until('轮廓控制')
            self.play(GrowArrow(ba[0]), FadeIn(b[1]), run_time=0.35)
            v.until('强化学习超越')
            self.play(GrowArrow(ba[1]), FadeIn(b[2]), GrowArrow(m_ar[1]), FadeIn(mve), GrowArrow(m_ar[2]), run_time=0.6)
        with self.say('7.3.2') as v:
            for i, k in enumerate(['状态约束', '更快', '学到的动力学']):
                v.until(k)
                self.play(GrowArrow(far[i]), FadeIn(fut[i], shift=0.1 * DOWN), run_time=0.4)
        self.tree = VGroup(a, aa, b, ba, mve, me, m_ar, far, fut[1:])
        self.sc = fut[0]

    def s74(self):
        set_heading(self, '7.4  和我的课题')
        self.src('§VI · 我们的观点')
        self.opinion(True)
        mine = label_box('本人课题：机械臂 + 动态障碍物 · 不确定性下的 CBF', color=OPN, h=0.85, size=28)
        with self.say('7.4.1') as v:
            self.play(FadeOut(self.tree), self.sc.animate.move_to([0, 1.9, 0]).scale(1.2), run_time=0.8)
            mine.move_to([0, 0.65, 0])
            link = Arrow(self.sc.get_bottom(), mine.get_top(), buff=0.08, color=OPN, stroke_width=4)
            v.until('机械臂')
            self.play(GrowArrow(link), FadeIn(mine, shift=0.2 * UP), run_time=0.7)
        good = VGroup(VGroup(check_mark(), T('让 RL 学优化器的参数，而不是直接学动作', size=24)).arrange(RIGHT, buff=0.2),
                      VGroup(check_mark(), T('评论家管长期、优化器管短期的分工', size=24)).arrange(RIGHT, buff=0.2),
                      VGroup(check_mark(), T('上一篇的可微高阶 CBF-QP 层 → 补上状态约束', size=24, color=ACC)).arrange(RIGHT, buff=0.2)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to([0, -0.75, 0])
        with self.say('7.4.2') as v:
            for i, k in enumerate(['优化器的参数', '分工', '上一篇']):
                v.until(k)
                self.play(FadeIn(good[i], shift=0.1 * RIGHT), run_time=0.5)
        warn = VGroup(T('⚠', size=30, color=DYN),
                      T('机械臂维度更高 → iLQR 三次方更吃紧；动态障碍物 → 约束随时间变化', size=24, color=DYN)
                      ).arrange(RIGHT, buff=0.2).move_to([0, -2.2, 0])
        if warn.width > 12.6:
            warn.scale_to_fit_width(12.6)
        with self.say('7.4.3') as v:
            v.until('维度更高')
            self.play(FadeIn(warn), run_time=0.6)
        self.play(FadeOut(VGroup(self.sc, link, mine, good, warn)), run_time=0.5)
        self.opinion(False)
