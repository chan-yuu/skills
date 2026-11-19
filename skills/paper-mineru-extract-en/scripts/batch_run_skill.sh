#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
# 批量调用 Claude Code 执行 skill（无头 / headless 模式）
#
# 等价于手动操作：cd 到论文目录 → 打开 claude → 信任项目 → 输入 /<skill> <pdf>
# 区别：-p 非交互模式下「信任项目」弹窗会被自动跳过（官方文档行为），
#       再用 --permission-mode bypassPermissions 跳过所有工具权限询问，
#       即可完全无人值守运行。
#
# 用法:
#   ./batch_run_skill.sh <pdf路径> [skill名]
#
# 示例:
#   ./batch_run_skill.sh "/home/cyun/Documents/my_doc/论文/个人讨论会-1/paper/1/2202.11762v2.pdf"
#   ./batch_run_skill.sh some.pdf paper-mineru-analysis-en
#
# 输出:
#   * skill 自己的产物（如 <slug>_mineru_api/ 与 <slug>_en.md）生成在 PDF 所在目录
#   * 全过程日志: <PDF所在目录>/batch_<skill>_<slug>_<时间戳>.log
#
# 可选调整（按需加到 claude 调用行里）:
#   * 不想保留会话记录:  --no-session-persistence
#   * 限制最大花费:      --max-budget-usd 5
#   * 指定模型:          --model <model>
# ─────────────────────────────────────────────────────────────
set -euo pipefail

PDF_ARG="${1:?用法: $0 <pdf路径> [skill名]}"
SKILL="${2:-paper-mineru-extract-en}"

PDF="$(realpath "$PDF_ARG")"
[[ -f "$PDF" ]] || { echo "[batch] 找不到文件: $PDF" >&2; exit 1; }

WORKDIR="$(dirname "$PDF")"
SLUG="$(basename "$PDF" .pdf)"
LOG="$WORKDIR/batch_${SKILL}_${SLUG}_$(date +%Y%m%d_%H%M%S).log"

cd "$WORKDIR"

{
  echo "===== Claude Code 批处理 ====="
  echo "时间    : $(date '+%F %T')"
  echo "工作目录: $WORKDIR"
  echo "输入    : $PDF"
  echo "Skill   : /$SKILL"
  echo "日志    : $LOG"
  echo "版本    : $(claude --version 2>&1)"
  echo "=============================="
} | tee "$LOG"

# ── 核心调用：等价于在 $WORKDIR 打开 claude、信任项目后输入 /<skill> <pdf> ──
set +e
claude -p "/$SKILL $PDF" \
  --permission-mode bypassPermissions \
  --verbose \
  2>&1 | tee -a "$LOG"
RC="${PIPESTATUS[0]}"
set -e

echo "[batch] claude 退出码: $RC" | tee -a "$LOG"

# ── 交付物检查（paper-mineru-* 系列 skill 的输出布局） ──
OUT_MD="$(find "$WORKDIR/${SLUG}_mineru_api" -maxdepth 1 -name '*_en.md' 2>/dev/null | head -n1 || true)"
if [[ -n "$OUT_MD" && "$RC" -eq 0 ]]; then
  echo "[batch] ✅ 完成，交付物: $OUT_MD" | tee -a "$LOG"
  exit 0
elif [[ -n "$OUT_MD" ]]; then
  echo "[batch] ⚠️ claude 退出码 $RC，但交付物已生成: $OUT_MD（请检查日志）" | tee -a "$LOG"
  exit 1
else
  echo "[batch] ❌ 失败：未找到 ${SLUG}_mineru_api/*_en.md，日志: $LOG" >&2
  exit 2
fi
