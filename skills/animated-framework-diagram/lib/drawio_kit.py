#!/usr/bin/env python3
"""Reusable Python draw.io builder kit for publication-grade all-bold >=18px
Microsoft YaHei scientific framework diagrams with crisp embedded SVG icons.
"""

from __future__ import annotations

import re
import urllib.parse
from pathlib import Path
from xml.sax.saxutils import escape

TABLER_DIR = Path(
    "/home/cyun/.gemini/config/skills/drawio-diagram-builder/assets/icons/tabler/outline"
)

FONT = "Microsoft YaHei,Noto Sans CJK SC"
INK = "#0F172A"
SUB_INK = "#334155"


def xml_attr(val: str) -> str:
    return escape(val, {'"': "&quot;"})


def load_tabler(name: str, stroke: str, fill: str = "none", sw: str = "2") -> str:
    p = TABLER_DIR / f"{name}.svg"
    if not p.exists():
        # Minimal fallback circle icon if tabler asset dir is unavailable on another machine
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"><circle cx="12" cy="12" r="8"/></svg>'
        )
    raw = p.read_text(encoding="utf-8")
    if "<!--" in raw:
        raw = raw.split("-->", 1)[1].strip()
    raw = raw.replace('stroke="currentColor"', f'stroke="{stroke}"')
    raw = raw.replace('stroke-width="2"', f'stroke-width="{sw}"')
    if fill != "none":
        raw = raw.replace('fill="none"', f'fill="{fill}"', 1)
    return " ".join(raw.split())


def build_icon_library(extra_svgs: dict[str, str] | None = None) -> dict[str, str]:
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
    if extra_svgs:
        svgs.update(extra_svgs)
    uris: dict[str, str] = {}
    for k, svg in svgs.items():
        uri = "data:image/svg+xml," + urllib.parse.quote(svg, safe="")
        assert ";" not in uri, f"Semicolon leaked into SVG URI for {k}"
        uris[k] = uri
    return uris


ICONS = build_icon_library()


