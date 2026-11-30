#!/usr/bin/env node
/**
 * Generate native, 100% editable, step-by-step ANIMATED PowerPoint (.pptx) diagrams
 * for Issue #8 Route A and Route B using pptxgenjs + spec-compliant OOXML <p:timing> injection.
 *
 * Outputs (untracked prototypes in safemimic_ws_issue8/results/issue8/):
 *   1. route_ab_frameworks_animated.pptx  (2 slides: Slide 1 = Route A [9 clicks], Slide 2 = Route B [10 clicks])
 *   2. route_a_framework_proto.pptx       (1 slide: Route A animated)
 *   3. route_b_framework_proto.pptx       (1 slide: Route B animated)
 *
 * Every slide includes:
 *   - 1:1 visual parity with v8 Microsoft YaHei draw.io figures + pure-vector SVG icons
 *   - Native PowerPoint OOXML <p:timing> animations (Fade for cards/labels, Directional Wipe along wire flow)
 *   - Synchronized click-by-click Speaker Notes for presenter guidance
 */

const fs = require("fs");
const path = require("path");
const PptxGenJS = require("/home/cyun/.cache/paper-talk-deck/node_modules/pptxgenjs");
const JSZip = require("/home/cyun/.cache/paper-talk-deck/node_modules/jszip");

const TABLER_DIR = "/home/cyun/.gemini/config/skills/drawio-diagram-builder/assets/icons/tabler/outline";
const OUT_DIR = "/home/cyun/Desktop/my_project/w4/safemimic_ws_issue8/artifacts/issue8";
const FONT = "Microsoft YaHei";
// Global readability boost (+15% across all titles, cards, tiles, edge labels & legends)
const FONT_SCALE = 1.15;
const FS = (pt) => +(pt * FONT_SCALE).toFixed(1);

// ============================================================================
// Pure-Vector SVG Icon Library (shared across Route A & Route B)
// ============================================================================
function loadTabler(name, stroke, fill = "none", sw = "2") {
  let raw = fs.readFileSync(path.join(TABLER_DIR, `${name}.svg`), "utf8");
  if (raw.includes("<!--")) raw = raw.split("-->")[1].trim();
  raw = raw.replace(/stroke="currentColor"/g, `stroke="${stroke}"`);
  raw = raw.replace(/stroke-width="2"/g, `stroke-width="${sw}"`);
  if (fill !== "none") raw = raw.replace('fill="none"', `fill="${fill}"`);
  return raw.replace(/\s+/g, " ").trim();
}

function buildIcons() {
  const svgs = {
    snowflake:
      '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="#2563EB" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
      '<line x1="12" y1="2" x2="12" y2="22"/>' +
      '<line x1="3.34" y1="7" x2="20.66" y2="17"/>' +
      '<line x1="20.66" y1="7" x2="3.34" y2="17"/>' +
      '<polyline points="9.5,4.5 12,7 14.5,4.5"/>' +
      '<polyline points="9.5,19.5 12,17 14.5,19.5"/>' +
      '<polyline points="4.3,10.5 7.5,9.5 6.8,6.2"/>' +
      '<polyline points="19.7,13.5 16.5,14.5 17.2,17.8"/>' +
      '<polyline points="17.2,6.2 16.5,9.5 19.7,10.5"/>' +
      '<polyline points="6.8,17.8 7.5,14.5 4.3,13.5"/>' +
      '<circle cx="12" cy="12" r="2.2" fill="#DBEAFE" stroke="#2563EB" stroke-width="1.6"/>' +
      "</svg>",
    flame:
      '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24">' +
      '<path d="M12.5 2C12.5 2 18 6.5 18 12.2C18 16.8 15.2 20.5 11.8 20.5C8.2 20.5 5.5 17.4 5.5 13.4C5.5 10.6 7.1 8.1 8.5 6.8C8.3 8.5 9.1 9.6 10.1 9.8C9.6 7.2 10.8 4.1 12.5 2Z" fill="#F97316" stroke="#C2410C" stroke-width="1.4" stroke-linejoin="round"/>' +
      '<path d="M12.2 10.2C12.2 10.2 14.8 12.6 14.8 15.4C14.8 17.6 13.5 19.2 11.8 19.2C10.1 19.2 8.9 17.8 8.9 15.9C8.9 14.3 9.9 12.8 10.7 12.1C10.7 13.1 11.3 13.6 11.8 13.6C11.6 12.3 11.8 11.1 12.2 10.2Z" fill="#FDE047"/>' +
      "</svg>",
    teacher:
      '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="#1D4ED8" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">' +
      '<polygon points="12,3 2,8.5 12,14 22,8.5" fill="#DBEAFE" stroke="#1D4ED8"/>' +
      '<path d="M6 10.8V16.2C6 18 8.7 19.5 12 19.5C15.3 19.5 18 18 18 16.2V10.8" fill="#EFF6FF"/>' +
      '<line x1="21" y1="9" x2="21" y2="15.5" stroke="#D97706" stroke-width="2"/>' +
      '<circle cx="21" cy="16.5" r="1.3" fill="#D97706" stroke="none"/>' +
      "</svg>",
    humanoid_box:
      '<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 36 36" fill="none" stroke-linecap="round" stroke-linejoin="round">' +
      '<rect x="7.5" y="3" width="8" height="6.5" rx="2.5" fill="#E2E8F0" stroke="#1E293B" stroke-width="1.6"/>' +
      '<rect x="11" y="5" width="3.8" height="2.2" rx="1" fill="#38BDF8" stroke="none"/>' +
      '<rect x="7" y="11" width="9" height="10.5" rx="2" fill="#CBD5E1" stroke="#1E293B" stroke-width="1.6"/>' +
      '<path d="M9.5 21.5L8 32.5M13.5 21.5L15.5 32.5" stroke="#1E293B" stroke-width="2.2"/>' +
      '<line x1="6.5" y1="33" x2="10.2" y2="33" stroke="#1E293B" stroke-width="2"/>' +
      '<line x1="14" y1="33" x2="18" y2="33" stroke="#1E293B" stroke-width="2"/>' +
      '<path d="M16 13.5L21 15.5" stroke="#1E293B" stroke-width="2"/>' +
      '<path d="M16 17.5L21 19" stroke="#1E293B" stroke-width="2"/>' +
      '<polygon points="21,12.5 27.5,9.5 34,12.5 27.5,15.5" fill="#FDE68A" stroke="#B45309" stroke-width="1.4"/>' +
      '<polygon points="21,12.5 27.5,15.5 27.5,23 21,20" fill="#F59E0B" stroke="#B45309" stroke-width="1.4"/>' +
      '<polygon points="34,12.5 27.5,15.5 27.5,23 34,20" fill="#FBBF24" stroke="#B45309" stroke-width="1.4"/>' +
      "</svg>",
    gauge:
      '<svg xmlns="http://www.w3.org/2000/svg" width="72" height="62" viewBox="0 0 28 24" fill="none" stroke-linecap="round" stroke-linejoin="round">' +
      '<path d="M4 19 A10 10 0 0 1 10 10" stroke="#16A34A" stroke-width="3.2"/>' +
      '<path d="M10.5 9.8 A10 10 0 0 1 17.5 9.8" stroke="#EAB308" stroke-width="3.2"/>' +
      '<path d="M18 10 A10 10 0 0 1 24 19" stroke="#DC2626" stroke-width="3.2"/>' +
      '<line x1="14" y1="19" x2="20" y2="12.5" stroke="#1E293B" stroke-width="2.2"/>' +
      '<circle cx="14" cy="19" r="2.3" fill="#1E293B"/>' +
      "</svg>",
    stopgrad:
      '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24" fill="none">' +
      '<circle cx="12" cy="12" r="10" fill="#FEE2E2" stroke="#DC2626" stroke-width="1.8"/>' +
      '<line x1="9.3" y1="7" x2="9.3" y2="17" stroke="#DC2626" stroke-width="2.4" stroke-linecap="round"/>' +
      '<line x1="14.7" y1="7" x2="14.7" y2="17" stroke="#DC2626" stroke-width="2.4" stroke-linecap="round"/>' +
      "</svg>",
    eye:
      '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24" fill="none" stroke-linecap="round" stroke-linejoin="round">' +
      '<path d="M2 12C4.6 7.5 8 5.5 12 5.5C16 5.5 19.4 7.5 22 12C19.4 16.5 16 18.5 12 18.5C8 18.5 4.6 16.5 2 12Z" fill="#DBEAFE" stroke="#1D4ED8" stroke-width="1.9"/>' +
      '<circle cx="12" cy="12" r="3.2" fill="#1D4ED8"/>' +
      '<circle cx="13" cy="11" r="1" fill="#FFFFFF"/>' +
      "</svg>",
    alert:
      '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24" fill="none" stroke-linecap="round" stroke-linejoin="round">' +
      '<path d="M12 3L21.5 19.5H2.5L12 3Z" fill="#FEF3C7" stroke="#B45309" stroke-width="1.9"/>' +
      '<line x1="12" y1="9.2" x2="12" y2="14.2" stroke="#B45309" stroke-width="2.2"/>' +
      '<circle cx="12" cy="17" r="1.2" fill="#B45309"/>' +
      "</svg>",
    ban_wm:
      '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24" fill="none" stroke-linecap="round" stroke-linejoin="round">' +
      '<circle cx="12" cy="12" r="8.5" fill="#F1F5F9" stroke="#64748B" stroke-width="1.6"/>' +
      '<path d="M4.2 9.5h15.6M4.2 14.5h15.6" stroke="#94A3B8" stroke-width="1.3"/>' +
      '<ellipse cx="12" cy="12" rx="3.8" ry="8.5" stroke="#94A3B8" stroke-width="1.3"/>' +
      '<line x1="4" y1="4" x2="20" y2="20" stroke="#DC2626" stroke-width="2.4"/>' +
      "</svg>",
    shield: loadTabler("shield-check", "#C53030", "#FEE2E2", "2"),
    camera: loadTabler("camera", "#0F766E", "#CCFBF1", "1.9"),
    world: loadTabler("world", "#1D4ED8", "#DBEAFE", "1.8"),
    eye_off: loadTabler("eye-off", "#B91C1C", "none", "2"),
    scale: loadTabler("scale", "#1D4ED8", "none", "1.9"),
    cpu: loadTabler("cpu", "#0F766E", "#CCFBF1", "1.8"),
    check: loadTabler("circle-check", "#15803D", "#DCFCE7", "1.9"),
    stack: loadTabler("stack", "#0F766E", "#CCFBF1", "1.8"),
    refresh: loadTabler("refresh", "#0F766E", "none", "2.1"),
  };
  const out = {};
  for (const [k, svg] of Object.entries(svgs)) {
    out[k] = "image/svg+xml;base64," + Buffer.from(svg, "utf8").toString("base64");
  }
  return out;
}

const ICONS = buildIcons();

// ============================================================================
// Rich Markup Parser (<b>, <sub>, <sup>, \n)
// ============================================================================
function parseMarkup(str, baseOpts = {}) {
  const runs = [];
  let bold = !!baseOpts.bold;
  let sub = false;
  let sup = false;
  const tokens = str.split(/(<\/?(?:b|sub|sup)>|\n)/g);
  for (const tok of tokens) {
    if (!tok) continue;
    if (tok === "<b>") { bold = true; continue; }
    if (tok === "</b>") { bold = !!baseOpts.bold; continue; }
    if (tok === "<sub>") { sub = true; continue; }
    if (tok === "</sub>") { sub = false; continue; }
    if (tok === "<sup>") { sup = true; continue; }
    if (tok === "</sup>") { sup = false; continue; }
    if (tok === "\n") {
      if (runs.length > 0) runs[runs.length - 1].options.breakLine = true;
      continue;
    }
    const opts = {
      fontFace: FONT,
      fontSize: FS(baseOpts.fontSize || 10),
      color: baseOpts.color || "0F172A",
      bold: true,
    };
    if (sub) opts.subscript = true;
    if (sup) opts.superscript = true;
    runs.push({ text: tok, options: opts });
  }
  return runs;
}

function twoTierRuns(titleMarkup, subMarkup, titlePt = 10.5, subPt = 9.0) {
  const r1 = parseMarkup(titleMarkup, { fontSize: titlePt, bold: true, color: "0F172A" });
  if (r1.length > 0) r1[r1.length - 1].options.breakLine = true;
  const r2 = parseMarkup(subMarkup, { fontSize: subPt, bold: false, color: "334155" });
  return [...r1, ...r2];
}

// ============================================================================
// Slide Canvas + Animation Tag Recorder
// ============================================================================
class SlideCanvas {
  constructor(slide, pptx, designW, designH, slidePrefix) {
    this.slide = slide;
    this.pptx = pptx;
    this.designW = designW;
    this.designH = designH;
    this.slidePrefix = slidePrefix;

    const SLIDE_W = 13.333;
    const SLIDE_H = 7.5;
    const PAD_X = 0.14;
    const PAD_Y = 0.08;
    this.PAD_X = PAD_X;
    this.PAD_Y = PAD_Y;
    this.SX = (SLIDE_W - 2 * PAD_X) / designW;
    this.SY = (SLIDE_H - 2 * PAD_Y) / designH;
    this.S_MIN = Math.min(this.SX, this.SY);

    this._seq = 0;
    this.animItems = []; // { name, step, delay, effect, dur }
  }

  X(px) { return +(this.PAD_X + px * this.SX).toFixed(4); }
  Y(py) { return +(this.PAD_Y + py * this.SY).toFixed(4); }
  W(pw) { return +(pw * this.SX).toFixed(4); }
  H(ph) { return +(ph * this.SY).toFixed(4); }

  _tag(anim) {
    const name = `${this.slidePrefix}_el_${++this._seq}`;
    if (anim && anim.step != null) {
      this.animItems.push({
        name,
        step: anim.step,
        delay: Math.max(0, Math.round(anim.delay || 0)),
        effect: anim.effect || "fade",
        dur: Math.round(anim.dur || 320),
      });
    }
    return name;
  }

  addIcon(iconName, x, y, wPx, hPx = null, anim = null) {
    const w = +(wPx * this.S_MIN).toFixed(4);
    const h = +((hPx != null ? hPx : wPx) * this.S_MIN).toFixed(4);
    this.slide.addImage({
      data: ICONS[iconName],
      x: this.X(x),
      y: this.Y(y),
      w,
      h,
      objectName: this._tag(anim),
    });
  }

