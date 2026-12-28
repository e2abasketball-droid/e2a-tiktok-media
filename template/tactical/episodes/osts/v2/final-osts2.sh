#!/usr/bin/env bash
# ONE SCREEN. TWO WAYS TO SCORE. V002 final: plates concat -> bundle public -> E2ACinematic (master, clean) -> mux
# H.264 20 Mbps CFR 30 + AAC 48 kHz 320k. Order: osts2_edit.py, _gen-osts2-plates.py --look2, ../_render-osts.sh plates
# (BUNDLE=/tmp/os/bundle) into /tmp/os2/pl, _make-osts2-audio-spec.py + e2a_voice_first_mixer.py (A) + e2a_sound_events.py
# render/mix -> /tmp/os2/audio/mix_master.wav, then this script.
set -euo pipefail
H=$(cd "$(dirname "$0")" && pwd); W=/tmp/os2; B=${BUNDLE:-/tmp/os/bundle}
[[ -s $W/plates.mp4 ]] || ffmpeg -v error -y -f concat -safe 0 -i $W/pl/list.txt -c copy $W/plates.mp4
mkdir -p $B/public/osts2 && cp $W/plates.mp4 $B/public/osts2/plates.mp4
python3 $H/osts2_edit.py >/dev/null
python3 $H/_gen-osts2-cinematic.py --out $W/props-master.json >/dev/null
python3 $H/_gen-osts2-cinematic.py --out $W/props-clean.json --nosubs >/dev/null
for v in master clean; do
  [[ -s $W/cine-$v.mp4 ]] && continue
  n=$(python3 -c "import json;print(round(json.load(open('$W/props-$v.json'))['duration']*30)-1)")
  BUNDLE=$B COMP=E2ACinematic bash $H/../_render-osts.sh $W/props-$v.json $W/cine-$v 0 $n 4
  ffmpeg -v error -y -f concat -safe 0 -i $W/cine-$v/list.txt -c copy $W/cine-$v.mp4
done
ENC="-c:v libx264 -preset slow -b:v 20M -maxrate 24M -bufsize 40M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -r 30 -fps_mode cfr -c:a aac -b:a 320k -ar 48000 -ac 2 -movflags +faststart -shortest"
for v in master clean; do
  ffmpeg -v error -y -i $W/cine-$v.mp4 -i $W/audio/mix_master.wav -map 0:v -map 1:a $ENC $W/final-$v.mp4
done
echo done
