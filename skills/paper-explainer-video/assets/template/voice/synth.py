"""逐句合成（方案 §1.2、§3.4）。合成环境：

    PYTHONNOUSERSITE=1 ~/.venvs/cosyvoice/bin/python voice/synth.py            # 合成 lines.json 中缺失的句子
    PYTHONNOUSERSITE=1 ~/.venvs/cosyvoice/bin/python voice/synth.py --test "句子1" "句子2"   # 试合成到 voice/test/

语速与参考音色读自工程根目录 video.yaml（speed、voice.ref_wav/ref_text）；临时覆盖语速：VOICE_SPEED=1.0 。
缓存：voice/cache/<sha1(tts|seed|tag)[:16]>.wav（24 kHz 原始输出）。tag 含语速和参考音色的哈希，改了就自动重合成。种子：voice/seeds.yaml（id → seed），
缺省种子由句号哈希得到（插入新句不会改变其他句子的种子）。输出索引 voice/manifest_raw.json。
"""
import argparse
import hashlib
import json
import os
import sys
import time

import yaml

COSY_ROOT = os.path.expanduser('~/CosyVoice')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [COSY_ROOT, os.path.join(COSY_ROOT, 'third_party/Matcha-TTS')]


def _load_project():
    # 按文件路径加载 common/project.py，不把工程根目录放进 sys.path（根目录下的 common/、tools/、audio/
    # 会遮住 vLLM / CosyVoice 子进程里的同名模块，导致 vLLM 初始化后卡死）
    import importlib.util
    spec = importlib.util.spec_from_file_location('_video_project', os.path.join(os.path.dirname(HERE), 'common', 'project.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


_P = _load_project()
speed, voice_ref = _P.speed, _P.voice_ref

SPEED = speed()                 # 全片语速（CosyVoice 非流式 mel 插值，音高不变），默认 1.2
REF_WAV, REF_TXT = voice_ref()


def _ref_hash():
    h = hashlib.sha1(open(REF_WAV, 'rb').read())
    h.update(open(REF_TXT, 'rb').read())
    return h.hexdigest()[:8]


TAG = f'cv3-0.5B|vllm|trt-fp32|ref-{_ref_hash()}|speed{SPEED:g}'


def default_seed(lid):
    return int(hashlib.md5(lid.encode()).hexdigest(), 16) % 90000 + 10000


def key_of(tts, seed):
    return hashlib.sha1(f'{tts}|{seed}|{TAG}'.encode('utf-8')).hexdigest()[:16]


LOAD_TIMEOUT = 240     # 模型加载 + 预热的上限（正常 < 60 s）。本机偶发 vLLM 初始化后卡死，超时就退出码 3，由 run_voice.sh 重试


def load_model():
    import threading
    def _hang():
        print(f'[watchdog] 模型加载超过 {LOAD_TIMEOUT}s，判定卡死，退出重试', flush=True)
        os._exit(3)
    wd = threading.Timer(LOAD_TIMEOUT, _hang)
    wd.daemon = True
    wd.start()
    import torch
    from vllm import ModelRegistry
    from cosyvoice.vllm.cosyvoice2 import CosyVoice2ForCausalLM
    ModelRegistry.register_model('CosyVoice2ForCausalLM', CosyVoice2ForCausalLM)
    from cosyvoice.cli.cosyvoice import AutoModel
    from cosyvoice.utils.common import set_all_random_seed
    free = torch.cuda.mem_get_info()[0] / 2**30
    print(f'[gpu] free {free:.1f} GB')
    if free < 8:
        sys.exit('空闲显存不足 8 GB，先关闭占用显存的进程（方案 §1.2）')
    cv = AutoModel(model_dir=os.path.join(COSY_ROOT, 'pretrained_models/Fun-CosyVoice3-0.5B'),
                   load_trt=True, load_vllm=True, fp16=False)
    with open(REF_TXT, encoding='utf-8') as f:
        prompt = 'You are a helpful assistant.<|endofprompt|>' + f.read().strip()
    cv.add_zero_shot_spk(prompt, REF_WAV, 'me')
    print(f'[voice] ref {os.path.relpath(REF_WAV, os.path.dirname(HERE))}  speed {SPEED:g}')

    def synth(text, seed):
        set_all_random_seed(seed)
        out = [o['tts_speech'] for o in cv.inference_zero_shot(text, '', '', zero_shot_spk_id='me',
                                                                stream=False, speed=SPEED, text_frontend=False)]
        return torch.cat(out, dim=1).cpu()

    for i in range(2):  # 预热：CUDA Graph 捕获 + TRT 首次推理
        synth('预热一下，这句丢弃。', i)
    wd.cancel()
    return cv, synth


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--test', nargs='*')
    ap.add_argument('--ids', nargs='*')
    a = ap.parse_args()
    import torchaudio

    if a.test:
        cv, synth = load_model()
        od = os.path.join(HERE, 'test')
        os.makedirs(od, exist_ok=True)
        for i, t in enumerate(a.test, 1):
            w = synth(t, 1234)
            torchaudio.save(os.path.join(od, f't{i:02d}.wav'), w, cv.sample_rate)
            print(f'[t{i:02d}] {w.shape[1]/cv.sample_rate:.2f}s {t}')
        return

    lines = json.load(open(os.path.join(HERE, 'lines.json'), encoding='utf-8'))
    sp = os.path.join(HERE, 'seeds.yaml')
    seeds = (yaml.safe_load(open(sp)) if os.path.exists(sp) else None) or {}
    cache = os.path.join(HERE, 'cache')
    os.makedirs(cache, exist_ok=True)
    todo, manifest = [], {}
    for L in lines:
        seed = int(seeds.get(L['id'], default_seed(L['id'])))
        k = key_of(L['tts'], seed)
        manifest[L['id']] = dict(key=k, seed=seed, tts=L['tts'], wav=f'cache/{k}.wav')
        if not os.path.exists(os.path.join(cache, k + '.wav')) and (not a.ids or L['id'] in a.ids):
            todo.append((L, seed, k))
    print(f'{len(lines)} lines, {len(todo)} to synthesize')
    if todo:
        cv, synth = load_model()
        t_all, d_all = 0.0, 0.0
        for L, seed, k in todo:
            t0 = time.time()
            w = synth(L['tts'], seed)
            dt = time.time() - t0
            d = w.shape[1] / cv.sample_rate
            t_all += dt
            d_all += d
            torchaudio.save(os.path.join(cache, k + '.wav'), w, cv.sample_rate)
            print(f"[{L['id']}] {d:5.2f}s rtf {dt/d:.2f} seed {seed}", flush=True)
        print(f'[total] {d_all:.1f}s audio, rtf {t_all/max(d_all,1e-6):.3f}')
    json.dump(manifest, open(os.path.join(HERE, 'manifest_raw.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