  addRect(x, y, w, h, { fill, line = null, lineW = 1.0 } = {}, anim = null) {
    this.slide.addShape(this.pptx.ShapeType.rect, {
      x: this.X(x),
      y: this.Y(y),
      w: this.W(w),
      h: this.H(h),
      fill: { color: fill },
      line: line ? { color: line, width: lineW } : { type: "none" },
      objectName: this._tag(anim),
    });
  }

  addRoundBox(x, y, w, h, { fill, line, lineW = 1.4, dash, rectRadius = 0.08, transparency = 0 }, anim = null) {
    this.slide.addShape(this.pptx.ShapeType.roundRect, {
      x: this.X(x),
      y: this.Y(y),
      w: this.W(w),
      h: this.H(h),
      rectRadius,
      fill: { color: fill, transparency },
      line: line ? { color: line, width: lineW, dashType: dash || "solid" } : { type: "none" },
      objectName: this._tag(anim),
    });
  }

  addCircleOp(symbol, x, y, sizePx, fontSize = 11.5, anim = null) {
    const d = +(sizePx * this.S_MIN).toFixed(4);
    this.slide.addShape(this.pptx.ShapeType.ellipse, {
      x: this.X(x),
      y: this.Y(y),
      w: d,
      h: d,
      fill: { color: "FFFFFF" },
      line: { color: "1E293B", width: 1.5 },
      objectName: this._tag(anim),
    });
    this.slide.addText(parseMarkup(symbol, { fontSize, bold: true, color: "0F172A" }), {
      x: this.X(x),
      y: this.Y(y),
      w: d,
      h: d,
      align: "center",
      valign: "middle",
      margin: 0,
      objectName: this._tag(anim),
    });
  }

  addInvertedTrapezoidCard({ x, y, w, h, fill, stroke, lineW = 1.5, title, sub, titlePt = 10.0, subPt = 8.6, statusIcon = null, statusSize = 22 }, anim = null) {
    // Empty flipped trapezoid + separate upright text so text NEVER flips upside down
    this.slide.addShape(this.pptx.ShapeType.trapezoid, {
      x: this.X(x),
      y: this.Y(y),
      w: this.W(w),
      h: this.H(h),
      flipV: true,
      fill: { color: fill },
      line: { color: stroke, width: lineW },
      objectName: this._tag(anim),
    });
    this.slide.addText(twoTierRuns(title, sub, titlePt, subPt), {
      x: this.X(x + 8),
      y: this.Y(y + 2),
      w: this.W(w - 16),
      h: this.H(h - 4),
      align: "center",
      valign: "middle",
      margin: 0,
      paraSpaceAfter: 1,
      objectName: this._tag(anim),
    });
    if (statusIcon) {
      this.addIcon(statusIcon, x + w - statusSize - 11, y + 6, statusSize, statusSize, anim);
    }
  }

  addZone(title, x, y, w, h, { fill, stroke, titleColor, fontSize = 11.2 }, anim = null) {
    this.addRoundBox(x, y, w, h, {
      fill,
      line: stroke,
      lineW: 1.3,
      dash: "dash",
      rectRadius: 0.03,
    }, anim);
    this.slide.addText(parseMarkup(title, { fontSize, bold: true, color: titleColor }), {
      x: this.X(x + 10),
      y: this.Y(y + 5),
      w: this.W(w - 14),
      h: this.H(36),
      valign: "top",
      margin: 0,
      objectName: this._tag(anim),
    });
  }

  addModuleCard({
    x, y, w, h, fill, stroke, lineW = 1.5,
    title, sub, titlePt = 10.2, subPt = 8.7,
    leftIcon = null, iconSize = 32, iconW = null, iconH = null,
    topIcon = null, topIconSize = 30, topIconY = 10,
    statusIcon = null, statusIcons = null, statusSize = 23,
    stacked = false, stackFill = "DBEAFE",
    sl = 52, sr = 24, st = 2, sb = 2, align = "left",
  }, anim = null) {
    if (stacked) {
      this.addRoundBox(x + 16, y - 10, w - 32, h, { fill: stackFill, line: stroke, lineW: 0.9, rectRadius: 0.08, transparency: 35 }, anim);
      this.addRoundBox(x + 8, y - 5, w - 16, h, { fill: stackFill, line: stroke, lineW: 1.0, rectRadius: 0.08, transparency: 12 }, anim);
    }
    this.addRoundBox(x, y, w, h, { fill, line: stroke, lineW, rectRadius: 0.08 }, anim);

    if (leftIcon) {
      const iw = iconW || iconSize;
      const ih = iconH || iconSize;
      const iy = y + (h - ih) / 2;
      this.addIcon(leftIcon, x + 9, iy, iw, ih, anim);
    }
    if (topIcon) {
      const ix = x + (w - topIconSize) / 2;
      this.addIcon(topIcon, ix, y + topIconY, topIconSize, topIconSize, anim);
    }
    const sIcons = statusIcons || (statusIcon ? [statusIcon] : []);
    sIcons.forEach((ic, idx) => {
      // Right-to-left placement for multiple top-right status icons (e.g. [teacher, flame])
      const offsetFromRight = (sIcons.length - 1 - idx) * (statusSize + 4) + statusSize + 6;
      this.addIcon(ic, x + w - offsetFromRight, y + 6, statusSize, statusSize, anim);
    });

    this.slide.addText(twoTierRuns(title, sub, titlePt, subPt), {
      x: this.X(x + sl),
      y: this.Y(y + st),
      w: this.W(w - sl - sr),
      h: this.H(h - st - sb),
      align,
      valign: "middle",
      margin: 0,
      paraSpaceAfter: 1,
      objectName: this._tag(anim),
    });
  }

  addLabel(markup, x, y, w, h, { fontSize = 8.8, bold = true, color = "1E293B", align = "left", bg = null } = {}, anim = null) {
    const opts = {
      x: this.X(x),
      y: this.Y(y),
      w: this.W(w),
      h: this.H(h),
      align,
      valign: "middle",
      margin: 0,
      objectName: this._tag(anim),
    };
    if (bg) opts.fill = { color: bg };
    this.slide.addText(parseMarkup(markup, { fontSize, bold, color }), opts);
  }

  /**
   * Draw an orthogonal polyline arrow and animate each segment sequentially along its travel direction.
   * Returns total end delay (ms) so callers can trigger the target card right when the arrow lands.
   */
  drawOrthoArrow(ptsPx, { color = "1E293B", width = 1.5, dashed = false } = {}, anim = null) {
    let curDelay = anim ? (anim.delay || 0) : 0;
    const segDur = anim && anim.segDur ? anim.segDur : 150;

    for (let i = 0; i < ptsPx.length - 1; i++) {
      const [x1, y1] = ptsPx[i];
      const [x2, y2] = ptsPx[i + 1];
      const isLast = i === ptsPx.length - 2;
      const dx = x2 - x1;
      const dy = y2 - y1;
      if (Math.abs(dx) < 0.5 && Math.abs(dy) < 0.5) continue;

      const lineOpts = {
        color,
        width,
        dashType: dashed ? "dash" : "solid",
      };
      if (isLast) lineOpts.endArrowType = "triangle";

      let dirEffect;
      let opts;
      if (Math.abs(dy) <= Math.abs(dx)) {
        dirEffect = dx >= 0 ? "wipe_r" : "wipe_l";
        opts = {
          x: this.X(Math.min(x1, x2)),
          y: this.Y(y1),
          w: this.W(Math.abs(dx)),
          h: 0,
          flipH: dx < 0,
          line: lineOpts,
        };
      } else {
        dirEffect = dy >= 0 ? "wipe_d" : "wipe_u";
        opts = {
          x: this.X(x1),
          y: this.Y(Math.min(y1, y2)),
          w: 0,
          h: this.H(Math.abs(dy)),
          flipV: dy < 0,
          line: lineOpts,
        };
      }

      const len = Math.hypot(dx, dy);
      const thisDur = Math.max(90, Math.min(240, Math.round(segDur * Math.max(0.7, Math.min(1.5, len / 140)))));
      const segAnim = anim && anim.step != null
        ? { step: anim.step, delay: curDelay, effect: anim.forceFade ? "fade" : dirEffect, dur: thisDur }
        : null;
      opts.objectName = this._tag(segAnim);
      this.slide.addShape(this.pptx.ShapeType.line, opts);

      // Slight overlap between consecutive segments makes corner turns feel continuous and fluid
      curDelay += Math.max(60, thisDur - 25);
    }
    return curDelay;
  }
}

// ============================================================================
// OOXML <p:timing> Compiler (Verified against PowerPoint + LibreOffice Impress)
// ============================================================================
const EFFECT_PRESETS = {
  fade:   { presetID: 10, subtype: 0, filter: "fade" },
  wipe_r: { presetID: 22, subtype: 8, filter: "wipe(left)" },   // Left -> Right (→)
  wipe_d: { presetID: 22, subtype: 1, filter: "wipe(up)" },     // Top -> Bottom (↓)
  wipe_l: { presetID: 22, subtype: 2, filter: "wipe(right)" },  // Right -> Left (←)
  wipe_u: { presetID: 22, subtype: 4, filter: "wipe(down)" },   // Bottom -> Top (↑)
};

function buildTimingXml(slideXml, animItems) {
  if (!animItems || animItems.length === 0) return "";

  // Map every objectName in slideXml to its exact shape spid
  const nameToSpid = new Map();
  const re = /<p:cNvPr\b[^>]*\bid="(\d+)"[^>]*\bname="([^"]*)"[^>]*>/g;
  let m;
  while ((m = re.exec(slideXml)) !== null) {
    nameToSpid.set(m[2], m[1]);
  }

  // Group items by click step
  const byStep = new Map();
  const seenSpids = new Set();
  for (const item of animItems) {
    const spid = nameToSpid.get(item.name);
    if (!spid) {
      throw new Error(`Animation target not found in slide XML: ${item.name}`);
    }
    if (seenSpids.has(spid)) {
      throw new Error(`Duplicate animation spid=${spid} for ${item.name}`);
    }
    seenSpids.add(spid);
    if (!byStep.has(item.step)) byStep.set(item.step, []);
    byStep.get(item.step).push({ ...item, spid });
  }

  const steps = [...byStep.keys()].sort((a, b) => a - b);
  let nextId = 3; // 1 = tmRoot, 2 = mainSeq
  const clickPars = [];
  const bldEntries = [];

  for (const stepNum of steps) {
    const items = byStep.get(stepNum).sort((a, b) => a.delay - b.delay);
    const outerId = nextId++;
    const innerId = nextId++;
    const effectPars = [];

    items.forEach((it, idx) => {
      const preset = EFFECT_PRESETS[it.effect] || EFFECT_PRESETS.fade;
      const nodeType = idx === 0 ? "clickEffect" : "withEffect";
      const parId = nextId++;
      const setId = nextId++;
      const effId = nextId++;

      effectPars.push(
        `<p:par><p:cTn id="${parId}" presetID="${preset.presetID}" presetClass="entr" presetSubtype="${preset.subtype}" fill="hold" grpId="0" nodeType="${nodeType}">` +
        `<p:stCondLst><p:cond delay="${it.delay}"/></p:stCondLst>` +
        `<p:childTnLst>` +
        `<p:set><p:cBhvr><p:cTn id="${setId}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>` +
        `<p:tgtEl><p:spTgt spid="${it.spid}"/></p:tgtEl>` +
        `<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>` +
        `<p:to><p:strVal val="visible"/></p:to></p:set>` +
        `<p:animEffect transition="in" filter="${preset.filter}"><p:cBhvr><p:cTn id="${effId}" dur="${it.dur}"/>` +
        `<p:tgtEl><p:spTgt spid="${it.spid}"/></p:tgtEl></p:cBhvr></p:animEffect>` +
        `</p:childTnLst></p:cTn></p:par>`
      );
      bldEntries.push(`<p:bldP spid="${it.spid}" grpId="0"/>`);
    });

    clickPars.push(
      `<p:par><p:cTn id="${outerId}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst>` +
      `<p:childTnLst><p:par><p:cTn id="${innerId}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst>` +
      `<p:childTnLst>${effectPars.join("")}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>`
    );
  }

  return (
    `<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>` +
    `<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>` +
    clickPars.join("") +
    `</p:childTnLst></p:cTn>` +
    `<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>` +
    `<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>` +
    `</p:seq></p:childTnLst></p:cTn></p:par></p:tnLst>` +
    `<p:bldLst>${bldEntries.join("")}</p:bldLst></p:timing>`
  );
}

