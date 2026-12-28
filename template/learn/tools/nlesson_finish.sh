#!/bin/bash
# E2A Learn new lessons (V005): QC + delivery files for a finished master (from template/).
#   bash learn/tools/nlesson_finish.sh learn/episodes/E2AL-N01 n01 OUTDIR BASENAME
# Writes OUTDIR/BASENAME.mp4 (copy of the master), .srt, qc/ (probe, loudness, black/freeze/silence, contact sheet,
# flicker on frozen spans, learn_qa on the props, audio identity, voice tail check), sha256.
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
# MASTER PROMPT v2 PHASE 5/7 gate on the final props + mix (report RULES_REPORT.md; BLOCKED = not approvable)
python3 ../tools/learn_rules/gate.py episode $EP --audio --loudness --out $Q > $Q/rules_gate.txt 2>&1 || true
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
PY
# tail check (lag-searched correlation) + streaming flicker (scripts/qc-floor-flicker.py holds all frames in RAM: OOM at 1080p)
nice python3 learn/tools/nlesson_qc2.py $EP $V $A $Q
( cd $OUT && sha256sum $BN.mp4 $BN.srt > $BN.sha256 )
grep -E "I:|Peak:" $Q/loudness.txt; tail -1 $Q/learn_qa.md; tail -2 $Q/rules_gate.txt | head -1
echo FINISH $V
