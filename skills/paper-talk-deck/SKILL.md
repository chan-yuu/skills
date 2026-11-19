---
name: paper-talk-deck
description: 为一篇学术论文（强化学习 / 机器学习方向为主）制作给导师或组会用的中文汇报 PPT（.pptx）和逐页对应的讲稿（.docx）。PPT 采用用户确认过的 v3 版式：完整目录 + 每节高亮目录、短标题、「引导词 + 论文公式图 + 原文图 / 表」组成的推理链、底部一句话结论、每页备注写完整讲解；需要自绘的示意图输出为 .drawio 文件。讲稿 docx 与 PPT 由同一份 spec 生成，逐页给出本页要点、页面内容和完整讲解。只要用户提到「论文汇报 PPT」「组会 PPT」「给导师汇报这篇论文」「做这篇论文的 ppt / 讲稿 / 汇报稿」「把论文做成 PPT 和 word」，或者给出一篇论文（MinerU 解析的 Markdown / PDF）并要求做汇报材料，都应使用这个 skill，即使用户没有说「v3 版式」。
---

# 论文汇报 PPT + 讲稿 docx

## 这个 skill 做什么、不做什么

**做什么**：输入一篇论文，输出三样东西，三者内容一致：
1. **汇报 PPT**（`<论文>_汇报.pptx`）：给导师 / 组会讲的版本，页面简洁，逻辑链清楚，每页备注是完整讲解。
2. **讲稿 docx**（`<论文>_讲稿.docx`）：把 PPT 每一页要讲的内容完整写出来，让没有听汇报的人也能看懂。
3. **drawio 示意图**（`drawio/*.drawio`）：PPT 中需要自绘的示意图，由用户在 draw.io 中调整后贴进 PPT。

**边界（不做）**：
- 不负责「读前学习文档」（扫清符号与概念障碍的长文档）——那是 `paper-prereading` skill 的工作；它的产物可以作为本 skill 的输入。
- 不负责多篇论文的综述 / 研究计划汇报（那类汇报以研究问题为主线，结构不同）；多篇论文时，每篇单独做一份，最后可加一页对比表。
- 不替用户写「讨论问题」和个人观点；结论与局限页只写原文结论、原文承认的局限和实验中有出处的限制，讨论问题留给用户。
- 不控制汇报时长；用户会自己挑选和组织最终的页面和语言（可以按用户要求「某部分详细、某部分粗略」）。
- 不在 PPT 上手绘示意图；只输出 .drawio 文件和页面上的占位提示。

**标准范例**：`references/example_PIGDreamer/` 是用户确认满意的最终版本（PIGDreamer，ICML 2025）。其中：
- `spec.js`：完整的 spec（28 页 PPT 的全部内容与备注）——**动笔前先通读一遍**，它的推理链写法、备注深度和结论措辞就是标准；
- `results/PIGDreamer_汇报v3.pptx`、`results/PIGDreamer_讲稿v3.docx`：最终成品；
- `eqs.json`、`figs.json`、`drawio/`、`assets/`：公式清单、裁图清单、示意图和图片素材。

**版式与写作规则**：`references/style_rules.md`（每条规则都来自用户的修改意见，附来由）。**spec 写法**：`references/spec_api.md`。

## 输入

通常是 MinerU 解析好的论文文件夹：

```
<论文文件夹>/
├── <论文>.pdf                       # 原 PDF：裁图用
└── <xxx>_mineru_api/
    ├── <xxx>_en.md                  # 主输入：全文 + LaTeX 公式 + 图注
    ├── extract/*_content_list.json  # 图表位置（bbox），帮助写裁图清单
    ├── verification_notes.md        # 可选：解析核对记录，常列出原文笔误
    └── <论文>_读前学习文档.md       # 可选：paper-prereading 的产物
```

只有 PDF 时也可以做（用 PDF 工具读正文），但公式要自己从 PDF 转写成 LaTeX。用户可能另外给出：汇报人、日期、哪部分详细 / 粗略、是否和其他论文对比。没给的用合理默认值，并在交付时说明（例如日期默认最近一次组会日期）。

## 输出

放在 `<论文文件夹>/汇报/`（用户指定了就按用户的）：

