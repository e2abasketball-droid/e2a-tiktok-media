#!/usr/bin/env bash
# SPAIN PnR FILM BREAKDOWN final assembly: plates concat -> real plates -> cinematic props (A hybrid / B original / clean 3D)
# -> render -> mux the voice-first mix -> loudness.  Needs /tmp/sp/pl/list.txt (_render-spainhybrid.sh), /tmp/sp/mix_master.wav,
# the owner clip at /tmp/sp/src/real.mp4 (NEVER in git).   bash tactical/episodes/spainhybrid/final.sh [A B clean]
set -euo pipefail
R=/home/user/e2a-tiktok-media/template; X=/tmp/sp; cd $R
EP=tactical/episodes/spainhybrid
VERS=${*:-A B clean}
[[ -s $X/plates.mp4 ]] || ffmpeg -v error -y -f concat -safe 0 -i $X/pl/list.txt -c copy $X/plates.mp4
mkdir -p $R/public/spainhybrid/real $X/bundle/public/spainhybrid/real $X/out
cp $X/plates.mp4 $R/public/spainhybrid/plates.mp4; cp $X/plates.mp4 $X/bundle/public/spainhybrid/plates.mp4
if [[ ! -s $X/real/reveal.mp4 ]]; then
  python3 $EP/_gen-spainhybrid-real.py --clip $X/src/real.mp4 --plates $X/plates.mp4 --meta $X/plates-meta.json \
    --bc $X/fit/broadcast-fit.json --out $X/real-spec.json --dir $X/real
  python3 ../tools/film_breakdown/fbk_real.py $X/real-spec.json --only reveal
fi
cp $X/real/*.mp4 $R/public/spainhybrid/real/; cp $X/real/*.mp4 $X/bundle/public/spainhybrid/real/
cp $R/public/spainhybrid/*.mp3 $R/public/spainhybrid/*.wav $X/bundle/public/spainhybrid/ 2>/dev/null || true
for V in $VERS; do
  python3 $EP/_gen-spainhybrid-cinematic.py --version $V --out $X/props-$V.json
  N=$(python3 -c "import json;print(round(json.load(open('$X/props-$V.json'))['duration']*30)-1)")
  BUNDLE=$X/bundle COMP=E2ACinematic bash $EP/_render-spainhybrid.sh $X/props-$V.json $X/cin-$V 0 $N 4
  ffmpeg -v error -y -f concat -safe 0 -i $X/cin-$V/list.txt -c copy $X/vid-$V.mp4
  ffmpeg -v error -y -i $X/vid-$V.mp4 -i $X/mix_master.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p \
    -r 30 -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart $X/out/$V.mp4
  ffmpeg -nostats -i $X/out/$V.mp4 -map 0:a -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak|LRA):" > $X/out/loud_$V.txt || true
done
echo FINAL_DONE
