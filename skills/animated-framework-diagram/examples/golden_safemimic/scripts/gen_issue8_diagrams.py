#!/usr/bin/env python3
"""Generate publication-grade Chinese draw.io diagrams for Issue #8 (v8 - Strict >=16px Microsoft YaHei floor).

v8 typographic contract:
- Standard Microsoft YaHei font stack ('Microsoft YaHei,Noto Sans CJK SC').
- Hard minimum font-size floor enforced programmatically across EVERY cell & inline span:
  * Minimum floor (micro-tiles, edge labels, compact subtitles, footnotes): 16px - 17px
  * Module main titles: 18px - 19.5px Bold | Sub-route titles: 17.5px - 18.5px Bold
  * Zone titles: 21.5px Bold | Main figure title: 27.5px - 28px Bold
- Crisp embedded SVG iconography, ZERO bottom formula strips, 0 QA errors.
"""

from __future__ import annotations

import re
import urllib.parse
from pathlib import Path
from xml.sax.saxutils import escape


OUT_DIR = Path("/home/cyun/Desktop/my_project/w4/safemimic_ws_issue8/results/issue8")
TABLER_DIR = Path(
    "/home/cyun/.gemini/config/skills/drawio-diagram-builder/assets/icons/tabler/outline"
)


def xml_attr(val: str) -> str:
    return escape(val, {'"': "&quot;"})


def load_tabler(name: str, stroke: str, fill: str = "none", sw: str = "2") -> str:
    raw = (TABLER_DIR / f"{name}.svg").read_text()
    if "<!--" in raw:
        raw = raw.split("-->", 1)[1].strip()
    raw = raw.replace('stroke="currentColor"', f'stroke="{stroke}"')
    raw = raw.replace('stroke-width="2"', f'stroke-width="{sw}"')
    if fill != "none":
        raw = raw.replace('fill="none"', f'fill="{fill}"', 1)
    return " ".join(raw.split())


def build_icon_library() -> dict[str, str]:
    svgs: dict[str, str] = {
        "snowflake": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
            'fill="none" stroke="#2563EB" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<line x1="12" y1="2" x2="12" y2="22"/>'
            '<line x1="3.34" y1="7" x2="20.66" y2="17"/>'
            '<line x1="20.66" y1="7" x2="3.34" y2="17"/>'
            '<polyline points="9.5,4.5 12,7 14.5,4.5"/>'
            '<polyline points="9.5,19.5 12,17 14.5,19.5"/>'
            '<polyline points="4.3,10.5 7.5,9.5 6.8,6.2"/>'
            '<polyline points="19.7,13.5 16.5,14.5 17.2,17.8"/>'
            '<polyline points="17.2,6.2 16.5,9.5 19.7,10.5"/>'
            '<polyline points="6.8,17.8 7.5,14.5 4.3,13.5"/>'
            '<circle cx="12" cy="12" r="2.2" fill="#DBEAFE" stroke="#2563EB" stroke-width="1.6"/>'
            "</svg>"
        ),
        "flame": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">'
            '<path d="M12.5 2C12.5 2 18 6.5 18 12.2C18 16.8 15.2 20.5 11.8 20.5C8.2 20.5 5.5 17.4 5.5 13.4'
            'C5.5 10.6 7.1 8.1 8.5 6.8C8.3 8.5 9.1 9.6 10.1 9.8C9.6 7.2 10.8 4.1 12.5 2Z" '
            'fill="#F97316" stroke="#C2410C" stroke-width="1.4" stroke-linejoin="round"/>'
            '<path d="M12.2 10.2C12.2 10.2 14.8 12.6 14.8 15.4C14.8 17.6 13.5 19.2 11.8 19.2'
            'C10.1 19.2 8.9 17.8 8.9 15.9C8.9 14.3 9.9 12.8 10.7 12.1C10.7 13.1 11.3 13.6 11.8 13.6'
            'C11.6 12.3 11.8 11.1 12.2 10.2Z" fill="#FDE047"/>'
            "</svg>"
        ),
        "teacher": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
            'fill="none" stroke="#1D4ED8" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
            '<polygon points="12,3 2,8.5 12,14 22,8.5" fill="#DBEAFE" stroke="#1D4ED8"/>'
            '<path d="M6 10.8V16.2C6 18 8.7 19.5 12 19.5C15.3 19.5 18 18 18 16.2V10.8" fill="#EFF6FF"/>'
            '<line x1="21" y1="9" x2="21" y2="15.5" stroke="#D97706" stroke-width="2"/>'
            '<circle cx="21" cy="16.5" r="1.3" fill="#D97706" stroke="none"/>'
            "</svg>"
        ),
        "humanoid_box": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="36" height="36" viewBox="0 0 36 36" '
            'fill="none" stroke-linecap="round" stroke-linejoin="round">'
            '<rect x="7.5" y="3" width="8" height="6.5" rx="2.5" fill="#E2E8F0" stroke="#1E293B" stroke-width="1.6"/>'
            '<rect x="11" y="5" width="3.8" height="2.2" rx="1" fill="#38BDF8" stroke="none"/>'
            '<rect x="7" y="11" width="9" height="10.5" rx="2" fill="#CBD5E1" stroke="#1E293B" stroke-width="1.6"/>'
            '<path d="M9.5 21.5L8 32.5M13.5 21.5L15.5 32.5" stroke="#1E293B" stroke-width="2.2"/>'
            '<line x1="6.5" y1="33" x2="10.2" y2="33" stroke="#1E293B" stroke-width="2"/>'
            '<line x1="14" y1="33" x2="18" y2="33" stroke="#1E293B" stroke-width="2"/>'
            '<path d="M16 13.5L21 15.5" stroke="#1E293B" stroke-width="2"/>'
            '<path d="M16 17.5L21 19" stroke="#1E293B" stroke-width="2"/>'
            '<polygon points="21,12.5 27.5,9.5 34,12.5 27.5,15.5" fill="#FDE68A" stroke="#B45309" stroke-width="1.4"/>'
            '<polygon points="21,12.5 27.5,15.5 27.5,23 21,20" fill="#F59E0B" stroke="#B45309" stroke-width="1.4"/>'
            '<polygon points="34,12.5 27.5,15.5 27.5,23 34,20" fill="#FBBF24" stroke="#B45309" stroke-width="1.4"/>'
            "</svg>"
        ),
        "gauge": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="28" height="24" viewBox="0 0 28 24" '
            'fill="none" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M4 19 A10 10 0 0 1 10 10" stroke="#16A34A" stroke-width="3.2"/>'
            '<path d="M10.5 9.8 A10 10 0 0 1 17.5 9.8" stroke="#EAB308" stroke-width="3.2"/>'
            '<path d="M18 10 A10 10 0 0 1 24 19" stroke="#DC2626" stroke-width="3.2"/>'
            '<line x1="14" y1="19" x2="20" y2="12.5" stroke="#1E293B" stroke-width="2.2"/>'
            '<circle cx="14" cy="19" r="2.3" fill="#1E293B"/>'
            "</svg>"
        ),
        "stopgrad": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none">'
            '<circle cx="12" cy="12" r="10" fill="#FEE2E2" stroke="#DC2626" stroke-width="1.8"/>'
            '<line x1="9.3" y1="7" x2="9.3" y2="17" stroke="#DC2626" stroke-width="2.4" stroke-linecap="round"/>'
            '<line x1="14.7" y1="7" x2="14.7" y2="17" stroke="#DC2626" stroke-width="2.4" stroke-linecap="round"/>'
            "</svg>"
        ),
        "eye": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
            'fill="none" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M2 12C4.6 7.5 8 5.5 12 5.5C16 5.5 19.4 7.5 22 12C19.4 16.5 16 18.5 12 18.5C8 18.5 4.6 16.5 2 12Z" '
            'fill="#DBEAFE" stroke="#1D4ED8" stroke-width="1.9"/>'
            '<circle cx="12" cy="12" r="3.2" fill="#1D4ED8"/>'
            '<circle cx="13" cy="11" r="1" fill="#FFFFFF"/>'
            "</svg>"
        ),
        "alert": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
            'fill="none" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M12 3L21.5 19.5H2.5L12 3Z" fill="#FEF3C7" stroke="#B45309" stroke-width="1.9"/>'
            '<line x1="12" y1="9.2" x2="12" y2="14.2" stroke="#B45309" stroke-width="2.2"/>'
            '<circle cx="12" cy="17" r="1.2" fill="#B45309"/>'
            "</svg>"
        ),
        "ban_wm": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
            'fill="none" stroke-linecap="round" stroke-linejoin="round">'
            '<circle cx="12" cy="12" r="8.5" fill="#F1F5F9" stroke="#64748B" stroke-width="1.6"/>'
            '<path d="M4.2 9.5h15.6M4.2 14.5h15.6" stroke="#94A3B8" stroke-width="1.3"/>'
            '<ellipse cx="12" cy="12" rx="3.8" ry="8.5" stroke="#94A3B8" stroke-width="1.3"/>'
            '<line x1="4" y1="4" x2="20" y2="20" stroke="#DC2626" stroke-width="2.4"/>'
            "</svg>"
        ),
        "shield": load_tabler("shield-check", "#C53030", "#FEE2E2", "2"),
        "camera": load_tabler("camera", "#0F766E", "#CCFBF1", "1.9"),
        "world": load_tabler("world", "#1D4ED8", "#DBEAFE", "1.8"),
        "eye_off": load_tabler("eye-off", "#B91C1C", "none", "2"),
        "scale": load_tabler("scale", "#1D4ED8", "none", "1.9"),
        "cpu": load_tabler("cpu", "#0F766E", "#CCFBF1", "1.8"),
        "check": load_tabler("circle-check", "#15803D", "#DCFCE7", "1.9"),
        "stack": load_tabler("stack", "#0F766E", "#CCFBF1", "1.8"),
        "refresh": load_tabler("refresh", "#0F766E", "none", "2.1"),
    }
    uris: dict[str, str] = {}
    for k, svg in svgs.items():
        uri = "data:image/svg+xml," + urllib.parse.quote(svg, safe="")
        assert ";" not in uri, f"Semicolon leaked into SVG URI for {k}"
        uris[k] = uri
    return uris


