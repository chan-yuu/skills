"""合成（方案 §6、§7、§9 阶段 3）：各章拼接 → 视频片段叠加 → 烧录字幕 → 混音音轨 → 成片。

    ~/.venvs/manim/bin/python tools/compose.py [--fps 60] [--q qh]
输出：build/__NAME___讲解.mp4、build/versions.txt
video.yaml 里 final_speed ≠ 1 时（或 --final-speed），另外导出整体变速版 build/__NAME___讲解_<x>x.mp4 和对应 .srt
（画面 setpts + 声音 atempo，音高不变）。
"""
import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from common.project import chapters, final_speed, speed  # noqa: E402

B = os.path.join(ROOT, 'build')
MOD = {c['scene']: c['module'] for c in chapters()}


def atempo_chain(x):
    """atempo 单级只支持 0.5–2.0，超出时串联。"""
    fs = []
    while x > 2.0:
        fs.append('atempo=2.0')
        x /= 2.0
    while x < 0.5:
        fs.append('atempo=0.5')
        x /= 0.5
    fs.append(f'atempo={x:.6f}')
    return ','.join(fs)


def scale_srt(src, dst, k):
    def f(m):
        h, mi, s_, ms = map(int, m.groups())
        t = ((h * 60 + mi) * 60 + s_) * 1000 + ms
        t = int(round(t / k))
        h, t = divmod(t, 3600000)
        mi, t = divmod(t, 60000)
        s_, ms = divmod(t, 1000)
        return f'{h:02d}:{mi:02d}:{s_:02d},{ms:03d}'
    txt = open(src, encoding='utf-8').read()
    open(dst, 'w', encoding='utf-8').write(re.sub(r'(\d\d):(\d\d):(\d\d),(\d\d\d)', f, txt))


def run(cmd):
    print('$', ' '.join(cmd)[:300])
    subprocess.run(cmd, check=True)


