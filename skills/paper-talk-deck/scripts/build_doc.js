#!/usr/bin/env node
// 用法：node build_doc.js <spec.js> <输出.docx>
// 从与 PPT 相同的 spec 生成讲稿：每页 = 本页要点（问题/结论）+ 页面内容（文字/公式/图/表）+ 讲解（备注全文）
// 需要 docx（NODE_PATH 指向安装了 docx 的 node_modules）
const fs = require('fs');
const path = require('path');
const D = require('docx');
const { Document, Packer, Paragraph, TextRun, ImageRun, HeadingLevel, AlignmentType, Table, TableRow, TableCell,
  WidthType, ShadingType, BorderStyle, LevelFormat, TableOfContents, Footer, PageNumber } = D;

const [specPath, OUT] = process.argv.slice(2);
if (!specPath || !OUT) { console.error('用法: node build_doc.js <spec.js> <out.docx>'); process.exit(1); }
const spec = require(path.resolve(specPath));
const base = path.dirname(path.resolve(specPath));
const FIG = path.resolve(base, spec.assets.fig), EQ = path.resolve(base, spec.assets.eq);
const FONT = { ascii: 'Microsoft YaHei', hAnsi: 'Microsoft YaHei', eastAsia: 'Microsoft YaHei' };
const ACC = '1F4E79', TEAL = '1F6F8B', SOFT = 'EAF1F8', CW = 9638;
const SECTIONS = spec.sections, m = spec.meta, d = spec.doc || {};

// ---- 用收集型 API 执行 spec.build，得到每页内容
const slides = [], intros = {};
const api = {
  MX: 0.6, CW: 12.133, W: 13.333, TOP: 1.8, BOT: 6.6, C: { teal: TEAL },
  toc: (i, notes) => { intros[i] = notes; },
  slide: (o) => { const s = { ...o, blocks: [] }; slides.push(s); return s; },
  placeCol: (s, blocks) => { s.blocks.push(...blocks); },
  table: (s, rows) => { s.blocks.push({ t: 'table', rows }); },
  L: (lead, rest) => ({ t: 'lead', lead, rest }),
  T: (s, extra = {}) => ({ t: 'text', s, ...extra }),
  E: (img) => ({ t: 'eq', img }),
  ARR: () => ({ t: 'arrow' }),
  PH: (file) => ({ t: 'ph', file }),
  FIGB: (img, maxH) => ({ t: 'fig', img }),
  GAP: () => ({ t: 'gap' }),
};
spec.build(api);

// ---- docx 工具
function pngSize(f) { const b = fs.readFileSync(f); return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) }; }
const run = (text, o = {}) => new TextRun({ text, font: FONT, ...o });
const P = (children, o = {}) => new Paragraph({ children: Array.isArray(children) ? children : [run(children)], spacing: { after: 120, line: 360 }, ...o });
const bullet = (t, ref = 'bul') => new Paragraph({ children: [run(t)], numbering: { reference: ref, level: 0 }, spacing: { after: 60, line: 340 } });
const label = (t) => new Paragraph({ children: [run(t, { bold: true, color: ACC, size: 22 })], spacing: { before: 180, after: 80 } });
function img(file, maxWcm, scale) {
  const { w, h } = pngSize(file);
  let wpx, hpx;
  if (scale) { wpx = w / 200 * 96 * scale; hpx = h / 200 * 96 * scale; } else { wpx = maxWcm / 2.54 * 96; hpx = wpx * h / w; }
  const maxpx = maxWcm / 2.54 * 96; if (wpx > maxpx) { hpx *= maxpx / wpx; wpx = maxpx; }
  const maxh = 20 / 2.54 * 96; if (hpx > maxh) { wpx *= maxh / hpx; hpx = maxh; }
  return new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 60, after: 60 },
    children: [new ImageRun({ type: 'png', data: fs.readFileSync(file), transformation: { width: Math.round(wpx), height: Math.round(hpx) },
      altText: { title: path.basename(file), description: path.basename(file), name: path.basename(file) } })] });
}
const border = { style: BorderStyle.SINGLE, size: 4, color: 'BFBFBF' };
const borders = { top: border, bottom: border, left: border, right: border };
const none = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' };
function box(lines) {
  return new Table({ width: { size: CW, type: WidthType.DXA }, columnWidths: [CW], rows: [new TableRow({ children: [
    new TableCell({ width: { size: CW, type: WidthType.DXA }, borders: { top: none, bottom: none, left: none, right: none },
      shading: { fill: SOFT, type: ShadingType.CLEAR, color: 'auto' }, margins: { top: 100, bottom: 100, left: 180, right: 180 },
      children: lines.map(([k, v]) => new Paragraph({ children: [run(k, { bold: true, color: ACC }), run(v)], spacing: { after: 40, line: 340 } })) })] })] });
}
function table(rows, widths, fsz = 19) {
  const tot = widths.reduce((a, b) => a + b, 0);
  return new Table({ width: { size: tot, type: WidthType.DXA }, columnWidths: widths, rows: rows.map((r, i) => new TableRow({ tableHeader: i === 0,
    children: r.map((c, j) => new TableCell({ width: { size: widths[j], type: WidthType.DXA }, borders, margins: { top: 60, bottom: 60, left: 100, right: 100 },
      shading: i === 0 ? { fill: 'D9E2F3', type: ShadingType.CLEAR, color: 'auto' } : undefined,
      children: String(c).split('\n').map(line => new Paragraph({ children: [run(line, { bold: i === 0 || j === 0, size: fsz })] })) })) })) });
}
const isFormulaFig = (name) => (d.formulaFigs || []).includes(name);

