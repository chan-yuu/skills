// 三篇论文动画讲解 → 正式汇报 PPT（每个镜头一页，动画视频铺满页面、进入页面自动播放；讲稿在备注里）
//   node tools/build_deck.js [clipsDir=clips] [out=三篇论文精读_组会汇报.pptx]
const path = require('path');
const fs = require('fs');
const pptxgen = require('pptxgenjs');
const { applyTheme } = require(process.env.PPTX_SKILL + '/scripts/apply_theme.js');

const ROOT = path.resolve(__dirname, '..');
const CLIPS = process.argv[2] || 'clips';
const OUT = process.argv[3] || '三篇论文精读_组会汇报.pptx';
const SUFFIX = process.env.SUFFIX || '';

const THEME = {
  name: 'Formal Navy',
  headFontFace: 'Microsoft YaHei',
  bodyFontFace: 'Microsoft YaHei',
  colors: {
    dk1: '1B2430', lt1: 'FFFFFF', dk2: '1F3864', lt2: 'F2F4F7',
    accent1: '1F3864', accent2: 'A67C00', accent3: '1F5FAD', accent4: '2E7D32',
    accent5: 'C62828', accent6: '7B3FA0', hlink: '1F5FAD', folHlink: '7B3FA0',
  },
};
const HEX = { navy: '1F3864', gold: 'A67C00', ink: '1B2430', sub: '4A5565', dim: '9AA3AE', line: 'D5DAE1',
  panel: 'F2F4F7', opn: '7B3FA0', ice: 'C9D6EA' };

const PAPERS = [
  { n: '11', no: '01', short: 'ConstrainedMimic', full: 'Constrained Whole-Body Tracking for Humanoid Robots',
    authors: 'Morton, Mohnot, Pavone', venue: 'Stanford ASL / NVIDIA · arXiv:2606.00374v2',
    q: '训练好的人形全身跟踪策略，部署时才出现的新约束怎么办？', key: '3.1' },
  { n: '12', no: '02', short: 'Differential HOCBF Safe RL', full: 'Differential High Order Control Barrier Function-Based Safe Reinforcement Learning',
    authors: 'Kong, Xia, Sun, Zhai, Deng, Zhang', venue: '北京理工大学 · IEEE RA-L 10(7), 2025',
    q: '高阶 CBF 的松紧能否随状态学出来，同时保证安全二次规划始终有解？', key: '3.3' },
  { n: '13', no: '03', short: 'AC-MPC', full: 'Actor-Critic Model Predictive Control: Differentiable Optimization meets Reinforcement Learning for Agile Flight',
    authors: 'Romero, Aljalbout, Song, Scaramuzza', venue: 'UZH Robotics and Perception Group',
    q: '能否既有 MPC 的结构与在线重规划，又有强化学习直接优化任务的灵活性？', key: '3.2' },
];
const NAV = ['现状', '痛点', '为何不行', '洞察', '设计', '证据', '局限'];

const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE'; // 13.333 × 7.5
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = '三篇论文精读 · 组会汇报';
const C = pres.SchemeColor;