// ============================================================================
// Slide 1: Route A (9-Click Causal Choreography)
// ============================================================================
function buildRouteASlide(pptx) {
  const slide = pptx.addSlide();
  slide.background = { color: "FFFFFF" };
  const c = new SlideCanvas(slide, pptx, 1800, 1060, "ra");

  // ---- Static Frame (Click 0: global mental map without cognitive overload) ----
  c.addLabel("路线 A：训练期特权可微世界模型安全内化框架（50 Hz 部署）", 20, 10, 1340, 42, {
    fontSize: 15.5, bold: true, color: "0F172A",
  });
  c.addLabel("Unitree G1 · 仿真内化 → 真机轻量化", 1360, 16, 420, 32, {
    fontSize: 9.5, bold: false, color: "475569", align: "right",
  });
  c.addRect(20, 60, 1760, 2.5, { fill: "CBD5E1" });

  c.addZone("(a) 仿真与解耦感知", 20, 76, 416, 892, {
    fill: "FAFAFC", stroke: "94A3B8", titleColor: "0F172A", fontSize: 11.5,
  });
  c.addZone("(b) 训练期安全内化（共享可微世界模型 + 可选 A1 / A2）", 476, 76, 870, 892, {
    fill: "FAFAFC", stroke: "94A3B8", titleColor: "0F172A", fontSize: 11.5,
  });
  c.addZone("(c) 50 Hz 真机部署", 1388, 76, 392, 892, {
    fill: "F2FBF9", stroke: "3D9991", titleColor: "0F4C45", fontSize: 11.5,
  });

  // Static bottom legend bar
  c.addRoundBox(20, 986, 1760, 58, { fill: "F8FAFC", line: "CBD5E1", lineW: 1.1, rectRadius: 0.08 });
  const legItemsA = [
    ["snowflake", "冻结", 54],
    ["flame", "可训练", 78],
    ["teacher", "教师", 54],
    ["eye", "特权", 54],
    ["eye_off", "遮挡", 54],
    ["shield", "硬护栏", 78],
    ["stopgrad", "止梯", 54],
    ["humanoid_box", "G1搬箱", 96],
  ];
  let lx = 30;
  for (const [ic, txt, tw] of legItemsA) {
    c.addIcon(ic, lx, 1002, 26);
    c.addLabel(txt, lx + 29, 1000, tw, 30, { fontSize: 9.0, bold: true, color: "0F172A" });
    lx += 29 + tw + 11;
  }
  c.addRect(lx + 2, 999, 1.5, 32, { fill: "CBD5E1" });
  lx += 14;
  c.drawOrthoArrow([[lx, 1015], [lx + 38, 1015]], { color: "1E293B", width: 1.7 });
  c.addLabel("前向流", lx + 44, 1000, 82, 30, { fontSize: 9.0, bold: true });
  lx += 136;
  c.drawOrthoArrow([[lx, 1015], [lx + 38, 1015]], { color: "DC2626", width: 1.7, dashed: true });
  c.addLabel("反向梯度", lx + 44, 1000, 98, 30, { fontSize: 9.0, bold: true });
  lx += 154;
  c.drawOrthoArrow([[lx, 1015], [lx + 38, 1015]], { color: "2563EB", width: 1.7, dashed: true });
  c.addLabel("蒸馏/导出", lx + 44, 1000, 112, 30, { fontSize: 9.0, bold: true });

  // ---- CLICK 1: Panel (a) Simulation -> Privileged Info & Real Input ----
  c.addModuleCard({
    x: 54, y: 134, w: 366, h: 102,
    fill: "F1F5F9", stroke: "334155", lineW: 1.5,
    title: "域随机化人—箱仿真",
    sub: "G1(29-DoF) + 自由箱体",
    leftIcon: "humanoid_box", iconSize: 44, sl: 66, sr: 10,
  }, { step: 1, delay: 0, effect: "fade", dur: 320 });

  const t1a = c.drawOrthoArrow([[237, 236], [237, 266]], { color: "1E293B" }, { step: 1, delay: 220, segDur: 140 });
  c.addModuleCard({
    x: 54, y: 266, w: 366, h: 106,
    fill: "DBEAFE", stroke: "2563EB", lineW: 1.4,
    title: "特权信息 (s<sub>t</sub><sup>full</sup>, e<sub>t</sub><sup>priv</sup>)",
    sub: "箱姿/速度、质量/μ、余量 h",
    leftIcon: "eye", iconSize: 32, sl: 56, sr: 10,
  }, { step: 1, delay: t1a - 40, effect: "fade", dur: 320 });

  const t1b = c.drawOrthoArrow([[54, 185], [36, 185], [36, 457], [54, 457]], { color: "1E293B" }, { step: 1, delay: 460, segDur: 130 });
  c.addModuleCard({
    x: 54, y: 404, w: 366, h: 106,
    fill: "CCFBF1", stroke: "0F766E", lineW: 1.4,
    title: "真机实际输入 o<sub>t</sub><sup>real</sup>",
    sub: "10步本体 + 任务 g<sub>t</sub> + 粗视觉",
    leftIcon: "stack", iconSize: 32, sl: 56, sr: 10,
  }, { step: 1, delay: t1b - 40, effect: "fade", dur: 320 });

  // ---- CLICK 2: Decoupled Coarse-Vision Channel Card ----
  c.addRoundBox(54, 540, 366, 400, { fill: "FFFFFF", line: "CBD5E1", lineW: 1.1, rectRadius: 0.04 }, { step: 2, delay: 0, dur: 280 });
  c.addIcon("camera", 66, 556, 30, 30, { step: 2, delay: 0, dur: 280 });
  c.addLabel("解耦粗视觉接口 o<sub>t</sub><sup>vis</sup>", 104, 556, 300, 32, { fontSize: 10.0, bold: true, color: "0F172A" }, { step: 2, delay: 0, dur: 280 });

  ["t₀", "t₁", "t₂", "t₃"].forEach((t, i) => {
    c.addLabel(t, 142 + i * 40, 602, 32, 24, { fontSize: 9.0, bold: true, align: "center" }, { step: 2, delay: 160, dur: 220 });
  });

  // Row 1: No camera cascade
  c.addLabel("无相机", 64, 636, 72, 32, { fontSize: 9.5, bold: true, color: "0F172A" }, { step: 2, delay: 220, dur: 240 });
  for (let i = 0; i < 4; i++) {
    const d = 280 + i * 75;
    c.addRoundBox(142 + i * 40, 636, 32, 32, {
      fill: i === 0 ? "5EEAD4" : "E2E8F0",
      line: i === 0 ? "0F766E" : "94A3B8",
      lineW: 1.1,
      rectRadius: 0.045,
    }, { step: 2, delay: d, dur: 200 });
    c.addLabel(i === 0 ? "1" : "0", 142 + i * 40, 636, 32, 32, { fontSize: 9.2, bold: true, align: "center" }, { step: 2, delay: d, dur: 200 });
  }
  c.addIcon("eye_off", 306, 640, 24, 24, { step: 2, delay: 580, dur: 220 });
  c.addLabel("盲操", 334, 636, 76, 32, { fontSize: 9.5, bold: true, color: "0F172A" }, { step: 2, delay: 580, dur: 220 });

  // Row 2: Head camera cascade
  c.addLabel("头相机", 64, 692, 72, 32, { fontSize: 9.5, bold: true, color: "0F172A" }, { step: 2, delay: 680, dur: 240 });
  for (let i = 0; i < 4; i++) {
    const d = 740 + i * 75;
    c.addRoundBox(142 + i * 40, 692, 32, 32, {
      fill: i < 2 ? "99F6E4" : "E2E8F0",
      line: i < 2 ? "0F766E" : "94A3B8",
      lineW: 1.1,
      rectRadius: 0.045,
    }, { step: 2, delay: d, dur: 200 });
    c.addLabel(i < 2 ? "1" : "0", 142 + i * 40, 692, 32, 32, { fontSize: 9.2, bold: true, align: "center" }, { step: 2, delay: d, dur: 200 });
  }
  c.addIcon("eye_off", 306, 696, 24, 24, { step: 2, delay: 1040, dur: 220 });
  c.addLabel("遮挡", 334, 692, 76, 32, { fontSize: 9.5, bold: true, color: "0F172A" }, { step: 2, delay: 1040, dur: 220 });

  // Mini-legend + footnote
  c.addRoundBox(68, 752, 20, 20, { fill: "5EEAD4", line: "0F766E", lineW: 1.0, rectRadius: 0.03 }, { step: 2, delay: 1120, dur: 240 });
  c.addLabel("有效(m=1)", 94, 748, 120, 28, { fontSize: 9.0, bold: false, color: "334155" }, { step: 2, delay: 1120, dur: 240 });
  c.addRoundBox(220, 752, 20, 20, { fill: "E2E8F0", line: "94A3B8", lineW: 1.0, rectRadius: 0.03 }, { step: 2, delay: 1120, dur: 240 });
  c.addLabel("遮挡/本体接管", 246, 748, 166, 28, { fontSize: 9.0, bold: false, color: "334155" }, { step: 2, delay: 1120, dur: 240 });
  c.addLabel("不接触原始 RGB 像素；\n加装头相机前后结构零改动。", 66, 804, 342, 108, {
    fontSize: 9.2, bold: false, color: "334155",
  }, { step: 2, delay: 1200, dur: 260 });

  // ---- CLICK 3: Privileged Differentiable World Model -> Dual Critic ----
  const t3a = c.drawOrthoArrow([[420, 303], [448, 303], [448, 194], [506, 194]], { color: "1E293B" }, { step: 3, delay: 0, segDur: 130 });
  c.addModuleCard({
    x: 506, y: 142, w: 366, h: 104,
    fill: "BFDBFE", stroke: "1D4ED8", lineW: 1.6,
    title: "特权可微世界模型 f<sub>ω</sub>",
    sub: "(s<sup>full</sup>, a<sub>t</sub>, ξ<sub>phys</sub>) → ŝ<sub>t+1</sub><sup>full</sup>",
    leftIcon: "world", iconSize: 34, statusIcon: "flame", statusSize: 25,
    stacked: true, sl: 56, sr: 32,
  }, { step: 3, delay: t3a - 50, dur: 340 });

  const t3b = c.drawOrthoArrow([[872, 194], [938, 194]], { color: "1E293B" }, { step: 3, delay: t3a + 200, segDur: 150 });
  c.addLabel("ŝ<sub>1:32</sub>", 876, 160, 58, 28, { fontSize: 9.0, bold: true, align: "center", bg: "FAFAFC" }, { step: 3, delay: t3a + 220, dur: 220 });
  c.addModuleCard({
    x: 938, y: 142, w: 378, h: 104,
    fill: "DBEAFE", stroke: "2563EB", lineW: 1.5,
    title: "特权双头评价器 (V<sup>r</sup>, V<sup>c</sup>)",
    sub: "防撞屏障 h<sub>i</sub> + 捕获点 h<sub>cp</sub>",
    leftIcon: "scale", iconSize: 34, statusIcon: "flame", statusSize: 25,
    sl: 56, sr: 32,
  }, { step: 3, delay: t3b - 40, dur: 340 });

  // ---- CLICK 4: Fast-Slow Decoupled Horizon BPTT (Wave Cascade!) ----
  c.addRoundBox(506, 270, 810, 158, { fill: "FFFFFF", line: "CBD5E1", lineW: 1.1, rectRadius: 0.05 }, { step: 4, delay: 0, dur: 260 });
  c.addLabel("<b>快慢视野解耦反传</b>（32 步任务连传 vs. 每 4 步安全止梯）", 518, 278, 790, 32, {
    fontSize: 9.3, bold: false, color: "334155",
  }, { step: 4, delay: 0, dur: 260 });

  c.addLabel("任务 H=32", 516, 322, 114, 36, { fontSize: 9.2, bold: true, color: "0F172A" }, { step: 4, delay: 180, dur: 220 });
  for (let i = 0; i < 8; i++) {
    const bx = 630 + i * 62;
    const d = 220 + i * 55;
    c.addRoundBox(bx, 322, 58, 36, { fill: "BFDBFE", line: "2563EB", lineW: 1.1, rectRadius: 0.045 }, { step: 4, delay: d, effect: "wipe_r", dur: 180 });
    c.addLabel(`${4 * i + 1}-${4 * i + 4}`, bx, 322, 58, 36, { fontSize: 8.6, bold: true, align: "center" }, { step: 4, delay: d + 40, dur: 180 });
  }
  c.addLabel("+ V<sup>r</sup>(ŝ<sub>32</sub>)", 1130, 322, 180, 36, { fontSize: 9.2, bold: true, color: "0F172A" }, { step: 4, delay: 680, dur: 240 });

  c.addLabel("安全 k=4", 516, 376, 114, 36, { fontSize: 9.2, bold: true, color: "0F172A" }, { step: 4, delay: 780, dur: 220 });
  for (let i = 0; i < 8; i++) {
    const bx = 630 + i * 62;
    const d = 820 + i * 60;
    c.addRoundBox(bx, 376, 46, 36, { fill: "FEE2E2", line: "DC2626", lineW: 1.1, rectRadius: 0.045 }, { step: 4, delay: d, effect: "wipe_r", dur: 170 });
    c.addLabel(`块${i + 1}`, bx, 376, 46, 36, { fontSize: 8.6, bold: true, color: "7F1D1D", align: "center" }, { step: 4, delay: d + 30, dur: 170 });
    if (i < 7) c.addIcon("stopgrad", bx + 47, 386, 15, 15, { step: 4, delay: d + 70, dur: 180 });
  }
  c.addLabel("每4步止梯 sg(κ)", 1130, 376, 182, 36, { fontSize: 9.1, bold: true, color: "0F172A" }, { step: 4, delay: 1320, dur: 240 });

  // ---- CLICK 5: Sub-Route A1 (Single-Stage End-to-End + Privileged Estimator) ----
  c.addZone("子路线 A1：单阶段端到端", 506, 460, 382, 430, {
    fill: "F5F3FF", stroke: "8B7CC8", titleColor: "4C1D95", fontSize: 10.2,
  }, { step: 5, delay: 0, dur: 260 });

  const t5a = c.drawOrthoArrow([[420, 349], [460, 349], [460, 539], [527, 539]], { color: "2563EB", dashed: true, width: 1.4 }, { step: 5, delay: 120, segDur: 120 });
  const t5b = c.drawOrthoArrow([[420, 452], [446, 452], [446, 577], [536, 577]], { color: "1E293B" }, { step: 5, delay: 150, segDur: 120 });
  const t5Est = Math.max(t5a, t5b) - 40;

  c.addInvertedTrapezoidCard({
    x: 522, y: 514, w: 350, h: 88,
    fill: "EDE9FE", stroke: "6D28D9", lineW: 1.5,
    title: "轻量特权估计头 E<sub>φ</sub>",
    sub: "o<sub>t</sub><sup>real</sup> → ê<sub>t</sub> (箱姿/重/余量)",
    statusIcon: "flame", statusSize: 23,
  }, { step: 5, delay: t5Est, dur: 300 });

  const t5c = c.drawOrthoArrow([[697, 602], [697, 622]], { color: "1E293B" }, { step: 5, delay: t5Est + 200, segDur: 100 });
  c.drawOrthoArrow([[420, 489], [446, 489], [446, 639], [680, 639]], { color: "1E293B" }, { step: 5, delay: t5Est + 120, segDur: 110 });
  c.addCircleOp("⊕", 680, 622, 34, 11.5, { step: 5, delay: t5c + 60, dur: 240 });
  c.addLabel("ê<sub>t</sub>", 720, 625, 38, 28, { fontSize: 9.0, bold: true }, { step: 5, delay: t5c + 60, dur: 240 });

  const t5d = c.drawOrthoArrow([[697, 656], [697, 680]], { color: "1E293B" }, { step: 5, delay: t5c + 200, segDur: 100 });
  c.addModuleCard({
    x: 522, y: 680, w: 350, h: 106,
    fill: "99F6E4", stroke: "0F766E", lineW: 1.6,
    title: "盲学生策略 π<sub>stu</sub>",
    sub: "(o<sub>t</sub><sup>real</sup>, ê<sub>t</sub>) → a<sub>t</sub> (直收梯度)",
    titlePt: 10.2, subPt: 8.6,
    leftIcon: "cpu", iconSize: 30, statusIcon: "flame", statusSize: 24,
    sl: 52, sr: 28,
  }, { step: 5, delay: t5d - 30, dur: 300 });

  // Red backprop gradient arrow into A1 student
  c.drawOrthoArrow([[506, 227], [490, 227], [490, 717], [522, 717]], { color: "DC2626", dashed: true }, { step: 5, delay: t5d + 160, segDur: 140 });
  c.addLabel("∇J", 494, 430, 40, 26, { fontSize: 9.0, bold: true, color: "DC2626", bg: "FAFAFC" }, { step: 5, delay: t5d + 280, dur: 220 });
  c.addLabel("无师—生信息差；想象期经 M<sub>obs</sub> 对齐实机观测。", 522, 796, 350, 84, {
    fontSize: 8.8, bold: false, color: "334155",
  }, { step: 5, delay: t5d + 260, dur: 260 });

  // ---- CLICK 6: Sub-Route A2 (Two-Stage Teacher-Student Distillation) ----
  c.addZone("子路线 A2：两阶段蒸馏", 934, 460, 382, 430, {
    fill: "FFFBEB", stroke: "D99B26", titleColor: "92400E", fontSize: 10.2,
  }, { step: 6, delay: 0, dur: 260 });

  const t6a = c.drawOrthoArrow([[1316, 227], [1332, 227], [1332, 560], [1300, 560]], { color: "DC2626", dashed: true }, { step: 6, delay: 120, segDur: 130 });
  c.addLabel("∇J", 1280, 430, 42, 26, { fontSize: 9.0, bold: true, color: "DC2626", align: "right", bg: "FAFAFC" }, { step: 6, delay: 240, dur: 220 });

  c.addModuleCard({
    x: 950, y: 514, w: 350, h: 92,
    fill: "DBEAFE", stroke: "2563EB", lineW: 1.5,
    title: "阶段 1：特权教师 π<sub>teach</sub>",
    sub: "(o<sup>prop</sup>, e<sup>priv</sup>, g<sub>t</sub>) → a<sup>teach</sup>",
    titlePt: 10.0, subPt: 8.6,
    leftIcon: "teacher", iconSize: 32, statusIcon: "flame", statusSize: 23,
    sl: 54, sr: 28,
  }, { step: 6, delay: t6a - 40, dur: 300 });

  const t6b = c.drawOrthoArrow([[1125, 606], [1125, 680]], { color: "2563EB", dashed: true }, { step: 6, delay: t6a + 220, segDur: 160 });
  c.addLabel("DAgger 蒸馏", 1134, 628, 158, 28, { fontSize: 9.0, bold: true, color: "1D4ED8" }, { step: 6, delay: t6a + 260, dur: 220 });

  c.addModuleCard({
    x: 950, y: 680, w: 350, h: 106,
    fill: "99F6E4", stroke: "0F766E", lineW: 1.6,
    title: "阶段 2：真机学生 π<sub>stu</sub>",
    sub: "o<sub>t</sub><sup>real</sup> → a<sub>t</sub> (DAgger 微调)",
    titlePt: 10.2, subPt: 8.6,
    leftIcon: "cpu", iconSize: 30, statusIcon: "flame", statusSize: 24,
    sl: 52, sr: 28,
  }, { step: 6, delay: t6b - 30, dur: 300 });

  c.addLabel("易定位特权上界与盲操掉点；规避虚拟传感误差。", 950, 796, 350, 84, {
    fontSize: 8.8, bold: false, color: "334155",
  }, { step: 6, delay: t6b + 160, dur: 260 });

  // ---- CLICK 7: Freeze & Export θ* + Strip World Model Banner ----
  c.addLabel("任选 A1 或 A2 训练 → 冻结导出学生参数 θ* 至 50 Hz 真机", 510, 924, 800, 32, {
    fontSize: 9.5, bold: true, color: "334155", align: "center",
  }, { step: 7, delay: 0, dur: 280 });

  const t7a = c.drawOrthoArrow([[1300, 733], [1362, 733], [1362, 418], [1408, 418]], { color: "2563EB", dashed: true }, { step: 7, delay: 160, segDur: 130 });
  c.drawOrthoArrow([[872, 756], [910, 756], [910, 906], [1374, 906], [1374, 448], [1408, 448]], { color: "2563EB", dashed: true }, { step: 7, delay: 160, segDur: 110 });
  c.addLabel("导出\nθ*", 1348, 308, 38, 46, { fontSize: 8.8, bold: true, color: "1D4ED8", align: "center", bg: "FFFFFF" }, { step: 7, delay: 420, dur: 240 });

  // Red "No WM / No CBF-QP" Pill Badge
  c.addRoundBox(1408, 132, 352, 48, { fill: "FEF2F2", line: "DC2626", lineW: 1.4, rectRadius: 0.24 }, { step: 7, delay: t7a, dur: 320 });
  c.addIcon("ban_wm", 1418, 143, 25, 25, { step: 7, delay: t7a, dur: 320 });
  c.addLabel("剥离世界模型 · 无在线 CBF-QP", 1448, 134, 308, 44, { fontSize: 8.5, bold: true, color: "991B1B" }, { step: 7, delay: t7a, dur: 320 });

  // ---- CLICK 8: Real-Robot 50 Hz Sensing -> Frozen Student Policy ----
  c.addModuleCard({
    x: 1408, y: 212, w: 352, h: 104,
    fill: "CCFBF1", stroke: "0F766E", lineW: 1.4,
    title: "G1 真机传感 (50 Hz)",
    sub: "10 步本体 + 粗视觉 o<sup>vis</sup>",
    titlePt: 10.2, subPt: 8.8,
    leftIcon: "camera", iconSize: 32, sl: 54, sr: 10,
  }, { step: 8, delay: 0, dur: 300 });

  const t8a = c.drawOrthoArrow([[1584, 316], [1584, 370]], { color: "1E293B" }, { step: 8, delay: 220, segDur: 150 });
  c.addLabel("o<sub>t</sub><sup>real</sup>", 1594, 328, 70, 28, { fontSize: 9.0, bold: true }, { step: 8, delay: 240, dur: 220 });

  c.addModuleCard({
    x: 1408, y: 370, w: 352, h: 114,
    fill: "99F6E4", stroke: "0F766E", lineW: 1.6,
    title: "学生策略 π<sub>stu</sub> (~1-2 ms)",
    sub: "(A1 含 E<sub>φ</sub>) 安全约束已内化",
    titlePt: 10.2, subPt: 8.8,
    leftIcon: "cpu", iconSize: 32, statusIcon: "snowflake", statusSize: 26,
    sl: 56, sr: 36,
  }, { step: 8, delay: t8a - 30, dur: 320 });

  // ---- CLICK 9: Pure-Proprio Guardrail -> Unitree G1 Joint PD ----
  const t9a = c.drawOrthoArrow([[1584, 484], [1584, 542]], { color: "1E293B" }, { step: 9, delay: 0, segDur: 150 });
  c.addLabel("策略动作 a<sub>t</sub>", 1594, 498, 120, 28, { fontSize: 9.0, bold: true }, { step: 9, delay: 30, dur: 220 });

  c.addModuleCard({
    x: 1408, y: 542, w: 352, h: 114,
    fill: "FEE2E2", stroke: "DC2626", lineW: 1.5,
    title: "纯本体硬护栏 Π<sub>prop</sub>",
    sub: "关节/力矩限幅、自碰撞急停",
    titlePt: 10.2, subPt: 8.8,
    leftIcon: "shield", iconSize: 34, sl: 58, sr: 10,
  }, { step: 9, delay: t9a - 30, dur: 300 });

  const t9b = c.drawOrthoArrow([[1584, 656], [1584, 718]], { color: "1E293B" }, { step: 9, delay: t9a + 240, segDur: 150 });
  c.addLabel("安全动作 a<sub>t</sub><sup>safe</sup>", 1594, 672, 138, 28, { fontSize: 9.0, bold: true }, { step: 9, delay: t9a + 260, dur: 220 });

  c.addModuleCard({
    x: 1408, y: 718, w: 352, h: 146,
    fill: "F1F5F9", stroke: "334155", lineW: 1.6,
    title: "Unitree G1 关节 PD",
    sub: "50Hz · q<sup>des</sup>=q<sup>default</sup>+α<sub>a</sub>⊙a<sup>safe</sup>\n原地搬箱 / 1.44 m 搬运",
    titlePt: 10.2, subPt: 8.6,
    leftIcon: "humanoid_box", iconSize: 50, sl: 70, sr: 8,
  }, { step: 9, delay: t9b - 30, dur: 340 });

  // Synchronized Presenter Speaker Notes
  slide.addNotes([
    "【路线 A · 9 击逐层演示讲稿（按演讲节奏逐击播放）】",
    "",
    "• [初始画面] 先展示三大阶段空框架：左侧造仿真与传感、中间训安全内化、右侧 50 Hz 真机部署，先帮听众建立整体心智地图。",
    "• [第 1 击] 域随机化仿真与信号分流：讲清训练期同时产出两类信号——上帝视角的特权信息（箱姿/速度、质量/摩擦、安全余量）与真机 50 Hz 实际可得输入（10 步本体 + 名义任务 + 粗视觉）。",
    "• [第 2 击] 解耦粗视觉接口 o_t^vis：对比无相机（仅起始名义值 + 盲操）与头相机（走近可见、贴胸遮挡后由 IMU 旋转保持与本体接管），强调不碰原始 RGB 像素、硬件升级网络结构零改动。",
    "• [第 3 击] 共享特权训练底座：引入特权可微世界模型 f_ω（输入全状态、动作与物理参数 ξ_phys）和特权双头评价器 (V^r, V^c)（防撞屏障 h_i + 带载捕获点 h_cp）。",
    "• [第 4 击] 核心机理——快慢视野解耦反传：上方任务回报走完整 32 步连传，下方多接触安全代价每 4 步止梯截断（sg(κ)），直击接触切换梯度爆炸与单步掉箱两难。",
    "• [第 5 击] 子路线 A1（单阶段端到端）：策略全程只吃真机输入，经轻量倒梯形估计头 E_φ 补盲后直接接收世界模型反向梯度 ∇J，零师—生信息差。",
    "• [第 6 击] 子路线 A2（两阶段蒸馏）：先训特权教师摸清性能上界，再通过 DAgger 蒸馏给真机学生，方便与 A1 同底座量化对比信息差与虚拟传感误差。",
    "• [第 7 击] 跨区冻结导出 θ*：关键转折——训练完成后直接剥离世界模型与评价器，无在线 CBF-QP，仅导出轻量化冻结权重 θ*。",
    "• [第 8 击] 50 Hz 真机感知与策略推理：真机每 20 ms 读入本体与粗视觉，1–2 ms 完成已内化安全约束的纯前向策略推理。",
    "• [第 9 击] 纯本体硬护栏 Π_prop 与 G1 关节 PD 执行：零学习参数确定性限幅兜底，输出安全动作驱动 Unitree G1 完成原地搬箱与 1.44 m 搬运。",
  ].join("\n"));

  return c.animItems;
}

