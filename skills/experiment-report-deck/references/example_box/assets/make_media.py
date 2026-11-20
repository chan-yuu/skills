#!/usr/bin/env python3
"""本汇报的视频和结果图（在仓库根目录执行）：
    source .claude/skills/experiment-report-deck/scripts/setup_env.sh
    $PTD_PY docs/reviews/2026-11-19_gpt_box_experiment_guide/deck/assets/make_media.py
视频：从实验原始渲染裁出两个三维视角（去掉英文表头），加中文标题、阶段、时间和说明；输出 vid/*.mp4 和同名封面帧 *.png。
结果图：用记录里的原始数据按 PPT 上的实际尺寸重画（中文标签，字号 16–18 磅），输出 fig/*.png。数字与结果记录一致。
"""
import json
import os
import sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..'))
SKILL = os.path.join(ROOT, '.claude', 'skills', 'experiment-report-deck', 'scripts')
sys.path.insert(0, SKILL)
from video_tools import Text, encode, poster, FONT_REG, FONT_BOLD  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
VID, FIG = os.path.join(HERE, 'vid'), os.path.join(HERE, 'fig')
os.makedirs(VID, exist_ok=True)
os.makedirs(FIG, exist_ok=True)
SRC = os.path.join(ROOT, 'artifacts', 'box_contact_baselines', 'f5', 'video')
BASE_EP = os.path.join(SRC, 'G0', 'ep19_seed4019.mp4')          # 基础策略，一个典型测试回合
CTRL_EP = os.path.join(SRC, 'G1c_s2', 'ep05_seed4005.mp4')      # 对照组（第 2 次训练），测试回合
REW_EP = os.path.join(SRC, 'G1_s2', 'ep05_seed4005.mp4')        # 接触奖励组（第 2 次训练），同一测试回合
NAVY, DARK, RED = '0x072C7F', '0x000000', '0xC00000'   # 与 PPT 正文同一套配色：深蓝、黑、红

# 参考动作的阶段（仿真时间，秒）；原录像第 k 帧显示仿真时间 (k+1)*0.04 s，所以原时间轴 t = 仿真时间 - 0.04
PHASES = [('蹲下接近', 0.0, 0.90), ('抓握停顿', 0.90, 1.42), ('抬起', 1.42, 2.28), ('保持', 2.28, 3.30),
          ('放回', 3.30, 4.18), ('松手站起', 4.18, 5.06), ('静止', 5.06, 9.9)]


def phase_filters(T, x, y, size=32, shift=0.04, scale=1.0, t0=0.0):
    """在原时间轴上按阶段切换字幕。scale/t0：如果片段从仿真时间 t0 开始并已截取，换算到片段时间。"""
    out = []
    for name, a, b in PHASES:
        lo, hi = max(a - shift - t0, -1), b - shift - t0
        out.append(T(f'阶段：{name}', x, y, size=size, color='white', bold=True, box='0x072C7F@0.80',
                     enable=f'gte(t,{lo:.3f})*lt(t,{hi:.3f})'))
    return out


def time_text(offset_frames):
    x = f'(0.04+(n+{offset_frames})*0.04)'
    return 't = %{eif:floor(' + x + '):d}.%{eif:mod(floor(' + x + '*100+0.5),100):d:2} s'


def v1_task():
    """搬箱任务：基础策略的一个测试回合，三维视角 + 箱底高度曲线（实际 vs 参考），0.5 倍速。"""
    T = Text()
    fc = [
        '[0:v]split=2[a][b]',
        '[a]crop=1046:384:150:46,pad=1240:440:97:56:white[top]',
        # 箱底高度曲线；盖掉英文图例
        '[b]crop=1240:150:40:445,drawbox=x=1070:y=4:w=166:h=28:color=white:t=fill,pad=1240:196:0:46:white[bot]',
        '[top][bot]vstack=inputs=2[s]',
        '[s]' + ','.join([
            T('基础策略完成一次搬箱（测试回合，0.5 倍速）', 22, 12, size=32, color=NAVY, bold=True),
            T(time_text(0), 1060, 14, size=30, color=DARK),
            *phase_filters(T, 120, 72, size=32),
            T('箱底离地高度：橙线 = 仿真里箱子的实际高度　蓝虚线 = 参考动作要求的高度　竖线 = 当前时刻', 22, 450, size=24, color=DARK),
        ]) + ',setpts=2.0*PTS[v]',
    ]
    out = os.path.join(VID, 'task_base_episode.mp4')
    info = encode([(BASE_EP, [])], ';'.join(fc), out)
    poster(out, 6.2, out.replace('.mp4', '.png'))   # 保持阶段
    return out, info


