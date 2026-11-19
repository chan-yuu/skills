// 论文汇报 PPT 通用库（v3 版式）。由 build_deck.js 调用：buildDeck(spec, outPath)
// 版式要点：章节名 24 号 / 页面标题 20 号 / 正文 18 号 / 最小 16 号；全部 Microsoft YaHei；
// 开头完整目录 + 每节前高亮目录；正文为「引导词 + 公式图 + ↓」的推理链；底部居中一句话结论；每页带完整备注。
const fs = require('fs');
const path = require('path');
const pptxgen = require('pptxgenjs');

const FONT = 'Microsoft YaHei';
const C = { navy: '13324B', teal: '1F6F8B', text: '1B1F24', grey: '7F7F7F', dim: 'A6A6A6', line: 'C9D3DC', alt: 'EEF3F7', orange: 'D9822B' };
const W = 13.333, MX = 0.6, CW = W - 2 * MX, TOP = 1.8, BOT = 6.6, EQS = 1.05;

function pngSize(f) { const b = fs.readFileSync(f); return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) }; }
function tlen(s) { let n = 0; for (const ch of s) n += /[\u0000-ÿ]/.test(ch) ? 0.55 : 1; return n; }
function textH(s, w, fsz) { const cpl = Math.max(1, Math.floor(w * 72 / fsz)); const lines = s.split('\n').reduce((a, l) => a + Math.max(1, Math.ceil(tlen(l) / cpl)), 0); return lines * fsz * 1.45 / 72 + 0.06; }

