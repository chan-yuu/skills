"""numpy 合成：音效（方案 §5.3）与原创配乐（§5.2，纯器乐、无人声，自行生成故无版权问题）。"""
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
rng = np.random.default_rng(7)


def t_axis(d):
    return np.arange(int(d * SR)) / SR


def env_ad(n, a, d_tau):
    t = np.arange(n) / SR
    e = np.exp(-t / d_tau)
    na = max(1, int(a * SR))
    e[:na] *= np.linspace(0, 1, na)
    return e


def norm(x, peak=0.9):
    return x * (peak / (np.abs(x).max() + 1e-9))


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], 'bp', fs=SR, output='sos'), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, 'lp', fs=SR, output='sos'), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, 'hp', fs=SR, output='sos'), x)


# ------------------------------------------------------------------ 音效
def sfx_whoosh(d=0.45, lo=300, hi=3000):
    n = int(d * SR)
    noise = rng.standard_normal(n)
    out = np.zeros(n)
    K = 8
    t = np.arange(n) / n
    for k in range(K):
        fc = lo * (hi / lo) ** (k / (K - 1))
        band = bp(noise, fc / 1.4, min(fc * 1.4, SR / 2 - 100))
        w = np.exp(-((t - (0.15 + 0.6 * k / (K - 1))) ** 2) / (2 * 0.12 ** 2))
        out += band * w
    out *= np.sin(np.pi * t) ** 1.5
    return norm(out, 0.7)


def sfx_whoosh_low(d=0.55):
    n = int(d * SR)
    t = np.arange(n) / n
    x = lp(rng.standard_normal(n), 700, 2) * np.sin(np.pi * t) ** 2
    return norm(x, 0.45)


def sfx_pop(step=0):
    f = 740 * 2 ** (min(step, 12) * 2 / 12)
    n = int(0.09 * SR)
    t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(f * (1 + 0.25 * np.exp(-t / 0.01))) / SR
    x = (np.sin(ph) + 0.25 * np.sin(2 * ph)) * env_ad(n, 0.002, 0.025)
    return norm(x, 0.6)


def sfx_tick():
    n = int(0.04 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 2200 * t) * env_ad(n, 0.001, 0.006) + 0.3 * bp(rng.standard_normal(n), 3000, 8000) * env_ad(n, 0.0005, 0.003)
    return norm(x, 0.5)


def sfx_ding():
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * 1318.5 * t) * env_ad(n, 0.003, 0.35)
         + 0.8 * np.sin(2 * np.pi * 1975.5 * t) * env_ad(n, 0.003, 0.28) * (t > 0.07)
         + 0.15 * np.sin(2 * np.pi * 2637 * t) * env_ad(n, 0.003, 0.12))
    return norm(x, 0.55)


def sfx_buzz():
    n = int(0.26 * SR)
    t = np.arange(n) / SR
    sq = np.sign(np.sin(2 * np.pi * 116 * t)) + 0.6 * np.sign(np.sin(2 * np.pi * 123 * t))
    x = lp(sq, 900, 4) * np.minimum(1, t / 0.01) * np.exp(-t / 0.15)
    return norm(x, 0.45)


def sfx_riser(d=1.5):
    n = int(d * SR)
    t = np.arange(n) / SR
    f = 220 * 2 ** (2.2 * t / d)
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) * 0.4 + 0.2 * np.sin(2 * ph)
    noise = hp(rng.standard_normal(n), 2000) * 0.25
    e = (t / d) ** 2.2
    x = (tone + noise * (t / d)) * e
    x[-int(0.02 * SR):] *= np.linspace(1, 0, int(0.02 * SR))
    return norm(x, 0.5)


SFX = dict(whoosh=sfx_whoosh, whoosh_low=sfx_whoosh_low, tick=sfx_tick, ding=sfx_ding, buzz=sfx_buzz,
           riser=sfx_riser)


# ------------------------------------------------------------------ 配乐
NOTE = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}


