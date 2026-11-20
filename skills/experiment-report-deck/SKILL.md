---
name: experiment-report-deck
description: 把实验记录、结果和录像整理成给导师 / 组会汇报用的实验汇报 PPT（.pptx，套用户的学校模板：封面、目录、正文、结尾四类页）和逐页讲稿（.docx，可带答疑附录）。用自己的话把多轮实验重组成一个闭环故事（问题 → 任务与指标 → 做法与结果 → 原因 → 结论 → 下一步），不复用任务编号和内部代号；正文只用深蓝 7,44,127、红 192,0,0、黑三种颜色，部分名白色、底部一句话结论一律红色；文字写成正式、自然的中文，不写“标签：分句；分句”式的 AI 腔；过程类内容剪成带中文字幕的视频，结果图按页面尺寸用原始数据重画，示意图按 draw-science 的流程用 drawio 画好导出后直接放上页面。只要用户提到「实验汇报 PPT」「阶段汇报」「进展汇报」「结果汇报」「给导师汇报实验」「组会汇报实验进展」「把实验记录 / 结果做成 PPT」，或者给出实验报告、结果记录、录像并要求做汇报材料，都应使用这个 skill；论文汇报用 paper-talk-deck。
---

# 实验 / 结果汇报 PPT + 讲稿

## 这个 skill 做什么、不做什么

**做什么**：输入一组实验记录（结果 README、原始数据、录像、代码），输出：
1. **汇报 PPT**（模板版）：套用户给的学校模板（默认 `assets/template_zgca.pptx`，可用 `meta.template` 换成用户给的 .pptx）。封面写标题、副标题、汇报人、日期；目录只列各部分大标题，每节前再出现一次并高亮当前节；正文页标题栏里的部分名白色、页面标题深蓝、下面一句斜体问题、底部一句红色结论；结尾页原样放在最后。页面里有视频、原生柱状图、重画的结果图、drawio 示意图、强调框、数字卡片、步骤条。
2. **讲稿 docx**：与 PPT 同一个 spec 生成，逐页给出本页问题、本页结论（红字）、页面内容（颜色与 PPT 一致）、完整讲解；附录是答疑（可选，复习用）、术语的白话解释、数据出处。
3. **素材脚本**：剪视频、重画结果图、生成示意图的脚本，放在汇报目录里，可以重跑。

**不做**：不替用户改实验结论的范围（记录里写的限定都要保留）；不编造没做过的实验结果（“下一步”可以写计划，但要写成计划）；论文精读汇报交给 paper-talk-deck。

**动笔前先看**：
- **完整范例** `references/example_box/`：搬箱任务阶段汇报（用户认可的成品）。`results/` 里有最终 PPT、讲稿和三张预览拼图，先看预览拼图；`assets/spec.js` 是全部页面内容、备注和答疑，`assets/` 里还有生成视频、结果图、示意图的脚本。
- **经验** `references/lessons.md`：前几稿被否定的地方和改法逐条对照（写第一稿时直接照右栏做），以及流程、ffmpeg、matplotlib、drawio、模板排版的具体做法和数值。
- **规则** `references/rules.md`（每条都来自用户的修改意见，附来由；第八、九节是模板配色和“去 AI 腔”的写法，附改写前后的例子）；**故事与页面规划** `references/story.md`；**说法替换** `references/plain_words.md`；**视频、结果图、示意图** `references/media.md`；**spec 写法** `references/spec_api.md`。

## 工作流程

### 第 0 步：准备环境
```bash
source <skill>/scripts/setup_env.sh      # NODE_PATH（docx）、$PTD_PY（python-pptx、matplotlib）、$ERD_CORES（本机坏核，所有本地计算都 taskset -c $ERD_CORES）
```
还需要：LibreOffice + poppler（预览）、ffmpeg（带 drawtext）、drawio 桌面版（/usr/bin/drawio）。
**字体**：PPT 和讲稿的文字只是写上“微软雅黑”这个名字，在用户的 Windows / PowerPoint 上显示正确，不依赖本机。但本机渲染的东西（示意图、结果图、视频字幕、LibreOffice 预览）用的是本机字体，所以本机最好也装微软雅黑：把 `msyh.ttc`、`msyhbd.ttc`（Windows 的 C:\Windows\Fonts；本机 `~/.cache/camoufox/fonts/windows/` 里也有）复制到 `~/.local/share/fonts/microsoft-yahei/`，再 `fc-cache -f`。装好后 `video_tools.py`（视频、matplotlib）和 `drawio_kit.py`（字体栈）自动用雅黑；没装时退回 HarmonyOS Sans SC / Noto Sans CJK SC。

### 第 1 步：读记录，核数字
- 读每份结果记录的结论、表、限定；记下验收时的原话（这是结论的边界）。
- 关键数字回到原始数据核一遍（可以并行派只读的子任务核对，要求逐条给出处和重算值）。
- 列出：要用的数、它的出处、它的限定（离线 / 只限某一时刻 / 闭环未测……）。

### 第 2 步：写故事线和页面清单（先于一切排版）
- 按 `references/story.md` 写 5–7 句故事线，划分 3–5 节，每节列页面短标题。
- **先写每页的底部结论**（正式书面语，一句完整的话），再把所有结论连起来读：能讲出完整故事、前后呼应，才往下做。
- 定指标：结果页要用的每个数都在指标页定义；所有组都是 0 或满分的指标不进结果表，指标页一句话说明。
- 编号、组名、代号全部换成“做了什么”（`references/plain_words.md`），并把这份汇报的代号写进 `assets/banned.txt`。