// ============================================================================
// Slide 2: Route B (10-Click Causal Choreography)
// ============================================================================
function buildRouteBSlide(pptx) {
  const slide = pptx.addSlide();
  slide.background = { color: "FFFFFF" };
  const c = new SlideCanvas(slide, pptx, 1900, 1120, "rb");

  // ---- Static Frame (Click 0) ----
  c.addLabel("路线 B：Teacher-Student 双世界模型框架（50 Hz 闭环，含 B1 / B2）", 20, 10, 1420, 42, {
    fontSize: 15.2, bold: true, color: "0F172A",
  });
  c.addLabel("Unitree G1 · 预测—校正闭环与漂移熔断", 1440, 16, 440, 32, {
    fontSize: 9.2, bold: false, color: "475569", align: "right",
  });
  c.addRect(20, 60, 1860, 2.5, { fill: "CBD5E1" });

  c.addZone("(a) 阶段 1：特权教师模型与策略", 20, 76, 396, 952, {
    fill: "FAFAFC", stroke: "94A3B8", titleColor: "0F172A", fontSize: 10.1,
  });
  c.addZone("(b) 阶段 2：学生模型蒸馏与双路策略", 468, 76, 556, 952, {
    fill: "FAFAFC", stroke: "94A3B8", titleColor: "0F172A", fontSize: 10.1,
  });
  c.addZone("(c) 50 Hz 真机闭环部署（可选 B1 仅用途 1 vs. B2 用途 1 + 2）", 1078, 76, 802, 952, {
    fill: "F2FBF9", stroke: "3D9991", titleColor: "0F4C45", fontSize: 10.1,
  });

  // Static bottom legend bar
  c.addRoundBox(20, 1046, 1860, 58, { fill: "F8FAFC", line: "CBD5E1", lineW: 1.1, rectRadius: 0.08 });
  const legItemsB = [
    ["snowflake", "冻结", 50, 25],
    ["flame", "可训练", 74, 25],
    ["teacher", "教师", 50, 25],
    ["world", "世界模型", 94, 25],
    ["refresh", "锚定", 50, 25],
    ["gauge", "残差自检", 94, 27],
    ["shield", "硬护栏", 74, 25],
    ["stopgrad", "止梯", 50, 25],
  ];
  let lx = 26;
  for (const [ic, txt, tw, iw] of legItemsB) {
    c.addIcon(ic, lx, 1062, iw, 25);
    c.addLabel(txt, lx + iw + 4, 1060, tw, 30, { fontSize: 8.6, bold: true, color: "0F172A" });
    lx += iw + 4 + tw + 9;
  }
  c.addRect(lx + 2, 1059, 1.5, 32, { fill: "CBD5E1" });
  lx += 14;
  c.drawOrthoArrow([[lx, 1075], [lx + 36, 1075]], { color: "1E293B", width: 1.7 });
  c.addLabel("前向/闭环", lx + 42, 1060, 114, 30, { fontSize: 8.6, bold: true });
  lx += 168;
  c.drawOrthoArrow([[lx, 1075], [lx + 36, 1075]], { color: "2563EB", width: 1.7, dashed: true });
  c.addLabel("蒸馏/导出", lx + 42, 1060, 114, 30, { fontSize: 8.6, bold: true });
  lx += 168;
  c.drawOrthoArrow([[lx, 1075], [lx + 36, 1075]], { color: "DC2626", width: 1.7, dashed: true });
  c.addLabel("梯度/门控", lx + 42, 1060, 114, 30, { fontSize: 8.6, bold: true });

  // ---- CLICK 1: Stage 1 Sim -> Privileged Teacher WM -> Physics Latent Tokens ----
  c.addModuleCard({
    x: 40, y: 134, w: 356, h: 102,
    fill: "F1F5F9", stroke: "334155", lineW: 1.5,
    title: "域随机化仿真与观测",
    sub: "特权 (s<sup>full</sup>, e<sup>priv</sup>) | o<sup>real</sup>",
    titlePt: 9.8, subPt: 8.4,
    leftIcon: "humanoid_box", iconSize: 44, sl: 62, sr: 8,
  }, { step: 1, delay: 0, dur: 300 });

  const b1a = c.drawOrthoArrow([[218, 236], [218, 276]], { color: "1E293B" }, { step: 1, delay: 200, segDur: 130 });
  c.addModuleCard({
    x: 40, y: 276, w: 356, h: 106,
    fill: "BFDBFE", stroke: "1D4ED8", lineW: 1.6,
    title: "特权教师模型 f<sub>teach</sub>",
    sub: "(s<sup>full</sup>, a<sub>t</sub>, ξ<sub>phys</sub>) → ŝ, z<sup>teach</sup>",
    titlePt: 9.8, subPt: 8.4,
    leftIcon: "world", iconSize: 32, statusIcons: ["teacher", "flame"], statusSize: 22,
    stacked: true, sl: 50, sr: 46,
  }, { step: 1, delay: b1a - 40, dur: 320 });

  const b1b = c.drawOrthoArrow([[218, 382], [218, 418]], { color: "1E293B" }, { step: 1, delay: b1a + 220, segDur: 130 });
  c.addRoundBox(40, 418, 356, 108, { fill: "FFFFFF", line: "CBD5E1", lineW: 1.1, rectRadius: 0.05 }, { step: 1, delay: b1b - 30, dur: 260 });
  c.addIcon("eye", 50, 429, 24, 24, { step: 1, delay: b1b - 30, dur: 260 });
  c.addLabel("教师隐态 z<sub>t</sub><sup>teach</sup> (物理潜空间)", 80, 426, 308, 30, { fontSize: 9.0, bold: true, color: "0F172A" }, { step: 1, delay: b1b - 30, dur: 260 });

  const zSlots = [
    ["箱位姿", "DBEAFE", "2563EB"],
    ["箱速度", "DBEAFE", "2563EB"],
    ["重/μ", "EDE9FE", "6D28D9"],
    ["余量", "FEE2E2", "DC2626"],
  ];
  zSlots.forEach(([slot, fc, sc], i) => {
    const d = b1b + 120 + i * 75;
    c.addRoundBox(50 + i * 85, 468, 78, 44, { fill: fc, line: sc, lineW: 1.1, rectRadius: 0.045 }, { step: 1, delay: d, effect: "wipe_r", dur: 180 });
    c.addLabel(slot, 50 + i * 85, 468, 78, 44, { fontSize: 8.6, bold: true, align: "center" }, { step: 1, delay: d + 30, dur: 180 });
  });

  // ---- CLICK 2: Stage 1 Dual Critic -> Privileged Teacher Policy ----
  const b2a = c.drawOrthoArrow([[218, 526], [218, 566]], { color: "1E293B" }, { step: 2, delay: 0, segDur: 130 });
  c.addModuleCard({
    x: 40, y: 566, w: 356, h: 108,
    fill: "DBEAFE", stroke: "2563EB", lineW: 1.5,
    title: "特权双头评价器 (V<sup>r</sup>, V<sup>c</sup>)",
    sub: "任务 H=32 / 安全 k=4 止梯",
    titlePt: 9.8, subPt: 8.4,
    leftIcon: "scale", iconSize: 32, statusIcon: "flame", statusSize: 23,
    sl: 52, sr: 28,
  }, { step: 2, delay: b2a - 30, dur: 300 });

  const b2b = c.drawOrthoArrow([[218, 674], [218, 730]], { color: "DC2626", dashed: true }, { step: 2, delay: b2a + 200, segDur: 150 });
  c.addLabel("∇J", 228, 688, 42, 28, { fontSize: 9.0, bold: true, color: "DC2626" }, { step: 2, delay: b2a + 230, dur: 220 });

  c.addModuleCard({
    x: 40, y: 730, w: 356, h: 110,
    fill: "DBEAFE", stroke: "2563EB", lineW: 1.5,
    title: "特权教师策略 π<sub>teach</sub>",
    sub: "(o<sup>prop</sup>, z<sup>teach</sup>, e<sup>priv</sup>) → a<sup>teach</sup>",
    titlePt: 9.8, subPt: 8.4,
    leftIcon: "teacher", iconSize: 32, statusIcon: "flame", statusSize: 23,
    sl: 52, sr: 28,
  }, { step: 2, delay: b2b - 30, dur: 300 });

  c.addLabel("阶段 1 仅运行于仿真训练期；\n与路线 A 共享约 80% 底座代码。", 40, 886, 356, 106, {
    fontSize: 8.8, bold: false, color: "334155",
  }, { step: 2, delay: b2b + 200, dur: 260 });

  // ---- CLICK 3: Stage 2 Student World Model (Predict-Correct q_psi & p_psi) ----
  c.addZone("学生世界模型 f<sub>stu</sub>（仅真机观测）", 488, 130, 516, 434, {
    fill: "F5F3FF", stroke: "8B7CC8", titleColor: "4C1D95", fontSize: 9.8,
  }, { step: 3, delay: 0, dur: 260 });

  c.addInvertedTrapezoidCard({
    x: 502, y: 198, w: 236, h: 108,
    fill: "99F6E4", stroke: "0F766E", lineW: 1.5,
    title: "校正编码器 q<sub>ψ</sub>",
    sub: "(z<sup>stu</sup>, a, o<sup>real</sup>) → z<sup>stu</sup>",
    titlePt: 9.6, subPt: 8.2,
    statusIcon: "flame", statusSize: 22,
  }, { step: 3, delay: 160, dur: 300 });

  // Flush exit from inverted trapezoid right sloped edge
  const b3a = c.drawOrthoArrow([[730, 252], [762, 252]], { color: "1E293B" }, { step: 3, delay: 400, segDur: 140 });

  c.addModuleCard({
    x: 762, y: 198, w: 228, h: 108,
    fill: "CCFBF1", stroke: "0F766E", lineW: 1.5,
    title: "短步转移 p<sub>ψ</sub>",
    sub: "(z<sup>stu</sup>,a<sub>t</sub>)→ẑ,ô<sup>prop</sup>,r̂",
    titlePt: 9.6, subPt: 8.1,
    leftIcon: "world", iconSize: 26, statusIcon: "flame", statusSize: 22,
    stacked: true, stackFill: "CCFBF1", sl: 38, sr: 4,
  }, { step: 3, delay: b3a - 30, dur: 320 });

  // ---- CLICK 4: Multi-Step Anti-Drift Distillation (Teacher z -> Student WM) ----
  const b4a = c.drawOrthoArrow([[396, 472], [502, 472]], { color: "2563EB", dashed: true }, { step: 4, delay: 0, segDur: 160 });
  c.addLabel("z<sub>t</sub><sup>teach</sup>", 412, 438, 66, 28, { fontSize: 8.8, bold: true, align: "center", bg: "FFFFFF" }, { step: 4, delay: 30, dur: 220 });
  c.drawOrthoArrow([[620, 306], [620, 386]], { color: "1E293B" }, { step: 4, delay: 80, segDur: 150 });
  c.drawOrthoArrow([[876, 306], [876, 386]], { color: "1E293B" }, { step: 4, delay: 80, segDur: 150 });

  c.addModuleCard({
    x: 502, y: 386, w: 488, h: 154,
    fill: "EDE9FE", stroke: "6D28D9", lineW: 1.5,
    title: "多步抗漂移蒸馏 (L=4..8，DR+遮挡)",
    sub: "对齐 z<sub>t</sub><sup>stu</sup> → sg(z<sub>t</sub><sup>teach</sup>)，拟合 ô<sup>prop</sup> / ê / r̂",
    titlePt: 9.8, subPt: 8.5,
    leftIcon: "stopgrad", iconSize: 30, statusIcon: "flame", statusSize: 23,
    sl: 56, sr: 28,
  }, { step: 4, delay: b4a + 40, dur: 340 });

  // ---- CLICK 5: Dual-Path Anti-Drift Student Policy ----
  c.addZone("双路抗漂移学生策略", 488, 600, 516, 404, {
    fill: "FFFBEB", stroke: "D99B26", titleColor: "92400E", fontSize: 9.8,
  }, { step: 5, delay: 0, dur: 260 });

  const b5a = c.drawOrthoArrow([[746, 540], [746, 666]], { color: "1E293B" }, { step: 5, delay: 140, segDur: 160 });
  c.addLabel("z<sub>t</sub><sup>stu</sup>", 756, 566, 52, 28, { fontSize: 8.8, bold: true }, { step: 5, delay: 180, dur: 220 });

  c.addModuleCard({
    x: 502, y: 666, w: 488, h: 112,
    fill: "FEF3C7", stroke: "B45309", lineW: 1.5,
    title: "双路抗漂移特征融合",
    sub: "保底主干 o<sub>t</sub><sup>real</sup> ⊕ Dropout/加噪(z<sub>t</sub><sup>stu</sup>)",
    titlePt: 9.8, subPt: 8.5,
    leftIcon: "stack", iconSize: 30, sl: 56, sr: 10,
  }, { step: 5, delay: b5a - 30, dur: 300 });

  const b5b = c.drawOrthoArrow([[746, 778], [746, 834]], { color: "1E293B" }, { step: 5, delay: b5a + 220, segDur: 140 });
  c.drawOrthoArrow([[396, 785], [444, 785], [444, 903], [502, 903]], { color: "2563EB", dashed: true }, { step: 5, delay: b5a + 140, segDur: 120 });
  c.addLabel("a<sub>t</sub><sup>teach</sup>", 412, 830, 66, 28, { fontSize: 8.8, bold: true, align: "center", bg: "FFFFFF" }, { step: 5, delay: b5a + 220, dur: 220 });

  c.addModuleCard({
    x: 502, y: 834, w: 488, h: 138,
    fill: "99F6E4", stroke: "0F766E", lineW: 1.6,
    title: "真机学生策略 π<sub>stu</sub>",
    sub: "DAgger 蒸馏 + 安全微调 (z<sup>stu</sup>→0 仍稳站)",
    titlePt: 10.0, subPt: 8.4,
    leftIcon: "cpu", iconSize: 32, statusIcon: "flame", statusSize: 25,
    sl: 54, sr: 12,
  }, { step: 5, delay: b5b + 40, dur: 320 });

  // ---- CLICK 6: Export ψ* / θ* -> Panel (c) Shared 50 Hz Closed-Loop Spine ----
  const b6q = c.drawOrthoArrow([[990, 252], [1052, 252], [1052, 333], [1096, 333]], { color: "2563EB", dashed: true }, { step: 6, delay: 0, segDur: 120 });
  c.addLabel("导出\nψ*", 1028, 266, 48, 46, { fontSize: 8.6, bold: true, color: "1D4ED8", align: "center", bg: "FFFFFF" }, { step: 6, delay: 140, dur: 220 });
  c.drawOrthoArrow([[990, 903], [1052, 903], [1052, 495], [1096, 495]], { color: "2563EB", dashed: true }, { step: 6, delay: 60, segDur: 130 });
  c.addLabel("导出\nθ*", 1028, 670, 48, 46, { fontSize: 8.6, bold: true, color: "1D4ED8", align: "center", bg: "FFFFFF" }, { step: 6, delay: 220, dur: 220 });

  c.addModuleCard({
    x: 1096, y: 134, w: 246, h: 98,
    fill: "CCFBF1", stroke: "0F766E", lineW: 1.4,
    title: "真机传感 (50 Hz)",
    sub: "本体 o<sup>prop</sup> + 粗视觉",
    titlePt: 9.5, subPt: 8.2,
    leftIcon: "camera", iconSize: 28, sl: 44, sr: 8,
  }, { step: 6, delay: b6q - 40, dur: 280 });

  const b6c1 = c.drawOrthoArrow([[1219, 232], [1219, 278]], { color: "1E293B" }, { step: 6, delay: b6q + 180, segDur: 130 });
  c.addModuleCard({
    x: 1096, y: 278, w: 246, h: 110,
    fill: "99F6E4", stroke: "0F766E", lineW: 1.6,
    title: "闭环锚定 q<sub>ψ</sub>",
    sub: "20ms 校正 z<sup>stu</sup>(用途1)",
    titlePt: 9.5, subPt: 7.7,
    leftIcon: "refresh", iconSize: 26, statusIcon: "snowflake", statusSize: 23,
    sl: 38, sr: 4,
  }, { step: 6, delay: b6c1 - 30, dur: 300 });

  const b6c2 = c.drawOrthoArrow([[1219, 388], [1219, 440]], { color: "1E293B" }, { step: 6, delay: b6c1 + 200, segDur: 130 });
  c.addLabel("z<sub>t</sub><sup>stu</sup>", 1228, 398, 52, 28, { fontSize: 8.8, bold: true }, { step: 6, delay: b6c1 + 220, dur: 220 });

  c.addModuleCard({
    x: 1096, y: 440, w: 246, h: 110,
    fill: "99F6E4", stroke: "0F766E", lineW: 1.6,
    title: "学生策略 π<sub>stu</sub>",
    sub: "(o<sup>real</sup>, w·z<sup>stu</sup>) → a<sub>t</sub>",
    titlePt: 9.5, subPt: 8.2,
    leftIcon: "cpu", iconSize: 28, statusIcon: "snowflake", statusSize: 24,
    sl: 44, sr: 10,
  }, { step: 6, delay: b6c2 - 30, dur: 300 });

  // ---- CLICK 7: Optional Sub-Route B1 (Usage 1 Only) -> Shared G1 Actuator ----
  c.addZone("B1 (仅用途 1)", 1096, 592, 246, 282, {
    fill: "F5F3FF", stroke: "8B7CC8", titleColor: "4C1D95", fontSize: 9.8,
  }, { step: 7, delay: 0, dur: 260 });

  const b7a = c.drawOrthoArrow([[1278, 550], [1278, 642]], { color: "1E293B" }, { step: 7, delay: 140, segDur: 150 });
  c.addLabel("B1:a<sub>t</sub>", 1284, 558, 62, 26, { fontSize: 8.6, bold: true }, { step: 7, delay: 160, dur: 220 });

  c.addModuleCard({
    x: 1108, y: 642, w: 222, h: 212,
    fill: "FEE2E2", stroke: "DC2626", lineW: 1.5,
    title: "纯本体硬护栏 Π<sub>prop</sub>",
    sub: "w<sub>WM</sub>≡1 · 无前瞻\n关节/力矩/失稳限幅\n耗时 ~1.5-2 ms",
    titlePt: 9.3, subPt: 8.2,
    topIcon: "shield", topIconSize: 32, topIconY: 12,
    align: "center", sl: 4, sr: 4, st: 46, sb: 6,
  }, { step: 7, delay: b7a - 30, dur: 300 });

  const b7b = c.drawOrthoArrow([[1219, 854], [1219, 902]], { color: "1E293B" }, { step: 7, delay: b7a + 220, segDur: 130 });
  c.addModuleCard({
    x: 1096, y: 902, w: 764, h: 106,
    fill: "F1F5F9", stroke: "334155", lineW: 1.6,
    title: "Unitree G1 关节 PD 执行器（50 Hz）",
    sub: "按 B1 / B2 输出 a<sub>t</sub><sup>safe</sup>（纯本体限幅常开 · 原地搬箱 / 1.44 m 搬运）",
    titlePt: 10.0, subPt: 8.8,
    leftIcon: "humanoid_box", iconSize: 50, sl: 74, sr: 12,
  }, { step: 7, delay: b7b - 30, dur: 340 });

  // ---- CLICK 8: Sub-Route B2 Part 1 (4-Step Lookahead p_psi) ----
  c.addZone("子路线 B2（用途 1+2：预警+熔断，2-4 ms）", 1394, 122, 466, 752, {
    fill: "FFFBEB", stroke: "D99B26", titleColor: "92400E", fontSize: 8.2,
  }, { step: 8, delay: 0, dur: 280 });

  const b8a = c.drawOrthoArrow([[1342, 353], [1356, 353], [1356, 505], [1462, 505]], { color: "1E293B", width: 1.4 }, { step: 8, delay: 140, segDur: 120 });
  const b8b = c.drawOrthoArrow([[1342, 534], [1462, 534]], { color: "1E293B" }, { step: 8, delay: 180, segDur: 140 });
  c.addLabel("B2:a<sub>t</sub>", 1392, 540, 64, 26, { fontSize: 8.6, bold: true, align: "center", bg: "FFFBEB" }, { step: 8, delay: 220, dur: 220 });

  c.addModuleCard({
    x: 1462, y: 476, w: 286, h: 104,
    fill: "DBEAFE", stroke: "2563EB", lineW: 1.5,
    title: "4 步短视野前瞻 p<sub>ψ</sub>",
    sub: "0.08s → 风险 R<sub>t</sub>, ô<sup>prop</sup>",
    titlePt: 9.5, subPt: 8.3,
    leftIcon: "world", iconSize: 30, statusIcon: "snowflake", statusSize: 24,
    stacked: true, stackFill: "DBEAFE", sl: 48, sr: 28,
  }, { step: 8, delay: Math.max(b8a, b8b) - 40, dur: 340 });

  // ---- CLICK 9: B2 Drift Residual Self-Check + Bar Chart + w_WM Fuse Gate ----
  const b9o = c.drawOrthoArrow([[1342, 198], [1364, 198], [1364, 235], [1410, 235]], { color: "1E293B" }, { step: 9, delay: 0, segDur: 110 });
  c.addLabel("o<sub>t</sub><sup>prop</sup>", 1340, 160, 58, 26, { fontSize: 8.6, bold: true, align: "center", bg: "F2FBF9" }, { step: 9, delay: 40, dur: 200 });

  const b9fb = c.drawOrthoArrow([[1748, 528], [1846, 528], [1846, 176], [1427, 176], [1427, 218]], { color: "DC2626", dashed: true }, { step: 9, delay: 0, segDur: 115 });
  c.addLabel("ô<sub>t</sub><sup>prop</sup>", 1793, 344, 50, 26, { fontSize: 8.4, bold: true, color: "DC2626", align: "center", bg: "FFFBEB" }, { step: 9, delay: 140, dur: 220 });

  const b9sub = Math.max(b9o, b9fb) - 40;
  c.addCircleOp("⊖", 1410, 218, 34, 11.5, { step: 9, delay: b9sub, dur: 220 });
  const b9r = c.drawOrthoArrow([[1444, 235], [1462, 235]], { color: "1E293B" }, { step: 9, delay: b9sub + 140, segDur: 90 });

  c.addModuleCard({
    x: 1462, y: 196, w: 286, h: 86,
    fill: "FEE2E2", stroke: "DC2626", lineW: 1.5,
    title: "本体漂移残差自检",
    sub: "δ<sub>t</sub> = ||ô<sub>t</sub><sup>prop</sup> − o<sub>t</sub><sup>prop</sup>||<sub>W</sub>",
    titlePt: 9.5, subPt: 8.3,
    leftIcon: "gauge", iconW: 34, iconH: 30, sl: 50, sr: 8,
  }, { step: 9, delay: b9r - 20, dur: 280 });

  // Quantitative Residual Bar Chart (bars grow upward + threshold wipes across!)
  const b9bar = b9r + 220;
  c.addRoundBox(1462, 304, 286, 144, { fill: "FFFFFF", line: "CBD5E1", lineW: 1.1, rectRadius: 0.05 }, { step: 9, delay: b9bar, dur: 240 });
  c.addLabel("残差 δ<sub>t</sub> 与熔断阈值 τ<sub>δ</sub>", 1474, 311, 264, 28, { fontSize: 8.8, bold: true, color: "0F172A" }, { step: 9, delay: b9bar, dur: 240 });
  c.addRect(1480, 402, 214, 2.5, { fill: "475569" }, { step: 9, delay: b9bar + 60, effect: "wipe_r", dur: 180 });
  c.addRoundBox(1498, 378, 32, 24, { fill: "86EFAC", line: "15803D", lineW: 1.1, rectRadius: 0.03 }, { step: 9, delay: b9bar + 140, effect: "wipe_u", dur: 200 });
  c.addRoundBox(1568, 362, 32, 40, { fill: "FDE047", line: "B45309", lineW: 1.1, rectRadius: 0.03 }, { step: 9, delay: b9bar + 240, effect: "wipe_u", dur: 220 });
  c.addRoundBox(1638, 342, 32, 60, { fill: "FCA5A5", line: "DC2626", lineW: 1.1, rectRadius: 0.03 }, { step: 9, delay: b9bar + 340, effect: "wipe_u", dur: 240 });
  c.addRect(1480, 360, 214, 2.5, { fill: "DC2626" }, { step: 9, delay: b9bar + 480, effect: "wipe_r", dur: 240 });
  c.addLabel("τ<sub>δ</sub>", 1700, 344, 34, 28, { fontSize: 8.8, bold: true, color: "DC2626" }, { step: 9, delay: b9bar + 640, dur: 200 });
  c.addLabel("正常", 1492, 410, 48, 26, { fontSize: 8.4, bold: true, align: "center" }, { step: 9, delay: b9bar + 160, dur: 180 });
  c.addLabel("预警", 1562, 410, 48, 26, { fontSize: 8.4, bold: true, align: "center" }, { step: 9, delay: b9bar + 260, dur: 180 });
  c.addLabel("漂移", 1632, 410, 48, 26, { fontSize: 8.4, bold: true, align: "center" }, { step: 9, delay: b9bar + 360, dur: 180 });

  // Red causal drift gate w_WM(t) looping back to student policy
  c.drawOrthoArrow([[1508, 282], [1508, 294], [1374, 294], [1374, 468], [1342, 468]], { color: "DC2626", dashed: true }, { step: 9, delay: b9bar + 540, segDur: 120 });
  c.addLabel("w<sub>WM</sub>", 1396, 262, 60, 26, { fontSize: 8.6, bold: true, color: "DC2626", align: "center", bg: "FFFBEB" }, { step: 9, delay: b9bar + 640, dur: 200 });

  // ---- CLICK 10: 3-State Guardrail Decision Row -> Shared Actuator ----
  const b10a = c.drawOrthoArrow([[1605, 580], [1605, 618], [1477, 618], [1477, 656]], { color: "1E293B" }, { step: 10, delay: 0, segDur: 110 });
  c.drawOrthoArrow([[1605, 580], [1605, 618], [1627, 618], [1627, 656]], { color: "1E293B" }, { step: 10, delay: 60, segDur: 110 });
  c.drawOrthoArrow([[1605, 580], [1605, 618], [1755, 618], [1755, 656]], { color: "1E293B" }, { step: 10, delay: 120, segDur: 110 });
  c.addLabel("R<sub>t</sub>", 1614, 588, 38, 26, { fontSize: 8.8, bold: true }, { step: 10, delay: 40, dur: 200 });

  // Residual δ_t red bus down to state 3
  c.drawOrthoArrow([[1748, 239], [1786, 239], [1786, 656]], { color: "DC2626", dashed: true, width: 1.4 }, { step: 10, delay: 100, segDur: 130 });
  c.addLabel("δ<sub>t</sub>", 1754, 344, 28, 26, { fontSize: 8.6, bold: true, color: "DC2626", align: "center", bg: "FFFBEB" }, { step: 10, delay: 220, dur: 200 });

  // 3-State Decision Cards cascading left -> right
  const tS1 = b10a - 30;
  c.addModuleCard({
    x: 1408, y: 656, w: 138, h: 198,
    fill: "DCFCE7", stroke: "15803D", lineW: 1.5,
    title: "1. 正常态",
    sub: "δ≤τ<sub>δ</sub>, R≤τ<sub>r</sub>\n透明放行",
    titlePt: 8.6, subPt: 8.0,
    topIcon: "check", topIconSize: 30, topIconY: 10,
    align: "center", sl: 2, sr: 2, st: 42, sb: 4,
  }, { step: 10, delay: tS1, dur: 280 });

  c.addModuleCard({
    x: 1558, y: 656, w: 138, h: 198,
    fill: "FEF3C7", stroke: "B45309", lineW: 1.5,
    title: "2. 预警态",
    sub: "δ≤τ<sub>δ</sub>, R>τ<sub>r</sub>\n提前阻尼稳姿",
    titlePt: 8.6, subPt: 8.0,
    topIcon: "alert", topIconSize: 30, topIconY: 10,
    align: "center", sl: 2, sr: 2, st: 42, sb: 4,
  }, { step: 10, delay: tS1 + 200, dur: 280 });

  c.addModuleCard({
    x: 1708, y: 656, w: 138, h: 198,
    fill: "FEE2E2", stroke: "DC2626", lineW: 1.5,
    title: "3. 漂移/外扰",
    sub: "δ<sub>t</sub> > τ<sub>δ</sub>\nw<sub>WM</sub>=0 兜底",
    titlePt: 8.5, subPt: 8.0,
    topIcon: "shield", topIconSize: 30, topIconY: 10,
    align: "center", sl: 2, sr: 2, st: 42, sb: 4,
  }, { step: 10, delay: tS1 + 400, dur: 280 });

  // Final 3 arrows into shared actuator
  c.drawOrthoArrow([[1477, 854], [1477, 902]], { color: "1E293B", width: 1.4 }, { step: 10, delay: tS1 + 600, segDur: 120 });
  c.drawOrthoArrow([[1627, 854], [1627, 902]], { color: "1E293B", width: 1.4 }, { step: 10, delay: tS1 + 660, segDur: 120 });
  c.drawOrthoArrow([[1777, 854], [1777, 902]], { color: "1E293B", width: 1.4 }, { step: 10, delay: tS1 + 720, segDur: 120 });

  // Synchronized Presenter Speaker Notes
  slide.addNotes([
    "【路线 B · 10 击逐层演示讲稿（按演讲节奏逐击播放）】",
    "",
    "• [初始画面] 展示三阶段舞台外框：阶段 1 训特权教师世界模型、阶段 2 蒸馏学生世界模型与双路策略、阶段 3 50 Hz 真机闭环（含 B1/B2 两条渐进部署路线）。",
    "• [第 1 击] 阶段 1 特权教师世界模型：与路线 A 共享仿真底座，但让 f_teach 额外输出浓缩物理潜空间 z_t^teach（依次亮出箱位姿、箱速度、重/μ、安全余量四类物理槽位）。",
    "• [第 2 击] 阶段 1 特权双头评价器与教师策略：同样采用任务 32 步 / 安全 4 步止梯，反向梯度 ∇J 训出特权教师策略 π_teach。",
    "• [第 3 击] 阶段 2 学生世界模型（Predict-Correct）：只吃真机观测，拆成校正编码器 q_ψ（实时锚定状态）与短步动力学转移 p_ψ（短步推演）两块。",
    "• [第 4 击] 多步抗漂移蒸馏：以教师隐态 sg(z_t^teach) 为锚点，在域随机化与遮挡下连续滚 4–8 步对齐本体预测与风险头，压制开环漂移。",
    "• [第 5 击] 双路抗漂移学生策略：在特征融合时故意对 z_t^stu 做 Dropout/加噪，配合教师动作 a_t^teach 的 DAgger 蒸馏，确保世界模型失效时纯本体主干依然能稳站。",
    "• [第 6 击] 冻结导出双权重 ψ* / θ* 到 50 Hz 真机共享主干：每 20 ms 读传感 → q_ψ 闭环锚定隐态 z_t^stu（用途 1）→ 喂给冻结学生策略 π_stu。",
    "• [第 7 击] 子路线 B1（仅用途 1，最轻量化）：不做前瞻、w_WM 恒为 1，直接过纯本体硬护栏 Π_prop 驱动 G1（1.5–2 ms），检验“仅闭环隐态补盲”相对路线 A 的净增益。",
    "• [第 8 击] 子路线 B2 前半段（4 步短视野前瞻 p_ψ）：每步从锚定状态往前看 4 步（0.08 s），预测未来风险峰值 R_t 与下一帧本体 ô_t^prop。",
    "• [第 9 击] 子路线 B2 漂移残差自检与熔断门控：用实测本体减去预测本体算出漂移残差 δ_t（绿→黄→红三柱跃升对照红线 τ_δ），一旦超线立刻经 w_WM=0 熔断世界模型支路。",
    "• [第 10 击] 三态决策硬护栏闭环执行：正常态透明放行、预警态提前阻尼稳姿、漂移/外扰态纯本体兜底，统一安全输出至 Unitree G1 50 Hz 关节 PD。",
  ].join("\n"));

  return c.animItems;
}

