#!/usr/bin/env node
/**
 * Authentic OriginPro (OriginLab) SCI-Publication Figure Renderer for Issue #10
 *
 * Faithfully reproduces OriginPro 2024 SCI journal publication standards:
 *   - Closed 4-sided pure black (#000000) scientific frame (1.25 px / ~0.95 pt).
 *   - Pure white plot interior with ZERO background gridlines.
 *   - Crisp pure-black INWARD major + minor ticks (mirrored on top/right where applicable).
 *   - Razor-sharp 90-degree square bars (rx = 0) with crisp 1.0 px #000000 outlines.
 *   - Classic OriginPro mid-tone SCI palette (printable, colorblind-friendly, crisp with black borders & black error bars).
 *   - Classic SCI publication typography: Times New Roman (numerals, Latin, units, italic math)
 *     paired with Noto Serif CJK SC (思源宋体) in pure #000000 ink.
 *   - Borderless legend cleanly nested INSIDE the closed black frame (OriginPro standard).
 *   - Pure #000000 symmetric mean +/- SD error bars with crisp flat caps; zero AI/web gimmicks.
 *   - Exported via Headless Google Chrome (CDP) at 4x (~400-600 DPI equivalent) PNG + true vector PDF.
 */

import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(__dirname, "../..");
const RES_DIR = path.join(REPO, "results/issue10");
const FIG_DIR = path.join(RES_DIR, "figures");
fs.mkdirSync(FIG_DIR, { recursive: true });

// =============================================================================
// Authentic OriginPro SCI Palette (Mid-luminance matte fills for crisp #000000 borders & error bars)
// =============================================================================
const P = {
  gray: "#D9D9D9",      // Origin Classic Light Gray (Baseline: 无安全训练无过滤)
  red: "#E06C5A",       // Origin NPG/SCI Coral-Brick Red (无安全训练+CBF / 异常 / 真不可行)
  blue: "#3B6FA0",      // Origin IEEE/SCI Steel Blue (本文 4 步安全前瞻无过滤)
  sky: "#8AB8DC",       // Origin Soft Sky Blue (本文 4 步安全前瞻+CBF)
  sand: "#E3B878",      // Origin Muted Ochre (堆叠中间层)
  pale: "#EBEBEB",      // Origin Pale Gray (堆叠底层)
  lineRed: "#C62828",   // Origin Classic Line Red (时序主曲线)
  lineGray: "#4A4A4A",  // Origin Classic Dark Gray (时序虚线对比)
  black: "#000000",     // Pure publication ink
};

const FONT_SERIF = "'Times New Roman', 'Noto Serif CJK SC', serif";
const FONT_MATH = "'Times New Roman', 'STIXGeneral', serif";

const esc = (s) =>
  String(s)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");

function readLooseJson(p) {
  const raw = fs.readFileSync(p, "utf8").replace(/\b(NaN|-?Infinity)\b/g, "null");
  return JSON.parse(raw);
}

function wrapHtml(svgContent, width, height) {
  return `<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<style>
  @page { size: ${width}px ${height}px; margin: 0; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: ${width}px;
    height: ${height}px;
    background: #ffffff;
    overflow: hidden;
    -webkit-font-smoothing: antialiased;
    text-rendering: geometricPrecision;
  }
  svg {
    display: block;
    width: ${width}px;
    height: ${height}px;
  }
</style>
</head>
<body>${svgContent}</body>
</html>`;
}

