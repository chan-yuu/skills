"""把 PPT 模式渲染出的各章视频按讲稿镜头切成片段（一镜头 = 一页 PPT）。

    ~/.venvs/manim/bin/python tools/cut_shots.py <论文号> [--q hd|ql]
输入：<论文>/video/build/media_ppt_<q>/…/<Scene>.mp4、build/timeline_ppt/<Scene>_<fps>fps.json、storyboard.md
输出：汇报PPT/clips/<论文号>/<镜头>.mp4（无声 H.264）、<镜头>_poster.png（末帧）、shots.json
切点：起点 = 上一镜头结束后、本镜头第一句台词前“画面最空”的最早一帧（上一镜头的内容已淡出）；
      终点 = 本镜头最后一句台词结束（之后的淡出不要，片段停在完整画面上）。
"""
import argparse
import json
import os
import re
import subprocess

import numpy as np

W4 = '/home/cyun/Project/claude_project/w4'
OUT = os.path.join(W4, '汇报PPT', 'clips')
MOD = {'Ch0Hook': 'ch0_hook', 'Ch1Status': 'ch1_status', 'Ch2Pain': 'ch2_pain', 'Ch3Insight': 'ch3_insight',
       'Ch4Tools': 'ch4_tools', 'Ch5Method': 'ch5_method', 'Ch6Evidence': 'ch6_evidence', 'Ch7Critique': 'ch7_critique',
       'Ch8Recap': 'ch8_recap'}
RES = {'hd': ('1080p30', 1920, 1080, 30), 'ql': ('480p15', 854, 480, 15)}
GAP = 0.3


def run(cmd):
    subprocess.run(cmd, check=True)


def parse_storyboard(p):
    shots, chap = {}, {}
    ch = None
    for s in open(p, encoding='utf-8'):
        m = re.match(r'^## 第 (\d+) 章 (.+?)（', s)
        if m:
            ch = int(m.group(1))
            chap[ch] = m.group(2).strip()
            continue
        m = re.match(r'^### (\d+\.\d+) (.+?) ｜ (.+?) ｜ (.+)$', s.rstrip('\n'))
        if m:
            shots[m.group(1)] = dict(title=m.group(2).strip(), src=m.group(3).strip(), ch=ch)
    return shots, chap


def frames_gray(video, t0, t1, fps=10, w=160, h=90):
    """[t0, t1] 区间内每 1/fps 秒一帧的小灰度图。"""
    d = max(t1 - t0, 0.05)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-i', video, '-t', f'{d:.3f}', '-vf',
                        f'fps={fps},scale={w}:{h},format=gray', '-f', 'rawvideo', '-'], capture_output=True, check=True)
    a = np.frombuffer(r.stdout, np.uint8)
    n = len(a) // (w * h)
    return a[:n * w * h].reshape(n, h, w)


def emptiest_start(video, t0, t1, bg_level):
    if t1 - t0 < 0.15:
        return t0
    fr = frames_gray(video, t0, t1)
    if len(fr) == 0:
        return t0
    ink = (np.abs(fr.astype(int) - bg_level) > 40).reshape(len(fr), -1).sum(1)
    mn = ink.min()
    k = int(np.argmax(ink <= mn * 1.03 + 15))
    return t0 + k / 10.0


