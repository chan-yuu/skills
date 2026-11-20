"""场景基类：帧精确时钟、配音绑定（say / 卡点）、音效与视频片段事件导出、HUD（左上章节导航）。

画面上不再出现出处角标、“我们的观点”标签之类的说明文字（v5）：self.src() / self.opinion() 只把信息记进时间轴事件
（PPT 模式、storyboard 核对用），不画任何东西。章号、章名、章节顺序读自 video.yaml。

时间轴约定（方案 §7）：每次 play/wait 的帧数 = round(run_time × fps)（对 Manim 打补丁，渲染与缓存两条路径一致），
场景维护自己的帧计数 self.F，所有事件时间 = 帧号 / fps，导出到 build/timeline/<Scene>.json。
"""
import hashlib
import json
import os
import subprocess
from contextlib import contextmanager

import numpy as np
from manim import *  # noqa: F401,F403
from manim.renderer.cairo_renderer import CairoRenderer
from manim.utils.rate_functions import smooth

from .style import *  # noqa: F401,F403
from .project import chapter_of, chapters

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, 'assets', 'figures')
VID = os.path.join(ROOT, 'assets', 'videos')


def _nframes(d):
    return max(1, int(round(d * config.frame_rate)))


# ---- 帧精确补丁 ---------------------------------------------------------------
def _get_time_progression(self, run_time, description, n_iterations=None, override_skip_animations=False):
    from tqdm import tqdm
    if self.renderer.skip_animations and not override_skip_animations:
        times = [run_time]
    else:
        times = np.arange(_nframes(run_time)) / config.frame_rate
    return tqdm(times, desc=description, total=n_iterations, leave=config['progress_bar'] == 'leave',
                disable=config['progress_bar'] == 'none')


def _freeze_current_frame(self, duration):
    self.add_frame(self.get_frame(), num_frames=_nframes(duration))


Scene.get_time_progression = _get_time_progression
CairoRenderer.freeze_current_frame = _freeze_current_frame

# ---- 配音索引 -----------------------------------------------------------------
_VO = None


def voice_manifest():
    global _VO
    if _VO is None:
        _VO = json.load(open(os.path.join(ROOT, 'voice', 'manifest.json'), encoding='utf-8'))
    return _VO




class Voice:
    """一句台词的上下文：v.t('关键词') 返回该词在本句中的起始时刻（秒，相对句首）。"""

    def __init__(self, scene, lid, info, f0):
        self.s, self.id, self.info, self.f0 = scene, lid, info, f0
        self.dur = info['dur']

    def t(self, key, nth=0, frac=None):
        sp = self.info['spoken']
        if frac is not None:
            return self.dur * frac
        pos = -1
        for _ in range(nth + 1):
            pos = sp.find(key, pos + 1)
        if pos < 0:
            raise KeyError(f'[{self.id}] 找不到卡点词「{key}」: {sp}')
        return self.info['char_t'][pos]

    def elapsed(self):
        return (self.s.F - self.f0) / config.frame_rate

    def left(self):
        return self.dur - self.elapsed()

    def until(self, key=None, nth=0, frac=None, lead=0.0):
        """等到关键词出现（可提前 lead 秒）。已过则不等。"""
        target = self.t(key, nth, frac) - lead
        d = target - self.elapsed()
        if d > 1.0 / config.frame_rate:
            self.s.wait(d)


