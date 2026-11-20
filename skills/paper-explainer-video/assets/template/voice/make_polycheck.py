"""多音字抽查音频（方案 §3.4-3、§3.5）：把含注入拼音或标红多音字的句子拼成一段，每句前 0.3 s 提示音，并生成对照表。

    ~/.venvs/manim/bin/python voice/make_polycheck.py
输出：voice/polyphone_check.wav、voice/polyphone_check.md（听到读错的条目在“✗”列打叉即可）
"""
import json
import os

import numpy as np
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000


def main():
    lines = json.load(open(os.path.join(HERE, 'lines.json'), encoding='utf-8'))
    man = json.load(open(os.path.join(HERE, 'manifest.json'), encoding='utf-8'))
    t = np.arange(int(0.12 * SR)) / SR
    beep = 0.25 * np.sin(2 * np.pi * 1000 * t) * np.minimum(1, np.minimum(t, t[::-1]) / 0.01)
    gap = np.zeros(int(0.18 * SR))
    parts, rows, cur, k = [], [], 0.0, 0
    seen = {}
    for L in lines:
        keys = [p for p in L['poly'] if (p['inject'] or p['red']) and seen.get((p['char'], p['py']), 0) < 2]
        if not keys:
            continue
        for p in keys:
            seen[(p['char'], p['py'])] = seen.get((p['char'], p['py']), 0) + 1
        k += 1
        sr, x = wavfile.read(os.path.join(HERE, man[L['id']]['wav']))
        x = x.astype(np.float32)
        parts += [beep, gap, x, np.zeros(int(0.5 * SR))]
        start = cur + (len(beep) + len(gap)) / SR
        cur += (len(beep) + len(gap) + len(x)) / SR + 0.5
        kk = '；'.join(f"{p['char']}（{p['ctx'].strip()}）→ {p['py']}{' 💉' if p['inject'] else ''}" for p in keys)
        rows.append(f"| {k} | {int(start // 60)}:{start % 60:04.1f} | {L['id']} | {L['display']} | {kk} |  |")
    wavfile.write(os.path.join(HERE, 'polyphone_check.wav'), SR, np.concatenate(parts).astype(np.float32))
    md = ['# 多音字抽查对照表', '',
          f'共 {k} 句，{cur / 60:.1f} 分钟。听 `polyphone_check.wav`，每句前有“嘀”一声。同一字的同一读音最多抽 2 句（修正后同词全片生效）。读错的在最后一列写 ✗（可注明听到的读音）。',
          '💉 = 已用拼音标记强制读音；其余为 pypinyin 无法依据短语确定、但按默认读音判定的字。', '',
          '| # | 起始时刻 | 句号 | 台词 | 关键字（上下文）→ 预期读音 | ✗ |', '|---|---|---|---|---|---|'] + rows
    open(os.path.join(HERE, 'polyphone_check.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
    print(f'{k} lines, {cur / 60:.1f} min')


if __name__ == '__main__':
    main()