```
<论文文件夹>/汇报/
├── <论文>_汇报.pptx
├── <论文>_讲稿.docx
├── drawio/                 # dN_<中文名>.drawio
└── 素材/
    ├── spec.js             # 唯一的内容来源；以后改 PPT / 讲稿都改它
    ├── eqs.json  figs.json
    └── fig/  eq/           # 裁好的原文图、渲染好的公式图
```

## 工作流程

### 第 0 步：准备环境
```bash
source .claude/skills/paper-talk-deck/scripts/setup_env.sh
```
下文命令中的 `scripts/` 都指 `.claude/skills/paper-talk-deck/scripts/`（在项目根目录执行时写全路径）。
依赖装在 `~/.cache/paper-talk-deck`（会话的临时目录可能被清空，所以不要装在临时目录）。之后 `node` 能找到 pptxgenjs 和 docx，`$PTD_PY` 是带 matplotlib / pymupdf / python-pptx 的 Python。还需要系统里有 LibreOffice 和 poppler（预览用）。

### 第 1 步：通读论文，定主线
- 读完正文（方法核心章节）和与方法、实验有关的附录；读 `verification_notes.md`，记下原文笔误。
- 找出论文要回答的问题，以及「问题 → 理论 / 动机 → 方法 → 实验 → 结论」这条主线。
- 划分 4–6 节（每节一个名字，如「一、部分可观测与特权信息」），每节列出各页的**短标题**。这就是 `sections`。
- 一页只讲一件事；一个推理环节放不下就拆页。理论与方法页通常每页 2–3 个公式。

### 第 2 步：裁原文图
```bash
$PTD_PY scripts/crop_figs.py list <content_list.json>            # 看图表位置
# 写 figs.json：{"fig1": [页码(从0开始), [x0, y0, x1, y1]]}，坐标 0–1000
$PTD_PY scripts/crop_figs.py crop <paper.pdf> figs.json 素材/fig
$PTD_PY scripts/crop_figs.py sheet 素材/fig                       # 生成 contact.jpg，逐张目检
```
目检重点：图例、坐标轴、子图标题有没有被切掉；算法框有没有混进旁边一栏的正文。不对就改 bbox 重裁。

### 第 3 步：渲染公式
把要上页面的公式写进 `eqs.json`（原文 LaTeX，按 mathtext 能力改写，末尾带 `\qquad(式号)`），然后：
```bash
$PTD_PY scripts/render_eq.py eqs.json 素材/eq
$PTD_PY scripts/render_eq.py --sheet 素材/eq      # 拼图目检
```
mathtext 不支持 `\Big`、`cases`、`\underbrace`、`\text`、`\operatorname`——改写方法见脚本头部说明。较长的公式拆成两张（如 eq2a / eq2b）。原文有误的公式按正文含义写，并记入 `doc.paperIssues`。

### 第 4 步：先写每一页的备注（完整讲解）
**这是最重要的一步，先于页面排版。** 每页备注要：
- 按页面上的顺序讲：这一页要回答什么问题 → 每个环节说了什么 → 每个公式怎么念、每个符号是什么、它推出了什么 → 图先看哪里 → 表比较什么 → 本页结论 → 与下一页的衔接。
- 术语第一次出现时给英文；作者的解释写成「作者认为」；数字、结论都要能在原文中找到出处。
- 段落之间空一行（`\n\n`），讲稿 docx 会按段落排版。

范例（`spec.js` 中「CPOMDP 与信念价值」一页的备注开头）：
> 有了信念，CPOMDP 的优化问题就写在信念上（式 2）：目标是最大化从初始信念 b_0 出发的长期信念期望回报 V_R(b_0)，约束是长期信念期望代价 V_{C_i}(b_0) 不超过阈值 b_i……实际求解时，价值函数按信念空间的 Bellman 方程更新（式 3）……难点就在这里：……

每节开始前的目录页也要有备注：这一节要回答哪几个问题。

