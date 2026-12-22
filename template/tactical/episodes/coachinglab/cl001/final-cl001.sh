#!/usr/bin/env bash
# E2A COACHING LAB 001 final: plates concat -> bundle public -> E2ACinematic (master, clean) -> mux H.264 20 Mbps CFR 30 + AAC 48 kHz 320k.
# Order (from template/):
#   ffmpeg -f lavfi -i anullsrc=r=48000:cl=stereo -t 90 public/cl/silence.wav   (not committed)
#   python3 tactical/episodes/coachinglab/cl001/plays_cl001.py && python3 ../tools/cl001_validate.py
#   python3 tactical/episodes/coachinglab/cl001/cl_edit.py
#   python3 tactical/episodes/coachinglab/cl001/_gen-cl-plates.py --out /tmp/cl/plates.json --meta-out /tmp/cl/plates-meta.json
#   npx remotion bundle src/index.ts --out-dir /tmp/cl/bundle
#   BUNDLE=/tmp/cl/bundle COMP=Tactical3D bash tactical/episodes/lastman/_render-lm.sh /tmp/cl/plates.json /tmp/cl/pl 0 1793 4
#   audio: _make-cl-audio-spec.py /tmp/cl/audio/spec.json /tmp/cl/audio/events.json ; (repo root) tools/audio/e2a_voice_first_mixer.py
#     /tmp/cl/audio/spec.json --out /tmp/cl/audio --variants A:-6,B:-8,C:-10 ; e2a_sound_events.py render events.json --out sfx ;
#     e2a_sound_events.py mix --voice 01_VOICEOVER.wav --music 02_USER_MUSIC_B.wav --sfx sfx/sfx_sum.wav --out mix_master.wav ;
#     e2a_audio_gate.py PASS
#   bash tactical/episodes/coachinglab/cl001/final-cl001.sh
set -euo pipefail
H=$(cd "$(dirname "$0")" && pwd); W=/tmp/cl; O=${OUT:-/tmp/cl/v1}; B=${BUNDLE:-/tmp/cl/bundle}; mkdir -p $O
# V002/MASTER: PLATES=/tmp/cl/plates2.mp4 META=/tmp/cl/plates2-meta.json (V001 plates with the fixed shots re-rendered, see QC.md)
PL=${PLATES:-$W/plates.mp4}; MT=${META:-$W/plates-meta.json}
[[ -s $PL ]] || ffmpeg -v error -y -f concat -safe 0 -i $W/pl/list.txt -c copy $PL
mkdir -p $B/public/cl && cp $PL $B/public/cl/plates.mp4
python3 $H/cl_edit.py >/dev/null
python3 $H/_gen-cl-cinematic.py --meta $MT --plates cl/plates.mp4 --out $O/props-master.json >/dev/null
python3 $H/_gen-cl-cinematic.py --meta $MT --plates cl/plates.mp4 --out $O/props-clean.json --nosubs >/dev/null
for v in ${VARIANTS:-master clean}; do
  if [[ ! -s $O/cine-$v.mp4 ]]; then
    n=$(python3 -c "import json;print(round(json.load(open('$O/props-$v.json'))['duration']*30)-1)")
    BUNDLE=$B COMP=E2ACinematic bash $H/../../lastman/_render-lm.sh $O/props-$v.json $O/cine-$v 0 $n 4
    ffmpeg -v error -y -f concat -safe 0 -i $O/cine-$v/list.txt -c copy $O/cine-$v.mp4
  fi
  ENC="-c:v libx264 -preset slow -b:v 20M -maxrate 24M -bufsize 40M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -r 30 -fps_mode cfr -c:a aac -b:a 320k -ar 48000 -ac 2 -movflags +faststart -shortest"
  ffmpeg -v error -y -i $O/cine-$v.mp4 -i $W/audio/mix_master.wav -map 0:v -map 1:a $ENC $O/final-$v.mp4
done
echo done