// =============================================================================
// OriginPro Closed 4-Sided Box + Inward Major/Minor Ticks
// =============================================================================
function renderOriginFrame({
  padL,
  padT,
  plotW,
  plotH,
  yMax,
  yTicks,
  yMinorStep = null,
  mirrorRightTicks = true,
  xTickPositions = [],
  xMinorPositions = [],
  xTicksOutward = true,
  mirrorTopTicks = false,
}) {
  const x0 = padL;
  const x1 = padL + plotW;
  const y0 = padT + plotH;
  const y1 = padT;
  const yMap = (v) => y0 - (v / yMax) * plotH;
  const yTickMax = Math.max(...yTicks);

  let out = `<g stroke="${P.black}" fill="none">`;
  // Crisp 4-sided closed OriginPro box
  out += `<rect x="${x0}" y="${y1}" width="${plotW}" height="${plotH}" stroke="${P.black}" stroke-width="1.35" shape-rendering="crispEdges"/>`;

  // Y major ticks (inward on left + mirrored inward on right)
  for (const tv of yTicks) {
    if (tv < 0 || tv > yMax + 1e-9) continue;
    const yy = yMap(tv);
    out += `<line x1="${x0}" y1="${yy.toFixed(2)}" x2="${x0 + 6}" y2="${yy.toFixed(2)}" stroke-width="1.2"/>`;
    if (mirrorRightTicks) {
      out += `<line x1="${x1}" y1="${yy.toFixed(2)}" x2="${x1 - 6}" y2="${yy.toFixed(2)}" stroke-width="1.2"/>`;
    }
  }

  // Y minor ticks (inward, strictly within [0, max(yTicks)] so zero orphan ticks appear above 100%)
  if (yMinorStep && yMinorStep > 0) {
    const majorSet = new Set(yTicks.map((t) => Math.round(t * 1000)));
    for (let v = yMinorStep; v < yTickMax - 1e-9; v += yMinorStep) {
      if (majorSet.has(Math.round(v * 1000))) continue;
      const yy = yMap(v);
      out += `<line x1="${x0}" y1="${yy.toFixed(2)}" x2="${x0 + 3.5}" y2="${yy.toFixed(2)}" stroke-width="0.95"/>`;
      if (mirrorRightTicks) {
        out += `<line x1="${x1}" y1="${yy.toFixed(2)}" x2="${x1 - 3.5}" y2="${yy.toFixed(2)}" stroke-width="0.95"/>`;
      }
    }
  }

  // X major ticks (outward for categorical bar charts so ticks never poke into bars; inward on continuous X-Y plots)
  const dxSign = xTicksOutward ? 1 : -1;
  for (const xx of xTickPositions) {
    out += `<line x1="${xx.toFixed(2)}" y1="${y0}" x2="${xx.toFixed(2)}" y2="${(y0 + dxSign * 5.0).toFixed(2)}" stroke-width="1.2"/>`;
    if (mirrorTopTicks) {
      out += `<line x1="${xx.toFixed(2)}" y1="${y1}" x2="${xx.toFixed(2)}" y2="${(y1 + 5.5).toFixed(2)}" stroke-width="1.2"/>`;
    }
  }

  // X minor ticks (continuous X-Y plots)
  for (const xx of xMinorPositions) {
    out += `<line x1="${xx.toFixed(2)}" y1="${y0}" x2="${xx.toFixed(2)}" y2="${(y0 + dxSign * 3.2).toFixed(2)}" stroke-width="0.95"/>`;
    if (mirrorTopTicks) {
      out += `<line x1="${xx.toFixed(2)}" y1="${y1}" x2="${xx.toFixed(2)}" y2="${(y1 + 3.2).toFixed(2)}" stroke-width="0.95"/>`;
    }
  }
  out += `</g>`;

  // Y tick labels (pure black Times New Roman)
  out += `<g font-family="${FONT_SERIF}" font-size="12.5" fill="${P.black}">`;
  for (const tv of yTicks) {
    if (tv < 0 || tv > yMax + 1e-9) continue;
    const yy = yMap(tv);
    out += `<text x="${x0 - 8}" y="${(yy + 4.3).toFixed(2)}" text-anchor="end">${tv}</text>`;
  }
  out += `</g>`;
  return out;
}

/**
 * OriginPro In-Frame Borderless Legend (square/rectangular crisp #000000-bordered swatches)
 */
function renderInFrameLegend(items, xStart, yStart, opts = {}) {
  const {
    cols = 2,
    fontSize = 11.4,
    swW = 14,
    swH = 9.5,
    colWidths = null,
    colGap = 18,
    rowGap = 19,
    isLine = false,
  } = opts;

  const estW = (txt) => {
    let w = 0;
    for (const ch of txt) {
      w += /[\u4e00-\u9fff\uff00-\uffef]/.test(ch) ? fontSize * 1.02 : fontSize * 0.54;
    }
    return w;
  };

  const rows = [];
  for (let i = 0; i < items.length; i += cols) rows.push(items.slice(i, i + cols));

  const autoColW = Array(cols).fill(0);
  rows.forEach((row) =>
    row.forEach((it, c) => {
      const w = (isLine ? 24 : swW) + 7 + estW(it.label);
      if (w > autoColW[c]) autoColW[c] = w;
    })
  );
  const cw = colWidths || autoColW;

  let out = `<g font-family="${FONT_SERIF}" font-size="${fontSize}" fill="${P.black}">`;
  rows.forEach((row, r) => {
    let curX = xStart;
    const cy = yStart + r * rowGap;
    row.forEach((it, c) => {
      if (isLine) {
        out += `<line x1="${curX.toFixed(1)}" y1="${cy}" x2="${(curX + 22).toFixed(1)}" y2="${cy}" stroke="${it.color}" stroke-width="${it.strokeWidth || 1.7}" ${it.dash ? `stroke-dasharray="${it.dash}"` : ""}/>`;
        out += `<text x="${(curX + 28).toFixed(1)}" y="${(cy + 4.0).toFixed(1)}">${esc(it.label)}</text>`;
      } else {
        out += `<rect x="${curX.toFixed(1)}" y="${(cy - swH / 2 - 0.5).toFixed(1)}" width="${swW}" height="${swH}" fill="${it.color}" stroke="${P.black}" stroke-width="0.9" shape-rendering="crispEdges"/>`;
        out += `<text x="${(curX + swW + 7).toFixed(1)}" y="${(cy + 4.0).toFixed(1)}">${esc(it.label)}</text>`;
      }
      curX += cw[c] + colGap;
    });
  });
  out += `</g>`;
  return out;
}

function originErrorBar(cx, yLo, yHi, capHalf = 3.5) {
  return `
    <g stroke="${P.black}" stroke-width="1.05" fill="none">
      <line x1="${cx.toFixed(2)}" y1="${yLo.toFixed(2)}" x2="${cx.toFixed(2)}" y2="${yHi.toFixed(2)}"/>
      <line x1="${(cx - capHalf).toFixed(2)}" y1="${yLo.toFixed(2)}" x2="${(cx + capHalf).toFixed(2)}" y2="${yLo.toFixed(2)}"/>
      <line x1="${(cx - capHalf).toFixed(2)}" y1="${yHi.toFixed(2)}" x2="${(cx + capHalf).toFixed(2)}" y2="${yHi.toFixed(2)}"/>
    </g>`;
}

