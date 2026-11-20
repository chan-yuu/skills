# spec.js 的写法（实验汇报与论文精读通用）

一份汇报的全部内容写在 `assets/spec.js` 里：PPT（`build_deck.py`）和讲稿（`build_doc.js`）都从它生成，两者经 `scripts/export_spec.js` 的 `collect()` 读到的是同一份页面内容。完整范例：`example_box/assets/spec.js`。

## 1. 整体结构

```js
module.exports = {
  meta: {
    template: '../muban.pptx',          // 相对 spec.js；缺省或文件不存在时用 skill 的 assets/template_zgca.pptx
    title: '搬箱任务中的身体接触安全', subtitle: '训练时改奖励与执行时安全过滤',
    reporter: 'ChenYun', date: '2026.11.19',
    citation: '论文精读时写完整引用（GB/T 7714），显示在讲稿首页',
    coverNotes: '封面备注', tocNotes: '完整目录页备注', endNotes: '结尾页备注（≥ 30 字）',
  },
  assets: { fig: 'fig', eq: 'eq', dia: 'dia', vid: 'vid' },   // 相对 spec.js 的素材目录
  sections: [ { name: '一、问题与任务', items: ['研究问题', '搬箱任务', ...] }, ... ],  // items = 本节页面标题，必须与 slide 的 title 一致
  doc: { story: [...], readNotes: [...], qaIntro: '...', qa: [...], paperIssues: ['原文笔误', ...], glossary: [[术语, 白话, 英文], ...], sources: [...] },
  build(api) { ... },
};
```

## 2. build(api) 里能用的函数

```js
const { toc, slide, placeCol, table, chart, stats, steps, P, H, L, T, CALL, E, ARR, FIGB, IMG, VID, GAP, MX, CW, TOP, C } = api;
```

| 函数 | 作用 |
|---|---|
| `toc(i, notes)` | 第 i 节开始前的目录页（当前节高亮），notes 是这一节的导语（也进讲稿） |
| `slide({ sec, title, sub, sum, notes })` | 一页正文：sec = 第几节（0 起），title = 页面标题，sub = 标题下的斜体问题，sum = 底部红色结论，notes = 完整讲解 |
| `placeCol(s, blocks, x, w, y0?, y1?)` | 在 (x, y0) 起、宽 w 的栏里从上到下排块；高度按字数估算，超出会报 OVERFLOW / CHECK |
| `table(s, rows, x, y, w, colW, fs, { alignNum, highlight })` | 表：首行深蓝底白字；`highlight: [[行, 列]]` 的格子红色粗体；格子里可以用行内标记 |
| `chart(s, { x, y, w, h, cats, series: [{ name, values, color }], max, major, unit })` | 原生柱状图（可编辑）；颜色用 `C.blue` / `C.red` / `C.black` / `C.grey` |
| `stats(s, { x, y, w, h, cols, numSize, items: [{ num, unit, cap, color }] })` | 数字卡片：大号数字（默认 36 磅）+ 一句说明；color 为 `'blue'` / `'red'` / `'black'`，红色卡片浅红底 |
| `steps(s, { x, y, w, textH, items: [{ title, text, key }] })` | 步骤条：编号圆圈 + 连线 + 标题 + 一句说明；`key: true` 的一步用红色 |

坐标常量：`MX = 0.6`（左边距）、`CW = 12.13`（内容宽）、`TOP = 1.92`（内容区顶）、内容区底 6.62，底部结论在 6.78。

## 3. 块（放进 placeCol）

| 写法 | 含义 |
|---|---|
| `P('一段话', { fs, color, align })` | 段落，18 号黑字，支持行内标记；`\n` 分成几段 |
| `H('小标题')` | 页内小标题，深蓝粗体 20 号 |
| `L('引导词：', '后文')` | 深蓝粗体引导词 + 正文（一页最多用一两处） |
| `T('第一行\n第二行', { bullet: true })` | 多行文字或列表 |
| `CALL('强调的话', { tone: 'blue' / 'red' })` | 强调框：浅蓝 / 浅红底 + 左侧色条；放关键设置、重要提醒或论文的完整引用；`\n` 分段 |
| `E('eqname', k)` | 公式图 `assets/eq/eqname.png`，k 为缩放（默认 1） |
| `FIGB('name', maxH, { cap })` | 结果图或原文图 `assets/fig/name.png`，按栏宽放，高度不超过 maxH；`cap` 是图下一行 16 号斜体图注（原文图写“论文图 3：……”） |
| `IMG('name', 宽度, { cap })` | 示意图 `assets/dia/name.png`，按给定宽度（英寸）放；可带图注（“根据论文图 2 重画”） |
| `VID('x.mp4', maxH, { desc, cap })` | 视频 `assets/vid/x.mp4`，封面帧 `assets/vid/x.png`；desc 进讲稿，cap 是页面上的图注 |
| `ARR()` / `GAP(h)` | 向下箭头 / 留白 |

## 4. 行内标记（页面、表格、卡片说明、讲稿里都能用）

| 标记 | 效果 | 用在哪里 |
|---|---|---|
| `[[文字]]` | 深蓝粗体 | 关键词、术语首次出现、表里“通过”这类正常结果 |
| `{{文字}}` | 红色粗体 | 要强调的结果、问题、未通过的数 |
| `**文字**` | 加粗（颜色不变） | 段首的阶段名（“**放箱阶段**　……”）、编号 |
| `__文字__` | 斜体 | 限定、提醒（“__以上均为离线计算，闭环中的效果尚未测试。__”） |

## 5. 讲稿里的答疑（doc.qa，可选）

```js
qa: [
  { q: '问题', short: '简答（一两句）', a: [
      '### 小节标题',
      '- 列表项（支持行内标记）',
      '# 编号项（连续的 # 行是一个编号列表）',
      '普通段落',
  ] },
]
```
放在讲稿附录 A；`qaIntro` 写在附录开头，说明哪些内容来自汇报截止以后的实验。

## 6. 讲稿里的原文笔误（doc.paperIssues，论文精读用）

```js
paperIssues: ['式 (12) 的第二项写成 r̂_t，按含义应为 ĉ_t；讲稿按正文含义整理。', ...]
```
放在讲稿附录“原文中需要注意的写法”；PPT 页面上不展开，备注里提一句。
