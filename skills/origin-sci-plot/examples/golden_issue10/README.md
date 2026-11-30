# Golden Reference Set — Issue #10 OriginPro SCI Figures

本目录保存经用户明确认可的 **8 张真实 OriginPro 级科研成图**（来自 SafeMimic Issue `#10` 评测），以及直接生成它们的完整 Node.js 源码 `render_issue10_ref.mjs`。**每次使用 `origin-sci-plot` 动笔前，先用 `read_file` 查看对应图型的预览图对齐审美基线。**

| 预览文件 | 图型 | 示范的 OriginPro 核心细节 |
|---|---|---|
| `previews/fig1_nominal_205kg.png` | 统一分组柱状图（3 指标 × 4 方法） | 去掉左右劈分虚线，按指标合并；四边纯黑闭框、无网格、Y 轴朝内主+次刻度（100% 以上无孤立次刻度）、X 轴朝外刻度、黑边直角柱 + 纯黑对称误差棒、上方 2×2 框内无框图例 |
| `previews/fig2_ood_400kg.png` | 统一分组柱状图（右上单列图例） | 左侧高柱 + 右侧低柱时，把 1 列图例紧凑嵌在右上空白区，无需拉高 Y 轴 |
| `previews/fig3_cbf_variants.png` | 紧凑双组消融柱状图 | 仅 2 个大组 × 4 变体，宽柱距、紧凑 4:3 比例、干净双行中文+括号单位横轴标签 |
| `previews/fig4_failure_modes_205kg.png` | 5 分类多系列柱状图 | 5 组 × 4 柱共 20 根柱体依然零文字碰触，零值不画多余柱帽，清晰标注 `0` / `100` |
| `previews/fig5_slack_feasibility.png` | 100% 堆叠柱状图 | 黑描边直角堆叠、深蓝/砖红层内白字、浅灰层内黑字、5.6% 细层右侧优雅引标 |
| `previews/fig6_dynamics_mismatch.png` | 科学单位 + 斜体数学符号柱状图 | Y 轴规范混排斜体 `q̈` 与正体单位 `rad/s²`，双行加粗数值+倍率标注 |
| `previews/fig7_pinch_blindspot.png` | 局部异常凸显柱状图 | 左上单列图例，右侧单组突出显示 `10×` / `11×` 穿模异常，零彩色营销徽章 |
| `previews/fig8_fight_trace.png` | 经典 OriginPro 控制时序图 | 四边全朝内主+次刻度、极浅中性灰 `#F3F3F3` 阶段底带、零渐变阴影填色、黑边红方块 + 实心黑箭头 + 斜体 `t = 3.12 s` 标注 |
