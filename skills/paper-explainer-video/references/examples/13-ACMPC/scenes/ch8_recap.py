import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common.base import *  # noqa: F401,F403,E402
from common.kit import *  # noqa: F401,F403,E402


class Ch8Recap(VScene):
    CH = 8
    CH_TITLE = '闭环回顾'

    def construct(self):
        self.chapter_card()
        self.nav([0, 1, 2, 3, 4, 5, 6])
        ld = loop_diagram().scale(0.92).move_to([0, 1.55, 0])
        cells, arrows, back, lbl = ld
        with self.say('8.1.1') as v:
            self.play(FadeIn(ld), run_time=0.8)
        with self.say('8.1.2') as v:
            for i, k in [(0, '现状'), (1, '痛点'), (2, '现有的修补')]:
                v.until(k)
                self.sfx('pop', db=-8, step=i)
                self.play(*light_cell(cells[i]), run_time=0.4)
        g, tcells = unit_table(size=20)
        g.scale(0.9).move_to([0, -1.45, 0])
        with self.say('8.1.3') as v:
            v.until('洞察和设计')
            self.play(*light_cell(cells[3]), *light_cell(cells[4]), run_time=0.5)
            self.play(FadeIn(g), run_time=0.5)
            self.play(*[a for c, col in ((1, VIOL), (2, SUB), (3, ACC), (4, KIN)) for a in unit_reveal(tcells, c, col)], run_time=0.9)
            v.until('证据')
            self.play(*light_cell(cells[5]), *unit_reveal(tcells, 5, SAFE), run_time=0.5)
            v.until('局限')
            self.play(*light_cell(cells[6]), run_time=0.4)
            self.play(back.animate.set_color(ACC).set_stroke(width=5), lbl.animate.set_color(ACC), run_time=0.7)
            self.sfx('ding', db=-6)
        summ = VGroup(T('让强化学习去学优化器的代价，而不是直接学动作', size=36, color=ACC, weight=BOLD),
                      T('长远交给评论家，眼前交给 MPC', size=34, color=SAFE, weight=BOLD)).arrange(DOWN, buff=0.35).move_to([0, -0.4, 0])
        with self.say('8.1.4', gap=1.0) as v:
            self.play(FadeOut(g), ld.animate.scale(0.8).move_to([0, 2.0, 0]), run_time=0.7)
            v.until('让强化学习')
            self.play(FadeIn(summ[0], shift=0.2 * UP), run_time=0.6)
            v.until('并且')
            self.play(FadeIn(summ[1], shift=0.2 * UP), run_time=0.6)
            v.until('谢谢')
            thx = T('谢谢大家', size=40, color=ACC).move_to([0, -2.3, 0])
            self.play(FadeIn(thx), run_time=0.6)
        self.wait(1.5)
        self.clear_stage(run_time=0.8)
        cred = VGroup(T('素材与出处', size=32, color=ACC, weight=BOLD),
                      T('论文：Romero, Aljalbout, Song, Scaramuzza. Actor-Critic Model Predictive Control: Differentiable Optimization meets RL for Agile Flight', size=20),
                      T('论文原图：图 1–13、表 I–V（原文）；示意仿真动画为讲者自写的一维双积分器 + 短时域 MPC，非论文数据', size=20),
                      T('配音：Fun-CosyVoice3-0.5B 克隆本人声音 ｜ 动画：Manim Community ｜ 配乐与音效：numpy 原创合成', size=20),
                      T('标注“我们的观点”的内容为讲者观点，非论文原意', size=20, color=OPN)).arrange(DOWN, buff=0.3)
        if cred.width > 12.8:
            cred.scale_to_fit_width(12.8)
        self.play(FadeIn(cred), run_time=0.8)
        self.wait(4.0)
        self.play(FadeOut(cred), *[FadeOut(m) for m in self.hud_mobs()], run_time=1.0)
