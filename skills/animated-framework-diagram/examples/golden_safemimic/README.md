# Golden Reference Suite（用户认可的高质量标杆样例）

本目录完整保存了 SafeMimic Issue #8 实战产出的**三套框架图（draw.io + 原生逐击动画 PPTX）**与**一套 5 幕机理讲解视频（Manim 1080p）**，作为本 skill 的视觉质量与代码写法标杆。

**新任务动笔前建议**：先用 `read_file` 看 1–2 张 `previews/` 下的成图对齐“全加粗大字号、清爽浅底、零遮挡、零单字折行、强语义图标”的审美基线，再按需借鉴 `scripts/` 里的坐标组织与点击编排。

---

## 1. 视觉标杆预览（`previews/`）

| 预览图 | 对应形态 | 值得借鉴的设计亮点 |
|---|---|---|
| `route_a_drawio.png` / `slide1_route_a_pptx.png` | **单线 + 双子路线对照框架**（9 击动画） | 三段式舞台、三层堆叠世界模型卡、快慢视野解耦时间块（蓝连传 vs 红止梯）、倒梯形估计头、底部无重叠总导出总线 |
| `route_b_drawio.png` / `slide2_route_b_pptx.png` | **高密度双世界模型 + 在线闭环决策框架**（10 击动画） | 1900×1120 宽网格、潜空间 4 槽位、残差柱状图 + 阈值红线自底向上动画、三态决策硬护栏（绿/黄/红）、复杂反馈线零交叉走线 |
| `route_mindelta_drawio.png` / `slide3_mindelta_pptx.png` | **最小改动起步方案 / 消融对比框架**（8 击动画） | 绿色 `保留` vs 橙色 `改①–④` 差异徽章、刻意推迟高风险模块清单、底部 4 步零推倒平滑演进路线条 |
| `video_act1_twoclocks.png` … `video_act5_summary.png` | **5 幕白底全加粗中文机理动画**（1080p, 77s） | 外/内双循环解惑 → 正向蓝波 vs 反向红箭撞止梯墙 → 4 参数同屏视觉对比（含梯度爆炸锯齿波）→ 真实实验数据双柱状图 → 3 句大白话总结卡 |

## 2. 完整源码参考（`scripts/`）
- `gen_issue8_diagrams.py`：路线 A（1800×1060）与路线 B（1900×1120）draw.io 生成器（`>= 18 px` 全加粗断言）。
- `gen_route_mindelta.py`：第七节最小改动方案 draw.io 生成器（演示 `保留` / `改①–④` 徽章与演进条写法）。
- `gen_issue8_animated_pptx.js`：三页全动画 PPTX 生成器（含 9 击 / 10 击 / 8 击因果时序编排、四向折线逐段擦除、同步逐击演讲者备注）。
- `manim_safety_horizon_explainer.py`：Manim 0.19.1 5 幕机理讲解视频完整源码。

## 3. 成品文件参考（`outputs/`）
- `issue8_all_frameworks_animated.pptx`：可直接用 PowerPoint / WPS 按 `F5` 放映检验动画手感与演讲者备注的三合一标杆稿。
- `route_a_framework.drawio`、`route_b_framework.drawio`、`route_mindelta_framework.drawio`：可直接用 draw.io 打开审阅的标杆图源。
- `safety_horizon_k_explainer.mp4`：1080p30 标杆机理讲解成品视频。
