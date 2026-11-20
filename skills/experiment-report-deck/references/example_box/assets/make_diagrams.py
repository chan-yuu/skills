#!/usr/bin/env python3
"""本汇报的三张示意图（按 draw-science 的约定画）：生成 .drawio（deck/drawio/）并导出 PNG/SVG 到 assets/dia/。
在仓库根目录执行：$PTD_PY docs/reviews/2026-11-19_gpt_box_experiment_guide/deck/assets/make_diagrams.py
配色与 PPT 正文一致：深蓝 = 主流程与主角，红 = 本页强调的位置，灰 = 输入与环境；网格 10 px，画布像素 / 96 = 摆放英寸。
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, '.claude', 'skills', 'experiment-report-deck', 'scripts'))
from drawio_kit import GREY, RED, band, edge, export, label, lane_label, node, qa, save  # noqa: E402

SRC = os.path.join(HERE, '..', 'drawio')
DIA = os.path.join(HERE, 'dia')
os.makedirs(SRC, exist_ok=True)


def d1_two_places():
    """图的约定
    要说明：安全约束可以在训练时写进奖励（①），也可以在执行时由安全过滤器作用在策略输出上（②）。
    类型：两条泳道的计算流程；从左到右读，上训练、下执行。摆放：研究问题页整页宽，11.9 × 3.4 in（1140 × 330 px）。
    网格：训练泳道 y 0–140，节点 y 30–90；走廊 y 140–180；执行泳道 y 180–330，节点 y 200–260，红色标签 y 270–310。
    连线：泳道内全部直连；“训练好的策略”从训练泳道末端节点下边（x 600）竖直下来，经走廊 y 160 左移到策略上方（x 410），
          两折；说明文字放在竖直段右侧的空白里，不压线。
    颜色：红 = 两个可以加约束的位置；深蓝底 = 策略（主角）；灰 = 环境与输入。
    """
    c = [band('bt', 0, 0, 1140, 140), band('be', 0, 180, 1140, 150),
         lane_label('lt', '训练', 0, 0, 90, 140), lane_label('le', '执行', 0, 180, 90, 150)]
    c += [node('t1', '仿真中采集经验', 100, 30, 200, 60, 'data'),
          node('t2', '训练世界模型', 340, 30, 180, 60),
          node('t3', '在世界模型中按奖励更新策略', 560, 30, 320, 60, 'key'),
          label('g1', '① 训练时：改奖励', 900, 30, 230, 60, size=22, color=RED, bold=True, align='left')]
    c += [edge('e_t1', 't1', 't2'), edge('e_t2', 't2', 't3')]
    c += [node('x1', '观测 + 参考动作', 100, 200, 200, 60, 'data'),
          node('x2', '策略', 340, 200, 140, 60, 'hero'),
          node('x3', '安全过滤器', 520, 200, 180, 60, 'key'),
          node('x4', 'PD 控制', 740, 200, 140, 60),
          node('x5', '机器人与箱子', 920, 200, 200, 60, 'data'),
          label('g2', '② 执行时：加安全过滤器', 460, 270, 300, 40, size=22, color=RED, bold=True),
          label('n1', '每 20 ms 循环一次', 920, 270, 200, 40, size=20, color=GREY)]
    c += [edge('e_x1', 'x1', 'x2'), edge('e_x2', 'x2', 'x3'), edge('e_x3', 'x3', 'x4'), edge('e_x4', 'x4', 'x5')]
    c += [edge('e_tr', 't3', 'x2', exit=(0.125, 1), entry=(0.5, 0), points=[(600, 160), (410, 160)]),
          label('l_tr', '训练好的策略', 610, 100, 170, 30, size=20, align='left')]
    p = save(os.path.join(SRC, 'd1_two_places.drawio'), '约束可以加在两个地方', c, 1140, 330)
    return p


def d2_action_to_torque():
    """图的约定
    要说明：策略每 20 ms 给出目标角，PD 每 5 ms 把角度差换成力矩；过滤器若启用，就插在目标角和 PD 之间。
    类型：控制回路；从上到下读。摆放：动作到力矩页右栏，5.4 × 4.6 in（520 × 440 px）。
    网格：主列 x 10–330，节点高 60、间距 30（y 10/100/190/280/370）；连线说明放在箭头右侧 x 180–370 的空隙里；
          反馈走廊 x 400，说明在 x 410–520。
    连线：主列全部直连；反馈从“机器人与箱子”右侧出发，经 x 400 回到“策略”右侧，两折、灰色虚线。
    颜色：红色虚线框 = 可选的安全过滤器；深蓝底 = 策略；灰 = 被控对象。公式用 MathJax。
    """
    x, w, h = 10, 320, 60
    ys = [10, 100, 190, 280, 370]
    c = [node('n1', '策略（每 20 ms 一次）', x, ys[0], w, h, 'hero'),
         node('n2', r'目标角 \(q^{*}=q_{0}+\alpha\,a\)', x, ys[1], w, h),
         node('n3', '安全过滤器（可选）', x, ys[2], w, h, 'key', dashed=True),
         node('n4', 'PD 控制（每 5 ms 一次）', x, ys[3], w, h),
         node('n5', '机器人与箱子', x, ys[4], w, h, 'data')]
    c += [edge('e1', 'n1', 'n2'), edge('e2', 'n2', 'n3'), edge('e3', 'n3', 'n4'), edge('e4', 'n4', 'n5')]
    lx, lw = 180, 190
    c += [label('l1', r'动作 \(a\)：29 个数', lx, ys[0] + h, lw, 30, align='left'),
          label('l2', r'目标角 \(q^{*}\)', lx, ys[1] + h, lw, 30, align='left'),
          label('l3', '改过的目标角', lx, ys[2] + h, lw, 30, align='left'),
          label('l4', r'力矩 \(\tau\)', lx, ys[3] + h, lw, 30, align='left')]
    c += [edge('fb', 'n5', 'n1', dashed=True, color=GREY, exit=(1, 0.5), entry=(1, 0.5),
               points=[(400, ys[4] + h // 2), (400, ys[0] + h // 2)]),
          label('l5', '新状态：<br>关节角<br>角速度<br>箱子位置', 410, 170, 110, 130, color='#595959', align='left')]
    p = save(os.path.join(SRC, 'd2_action_to_torque.drawio'), '动作到力矩', c, 520, 440)
    return p


def d3_filter():
    """图的约定
    要说明：过滤器每一拍把策略的目标角换成名义力矩，在满足距离约束的力矩里找离它最近的一个，再换回目标角。
    类型：计算流程，主行从左到右读，三路输入从上方汇入求解。摆放：过滤器原理页整页宽，11.9 × 2.4 in（1140 × 230 px）。
    网格：输入行 y 10–70；汇流走廊 y 70–140（汇流线 y 105）；主行 y 140–220，节点高 80（两行字）。
    连线：主行直连；中间输入直连求解框；左右两路输入在 y 105 汇到 x 590 再进求解框，各两折。
    颜色：深蓝底 = 求解（主角）；红 = 两个后面会出问题的输入（箱子一拍内不动、简化形状）；灰 = 机器人状态。
    QA：qa_drawio.py 只剩“多为文字节点”的提示——这是幻灯片里的抽象模块图，机器人和箱子在同页视频里出现，不另画图形。
    """
    c = [node('i1', '机器人当前状态', 180, 10, 220, 60, 'data'),
         node('i2', '箱子位置：一拍内不动', 440, 10, 300, 60, 'key'),
         node('i3', '简化形状：球 + 外扩的箱子', 780, 10, 340, 60, 'key')]
    y, h = 140, 80
    c += [node('b1', '策略给出的<br>目标角', 0, y, 160, h),
          node('b2', 'PD 换算成<br>名义力矩', 200, y, 160, h),
          node('b3', '求解：离名义力矩最近、<br>且满足全部约束的力矩', 400, y, 380, h, 'hero'),
          node('b4', '安全力矩', 820, y, 120, h),
          node('b5', '换回目标角，<br>交给 PD', 980, y, 160, h)]
    c += [edge('f1', 'b1', 'b2'), edge('f2', 'b2', 'b3'), edge('f3', 'b3', 'b4'), edge('f4', 'b4', 'b5')]
    c += [edge('g2', 'i2', 'b3', exit=(0.5, 1), entry=(0.5, 0)),
          edge('g1', 'i1', 'b3', exit=(0.5, 1), entry=(0.5, 0), points=[(290, 105), (590, 105)]),
          edge('g3', 'i3', 'b3', exit=(0.5, 1), entry=(0.5, 0), points=[(950, 105), (590, 105)])]
    p = save(os.path.join(SRC, 'd3_filter.drawio'), '安全过滤器的一拍', c, 1140, 230)
    return p


if __name__ == '__main__':
    for f in (d1_two_places, d2_action_to_torque, d3_filter):
        path = f()
        print('==', os.path.basename(path))
        print(qa(path))
        if '--no-export' not in sys.argv:
            print(export(path, DIA))
