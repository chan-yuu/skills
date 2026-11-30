/**
 * origin_svg_kit.mjs — Zero-Dependency OriginPro 2024 SCI Publication Plotting Engine
 *
 * Renders authentic OriginLab-grade SVG figures via Node.js (>=22 native WebSocket) + Headless Chrome CDP:
 *   - buildOriginGroupedBar   : Grouped vertical bar chart (mean +/- SD error bars + optional individual seed dots)
 *   - buildOriginStackedBar   : 100% / absolute stacked bar chart with crisp black-bordered slices
 *   - buildOriginLinePlot     : Time-series / learning-curve / sweep line plot (optional +/-SD ribbon, markers, phase bands, callouts)
 *   - buildOriginScatterPlot  : 2D scatter / Pareto trade-off plot (Origin classic geometric markers, trend lines, annotations)
 *   - buildOriginBoxPlot      : Box-and-whisker + mean diamond + optional jittered data points
 *   - buildOriginDualYPlot    : Dual Y-axis linked line/bar plot with matched axis colors
 *   - launchChrome / renderSvgToOutputs : Exports 4x (~400-600 DPI) PNG + exact-size true vector PDF (+ optional SVG)
 */

import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

// =============================================================================
// Curated OriginPro Mid-Luminance SCI Palettes (Crisp with #000000 borders & error bars)
// =============================================================================
export const ORIGIN_PALETTE = {
  gray: "#D9D9D9",       // Classic Origin Light Gray (Baseline / Reference)
  grayDark: "#9E9E9E",   // Medium Gray (Secondary Baseline)
  pale: "#EBEBEB",       // Pale Gray (Stacked base)
  blue: "#3B6FA0",       // IEEE / Origin Steel Blue (Primary / Ours)
  sky: "#8AB8DC",        // Soft Sky Blue (Variant / Paired cool)
  red: "#E06C5A",        // NPG / Origin Coral-Brick Red (Failure / Contrast)
  crimson: "#C62828",    // Origin Classic Line Red (Time-series / Highlight curve)
  green: "#5E9E7E",      // Muted Sage Green (4th/5th distinct series)
  sand: "#E3B878",       // Desaturated Ochre / Sand (Minor stacked slice / 5th series)
  purple: "#7E72A8",     // Muted Academic Slate-Purple (6th series)
  lineBlue: "#1F5A96",   // Crisp Line Blue (for curves/markers)
  lineGreen: "#2E7D5B",  // Crisp Line Green
  lineGray: "#4A4A4A",   // Crisp Dashed Line Gray
  lineOrange: "#C96A1B", // Crisp Line Ochre
  black: "#000000",
  white: "#FFFFFF",
};

// Ordered sequence for multi-series auto-assignment
export const ORIGIN_CYCLE = [
  ORIGIN_PALETTE.blue,
  ORIGIN_PALETTE.red,
  ORIGIN_PALETTE.green,
  ORIGIN_PALETTE.sand,
  ORIGIN_PALETTE.purple,
  ORIGIN_PALETTE.gray,
];

export const ORIGIN_LINE_CYCLE = [
  ORIGIN_PALETTE.lineBlue,
  ORIGIN_PALETTE.crimson,
  ORIGIN_PALETTE.lineGreen,
  ORIGIN_PALETTE.lineOrange,
  ORIGIN_PALETTE.purple,
  ORIGIN_PALETTE.lineGray,
];

export function resolveFont(lang = "zh", fontStyle = "serif") {
  if (lang === "en") {
    return fontStyle === "arial"
      ? "'Arial', 'Helvetica Neue', sans-serif"
      : "'Times New Roman', 'STIXGeneral', serif";
  }
  return fontStyle === "arial"
    ? "'Arial', 'Noto Sans CJK SC', sans-serif"
    : "'Times New Roman', 'Noto Serif CJK SC', serif";
}

export const FONT_MATH = "'Times New Roman', 'STIXGeneral', serif";

export const esc = (s) =>
  String(s)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");

export function readLooseJson(filePath) {
  const raw = fs.readFileSync(filePath, "utf8").replace(/\b(NaN|-?Infinity)\b/g, "null");
  return JSON.parse(raw);
}

// =============================================================================
// Shared OriginPro Primitives: Closed Box, Ticks, Markers, Error Bars, In-Frame Legend
// =============================================================================
export function renderMarkerSvg(shape, cx, cy, r = 3.8, fill = "#000000", stroke = "#000000", sw = 0.95) {
  const x = cx.toFixed(2);
  const y = cy.toFixed(2);
  switch (shape) {
    case "square":
      return `<rect x="${(cx - r).toFixed(2)}" y="${(cy - r).toFixed(2)}" width="${(2 * r).toFixed(2)}" height="${(2 * r).toFixed(2)}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`;
    case "circle":
      return `<circle cx="${x}" cy="${y}" r="${r.toFixed(2)}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`;
    case "triangle": {
      const h = r * 1.18;
      const w = r * 1.15;
      return `<polygon points="${x},${(cy - h).toFixed(2)} ${(cx - w).toFixed(2)},${(cy + h * 0.8).toFixed(2)} ${(cx + w).toFixed(2)},${(cy + h * 0.8).toFixed(2)}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`;
    }
    case "triangle_down": {
      const h = r * 1.18;
      const w = r * 1.15;
      return `<polygon points="${x},${(cy + h).toFixed(2)} ${(cx - w).toFixed(2)},${(cy - h * 0.8).toFixed(2)} ${(cx + w).toFixed(2)},${(cy - h * 0.8).toFixed(2)}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`;
    }
    case "diamond": {
      const d = r * 1.25;
      return `<polygon points="${x},${(cy - d).toFixed(2)} ${(cx + d).toFixed(2)},${y} ${x},${(cy + d).toFixed(2)} ${(cx - d).toFixed(2)},${y}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`;
    }
    default:
      return `<circle cx="${x}" cy="${y}" r="${r.toFixed(2)}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`;
  }
}

export function renderOriginErrorBar(cx, yLo, yHi, capHalf = 3.5, color = "#000000", sw = 1.05) {
  return `
    <g stroke="${color}" stroke-width="${sw}" fill="none">
      <line x1="${cx.toFixed(2)}" y1="${yLo.toFixed(2)}" x2="${cx.toFixed(2)}" y2="${yHi.toFixed(2)}"/>
      <line x1="${(cx - capHalf).toFixed(2)}" y1="${yLo.toFixed(2)}" x2="${(cx + capHalf).toFixed(2)}" y2="${yLo.toFixed(2)}"/>
      <line x1="${(cx - capHalf).toFixed(2)}" y1="${yHi.toFixed(2)}" x2="${(cx + capHalf).toFixed(2)}" y2="${yHi.toFixed(2)}"/>
    </g>`;
}

