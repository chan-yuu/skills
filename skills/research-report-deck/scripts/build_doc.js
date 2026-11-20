#!/usr/bin/env node
// 用法：node build_doc.js <spec.js> <输出.docx>
// 从与 PPT 相同的 spec 生成讲稿（页面内容用 export_spec.js 的 collect() 收集，与 PPT 完全一致）：
//   每页 = 本页问题 / 本页结论（红色）+ 页面内容（文字、公式、图、视频封面、柱状图数据、表、数字卡片、步骤）+ 讲解（备注全文）
//   附录：答疑（doc.qa，复习用）、原文中需要注意的写法（doc.paperIssues，论文精读用）、术语（doc.glossary）、出处（doc.sources）。
// 行内标记与 PPT 相同：[[深蓝加粗]] {{红色加粗}} **加粗** __斜体__。需要 docx（NODE_PATH 指向装有 docx 的 node_modules）。
const fs = require('fs');
const path = require('path');
const D = require('docx');
const { collect } = require('./export_spec.js');
const { Document, Packer, Paragraph, TextRun, ImageRun, HeadingLevel, AlignmentType, Table, TableRow, TableCell,
  WidthType, ShadingType, BorderStyle, LevelFormat, TableOfContents, Footer, PageNumber } = D;

const [specPath, OUT] = process.argv.slice(2);
if (!specPath || !OUT) { console.error('用法: node build_doc.js <spec.js> <out.docx>'); process.exit(1); }
const J = collect(specPath);
const { FIG, EQ, DIA, VID } = { FIG: J.assets.fig, EQ: J.assets.eq, DIA: J.assets.dia, VID: J.assets.vid };
const FONT = { ascii: 'Microsoft YaHei', hAnsi: 'Microsoft YaHei', eastAsia: 'Microsoft YaHei' };
const BLUE = '072C7F', RED = 'C00000', LIGHT = 'E6ECF7', LIGHT_RED = 'FBEAEA', CW = 9638;
const SECTIONS = J.sections, m = J.meta, d = J.doc || {};

// ---- 页面：目录页的备注作为节导语
const intros = {}, slides = [];
for (const pg of J.pages) {
  if (pg.type === 'toc') intros[pg.cur] = pg.notes;
  else slides.push(pg);
}

// ---- 行内标记
const TOKEN = /(\[\[.+?\]\]|\{\{.+?\}\}|\*\*.+?\*\*|__.+?__)/;
function runs(s, base = {}) {
  const out = [];
  for (const part of String(s).split(TOKEN)) {
    if (!part) continue;
    if (part.startsWith('[[')) out.push(new TextRun({ text: part.slice(2, -2), font: FONT, ...base, bold: true, color: BLUE }));
    else if (part.startsWith('{{')) out.push(new TextRun({ text: part.slice(2, -2), font: FONT, ...base, bold: true, color: RED }));
    else if (part.startsWith('**')) out.push(new TextRun({ text: part.slice(2, -2), font: FONT, ...base, bold: true }));
    else if (part.startsWith('__')) out.push(new TextRun({ text: part.slice(2, -2), font: FONT, ...base, italics: true }));
    else out.push(new TextRun({ text: part, font: FONT, ...base }));
  }
  return out;
}
const plain = (s) => String(s).replace(/\[\[|\]\]|\{\{|\}\}|\*\*|__/g, '');

// ---- docx 工具
function pngSize(f) { const b = fs.readFileSync(f); return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) }; }
const run = (text, o = {}) => new TextRun({ text, font: FONT, ...o });
const P = (children, o = {}) => new Paragraph({ children: Array.isArray(children) ? children : runs(children), spacing: { after: 120, line: 360 }, ...o });
let listInst = 1;   // 每个编号列表单独一个 instance，从 1 开始编号
const newList = () => ++listInst;
const bullet = (t, ref = 'bul', inst = 1) => new Paragraph({ children: runs(t), numbering: { reference: ref, level: 0, instance: inst }, spacing: { after: 60, line: 340 } });
const label = (t) => new Paragraph({ children: [run(t, { bold: true, color: BLUE, size: 22 })], spacing: { before: 180, after: 80 } });
const caption = (t) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 100 }, children: [run(t, { size: 18, color: '595959' })] });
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
const border = { style: BorderStyle.SINGLE, size: 4, color: 'BFC8D8' };
const borders = { top: border, bottom: border, left: border, right: border };
function shaded(paragraphs, fill = LIGHT, bar = BLUE) {
  const none = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' };
  return new Table({ width: { size: CW, type: WidthType.DXA }, columnWidths: [CW], rows: [new TableRow({ children: [
    new TableCell({ width: { size: CW, type: WidthType.DXA }, borders: { top: none, bottom: none, right: none, left: { style: BorderStyle.SINGLE, size: 24, color: bar } },
      shading: { fill, type: ShadingType.CLEAR, color: 'auto' }, margins: { top: 100, bottom: 100, left: 180, right: 180 }, children: paragraphs })] })] });
}
function table(rows, widths, fsz = 19, hl = []) {
  const tot = widths.reduce((a, b) => a + b, 0);
  const H = new Set(hl.map(([i, j]) => `${i},${j}`));
  return new Table({ width: { size: tot, type: WidthType.DXA }, columnWidths: widths, rows: rows.map((r, i) => new TableRow({ tableHeader: i === 0,
    children: r.map((c, j) => new TableCell({ width: { size: widths[j], type: WidthType.DXA }, borders, margins: { top: 60, bottom: 60, left: 100, right: 100 },
      shading: i === 0 ? { fill: BLUE, type: ShadingType.CLEAR, color: 'auto' } : (i % 2 === 0 ? { fill: 'F3F6FB', type: ShadingType.CLEAR, color: 'auto' } : undefined),
      children: String(c).split('\n').map(line => new Paragraph({ children:
        i === 0 ? [run(plain(line), { bold: true, color: 'FFFFFF', size: fsz })]
          : H.has(`${i},${j}`) ? [run(plain(line), { bold: true, color: RED, size: fsz })]
            : runs(line, { size: fsz, bold: j === 0 }) })) })) })) });
}
const evenWidths = (n, first = 0.3) => { const w0 = Math.round(CW * first); const rest = Math.floor((CW - w0) / (n - 1)); return [w0, ...Array(n - 1).fill(rest)]; };
const H1 = (t, brk = true) => new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: brk, children: [run(t)] });
const H2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [run(t)] });

