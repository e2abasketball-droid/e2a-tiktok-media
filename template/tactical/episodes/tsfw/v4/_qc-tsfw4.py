#!/usr/bin/env python3
"""QC of a rendered Two Screens master (V00-V03): python3 tactical/episodes/tsfw/v4/_qc-tsfw4.py props.json master.mp4 outdir
spans from the props (shots, cuts, freezes) -> qc-floor-flicker; qc-video; loudness; black frames; contact sheet (1 frame/s)
and a first-3-seconds strip (0.0/0.5/1.0/1.5/2.0/2.5/3.0 s)."""
import json, os, subprocess, sys
props, mp4, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
ep = json.load(open(props))['episode']
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp4], capture_output=True, text=True).stdout)
shots, cuts, frozen = [], [], []
for i, s in enumerate(ep['shots']):
    end = ep['shots'][i + 1]['at'] if i + 1 < len(ep['shots']) else dur
    shots.append([s['id'], s['at'], round(end, 3)])
    if i:
        cuts.append(s['at'])
    for it in s['screen']:
        if it['type'] == 'freeze':
            frozen.append([round(s['at'] + it['from'] + 0.1, 3), round(min(end, s['at'] + it['to']) - 0.05, 3)])
spans = {'fps': 30, 'frozen': [f for f in frozen if f[1] > f[0]], 'shots': shots, 'cuts': cuts, 'exclude': []}
json.dump(spans, open(f'{out}/spans.json', 'w'))
r = {}
p = subprocess.run(['python3', 'scripts/qc-floor-flicker.py', '--spans', f'{out}/spans.json', '--out', f'{out}/flicker.json', f'M={mp4}'], capture_output=True, text=True)
r['flicker'] = (p.stdout + p.stderr).strip().splitlines()[-3:]
qe = f'{out}/ep.json'
json.dump(ep, open(qe, 'w'))
json.dump(ep['words'], open(f"{out}/{ep['id']}.words.json", 'w'))
p = subprocess.run(['python3', 'scripts/qc-video.py', qe, mp4, '--out', f'{out}/qc-video.json'], capture_output=True, text=True)
r['qc_video'] = (p.stdout + p.stderr).strip().splitlines()[-6:]
p = subprocess.run(['ffmpeg', '-nostats', '-i', mp4, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True)
r['loudness'] = [l.strip() for l in p.stderr.splitlines() if l.strip().startswith(('I:', 'Peak:', 'LRA:'))][-3:]
p = subprocess.run(['ffmpeg', '-i', mp4, '-vf', 'blackdetect=d=0.05:pix_th=0.06', '-an', '-f', 'null', '-'], capture_output=True, text=True)
r['black'] = [l for l in p.stderr.splitlines() if 'black_start' in l]
r['duration'] = dur
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp4, '-vf', 'fps=1,scale=216:-1,tile=8x5', '-frames:v', '1', f'{out}/contact.jpg'])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp4, '-t', '3.05', '-vf', 'fps=2,scale=270:-1,tile=7x1', '-frames:v', '1', f'{out}/first3s.jpg'])
json.dump(r, open(f'{out}/qc-summary.json', 'w'), indent=1)
print(json.dumps(r, indent=1))