// ---------------------------------------------------------------- 版式
pres.defineSlideMaster({
  title: 'DARK_TITLE', background: { color: HEX.navy },
  objects: [
    { placeholder: { options: { name: 'title', type: 'title', x: 0.8, y: 1.3, w: 11.7, h: 1.3, fontSize: 38, bold: true, align: 'left',
      color: C.background1, valign: 'bottom', margin: 0 }, text: '' } },
    { placeholder: { options: { name: 'body', type: 'body', x: 0.8, y: 2.75, w: 11.7, h: 0.6, fontSize: 20, align: 'left', valign: 'top',
      color: HEX.ice, margin: 0 }, text: '' } },
  ],
});
pres.defineSlideMaster({
  title: 'SECTION', background: { color: HEX.navy },
  objects: [
    { placeholder: { options: { name: 'title', type: 'title', x: 0.8, y: 2.35, w: 6.4, h: 1.6, fontSize: 30, bold: true, align: 'left',
      color: C.background1, valign: 'top', margin: 0 }, text: '' } },
  ],
});
pres.defineSlideMaster({
  title: 'CONTENT', background: { color: 'FFFFFF' },
  objects: [
    { placeholder: { options: { name: 'title', type: 'title', x: 0.6, y: 0.4, w: 12.1, h: 0.7, fontSize: 28, bold: true, align: 'left',
      color: C.accent1, valign: 'middle', margin: 0 }, text: '' } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: HEX.dim, align: 'right' },
});
pres.defineSlideMaster({
  title: 'SHOT', background: { color: 'FFFFFF' },
  objects: [
    { placeholder: { options: { name: 'title', type: 'title', x: 0.55, y: 0.3, w: 7.0, h: 0.55, fontSize: 22, bold: true, align: 'left',
      color: C.accent1, valign: 'middle', margin: 0 }, text: '' } },
  ],
});

function img(p) { return path.join(ROOT, p); }

// ---------------------------------------------------------------- 封面
function cover(shots) {
  const s = pres.addSlide({ masterName: 'DARK_TITLE', sectionTitle: '开场' });
  s.addText('三篇论文精读：安全约束、可微优化与强化学习', { placeholder: 'title', align: 'left', bold: true });
  s.addText('ConstrainedMimic  ·  Differential HOCBF Safe RL  ·  AC-MPC', { placeholder: 'body', align: 'left' });
  s.addText('组会汇报  ·  2026 年 11 月', { x: 0.8, y: 3.4, w: 6, h: 0.4, fontSize: 14, color: HEX.dim, margin: 0, isTextBox: true });
  // 三张代表画面
  PAPERS.forEach((p, i) => {
    const sh = shots[p.n].find(x => x.id === p.key) || shots[p.n][0];
    const w = 3.75, x = 0.8 + i * 3.97, y = 4.45;
    s.addImage({ path: img(sh.poster), x, y, w, h: w * 9 / 16, objectName: `cover_img_${i}` });
  });
  s.addNotes('开场：本次汇报精读三篇论文，三篇都在回答同一类问题——怎样把结构化的控制（控制屏障函数 CBF、模型预测控制 MPC）和学习型控制结合起来。每页的动画都会自动播放，讲稿在备注里。');
}

// ---------------------------------------------------------------- 目录
function agenda(shots) {
  const s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: '开场' });
  s.addText('汇报内容', { placeholder: 'title', align: 'left', bold: true });
  PAPERS.forEach((p, i) => {
    const x = 0.6 + i * 4.1, y = 1.45, w = 3.85;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 5.25, fill: { color: HEX.panel }, line: { color: HEX.line, width: 0.75 },
      rectRadius: 0.08, objectName: `agenda_card_${i}` });
    const sh = shots[p.n].find(x2 => x2.id === p.key) || shots[p.n][0];
    s.addImage({ path: img(sh.poster), x: x + 0.2, y: y + 0.2, w: w - 0.4, h: (w - 0.4) * 9 / 16, objectName: `agenda_img_${i}` });
    s.addText(p.no, { x: x + 0.2, y: y + 2.45, w: 0.9, h: 0.6, fontSize: 30, bold: true, color: C.accent2, margin: 0, isTextBox: true });
    s.addText(p.short, { x: x + 1.05, y: y + 2.45, w: w - 1.25, h: 0.6, fontSize: 17, bold: true, color: C.accent1, margin: 0,
      valign: 'middle', isTextBox: true });
    s.addText(p.q, { x: x + 0.2, y: y + 3.2, w: w - 0.4, h: 1.0, fontSize: 14, color: C.text1, margin: 0, valign: 'top', isTextBox: true });
    s.addText(`${p.authors}\n${p.venue}`, { x: x + 0.2, y: y + 4.25, w: w - 0.4, h: 0.8, fontSize: 11, color: HEX.sub, margin: 0,
      valign: 'bottom', isTextBox: true });
  });
  s.addNotes('三篇论文依次讲解，每篇约 20 分钟的内容，结构相同：现状、痛点、现有方法为何不行、洞察、设计、证据、局限。最后做三篇对比和对本人课题的启示。');
}