function blocks(list) {
  const out = [];
  for (const b of list) {
    if (b.t === 'para') b.s.split('\n').forEach(l => out.push(P(l)));
    else if (b.t === 'head') out.push(P(runs(b.s, { bold: true, color: BLUE })));
    else if (b.t === 'lead') out.push(P([run(b.lead, { bold: true, color: BLUE }), ...runs(b.rest)]));
    else if (b.t === 'text') { if (b.bullet) b.s.split('\n').forEach(l => out.push(bullet(l))); else b.s.split('\n').forEach(l => out.push(P(l))); }
    else if (b.t === 'call') { out.push(shaded(b.s.split('\n').map(l => P(l, { spacing: { after: 0, line: 340 } })), b.tone === 'red' ? LIGHT_RED : LIGHT, b.tone === 'red' ? RED : BLUE)); out.push(P('')); }
    else if (b.t === 'eq') out.push(img(path.join(EQ, b.img + '.png'), 16, 0.62));
    else if (b.t === 'fig') { out.push(img(path.join(FIG, b.img + '.png'), 16)); if (b.cap) out.push(caption(plain(b.cap))); }
    else if (b.t === 'img') { out.push(img(path.join(DIA, b.img + '.png'), 16)); if (b.cap) out.push(caption(plain(b.cap))); }
    else if (b.t === 'vid') {
      const poster = path.join(VID, (b.poster || b.file.replace(/\.mp4$/, '')) + '.png');
      if (fs.existsSync(poster)) out.push(img(poster, 14));
      out.push(caption(`▶ PPT 中为视频：${b.file}${b.desc ? '（' + b.desc + '）' : ''}${b.cap ? '；' + plain(b.cap) : ''}`));
    }
    else if (b.t === 'arrow') out.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 40 }, children: [run('↓', { bold: true, color: BLUE })] }));
  }
  return out;
}

// ---- 正文
const out = [];
out.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 600, after: 200 }, children: [run(`${m.title} 讲稿`, { bold: true, size: 44, color: BLUE })] }));
if (m.subtitle) out.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120 }, children: [run(m.subtitle, { size: 28 })] }));
if (m.citation) out.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120 }, children: [run(m.citation, { size: 20, italics: true })] }));
out.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 360 }, children: [run(`与汇报 PPT 逐页对应 ｜ 汇报人：${m.reporter} ｜ ${m.date}`, { size: 20, color: '595959' })] }));
out.push(label('怎么读这份讲稿'));
['每个二级标题对应 PPT 的一页内容页，标题与 PPT 页面标题一致。',
 '每页分三部分：「本页要点」是这一页要回答的问题和底部结论（红字，与 PPT 底部一致）；「页面内容」按 PPT 上的顺序列出文字、公式、图、视频和表，颜色和加粗也与 PPT 一致；「讲解」是完整的口头讲解。',
 'PPT 里的视频在这里用封面帧代替，并注明视频文件名；柱状图在这里给出数据表。',
 ...(d.qa && d.qa.length ? ['附录 A「答疑」整理了汇报后可能被问到的问题和回答，供复习用。'] : []),
 ...(d.readNotes || [])].forEach(t => out.push(bullet(t)));
if (d.story && d.story.length) { out.push(label('汇报主线')); const k = newList(); d.story.forEach(t => out.push(bullet(t, 'num', k))); }
out.push(new TableOfContents('目录', { hyperlink: true, headingStyleRange: '1-2' }));

