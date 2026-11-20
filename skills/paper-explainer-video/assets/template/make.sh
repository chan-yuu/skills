#!/usr/bin/env bash
# __TITLE__ 讲解视频：一键全流程（各步均有缓存，只重做受影响的部分）
#   ./make.sh            全流程（配音 → 1080p60 渲染 → 混音 → 字幕 → 合成）
#   ./make.sh preview    低清预览（480p15）
set -euo pipefail
cd "$(dirname "$0")"
Q=qh; FPS=60
[ "${1:-}" = preview ] && { Q=ql; FPS=15; }
PY=~/.venvs/manim/bin/python
./voice/run_voice.sh                       # 讲稿 → 三份文本 → CosyVoice 合成（不做 ASR 回读）→ voice/manifest.json
$PY voice/make_polycheck.py                # 多音字抽查音频 + 对照表
build/render.sh $Q                         # Manim 并行渲染各章 + 时间轴（build/timeline/*_${FPS}fps.json）
$PY audio/mix.py --fps $FPS                # 配音 + 配乐（避让）+ 音效 → loudnorm −16 LUFS
$PY tools/subtitles.py --fps $FPS          # ASS（烧录）+ SRT
$PY tools/compose.py --fps $FPS --q $Q     # 拼接 + 视频片段叠加 + 字幕 + 音轨 → build/__NAME___讲解.mp4
