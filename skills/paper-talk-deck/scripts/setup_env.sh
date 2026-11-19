#!/usr/bin/env bash
# 安装本 skill 需要的依赖到持久目录（默认 ~/.cache/paper-talk-deck），已装过则跳过。
# 用法：source setup_env.sh   之后可直接使用 $PTD_PY（python）与 NODE_PATH（node 依赖）
#   node 依赖：pptxgenjs、docx
#   python 依赖：matplotlib（公式渲染）、pymupdf（裁图）、pillow、python-pptx（检查）
# 系统依赖（需已安装）：node、python3、LibreOffice（soffice）、poppler（pdftoppm/pdfinfo）
PTD_HOME="${PTD_HOME:-$HOME/.cache/paper-talk-deck}"
mkdir -p "$PTD_HOME"
if [ ! -d "$PTD_HOME/node_modules/pptxgenjs" ] || [ ! -d "$PTD_HOME/node_modules/docx" ]; then
  echo "[setup] 安装 node 依赖到 $PTD_HOME ..."
  (cd "$PTD_HOME" && [ -f package.json ] || npm init -y >/dev/null; cd "$PTD_HOME" && npm install pptxgenjs docx >/dev/null 2>&1) || echo "[setup] npm 安装失败，请检查网络"
fi
if [ ! -x "$PTD_HOME/venv/bin/python" ]; then
  echo "[setup] 创建 python 虚拟环境 ..."
  python3 -m venv "$PTD_HOME/venv"
fi
if ! "$PTD_HOME/venv/bin/python" -c "import matplotlib, pymupdf, PIL, pptx" 2>/dev/null; then
  echo "[setup] 安装 python 依赖 ..."
  "$PTD_HOME/venv/bin/pip" install -q matplotlib pymupdf pillow python-pptx || echo "[setup] pip 安装失败，请检查网络"
fi
export NODE_PATH="$PTD_HOME/node_modules"
export PTD_PY="$PTD_HOME/venv/bin/python"
echo "[setup] 就绪：NODE_PATH=$NODE_PATH  PTD_PY=$PTD_PY"
