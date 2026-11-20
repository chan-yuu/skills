#!/usr/bin/env bash
# 准备依赖（与 paper-talk-deck 共用 ~/.cache/paper-talk-deck，已装过则跳过）。
# 用法：source setup_env.sh   之后：node 能找到 docx（讲稿）；$PTD_PY 是带 matplotlib / pillow / python-pptx 的 python（PPT、图）
# 系统依赖：node、python3、LibreOffice（soffice）、poppler（pdftoppm）、ffmpeg（带 drawtext）、drawio 桌面版（/usr/bin/drawio）
PTD_HOME="${PTD_HOME:-$HOME/.cache/paper-talk-deck}"
mkdir -p "$PTD_HOME"
if [ ! -d "$PTD_HOME/node_modules/docx" ]; then
  echo "[setup] 安装 node 依赖到 $PTD_HOME ..."
  (cd "$PTD_HOME" && { [ -f package.json ] || npm init -y >/dev/null; } && npm install docx >/dev/null 2>&1) || echo "[setup] npm 安装失败，请检查网络"
fi
if [ ! -x "$PTD_HOME/venv/bin/python" ]; then python3 -m venv "$PTD_HOME/venv"; fi
if ! "$PTD_HOME/venv/bin/python" -c "import matplotlib, PIL, pptx, numpy" 2>/dev/null; then
  "$PTD_HOME/venv/bin/pip" install -q matplotlib pillow python-pptx numpy pymupdf || echo "[setup] pip 安装失败，请检查网络"
fi
export NODE_PATH="$PTD_HOME/node_modules"
export PTD_PY="$PTD_HOME/venv/bin/python"
# 本机有坏核（逻辑 CPU 8、9 热机时会算错）：所有本地计算都绑到下面的核上
export ERD_CORES="${ERD_CORES:-0-7,10,11,14-29}"
echo "[setup] 就绪：NODE_PATH=$NODE_PATH  PTD_PY=$PTD_PY  ERD_CORES=$ERD_CORES"
# 本机字体：示意图、结果图、视频字幕和预览在本机渲染，最好装微软雅黑（与 PPT 正文同一字体）
if ! fc-list 2>/dev/null | grep -qi "Microsoft YaHei"; then
  echo "提示：本机没有微软雅黑。把 msyh.ttc、msyhbd.ttc 复制到 ~/.local/share/fonts/microsoft-yahei/ 后执行 fc-cache -f；否则图和视频改用 HarmonyOS / Noto。" >&2
fi
