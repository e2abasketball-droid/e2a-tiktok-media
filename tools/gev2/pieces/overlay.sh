#!/bin/bash
# E2A Graphics Engine V3 · two passes: the 3D picture once, the titles as often as they change.
#   tools/gev2/pieces/overlay.sh <edit.json> <bundle> <plate frames dir> <out.mp4> [audio source: mp4 or wav]
# 1) plate  = the edit with "layers": [] rendered as usual (gev2-export.mjs, any profile) -> JPEG frames (keep the --frames dir)
# 2) titles = the same edit with "pass": "overlay" (only the layers, transparent PNG, ~0.1 s per frame) -> PNG frames
# 3) both laid together by ffmpeg; the sound is copied untouched from the audio source (an approved master keeps its exact mix)
# OVERLAY_COMP=<composition id> (opt-in, e.g. E2A-ZB-15-Baseline-Overload): the titles go through the same composition as the plate (gev2-export --comp); default Gev2Edit.
# Change a title: edit the layers (or run tools/gev2/pieces/placement.py again) and run this script: the 3D is not drawn again.
set -euo pipefail
edit=$1; bundle=$2; plate=$3; out=$4; snd=${5:-}
here=$(cd "$(dirname "$0")/../../.." && pwd)
ov=${OVERLAY_FRAMES:-$out.titles}
python3 - "$edit" "$out.overlay.json" <<'EOF'
import json, sys
e = json.load(open(sys.argv[1])); e['pass'] = 'overlay'; json.dump(e, open(sys.argv[2], 'w'))
EOF
(cd "$here/template" && node scripts/gev2-export.mjs "$out.overlay.json" "$out.titles.mov" --preset master --serve "$bundle" --frames "$ov" --budget 420 --segment 300 --keep ${OVERLAY_COMP:+--comp "$OVERLAY_COMP"} >/dev/null)
n=$(ls "$plate" | grep -c '^f[0-9]*\.jpg$'); m=$(ls "$ov" | grep -c '^f[0-9]*\.png$')
[ "$n" = "$m" ] || { echo "plate has $n frames, titles $m: not the same edit" >&2; exit 3; }
if [ -n "$snd" ]; then au=(-i "$snd" -map 2:a -c:a copy); [[ "$snd" == *.wav ]] && au=(-i "$snd" -map 2:a -c:a aac -b:a 192k -ar 48000); else au=(-an); fi
ffmpeg -y -v error -framerate 30 -i "$plate/f%05d.jpg" -framerate 30 -i "$ov/f%05d.png" "${au[@]}" -filter_complex \
  "[0:v]scale=1080:1920:flags=lanczos+accurate_rnd+full_chroma_int:in_range=full:in_color_matrix=bt601:out_range=full:out_color_matrix=bt601,format=rgba[p];[p][1:v]overlay=format=auto,scale=out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p[v]" \
  -map '[v]' -frames:v "$n" -c:v libx264 -preset slow -crf 17 -maxrate 16M -bufsize 32M -profile:v high -g 60 -movflags +faststart \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv "$out"
rm -f "$out.titles.mov"
echo "$out: $n frames"
