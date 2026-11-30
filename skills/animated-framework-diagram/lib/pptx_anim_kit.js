/**
 * Reusable Node.js Native Animated PPTX Kit (pptxgenjs + verified OOXML <p:timing> compiler).
 *
 * Features:
 *   - 100% editable PowerPoint/WPS/LibreOffice shapes, rich <sub>/<sup> text, pure-vector SVG icons
 *   - All-bold Microsoft YaHei with configurable global FONT_SCALE (default 1.15)
 *   - Verified PowerPoint OOXML <p:timing> entrance animations:
 *       fade, wipe_r (→), wipe_d (↓), wipe_l (←), wipe_u (↑)
 *   - drawOrthoArrow() automatically animates multi-segment wires around corners along exact flow direction
 *   - Inverted trapezoid cards keep text upright (never flipped upside-down)
 *   - Exact-aspect circles & icons via S_MIN scaling
 */

const fs = require("fs");
const path = require("path");

function resolveModule(pkgName) {
  const candidates = [
    pkgName,
    path.join("/home/cyun/.cache/paper-talk-deck/node_modules", pkgName),
    path.join(process.env.HOME || "", ".cache/paper-talk-deck/node_modules", pkgName),
  ];
  for (const cand of candidates) {
    try {
      return require(cand);
    } catch (_) {
      // try next
    }
  }
  throw new Error(`Could not resolve Node module '${pkgName}'. Install pptxgenjs & jszip.`);
}

const PptxGenJS = resolveModule("pptxgenjs");
const JSZip = resolveModule("jszip");

const TABLER_DIR = "/home/cyun/.gemini/config/skills/drawio-diagram-builder/assets/icons/tabler/outline";
const FONT = "Microsoft YaHei";

function loadTabler(name, stroke, fill = "none", sw = "2") {
  const p = path.join(TABLER_DIR, `${name}.svg`);
  if (!fs.existsSync(p)) {
    return `<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"><circle cx="12" cy="12" r="8"/></svg>`;
  }
  let raw = fs.readFileSync(p, "utf8");
  if (raw.includes("<!--")) raw = raw.split("-->")[1].trim();
  raw = raw.replace(/stroke="currentColor"/g, `stroke="${stroke}"`);
  raw = raw.replace(/stroke-width="2"/g, `stroke-width="${sw}"`);
  if (fill !== "none") raw = raw.replace('fill="none"', `fill="${fill}"`);
  return raw.replace(/\s+/g, " ").trim();
}

