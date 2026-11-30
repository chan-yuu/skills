"""Reusable Manim 0.19+ light-theme, all-bold Microsoft YaHei explainer primitives
matching the animated-framework-diagram visual language.
"""

from __future__ import annotations

from manim import (
    BOLD,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    FadeIn,
    FadeOut,
    Line,
    RoundedRectangle,
    Scene,
    Text,
    VGroup,
    config,
)

BG = "#FFFFFF"
INK = "#0F172A"
SUB = "#334155"
MUTED = "#64748B"
BORDER = "#CBD5E1"

BLUE_FILL, BLUE_STROKE, BLUE_DARK = "#DBEAFE", "#2563EB", "#1E3A8A"
TEAL_FILL, TEAL_STROKE = "#CCFBF1", "#0F766E"
RED_FILL, RED_STROKE, RED_DARK = "#FEE2E2", "#DC2626", "#991B1B"
AMB_FILL, AMB_STROKE, AMB_DARK = "#FEF3C7", "#D97706", "#92400E"
GREEN_FILL, GREEN_STROKE, GREEN_DARK = "#DCFCE7", "#15803D", "#166534"
LAV_FILL, LAV_STROKE, LAV_DARK = "#EDE9FE", "#6D28D9", "#4C1D95"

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
        txt = VGroup(zh(title, title_size, title_color), zh(sub, sub_size, sub_color)).arrange(DOWN, buff=0.10)
        if txt.width > w - 0.25:
            txt.scale_to_fit_width(w - 0.25)
        txt.move_to(box.get_center())
        items.append(txt)
    elif title:
        t = zh(title, title_size, title_color)
        if t.width > w - 0.22:
            t.scale_to_fit_width(w - 0.22)
        t.move_to(box.get_center())
        items.append(t)
    return VGroup(*items)


def header(act_tag: str, title_text: str, accent: str = BLUE_STROKE) -> VGroup:
    badge = RoundedRectangle(width=1.45, height=0.46, corner_radius=0.12, fill_color=accent, fill_opacity=1.0, stroke_width=0)
    bgrp = VGroup(badge, zh(act_tag, 19, "#FFFFFF").move_to(badge))
    row = VGroup(bgrp, zh(title_text, 28, INK)).arrange(RIGHT, buff=0.22)
    if row.width > 13.1:
        row.scale_to_fit_width(13.1)
    row.to_corner(UP + LEFT, buff=0.35)
    rule = Line(LEFT * 6.55, RIGHT * 6.55, color=BORDER, stroke_width=2.2).next_to(row, DOWN, buff=0.14).set_x(0)
    return VGroup(row, rule)


def caption_bar(text: str, accent: str = BLUE_STROKE) -> VGroup:
    bg = RoundedRectangle(
        width=13.1, height=0.82, corner_radius=0.12,
        fill_color="#F8FAFC", fill_opacity=0.98, stroke_color=accent, stroke_width=2.2,
    ).to_edge(DOWN, buff=0.22)
    lbl = zh(text, 22, INK)
    if lbl.width > 12.6:
        lbl.scale_to_fit_width(12.6)
    lbl.move_to(bg.get_center())
    return VGroup(bg, lbl)


class ExplainerBaseScene(Scene):
    def swap_caption(self, cur_cap: VGroup | None, new_text: str, accent: str = BLUE_STROKE) -> VGroup:
        new_cap = caption_bar(new_text, accent=accent)
        if cur_cap is None:
            self.play(FadeIn(new_cap, shift=UP * 0.12), run_time=0.45)
        else:
            self.play(FadeOut(cur_cap, run_time=0.2), FadeIn(new_cap, run_time=0.35))
        return new_cap