ICONS = build_icon_library()


class DrawioBuilder:
    def __init__(self, page_w: int, page_h: int, name: str):
        self.page_w = page_w
        self.page_h = page_h
        self.name = name
        self.cells: list[str] = []

    def add_vertex(
        self,
        cid: str,
        value: str,
        x: int,
        y: int,
        w: int,
        h: int,
        style: str,
        parent: str = "1",
    ) -> None:
        self.cells.append(
            f'        <mxCell id="{cid}" value="{xml_attr(value)}" '
            f'style="{xml_attr(style)}" vertex="1" parent="{parent}">\n'
            f'          <mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/>\n'
            f"        </mxCell>"
        )

    def add_icon(self, cid: str, icon_name: str, x: int, y: int, w: int, h: int) -> None:
        st = (
            f"shape=image;verticalLabelPosition=bottom;verticalAlign=top;"
            f"imageAspect=1;aspect=fixed;image={ICONS[icon_name]};"
        )
        self.add_vertex(cid, "", x, y, w, h, st)

    def add_top_stacked_cards(
        self,
        cid_prefix: str,
        x: int,
        y: int,
        w: int,
        h: int,
        fill_back: str,
        stroke: str,
        arc: int = 8,
    ) -> None:
        st2 = (
            f"rounded=1;whiteSpace=wrap;html=1;arcSize={arc};"
            f"fillColor={fill_back};strokeColor={stroke};strokeWidth=1.2;opacity=65;"
        )
        st1 = (
            f"rounded=1;whiteSpace=wrap;html=1;arcSize={arc};"
            f"fillColor={fill_back};strokeColor={stroke};strokeWidth=1.3;opacity=88;"
        )
        self.add_vertex(f"{cid_prefix}-bk2", "", x + 16, y - 10, w - 32, h, st2)
        self.add_vertex(f"{cid_prefix}-bk1", "", x + 8, y - 5, w - 16, h, st1)

    def add_edge(
        self,
        cid: str,
        source: str,
        target: str,
        style: str,
        waypoints: list[tuple[int, int]] | None = None,
        value: str = "",
    ) -> None:
        if waypoints:
            pts = "\n".join(
                f'              <mxPoint x="{px}" y="{py}"/>' for px, py in waypoints
            )
            geo = (
                '          <mxGeometry relative="1" as="geometry">\n'
                '            <Array as="points">\n'
                f"{pts}\n"
                "            </Array>\n"
                "          </mxGeometry>"
            )
        else:
            geo = '          <mxGeometry relative="1" as="geometry"/>'
        self.cells.append(
            f'        <mxCell id="{cid}" value="{xml_attr(value)}" '
            f'style="{xml_attr(style)}" edge="1" parent="1" '
            f'source="{source}" target="{target}">\n'
            f"{geo}\n"
            f"        </mxCell>"
        )

    def add_line_legend_segment(
        self,
        cid: str,
        x1: int,
        y: int,
        x2: int,
        color: str,
        dashed: bool = False,
    ) -> None:
        anc_style = "ellipse;whiteSpace=wrap;html=1;fillColor=none;strokeColor=none;"
        s_id = f"{cid}-s"
        t_id = f"{cid}-t"
        self.add_vertex(s_id, "", x1, y - 1, 2, 2, anc_style)
        self.add_vertex(t_id, "", x2, y - 1, 2, 2, anc_style)
        parts = [
            "endArrow=block",
            "endFill=1",
            "html=1",
            "rounded=0",
            f"strokeColor={color}",
            "strokeWidth=2.3",
            "exitX=1",
            "exitY=0.5",
            "entryX=0",
            "entryY=0.5",
        ]
        if dashed:
            parts.extend(["dashed=1", "dashPattern=6 3"])
        self.add_edge(cid, s_id, t_id, ";".join(parts) + ";")

    def build(self) -> str:
        body = "\n".join(self.cells)
        return (
            '<mxfile host="app.diagrams.net">\n'
            f'  <diagram id="diag-1" name="{xml_attr(self.name)}">\n'
            f'    <mxGraphModel dx="{self.page_w}" dy="{self.page_h}" grid="1" gridSize="10" guides="1" '
            f'tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" '
            f'pageWidth="{self.page_w}" pageHeight="{self.page_h}" math="0" shadow="0">\n'
            "      <root>\n"
            '        <mxCell id="0"/>\n'
            '        <mxCell id="1" parent="0"/>\n'
            f"{body}\n"
            "      </root>\n"
            "    </mxGraphModel>\n"
            "  </diagram>\n"
            "</mxfile>\n"
        )


# ==============================================================================
# Strict >= 18px Microsoft YaHei Typography (v9 - Enlarged for effortless reading)
# ==============================================================================
FONT = "Microsoft YaHei,Noto Sans CJK SC"
INK = "#0F172A"
SUB_INK = "#334155"


def card_text(title: str, sub: str, title_px: float = 21.5, sub_px: float = 18.5) -> str:
    assert title_px >= 18 and sub_px >= 18, f"Font below 18px floor: {title_px}/{sub_px}"
    return (
        f'<div style="line-height:1.25;">'
        f'<span style="font-size:{title_px}px;font-weight:700;color:{INK};">{title}</span><br>'
        f'<span style="font-size:{sub_px}px;font-weight:700;color:{SUB_INK};">{sub}</span>'
        f"</div>"
    )


S_TITLE = (
    f"text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;"
    f"whiteSpace=wrap;rounded=0;fontFamily={FONT};fontSize=30.5;fontStyle=1;fontColor=#0F172A;"
)
S_SUBTITLE = (
    f"text;html=1;strokeColor=none;fillColor=none;align=right;verticalAlign=middle;"
    f"whiteSpace=wrap;rounded=0;fontFamily={FONT};fontSize=19;fontStyle=1;fontColor=#475569;"
)
S_ZONE_SIM = (
    f"rounded=1;whiteSpace=wrap;html=1;arcSize=3;fillColor=#FAFAFC;strokeColor=#94A3B8;"
    f"strokeWidth=1.8;dashed=1;dashPattern=6 4;align=left;verticalAlign=top;"
    f"spacingLeft=12;spacingTop=8;fontFamily={FONT};fontSize=23.5;fontStyle=1;fontColor=#0F172A;"
)
S_ZONE_DEPLOY = (
    f"rounded=1;whiteSpace=wrap;html=1;arcSize=3;fillColor=#F2FBF9;strokeColor=#3D9991;"
    f"strokeWidth=1.8;dashed=1;dashPattern=6 4;align=left;verticalAlign=top;"
    f"spacingLeft=12;spacingTop=8;fontFamily={FONT};fontSize=23.5;fontStyle=1;fontColor=#0F4C45;"
)
S_SUB_LAV = (
    f"rounded=1;whiteSpace=wrap;html=1;arcSize=4;fillColor=#F5F3FF;strokeColor=#8B7CC8;"
    f"strokeWidth=1.6;dashed=1;dashPattern=5 3;align=left;verticalAlign=top;"
    f"spacingLeft=10;spacingTop=7;fontFamily={FONT};fontSize=20;fontStyle=1;fontColor=#4C1D95;"
)
S_SUB_AMB = (
    f"rounded=1;whiteSpace=wrap;html=1;arcSize=4;fillColor=#FFFBEB;strokeColor=#D99B26;"
    f"strokeWidth=1.6;dashed=1;dashPattern=5 3;align=left;verticalAlign=top;"
    f"spacingLeft=10;spacingTop=7;fontFamily={FONT};fontSize=20;fontStyle=1;fontColor=#92400E;"
)
S_SUB_AMB_COMPACT = (
    f"rounded=1;whiteSpace=wrap;html=1;arcSize=4;fillColor=#FFFBEB;strokeColor=#D99B26;"
    f"strokeWidth=1.6;dashed=1;dashPattern=5 3;align=left;verticalAlign=top;"
    f"spacingLeft=10;spacingTop=7;fontFamily={FONT};fontSize=19;fontStyle=1;fontColor=#92400E;"
)
S_INNER_CARD = (
    "rounded=1;whiteSpace=wrap;html=1;arcSize=5;fillColor=#FFFFFF;strokeColor=#CBD5E1;strokeWidth=1.4;"
)
S_LEGEND_BAR = (
    "rounded=1;whiteSpace=wrap;html=1;arcSize=10;fillColor=#F8FAFC;strokeColor=#CBD5E1;strokeWidth=1.4;"
)
S_DIVIDER = "rounded=0;whiteSpace=wrap;html=1;fillColor=#CBD5E1;strokeColor=none;"


