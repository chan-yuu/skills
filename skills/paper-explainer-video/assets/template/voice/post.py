"""配音后处理（不使用 ASR，方案 §3.4 v4.1）：

    ~/.venvs/manim/bin/python voice/post.py
对 manifest_raw.json 中每句：去首尾静音、24→48 kHz、80 Hz 低切、轻度去齿音、10 ms 淡入淡出、按有声段电平归一 → voice/proc/
字级时间按朗读文本加权估算（汉字 1、字母 0.5、空格 0.15、逗号类停顿 1.2、句号类停顿 1.6），写入 voice/manifest.json。
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ['_ASR_LD_SET'] = '1'          # 复用 check.py 中的处理函数时跳过 CUDA 库路径重启
from check_dsp import process  # noqa: E402

PROC_VER = 'p3'
W_PUNC_S = set('，、：；,;:')
W_PUNC_L = set('。？！?!')


def char_times(spoken, dur, head=0.06, tail=0.15):
    w = []
    for c in spoken:
        if '一' <= c <= '鿿':
            w.append(1.0)
        elif c.isascii() and c.isalnum():
            w.append(0.5)
        elif c == ' ':
            w.append(0.15)
        elif c in W_PUNC_S:
            w.append(1.2)
        elif c in W_PUNC_L:
            w.append(1.6)
        else:
            w.append(0.3)
    w = np.array(w)
    start = np.concatenate([[0], np.cumsum(w)[:-1]]) / max(w.sum(), 1e-6)
    span = max(dur - head - tail, 0.1)
    return [round(float(head + s * span), 3) for s in start]


def main():
    lines = {L['id']: L for L in json.load(open(os.path.join(HERE, 'lines.json'), encoding='utf-8'))}
    raw = json.load(open(os.path.join(HERE, 'manifest_raw.json'), encoding='utf-8'))
    os.makedirs(os.path.join(HERE, 'proc'), exist_ok=True)
    man, tot = {}, 0.0
    for lid, r in raw.items():
        src = os.path.join(HERE, r['wav'])
        dst = os.path.join(HERE, 'proc', f"{r['key']}_{PROC_VER}.wav")
        if not os.path.exists(dst):
            process(src, dst)
        from scipy.io import wavfile
        sr, x = wavfile.read(dst)
        dur = len(x) / sr
        tot += dur
        L = lines[lid]
        man[lid] = dict(wav=f"proc/{r['key']}_{PROC_VER}.wav", dur=round(dur, 3), seed=r['seed'],
                        char_t=char_times(L['spoken'], dur), spoken=L['spoken'], display=L['display'])
    json.dump(man, open(os.path.join(HERE, 'manifest.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(f'{len(man)} lines, {tot / 60:.1f} min')


if __name__ == '__main__':
    main()
