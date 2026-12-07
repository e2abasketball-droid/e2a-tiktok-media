#!/bin/bash
# render PROPS in foreground chunks (from template/): _render.sh PROPS OUT.mp4 SCALE FROM TO
set -e
HS=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
npx remotion render Tactical3D "$2" --props="$1" --frames=$4-$5 --scale=$3 --gl=swangle --browser-executable=$HS \
  --concurrency=${CONC:-3} --timeout=240000 --log=error
