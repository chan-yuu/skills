#!/usr/bin/env bash
# 用 KaTeX 检查读前文档里的所有公式能否正常渲染。
# 用法: bash check_math.sh <读前文档.md>
# KaTeX 安装在 $KATEX_DIR（默认 ${TMPDIR:-/tmp}/paper-prereading-katex），首次运行需要网络。
set -euo pipefail
DOC="$1"
HERE="$(cd "$(dirname "$0")" && pwd)"
KATEX_DIR="${KATEX_DIR:-${TMPDIR:-/tmp}/paper-prereading-katex}"
if [ ! -d "$KATEX_DIR/node_modules/katex" ]; then
  mkdir -p "$KATEX_DIR"
  (cd "$KATEX_DIR" && npm install --silent --no-audit --no-fund katex@0.16.9 >/dev/null)
fi
node "$HERE/check_math.js" "$KATEX_DIR" "$DOC"
