#!/usr/bin/env bash
# 组装 PPT：tools/build.sh [ql]   （ql = 用低清片段快速出预览版）
set -euo pipefail
cd "$(dirname "$0")/.."
export PPTX_SKILL=/home/cyun/.claude/skills/synced/72948e9b-ddc1-40ed-ad13-c4dd160650ca_b7582a76-6b5f-42f9-9344-2598038f9f29/pptx
export NODE_PATH=$PWD/node_modules
if [ "${1:-}" = ql ]; then export SUFFIX=_ql; OUT=preview_ql.pptx; else OUT=三篇论文精读_组会汇报.pptx; fi
node tools/build_deck.js clips "$OUT"
python3 tools/postprocess.py "$OUT"
~/.venvs/manim/bin/python $PPTX_SKILL/scripts/office/validate.py "$OUT"
ls -la "$OUT"
