#!/usr/bin/env node
// 把 spec.js 导出成 JSON（页面、块、表、图表、备注），交给 build_deck.py（python-pptx + 模板）渲染。
// 用法：node export_spec.js <spec.js> > spec.json
// spec 的写法见 references/spec_api.md：toc / slide / placeCol / table / chart / stats / steps，块有 P H L T CALL E ARR FIGB IMG VID GAP。
// build_doc.js 也用这里的 collect() 收集页面，保证 PPT 和讲稿读到的是同一份内容。
const path = require('path');

function collect(specPath) {
const spec = require(path.resolve(specPath));
const base = path.dirname(path.resolve(specPath));
const A = spec.assets || {};
const abs = (k, d) => path.resolve(base, A[k] || d);
const pages = [];
let cur = null;
const api = {
  // 版面常量（与 build_deck.py 的模板配置一致，供 spec 计算坐标）
  MX: 0.6, CW: 12.13, W: 13.333, TOP: 1.92, BOT: 6.62,
  C: { blue: '072C7F', red: 'C00000', black: '000000', grey: '7F7F7F' },
  toc: (i, notes) => { pages.push({ type: 'toc', cur: i, notes: notes || '' }); },
  slide: (o) => { cur = { type: 'slide', ...o, items: [] }; pages.push(cur); return cur; },
  placeCol: (s, blocks, x, w, y0, y1) => { s.items.push({ kind: 'col', blocks, x, w, y0, y1 }); },
  table: (s, rows, x, y, w, colW, fs, opt) => { s.items.push({ kind: 'table', rows, x, y, w, colW, fs: fs || 16, opt: opt || {} }); },
  chart: (s, o) => { s.items.push({ kind: 'chart', ...o }); },
  stats: (s, o) => { s.items.push({ kind: 'stats', ...o }); },     // 数字卡片 {x, y, w, h, cols, items:[{num, unit, cap, color}]}
  steps: (s, o) => { s.items.push({ kind: 'steps', ...o }); },     // 步骤条 {x, y, w, items:[{title, text, key}]}
  P: (s, extra = {}) => ({ t: 'para', s, ...extra }),          // 段落，支持行内标记
  H: (s, extra = {}) => ({ t: 'head', s, ...extra }),          // 页内小标题（深蓝加粗）
  L: (lead, rest, extra = {}) => ({ t: 'lead', lead, rest, ...extra }),
  T: (s, extra = {}) => ({ t: 'text', s, ...extra }),
  CALL: (s, extra = {}) => ({ t: 'call', s, ...extra }),         // 强调框：浅底 + 左侧色条，tone: 'blue' | 'red'
  E: (img, k, extra = {}) => ({ t: 'eq', img, k: k || 1, ...extra }),
  ARR: (txt = '↓') => ({ t: 'arrow', s: txt }),
  FIGB: (img, maxH, extra = {}) => ({ t: 'fig', img, maxH, ...extra }),
  IMG: (img, w, extra = {}) => ({ t: 'img', img, w, ...extra }),
  VID: (file, maxH, extra = {}) => ({ t: 'vid', file, maxH, ...extra }),
  PH: (file, h) => ({ t: 'ph', file, h }),
  GAP: (h) => ({ t: 'gap', h }),
};
spec.build(api);
return {
  meta: spec.meta, sections: spec.sections, doc: spec.doc || {}, style: spec.style || {},
  assets: { fig: abs('fig', 'fig'), eq: abs('eq', 'eq'), dia: abs('dia', 'dia'), vid: abs('vid', 'vid') },
  template: spec.meta.template ? path.resolve(base, spec.meta.template) : null,
  pages,
};
}

module.exports = { collect };
if (require.main === module) {
  const specPath = process.argv[2];
  if (!specPath) { console.error('用法: node export_spec.js <spec.js>'); process.exit(1); }
  process.stdout.write(JSON.stringify(collect(specPath), null, 1));
}