// ---------------------------------------------------------------- 阅读框架
function framework() {
  const s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: '开场' });
  s.addText('阅读框架：论证闭环', { placeholder: 'title', align: 'left', bold: true });
  const n = NAV.length, w = 1.55, gap = 0.18, x0 = (13.333 - (n * w + (n - 1) * gap)) / 2, y = 2.0;
  NAV.forEach((t, i) => {
    const x = x0 + i * (w + gap);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.85, fill: { color: i === 3 ? HEX.navy : HEX.panel },
      line: { color: i === 3 ? HEX.navy : HEX.line, width: 1 }, rectRadius: 0.08, objectName: `loop_${i}` });
    s.addText(t, { x, y, w, h: 0.85, fontSize: 16, bold: true, align: 'center', valign: 'middle',
      color: i === 3 ? 'FFFFFF' : HEX.ink, margin: 0, isTextBox: true });
    if (i < n - 1) s.addShape(pres.shapes.LINE, { x: x + w + 0.02, y: y + 0.425, w: gap - 0.04, h: 0, line: { color: HEX.dim, width: 1.25, endArrowType: 'triangle' } });
  });
  // 回扣箭头
  const xl = x0 + w / 2, xr = x0 + (n - 1) * (w + gap) + w / 2;
  s.addShape(pres.shapes.LINE, { x: xr, y: y + 0.85, w: 0, h: 0.45, line: { color: HEX.dim, width: 1.25 } });
  s.addShape(pres.shapes.LINE, { x: xl, y: y + 1.3, w: xr - xl, h: 0, line: { color: HEX.dim, width: 1.25 } });
  s.addShape(pres.shapes.LINE, { x: xl, y: y + 0.88, w: 0, h: 0.42, flipV: true, line: { color: HEX.dim, width: 1.25, endArrowType: 'triangle' } });
  s.addText('局限回扣痛点，形成闭环', { x: xl, y: y + 1.35, w: xr - xl, h: 0.35, fontSize: 12, color: HEX.sub, align: 'center', margin: 0, isTextBox: true });

  const items = [
    ['页面右上', '进度条标出当前页处在闭环的哪一环'],
    ['我们的观点', '紫色标签：批判与推断，和论文原意严格区分'],
    ['示意仿真', '出处标注“示意仿真（非论文数据）”的动画是我们写的小仿真，只用来讲原理'],
    ['原文出处', '页面左下角给出对应章节、式号、图表号，便于会后复核'],
  ];
  items.forEach(([k, v], i) => {
    const yy = 4.25 + i * 0.62;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 1.4, y: yy, w: 1.7, h: 0.42, rectRadius: 0.06,
      fill: { color: k === '我们的观点' ? HEX.opn : HEX.panel }, line: { color: k === '我们的观点' ? HEX.opn : HEX.line, width: 0.75 } });
    s.addText(k, { x: 1.4, y: yy, w: 1.7, h: 0.42, fontSize: 13, bold: true, align: 'center', valign: 'middle', margin: 0,
      color: k === '我们的观点' ? 'FFFFFF' : HEX.navy, isTextBox: true });
    s.addText(v, { x: 3.35, y: yy, w: 8.6, h: 0.42, fontSize: 15, valign: 'middle', margin: 0, color: HEX.ink, isTextBox: true });
  });
  s.addNotes('每篇论文都按这个闭环来讲：先讲现状和痛点，再讲现有方法为什么不行，然后是作者的洞察、设计和实验证据，最后用局限回扣痛点。批判性的内容统一标紫色“我们的观点”。');
}