def box_style(
    fill: str,
    stroke: str,
    sw: float = 1.9,
    arc: int = 8,
    align: str = "left",
    sl: int = 50,
    sr: int = 8,
    st: int = 3,
    sb: int = 3,
    font_size: float = 18.5,
) -> str:
    assert font_size >= 18
    return (
        f"rounded=1;whiteSpace=wrap;html=1;arcSize={arc};fillColor={fill};strokeColor={stroke};"
        f"strokeWidth={sw};fontColor={INK};fontFamily={FONT};fontSize={font_size};fontStyle=1;"
        f"align={align};verticalAlign=middle;spacingLeft={sl};spacingRight={sr};"
        f"spacingTop={st};spacingBottom={sb};"
    )


def trapezoid_encoder_style(fill: str, stroke: str, sw: float = 1.9) -> str:
    return (
        f"shape=trapezoid;perimeter=trapezoidPerimeter;whiteSpace=wrap;html=1;fixedSize=1;size=12;"
        f"flipV=1;fillColor={fill};strokeColor={stroke};strokeWidth={sw};"
        f"fontColor={INK};fontFamily={FONT};fontSize=18.5;fontStyle=1;align=center;verticalAlign=middle;"
        f"spacingLeft=4;spacingRight=4;"
    )


S_PILL_WARN = (
    f"rounded=1;whiteSpace=wrap;html=1;arcSize=50;fillColor=#FEF2F2;strokeColor=#DC2626;"
    f"strokeWidth=1.6;fontColor=#991B1B;fontFamily={FONT};fontSize=18.5;fontStyle=1;"
    f"align=left;verticalAlign=middle;spacingLeft=38;spacingRight=4;"
)
S_OP_CIRCLE = (
    f"ellipse;whiteSpace=wrap;html=1;aspect=fixed;fillColor=#FFFFFF;strokeColor=#1E293B;"
    f"strokeWidth=2;fontColor=#0F172A;fontFamily={FONT};fontSize=22;fontStyle=1;"
)
S_NOTE = (
    f"text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;"
    f"whiteSpace=wrap;rounded=0;fontFamily={FONT};fontSize=18;fontStyle=1;fontColor=#334155;spacing=1;"
)
S_NOTE_BOLD = (
    f"text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;"
    f"whiteSpace=wrap;rounded=0;fontFamily={FONT};fontSize=18.5;fontStyle=1;fontColor=#0F172A;spacing=1;"
)
S_NOTE_CENTER = (
    f"text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;"
    f"whiteSpace=wrap;rounded=0;fontFamily={FONT};fontSize=18.5;fontStyle=1;fontColor=#334155;spacing=1;"
)
S_EDGE_LABEL = (
    f"text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;"
    f"whiteSpace=wrap;rounded=0;fontFamily={FONT};fontSize=18;fontStyle=1;fontColor=#1E293B;spacing=0;"
)


def edge_halo_label(bg: str = "#FFFFFF", align: str = "center", font_size: float = 18) -> str:
    assert font_size >= 18
    return (
        f"text;html=1;strokeColor=none;fillColor={bg};align={align};verticalAlign=middle;"
        f"whiteSpace=wrap;rounded=1;arcSize=30;fontFamily={FONT};fontSize={font_size};fontStyle=1;fontColor=#0F172A;spacing=0;"
    )


S_LEG_TXT = (
    f"text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;"
    f"whiteSpace=wrap;rounded=0;fontFamily={FONT};fontSize=18.5;fontStyle=1;fontColor=#0F172A;spacing=0;"
)


def edge_style(
    color: str = "#1E293B",
    dashed: bool = False,
    width: float = 2.1,
    ex: float | None = None,
    ey: float | None = None,
    nx: float | None = None,
    ny: float | None = None,
    edx: int | None = None,
    ndx: int | None = None,
) -> str:
    parts = [
        "edgeStyle=orthogonalEdgeStyle",
        "endArrow=block",
        "endFill=1",
        "html=1",
        "rounded=1",
        "orthogonalLoop=1",
        "jettySize=auto",
        f"strokeColor={color}",
        f"strokeWidth={width}",
    ]
    if dashed:
        parts.extend(["dashed=1", "dashPattern=6 3"])
    if ex is not None:
        parts.append(f"exitX={ex}")
    if ey is not None:
        parts.append(f"exitY={ey}")
    if edx is not None:
        parts.append(f"exitDx={edx}")
    if nx is not None:
        parts.append(f"entryX={nx}")
    if ny is not None:
        parts.append(f"entryY={ny}")
    if ndx is not None:
        parts.append(f"entryDx={ndx}")
    return ";".join(parts) + ";"


