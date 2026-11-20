"""时长异常检测（方案 §3.4-2，不用 ASR）：标出疑似吞字 / 拖音 / 句中长停顿的句子。

    ~/.venvs/manim/bin/python voice/check_durations.py [--sil 1.75] [--z 4]
判据：① 句内最长静音段 > --sil 秒；② 每“字”时长（按 post.py 的加权字数）偏离全片中位数的 z 分数 > --z。
命中的句子在 voice/seeds.yaml 里换种子（如 "7.2.1": 1101）后重跑 voice/run_voice.sh，只重合成这几句。
"""
import argparse
import json
import os

import numpy as np
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))


def weight(sp):
    w = 0.0
    for c in sp:
        if '一' <= c <= '鿿':
            w += 1.0
        elif c.isascii() and c.isalnum():
            w += 0.9
        elif c in '，、：；,;:':
            w += 1.2
        elif c in '。？！?!':
            w += 1.6
    return max(w, 1.0)


def longest_silence(x, sr, thr_db=-40.0, hop=0.01):
    n = int(sr * hop)
    if x.ndim > 1:
        x = x.mean(axis=1)
    x = x.astype(np.float64)
    if np.abs(x).max() > 1.5:
        x = x / 32768.0
    frames = len(x) // n
    rms = np.sqrt(np.mean(x[:frames * n].reshape(frames, n) ** 2, axis=1) + 1e-12)
    quiet = 20 * np.log10(rms) < thr_db
    best = cur = 0
    for q in quiet[5:-5]:          # 去掉首尾
        cur = cur + 1 if q else 0
        best = max(best, cur)
    return best * hop


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sil', type=float, default=1.75)
    ap.add_argument('--z', type=float, default=4.0)
    a = ap.parse_args()
    man = json.load(open(os.path.join(HERE, 'manifest.json'), encoding='utf-8'))
    rows = []
    for lid, m in man.items():
        sr, x = wavfile.read(os.path.join(HERE, m['wav']))
        rows.append((lid, m['dur'], m['dur'] / weight(m['spoken']), longest_silence(x, sr), m['spoken']))
    per = np.array([r[2] for r in rows])
    med = np.median(per)
    mad = np.median(np.abs(per - med)) * 1.4826 + 1e-6
    bad = []
    for lid, dur, p, sil, sp in rows:
        z = (p - med) / mad
        why = []
        if sil > a.sil:
            why.append(f'句内静音 {sil:.2f}s')
        if abs(z) > a.z:
            why.append(f'语速 z={z:+.1f}')
        if why:
            bad.append((lid, dur, '；'.join(why), sp))
    print(f'{len(rows)} 句，中位 {med:.3f} s/字；可疑 {len(bad)} 句')
    for lid, dur, why, sp in bad:
        print(f'  [{lid}] {dur:5.2f}s  {why}  {sp[:40]}')


if __name__ == '__main__':
    main()