export function renderOriginFrame({
  padL,
  padT,
  plotW,
  plotH,
  yMin = 0,
  yMax,
  yTicks,
  yMinorStep = null,
  yFormat = (v) => String(v),
  mirrorRightTicks = true,
  xTickPositions = [],
  xMinorPositions = [],
  xTicksOutward = true,
  mirrorTopTicks = false,
  font = resolveFont("zh"),
  tickFontSize = 12.5,
}) {
  const x0 = padL;
  const x1 = padL + plotW;
  const y0 = padT + plotH;
  const y1 = padT;
  const yMap = (v) => y0 - ((v - yMin) / (yMax - yMin)) * plotH;
  const yTickMin = Math.min(...yTicks);
  const yTickMax = Math.max(...yTicks);

  let out = `<g stroke="#000000" fill="none">`;
  out += `<rect x="${x0}" y="${y1}" width="${plotW}" height="${plotH}" stroke="#000000" stroke-width="1.35" shape-rendering="crispEdges"/>`;

  // Y major ticks (inward left + optional mirrored inward right)
  for (const tv of yTicks) {
    if (tv < yMin - 1e-9 || tv > yMax + 1e-9) continue;
    const yy = yMap(tv);
    out += `<line x1="${x0}" y1="${yy.toFixed(2)}" x2="${x0 + 6}" y2="${yy.toFixed(2)}" stroke-width="1.2"/>`;
    if (mirrorRightTicks) {
      out += `<line x1="${x1}" y1="${yy.toFixed(2)}" x2="${x1 - 6}" y2="${yy.toFixed(2)}" stroke-width="1.2"/>`;
    }
  }

  // Y minor ticks (inward, strictly clamped within [min(yTicks), max(yTicks)] — zero orphan ticks!)
  if (yMinorStep && yMinorStep > 0) {
    const majorSet = new Set(yTicks.map((t) => Math.round(t * 10000)));
    for (let v = yTickMin + yMinorStep; v < yTickMax - 1e-9; v += yMinorStep) {
      if (majorSet.has(Math.round(v * 10000))) continue;
      const yy = yMap(v);
      out += `<line x1="${x0}" y1="${yy.toFixed(2)}" x2="${x0 + 3.5}" y2="${yy.toFixed(2)}" stroke-width="0.95"/>`;
      if (mirrorRightTicks) {
        out += `<line x1="${x1}" y1="${yy.toFixed(2)}" x2="${x1 - 3.5}" y2="${yy.toFixed(2)}" stroke-width="0.95"/>`;
      }
    }
  }

  // X major ticks
  const dxSign = xTicksOutward ? 1 : -1;
  for (const xx of xTickPositions) {
    out += `<line x1="${xx.toFixed(2)}" y1="${y0}" x2="${xx.toFixed(2)}" y2="${(y0 + dxSign * 5.2).toFixed(2)}" stroke-width="1.2"/>`;
    if (mirrorTopTicks) {
      out += `<line x1="${xx.toFixed(2)}" y1="${y1}" x2="${xx.toFixed(2)}" y2="${(y1 + 5.5).toFixed(2)}" stroke-width="1.2"/>`;
    }
  }

  // X minor ticks
  for (const xx of xMinorPositions) {
    out += `<line x1="${xx.toFixed(2)}" y1="${y0}" x2="${xx.toFixed(2)}" y2="${(y0 + dxSign * 3.2).toFixed(2)}" stroke-width="0.95"/>`;
    if (mirrorTopTicks) {
      out += `<line x1="${xx.toFixed(2)}" y1="${y1}" x2="${xx.toFixed(2)}" y2="${(y1 + 3.2).toFixed(2)}" stroke-width="0.95"/>`;
    }
  }
  out += `</g>`;

  // Y tick labels (pure black)
  out += `<g font-family="${font}" font-size="${tickFontSize}" fill="#000000">`;
  for (const tv of yTicks) {
    if (tv < yMin - 1e-9 || tv > yMax + 1e-9) continue;
    const yy = yMap(tv);
    out += `<text x="${x0 - 8}" y="${(yy + 4.3).toFixed(2)}" text-anchor="end">${esc(yFormat(tv))}</text>`;
  }
  out += `</g>`;
  return out;
}

/**
 * In-Frame Borderless OriginPro Legend
 * Each item can specify:
 *   kind: "bar" | "line" | "marker" | "line_marker" (default auto-inferred)
 */
export function renderInFrameLegend(items, xStart, yStart, opts = {}) {
  const {
    cols = 1,
    fontSize = 11.4,
    swW = 14,
    swH = 9.5,
    colWidths = null,
    colGap = 20,
    rowGap = 19,
    font = resolveFont("zh"),
    boxBorder = false,
  } = opts;

  const estW = (txt) => {
    let w = 0;
    for (const ch of String(txt)) {
      w += /[\u4e00-\u9fff\uff00-\uffef]/.test(ch) ? fontSize * 1.02 : fontSize * 0.54;
    }
    return w;
  };

  const rows = [];
  for (let i = 0; i < items.length; i += cols) rows.push(items.slice(i, i + cols));

  const symWidth = (it) => (it.kind === "line" || it.kind === "line_marker" ? 24 : it.kind === "marker" ? 14 : swW);
  const autoColW = Array(cols).fill(0);
  rows.forEach((row) =>
    row.forEach((it, c) => {
      const w = symWidth(it) + 7 + estW(it.label);
      if (w > autoColW[c]) autoColW[c] = w;
    })
  );
  const cw = colWidths || autoColW;

  let out = `<g font-family="${font}" font-size="${fontSize}" fill="#000000">`;
  if (boxBorder) {
    const totalW = cw.reduce((a, b) => a + b, 0) + colGap * (cols - 1) + 14;
    const totalH = rows.length * rowGap + 8;
    out += `<rect x="${(xStart - 7).toFixed(1)}" y="${(yStart - 12).toFixed(1)}" width="${totalW.toFixed(1)}" height="${totalH.toFixed(1)}" fill="#ffffff" stroke="#000000" stroke-width="0.85" shape-rendering="crispEdges"/>`;
  }

  rows.forEach((row, r) => {
    let curX = xStart;
    const cy = yStart + r * rowGap;
    row.forEach((it, c) => {
      const kind = it.kind || (it.dash || it.strokeWidth ? "line" : it.marker ? "marker" : "bar");
      const sw = symWidth(it);
      if (kind === "line" || kind === "line_marker") {
        out += `<line x1="${curX.toFixed(1)}" y1="${cy}" x2="${(curX + 22).toFixed(1)}" y2="${cy}" stroke="${it.color}" stroke-width="${it.strokeWidth || 1.7}" ${it.dash ? `stroke-dasharray="${it.dash}"` : ""}/>`;
        if (kind === "line_marker" && it.marker) {
          const fill = it.hollow ? "#ffffff" : it.color;
          out += renderMarkerSvg(it.marker, curX + 11, cy, 3.3, fill, it.markerStroke || it.color, 1.0);
        }
      } else if (kind === "marker") {
        const fill = it.hollow ? "#ffffff" : it.color;
        out += renderMarkerSvg(it.marker || "circle", curX + 7, cy, 3.8, fill, it.markerStroke || "#000000", 1.05);
      } else {
        out += `<rect x="${curX.toFixed(1)}" y="${(cy - swH / 2 - 0.5).toFixed(1)}" width="${swW}" height="${swH}" fill="${it.color}" stroke="#000000" stroke-width="0.9" shape-rendering="crispEdges"/>`;
      }
      out += `<text x="${(curX + sw + 7).toFixed(1)}" y="${(cy + 4.0).toFixed(1)}">${esc(it.label)}</text>`;
      curX += cw[c] + colGap;
    });
  });
  out += `</g>`;
  return out;
}