class VScene(MovingCameraScene):
    CH = None              # 章号：缺省时按 video.yaml 自动取（numbered: false 的章没有章号）
    CH_TITLE = ''          # 章名：缺省时取 video.yaml 的 title

    # -------------------------------------------------------------- 生命周期
    def setup(self):
        super().setup()
        try:
            c = chapter_of(type(self).__name__)
            self.CH_INDEX = c['index']
            if self.CH is None:
                self.CH = c['number']
            if not self.CH_TITLE:
                self.CH_TITLE = c['title']
        except KeyError:
            self.CH_INDEX = 0
        self.camera.background_color = BG
        self.F = 0
        self.events = []
        self.vo = voice_manifest()
        self.hud = VGroup()
        self._src = None
        self._opn = None
        self._nav = None

    def play(self, *args, **kwargs):
        super().play(*args, **kwargs)
        self.F += _nframes(self.duration)

    def hold(self, d):
        if d > 1.0 / config.frame_rate:
            self.wait(d)

    @property
    def now(self):
        return self.F / config.frame_rate

    def tear_down(self):
        super().tear_down()
        od = os.path.join(ROOT, 'build', 'timeline_ppt' if PPT else 'timeline')
        os.makedirs(od, exist_ok=True)
        json.dump(dict(scene=type(self).__name__, chapter=self.CH_INDEX, fps=config.frame_rate, frames=self.F,
                       duration=self.now, events=self.events),
                  open(os.path.join(od, f'{type(self).__name__}_{int(config.frame_rate)}fps.json'), 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)

    # -------------------------------------------------------------- 配音
    @contextmanager
    def say(self, lid, gap=0.3):
        info = self.vo[lid]
        self.events.append(dict(type='voice', id=lid, t=self.now, dur=info['dur'], wav=info['wav'],
                                display=info['display']))
        v = Voice(self, lid, info, self.F)
        yield v
        rem = info['dur'] + gap - v.elapsed()
        if rem > 0.5 / config.frame_rate:
            self.wait(rem)

    def sfx(self, name, db=0.0, step=0):
        self.events.append(dict(type='sfx', name=name, t=self.now, db=db, step=step))

    # -------------------------------------------------------------- HUD
    def _frame_tf(self, mob_home):
        """把以默认相机为参照的 HUD 摆放映射到当前相机画框。"""
        fr = self.camera.frame
        s = fr.width / config.frame_width
        return mob_home.copy().scale(s, about_point=ORIGIN).shift(fr.get_center())

    def nav(self, active=None, animate=True):
        """左上角章节导航：全片各章名排成一行，当前章点亮、已讲过的章变亮灰。active 参数保留兼容，忽略。"""
        if PPT:
            self.events.append(dict(type='nav', active=[self.CH_INDEX], t=self.now))
            return VGroup()
        cells = VGroup()
        for c in chapters():
            on = c['index'] == self.CH_INDEX
            done = c['index'] < self.CH_INDEX
            t = T(c['title'], size=20, color=BG if on else (SUB if done else DIM), weight=BOLD if on else NORMAL)
            b = RoundedRectangle(width=t.width + 0.26, height=0.38, corner_radius=0.08,
                                 stroke_width=1.5, stroke_color=ACC if on else DIM,
                                 fill_color=ACC if on else BG, fill_opacity=1 if on else 0)
            t.move_to(b)
            cells.add(VGroup(b, t))
        cells.arrange(RIGHT, buff=0.1)
        g = cells
        if g.width > config.frame_width - 0.8:
            g.scale_to_fit_width(config.frame_width - 0.8)
        g.to_corner(UL, buff=0.32)
        g = self._frame_tf(g)
        if self._nav is None:
            self._nav = g
            if animate:
                self.play(FadeIn(g, shift=0.1 * DOWN), run_time=0.5)
            else:
                self.add(g)
        else:
            old = self._nav
            self._nav = g
            self.play(ReplacementTransform(old, g), run_time=0.6)
        return g

    def src(self, text, animate=True):
        """记录本镜头对应的原文位置（只写进时间轴事件，不在画面上显示）。"""
        self.events.append(dict(type='src', text=text, t=self.now))
        return VGroup()

    def opinion(self, on=True):
        """记录批判段落的起止（只写进时间轴事件，不在画面上显示）。"""
        self.events.append(dict(type='opinion', on=bool(on), t=self.now))

    def hud_mobs(self):
        return [m for m in (self._nav, self._src, self._opn) if m is not None]

    # -------------------------------------------------------------- 镜头推拉（HUD 跟随画框，保持屏幕位置不变）
    def cam(self, center=None, width=None, run_time=2.0, extra=()):
        fr = self.camera.frame
        c0, w0 = fr.get_center(), fr.width
        c1 = np.array(center if center is not None else c0, dtype=float)
        if hasattr(center, 'get_center'):
            c1 = center.get_center()
        w1 = width or w0
        s = w1 / w0
        anims = [fr.animate.set(width=w1).move_to(c1)]
        for m in self.hud_mobs():
            # 屏幕相对位置不变：x' = c1 + s (x - c0)
            anims.append(m.animate.scale(s, about_point=c0).shift(c1 - c0))
        self.play(*anims, *extra, run_time=run_time)

    def cam_reset(self, run_time=1.5):
        self.cam(center=ORIGIN, width=config.frame_width, run_time=run_time)

    # -------------------------------------------------------------- 章节标题卡（2 s，转场音效 + 配乐落点）
    def chapter_card(self, subtitle=''):
        self.events.append(dict(type='chapter', ch=self.CH, t=self.now))
        if PPT:
            self.events.append(dict(type='chapter_title', title=self.CH_TITLE, sub=subtitle, t=self.now))
            return
        num = T(f'第 {self.CH} 章', size=30, color=ACC) if self.CH else None
        ttl = T(self.CH_TITLE, size=60, weight=BOLD)
        sub = T(subtitle, size=28, color=SUB) if subtitle else None
        g = VGroup(*[m for m in (num, ttl, sub) if m is not None]).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=ACC, stroke_width=3).next_to(g, DOWN, buff=0.35)
        self.sfx('whoosh')
        self.play(*([FadeIn(num, shift=0.2 * UP)] if num else []), Write(ttl), Create(bar),
                  *([FadeIn(sub)] if sub else []), run_time=1.0)
        self.wait(0.7)
        self.play(FadeOut(VGroup(g, bar), shift=0.3 * UP), run_time=0.5)

    def clear_stage(self, keep=(), run_time=0.6):
        hud = set(id(m) for m in self.hud_mobs())
        keep_ids = set(id(m) for m in keep)
        ms = [m for m in self.mobjects if id(m) not in hud and id(m) not in keep_ids]
        if ms:
            self.play(*[FadeOut(m) for m in ms], run_time=run_time)

    # -------------------------------------------------------------- 论文原图 / 视频
    def fig(self, name, height=None, width=None):
        im = ImageMobject(os.path.join(FIG, name))
        if height:
            im.height = height
        if width:
            im.width = width
        return im

    def still(self, clip, t):
        """视频片段在 t 秒处的静帧（ffmpeg 抽帧，缓存）。"""
        src = os.path.join(VID, 'norm', clip + '.mp4')
        if not os.path.exists(src):
            src = os.path.join(VID, 'raw', clip + '.mp4')
        od = os.path.join(VID, 'stills')
        os.makedirs(od, exist_ok=True)
        out = os.path.join(od, f'{clip}_{t:.3f}.png')
        if not os.path.exists(out):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', src, '-frames:v', '1', out],
                           check=True)
        return ImageMobject(out)

    def px_rect(self, mob):
        """对象在输出视频中的像素框 (x, y, w, h)（按当前相机）。"""
        fr = self.camera.frame
        W, H = config.pixel_width, config.pixel_height
        sx = W / fr.width
        sy = H / fr.height
        c = fr.get_center()
        ul = mob.get_corner(UL)
        dr = mob.get_corner(DR)
        x = (ul[0] - (c[0] - fr.width / 2)) * sx
        y = ((c[1] + fr.height / 2) - ul[1]) * sy
        w = (dr[0] - ul[0]) * sx
        h = (ul[1] - dr[1]) * sy
        return [x / W, y / H, w / W, h / H]   # 归一化，合成时乘以实际分辨率

    def video_frame(self, clip, t, height=None, width=None, border=SUB):
        im = self.still(clip, t)
        if height:
            im.height = height
        if width:
            im.width = width
        b = SurroundingRectangle(im, buff=0.03, corner_radius=0.06, stroke_color=border, stroke_width=2)
        return Group(im, b)

    def play_clip(self, vf, clip, t_in, t_out, speed=1.0, label=None, wait=True):
        """在 vf（video_frame 返回的 Group）位置播放片段 [t_in, t_out]；结束后画面换成 t_out 静帧。
        合成时由 ffmpeg 把真实视频叠加到该矩形内（方案 §6）。"""
        im = vf[0]
        dur = (t_out - t_in) / speed
        self.events.append(dict(type='clip', clip=clip, t=self.now, dur=round(_nframes(dur) / config.frame_rate, 4),
                                t_in=t_in, t_out=t_out, speed=speed, rect=self.px_rect(im)))
        if wait:
            self.wait(dur)
        new = self.still(clip, max(0.0, t_out - 0.04))
        new.height = im.height
        new.move_to(im)
        self.remove(vf)
        vf.submobjects[0] = new
        self.add(vf)
        return dur


