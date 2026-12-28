#!/usr/bin/env bash
# ZONE OVERLOAD V002 (owner 21 Dec: X3 steps FORWARD to the ball, O1 vertical/shallower drive, music -4 dB; nothing else)
# Order:
#   python3 plays_zo.py && python3 ../../../../tools/zo_validate.py <plays>/zo-main.json <plays>/zo-stay.json
#   python3 _gen-zo-plates.py --out /tmp/zo/v2plates.json --meta-out /tmp/zo/v2meta.json
#   BUNDLE=/tmp/zo/bundle COMP=Tactical3D bash ../lastman/_render-lm.sh /tmp/zo/v2plates.json /tmp/zo/pl2 0 1157 4
#   audio: V001 stems untouched (same voice take, same SFX, same music edit/automation); music stem B -4 dB -> mix
#     /tmp/zo/audio2/mix_master.wav (e2a_sound_events.py mix) + e2a_audio_gate.py PASS
#   bash final-zo2.sh
set -euo pipefail
H=$(cd "$(dirname "$0")" && pwd); W=/tmp/zo; O=/tmp/zo/v2; B=${BUNDLE:-/tmp/zo/bundle}; mkdir -p $O
[[ -s $O/plates.mp4 ]] || ffmpeg -v error -y -f concat -safe 0 -i $W/pl2/list.txt -c copy $O/plates.mp4
mkdir -p $B/public/zo && cp $O/plates.mp4 $B/public/zo/plates-v2.mp4
ZO_HOOK=A python3 $H/zo_edit.py >/dev/null
ZO_HOOK=A python3 $H/_gen-zo-cinematic.py --meta $W/v2meta.json --plates zo/plates-v2.mp4 --out $O/props-master.json >/dev/null
ZO_HOOK=A python3 $H/_gen-zo-cinematic.py --meta $W/v2meta.json --plates zo/plates-v2.mp4 --out $O/props-clean.json --nosubs >/dev/null
for v in ${VARIANTS:-master clean}; do
  if [[ ! -s $O/cine-$v.mp4 ]]; then
    n=$(python3 -c "import json;print(round(json.load(open('$O/props-$v.json'))['duration']*30)-1)")
    BUNDLE=$B COMP=E2ACinematic bash $H/../lastman/_render-lm.sh $O/props-$v.json $O/cine-$v 0 $n 4
    ffmpeg -v error -y -f concat -safe 0 -i $O/cine-$v/list.txt -c copy $O/cine-$v.mp4
  fi
  ENC="-c:v libx264 -preset slow -b:v 20M -maxrate 24M -bufsize 40M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -r 30 -fps_mode cfr -c:a aac -b:a 320k -ar 48000 -ac 2 -movflags +faststart -shortest"
  ffmpeg -v error -y -i $O/cine-$v.mp4 -i $W/audio2/mix_master.wav -map 0:v -map 1:a $ENC $O/final-$v.mp4
done
echo done