// ============================================================================
// Slide 3: Section 7 — SuperMimic Minimal-Delta Starting Scheme (8-Click Choreography)
// ============================================================================
function buildRouteMinDeltaSlide(pptx) {
  const slide = pptx.addSlide();
  slide.background = { color: "FFFFFF" };
  const c = new SlideCanvas(slide, pptx, 1800, 1060, "rm");

  const addBadge = (text, x, y, w, h, { fill, line, color, fontSize = 8.4 }, anim = null) => {
    c.addRoundBox(x, y, w, h, { fill, line, lineW: 1.3, rectRadius: 0.14 }, anim);
    c.addLabel(text, x + 2, y, w - 4, h, { fontSize, bold: true, color, align: "center" }, anim);
  };
  const KEEP_BADGE = { fill: "DCFCE7", line: "15803D", color: "166534", fontSize: 8.2 };
  const MOD_BADGE  = { fill: "FFEDD5", line: "EA580C", color: "9A3412", fontSize: 8.2 };

  // ---- Static Frame (Click 0) ----
  c.addLabel("最小改动起步方案（v1.0 验证起点）：贴近 SuperMimic 的 4 处最小手术", 20, 10, 1340, 42, {
    fontSize: 15.0, bold: true, color: "0F172A",
  });
  c.addLabel("Unitree G1 · 精简版 A1 · 零额外网络 · 50 Hz 纯 Actor", 1210, 16, 570, 32, {
    fontSize: 8.6, bold: true, color: "475569", align: "right",
  });
  c.addRect(20, 60, 1760, 2.5, { fill: "CBD5E1" });

  c.addZone("(a) 仿真与无动捕感知（改① + 改②）", 20, 76, 442, 892, {
    fill: "FAFAFC", stroke: "94A3B8", titleColor: "0F172A", fontSize: 10.6,
  });
  c.addZone("(b) 训练期最小安全改造（保留 SuperMimic 主干，核心仅改③）", 494, 76, 862, 892, {
    fill: "FAFAFC", stroke: "94A3B8", titleColor: "0F172A", fontSize: 10.6,
  });
  c.addZone("(c) 50 Hz 真机部署（改④）", 1388, 76, 392, 892, {
    fill: "F2FBF9", stroke: "3D9991", titleColor: "0F4C45", fontSize: 10.6,
  });

  // Static bottom legend bar
  c.addRoundBox(20, 986, 1760, 58, { fill: "F8FAFC", line: "CBD5E1", lineW: 1.1, rectRadius: 0.08 });
  addBadge("保留", 32, 1000, 62, 30, KEEP_BADGE);
  c.addLabel("零改复用", 100, 1000, 92, 30, { fontSize: 8.8, color: "0F172A" });
  addBadge("改①-④", 200, 1000, 82, 30, MOD_BADGE);
  c.addLabel("最小手术", 288, 1000, 92, 30, { fontSize: 8.8, color: "0F172A" });

  const legItemsM = [
    ["snowflake", "冻结", 52],
    ["flame", "可训练", 74],
    ["eye", "特权", 52],
    ["shield", "硬护栏", 74],
    ["stopgrad", "止梯", 52],
    ["humanoid_box", "G1搬箱", 92],
  ];
  let lx = 392;
  for (const [ic, txt, tw] of legItemsM) {
    c.addIcon(ic, lx, 1002, 26);
    c.addLabel(txt, lx + 29, 1000, tw, 30, { fontSize: 8.8, color: "0F172A" });
    lx += 29 + tw + 10;
  }
  c.addRect(lx + 2, 999, 1.5, 32, { fill: "CBD5E1" });
  lx += 14;
  c.drawOrthoArrow([[lx, 1015], [lx + 36, 1015]], { color: "1E293B", width: 1.7 });
  c.addLabel("前向流", lx + 42, 1000, 80, 30, { fontSize: 8.8 });
  lx += 130;
  c.drawOrthoArrow([[lx, 1015], [lx + 36, 1015]], { color: "DC2626", width: 1.7, dashed: true });
  c.addLabel("反向梯度", lx + 42, 1000, 98, 30, { fontSize: 8.8 });
  lx += 150;
  c.drawOrthoArrow([[lx, 1015], [lx + 36, 1015]], { color: "2563EB", width: 1.7, dashed: true });
  c.addLabel("导出ONNX", lx + 42, 1000, 120, 30, { fontSize: 8.8 });

  // ---- CLICK 1: Simulation (Keep) -> Mod 1 Privileged Expansion -> Mod 2 Real Input ----
  c.addModuleCard({
    x: 46, y: 134, w: 390, h: 102,
    fill: "F1F5F9", stroke: "334155", lineW: 1.5,
    title: "域随机化人—箱仿真",
    sub: "保留 SuperMimic 无瞬时推力机制",
    titlePt: 9.8, subPt: 8.3,
    leftIcon: "humanoid_box", iconSize: 44, sl: 62, sr: 10,
  }, { step: 1, delay: 0, dur: 300 });
  addBadge("保留", 360, 141, 66, 26, KEEP_BADGE, { step: 1, delay: 80, dur: 240 });

  const m1a = c.drawOrthoArrow([[241, 236], [241, 266]], { color: "1E293B" }, { step: 1, delay: 220, segDur: 130 });
  c.addModuleCard({
    x: 46, y: 266, w: 390, h: 108,
    fill: "DBEAFE", stroke: "2563EB", lineW: 1.5,
    title: "扩维特权状态与 SimContext",
    sub: "rep_state+箱6D ｜ + m<sub>o</sub>, Δc<sub>o</sub>, μ<sub>box</sub>",
    titlePt: 9.6, subPt: 8.2,
    leftIcon: "eye", iconSize: 32, sl: 52, sr: 8,
  }, { step: 1, delay: m1a - 30, dur: 300 });
  addBadge("改①", 368, 273, 58, 26, MOD_BADGE, { step: 1, delay: m1a + 80, dur: 240 });

  const m1b = c.drawOrthoArrow([[46, 185], [32, 185], [32, 458], [46, 458]], { color: "1E293B" }, { step: 1, delay: 460, segDur: 120 });
  c.addModuleCard({
    x: 46, y: 404, w: 390, h: 108,
    fill: "CCFBF1", stroke: "0F766E", lineW: 1.5,
    title: "无动捕真机输入 o<sub>t</sub><sup>real</sup>",
    sub: "10步本体 + 纯机器人 g<sub>t</sub> + 粗视觉槽",
    titlePt: 9.6, subPt: 8.2,
    leftIcon: "stack", iconSize: 32, sl: 52, sr: 8,
  }, { step: 1, delay: m1b - 30, dur: 300 });
  addBadge("改②", 368, 411, 58, 26, MOD_BADGE, { step: 1, delay: m1b + 80, dur: 240 });

  // ---- CLICK 2: Mod 2 Detail — Low-Risk Day-1 No-Camera Slot ----
  c.addRoundBox(46, 542, 390, 398, { fill: "FFFFFF", line: "CBD5E1", lineW: 1.1, rectRadius: 0.04 }, { step: 2, delay: 0, dur: 280 });
  c.addIcon("camera", 58, 558, 30, 30, { step: 2, delay: 0, dur: 280 });
  c.addLabel("v1.0 首轮低风险输入契约", 94, 558, 326, 32, { fontSize: 9.6, color: "0F172A" }, { step: 2, delay: 0, dur: 280 });
  c.addLabel("1. 彻底删掉旧版 4 条箱体/全局真值泄露；\n沿用官方去根位置 + IMU 相对朝向 r<sub>ori,t</sub>。", 58, 604, 366, 78, { fontSize: 8.4, color: "334155" }, { step: 2, delay: 160, dur: 260 });

  c.addLabel("首轮无相机", 58, 696, 104, 34, { fontSize: 8.8, color: "0F172A" }, { step: 2, delay: 320, dur: 220 });
  for (let i = 0; i < 4; i++) {
    const d = 380 + i * 75;
    c.addRoundBox(168 + i * 40, 696, 34, 34, {
      fill: i === 0 ? "5EEAD4" : "E2E8F0",
      line: i === 0 ? "0F766E" : "94A3B8",
      lineW: 1.1, rectRadius: 0.045,
    }, { step: 2, delay: d, dur: 200 });
    c.addLabel(i === 0 ? "1" : "0", 168 + i * 40, 696, 34, 34, { fontSize: 8.8, align: "center" }, { step: 2, delay: d, dur: 200 });
  }
  c.addIcon("eye_off", 332, 701, 24, 24, { step: 2, delay: 680, dur: 220 });
  c.addLabel("盲操", 360, 696, 64, 34, { fontSize: 8.8, color: "0F172A" }, { step: 2, delay: 680, dur: 220 });
  c.addLabel("2. 11 维槽位 o<sub>t</sub><sup>vis</sup> 首轮仅 t=0 填名义值，\nm<sub>t>0</sub>≡0 靠 IMU 旋转保持（零遮挡风险）。\n3. 后续加装头相机时网络结构零改动。", 58, 750, 368, 174, { fontSize: 8.4, color: "334155" }, { step: 2, delay: 780, dur: 280 });

  // ---- CLICK 3: Keep Dynamics -> Mod 3 Dual Critic ----
  const m3a = c.drawOrthoArrow([[436, 320], [472, 320], [472, 195], [522, 195]], { color: "1E293B" }, { step: 3, delay: 0, segDur: 130 });
  c.addModuleCard({
    x: 522, y: 142, w: 372, h: 106,
    fill: "BFDBFE", stroke: "1D4ED8", lineW: 1.6,
    title: "世界模型 Dynamics",
    sub: "8步 Bryson 拟合 · MLP 零改动",
    titlePt: 9.8, subPt: 8.3,
    leftIcon: "world", iconSize: 32, statusIcon: "flame", statusSize: 23,
    stacked: true, sl: 48, sr: 10,
  }, { step: 3, delay: m3a - 40, dur: 320 });
  addBadge("保留", 796, 148, 62, 26, KEEP_BADGE, { step: 3, delay: m3a + 60, dur: 240 });

  const m3b = c.drawOrthoArrow([[894, 195], [952, 195]], { color: "1E293B" }, { step: 3, delay: m3a + 220, segDur: 140 });
  c.addLabel("ŝ<sub>1:32</sub>", 896, 160, 56, 28, { fontSize: 8.8, align: "center", bg: "FAFAFC" }, { step: 3, delay: m3a + 240, dur: 220 });

  c.addModuleCard({
    x: 952, y: 142, w: 382, h: 106,
    fill: "DBEAFE", stroke: "2563EB", lineW: 1.5,
    title: "双头评价器 (V<sup>r</sup>, V<sup>c</sup>)",
    sub: "解析防撞 h<sub>i</sub> + 上臂 c<sub>ua</sub> + 捕获点 h<sub>cp</sub>",
    titlePt: 9.8, subPt: 7.9,
    leftIcon: "scale", iconSize: 30, statusIcon: "flame", statusSize: 23,
    sl: 48, sr: 8,
  }, { step: 3, delay: m3b - 30, dur: 320 });
  addBadge("改③", 1236, 148, 58, 26, MOD_BADGE, { step: 3, delay: m3b + 70, dur: 240 });

  // ---- CLICK 4: Mod 3 Core — Decoupled Horizon BPTT Wave ----
  c.addRoundBox(522, 276, 812, 166, { fill: "FFFFFF", line: "CBD5E1", lineW: 1.1, rectRadius: 0.05 }, { step: 4, delay: 0, dur: 260 });
  addBadge("改③", 534, 284, 58, 26, MOD_BADGE, { step: 4, delay: 0, dur: 260 });
  c.addLabel("快慢视野解耦反传（首轮关闭在线 QP 投影 collect_project=0）", 602, 282, 720, 32, { fontSize: 9.0, color: "0F172A" }, { step: 4, delay: 0, dur: 260 });

  c.addLabel("任务 H=32", 532, 330, 114, 36, { fontSize: 9.0, color: "0F172A" }, { step: 4, delay: 180, dur: 220 });
  for (let i = 0; i < 8; i++) {
    const bx = 648 + i * 62;
    const d = 220 + i * 55;
    c.addRoundBox(bx, 330, 58, 36, { fill: "BFDBFE", line: "2563EB", lineW: 1.1, rectRadius: 0.045 }, { step: 4, delay: d, effect: "wipe_r", dur: 180 });
    c.addLabel(`${4 * i + 1}-${4 * i + 4}`, bx, 330, 58, 36, { fontSize: 8.5, align: "center" }, { step: 4, delay: d + 40, dur: 180 });
  }
  c.addLabel("+ V<sup>r</sup>(ŝ<sub>32</sub>)", 1148, 330, 178, 36, { fontSize: 9.0, color: "0F172A" }, { step: 4, delay: 680, dur: 240 });

  c.addLabel("安全 k=4", 532, 386, 114, 36, { fontSize: 9.0, color: "0F172A" }, { step: 4, delay: 780, dur: 220 });
  for (let i = 0; i < 8; i++) {
    const bx = 648 + i * 62;
    const d = 820 + i * 60;
    c.addRoundBox(bx, 386, 46, 36, { fill: "FEE2E2", line: "DC2626", lineW: 1.1, rectRadius: 0.045 }, { step: 4, delay: d, effect: "wipe_r", dur: 170 });
    c.addLabel(`块${i + 1}`, bx, 386, 46, 36, { fontSize: 8.5, color: "7F1D1D", align: "center" }, { step: 4, delay: d + 30, dur: 170 });
    if (i < 7) c.addIcon("stopgrad", bx + 47, 396, 15, 15, { step: 4, delay: d + 70, dur: 180 });
  }
  c.addLabel("每4步止梯 sg(κ)", 1148, 386, 178, 36, { fontSize: 8.9, color: "0F172A" }, { step: 4, delay: 1320, dur: 240 });

  // ---- CLICK 5: Keep Pure Actor (MultiEncoderAE) + Backprop + Deferred Modules ----
  c.addZone("单阶段端到端非对称训练（精简版 A1，零额外网络）", 522, 474, 812, 316, {
    fill: "F5F3FF", stroke: "8B7CC8", titleColor: "4C1D95", fontSize: 9.6,
  }, { step: 5, delay: 0, dur: 260 });

  const m5in = c.drawOrthoArrow([[436, 458], [472, 458], [472, 587], [544, 587]], { color: "1E293B" }, { step: 5, delay: 120, segDur: 120 });
  c.addModuleCard({
    x: 544, y: 526, w: 768, h: 122,
    fill: "99F6E4", stroke: "0F766E", lineW: 1.6,
    title: "SuperMimic 纯 Actor (MultiEncoderAE)",
    sub: "输入 (10步本体, 纯机器人 g<sub>t</sub>, o<sub>t</sub><sup>vis</sup>) → 动作 a<sub>t</sub>\n想象期经 _synth_sensor() 合成带噪本体观测，直收反向梯度 ∇J",
    titlePt: 10.0, subPt: 8.4,
    leftIcon: "cpu", iconSize: 34, statusIcon: "flame", statusSize: 24,
    sl: 58, sr: 112,
  }, { step: 5, delay: m5in - 30, dur: 320 });
  addBadge("保留主干", 1178, 533, 94, 26, KEEP_BADGE, { step: 5, delay: m5in + 70, dur: 240 });

  // Dual red backprop arrows into pure Actor
  c.drawOrthoArrow([[522, 229], [508, 229], [508, 556], [544, 556]], { color: "DC2626", dashed: true }, { step: 5, delay: m5in + 180, segDur: 130 });
  c.addLabel("∇J", 514, 444, 42, 26, { fontSize: 8.8, color: "DC2626", bg: "FAFAFC" }, { step: 5, delay: m5in + 280, dur: 220 });
  c.drawOrthoArrow([[1334, 229], [1346, 229], [1346, 556], [1312, 556]], { color: "DC2626", dashed: true }, { step: 5, delay: m5in + 180, segDur: 130 });
  c.addLabel("∇J", 1296, 444, 42, 26, { fontSize: 8.8, color: "DC2626", align: "right", bg: "FAFAFC" }, { step: 5, delay: m5in + 280, dur: 220 });

  // Deliberately deferred strip
  c.addModuleCard({
    x: 544, y: 672, w: 768, h: 96,
    fill: "FFFBEB", stroke: "D97706", lineW: 1.4,
    title: "刻意推迟的高风险模块（首轮不引入，把排错变量压到最少）",
    sub: "✕ 暂不加估计头 E<sub>φ</sub>　｜　✕ 暂不拆两阶段 DAgger　｜　✕ 暂不上学生 WM (B1/B2)",
    titlePt: 9.2, subPt: 8.2,
    sl: 16, sr: 10,
  }, { step: 5, delay: m5in + 400, dur: 300 });

  // ---- CLICK 6: Smooth Evolution Path + Export ONNX -> Panel (c) ----
  c.addZone("零推倒平滑演进路径（共用同一套特权 Dynamics 与双头 Critic）", 522, 818, 812, 122, {
    fill: "FFFBEB", stroke: "D99B26", titleColor: "92400E", fontSize: 9.0,
  }, { step: 6, delay: 0, dur: 260 });
  addBadge("v1.0 起步版\n(本方案)", 542, 868, 152, 58, { fill: "99F6E4", line: "0F766E", color: "0F172A", fontSize: 8.2 }, { step: 6, delay: 120, dur: 240 });
  c.drawOrthoArrow([[694, 897], [736, 897]], { color: "0F766E" }, { step: 6, delay: 240, segDur: 110 });
  addBadge("+ 头相机 / E<sub>φ</sub>\n(完整路线 A1)", 736, 868, 174, 58, { fill: "EDE9FE", line: "6D28D9", color: "4C1D95", fontSize: 8.2 }, { step: 6, delay: 320, dur: 240 });
  c.drawOrthoArrow([[910, 897], [952, 897]], { color: "6D28D9" }, { step: 6, delay: 440, segDur: 110 });
  addBadge("+ 教师 DAgger\n(路线 A2)", 952, 868, 168, 58, { fill: "DBEAFE", line: "2563EB", color: "1E3A8A", fontSize: 8.2 }, { step: 6, delay: 520, dur: 240 });
  c.drawOrthoArrow([[1120, 897], [1162, 897]], { color: "2563EB" }, { step: 6, delay: 640, segDur: 110 });
  addBadge("+ 学生 WM 上机\n(路线 B1 / B2)", 1162, 868, 158, 58, { fill: "FEF3C7", line: "B45309", color: "78350F", fontSize: 8.2 }, { step: 6, delay: 720, dur: 240 });

  const m6exp = c.drawOrthoArrow([[1312, 605], [1370, 605], [1370, 427], [1408, 427]], { color: "2563EB", dashed: true }, { step: 6, delay: 240, segDur: 130 });
  c.addLabel("导出\nONNX", 1338, 294, 68, 48, { fontSize: 7.6, color: "1D4ED8", align: "center", bg: "FFFFFF" }, { step: 6, delay: 420, dur: 220 });

  c.addRoundBox(1408, 132, 352, 48, { fill: "FEF2F2", line: "DC2626", lineW: 1.4, rectRadius: 0.24 }, { step: 6, delay: m6exp, dur: 300 });
  c.addIcon("ban_wm", 1418, 143, 25, 25, { step: 6, delay: m6exp, dur: 300 });
  c.addLabel("剥离世界模型 · 无在线 CBF-QP", 1448, 134, 308, 44, { fontSize: 8.5, color: "991B1B" }, { step: 6, delay: m6exp, dur: 300 });

  // ---- CLICK 7: 50 Hz Real Sensing -> Official Frozen ONNX Actor ----
  c.addModuleCard({
    x: 1408, y: 212, w: 352, h: 104,
    fill: "CCFBF1", stroke: "0F766E", lineW: 1.4,
    title: "G1 真机传感 (50 Hz)",
    sub: "10 步本体 + 粗视觉槽 o<sup>vis</sup>",
    titlePt: 10.0, subPt: 8.6,
    leftIcon: "camera", iconSize: 30, sl: 50, sr: 8,
  }, { step: 7, delay: 0, dur: 300 });

  const m7a = c.drawOrthoArrow([[1584, 316], [1584, 370]], { color: "1E293B" }, { step: 7, delay: 220, segDur: 150 });
  c.addLabel("o<sub>t</sub><sup>real</sup>", 1594, 328, 80, 28, { fontSize: 8.8 }, { step: 7, delay: 240, dur: 220 });

  c.addModuleCard({
    x: 1408, y: 370, w: 352, h: 114,
    fill: "99F6E4", stroke: "0F766E", lineW: 1.6,
    title: "冻结纯 Actor (.onnx)",
    sub: "官方 ONNX 导出 (~1-2 ms)",
    titlePt: 9.8, subPt: 8.3,
    leftIcon: "cpu", iconSize: 30, statusIcon: "snowflake", statusSize: 25,
    sl: 50, sr: 12,
  }, { step: 7, delay: m7a - 30, dur: 320 });

  // ---- CLICK 8: Mod 4 Pure-Proprio Guardrail -> Unitree G1 PD ----
  const m8a = c.drawOrthoArrow([[1584, 484], [1584, 542]], { color: "1E293B" }, { step: 8, delay: 0, segDur: 150 });
  c.addLabel("策略动作 a<sub>t</sub>", 1594, 498, 138, 28, { fontSize: 8.8 }, { step: 8, delay: 30, dur: 220 });

  c.addModuleCard({
    x: 1408, y: 542, w: 352, h: 114,
    fill: "FEE2E2", stroke: "DC2626", lineW: 1.5,
    title: "纯本体硬护栏 Π<sub>prop</sub>",
    sub: "关节限幅、自碰撞急停 <0.2ms",
    titlePt: 9.8, subPt: 8.3,
    leftIcon: "shield", iconSize: 32, sl: 52, sr: 6,
  }, { step: 8, delay: m8a - 30, dur: 300 });
  addBadge("改④", 1692, 549, 58, 26, MOD_BADGE, { step: 8, delay: m8a + 70, dur: 240 });

  const m8b = c.drawOrthoArrow([[1584, 656], [1584, 718]], { color: "1E293B" }, { step: 8, delay: m8a + 240, segDur: 150 });
  c.addLabel("安全动作 a<sub>t</sub><sup>safe</sup>", 1594, 672, 158, 28, { fontSize: 8.8 }, { step: 8, delay: m8a + 260, dur: 220 });

  c.addModuleCard({
    x: 1408, y: 718, w: 352, h: 146,
    fill: "F1F5F9", stroke: "334155", lineW: 1.6,
    title: "Unitree G1 关节 PD",
    sub: "50Hz · q<sup>des</sup>=q<sup>default</sup>+α<sub>a</sub>⊙a<sup>safe</sup>\n原地搬箱 / 1.44 m 搬运",
    titlePt: 10.0, subPt: 8.5,
    leftIcon: "humanoid_box", iconSize: 48, sl: 68, sr: 6,
  }, { step: 8, delay: m8b - 30, dur: 340 });

  slide.addNotes([
    "【第七节 · 贴近 SuperMimic 最小改动起步方案（8 击逐层演示讲稿）】",
    "",
    "• [初始画面] 展示整体三阶段空框与图例：绿色徽章 = 零改动复用 SuperMimic 成熟件；橙色徽章 改①–④ = 全系统仅做的 4 处最小手术。",
    "• [第 1 击] 仿真与改①/改②：保留 SuperMimic 关闭瞬时根部推力的稳定仿真，只做改①（把自由箱体 6D 状态和箱重/偏载/手箱摩擦扩进 SimContext）与改②（对齐无动捕真机输入）。",
    "• [第 2 击] 首轮低风险输入契约：彻底砍掉旧版 4 条真值泄露；11 维粗视觉槽位首轮先跑无相机模式（仅 t=0 填名义初值，m≡0 靠 IMU 旋转保持），避开遮挡跳变平滑风险，后续加头相机网络结构零改动。",
    "• [第 3 击] 保留世界模型主干 + 改③ 双头评价器：Dynamics MLP 骨干与 8 步 Bryson 训练零改动；只把单头 Critic 拆为双头 (V^r, V^c)，加入解析防撞、上臂软接触与带载捕获点。",
    "• [第 4 击] 改③ 核心算法——快慢视野解耦反传：保持任务 32 步连传，安全代价改为每 4 步止梯截断 + sg(κ)，首轮关闭在线 QP 投影（collect_project=0），先测纯想象反传净收益。",
    "• [第 5 击] 保留纯 Actor（MultiEncoderAE）+ 刻意延后高风险模块：零额外网络直收反向梯度 ∇J，首轮刻意不加估计头 E_φ、不拆两阶段 DAgger、不上学生 WM，把排错变量压到最少。",
    "• [第 6 击] 零推倒演进路线 + 官方 ONNX 导出：先立住 v1.0 起步基线，再平滑叠加头相机/E_φ（完整 A1）、教师蒸馏（A2）或学生 WM（B1/B2）；部署端直接剥离世界模型与在线 QP。",
    "• [第 7 击] 50 Hz 真机传感与冻结 ONNX 纯 Actor：沿用官方 _SingleEncoderOnnx 导出，推理仅 1–2 ms。",
    "• [第 8 击] 改④ 末端纯本体硬护栏 Π_prop + G1 关节 PD：零学习参数确定性限幅兜底（<0.2 ms），稳妥驱动 50 Hz 真机搬箱。",
  ].join("\n"));

  return c.animItems;
}