def v2_counting():
    """碰箱怎样计数：对照组一个测试回合，在 1.60 s（头碰箱）和 3.56 s（腿碰箱）各定格 2.5 s。"""
    T = Text()
    rule = '计数规则：箱子离地期间，头或腿碰到箱子一次，这个回合就记一次违规'
    base = ('[0:v]crop=1046:384:150:46,pad=1046:550:0:56:white,'
            + T('对照组策略的一个测试回合：碰箱怎样计数', 20, 12, size=30, color=NAVY, bold=True) + '[base]')
    segs = ['[base]split=5[s1][s2][s3][s4][s5]']
    # 普通播放段：显示时间和计数规则
    for lab, a, b, off in (('A', 0, 40, 0), ('B', 40, 89, 40), ('C', 89, 151, 89)):
        src = {'A': 's1', 'B': 's3', 'C': 's5'}[lab]
        segs.append(f'[{src}]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,'
                    + T(time_text(off), 880, 14, size=28, color=DARK) + ','
                    + T(rule, 20, 456, size=26, color=DARK) + f'[{lab}]')
    # 定格段：红框 + 说明
    frz = [
        ('F1', 's2', 39, (160, 56 + 186, 66, 58), '1.60 s　箱子刚离地，头碰到箱子（接触力 8.8 N）',
         '→ 头碰箱：这个回合记 1 次'),
        ('F2', 's4', 88, (198, 56 + 150, 96, 150), '3.56 s　放箱途中，腿碰到箱子（60 N，低于 200 N 也算）',
         '→ 腿碰箱：这个回合记 1 次'),
    ]
    for lab, src, k, (bx, by, bw, bh), line1, line2 in frz:
        segs.append(f'[{src}]trim=start_frame={k}:end_frame={k + 1},setpts=PTS-STARTPTS,loop=loop=61:size=1:start=0,'
                    f'setpts=N/(25*TB),drawbox=x={bx}:y={by}:w={bw}:h={bh}:color=0xC00000:t=5,'
                    + T('定格', 880, 14, size=28, color=RED, bold=True) + ','
                    + T(line1, 20, 444, size=28, color=RED, bold=True) + ','
                    + T(line2, 20, 490, size=28, color=RED, bold=True) + f'[{lab}]')
    segs.append('[A][F1][B][F2][C]concat=n=5:v=1:a=0[v]')
    out = os.path.join(VID, 'counting_example.mp4')
    info = encode([(CTRL_EP, [])], ';'.join([base] + segs), out)
    poster(out, 40 / 25 + 0.5, out.replace('.mp4', '.png'))   # 第一处定格
    return out, info


def v3_paired():
    """同一测试回合：左 = 接触奖励组，右 = 对照组；只取左侧视角，0.5 倍速。"""
    T = Text()
    fc = [
        '[0:v]crop=408:370:167:54,pad=420:420:0:50:white,' + T('加接触奖励', 129, 8, size=30, color=NAVY, bold=True) + '[L]',
        '[1:v]crop=408:370:167:54,pad=408:420:0:50:white,' + T('对照组（奖励不变）', 69, 8, size=30, color=DARK, bold=True) + '[R]',
        '[L][R]hstack=inputs=2,pad=840:530:6:56:white,' + ','.join([
            T('同一个测试回合，两种策略（0.5 倍速）', 18, 12, size=28, color=NAVY, bold=True),
            T(time_text(0), 694, 14, size=26, color=DARK),
            *phase_filters(T, 18, 484, size=28),
        ]) + ',scale=1100:-2,setpts=2.0*PTS[v]',
    ]
    out = os.path.join(VID, 'paired_reward_vs_control.mp4')
    info = encode([(REW_EP, []), (CTRL_EP, [])], ';'.join(fc), out)
    poster(out, 3.5, out.replace('.mp4', '.png'))
    return out, info


