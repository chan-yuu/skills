#!/usr/bin/env bash
# 兼容旧用法：new_paper.sh <论文目录> <短名> "<标题>"  ==  new_project.sh … paper
exec "$(dirname "$0")/new_project.sh" "$1" "$2" "${3:-$2}" paper