// ---------------------------------------------------------------- 分节页
function section(p, shots) {
  const s = pres.addSlide({ masterName: 'SECTION', sectionTitle: p.short });
  s.addText(p.no, { x: 0.8, y: 0.9, w: 3, h: 1.2, fontSize: 66, bold: true, color: HEX.gold, margin: 0, isTextBox: true });
  s.addText(p.full, { placeholder: 'title', align: 'left', bold: true });
  s.addText(p.authors, { x: 0.8, y: 4.1, w: 6.4, h: 0.4, fontSize: 15, color: HEX.ice, margin: 0, isTextBox: true });
  s.addText(p.venue, { x: 0.8, y: 4.5, w: 6.4, h: 0.4, fontSize: 13, color: HEX.dim, margin: 0, isTextBox: true });
  s.addText([{ text: '核心问题  ', options: { bold: true, color: HEX.gold } }, { text: p.q, options: { color: 'FFFFFF' } }],
    { x: 0.8, y: 5.35, w: 6.4, h: 1.0, fontSize: 16, margin: 0, valign: 'top', isTextBox: true });
  // 右侧：章节目录
  const chs = [];
  shots.forEach(sh => { if (!chs.find(c => c.ch === sh.ch)) chs.push({ ch: sh.ch, name: sh.chapter, n: 0 }); chs.find(c => c.ch === sh.ch).n++; });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.75, y: 0.9, w: 4.8, h: 5.7, rectRadius: 0.08, fill: { color: '2A4677' }, line: { color: '2A4677' } });
  s.addText('本篇结构', { x: 8.15, y: 1.15, w: 4, h: 0.45, fontSize: 15, bold: true, color: HEX.gold, margin: 0, isTextBox: true });
  chs.forEach((c, i) => {
    const yy = 1.75 + i * 0.52;
    s.addText(`第 ${c.ch} 章`, { x: 8.15, y: yy, w: 1.0, h: 0.42, fontSize: 13, color: HEX.ice, margin: 0, valign: 'middle', isTextBox: true });
    s.addText(c.name, { x: 9.15, y: yy, w: 2.6, h: 0.42, fontSize: 14, color: 'FFFFFF', margin: 0, valign: 'middle', isTextBox: true });
    s.addText(`${c.n} 页`, { x: 11.6, y: yy, w: 0.7, h: 0.42, fontSize: 11, color: HEX.dim, margin: 0, align: 'right', valign: 'middle', isTextBox: true });
  });
  s.addNotes(`第 ${Number(p.no)} 篇：${p.full}。作者 ${p.authors}，${p.venue}。核心问题：${p.q}`);
}

// ---------------------------------------------------------------- 镜头页
function shotSlide(p, sh, total) {
  const s = pres.addSlide({ masterName: 'SHOT', sectionTitle: p.short });
  const W = 13.333, H = 7.5;
  s.addMedia({ type: 'video', path: img(sh.mp4), cover: 'data:image/png;base64,' + fs.readFileSync(img(sh.poster)).toString('base64'), x: 0, y: 0, w: W, h: H, objectName: `anim_${p.n}_${sh.id}` });
  s.addText(`${sh.id}  ${sh.title}`, { placeholder: 'title', align: 'left', bold: true });
  s.addText(`${p.short}  ·  第 ${sh.ch} 章 ${sh.chapter}`, { x: 0.55, y: 0.86, w: 7.0, h: 0.3, fontSize: 11, color: HEX.sub,
    margin: 0, valign: 'middle', isTextBox: true, objectName: 'chapter_label' });
  // 进度（闭环七格）
  const cw = 0.72, cg = 0.05, cx0 = W - 0.5 - (NAV.length * cw + (NAV.length - 1) * cg);
  const act = sh.ch === 0 ? [] : (sh.ch === 8 ? [0, 1, 2, 3, 4, 5, 6] : sh.nav);
  NAV.forEach((t, i) => {
    const on = act.includes(i);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: cx0 + i * (cw + cg), y: 0.36, w: cw, h: 0.3, rectRadius: 0.05,
      fill: { color: on ? HEX.navy : 'FFFFFF' }, line: { color: on ? HEX.navy : HEX.line, width: 0.75 }, objectName: `nav_${i}` });
    s.addText(t, { x: cx0 + i * (cw + cg), y: 0.36, w: cw, h: 0.3, fontSize: 10, align: 'center', valign: 'middle', margin: 0,
      color: on ? 'FFFFFF' : HEX.dim, bold: on, isTextBox: true });
  });
  if (sh.opinion) {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: W - 0.5 - 1.35, y: 0.8, w: 1.35, h: 0.34, rectRadius: 0.06,
      fill: { color: HEX.opn }, line: { color: HEX.opn }, objectName: 'opinion_tag' });
    s.addText('我们的观点', { x: W - 0.5 - 1.35, y: 0.8, w: 1.35, h: 0.34, fontSize: 12, bold: true, color: 'FFFFFF', align: 'center',
      valign: 'middle', margin: 0, isTextBox: true });
  }
  const src = (sh.src || sh.sb_src || '').replace(/^原文\s*/, '');
  if (src && src !== '—') s.addText(`原文  ${src}`, { x: 0.55, y: 7.02, w: 10.5, h: 0.3, fontSize: 10, color: HEX.sub, margin: 0, valign: 'middle',
    isTextBox: true, objectName: 'source' });
  s.slideNumber = { x: 12.25, y: 7.02, w: 0.6, h: 0.3, fontSize: 10, color: HEX.dim, align: 'right' };
  s.addNotes(`【${p.short} ${sh.id} ${sh.title}】动画 ${sh.dur.toFixed(0)} 秒，按讲稿语速播放\n\n` +
    sh.lines.map(l => l.text).join('\n'));
}