def v4_lift():
    """基础策略抬起过程：三维视角 + 箱子受力曲线，仿真 1.20–3.00 s，0.25 倍速。"""
    T = Text()
    k0, k1 = 29, 75   # 原录像第 29 帧 = 仿真 1.20 s，第 74 帧 = 3.00 s
    fc = [
        f'[0:v]trim=start_frame={k0}:end_frame={k1},setpts=PTS-STARTPTS,split=2[a][b]',
        '[a]crop=1046:384:150:46,pad=1240:440:97:56:white[top]',
        '[b]crop=1240:140:40:588,drawbox=x=895:y=6:w=340:h=26:color=white:t=fill,pad=1240:186:0:46:white[bot]',
        '[top][bot]vstack=inputs=2[s]',
        '[s]' + ','.join([
            T('基础策略抬起箱子的过程（0.25 倍速）', 22, 12, size=32, color=NAVY, bold=True),
            T(time_text(k0), 1060, 14, size=30, color=DARK),
            T('箱子受到的力（牛，对数坐标）：棕 = 手以外的部位　绿 = 左手　红 = 右手　灰 = 地面', 22, 450, size=24, color=DARK),
        ]) + ',setpts=4.0*PTS[v]',
    ]
    out = os.path.join(VID, 'base_lift_slow.mp4')
    info = encode([(BASE_EP, [])], ';'.join(fc), out)
    poster(out, 5.0, out.replace('.mp4', '.png'))
    return out, info


# ------------------------------------------------------------------ 结果图
def mpl():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    for f in (FONT_REG, FONT_BOLD):
        font_manager.fontManager.addfont(f)
    name = font_manager.FontProperties(fname=FONT_REG).get_name()
    plt.rcParams.update({'font.family': name, 'font.size': 16, 'axes.unicode_minus': False, 'axes.spines.top': False,
                         'axes.spines.right': False, 'savefig.dpi': 200, 'axes.titlesize': 18, 'axes.titleweight': 'bold'})
    return plt


def f1_error(plt):
    """下一拍距离预测误差：三种箱子预测方法的超越比例（同一批 28644 个样本）。"""
    z = np.load(os.path.join(ROOT, 'artifacts', 'box_onestep_extrap', 'main', 'samples.npz'))
    y = z['y']
    curves = [('pF', '假设箱子这一拍不动（原方法）', '#C00000', '-'), ('pE', '用前两帧外推箱子位置', '#072C7F', '-'),
              ('pO', '用真实的下一帧位置（只作参照）', '#7F7F7F', '--')]
    fig, ax = plt.subplots(figsize=(7.3, 4.6))
    label_at = {'pF': (20.5, 0.2), 'pE': (11.0, 0.028), 'pO': (0.4, 0.0011)}
    for key, lab, col, ls in curves:
        e = np.sort(np.abs(z[key] - y) * 1000)
        frac = 1.0 - np.arange(e.size) / e.size
        ax.step(e, frac, where='post', color=col, ls=ls, lw=2.4, label=lab)
        p95 = np.percentile(e, 95)
        ax.plot([p95], [0.05], 'o', color=col, ms=8, zorder=5)
        ax.annotate(f'{p95:.2f} mm', (p95, 0.05), xytext=label_at[key], color=col, fontsize=16, fontweight='bold', ha='left',
                    arrowprops=dict(arrowstyle='-', color=col, lw=1.2))
    ax.axhline(0.05, color='#9A9A9A', lw=1)
    ax.text(30.5, 0.056, '5%', ha='right', va='bottom', color='#7F7F7F', fontsize=14.5)   # 交点 = 95% 分位，在页面文字里说明
    ax.plot([10, 10], [6e-5, 1.05], color='#000000', lw=1.6, ls=':')
    ax.text(10.4, 0.62, '要求 ≤ 10 mm', color='#000000', fontsize=16)
    ax.set_yscale('log')
    ax.set_xlim(0, 31)
    ax.set_ylim(8e-7, 1.05)
    ax.set_xlabel('下一拍距离的预测误差（mm）')
    ax.set_ylabel('误差超过该值的样本比例')
    ax.legend(loc='lower left', fontsize=14.5, frameon=False, bbox_to_anchor=(0.0, 0.0))
    fig.tight_layout()
    out = os.path.join(FIG, 'pred_error.png')
    fig.savefig(out, facecolor='white')
    plt.close(fig)
    return out


