"""字幕（方案 §1、§7）：由讲稿 display 文本 + 实际配音时长 + 字级时间戳生成 ASS（烧录）与 SRT（备用）。

    ~/.venvs/manim/bin/python tools/subtitles.py [--fps 60]
"""
import argparse
import difflib
import json
import os
import re

import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from common.project import scenes  # noqa: E402

CHAPTERS = scenes()
MAXC = 22
PUNCT = '，。；：？！'


def chunks(text):
    parts = re.findall(r'[^，。；：？！]+[，。；：？！]?', text)
    out = []
    for p in parts:
        while len(p) > MAXC + 4:              # 过长：在顿号/空格处或对半切
            cut = max(p.rfind('、', 0, MAXC), p.rfind(' ', 0, MAXC))
            cut = cut + 1 if cut > 6 else MAXC
            out.append(p[:cut])
            p = p[cut:]
        out.append(p)
    merged = []
    for p in out:
        if merged and len(merged[-1]) + len(p) <= MAXC and not merged[-1].endswith(('。', '？', '！')):
            merged[-1] += p
        else:
            merged.append(p)
    return merged


def disp2spoken(display, spoken):
    sm = difflib.SequenceMatcher(None, display, spoken, autojunk=False)
    m = [None] * (len(display) + 1)
    for b in sm.get_matching_blocks():
        for k in range(b.size):
            m[b.a + k] = b.b + k
    m[len(display)] = len(spoken)
    known = [(i, v) for i, v in enumerate(m) if v is not None]
    for i in range(len(m)):
        if m[i] is None:
            prev = max((k for k in known if k[0] < i), default=(0, 0))
            nxt = min((k for k in known if k[0] > i), default=(len(display), len(spoken)))
            m[i] = int(round(prev[1] + (nxt[1] - prev[1]) * (i - prev[0]) / max(1, nxt[0] - prev[0])))
    return m


def ts_ass(t):
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t % 60
    return f'{h}:{m:02d}:{s:05.2f}'


def ts_srt(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fps', type=int, default=60)
    a = ap.parse_args()
    vo = json.load(open(os.path.join(ROOT, 'voice', 'manifest.json'), encoding='utf-8'))
    subs, off = [], 0.0
    for sc in CHAPTERS:
        tl = json.load(open(os.path.join(ROOT, 'build', 'timeline', f'{sc}_{a.fps}fps.json'), encoding='utf-8'))
        for e in tl['events']:
            if e['type'] != 'voice':
                continue
            info = vo[e['id']]
            t0, dur = off + e['t'], info['dur']
            disp, sp, ct = info['display'], info['spoken'], info['char_t']
            mp = disp2spoken(disp, sp)
            cs = chunks(disp)
            pos, starts = 0, []
            for c in cs:
                si = min(mp[pos], len(ct) - 1)
                starts.append(t0 + (ct[si] if pos > 0 else 0.0))
                pos += len(c)
            for k, c in enumerate(cs):
                s = starts[k]
                e_ = starts[k + 1] if k + 1 < len(cs) else t0 + dur + 0.15
                if e_ - s < 0.6 and subs:
                    e_ = s + 0.6
                txt = c.strip().rstrip('，。；：、')
                if txt:
                    subs.append((s, e_, txt))
        off += tl['frames'] / tl['fps']
    # 去重叠
    for i in range(len(subs) - 1):
        if subs[i][1] > subs[i + 1][0]:
            subs[i] = (subs[i][0], subs[i + 1][0] - 0.01, subs[i][2])
    od = os.path.join(ROOT, 'build')
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Sans CJK SC,46,&H00FFFFFF,&H000000FF,&H8C000000,&H00000000,0,0,0,0,100,100,1,0,3,7,0,2,80,80,34,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    with open(os.path.join(od, 'subtitles.ass'), 'w', encoding='utf-8') as f:
        f.write(head)
        for s, e, t in subs:
            f.write(f'Dialogue: 0,{ts_ass(s)},{ts_ass(e)},Default,,0,0,0,,{t}\n')
    with open(os.path.join(od, '__NAME___讲解.srt'), 'w', encoding='utf-8') as f:
        for i, (s, e, t) in enumerate(subs, 1):
            f.write(f'{i}\n{ts_srt(s)} --> {ts_srt(e)}\n{t}\n\n')
    print(f'{len(subs)} subtitle events, total {off/60:.2f} min')


if __name__ == '__main__':
    main()