function buildIcons(extraSvgs = {}) {
  const svgs = {
    snowflake:
      '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="#2563EB" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
      '<line x1="12" y1="2" x2="12" y2="22"/><line x1="3.34" y1="7" x2="20.66" y2="17"/><line x1="20.66" y1="7" x2="3.34" y2="17"/>' +
      '<polyline points="9.5,4.5 12,7 14.5,4.5"/><polyline points="9.5,19.5 12,17 14.5,19.5"/>' +
      '<polyline points="4.3,10.5 7.5,9.5 6.8,6.2"/><polyline points="19.7,13.5 16.5,14.5 17.2,17.8"/>' +
      '<polyline points="17.2,6.2 16.5,9.5 19.7,10.5"/><polyline points="6.8,17.8 7.5,14.5 4.3,13.5"/>' +
      '<circle cx="12" cy="12" r="2.2" fill="#DBEAFE" stroke="#2563EB" stroke-width="1.6"/></svg>',
    flame:
      '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24">' +
      '<path d="M12.5 2C12.5 2 18 6.5 18 12.2C18 16.8 15.2 20.5 11.8 20.5C8.2 20.5 5.5 17.4 5.5 13.4C5.5 10.6 7.1 8.1 8.5 6.8C8.3 8.5 9.1 9.6 10.1 9.8C9.6 7.2 10.8 4.1 12.5 2Z" fill="#F97316" stroke="#C2410C" stroke-width="1.4" stroke-linejoin="round"/>' +
      '<path d="M12.2 10.2C12.2 10.2 14.8 12.6 14.8 15.4C14.8 17.6 13.5 19.2 11.8 19.2C10.1 19.2 8.9 17.8 8.9 15.9C8.9 14.3 9.9 12.8 10.7 12.1C10.7 13.1 11.3 13.6 11.8 13.6C11.6 12.3 11.8 11.1 12.2 10.2Z" fill="#FDE047"/></svg>',
    teacher:
      '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="#1D4ED8" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">' +
      '<polygon points="12,3 2,8.5 12,14 22,8.5" fill="#DBEAFE" stroke="#1D4ED8"/>' +
      '<path d="M6 10.8V16.2C6 18 8.7 19.5 12 19.5C15.3 19.5 18 18 18 16.2V10.8" fill="#EFF6FF"/>' +
      '<line x1="21" y1="9" x2="21" y2="15.5" stroke="#D97706" stroke-width="2"/><circle cx="21" cy="16.5" r="1.3" fill="#D97706" stroke="none"/></svg>',
    humanoid_box:
      '<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 36 36" fill="none" stroke-linecap="round" stroke-linejoin="round">' +
      '<rect x="7.5" y="3" width="8" height="6.5" rx="2.5" fill="#E2E8F0" stroke="#1E293B" stroke-width="1.6"/>' +
      '<rect x="11" y="5" width="3.8" height="2.2" rx="1" fill="#38BDF8" stroke="none"/>' +
      '<rect x="7" y="11" width="9" height="10.5" rx="2" fill="#CBD5E1" stroke="#1E293B" stroke-width="1.6"/>' +
      '<path d="M9.5 21.5L8 32.5M13.5 21.5L15.5 32.5" stroke="#1E293B" stroke-width="2.2"/>' +
      '<line x1="6.5" y1="33" x2="10.2" y2="33" stroke="#1E293B" stroke-width="2"/><line x1="14" y1="33" x2="18" y2="33" stroke="#1E293B" stroke-width="2"/>' +
      '<path d="M16 13.5L21 15.5M16 17.5L21 19" stroke="#1E293B" stroke-width="2"/>' +
      '<polygon points="21,12.5 27.5,9.5 34,12.5 27.5,15.5" fill="#FDE68A" stroke="#B45309" stroke-width="1.4"/>' +
      '<polygon points="21,12.5 27.5,15.5 27.5,23 21,20" fill="#F59E0B" stroke="#B45309" stroke-width="1.4"/>' +
      '<polygon points="34,12.5 27.5,15.5 27.5,23 34,20" fill="#FBBF24" stroke="#B45309" stroke-width="1.4"/></svg>',
    gauge:
      '<svg xmlns="http://www.w3.org/2000/svg" width="72" height="62" viewBox="0 0 28 24" fill="none" stroke-linecap="round" stroke-linejoin="round">' +
      '<path d="M4 19 A10 10 0 0 1 10 10" stroke="#16A34A" stroke-width="3.2"/>' +
      '<path d="M10.5 9.8 A10 10 0 0 1 17.5 9.8" stroke="#EAB308" stroke-width="3.2"/>' +
      '<path d="M18 10 A10 10 0 0 1 24 19" stroke="#DC2626" stroke-width="3.2"/>' +
      '<line x1="14" y1="19" x2="20" y2="12.5" stroke="#1E293B" stroke-width="2.2"/><circle cx="14" cy="19" r="2.3" fill="#1E293B"/></svg>',
    stopgrad:
      '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24" fill="none">' +
      '<circle cx="12" cy="12" r="10" fill="#FEE2E2" stroke="#DC2626" stroke-width="1.8"/>' +
      '<line x1="9.3" y1="7" x2="9.3" y2="17" stroke="#DC2626" stroke-width="2.4" stroke-linecap="round"/>' +
      '<line x1="14.7" y1="7" x2="14.7" y2="17" stroke="#DC2626" stroke-width="2.4" stroke-linecap="round"/></svg>',
    eye:
      '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24" fill="none" stroke-linecap="round" stroke-linejoin="round">' +
      '<path d="M2 12C4.6 7.5 8 5.5 12 5.5C16 5.5 19.4 7.5 22 12C19.4 16.5 16 18.5 12 18.5C8 18.5 4.6 16.5 2 12Z" fill="#DBEAFE" stroke="#1D4ED8" stroke-width="1.9"/>' +
      '<circle cx="12" cy="12" r="3.2" fill="#1D4ED8"/><circle cx="13" cy="11" r="1" fill="#FFFFFF"/></svg>',
    alert:
      '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24" fill="none" stroke-linecap="round" stroke-linejoin="round">' +
      '<path d="M12 3L21.5 19.5H2.5L12 3Z" fill="#FEF3C7" stroke="#B45309" stroke-width="1.9"/>' +
      '<line x1="12" y1="9.2" x2="12" y2="14.2" stroke="#B45309" stroke-width="2.2"/><circle cx="12" cy="17" r="1.2" fill="#B45309"/></svg>',
    ban_wm:
      '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24" fill="none" stroke-linecap="round" stroke-linejoin="round">' +
      '<circle cx="12" cy="12" r="8.5" fill="#F1F5F9" stroke="#64748B" stroke-width="1.6"/>' +
      '<path d="M4.2 9.5h15.6M4.2 14.5h15.6" stroke="#94A3B8" stroke-width="1.3"/>' +
      '<ellipse cx="12" cy="12" rx="3.8" ry="8.5" stroke="#94A3B8" stroke-width="1.3"/>' +
      '<line x1="4" y1="4" x2="20" y2="20" stroke="#DC2626" stroke-width="2.4"/></svg>',
    shield: loadTabler("shield-check", "#C53030", "#FEE2E2", "2"),
    camera: loadTabler("camera", "#0F766E", "#CCFBF1", "1.9"),
    world: loadTabler("world", "#1D4ED8", "#DBEAFE", "1.8"),
    eye_off: loadTabler("eye-off", "#B91C1C", "none", "2"),
    scale: loadTabler("scale", "#1D4ED8", "none", "1.9"),
    cpu: loadTabler("cpu", "#0F766E", "#CCFBF1", "1.8"),
    check: loadTabler("circle-check", "#15803D", "#DCFCE7", "1.9"),
    stack: loadTabler("stack", "#0F766E", "#CCFBF1", "1.8"),
    refresh: loadTabler("refresh", "#0F766E", "none", "2.1"),
    ...extraSvgs,
  };
  const out = {};
  for (const [k, svg] of Object.entries(svgs)) {
    out[k] = "image/svg+xml;base64," + Buffer.from(svg, "utf8").toString("base64");
  }
  return out;
}

