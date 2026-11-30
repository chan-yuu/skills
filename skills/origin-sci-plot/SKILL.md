---
name: origin-sci-plot
description: >-
  绘制真正可投稿的 OriginPro（OriginLab）SCI 期刊级实验数据图表（4× 高清 PNG + 精确尺寸真矢量 PDF，可选 SVG），
  彻底消除“AI 仪表盘 / Canva / Matplotlib 默认丑图”的违和感。基于零依赖 Node.js 精确矢量 SVG + Headless Chrome
  （HarfBuzz/Skia 亚像素排版），完整覆盖分组柱状图（含 mean±SD 误差棒/离散种子点）、100% 堆叠柱状图、折线/时序/训练学习曲线
  （含置信带与阶段底带）、二维散点/Pareto 权衡图、箱线+散点分布图与双 Y 轴图。默认中英混排采用 Times New Roman +
  思源宋体（Noto Serif CJK SC），也支持纯英文 Times New Roman / Arial 投稿模式。
  只要用户提到「Origin 风格绘图」「Origin 级别图表」「投稿级科研图」「去掉 AI 绘图感」「重画实验柱状图/折线图/学习曲线/散点图/箱线图」
  「用 Node/JS 画论文数据图」「origin-sci-plot」，或要求把实验评测 JSON/CSV 数据绘制成可发 IEEE / Nature / Science /
  IROS / RSS / CoRL 等顶刊的实验结果图时，都应使用本 skill。
---

# OriginPro SCI 投稿级科研数据绘图（`origin-sci-plot`）

本 skill 专门解决科研数据图常见的“**一看就是 AI/Web 仪表盘画的**”痛点，用零依赖 Node.js 矢量 SVG + Headless Chrome 1:1 复刻 **OriginPro 2024 SCI 期刊投稿标准**。

- **标准存放位置**：`/home/cyun/.cc-switch/skills/origin-sci-plot`（已软链至 Antigravity / Claude Code / Codex）。
- **核心复用库**：`lib/origin_svg_kit.mjs`（零 npm 依赖，直接 `import` 即可构建 6 大类 SCI 图表并一键导出 4× PNG + 真矢量 PDF）。
- **视觉标杆（动笔前必用 `read_file` 看图对齐审美！）**：
  - 实战标杆：`examples/golden_issue10/previews/`（8 张经人类审核通过的 OriginPro 级实战成图，含分组柱、堆叠柱、时序图）与完整源码 `examples/golden_issue10/render_issue10_ref.mjs`；
  - 非柱状图参考：`examples/non_bar_demos/`（学习曲线 `demo_learning_curve.png`、Pareto 散点 `demo_scatter_pareto.png`、箱线+散点 `demo_boxplot_jitter.png`、双 Y 轴 `demo_dual_y.png`，源码见 `scripts/smoke_test_kit.mjs`）。
- **深度规范与非柱状图适配指南**：
  - `references/origin_style_contract.md`：OriginPro 视觉硬规范 & “反 AI 绘图感”禁用清单。
  - `references/chart_type_adaptation.md`：折线/学习曲线、时序波形、散点/Pareto、箱线+散点、双 Y 轴等非柱状图的逐项参数配方。

---

## 一、标准工作流（先看标杆 → 选图型 → 写脚本出图 → 逐张肉眼 QA）

### Step 1：对齐审美基线与命名口径
1. 动手写绘图脚本前，先用 `read_file` 查看至少 2 张与当前图型最接近的标杆成图：
   - 柱状/堆叠图看 `examples/golden_issue10/previews/fig1_nominal_205kg.png`、`fig3_cbf_variants.png`、`fig5_slack_feasibility.png`；
   - 曲线/连续坐标图看 `examples/golden_issue10/previews/fig8_fight_trace.png`。
