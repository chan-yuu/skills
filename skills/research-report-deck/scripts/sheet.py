#!/usr/bin/env python3
"""拼图检查：把视频抽帧拼成一张图、把多张图片拼成一张图，便于一次看完字幕、红框、重叠、出界。

用法：
  python sheet.py video <in.mp4> <out.jpg> [--fps 0.5] [--cols 3] [--width 640]
  python sheet.py images <out.jpg> <img1> <img2> ... [--width 1700]
需要：ffmpeg（video）、pillow（images）。本机计算绑核（ERD_CORES，默认 0-7,10,11,14-29）。
"""
import json
import math
import os
import subprocess
import sys

CORES = os.environ.get('ERD_CORES', '0-7,10,11,14-29')


def opt(args, name, default):
    if name in args:
        i = args.index(name)
        v = args[i + 1]
        del args[i:i + 2]
        return type(default)(v)
    return default


def video(args):
    fps, cols, width = opt(args, '--fps', 0.5), opt(args, '--cols', 3), opt(args, '--width', 640)
    src, out = args
    dur = float(json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'json', src],
                                          check=True, capture_output=True, text=True).stdout)['format']['duration'])
    n = max(1, int(dur * fps))
    rows = math.ceil(n / cols)
    subprocess.run(['taskset', '-c', CORES, 'ffmpeg', '-v', 'error', '-y', '-i', src, '-vf',
                    f'fps={fps},scale={width}:-2,tile={cols}x{rows}', '-frames:v', '1', out], check=True)
    print(out, f'{n} 帧，{cols}×{rows}')


def images(args):
    from PIL import Image
    width = opt(args, '--width', 1700)
    out, files = args[0], args[1:]
    ims = [Image.open(f).convert('RGB') for f in files]
    ims = [im.resize((width, int(im.height * width / im.width))) if im.width > width else im for im in ims]
    sheet = Image.new('RGB', (max(i.width for i in ims), sum(i.height for i in ims) + 12 * (len(ims) - 1)), 'white')
    y = 0
    for im in ims:
        sheet.paste(im, (0, y))
        y += im.height + 12
    sheet.save(out, quality=88)
    print(out, sheet.size)


if __name__ == '__main__':
    if len(sys.argv) < 3 or sys.argv[1] not in ('video', 'images'):
        print(__doc__)
        sys.exit(1)
    {'video': video, 'images': images}[sys.argv[1]](sys.argv[2:])