const ICONS = buildIcons();

function parseMarkup(str, { fontSize = 10, color = "0F172A", fontScale = 1.15, forceBold = true, bold = true } = {}) {
  const runs = [];
  let isBold = forceBold ? true : !!bold;
  let sub = false;
  let sup = false;
  const scaledPt = +(fontSize * fontScale).toFixed(1);
  const tokens = String(str).split(/(<\/?(?:b|sub|sup)>|\n)/g);
  for (const tok of tokens) {
    if (!tok) continue;
    if (tok === "<b>") { isBold = true; continue; }
    if (tok === "</b>") { isBold = forceBold ? true : !!bold; continue; }
    if (tok === "<sub>") { sub = true; continue; }
    if (tok === "</sub>") { sub = false; continue; }
    if (tok === "<sup>") { sup = true; continue; }
    if (tok === "</sup>") { sup = false; continue; }
    if (tok === "\n") {
      if (runs.length > 0) runs[runs.length - 1].options.breakLine = true;
      continue;
    }
    const opts = { fontFace: FONT, fontSize: scaledPt, color, bold: isBold };
    if (sub) opts.subscript = true;
    if (sup) opts.superscript = true;
    runs.push({ text: tok, options: opts });
  }
  return runs;
}

function twoTierRuns(titleMarkup, subMarkup, titlePt = 10.2, subPt = 8.6, opts = {}) {
  const r1 = parseMarkup(titleMarkup, { fontSize: titlePt, color: "0F172A", ...opts });
  if (r1.length > 0) r1[r1.length - 1].options.breakLine = true;
  const r2 = parseMarkup(subMarkup, { fontSize: subPt, color: "334155", ...opts });
  return [...r1, ...r2];
}