2. **数据与命名铁律**：
   - **严禁照搬仓库内部代号**（如 `C1_Fixed`、`TaskOnly`、`C1v5-A`、`exp_v3_ablation`）直接上坐标轴或图例；必须转换成**没做过该实验的审稿人也能一眼看懂的直白学术命名**（内部代号仅可放在论文附录/折叠对照表）。
   - **默认严格一图一主题**：除非用户明确要求 `(a)(b)` 并排子图，**绝不把 2×2 或 1×2 强塞在一张图里**，也不要在单张柱状图里画一条虚线生硬劈成左右两半——优先按“指标为横轴、方法为同组柱体”合并为统一单图。
   - **默认不画热力图 / 信息图哑铃图**：科研结果对比优先用最经典、审稿人零学习成本的 6 类标准图型（见下表）。
   - **语言跟随用户要求**：未指定时中文汇报默认 `lang: "zh"`（`Times New Roman` + `Noto Serif CJK SC` 思源宋体）；英文投稿明确切换 `lang: "en"`（纯 `Times New Roman`，或 Nature/Science 无衬线要求用 `fontStyle: "arial"`）。

### Step 2：按数据形态选择图型并查阅适配规则

| 数据与科学问题 | 推荐图型 | `lib/origin_svg_kit.mjs` 接口 | 关键 OriginPro 适配要点（详见 `references/chart_type_adaptation.md`） |
|---|---|---|---|
| 多方法 × 多指标对比（含 3–5 种子 `mean ± SD`） | 分组柱状图 | `buildOriginGroupedBar` | 四边封闭黑框、Y 轴朝内主+次刻度、**X 轴朝外刻度**（不戳进柱体）、`rx=0` 黑边直角柱、纯黑误差棒、框内无框图例 |
| 百分比构成 / 失败原因占比拆解 | 100% 堆叠柱状图 | `buildOriginStackedBar` | 每层黑描边直角拼接、深色层内白字、浅色层内黑字、极窄层（`4%–7%`）右侧引出标注、Y 轴延至 `128` 放框内图例 |
| 训练学习曲线 / 物理时序波形 / 消融扫描曲线 | 折线图（可选 `±SD` 淡带） | `buildOriginLinePlot` | **四边全朝内主+次刻度**、**禁止 AI 风格曲线下渐变填色**（仅 `mean ± SD` 允许 `14%` 极淡同色误差带）、经典实心/空心几何标记、实心黑箭头标注 |
| 两组连续指标权衡（如 安全率 vs 延迟、Pareto 前沿） | 二维散点/前沿图 | `buildOriginScatterPlot` | 四边全朝内刻度、Origin 经典几何符号（`■ ● ▲ ◆` 实心/空心双编码）、`0.95px` 黑描边、精炼连接虚线与无遮挡黑细线引注 |
| 多种子分布 / 非正态长尾指标（力矩、误差、延迟） | 箱线 + 离散散点图 | `buildOriginBoxPlot` | `25%–75%` 黑边直角箱体、加粗中位线、`1.5×IQR` 须线与横帽、均值实心菱形 `◆`、右侧半透明原始点 |
| 同横轴双量纲物理量联动（如 接触力 N + 穿模 mm） | 双 Y 轴图 | `buildOriginDualYPlot` | 左轴纯黑主量 + 右轴主色副量（右侧刻度线/数字/标题同步配色，避免读错轴）、框内箭头或颜色明确标明归属 |

### Step 3：严格执行 OriginPro 视觉硬底线（反 AI 绘图感红线）
任何生成图（无论柱状图还是折线/散点/箱线图）都必须同时满足：
1. **封闭纯黑科研框 + 纯白无网格底**：四边 `1.35 px` 纯 `#000000` 锐利边框（`shape-rendering="crispEdges"`），**内部纯白、零背景网格线**。
2. **规范刻度线**：
   - 连续轴（所有 Y 轴、折线/散点 X 轴）：主刻度（`6 px`）+ 次刻度（`3.5 px`）全部**朝内**，左右/上下镜像；**严禁在 `max(yTicks)` 之上画孤立无标签次刻度**。
   - 分类轴（柱状图/堆叠图/箱线图 X 轴）：刻度**朝外**（`5 px`），绝不向上戳进柱体内部。
3. **零 AI/Web 装饰**：
   - **禁止**柱体圆角（必须 `rx = 0`）、**禁止**无边框柱体（必须 `0.95 px` `#000000` 描边）；
   - **禁止**图外悬浮圆角胶囊图例（必须放进黑框内部空白处，配黑边矩形/规范线标）；
   - **禁止**双色反白误差棒、半透明阴影光晕、圆环靶点、彩色粗体营销徽章（如 `5.0×!` 气泡）；
   - **禁止**把内部标题强行挤在图内顶部（论文图题应写在图下方图注中）。