// =============================================================================
// 1. GROUPED BAR CHART (OriginPro SCI Standard — Optional Seed Dots)
// =============================================================================
export function buildOriginGroupedBar({
  width = 620,
  height = 445,
  categories,
  series,
  yMin = 0,
  yMax = 128,
  yTicks = [0, 20, 40, 60, 80, 100],
  yMinorStep = 10,
  yFormat = (v) => String(v),
  yLabel = "",
  yLabelSvg = null,
  lang = "zh",
  fontStyle = "serif",
  legendCols = 2,
  legendX = null,
  legendY = null,
  legendColGap = 20,
  legendFontSize = 11.3,
  barGap = 2.5,
  groupPadFrac = 0.28,
  showValues = true,
  labelDecimals = 1,
  clipErrAt = 100,
  showSeedDots = false,
  extraBottom = 0,
  customValueFn = null,
}) {
  const font = resolveFont(lang, fontStyle);
  const padL = 68;
  const padR = 18;
  const padT = 16;
  const padB = 46 + extraBottom;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;
  const y0 = padT + plotH;
  const yMap = (v) => y0 - ((v - yMin) / (yMax - yMin)) * plotH;

  const nCat = categories.length;
  const nSer = series.length;
  const slotW = plotW / nCat;
  const usableW = slotW * (1 - groupPadFrac);
  const barW = (usableW - barGap * (nSer - 1)) / nSer;
  const xTickPos = categories.map((_, ci) => padL + slotW * (ci + 0.5));

  let svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">`;
  svg += `<rect width="${width}" height="${height}" fill="#ffffff"/>`;

  categories.forEach((cat, ci) => {
    const gCenter = xTickPos[ci];
    const gStart = gCenter - usableW / 2;

    String(cat)
      .split("\n")
      .forEach((ln, li) => {
        svg += `<text x="${gCenter.toFixed(2)}" y="${(y0 + 23 + li * 16).toFixed(1)}" text-anchor="middle" font-family="${font}" font-size="${li === 0 ? 12.6 : 11.6}" fill="#000000">${esc(ln)}</text>`;
      });

    series.forEach((s, si) => {
      const val = s.values[ci];
      const sd = s.sds ? s.sds[ci] : 0;
      const bx = gStart + si * (barW + barGap);
      const cx = bx + barW / 2;
      const by = yMap(val);
      const bh = y0 - by;

      if (bh > 0.4) {
        svg += `<rect x="${bx.toFixed(2)}" y="${by.toFixed(2)}" width="${barW.toFixed(2)}" height="${bh.toFixed(2)}" fill="${s.color}" stroke="#000000" stroke-width="0.95" shape-rendering="crispEdges"/>`;
      }

      let topVal = val;
      if (sd && sd > 0.15) {
        const lo = Math.max(yMin, val - sd);
        const hi = Math.min(clipErrAt != null ? clipErrAt : yMax, val + sd);
        svg += renderOriginErrorBar(cx, yMap(lo), yMap(hi), Math.min(3.8, barW * 0.22));
        topVal = hi;
      }

      // Optional OriginPro individual seed points overlaid cleanly
      if (showSeedDots && s.seeds && Array.isArray(s.seeds[ci])) {
        const pts = s.seeds[ci];
        pts.forEach((pv, pi) => {
          const offset = pts.length > 1 ? ((pi / (pts.length - 1)) - 0.5) * Math.min(barW * 0.48, 12) : 0;
          svg += `<circle cx="${(cx + offset).toFixed(2)}" cy="${yMap(pv).toFixed(2)}" r="2.2" fill="#ffffff" stroke="#000000" stroke-width="0.85"/>`;
          if (pv > topVal) topVal = pv;
        });
      }

      if (showValues) {
        const ly = yMap(topVal) - 5.5;
        if (customValueFn) {
          svg += customValueFn({ cx, ly, val, sd, ci, si, barW, font });
        } else {
          const txt =
            val >= 99.95 && labelDecimals > 0
              ? "100"
              : val < 0.05
                ? (labelDecimals > 0 ? "0.0" : "0")
                : val.toFixed(labelDecimals);
          svg += `<text x="${cx.toFixed(2)}" y="${ly.toFixed(2)}" text-anchor="middle" font-family="${font}" font-size="10.8" fill="#000000">${txt}</text>`;
        }
      }
    });
  });

  svg += renderOriginFrame({
    padL,
    padT,
    plotW,
    plotH,
    yMin,
    yMax,
    yTicks,
    yMinorStep,
    yFormat,
    mirrorRightTicks: true,
    xTickPositions: xTickPos,
    xTicksOutward: true,
    mirrorTopTicks: false,
    font,
  });

  const yMid = padT + plotH / 2;
  if (yLabelSvg) {
    svg += `<g transform="translate(20, ${yMid.toFixed(1)}) rotate(-90)">${yLabelSvg}</g>`;
  } else {
    svg += `<text transform="translate(20, ${yMid.toFixed(1)}) rotate(-90)" text-anchor="middle" font-family="${font}" font-size="13.5" font-weight="bold" fill="#000000">${esc(yLabel)}</text>`;
  }

  svg += renderInFrameLegend(
    series.map((s) => ({ kind: "bar", label: s.label, color: s.color })),
    legendX != null ? legendX : padL + 16,
    legendY != null ? legendY : padT + 18,
    { cols: legendCols, fontSize: legendFontSize, colGap: legendColGap, font }
  );

  svg += `</svg>`;
  return { svg, width, height };
}