// ============================================================================
// Write + Inject OOXML Timing + Save Helper
// ============================================================================
async function writeAnimatedPptx(outPath, builders, title) {
  const pptx = new PptxGenJS();
  pptx.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
  pptx.author = "SafeMimic Issue #8";
  pptx.title = title;

  const perSlideAnims = builders.map((fn) => fn(pptx));
  const rawBuf = await pptx.write({ outputType: "nodebuffer" });

  const zip = await JSZip.loadAsync(rawBuf);
  for (let i = 0; i < perSlideAnims.length; i++) {
    const slidePath = `ppt/slides/slide${i + 1}.xml`;
    let xml = await zip.file(slidePath).async("string");
    const timingXml = buildTimingXml(xml, perSlideAnims[i]);
    if (!xml.includes("</p:sld>")) {
      throw new Error(`Unexpected slide XML format in ${slidePath}`);
    }
    xml = xml.replace("</p:sld>", timingXml + "</p:sld>");
    zip.file(slidePath, xml);
  }

  fs.mkdirSync(path.dirname(outPath), { recursive: true });
  const finalBuf = await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" });
  fs.writeFileSync(outPath, finalBuf);

  const summary = perSlideAnims
    .map((items, idx) => {
      const clicks = new Set(items.map((x) => x.step)).size;
      return `Slide ${idx + 1}: ${clicks} clicks / ${items.length} animated shapes`;
    })
    .join(" | ");
  console.log(`Wrote ${outPath} (${(finalBuf.length / 1024).toFixed(1)} KB) -> ${summary}`);
}

