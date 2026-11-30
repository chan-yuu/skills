#!/usr/bin/env bash
# Export a .drawio file cleanly to 2x white-background PNG + vector SVG via headless draw.io.
# Usage: export_drawio.sh <input.drawio> [output_dir]
set -euo pipefail

if [ $# -lt 1 ]; then
  echo "Usage: $0 <input.drawio> [output_dir]" >&2
  exit 2
fi

IN_FILE="$(realpath "$1")"
OUT_DIR="${2:-$(dirname "$IN_FILE")}"
BASE="$(basename "$IN_FILE" .drawio)"
mkdir -p "$OUT_DIR"

xvfb-run -a drawio -x -f png -s 2 -b 12 --transparent=false -o "$OUT_DIR/${BASE}.png" "$IN_FILE" --no-sandbox
xvfb-run -a drawio -x -f svg -b 12 -o "$OUT_DIR/${BASE}.svg" "$IN_FILE" --no-sandbox

ls -lh "$OUT_DIR/${BASE}.drawio" "$OUT_DIR/${BASE}.png" "$OUT_DIR/${BASE}.svg" 2>/dev/null || \
  ls -lh "$OUT_DIR/${BASE}.png" "$OUT_DIR/${BASE}.svg"