def build_route_a() -> str:
    b = DrawioBuilder(1800, 1060, "路线A_最小16px微软雅黑框架图")

    # ---- Clean Paper Header ----
    b.add_vertex(
        "title-a",
        "路线 A：训练期特权可微世界模型安全内化框架（50 Hz 部署）",
        20, 12, 1340, 42, S_TITLE,
    )
    b.add_vertex(
        "sub-a",
        "Unitree G1 · 仿真内化 &rarr; 真机轻量化",
        1360, 18, 420, 32, S_SUBTITLE,
    )
    b.add_vertex("top-rule-a", "", 20, 62, 1760, 2, S_DIVIDER)

    # ---- Three Clean Dashed Stage Zones ----
    b.add_vertex("zone-a1", "(a) 仿真与解耦感知", 20, 76, 416, 892, S_ZONE_SIM)
    b.add_vertex(
        "zone-a2",
        "(b) 训练期安全内化（共享可微世界模型 + 可选 A1 / A2）",
        476, 76, 870, 892, S_ZONE_SIM,
    )
    b.add_vertex("zone-a3", "(c) 50 Hz 真机部署", 1388, 76, 392, 892, S_ZONE_DEPLOY)

    # ---- Panel (a): Simulation & Decoupled Sensing ----
    b.add_vertex(
        "a-sim",
        card_text("域随机化人—箱仿真", "G1(29-DoF) + 自由箱体", 22, 18.5),
        54, 134, 366, 102,
        box_style("#F1F5F9", "#334155", 2.0, sl=62, sr=6),
    )
    b.add_icon("ic-a-sim", "humanoid_box", 62, 162, 46, 46)

    b.add_vertex(
        "a-priv",
        card_text("特权信息 (s<sub>t</sub><sup>full</sup>, e<sub>t</sub><sup>priv</sup>)", "箱姿/速度、质量/&mu;、余量 h", 21.5, 18.5),
        54, 266, 366, 106,
        box_style("#DBEAFE", "#2563EB", 1.8, sl=52, sr=6),
    )
    b.add_icon("ic-a-priv", "eye", 64, 303, 32, 32)

    b.add_vertex(
        "a-real",
        card_text("真机实际输入 o<sub>t</sub><sup>real</sup>", "10步本体 + 任务 g<sub>t</sub> + 粗视觉", 21.5, 18.5),
        54, 404, 366, 106,
        box_style("#CCFBF1", "#0F766E", 1.8, sl=52, sr=6),
    )
    b.add_icon("ic-a-real", "stack", 64, 441, 32, 32)

    # Decoupled Coarse-Vision Channel Visual Card
    b.add_vertex("a-vis-card", "", 54, 540, 366, 400, S_INNER_CARD)
    b.add_icon("ic-a-cam", "camera", 64, 556, 30, 30)
    b.add_vertex(
        "a-vis-title",
        "解耦粗视觉接口 o<sub>t</sub><sup>vis</sup>",
        100, 556, 312, 32, S_NOTE_BOLD,
    )
    for i, tlbl in enumerate(["t₀", "t₁", "t₂", "t₃"]):
        b.add_vertex(f"a-vis-t-{i}", tlbl, 144 + i * 40, 600, 32, 26, S_EDGE_LABEL)

    b.add_vertex("a-vis-m1-lbl", "无相机", 62, 636, 76, 34, S_NOTE_BOLD)
    for i in range(4):
        fc = "#5EEAD4" if i == 0 else "#E2E8F0"
        sc = "#0F766E" if i == 0 else "#94A3B8"
        b.add_vertex(
            f"glyph-norgb-{i}",
            "1" if i == 0 else "0",
            142 + i * 40, 636, 34, 34,
            f"rounded=1;arcSize=22;whiteSpace=wrap;html=1;fillColor={fc};strokeColor={sc};strokeWidth=1.5;fontFamily={FONT};fontSize=18;fontStyle=1;fontColor=#0F172A;",
        )
    b.add_icon("ic-a-eyeoff1", "eye_off", 306, 641, 24, 24)
    b.add_vertex("a-vis-m1-tag", "盲操", 334, 636, 78, 34, S_NOTE_BOLD)

    b.add_vertex("a-vis-m2-lbl", "头相机", 62, 692, 76, 34, S_NOTE_BOLD)
    for i in range(4):
        fc = "#99F6E4" if i < 2 else "#E2E8F0"
        sc = "#0F766E" if i < 2 else "#94A3B8"
        b.add_vertex(
            f"glyph-rgbd-{i}",
            "1" if i < 2 else "0",
            142 + i * 40, 692, 34, 34,
            f"rounded=1;arcSize=22;whiteSpace=wrap;html=1;fillColor={fc};strokeColor={sc};strokeWidth=1.5;fontFamily={FONT};fontSize=18;fontStyle=1;fontColor=#0F172A;",
        )
    b.add_icon("ic-a-eyeoff2", "eye_off", 306, 697, 24, 24)
    b.add_vertex("a-vis-m2-tag", "遮挡", 334, 692, 78, 34, S_NOTE_BOLD)

    b.add_vertex("glyph-vis-leg1", "", 66, 754, 20, 20, "rounded=1;arcSize=22;fillColor=#5EEAD4;strokeColor=#0F766E;strokeWidth=1.3;")
    b.add_vertex("a-vis-leg1-t", "有效(m=1)", 90, 748, 126, 30, S_NOTE)
    b.add_vertex("glyph-vis-leg2", "", 222, 754, 20, 20, "rounded=1;arcSize=22;fillColor=#E2E8F0;strokeColor=#94A3B8;strokeWidth=1.3;")
    b.add_vertex("a-vis-leg2-t", "遮挡/本体接管", 246, 748, 170, 30, S_NOTE)

    b.add_vertex(
        "a-vis-foot",
        '<div style="line-height:1.45;">不接触原始 RGB 像素；<br>加装头相机前后结构零改动。</div>',
        66, 804, 344, 108, S_NOTE,
    )

    # ---- Panel (b): Shared Differentiable WM + Dual Critic + A1 / A2 ----
    b.add_top_stacked_cards("b-wm", 506, 142, 366, 104, "#DBEAFE", "#2563EB")
    b.add_vertex(
        "b-wm",
        card_text("特权可微世界模型 f<sub>&omega;</sub>", "(s<sup>full</sup>, a<sub>t</sub>, &xi;<sub>phys</sub>) &rarr; s&#770;<sub>t+1</sub><sup>full</sup>", 21.5, 18.5),
        506, 142, 366, 104,
        box_style("#BFDBFE", "#1D4ED8", 2.1, sl=52, sr=26),
    )
    b.add_icon("ic-b-wm", "world", 516, 178, 32, 32)
    b.add_icon("ic-b-wm-tr", "flame", 842, 148, 24, 24)

    b.add_vertex(
        "b-critic",
        card_text("特权双头评价器 (V<sup>r</sup>, V<sup>c</sup>)", "防撞屏障 h<sub>i</sub> + 捕获点 h<sub>cp</sub>", 21.5, 18.5),
        938, 142, 378, 104,
        box_style("#DBEAFE", "#2563EB", 1.9, sl=52, sr=26),
    )
    b.add_icon("ic-b-crit", "scale", 948, 178, 32, 32)
    b.add_icon("ic-b-crit-tr", "flame", 1286, 148, 24, 24)

    # Decoupled-Horizon Imagination Strip (EVERY tile >= 18px Bold!)
    b.add_vertex("b-hor-card", "", 506, 270, 810, 158, S_INNER_CARD)
    b.add_vertex(
        "b-hor-title",
        '<b>快慢视野解耦反传</b><span style="color:#475569;">（32 步任务连传 vs. 每 4 步安全止梯）</span>',
        518, 279, 788, 32, S_NOTE,
    )
    b.add_vertex("b-hor-tlbl", "任务 H=32", 518, 322, 112, 36, S_NOTE_BOLD)
    for i in range(8):
        b.add_vertex(
            f"glyph-htask-{i}",
            f"{4*i+1}-{4*i+4}",
            630 + i * 62, 322, 58, 36,
            f"rounded=1;arcSize=18;whiteSpace=wrap;html=1;fillColor=#BFDBFE;strokeColor=#2563EB;strokeWidth=1.5;fontFamily={FONT};fontSize=18;fontStyle=1;fontColor=#0F172A;spacing=0;",
        )
    b.add_vertex("b-hor-tval", "+ V<sup>r</sup>(s&#770;<sub>32</sub>)", 1130, 322, 180, 36, S_NOTE_BOLD)

    b.add_vertex("b-hor-slbl", "安全 k=4", 518, 376, 112, 36, S_NOTE_BOLD)
    for i in range(8):
        bx = 630 + i * 62
        b.add_vertex(
            f"glyph-hsafe-{i}",
            f"块{i+1}",
            bx, 376, 46, 36,
            f"rounded=1;arcSize=18;whiteSpace=wrap;html=1;fillColor=#FEE2E2;strokeColor=#DC2626;strokeWidth=1.5;fontFamily={FONT};fontSize=18;fontStyle=1;fontColor=#7F1D1D;spacing=0;",
        )
        if i < 7:
            b.add_icon(f"ic-sg-{i}", "stopgrad", bx + 47, 386, 15, 15)
    b.add_vertex("b-hor-sval", "每4步止梯 sg(&kappa;)", 1130, 376, 182, 36, S_NOTE_BOLD)

    # Optional Sub-Route A1 (Left)
    b.add_vertex("sub-a1", "子路线 A1：单阶段端到端", 506, 460, 382, 430, S_SUB_LAV)
    b.add_vertex(
        "a1-est",
        card_text("轻量特权估计头 E<sub>&phi;</sub>", "o<sub>t</sub><sup>real</sup> &rarr; e&#770;<sub>t</sub> (箱姿/重/余量)", 20.5, 18),
        522, 514, 350, 88,
        trapezoid_encoder_style("#EDE9FE", "#6D28D9", 1.9),
    )
    b.add_icon("ic-a1-est-tr", "flame", 834, 520, 22, 22)

    b.add_vertex("op-a1-fuse", "&oplus;", 680, 622, 34, 34, S_OP_CIRCLE)

    b.add_vertex(
        "a1-actor",
        card_text("盲学生策略 &pi;<sub>stu</sub>", "(o<sup>real</sup>, e&#770;<sub>t</sub>) &rarr; a<sub>t</sub> (直收梯度)", 21, 18),
        522, 680, 350, 106,
        box_style("#99F6E4", "#0F766E", 2.1, sl=48, sr=24),
    )
    b.add_icon("ic-a1-act", "cpu", 532, 718, 30, 30)
    b.add_icon("ic-a1-act-tr", "flame", 840, 687, 24, 24)

    b.add_vertex(
        "a1-note",
        '<div style="line-height:1.38;">无师—生信息差；想象期经 M<sub>obs</sub> 对齐实机观测。</div>',
        522, 796, 350, 86, S_NOTE,
    )

    # Optional Sub-Route A2 (Right)
    b.add_vertex("sub-a2", "子路线 A2：两阶段蒸馏", 934, 460, 382, 430, S_SUB_AMB)
    b.add_vertex(
        "a2-teach",
        card_text("阶段 1：特权教师 &pi;<sub>teach</sub>", "(o<sup>prop</sup>, e<sup>priv</sup>, g<sub>t</sub>) &rarr; a<sup>teach</sup>", 20.5, 18),
        950, 514, 350, 92,
        box_style("#DBEAFE", "#2563EB", 1.9, sl=50, sr=24),
    )
    b.add_icon("ic-a2-tch", "teacher", 960, 544, 30, 30)
    b.add_icon("ic-a2-tch-tr", "flame", 1268, 520, 22, 22)

    b.add_vertex(
        "a2-actor",
        card_text("阶段 2：真机学生 &pi;<sub>stu</sub>", "o<sub>t</sub><sup>real</sup> &rarr; a<sub>t</sub> (DAgger微调)", 21, 18),
        950, 680, 350, 106,
        box_style("#99F6E4", "#0F766E", 2.1, sl=48, sr=24),
    )
    b.add_icon("ic-a2-act", "cpu", 960, 718, 30, 30)
    b.add_icon("ic-a2-act-tr", "flame", 1268, 687, 24, 24)

    b.add_vertex(
        "a2-note",
        '<div style="line-height:1.38;">易定位特权上界与盲操掉点；规避虚拟传感误差。</div>',
        950, 796, 350, 86, S_NOTE,
    )

    b.add_vertex(
        "b-select-lbl",
        "任选 A1 或 A2 训练 &rarr; 冻结导出学生参数 &theta;* 至 50 Hz 真机",
        496, 922, 830, 34, S_NOTE_CENTER,
    )

    # ---- Panel (c): Real-Robot 50 Hz Deployment ----
    b.add_vertex(
        "c-badge",
        "剥离世界模型 · 无在线 CBF-QP",
        1408, 132, 352, 48, S_PILL_WARN,
    )
    b.add_icon("ic-c-banwm", "ban_wm", 1418, 143, 26, 26)

    b.add_vertex(
        "c-sens",
        card_text("G1 真机传感 (50 Hz)", "10步本体 + 粗视觉 o<sup>vis</sup>", 21, 18.5),
        1408, 212, 352, 104,
        box_style("#CCFBF1", "#0F766E", 1.8, sl=50, sr=8),
    )
    b.add_icon("ic-c-sens", "camera", 1418, 248, 30, 30)

    b.add_vertex(
        "c-actor",
        card_text("学生策略 &pi;<sub>stu</sub> (~1-2 ms)", "(A1含E<sub>&phi;</sub>) 安全约束已内化", 21, 18),
        1408, 370, 352, 114,
        box_style("#99F6E4", "#0F766E", 2.1, sl=50, sr=28),
    )
    b.add_icon("ic-c-act", "cpu", 1418, 411, 30, 30)
    b.add_icon("ic-c-frz", "snowflake", 1726, 378, 26, 26)

    b.add_vertex(
        "c-guard",
        card_text("纯本体硬护栏 &Pi;<sub>prop</sub>", "关节/力矩限幅、自碰撞急停", 21, 18),
        1408, 542, 352, 114,
        box_style("#FEE2E2", "#DC2626", 1.9, sl=52, sr=8),
    )
    b.add_icon("ic-c-shd", "shield", 1418, 582, 32, 32)

    b.add_vertex(
        "c-robot",
        card_text("Unitree G1 关节 PD", "50Hz · q<sup>des</sup>=q<sup>default</sup>+&alpha;<sub>a</sub>&#8857;a<sup>safe</sup><br>原地搬箱 / 1.44 m 搬运", 21, 18),
        1408, 718, 352, 146,
        box_style("#F1F5F9", "#334155", 2.1, sl=66, sr=6),
    )
    b.add_icon("ic-c-g1", "humanoid_box", 1418, 766, 48, 48)

    # ---- Clean Compact Icon & Connector Legend Bar ----
    b.add_vertex("leg-bar-a", "", 20, 986, 1760, 58, S_LEGEND_BAR)

    leg_items = [
        ("snowflake", "冻结"),
        ("flame", "可训练"),
        ("teacher", "教师"),
        ("eye", "特权"),
        ("eye_off", "遮挡"),
        ("shield", "硬护栏"),
        ("stopgrad", "止梯"),
        ("humanoid_box", "G1搬箱"),
    ]
    lx = 32
    for idx, (ic, txt) in enumerate(leg_items):
        b.add_icon(f"leg-ic-a-{idx}", ic, lx, 1002, 26, 26)
        tw = 54 if len(txt) <= 2 else (78 if len(txt) == 3 else 94)
        b.add_vertex(f"leg-tx-a-{idx}", txt, lx + 30, 1000, tw, 30, S_LEG_TXT)
        lx += 30 + tw + 12

    b.add_vertex("leg-sep-a", "", lx + 4, 999, 1, 32, S_DIVIDER)
    lx += 18
    b.add_line_legend_segment("leg-ln-a1", lx, 1015, lx + 38, "#1E293B", False)
    b.add_vertex("leg-lnt-a1", "前向流", lx + 44, 1000, 78, 30, S_LEG_TXT)
    lx += 134
    b.add_line_legend_segment("leg-ln-a2", lx, 1015, lx + 38, "#DC2626", True)
    b.add_vertex("leg-lnt-a2", "反向梯度", lx + 44, 1000, 96, 30, S_LEG_TXT)
    lx += 152
    b.add_line_legend_segment("leg-ln-a3", lx, 1015, lx + 38, "#2563EB", True)
    b.add_vertex("leg-lnt-a3", "蒸馏/导出", lx + 44, 1000, 112, 30, S_LEG_TXT)

    # ---- Clean Non-Overlapping Connectors ----
    b.add_edge("e-sim-priv", "a-sim", "a-priv", edge_style("#1E293B", False, 2.1, 0.5, 1, 0.5, 0))
    b.add_edge(
        "e-sim-real", "a-sim", "a-real",
        edge_style("#1E293B", False, 2.1, 0, 0.5, 0, 0.5),
        waypoints=[(36, 185), (36, 457)],
    )

    b.add_edge(
        "e-priv-wm", "a-priv", "b-wm",
        edge_style("#1E293B", False, 2.1, 1, 0.35, 0, 0.5),
        waypoints=[(448, 303), (448, 194)],
    )
    b.add_edge(
        "e-priv-est", "a-priv", "a1-est",
        edge_style("#2563EB", True, 1.9, 1, 0.78, 0, 0.28, ndx=3),
        waypoints=[(460, 349), (460, 539)],
    )
    b.add_edge(
        "e-real-est", "a-real", "a1-est",
        edge_style("#1E293B", False, 2.1, 1, 0.45, 0, 0.72, ndx=8),
        waypoints=[(446, 452), (446, 577)],
    )
    b.add_edge(
        "e-real-op", "a-real", "op-a1-fuse",
        edge_style("#1E293B", False, 2.1, 1, 0.8, 0, 0.5),
        waypoints=[(446, 489), (446, 639)],
    )

    b.add_edge("e-wm-crit", "b-wm", "b-critic", edge_style("#1E293B", False, 2.1, 1, 0.5, 0, 0.5))
    b.add_vertex("lbl-wm-crit", "s&#770;<sub>1:32</sub>", 876, 160, 56, 28, edge_halo_label("#FAFAFC"))

    b.add_edge("e-est-op", "a1-est", "op-a1-fuse", edge_style("#1E293B", False, 2.0, 0.5, 1, 0.5, 0))
    b.add_edge("e-op-a1", "op-a1-fuse", "a1-actor", edge_style("#1E293B", False, 2.1, 0.5, 1, 0.5, 0))
    b.add_vertex("lbl-est-a1", "e&#770;<sub>t</sub>", 720, 625, 38, 28, S_EDGE_LABEL)

    # Backprop gradient arrows
    b.add_edge(
        "e-wm-grad-a1", "b-wm", "a1-actor",
        edge_style("#DC2626", True, 2.0, 0, 0.82, 0, 0.35),
        waypoints=[(490, 227), (490, 717)],
    )
    b.add_vertex("lbl-grad-a1", "&nabla;J", 495, 432, 38, 26, edge_halo_label("#FAFAFC", "left"))

    b.add_edge(
        "e-crit-teach", "b-critic", "a2-teach",
        edge_style("#DC2626", True, 2.0, 1, 0.82, 1, 0.5),
        waypoints=[(1332, 227), (1332, 560)],
    )
    b.add_vertex("lbl-grad-a2", "&nabla;J", 1288, 432, 38, 26, edge_halo_label("#FAFAFC", "right"))

    b.add_edge("e-teach-a2", "a2-teach", "a2-actor", edge_style("#2563EB", True, 2.1, 0.5, 1, 0.5, 0))
    b.add_vertex("lbl-a2-dist", "DAgger 蒸馏", 1132, 628, 138, 28, S_EDGE_LABEL)

    # Deploy export arrows (A1 runs cleanly at y=906 ABOVE b-select-lbl at y=924!)
    b.add_edge(
        "e-a2-deploy", "a2-actor", "c-actor",
        edge_style("#2563EB", True, 2.1, 1, 0.5, 0, 0.42),
        waypoints=[(1362, 733), (1362, 418)],
    )
    b.add_edge(
        "e-a1-deploy", "a1-actor", "c-actor",
        edge_style("#2563EB", True, 2.0, 1, 0.72, 0, 0.68),
        waypoints=[(910, 756), (910, 906), (1374, 906), (1374, 448)],
    )
    b.add_vertex("lbl-deploy", "导出<br>&theta;*", 1344, 294, 46, 48, edge_halo_label("#FFFFFF"))

    # Panel (c) crisp vertical deploy spine
    b.add_edge("e-c1", "c-sens", "c-actor", edge_style("#1E293B", False, 2.1, 0.5, 1, 0.5, 0))
    b.add_vertex("lbl-c1", "o<sub>t</sub><sup>real</sup>", 1592, 328, 88, 28, S_EDGE_LABEL)
    b.add_edge("e-c2", "c-actor", "c-guard", edge_style("#1E293B", False, 2.1, 0.5, 1, 0.5, 0))
    b.add_vertex("lbl-c2", "策略动作 a<sub>t</sub>", 1592, 498, 136, 28, S_EDGE_LABEL)
    b.add_edge("e-c3", "c-guard", "c-robot", edge_style("#1E293B", False, 2.1, 0.5, 1, 0.5, 0))
    b.add_vertex("lbl-c3", "安全动作 a<sub>t</sub><sup>safe</sup>", 1592, 672, 156, 28, S_EDGE_LABEL)

    return b.build()