// =============================================================================
// 2. 100% / ABSOLUTE STACKED BAR CHART (OriginPro SCI Standard)
// =============================================================================
export function buildOriginStackedBar({
  width = 610,
  height = 450,
  categories,
  layers,
  yMax = 128,
  yTicks = [0, 20, 40, 60, 80, 100],
  yMinorStep = 10,
  yLabel = "",
  barWidth = 78,
  lang = "zh",
  fontStyle = "serif",
  legendCols = 2,
  legendX = null,
  legendY = null,
  legendColGap = 18,
  legendFontSize = 10.9,
  extraBottom = 14,
}) {
  const font = resolveFont(lang, fontStyle);
  const padL = 68;
  const padR = 22;
  const padT = 16;
  const padB = 46 + extraBottom;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;
  const y0 = padT + plotH;
  const yMap = (v) => y0 - (v / yMax) * plotH;

  const slotW = plotW / categories.length;
  const xTickPos = categories.map((_, ci) => padL + slotW * (ci + 0.5));

  let svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">`;
  svg += `<rect width="${width}" height="${height}" fill="#ffffff"/>`;

  categories.forEach((cat, ci) => {
    const cx = xTickPos[ci];
    const bx = cx - barWidth / 2;
    String(cat)
      .split("\n")
      .forEach((ln, li) => {
        svg += `<text x="${cx.toFixed(2)}" y="${(y0 + 23 + li * 16).toFixed(1)}" text-anchor="middle" font-family="${font}" font-size="${li === 0 ? 12.2 : 11.3}" fill="#000000">${esc(ln)}</text>`;
      });

    let acc = 0;
    layers.forEach((ly) => {
      const v = ly.values[ci];
      const top = acc + v;
      const yTop = yMap(top);
      const yBot = yMap(acc);
      const h = yBot - yTop;
      if (h > 0.3) {
        svg += `<rect x="${bx.toFixed(2)}" y="${yTop.toFixed(2)}" width="${barWidth}" height="${h.toFixed(2)}" fill="${ly.color}" stroke="#000000" stroke-width="0.95" shape-rendering="crispEdges"/>`;
      }
      const midY = (yTop + yBot) / 2;
      const tc = ly.textColor || "#000000";
      const valStr = ly.format ? ly.format(v) : `${v.toFixed(1)}%`;
      if (h >= 34 && ly.innerTag) {
        svg += `<text x="${cx.toFixed(2)}" y="${(midY - 3).toFixed(2)}" text-anchor="middle" font-family="${font}" font-size="11.0" fill="${tc}">${esc(ly.innerTag)}</text>`;
        svg += `<text x="${cx.toFixed(2)}" y="${(midY + 12).toFixed(2)}" text-anchor="middle" font-family="${font}" font-size="11.6" font-weight="bold" fill="${tc}">${esc(valStr)}</text>`;
      } else if (h >= 18) {
        svg += `<text x="${cx.toFixed(2)}" y="${(midY + 4).toFixed(2)}" text-anchor="middle" font-family="${font}" font-size="11.2" fill="${tc}">${esc(valStr)}</text>`;
      } else if (v >= 4.0) {
        svg += `<text x="${(bx + barWidth + 6).toFixed(2)}" y="${(midY + 3.8).toFixed(2)}" text-anchor="start" font-family="${font}" font-size="10.8" fill="#000000">${esc(valStr)}</text>`;
      }
      acc = top;
    });
  });

  svg += renderOriginFrame({
    padL,
    padT,
    plotW,
    plotH,
    yMax,
    yTicks,
    yMinorStep,
    mirrorRightTicks: true,
    xTickPositions: xTickPos,
    xTicksOutward: true,
    mirrorTopTicks: false,
    font,
  });

  svg += `<text transform="translate(20, ${(padT + plotH / 2).toFixed(1)}) rotate(-90)" text-anchor="middle" font-family="${font}" font-size="13.5" font-weight="bold" fill="#000000">${esc(yLabel)}</text>`;
  svg += renderInFrameLegend(
    layers.map((l) => ({ kind: "bar", label: l.label, color: l.color })),
    legendX != null ? legendX : padL + 16,
    legendY != null ? legendY : padT + 19,
    { cols: legendCols, fontSize: legendFontSize, colGap: legendColGap, font }
  );

  svg += `</svg>`;
  return { svg, width, height };
}

