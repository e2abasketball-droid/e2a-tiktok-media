#!/usr/bin/env python3
"""TRIPLE IMPACT narration fit. Each version = ONE continuous ElevenLabs take (Nathaniel 9rR45HW0vcBmpCbkc4m9, eleven_v4,
generations_count 1, no voice settings). Never regenerate. Audio-first: the take is never stretched, re-ordered or edited
inside a word. To give the tactical action room on screen (~40 s reel), a short pause is inserted ONLY at sentence
boundaries listed in PAUSES (cut at the middle of the natural gap). Padding = a copy of the take's own room floor (never
digital zero), 20 ms equal-power crossfades. Longest resulting pause is reported (rule: <= ~2.9 s).
  python3 tactical/episodes/ti/_voice-ti.py --ver a|b|c
Outputs public/ti/voice-ti<v>.wav (48 kHz mono 24-bit) + episodes/ti/<v>/ti<v>.words.json (reel time) + pause report."""
import argparse, json, os, subprocess
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(os.path.join(D, '..', '..', '..'))
SR = 48000
# (word text that ENDS the sentence, occurrence index, seconds inserted) -- chosen so each pause sits over real action
PAUSES = {
    'a': [('changes.', 0, 0.3), ('together.', 0, 0.3), ('two-three.', 0, 0.5), ('inside.', 0, 1.0), ('outside?', 0, 0.6),
          ('rest.', 0, 1.0), ('three-two.', 0, 0.6), ('attention.', 0, 0.6), ('players.', 0, 0.25), ('priorities.', 0, 0.25)],
    'b': [('scoring.', 0, 0.8), ('change?', 0, 0.6), ('together.', 0, 0.3), ('rim.', 0, 0.4), ('two-three.', 0, 0.5),
          ('drive.', 0, 1.4), ('problems.', 0, 1.0), ('basket.', 0, 1.1), ('corners.', 0, 1.2), ('opponents.', 0, 0.8),
          ('priorities.', 0, 0.8)],
    'c': [('this?', 0, 0.3), ('priority.', 0, 0.5), ('together.', 0, 0.3), ('basket.', 0, 0.6), ('rim.', 0, 1.3),
          ('changes.', 0, 0.6), ('basket.', 1, 0.6), ('attention.', 0, 1.0), ('defenders.', 0, 0.5), ('spaces.', 0, 0.5)],
}
ap = argparse.ArgumentParser(); ap.add_argument('--ver', choices='abc', required=True); ap.add_argument('--duration', type=float, default=0.0); a = ap.parse_args(); v = a.ver
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(T, f'public/ti/nathaniel-ti-{v}-take-raw.mp3'), '-ac', '1',
                  '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, dtype=np.float32).copy()
W = json.load(open(os.path.join(D, v, f'ti{v}-take.tts-align.json'))); W = W['words'] if isinstance(W, dict) else W
# room floor: quietest 250 ms window inside the take (between phrases), looped
w = int(0.25 * SR); e = np.convolve(x ** 2, np.ones(w), 'valid'); i0 = int(np.argmin(e[int(0.5 * SR): len(x) - w - int(0.5 * SR)])) + int(0.5 * SR)
floor = x[i0:i0 + w].copy()
cuts = []
for txt, occ, sec in PAUSES[v]:
    idx = [k for k, q in enumerate(W) if q['text'] == txt]
    assert len(idx) > occ, (txt, occ, idx)
    k = idx[occ]; nxt = W[k + 1]['start'] if k + 1 < len(W) else W[k]['end'] + 0.3
    cuts.append(((W[k]['end'] + nxt) / 2, sec, k))
cuts.sort()
xf = int(0.02 * SR); ramp = np.sin(np.linspace(0, np.pi / 2, xf)).astype(np.float32)
out = []; prev = 0; shift = []
for tc, sec, k in cuts:
    c = int(tc * SR); seg = x[prev:c].copy()
    pad = np.resize(np.concatenate([floor, floor[::-1]]), int(sec * SR) + xf).astype(np.float32)
    # equal-power crossfade seg-tail -> pad -> next head
    seg[-xf:] = seg[-xf:] * ramp[::-1] + pad[:xf] * ramp
    out += [seg, pad[xf:]]; prev = c; shift.append((k, sec))
tail = x[prev:].copy(); fade = int(0.03 * SR); tail[-fade:] *= np.linspace(1, 0, fade); out.append(tail)
y = np.concatenate(out)
if a.duration and len(y) < int(a.duration * SR):
    y = np.concatenate([y, np.resize(floor, int(a.duration * SR) - len(y)).astype(np.float32)])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le',
                os.path.join(T, f'public/ti/voice-ti{v}.wav')], input=y.astype(np.float32).tobytes(), check=True)
off = 0.0; acc = {}
for k, sec in shift: acc[k] = sec
R = []
for k, q in enumerate(W):
    R.append({'text': q['text'], 'start': round(q['start'] + off, 3), 'end': round(q['end'] + off, 3)})
    off += acc.get(k, 0.0)
json.dump(R, open(os.path.join(D, v, f'ti{v}.words.json'), 'w'), indent=0)
gaps = [(round(b['start'] - a_['end'], 2), a_['text'], b['text']) for a_, b in zip(R, R[1:])]
print(json.dumps({'ver': v, 'duration': round(len(y) / SR, 3), 'inserted': round(sum(s for _, s, _ in cuts), 2), 'words': len(R),
                  'which': next(q['start'] for q in R if q['text'] == 'Which'), 'last_end': R[-1]['end'],
                  'longest_pauses': sorted(gaps, reverse=True)[:4], 'floor_dbfs': round(float(10 * np.log10(np.mean(floor ** 2) + 1e-12)), 1)}))
