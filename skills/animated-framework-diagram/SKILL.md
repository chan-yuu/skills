---
name: animated-framework-diagram
description: >-
  为科研论文、方法架构、技术路线与组会答辩同步制作三件套：
  (1) 高可读性可编辑 draw.io 架构图（全加粗微软雅黑、>=18px 字号硬底线、内嵌矢量 SVG 图标，一键导出 2x PNG 与 SVG）；
  (2) 1:1 视觉一致的原生可编辑动画 PPTX（通过 Node.js pptxgenjs + OOXML <p:timing> 注入真正的 PowerPoint/WPS/LibreOffice 逐击因果动画、折线沿流向逐段擦除、同步逐击演讲者备注）；
  (3) 可选的 Manim 1080p 白底全加粗中文机理动画短视频（拆解梯度回传、截断视野、闭环控制等静态图难讲透的动态原理，并自动抽帧 QA）。
  只要用户提到「做框架图 PPT」「给框架图加动画」「PPT 逐层播放动画」「同步做 drawio 和动画 PPT」「用 JS 画可编辑 PPT 框架图」「架构图动起来」「做原理动画视频解释公式/梯度」「animated-framework-diagram」，或要求把技术路线图同时输出 draw.io 与带动画的 PowerPoint 演示稿时，都应使用本 skill。
---

# 科研框架图双轨制作与原理动画（draw.io + 原生动画 PPTX + 可选 Manim）

本 skill 将「静态论文配图（draw.io）」与「动态演讲演示（原生动画 PPTX + 机理短视频）」统一在同一套高对比、全加粗微软雅黑视觉语言下，解决科研架构图“一眼看满屏、听众抓不住主线”的痛点。

- **标准存放位置**：`/home/cyun/.cc-switch/skills/animated-framework-diagram`（已同步软链到 Antigravity / Claude Code / Codex）。
- **核心工具库（直接复用，无需重写底层样板）**：
  - `lib/drawio_kit.py`：Python draw.io 构建器（18 个矢量图标、全加粗 ≥18 px 样式、三层堆叠卡、倒梯形编码器、保留/改动徽章、硬字号断言）。
  - `lib/pptx_anim_kit.js`：Node.js `pptxgenjs` + 经实测校验的 OOXML `<p:timing>` 动画编译器（原生可编辑形状、富文本上下标、矢量 SVG 图标、按流向逐段拐弯擦除的直角折线、逐击演讲者备注）。
  - `lib/manim_explainer_kit.py`：Manim 0.19+ 白底高对比中文机理讲解组件（自动防裁边标题栏、卡片、底部解说栏）。
- **自动化导出与 QA 脚本**：
  - `scripts/export_drawio.sh <in.drawio> [out_dir]`：`xvfb-run drawio` 导出 2× 白底 PNG 与矢量 SVG。
  - `scripts/verify_pptx_anim.py <in.pptx> [preview_dir]`：校验 OOXML `<p:timing>` 合法性（零缺失/重复 `spid`）、LibreOffice ODP 往返校验动画零丢失、渲染每页 200 dpi PNG 预览。
  - `scripts/render_manim_qa.sh <scene.py> <SceneName> <out.mp4> [qa_dir]`：1080p30 渲染 + `ffprobe` 参数检查 + `ffmpeg` 均匀抽帧供肉眼 QA。

---

## 一、标准工作流（先定逻辑，再出图，必视觉 QA）

### Step 1：先锁定「三段舞台 + 因果点击脚本」
动手写坐标前，先用 3 句话定好结构：
1. **三段舞台（左 → 中 → 右）**：例如 `(a) 感知/输入` → `(b) 核心方法/训练机制` → `(c) 真机/推理部署`。
2. **明确区分视觉语义**（详见 `references/design_contract.md`）：
   - 蓝 = 特权/世界模型/教师，青 = 真机输入/学生策略，紫 = 估计/蒸馏，琥珀 = 备选分支/风险预警，红 = 硬护栏/熔断/反向梯度，灰 = 物理仿真/执行器；
   - 对比基线与最小改动方案时，用绿色胶囊 `保留` vs 橙色胶囊 `改①–④` 显式标出改动边界；
   - **禁止**在底部堆晦涩大公式条，**禁止**暗黑重色底板，**禁止**纯文字小标签替代直观图标（用雪花=冻结、火焰=可训练、盾牌=硬护栏、暂停双竖=止梯）。
3. **PPT 逐击叙事节奏（每页 8–10 击为佳）**：
   - **第 0 幕（静态初始画面）**：仅展示主标题、副标题、三大空虚线外框与底部图例，先帮听众建全局心智地图，绝不一口气塞满信息；
   - **第 1–N 击**：严格沿因果数据流推进（每次点击围绕 1 个 15–30 秒的讲授要点：先让折线箭头按流向逐段擦除，箭头抵达瞬间目标模块淡入；时间窗块、状态槽位、残差柱按因果顺序流水级联）；
   - **同步演讲者备注**：每页必须调用 `slide.addNotes(...)` 写入 `[初始画面]` + `[第 1 击]…[第 N 击]` 逐击提词。

### Step 2：生成 draw.io 并导出 PNG/SVG
1. 写项目脚本引入 `lib/drawio_kit.py`，结尾必须调用 `assert_min_font(xml, label, 18.0)` 强制保证任意文字 ≥ 18 px 且全加粗微软雅黑。
2. 执行 `scripts/export_drawio.sh <file.drawio>` 导出 2× PNG 与矢量 SVG。
3. **立刻用 `read_file` 肉眼审阅导出的 `.png`**，重点排查：
   - 卡片标题/副标题有没有单字孤儿折行（如 `r̂`、`QP`、`ms）` 掉到下一行）；
   - 右上角状态图标/徽章有没有压住标题文字；
   - 折线和文字标注之间有没有穿插或紧贴。

