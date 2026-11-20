"""CosyVoice3 自检（方案 §1.2）：GPU + vLLM(CUDA Graph) + TensorRT + FP32。

用法（合成环境 ~/.venvs/cosyvoice）：
    PYTHONNOUSERSITE=1 ~/.venvs/cosyvoice/bin/python voice/cosyvoice_selfcheck.py [--ref voice/reference.wav --ref-text voice/reference.txt]

不给 --ref 时使用仓库自带的 asset/zero_shot_prompt.wav 验证环境本身。
检查项：无 fallback 警告、TRT plan 存在、vLLM 引擎已加载、RTF < 0.3、输出 24 kHz。
"""
import argparse
import logging
import os
import sys
import time

COSY_ROOT = os.path.expanduser('~/CosyVoice')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [COSY_ROOT, os.path.join(COSY_ROOT, 'third_party/Matcha-TTS')]


class WarnCollector(logging.Handler):
    def __init__(self):
        super().__init__(logging.WARNING)
        self.msgs = []

    def emit(self, record):
        self.msgs.append(record.getMessage())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', default=os.path.join(COSY_ROOT, 'pretrained_models/Fun-CosyVoice3-0.5B'))
    ap.add_argument('--ref', default=os.path.join(COSY_ROOT, 'asset/zero_shot_prompt.wav'))
    ap.add_argument('--ref-text', default=None, help='参考录音逐字文本文件；缺省用仓库示例文本')
    ap.add_argument('--text', default='这一节我们看约束全身跟踪：在 C B F 的约束下，策略仍然要尽量贴近参考动作。')
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--out', default=os.path.join(HERE, 'selfcheck.wav'))
    args = ap.parse_args()

    warns = WarnCollector()
    logging.getLogger().addHandler(warns)

    import torch
    import torchaudio
    assert torch.cuda.is_available(), 'CUDA 不可用'
    free, total = torch.cuda.mem_get_info()
    print(f'[gpu] {torch.cuda.get_device_name()}  free {free/2**30:.1f}/{total/2**30:.1f} GiB')
    if free < 8 * 2**30:
        print('[warn] 空闲显存 < 8 GiB（方案要求 ≥ 8 GiB）')

    from vllm import ModelRegistry
    from cosyvoice.vllm.cosyvoice2 import CosyVoice2ForCausalLM
    ModelRegistry.register_model('CosyVoice2ForCausalLM', CosyVoice2ForCausalLM)
    from cosyvoice.cli.cosyvoice import AutoModel
    from cosyvoice.utils.common import set_all_random_seed

    t0 = time.time()
    cv = AutoModel(model_dir=args.model, load_trt=True, load_vllm=True, fp16=False)
    print(f'[load] {time.time()-t0:.1f}s  class={type(cv).__name__}')

    if args.ref_text:
        with open(args.ref_text, encoding='utf-8') as f:
            ref_text = f.read().strip()
    else:
        ref_text = '希望你以后能够做的比我还好呦。'
    prompt = 'You are a helpful assistant.<|endofprompt|>' + ref_text

    def synth(text, seed):
        set_all_random_seed(seed)
        chunks = [o['tts_speech'] for o in cv.inference_zero_shot(text, prompt, args.ref, stream=False, text_frontend=False)]
        return torch.cat(chunks, dim=1)

    print('[warmup] 2 句（丢弃）')
    for i in range(2):
        synth('预热一下，这句不会保留。', i)

    torch.cuda.synchronize()
    t0 = time.time()
    wav = synth(args.text, args.seed)
    torch.cuda.synchronize()
    dt = time.time() - t0
    dur = wav.shape[1] / cv.sample_rate
    rtf = dt / dur
    torchaudio.save(args.out, wav.cpu(), cv.sample_rate)

    plan = os.path.join(args.model, 'flow.decoder.estimator.fp32.mygpu.plan')
    has_vllm = hasattr(cv.model.llm, 'vllm')
    bad = [m for m in warns.msgs if 'no cuda' in m or 'fp16' in m.lower() or 'trt' in m.lower() or 'tensorrt' in m.lower()]
    checks = {
        'TRT fp32 plan 存在': os.path.exists(plan) and os.path.getsize(plan) > 0,
        'vLLM 引擎已加载 (CUDA Graph)': has_vllm,
        'fp16=False': cv.fp16 is False,
        '采样率 24 kHz': cv.sample_rate == 24000,
        f'RTF {rtf:.3f} < 0.3': rtf < 0.3,
        '无 fallback 警告': not bad,
    }
    print(f'\n[result] 音频 {dur:.2f}s，耗时 {dt:.2f}s → {args.out}')
    for k, v in checks.items():
        print(f'  {"✔" if v else "✘"} {k}')
    for m in bad:
        print('  warn:', m)
    sys.exit(0 if all(checks.values()) else 1)


if __name__ == '__main__':
    main()