def overlay_clips(V, sc, video, tl, W, H, fps, tmpd):
    clips = [e for e in tl['events'] if e['type'] == 'clip']
    if not clips:
        return video
    out = os.path.join(tmpd, f'{sc}_ov.mp4')
    if os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(video):
        return out
    ins, fl, prev = [], [], '0:v'
    for k, c in enumerate(clips):
        x, y, w, h = c['rect']
        px, py = int(round(x * W)), int(round(y * H))
        pw, ph = int(round(w * W)) // 2 * 2, int(round(h * H)) // 2 * 2
        nfr = max(1, int(round(c['dur'] * fps)))
        src = os.path.join(V, 'assets', 'videos', 'norm', c['clip'] + '.mp4')
        co = os.path.join(tmpd, f'{sc}_c{k:02d}.mp4')
        run(['ffmpeg', '-v', 'error', '-y', '-ss', f"{c['t_in']:.3f}", '-i', src, '-t', f"{c['t_out'] - c['t_in']:.3f}",
             '-vf', f"setpts=(PTS-STARTPTS)/{c['speed']},fps={fps},scale={pw}:{ph}:flags=lanczos,tpad=stop_mode=clone:stop_duration=1",
             '-frames:v', str(nfr), '-an', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', co])
        ins += ['-i', co]
        T = c['t']
        fl.append(f"[{k + 1}:v]setpts=PTS-STARTPTS+{T:.4f}/TB[c{k}]")
        fl.append(f"[{prev}][c{k}]overlay={px}:{py}:eof_action=pass:enable='between(t,{T:.4f},{T + nfr / fps - 0.001:.4f})'[v{k}]")
        prev = f'v{k}'
    run(['ffmpeg', '-v', 'error', '-y', '-i', video, *ins, '-filter_complex', ';'.join(fl), '-map', f'[{prev}]',
         '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-r', str(fps), out])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('paper')
    ap.add_argument('--q', default='hd')
    ap.add_argument('--crf', default='23')
    a = ap.parse_args()
    V = os.path.join(W4, a.paper, 'video')
    resn, W, H, fps = RES[a.q]
    sb, chap = parse_storyboard(os.path.join(V, 'storyboard.md'))
    od = os.path.join(OUT, a.paper if a.q == 'hd' else a.paper + '_ql')
    tmpd = os.path.join(od, '_tmp')
    os.makedirs(tmpd, exist_ok=True)
    allshots = []
    for sc, mod in MOD.items():
        video = os.path.join(V, 'build', f'media_ppt_{a.q}', sc, 'videos', mod, resn, f'{sc}.mp4')
        tl = json.load(open(os.path.join(V, 'build', 'timeline_ppt', f'{sc}_{fps}fps.json'), encoding='utf-8'))
        video = overlay_clips(V, sc, video, tl, W, H, fps, tmpd)
        ev = tl['events']
        voices = [e for e in ev if e['type'] == 'voice']
        groups = []
        for e in voices:
            sid = e['id'].rsplit('.', 1)[0]
            if groups and groups[-1][0] == sid:
                groups[-1][1].append(e)
            else:
                groups.append((sid, [e]))
        prev_end = 0.0
        for gi, (sid, ls) in enumerate(groups):
            t_first = ls[0]['t']
            t_end = ls[-1]['t'] + ls[-1]['dur'] + GAP
            if gi + 1 < len(groups):
                t_end = min(t_end, groups[gi + 1][1][0]['t'])
            t_end = min(t_end, tl['duration'] - 1.0 / fps)
            t_start = emptiest_start(video, prev_end, t_first, 255)
            # 本镜头内的 HUD 事件
            srcs = [e['text'] for e in ev if e['type'] == 'src' and prev_end - 1e-6 <= e['t'] <= t_end]
            heads = [e['text'] for e in ev if e['type'] == 'heading' and prev_end - 1e-6 <= e['t'] <= t_end]
            on = False
            opn = False
            for e in sorted([e for e in ev if e['type'] == 'opinion'], key=lambda e: e['t']):
                if e['t'] <= t_start:
                    on = e['on']
                elif e['t'] < t_end and e['on']:
                    opn = True
            opn = opn or on
            navs = [e['active'] for e in ev if e['type'] == 'nav' and e['t'] <= t_end]
            meta = sb.get(sid, {})
            name = f'{sid}'
            mp4 = os.path.join(od, name + '.mp4')
            png = os.path.join(od, name + '_poster.png')
            first = os.path.join(od, name + '_first.png')
            dur = t_end - t_start
            run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t_start:.3f}', '-i', video, '-t', f'{dur:.3f}', '-an',
                 '-c:v', 'libx264', '-crf', a.crf, '-preset', 'slow', '-pix_fmt', 'yuv420p', '-r', str(fps),
                 '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                 '-movflags', '+faststart', mp4])
            run(['ffmpeg', '-v', 'error', '-y', '-sseof', '-0.2', '-i', mp4, '-update', '1', '-frames:v', '1', png])
            run(['ffmpeg', '-v', 'error', '-y', '-i', mp4, '-frames:v', '1', first])
            allshots.append(dict(id=sid, scene=sc, ch=int(sid.split('.')[0]), chapter=chap.get(int(sid.split('.')[0]), ''),
                                 title=meta.get('title', heads[-1] if heads else ''), heading=heads[-1] if heads else '',
                                 src=srcs[-1] if srcs else meta.get('src', ''), sb_src=meta.get('src', ''),
                                 opinion=opn, nav=navs[-1] if navs else [], dur=round(dur, 2),
                                 t0=round(t_start, 3), t1=round(t_end, 3),
                                 mp4=os.path.relpath(mp4, os.path.join(W4, '汇报PPT')),
                                 poster=os.path.relpath(png, os.path.join(W4, '汇报PPT')),
                                 first=os.path.relpath(first, os.path.join(W4, '汇报PPT')),
                                 lines=[dict(id=e['id'], text=e['display']) for e in ls]))
            print(f'[{a.paper} {sid}] {t_start:7.2f}–{t_end:7.2f}  {dur:5.1f}s  {meta.get("title", "")}', flush=True)
            prev_end = t_end
    json.dump(allshots, open(os.path.join(od, 'shots.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{len(allshots)} shots, {sum(s["dur"] for s in allshots) / 60:.1f} min')


if __name__ == '__main__':
    main()
