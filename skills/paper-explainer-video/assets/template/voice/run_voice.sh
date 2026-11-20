#!/usr/bin/env bash
# 配音全流程（不使用 ASR 回读，方案 §3.4 v4.1）：讲稿 → 三份文本 → 每句固定种子合成一次 → 后处理 + 估算字级时间
set -eu
cd "$(dirname "$0")/.."
~/.venvs/manim/bin/python voice/make_lines.py
# 绑核：本机逻辑 CPU 8/9/12 有间歇性错算，曾导致 vLLM 初始化后卡死
for try in 1 2 3; do
  rc=0; PYTHONNOUSERSITE=1 taskset -c 0-7,10,11,14-29 ~/.venvs/cosyvoice/bin/python voice/synth.py >> voice/synth.log 2>&1 || rc=$?
  pkill -9 -f 'VLLM::EngineCore' 2>/dev/null || true      # 清掉残留的 vLLM 子进程
  [ $rc -eq 3 ] || break
  echo "[run_voice] 模型加载卡死，第 $try 次重试" | tee -a voice/synth.log
done
[ $rc -eq 0 ] || { echo "synth.py 失败（退出码 $rc），看 voice/synth.log"; exit $rc; }
~/.venvs/manim/bin/python voice/post.py
~/.venvs/manim/bin/python voice/check_durations.py    # 时长异常检测：命中的句子在 seeds.yaml 换种子
