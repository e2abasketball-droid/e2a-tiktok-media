#!/usr/bin/env bash
# MIAMI ACTION final assembly: plates concat -> cinematic props (master + trial) -> render -> mux mixes -> loudness QC
#   bash tactical/episodes/miami/final.sh            (needs /tmp/mia/pl/list.txt from _render-miami.sh, /tmp/mia/mix_{master,trial}.wav)
set -euo pipefail
R=/home/user/e2a-tiktok-media/template; X=/tmp/mia; cd $R
EP=tactical/episodes/miami
if [[ ! -s $X/plates.mp4 ]]; then
  ffmpeg -v error -y -f concat -safe 0 -i $X/pl/list.txt -c copy $X/plates.mp4
fi
mkdir -p $R/public/miami $X/bundle/public/miami $X/out
cp $X/plates.mp4 $R/public/miami/plates.mp4; cp $X/plates.mp4 $X/bundle/public/miami/plates.mp4
for V in master trial; do
  T=""; [[ $V == trial ]] && T=--trial
  python3 $EP/_gen-miami-cinematic.py --out $X/props-$V.json --meta $X/plates-meta.json --plates miami/plates.mp4 $T
  N=$(python3 -c "import json;print(round(json.load(open('$X/props-$V.json'))['duration']*30)-1)")
  BUNDLE=$X/bundle COMP=E2ACinematic bash $EP/_render-miami.sh $X/props-$V.json $X/cin-$V 0 $N 4
  ffmpeg -v error -y -f concat -safe 0 -i $X/cin-$V/list.txt -c copy $X/vid-$V.mp4
  ffmpeg -v error -y -i $X/vid-$V.mp4 -i $X/mix_$V.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p \
    -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart $X/out/$V.mp4
  ffmpeg -nostats -i $X/out/$V.mp4 -map 0:a -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak|LRA):" > $X/out/loud_$V.txt || true
done
echo FINAL_DONE
