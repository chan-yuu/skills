#!/usr/bin/env python3
"""Generate Section 7 (SuperMimic Minimal-Delta Starting Scheme / Simplified Route A1)
draw.io diagram in exact v9 all-bold >=18px Microsoft YaHei publication style.
"""

from __future__ import annotations

import sys
from pathlib import Path

SCRATCH = Path("/home/cyun/.gemini/antigravity-cli/brain/41e3604a-3568-4f5c-b1e8-dd8e56b60952/scratch")
sys.path.insert(0, str(SCRATCH))

from gen_issue8_diagrams import (  # noqa: E402
    FONT,
    OUT_DIR,
    S_DIVIDER,
    S_EDGE_LABEL,
    S_INNER_CARD,
    S_LEG_TXT,
    S_LEGEND_BAR,
    S_NOTE,
    S_NOTE_BOLD,
    S_NOTE_CENTER,
    S_PILL_WARN,
    S_SUB_AMB,
    S_SUB_LAV,
    S_SUBTITLE,
    S_TITLE,
    S_ZONE_DEPLOY,
    S_ZONE_SIM,
    DrawioBuilder,
    assert_min_font,
    box_style,
    card_text,
    edge_halo_label,
    edge_style,
)


def badge_style(fill: str, stroke: str, text_color: str, font_size: float = 18.0) -> str:
    assert font_size >= 18.0
    return (
        f"rounded=1;whiteSpace=wrap;html=1;arcSize=50;fillColor={fill};strokeColor={stroke};"
        f"strokeWidth=1.6;fontColor={text_color};fontFamily={FONT};fontSize={font_size};"
        f"fontStyle=1;align=center;verticalAlign=middle;spacing=0;"
    )