// =============================================================================
// Reusable OriginPro Grouped Bar Chart Engine
// =============================================================================
function buildOriginGroupedBar({
  width = 620,
  height = 445,
  categories,
  series,
  yMax = 128,
  yTicks = [0, 20, 40, 60, 80, 100],
  yMinorStep = 10,
  yLabel = "",
  yLabelSvg = null,
  legendCols = 2,
  legendX = null,
  legendY = null,
  legendColGap = 18,
  legendFontSize = 11.2,
  barGap = 2.5,
  groupPadFrac = 0.28,
  showValues = true,
  labelDecimals = 1,
  clipErrAt = 100,
  extraBottom = 0,
  customValueFn = null,
}) {
  const padL = 68;
  const padR = 18;
  const padT = 16;
  const padB = 46 + extraBottom;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;
  const y0 = padT + plotH;
  const yMap = (v) => y0 - (v / yMax) * plotH;

  const nCat = categories.length;
  const nSer = series.length;
  const slotW = plotW / nCat;
  const usableW = slotW * (1 - groupPadFrac);
  const barW = (usableW - barGap * (nSer - 1)) / nSer;
  const xTickPos = categories.map((_, ci) => padL + slotW * (ci + 0.5));

  let svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">`;
  svg += `<rect width="${width}" height="${height}" fill="#ffffff"/>`;

  // Bars + Error Bars + Crisp Pure-Black Values (drawn BEFORE frame so box border stays razor sharp)
  categories.forEach((cat, ci) => {
    const gCenter = xTickPos[ci];
    const gStart = gCenter - usableW / 2;

    // X-axis category label (Times New Roman + Noto Serif CJK SC, pure #000000)
    String(cat)
      .split("\n")
      .forEach((ln, li) => {
        svg += `<text x="${gCenter.toFixed(2)}" y="${(y0 + 23 + li * 16).toFixed(1)}" text-anchor="middle" font-family="${FONT_SERIF}" font-size="${li === 0 ? 12.6 : 11.6}" fill="${P.black}">${esc(ln)}</text>`;
      });

    series.forEach((s, si) => {
      const val = s.values[ci];
      const sd = s.sds ? s.sds[ci] : 0;
      const bx = gStart + si * (barW + barGap);
      const cx = bx + barW / 2;
      const by = yMap(val);
      const bh = y0 - by;

      if (bh > 0.4) {
        svg += `<rect x="${bx.toFixed(2)}" y="${by.toFixed(2)}" width="${barW.toFixed(2)}" height="${bh.toFixed(2)}" fill="${s.color}" stroke="${P.black}" stroke-width="0.95" shape-rendering="crispEdges"/>`;
      }

      let topVal = val;
      if (sd && sd > 0.15) {
        const lo = Math.max(0, val - sd);
        const hi = Math.min(clipErrAt != null ? clipErrAt : yMax, val + sd);
        svg += originErrorBar(cx, yMap(lo), yMap(hi), Math.min(3.8, barW * 0.22));
        topVal = hi;
      }

      if (showValues) {
        const ly = yMap(topVal) - (bh <= 0.4 ? 5.5 : 5.5);
        if (customValueFn) {
          svg += customValueFn({ cx, ly, val, sd, ci, si, barW });
        } else {
          const txt =
            val >= 99.95 && labelDecimals > 0
              ? "100"
              : val < 0.05
                ? (labelDecimals > 0 ? "0.0" : "0")
                : val.toFixed(labelDecimals);
          svg += `<text x="${cx.toFixed(2)}" y="${ly.toFixed(2)}" text-anchor="middle" font-family="${FONT_SERIF}" font-size="10.8" fill="${P.black}">${txt}</text>`;
        }
      }
    });
  });

  // OriginPro closed black box + inward major/minor ticks ON TOP of bar edges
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
    mirrorTopTicks: false,
  });

  // Y-axis title (pure black, bold serif)
  const yMid = padT + plotH / 2;
  if (yLabelSvg) {
    svg += `<g transform="translate(20, ${yMid.toFixed(1)}) rotate(-90)">${yLabelSvg}</g>`;
  } else {
    svg += `<text transform="translate(20, ${yMid.toFixed(1)}) rotate(-90)" text-anchor="middle" font-family="${FONT_SERIF}" font-size="13.5" font-weight="bold" fill="${P.black}">${esc(yLabel)}</text>`;
  }

  // In-frame borderless OriginPro legend
  svg += renderInFrameLegend(
    series,
    legendX != null ? legendX : padL + 16,
    legendY != null ? legendY : padT + 18,
    {
      cols: legendCols,
      fontSize: legendFontSize,
      colGap: legendColGap,
      rowGap: 19,
    }
  );

  svg += `</svg>`;
  return { svg, width, height };
}