# ---- 2D 简化人形（侧视）---------------------------------------------------------
class Stick(VGroup):
    """侧视简化人形。pose：各段相对竖直方向的绝对角（弧度，逆时针为正）。
    root='foot' 时脚踝固定在 base（接触约束下的运动学）；root='hip' 时髋固定、脚随运动（自由关节链）。"""
    L = dict(shin=0.95, thigh=0.95, torso=1.05, neck=0.18, uarm=0.62, farm=0.58)
    DEFAULT = dict(shin=0.0, thigh=0.0, torso=0.0, uarm=0.15, farm=0.35, head=0.0)

    def __init__(self, pose=None, base=ORIGIN, root='foot', color=TXT, joint_color=None, scale=1.0,
                 hip_pos=None, foot_angle=0.0, **kw):
        super().__init__(**kw)
        self.pose = dict(self.DEFAULT, **(pose or {}))
        self.base = np.array(base, dtype=float)
        self.root, self.col, self.k = root, color, scale
        self.jcol = joint_color or color
        self.hip_pos = hip_pos
        self.foot_angle = foot_angle
        self.build()

    @staticmethod
    def _dir(a):
        return np.array([-np.sin(a), np.cos(a), 0.0])

    def joints(self):
        p, L, k = self.pose, self.L, self.k
        if self.root == 'foot':
            ankle = self.base.copy()
            knee = ankle + k * L['shin'] * self._dir(p['shin'])
            hip = knee + k * L['thigh'] * self._dir(p['thigh'])
        else:
            hip = np.array(self.hip_pos if self.hip_pos is not None else self.base, dtype=float)
            knee = hip - k * L['thigh'] * self._dir(p['thigh'])
            ankle = knee - k * L['shin'] * self._dir(p['shin'])
        sh = hip + k * L['torso'] * self._dir(p['torso'])
        neck = sh + k * L['neck'] * self._dir(p['torso'])
        head = neck + k * 0.24 * self._dir(p['torso'] + p.get('head', 0))
        elbow = sh + k * L['uarm'] * self._dir(np.pi + p['uarm'])
        hand = elbow + k * L['farm'] * self._dir(np.pi + p['farm'])
        fa = self.foot_angle
        heel = ankle + k * np.array([-0.12 * np.cos(fa), -0.12 * np.sin(fa) - 0.06, 0])
        toe = ankle + k * np.array([0.38 * np.cos(fa), 0.38 * np.sin(fa) - 0.06, 0])
        return dict(ankle=ankle, knee=knee, hip=hip, sh=sh, neck=neck, head=head, elbow=elbow, hand=hand,
                    heel=heel, toe=toe)

    def build(self):
        j = self.joints()
        c, sw = self.col, 7 * self.k
        segs = VGroup(
            Line(j['heel'], j['toe'], color=c, stroke_width=sw + 2),
            Line(j['ankle'], j['knee'], color=c, stroke_width=sw),
            Line(j['knee'], j['hip'], color=c, stroke_width=sw),
            Line(j['hip'], j['sh'], color=c, stroke_width=sw + 3),
            Line(j['sh'], j['neck'], color=c, stroke_width=sw - 1),
            Line(j['sh'], j['elbow'], color=c, stroke_width=sw - 1),
            Line(j['elbow'], j['hand'], color=c, stroke_width=sw - 1),
        )
        head = Circle(radius=0.2 * self.k, color=c, stroke_width=sw - 2, fill_color=BG, fill_opacity=1).move_to(j['head'])
        dots = VGroup(*[Dot(j[n], radius=0.055 * self.k, color=self.jcol) for n in ('ankle', 'knee', 'hip', 'sh', 'elbow')])
        self.submobjects = []
        self.add(segs, head, dots)
        self.J = j
        return self

    def set_pose(self, **kw):
        self.pose.update(kw)
        return self.build()


