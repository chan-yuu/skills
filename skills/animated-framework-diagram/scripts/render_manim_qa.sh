#!/usr/bin/env bash
# Render a 1080p30 Manim explainer scene, copy to target MP4, probe stats, and extract QA frames.
# Usage: render_manim_qa.sh <scene.py> <SceneClass> <output.mp4> [qa_dir]
set -euo pipefail

if [ $# -lt 3 ]; then
  echo "Usage: $0 <scene.py> <SceneClass> <output.mp4> [qa_dir]" >&2
  exit 2
fi

SCENE_PY="$(realpath "$1")"
SCENE_CLS="$2"
OUT_MP4="$(realpath -m "$3")"
QA_DIR="${4:-$(dirname "$OUT_MP4")/qa_frames}"
MEDIA_DIR="${TMPDIR:-/tmp}/manim_media_cache"
MANIM_BIN="${MANIM_BIN:-$HOME/.venvs/manim/bin/manim}"

mkdir -p "$(dirname "$OUT_MP4")" "$MEDIA_DIR" "$QA_DIR"
rm -f "$QA_DIR"/frame_*.png

STEM="$(basename "$SCENE_PY" .py)"
OUT_NAME="$(basename "$OUT_MP4")"

"$MANIM_BIN" -qh --fps 30 --media_dir "$MEDIA_DIR" -o "$OUT_NAME" "$SCENE_PY" "$SCENE_CLS"
cp -f "$MEDIA_DIR/videos/$STEM/1080p30/$OUT_NAME" "$OUT_MP4"

ffprobe -v error \
  -show_entries format=duration,size \
  -show_entries stream=width,height,r_frame_rate \
  -of default=noprint_wrappers=1 "$OUT_MP4"

ffmpeg -y -v error -i "$OUT_MP4" -vf "fps=1/12,scale=960:-1" "$QA_DIR/frame_%02d.png"
ls -lh "$OUT_MP4" "$QA_DIR"/frame_*.png
