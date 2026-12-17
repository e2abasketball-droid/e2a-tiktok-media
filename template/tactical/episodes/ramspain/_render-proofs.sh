#!/bin/bash
# from template/: isolated proofs + the fixed-camera tactical proof (both reads, real speed). One render at a time.
set -e
HS=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
OUT=${OUT:-/tmp/rs/proofs}; mkdir -p $OUT
for n in RAM_Proof BackScreen_Proof SkipThree_Proof RollFinish_Proof HelpVsStay_A HelpVsStay_B; do
  npx remotion render src/index.ts AnimLabSq $OUT/E2A_RamSpain_$n.mp4 --props=/tmp/rs/props-$n.json --gl=swangle \
    --browser-executable=$HS --concurrency=4 --timeout=240000 --muted --crf=24 2>&1 | tail -1
done
ffmpeg -v error -y -i $OUT/E2A_RamSpain_HelpVsStay_A.mp4 -i $OUT/E2A_RamSpain_HelpVsStay_B.mp4 \
  -filter_complex "[0:v]scale=720:720[a];[1:v]scale=720:720[b];[a][b]hstack" -c:v libx264 -crf 22 -pix_fmt yuv420p $OUT/E2A_RamSpain_HelpVsStay_Proof.mp4
