#!/bin/bash
# BHBS three full-play camera renders (run from template/): tactical/episodes/bhbs/_render-bhbs-cams.sh [tactical player broadcast]
# Same play, same remap, only the camera differs. Tactical3DLandscape 1920x1080 30 fps, ONE render at a time, video only
# (audio is added by _audio-bhbs.sh). Output /tmp/bhbs/out/E2A_BHBS_<cam>_16x9.mp4
set -e
HS=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
O=/tmp/bhbs/out; mkdir -p $O
for c in ${@:-tactical player broadcast}; do
  python3 tactical/episodes/bhbs/_gen-bhbs-cams.py --cam $c --out $O/props-$c.json > $O/meta-$c.json
  N=$(python3 -c "import json;print(json.load(open('$O/meta-$c.json'))['frames'])")
  npx remotion render Tactical3DLandscape $O/raw-$c.mp4 --props=$O/props-$c.json --frames=0-$((N-1)) --gl=swangle \
    --browser-executable=$HS --concurrency=${CONC:-4} --timeout=240000 --log=error --muted
  ffmpeg -v error -y -i $O/raw-$c.mp4 -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -r 30 -movflags +faststart $O/E2A_BHBS_${c}_16x9.mp4
  ffprobe -v error -show_entries format=duration -of csv=p=0 $O/E2A_BHBS_${c}_16x9.mp4
done