// ---------------------------------------------------------------- 三篇对比
function compare() {
  const s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: '总结' });
  s.addText('三篇对比', { placeholder: 'title', align: 'left', bold: true });
  const hdr = (t) => ({ text: t, options: { bold: true, color: 'FFFFFF', fill: { color: HEX.navy }, align: 'center', valign: 'middle' } });
  const rh = (t) => ({ text: t, options: { bold: true, color: HEX.navy, fill: { color: HEX.panel }, valign: 'middle' } });
  const c = (t, o = {}) => ({ text: t, options: Object.assign({ color: HEX.ink, valign: 'middle' }, o) });
  const rows = [
    [hdr(''), hdr('ConstrainedMimic'), hdr('Differential HOCBF Safe RL'), hdr('AC-MPC')],
    [rh('核心问题'), c('部署时出现训练时未知的新约束'), c('手工类 K 函数带来保守性；输入受限时 QP 可能无解'), c('MPC 的代价要手工设计；端到端 RL 没有先验')],
    [rh('关键洞察'), c('跟踪栈的输入、输出两侧，是不改策略就能插入安全层的接口；CBF 要建在接触约束模型上'),
      c('让 α 前乘可学习的 p(x)；约束激活时，可行性等价于 p 的一个区间'), c('让 RL 直接学 MPC 的二次代价；把 MPC 作为演员的最后一层')],
    [rh('设计'), c('约束重定向 + 运动学滤波 + 动力学滤波，任务一致的层级目标'), c('可微高阶 CBF-QP 层 + 定理 1 可行区间 + 用 Q 值训练 p'),
      c('神经代价图 + 可微 MPC + 模型预测价值扩展 MPVE')],
    [rh('主要证据'), c('Fig.3/4、Table 1、真机 Fig.8'), c('图 3–8，仅仿真'), c('表 I 风扰、图 7、表 IV 真机')],
    [rh('我们的主要质疑'), c('动力学滤波只在双脚支撑下评估；基线只有“无滤波”', { color: HEX.opn }),
      c('p₁ 的时间导数项缺失，前向不变性证明不完整；基线少', { color: HEX.opn }), c('图 7 的公平性存疑；缺少 N=2 的结构消融', { color: HEX.opn })],
  ];
  s.addTable(rows, { x: 0.6, y: 1.35, w: 12.1, colW: [1.75, 3.45, 3.45, 3.45], rowH: [0.5, 0.85, 1.25, 0.95, 0.6, 0.95],
    fontSize: 13, fontFace: 'Microsoft YaHei', border: { type: 'solid', pt: 0.75, color: HEX.line }, margin: 0.08 });
  s.addNotes('三篇的对比。最后一行的质疑都是我们的观点，详见各篇第 7 章。');
}

