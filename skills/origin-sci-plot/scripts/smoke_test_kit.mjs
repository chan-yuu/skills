#!/usr/bin/env node
/**
 * Smoke test for all non-bar OriginPro SCI chart builders in lib/origin_svg_kit.mjs.
 * Usage: node scripts/smoke_test_kit.mjs [out_dir]
 */

import path from "node:path";
import { fileURLToPath } from "node:url";
import {
  ORIGIN_PALETTE,
  buildOriginLinePlot,
  buildOriginScatterPlot,
  buildOriginBoxPlot,
  buildOriginDualYPlot,
  launchChrome,
  renderSvgToOutputs,
} from "../lib/origin_svg_kit.mjs";

const outDir = process.argv[2] || "/tmp/origin_kit_smoke";

const cdp = await launchChrome();
try {
  // 1. Learning Curve (mean +/- SD confidence band + sparse geometric markers)
  const steps = [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20];
  const fLine = buildOriginLinePlot({
    series: [
      {
        label: "本文多步安全前瞻策略（mean ± SD）",
        x: steps,
        y: [5, 22, 46, 63, 74, 80, 84, 86, 88, 89, 90],
        sd: [2, 6, 8, 7, 6, 5, 4, 4, 3, 3, 3],
        color: ORIGIN_PALETTE.lineBlue,
        marker: "square",
        markerEvery: 2,
      },
      {
        label: "单步安全基线策略（mean ± SD）",
        x: steps,
        y: [4, 15, 28, 37, 42, 45, 47, 48, 49, 50, 50],
        sd: [2, 5, 6, 7, 6, 6, 5, 5, 5, 5, 4],
        color: ORIGIN_PALETTE.crimson,
        dash: "5,3",
        marker: "circle",
        hollow: true,
        markerEvery: 2,
      },
    ],
    xMin: 0,
    xMax: 20,
    xTicks: [0, 4, 8, 12, 16, 20],
    xMinorStep: 2,
    yMin: 0,
    yMax: 100,
    yTicks: [0, 20, 40, 60, 80, 100],
    yMinorStep: 10,
    xLabel: "环境交互步数（×10⁶）",
    yLabel: "安全完成率（%）",
    legendX: 90,
    legendY: 38,
  });
  await renderSvgToOutputs(cdp, outDir, "demo_learning_curve", fLine);

  // 2. 2D Scatter / Pareto Trade-off Plot
  const fScatter = buildOriginScatterPlot({
    groups: [
      {
        label: "无安全训练 + 各过滤器（2.05 kg）",
        color: ORIGIN_PALETTE.red,
        marker: "circle",
        connectDash: "4,3",
        points: [
          { x: 0, y: 0 },
          { x: 62.0, y: 10.5, tag: "旧版 CBF", dx: 10, dy: 6 },
          { x: 68.0, y: 27.3, tag: "修复版 CBF", dx: 10, dy: 2 },
          { x: 77.5, y: 61.7, tag: "修复版 + 足底力锥", dx: -12, dy: 2 },
        ],
      },
      {
        label: "4 步安全前瞻（4.00 kg）",
        color: ORIGIN_PALETTE.lineBlue,
        marker: "square",
        hollow: true,
        points: [
          { x: 0, y: 0.8 },
          { x: 31.7, y: 13.9, tag: "4 步 + 修复版", dx: -10, dy: -16 },
          { x: 45.5, y: 32.7, tag: "4 步 + 力锥", dx: -10, dy: -16 },
        ],
      },
    ],
    xMin: -3,
    xMax: 100,
    xTicks: [0, 20, 40, 60, 80, 100],
    xMinorStep: 10,
    yMin: -4,
    yMax: 100,
    yTicks: [0, 20, 40, 60, 80, 100],
    yMinorStep: 10,
    xLabel: "过滤器干预步率（%）",
    yLabel: "机器人闭环跌倒率（%）",
    legendX: 88,
    legendY: 38,
  });
  await renderSvgToOutputs(cdp, outDir, "demo_scatter_pareto", fScatter);

  // 3. Box + Jitter Distribution Plot
  const fBox = buildOriginBoxPlot({
    groups: [
      { label: "无外挂过滤", color: ORIGIN_PALETTE.blue, samples: [1.1, 1.4, 1.6, 1.8, 2.0, 2.1, 2.3, 2.6, 2.9, 3.1, 3.4] },
      { label: "+ 旧版 CBF", color: ORIGIN_PALETTE.gray, samples: [2.2, 2.8, 3.1, 3.5, 3.8, 4.1, 4.5, 4.9, 5.2, 5.7, 6.1] },
      { label: "+ 修复版 CBF", color: ORIGIN_PALETTE.sky, samples: [3.2, 3.7, 4.1, 4.4, 4.8, 5.1, 5.4, 5.9, 6.3, 6.8, 7.4] },
      { label: "+ 含足底力锥", color: ORIGIN_PALETTE.red, samples: [3.5, 4.2, 4.6, 5.0, 5.3, 5.7, 6.2, 6.6, 7.1, 7.6, 8.1] },
    ],
    yMin: 0,
    yMax: 10,
    yTicks: [0, 2, 4, 6, 8, 10],
    yMinorStep: 1,
    yLabel: "左手掌峰值穿模深度（mm）",
  });
  await renderSvgToOutputs(cdp, outDir, "demo_boxplot_jitter", fBox);

  // 4. Dual-Y Linked Plot
  const loads = [1.5, 2.0, 2.5, 3.0, 3.5, 4.0];
  const fDual = buildOriginDualYPlot({
    xMin: 1.2,
    xMax: 4.3,
    xTicks: [1.5, 2.0, 2.5, 3.0, 3.5, 4.0],
    xMinorStep: 0.25,
    xLabel: "箱体载荷质量（kg）",
    left: {
      label: "安全完成率（左轴）",
      yLabel: "安全完成率（%）",
      x: loads,
      y: [88, 83.2, 74, 61, 45, 31.8],
      yMin: 0,
      yMax: 100,
      yTicks: [0, 20, 40, 60, 80, 100],
      yMinorStep: 10,
      color: "#000000",
      marker: "square",
    },
    right: {
      label: "峰值接触力（右轴）",
      yLabel: "峰值接触力（N）",
      x: loads,
      y: [110, 138, 165, 195, 232, 278],
      yMin: 0,
      yMax: 320,
      yTicks: [0, 80, 160, 240, 320],
      yMinorStep: 40,
      color: ORIGIN_PALETTE.crimson,
      marker: "circle",
      dash: "5,3",
    },
    legendX: 225,
    legendY: 38,
  });
  await renderSvgToOutputs(cdp, outDir, "demo_dual_y", fDual);

  console.log("[smoke_test_kit] Rendered 4 non-bar OriginPro demo charts to", outDir);
} finally {
  await cdp.close();
}