class SlideCanvas {
  constructor(slide, pptx, designW, designH, slidePrefix, { fontScale = 1.15, forceBold = true, icons = ICONS } = {}) {
    this.slide = slide;
    this.pptx = pptx;
    this.designW = designW;
    this.designH = designH;
    this.slidePrefix = slidePrefix;
    this.fontScale = fontScale;
    this.forceBold = forceBold;
    this.icons = icons;

    const SLIDE_W = 13.333;
    const SLIDE_H = 7.5;
    this.PAD_X = 0.14;
    this.PAD_Y = 0.08;
    this.SX = (SLIDE_W - 2 * this.PAD_X) / designW;
    this.SY = (SLIDE_H - 2 * this.PAD_Y) / designH;
    this.S_MIN = Math.min(this.SX, this.SY);

    this._seq = 0;
    this.animItems = [];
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

  _textOpts(extra = {}) {
    return { fontScale: this.fontScale, forceBold: this.forceBold, ...extra };
  }

  addIcon(iconName, x, y, wPx, hPx = null, anim = null) {
    const w = +(wPx * this.S_MIN).toFixed(4);
    const h = +((hPx != null ? hPx : wPx) * this.S_MIN).toFixed(4);
    this.slide.addImage({ data: this.icons[iconName], x: this.X(x), y: this.Y(y), w, h, objectName: this._tag(anim) });
  }

  addRect(x, y, w, h, { fill, line = null, lineW = 1.0 } = {}, anim = null) {
    this.slide.addShape(this.pptx.ShapeType.rect, {
      x: this.X(x), y: this.Y(y), w: this.W(w), h: this.H(h),
      fill: { color: fill },
      line: line ? { color: line, width: lineW } : { type: "none" },
      objectName: this._tag(anim),
    });
  }

  addRoundBox(x, y, w, h, { fill, line, lineW = 1.4, dash, rectRadius = 0.08, transparency = 0 }, anim = null) {
    this.slide.addShape(this.pptx.ShapeType.roundRect, {
      x: this.X(x), y: this.Y(y), w: this.W(w), h: this.H(h),
      rectRadius,
      fill: { color: fill, transparency },
      line: line ? { color: line, width: lineW, dashType: dash || "solid" } : { type: "none" },
      objectName: this._tag(anim),
    });
  }

  addBadge(text, x, y, w, h, { fill, line, color, fontSize = 8.2 }, anim = null) {
    this.addRoundBox(x, y, w, h, { fill, line, lineW: 1.3, rectRadius: 0.14 }, anim);
    this.addLabel(text, x + 2, y, w - 4, h, { fontSize, color, align: "center" }, anim);
  }

  addCircleOp(symbol, x, y, sizePx, fontSize = 11.5, anim = null) {
    const d = +(sizePx * this.S_MIN).toFixed(4);
    this.slide.addShape(this.pptx.ShapeType.ellipse, {
      x: this.X(x), y: this.Y(y), w: d, h: d,
      fill: { color: "FFFFFF" }, line: { color: "1E293B", width: 1.5 },
      objectName: this._tag(anim),
    });
    this.slide.addText(parseMarkup(symbol, this._textOpts({ fontSize, color: "0F172A" })), {
      x: this.X(x), y: this.Y(y), w: d, h: d,
      align: "center", valign: "middle", margin: 0,
      objectName: this._tag(anim),
    });
  }

  addInvertedTrapezoidCard({ x, y, w, h, fill, stroke, lineW = 1.5, title, sub, titlePt = 10.0, subPt = 8.6, statusIcon = null, statusSize = 22 }, anim = null) {
    this.slide.addShape(this.pptx.ShapeType.trapezoid, {
      x: this.X(x), y: this.Y(y), w: this.W(w), h: this.H(h),
      flipV: true, fill: { color: fill }, line: { color: stroke, width: lineW },
      objectName: this._tag(anim),
    });
    this.slide.addText(twoTierRuns(title, sub, titlePt, subPt, this._textOpts()), {
      x: this.X(x + 8), y: this.Y(y + 2), w: this.W(w - 16), h: this.H(h - 4),
      align: "center", valign: "middle", margin: 0, paraSpaceAfter: 1,
      objectName: this._tag(anim),
    });
    if (statusIcon) this.addIcon(statusIcon, x + w - statusSize - 11, y + 6, statusSize, statusSize, anim);
  }

  addZone(title, x, y, w, h, { fill, stroke, titleColor, fontSize = 10.6 }, anim = null) {
    this.addRoundBox(x, y, w, h, { fill, line: stroke, lineW: 1.3, dash: "dash", rectRadius: 0.03 }, anim);
    this.slide.addText(parseMarkup(title, this._textOpts({ fontSize, color: titleColor })), {
      x: this.X(x + 10), y: this.Y(y + 5), w: this.W(w - 14), h: this.H(36),
      valign: "top", margin: 0, objectName: this._tag(anim),
    });
  }

  addModuleCard({
    x, y, w, h, fill, stroke, lineW = 1.5,
    title, sub, titlePt = 10.0, subPt = 8.5,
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
      this.addIcon(leftIcon, x + 9, y + (h - ih) / 2, iw, ih, anim);
    }
    if (topIcon) {
      this.addIcon(topIcon, x + (w - topIconSize) / 2, y + topIconY, topIconSize, topIconSize, anim);
    }
    const sIcons = statusIcons || (statusIcon ? [statusIcon] : []);
    sIcons.forEach((ic, idx) => {
      const offsetFromRight = (sIcons.length - 1 - idx) * (statusSize + 4) + statusSize + 6;
      this.addIcon(ic, x + w - offsetFromRight, y + 6, statusSize, statusSize, anim);
    });
    this.slide.addText(twoTierRuns(title, sub, titlePt, subPt, this._textOpts()), {
      x: this.X(x + sl), y: this.Y(y + st), w: this.W(w - sl - sr), h: this.H(h - st - sb),
      align, valign: "middle", margin: 0, paraSpaceAfter: 1,
      objectName: this._tag(anim),
    });
  }

  addLabel(markup, x, y, w, h, { fontSize = 8.8, color = "1E293B", align = "left", bg = null } = {}, anim = null) {
    const opts = {
      x: this.X(x), y: this.Y(y), w: this.W(w), h: this.H(h),
      align, valign: "middle", margin: 0, objectName: this._tag(anim),
    };
    if (bg) opts.fill = { color: bg };
    this.slide.addText(parseMarkup(markup, this._textOpts({ fontSize, color })), opts);
  }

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

      const lineOpts = { color, width, dashType: dashed ? "dash" : "solid" };
      if (isLast) lineOpts.endArrowType = "triangle";

      let dirEffect;
      let opts;
      if (Math.abs(dy) <= Math.abs(dx)) {
        dirEffect = dx >= 0 ? "wipe_r" : "wipe_l";
        opts = { x: this.X(Math.min(x1, x2)), y: this.Y(y1), w: this.W(Math.abs(dx)), h: 0, flipH: dx < 0, line: lineOpts };
      } else {
        dirEffect = dy >= 0 ? "wipe_d" : "wipe_u";
        opts = { x: this.X(x1), y: this.Y(Math.min(y1, y2)), w: 0, h: this.H(Math.abs(dy)), flipV: dy < 0, line: lineOpts };
      }

      const len = Math.hypot(dx, dy);
      const thisDur = Math.max(90, Math.min(240, Math.round(segDur * Math.max(0.7, Math.min(1.5, len / 140)))));
      const segAnim = anim && anim.step != null
        ? { step: anim.step, delay: curDelay, effect: anim.forceFade ? "fade" : dirEffect, dur: thisDur }
        : null;
      opts.objectName = this._tag(segAnim);
      this.slide.addShape(this.pptx.ShapeType.line, opts);
      curDelay += Math.max(60, thisDur - 25);
    }
    return curDelay;
  }
}

