#!/usr/bin/env node
/**
 * Minimal 3-click animated PPTX demo verifying lib/pptx_anim_kit.js end-to-end.
 * Usage: node demo_minimal_pptx.js [out.pptx]
 */

const path = require("path");
const { SlideCanvas, writeAnimatedPptx } = require(path.join(__dirname, "..", "lib", "pptx_anim_kit.js"));

function buildDemoSlide(pptx) {
  const slide = pptx.addSlide();
  slide.background = { color: "FFFFFF" };
  const c = new SlideCanvas(slide, pptx, 1200, 620, "demo");

  // Click 0 (Static): Header + 3 stage zones + Legend
  c.addLabel("示范架构：三段式科研框架（原生 3 击动画）", 20, 10, 820, 42, { fontSize: 15.0, color: "0F172A" });
  c.addLabel("draw.io + 动画 PPTX 同源示范", 840, 16, 340, 32, { fontSize: 9.0, color: "475569", align: "right" });
  c.addRect(20, 60, 1160, 2.5, { fill: "CBD5E1" });
  c.addZone("(a) 感知输入", 20, 78, 340, 450, { fill: "FAFAFC", stroke: "94A3B8", titleColor: "0F172A", fontSize: 11.0 });
  c.addZone("(b) 核心训练", 400, 78, 390, 450, { fill: "FAFAFC", stroke: "94A3B8", titleColor: "0F172A", fontSize: 11.0 });
  c.addZone("(c) 在线部署", 830, 78, 350, 450, { fill: "F2FBF9", stroke: "3D9991", titleColor: "0F4C45", fontSize: 11.0 });
  c.addRoundBox(20, 546, 1160, 56, { fill: "F8FAFC", line: "CBD5E1", lineW: 1.1, rectRadius: 0.08 });
  c.addIcon("flame", 38, 561, 24);
  c.addLabel("可训练", 68, 559, 80, 30, { fontSize: 9.0 });
  c.addIcon("snowflake", 162, 561, 24);
  c.addLabel("冻结", 192, 559, 64, 30, { fontSize: 9.0 });

  // Click 1: Input -> World Model
  c.addModuleCard({
    x: 44, y: 160, w: 292, h: 110, fill: "CCFBF1", stroke: "0F766E",
    title: "传感器与仿真输入", sub: "低维状态 + 物理参数", leftIcon: "camera", sl: 50, sr: 8,
  }, { step: 1, delay: 0, dur: 300 });
  const t1 = c.drawOrthoArrow([[336, 215], [424, 215]], { color: "1E293B" }, { step: 1, delay: 220, segDur: 160 });
  c.addModuleCard({
    x: 424, y: 160, w: 342, h: 110, fill: "BFDBFE", stroke: "1D4ED8",
    title: "可微世界模型 f<sub>ω</sub>", sub: "多步预测 + 梯度反传",
    leftIcon: "world", statusIcon: "flame", stacked: true, sl: 50, sr: 26,
  }, { step: 1, delay: t1 - 30, dur: 320 });

  // Click 2: Export -> Frozen Policy
  const t2 = c.drawOrthoArrow([[766, 215], [854, 215]], { color: "2563EB", dashed: true }, { step: 2, delay: 0, segDur: 160 });
  c.addModuleCard({
    x: 854, y: 160, w: 302, h: 110, fill: "99F6E4", stroke: "0F766E",
    title: "冻结策略 π<sub>stu</sub>", sub: "50 Hz 轻量纯前向",
    leftIcon: "cpu", statusIcon: "snowflake", sl: 50, sr: 26,
  }, { step: 2, delay: t2 - 30, dur: 320 });

  // Click 3: Hard Guardrail
  const t3 = c.drawOrthoArrow([[1005, 270], [1005, 340]], { color: "1E293B" }, { step: 3, delay: 0, segDur: 150 });
  c.addModuleCard({
    x: 854, y: 340, w: 302, h: 110, fill: "FEE2E2", stroke: "DC2626",
    title: "纯本体硬护栏 Π<sub>prop</sub>", sub: "确定性限幅兜底", leftIcon: "shield", sl: 50, sr: 8,
  }, { step: 3, delay: t3 - 30, dur: 320 });
  c.addBadge("改①", 1090, 348, 56, 26, { fill: "FFEDD5", line: "EA580C", color: "9A3412", fontSize: 8.2 }, { step: 3, delay: t3 + 80, dur: 220 });

  slide.addNotes([
    "• [初始画面] 展示三段空框架。",
    "• [第 1 击] 感知输入进入可微世界模型。",
    "• [第 2 击] 导出冻结策略至部署端。",
    "• [第 3 击] 末端纯本体硬护栏安全兜底。",
  ].join("\n"));
  return c.animItems;
}

const outPath = process.argv[2] || "/tmp/demo_minimal.pptx";
writeAnimatedPptx(outPath, [buildDemoSlide], { title: "Animated Framework Demo" }).catch((err) => {
  console.error(err);
  process.exit(1);
});