### Step 3：生成 1:1 视觉一致的原生动画 PPTX 并验证 OOXML
1. 写 Node.js 脚本引入 `lib/pptx_anim_kit.js`，使用 `SlideCanvas` 复用同一套设计网格（如 `1800×1060` 或 `1900×1120`）与 `FONT_SCALE = 1.15`、全加粗 `Microsoft YaHei`。
2. 为每个元素传 `{ step, delay, effect, dur }`：
   - 静态外框/标题/图例：`anim = null`；
   - 卡片/标签/图标：默认 `fade`；
   - 直角折线箭头：`c.drawOrthoArrow(pts, style, { step, delay, segDur })` 自动按每段方向生成四向擦除并级联拐角延迟，返回 `endDelay` 供下游卡片无缝衔接；
   - 柱状图/时间窗块：使用 `wipe_u`（自下向上生长）或 `wipe_r`（自左向右波浪展开）。
3. 执行 `python3 <SKILL_DIR>/scripts/verify_pptx_anim.py <out.pptx> <preview_dir>`：
   - 确认输出 `[OK]`（每个 `spid` 存在、无重复 `bldP`、LibreOffice ODP 往返动画数 100% 保留）；
   - **立刻用 `read_file` 肉眼审阅 `<preview_dir>/slide-*.png`**，修净任何折行/贴边后再交付。

### Step 4：（按需）制作原理机理动画短视频（Manim 1080p）
当用户对某个动态机理（例如“世界模型外循环更新 vs 内循环 32 步预演”“`k=1/4/8/32` 反向梯度截断”“为什么长视野会梯度爆炸”）感到抽象时：
1. 引入 `lib/manim_explainer_kit.py`，按 **5 幕教学结构**编排（约 60–110 秒）：
   - 开场标题卡 → 第 1 幕：破除核心误解（双视角/双时钟对比）→ 第 2 幕：慢动作正向/反向机制拆解 → 第 3 幕：关键参数同屏视觉对比 → 第 4 幕：真实实验数据柱状图实证（必须取自真实 JSON/CSV，严禁编造）→ 总结：3 句大白话口诀。
2. 执行 `scripts/render_manim_qa.sh <scene.py> <SceneName> <out.mp4> <qa_dir>`。
3. **立刻用 `read_file` 审阅 `<qa_dir>/frame_*.png`**，修净任何标题裁边、连线穿字或波形压字后再交付。
4. 若用户后续要求配本人声音，可无缝衔接 `paper-explainer-video` skill 的 CosyVoice3 配音与混音流水线。

---

## 二、环境依赖与产物存放约定

| 组件 | 本机默认位置 | 说明 |
|---|---|---|
| Node.js + `pptxgenjs` / `jszip` | `node` + `/home/cyun/.cache/paper-talk-deck/node_modules` | `lib/pptx_anim_kit.js` 自动解析，无需重装 |
| Tabler 矢量图标 | `/home/cyun/.gemini/config/skills/drawio-diagram-builder/assets/icons/tabler/outline` | `drawio_kit.py` / `pptx_anim_kit.js` 自动加载并内置核心自定义 SVG |
| draw.io CLI | `/usr/bin/drawio` + `/usr/bin/xvfb-run` | 无头导出 2× PNG 与矢量 SVG |
| LibreOffice + `pdftoppm` | `libreoffice` + `pdftoppm` | PPTX 转 PDF/PNG 预览及 ODP 动画往返检验 |
| Manim + `ffmpeg` | `~/.venvs/manim/bin/manim` + `/usr/bin/ffmpeg` | 渲染 1080p 机理动画与关键帧 QA |

**仓库卫生红线**：
- 许多科研仓库的 pre-commit 禁止把 `.pptx` / `.mp4` 提交到 `results/` 或主代码目录；生成 `.pptx` 和 `.mp4` 时**默认输出到项目 `.gitignore` 忽略的 `artifacts/` 目录或用户指定本地目录**，仅把可追踪的 `.drawio` / `.png` / `.svg` 放进 `results/`。
- 切勿在用户 WPS/PowerPoint 正打开旧 `.pptx` 时强删其 `.~*.pptx` 锁文件，也绝不绕过 pre-commit。

---

## 三、标杆参考与深入文档（动笔前必看！）
- **高质量实战标杆（`examples/golden_safemimic/`，强烈建议动笔前先用 `read_file` 看预览图定审美基线）**：
  - 索引说明：`examples/golden_safemimic/README.md`
  - 视觉成图标杆：`examples/golden_safemimic/previews/`（含 3 套全加粗 draw.io PNG、3 页动画 PPTX 渲染图、5 幕 Manim 关键帧）
  - 完整可仿写源码：`examples/golden_safemimic/scripts/`（`gen_issue8_diagrams.py`、`gen_route_mindelta.py`、`gen_issue8_animated_pptx.js`、`manim_safety_horizon_explainer.py`）
  - 可直接放映/打开的成品：`examples/golden_safemimic/outputs/`（三合一动画 `issue8_all_frameworks_animated.pptx`、三份 `.drawio` 与 1080p `safety_horizon_k_explainer.mp4`）
- **最小脚手架示例**：`examples/demo_minimal_drawio.py` 与 `examples/demo_minimal_pptx.js`（用于冒烟测试与快速起步）。
- **设计规范与底层协议**：
  - `references/design_contract.md`：全套字体/字号/配色/版式/认知负荷动画编排规范与实测排坑清单。
  - `references/ooxml_timing_spec.md`：PowerPoint / WPS / LibreOffice 通用 OOXML `<p:timing>` 架构与四向 `wipe(...)` 方向陷阱表。