4. **OriginPro 中间调 SCI 配色 + 纯黑文字**：
   - 所有填充色保持**中等明度、低中饱和度**（如 `ORIGIN_PALETTE`：`#D9D9D9` 经典浅灰、`#3B6FA0` 钢蓝、`#8AB8DC` 天蓝、`#E06C5A` 砖红、`#5A9E7C` 鼠尾草绿、`#E3B878` 柔赭黄），确保 `#000000` 柱边框与 `#000000` 误差棒在任何柱体上都清晰锐利、黑白打印也可区分。
   - 所有坐标轴标题、刻度数字、图例、数值标注统一用纯 `#000000`（双 Y 轴副轴除外），数学变量斜体、物理单位正体。
5. **紧凑期刊宽高比 + 高分辨矢量输出**：
   - 单栏/半双栏默认紧凑 `4:3` 左右比例（如 `600×440` ~ `680×445` CSS px），不要拉成宽扁的 16:9 PPT 条幅。
   - 经 `launchChrome()` + `renderSvgToOutputs()` 统一输出 **`4×` 超清 PNG**（约 400–600 DPI 印刷等效）与 **精确尺寸真矢量 PDF**。

### Step 4：逐张视觉 QA（不可跳过！）
1. 运行绘图脚本（`node <script>.mjs`）生成 `.png` 与 `.pdf`。
2. **必须用 `read_file` 逐张打开每一张生成的 `.png`**，对照以下 6 点像素级自检：
   - 框内图例是否压住任意柱顶、误差棒帽、曲线峰或标注文字？
   - `max(yTicks)` 以上（如 `100%` 上方图例留白区）是否存在多余的孤立次刻度？
   - 柱顶数字、双行标注或相邻误差棒之间是否有任何横向/纵向碰触？
   - 分类 X 轴刻度是否朝外、未戳进任何柱体或箱体？
   - 数学符号（斜体变量、上下标、负号 `−`、乘号 `×`）与中文/Times New Roman 混排是否基线对齐、无缺字方块？
   - 整体第一眼观感是否“像 OriginPro 导出的投稿图”，毫无 Canva/AI/Web 仪表盘气息？
3. 发现任何 1 px 瑕疵立即微调参数重出并复查，直至全部通过。

---

## 二、最小可运行模板

```js
import {
  ORIGIN_PALETTE,
  buildOriginGroupedBar,
  buildOriginLinePlot,
  launchChrome,
  renderSvgToOutputs,
  readLooseJson,
} from "/home/cyun/.cc-switch/skills/origin-sci-plot/lib/origin_svg_kit.mjs";

const cdp = await launchChrome();
try {
  const fig1 = buildOriginGroupedBar({
    categories: ["任务完成率", "物理安全率", "安全完成率"],
    series: [
      { label: "基线方法", color: ORIGIN_PALETTE.gray, values: [97.4, 0.0, 0.0], sds: [3.1, 0.0, 0.0] },
      { label: "本文方法", color: ORIGIN_PALETTE.blue, values: [99.0, 84.2, 83.2], sds: [1.2, 6.6, 5.4] },
    ],
    yMax: 126,
    yTicks: [0, 20, 40, 60, 80, 100],
    yMinorStep: 10,
    yLabel: "回合通过率（%，3 种子 × 256 回合）",
    legendCols: 2,
    legendX: 86,
    legendY: 34,
  });
  await renderSvgToOutputs(cdp, "./figures", "fig1_main", fig1);
} finally {
  await cdp.close();
}
```

## 三、本机运行环境要求
- **Node.js ≥ 22**（本机为 `v24.22.3`，内置原生 `WebSocket` 与 `fetch`，零 `npm install`）。
- **Headless Chrome**：`/usr/bin/google-chrome-stable`（`lib/origin_svg_kit.mjs` 自动回退探测 `google-chrome` / `chromium` / `chromium-browser`）。
- **字体**：系统已装 `Times New Roman`、`Arial`、`Noto Serif CJK SC`（思源宋体）、`Noto Sans CJK SC`（思源黑体）、`STIXGeneral`。
- **防误交大文件**：输出目录默认只放轻量 `.png` + `.pdf`（每张约 100–300 KB），符合常见科研仓库 `results/` 入库体积限制。
