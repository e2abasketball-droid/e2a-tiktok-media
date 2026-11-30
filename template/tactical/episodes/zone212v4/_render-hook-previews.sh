#!/bin/bash
# V4 alternative-hook opening previews (B = "A 2-1-2 zone looks solid...", C = "Struggling against..."): opening to the
# wing catch only, ONE render at a time. Same take (no new credits).
cd "$(dirname "$0")/../../.."
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
Z=tactical/episodes/zone212v4; B=$Z/build
for m in B C; do
  END=$(python3 -c "import json;e=json.load(open('$B/props-$m.json'))['episode'];print(int(round(e['shots'][1]['at']*30))+15)")
  npx remotion render src/index.ts Tactical3DV2 $B/hook-$m.mp4 --props=$B/props-$m.json --frames=0-$END --muted --gl=swangle \
    --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=18 > $B/render-hook-$m.log 2>&1
  D=$(python3 -c "print(($END+1)/30)")
  ffmpeg -v error -y -i $B/hook-$m.mp4 -i public/zone212v4/mix-$m.wav -map 0:v -map 1:a -c:v copy -af "afade=t=out:st=$(python3 -c "print($D-0.4)"):d=0.4" \
    -c:a aac -b:a 256k -t $D $B/e2a-212-v4-hook-$m-preview.mp4
  echo "hook $m exit $?"
done