def recolor_render(img):
    """把原渲染图换成 PPT 的配色：橙色连杆 → 红（#C00000 色相），洋红定位框 → 深蓝（#072C7F），手腕上的绿色标记去色。
    只改色相（保留明暗），所以连杆的光影不变。"""
    import colorsys  # noqa: F401
    from matplotlib.colors import hsv_to_rgb, rgb_to_hsv
    hsv = rgb_to_hsv(img.astype(float) / 255.0)
    h, s_, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    orange = (h >= 12) & (h <= 62) & (s_ > 0.30) & (v > 0.25)
    magenta = (h >= 285) & (h <= 345) & (s_ > 0.35)
    green = (h >= 80) & (h <= 185) & (s_ > 0.30)
    hsv[..., 0] = np.where(orange, 0.0, hsv[..., 0])
    hsv[..., 2] = np.where(orange, v * 0.82, hsv[..., 2])
    hsv[..., 0] = np.where(magenta, 222 / 360, hsv[..., 0])
    hsv[..., 1] = np.where(magenta, 0.95, hsv[..., 1])
    hsv[..., 2] = np.where(magenta, np.minimum(v, 0.55), hsv[..., 2])
    hsv[..., 1] = np.where(green, 0.0, hsv[..., 1])
    return (hsv_to_rgb(hsv) * 255).round().astype(np.uint8)