def pose_anim(stick, target, run_time=1.5, rate_func=smooth, **extra):
    """在两个姿态之间插值（关节角线性插值，形状连续）。extra 可改 base/hip_pos/foot_angle 的终值。"""
    p0 = dict(stick.pose)
    b0 = stick.base.copy()
    h0 = None if stick.hip_pos is None else np.array(stick.hip_pos, dtype=float)
    fa0 = stick.foot_angle
    p1 = dict(p0, **target)
    b1 = np.array(extra.get('base', b0), dtype=float)
    h1 = np.array(extra['hip_pos'], dtype=float) if 'hip_pos' in extra else h0
    fa1 = extra.get('foot_angle', fa0)

    def upd(m, a):
        m.pose = {k: p0[k] + (p1[k] - p0[k]) * a for k in p0}
        m.base = b0 + (b1 - b0) * a
        if h0 is not None:
            m.hip_pos = h0 + (h1 - h0) * a
        m.foot_angle = fa0 + (fa1 - fa0) * a
        m.build()

    return UpdateFromAlphaFunc(stick, upd, run_time=run_time, rate_func=rate_func)


# ---- 中间片段编码质量：Manim 默认 crf 23 在深色背景上会出色带（方案 §7 画质），改为 crf 14 + tune animation
from manim.scene.scene_file_writer import SceneFileWriter  # noqa: E402
from manim.scene.scene_file_writer import to_av_frame_rate  # noqa: E402
from queue import Queue  # noqa: E402
from threading import Thread  # noqa: E402
import av  # noqa: E402


def _open_partial_movie_stream(self, file_path=None):
    if file_path is None:
        file_path = self.partial_movie_files[self.renderer.num_plays]
    self.partial_movie_file_path = file_path
    fps = to_av_frame_rate(config.frame_rate)
    opts = {'an': '1', 'crf': '14', 'preset': 'medium', 'tune': 'animation'}
    with av.open(file_path, mode='w') as video_container:
        stream = video_container.add_stream('libx264', rate=fps, options=opts)
        stream.pix_fmt = 'yuv420p'
        stream.width = config.pixel_width
        stream.height = config.pixel_height
        self.video_container = video_container
        self.video_stream = stream
        self.queue = Queue()
        self.writer_thread = Thread(target=self.listen_and_write, args=())
        self.writer_thread.start()


SceneFileWriter.open_partial_movie_stream = _open_partial_movie_stream
