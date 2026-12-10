#!/bin/bash
# EuroLeague vs NBA rim rule audio (run from template/). One Nathaniel take (never regenerated) -> voice.wav (gaps,
# _voice-rimrule.py); music bed cine-10 fitted to the key actions; ORIGINAL sfx (_sfx-rimrule.py) laid into the bed
# at the edit's cue times; voice-dynamics --preserve at -14 LUFS; -2 dBFS true-peak guard before AAC. No bounce sounds.
set -e
W=/tmp/rr/audio; mkdir -p $W
python3 tactical/episodes/_gen-rimrule.py --out $W/props.json > $W/meta.json
DUR=$(python3 -c "import json;print(json.load(open('$W/meta.json'))['duration'])")
EVS=$(python3 -c "import json;m=json.load(open('$W/meta.json'));e=m['events'];print(','.join(str(round(e[k],2)) for k in ['hook_freeze','rim_contact','el_touch','cylinder','bi_verdict']))")
END=$(python3 -c "import json;print(json.load(open('$W/meta.json'))['cuts']['end'])")
python3 scripts/tactical-music-bed.py --track ../music/cinematic/cine-10.mp3 ${MUSIC_OFFSET:+--offset $MUSIC_OFFSET} --voice public/rimrule/voice.wav --duration $DUR \
  --events $EVS --end-card $END --match public/rebound-iq-v2/music-A.mp3 --out public/rimrule/music.mp3 --report tactical/episodes/rimrule/music-report.json
python3 - $W $DUR <<'PY'
import json, subprocess, sys, numpy as np
W, DUR = sys.argv[1], float(sys.argv[2]); SR = 48000
def load(p):
    raw = subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2).copy()
bed = load('public/rimrule/music.mp3'); n = int(DUR*SR)
bed = np.pad(bed, ((0, max(0, n-len(bed))), (0, 0)))[:n]
K = 1.0   # sfx level relative to the cue volumes of the edit
for sh, t, name in json.load(open(f'{W}/meta.json'))['sfx']:
    vol = next(c['volume'] for s in json.load(open(f'{W}/props.json'))['episode']['shots'] for c in s.get('sfx', []) if c['name'] == 'rimrule/'+name and abs(round(t,3)-round(t,3))<1)
    x = load(f'public/sfx/rimrule/{name}.mp3') * vol * K
    i = int(t*SR); j = min(n, i+len(x)); bed[i:j] += x[:j-i]
raw = (np.clip(bed,-1,1)).astype(np.float32).tobytes()
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le','public/rimrule/bed-sfx.wav'],input=raw,check=True)
PY
python3 scripts/voice-dynamics.py --voice public/rimrule/voice.wav --words tactical/episodes/rimrule/words.json \
  --curve tactical/episodes/rimrule/curve.json --out public/rimrule/voice.dyn.wav --preserve \
  --music public/rimrule/bed-sfx.wav --mix-out public/rimrule/mix.wav --mix-lufs -14 --duration $DUR \
  --report tactical/episodes/rimrule/voice-dynamics.json
ffmpeg -v error -y -i public/rimrule/mix.wav -af "alimiter=limit=-2.0dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le public/rimrule/mix.final.wav
echo "AUDIO $DUR"
