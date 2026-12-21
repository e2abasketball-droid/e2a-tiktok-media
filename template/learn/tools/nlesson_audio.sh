#!/bin/bash
# E2A Learn new lessons (V005) audio chain (from template/), same chain as E2AL-015 V3 _audio.sh (branch co3t5b):
# voice fit (learn/tools/nlesson_voice.py: ONE take, pauses only inside measured silences, standard E2AL-001 outro),
# splice-edge gate, original E2A bed (../music/e2a_music.py, synthesised, --no-sfx: no squeak, swish or bounce), calm
# level well under the voice, voice-dynamics --preserve, mix at -14 LUFS integrated, 4x-oversampled limiter (TP <= -1 dBTP).
#   bash learn/tools/nlesson_audio.sh learn/episodes/E2AL-N01 n01 [track]
set -e
EP=$1; K=$2; TRACK=${3:-hiphop_a}
PUB=${PUBLIC_DIR:-/home/user/e2a-tiktok-media/template/public}
OUT=$PUB/v005-lessons/$K; W=/tmp/v005les/$K; mkdir -p $W
python3 learn/tools/nlesson_voice.py $EP
python3 learn/tools/splice_edge_audit.py $OUT/voice.wav --words $EP/fit.words.json | tail -1
python3 $EP/_gen.py --voice v005-lessons/$K/voice.wav --out $W/props-v.json --meta $W/meta.json > /dev/null
DUR=$(python3 -c "import json;print(json.load(open('$W/meta.json'))['duration'])")
CH1=$(python3 -c "import json;m=json.load(open('$W/meta.json'));print(m['chapters'][1]['start'])")
PAY=$(python3 -c "import json;m=json.load(open('$W/meta.json'));print(m['chapters'][-3]['start'])")
# curve: flat (0 dB) per line, phrase B, from the script + the outro line
python3 - $EP <<'PY'
import json, sys
ep = sys.argv[1]
lines = json.load(open(ep + '/script.json'))['lines']
c = {'lines': [[t, 0.0, 'B'] for _, t in lines] + [['E2A Learn. More than a game.', 0.0, 'B']]}
json.dump(c, open(ep + '/curve.json', 'w'), indent=1)
PY
python3 -c "import json;w=json.load(open('$EP/fit.words.json'));w[-1]['end']=round($DUR-2.3,3);json.dump(w,open('$W/music-words.json','w'))"
E2A_MIX_OVERRIDE='{"silenceBeforePayoff": 0}' python3 ../music/e2a_music.py --words $W/music-words.json --story tactical --track $TRACK \
  --out $OUT/music.mp3 --duration $DUR --drop-at $CH1 --payoff-at $PAY --history "" --no-duck \
  --no-sfx --soft-edges --mix-json $W/music-mix.json > /dev/null
python3 scripts/voice-dynamics.py --voice $OUT/voice.wav --words $EP/fit.words.json \
  --curve $EP/curve.json --out $OUT/voice.mix.wav --preserve --music-gain ${E2AL_MUSIC_DB:-2.0} \
  --music $OUT/music.mp3 --mix-out $OUT/mix.wav --mix-lufs -14 --duration $DUR \
  --report $EP/voice-dynamics.json > /dev/null
ffmpeg -v error -y -i $OUT/mix.wav -af "volume=1.4dB,aresample=192000,alimiter=limit=-2.3dB:level=disabled:attack=1:release=80:asc=1,aresample=48000" -c:a pcm_s24le $OUT/mix.final.wav
ffmpeg -hide_banner -i $OUT/mix.final.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
echo "AUDIO $DUR"
