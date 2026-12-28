#!/usr/bin/env bash
# ZONE OVERLOAD V001 final: plates concat -> bundle public -> E2ACinematic (master A, clean A, hook B, hook C, trial) -> mux
# H.264 20 Mbps CFR 30 + AAC 48 kHz 320k. Order:
#   python3 plays_zo.py && python3 ../../../../tools/zo_validate.py
#   ZO_HOOK=A python3 zo_edit.py ; python3 _gen-zo-plates.py --out /tmp/zo/plates.json --meta-out /tmp/zo/plates-meta.json
#   BUNDLE=/tmp/zo/bundle COMP=Tactical3D bash ../lastman/_render-lm.sh /tmp/zo/plates.json /tmp/zo/pl 0 1157 4
#   audio per hook: _make-zo-audio-spec.py + e2a_voice_first_mixer.py (mix B = music -8 dB) + e2a_sound_events.py render/mix
#     -> /tmp/zo/audio{,-B,-C,-trial}/mix_master.wav   (trial: --trial, cine-09, voice + music only)
#   bash final-zo.sh
set -euo pipefail
# GOTCHA: the plates bundle needs public/zo/silence.wav (not committed, 5.5 MB): generate it before bundling
#   ffmpeg -f lavfi -i anullsrc=r=48000:cl=stereo -t 60 template/public/zo/silence.wav
H=$(cd "$(dirname "$0")" && pwd); W=/tmp/zo; B=${BUNDLE:-/tmp/zo/bundle}
[[ -s $W/plates.mp4 ]] || ffmpeg -v error -y -f concat -safe 0 -i $W/pl/list.txt -c copy $W/plates.mp4
mkdir -p $B/public/zo && cp $W/plates.mp4 $B/public/zo/plates.mp4
for h in A B C; do ZO_HOOK=$h python3 $H/zo_edit.py >/dev/null; done
ZO_HOOK=A python3 $H/_gen-zo-cinematic.py --out $W/props-master.json >/dev/null
ZO_HOOK=A python3 $H/_gen-zo-cinematic.py --out $W/props-clean.json --nosubs >/dev/null
ZO_HOOK=B python3 $H/_gen-zo-cinematic.py --out $W/props-hookB.json >/dev/null
ZO_HOOK=C python3 $H/_gen-zo-cinematic.py --out $W/props-hookC.json >/dev/null
ZO_HOOK=B python3 $H/_gen-zo-cinematic.py --out $W/props-trial.json --trial >/dev/null
declare -A AU=([master]=audio [clean]=audio [hookB]=audio-B [hookC]=audio-C [trial]=audio-trial)
for v in ${VARIANTS:-master clean hookB hookC trial}; do
  if [[ ! -s $W/cine-$v.mp4 ]]; then
    n=$(python3 -c "import json;print(round(json.load(open('$W/props-$v.json'))['duration']*30)-1)")
    BUNDLE=$B COMP=E2ACinematic bash $H/../lastman/_render-lm.sh $W/props-$v.json $W/cine-$v 0 $n 4
    ffmpeg -v error -y -f concat -safe 0 -i $W/cine-$v/list.txt -c copy $W/cine-$v.mp4
  fi
  ENC="-c:v libx264 -preset slow -b:v 20M -maxrate 24M -bufsize 40M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -r 30 -fps_mode cfr -c:a aac -b:a 320k -ar 48000 -ac 2 -movflags +faststart -shortest"
  ffmpeg -v error -y -i $W/cine-$v.mp4 -i $W/${AU[$v]}/mix_master.wav -map 0:v -map 1:a $ENC $W/final-$v.mp4
done
echo done