// =============================================================================
// 3. LINE / TIME-SERIES / LEARNING CURVE PLOT (OriginPro 4-Side Inward Ticks)
// =============================================================================
export function buildOriginLinePlot({
  width = 630,
  height = 435,
  series, // [{ label, x, y, sd?, color, dash?, strokeWidth?, marker?, markerEvery?, hollow?, bandOpacity? }]
  xMin,
  xMax,
  xTicks,
  xMinorStep = null,
  xFormat = (v) => String(v),
  yMin = 0,
  yMax,
  yTicks,
  yMinorStep = null,
  yFormat = (v) => String(v),
  xLabel = "",
  xLabelSvg = null,
  yLabel = "",
  yLabelSvg = null,
  phaseBands = [],   // [{ x0, x1, label?, fill? }]
  vLines = [],       // [{ x, color?, dash?, label? }]
  hLines = [],       // [{ y, color?, dash?, label?, labelX? }]
  annotations = [],  // [{ x, y, tx, ty, lines: [...], boldFirst?, markerColor?, markerShape? }]
  lang = "zh",
  fontStyle = "serif",
  legendCols = 1,
  legendX = null,
  legendY = null,
  legendBox = false,
  legendFontSize = 11.2,
}) {
  const font = resolveFont(lang, fontStyle);
  const padL = 68;
  const padR = 20;
  const padT = 18;
  const padB = 50;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;
  const y0 = padT + plotH;

  const xMap = (v) => padL + ((v - xMin) / (xMax - xMin)) * plotW;
  const yMap = (v) => y0 - ((v - yMin) / (yMax - yMin)) * plotH;

  const xMajPos = xTicks.map(xMap);
  const xMinPos = [];
  if (xMinorStep && xMinorStep > 0) {
    const xMajSet = new Set(xTicks.map((t) => Math.round(t * 10000)));
    const xtMin = Math.min(...xTicks);
    const xtMax = Math.max(...xTicks);
    for (let v = xtMin + xMinorStep; v < xtMax - 1e-9; v += xMinorStep) {
      if (!xMajSet.has(Math.round(v * 10000))) xMinPos.push(xMap(v));
    }
  }

  let svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">`;
  svg += `<defs><clipPath id="plotClip"><rect x="${padL}" y="${padT}" width="${plotW}" height="${plotH}"/></clipPath>`;
  svg += `<marker id="originArr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#000000"/></marker></defs>`;
  svg += `<rect width="${width}" height="${height}" fill="#ffffff"/>`;

  svg += `<g clip-path="url(#plotClip)">`;

  // Neutral phase bands (e.g., lifting / carrying phase)
  for (const pb of phaseBands) {
    const px0 = xMap(pb.x0);
    const px1 = xMap(pb.x1);
    svg += `<rect x="${px0.toFixed(2)}" y="${padT}" width="${(px1 - px0).toFixed(2)}" height="${plotH}" fill="${pb.fill || "#F3F3F3"}"/>`;
    if (pb.label) {
      svg += `<text x="${((px0 + px1) / 2).toFixed(2)}" y="${padT + 24}" text-anchor="middle" font-family="${font}" font-size="11.2" fill="#444444">${esc(pb.label)}</text>`;
    }
  }

  // Reference horizontal/vertical dashed lines
  for (const hl of hLines) {
    const yy = yMap(hl.y);
    svg += `<line x1="${padL}" y1="${yy.toFixed(2)}" x2="${padL + plotW}" y2="${yy.toFixed(2)}" stroke="${hl.color || "#555555"}" stroke-width="1.05" stroke-dasharray="${hl.dash || "4,3"}"/>`;
    if (hl.label) {
      const lx = hl.labelX != null ? xMap(hl.labelX) : padL + plotW - 8;
      svg += `<text x="${lx.toFixed(2)}" y="${(yy - 5).toFixed(2)}" text-anchor="end" font-family="${font}" font-size="10.8" fill="${hl.color || "#333333"}">${esc(hl.label)}</text>`;
    }
  }
  for (const vl of vLines) {
    const xx = xMap(vl.x);
    svg += `<line x1="${xx.toFixed(2)}" y1="${padT}" x2="${xx.toFixed(2)}" y2="${y0}" stroke="${vl.color || "#555555"}" stroke-width="1.05" stroke-dasharray="${vl.dash || "3,2.5"}"/>`;
  }

  // Optional subtle +/- SD confidence bands (strictly for multi-seed learning curves — NEVER decorative area-to-zero fills!)
  for (const s of series) {
    if (s.sd && s.sd.length === s.y.length) {
      const upper = s.x.map((xv, i) => `${xMap(xv).toFixed(2)},${yMap(s.y[i] + s.sd[i]).toFixed(2)}`);
      const lower = s.x.map((xv, i) => `${xMap(xv).toFixed(2)},${yMap(s.y[i] - s.sd[i]).toFixed(2)}`).reverse();
      svg += `<polygon points="${upper.concat(lower).join(" ")}" fill="${s.color}" fill-opacity="${s.bandOpacity || 0.14}"/>`;
    }
  }

  // Crisp OriginPro lines inside plotClip; markers rendered AFTER clip so boundary points at xMin/xMax stay crisp
  for (const s of series) {
    const pts = s.x.map((xv, i) => `${xMap(xv).toFixed(2)},${yMap(s.y[i]).toFixed(2)}`).join(" ");
    svg += `<polyline points="${pts}" fill="none" stroke="${s.color}" stroke-width="${s.strokeWidth || 1.6}" ${s.dash ? `stroke-dasharray="${s.dash}"` : ""}/>`;
  }

  svg += `</g>`;

  // Closed 4-sided frame with ALL 4 SIDES inward major + minor ticks
  svg += renderOriginFrame({
    padL,
    padT,
    plotW,
    plotH,
    yMin,
    yMax,
    yTicks,
    yMinorStep,
    yFormat,
    mirrorRightTicks: true,
    xTickPositions: xMajPos,
    xMinorPositions: xMinPos,
    xTicksOutward: false,
    mirrorTopTicks: true,
    font,
  });

  // Unclipped sparse geometric markers + arrow annotations on top of frame
  for (const s of series) {
    if (s.marker) {
      const step = Math.max(1, s.markerEvery || 1);
      for (let i = 0; i < s.x.length; i += step) {
        const xv = s.x[i], yv = s.y[i];
        if (xv < xMin - 1e-9 || xv > xMax + 1e-9 || yv < yMin - 1e-9 || yv > yMax + 1e-9) continue;
        const fill = s.hollow ? "#ffffff" : s.color;
        svg += renderMarkerSvg(s.marker, xMap(xv), yMap(yv), s.markerSize || 3.4, fill, s.markerStroke || s.color, 1.0);
      }
    }
  }

  for (const an of annotations) {
    const px = xMap(an.x);
    const py = yMap(an.y);
    const tx = xMap(an.tx);
    const ty = yMap(an.ty);
    if (an.markerShape) {
      svg += renderMarkerSvg(an.markerShape, px, py, 3.6, an.markerColor || ORIGIN_PALETTE.crimson, "#000000", 0.9);
    }
    const dir = tx >= px ? -5 : 5;
    svg += `<line x1="${(tx + dir).toFixed(2)}" y1="${(ty - 1).toFixed(2)}" x2="${(px - dir * 1.1).toFixed(2)}" y2="${py.toFixed(2)}" stroke="#000000" stroke-width="1.0" marker-end="url(#originArr)"/>`;
    const align = tx >= px ? "start" : "end";
    an.lines.forEach((ln, li) => {
      svg += `<text x="${tx.toFixed(2)}" y="${(ty - 2 + li * 16).toFixed(2)}" text-anchor="${align}" font-family="${font}" font-size="11.3" font-weight="${li === 0 && an.boldFirst !== false ? "bold" : "normal"}" fill="#000000">${esc(ln)}</text>`;
    });
  }

  // X tick labels
  for (const xv of xTicks) {
    svg += `<text x="${xMap(xv).toFixed(2)}" y="${y0 + 19}" text-anchor="middle" font-family="${font}" font-size="12.5" fill="#000000">${esc(xFormat(xv))}</text>`;
  }

  // Axis titles
  if (xLabelSvg) {
    svg += `<g transform="translate(${(padL + plotW / 2).toFixed(1)}, ${height - 10})">${xLabelSvg}</g>`;
  } else {
    svg += `<text x="${(padL + plotW / 2).toFixed(1)}" y="${height - 10}" text-anchor="middle" font-family="${font}" font-size="13.5" font-weight="bold" fill="#000000">${esc(xLabel)}</text>`;
  }
  if (yLabelSvg) {
    svg += `<g transform="translate(20, ${(padT + plotH / 2).toFixed(1)}) rotate(-90)">${yLabelSvg}</g>`;
  } else {
    svg += `<text transform="translate(20, ${(padT + plotH / 2).toFixed(1)}) rotate(-90)" text-anchor="middle" font-family="${font}" font-size="13.5" font-weight="bold" fill="#000000">${esc(yLabel)}</text>`;
  }

  // In-frame OriginPro legend
  svg += renderInFrameLegend(
    series.map((s) => ({
      kind: s.marker ? "line_marker" : "line",
      label: s.label,
      color: s.color,
      dash: s.dash,
      strokeWidth: s.strokeWidth || 1.65,
      marker: s.marker,
      hollow: s.hollow,
    })),
    legendX != null ? legendX : padL + 16,
    legendY != null ? legendY : padT + 22,
    { cols: legendCols, fontSize: legendFontSize, font, boxBorder: legendBox }
  );

  svg += `</svg>`;
  return { svg, width, height };
}

