#!/bin/bash
# EuroLeague new fouls V02 audio (same take, same bed track, same sfx set re-timed to the V02 edit; V01 files untouched) (run from template/). One Nathaniel take (never regenerated) -> voice.wav (gaps,
# _voice-newfouls.py); E2A-owned music bed cine-09 fitted to the key actions; ORIGINAL sfx (_sfx-newfouls.py) laid
# into the bed at the edit's cue times; a short music dip (-6 dB) under the flagrant contact; voice-dynamics --preserve
# at -14 LUFS; true-peak guard before AAC. No bounce / dribble sounds.
set -e
W=/tmp/nf2/audio; mkdir -p $W
python3 tactical/episodes/_gen-newfouls-v2.py --out $W/props.json > $W/meta.json
DUR=$(python3 -c "import json;print(json.load(open('$W/meta.json'))['duration'])")
EVS=$(python3 -c "import json;m=json.load(open('$W/meta.json'));e=m['events'];print(','.join(str(round(e[k],2)) for k in ['hook_freeze','dis_contact','fla_contact','fla_freeze','cmp_contact','dq']))")
END=$(python3 -c "import json;print(json.load(open('$W/meta.json'))['cuts']['end'])")
python3 scripts/tactical-music-bed.py --track ../music/cinematic/cine-09.mp3 ${MUSIC_OFFSET:+--offset $MUSIC_OFFSET} --voice public/newfouls/voice.wav --duration $DUR \
  --events $EVS --end-card $END --match ${MATCH:-/tmp/nf/ref-bed.wav} --out public/newfouls2/music.mp3 --report tactical/episodes/newfouls2/music-report.json
python3 - $W $DUR <<'PY'
import json, subprocess, sys, numpy as np
W, DUR = sys.argv[1], float(sys.argv[2]); SR = 48000
def load(p):
    raw = subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2).copy()
meta = json.load(open(f'{W}/meta.json'))
bed = load('public/newfouls2/music.mp3'); n = int(DUR*SR)
bed = np.pad(bed, ((0, max(0, n-len(bed))), (0, 0)))[:n]
# music dip under the flagrant contact (-6 dB, 60 ms in, 400 ms out)
a, b = meta['dip']; t = np.arange(n) / SR
g = 1 - 0.5 * np.clip(np.minimum((t - a) / 0.06, (b - t) / 0.4), 0, 1)
bed *= g[:, None]
for tt, name, vol in meta['sfx']:
    x = load(f'public/sfx/newfouls/{name}.mp3') * vol
    i = int(tt*SR); j = min(n, i+len(x)); bed[i:j] += x[:j-i]
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le','public/newfouls2/bed-sfx.wav'],input=np.clip(bed,-1,1).astype(np.float32).tobytes(),check=True)
PY
python3 scripts/voice-dynamics.py --voice public/newfouls/voice.wav --words tactical/episodes/newfouls/words.json \
  --curve tactical/episodes/newfouls/curve.json --out public/newfouls2/voice.dyn.wav --preserve \
  --music public/newfouls2/bed-sfx.wav --mix-out public/newfouls2/mix.wav --mix-lufs -14 --duration $DUR \
  --report tactical/episodes/newfouls2/voice-dynamics.json
ffmpeg -v error -y -i public/newfouls2/mix.wav -af "alimiter=limit=-2.0dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le public/newfouls2/mix.final.wav
echo "AUDIO $DUR"
