#!/usr/bin/env bash
# 把 pptx / docx 渲染成图片，生成 3×3 的预览拼图，用于目检。
# 用法：bash render_preview.sh <文件.pptx|文件.docx> <输出目录> [python解释器]
# 需要：LibreOffice（soffice）、pdftoppm、pillow
# 注意：LibreOffice 预览中的字体与 PowerPoint 略有差异，以「没有重叠、没有溢出、图够大」为准。
set -e
IN="$1"; OUT="$2"; PY="${3:-python3}"
[ -z "$IN" ] || [ -z "$OUT" ] && { echo "用法: bash render_preview.sh <file> <outdir> [python]"; exit 1; }
mkdir -p "$OUT"
EXT="${IN##*.}"
cp "$IN" "$OUT/in.$EXT"
cd "$OUT"
rm -f s-*.jpg grid*.jpg in.pdf
soffice --headless --convert-to pdf "in.$EXT" >/dev/null 2>&1 || { echo "soffice 转换失败；在受限环境中可改用 docx/pptx skill 自带的 scripts/office/soffice.py"; exit 1; }
pdfinfo in.pdf | grep Pages
pdftoppm -jpeg -r 55 in.pdf s
"$PY" - <<'EOF'
from PIL import Image
import glob
fs = sorted(glob.glob('s-*.jpg'))
for k in range(0, len(fs), 9):
    ims = [Image.open(f) for f in fs[k:k + 9]]
    w, h = ims[0].size
    s = Image.new('RGB', (w * 3, h * 3), 'white')
    for i, im in enumerate(ims):
        s.paste(im, ((i % 3) * w, (i // 3) * h))
    s.save(f'grid{k // 9}.jpg', quality=85)
print('grids:', sorted(glob.glob('grid*.jpg')))
EOF
