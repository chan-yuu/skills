#!/usr/bin/env python3
"""Manim 0.19.1 Animated Explainer Video:
Why World-Model Rollout Isn't "Frozen", How k=4 Chunked Safety Gradient Backprop Works,
and Exact Historical Comparisons for k = 1, 4, 8, 32 from SafeMimic.

Render command:
  ~/.venvs/manim/bin/manim -qh --fps 30 --disable_caching \
      manim_safety_horizon_explainer.py SafetyHorizonExplainer
"""

from __future__ import annotations

import numpy as np
from manim import (
    BLUE,
    BOLD,
    DOWN,
    GRAY,
    GREEN,
    LEFT,
    ORANGE,
    PURPLE,
    RED,
    RIGHT,
    UP,
    WHITE,
    Arrow,
    Circle,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    GrowFromCenter,
    GrowFromEdge,
    Indicate,
    Line,
    MathTex,
    Polygon,
    Rectangle,
    RoundedRectangle,
    Scene,
    Text,
    VGroup,
    VMobject,
    Write,
    config,
)

# Clean high-contrast academic light palette (matching our Issue #8 figures)
BG = "#FFFFFF"
INK = "#0F172A"
SUB = "#334155"
MUTED = "#64748B"
BORDER = "#CBD5E1"

BLUE_FILL = "#DBEAFE"
BLUE_STROKE = "#2563EB"
BLUE_DARK = "#1E3A8A"

TEAL_FILL = "#CCFBF1"
TEAL_STROKE = "#0F766E"

RED_FILL = "#FEE2E2"
RED_STROKE = "#DC2626"
RED_DARK = "#991B1B"

AMB_FILL = "#FEF3C7"
AMB_STROKE = "#D97706"
AMB_DARK = "#92400E"

GREEN_FILL = "#DCFCE7"
GREEN_STROKE = "#15803D"
GREEN_DARK = "#166534"

FONT = "Microsoft YaHei"

config.background_color = BG


def zh(text: str, size: float = 24, color: str = INK, weight=BOLD) -> Text:
    return Text(text, font=FONT, font_size=size, color=color, weight=weight)


def card(
    w: float,
    h: float,
    fill: str,
    stroke: str,
    title: str = "",
    sub: str = "",
    title_size: float = 22,
    sub_size: float = 17,
    title_color: str = INK,
    sub_color: str = SUB,
    radius: float = 0.14,
    stroke_w: float = 2.4,
) -> VGroup:
    box = RoundedRectangle(
        width=w,
        height=h,
        corner_radius=radius,
        fill_color=fill,
        fill_opacity=1.0,
        stroke_color=stroke,
        stroke_width=stroke_w,
    )
    items = [box]
    if title and sub:
        t = zh(title, title_size, title_color)
        s = zh(sub, sub_size, sub_color)
        txt = VGroup(t, s).arrange(DOWN, buff=0.10).move_to(box.get_center())
        if txt.width > w - 0.25:
            txt.scale_to_fit_width(w - 0.25)
        items.append(txt)
    elif title:
        t = zh(title, title_size, title_color).move_to(box.get_center())
        if t.width > w - 0.22:
            t.scale_to_fit_width(w - 0.22)
        items.append(t)
    return VGroup(*items)


def caption_bar(text: str, accent: str = BLUE_STROKE) -> VGroup:
    bg = RoundedRectangle(
        width=13.1,
        height=0.82,
        corner_radius=0.12,
        fill_color="#F8FAFC",
        fill_opacity=0.98,
        stroke_color=accent,
        stroke_width=2.2,
    ).to_edge(DOWN, buff=0.22)
    lbl = zh(text, 22, INK)
    if lbl.width > 12.6:
        lbl.scale_to_fit_width(12.6)
    lbl.move_to(bg.get_center())
    return VGroup(bg, lbl)


def header(act_tag: str, title_text: str) -> VGroup:
    badge = RoundedRectangle(
        width=1.45,
        height=0.46,
        corner_radius=0.12,
        fill_color=BLUE_STROKE,
        fill_opacity=1.0,
        stroke_width=0,
    )
    btxt = zh(act_tag, 19, "#FFFFFF").move_to(badge)
    bgrp = VGroup(badge, btxt)
    t = zh(title_text, 28, INK)
    row = VGroup(bgrp, t).arrange(RIGHT, buff=0.22)
    if row.width > 13.1:
        row.scale_to_fit_width(13.1)
    row.to_corner(UP + LEFT, buff=0.35)
    rule = Line(LEFT * 6.55, RIGHT * 6.55, color=BORDER, stroke_width=2.2).next_to(row, DOWN, buff=0.14).set_x(0)
    return VGroup(row, rule)