def hz(name):
    """'A3' → 220"""
    p, o = name[:-1], int(name[-1])
    return 440.0 * 2 ** ((NOTE[p] + 12 * (o + 1) - 69) / 12)


def pluck(f, d, vel=1.0, bright=1.0):
    n = int(d * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for k in range(1, 8):
        fk = f * k * (1 + 0.0004 * k * k)
        if fk > 12000:
            break
        x += (1 / k ** (1.6 / bright)) * np.sin(2 * np.pi * fk * t + rng.uniform(0, 6.28)) * np.exp(-t * (1.6 + 1.1 * k))
    att = int(0.004 * SR)
    x[:att] *= np.linspace(0, 1, att)
    return x * vel


def pad_voice(f, d, att=1.6, rel=1.6, cutoff=1400):
    n = int(d * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for det in (-0.004, 0.0, 0.0045):
        ff = f * (1 + det)
        for k in range(1, 7):
            x += (1 / k) * np.sin(2 * np.pi * ff * k * t + rng.uniform(0, 6.28))
    x = lp(x, cutoff, 2)
    e = np.ones(n)
    na, nr = min(n, int(att * SR)), min(n, int(rel * SR))
    e[:na] = np.sin(np.linspace(0, np.pi / 2, na)) ** 2
    e[n - nr:] *= np.cos(np.linspace(0, np.pi / 2, nr)) ** 2
    return x * e * 0.12


def reverb_ir(d=2.6, damp=3.0):
    n = int(d * SR)
    t = np.arange(n) / SR
    ir_l = rng.standard_normal(n) * np.exp(-t * damp)
    ir_r = rng.standard_normal(n) * np.exp(-t * damp)
    ir_l, ir_r = lp(ir_l, 5000), lp(ir_r, 5000)
    ir_l[0] = ir_r[0] = 0
    return ir_l / np.sqrt((ir_l ** 2).sum()), ir_r / np.sqrt((ir_r ** 2).sum())


# 主题：bpm、和弦（每和弦一小节 4 拍）、乐器层
THEMES = {
    # 开场：悬念、轻
    'suspense': dict(bpm=84, chords=[['A2', 'E3', 'A3', 'C4'], ['F2', 'C3', 'A3', 'C4'],
                                     ['C3', 'G3', 'C4', 'E4'], ['G2', 'D3', 'B3', 'D4']],
                     arp=[0, None, 2, None, 3, None, 2, None], arp_oct=1, pulse=True, bright=0.8),
    # 现状/痛点/回顾：平稳
    'steady': dict(bpm=92, chords=[['C3', 'G3', 'C4', 'E4'], ['A2', 'E3', 'A3', 'C4'],
                                   ['F2', 'C3', 'A3', 'C4'], ['G2', 'D3', 'G3', 'B3']],
                   arp=[0, 2, 3, 2, 1, 2, 3, None], arp_oct=1, pulse=False, bright=1.0),
    # 洞察/工具/方法/批判：专注、最安静
    'focus': dict(bpm=80, chords=[['D3', 'A3', 'C#4', 'F#4'], ['B2', 'F#3', 'A3', 'D4'],
                                  ['G2', 'D3', 'F#3', 'B3'], ['A2', 'E3', 'G3', 'C#4']],
                  arp=[0, None, None, 3, None, None, 2, None], arp_oct=1, pulse=False, bright=0.7),
    # 实验：略推进
    'drive': dict(bpm=100, chords=[['E3', 'B3', 'E4', 'G4'], ['C3', 'G3', 'C4', 'E4'],
                                   ['G2', 'D3', 'G3', 'B3'], ['D3', 'A3', 'D4', 'F#4']],
                  arp=[0, 2, 3, 2, 0, 2, 3, 1], arp_oct=1, pulse=True, bright=1.0),
    # 回顾：收束、稍明亮
    'bright': dict(bpm=92, chords=[['F2', 'C3', 'A3', 'C4'], ['G2', 'D3', 'B3', 'D4'],
                                   ['A2', 'E3', 'A3', 'C4'], ['C3', 'G3', 'C4', 'E4']],
                   arp=[0, 2, 3, 2, 1, 3, 2, 3], arp_oct=2, pulse=False, bright=1.2),
}

CH_THEME = {0: 'suspense', 1: 'steady', 2: 'steady', 3: 'focus', 4: 'focus', 5: 'focus', 6: 'drive',
            7: 'focus', 8: 'bright'}


def render_cue(theme, dur, pre=1.0):
    """生成一段配乐：t = pre 处为第一小节强拍（章节标题卡落点）。返回 (stereo[n,2], 拍点时间列表)。"""
    th = THEMES[theme]
    beat = 60.0 / th['bpm']
    bar = 4 * beat
    total = pre + dur
    n = int(total * SR) + SR
    L = np.zeros(n)
    R = np.zeros(n)
    nb = int(np.ceil(dur / bar)) + 1
    beats = []
    for b in range(nb):
        t0 = pre + b * bar
        ch = th['chords'][b % len(th['chords'])]
        # pad：整小节，交叠以免断开
        for i, nt in enumerate(ch):
            v = pad_voice(hz(nt), bar + 1.6, att=1.2 if b else 2.0, rel=1.5)
            s = int((t0 - 0.2) * SR)
            if s < 0:
                v = v[-s:]
                s = 0
            e = min(n, s + len(v))
            if e <= s:
                continue
            pan = 0.35 + 0.3 * (i / 3)
            L[s:e] += v[: e - s] * (1 - pan)
            R[s:e] += v[: e - s] * pan
        # 低音：每小节强拍
        bs = pluck(hz(ch[0]) / 2, bar, vel=0.55, bright=0.6)
        s = int(t0 * SR)
        e = min(n, s + len(bs))
        if e <= s:
            continue
        L[s:e] += bs[: e - s]
        R[s:e] += bs[: e - s]
        # 琶音：八分音符
        for k, idx in enumerate(th['arp']):
            if idx is None:
                continue
            tt = t0 + k * beat / 2
            f = hz(ch[idx]) * (2 ** th['arp_oct'])
            vel = 0.30 * (1.0 if k % 4 == 0 else 0.75) * (0.85 + 0.3 * rng.random())
            p = pluck(f, 1.8, vel=vel, bright=th['bright'])
            s = int(tt * SR)
            e = min(n, s + len(p))
            if s >= n:
                continue
            pan = 0.3 + 0.4 * rng.random()
            L[s:e] += p[: e - s] * (1 - pan)
            R[s:e] += p[: e - s] * pan
        # 轻脉冲（推进感，无强鼓点）
        if th['pulse']:
            for k in range(4):
                tt = t0 + k * beat
                m = int(0.12 * SR)
                s = int(tt * SR)
                if s + m > n:
                    continue
                tk = np.arange(m) / SR
                kick = np.sin(2 * np.pi * (55 + 40 * np.exp(-tk / 0.02)) * tk) * np.exp(-tk / 0.06) * (0.22 if k == 0 else 0.12)
                L[s:s + m] += kick
                R[s:s + m] += kick
        for k in range(4):
            beats.append(round(t0 + k * beat - pre, 4))
    irl, irr = reverb_ir()
    wet_l = fftconvolve(L, irl)[:n]
    wet_r = fftconvolve(R, irr)[:n]
    L = L * 0.75 + wet_l * 0.55
    R = R * 0.75 + wet_r * 0.55
    x = np.stack([L, R], axis=1)[: int(total * SR)]
    # 频段避让：低切 60 Hz；1–4 kHz（人声清晰度频段）衰减约 3.5 dB
    for c in range(2):
        x[:, c] = hp(x[:, c], 60)
        mid = bp(x[:, c], 1000, 4000)
        x[:, c] = x[:, c] - 0.33 * mid
    x /= (np.sqrt(np.mean(x ** 2)) + 1e-9)
    x *= 10 ** (-20 / 20)
    return x, beats