class DrawioBuilder:
    def __init__(self, page_w: int, page_h: int, name: str, icons: dict[str, str] | None = None):
        self.page_w = page_w
        self.page_h = page_h
        self.name = name
        self.icons = icons or ICONS
        self.cells: list[str] = []

    def add_vertex(
        self, cid: str, value: str, x: int, y: int, w: int, h: int, style: str, parent: str = "1"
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
            f"imageAspect=1;aspect=fixed;image={self.icons[icon_name]};"
        )
        self.add_vertex(cid, "", x, y, w, h, st)

    def add_top_stacked_cards(
        self, cid_prefix: str, x: int, y: int, w: int, h: int, fill_back: str, stroke: str, arc: int = 8
    ) -> None:
        st2 = f"rounded=1;whiteSpace=wrap;html=1;arcSize={arc};fillColor={fill_back};strokeColor={stroke};strokeWidth=1.2;opacity=65;"
        st1 = f"rounded=1;whiteSpace=wrap;html=1;arcSize={arc};fillColor={fill_back};strokeColor={stroke};strokeWidth=1.3;opacity=88;"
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
            pts = "\n".join(f'              <mxPoint x="{px}" y="{py}"/>' for px, py in waypoints)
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
        self, cid: str, x1: int, y: int, x2: int, color: str, dashed: bool = False
    ) -> None:
        anc_style = "ellipse;whiteSpace=wrap;html=1;fillColor=none;strokeColor=none;"
        s_id, t_id = f"{cid}-s", f"{cid}-t"
        self.add_vertex(s_id, "", x1, y - 1, 2, 2, anc_style)
        self.add_vertex(t_id, "", x2, y - 1, 2, 2, anc_style)
        parts = [
            "endArrow=block", "endFill=1", "html=1", "rounded=0",
            f"strokeColor={color}", "strokeWidth=2.3",
            "exitX=1", "exitY=0.5", "entryX=0", "entryY=0.5",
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


# ---- All-Bold >=18px Microsoft YaHei Style Primitives ----
def card_text(title: str, sub: str, title_px: float = 21.5, sub_px: float = 18.5) -> str:
    assert title_px >= 18 and sub_px >= 18, f"Font below 18px floor: {title_px}/{sub_px}"
    return (
        f'<div style="line-height:1.25;">'
        f'<span style="font-size:{title_px}px;font-weight:700;color:{INK};">{title}</span><br>'
        f'<span style="font-size:{sub_px}px;font-weight:700;color:{SUB_INK};">{sub}</span>'
        f"</div>"
    )


S_TITLE = f"text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontFamily={FONT};fontSize=30.5;fontStyle=1;fontColor=#0F172A;"
S_SUBTITLE = f"text;html=1;strokeColor=none;fillColor=none;align=right;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontFamily={FONT};fontSize=19;fontStyle=1;fontColor=#475569;"
S_ZONE_SIM = f"rounded=1;whiteSpace=wrap;html=1;arcSize=3;fillColor=#FAFAFC;strokeColor=#94A3B8;strokeWidth=1.8;dashed=1;dashPattern=6 4;align=left;verticalAlign=top;spacingLeft=12;spacingTop=8;fontFamily={FONT};fontSize=23.5;fontStyle=1;fontColor=#0F172A;"
S_ZONE_DEPLOY = f"rounded=1;whiteSpace=wrap;html=1;arcSize=3;fillColor=#F2FBF9;strokeColor=#3D9991;strokeWidth=1.8;dashed=1;dashPattern=6 4;align=left;verticalAlign=top;spacingLeft=12;spacingTop=8;fontFamily={FONT};fontSize=23.5;fontStyle=1;fontColor=#0F4C45;"
S_SUB_LAV = f"rounded=1;whiteSpace=wrap;html=1;arcSize=4;fillColor=#F5F3FF;strokeColor=#8B7CC8;strokeWidth=1.6;dashed=1;dashPattern=5 3;align=left;verticalAlign=top;spacingLeft=10;spacingTop=7;fontFamily={FONT};fontSize=20;fontStyle=1;fontColor=#4C1D95;"
S_SUB_AMB = f"rounded=1;whiteSpace=wrap;html=1;arcSize=4;fillColor=#FFFBEB;strokeColor=#D99B26;strokeWidth=1.6;dashed=1;dashPattern=5 3;align=left;verticalAlign=top;spacingLeft=10;spacingTop=7;fontFamily={FONT};fontSize=20;fontStyle=1;fontColor=#92400E;"
S_INNER_CARD = "rounded=1;whiteSpace=wrap;html=1;arcSize=5;fillColor=#FFFFFF;strokeColor=#CBD5E1;strokeWidth=1.4;"
S_LEGEND_BAR = "rounded=1;whiteSpace=wrap;html=1;arcSize=10;fillColor=#F8FAFC;strokeColor=#CBD5E1;strokeWidth=1.4;"
S_DIVIDER = "rounded=0;whiteSpace=wrap;html=1;fillColor=#CBD5E1;strokeColor=none;"
S_PILL_WARN = f"rounded=1;whiteSpace=wrap;html=1;arcSize=50;fillColor=#FEF2F2;strokeColor=#DC2626;strokeWidth=1.6;fontColor=#991B1B;fontFamily={FONT};fontSize=18.5;fontStyle=1;align=left;verticalAlign=middle;spacingLeft=38;spacingRight=4;"
S_OP_CIRCLE = f"ellipse;whiteSpace=wrap;html=1;aspect=fixed;fillColor=#FFFFFF;strokeColor=#1E293B;strokeWidth=2;fontColor=#0F172A;fontFamily={FONT};fontSize=22;fontStyle=1;"
S_NOTE = f"text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontFamily={FONT};fontSize=18;fontStyle=1;fontColor=#334155;spacing=1;"
S_NOTE_BOLD = f"text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontFamily={FONT};fontSize=18.5;fontStyle=1;fontColor=#0F172A;spacing=1;"
S_NOTE_CENTER = f"text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontFamily={FONT};fontSize=18.5;fontStyle=1;fontColor=#334155;spacing=1;"
S_EDGE_LABEL = f"text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontFamily={FONT};fontSize=18;fontStyle=1;fontColor=#1E293B;spacing=0;"
S_LEG_TXT = f"text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontFamily={FONT};fontSize=18.5;fontStyle=1;fontColor=#0F172A;spacing=0;"


def box_style(
    fill: str, stroke: str, sw: float = 1.9, arc: int = 8, align: str = "left",
    sl: int = 50, sr: int = 8, st: int = 3, sb: int = 3, font_size: float = 18.5,
) -> str:
    assert font_size >= 18
    return (
        f"rounded=1;whiteSpace=wrap;html=1;arcSize={arc};fillColor={fill};strokeColor={stroke};"
        f"strokeWidth={sw};fontColor={INK};fontFamily={FONT};fontSize={font_size};fontStyle=1;"
        f"align={align};verticalAlign=middle;spacingLeft={sl};spacingRight={sr};spacingTop={st};spacingBottom={sb};"
    )


def badge_style(fill: str, stroke: str, text_color: str, font_size: float = 18.0) -> str:
    assert font_size >= 18
    return (
        f"rounded=1;whiteSpace=wrap;html=1;arcSize=50;fillColor={fill};strokeColor={stroke};"
        f"strokeWidth=1.6;fontColor={text_color};fontFamily={FONT};fontSize={font_size};"
        f"fontStyle=1;align=center;verticalAlign=middle;spacing=0;"
    )


def trapezoid_encoder_style(fill: str, stroke: str, sw: float = 1.9) -> str:
    return (
        f"shape=trapezoid;perimeter=trapezoidPerimeter;whiteSpace=wrap;html=1;fixedSize=1;size=12;"
        f"flipV=1;fillColor={fill};strokeColor={stroke};strokeWidth={sw};"
        f"fontColor={INK};fontFamily={FONT};fontSize=18.5;fontStyle=1;align=center;verticalAlign=middle;"
        f"spacingLeft=4;spacingRight=4;"
    )


def edge_halo_label(bg: str = "#FFFFFF", align: str = "center", font_size: float = 18.0) -> str:
    assert font_size >= 18
    return (
        f"text;html=1;strokeColor=none;fillColor={bg};align={align};verticalAlign=middle;"
        f"whiteSpace=wrap;rounded=1;arcSize=30;fontFamily={FONT};fontSize={font_size};fontStyle=1;fontColor=#0F172A;spacing=0;"
    )


def edge_style(
    color: str = "#1E293B", dashed: bool = False, width: float = 2.1,
    ex: float | None = None, ey: float | None = None,
    nx: float | None = None, ny: float | None = None,
    edx: int | None = None, ndx: int | None = None,
) -> str:
    parts = [
        "edgeStyle=orthogonalEdgeStyle", "endArrow=block", "endFill=1", "html=1",
        "rounded=1", "orthogonalLoop=1", "jettySize=auto",
        f"strokeColor={color}", f"strokeWidth={width}",
    ]
    if dashed:
        parts.extend(["dashed=1", "dashPattern=6 3"])
    for k, v in (("exitX", ex), ("exitY", ey), ("exitDx", edx), ("entryX", nx), ("entryY", ny), ("entryDx", ndx)):
        if v is not None:
            parts.append(f"{k}={v}")
    return ";".join(parts) + ";"


def assert_min_font(xml: str, label: str, floor: float = 18.0) -> None:
    sizes = [float(m) for m in re.findall(r"fontSize=([0-9.]+)", xml)]
    sizes += [float(m) for m in re.findall(r"font-size:([0-9.]+)px", xml)]
    assert sizes, f"[{label}] no font sizes found"
    lo, hi = min(sizes), max(sizes)
    print(f"[{label}] font range: min={lo}px, max={hi}px (checked {len(sizes)} declarations)")
    assert lo >= floor, f"[{label}] found font size {lo}px < {floor}px!"
