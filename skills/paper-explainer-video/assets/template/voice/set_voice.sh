#!/usr/bin/env bash
# 换配音音色：set_voice.sh <录音文件(任意格式)> "<录音的逐字文本>"   或   set_voice.sh --default
#   录音要求：10–15 s 干净人声，最好自然带一两个英文缩写；文本必须和录音逐字一致。
#   结果：voice/reference.wav（24 kHz 单声道）+ voice/reference.txt；synth.py 按音色哈希自动重合成全部句子。
set -euo pipefail
cd "$(dirname "$0")"
if [ "${1:-}" = --default ]; then
  DEF=/home/cyun/Project/claude_project/w4/.claude/skills/paper-explainer-video/references/voice-env
  cp "$DEF/reference.wav" reference.wav; cp "$DEF/reference.txt" reference.txt
  echo "已恢复默认音色（本人声音）"; exit 0
fi
[ $# -ge 2 ] || { echo "用法: $0 <录音> \"<逐字文本>\"  |  $0 --default"; exit 1; }
ffmpeg -v error -y -i "$1" -ac 1 -ar 24000 reference.wav
printf '%s\n' "$2" > reference.txt
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 reference.wav)
echo "参考音色已更新：reference.wav（${D}s）"
awk -v d="$D" 'BEGIN{ if (d<5 || d>30) print "注意：建议 10–15 s，当前 " d " s" }'
