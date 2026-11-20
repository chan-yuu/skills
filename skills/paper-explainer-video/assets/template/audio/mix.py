"""分轨混音（方案 §5）：A1 配音 + A2 配乐（预计算避让包络 + 轻度侧链兜底）+ A3 音效 → loudnorm 两遍。

    ~/.venvs/manim/bin/python audio/mix.py [--fps 60]
输入：build/timeline/<Scene>_<fps>fps.json（各章顺序见 video.yaml）、voice/proc/*.wav
输出：build/audio/mix_raw.wav、build/audio/mix.wav（−16 LUFS，TP −1.5 dBTP）、build/audio/loudness.md、build/audio/stems/*.wav
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from synth_lib import SFX, SR, render_cue, sfx_pop  # noqa: E402
sys.path.insert(0, ROOT)
from common.project import chapters  # noqa: E402

CHAPTERS = [c['scene'] for c in chapters()]      # 顺序、配乐主题（theme）、formula、calm_sfx 都在 video.yaml

VOICE_RMS_DB = -20.0          # 配音每句已归一到该有声段电平（voice/check.py）
MUSIC_DUCK_DB = -20.0          # 有台词时：配乐比配音低 20 dB
MUSIC_OPEN_DB = -12.0          # 句间空隙 > 1.5 s：回升到比配音低 12 dB
FORMULA_EXTRA_DB = -3.0        # video.yaml 里 formula: true 的章（公式密集），配乐再降 3 dB
SFX_REL_DB = -10.0             # 音效比配音低 12–18 dB
SFX_LEAD = 1.5 / 60            # 音效提前 1–2 帧


def db(x):
    return 10 ** (x / 20)


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def load_mono(p):
    sr, x = wavfile.read(p)
    x = x.astype(np.float32)
    if x.ndim > 1:
        x = x.mean(axis=1)
    assert sr == SR, (p, sr)
    return x


def load_timelines(fps):
    tls, off = [], 0.0
    for c in chapters():
        d = json.load(open(os.path.join(ROOT, 'build', 'timeline', f"{c['scene']}_{fps}fps.json"), encoding='utf-8'))
        d['offset'] = off
        d['cfg'] = c
        tls.append(d)
        off += d['frames'] / d['fps']
    return tls, off


def place(buf, x, t, gain=1.0):
    s = int(round(t * SR))
    if s < 0:
        x = x[-s:]
        s = 0
    e = min(len(buf), s + len(x))
    if e > s:
        buf[s:e] += x[: e - s] * gain


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fps', type=int, default=60)
    a = ap.parse_args()
    tls, total = load_timelines(a.fps)
    vo = json.load(open(os.path.join(ROOT, 'voice', 'manifest.json'), encoding='utf-8'))
    n = int((total + 0.5) * SR)
    voice = np.zeros(n, np.float32)
    sfx = np.zeros(n, np.float32)
    music = np.zeros((n, 2), np.float32)
    od = os.path.join(ROOT, 'build', 'audio')
    os.makedirs(os.path.join(od, 'stems'), exist_ok=True)

    # ---------------- A1 配音
    speech = []        # (t0, t1, line_id)
    onsets = []        # 每个字的起始时刻（全局），用于音效避让
    for tl in tls:
        for e in tl['events']:
            if e['type'] != 'voice':
                continue
            t = tl['offset'] + e['t']
            x = load_mono(os.path.join(ROOT, 'voice', e['wav']))
            place(voice, x, t)
            speech.append((t, t + len(x) / SR, e['id']))
            onsets += [t + c for c in vo[e['id']]['char_t']]
    onsets = np.array(sorted(set(round(o, 3) for o in onsets)))

    # ---------------- A2 配乐：每章一段，标题卡落在第一小节强拍；章间 2 s 交叉淡化
    beats_all = []
    for i, tl in enumerate(tls):
        cc = tl['cfg']
        start = tl['offset'] + next((e['t'] for e in tl['events'] if e['type'] == 'chapter'), 0.0)
        end = tls[i + 1]['offset'] if i + 1 < len(tls) else total
        tail = 1.0 if i + 1 < len(tls) else 0.0
        pre = 1.0 if i > 0 else 0.0
        cue, beats = render_cue(cc['theme'], end - start + tail, pre=pre)
        beats_all += [start + b for b in beats]
        m = len(cue)
        fade = np.ones(m)
        fi = int((2.0 if i > 0 else 2.0) * SR)
        fade[:fi] = np.sin(np.linspace(0, np.pi / 2, fi)) ** 2
        fo = int((2.0 if i + 1 < len(tls) else 4.0) * SR)
        fade[m - fo:] *= np.cos(np.linspace(0, np.pi / 2, fo)) ** 2
        g = db(FORMULA_EXTRA_DB) if cc.get('formula') else 1.0
        cue = cue * fade[:, None] * g
        s = int((start - pre) * SR)
        e_ = min(n, s + m)
        music[s:e_] += cue[: e_ - s]

    # 避让包络（按台词时间轴预计算）：台词前 300 ms 压低；空隙 > 1.5 s 时 400 ms 内回升
    # 配乐 cue 已归一到与配音相同的 −20 dBFS，故相对增益即目标差值
    duck = MUSIC_DUCK_DB
    openg = MUSIC_OPEN_DB
    CR = 1000                                     # 包络控制率
    nc = int(n / SR * CR) + 2
    lvl = np.full(nc, openg, np.float64)
    sp = sorted(speech)
    merged = []
    for t0, t1, _ in sp:
        if merged and t0 - merged[-1][1] <= 1.5:
            merged[-1][1] = max(merged[-1][1], t1)
        else:
            merged.append([t0, t1])
    for t0, t1 in merged:
        lvl[int(max(0, t0 - 0.3) * CR):int(t1 * CR)] = duck
    # 回升：400 ms 内完成（正向单极点）；压低：在台词前 300 ms 内完成（反向单极点），取较小值
    k_up = 1 - np.exp(-1 / (0.13 * CR))
    k_dn = 1 - np.exp(-1 / (0.10 * CR))
    fwd = np.empty_like(lvl)
    cur = lvl[0]
    for i in range(nc):
        cur = lvl[i] if lvl[i] <= cur else cur + (lvl[i] - cur) * k_up
        fwd[i] = cur
    bwd = np.empty_like(lvl)
    cur = lvl[-1]
    for i in range(nc - 1, -1, -1):
        cur = lvl[i] if lvl[i] >= cur else cur + (lvl[i] - cur) * k_dn
        bwd[i] = cur
    env_c = np.minimum(fwd, bwd)
    env_db = np.interp(np.arange(n) / SR, np.arange(nc) / CR, env_c).astype(np.float32)
    music *= db(env_db)[:, None]
    # 侧链兜底：配音包络超过阈值时再按 2:1 压一点
    win = int(0.05 * SR)
    vpow = np.convolve(voice ** 2, np.ones(win) / win, mode='same')
    vdb = 10 * np.log10(vpow + 1e-12)
    gr = np.clip((vdb - (-16.0)) * 0.5, 0, 6)
    music *= db(-gr)[:, None]

    # ---------------- A3 音效（密度控制、静默白名单、避让字头）
    events = []
    for tl in tls:
        for e in tl['events']:
            if e['type'] == 'sfx':
                events.append(dict(e, T=tl['offset'] + e['t'] - SFX_LEAD, calm=bool(tl['cfg'].get('calm_sfx'))))
    events.sort(key=lambda e: e['T'])
    prio = dict(whoosh=3, ding=3, buzz=2, riser=3, whoosh_low=1, pop=1, tick=0)
    kept, last, per_line = [], -9, {}
    for e in events:
        if e['calm'] and e['name'] not in ('whoosh_low',) and not (e['name'] == 'whoosh' and e['t'] < 0.1):
            continue                     # calm_sfx 章（总结、批判）：只保留公式质感音与章节转场
        line = next((sid for t0, t1, sid in sp if t0 - 0.3 <= e['T'] <= t1), None)
        if line and per_line.get(line, 0) >= 2 and prio[e['name']] < 3:
            continue
        if e['T'] - last < 0.4 and prio[e['name']] < 3:
            continue
        kept.append(e)
        last = e['T']
        if line:
            per_line[line] = per_line.get(line, 0) + 1
    cache = {}
    for e in kept:
        if e['name'] == 'pop':
            x = sfx_pop(e.get('step', 0))
        else:
            x = cache.setdefault(e['name'], SFX[e['name']]())
        g_db = VOICE_RMS_DB + SFX_REL_DB + e.get('db', 0) - rms_db(x[np.abs(x) > 0.02 * np.abs(x).max()])
        if e['name'] == 'pop':
            g_db -= 2 * min(e.get('step', 0), 4) * 0.5     # 重复事件逐渐变轻
        # 与字头重叠 < 80 ms：后移到字间（≤ 80 ms）或降 3 dB
        if len(onsets):
            j = np.searchsorted(onsets, e['T'])
            near = [onsets[k] for k in (j - 1, j) if 0 <= k < len(onsets)]
            if near and min(abs(o - e['T']) for o in near) < 0.08:
                nxt = onsets[j] if j < len(onsets) else None
                prv = onsets[j - 1] if j > 0 else None
                if nxt is not None and prv is not None and (nxt - prv) > 0.16 and (prv + nxt) / 2 - e['T'] < 0.08:
                    e['T'] = (prv + nxt) / 2
                else:
                    g_db -= 3
        place(sfx, x, e['T'], db(g_db))

    # ---------------- 汇总
    voice_st = np.stack([voice, voice], axis=1)
    sfx_st = np.stack([sfx, sfx], axis=1)
    mix = voice_st + music + sfx_st
    for name, x in (('A1_voice', voice_st), ('A2_music', music), ('A3_sfx', sfx_st)):
        wavfile.write(os.path.join(od, 'stems', name + '.wav'), SR, x.astype(np.float32))
    raw = os.path.join(od, 'mix_raw.wav')
    wavfile.write(raw, SR, mix.astype(np.float32))
    json.dump(dict(total=total, sfx_kept=len(kept), sfx_total=len(events),
                   beats=[round(b, 3) for b in beats_all[:4000]]),
              open(os.path.join(od, 'mix_info.json'), 'w'))

    # loudnorm 两遍：−16 LUFS，TP ≤ −1.5 dBTP，LRA ≤ 11
    tgt = 'I=-16:TP=-1.5:LRA=11'
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', raw, '-af', f'loudnorm={tgt}:print_format=json',
                        '-f', 'null', '-'], capture_output=True, text=True)
    js = json.loads(r.stderr[r.stderr.rindex('{'):r.stderr.rindex('}') + 1])
    af = (f"loudnorm={tgt}:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true:print_format=json")
    final = os.path.join(od, 'mix.wav')
    r2 = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-y', '-i', raw, '-af', af, '-ar', str(SR), '-c:a', 'pcm_s24le',
                         final], capture_output=True, text=True)
    js2 = json.loads(r2.stderr[r2.stderr.rindex('{'):r2.stderr.rindex('}') + 1])
    # 每章响度
    rows = []
    for i, tl in enumerate(tls):
        t0 = tl['offset']
        t1 = tls[i + 1]['offset'] if i + 1 < len(tls) else total
        r3 = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-ss', f'{t0:.3f}', '-to', f'{t1:.3f}', '-i', final,
                             '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
        j3 = json.loads(r3.stderr[r3.stderr.rindex('{'):r3.stderr.rindex('}') + 1])
        rows.append(f"| {tl['scene']} | {t0/60:5.2f}–{t1/60:5.2f} | {j3['input_i']} | {j3['input_tp']} | {j3['input_lra']} |")
    rep = ['# 响度报告（自动生成）', '',
           f"整片：输入 {js['input_i']} LUFS → 输出 {js2['output_i']} LUFS；真峰值 {js2['output_tp']} dBTP；LRA {js2['output_lra']} LU",
           f"音效：保留 {len(kept)} / {len(events)} 个（密度控制 + 第 7 章静默白名单）", '',
           '| 章 | 时间 (min) | 积分响度 LUFS | 真峰值 dBTP | LRA LU |', '|---|---|---|---|---|'] + rows
    open(os.path.join(od, 'loudness.md'), 'w', encoding='utf-8').write('\n'.join(rep) + '\n')
    print('\n'.join(rep))


if __name__ == '__main__':
    main()