def build_route_mindelta() -> str:
    b = DrawioBuilder(1800, 1060, "第七节_SuperMimic最小改动起步方案")

    # ---- Clean Paper Header ----
    b.add_vertex(
        "title-m",
        "最小改动起步方案（v1.0 验证起点）：贴近 SuperMimic 的 4 处最小手术",
        20, 10, 1340, 44, S_TITLE,
    )
    b.add_vertex(
        "sub-m",
        "Unitree G1 · 精简版 A1 · 零额外网络 · 50 Hz 纯 Actor",
        1280, 18, 500, 32, S_SUBTITLE,
    )
    b.add_vertex("top-rule-m", "", 20, 62, 1760, 2, S_DIVIDER)

    # ---- Three Clean Dashed Stage Zones ----
    b.add_vertex("zone-m1", "(a) 仿真与无动捕感知（改① + 改②）", 20, 76, 442, 892, S_ZONE_SIM)
    b.add_vertex(
        "zone-m2",
        "(b) 训练期最小安全改造（保留 SuperMimic 主干，核心仅改③）",
        494, 76, 862, 892, S_ZONE_SIM,
    )
    b.add_vertex("zone-m3", "(c) 50 Hz 真机部署（改④）", 1388, 76, 392, 892, S_ZONE_DEPLOY)

    # ---- Panel (a): Simulation + Mod 1 + Mod 2 ----
    b.add_vertex(
        "m-sim",
        card_text("域随机化人—箱仿真", "保留 SuperMimic 无瞬时推力机制", 21, 18),
        46, 134, 390, 102,
        box_style("#F1F5F9", "#334155", 2.0, sl=62, sr=8),
    )
    b.add_icon("ic-m-sim", "humanoid_box", 54, 162, 46, 46)
    b.add_vertex("tag-m-sim", "保留", 358, 141, 68, 28, badge_style("#DCFCE7", "#15803D", "#166534"))

    b.add_vertex(
        "m-priv",
        card_text("扩维特权状态与 SimContext", "rep_state+箱6D ｜ + m<sub>o</sub>, &Delta;c<sub>o</sub>, &mu;<sub>box</sub>", 20.5, 18),
        46, 266, 390, 108,
        box_style("#DBEAFE", "#2563EB", 2.0, sl=52, sr=8),
    )
    b.add_icon("ic-m-priv", "eye", 56, 304, 32, 32)
    b.add_vertex("tag-m-1", "改①", 366, 273, 60, 28, badge_style("#FFEDD5", "#EA580C", "#9A3412"))

    b.add_vertex(
        "m-real",
        card_text("无动捕真机输入 o<sub>t</sub><sup>real</sup>", "10步本体 + 纯机器人 g<sub>t</sub> + 粗视觉槽", 20.5, 18),
        46, 404, 390, 108,
        box_style("#CCFBF1", "#0F766E", 2.0, sl=52, sr=8),
    )
    b.add_icon("ic-m-real", "stack", 56, 442, 32, 32)
    b.add_vertex("tag-m-2", "改②", 366, 411, 60, 28, badge_style("#FFEDD5", "#EA580C", "#9A3412"))

    # Mod 2 Detail Card: No-leakage + No-camera Day-1 slot
    b.add_vertex("m-vis-card", "", 46, 542, 390, 398, S_INNER_CARD)
    b.add_icon("ic-m-cam", "camera", 58, 558, 30, 30)
    b.add_vertex("m-vis-title", "v1.0 首轮低风险输入契约", 94, 558, 326, 32, S_NOTE_BOLD)

    b.add_vertex(
        "m-vis-b1",
        "1. 彻底删掉旧版 4 条箱体/全局真值泄露；<br>沿用官方去根位置 + IMU 相对朝向 r<sub>ori,t</sub>。",
        58, 604, 366, 78, S_NOTE,
    )
    b.add_vertex("m-vis-row-lbl", "首轮无相机", 58, 696, 102, 34, S_NOTE_BOLD)
    for i in range(4):
        fc = "#5EEAD4" if i == 0 else "#E2E8F0"
        sc = "#0F766E" if i == 0 else "#94A3B8"
        b.add_vertex(
            f"m-tile-{i}",
            "1" if i == 0 else "0",
            166 + i * 40, 696, 34, 34,
            f"rounded=1;arcSize=22;whiteSpace=wrap;html=1;fillColor={fc};strokeColor={sc};strokeWidth=1.5;fontFamily={FONT};fontSize=18;fontStyle=1;fontColor=#0F172A;",
        )
    b.add_icon("ic-m-eyeoff", "eye_off", 332, 701, 24, 24)
    b.add_vertex("m-vis-tag", "盲操", 360, 696, 64, 34, S_NOTE_BOLD)

    b.add_vertex(
        "m-vis-b2",
        "2. 11 维槽位 o<sub>t</sub><sup>vis</sup> 首轮仅 t=0 填名义值，<br>m<sub>t&gt;0</sub>&equiv;0 靠 IMU 旋转保持（零遮挡风险）。<br>3. 后续加装头相机时网络结构零改动。",
        58, 750, 368, 174, S_NOTE,
    )

    # ---- Panel (b): Minimal Safety Surgery on SuperMimic Backbone ----
    b.add_top_stacked_cards("m-wm", 522, 142, 372, 106, "#DBEAFE", "#2563EB")
    b.add_vertex(
        "m-wm",
        card_text("世界模型 Dynamics", "8步 Bryson 拟合 · MLP 零改动", 20.5, 18),
        522, 142, 372, 106,
        box_style("#BFDBFE", "#1D4ED8", 2.1, sl=48, sr=10),
    )
    b.add_icon("ic-m-wm", "world", 530, 179, 32, 32)
    b.add_icon("ic-m-wm-fl", "flame", 864, 148, 23, 23)
    b.add_vertex("tag-m-wm", "保留", 796, 148, 62, 28, badge_style("#DCFCE7", "#15803D", "#166534"))

    b.add_vertex(
        "m-critic",
        card_text("特权双头评价器 (V<sup>r</sup>, V<sup>c</sup>)", "解析防撞 h<sub>i</sub> + 上臂 c<sub>ua</sub> + 捕获点 h<sub>cp</sub>", 20.5, 18),
        952, 142, 382, 106,
        box_style("#DBEAFE", "#2563EB", 2.0, sl=52, sr=26),
    )
    b.add_icon("ic-m-crit", "scale", 962, 179, 32, 32)
    b.add_icon("ic-m-crit-fl", "flame", 1304, 148, 23, 23)
    b.add_vertex("tag-m-3a", "改③", 1236, 149, 60, 28, badge_style("#FFEDD5", "#EA580C", "#9A3412"))

    # Decoupled Horizon Strip (Core Mod 3)
    b.add_vertex("m-hor-card", "", 522, 276, 812, 166, S_INNER_CARD)
    b.add_vertex("tag-m-3b", "改③", 534, 284, 60, 28, badge_style("#FFEDD5", "#EA580C", "#9A3412"))
    b.add_vertex(
        "m-hor-title",
        "快慢视野解耦反传（首轮关闭在线 QP 投影 collect_project=0）",
        604, 283, 720, 32, S_NOTE_BOLD,
    )
    b.add_vertex("m-hor-tlbl", "任务 H=32", 534, 330, 112, 36, S_NOTE_BOLD)
    for i in range(8):
        b.add_vertex(
            f"m-htask-{i}",
            f"{4*i+1}-{4*i+4}",
            648 + i * 62, 330, 58, 36,
            f"rounded=1;arcSize=18;whiteSpace=wrap;html=1;fillColor=#BFDBFE;strokeColor=#2563EB;strokeWidth=1.5;fontFamily={FONT};fontSize=18;fontStyle=1;fontColor=#0F172A;spacing=0;",
        )
    b.add_vertex("m-hor-tval", "+ V<sup>r</sup>(s&#770;<sub>32</sub>)", 1148, 330, 178, 36, S_NOTE_BOLD)

    b.add_vertex("m-hor-slbl", "安全 k=4", 534, 386, 112, 36, S_NOTE_BOLD)
    for i in range(8):
        bx = 648 + i * 62
        b.add_vertex(
            f"m-hsafe-{i}",
            f"块{i+1}",
            bx, 386, 46, 36,
            f"rounded=1;arcSize=18;whiteSpace=wrap;html=1;fillColor=#FEE2E2;strokeColor=#DC2626;strokeWidth=1.5;fontFamily={FONT};fontSize=18;fontStyle=1;fontColor=#7F1D1D;spacing=0;",
        )
        if i < 7:
            b.add_icon(f"ic-m-sg-{i}", "stopgrad", bx + 47, 396, 15, 15)
    b.add_vertex("m-hor-sval", "每4步止梯 sg(&kappa;)", 1148, 386, 178, 36, S_NOTE_BOLD)

    # Single-Stage SuperMimic Pure Actor Box (Left) + Deliberately Deferred Box (Right)
    b.add_vertex("m-act-grp", "单阶段端到端非对称训练（精简版 A1，零额外网络）", 522, 474, 812, 316, S_SUB_LAV)
    b.add_vertex(
        "m-actor",
        card_text("SuperMimic 纯 Actor (MultiEncoderAE)", "输入 (10步本体, 纯机器人 g<sub>t</sub>, o<sub>t</sub><sup>vis</sup>) &rarr; 动作 a<sub>t</sub><br>想象期经 _synth_sensor() 合成带噪本体观测，直收反向梯度 &nabla;J", 21, 18),
        544, 526, 768, 122,
        box_style("#99F6E4", "#0F766E", 2.1, sl=58, sr=110),
    )
    b.add_icon("ic-m-act", "cpu", 556, 571, 34, 34)
    b.add_icon("ic-m-act-fl", "flame", 1278, 534, 24, 24)
    b.add_vertex("tag-m-act", "保留主干", 1178, 534, 94, 28, badge_style("#DCFCE7", "#15803D", "#166534"))

    # Deliberately Deferred Risk-Reduction Strip inside group
    b.add_vertex(
        "m-defer-card",
        card_text("刻意推迟的高风险模块（首轮不引入，把排错变量压到最少）", "&#10005; 暂不加估计头 E<sub>&phi;</sub>　｜　&#10005; 暂不拆两阶段 DAgger　｜　&#10005; 暂不上学生 WM (B1/B2)", 19, 18),
        544, 672, 768, 96,
        box_style("#FFFBEB", "#D97706", 1.7, sl=18, sr=12),
    )

    # Smooth Evolution Roadmap Strip at bottom of Panel (b)
    b.add_vertex("m-evo-card", "", 522, 818, 812, 122, S_SUB_AMB)
    b.add_vertex("m-evo-title", "零推倒平滑演进路径（共用同一套特权 Dynamics 与双头 Critic）", 538, 826, 780, 32, S_NOTE_BOLD)
    b.add_vertex("m-evo-1", "v1.0 起步版<br>(本方案)", 542, 868, 152, 58, badge_style("#99F6E4", "#0F766E", "#0F172A"))
    b.add_vertex("m-evo-2", "+ 头相机 / E<sub>&phi;</sub><br>(完整路线 A1)", 736, 868, 174, 58, badge_style("#EDE9FE", "#6D28D9", "#4C1D95"))
    b.add_vertex("m-evo-3", "+ 教师 DAgger<br>(路线 A2)", 952, 868, 168, 58, badge_style("#DBEAFE", "#2563EB", "#1E3A8A"))
    b.add_vertex("m-evo-4", "+ 学生 WM 上机<br>(路线 B1 / B2)", 1162, 868, 158, 58, badge_style("#FEF3C7", "#B45309", "#78350F"))

    # ---- Panel (c): 50 Hz Real-Robot Deployment (Official ONNX + Mod 4) ----
    b.add_vertex("mc-badge", "剥离世界模型 · 无在线 CBF-QP", 1408, 132, 352, 48, S_PILL_WARN)
    b.add_icon("ic-mc-banwm", "ban_wm", 1418, 143, 26, 26)

    b.add_vertex(
        "mc-sens",
        card_text("G1 真机传感 (50 Hz)", "10步本体 + 粗视觉槽 o<sup>vis</sup>", 21, 18.5),
        1408, 212, 352, 104,
        box_style("#CCFBF1", "#0F766E", 1.8, sl=50, sr=8),
    )
    b.add_icon("ic-mc-sens", "camera", 1418, 248, 30, 30)

    b.add_vertex(
        "mc-actor",
        card_text("冻结纯 Actor (.onnx)", "官方 ONNX 导出 (~1-2 ms)", 20.5, 18),
        1408, 370, 352, 114,
        box_style("#99F6E4", "#0F766E", 2.1, sl=50, sr=12),
    )
    b.add_icon("ic-mc-act", "cpu", 1418, 411, 30, 30)
    b.add_icon("ic-mc-frz", "snowflake", 1726, 378, 26, 26)

    b.add_vertex(
        "mc-guard",
        card_text("纯本体硬护栏 &Pi;<sub>prop</sub>", "关节限幅、自碰撞急停 &lt;0.2ms", 20.5, 18),
        1408, 542, 352, 114,
        box_style("#FEE2E2", "#DC2626", 2.0, sl=52, sr=6),
    )
    b.add_icon("ic-mc-shd", "shield", 1418, 582, 32, 32)
    b.add_vertex("tag-m-4", "改④", 1692, 549, 60, 28, badge_style("#FFEDD5", "#EA580C", "#9A3412"))

    b.add_vertex(
        "mc-robot",
        card_text("Unitree G1 关节 PD", "50Hz · q<sup>des</sup>=q<sup>default</sup>+&alpha;<sub>a</sub>&#8857;a<sup>safe</sup><br>原地搬箱 / 1.44 m 搬运", 21, 18),
        1408, 718, 352, 146,
        box_style("#F1F5F9", "#334155", 2.1, sl=66, sr=6),
    )
    b.add_icon("ic-mc-g1", "humanoid_box", 1418, 766, 48, 48)

    # ---- Bottom Legend Bar ----
    b.add_vertex("leg-bar-m", "", 20, 986, 1760, 58, S_LEGEND_BAR)
    b.add_vertex("leg-b-keep", "保留", 34, 1000, 62, 30, badge_style("#DCFCE7", "#15803D", "#166534"))
    b.add_vertex("leg-t-keep", "零改复用", 102, 1000, 88, 30, S_LEG_TXT)
    b.add_vertex("leg-b-mod", "改①-④", 202, 1000, 80, 30, badge_style("#FFEDD5", "#EA580C", "#9A3412"))
    b.add_vertex("leg-t-mod", "最小手术", 288, 1000, 88, 30, S_LEG_TXT)

    leg_items = [
        ("snowflake", "冻结", 54),
        ("flame", "可训练", 74),
        ("eye", "特权", 54),
        ("shield", "硬护栏", 74),
        ("stopgrad", "止梯", 54),
        ("humanoid_box", "G1搬箱", 90),
    ]
    lx = 392
    for idx, (ic, txt, tw) in enumerate(leg_items):
        b.add_icon(f"leg-ic-m-{idx}", ic, lx, 1002, 26, 26)
        b.add_vertex(f"leg-tx-m-{idx}", txt, lx + 30, 1000, tw, 30, S_LEG_TXT)
        lx += 30 + tw + 12

    b.add_vertex("leg-sep-m", "", lx + 2, 999, 1, 32, S_DIVIDER)
    lx += 16
    b.add_line_legend_segment("leg-ln-m1", lx, 1015, lx + 38, "#1E293B", False)
    b.add_vertex("leg-lnt-m1", "前向流", lx + 44, 1000, 76, 30, S_LEG_TXT)
    lx += 132
    b.add_line_legend_segment("leg-ln-m2", lx, 1015, lx + 38, "#DC2626", True)
    b.add_vertex("leg-lnt-m2", "反向梯度", lx + 44, 1000, 94, 30, S_LEG_TXT)
    lx += 150
    b.add_line_legend_segment("leg-ln-m3", lx, 1015, lx + 38, "#2563EB", True)
    b.add_vertex("leg-lnt-m3", "导出ONNX", lx + 44, 1000, 114, 30, S_LEG_TXT)

    # ---- Clean Non-Overlapping Connectors ----
    b.add_edge("em-sim-priv", "m-sim", "m-priv", edge_style("#1E293B", False, 2.1, 0.5, 1, 0.5, 0))
    b.add_edge(
        "em-sim-real", "m-sim", "m-real",
        edge_style("#1E293B", False, 2.1, 0, 0.5, 0, 0.5),
        waypoints=[(32, 185), (32, 458)],
    )
    b.add_edge(
        "em-priv-wm", "m-priv", "m-wm",
        edge_style("#1E293B", False, 2.1, 1, 0.5, 0, 0.5),
        waypoints=[(472, 320), (472, 195)],
    )
    b.add_edge(
        "em-real-act", "m-real", "m-actor",
        edge_style("#1E293B", False, 2.1, 1, 0.5, 0, 0.5),
        waypoints=[(472, 458), (472, 587)],
    )
    b.add_edge("em-wm-crit", "m-wm", "m-critic", edge_style("#1E293B", False, 2.1, 1, 0.5, 0, 0.5))
    b.add_vertex("lbl-m-wm-crit", "s&#770;<sub>1:32</sub>", 896, 160, 56, 28, edge_halo_label("#FAFAFC"))

    # Backprop gradient arrows (left from Dynamics, right from Dual Critic -> Pure Actor)
    b.add_edge(
        "em-wm-grad", "m-wm", "m-actor",
        edge_style("#DC2626", True, 2.0, 0, 0.82, 0, 0.25),
        waypoints=[(508, 229), (508, 556)],
    )
    b.add_vertex("lbl-m-g1", "&nabla;J", 514, 444, 42, 26, edge_halo_label("#FAFAFC", "left"))
    b.add_edge(
        "em-crit-grad", "m-critic", "m-actor",
        edge_style("#DC2626", True, 2.0, 1, 0.82, 1, 0.25),
        waypoints=[(1346, 229), (1346, 556)],
    )
    b.add_vertex("lbl-m-g2", "&nabla;J", 1296, 444, 42, 26, edge_halo_label("#FAFAFC", "right"))

    # Export ONNX arrow -> Panel (c)
    b.add_edge(
        "em-deploy", "m-actor", "mc-actor",
        edge_style("#2563EB", True, 2.1, 1, 0.65, 0, 0.5),
        waypoints=[(1370, 605), (1370, 427)],
    )
    b.add_vertex("lbl-m-dep", "导出<br>ONNX", 1344, 294, 56, 48, edge_halo_label("#FFFFFF"))

    # Evolution strip arrows
    b.add_edge("em-e12", "m-evo-1", "m-evo-2", edge_style("#0F766E", False, 2.0, 1, 0.5, 0, 0.5))
    b.add_edge("em-e23", "m-evo-2", "m-evo-3", edge_style("#6D28D9", False, 2.0, 1, 0.5, 0, 0.5))
    b.add_edge("em-e34", "m-evo-3", "m-evo-4", edge_style("#2563EB", False, 2.0, 1, 0.5, 0, 0.5))

    # Panel (c) deploy spine
    b.add_edge("em-c1", "mc-sens", "mc-actor", edge_style("#1E293B", False, 2.1, 0.5, 1, 0.5, 0))
    b.add_vertex("lbl-mc1", "o<sub>t</sub><sup>real</sup>", 1592, 328, 88, 28, S_EDGE_LABEL)
    b.add_edge("em-c2", "mc-actor", "mc-guard", edge_style("#1E293B", False, 2.1, 0.5, 1, 0.5, 0))
    b.add_vertex("lbl-mc2", "策略动作 a<sub>t</sub>", 1592, 498, 138, 28, S_EDGE_LABEL)
    b.add_edge("em-c3", "mc-guard", "mc-robot", edge_style("#1E293B", False, 2.1, 0.5, 1, 0.5, 0))
    b.add_vertex("lbl-mc3", "安全动作 a<sub>t</sub><sup>safe</sup>", 1592, 672, 158, 28, S_EDGE_LABEL)

    return b.build()


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    xml_m = build_route_mindelta()
    assert_min_font(xml_m, "Section 7 MinDelta", 18.0)
    out_file = OUT_DIR / "route_mindelta_framework.drawio"
    out_file.write_text(xml_m, encoding="utf-8")
    print(f"Generated v9 all-bold (>=18px) draw.io: {out_file}")


if __name__ == "__main__":
    main()