// =============================================================================
// FIGURE 1: Nominal 2.05 kg — Unified 3 Metrics x 4 Core Arms (OriginPro SCI Style)
// =============================================================================
function makeFig1Nominal(agg) {
  const m = agg.m205;
  const arms = [
    { label: "无安全训练（无过滤，基线）", r: m.TaskOnly.none, color: P.gray },
    { label: "无安全训练 + 审计修复版 CBF", r: m.TaskOnly["CBF-Fixed"], color: P.red },
    { label: "4 步安全前瞻（本文，无过滤）", r: m.C1_Fixed.none, color: P.blue },
    { label: "4 步安全前瞻 + 审计修复版 CBF", r: m.C1_Fixed["CBF-Fixed"], color: P.sky },
  ];
  const metrics = [
    ["task_pct", "task_sd", "任务完成率"],
    ["safe_pct", "safe_sd", "物理安全率"],
    ["both_pct", "both_sd", "安全完成率"],
  ];
  return buildOriginGroupedBar({
    width: 620,
    height: 445,
    categories: metrics.map((x) => x[2]),
    series: arms.map((a) => ({
      label: a.label,
      color: a.color,
      values: metrics.map(([mk]) => a.r[mk]),
      sds: metrics.map(([, sk]) => a.r[sk]),
    })),
    yMax: 132,
    yTicks: [0, 20, 40, 60, 80, 100],
    yMinorStep: 10,
    yLabel: "回合通过率（%，3 种子 × 256 回合）",
    legendCols: 2,
    legendX: 84,
    legendY: 34,
    legendColGap: 26,
    legendFontSize: 11.4,
    barGap: 2.5,
    groupPadFrac: 0.28,
  });
}

// =============================================================================
// FIGURE 2: Heavy OOD 4.00 kg — Unified 3 Metrics x 4 Core Arms (OriginPro SCI Style)
// =============================================================================
function makeFig2Ood(agg) {
  const m = agg.m400;
  const arms = [
    { label: "无安全训练（无过滤，基线）", r: m.TaskOnly.none, color: P.gray },
    { label: "无安全训练 + 审计修复版 CBF", r: m.TaskOnly["CBF-Fixed"], color: P.red },
    { label: "4 步安全前瞻（本文，无过滤）", r: m.C1_Fixed.none, color: P.blue },
    { label: "4 步安全前瞻 + 审计修复版 CBF", r: m.C1_Fixed["CBF-Fixed"], color: P.sky },
  ];
  const metrics = [
    ["task_pct", "task_sd", "任务完成率"],
    ["safe_pct", "safe_sd", "物理安全率"],
    ["both_pct", "both_sd", "安全完成率"],
  ];
  return buildOriginGroupedBar({
    width: 620,
    height: 445,
    categories: metrics.map((x) => x[2]),
    series: arms.map((a) => ({
      label: a.label,
      color: a.color,
      values: metrics.map(([mk]) => a.r[mk]),
      sds: metrics.map(([, sk]) => a.r[sk]),
    })),
    yMax: 120,
    yTicks: [0, 20, 40, 60, 80, 100],
    yMinorStep: 10,
    yLabel: "回合通过率（%，3 种子 × 256 回合）",
    legendCols: 1,
    legendX: 356,
    legendY: 36,
    legendFontSize: 11.4,
    barGap: 2.5,
    groupPadFrac: 0.28,
  });
}

// =============================================================================
// FIGURE 3: CBF Variant Ablation on 4-Step Safe Policy (2.05 kg vs 4.00 kg)
// =============================================================================
function makeFig3CbfVariants(agg) {
  const variants = [
    { key: "none", label: "无外挂过滤（本文策略）", color: P.blue },
    { key: "C1v5-A", label: "+ 旧版刚体 CBF（修复前）", color: P.gray },
    { key: "CBF-Fixed", label: "+ 审计修复版 CBF", color: P.sky },
    { key: "CBF-Fixed+CWC", label: "+ 修复版 CBF（含足底力锥）", color: P.red },
  ];
  return buildOriginGroupedBar({
    width: 600,
    height: 440,
    categories: ["标称箱重工况\n（2.05 kg）", "重箱分布外载荷\n（4.00 kg）"],
    series: variants.map((v) => ({
      label: v.label,
      color: v.color,
      values: [agg.m205.C1_Fixed[v.key].both_pct, agg.m400.C1_Fixed[v.key].both_pct],
      sds: [agg.m205.C1_Fixed[v.key].both_sd, agg.m400.C1_Fixed[v.key].both_sd],
    })),
    yMax: 115,
    yTicks: [0, 20, 40, 60, 80, 100],
    yMinorStep: 10,
    yLabel: "安全完成率（%，3 种子 × 256 回合）",
    legendCols: 1,
    legendX: 364,
    legendY: 36,
    legendFontSize: 11.3,
    barGap: 4,
    groupPadFrac: 0.30,
    extraBottom: 15,
  });
}