def build_route_b() -> str:
    b = DrawioBuilder(1900, 1120, "路线B_最小18px微软雅黑框架图")

    # ---- Clean Paper Header ----
    b.add_vertex(
        "title-b",
        "路线 B：Teacher-Student 双世界模型框架（50 Hz 闭环，含 B1 / B2）",
        20, 10, 1440, 44, S_TITLE,
    )
    b.add_vertex(
        "sub-b",
        "Unitree G1 · 预测—校正闭环与漂移熔断",
        1440, 18, 440, 32, S_SUBTITLE,
    )
    b.add_vertex("top-rule-b", "", 20, 62, 1860, 2, S_DIVIDER)

    # ---- Three Clean Dashed Stage Zones ----
    b.add_vertex("zone-b1", "(a) 阶段 1：特权教师模型与策略", 20, 76, 396, 952, S_ZONE_SIM)
    b.add_vertex("zone-b2", "(b) 阶段 2：学生模型蒸馏与双路策略", 468, 76, 556, 952, S_ZONE_SIM)
    b.add_vertex(
        "zone-b3",
        "(c) 50 Hz 真机闭环部署（可选 B1 仅用途 1 vs. B2 用途 1 + 2）",
        1078, 76, 802, 952, S_ZONE_DEPLOY,
    )

    # ---- Panel (a): Stage 1 Privileged Teacher ----
    b.add_vertex(
        "b1-sim",
        card_text("域随机化仿真与观测", "特权 (s<sup>full</sup>, e<sup>priv</sup>) | o<sup>real</sup>", 21, 18),
        40, 134, 356, 102,
        box_style("#F1F5F9", "#334155", 2.0, sl=60, sr=6),
    )
    b.add_icon("ic-b1-sim", "humanoid_box", 48, 162, 44, 44)

    b.add_top_stacked_cards("b1-twm", 40, 276, 356, 106, "#DBEAFE", "#2563EB")
    b.add_vertex(
        "b1-twm",
        card_text("特权教师模型 f<sub>teach</sub>", "(s<sup>full</sup>, a<sub>t</sub>, &xi;<sub>phys</sub>) &rarr; s&#770;, z<sup>teach</sup>", 21, 18),
        40, 276, 356, 106,
        box_style("#BFDBFE", "#1D4ED8", 2.1, sl=48, sr=44),
    )
    b.add_icon("ic-b1-twm", "world", 48, 312, 30, 30)
    b.add_icon("ic-b1-twm-tc", "teacher", 342, 282, 23, 23)
    b.add_icon("ic-b1-twm-tr", "flame", 369, 282, 23, 23)

    # Teacher Latent Physics Token Bar z_t^teach (ALL tiles 18px Bold!)
    b.add_vertex("b1-z-card", "", 40, 418, 356, 108, S_INNER_CARD)
    b.add_icon("ic-b1-eye", "eye", 48, 429, 24, 24)
    b.add_vertex("b1-z-lbl", "教师隐态 z<sub>t</sub><sup>teach</sup> (物理潜空间)", 76, 426, 314, 30, S_NOTE_BOLD)
    for i, (slot, fc, sc) in enumerate([
        ("箱位姿", "#DBEAFE", "#2563EB"),
        ("箱速度", "#DBEAFE", "#2563EB"),
        ("重/&mu;", "#EDE9FE", "#6D28D9"),
        ("余量", "#FEE2E2", "#DC2626"),
    ]):
        b.add_vertex(
            f"b1-z-tile-{i}",
            slot,
            48 + i * 86, 468, 80, 44,
            f"rounded=1;arcSize=18;whiteSpace=wrap;html=1;fillColor={fc};strokeColor={sc};strokeWidth=1.4;fontFamily={FONT};fontSize=18;fontStyle=1;fontColor=#0F172A;spacing=0;",
        )

    b.add_vertex(
        "b1-critic",
        card_text("特权双头评价器 (V<sup>r</sup>, V<sup>c</sup>)", "任务 H=32 / 安全 k=4 止梯", 20.5, 18),
        40, 566, 356, 108,
        box_style("#DBEAFE", "#2563EB", 1.9, sl=48, sr=24),
    )
    b.add_icon("ic-b1-crit", "scale", 48, 604, 30, 30)
    b.add_icon("ic-b1-crit-tr", "flame", 368, 572, 23, 23)

    b.add_vertex(
        "b1-tact",
        card_text("特权教师策略 &pi;<sub>teach</sub>", "(o<sup>prop</sup>, z<sup>teach</sup>, e<sup>priv</sup>) &rarr; a<sup>teach</sup>", 21, 18),
        40, 730, 356, 110,
        box_style("#DBEAFE", "#2563EB", 1.9, sl=48, sr=24),
    )
    b.add_icon("ic-b1-ta", "teacher", 48, 769, 30, 30)
    b.add_icon("ic-b1-ta-tr", "flame", 368, 736, 23, 23)

    b.add_vertex(
        "b1-note",
        '<div style="line-height:1.45;">阶段 1 仅运行于仿真训练期；<br>与路线 A 共享约 80% 底座代码。</div>',
        40, 886, 356, 106, S_NOTE,
    )

    # ---- Panel (b): Stage 2 Student WM & Dual-Path Policy ----
    b.add_vertex("b2-wm-grp", "学生世界模型 f<sub>stu</sub>（仅真机观测）", 488, 130, 516, 434, S_SUB_LAV)

    b.add_vertex(
        "b2-corr",
        card_text("校正编码器 q<sub>&psi;</sub>", "(z<sup>stu</sup>, a, o<sup>real</sup>) &rarr; z<sup>stu</sup>", 20, 18),
        502, 198, 236, 108,
        trapezoid_encoder_style("#99F6E4", "#0F766E", 2.0),
    )
    b.add_icon("ic-b2-corr-tr", "flame", 706, 204, 22, 22)

    b.add_top_stacked_cards("b2-trans", 762, 198, 228, 108, "#CCFBF1", "#0F766E")
    b.add_vertex(
        "b2-trans",
        card_text("短步转移 p<sub>&psi;</sub>", "(z<sup>stu</sup>,a<sub>t</sub>)&rarr;z&#770;,o&#770;<sup>prop</sup>,r&#770;", 20, 18),
        762, 198, 228, 108,
        box_style("#CCFBF1", "#0F766E", 1.9, sl=38, sr=4),
    )
    b.add_icon("ic-b2-tr-w", "world", 770, 238, 26, 26)
    b.add_icon("ic-b2-tr-fl", "flame", 960, 204, 22, 22)

    b.add_vertex(
        "b2-loss",
        card_text("多步抗漂移蒸馏 (L=4..8，DR+遮挡)", "对齐 z<sub>t</sub><sup>stu</sup> &rarr; sg(z<sub>t</sub><sup>teach</sup>)，拟合 o&#770;<sup>prop</sup> / e&#770; / r&#770;", 21, 18.5),
        502, 386, 488, 154,
        box_style("#EDE9FE", "#6D28D9", 1.9, sl=52, sr=24),
    )
    b.add_icon("ic-b2-sg", "stopgrad", 514, 448, 30, 30)
    b.add_icon("ic-b2-l-tr", "flame", 958, 394, 23, 23)

    b.add_vertex("b2-pol-grp", "双路抗漂移学生策略", 488, 600, 516, 404, S_SUB_AMB)
    b.add_vertex(
        "b2-dual",
        card_text("双路抗漂移特征融合", "保底主干 o<sub>t</sub><sup>real</sup> &oplus; Dropout/加噪(z<sub>t</sub><sup>stu</sup>)", 21, 18.5),
        502, 666, 488, 112,
        box_style("#FEF3C7", "#B45309", 1.9, sl=52, sr=8),
    )
    b.add_icon("ic-b2-st", "stack", 514, 707, 30, 30)

    b.add_vertex(
        "b2-sact",
        card_text("真机学生策略 &pi;<sub>stu</sub>", "DAgger 蒸馏 + 安全微调 (z<sup>stu</sup>&rarr;0 仍稳站)", 21.5, 18.5),
        502, 834, 488, 138,
        box_style("#99F6E4", "#0F766E", 2.1, sl=54, sr=26),
    )
    b.add_icon("ic-b2-sa", "cpu", 514, 887, 32, 32)
    b.add_icon("ic-b2-sa-tr", "flame", 956, 842, 24, 24)

    # ---- Panel (c): 50 Hz Real-Robot Closed-Loop (Shared Spine + Optional B1 vs B2) ----
    b.add_vertex(
        "c3-sens",
        card_text("真机传感 (50 Hz)", "本体 o<sup>prop</sup> + 粗视觉", 20, 18),
        1096, 134, 246, 98,
        box_style("#CCFBF1", "#0F766E", 1.8, sl=40, sr=6),
    )
    b.add_icon("ic-c3-cam", "camera", 1104, 169, 26, 26)

    b.add_vertex(
        "c3-corr",
        card_text("闭环锚定 q<sub>&psi;</sub>", "20ms 校正 z<sup>stu</sup>(用途1)", 20, 18),
        1096, 278, 246, 110,
        box_style("#99F6E4", "#0F766E", 2.1, sl=38, sr=6),
    )
    b.add_icon("ic-c3-ref", "refresh", 1104, 319, 26, 26)
    b.add_icon("ic-c3-q-frz", "snowflake", 1312, 286, 24, 24)

    b.add_vertex(
        "c3-act",
        card_text("学生策略 &pi;<sub>stu</sub>", "(o<sup>real</sup>, w&middot;z<sup>stu</sup>) &rarr; a<sub>t</sub>", 20, 18),
        1096, 440, 246, 110,
        box_style("#99F6E4", "#0F766E", 2.1, sl=38, sr=6),
    )
    b.add_icon("ic-c3-cpu", "cpu", 1104, 481, 26, 26)
    b.add_icon("ic-c3-a-frz", "snowflake", 1312, 448, 24, 24)

    # Optional Sub-Route B1
    b.add_vertex("sub-b1", "B1 (仅用途 1)", 1096, 592, 246, 282, S_SUB_LAV)
    b.add_vertex(
        "c3-b1-guard",
        card_text("纯本体硬护栏 &Pi;<sub>prop</sub>", "w<sub>WM</sub>&equiv;1 · 无前瞻<br>关节/力矩/失稳限幅<br>耗时 ~1.5-2 ms", 19.5, 18),
        1108, 642, 222, 212,
        box_style("#FEE2E2", "#DC2626", 1.9, align="center", sl=2, sr=2, st=40, sb=4),
    )
    b.add_icon("ic-c3-b1-shd", "shield", 1203, 650, 32, 32)

    # Optional Sub-Route B2 (Title cleanly on 1 line above y=176!)
    b.add_vertex(
        "sub-b2",
        "子路线 B2（用途 1+2：预警+熔断，2-4 ms）",
        1394, 122, 466, 752, S_SUB_AMB_COMPACT,
    )

    b.add_vertex("op-c3-sub", "&ominus;", 1410, 218, 34, 34, S_OP_CIRCLE)
    b.add_vertex(
        "c3-res",
        card_text("本体漂移残差自检", "&delta;<sub>t</sub> = ||o&#770;<sub>t</sub><sup>prop</sup> &minus; o<sub>t</sub><sup>prop</sup>||<sub>W</sub>", 20, 18),
        1462, 196, 286, 86,
        box_style("#FEE2E2", "#DC2626", 1.9, sl=46, sr=6),
    )
    b.add_icon("ic-c3-gauge", "gauge", 1469, 224, 32, 28)

    # Quantitative Residual Bar Glyph (ALL labels >= 18px!)
    b.add_vertex("c3-bar-card", "", 1462, 304, 286, 144, S_INNER_CARD)
    b.add_vertex("c3-bar-lbl", "残差 &delta;<sub>t</sub> 与熔断阈值 &tau;<sub>&delta;</sub>", 1472, 310, 268, 30, S_NOTE_BOLD)
    b.add_vertex("c3-bar-1", "", 1498, 378, 32, 24, "rounded=1;arcSize=15;fillColor=#86EFAC;strokeColor=#15803D;strokeWidth=1.5;")
    b.add_vertex("c3-bar-2", "", 1568, 362, 32, 40, "rounded=1;arcSize=15;fillColor=#FDE047;strokeColor=#B45309;strokeWidth=1.5;")
    b.add_vertex("c3-bar-3", "", 1638, 342, 32, 60, "rounded=1;arcSize=15;fillColor=#FCA5A5;strokeColor=#DC2626;strokeWidth=1.5;")
    b.add_vertex("c3-bar-thresh", "", 1480, 360, 214, 2.5, "rounded=0;fillColor=#DC2626;strokeColor=none;")
    b.add_vertex("c3-bar-axis", "", 1480, 402, 214, 2.5, "rounded=0;fillColor=#475569;strokeColor=none;")
    b.add_vertex("c3-bar-tmark", "&tau;<sub>&delta;</sub>", 1698, 344, 38, 28, S_NOTE_BOLD)
    b.add_vertex("c3-bar-x1", "正常", 1488, 410, 52, 28, S_EDGE_LABEL)
    b.add_vertex("c3-bar-x2", "预警", 1558, 410, 52, 28, S_EDGE_LABEL)
    b.add_vertex("c3-bar-x3", "漂移", 1628, 410, 52, 28, S_EDGE_LABEL)

    b.add_top_stacked_cards("c3-look", 1462, 476, 286, 104, "#DBEAFE", "#2563EB")
    b.add_vertex(
        "c3-look",
        card_text("4 步短视野前瞻 p<sub>&psi;</sub>", "0.08s &rarr; 风险 R<sub>t</sub>, o&#770;<sup>prop</sup>", 20, 18),
        1462, 476, 286, 104,
        box_style("#DBEAFE", "#2563EB", 1.9, sl=44, sr=24),
    )
    b.add_icon("ic-c3-look", "world", 1470, 513, 28, 28)
    b.add_icon("ic-c3-p-frz", "snowflake", 1718, 482, 24, 24)

    # 3-State Guardrail Decision Row inside B2 (ALL text >= 18px!)
    b.add_vertex(
        "c3-s1",
        card_text("1. 正常态", "&delta;&le;&tau;<sub>&delta;</sub>, R&le;&tau;<sub>r</sub><br>透明放行", 19, 18),
        1408, 656, 138, 198,
        box_style("#DCFCE7", "#15803D", 1.8, align="center", sl=2, sr=2, st=42, sb=4),
    )
    b.add_icon("ic-c3-s1", "check", 1462, 666, 30, 30)

    b.add_vertex(
        "c3-s2",
        card_text("2. 预警态", "&delta;&le;&tau;<sub>&delta;</sub>, R&gt;&tau;<sub>r</sub><br>提前阻尼稳姿", 19, 18),
        1558, 656, 138, 198,
        box_style("#FEF3C7", "#B45309", 1.8, align="center", sl=2, sr=2, st=42, sb=4),
    )
    b.add_icon("ic-c3-s2", "alert", 1612, 666, 30, 30)

    b.add_vertex(
        "c3-s3",
        card_text("3. 漂移/外扰", "&delta;<sub>t</sub> &gt; &tau;<sub>&delta;</sub><br>w<sub>WM</sub>=0 兜底", 19, 18),
        1708, 656, 138, 198,
        box_style("#FEE2E2", "#DC2626", 1.9, align="center", sl=2, sr=2, st=42, sb=4),
    )
    b.add_icon("ic-c3-s3", "shield", 1762, 666, 30, 30)

    # Shared Bottom Actuator Bar
    b.add_vertex(
        "c3-out",
        card_text("Unitree G1 关节 PD 执行器（50 Hz）", "按 B1 / B2 输出 a<sub>t</sub><sup>safe</sup>（纯本体限幅常开 · 原地搬箱 / 1.44 m 搬运）", 21.5, 18.5),
        1096, 902, 764, 106,
        box_style("#F1F5F9", "#334155", 2.1, sl=72, sr=10),
    )
    b.add_icon("ic-c3-g1", "humanoid_box", 1112, 930, 50, 50)

    # ---- Clean Compact Icon & Connector Legend Bar ----
    b.add_vertex("leg-bar-b", "", 20, 1046, 1860, 58, S_LEGEND_BAR)

    leg_items_b = [
        ("snowflake", "冻结"),
        ("flame", "可训练"),
        ("teacher", "教师"),
        ("world", "世界模型"),
        ("refresh", "锚定"),
        ("gauge", "残差自检"),
        ("shield", "硬护栏"),
        ("stopgrad", "止梯"),
    ]
    lx = 32
    for idx, (ic, txt) in enumerate(leg_items_b):
        iw = 28 if ic == "gauge" else 26
        b.add_icon(f"leg-ic-b-{idx}", ic, lx, 1062, iw, 26)
        tw = 54 if len(txt) <= 2 else (78 if len(txt) == 3 else 98)
        b.add_vertex(f"leg-tx-b-{idx}", txt, lx + iw + 4, 1060, tw, 30, S_LEG_TXT)
        lx += iw + 4 + tw + 12

    b.add_vertex("leg-sep-b", "", lx + 4, 1059, 1, 32, S_DIVIDER)
    lx += 16
    b.add_line_legend_segment("leg-ln-b1", lx, 1075, lx + 38, "#1E293B", False)
    b.add_vertex("leg-lnt-b1", "前向/闭环", lx + 44, 1060, 108, 30, S_LEG_TXT)
    lx += 160
    b.add_line_legend_segment("leg-ln-b2", lx, 1075, lx + 38, "#2563EB", True)
    b.add_vertex("leg-lnt-b2", "蒸馏/导出", lx + 44, 1060, 108, 30, S_LEG_TXT)
    lx += 160
    b.add_line_legend_segment("leg-ln-b3", lx, 1075, lx + 38, "#DC2626", True)
    b.add_vertex("leg-lnt-b3", "梯度/门控", lx + 44, 1060, 108, 30, S_LEG_TXT)

    # ---- Clean Non-Overlapping Connectors ----
    b.add_edge("eb-a1", "b1-sim", "b1-twm", edge_style("#1E293B", False, 2.1, 0.5, 1, 0.5, 0))
    b.add_edge("eb-a2", "b1-twm", "b1-z-card", edge_style("#1E293B", False, 2.1, 0.5, 1, 0.5, 0))
    b.add_edge("eb-a3", "b1-z-card", "b1-critic", edge_style("#1E293B", False, 2.1, 0.5, 1, 0.5, 0))
    b.add_edge("eb-a4", "b1-critic", "b1-tact", edge_style("#DC2626", True, 2.0, 0.5, 1, 0.5, 0))
    b.add_vertex("lbl-eb-a4", "&nabla;J", 228, 688, 42, 28, S_EDGE_LABEL)

    # Panel (a) -> Panel (b) distillation arrows
    b.add_edge(
        "eb-z-loss", "b1-z-card", "b2-loss",
        edge_style("#2563EB", True, 2.1, 1, 0.5, 0, 0.558),
    )
    b.add_vertex("lbl-eb-zl", "z<sub>t</sub><sup>teach</sup>", 412, 438, 66, 28, edge_halo_label("#FFFFFF"))

    b.add_edge(
        "eb-tact-sact", "b1-tact", "b2-sact",
        edge_style("#2563EB", True, 2.1, 1, 0.5, 0, 0.5),
        waypoints=[(444, 785), (444, 903)],
    )
    b.add_vertex("lbl-eb-ts", "a<sub>t</sub><sup>teach</sup>", 412, 830, 66, 28, edge_halo_label("#FFFFFF"))

    # Panel (b) internal flow (flush trapezoid exit!)
    b.add_edge("eb-q-p", "b2-corr", "b2-trans", edge_style("#1E293B", False, 2.1, 1, 0.5, 0, 0.5, edx=-6))
    b.add_edge("eb-q-loss", "b2-corr", "b2-loss", edge_style("#1E293B", False, 2.0, 0.5, 1, 0.24, 0))
    b.add_edge("eb-p-loss", "b2-trans", "b2-loss", edge_style("#1E293B", False, 2.0, 0.5, 1, 0.76, 0))
    b.add_edge("eb-loss-dual", "b2-loss", "b2-dual", edge_style("#1E293B", False, 2.1, 0.5, 1, 0.5, 0))
    b.add_vertex("lbl-eb-ld", "z<sub>t</sub><sup>stu</sup>", 756, 566, 52, 28, S_EDGE_LABEL)
    b.add_edge("eb-dual-sa", "b2-dual", "b2-sact", edge_style("#1E293B", False, 2.1, 0.5, 1, 0.5, 0))

    # Panel (b) -> Panel (c) weight export
    b.add_edge(
        "eb-dep-q", "b2-trans", "c3-corr",
        edge_style("#2563EB", True, 2.1, 1, 0.5, 0, 0.5),
        waypoints=[(1052, 252), (1052, 333)],
    )
    b.add_vertex("lbl-eb-dq", "导出<br>&psi;*", 1028, 266, 48, 46, edge_halo_label("#FFFFFF"))

    b.add_edge(
        "eb-dep-a", "b2-sact", "c3-act",
        edge_style("#2563EB", True, 2.1, 1, 0.5, 0, 0.5),
        waypoints=[(1052, 903), (1052, 495)],
    )
    b.add_vertex("lbl-eb-da", "导出<br>&theta;*", 1028, 670, 48, 46, edge_halo_label("#FFFFFF"))

    # Panel (c) shared spine
    b.add_edge("eb-c1", "c3-sens", "c3-corr", edge_style("#1E293B", False, 2.1, 0.5, 1, 0.5, 0))
    b.add_edge("eb-c2", "c3-corr", "c3-act", edge_style("#1E293B", False, 2.1, 0.5, 1, 0.5, 0))
    b.add_vertex("lbl-eb-z", "z<sub>t</sub><sup>stu</sup>", 1228, 398, 52, 28, S_EDGE_LABEL)

    # B1 path (offset cleanly right of "B1 (仅用途 1)" title!)
    b.add_edge("eb-b1-1", "c3-act", "c3-b1-guard", edge_style("#1E293B", False, 2.1, 0.74, 1, 0.76, 0))
    b.add_vertex("lbl-b1-a", "B1:a<sub>t</sub>", 1284, 558, 62, 26, S_EDGE_LABEL)
    b.add_edge("eb-b1-out", "c3-b1-guard", "c3-out", edge_style("#1E293B", False, 2.1, 0.5, 1, 0.161, 0))

    # B2 causal closed-loop connections (ZERO crossings!)
    b.add_edge(
        "eb-c-sub", "c3-sens", "op-c3-sub",
        edge_style("#1E293B", False, 2.1, 1, 0.65, 0, 0.5),
        waypoints=[(1364, 198), (1364, 235)],
    )
    b.add_vertex("lbl-eb-oprop", "o<sub>t</sub><sup>prop</sup>", 1340, 160, 58, 26, edge_halo_label("#F2FBF9"))
    b.add_edge("eb-sub-res", "op-c3-sub", "c3-res", edge_style("#1E293B", False, 2.1, 1, 0.5, 0, 0.5))

    # Causal drift gate w_WM(t) from c3-res -> c3-act
    b.add_edge(
        "eb-gate-act", "c3-res", "c3-act",
        edge_style("#DC2626", True, 2.0, 0.16, 1, 1, 0.25),
        waypoints=[(1508, 294), (1374, 294), (1374, 468)],
    )
    b.add_vertex("lbl-eb-wwm", "w<sub>WM</sub>", 1396, 262, 60, 26, edge_halo_label("#FFFBEB"))

    # z_t^stu & a_t -> 4-step lookahead p_psi
    b.add_edge(
        "eb-q-look", "c3-corr", "c3-look",
        edge_style("#1E293B", False, 1.9, 1, 0.68, 0, 0.28),
        waypoints=[(1356, 353), (1356, 505)],
    )
    b.add_edge(
        "eb-a-look", "c3-act", "c3-look",
        edge_style("#1E293B", False, 2.1, 1, 0.85, 0, 0.56),
    )
    b.add_vertex("lbl-b2-at", "B2:a<sub>t</sub>", 1392, 540, 64, 26, edge_halo_label("#FFFBEB"))

    # 1-step prediction ô_t^prop feedback (cleanly at y=176 BELOW B2 title and x=1840 on right!)
    b.add_edge(
        "eb-look-sub", "c3-look", "op-c3-sub",
        edge_style("#DC2626", True, 2.0, 1, 0.5, 0.5, 0),
        waypoints=[(1840, 528), (1840, 176), (1427, 176)],
    )
    b.add_vertex("lbl-eb-ohat", "o&#770;<sub>t</sub><sup>prop</sup>", 1796, 344, 60, 26, edge_halo_label("#FFFBEB"))

    # Risk R_t + Residual delta_t -> 3-State Guardrail Bus
    b.add_edge(
        "eb-res-bus", "c3-res", "c3-s3",
        edge_style("#DC2626", True, 1.9, 1, 0.5, 0.64, 0),
        waypoints=[(1792, 239), (1792, 656)],
    )
    b.add_vertex("lbl-eb-dt", "&delta;<sub>t</sub>", 1756, 344, 34, 26, edge_halo_label("#FFFBEB"))

    b.add_edge(
        "eb-look-s1", "c3-look", "c3-s1",
        edge_style("#1E293B", False, 2.1, 0.5, 1, 0.5, 0),
        waypoints=[(1605, 618), (1477, 618)],
    )
    b.add_edge(
        "eb-look-s2", "c3-look", "c3-s2",
        edge_style("#1E293B", False, 2.1, 0.5, 1, 0.5, 0),
        waypoints=[(1605, 618), (1627, 618)],
    )
    b.add_edge(
        "eb-look-s3", "c3-look", "c3-s3",
        edge_style("#1E293B", False, 2.1, 0.5, 1, 0.34, 0),
        waypoints=[(1605, 618), (1755, 618)],
    )
    b.add_vertex("lbl-eb-rt", "R<sub>t</sub>", 1614, 588, 38, 26, S_EDGE_LABEL)

    # 3-State Guardrail -> Shared Real Actuator
    b.add_edge("eb-s1-out", "c3-s1", "c3-out", edge_style("#1E293B", False, 1.9, 0.5, 1, 0.499, 0))
    b.add_edge("eb-s2-out", "c3-s2", "c3-out", edge_style("#1E293B", False, 1.9, 0.5, 1, 0.695, 0))
    b.add_edge("eb-s3-out", "c3-s3", "c3-out", edge_style("#1E293B", False, 1.9, 0.5, 1, 0.891, 0))

    return b.build()


def assert_min_font(xml: str, label: str, floor: float = 16.0) -> None:
    sizes = [float(m) for m in re.findall(r"fontSize=([0-9.]+)", xml)]
    sizes += [float(m) for m in re.findall(r"font-size:([0-9.]+)px", xml)]
    lo, hi = min(sizes), max(sizes)
    print(f"[{label}] font range: min={lo}px, max={hi}px (checked {len(sizes)} declarations)")
    assert lo >= floor, f"[{label}] found font size {lo}px < {floor}px!"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    xml_a = build_route_a()
    xml_b = build_route_b()
    assert_min_font(xml_a, "Route A", 18.0)
    assert_min_font(xml_b, "Route B", 18.0)
    (OUT_DIR / "route_a_framework.drawio").write_text(xml_a, encoding="utf-8")
    (OUT_DIR / "route_b_framework.drawio").write_text(xml_b, encoding="utf-8")
    print(f"Generated v9 (>=18px Microsoft YaHei) draw.io files in {OUT_DIR}")


if __name__ == "__main__":
    main()
