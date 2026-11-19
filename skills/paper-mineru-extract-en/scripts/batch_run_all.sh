#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
# 批量运行（默认全部并行）：扫描 papers 根目录下每个数字编号文件夹(1,2,3,...)，
# 对其中 PDF 同时运行指定 skill —— 每篇一个独立的 headless claude 进程，互不干扰。
#
# 用法:
#   batch_run_all.sh [--root DIR] [skill名] [-j N] [--force]
#     --root DIR   papers 根目录（默认：当前目录）
#     skill名      默认 paper-mineru-extract-en（可换 paper-mineru-analysis-en 等）
#     -j N         最大并行数（N=1 即串行；默认 0 = 全部同时跑）
#     --force      已完成(存在 <slug>_mineru_api/<slug>_en.md)的文件夹也重跑；默认跳过
#
# 进度:每完成一篇立即打印一行 [done]（含结果/用时/剩余数），同时写入汇总日志；
#       其余时刻可用 batch_status.sh 查看快照。
# 每篇的详细日志：<文件夹>/batch_<skill>_<slug>_*.log 和 batch_parallel_*.log
# 汇总日志：<papers根目录>/batch_all_<skill>_<时间戳>.log
#
# 配套：batch_run_skill.sh（单篇运行）、batch_status.sh（进度快照）
# ─────────────────────────────────────────────────────────────
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "$(realpath "$0")")" && pwd)"

SKILL="paper-mineru-extract-en"
ROOT="$PWD"
FORCE=0
JOBS=0                  # 0 = 不限制，全部同时跑
while [[ $# -gt 0 ]]; do
  case "$1" in
    --root)  ROOT="${2:?用法: --root <目录>}"; shift 2 ;;
    --force) FORCE=1; shift ;;
    -j)      JOBS="${2:?用法: -j <并行数>}"; shift 2 ;;
    *)       SKILL="$1"; shift ;;
  esac
done

ROOT="$(realpath "$ROOT")" || { echo "papers 根目录不存在: $ROOT" >&2; exit 1; }
cd "$ROOT"

STAMP="$(date +%Y%m%d_%H%M%S)"
SUMMARY="batch_all_${SKILL}_${STAMP}.log"
STATUS_DIR="$(mktemp -d /tmp/batch_status_XXXXXX)"

DIRS=(); OK=(); WARN=(); FAIL=(); SKIP=()
declare -A PENDING=()   # dir → 1，尚未上报完成
declare -A SLUG=()

echo "══ 批量任务（并行模式，开始于 $(date '+%F %T')，根目录：$ROOT，并行上限：$([[ $JOBS -eq 0 ]] && echo 不限 || echo $JOBS)）══" | tee "$SUMMARY"

# 扫描所有已产生状态文件的子任务，立即打印 [done] 并归类
report_finished() {
  local d rc secs t mark
  for d in "${!PENDING[@]}"; do
    [[ -f "$STATUS_DIR/${d}.status" ]] || continue
    read -r rc secs <"$STATUS_DIR/${d}.status"
    t="$((secs/60))m$((secs%60))s"
    mark="❌"; case "$rc" in 0) mark="✅" ;; 1) mark="⚠️" ;; esac
    echo "[done] $d：${SLUG[$d]}  $mark rc=$rc  用时 $t  剩余 $((${#PENDING[@]} - 1)) 篇" | tee -a "$SUMMARY"
    case "$rc" in
      0) OK+=("$d ($t)") ;;
      1) WARN+=("$d ← exit 1 ($t)") ;;
      *) FAIL+=("$d ← exit $rc ($t)") ;;
    esac
    unset 'PENDING[$d]'
  done
}

for dir in $(ls -d [0-9]*/ 2>/dev/null | sort -n); do
  dir="${dir%/}"
  pdf="$(ls "$dir"/*.pdf 2>/dev/null | head -n1 || true)"
  if [[ -z "$pdf" ]]; then echo "[skip] $dir：没有 PDF" | tee -a "$SUMMARY"; continue; fi
  slug="$(basename "$pdf" .pdf)"
  done_md="$dir/${slug}_mineru_api/${slug}_en.md"

  if [[ -f "$done_md" && $FORCE -eq 0 ]]; then
    echo "[skip] $dir：$slug 已完成" | tee -a "$SUMMARY"
    SKIP+=("$dir: $slug")
    continue
  fi

  echo "[start] $dir：$slug" | tee -a "$SUMMARY"
  DIRS+=("$dir"); PENDING[$dir]=1; SLUG[$dir]="$slug"
  (
    st=$(date +%s)
    "$SCRIPT_DIR/batch_run_skill.sh" "$pdf" "$SKILL" >"$dir/batch_parallel_${STAMP}.log" 2>&1
    rc=$?
    echo "$rc $(( $(date +%s) - st ))" >"$STATUS_DIR/${dir}.status"
  ) &

  # 若设置了 -j 上限，超出则等最早完成的退出再继续（同时上报完成情况）
  if (( JOBS > 0 )); then
    while (( $(jobs -rp | wc -l) >= JOBS )); do
      wait -n || true
      report_finished
    done
  fi
done

if ((${#PENDING[@]})); then
  echo "[wait] 已全部投入运行（$((${#PENDING[@]})) 个任务进行中），每完成一篇打印一行 [done]…" | tee -a "$SUMMARY"
fi
while ((${#PENDING[@]})); do
  if (($(jobs -rp | wc -l) == 0)); then
    # 兜底：子进程已消失但没留下状态文件（比如被强杀），避免死循环
    for d in "${!PENDING[@]}"; do
      echo "[done] $d：❌ 子进程消失且无状态记录" | tee -a "$SUMMARY"
      FAIL+=("$d ← 无状态记录"); unset 'PENDING[$d]'
    done
    break
  fi
  wait -n || true
  report_finished
done
rm -rf "$STATUS_DIR"

{
  echo
  echo "════════════════════ 总结（$(date '+%F %T')）════════════════════"
  echo "跳过 ${#SKIP[@]} | 成功 ${#OK[@]} | 警告 ${#WARN[@]} | 失败 ${#FAIL[@]}"
  ((${#SKIP[@]})) && printf '  ⏭️  %s\n' "${SKIP[@]}"
  ((${#OK[@]}))   && printf '  ✅ %s\n' "${OK[@]}"
  ((${#WARN[@]})) && printf '  ⚠️  %s\n' "${WARN[@]}"
  ((${#FAIL[@]})) && printf '  ❌ %s\n' "${FAIL[@]}"
  echo "汇总日志: $(pwd)/$SUMMARY"
} | tee -a "$SUMMARY"

((${#FAIL[@]} == 0 && ${#WARN[@]} == 0))
