# spec.js 写法参考

一篇论文 = 一个 `spec.js`。PPT（`build_deck.js`）和讲稿 docx（`build_doc.js`）都从它生成。完整范例：`references/example_PIGDreamer/spec.js`（用户确认满意的最终版）。

## 1. 顶层结构

```js
module.exports = {
  meta: {
    paper: 'PIGDreamer',                       // 封面大字，也用于讲稿标题
    titleCn: '特权信息引导的安全世界模型',       // 封面中文副标题
    venueLine: 'ICML 2025 论文汇报',            // 封面第一行
    citation: 'Dongchi Huang, ... [C]//Proceedings of ... PMLR 267, 2025.',  // 完整引用
    reporter: 'ChenYun',
    date: '2026.10.29',
    coverNotes: '封面备注：这篇论文做什么，今天按哪几部分讲',
    tocNotes: '完整目录页的备注：每一部分讲什么',
  },
  assets: { fig: 'assets/fig', eq: 'assets/eq' },   // 相对 spec.js 的目录：原文图、公式图（PNG）
  sections: [                                         // 目录：节名 + 本节各页标题（必须与 slide 的 title 完全一致、顺序一致）
    { name: '一、部分可观测与特权信息', items: ['从 MDP 到 POMDP', 'CPOMDP 与信念价值', '特权信息', '已有方法与问题'] },
    // ...
  ],
  doc: {                                              // 只给讲稿 docx 用
    mainline: ['全文主线第 1 条', '...'],
    terms: [['中文', 'English', '位置'], ...],        // 术语中英对照
    paperIssues: ['式 (12) 第二项原文写作 r̂_t，按含义应为 ĉ_t ...'],   // 原文写法问题
    formulaFigs: ['comp'],                           // 属于「原文图」但其实是公式框的图，docx 中缩小显示
  },
  build(api) {
    const { toc, slide, placeCol, table, L, T, E, ARR, PH, FIGB, GAP, MX, CW, TOP } = api;
    // 按顺序：toc(0, ...) → 第一节各页 → toc(1, ...) → 第二节各页 → ...
  },
};
```

封面和完整目录（toc(-1)）由库自动生成，`build` 里从 `toc(0, ...)` 开始写。

## 2. API

| 函数 | 作用 |
|---|---|
| `toc(i, notes)` | 第 i 节开始前的高亮目录页（i 从 0 开始）；notes = 本节要回答什么问题 |
| `slide({ sec, title, sub, sum, notes })` | 新建内容页，返回页面对象 s。`sec` 节序号；`title` 短标题；`sub` 承上启下句（可省）；`sum` 底部结论；`notes` 完整讲解（段落之间空一行 `\n\n`） |
| `placeCol(s, blocks, x, w, y0 = TOP, y1 = BOT)` | 在 (x, y0) 起、宽 w 的一列里，从上到下依次放置 blocks |
| `table(s, rows, x, y, w, colW, fontSize = 16)` | 原生表格；rows[0] 为表头；单元格内可用 `\n` 换行；字号不小于 16 |
| 常量 | `MX = 0.6`（左右边距）、`CW = 12.13`（内容宽）、`TOP = 1.8`、`BOT = 6.6`（内容区上下界，单位英寸） |

### block 类型

| 写法 | 含义 | 说明 |
|---|---|---|
| `L('现实：', '智能体只能得到观测 z。')` | 引导词句 | 引导词青色粗体，后文黑色 18 号；推理链的基本单元 |
| `T('普通段落')` / `T('a\nb', { bullet: true })` / `T('...', { fs: 16 })` | 普通文字 / 项目符号列表 / 指定字号 | `fs` 不得小于 16 |
| `E('eq5')` / `E('thm', 1.1, { center: true })` | 公式图（assets/eq/eq5.png） | 第二个参数为缩放（默认 1）；默认左对齐缩进 0.25 in |
| `FIGB('fig1', 3.4)` | 原文图（assets/fig/fig1.png） | 第二个参数为最大高度（英寸）；宽度占满本列 |
| `ARR()` | 居中的「↓」 | 推理链中两个环节之间的过渡 |
| `PH('d1_非对称actor-critic.drawio', 4.4)` | drawio 占位提示 | 第二个参数为占位高度 |
| `GAP(0.1)` | 空白 | |

## 3. 常用页面版式

**A. 单列推理链（理论、损失函数页）**
```js
const s = slide({ sec: 0, title: 'CPOMDP 与信念价值', sub: '在信念上定义约束优化问题，并看它的价值如何递推。',
  sum: '信念空间的价值递推需要对观测求期望，这是部分可观测的主要难点。', notes: '……' });
placeCol(s, [
  L('目标：', '在信念上最大化长期回报，同时约束长期代价（式 2）。'),
  E('eq2a'), E('eq2b'),
  L('求解：', '价值满足信念空间的 Bellman 方程（式 3）。'),
  E('eq3'),
  L('难点：', '要对所有可能的观测 z 求和，且每个 z 对应不同的新信念。'),
], MX, CW);
```

**B. 左推理链 + 右 drawio 占位**
```js
const lw = 7.3;
placeCol(s, [ L('出发点：', '...'), E('eq3'), ARR(), L('ACPOMDP：', '...'), E('eq5'), E('eq6') ], MX, lw);
placeCol(s, [ PH('d1_非对称actor-critic.drawio', 4.4) ], MX + lw + 0.4, CW - lw - 0.4);
```

**C. 原文大图 + 下方解释（框架图、流程图页）**
```js
placeCol(s, [ FIGB('fig2', 3.2), L('流程：', '...'), L('约束：', '...') ], MX, CW);
```

**D. 文字 + 表格**
```js
placeCol(s, [ L('想法：', '...'), L('来源：', '...') ], MX, CW, TOP, TOP + 1.7);
table(s, [['特权信息', '维度', '含义'], ['hazards', '(n, 3)', '危险区的相对位置']], MX, TOP + 1.75, CW, [4.8, 2.2, CW - 7.0], 16);
```

**E. 左图右文（实验页）**
```js
const lw = 7.0;
placeCol(s, [ FIGB('fig5', 4.6) ], MX, lw);
placeCol(s, [ L('Guard：', '...'), L('Safety-Gymnasium：', '...') ], MX + lw + 0.4, CW - lw - 0.4, TOP + 0.2);
```

**F. 两列文字（实验设定、结论与局限）**
```js
const w2 = (CW - 0.5) / 2;
placeCol(s, [ L('任务：', ''), T('...\n...', { bullet: true }) ], MX, w2);
placeCol(s, [ L('对比：', ''), T('...\n...', { bullet: true }) ], MX + w2 + 0.5, w2);
```

## 4. 构建输出的提示与处理

| 提示 | 含义 | 处理 |
|---|---|---|
| `OVERFLOW「标题」超出 x in` | 估算内容高度明显超过内容区 | 必须处理：去掉多余的 `ARR()`、合并两句引导词、降低 `FIGB` 的 maxH、或拆成两页 |
| `CHECK「标题」估算略超 x in` | 略超（估算对项目符号偏保守） | 渲染预览目检；没有重叠就可以不改 |
| `NOTES「标题」备注过短或缺失` | 备注少于 80 字 | 补全讲解 |
| `TOC「标题」不在 sections[i].items 中` | 页面标题和目录不一致 | 修改 sections 或 title，使两者一致 |
