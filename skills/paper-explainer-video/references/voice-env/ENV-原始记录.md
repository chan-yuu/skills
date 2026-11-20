# CosyVoice 配音环境（方案 §1.2）

| 项 | 值 |
|---|---|
| 仓库 | `~/CosyVoice`（commit 074ca6d） |
| 模型 | `~/CosyVoice/pretrained_models/Fun-CosyVoice3-0.5B`（ModelScope `FunAudioLLM/Fun-CosyVoice3-0.5B-2512`） |
| **合成用环境** | **`~/.venvs/cosyvoice`**（uv 创建，基于系统 Python 3.10.12）：torch 2.8.0+cu128、vLLM 0.11.0、transformers 4.57.1、TensorRT 10.13.3.9、onnxruntime-gpu 1.22.0 |
| ASR 环境 | `~/.venvs/manim`：faster-whisper（large-v3，CUDA float16）+ nvidia-cublas-cu12 / cudnn-cu12 9 |
| TRT plan | `flow.decoder.estimator.fp32.mygpu.plan`（4090 + TRT 10.13 编译；换卡或升级 TRT 后删掉，下次加载会自动重建） |
| 参考音色 | `voice/reference.wav`（24 kHz 单声道）+ `voice/reference.txt`（由 large-v3 转写，"Cozy Voice" 已改为 CosyVoice） |

## 使用

务必加 `PYTHONNOUSERSITE=1`，否则 `~/.local` 里的包会混进环境。

```bash
cd ~/Project/claude_project/w4/11/video
PYTHONNOUSERSITE=1 ~/.venvs/cosyvoice/bin/python voice/cosyvoice_selfcheck.py      # 自检
PYTHONNOUSERSITE=1 ~/.venvs/cosyvoice/bin/python voice/demo_my_voice.py            # 本人声音试合成 → voice/demo/
~/.venvs/manim/bin/python voice/asr.py voice/demo/demo_all.wav [--words]           # ASR 回读 / 词级时间戳
```

## 自检结果（2026-11-09，`~/.venvs/cosyvoice`）

全部通过：TRT FP32 plan ✔ · vLLM 引擎 + CUDA Graph 捕获 ✔ · fp16=False ✔ · 24 kHz ✔ · RTF 0.195 ✔ · 无 fallback ✔。
本人声音 6 句试合成：共 55 s 音频，RTF 0.21。

## 为什么不用 conda 环境

conda 的 Python 3.10.22 / 3.10.21（build `h267e890`）在本机运行时会**随机出现对象类型错乱**，例如 `'str' object has no attribute 'append'`、`'Parameter' object is not subscriptable`，出错位置每次都不同，连一个纯标准库的压力测试也过不了；同一台机器上的系统 Python 3.10.12 跑同一个测试则每次都通过。之前 openai-whisper "构建失败" 的真正原因就是这个。

conda 环境 `cosyvoice3`、`cosyvoice_vllm` 已经不再使用，可以删掉：
`conda env remove -n cosyvoice_vllm`、`conda env remove -n cosyvoice3`

> 另外：CPU 是 i9-14900K（microcode 0x133），同一时段内核日志里 ROS `republish` 也在反复 segfault。13/14 代 Raptor Lake 有已知的不稳定问题，**是否与此有关无法确认**。如果以后别的程序也出现莫名其妙的崩溃，建议跑一遍 CPU/内存稳定性测试，并检查 BIOS 是否为 Intel 默认功耗配置。

## 安装时踩到的坑

- 用 uv 安装时需要 `--index-strategy unsafe-best-match`（torch 来自 cu121 额外索引）和 `--build-constraint "setuptools<70"`（openai-whisper 构建要用 `pkg_resources`），装完再补装 `setuptools<70`（lightning 运行时要导入 `pkg_resources`）
- onnxruntime-gpu 1.18 依赖 cuDNN 8，torch 2.8 带的是 cuDNN 9，因此升级到 1.22.0，否则 campplus 和 speech tokenizer 会悄悄退回 CPU 运行
- vLLM 的 LLM 部分按模型导出的配置以 bf16 运行；`fp16=False` 只控制 flow/hift（TRT 走 FP32）
