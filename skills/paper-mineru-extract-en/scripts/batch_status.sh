#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
# 批量任务进度快照（只读，不干预任何运行中的任务）
#
# 用法:
#   batch_status.sh [--root DIR]     （默认：当前目录）
#
# 对每个数字编号文件夹显示：✅ 已完成 / ⏳ 处理中 / ❌ 未完成且无进程
# ─────────────────────────────────────────────────────────────
set -uo pipefail

ROOT="$PWD"
if [[ "${1:-}" == "--root" ]]; then ROOT="${2:?用法: --root <目录>}"; fi
ROOT="$(realpath "$ROOT")" || { echo "目录不存在: $ROOT" >&2; exit 1; }
cd "$ROOT"

total=0; done_n=0; run_n=0
for dir in $(ls -d [0-9]*/ 2>/dev/null | sort -n); do
  dir="${dir%/}"; total=$((total + 1))
  pdf="$(ls "$dir"/*.pdf 2>/dev/null | head -n1 || true)"
  if [[ -z "$pdf" ]]; then echo "  ⏭️  $dir: (无 PDF)"; continue; fi
  slug="$(basename "$pdf" .pdf)"
  if [[ -f "$dir/${slug}_mineru_api/${slug}_en.md" ]]; then
    echo "  ✅ $dir: $slug  已完成"
    done_n=$((done_n + 1))
  elif pgrep -af 'claude -p /paper-mineru-extract-en' 2>/dev/null | grep -qF "/paper/${dir}/"; then
    echo "  ⏳ $dir: $slug  处理中"
    run_n=$((run_n + 1))
  else
    echo "  ❌ $dir: $slug  未完成且无进程（查看 $dir/batch_parallel_*.log）"
  fi
done
echo "──────────────"
echo "共 $total 篇：完成 $done_n | 进行中 $run_n | 未完成 $((total - done_n - run_n))"