// ---------------------------------------------------------------- 共同线索与启示
function synthesis() {
  const s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: '总结' });
  s.addText('共同线索：结构化控制层放在哪里', { placeholder: 'title', align: 'left', bold: true });
  // 光谱轴
  const y = 2.05, x0 = 1.2, x1 = 12.1;
  s.addShape(pres.shapes.LINE, { x: x0, y, w: x1 - x0, h: 0, line: { color: HEX.navy, width: 2.5, endArrowType: 'triangle' } });
  s.addText('策略之外（外挂）', { x: x0 - 0.2, y: y + 0.12, w: 2.6, h: 0.35, fontSize: 12, color: HEX.sub, margin: 0, isTextBox: true });
  s.addText('策略之内（内嵌）', { x: x1 - 2.4, y: y + 0.12, w: 2.4, h: 0.35, fontSize: 12, color: HEX.sub, margin: 0, align: 'right', isTextBox: true });
  const pts = [
    { x: 2.6, t: 'ConstrainedMimic', d: '策略训练完不动，部署时在输入、输出两侧挂 CBF 安全过滤' },
    { x: 6.65, t: 'Differential HOCBF', d: 'CBF-QP 做成可微层接在策略后面，和策略一起训练松紧 p(x)' },
    { x: 10.7, t: 'AC-MPC', d: 'MPC 本身就是演员的最后一层，RL 学的是它的代价' },
  ];
  pts.forEach((q, i) => {
    s.addShape(pres.shapes.OVAL, { x: q.x - 0.14, y: y - 0.14, w: 0.28, h: 0.28, fill: { color: HEX.gold }, line: { color: 'FFFFFF', width: 1.5 } });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: q.x - 1.85, y: y + 0.6, w: 3.7, h: 1.45, rectRadius: 0.08,
      fill: { color: HEX.panel }, line: { color: HEX.line, width: 0.75 }, objectName: `thread_${i}` });
    s.addText(q.t, { x: q.x - 1.7, y: y + 0.7, w: 3.4, h: 0.4, fontSize: 15, bold: true, color: HEX.navy, margin: 0, isTextBox: true });
    s.addText(q.d, { x: q.x - 1.7, y: y + 1.1, w: 3.4, h: 0.85, fontSize: 13, color: HEX.ink, margin: 0, valign: 'top', isTextBox: true });
  });
  s.addText('对本人课题（机械臂 + 动态障碍物 + 不确定性下的 CBF）的启示', { x: 0.6, y: 4.5, w: 12, h: 0.45, fontSize: 18, bold: true,
    color: HEX.navy, margin: 0, isTextBox: true });
  const tips = [
    ['任务一致的过滤目标', '修正量按任务层级分配，而不是平等对待所有关节（ConstrainedMimic）'],
    ['可学习的松紧 + 可行区间', '类 K 函数随状态变化；输入受限下先判断 QP 可行性（Differential HOCBF）'],
    ['可微优化层 + 评论家', '优化器管短期约束，评论家管长期回报（AC-MPC）'],
  ];
  tips.forEach(([k, v], i) => {
    const yy = 5.1 + i * 0.58;
    s.addShape(pres.shapes.OVAL, { x: 0.65, y: yy + 0.09, w: 0.26, h: 0.26, fill: { color: HEX.navy }, line: { color: HEX.navy } });
    s.addText(String(i + 1), { x: 0.65, y: yy + 0.09, w: 0.26, h: 0.26, fontSize: 10, bold: true, color: 'FFFFFF', align: 'center', valign: 'middle', margin: 0, isTextBox: true });
    s.addText([{ text: k + '：', options: { bold: true, color: HEX.navy } }, { text: v, options: { color: HEX.ink } }],
      { x: 1.1, y: yy, w: 11.5, h: 0.45, fontSize: 15, margin: 0, valign: 'middle', isTextBox: true });
  });
  s.addNotes('三篇的共同线索：把 CBF、MPC 这样的结构化控制层和学习结合，区别在于这一层放在策略之外、之后还是之内。对本人课题的启示见下半部分。');
}

function closing() {
  const s = pres.addSlide({ masterName: 'DARK_TITLE', sectionTitle: '总结' });
  s.addText('谢谢  ·  欢迎讨论', { placeholder: 'title', align: 'left', bold: true });
  s.addText('各页动画的讲稿见备注；论文原图版权归原作者，仅用于组会学习', { placeholder: 'body', align: 'left' });
}

// ---------------------------------------------------------------- 组装
(async () => {
  const shots = {};
  for (const p of PAPERS) shots[p.n] = JSON.parse(fs.readFileSync(path.join(ROOT, CLIPS, p.n + SUFFIX, 'shots.json'), 'utf8'));
  pres.addSection({ title: '开场' });
  cover(shots); agenda(shots); framework();
  for (const p of PAPERS) {
    pres.addSection({ title: p.short });
    section(p, shots[p.n]);
    for (const sh of shots[p.n]) shotSlide(p, sh);
  }
  pres.addSection({ title: '总结' });
  compare(); synthesis(); closing();
  await pres.writeFile({ fileName: path.join(ROOT, OUT) });
  await applyTheme(path.join(ROOT, OUT), THEME);
  console.log('wrote', OUT);
})();
