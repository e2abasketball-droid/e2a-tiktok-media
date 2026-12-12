#!/bin/bash
# BOX SCREEN THE SCREENER master QC (run from template/): v3/trial/_qc-bsts-v3-trial.sh -> /tmp/bsts3/qc-trial/
# black frames, floor flicker (spans from the edit), loudness/TP, master audio = mix (narration validator render stage),
# processed-voice narration check. The final-10-s STT test is run separately (Scribe on the extracted master audio).
set -e
v=trial; M=/tmp/bsts3/trial/out/E2A_Box_Screen_The_Screener_V3_TRIAL_9x16.mp4; Q=/tmp/bsts3/qc-trial; mkdir -p $Q; V=tactical/episodes/bsts/v3/trial
python3 - "$v" "$Q" <<'PY'
import json, sys
v, Q = sys.argv[1], sys.argv[2]
ep = json.load(open(f'/tmp/bsts3/trial/out/props.json'))['episode']
shots, frozen, cuts = [], [], []
for s in ep['shots']:
    d = s['remap'][-1][0]; a = s['at']; shots.append([s['id'], round(a, 3), round(a + d, 3)]); cuts.append(round(a, 3))
    for (t0, p0), (t1, p1) in zip(s['remap'], s['remap'][1:]):
        if abs(p1 - p0) < 1e-6:
            frozen.append([round(a + t0, 3), round(a + t1, 3)])
json.dump({'fps': 30, 'frozen': frozen, 'shots': shots, 'cuts': cuts[1:], 'exclude': []}, open(f'{Q}/spans.json', 'w'))
PY
echo "== black"; ffmpeg -nostats -i $M -vf blackdetect=d=0.1:pix_th=0.08 -an -f null - 2>&1 | grep -c black_start || true
echo "== flicker"; python3 scripts/qc-floor-flicker.py --spans $Q/spans.json --out $Q/flicker.json bsts=$M 2>&1 | tail -3
echo "== loudness"; ffmpeg -nostats -i $M -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:|LRA:" | tail -3
ffmpeg -v error -y -i $M -vn -ac 1 -ar 48000 $Q/master.wav
echo "== master = mix / narration (render stage)"
python3 ../tools/e2a_narration_validator.py --audio public/bsts/v3/$v/voice.proc.wav --words $V/bsts-v3-trial.words.json --stage render \
  --mix public/bsts/v3/$v/mix.final.wav --render $M --json $Q/narration-render.json 2>&1 | tail -2
ffprobe -v error -show_entries stream=width,height,r_frame_rate,duration -of csv=p=0 $M
