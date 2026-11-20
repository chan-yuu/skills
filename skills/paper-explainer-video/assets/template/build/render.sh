#!/usr/bin/env bash
# 用法：build/render.sh ql|qh [Scene ...]   并行渲染各章（章节列表读自 video.yaml；各自独立 media 目录，避免缓存竞争）
Q=$1; shift
V=$(cd "$(dirname "$0")/.." && pwd)
declare -A MOD
while read -r s m; do MOD[$s]=$m; ALL="$ALL $s"; done < <(~/.venvs/manim/bin/python $V/common/project.py)
SC=${@:-$ALL}
FLAG=-ql; [ "$Q" = qh ] && FLAG="-r 1920,1080 --fps 60"
mkdir -p $V/build/logs
for s in $SC; do
  [ -n "${MOD[$s]:-}" ] || { echo "video.yaml 里没有 $s"; continue; }
  ( cd $V/scenes && ~/.venvs/manim/bin/manim $FLAG --media_dir $V/build/media_$Q/$s ${MOD[$s]}.py $s > $V/build/logs/${s}_$Q.log 2>&1; echo "$s exit $?" ) &
done
wait
