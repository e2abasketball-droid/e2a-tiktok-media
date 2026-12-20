#!/usr/bin/env bash
# E2A MINDSET EP10 final assembly: plates concat -> cinematic props -> render -> mux voice-first mix B -> trial variant -> QC
#   MIX=B bash tactical/episodes/mindset10/final.sh
set -euo pipefail
R=$(cd "$(dirname "$0")/../../.." && pwd); X=/tmp/ep10; cd $R
EP=tactical/episodes/mindset10; MIX=${MIX:-B}
ffmpeg -v error -y -f concat -safe 0 -i $X/pl/list.txt -c copy $X/plates.mp4
cp $X/plates.mp4 $R/public/mindset10/plates.mp4; cp $X/plates.mp4 $X/bundle/public/mindset10/plates.mp4
python3 $EP/_gen-ep10-cinematic.py --out $X/props.json --meta $X/plates-meta.json --plates mindset10/plates.mp4
COMP=E2ACinematic bash $EP/_render-ep10.sh $X/props.json $X/cin 0 1775 ${CONC:-3}
ffmpeg -v error -y -f concat -safe 0 -i $X/cin/list.txt -c copy $X/vid.mp4
mkdir -p $X/out
ffmpeg -v error -y -i $X/vid.mp4 -i $X/audio/mix_$MIX.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p \
  -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart $X/out/master.mp4
ffmpeg -v error -y -i $X/vid.mp4 -i $X/audio/mix_$MIX.wav -map 0:v -map 1:a -c:v copy -c:a pcm_s16le -shortest $X/out/trial_pre.mov
bash scripts/trial-variant.sh $X/out/trial_pre.mov $X/out/trial.mp4 | tee $X/out/trial_ssim.txt || true
for f in master trial; do
  ffmpeg -nostats -i $X/out/$f.mp4 -map 0:a -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak|LRA):" > $X/out/loud_$f.txt || true
done
echo FINAL_DONE
