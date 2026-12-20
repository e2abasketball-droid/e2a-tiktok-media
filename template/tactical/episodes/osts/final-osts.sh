#!/usr/bin/env bash
# ONE SCREEN. TWO WAYS TO SCORE. V001 final: plates concat -> bundle public -> E2ACinematic (master, clean, trial) -> mux
# H.264 20 Mbps + AAC 48 kHz 320k. Trial (owner rule 20 Dec: much more different): own edit (cold open, alt hook, hard cuts,
# titles low / subs high, typo C), own mix (music B, offset 1.8), plus 6 % punch-in, grade and vignette at encode.
#   bash tactical/episodes/osts/final-osts.sh   (after _render-osts.sh plates into /tmp/os/pl and the two audio mixes)
set -euo pipefail
H=$(cd "$(dirname "$0")" && pwd); W=/tmp/os
P=$H/../../../public/osts   # plates voice placeholder (not committed)
[[ -s $P/silence.wav ]] || ffmpeg -v error -y -f lavfi -i anullsrc=r=48000:cl=stereo -t 25 $P/silence.wav
[[ -s $W/plates.mp4 ]] || ffmpeg -v error -y -f concat -safe 0 -i $W/pl/list.txt -c copy $W/plates.mp4
mkdir -p $W/bundle/public/osts && cp $W/plates.mp4 $W/bundle/public/osts/plates.mp4
python3 $H/osts_edit.py >/dev/null; OSTS_TRIAL=1 python3 $H/osts_edit.py >/dev/null
python3 $H/_gen-osts-cinematic.py --out $W/props-master.json >/dev/null
python3 $H/_gen-osts-cinematic.py --out $W/props-nosubs.json --nosubs >/dev/null
OSTS_TRIAL=1 python3 $H/_gen-osts-cinematic.py --out $W/props-trial.json >/dev/null
for v in master nosubs trial; do
  [[ -s $W/cine-$v.mp4 ]] && continue
  n=$(python3 -c "import json;print(round(json.load(open('$W/props-$v.json'))['duration']*30)-1)")
  COMP=E2ACinematic bash $H/_render-osts.sh $W/props-$v.json $W/cine-$v 0 $n 4
  ffmpeg -v error -y -f concat -safe 0 -i $W/cine-$v/list.txt -c copy $W/cine-$v.mp4
done
ENC="-c:v libx264 -preset slow -b:v 20M -maxrate 24M -bufsize 40M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -r 30 -c:a aac -b:a 320k -ar 48000 -ac 2 -movflags +faststart -shortest"
for v in master nosubs; do
  ffmpeg -v error -y -i $W/cine-$v.mp4 -i $W/audio/mix_master.wav -map 0:v -map 1:a $ENC $W/final-$v.mp4
done
ffmpeg -v error -y -i $W/cine-trial.mp4 -i $W/audio-trial/mix_trial.wav -map 0:v -map 1:a \
  -vf "scale=1146:2036,crop=1080:1920,eq=contrast=1.07:saturation=1.12:gamma=0.97,unsharp=5:5:0.5,vignette=PI/5" $ENC $W/final-trial.mp4
echo done