// ---- 正文
const out = [];
out.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 600, after: 200 }, children: [run(`${m.paper} 讲稿`, { bold: true, size: 44, color: ACC })] }));
out.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120 }, children: [run(m.titleCn, { size: 28 })] }));
out.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 360 }, children: [run(`与汇报 PPT 逐页对应 ｜ 汇报人：${m.reporter} ｜ ${m.date}`, { size: 20, color: '595959' })] }));
out.push(label('论文'));
out.push(P(m.citation));
out.push(label('怎么读这份讲稿'));
['每个二级标题对应 PPT 的一页内容页，标题与 PPT 页面标题一致。',
 '每页分三部分：「本页要点」给出这一页要回答的问题和结论；「页面内容」按 PPT 上的顺序列出文字、公式、图和表；「讲解」是完整的口头讲解，把页面上的内容连成一条推理链。',
 '公式按论文原文给出，个别原文写法有误的地方按正文含义整理，并在讲解和附录中说明。',
 'PPT 中需要自绘的示意图以 drawio 文件给出，这里注明了位置。'].forEach(t => out.push(bullet(t)));
if (d.mainline && d.mainline.length) { out.push(label('全文主线')); d.mainline.forEach(t => out.push(bullet(t, 'num'))); }
out.push(new TableOfContents('目录', { hyperlink: true, headingStyleRange: '1-2' }));

let lastSec = -1;
for (const s of slides) {
  if (s.sec !== lastSec) {
    out.push(new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true, children: [run(SECTIONS[s.sec].name)] }));
    if (intros[s.sec]) out.push(P(intros[s.sec]));
    lastSec = s.sec;
  }
  out.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: [run(s.title)] }));
  const pts = [];
  if (s.sub) pts.push(['本页问题：', s.sub]);
  if (s.sum) pts.push(['本页结论：', s.sum]);
  if (pts.length) out.push(box(pts));
  out.push(label('页面内容'));
  for (const b of s.blocks) {
    if (b.t === 'lead') out.push(P([run(b.lead, { bold: true, color: TEAL }), run(b.rest)]));
    else if (b.t === 'text') { if (b.bullet) b.s.split('\n').forEach(l => out.push(bullet(l))); else out.push(P(b.s)); }
    else if (b.t === 'eq') out.push(img(path.join(EQ, b.img + '.png'), 16, 0.62));
    else if (b.t === 'fig') out.push(img(path.join(FIG, b.img + '.png'), isFormulaFig(b.img) ? 10 : 16));
    else if (b.t === 'arrow') out.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 40 }, children: [run('↓', { bold: true, color: TEAL })] }));
    else if (b.t === 'ph') out.push(P([run('配图：', { bold: true, color: TEAL }), run(`${b.file}（自绘示意图，见 drawio 文件夹）`)]));
    else if (b.t === 'table') { const n = b.rows[0].length; const w0 = Math.round(CW * (n === 3 ? 0.36 : 0.22)); const rest = Math.floor((CW - w0) / (n - 1)); out.push(table(b.rows, [w0, ...Array(n - 1).fill(rest)])); out.push(P('')); }
  }
  out.push(label('讲解'));
  (s.notes || '').split('\n\n').forEach(t => out.push(P(t)));
}

// ---- 附录
let ap = 0; const AP = 'ABCDEFG';
if (d.terms && d.terms.length) {
  out.push(new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true, children: [run(`附录 ${AP[ap++]}　术语中英对照`)] }));
  out.push(table([['中文', '英文', '位置'], ...d.terms], [3400, 4600, 1638]));
}
if (d.paperIssues && d.paperIssues.length) {
  out.push(new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true, children: [run(`附录 ${AP[ap++]}　原文中需要注意的写法`)] }));
  d.paperIssues.forEach(t => out.push(bullet(t)));
}

const doc = new Document({
  styles: {
    default: { document: { run: { font: FONT, size: 22 } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { size: 32, bold: true, color: ACC, font: FONT }, paragraph: { spacing: { before: 240, after: 200 }, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { size: 28, bold: true, color: '262626', font: FONT }, paragraph: { spacing: { before: 360, after: 160 }, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [
    { reference: 'bul', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 560, hanging: 280 } } } }] },
    { reference: 'num', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 560, hanging: 320 } } } }] },
  ] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1134, right: 1134 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 18, color: '7F7F7F' })] })] }) },
    children: out,
  }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(OUT, b); console.log('wrote', OUT, `${slides.length} 个内容页`); });