def nframes(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries',
                        'stream=nb_read_packets', '-of', 'csv=p=0', p], capture_output=True, text=True)
    return int(r.stdout.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fps', type=int, default=60)
    ap.add_argument('--q', default='qh')
    ap.add_argument('--out', default='__NAME___讲解.mp4')
    ap.add_argument('--final-speed', type=float, default=None, help='覆盖 video.yaml 的 final_speed')
    a = ap.parse_args()
    fsp = a.final_speed if a.final_speed is not None else final_speed()
    res = {'qh': ('1080p60', 1920, 1080), 'ql': ('480p15', 854, 480)}[a.q]
    W, H = res[1], res[2]
    vids, off, clips = [], 0.0, []
    for sc, mod in MOD.items():
        v = os.path.join(B, f'media_{a.q}', sc, 'videos', mod, res[0], f'{sc}.mp4')
        tl = json.load(open(os.path.join(B, 'timeline', f'{sc}_{a.fps}fps.json'), encoding='utf-8'))
        nf = nframes(v)
        assert nf == tl['frames'], f'{sc}: video {nf} frames vs timeline {tl["frames"]}'
        vids.append(v)
        for e in tl['events']:
            if e['type'] == 'clip':
                clips.append(dict(e, T=off + e['t']))
        off += tl['frames'] / tl['fps']
    print(f'{len(vids)} chapters, {off/60:.2f} min, {len(clips)} clips')
    lst = os.path.join(B, 'concat.txt')
    open(lst, 'w').write(''.join(f"file '{v}'\n" for v in vids))
    cat = os.path.join(B, f'concat_{a.q}.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', cat])

    # 片段预处理：裁剪入出点、变速、缩放到画框像素尺寸、恒定帧率
    cd = os.path.join(B, 'clips')
    os.makedirs(cd, exist_ok=True)
    ins, fl = [], []
    prev = '0:v'
    for k, c in enumerate(clips):
        x, y, w, h = c['rect']
        px, py = int(round(x * W)), int(round(y * H))
        pw, ph = int(round(w * W)) // 2 * 2, int(round(h * H)) // 2 * 2
        nfr = max(1, int(round(c['dur'] * a.fps)))
        src = os.path.join(ROOT, 'assets', 'videos', 'norm', c['clip'] + '.mp4')
        out = os.path.join(cd, f'{a.q}_{k:02d}.mp4')
        run(['ffmpeg', '-v', 'error', '-y', '-ss', f"{c['t_in']:.3f}", '-i', src, '-t', f"{(c['t_out'] - c['t_in']):.3f}",
             '-vf', f"setpts=(PTS-STARTPTS)/{c['speed']},fps={a.fps},scale={pw}:{ph}:flags=lanczos,tpad=stop_mode=clone:stop_duration=1",
             '-frames:v', str(nfr), '-an', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv420p', out])
        ins += ['-i', out]
        T = c['T']
        fl.append(f"[{k + 1}:v]setpts=PTS-STARTPTS+{T:.4f}/TB[c{k}]")
        fl.append(f"[{prev}][c{k}]overlay={px}:{py}:eof_action=pass:enable='between(t,{T:.4f},{T + nfr / a.fps - 0.001:.4f})'[v{k}]")
        prev = f'v{k}'
    ass = os.path.join(B, 'subtitles.ass').replace(':', r'\:')
    fl.append(f"[{prev}]subtitles='{ass}':fontsdir=/usr/share/fonts/opentype/noto,format=yuv420p[vout]")
    mix = os.path.join(B, 'audio', 'mix.wav')
    out = os.path.join(B, a.out if a.q == 'qh' else a.out.replace('.mp4', '_preview.mp4'))
    run(['ffmpeg', '-v', 'error', '-stats', '-y', '-i', cat, *ins, '-i', mix, '-filter_complex', ';'.join(fl),
         '-map', '[vout]', '-map', f'{len(clips) + 1}:a', '-c:v', 'libx264', '-crf', '17' if a.q == 'qh' else '23',
         '-preset', 'slow' if a.q == 'qh' else 'veryfast', '-x264-params', 'aq-mode=3', '-pix_fmt', 'yuv420p',
         '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-r', str(a.fps),
         '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', '-shortest', out])
    # 版本记录（方案 §7 工程）
    def ver(cmd):
        try:
            return subprocess.run(cmd, capture_output=True, text=True, shell=True).stdout.strip().splitlines()[0]
        except Exception:
            return '?'
    c_manim = '~/.venvs/manim/bin/python -c "import manim;print(manim.__version__)"'
    c_vllm = 'PYTHONNOUSERSITE=1 ~/.venvs/cosyvoice/bin/python -c "import vllm;print(vllm.__version__)" 2>/dev/null'
    c_trt = 'PYTHONNOUSERSITE=1 ~/.venvs/cosyvoice/bin/python -c "import tensorrt;print(tensorrt.__version__)" 2>/dev/null'
    if abs(fsp - 1.0) > 1e-3:
        fo = out.replace('.mp4', f'_{fsp:g}x.mp4')
        run(['ffmpeg', '-v', 'error', '-stats', '-y', '-i', out, '-filter_complex',
             f'[0:v]setpts=PTS/{fsp},fps={a.fps}[v];[0:a]{atempo_chain(fsp)}[a]', '-map', '[v]', '-map', '[a]',
             '-c:v', 'libx264', '-crf', '17' if a.q == 'qh' else '23', '-preset', 'slow' if a.q == 'qh' else 'veryfast',
             '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', fo])
        srt = os.path.join(B, a.out.replace('.mp4', '.srt'))
        if os.path.exists(srt):
            scale_srt(srt, srt.replace('.srt', f'_{fsp:g}x.srt'), fsp)
        print(f'[final_speed] {fsp:g}x → {fo}')
    lines = ['manim: ' + ver(c_manim), 'ffmpeg: ' + ver('ffmpeg -version'), 'vllm: ' + ver(c_vllm),
             'tensorrt: ' + ver(c_trt),
             f'tts: Fun-CosyVoice3-0.5B, load_trt=True (flow.decoder.estimator.fp32.mygpu.plan), load_vllm=True (bf16 LLM), fp16=False, speed={speed():g}',
             'music: 原创程序化合成 audio/synth_lib.py（THEMES: suspense/steady/focus/drive/bright）',
             f'final_speed: {fsp:g}', f'output: {out}']
    open(os.path.join(B, 'versions.txt'), 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