// =============================================================================
// FIGURE 4: Five Physical Failure Modes Comparison (Nominal 2.05 kg)
// =============================================================================
function makeFig4FailureModes(agg) {
  const m = agg.m205;
  const fcols = [
    ["fall_pct", "机器人跌倒"],
    ["fragile_pct", "头/骨盆碰撞"],
    ["leg_pct", "下肢硬碰撞"],
    ["guard_pct", "接触力/穿模超限"],
    ["drop_pct", "箱体坠落"],
  ];
  const arms = [
    { label: "无安全训练（无过滤，基线）", r: m.TaskOnly.none, color: P.gray },
    { label: "无安全训练 + 审计修复版 CBF", r: m.TaskOnly["CBF-Fixed"], color: P.red },
    { label: "4 步安全前瞻（本文，无过滤）", r: m.C1_Fixed.none, color: P.blue },
    { label: "4 步安全前瞻 + 审计修复版 CBF", r: m.C1_Fixed["CBF-Fixed"], color: P.sky },
  ];
  return buildOriginGroupedBar({
    width: 680,
    height: 445,
    categories: fcols.map((x) => x[1]),
    series: arms.map((a) => ({
      label: a.label,
      color: a.color,
      values: fcols.map(([fk]) => a.r[fk]),
    })),
    yMax: 132,
    yTicks: [0, 20, 40, 60, 80, 100],
    yMinorStep: 10,
    yLabel: "回合违约率（%，标称 2.05 kg）",
    legendCols: 2,
    legendX: 116,
    legendY: 34,
    legendColGap: 32,
    legendFontSize: 11.4,
    barGap: 2,
    groupPadFrac: 0.24,
    labelDecimals: 1,
    customValueFn: ({ cx, ly, val }) => {
      const txt = val >= 99.95 ? "100" : val < 0.05 ? "0" : val.toFixed(1);
      return `<text x="${cx.toFixed(2)}" y="${ly.toFixed(2)}" text-anchor="middle" font-family="${FONT_SERIF}" font-size="10.0" fill="${P.black}">${txt}</text>`;
    },
  });
}

