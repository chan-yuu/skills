# OOXML `<p:timing>` 动画规范与四向擦除陷阱备忘

本参考记录经 **Microsoft PowerPoint 规范 + LibreOffice Impress ODP 往返实测**验证通过的 OOXML `<p:timing>` 注入要点（已封装在 `lib/pptx_anim_kit.js`）。

## 1. 插入位置
在 `ppt/slides/slideN.xml` 中，`<p:timing>...</p:timing>` 必须紧跟在 `<p:clrMapOvr>...</p:clrMapOvr>` 之后、`</p:sld>` 之前（符合 ECMA-376 `CT_Slide` 顺序：`cSld → clrMapOvr → transition? → timing? → extLst?`）。

## 2. 经实测验证的四向 Wipe 映射（最容易写反！）
PowerPoint 的 `filter="wipe(...)"` 命名的是**起始边**而不是行进方向！经 LibreOffice `--convert-to odp` 实测确认的正确配对如下：

| 逻辑效果名 | 视觉行进方向 | `presetID` | `presetSubtype` | `filter` | ODP 往返验证结果 |
|---|---|---|---|---|---|
| `fade` | 淡入 | `10` | `0` | `fade` | `ooo-entrance-fade-in` (`crossfade`) |
| `wipe_r` | 左 → 右（`→`） | `22` | `8` | `wipe(left)` | `from-left` (`leftToRight`) |
| `wipe_d` | 上 → 下（`↓`） | `22` | `1` | `wipe(up)` | `from-top` (`topToBottom`) |
| `wipe_l` | 右 → 左（`←`） | `22` | `2` | `wipe(right)` | `from-right` (`leftToRight reverse`) |
| `wipe_u` | 下 → 上（`↑`） | `22` | `4` | `wipe(down)` | `from-bottom` (`topToBottom reverse`) |

## 3. 多击编排与跨端兼容要点
- **每击独立外层 `<p:par>`**：每一次鼠标点击对应 `mainSeq` 下的一个 `<p:par><p:cTn fill="hold"><p:stCondLst><p:cond delay="indefinite"/>`。
- **同击内级联不用 `afterEffect`，改用 `withEffect` + 毫秒 `delay`**：同击第 1 个对象设 `nodeType="clickEffect" delay="0"`，其余对象全部用 `nodeType="withEffect" delay="<ms>"`。这样在 PowerPoint、WPS、LibreOffice 三端表现完全一致，且允许折线拐角与卡片淡入实现几十毫秒的丝滑衔接。
- **隐藏初始态必须双写**：每个入场动画既要有 `<p:set style.visibility="visible">` + `presetClass="entr"`，又必须在 `<p:bldLst>` 中登记唯一一条 `<p:bldP spid="..." grpId="0"/>`（不可缺、不可重），否则放映初始画面会出现元素未隐藏的 Bug。
- **`ShapeType.line` 箭头朝向**：`pptxgenjs` 画向左（`dx < 0`）直线必须设 `flipH: true`，画向上（`dy < 0`）直线必须设 `flipV: true`，否则 `endArrowType: "triangle"` 会画在起点而不是终点。
