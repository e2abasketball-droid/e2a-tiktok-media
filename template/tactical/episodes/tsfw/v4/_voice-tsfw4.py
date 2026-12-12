#!/usr/bin/env python3
"""Two Screens V01-V03 voice placement (run from template/): python3 tactical/episodes/tsfw/v4/_voice-tsfw4.py 01|02|03
One Nathaniel take per version (never regenerated). The take is only split in its own SILENT gaps (midpoint between two words,
checked < -45 dBFS) and digital silence is inserted after chosen words: V02 = thinking time after each question (quiz),
V01/V03 = short breaths after the hook / turning lines. No word is cut, sped up or re-ordered.
In : public/tsfw4/v{v}/take-raw.mp3 + tsfw/v4/v{v}.words.raw.json (TTS alignment, tags stripped)
Out: public/tsfw4/v{v}/voice.wav (48 kHz) + tsfw/v4/v{v}.words.json (shifted) + public/tsfw4/v{v}/placement.json"""
import json, os, subprocess, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(os.path.join(D, '..', '..', '..', '..'))
v = sys.argv[1]
# (word text, occurrence, seconds of silence inserted after it)
PAUSE = {"01": [("choice.", 0, 0.35), ("poison.", 0, 0.30), ("Layup.", 0, 0.15), ("three.", 0, 0.15)],
         "02": [("read?", 0, 0.45), ("what?", 0, 0.80), ("advantage?", 0, 0.80), ("read?", 1, 0.85), ("layup.", 0, 0.25)],
         "03": [("this?", 0, 0.30), ("choose.", 0, 0.40), ("gap.", 0, 0.15), ("you.", 0, 0.20), ("three.", 0, 0.20), ("something.", 0, 0.35)]}[v]
SR = 48000
raw = os.path.join(T, f'public/tsfw4/v{v}/take-raw.mp3')
wr = os.path.join(D, f'v{v}.words.raw.json')
if not os.path.exists(wr):
    os.replace(os.path.join(D, f'v{v}.words.json'), wr)
W = json.load(open(wr))
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', raw, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
x = np.frombuffer(pcm, np.float32).copy()
ins = []
for txt, occ, sec in PAUSE:
    idx = [i for i, w in enumerate(W) if w['text'] == txt][occ]
    a, b = W[idx]['end'], W[idx + 1]['start'] if idx + 1 < len(W) else W[idx]['end'] + 0.3
    # quietest 20 ms window inside the gap (fall back to the midpoint)
    lo, hi = int((a - 0.12) * SR), int((b + 0.12) * SR)  # TTS word edges are approximate: search +-120 ms
    best, cut = 9.0, (a + b) / 2
    for s in range(lo, max(lo + 1, hi - 960), 240):
        r = float(np.sqrt(np.mean(x[s:s + 960] ** 2)) + 1e-9)
        if r < best:
            best, cut = r, (s + 480) / SR
    db = 20 * np.log10(best)
    assert db < -45, f'{txt}: gap not silent ({db:.1f} dBFS)'
    ins.append({'after': txt, 'occ': occ, 'cut_s': round(cut, 3), 'gap_dbfs': round(db, 1), 'insert_s': sec})
ins.sort(key=lambda r: r['cut_s'])
out, prev, shift = [], 0, 0.0
for r in ins:
    c = int(round(r['cut_s'] * SR))
    seg = x[prev:c]
    if len(seg) > 96:  # 2 ms fade at the joint (inside silence) avoids any click
        seg[-96:] *= np.linspace(1, 0, 96, dtype=np.float32)
    out += [seg, np.zeros(int(round(r['insert_s'] * SR)), np.float32)]
    prev = c
tail = x[prev:]
if len(tail) > 96:
    tail[:96] *= np.linspace(0, 1, 96, dtype=np.float32)
out.append(tail)
y = np.concatenate(out)
NW = []
for w in W:
    sh = sum(r['insert_s'] for r in ins if r['cut_s'] <= w['start'])
    NW.append({'text': w['text'], 'start': round(w['start'] + sh, 3), 'end': round(w['end'] + sh, 3)})
wav = os.path.join(T, f'public/tsfw4/v{v}/voice.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', wav], input=y.tobytes(), check=True)
json.dump(NW, open(os.path.join(D, f'v{v}.words.json'), 'w'), indent=0)
json.dump({'version': v, 'raw_duration': round(len(x) / SR, 3), 'duration': round(len(y) / SR, 3), 'inserts': ins}, open(os.path.join(T, f'public/tsfw4/v{v}/placement.json'), 'w'), indent=1)
print(json.dumps({'v': v, 'dur': round(len(y) / SR, 3), 'last_word_end': NW[-1]['end'], 'inserts': [(r['after'], r['cut_s'], r['gap_dbfs']) for r in ins]}))
