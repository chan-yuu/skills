#!/usr/bin/env bash
# 搭视频工程骨架：
#   new_project.sh <工程目录> <短名> "<标题>" [paper|topic]
#   例：new_project.sh /home/cyun/Project/claude_project/w4/14 SafeDreamer "SafeDreamer" paper
#       new_project.sh /home/cyun/Project/claude_project/w4/topics/kalman Kalman "卡尔曼滤波" topic
# 结果：<工程目录>/video/（流水线代码 + video.yaml + 读音词典 + 默认参考音色），成片 build/<短名>_讲解.mp4
set -euo pipefail
[ $# -ge 2 ] || { echo "用法: $0 <工程目录> <短名> [标题] [paper|topic]"; exit 1; }
mkdir -p "$1"
P=$(cd "$1" && pwd); NAME=$2; TITLE=${3:-$2}; KIND=${4:-paper}
SK=$(cd "$(dirname "$0")/.." && pwd)
[ -f "$SK/assets/presets/$KIND.yaml" ] || { echo "kind 只能是 paper 或 topic"; exit 1; }
V=$P/video
[ -e "$V/make.sh" ] && { echo "已存在 $V/make.sh，不覆盖"; exit 1; }
mkdir -p "$V"
cp -rn "$SK/assets/template/." "$V/"
sed -i "s/__NAME__/$NAME/g; s/__TITLE__/$TITLE/g; s/__KIND__/$KIND/g" \
    "$V/make.sh" "$V/tools/compose.py" "$V/tools/subtitles.py" "$V/video.yaml"
grep -v '^#' "$SK/assets/presets/$KIND.yaml" >> "$V/video.yaml"
mkdir -p "$V"/build/{logs,check,timeline,audio} "$V"/voice/cache "$V"/assets/{figures,videos/{raw,norm}} "$V"/scenes
chmod +x "$V/make.sh" "$V/build/render.sh" "$V/voice/run_voice.sh" "$V/voice/set_voice.sh"

echo "工程目录：$V（类型 $KIND）"
echo "章节："; ~/.venvs/manim/bin/python "$V/common/project.py" | sed 's/^/  /'
if [ "$KIND" = paper ]; then
  MD=$(find "$P" -maxdepth 3 -name '*.md' -path '*extract*' -not -path '*/video/*' | head -1 || true)
  [ -n "$MD" ] || MD=$(find "$P" -maxdepth 3 -name '*_en.md' -not -path '*/video/*' | head -1 || true)
  IMG=$(find "$P" -maxdepth 4 -type d -name images -not -path '*/video/*' | head -1 || true)
  echo "原文 md ：${MD:-（未找到 MinerU 输出的 md）}"
  echo "原图目录：${IMG:-（未找到 images/）}"
fi
echo "语速 1.2、默认本人音色；要改就编辑 $V/video.yaml 或运行 voice/set_voice.sh"