let lastSec = -1;
for (const s of slides) {
  if (s.sec !== lastSec) {
    out.push(H1(SECTIONS[s.sec].name));
    if (intros[s.sec]) out.push(P(intros[s.sec]));
    lastSec = s.sec;
  }
  out.push(H2(s.title));
  const pts = [];
  if (s.sub) pts.push(new Paragraph({ children: [run('本页问题：', { bold: true, color: BLUE }), ...runs(s.sub, { italics: true })], spacing: { after: 40, line: 340 } }));
  if (s.sum) pts.push(new Paragraph({ children: [run('本页结论：', { bold: true, color: BLUE }), run(plain(s.sum), { bold: true, color: RED })], spacing: { after: 40, line: 340 } }));
  if (pts.length) out.push(shaded(pts));
  out.push(label('页面内容'));
  for (const it of s.items) {
    if (it.kind === 'col') out.push(...blocks(it.blocks));
    else if (it.kind === 'table') {
      const n = it.rows[0].length;
      const tot = it.colW.reduce((a, b) => a + b, 0);
      const widths = it.colW.map(w => Math.floor(CW * w / tot));
      out.push(table(it.rows, widths, 19, (it.opt || {}).highlight || [])); out.push(P(''));
      void n;
    } else if (it.kind === 'chart') {
      const rows = [['', ...it.series.map(se => se.name)], ...it.cats.map((c, i) => [c, ...it.series.map(se => String(se.values[i]))])];
      out.push(P([run('柱状图数据：', { bold: true, color: BLUE }), run(it.unit || '')]));
      out.push(table(rows, evenWidths(rows[0].length, 0.34))); out.push(P(''));
    } else if (it.kind === 'stats') {
      out.push(P([run('数字卡片：', { bold: true, color: BLUE })]));
      it.items.forEach(x => out.push(bullet(`${x.color === 'red' ? '{{' : '[['}${x.num}${x.unit || ''}${x.color === 'red' ? '}}' : ']]'}　${x.cap}`)));
    } else if (it.kind === 'steps') {
      out.push(P([run('步骤：', { bold: true, color: BLUE })]));
      const k = newList();
      it.items.forEach(x => out.push(bullet(`[[${plain(x.title)}]]${x.text ? '　' + x.text : ''}`, 'num', k)));
    }
  }
  out.push(label('讲解'));
  (s.notes || '').split('\n\n').forEach(t => out.push(P(t)));
}

// ---- 附录
let ap = 0; const AP = 'ABCDEFG';
if (d.qa && d.qa.length) {
  out.push(H1(`附录 ${AP[ap++]}　答疑（复习用）`));
  if (d.qaIntro) out.push(P(d.qaIntro));
  d.qa.forEach((x, qi) => {
    out.push(H2(`问题 ${qi + 1}　${x.q}`));
    if (x.short) out.push(shaded([P([run('简答：', { bold: true, color: BLUE }), ...runs(x.short)], { spacing: { after: 0, line: 340 } })]));
    let prevNum = false, k = 0;
    for (const line of x.a) {
      const isNum = line.startsWith('# ');
      if (isNum && !prevNum) k = newList();
      prevNum = isNum;
      if (line.startsWith('### ')) out.push(P(runs(line.slice(4), { bold: true, color: BLUE }), { spacing: { before: 160, after: 80, line: 360 } }));
      else if (line.startsWith('- ')) out.push(bullet(line.slice(2)));
      else if (isNum) out.push(bullet(line.slice(2), 'num', k));
      else out.push(P(line));
    }
  });
}
if (d.paperIssues && d.paperIssues.length) {
  out.push(H1(`附录 ${AP[ap++]}　原文中需要注意的写法`));
  out.push(P('下面是论文原文中的笔误或前后不一致之处；PPT 和讲稿中的公式、说法按正文含义整理。'));
  d.paperIssues.forEach(t => out.push(bullet(t)));
}
if (d.glossary && d.glossary.length) {
  out.push(H1(`附录 ${AP[ap++]}　术语的白话解释`));
  out.push(table([['术语', '白话解释', '英文'], ...d.glossary], [2200, 5238, 2200]));
}
if (d.sources && d.sources.length) {
  out.push(H1(`附录 ${AP[ap++]}　数据出处`));
  d.sources.forEach(t => out.push(bullet(t)));
}

const doc = new Document({
  styles: {
    default: { document: { run: { font: FONT, size: 22 } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { size: 32, bold: true, color: BLUE, font: FONT }, paragraph: { spacing: { before: 240, after: 200 }, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { size: 28, bold: true, color: '000000', font: FONT }, paragraph: { spacing: { before: 360, after: 160 }, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [
    { reference: 'bul', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 560, hanging: 280 } } } }] },
    { reference: 'num', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 560, hanging: 320 } } } }] },
  ] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, right: 1134, bottom: 1134, left: 1134 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 18, color: '808080' })] })] }) },
    children: out,
  }],
});
Packer.toBuffer(doc).then(buf => { fs.writeFileSync(OUT, buf); console.log('wrote', OUT, `${slides.length} 个内容页`); });
