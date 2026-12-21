#!/usr/bin/env python3
"""E2A Learn new lessons (V005): memory-light QC on a 16:9 master (from template/).
  python3 learn/tools/nlesson_qc2.py EP_DIR MASTER.mp4 FINAL_MIX.wav QC_DIR
1. tail: the master's last 10 s of audio vs the final mix, best normalised correlation over a +-0.5 s lag search
   (AAC adds priming delay, so a zero-lag compare is meaningless), plus the Scribe-fit words in those 10 s.
2. flicker (streaming, 480x270 grey, one frame in memory at a time): bad frames (near-black / 5-row tiling) over the
   whole video and BLINKS inside frozen spans (frame differs from both neighbours while the neighbours agree), the
   same definitions as scripts/qc-floor-flicker.py (which holds every frame in RAM and was OOM-killed at 1080p 16:9).
"""
import json, subprocess, sys
import numpy as np

ep, v, a, q = sys.argv[1:5]


def pcm(f, sseof):
    cmd = ['ffmpeg', '-v', 'error', '-sseof', str(sseof), '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)


x, y = pcm(v, -10.5), pcm(a, -11.0)
best = (-2, 0)
seg = x[8000:8000 + 16000 * 9]
for lag in range(0, len(y) - len(seg), 16):
    z = y[lag:lag + len(seg)]
    c = float(np.dot(seg, z) / (np.linalg.norm(seg) * np.linalg.norm(z) + 1e-9))
    if c > best[0]:
        best = (c, lag)
probe = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'json', v],
                                  capture_output=True, check=True).stdout)
dur = float(probe['format']['duration'])
w = json.load(open(f'{ep}/fit.words.json'))
tail = {'master_last10s_vs_final_mix_best_corr': round(best[0], 4), 'lag_s': round(best[1] / 16000 - 0.5, 3),
        'words_in_last_10s': ' '.join(t['text'] for t in w if t['start'] >= dur - 10),
        'note': 'words = real Scribe STT of the take (fitted); corr ~1 proves the master tail carries that exact mix. '
                'Scribe on the rendered master itself was not possible (no upload path without a public URL).'}
json.dump(tail, open(f'{q}/tail_check.json', 'w'), indent=1)
print('tail corr', tail['master_last10s_vs_final_mix_best_corr'], '|', tail['words_in_last_10s'])

sp = json.load(open(f'{q}/spans.json'))
W, H = 480, 270
proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', v, '-vf', f'scale={W}:{H}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'],
                        stdout=subprocess.PIPE)
fz = [(int(s * 30), int(e * 30)) for s, e in sp['frozen']]
infz = lambda i: any(s <= i <= e for s, e in fz)
prev2 = prev = None
bad, blinks, n = [], [], 0
while True:
    b = proc.stdout.read(W * H)
    if len(b) < W * H:
        break
    f = np.frombuffer(b, np.uint8).reshape(H, W).astype(np.float32)
    if f.mean() < 6:
        bad.append((n, 'dark'))
    elif np.abs(f[5:] - f[:-5]).mean() < 0.3 and f.std() > 10:
        bad.append((n, 'tiled'))
    if prev2 is not None and infz(n - 1) and infz(n - 2) and infz(n):
        d1, d2, d0 = np.abs(prev - prev2).mean(), np.abs(f - prev).mean(), np.abs(f - prev2).mean()
        if d1 > 1.0 and d2 > 1.0 and d0 < 0.35 * min(d1, d2):
            blinks.append({'frame': n - 1, 't': round((n - 1) / 30, 3), 'd': round(float(min(d1, d2)), 2)})
    prev2, prev, n = prev, f, n + 1
proc.wait()
dark = [i for i, k in bad if k == 'dark']
r = {'frames': n, 'bad_frames': len(bad), 'dark_frames': len(dark), 'tiled_frames': len(bad) - len(dark),
     'dark_spans_note': 'dark frames inside chapter fades / cards are expected; tiled must be 0',
     'frozen_spans': len(fz), 'blinks': blinks}
json.dump(r, open(f'{q}/flicker_stream.json', 'w'), indent=1)
print(f"flicker: {n} frames, tiled {r['tiled_frames']}, dark {r['dark_frames']}, blinks in {len(fz)} frozen spans: {len(blinks)}")
