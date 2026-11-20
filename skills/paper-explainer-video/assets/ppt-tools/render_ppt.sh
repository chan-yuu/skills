#!/usr/bin/env bash
# 用法：tools/render_ppt.sh <ql|hd> <论文号...>   以 PPT=1（亮色正式主题、无画面内标题/角标）渲染三篇论文的全部章节
# ql = 480p15 预览；hd = 1920×1080 30 fps
Q=$1; shift
W4=/home/cyun/Project/claude_project/w4
SC="Ch0Hook:ch0_hook Ch1Status:ch1_status Ch2Pain:ch2_pain Ch3Insight:ch3_insight Ch4Tools:ch4_tools Ch5Method:ch5_method Ch6Evidence:ch6_evidence Ch7Critique:ch7_critique Ch8Recap:ch8_recap"
FLAG=-ql; [ "$Q" = hd ] && FLAG="-r 1920,1080 --fps 30"
for n in "$@"; do
  V=$W4/$n/video; mkdir -p $V/build/logs
  for kv in ${ONLY:-$SC}; do s=${kv%%:*}; m=${kv##*:}
    ( cd $V/scenes && PPT=1 ~/.venvs/manim/bin/manim $FLAG --media_dir $V/build/media_ppt_$Q/$s $m.py $s > $V/build/logs/${s}_ppt_$Q.log 2>&1; echo "$n $s exit $?" ) &
  done
done
wait