// =============================================================================
// FIGURE 5: 100% Stacked Bar Chart — Legacy Slack Offline Feasibility (OriginPro Style)
// =============================================================================
function makeFig5SlackFeasibility() {
  const width = 610;
  const height = 450;
  const padL = 68;
  const padR = 20;
  const padT = 16;
  const padB = 60;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;
  const y0 = padT + plotH;
  const yMax = 128; // Clean upper whitespace inside closed black frame for 2x2 legend
  const yMap = (v) => y0 - (v / yMax) * plotH;

  const cases = [
    "无安全训练策略\n（标称 2.05 kg）",
    "4 步安全前瞻策略\n（标称 2.05 kg）",
    "4 步安全前瞻策略\n（重箱 4.00 kg）",
  ];
  const layers = [
    { label: "旧版近似容差内", vals: [13.2, 28.8, 23.6], color: P.pale, textCol: P.black },
    { label: "可修复的伪松弛（修正权重与罚权后可行）", vals: [65.2, 44.4, 33.6], color: P.blue, textCol: "#FFFFFF", tag: "可修复伪松弛" },
    { label: "单步步长盒受限", vals: [0.4, 0.8, 5.6], color: P.sand, textCol: P.black },
    { label: "单步力矩上限内真不可行", vals: [21.2, 26.0, 37.2], color: P.red, textCol: "#FFFFFF", tag: "真不可行" },
  ];

  const slotW = plotW / cases.length;
  const barW = 78;
  const xTickPos = cases.map((_, ci) => padL + slotW * (ci + 0.5));

  let svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">`;
  svg += `<rect width="${width}" height="${height}" fill="#ffffff"/>`;

  cases.forEach((cTxt, ci) => {
    const cx = xTickPos[ci];
    const bx = cx - barW / 2;
    cTxt.split("\n").forEach((ln, li) => {
      svg += `<text x="${cx.toFixed(2)}" y="${(y0 + 23 + li * 16).toFixed(1)}" text-anchor="middle" font-family="${FONT_SERIF}" font-size="${li === 0 ? 12.2 : 11.3}" fill="${P.black}">${esc(ln)}</text>`;
    });

    let acc = 0;
    layers.forEach((ly, li) => {
      const v = ly.vals[ci];
      const top = acc + v;
      const yTop = yMap(top);
      const yBot = yMap(acc);
      const h = yBot - yTop;
      if (h > 0.3) {
        svg += `<rect x="${bx.toFixed(2)}" y="${yTop.toFixed(2)}" width="${barW}" height="${h.toFixed(2)}" fill="${ly.color}" stroke="${P.black}" stroke-width="0.95" shape-rendering="crispEdges"/>`;
      }
      const midY = (yTop + yBot) / 2;
      if (li === 0) {
        svg += `<text x="${cx.toFixed(2)}" y="${(midY + 4).toFixed(2)}" text-anchor="middle" font-family="${FONT_SERIF}" font-size="11.2" fill="${P.black}">${v.toFixed(1)}%</text>`;
      } else if (li === 1 || li === 3) {
        const prefix = li === 1 ? "+" : "";
        svg += `<text x="${cx.toFixed(2)}" y="${(midY - 3).toFixed(2)}" text-anchor="middle" font-family="${FONT_SERIF}" font-size="11.0" fill="#FFFFFF">${ly.tag}</text>`;
        svg += `<text x="${cx.toFixed(2)}" y="${(midY + 12).toFixed(2)}" text-anchor="middle" font-family="${FONT_SERIF}" font-size="11.6" font-weight="bold" fill="#FFFFFF">${prefix}${v.toFixed(1)}%</text>`;
      } else if (li === 2 && v >= 5.0) {
        svg += `<text x="${(bx + barW + 6).toFixed(2)}" y="${(midY + 3.8).toFixed(2)}" text-anchor="start" font-family="${FONT_SERIF}" font-size="10.8" fill="${P.black}">${v.toFixed(1)}%</text>`;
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
    yTicks: [0, 20, 40, 60, 80, 100],
    yMinorStep: 10,
    mirrorRightTicks: true,
    xTickPositions: xTickPos,
    mirrorTopTicks: false,
  });

  svg += `<text transform="translate(20, ${(padT + plotH / 2).toFixed(1)}) rotate(-90)" text-anchor="middle" font-family="${FONT_SERIF}" font-size="13.5" font-weight="bold" fill="${P.black}">旧版 CBF 松弛步占比（%）</text>`;

  svg += renderInFrameLegend(layers, padL + 16, padT + 19, {
    cols: 2,
    fontSize: 10.9,
    colGap: 18,
    rowGap: 19,
  });

  svg += `</svg>`;
  return { svg, width, height };
}

// =============================================================================
// FIGURE 6: Unmodeled Hand-Box Force Dynamics Prediction Mismatch (OriginPro Style)
// =============================================================================
function makeFig6DynamicsMismatch(offline) {
  const conds = offline.conditions;
  const getQdd = (reg, fam) => {
    const phys = conds[reg][fam]["C1v5-A"].physics_r0;
    const mean = (k) =>
      phys.reduce((s, p) => s + p.intervened_physics.model_qdd_err_rad_s2[k], 0) / phys.length;
    return [mean("no_contact_rms_p50"), mean("carrying_rms_p50"), mean("carrying_arm_rms_p50")];
  };
  const groups = [
    { cat: "无安全训练\n（2.05 kg）", vals: getQdd("nominal", "TaskOnly") },
    { cat: "4 步安全前瞻\n（2.05 kg）", vals: getQdd("nominal", "C1_Fixed") },
    { cat: "4 步安全前瞻\n（4.00 kg）", vals: getQdd("m4000", "C1_Fixed") },
    { cat: "多载荷前瞻\n（4.00 kg）", vals: getQdd("m4000", "C1_VarLoad") },
  ];

  const yLabelSvg = `<text text-anchor="middle" font-family="${FONT_SERIF}" font-size="13.4" font-weight="bold" fill="${P.black}">单步关节加速度 <tspan font-family="${FONT_MATH}" font-style="italic" font-size="14.5">q&#x0308;</tspan> 预测均方根误差（rad/s²）</text>`;

  return buildOriginGroupedBar({
    width: 630,
    height: 440,
    categories: groups.map((g) => g.cat),
    series: [
      { label: "无手部接触（空载运动）", color: P.gray, values: groups.map((g) => g.vals[0]) },
      { label: "抱箱阶段（全身关节）", color: P.blue, values: groups.map((g) => g.vals[1]) },
      { label: "抱箱阶段（手臂关节）", color: P.red, values: groups.map((g) => g.vals[2]) },
    ],
    yMax: 200,
    yTicks: [0, 40, 80, 120, 160, 200],
    yMinorStep: 20,
    yLabelSvg,
    legendCols: 1,
    legendX: 86,
    legendY: 36,
    legendFontSize: 11.4,
    barGap: 3,
    groupPadFrac: 0.28,
    extraBottom: 15,
    customValueFn: ({ cx, ly, val, ci, si }) => {
      if (si === 2) {
        const ratio = val / groups[ci].vals[0];
        return `
          <text x="${cx.toFixed(2)}" y="${(ly - 12).toFixed(2)}" text-anchor="middle" font-family="${FONT_SERIF}" font-size="10.8" font-weight="bold" fill="${P.black}">${val.toFixed(0)}</text>
          <text x="${cx.toFixed(2)}" y="${ly.toFixed(2)}" text-anchor="middle" font-family="${FONT_SERIF}" font-size="10.0" fill="${P.black}">(${ratio.toFixed(1)}×)</text>`;
      }
      return `<text x="${cx.toFixed(2)}" y="${ly.toFixed(2)}" text-anchor="middle" font-family="${FONT_SERIF}" font-size="10.6" fill="${P.black}">${val.toFixed(0)}</text>`;
    },
  });
}

// =============================================================================
// FIGURE 7: Guardrail Pinch Blind Spot on 4-Step Safe Policy (2.05 kg, OriginPro Style)
// =============================================================================
function makeFig7PinchBlindspot(agg) {
  const cN = agg.m205.C1_Fixed.none;
  const cF = agg.m205.C1_Fixed["CBF-Fixed"];
  const cC = agg.m205.C1_Fixed["CBF-Fixed+CWC"];
  const cats = ["头/骨盆碰撞", "下肢硬碰撞", "峰值接触力 > 200 N", "手掌/前臂穿模 > 5 mm"];
  const pick = (r) => [r.fragile_pct, r.leg_pct, r.guard_force_pct, r.guard_pen_pct];
  const vN = pick(cN);
  const vF = pick(cF);
  const vC = pick(cC);

  return buildOriginGroupedBar({
    width: 650,
    height: 435,
    categories: cats,
    series: [
      { label: "无外挂过滤（本文策略）", color: P.blue, values: vN },
      { label: "+ 审计修复版 CBF", color: P.sky, values: vF },
      { label: "+ 修复版 CBF（含足底力锥）", color: P.red, values: vC },
    ],
    yMax: 20,
    yTicks: [0, 5, 10, 15, 20],
    yMinorStep: 2.5,
    yLabel: "回合违约率（%，768 回合）",
    legendCols: 1,
    legendX: 86,
    legendY: 36,
    legendFontSize: 11.4,
    barGap: 3.5,
    groupPadFrac: 0.27,
    customValueFn: ({ cx, ly, val, ci, si }) => {
      if (ci === 3 && si > 0) {
        const mult = val / Math.max(vN[3], 1e-6);
        return `
          <text x="${cx.toFixed(2)}" y="${(ly - 12).toFixed(2)}" text-anchor="middle" font-family="${FONT_SERIF}" font-size="10.8" font-weight="bold" fill="${P.black}">${val.toFixed(1)}</text>
          <text x="${cx.toFixed(2)}" y="${ly.toFixed(2)}" text-anchor="middle" font-family="${FONT_SERIF}" font-size="10.0" fill="${P.black}">(${mult.toFixed(0)}×)</text>`;
      }
      return `<text x="${cx.toFixed(2)}" y="${ly.toFixed(2)}" text-anchor="middle" font-family="${FONT_SERIF}" font-size="10.6" fill="${P.black}">${val.toFixed(1)}</text>`;
    },
  });
}

// =============================================================================
// FIGURE 8: Closed-Loop Torque Fighting Time-Series Trace (OriginPro Classic Line Style)
// =============================================================================
function makeFig8FightTrace(traces) {
  const width = 630;
  const height = 430;
  const padL = 68;
  const padR = 18;
  const padT = 18;
  const padB = 50;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;
  const y0 = padT + plotH;

  const trF = traces.TaskOnly_s1_m205["CBF-Fixed"];
  const trV = traces.TaskOnly_s1_m205["C1v5-A"];
  const trN = traces.TaskOnly_s1_m205.none;

  const duV = trV.du_rms_Nm;
  const duF = trF.du_rms_Nm;
  const botN = trN.bottom_m;
  const xMax = 6.0;
  const yMax = 20.0;

  const xMap = (t) => padL + (t / xMax) * plotW;
  const yMap = (v) => y0 - (v / yMax) * plotH;

  const xMaj = [0, 1, 2, 3, 4, 5, 6].map(xMap);
  const xMin = [0.5, 1.5, 2.5, 3.5, 4.5, 5.5].map(xMap);

  let svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">`;
  svg += `<rect width="${width}" height="${height}" fill="#ffffff"/>`;

  // Subtle classic OriginPro shaded region for lifting/carrying phase (neutral #F3F3F3)
  const liftedIdx = [];
  for (let i = 0; i < botN.length; i++) if (botN[i] > 0.02) liftedIdx.push(i);
  if (liftedIdx.length > 0) {
    const t0 = liftedIdx[0] * 0.02;
    const t1 = liftedIdx[liftedIdx.length - 1] * 0.02;
    svg += `<rect x="${xMap(t0).toFixed(2)}" y="${padT}" width="${(xMap(t1) - xMap(t0)).toFixed(2)}" height="${plotH}" fill="#F3F3F3"/>`;
    svg += `<text x="${xMap(2.35).toFixed(2)}" y="${padT + 26}" text-anchor="middle" font-family="${FONT_SERIF}" font-size="11.2" fill="#444444">抬箱与搬运阶段</text>`;
  }

  // Curves (pure crisp OriginPro line strokes, ZERO translucent web area fill)
  const ptsV = duV.map((v, i) => `${xMap(i * 0.02).toFixed(2)},${yMap(v).toFixed(2)}`).join(" ");
  const ft = trF.fall_step;
  const endF = ft >= 0 ? Math.min(ft + 1, duF.length) : duF.length;
  const ptsF = duF.slice(0, endF).map((v, i) => `${xMap(i * 0.02).toFixed(2)},${yMap(v).toFixed(2)}`).join(" ");

  svg += `<polyline points="${ptsV}" fill="none" stroke="${P.lineGray}" stroke-width="1.35" stroke-dasharray="5,3"/>`;
  svg += `<polyline points="${ptsF}" fill="none" stroke="${P.lineRed}" stroke-width="1.6"/>`;

  // Fall vertical drop line + classic OriginPro square marker & clean arrow annotation
  if (ft >= 0) {
    const ftS = ft * 0.02;
    const fx = xMap(ftS);
    const fy = yMap(duF[ft]);
    svg += `<line x1="${fx.toFixed(2)}" y1="${padT}" x2="${fx.toFixed(2)}" y2="${y0}" stroke="${P.lineRed}" stroke-width="1.05" stroke-dasharray="3,2.5"/>`;
    svg += `<rect x="${(fx - 3.5).toFixed(2)}" y="${(fy - 3.5).toFixed(2)}" width="7" height="7" fill="${P.lineRed}" stroke="${P.black}" stroke-width="0.9"/>`;

    const ax = xMap(ftS + 0.55);
    const ay = yMap(11.0);
    svg += `<defs><marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="${P.black}"/></marker></defs>`;
    svg += `<line x1="${(ax - 5).toFixed(2)}" y1="${(ay - 1).toFixed(2)}" x2="${(fx + 6).toFixed(2)}" y2="${(fy + 1).toFixed(2)}" stroke="${P.black}" stroke-width="1.0" marker-end="url(#arr)"/>`;
    svg += `<text x="${ax.toFixed(2)}" y="${(ay - 3).toFixed(2)}" font-family="${FONT_SERIF}" font-size="11.4" font-weight="bold" fill="${P.black}">持续对抗后失稳跌倒</text>`;
    svg += `<text x="${ax.toFixed(2)}" y="${(ay + 14).toFixed(2)}" font-family="${FONT_SERIF}" font-size="11.4" fill="${P.black}">（<tspan font-family="${FONT_MATH}" font-style="italic">t</tspan> = ${ftS.toFixed(2)} s）</text>`;
  }

  // Closed 4-sided OriginPro frame with inward major + minor ticks on ALL 4 sides
  svg += renderOriginFrame({
    padL,
    padT,
    plotW,
    plotH,
    yMax,
    yTicks: [0, 4, 8, 12, 16, 20],
    yMinorStep: 2,
    mirrorRightTicks: true,
    xTickPositions: xMaj,
    xMinorPositions: xMin,
    xTicksOutward: false,
    mirrorTopTicks: true,
  });

  // X tick labels
  for (const tx of [0, 1, 2, 3, 4, 5, 6]) {
    svg += `<text x="${xMap(tx).toFixed(2)}" y="${y0 + 19}" text-anchor="middle" font-family="${FONT_SERIF}" font-size="12.5" fill="${P.black}">${tx}</text>`;
  }

  // Axis titles
  svg += `<text x="${(padL + plotW / 2).toFixed(1)}" y="${height - 10}" text-anchor="middle" font-family="${FONT_SERIF}" font-size="13.5" font-weight="bold" fill="${P.black}">回合时间 <tspan font-family="${FONT_MATH}" font-style="italic">t</tspan>（s）</text>`;
  svg += `<text transform="translate(20, ${(padT + plotH / 2).toFixed(1)}) rotate(-90)" text-anchor="middle" font-family="${FONT_SERIF}" font-size="13.4" font-weight="bold" fill="${P.black}">CBF 力矩修正幅值 ‖Δ<tspan font-family="${FONT_MATH}" font-style="italic">u</tspan>‖<tspan font-size="9.5" dy="3">rms</tspan><tspan dy="-3">（N·m）</tspan></text>`;

  // In-frame OriginPro legend inside upper-right open white region
  svg += renderInFrameLegend(
    [
      { label: "旧版 CBF（大量伪松弛）", color: P.lineGray, dash: "5,3", strokeWidth: 1.45 },
      { label: "审计修复版 CBF（严格执行）", color: P.lineRed, strokeWidth: 1.7 },
    ],
    xMap(3.55),
    padT + 26,
    { cols: 1, isLine: true, fontSize: 11.2, rowGap: 20 }
  );

  svg += `</svg>`;
  return { svg, width, height };
}

// =============================================================================
// Native Node v24 Chrome DevTools Protocol (CDP) Headless Renderer
// =============================================================================
async function launchChrome() {
  const proc = spawn(
    "google-chrome-stable",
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

async function renderFigure(cdp, stem, { svg, width, height }) {
  const html = wrapHtml(svg, width, height);
  const dataUrl = "data:text/html;charset=utf-8," + encodeURIComponent(html);

  await cdp.send("Emulation.setDeviceMetricsOverride", {
    width,
    height,
    deviceScaleFactor: 4,
    mobile: false,
  });
  await cdp.send("Page.navigate", { url: dataUrl });
  await cdp.send("Runtime.evaluate", {
    expression: "document.fonts.ready.then(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))))",
    awaitPromise: true,
  });

  const pngRes = await cdp.send("Page.captureScreenshot", {
    format: "png",
    clip: { x: 0, y: 0, width, height, scale: 1 },
  });
  fs.writeFileSync(path.join(FIG_DIR, `${stem}.png`), Buffer.from(pngRes.data, "base64"));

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
  fs.writeFileSync(path.join(FIG_DIR, `${stem}.pdf`), Buffer.from(pdfRes.data, "base64"));
}

async function main() {
  const agg = readLooseJson(path.join(RES_DIR, "tables_summary.json"));
  const formal = readLooseJson(path.join(RES_DIR, "unify256_formal_summary.json"));
  const offline = readLooseJson(path.join(RES_DIR, "offline_audit_t103f.json"));

  for (const f of fs.readdirSync(FIG_DIR)) {
    fs.unlinkSync(path.join(FIG_DIR, f));
  }

  const specs = [
    ["fig1_nominal_205kg", makeFig1Nominal(agg)],
    ["fig2_ood_400kg", makeFig2Ood(agg)],
    ["fig3_cbf_variants", makeFig3CbfVariants(agg)],
    ["fig4_failure_modes_205kg", makeFig4FailureModes(agg)],
    ["fig5_slack_feasibility", makeFig5SlackFeasibility()],
    ["fig6_dynamics_mismatch", makeFig6DynamicsMismatch(offline)],
    ["fig7_pinch_blindspot", makeFig7PinchBlindspot(agg)],
    ["fig8_fight_trace", makeFig8FightTrace(formal.traces)],
  ];

  const cdp = await launchChrome();
  try {
    for (const [stem, fig] of specs) {
      await renderFigure(cdp, stem, fig);
      console.log(`[render_figures.mjs] Rendered OriginPro-style ${stem}.{png,pdf} (${fig.width}x${fig.height} @4x)`);
    }
  } finally {
    await cdp.close();
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
