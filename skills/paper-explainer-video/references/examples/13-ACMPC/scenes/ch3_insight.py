import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common.base import *  # noqa: F401,F403,E402
from common.kit import *  # noqa: F401,F403,E402
from common.dviz import xmark  # noqa: E402


def nn_icon(layers=(4, 5, 5, 3), color=POL, w=2.4, h=1.8, r=0.07):
    cols = VGroup()
    for i, n in enumerate(layers):
        c = VGroup(*[Dot(radius=r, color=color) for _ in range(n)]).arrange(DOWN, buff=h / max(layers) - 2 * r)
        cols.add(c)
    cols.arrange(RIGHT, buff=w / (len(layers) - 1) - 2 * r)
    edges = VGroup()
    for a, b in zip(cols[:-1], cols[1:]):
        for p in a:
            for q in b:
                edges.add(Line(p.get_center(), q.get_center(), stroke_width=0.8, color=DIM, stroke_opacity=0.6))
    return VGroup(edges, cols)


class Ch3Insight(VScene):
    CH = 3
    CH_TITLE = '关键洞察'

    def construct(self):
        self.chapter_card('学代价，而不是学动作')
        self.nav([3])
        self.s31()
        self.s32()
        self.s33()
        self.s34()
        self.clear_stage()

    def s31(self):
        set_heading(self, '3.1  干脆直接学二次代价')
        self.src('§III-D 式 4')
        hand = flow_box('手工设计的\n非线性代价', color=SUB, w=2.8, h=1.3, size=26).move_to([-4.6, 1.0, 0])
        arr = Arrow(hand.get_right(), hand.get_right() + RIGHT * 2.2, buff=0.15, color=SUB)
        al = T('RTI 二次化', size=22, color=SUB).next_to(arr, UP, buff=0.08)
        e4 = M(r'J_{QP}=\sum_{k=0}^{N}', r'\begin{bmatrix}x_k\\u_k\end{bmatrix}^{\!T}', r'Q_k',
               r'\begin{bmatrix}x_k\\u_k\end{bmatrix}', r'+', r'p_k', r'\begin{bmatrix}x_k\\u_k\end{bmatrix}', size=40)
        e4.next_to(arr, RIGHT, buff=0.25)
        e4[2].set_color(ACC)
        e4[5].set_color(ACC)
        t4 = T('式 4', size=22, color=SUB).next_to(e4, DOWN, buff=0.15).align_to(e4, RIGHT)
        with self.say('3.1.1') as v:
            v.until('非线性')
            self.play(FadeIn(hand), run_time=0.5)
            v.until('近似成')
            self.play(GrowArrow(arr), FadeIn(al), run_time=0.6)
            self.play(Write(e4), FadeIn(t4), run_time=1.2)
        nn = nn_icon(color=ACC).scale(0.9).move_to([-4.6, -1.4, 0])
        nl = T('RL 学出的网络', size=22, color=ACC).next_to(nn, DOWN, buff=0.12)
        a2 = Arrow(nn.get_right(), e4[2].get_bottom() + DOWN * 0.05, buff=0.15, color=ACC, path_arc=0.5)
        a3 = Arrow(nn.get_right(), e4[5].get_bottom() + DOWN * 0.05, buff=0.15, color=ACC, path_arc=0.35)
        x = Line(hand.get_corner(DL), hand.get_corner(UR), color=VIOL, stroke_width=5)
        bonus = VGroup(T('任务奖励：随便设计（稀疏、不可微都行）', size=24, color=TXT),
                       T('控制器：天然是 QP，可以实时求解', size=24, color=SAFE)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        bonus.move_to([2.2, -1.6, 0])
        with self.say('3.1.2') as v:
            v.until('不要先手工')
            self.play(Create(x), hand.animate.set_opacity(0.35), run_time=0.6)
            v.until('直接去找')
            self.play(FadeIn(nn), FadeIn(nl), run_time=0.6)
            v.until('Q k')
            self.play(GrowArrow(a2), GrowArrow(a3), Indicate(e4[2], color=ACC), Indicate(e4[5], color=ACC), run_time=0.9)
            v.until('任务奖励')
            self.play(FadeIn(bonus[0], shift=0.1 * UP), run_time=0.5)
            v.until('实时求解')
            self.play(FadeIn(bonus[1], shift=0.1 * UP), run_time=0.5)
        self.play(FadeOut(VGroup(hand, arr, al, e4, t4, nn, nl, a2, a3, x, bonus)), run_time=0.5)

    def s32(self):
        set_heading(self, '3.2  把 MPC 当作演员的最后一层')
        self.src('§I · §III-F')
        nn = nn_icon(layers=(4, 6, 6, 3), color=POL, w=2.6, h=2.0).move_to([-3.8, 0.9, 0])
        out = VGroup(*[Dot(radius=0.07, color=POL) for _ in range(3)]).arrange(DOWN, buff=0.3).next_to(nn, RIGHT, buff=0.9)
        oe = VGroup(*[Line(p.get_center(), q.get_center(), stroke_width=0.8, color=DIM) for p in nn[1][-1] for q in out])
        lab = T('演员', size=24, color=SUB).next_to(nn, UP, buff=0.15)
        mpc = flow_box('MPC', color=ACC, w=1.7, h=1.4, size=32).move_to(out.get_center() + RIGHT * 0.4)
        ml = VGroup(T('动力学先验', size=22, color=TXT), T('输入约束', size=22, color=TXT), T('在线重规划', size=22, color=TXT))
        ml.arrange(DOWN, buff=0.12, aligned_edge=LEFT).next_to(mpc, RIGHT, buff=0.5)
        with self.say('3.2.1') as v:
            self.play(FadeIn(nn), FadeIn(lab), FadeIn(out), FadeIn(oe), run_time=0.7)
            v.until('最后一层')
            self.play(FadeOut(out), FadeOut(oe), FadeIn(mpc, scale=0.8), run_time=0.8)
            self.sfx('pop', db=-6)
        with self.say('3.2.2') as v:
            for i, k in enumerate(['先验', '输入约束', '重规划']):
                v.until(k)
                self.play(FadeIn(VGroup(check_mark(s=0.22).next_to(ml[i], LEFT, buff=0.12), ml[i]), shift=0.1 * RIGHT),
                          run_time=0.4)
        tax = NumberLine(x_range=[0, 10, 1], length=10.5, color=DIM, include_ticks=False).move_to([0, -1.6, 0])
        now = Dot(tax.n2p(0.5), color=TXT)
        short = BraceBetweenPoints(tax.n2p(0.5), tax.n2p(1.6), direction=UP, color=ACC)
        sl = T('MPC：几步之内', size=22, color=ACC).next_to(short, UP, buff=0.05)
        long_ = BraceBetweenPoints(tax.n2p(0.5), tax.n2p(10), direction=DOWN, color=KIN)
        ll = T('评论家的值函数：长远的得失', size=22, color=KIN).next_to(long_, DOWN, buff=0.05)
        with self.say('3.2.3') as v:
            self.play(Create(tax), FadeIn(now), run_time=0.5)
            v.until('很短')
            self.play(GrowFromCenter(short), FadeIn(sl), run_time=0.6)
            v.until('长远')
            self.play(GrowFromCenter(long_), FadeIn(ll), run_time=0.8)
        self.clear_stage(keep=[self._heading])

    def s33(self):
        set_heading(self, '3.3  预测不要浪费')
        self.src('§III-H')
        base = Line([-5.5, 0.6, 0], [3.0, 0.6, 0], color=DIM)
        pts = [np.array([-5.0 + 1.3 * k, 0.6 + 0.35 * np.sin(0.8 * k), 0]) for k in range(7)]
        xs = VGroup(*[xmark(ACC, s=0.12, sw=4).move_to(p) for p in pts[1:]])
        cur = Dot(pts[0], color=TXT, radius=0.1)
        first = Line(pts[0], pts[1], color=SAFE, stroke_width=6)
        lbl = T('MPC 一次求解得到的整串预测', size=24, color=ACC).next_to(base, UP, buff=1.0)
        critic = flow_box('评论家  V', color=KIN, w=2.4, h=1.0, size=28).move_to([4.8, -1.3, 0])
        with self.say('3.3.1') as v:
            self.play(FadeIn(cur), LaggedStart(*[FadeIn(x, scale=1.6) for x in xs], lag_ratio=0.15), FadeIn(lbl), run_time=1.0)
            v.until('只用了')
            self.play(Create(first), *[x.animate.set_color(DIM) for x in xs[1:]], run_time=0.6)
            v.until('现成的模型推演')
            self.play(*[x.animate.set_color(ACC) for x in xs[1:]], run_time=0.6)
            v.until('帮评论家')
            arrs = VGroup(*[Arrow(x.get_center(), critic.get_left(), buff=0.15, color=ACC, stroke_width=2,
                                  max_tip_length_to_length_ratio=0.06) for x in xs[1:]])
            self.play(FadeIn(critic), *[GrowArrow(a) for a in arrs], run_time=1.0)
            self.sfx('ding', db=-8)
        self.clear_stage(keep=[self._heading])

    def s34(self):
        set_heading(self, '3.4  三个单元')
        self.src('—')
        g, cells = unit_table()
        g.move_to([0, 0.2, 0])
        with self.say('3.4.1') as v:
            self.play(FadeIn(g), run_time=0.6)
            for col, c in ((1, VIOL), (2, SUB), (3, ACC)):
                self.sfx('pop', db=-8, step=col)
                self.play(*unit_reveal(cells, col, c), run_time=0.45)
            for col in (4, 5):
                self.play(cells[0][col][0].animate.set_fill(DIM, 0.2), run_time=0.2)