// =============================================================================
// 4. 2D SCATTER / PARETO TRADE-OFF PLOT (OriginPro Geometric Symbols)
// =============================================================================
export function buildOriginScatterPlot({
  width = 620,
  height = 435,
  groups, // [{ label, points: [{x, y, tag?, dx?, dy?}], marker, color, hollow?, connectDash?, size? }]
  xMin,
  xMax,
  xTicks,
  xMinorStep = null,
  xFormat = (v) => String(v),
  yMin,
  yMax,
  yTicks,
  yMinorStep = null,
  yFormat = (v) => String(v),
  xLabel = "",
  yLabel = "",
  lang = "zh",
  fontStyle = "serif",
  legendCols = 1,
  legendX = null,
  legendY = null,
  legendBox = false,
}) {
  const font = resolveFont(lang, fontStyle);
  const padL = 68;
  const padR = 20;
  const padT = 18;
  const padB = 50;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;
  const y0 = padT + plotH;

  const xMap = (v) => padL + ((v - xMin) / (xMax - xMin)) * plotW;
  const yMap = (v) => y0 - ((v - yMin) / (yMax - yMin)) * plotH;

  const xMajPos = xTicks.map(xMap);
  const xMinPos = [];
  if (xMinorStep && xMinorStep > 0) {
    const xMajSet = new Set(xTicks.map((t) => Math.round(t * 10000)));
    for (let v = Math.min(...xTicks) + xMinorStep; v < Math.max(...xTicks) - 1e-9; v += xMinorStep) {
      if (!xMajSet.has(Math.round(v * 10000))) xMinPos.push(xMap(v));
    }
  }

  let svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">`;
  svg += `<rect width="${width}" height="${height}" fill="#ffffff"/>`;

  // Optional dashed connection / Pareto frontier curves first
  for (const g of groups) {
    if (g.connectDash && g.points.length > 1) {
      const pts = g.points.map((p) => `${xMap(p.x).toFixed(2)},${yMap(p.y).toFixed(2)}`).join(" ");
      svg += `<polyline points="${pts}" fill="none" stroke="${g.color}" stroke-width="1.25" stroke-dasharray="${g.connectDash}"/>`;
    }
  }

  // Geometric markers + crisp point callouts
  for (const g of groups) {
    const fill = g.hollow ? "#ffffff" : g.color;
    const stroke = g.hollow ? g.color : "#000000";
    const sw = g.hollow ? 1.4 : 0.95;
    for (const p of g.points) {
      const px = xMap(p.x);
      const py = yMap(p.y);
      svg += renderMarkerSvg(g.marker || "circle", px, py, g.size || 4.4, fill, stroke, sw);
      if (p.tag) {
        const tx = px + (p.dx ?? 10);
        const ty = py + (p.dy ?? -8);
        const ha = (p.dx ?? 10) >= 0 ? "start" : "end";
        svg += `<line x1="${px.toFixed(1)}" y1="${py.toFixed(1)}" x2="${(tx + (ha === "start" ? -3 : 3)).toFixed(1)}" y2="${(ty + 1).toFixed(1)}" stroke="#555555" stroke-width="0.75"/>`;
        svg += `<text x="${tx.toFixed(1)}" y="${(ty + 4).toFixed(1)}" text-anchor="${ha}" font-family="${font}" font-size="10.6" fill="#000000">${esc(p.tag)}</text>`;
      }
    }
  }

  svg += renderOriginFrame({
    padL,
    padT,
    plotW,
    plotH,
    yMin,
    yMax,
    yTicks,
    yMinorStep,
    yFormat,
    mirrorRightTicks: true,
    xTickPositions: xMajPos,
    xMinorPositions: xMinPos,
    xTicksOutward: false,
    mirrorTopTicks: true,
    font,
  });

  for (const xv of xTicks) {
    svg += `<text x="${xMap(xv).toFixed(2)}" y="${y0 + 19}" text-anchor="middle" font-family="${font}" font-size="12.5" fill="#000000">${esc(xFormat(xv))}</text>`;
  }

  svg += `<text x="${(padL + plotW / 2).toFixed(1)}" y="${height - 10}" text-anchor="middle" font-family="${font}" font-size="13.5" font-weight="bold" fill="#000000">${esc(xLabel)}</text>`;
  svg += `<text transform="translate(20, ${(padT + plotH / 2).toFixed(1)}) rotate(-90)" text-anchor="middle" font-family="${font}" font-size="13.5" font-weight="bold" fill="#000000">${esc(yLabel)}</text>`;

  svg += renderInFrameLegend(
    groups.map((g) => ({
      kind: "marker",
      label: g.label,
      color: g.color,
      marker: g.marker || "circle",
      hollow: g.hollow,
      markerStroke: g.hollow ? g.color : "#000000",
    })),
    legendX != null ? legendX : padL + 16,
    legendY != null ? legendY : padT + 22,
    { cols: legendCols, fontSize: 11.2, font, boxBorder: legendBox }
  );

  svg += `</svg>`;
  return { svg, width, height };
}