class SafetyHorizonExplainer(Scene):
    def swap_caption(self, cur_cap: VGroup | None, new_text: str, accent: str = BLUE_STROKE) -> VGroup:
        new_cap = caption_bar(new_text, accent=accent)
        if cur_cap is None:
            self.play(FadeIn(new_cap, shift=UP * 0.12), run_time=0.45)
        else:
            self.play(FadeOut(cur_cap, run_time=0.2), FadeIn(new_cap, run_time=0.35))
        return new_cap

    def construct(self):
        # =====================================================================
        # INTRO TITLE CARD (~4.5s)
        # =====================================================================
        t1 = zh("一镜看懂：世界模型安全梯度回传", 44, INK).shift(UP * 1.1)
        t2 = zh("为什么世界模型没有“固定”？k = 1 / 4 / 8 / 32 到底怎么切？", 26, BLUE_STROKE).next_to(t1, DOWN, buff=0.42)
        chips = VGroup(
            card(3.4, 0.72, BLUE_FILL, BLUE_STROKE, "1. 两条时间线解惑", title_size=20),
            card(3.6, 0.72, RED_FILL, RED_STROKE, "2. 正向连贯 vs 反向止梯", title_size=20),
            card(3.6, 0.72, TEAL_FILL, TEAL_STROKE, "3. k=1/4/8/32 实测结果", title_size=20),
        ).arrange(RIGHT, buff=0.35).next_to(t2, DOWN, buff=0.75)

        self.play(FadeIn(t1, shift=UP * 0.2), run_time=0.7)
        self.play(FadeIn(t2, shift=UP * 0.15), run_time=0.6)
        self.play(FadeIn(chips, lag_ratio=0.15), run_time=0.8)
        self.wait(2.2)
        self.play(FadeOut(VGroup(t1, t2, chips)), run_time=0.5)

        # =====================================================================
        # ACT 1: TWO CLOCKS — WHY WORLD MODEL IS NOT "FROZEN/STATIC" (~22s)
        # =====================================================================
        hdr1 = header("第 1 幕", "先解最大疑惑：世界模型不是实时更新的吗？怎么会“固定”？")
        self.play(FadeIn(hdr1), run_time=0.5)

        # Left Panel: Outer loop (Real Sim + Periodic WM Update)
        left_zone = RoundedRectangle(
            width=5.8, height=4.75, corner_radius=0.16,
            fill_color="#F8FAFC", fill_opacity=1.0, stroke_color=TEAL_STROKE, stroke_width=2.2,
        ).shift(LEFT * 3.45 + DOWN * 0.1)
        left_title = zh("外循环：真实仿真 & 世界模型持续更新", 21, TEAL_STROKE).move_to(left_zone.get_top() + DOWN * 0.38)

        sim_box = card(4.9, 0.95, TEAL_FILL, TEAL_STROKE, "真实物理仿真（50 Hz 实时走）", "每 0.02s 采真实状态与碰撞数据", 20, 16).move_to(left_zone.get_center() + UP * 1.1)
        buf_box = card(4.9, 0.88, "#F1F5F9", "#475569", "历史回放池 Replay Buffer", "不断写入最新真实轨迹片段", 20, 16).move_to(left_zone.get_center() + DOWN * 0.18)
        wm_upd = card(4.9, 0.95, BLUE_FILL, BLUE_STROKE, "定期更新世界模型权重 ω", "用最新真实数据做 8 步拟合", 20, 16).move_to(left_zone.get_center() + DOWN * 1.48)
        arr_l1 = Arrow(sim_box.get_bottom(), buf_box.get_top(), buff=0.06, color=INK, stroke_width=3.5, max_tip_length_to_length_ratio=0.25)
        arr_l2 = Arrow(buf_box.get_bottom(), wm_upd.get_top(), buff=0.06, color=BLUE_STROKE, stroke_width=3.5, max_tip_length_to_length_ratio=0.25)

        # Right Panel: Inner loop (One Policy Update = 32-step Imagination Draft Video)
        right_zone = RoundedRectangle(
            width=6.6, height=4.75, corner_radius=0.16,
            fill_color="#FFFBEB", fill_opacity=1.0, stroke_color=AMB_STROKE, stroke_width=2.2,
        ).shift(RIGHT * 3.05 + DOWN * 0.1)
        right_title = zh("内循环：轮到更新策略 π 时（单次迭代）", 21, AMB_DARK).move_to(right_zone.get_top() + DOWN * 0.38)

        step1_box = card(5.9, 0.88, "#FFFFFF", BLUE_STROKE, "① 暂时锁住世界模型 ω，随机抽起点 S₀", "比如：抽到“正端着箱子准备迈步”的瞬间", 19, 15.5).move_to(right_zone.get_center() + UP * 1.15)
        step2_box = card(5.9, 0.92, BLUE_FILL, BLUE_STROKE, "② 在脑子里一口气往前推演 32 步（0.64 秒）", "每步都是实时算出：S₀ → S₁ → S₂ → … → S₃₂", 19, 15.5).move_to(right_zone.get_center() + DOWN * 0.12)
        step3_box = card(5.9, 0.95, RED_FILL, RED_STROKE, "③ 对拍完的这 32 帧“草稿视频”反向算账", "只在这一步把 32 帧按 k=4 切块截断求导！", 19, 15.5).move_to(right_zone.get_center() + DOWN * 1.45)

        arr_r1 = Arrow(step1_box.get_bottom(), step2_box.get_top(), buff=0.05, color=INK, stroke_width=3.5, max_tip_length_to_length_ratio=0.28)
        arr_r2 = Arrow(step2_box.get_bottom(), step3_box.get_top(), buff=0.05, color=RED_STROKE, stroke_width=3.5, max_tip_length_to_length_ratio=0.28)
        cross_arr = Arrow(buf_box.get_right(), step1_box.get_left(), buff=0.08, color=AMB_STROKE, stroke_width=4)

        cap = self.swap_caption(None, "外循环里：真实仿真一直在跑、世界模型权重 ω 一直在更新，绝不是固定的！", TEAL_STROKE)
        self.play(FadeIn(left_zone), FadeIn(left_title), FadeIn(sim_box), run_time=0.6)
        self.play(Create(arr_l1), FadeIn(buf_box), run_time=0.6)
        self.play(Create(arr_l2), FadeIn(wm_upd), run_time=0.6)
        self.play(Indicate(wm_upd, color=BLUE_STROKE, scale_factor=1.04), run_time=0.8)
        self.wait(1.6)

        cap = self.swap_caption(cap, "但每次更新策略 π 时：先从回放池抽起点 S₀，用世界模型在脑子里拍完一段 32 步草稿视频", AMB_STROKE)
        self.play(FadeIn(right_zone), FadeIn(right_title), Create(cross_arr), FadeIn(step1_box), run_time=0.8)
        self.wait(1.2)
        self.play(Create(arr_r1), FadeIn(step2_box), run_time=0.7)
        self.wait(1.6)

        cap = self.swap_caption(cap, "所谓“第 7 步落在块 2 [5-8]”，是指对这段 32 帧草稿复盘求导时的位置；下一轮迭代全是新起点！", RED_STROKE)
        self.play(Create(arr_r2), FadeIn(step3_box), run_time=0.7)
        self.play(Indicate(step3_box, color=RED_STROKE, scale_factor=1.04), run_time=0.9)
        self.wait(3.2)

        self.play(FadeOut(VGroup(hdr1, left_zone, left_title, sim_box, buf_box, wm_upd, arr_l1, arr_l2,
                                 right_zone, right_title, step1_box, step2_box, step3_box, arr_r1, arr_r2, cross_arr)), run_time=0.5)

        # =====================================================================
        # ACT 2: FORWARD CONTINUOUS vs BACKWARD TRUNCATED AT k=4 (~30s)
        # =====================================================================
        hdr2 = header("第 2 幕", "动画拆解：正向 32 步实时连贯 vs. 反向 k=4 切块止梯")
        self.play(FadeIn(hdr2), run_time=0.45)

        # Build 12 detailed frames (steps 1..12 = Blocks 1, 2, 3) + "... 块8 [29-32]"
        xs = np.linspace(-5.6, 3.85, 12)
        y_main = 1.15
        nodes = VGroup()
        arrows_fwd = VGroup()
        for i in range(12):
            step_num = i + 1
            nd = RoundedRectangle(
                width=0.68, height=0.68, corner_radius=0.10,
                fill_color="#F8FAFC", fill_opacity=1.0, stroke_color="#64748B", stroke_width=2.2,
            ).move_to([xs[i], y_main, 0])
            lbl = zh(f"S{step_num}", 18, INK).move_to(nd)
            act_lbl = zh(f"a{step_num}", 15, MUTED).next_to(nd, DOWN, buff=0.12)
            nodes.add(VGroup(nd, lbl, act_lbl))
            if i < 11:
                arr = Arrow(
                    [xs[i] + 0.35, y_main, 0],
                    [xs[i + 1] - 0.35, y_main, 0],
                    buff=0.02, color=BLUE_STROKE, stroke_width=2.8,
                    max_tip_length_to_length_ratio=0.45,
                )
                arrows_fwd.add(arr)

        dots_more = zh("… 共 32 步", 20, SUB).move_to([5.35, y_main, 0])

        # Chunk brackets below (Blocks 1, 2, 3)
        chunk_boxes = VGroup()
        chunk_meta = [
            (0, 3, "块 1（第 1–4 步）", "#EFF6FF", BLUE_STROKE),
            (4, 7, "块 2（第 5–8 步）", "#FEF2F2", RED_STROKE),
            (8, 11, "块 3（第 9–12 步）", "#EFF6FF", BLUE_STROKE),
        ]
        for lo, hi, cname, cfill, cstr in chunk_meta:
            cx = (xs[lo] + xs[hi]) / 2
            cw = (xs[hi] - xs[lo]) + 0.82
            cb = RoundedRectangle(
                width=cw, height=1.55, corner_radius=0.14,
                fill_color=cfill, fill_opacity=0.65, stroke_color=cstr, stroke_width=1.8,
            ).move_to([cx, y_main - 0.18, 0])
            cl = zh(cname, 17, cstr).next_to(cb, UP, buff=0.10)
            chunk_boxes.add(VGroup(cb, cl))

        cap = self.swap_caption(cap, "① 正向预演（Forward）：蓝色能量波顺着世界模型实时往前算，S4→S5 完全连贯，没有任何卡顿或固定！", BLUE_STROKE)
        self.play(FadeIn(chunk_boxes), FadeIn(nodes), FadeIn(dots_more), run_time=0.7)

        # Animate blue forward pulse smoothly across ALL 12 steps (no stop at 4->5!)
        pulse = Dot(radius=0.14, color=BLUE_STROKE).move_to(nodes[0][0].get_center())
        self.add(pulse)
        for i in range(12):
            anims = [nodes[i][0].animate.set_fill(BLUE_FILL).set_stroke(BLUE_STROKE, width=2.8)]
            if i > 0:
                anims.append(pulse.animate.move_to(nodes[i][0].get_center()))
                anims.append(Create(arrows_fwd[i - 1]))
            self.play(*anims, run_time=0.22)
        self.play(FadeOut(pulse), run_time=0.2)
        self.wait(0.9)

        # Collision pops up at Step 7 (index 6), cleanly ABOVE chunk_boxes[1] title with zero crossing
        hit_badge = card(2.85, 0.56, RED_FILL, RED_STROKE, "第 7 步（S7）：腿撞箱子！", title_size=17.5, title_color=RED_DARK)
        hit_badge.next_to(chunk_boxes[1], UP, buff=0.12)
        cap = self.swap_caption(cap, "② 假设在这段预演里，第 7 步（正好落在块 2 [5-8]）腿撞到了箱子，产生安全罚分 c₇！", RED_STROKE)
        self.play(
            nodes[6][0].animate.set_fill("#FCA5A5").set_stroke(RED_STROKE, width=3.8),
            FadeIn(hit_badge, shift=DOWN * 0.12),
            Indicate(nodes[6][0], color=RED_STROKE, scale_factor=1.12),
            run_time=0.75,
        )
        self.wait(1.4)

        # Drop red stop-grad walls between 4|5 and 8|9
        wall_x1 = (xs[3] + xs[4]) / 2
        wall_x2 = (xs[7] + xs[8]) / 2
        wall1 = VGroup(
            DashedLine([wall_x1, y_main + 0.85, 0], [wall_x1, y_main - 1.15, 0], color=RED_STROKE, stroke_width=4, dash_length=0.12),
            card(1.55, 0.42, RED_FILL, RED_STROKE, "止梯 detach", title_size=15, title_color=RED_DARK).move_to([wall_x1, y_main - 1.38, 0]),
        )
        wall2 = VGroup(
            DashedLine([wall_x2, y_main + 0.85, 0], [wall_x2, y_main - 1.15, 0], color=RED_STROKE, stroke_width=4, dash_length=0.12),
            card(1.55, 0.42, RED_FILL, RED_STROKE, "止梯 detach", title_size=15, title_color=RED_DARK).move_to([wall_x2, y_main - 1.38, 0]),
        )
        cap = self.swap_caption(cap, "③ 反向追责（Backward）：块边界竖起红色“止梯墙” detach()——只管块内追责，绝不跨墙往前查！", RED_STROKE)
        self.play(FadeIn(wall1, shift=DOWN * 0.2), FadeIn(wall2, shift=DOWN * 0.2), run_time=0.7)
        self.wait(1.0)

        # Animate backward red gradient wave: S7 -> S6 -> S5 -> STOPS at wall1!
        bwd_y = y_main - 0.65
        bwd_arrows = VGroup()
        for idx_from, idx_to in [(6, 5), (5, 4)]:
            ba = Arrow(
                [xs[idx_from], bwd_y, 0],
                [xs[idx_to], bwd_y, 0],
                buff=0.06, color=RED_STROKE, stroke_width=4.2,
                max_tip_length_to_length_ratio=0.35,
            )
            bwd_arrows.add(ba)
        stop_cross = zh("✕ 拦截！不追 S1–S4", 18, RED_DARK).move_to([wall_x1 - 1.45, bwd_y - 0.02, 0])

        self.play(nodes[6][2].animate.set_color(RED_STROKE).scale(1.2), run_time=0.35)
        self.play(Create(bwd_arrows[0]), nodes[5][2].animate.set_color(RED_STROKE).scale(1.2), run_time=0.45)
        self.play(Create(bwd_arrows[1]), nodes[4][2].animate.set_color(RED_STROKE).scale(1.2), run_time=0.45)
        self.play(Indicate(wall1[0], color=RED_STROKE, scale_factor=1.15), FadeIn(stop_cross), run_time=0.7)
        # Dim S1-S4 to show untouched
        self.play(*[nodes[i][0].animate.set_fill("#E2E8F0").set_stroke("#94A3B8") for i in range(4)], run_time=0.5)
        self.wait(1.8)

        # Bottom summary box: 8 local gradients + 1 long task gradient -> 1 combined update!
        sum_box = card(
            12.2, 1.28, "#F8FAFC", TEAL_STROKE,
            "解答“是不是有 8 个梯度？”：8 块各自独立算出 8 份局部安全修改意见",
            "把这 8 份安全梯度相加 + 上方 32 步完整任务梯度 → 合成 1 份总梯度，一次性更新策略参数 θ！",
            20, 17.5, TEAL_STROKE, INK,
        ).move_to([0, -1.65, 0])
        cap = self.swap_caption(cap, "所以不是更新 8 次，而是 8 块互不串门地算完后汇总成 1 次更稳的参数更新！", TEAL_STROKE)
        self.play(FadeIn(sum_box, shift=UP * 0.2), run_time=0.7)
        self.wait(3.2)

        self.play(FadeOut(VGroup(hdr2, chunk_boxes, nodes, arrows_fwd, dots_more,
                                 hit_badge, wall1, wall2, bwd_arrows, stop_cross, sum_box)), run_time=0.5)

        # =====================================================================
        # ACT 3: SIDE-BY-SIDE VISUAL COMPARISON OF k = 1, 4, 8, 32 (~28s)
        # =====================================================================
        hdr3 = header("第 3 幕", "直观对比：k = 1 / 4 / 8 / 32 分别怎么切、为何命运截然不同？")
        self.play(FadeIn(hdr3), run_time=0.45)

        rows_spec = [
            ("k = 1\n(0.02s)", 32, AMB_FILL, AMB_STROKE, "32 块 × 1 步（每步全剪断）", "太短视：快撞时刹不住 → 直接松手扔箱！", AMB_DARK),
            ("k = 4 ★\n(0.08s)", 8, GREEN_FILL, GREEN_STROKE, "8 块 × 4 步（黄金甜点）", "够提前 0.08s 收腿减速，又避开跨碰撞炸梯！", GREEN_DARK),
            ("k = 8\n(0.16s)", 4, BLUE_FILL, BLUE_STROKE, "4 块 × 8 步（视野偏长）", "开始跨过脚/箱碰撞切换，梯度抖动、撞腿回升", BLUE_DARK),
            ("k = 32\n(0.64s)", 1, RED_FILL, RED_STROKE, "1 块 × 32 步（全程不剪）", "跨多次刚体碰撞连乘放大 → 抱箱行走 0% 崩盘！", RED_DARK),
        ]
        ys = [1.85, 0.62, -0.61, -1.84]
        row_groups = []
        bar_x0, bar_w = -4.65, 5.55

        cap = self.swap_caption(cap, "同样一段 32 步（0.64 秒）想象轨迹，按 k 不同切成 32 块、8 块、4 块或 1 整块：", BLUE_STROKE)
        for idx, (klbl, n_chunks, fc, sc, sub_desc, verdict, vcol) in enumerate(rows_spec):
            y = ys[idx]
            kbox = card(1.55, 0.96, fc, sc, klbl.split("\n")[0], klbl.split("\n")[1], 21, 15, vcol, SUB).move_to([-5.75, y, 0])

            # Draw chunks along [bar_x0, bar_x0 + bar_w]
            chunks_vis = VGroup()
            gap = 0.05 if n_chunks <= 8 else 0.025
            cw = (bar_w - gap * (n_chunks - 1)) / n_chunks
            for c_i in range(n_chunks):
                cx = bar_x0 + cw / 2 + c_i * (cw + gap)
                rect = Rectangle(
                    width=cw, height=0.42,
                    fill_color=fc, fill_opacity=1.0, stroke_color=sc, stroke_width=1.8 if n_chunks <= 8 else 1.0,
                ).move_to([cx, y + 0.14, 0])
                chunks_vis.add(rect)
                if c_i < n_chunks - 1 and n_chunks <= 8:
                    wx = cx + cw / 2 + gap / 2
                    chunks_vis.add(Line([wx, y + 0.40, 0], [wx, y - 0.12, 0], color=RED_STROKE, stroke_width=2.6))

            sub_t = zh(sub_desc, 15.5, SUB).move_to([bar_x0 + bar_w / 2, y - 0.34, 0])
            verdict_box = card(5.25, 0.96, "#FFFFFF", sc, verdict, title_size=17.5, title_color=vcol, stroke_w=2.2).move_to([3.85, y, 0])
            rg = VGroup(kbox, chunks_vis, sub_t, verdict_box)
            row_groups.append(rg)

            self.play(FadeIn(kbox), FadeIn(chunks_vis, lag_ratio=0.04), FadeIn(sub_t), run_time=0.65)
            self.play(FadeIn(verdict_box, shift=LEFT * 0.15), run_time=0.45)

            if idx == 0:
                cap = self.swap_caption(cap, "k=1（0.02 秒）：刚体有惯性，撞前 0.02 秒根本来不及躲，策略干脆直接扔箱子逃避碰撞惩罚！", AMB_STROKE)
                self.wait(1.8)
            elif idx == 1:
                cap = self.swap_caption(cap, "k=4（0.08 秒）：正好覆盖提前减速收腿的反应窗，同时在碰撞切换前及时截断梯度！", GREEN_STROKE)
                self.play(Indicate(row_groups[1], color=GREEN_STROKE, scale_factor=1.02), run_time=0.7)
                self.wait(1.8)
            elif idx == 2:
                cap = self.swap_caption(cap, "k=8（0.16 秒）：跨度变长开始经过脚/箱接触切换，安全梯度噪声增大，撞腿率开始抬头。", BLUE_STROKE)
                self.wait(1.5)
            elif idx == 3:
                # Draw jagged exploding wave over the k=32 bar cleanly above sub_t!
                pts = []
                for j in range(28):
                    px = bar_x0 + bar_w - (j / 27.0) * bar_w
                    amp = 0.035 * (1.11 ** j)
                    amp = min(amp, 0.27)
                    py = y + 0.14 + (amp if j % 2 == 0 else -amp)
                    pts.append([px, py, 0])
                wave = VMobject(color=RED_STROKE, stroke_width=3.2).set_points_as_corners(pts)
                cap = self.swap_caption(cap, "k=32（0.64 秒不截断）：反传经过多次碰撞反弹，雅可比连乘放大震荡（梯度爆炸），动态行走直接崩溃！", RED_STROKE)
                self.play(Create(wave), run_time=1.2)
                row_groups.append(wave)
                self.wait(2.4)

        self.play(FadeOut(VGroup(hdr3, *row_groups)), run_time=0.5)

        # =====================================================================
        # ACT 4: REAL HISTORICAL EXPERIMENTAL RESULTS FROM THIS REPO (~24s)
        # =====================================================================
        hdr4 = header("第 4 幕", "用本仓库真实历史数据说话：原地搬箱（T101b）与抱箱行走（T102b）")
        self.play(FadeIn(hdr4), run_time=0.45)

        # ---- Left Panel: In-Place Pick-and-Place (2.05 kg, 3-seed mean from numbers.json) ----
        lp = RoundedRectangle(width=6.55, height=4.85, corner_radius=0.14, fill_color="#F8FAFC", fill_opacity=1, stroke_color=BORDER, stroke_width=2).shift(LEFT * 3.2 + DOWN * 0.08)
        lt = zh("原地搬箱 2.05 kg（3 种子均值）", 21, INK).move_to(lp.get_top() + DOWN * 0.35)
        l_leg = VGroup(
            VGroup(Rectangle(width=0.22, height=0.22, fill_color=TEAL_STROKE, fill_opacity=1, stroke_width=0), zh("联合成功率", 15, INK)).arrange(RIGHT, buff=0.08),
            VGroup(Rectangle(width=0.22, height=0.22, fill_color=AMB_STROKE, fill_opacity=1, stroke_width=0), zh("掉箱率", 15, INK)).arrange(RIGHT, buff=0.08),
            VGroup(Rectangle(width=0.22, height=0.22, fill_color=RED_STROKE, fill_opacity=1, stroke_width=0), zh("撞腿率", 15, INK)).arrange(RIGHT, buff=0.08),
        ).arrange(RIGHT, buff=0.35).next_to(lt, DOWN, buff=0.16)

        base_y = -1.92
        max_h = 2.85
        l_axis = Line([-6.15, base_y, 0], [-0.25, base_y, 0], color="#475569", stroke_width=2.2)
        inplace_data = [
            ("k=1",  23.3, 66.5,  0.4),
            ("k=4★", 92.4,  0.5,  2.6),
            ("k=8",  86.8,  2.6, 10.2),
            ("k=32", 75.7,  4.5, 20.0),
        ]
        gxs = [-5.40, -3.92, -2.44, -0.96]
        l_bars = VGroup()
        l_txts = VGroup()
        for idx, (kl, succ, drop, leg) in enumerate(inplace_data):
            gx = gxs[idx]
            vals = [(succ, TEAL_STROKE, -0.37), (drop, AMB_STROKE, 0.0), (leg, RED_STROKE, 0.37)]
            for val, col, dx in vals:
                bh = max(0.05, (val / 100.0) * max_h)
                bar = Rectangle(width=0.28, height=bh, fill_color=col, fill_opacity=0.92, stroke_width=0)
                bar.move_to([gx + dx, base_y + bh / 2, 0])
                l_bars.add(bar)
                if val >= 2.5 or (kl == "k=4★" and col == TEAL_STROKE):
                    vtxt = zh(f"{val:.1f}%", 11.2, col).next_to(bar, UP, buff=0.06)
                    l_txts.add(vtxt)
            xl = zh(kl, 18, GREEN_DARK if "★" in kl else INK).move_to([gx, base_y - 0.28, 0])
            l_txts.add(xl)

        # ---- Right Panel: 1.44 m Carry Walking (2.05 kg, CPU MuJoCo Full Mesh) ----
        rp = RoundedRectangle(width=6.05, height=4.85, corner_radius=0.14, fill_color="#F8FAFC", fill_opacity=1, stroke_color=BORDER, stroke_width=2).shift(RIGHT * 3.4 + DOWN * 0.08)
        rt = zh("1.44 m 抱箱行走（CPU MuJoCo 完整网格）", 20.5, INK).move_to(rp.get_top() + DOWN * 0.35)
        r_sub = zh("高频迈步撕开差距：k=32 全崩，k=4 稳超 91%！", 16, BLUE_STROKE).next_to(rt, DOWN, buff=0.14)
        r_axis = Line([0.65, base_y, 0], [6.15, base_y, 0], color="#475569", stroke_width=2.2)

        walk_data = [
            ("k=32\n双头",    0.0,  RED_STROKE),
            ("k=32\n单头",   26.2,  AMB_STROKE),
            ("k=4★\n标准",   95.3,  TEAL_STROKE),
            ("k=4★\n主方法", 91.2,  BLUE_STROKE),
        ]
        rxs = [1.35, 2.72, 4.08, 5.45]
        r_bars = VGroup()
        r_txts = VGroup()
        for idx, (lbl, pct, col) in enumerate(walk_data):
            rx = rxs[idx]
            bh = max(0.06, (pct / 100.0) * max_h)
            bar = Rectangle(width=0.72, height=bh, fill_color=col, fill_opacity=0.92, stroke_width=0)
            bar.move_to([rx, base_y + bh / 2, 0])
            r_bars.add(bar)
            vt = zh(f"{pct:.1f}%", 17, col).next_to(bar, UP, buff=0.08)
            r_txts.add(vt)
            lines = lbl.split("\n")
            xl = VGroup(zh(lines[0], 16, INK), zh(lines[1], 14, SUB)).arrange(DOWN, buff=0.03).move_to([rx, base_y - 0.34, 0])
            r_txts.add(xl)

        cap = self.swap_caption(cap, "实测原地搬箱：k=1 掉箱 66.5%，k=32 撞腿 20.0%，k=4 联合成功率 92.4% 断层最高！", TEAL_STROKE)
        self.play(FadeIn(lp), FadeIn(lt), FadeIn(l_leg), Create(l_axis), run_time=0.6)
        self.play(*[GrowFromEdge(b, DOWN) for b in l_bars], run_time=1.0)
        self.play(FadeIn(l_txts), run_time=0.5)
        self.wait(2.5)

        cap = self.swap_caption(cap, "到了 1.44 m 抱箱行走：k=32 梯度彻底爆炸跌到 0.0%，而 k=4 稳达 95.3% / 91.2%（头/骨盆 0 撞击）！", BLUE_STROKE)
        self.play(FadeIn(rp), FadeIn(rt), FadeIn(r_sub), Create(r_axis), run_time=0.6)
        self.play(*[GrowFromEdge(b, DOWN) for b in r_bars], run_time=1.0)
        self.play(FadeIn(r_txts), run_time=0.5)
        self.wait(3.2)

        self.play(FadeOut(VGroup(hdr4, lp, lt, l_leg, l_axis, l_bars, l_txts, rp, rt, r_sub, r_axis, r_bars, r_txts)), run_time=0.5)

        # =====================================================================
        # ACT 5: 3-CARD TAKEAWAY SUMMARY + sg(κ) (~12s)
        # =====================================================================
        hdr5 = header("总结", "记住 3 句大白话，彻底吃透快慢视野解耦")
        self.play(FadeIn(hdr5), run_time=0.45)

        c1 = card(
            12.3, 1.28, BLUE_FILL, BLUE_STROKE,
            "1. 正向连贯、模型常新：不是固定世界模型，而是单次更新先拍完 32 步连续草稿",
            "外循环真实仿真持续采数据更新世界模型；内循环 32 步正向推演逐帧实时衔接、绝不卡死。",
            21, 17, BLUE_DARK, INK,
        ).shift(UP * 1.42)
        c2 = card(
            12.3, 1.32, GREEN_FILL, GREEN_STROKE,
            "2. 任务看 32 步、安全切 8 块×4 步（k=4）：汇总成 1 次更稳的参数更新",
            "任务长传 0.64s 学会完整搬运步态；安全每 0.08s 止梯截断，既不慌乱扔箱（k=1），也不跨碰撞炸梯（k=32）。",
            21, 17, GREEN_DARK, INK,
        ).shift(DOWN * 0.12)
        c3 = card(
            12.3, 1.22, RED_FILL, RED_STROKE,
            "3. 再加一道保险 sg(κ)（存活权重止梯）：堵死“摆烂摔倒逃罚分”漏洞",
            "如果不给存活权重止梯，策略可能发现“故意早摔结束回合就不扣后续安全分”；止梯彻底堵死这条歪路。",
            21, 17, RED_DARK, INK,
        ).shift(DOWN * 1.62)

        cap = self.swap_caption(cap, "三句话闭环：正向不断 · 反向快慢解耦（任务 32 步 vs 安全 k=4）· 存活权重止梯防摆烂！", GREEN_STROKE)
        self.play(FadeIn(c1, shift=UP * 0.18), run_time=0.65)
        self.wait(1.6)
        self.play(FadeIn(c2, shift=UP * 0.18), run_time=0.65)
        self.wait(1.8)
        self.play(FadeIn(c3, shift=UP * 0.18), run_time=0.65)
        self.wait(3.2)