def f2_hip(plt):
    """同一姿态、同一根左髋连杆：过滤器的简化形状 vs 仿真器的碰撞形状（投影到同一平面，单位 mm）。"""
    from matplotlib.patches import Circle, Polygon
    fv = json.load(open(os.path.join(ROOT, 'results', 'tests', 'W3', '2026-11-19_box_filter_onoff', 'data', 'figure_values.json')))
    v = fv['view']
    o, e1, e2 = np.array(v['origin_world']), np.array(v['e1']), np.array(v['e2'])
    proj = lambda P: np.stack([(np.asarray(P) - o) @ e1, (np.asarray(P) - o) @ e2], -1) * 1000.0  # noqa: E731

    def hull(pts):
        pts = sorted(map(tuple, np.round(pts, 6)))
        if len(pts) < 3:
            return np.array(pts)
        cross = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])  # noqa: E731
        lo, up = [], []
        for p in pts:
            while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
                lo.pop()
            lo.append(p)
        for p in reversed(pts):
            while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
                up.pop()
            up.append(p)
        return np.array(lo[:-1] + up[:-1])

    dr = fv['drawn']
    # 过滤器的简化形状：箱子 = 有向外包盒外扩 1 cm 圆角（投影 = 角点凸包再外扩 10 mm）；髋 = 一串球
    core = proj(dr['proxy_box']['core_corners_world'])
    ang = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    rounded = hull(np.concatenate([core + 10.0 * np.stack([np.cos(a), np.sin(a)]) for a in ang]))
    plat_box = hull(proj(dr['plat_box']['vertices_world']))
    plat_link = hull(proj(dr['plat_link']['vertices_world']))
    spheres = dr['proxy_spheres']
    wx, wy = fv['window_mm']['e1'], fv['window_mm']['e2']
    wp, wq = np.array(dr['witness_proxy_2d_mm']), np.array(dr['witness_plat_2d_mm'])
    # 核对：投影后球 #4 的圆心与记录里的二维坐标一致
    c4 = [s for s in spheres if s['index'] == 4][0]
    assert np.allclose(proj([c4['center_world']])[0], c4['center_2d_mm'], atol=1e-3), '投影与记录不一致'

    fig = plt.figure(figsize=(12.1, 4.3))
    gs = fig.add_gridspec(2, 3, height_ratios=[3.3, 0.7], width_ratios=[3.0, 4.2, 4.2], hspace=0.55, wspace=0.06,
                          left=0.01, right=0.975, top=0.91, bottom=0.17)
    # 全身渲染（取自原叠加图的左图，只裁画面，不带原标题；去掉原图指向下方标签的洋红色箭头）：橙色是这根左髋连杆
    from PIL import Image
    src = os.path.join(ROOT, 'results', 'tests', 'W3', '2026-11-19_box_filter_onoff', 'figures', 'frame45_seed3024_left_hip_overlay.png')
    ren = np.asarray(Image.open(src).convert('RGB').crop((74, 342, 718, 923))).copy()
    mag = (ren[..., 0] > 170) & (ren[..., 1] < 110) & (ren[..., 2] > 100)
    rows = np.where(mag.any(1))[0]
    frame_bottom = max(r for r in rows if mag[r].sum() > 60)          # 洋红框的下边
    for r in range(frame_bottom + 3, ren.shape[0]):
        for c in np.where(mag[r])[0]:
            lft = ren[r, max(c - 6, 0)].astype(int)
            rgt = ren[r, min(c + 6, ren.shape[1] - 1)].astype(int)
            ren[r, c] = ((lft + rgt) // 2).astype(np.uint8)
    ren = recolor_render(ren)
    ar = fig.add_subplot(gs[0, 0])
    ar.imshow(ren)
    ar.set_axis_off()
    ar.set_title('开始抓箱时的姿态', color='#000000')
    fig.text(0.13, 0.2, '红色：这根左髋连杆', ha='center', color='#C00000', fontsize=16, fontweight='bold')
    axes = [fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[0, 2])]
    box_kw = dict(facecolor='#D6DEEF', edgecolor='#072C7F', lw=1.8)
    for k, ax in enumerate(axes):
        ax.set_xlim(*wx)
        ax.set_ylim(*wy)
        ax.set_aspect('equal')
        ax.set_xticks([])
        ax.set_yticks([])
        for s_ in ('top', 'right', 'left', 'bottom'):
            ax.spines[s_].set_visible(True)
            ax.spines[s_].set_color('#C8C8C8')
    a0, a1 = axes
    a0.add_patch(Polygon(rounded, closed=True, **box_kw))
    for s_ in spheres:
        hl = s_['index'] == 4
        a0.add_patch(Circle(s_['center_2d_mm'], s_['radius_mm'], facecolor=('#F3CFCF' if hl else 'none'), alpha=0.85 if hl else 1,
                            edgecolor='#C00000', lw=2.2 if hl else 1.2, ls='-' if hl else '--'))
    a0.plot(wp[:, 0], wp[:, 1], color='#000000', lw=3)
    a0.annotate('陷入 16.08 mm', wp.mean(0), xytext=(-95, -95), textcoords='offset points', color='#C00000', fontsize=17, fontweight='bold',
                arrowprops=dict(arrowstyle='->', color='#C00000', lw=1.6))
    a0.text(wx[0] + 5, wy[1] - 6, '箱子', color='#072C7F', fontsize=17, va='top', fontweight='bold')
    a0.text(wx[1] - 6, wy[0] + 6, '髋部的球', color='#C00000', fontsize=17, va='bottom', ha='right', fontweight='bold')
    a0.set_title('过滤器的简化形状：已经陷进箱子', color='#000000')
    a1.add_patch(Polygon(plat_box, closed=True, **box_kw))
    a1.add_patch(Polygon(plat_link, closed=True, facecolor='#E3E3E3', edgecolor='#404040', lw=1.8))
    a1.plot(wq[:, 0], wq[:, 1], color='#000000', lw=3)
    a1.annotate('空隙 2.80 mm', wq.mean(0), xytext=(-95, -95), textcoords='offset points', color='#072C7F', fontsize=17, fontweight='bold',
                arrowprops=dict(arrowstyle='->', color='#072C7F', lw=1.6))
    a1.text(wx[0] + 5, wy[1] - 6, '箱子', color='#072C7F', fontsize=17, va='top', fontweight='bold')
    a1.text(wx[1] - 6, wy[0] + 6, '髋部', color='#404040', fontsize=17, va='bottom', ha='right', fontweight='bold')
    a1.set_title('仿真器的碰撞形状：还有空隙', color='#000000')
    # 数轴
    ax = fig.add_subplot(gs[1, 1:])
    ax.set_xlim(-20, 10)
    ax.set_ylim(0, 1)
    ax.set_yticks([])
    for s_ in ('left', 'right', 'top'):
        ax.spines[s_].set_visible(False)
    ax.axvspan(-20, -5, color='#F6DADA')
    ax.axvspan(-5, 10, color='#E6ECF7')
    ax.axvline(-5, color='#072C7F', ls='--', lw=1.6)
    ax.text(-4.8, 0.62, '可行线 −5 mm', color='#072C7F', fontsize=15)
    for xv, col, lab, dx in ((-16.08, '#C00000', '简化形状 −16.08', 0.4), (2.80, '#072C7F', '仿真器形状 +2.80', 0.4)):
        ax.plot([xv], [0.35], marker='v', color=col, ms=13)
        ax.text(xv + dx, 0.3, lab, color=col, fontsize=15, fontweight='bold', va='center')
    ax.set_xlabel('最小距离（mm，负数表示陷入）；两者相差 18.88 mm', fontsize=15)
    out = os.path.join(FIG, 'hip_two_shapes.png')
    fig.savefig(out, facecolor='white')
    plt.close(fig)
    return out