// =============================================================================
// 5. BOX + JITTER DATA PLOT (OriginPro Classic Distribution Comparison)
// =============================================================================
export function buildOriginBoxPlot({
  width = 620,
  height = 440,
  groups, // [{ label, samples: number[], color }]
  yMin = 0,
  yMax,
  yTicks,
  yMinorStep = null,
  yLabel = "",
  lang = "zh",
  fontStyle = "serif",
  showPoints = true,
  extraBottom = 0,
}) {
  const font = resolveFont(lang, fontStyle);
  const padL = 68;
  const padR = 20;
  const padT = 18;
  const padB = 48 + extraBottom;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;
  const y0 = padT + plotH;
  const yMap = (v) => y0 - ((v - yMin) / (yMax - yMin)) * plotH;

  const quantile = (sorted, q) => {
    const pos = (sorted.length - 1) * q;
    const lo = Math.floor(pos);
    const hi = Math.ceil(pos);
    return sorted[lo] + (sorted[hi] - sorted[lo]) * (pos - lo);
  };

  const slotW = plotW / groups.length;
  const boxW = Math.min(44, slotW * 0.34);
  const xTickPos = groups.map((_, i) => padL + slotW * (i + 0.5));

  let svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">`;
  svg += `<rect width="${width}" height="${height}" fill="#ffffff"/>`;

  groups.forEach((g, i) => {
    const cx = xTickPos[i];
    const boxCx = showPoints ? cx - boxW * 0.28 : cx;
    const sorted = [...g.samples].sort((a, b) => a - b);
    const q1 = quantile(sorted, 0.25);
    const med = quantile(sorted, 0.5);
    const q3 = quantile(sorted, 0.75);
    const iqr = q3 - q1;
    const wLo = sorted.find((v) => v >= q1 - 1.5 * iqr) ?? sorted[0];
    const wHi = [...sorted].reverse().find((v) => v <= q3 + 1.5 * iqr) ?? sorted[sorted.length - 1];
    const mean = sorted.reduce((a, b) => a + b, 0) / sorted.length;

    // Whiskers + caps
    svg += `<g stroke="#000000" stroke-width="1.05">`;
    svg += `<line x1="${boxCx.toFixed(2)}" y1="${yMap(wHi).toFixed(2)}" x2="${boxCx.toFixed(2)}" y2="${yMap(q3).toFixed(2)}"/>`;
    svg += `<line x1="${boxCx.toFixed(2)}" y1="${yMap(q1).toFixed(2)}" x2="${boxCx.toFixed(2)}" y2="${yMap(wLo).toFixed(2)}"/>`;
    svg += `<line x1="${(boxCx - boxW * 0.28).toFixed(2)}" y1="${yMap(wHi).toFixed(2)}" x2="${(boxCx + boxW * 0.28).toFixed(2)}" y2="${yMap(wHi).toFixed(2)}"/>`;
    svg += `<line x1="${(boxCx - boxW * 0.28).toFixed(2)}" y1="${yMap(wLo).toFixed(2)}" x2="${(boxCx + boxW * 0.28).toFixed(2)}" y2="${yMap(wLo).toFixed(2)}"/>`;
    svg += `</g>`;

    // Box (25% - 75%) + median line + mean diamond
    const bx = boxCx - boxW / 2;
    const by = yMap(q3);
    const bh = Math.max(1, yMap(q1) - by);
    svg += `<rect x="${bx.toFixed(2)}" y="${by.toFixed(2)}" width="${boxW.toFixed(2)}" height="${bh.toFixed(2)}" fill="${g.color}" stroke="#000000" stroke-width="1.0" shape-rendering="crispEdges"/>`;
    svg += `<line x1="${bx.toFixed(2)}" y1="${yMap(med).toFixed(2)}" x2="${(bx + boxW).toFixed(2)}" y2="${yMap(med).toFixed(2)}" stroke="#000000" stroke-width="1.8"/>`;
    svg += renderMarkerSvg("diamond", boxCx, yMap(mean), 3.3, "#ffffff", "#000000", 1.05);

    // Deterministic jittered raw sample points on the right side (Origin "Box + Data Right")
    if (showPoints) {
      const ptBaseX = boxCx + boxW * 0.82;
      sorted.forEach((v, si) => {
        const jx = ptBaseX + (((si * 37) % 11) - 5) * 1.6;
        svg += `<circle cx="${jx.toFixed(2)}" cy="${yMap(v).toFixed(2)}" r="2.3" fill="${g.color}" fill-opacity="0.78" stroke="#000000" stroke-width="0.65"/>`;
      });
    }

    String(g.label)
      .split("\n")
      .forEach((ln, li) => {
        svg += `<text x="${cx.toFixed(2)}" y="${(y0 + 23 + li * 16).toFixed(1)}" text-anchor="middle" font-family="${font}" font-size="${li === 0 ? 12.2 : 11.2}" fill="#000000">${esc(ln)}</text>`;
      });
  });

  svg += renderOriginFrame({
    padL,
    padT,
    plotW,
    plotH,
    yMin,
    yMax,
    yTicks,
    yMinorStep,
    mirrorRightTicks: true,
    xTickPositions: xTickPos,
    xTicksOutward: true,
    mirrorTopTicks: false,
    font,
  });

  svg += `<text transform="translate(20, ${(padT + plotH / 2).toFixed(1)}) rotate(-90)" text-anchor="middle" font-family="${font}" font-size="13.5" font-weight="bold" fill="#000000">${esc(yLabel)}</text>`;
  svg += `</svg>`;
  return { svg, width, height };
}

// =============================================================================
// 6. DUAL-Y AXIS PLOT (OriginPro Classic Left-Primary / Right-Secondary)
// =============================================================================
export function buildOriginDualYPlot({
  width = 650,
  height = 435,
  xMin,
  xMax,
  xTicks,
  xMinorStep = null,
  xLabel = "",
  left,  // { label, yLabel, x, y, yMin, yMax, yTicks, yMinorStep, color, marker?, dash? }
  right, // { label, yLabel, x, y, yMin, yMax, yTicks, yMinorStep, color, marker?, dash? }
  lang = "zh",
  fontStyle = "serif",
  legendX = null,
  legendY = null,
}) {
  const font = resolveFont(lang, fontStyle);
  const padL = 68;
  const padR = 68;
  const padT = 18;
  const padB = 50;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;
  const y0 = padT + plotH;

  const xMap = (v) => padL + ((v - xMin) / (xMax - xMin)) * plotW;
  const yMapL = (v) => y0 - ((v - left.yMin) / (left.yMax - left.yMin)) * plotH;
  const yMapR = (v) => y0 - ((v - right.yMin) / (right.yMax - right.yMin)) * plotH;
  const lCol = left.color || "#000000";
  const rCol = right.color || ORIGIN_PALETTE.crimson;

  let svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">`;
  svg += `<rect width="${width}" height="${height}" fill="#ffffff"/>`;

  // Curves
  const ptsL = left.x.map((xv, i) => `${xMap(xv).toFixed(2)},${yMapL(left.y[i]).toFixed(2)}`).join(" ");
  const ptsR = right.x.map((xv, i) => `${xMap(xv).toFixed(2)},${yMapR(right.y[i]).toFixed(2)}`).join(" ");
  svg += `<polyline points="${ptsL}" fill="none" stroke="${lCol}" stroke-width="1.7" ${left.dash ? `stroke-dasharray="${left.dash}"` : ""}/>`;
  svg += `<polyline points="${ptsR}" fill="none" stroke="${rCol}" stroke-width="1.7" ${right.dash ? `stroke-dasharray="${right.dash}"` : ""}/>`;

  if (left.marker) {
    left.x.forEach((xv, i) => {
      svg += renderMarkerSvg(left.marker, xMap(xv), yMapL(left.y[i]), 3.5, lCol, "#000000", 0.85);
    });
  }
  if (right.marker) {
    right.x.forEach((xv, i) => {
      svg += renderMarkerSvg(right.marker, xMap(xv), yMapR(right.y[i]), 3.5, "#ffffff", rCol, 1.3);
    });
  }

  // Left + Top + Bottom black spines; Right spine matched to right-axis color
  const xMajPos = xTicks.map(xMap);
  const xMinPos = [];
  if (xMinorStep) {
    const s = new Set(xTicks.map((t) => Math.round(t * 10000)));
    for (let v = Math.min(...xTicks) + xMinorStep; v < Math.max(...xTicks) - 1e-9; v += xMinorStep) {
      if (!s.has(Math.round(v * 10000))) xMinPos.push(xMap(v));
    }
  }
  svg += renderOriginFrame({
    padL,
    padT,
    plotW,
    plotH,
    yMin: left.yMin,
    yMax: left.yMax,
    yTicks: left.yTicks,
    yMinorStep: left.yMinorStep,
    mirrorRightTicks: false,
    xTickPositions: xMajPos,
    xMinorPositions: xMinPos,
    xTicksOutward: false,
    mirrorTopTicks: true,
    font,
  });

  // Right colored spine + inward major/minor ticks + tick labels
  const x1 = padL + plotW;
  svg += `<line x1="${x1}" y1="${padT}" x2="${x1}" y2="${y0}" stroke="${rCol}" stroke-width="1.35" shape-rendering="crispEdges"/>`;
  for (const tv of right.yTicks) {
    const yy = yMapR(tv);
    svg += `<line x1="${x1}" y1="${yy.toFixed(2)}" x2="${x1 - 6}" y2="${yy.toFixed(2)}" stroke="${rCol}" stroke-width="1.2"/>`;
    svg += `<text x="${x1 + 8}" y="${(yy + 4.3).toFixed(2)}" text-anchor="start" font-family="${font}" font-size="12.5" fill="${rCol}">${tv}</text>`;
  }
  if (right.yMinorStep) {
    const s = new Set(right.yTicks.map((t) => Math.round(t * 10000)));
    for (let v = Math.min(...right.yTicks) + right.yMinorStep; v < Math.max(...right.yTicks) - 1e-9; v += right.yMinorStep) {
      if (!s.has(Math.round(v * 10000))) {
        const yy = yMapR(v);
        svg += `<line x1="${x1}" y1="${yy.toFixed(2)}" x2="${x1 - 3.5}" y2="${yy.toFixed(2)}" stroke="${rCol}" stroke-width="0.95"/>`;
      }
    }
  }

  for (const xv of xTicks) {
    svg += `<text x="${xMap(xv).toFixed(2)}" y="${y0 + 19}" text-anchor="middle" font-family="${font}" font-size="12.5" fill="#000000">${xv}</text>`;
  }

  svg += `<text x="${(padL + plotW / 2).toFixed(1)}" y="${height - 10}" text-anchor="middle" font-family="${font}" font-size="13.5" font-weight="bold" fill="#000000">${esc(xLabel)}</text>`;
  svg += `<text transform="translate(20, ${(padT + plotH / 2).toFixed(1)}) rotate(-90)" text-anchor="middle" font-family="${font}" font-size="13.5" font-weight="bold" fill="${lCol}">${esc(left.yLabel)}</text>`;
  svg += `<text transform="translate(${width - 16}, ${(padT + plotH / 2).toFixed(1)}) rotate(90)" text-anchor="middle" font-family="${font}" font-size="13.5" font-weight="bold" fill="${rCol}">${esc(right.yLabel)}</text>`;

  svg += renderInFrameLegend(
    [
      { kind: left.marker ? "line_marker" : "line", label: left.label, color: lCol, marker: left.marker, dash: left.dash },
      { kind: right.marker ? "line_marker" : "line", label: right.label, color: rCol, marker: right.marker, hollow: true, dash: right.dash },
    ],
    legendX != null ? legendX : padL + 16,
    legendY != null ? legendY : padT + 22,
    { cols: 1, fontSize: 11.2, font }
  );

  svg += `</svg>`;
  return { svg, width, height };
}

