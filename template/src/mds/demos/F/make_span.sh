#!/usr/bin/env bash
# DEMO F: copy the source span (E2AL-004 V7 master, 52.0-66.0 s, chapter 2 "Drop coverage") into template/public/mds/demos/F/
# (gitignored). The master on the mount is only READ, never modified. Video re-encoded frame-accurately (crf 10, same
# 1920x1080 30 fps, picture otherwise untouched); audio decoded to 48 kHz PCM WAV (no gain, no processing).
set -euo pipefail
SRC=${1:-/mnt/project-files/E2A_LEARN/E2AL-004_PNR_DEFENSIVE_COVERAGES/V7/E2AL-004_Pick-and-Roll-Defensive-Coverages_16x9_1080p_master_V7.mp4}
OUT=$(cd "$(dirname "$0")/../../../.." && pwd)/public/mds/demos/F
mkdir -p "$OUT"
ffmpeg -v error -y -ss 52.0 -i "$SRC" -t 14.0 -an -c:v libx264 -crf 10 -preset medium -pix_fmt yuv420p -r 30 "$OUT/e2al004_v7_52-66.mp4"
ffmpeg -v error -y -ss 52.0 -i "$SRC" -t 14.0 -vn -c:a pcm_s24le -ar 48000 "$OUT/e2al004_v7_52-66.wav"
ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 "$OUT/e2al004_v7_52-66.mp4"
echo "$OUT"
