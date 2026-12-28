#!/usr/bin/env python3
"""E2AL-012 V7 (owner 2026-12-28, thread "Corregir intro del capitulo 2 del Learn 012").

Chapter 2 "Individual responsibilities" had no spoken intro: chapter titles were cards only (script note) and chapter 2
opened straight on "X1, the middle." 1.9 s after the card, after 8.5 s of game-speed possession with no voice.
Fix, nothing else touched:
  1. ONE Nathaniel patch generation (eleven_v4, no voice settings, "[calm, clear] Individual responsibilities.", 21 cr,
     flow cVwOHiGyOn1LR5b3dJFB gen uB0gFj98L8iaMhE0WTtz) = public/e2al012/patch-v7.mp3. NEVER regenerate.
  2. Picture: the chapter-2 card moves 1.627 s earlier, onto the frame where the possession ends (frame 1210, 40.333 s):
     the 1.6 s freeze at the end of shot 01-live is cut and shot 02-x1 gets the same 1.627 s hold at its start, so every
     player and graphic after 43.86 s stays exactly where it was (absolute times unchanged). Frame count unchanged.
  3. Audio: the phrase is added on top of the V5/V6 mix (only music there, no ducking in this mix) at 40.42 s
     (speech 40.44-42.37), level matched to the chapter-opening lines (active RMS -14.8 dB). X1 still starts at 43.86 s.
  python3 learn/episodes/E2AL-012/_v7.py --mix-in <V5/V6 mix wav> --mix-out <V7 mix wav>     (from template/)
"""
import argparse, json, os, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
NEW = 1210 / 30          # 40.333: new chapter-2 card = end of the possession in 01-live
OLD = 41.96
DT = round(OLD - NEW, 3)
PATCH = os.path.join(T, 'public/e2al012/patch-v7.mp3')
SRC = (0.08, 2.25)       # speech in the patch 0.10-2.03 (measured)
AT = 40.42
TARGET = -14.8           # active RMS (20 ms frames) of the chapter-opening lines 1/5/9 in the V5 mix


def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def active(s):
    n = int(0.02 * SR)
    f = s[:len(s) // n * n].reshape(-1, n)
    r = np.sqrt((f ** 2).mean(1))
    r = r[r > 1e-3]
    return 20 * np.log10(np.sqrt((r ** 2).mean()))


def props():
    pp = os.path.join(D, 'e2al012.props.json')
    p = json.load(open(pp))
    sh = p['episode']['shots']
    live, x1 = sh[4], sh[5]
    assert live['id'] == '01-live' and x1['id'] == '02-x1' and abs(x1['at'] - OLD) < 1e-6
    L4 = round(NEW - live['at'], 3)
    live['remap'] = [r for r in live['remap'] if r[0] < L4] + [[L4, live['remap'][-1][1]]]
    live['camera'][-1]['at'] = L4
    for o in live['ov3'] + live['screen']:
        o['to'] = min(o['to'], L4)
    x1['at'] = round(NEW, 3)
    x1['remap'] = [[0.0, 0.0]] + [[round(a + DT, 3), b] for a, b in x1['remap']]
    x1['camera'] = [dict(x1['camera'][0], at=0.0)] + [dict(c, at=round(c['at'] + DT, 3)) for c in x1['camera']]
    for o in x1['ov3'] + x1['screen']:
        for k in ('from', 'to', 't0', 't1', 'at'):
            if k in o and not (k == 'from' and o[k] == 0.0):
                o[k] = round(o[k] + DT, 3)
    for o in p['learn']:
        if o['type'] == 'badge' and o['to'] == OLD: o['to'] = round(NEW, 3)
        elif o['type'] == 'chapter' and o.get('n') == 2: o['from'] = round(NEW, 3)
        elif o['type'] == 'tag' and o.get('n') == 1: o['to'] = round(NEW - 0.1, 3)
        elif o['type'] == 'tag' and o.get('n') == 2: o['from'] = round(NEW + 2.07, 3)
    words = p['episode']['words']
    k = next(i for i, w in enumerate(words) if w['start'] > 40)
    words[k:k] = [{'text': 'Individual', 'start': 40.44, 'end': 41.08}, {'text': 'responsibilities.', 'start': 41.16, 'end': 42.37}]
    json.dump(p, open(pp, 'w'), ensure_ascii=False)
    mp = os.path.join(D, 'e2al012.meta.json')
    m = json.load(open(mp))
    for c in m['chapters']:
        if c['n'] == 2: c['start'] = round(NEW, 3)
    json.dump(m, open(mp, 'w'), indent=1)


def mix(a, b):
    x, ph = load(a), load(PATCH)
    seg = ph[int(SRC[0] * SR):int(SRC[1] * SR)].copy()
    g = 10 ** ((TARGET - active(seg)) / 20)
    seg *= g
    # same limiter as the episode chain (_audio.sh), with 0.5 dB more headroom for the music underneath
    seg = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af',
                        'alimiter=limit=-2.5dB:level=disabled:attack=1:release=60:asc=1', '-f', 'f32le', '-'],
                        input=seg.tobytes(), capture_output=True, check=True).stdout, dtype=np.float32).copy()
    f = int(0.01 * SR)
    seg[:f] *= np.linspace(0, 1, f, dtype=np.float32); seg[-4 * f:] *= np.linspace(1, 0, 4 * f, dtype=np.float32)
    j = int(AT * SR)
    x[j:j + len(seg)] += seg
    print(f'patch gain {20 * np.log10(g):+.2f} dB, peak {20 * np.log10(np.abs(x[j:j + len(seg)]).max()):.2f} dBFS')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', b],
                   input=x.tobytes(), check=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--mix-in'); ap.add_argument('--mix-out'); ap.add_argument('--props', action='store_true')
    a = ap.parse_args()
    if a.props: props()
    if a.mix_in: mix(a.mix_in, a.mix_out)
