"""配音 DSP（去静音、重采样、低切、去齿音、电平归一）。由 post.py 调用，不含 ASR。"""
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, resample_poly, sosfilt, sosfiltfilt

SR = 48000


def read_wav(p):
    sr, x = wavfile.read(p)
    if x.dtype == np.int16:
        x = x.astype(np.float32) / 32768.0
    elif x.dtype == np.int32:
        x = x.astype(np.float32) / 2**31
    else:
        x = x.astype(np.float32)
    if x.ndim > 1:
        x = x.mean(axis=1)
    return sr, x


def frame_db(x, sr, win=0.02):
    n = int(sr * win)
    m = len(x) // n
    f = x[: m * n].reshape(m, n)
    return 20 * np.log10(np.sqrt((f ** 2).mean(axis=1)) + 1e-9), n


def process(src, dst):
    sr, x = read_wav(src)
    db, n = frame_db(x, sr)
    act = np.where(db > db.max() - 40)[0]
    a = max(0, act[0] * n - int(0.06 * sr))
    b = min(len(x), (act[-1] + 1) * n + int(0.15 * sr))
    x = x[a:b]
    x = resample_poly(x, SR // sr * 1, 1) if SR % sr == 0 else resample_poly(x, SR, sr)
    x = sosfilt(butter(2, 80, 'hp', fs=SR, output='sos'), x)
    # 轻度去齿音：6–9 kHz 频段包络超过全频带一定比例时压低该频段（最多 −6 dB）
    band = sosfiltfilt(butter(4, [5800, 9000], 'bp', fs=SR, output='sos'), x)
    env_b = np.sqrt(sosfiltfilt(butter(1, 30, 'lp', fs=SR, output='sos'), band ** 2).clip(0))
    env_f = np.sqrt(sosfiltfilt(butter(1, 30, 'lp', fs=SR, output='sos'), x ** 2).clip(0)) + 1e-6
    ratio = env_b / env_f
    g = np.clip(0.35 / (ratio + 1e-6), 0.5, 1.0)
    x = x - band * (1 - g)
    fl = int(0.01 * SR)
    x[:fl] *= np.linspace(0, 1, fl)
    x[-fl:] *= np.linspace(1, 0, fl)
    db, n = frame_db(x, SR)
    voiced = db > db.max() - 30
    rms = np.sqrt(np.mean(x[: len(db) * n].reshape(len(db), n)[voiced] ** 2))
    x = x * (10 ** (-20 / 20) / (rms + 1e-9))
    pk = np.abs(x).max()
    if pk > 0.89:
        x = x * 0.89 / pk
    wavfile.write(dst, SR, x.astype(np.float32))
    return len(x) / SR