### 第 5 步：从备注提炼页面，写 spec.js
复制 `references/example_PIGDreamer/spec.js` 为模板，按 `references/spec_api.md` 写：
- `slide({ sec, title, sub, sum, notes })`：`title` 是目录里的短标题；`sub` 是承上启下的一句（通常是本页要回答的问题）；`sum` 是本页事实性结论；`notes` 是第 4 步写好的讲解。
- 页面正文是推理链：`L('引导词：', '一句话')` → `E('公式')` → `ARR()` → `L(...)` → …。每句话后面紧跟它所说明的公式或图，**不要出现孤立的公式或与公式无关的文字**。
- 原文图页：`FIGB` 放大图，下面用 1–2 句 `L(...)` 说明怎么看图。
- 需要示意图的地方放 `PH('dN_名字.drawio', 高度)`，并在第 6 步生成对应文件。
- 范例对照：好的页面「从 MDP 到 POMDP」= 现实（一句）→ 模型（一句）→ POMDP 元组公式 → ↓ → 做法（一句）→ 信念公式；底部结论「部分可观测下，策略的决策依据从状态变成了信念」。

### 第 6 步：生成 drawio 示意图
用 `scripts/drawio_lib.py`（`box / edge / txt / line / group / save`）写一个小脚本生成 `.drawio`，范例见 `references/example_PIGDreamer/drawio/`。配色约定：蓝 = 只看观测 / 部署可用，紫 = 特权 / 只在训练时用，灰 = 输入数据，橙 = 输出。

### 第 7 步：构建 PPT 并检查
```bash
node scripts/build_deck.js 素材/spec.js <论文>_汇报.pptx
$PTD_PY scripts/check_deck.py <论文>_汇报.pptx
bash scripts/render_preview.sh <论文>_汇报.pptx <预览目录> $PTD_PY
```
- `build_deck.js` 的 OVERFLOW / NOTES / TOC 提示必须处理；CHECK 提示渲染后目检即可（见 spec_api.md 第 4 节）。
- `check_deck.py` 必须「全部通过」（字体、最小字号、备注、无「」、无占位文字）。
- 打开预览拼图逐页看：文字有没有重叠或溢出、图是否够大、目录高亮是否正确、引导词与公式是否一一对应。

### 第 8 步：构建讲稿 docx 并检查
```bash
node scripts/build_doc.js 素材/spec.js <论文>_讲稿.docx
bash scripts/render_preview.sh <论文>_讲稿.docx <预览目录> $PTD_PY
```
讲稿内容全部来自 spec（每页：本页要点 → 页面内容 → 讲解；附录：术语中英对照、原文写法问题）。不要另写一份与 PPT 不同步的讲稿；要改讲稿，就改 spec 后两样一起重建。

### 第 9 步：交付
告诉用户：文件位置、页数、各节结构；哪些地方按正文含义整理了原文公式；drawio 文件对应哪几页、是否已在 draw.io 中实际打开过（通常没有，要如实说）；默认值（日期等）需要用户核对。

## 交付前检查清单

- [ ] 封面引用完整：全部作者全名、完整题名、会议全称、出版地、卷号、年份
- [ ] 开头有完整目录；每节前有高亮目录；目录各项与页面标题一致
- [ ] 每页：章节名 24、标题 20（短、无序号无解释）、正文 18、最小 16，全部 Microsoft YaHei
- [ ] 每页正文是推理链：引导词句子后面紧跟对应的公式 / 图 / 表
- [ ] 每页底部有一句居中的事实性结论，没有装饰形状
- [ ] 每页备注是完整讲解，公式有念法和符号说明，结论有出处
- [ ] 页面上没有「」、手写区、侧栏卡片、页码、附录页
- [ ] 原文图清晰且足够大；公式图无渲染错误
- [ ] drawio 文件 XML 可解析，页面上有对应的占位提示
- [ ] 讲稿 docx 与 PPT 逐页对应，附录含术语表和原文写法问题
- [ ] `check_deck.py` 全部通过；预览已逐页目检

## 常见问题

- **依赖找不到（Cannot find module 'pptxgenjs'）**：没有执行 `source scripts/setup_env.sh`，或 NODE_PATH 被覆盖。
- **公式渲染报错**：mathtext 不支持某个命令，看 `render_eq.py` 头部的替代写法。
- **裁出来的图缺图例**：MinerU 的 bbox 偏紧，上下各放宽 5–20 后重裁。
- **页面溢出**：优先删掉多余的 `ARR()` 或合并两句引导词；还不够就降低图的 maxH 或拆页。不要把字号降到 16 以下。
- **用户要求改版式**：改 `scripts/deck_lib.js`（版式）或 spec（内容），不要手工编辑生成的 pptx；改完同时更新 `references/style_rules.md`，记录新规则和来由。
- **原文与代码不一致**：只在讲稿附录和备注中说明，不放上 PPT 页面。
