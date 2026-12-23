#!/usr/bin/env bash
# THE X-OUT V2 final assembly: plates concat -> cinematic props -> render -> mux chosen mix -> loudness + flicker QC
#   MIX=C bash tactical/episodes/xout/v2/final2.sh
set -euo pipefail
R=/home/user/e2a-tiktok-media/template; X=/tmp/xo2; cd $R
EP=tactical/episodes/xout; MIX=${MIX:-C}
if [[ ! -s $X/plates.mp4 ]]; then
  ffmpeg -v error -y -f concat -safe 0 -i $X/pl/list.txt -c copy $X/plates.mp4
fi
cp $X/plates.mp4 $R/public/xout/plates-v2.mp4; cp $X/plates.mp4 $X/bundle/public/xout/plates-v2.mp4
python3 $EP/v2/_gen-xout2-cinematic.py --out $X/props.json --meta $X/plates-meta.json --plates xout/plates-v2.mp4
BUNDLE=$X/bundle COMP=E2ACinematic bash $EP/_render-xout.sh $X/props.json $X/cin 0 1310 4
ffmpeg -v error -y -f concat -safe 0 -i $X/cin/list.txt -c copy $X/vid.mp4
mkdir -p $X/out
ffmpeg -v error -y -i $X/vid.mp4 -i $X/audio/mix_$MIX.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p \
  -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart $X/out/master.mp4
ffmpeg -nostats -i $X/out/master.mp4 -map 0:a -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak|LRA):" > $X/out/loud_master.txt || true
python3 scripts/qc-floor-flicker.py --spans $X/spans.json --out $X/out/qc_flicker.json master=$X/out/master.mp4 || true
echo FINAL_DONE