async function main() {
  await writeAnimatedPptx(
    path.join(OUT_DIR, "issue8_all_frameworks_animated.pptx"),
    [buildRouteASlide, buildRouteBSlide, buildRouteMinDeltaSlide],
    "SafeMimic Issue #8：路线 A / 路线 B / SuperMimic 最小改动起步方案（全动画合集）"
  );
  await writeAnimatedPptx(
    path.join(OUT_DIR, "route_ab_frameworks_animated.pptx"),
    [buildRouteASlide, buildRouteBSlide],
    "SafeMimic Issue #8：路线 A 与路线 B 动态逐层演示框架图"
  );
  await writeAnimatedPptx(
    path.join(OUT_DIR, "route_a_framework_proto.pptx"),
    [buildRouteASlide],
    "路线 A：训练期特权可微世界模型安全内化框架（动画演示版）"
  );
  await writeAnimatedPptx(
    path.join(OUT_DIR, "route_b_framework_proto.pptx"),
    [buildRouteBSlide],
    "路线 B：Teacher-Student 双世界模型框架（动画演示版）"
  );
  await writeAnimatedPptx(
    path.join(OUT_DIR, "route_mindelta_framework_proto.pptx"),
    [buildRouteMinDeltaSlide],
    "第七节：贴近 SuperMimic 的最小改动起步方案（动画演示版）"
  );
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