// Verified canonical PowerPoint / WPS / LibreOffice Impress OOXML Wipe Direction Pairs
const EFFECT_PRESETS = {
  fade:   { presetID: 10, subtype: 0, filter: "fade" },
  wipe_r: { presetID: 22, subtype: 8, filter: "wipe(left)" },   // Left -> Right (→)
  wipe_d: { presetID: 22, subtype: 1, filter: "wipe(up)" },     // Top -> Bottom (↓)
  wipe_l: { presetID: 22, subtype: 2, filter: "wipe(right)" },  // Right -> Left (←)
  wipe_u: { presetID: 22, subtype: 4, filter: "wipe(down)" },   // Bottom -> Top (↑)
};

function buildTimingXml(slideXml, animItems) {
  if (!animItems || animItems.length === 0) return "";
  const nameToSpid = new Map();
  const re = /<p:cNvPr\b[^>]*\bid="(\d+)"[^>]*\bname="([^"]*)"[^>]*>/g;
  let m;
  while ((m = re.exec(slideXml)) !== null) nameToSpid.set(m[2], m[1]);

  const byStep = new Map();
  const seenSpids = new Set();
  for (const item of animItems) {
    const spid = nameToSpid.get(item.name);
    if (!spid) throw new Error(`Animation target not found in slide XML: ${item.name}`);
    if (seenSpids.has(spid)) throw new Error(`Duplicate animation spid=${spid} for ${item.name}`);
    seenSpids.add(spid);
    if (!byStep.has(item.step)) byStep.set(item.step, []);
    byStep.get(item.step).push({ ...item, spid });
  }

  const steps = [...byStep.keys()].sort((a, b) => a - b);
  let nextId = 3;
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