### 第 3 步：做素材（配色与 PPT 一致：深蓝 #072C7F、红 #C00000、黑、灰）
- **视频**：过程、对比、关键时刻优先用视频（`scripts/video_tools.py`，范例 `example_box/assets/make_media.py`）。裁掉带编号的表头，加中文标题 / 阶段 / 时间，关键时刻定格加红框；抽帧拼图检查。
- **结果图**：用原始数据按摆放尺寸重画，脚本里断言关键数与记录一致；“出问题的”用红、“改进后 / 正常的”用深蓝、参照用灰虚线；逐张看有无压字、出界。
- **示意图**：**按 draw-science skill 的流程画**（`~/.claude/skills/draw-science`）：先写“图的约定”（一句话要说明什么、类型、网格、连线走廊、每条边的含义），再放节点、最后连线（直连优先，其次一折、两折）；用 `scripts/drawio_kit.py` 生成（配色、字体栈、MathJax 已设好），跑 `qa(path)`（即 draw-science 的 `qa_drawio.py`），导出 PNG/SVG 后逐张看。范例 `example_box/assets/make_diagrams.py`，细节见 `references/media.md` 第 3 节。
- **公式**：写进 `assets/eqs.json`，`scripts/render_eq.py` 渲染并拼图检查；每个公式在页面上都配一句白话说明；公式宽度不超过所在栏（太长就拆，或把常数移到正文）。

### 第 4 步：写每页备注（完整讲解）
按页面顺序讲：这一页回答什么 → 每句话、每个公式（怎么念、每个符号是什么）、每张图（先看哪里、颜色代表什么）、每段视频（看什么）→ 本页结论 → 和下一页的衔接。术语第一次出现时解释；不出现编号和代号；数字和记录一致；解释性的判断标明“还需要验证”。备注可以口语，页面文字要正式。

### 第 5 步：写 spec.js（写法见 `references/spec_api.md`，范例 `example_box/assets/spec.js`）
- `meta`：`template`（相对 spec 的路径，缺省用 skill 自带模板）、`title / subtitle / reporter / date / coverNotes / tocNotes / endNotes`。
- 页面：`P` 段落（行内标记 `[[深蓝加粗]]`、`{{红色加粗}}`、`**加粗**`、`__斜体__`）、`H` 小标题、`CALL` 强调框、`E` 公式、`FIGB` 结果图、`IMG` 示意图、`VID` 视频；页面级 `table`、`chart`、`stats`（数字卡片）、`steps`（步骤条）。
- 写法：每页最多一两处“引导词：”，其余写成通顺的句子、表格或卡片（`references/rules.md` 第九节）；红色只给要强调的结果和问题。
- `doc`：`story`（汇报主线）、`qa`（答疑，可选）、`glossary`、`sources`。

### 第 6 步：构建、检查、预览
```bash
$PTD_PY <skill>/scripts/build_deck.py assets/spec.js <名字>.pptx       # OVERFLOW / NOTES / TOC / SUM 必须处理；CHECK 要在预览里目检
$PTD_PY <skill>/scripts/check_report.py <名字>.pptx --ban-file assets/banned.txt
bash <skill>/scripts/render_preview.sh <名字>.pptx <预览目录> $PTD_PY  # 逐页看：重叠、溢出、图和视频够不够大、卡片文字是否折行
node <skill>/scripts/build_doc.js assets/spec.js <名字>_讲稿.docx
```
`check_report.py` 必须“全部通过”（字体雅黑、字号 ≥ 16、底部结论红色、部分名白色、标题深蓝、备注、无「」、无占位、无编号 / 代号 / 哈希），并逐条看它的提示（正文颜色、术语、结论长度、口语、“标签：分句；分句”式写法）；最后打印的“底部结论通读”要能连成故事。视频和图用 `scripts/sheet.py` 拼图检查（`video x.mp4 out.jpg` / `images out.jpg a.png b.png`）。


### 第 7 步：交付
告诉用户：文件位置、页数、各节结构、用了哪些视频 / 图 / 示意图 / 卡片；哪些数字回到原始数据核过；视频文件不入库（*.mp4 被忽略），可用脚本重新生成；需要用户核对的默认值（汇报人、日期）；答疑里哪些内容来自汇报截止以后的实验。

## 交付前检查清单

- [ ] 故事线 5–7 句写在讲稿“汇报主线”里；底部结论连读能讲出完整故事
- [ ] 页面和备注里没有任务编号、组名代号、回合号、种子号、提交哈希（check_report.py 通过）
- [ ] 每个术语第一次出现时有白话解释；p 值等统计量有一句解释
- [ ] 每个公式都有一句概括性说明；对照组写清“只差什么”
- [ ] 指标页定义的数 = 结果页用的数；没有区分度的指标不进结果表；配对比较并在结果页
- [ ] 每页底部结论是中心思想、正式书面语、一行（≤ 50 字），红色
- [ ] 正文只用深蓝 / 红 / 黑，黑和深蓝为主，红色只用于强调；没有“标签：分句；分句；分句”式段落
- [ ] 过程类内容用了视频；视频里没有编号和英文表头，有中文标题 / 阶段 / 时间
- [ ] 结果图按摆放尺寸重画、中文标签、关键数有断言、配色与正文一致；示意图按 draw-science 流程画、qa 通过、已导出放上页面
- [ ] 封面只有标题、副标题、汇报人、日期；目录只列大标题；结尾页原样
- [ ] 预览逐页看过；讲稿 docx 与 PPT 逐页对应；答疑里汇报截止以后的结果已标明
