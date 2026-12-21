#!/bin/bash
# E2A Learn new lessons (V005): QC + delivery files for a finished master (from template/).
#   bash learn/tools/nlesson_finish.sh learn/episodes/E2AL-N01 n01 OUTDIR BASENAME
# Writes OUTDIR/BASENAME.mp4 (copy of the master), .srt, qc/ (probe, loudness, black/freeze/silence, contact sheet,
# floor flicker on frozen spans, learn_qa on the props, audio identity, voice tail check), sha256.
set -e
EP=$1; K=$2; OUT=$3; BN=$4
PUB=${PUBLIC_DIR:-/home/user/e2a-tiktok-media/template/public}
M=/tmp/v005les/render-$K/master.mp4; A=$PUB/v005-lessons/$K/mix.final.wav
Q=$OUT/qc; mkdir -p $Q
cp $M $OUT/$BN.mp4; V=$OUT/$BN.mp4
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate,nb_frames,duration -of json $V > $Q/probe.json
ffmpeg -hide_banner -i $V -af ebur128=peak=true -f null - 2>&1 | grep -A16 Summary > $Q/loudness.txt
ffmpeg -hide_banner -i $V -vf blackdetect=d=0.2:pix_th=0.08 -an -f null - 2>&1 | grep blackdetect > $Q/blackdetect.txt || true
ffmpeg -hide_banner -i $V -vf freezedetect=n=0.001:d=6 -an -f null - 2>&1 | grep freeze > $Q/freezedetect.txt || true
ffmpeg -hide_banner -i $V -af silencedetect=n=-45dB:d=1.5 -vn -f null - 2>&1 | grep silence_ > $Q/silencedetect.txt || true
ffmpeg -v error -y -i $V -vf "fps=1/6,scale=480:-1,tile=6x8:padding=4" -frames:v 1 $Q/contact_sheet.jpg
python3 learn/tools/srt.py $EP/fit.words.json $OUT/$BN.srt --max-dur 6.0
python3 learn/tools/learn_qa.py $EP/props.json > $Q/learn_qa.md 2>&1 || true
python3 learn/tools/lane3s_audit.py $EP/props.json > $Q/lane3s.txt 2>&1 || true
python3 - "$EP" "$V" "$A" "$Q" <<'PY'
import json, subprocess, sys
import numpy as np
ep, v, a, q = sys.argv[1:]
p = json.load(open(f'{ep}/props.json'))['episode']
shots, frozen, cuts = [], [], []
sh = p['shots']
for i, s in enumerate(sh):
    t1 = sh[i + 1]['at'] if i + 1 < len(sh) else s['at'] + s['remap'][-1][0]
    shots.append([s['id'], round(s['at'], 3), round(t1, 3)]); cuts.append(round(s['at'], 3))
    r = s['remap']
    for (x0, y0), (x1, y1) in zip(r, r[1:]):
        if abs(y1 - y0) < 1e-3 and x1 - x0 >= 0.5:
            frozen.append([round(s['at'] + x0 + 0.1, 3), round(min(s['at'] + x1 - 0.1, t1 - 0.1), 3)])
json.dump({'fps': 30, 'frozen': frozen, 'shots': shots, 'cuts': cuts[1:], 'exclude': []}, open(f'{q}/spans.json', 'w'))
# voice tail check: the master's last 10 s audio against the committed final mix (correlation after AAC)
def pcm(f, ss=None):
    cmd = ['ffmpeg', '-v', 'error'] + (['-sseof', str(ss)] if ss else []) + ['-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)
x, y = pcm(v, -10), pcm(a, -10)
n = min(len(x), len(y)); x, y = x[-n:], y[-n:]
c = float(np.dot(x, y) / (np.linalg.norm(x) * np.linalg.norm(y) + 1e-9))
dur_v = float(json.load(open(f'{q}/probe.json'))['format']['duration'])
w = json.load(open(f'{ep}/fit.words.json'))
last = [t['text'] for t in w if t['start'] >= dur_v - 10]
r = {'master_last10s_vs_final_mix_corr': round(c, 4), 'words_in_last_10s_from_scribe_fit': ' '.join(last),
     'note': 'STT of the rendered master itself not run (no upload path without a public URL); the words come from '
             'real Scribe STT of the take, the correlation proves the master tail is that mix'}
json.dump(r, open(f'{q}/tail_check.json', 'w'), indent=1); print('tail corr', r['master_last10s_vs_final_mix_corr'], '|', r['words_in_last_10s_from_scribe_fit'])
PY
nice python3 scripts/qc-floor-flicker.py --spans $Q/spans.json --out $Q/floor_flicker.json $K=$V > $Q/floor_flicker.txt 2>&1 || echo "flicker tool failed (see $Q/floor_flicker.txt)"
( cd $OUT && sha256sum $BN.mp4 $BN.srt > $BN.sha256 )
grep -E "I:|Peak:" $Q/loudness.txt; tail -1 $Q/learn_qa.md; head -3 $Q/floor_flicker.txt
echo FINISH $V