def f3_feasible(plt):
    """开始生效那一刻（0.9 s）每个回合的最小距离：横轴 = 仿真器的碰撞形状，纵轴 = 过滤器用的形状。"""
    s2 = json.load(open(os.path.join(ROOT, 'results', 'tests', 'W3', '2026-11-19_box_filter_onoff', 'data', 's2_precheck.json')))
    t87 = json.load(open(os.path.join(ROOT, 'results', 'tests', 'W3', '2026-11-19_act45_geometry', 'data', 'episodes_compact.json')))
    old = {e['seed']: e for e in t87}
    xs, y_new, ok, y_old = [], [], [], []
    for e in s2['frame45_per_episode']:
        xs.append(e['plat_min_mm'])
        y_new.append(e['rep_min_mm'])
        ok.append(bool(e['pass_']))
        y_old.append(old[e['seed']]['proxy_min_mm'])
    xs, y_new, y_old, ok = map(np.array, (xs, y_new, y_old, ok))
    assert ok.sum() == 36 and (y_old >= -5).sum() == 24 and (xs >= -5).sum() == 64, '计数与记录不一致'
    fig, ax = plt.subplots(figsize=(5.5, 4.6))
    ax.axhspan(-30, -5, color='#F6DADA', zorder=0)
    ax.axhline(-5, color='#072C7F', ls='--', lw=1.6)
    ax.plot([-2, 50], [-2, 50], color='#BBBBBB', lw=1.2)
    ax.text(7, 12.5, '两种算法相等', color='#8A8A8A', fontsize=13.5, rotation=31)
    ax.scatter(xs, y_old, marker='x', s=36, color='#8C8C8C', lw=1.6)
    ax.scatter(xs[ok], y_new[ok], s=42, color='#072C7F')
    ax.scatter(xs[~ok], y_new[~ok], s=42, color='#C00000')
    ax.text(49, -4.3, '可行线 −5 mm', ha='right', va='bottom', color='#072C7F', fontsize=14)
    for k, (txt, col) in enumerate(((f'红点：更贴合的球，不可行 {int((~ok).sum())} 个', '#C00000'),
                                    (f'蓝点：更贴合的球，可行 {int(ok.sum())} 个', '#072C7F'),
                                    (f'灰叉：原来的简化形状，可行 {int((y_old >= -5).sum())} 个', '#6F6F6F'))):
        ax.text(49, -10.5 - 5.2 * k, txt, ha='right', va='center', color=col, fontsize=13.5, fontweight='bold')
    ax.set_xlim(-2, 50)
    ax.set_ylim(-27, 41)
    ax.set_xlabel('仿真器碰撞形状算出的最小距离（mm）')
    ax.set_ylabel('过滤器形状算出的最小距离（mm）')
    fig.tight_layout()
    out = os.path.join(FIG, 'start_feasible.png')
    fig.savefig(out, facecolor='white')
    plt.close(fig)
    return out


if __name__ == '__main__':
    which = sys.argv[1:] or ['v1', 'v2', 'v3', 'v4', 'f1', 'f2', 'f3']
    plt = mpl() if any(w.startswith('f') for w in which) else None
    for w in which:
        res = {'v1': v1_task, 'v2': v2_counting, 'v3': v3_paired, 'v4': v4_lift}.get(w)
        if res:
            out, info = res()
            print(w, out, info)
        else:
            print(w, {'f1': f1_error, 'f2': f2_hip, 'f3': f3_feasible}[w](plt))