// =============================================================================
// Headless Chrome CDP Exporter (Zero external npm dependencies, Node >= 22)
// =============================================================================
function findChromeBin() {
  for (const bin of ["google-chrome-stable", "google-chrome", "chromium", "chromium-browser"]) {
    for (const dir of (process.env.PATH || "").split(":")) {
      const p = path.join(dir, bin);
      if (fs.existsSync(p)) return p;
    }
  }
  return "google-chrome-stable";
}

export async function launchChrome() {
  const proc = spawn(
    findChromeBin(),
    [
      "--headless=new",
      "--remote-debugging-port=0",
      "--no-sandbox",
      "--disable-gpu",
      "--disable-dev-shm-usage",
      "--font-render-hinting=none",
      "about:blank",
    ],
    { stdio: ["ignore", "pipe", "pipe"] }
  );

  const wsBrowserUrl = await new Promise((resolve, reject) => {
    let buf = "";
    const timer = setTimeout(() => reject(new Error("Chrome launch timeout: " + buf)), 15000);
    proc.stderr.on("data", (d) => {
      buf += d.toString();
      const m = buf.match(/DevTools listening on (ws:\/\/[^\s]+)/);
      if (m) {
        clearTimeout(timer);
        resolve(m[1]);
      }
    });
    proc.on("exit", (code) => {
      clearTimeout(timer);
      reject(new Error(`Chrome exited early (${code}): ${buf}`));
    });
  });

  const u = new URL(wsBrowserUrl);
  const targets = await (await fetch(`http://${u.host}/json/list`)).json();
  const pageTarget = targets.find((t) => t.type === "page") || targets[0];
  const ws = new WebSocket(pageTarget.webSocketDebuggerUrl);
  await new Promise((res, rej) => {
    ws.addEventListener("open", res, { once: true });
    ws.addEventListener("error", rej, { once: true });
  });

  let nextId = 1;
  const pending = new Map();
  ws.addEventListener("message", (ev) => {
    const msg = JSON.parse(ev.data.toString());
    if (msg.id && pending.has(msg.id)) {
      const { res, rej } = pending.get(msg.id);
      pending.delete(msg.id);
      if (msg.error) rej(new Error(msg.error.message));
      else res(msg.result);
    }
  });

  const send = (method, params = {}) =>
    new Promise((res, rej) => {
      const id = nextId++;
      pending.set(id, { res, rej });
      ws.send(JSON.stringify({ id, method, params }));
    });

  await send("Page.enable");
  await send("Runtime.enable");

  return {
    send,
    close: async () => {
      try {
        ws.close();
      } catch {}
      proc.kill("SIGKILL");
    },
  };
}

export async function renderSvgToOutputs(cdp, outDir, stem, { svg, width, height }, opts = {}) {
  const { scale = 4, savePdf = true, saveSvg = false } = opts;
  fs.mkdirSync(outDir, { recursive: true });

  const html = `<!DOCTYPE html><html><head><meta charset="utf-8"/><style>
    @page { size: ${width}px ${height}px; margin: 0; }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body { width: ${width}px; height: ${height}px; background: #ffffff; overflow: hidden; -webkit-font-smoothing: antialiased; text-rendering: geometricPrecision; }
    svg { display: block; width: ${width}px; height: ${height}px; }
  </style></head><body>${svg}</body></html>`;

  await cdp.send("Emulation.setDeviceMetricsOverride", {
    width,
    height,
    deviceScaleFactor: scale,
    mobile: false,
  });
  await cdp.send("Page.navigate", { url: "data:text/html;charset=utf-8," + encodeURIComponent(html) });
  await cdp.send("Runtime.evaluate", {
    expression: "document.fonts.ready.then(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))))",
    awaitPromise: true,
  });

  const pngRes = await cdp.send("Page.captureScreenshot", {
    format: "png",
    clip: { x: 0, y: 0, width, height, scale: 1 },
  });
  const pngPath = path.join(outDir, `${stem}.png`);
  fs.writeFileSync(pngPath, Buffer.from(pngRes.data, "base64"));

  if (savePdf) {
    const pdfRes = await cdp.send("Page.printToPDF", {
      paperWidth: width / 96,
      paperHeight: height / 96,
      marginTop: 0,
      marginBottom: 0,
      marginLeft: 0,
      marginRight: 0,
      printBackground: true,
      preferCSSPageSize: true,
    });
    fs.writeFileSync(path.join(outDir, `${stem}.pdf`), Buffer.from(pdfRes.data, "base64"));
  }
  if (saveSvg) {
    fs.writeFileSync(path.join(outDir, `${stem}.svg`), svg, "utf8");
  }
  return pngPath;
}
