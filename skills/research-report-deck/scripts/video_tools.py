#!/usr/bin/env python3
"""用 ffmpeg 把实验录像改成适合放进汇报的短视频：裁切、加中文字幕、定格、变速、并排、抽封面帧。

在 make_media.py 之类的脚本里 import 使用（sys.path 加上本目录）：
    from video_tools import Text, run, probe, encode, poster, FONT_REG, FONT_BOLD
约定：
  - 输出 H.264 + yuv420p + faststart，25 帧/秒，PowerPoint 能直接播放；不带声音。
  - 字幕一律写进临时文本文件，用 drawtext 的 textfile= 读取，避免转义问题。
  - 中文字体优先 HarmonyOS Sans SC，没有就用 Noto Sans CJK SC。
  - 所有命令用 taskset 绑核（环境变量 ERD_CORES，默认 0-7,10,11,14-29：本机逻辑 CPU 8、9 热机会算错）。
  - 字号：视频在 PPT 里通常放 7–11 英寸宽；视频宽 1000–1300 像素时，字号 28–34 像素约等于 PPT 里 16–18 磅。
"""
import json
import os
import subprocess
import tempfile

CORES = os.environ.get('ERD_CORES', '0-7,10,11,14-29')


def _first(paths):
    for p in paths:
        if os.path.exists(p):
            return p
    raise FileNotFoundError('找不到中文字体：' + ', '.join(paths))


def _yahei(name):
    """本机装了微软雅黑（msyh.ttc / msyhbd.ttc）就优先用它，与 PPT 正文同一字体；没装返回空列表。"""
    import glob
    out = []
    for root in (os.path.expanduser('~/.local/share/fonts'), os.path.expanduser('~/.fonts'), '/usr/share/fonts', '/usr/local/share/fonts'):
        out += sorted(glob.glob(os.path.join(root, '**', name), recursive=True))
    return out


# 视频字幕和 matplotlib 结果图用的字体：微软雅黑 > HarmonyOS Sans SC > Noto Sans CJK SC
FONT_REG = _first(_yahei('msyh.ttc') + ['/usr/share/fonts/truetype/chinese/HarmonyOS_Sans_SC_Regular.ttf',
                                        '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'])
FONT_BOLD = _first(_yahei('msyhbd.ttc') + ['/usr/share/fonts/truetype/chinese/HarmonyOS_Sans_SC_Bold.ttf',
                                           '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', FONT_REG])


def run(args):
    subprocess.run(['taskset', '-c', CORES] + list(args), check=True)


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                          'stream=width,height,r_frame_rate,nb_frames:format=duration', '-of', 'json', path],
                         check=True, capture_output=True, text=True).stdout
    j = json.loads(out)
    st = j['streams'][0]
    num, den = st['r_frame_rate'].split('/')
    return {'w': int(st['width']), 'h': int(st['height']), 'fps': float(num) / float(den),
            'duration': float(j['format']['duration']), 'frames': int(st.get('nb_frames') or 0)}


class Text:
    """生成 drawtext 滤镜串；文本写进临时文件。"""

    def __init__(self):
        self.dir = tempfile.mkdtemp(prefix='erd_txt_')
        self.n = 0

    def __call__(self, text, x, y, size=30, color='white', bold=False, box=None, enable=None, border=0, border_color='black'):
        self.n += 1
        f = os.path.join(self.dir, f't{self.n}.txt')
        with open(f, 'w', encoding='utf-8') as fh:
            fh.write(text)
        s = (f"drawtext=fontfile={FONT_BOLD if bold else FONT_REG}:textfile={f}:x={x}:y={y}:"
             f"fontsize={size}:fontcolor={color}")
        if box:
            s += f":box=1:boxcolor={box}:boxborderw=10"
        if border:
            s += f":borderw={border}:bordercolor={border_color}"
        if enable:
            s += f":enable='{enable}'"
        return s


def encode(inputs, filter_complex, out, label='v', fps=25, crf=20):
    """inputs：[(路径, 额外输入参数列表)]；filter_complex 里最后输出 [label]。"""
    args = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error']
    for p, extra in inputs:
        args += list(extra) + ['-i', p]
    args += ['-filter_complex', filter_complex, '-map', f'[{label}]', '-r', str(fps), '-c:v', 'libx264',
             '-pix_fmt', 'yuv420p', '-crf', str(crf), '-preset', 'medium', '-movflags', '+faststart', '-an', out]
    run(args)
    return probe(out)


def poster(video, t, out_png):
    """从视频第 t 秒抽一帧作封面（PPT 里视频未播放时显示的画面）。"""
    run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1', out_png])
    return out_png


def sim_time_label(offset_frames=0, fps_src=25.0, sim_per_frame=0.04, sim0=0.04):
    """drawtext 的文本表达式：显示仿真时间（秒，两位小数）。n 是滤镜里的帧序号。
    sim = sim0 + (n + offset_frames) * sim_per_frame。返回可直接放进 textfile 的 %{...} 表达式字符串。"""
    expr = f"({sim0}+(n+{offset_frames})*{sim_per_frame})"
    return ("%{eif\\:floor(" + expr + ")\\:d}.%{eif\\:mod(floor(" + expr + "*100+0.5)\\,100)\\:d\\:2} s")