async function writeAnimatedPptx(outPath, builders, { title = "Animated Framework Diagram", author = "Research Framework" } = {}) {
  const pptx = new PptxGenJS();
  pptx.layout = "LAYOUT_WIDE";
  pptx.author = author;
  pptx.title = title;

  const perSlideAnims = builders.map((fn) => fn(pptx));
  const rawBuf = await pptx.write({ outputType: "nodebuffer" });

  const zip = await JSZip.loadAsync(rawBuf);
  for (let i = 0; i < perSlideAnims.length; i++) {
    const slidePath = `ppt/slides/slide${i + 1}.xml`;
    let xml = await zip.file(slidePath).async("string");
    const timingXml = buildTimingXml(xml, perSlideAnims[i]);
    if (!xml.includes("</p:sld>")) throw new Error(`Unexpected slide XML in ${slidePath}`);
    xml = xml.replace("</p:sld>", timingXml + "</p:sld>");
    zip.file(slidePath, xml);
  }

  fs.mkdirSync(path.dirname(outPath), { recursive: true });
  const finalBuf = await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" });
  fs.writeFileSync(outPath, finalBuf);

  const summary = perSlideAnims
    .map((items, idx) => `Slide ${idx + 1}: ${new Set(items.map((x) => x.step)).size} clicks / ${items.length} animated shapes`)
    .join(" | ");
  console.log(`Wrote ${outPath} (${(finalBuf.length / 1024).toFixed(1)} KB) -> ${summary}`);
}

module.exports = {
  PptxGenJS,
  JSZip,
  FONT,
  ICONS,
  loadTabler,
  buildIcons,
  parseMarkup,
  twoTierRuns,
  SlideCanvas,
  EFFECT_PRESETS,
  buildTimingXml,
  writeAnimatedPptx,
};