function buildDeck(spec, outPath, opts = {}) {
  const base = spec.__dir || process.cwd();
  const FIG = path.resolve(base, spec.assets.fig), EQ = path.resolve(base, spec.assets.eq);
  const SECTIONS = spec.sections;
  const warnings = [];
  const pres = new pptxgen();
  pres.layout = 'LAYOUT_WIDE';
  pres.theme = { headFontFace: FONT, bodyFontFace: FONT };
  pres.title = spec.meta.deckTitle || `${spec.meta.paper} 论文汇报`; pres.author = spec.meta.reporter || '';

  const joined = (b) => b.runs ? b.runs.map(r => r.text).join('') : b.s;
  function blockH(b, w) {
    if (b.t === 'text') { const fsz = b.fs || 18; return textH(joined(b), b.bullet ? w - 0.4 : w, fsz) + (b.bullet ? 0.12 * joined(b).split('\n').length + 0.1 : 0); }
    if (b.t === 'eq') { const { w: pw, h: ph } = pngSize(path.join(EQ, b.img + '.png')); let iw = pw / 200 * EQS * (b.k || 1), ih = ph / 200 * EQS * (b.k || 1); if (iw > w) ih *= w / iw; return ih; }
    if (b.t === 'fig') { const { w: pw, h: ph } = pngSize(path.join(FIG, b.img + '.png')); let ih = w * ph / pw; if (b.maxH && ih > b.maxH) ih = b.maxH; return ih; }
    if (b.t === 'ph' || b.t === 'gap') return b.h;
    return 0;
  }
  function placeCol(s, blocks, x, w, y0 = TOP, y1 = BOT) {
    const gap = 0.1; const total = blocks.reduce((a, b) => a + blockH(b, w), 0) + gap * (blocks.length - 1);
    const over = total - (y1 - y0);
    if (over > 0.3) warnings.push(`OVERFLOW「${s._title}」超出 ${over.toFixed(2)} in（必须压缩内容或拆页）`);
    else if (over > 0.05) warnings.push(`CHECK「${s._title}」估算略超 ${over.toFixed(2)} in（估算偏保守，渲染后目检确认即可）`);
    let y = y0;
    for (const b of blocks) {
      const h = blockH(b, w);
      if (b.t === 'text') {
        if (b.runs) {
          s.addText(b.runs.map(r => ({ text: r.text, options: { bold: !!r.bold, color: r.color || b.color || C.text, fontFace: FONT, fontSize: b.fs || 18 } })), { x, y, w, h, valign: 'top', margin: 0, isTextBox: true, align: b.align || 'left' });
        } else {
          const paras = b.s.split('\n');
          s.addText(paras.map((p, i) => ({ text: p, options: { breakLine: i < paras.length - 1, bullet: b.bullet ? { indent: 18 } : false } })),
            { x, y, w, h, fontFace: FONT, fontSize: b.fs || 18, color: b.color || C.text, bold: !!b.bold, align: b.align || 'left', valign: 'top', margin: 0, paraSpaceAfter: 4, isTextBox: true });
        }
      } else if (b.t === 'eq') {
        const f = path.join(EQ, b.img + '.png'); const { w: pw, h: ph } = pngSize(f);
        let iw = pw / 200 * EQS * (b.k || 1), ih = ph / 200 * EQS * (b.k || 1); if (iw > w) { ih *= w / iw; iw = w; }
        s.addImage({ path: f, x: b.center ? x + (w - iw) / 2 : x + 0.25, y, w: iw, h: ih, altText: b.img });
      } else if (b.t === 'fig') {
        const f = path.join(FIG, b.img + '.png'); const { w: pw, h: ph } = pngSize(f);
        let iw = w, ih = w * ph / pw; if (b.maxH && ih > b.maxH) { ih = b.maxH; iw = ih * pw / ph; }
        s.addImage({ path: f, x: x + (w - iw) / 2, y, w: iw, h: ih, altText: b.img });
      } else if (b.t === 'ph') {
        s.addText(`此处插入：${b.file}`, { x, y, w, h, fontFace: FONT, fontSize: 16, color: C.grey, align: 'center', valign: 'middle', margin: 0, isTextBox: true });
      }
      y += h + gap;
    }
  }
  function table(s, rows, x, y, w, colW, fsz = 16) {
    const data = rows.map((r, i) => r.map((c, j) => ({ text: c, options: { bold: i === 0 || j === 0, color: i === 0 ? 'FFFFFF' : C.text, fill: { color: i === 0 ? C.navy : (i % 2 ? 'FFFFFF' : C.alt) }, fontFace: FONT, fontSize: Math.max(16, fsz), valign: 'middle' } })));
    s.addTable(data, { x, y, w, colW, border: { type: 'solid', pt: 0.75, color: C.line }, margin: 0.06, autoPage: false });
  }
  // 目录：cur = -1 为完整目录；cur = i 时高亮第 i 节，其余变灰
  function toc(cur, notes) {
    const s = pres.addSlide(); s.background = { color: 'FFFFFF' };
    s.addText('目录', { x: MX, y: 0.25, w: 4, h: 0.5, fontFace: FONT, fontSize: 24, bold: true, color: C.navy, margin: 0, isTextBox: true });
    const cpl = Math.floor((CW - 0.35) * 72 / 16);
    let pitches = SECTIONS.map(sec => 0.5 + Math.ceil(tlen(sec.items.join('   ·   ')) / cpl) * 0.33 + 0.15);
    const tot = pitches.reduce((a, b) => a + b, 0); if (tot > 5.9) pitches = pitches.map(p => p * 5.9 / tot);
    let yy = 1.0;
    SECTIONS.forEach((sec, i) => {
      const y = yy, pitch = pitches[i]; yy += pitch; const on = cur < 0 || cur === i;
      if (cur === i) s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: MX - 0.15, y: y - 0.06, w: CW + 0.3, h: pitch - 0.04, rectRadius: 0.08, fill: { color: C.alt }, line: { color: C.alt } });
      s.addText(sec.name, { x: MX, y, w: CW, h: 0.45, fontFace: FONT, fontSize: 24, bold: on, color: on ? C.navy : C.dim, margin: 0, valign: 'middle', isTextBox: true });
      s.addText(sec.items.join('   ·   '), { x: MX + 0.35, y: y + 0.47, w: CW - 0.35, h: pitch - 0.55, fontFace: FONT, fontSize: 16, color: on ? '404040' : C.dim, margin: 0, valign: 'top', isTextBox: true });
    });
    s.addNotes(notes);
  }
  // 内容页：sec 章节序号，title 短标题，sub 承上启下的一句（可空），sum 底部结论，notes 完整讲解
  function slide(o) {
    if (!o.notes || o.notes.length < 80) warnings.push(`NOTES「${o.title}」备注过短或缺失`);
    if (!SECTIONS[o.sec].items.includes(o.title)) warnings.push(`TOC「${o.title}」不在 sections[${o.sec}].items 中`);
    const s = pres.addSlide(); s._title = o.title; s.background = { color: 'FFFFFF' };
    s.addText(SECTIONS[o.sec].name, { x: MX, y: 0.22, w: CW, h: 0.5, fontFace: FONT, fontSize: 24, bold: true, color: C.teal, margin: 0, valign: 'middle', isTextBox: true });
    s.addText(o.title, { x: MX, y: 0.76, w: CW, h: 0.42, fontFace: FONT, fontSize: 20, bold: true, color: C.navy, margin: 0, valign: 'middle', isTextBox: true });
    if (o.sub) s.addText(o.sub, { x: MX, y: 1.24, w: CW, h: 0.42, fontFace: FONT, fontSize: 18, color: C.text, margin: 0, valign: 'middle', isTextBox: true });
    if (o.sum) s.addText(o.sum, { x: MX, y: 6.74, w: CW, h: 0.5, fontFace: FONT, fontSize: 18, bold: true, color: C.navy, align: 'center', valign: 'middle', margin: 0, isTextBox: true });
    s.addNotes(o.notes || '');
    return s;
  }
  const R = (text, bold, color) => ({ text, bold, color });
  const api = {
    toc, slide, placeCol, table, C, W, MX, CW, TOP, BOT,
    L: (lead, rest, extra = {}) => ({ t: 'text', runs: [R(lead, true, C.teal), R(rest)], ...extra }),
    T: (s, extra = {}) => ({ t: 'text', s, ...extra }),
    E: (img, k, extra = {}) => ({ t: 'eq', img, k, ...extra }),
    ARR: (txt = '↓') => ({ t: 'text', s: txt, align: 'center', color: C.teal, bold: true }),
    PH: (file, h) => ({ t: 'ph', file, h }),
    FIGB: (img, maxH) => ({ t: 'fig', img, maxH }),
    GAP: (h) => ({ t: 'gap', h }),
  };

  // 封面
  const m = spec.meta;
  {
    const s = pres.addSlide(); s.background = { color: C.navy };
    s.addText(m.venueLine, { x: 0.9, y: 1.2, w: 10, h: 0.45, fontFace: FONT, fontSize: 18, color: 'A9C6DA', margin: 0, isTextBox: true });
    s.addText(m.paper, { x: 0.9, y: 1.75, w: 11.5, h: 1.0, fontFace: FONT, fontSize: 48, bold: true, color: 'FFFFFF', margin: 0, isTextBox: true });
    s.addText(m.titleCn, { x: 0.9, y: 2.75, w: 11.5, h: 0.7, fontFace: FONT, fontSize: 28, color: 'FFFFFF', margin: 0, isTextBox: true });
    s.addText(m.citation, { x: 0.9, y: 3.75, w: 11.5, h: 1.2, fontFace: FONT, fontSize: 16, color: 'D6E4EE', valign: 'top', margin: 0, isTextBox: true });
    s.addText([{ text: `汇报人：${m.reporter}`, options: { breakLine: true } }, { text: `日期：${m.date}` }], { x: 0.9, y: 5.5, w: 6, h: 0.9, fontFace: FONT, fontSize: 18, color: 'FFFFFF', margin: 0, paraSpaceAfter: 4, isTextBox: true });
    s.addNotes(m.coverNotes || '');
  }
  toc(-1, m.tocNotes || '');
  spec.build(api);
  return pres.writeFile({ fileName: outPath }).then(() => warnings);
}

module.exports = { buildDeck, FONT, C };
