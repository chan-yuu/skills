#!/usr/bin/env python3
"""Minimal 3-stage draw.io demo verifying lib/drawio_kit.py end-to-end."""

from __future__ import annotations

import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_DIR / "lib"))

from drawio_kit import (  # noqa: E402
    S_DIVIDER,
    S_LEG_TXT,
    S_LEGEND_BAR,
    S_SUBTITLE,
    S_TITLE,
    S_ZONE_DEPLOY,
    S_ZONE_SIM,
    DrawioBuilder,
    assert_min_font,
    badge_style,
    box_style,
    card_text,
    edge_style,
)


def build_demo() -> str:
    b = DrawioBuilder(1200, 620, "最小示范_三段科研框架")
    b.add_vertex("t", "示范架构：三段式科研框架（全加粗 ≥18px）", 20, 12, 820, 42, S_TITLE)
    b.add_vertex("s", "draw.io + 动画 PPTX 同源示范", 840, 18, 340, 32, S_SUBTITLE)
    b.add_vertex("r", "", 20, 62, 1160, 2, S_DIVIDER)

    b.add_vertex("z1", "(a) 感知输入", 20, 78, 340, 450, S_ZONE_SIM)
    b.add_vertex("z2", "(b) 核心训练", 400, 78, 390, 450, S_ZONE_SIM)
    b.add_vertex("z3", "(c) 在线部署", 830, 78, 350, 450, S_ZONE_DEPLOY)

    b.add_vertex("n1", card_text("传感器与仿真输入", "低维状态 + 物理参数", 21, 18), 44, 160, 292, 110, box_style("#CCFBF1", "#0F766E", sl=52))
    b.add_icon("ic1", "camera", 54, 199, 30, 30)

    b.add_top_stacked_cards("n2", 424, 160, 342, 110, "#DBEAFE", "#2563EB")
    b.add_vertex("n2", card_text("可微世界模型 f<sub>&omega;</sub>", "多步预测 + 梯度反传", 21, 18), 424, 160, 342, 110, box_style("#BFDBFE", "#1D4ED8", sl=52, sr=26))
    b.add_icon("ic2", "world", 434, 199, 30, 30)
    b.add_icon("ic2f", "flame", 736, 166, 24, 24)

    b.add_vertex("n3", card_text("冻结策略 &pi;<sub>stu</sub>", "50 Hz 轻量纯前向", 21, 18), 854, 160, 302, 110, box_style("#99F6E4", "#0F766E", sl=52, sr=28))
    b.add_icon("ic3", "cpu", 864, 199, 30, 30)
    b.add_icon("ic3f", "snowflake", 1124, 166, 24, 24)

    b.add_vertex("n4", card_text("纯本体硬护栏 &Pi;<sub>prop</sub>", "确定性限幅兜底", 21, 18), 854, 340, 302, 110, box_style("#FEE2E2", "#DC2626", sl=52))
    b.add_icon("ic4", "shield", 864, 379, 30, 30)
    b.add_vertex("b4", "改①", 1088, 348, 58, 28, badge_style("#FFEDD5", "#EA580C", "#9A3412"))

    b.add_edge("e12", "n1", "n2", edge_style("#1E293B", False, 2.1, 1, 0.5, 0, 0.5))
    b.add_edge("e23", "n2", "n3", edge_style("#2563EB", True, 2.1, 1, 0.5, 0, 0.5))
    b.add_edge("e34", "n3", "n4", edge_style("#1E293B", False, 2.1, 0.5, 1, 0.5, 0))

    b.add_vertex("lb", "", 20, 546, 1160, 56, S_LEGEND_BAR)
    b.add_icon("li1", "flame", 38, 561, 26, 26)
    b.add_vertex("lt1", "可训练", 70, 559, 78, 30, S_LEG_TXT)
    b.add_icon("li2", "snowflake", 168, 561, 26, 26)
    b.add_vertex("lt2", "冻结", 200, 559, 64, 30, S_LEG_TXT)
    b.add_line_legend_segment("ll1", 290, 574, 330, "#1E293B", False)
    b.add_vertex("llt1", "前向流", 336, 559, 80, 30, S_LEG_TXT)
    b.add_line_legend_segment("ll2", 436, 574, 476, "#2563EB", True)
    b.add_vertex("llt2", "导出权重", 482, 559, 98, 30, S_LEG_TXT)
    return b.build()


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/demo_minimal.drawio")
    xml = build_demo()
    assert_min_font(xml, "Demo", 18.0)
    out.write_text(xml, encoding="utf-8")
    print(f"Wrote {out}")
