#!/usr/bin/env bash
# THE X-OUT final assembly: plates concat -> cinematic props (public/trial) -> render -> mux -> trial variant -> QC
set -euo pipefail
R=/home/user/e2a-tiktok-media/template; X=/tmp/xo; cd $R
EP=tactical/episodes/xout
if [[ ! -s $X/plates.mp4 ]]; then
  ffmpeg -v error -y -f concat -safe 0 -i $X/pl/list.txt -c copy $X/plates.mp4
fi
cp $X/plates.mp4 $R/public/xout/plates.mp4; cp $X/plates.mp4 $X/bundle/public/xout/plates.mp4
for M in public trial; do
  python3 $EP/_gen-xout-cinematic.py --out $X/props_$M.json --mode $M --meta $X/plates-meta.json --plates xout/plates.mp4
  COMP=E2ACinematic bash $EP/_render-xout.sh $X/props_$M.json $X/cin_$M 0 1769 4
  ffmpeg -v error -y -f concat -safe 0 -i $X/cin_$M/list.txt -c copy $X/vid_$M.mp4
done
mkdir -p $X/out
ffmpeg -v error -y -i $X/vid_public.mp4 -i $X/audio/mix_A.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p \
  -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart $X/out/main.mp4
ffmpeg -v error -y -i $X/vid_trial.mp4 -i $X/audio/mix_B.wav -map 0:v -map 1:a -c:v copy -c:a pcm_s16le -shortest $X/out/trial_pre.mov
bash scripts/trial-variant.sh $X/out/trial_pre.mov $X/out/trial.mp4 | tee $X/out/trial_ssim.txt
for f in main trial; do
  ffmpeg -nostats -i $X/out/$f.mp4 -map 0:a -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak|LRA):" > $X/out/loud_$f.txt || true
done
python3 scripts/qc-floor-flicker.py --spans $X/spans.json --out $X/out/qc_flicker.json main=$X/out/main.mp4 trial=$X/out/trial.mp4 || true
echo FINAL_DONE
