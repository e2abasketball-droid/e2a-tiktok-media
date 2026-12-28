#!/usr/bin/env bash
# THE POINT GUARD (EP01) final assembly: plates concat -> cinematic props (master / nosubs / trial) -> render -> mux -> loudness
#   bash tactical/episodes/pointguard/final.sh   (needs /tmp/pg/pl/list.txt, /tmp/pg/fixA.mp4, /tmp/pg/fixB.mp4, /tmp/pg/mix_{master,trial}.wav)
set -euo pipefail
R=/home/user/e2a-tiktok-media/template; X=/tmp/pg; cd $R
EP=tactical/episodes/pointguard; B=${BUNDLE:-$X/bundle2}
if [[ ! -s $X/plates.mp4 ]]; then
  ffmpeg -v error -y -f concat -safe 0 -i $X/pl/list.txt -c copy $X/plates.mp4
fi
mkdir -p $R/public/pg $B/public/pg $X/out
for f in plates fixA fixB; do cp $X/$f.mp4 $R/public/pg/$f.mp4; cp $X/$f.mp4 $B/public/pg/$f.mp4; done
for V in ${VERSIONS:-master nosubs trial}; do
  T=""; [[ $V == trial ]] && T=--trial; [[ $V == nosubs ]] && T=--nosubs
  python3 $EP/_gen-pg-cinematic.py --out $X/props-$V.json --meta $X/plates-meta.json --plates pg/plates.mp4 $T >/dev/null
  N=$(python3 -c "import json;print(round(json.load(open('$X/props-$V.json'))['duration']*30)-1)")
  BUNDLE=$B COMP=E2ACinematic bash $EP/_render-pg.sh $X/props-$V.json $X/cin-$V 0 $N 4
  ffmpeg -v error -y -f concat -safe 0 -i $X/cin-$V/list.txt -c copy $X/vid-$V.mp4
  A=$X/mix_master.wav; [[ $V == trial ]] && A=$X/mix_trial.wav
  ffmpeg -v error -y -i $X/vid-$V.mp4 -i $A -map 0:v -map 1:a -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p \
    -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart $X/out/$V.mp4
  ffmpeg -nostats -i $X/out/$V.mp4 -map 0:a -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak|LRA):" > $X/out/loud_$V.txt || true
done
echo FINAL_DONE
