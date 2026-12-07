#!/usr/bin/env python3
"""Blind Pig reference-accurate: ZERO-credit re-timing of the ONE Nathaniel take (549 cr, 2026-12-07).
Inserts short silences between phrases (never inside a word) so the picture can show each phase before the next line:
freeze impact, the rewind, the denial, the high-post catch, the plant, the layup. Writes public/tactical/blindpigref/voice.wav
(48 kHz mono) and blindpigref.words.json (shifted word times)."""
import json, os, subprocess

E = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(E)))
SRC = os.path.join(T, 'public/tactical/blindpigref/voice-raw.mp3')
OUT = os.path.join(T, 'public/tactical/blindpigref/voice.wav')
W = json.load(open(os.path.join(E, 'blindpigref.words-raw.json')))['words']
# extra silence (s) AFTER the word with this text (first occurrence from the previous match on)
# V01b (owner 7 Dec 02:32Z: pauses sounded like cuts) -> gaps roughly halved, 'plants,' gap removed, 12 ms fades at each splice
GAPS = [('pass!', 0.12), ('this.', 0.4), ('Action.', 0.12), ('wing.', 0.25), ('post.', 0.3), ('plants,', 0.0),
        ('defender.', 0.15), ('open.', 0.4), ('it.', 0.08)]
LEAD = 0.12            # silence before the first word (the hook hits almost at once)

cuts, i = [], 0
for txt, g in GAPS:
    while W[i]['text'] != txt:
        i += 1
    a, b = W[i]['end'], W[i + 1]['start']
    cuts.append((round((a + b) / 2, 3), g, i))
    i += 1
segs, t0 = [], max(0.0, W[0]['start'] - 0.04)
for c, g, _ in cuts:
    segs.append((t0, c, g)); t0 = c
segs.append((t0, None, 0))
tmp = '/tmp/bpr_voice'; os.makedirs(tmp, exist_ok=True)
parts = []
sil = lambda d, n: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'anullsrc=r=48000:cl=mono', '-t', str(d), f'{tmp}/{n}.wav'], check=True)
sil(LEAD, 'lead'); parts.append(f'{tmp}/lead.wav')
for k, (a, b, g) in enumerate(segs):
    ln = (b - a) if b else 60.0
    fx = 'afade=t=in:d=0.012' + (f',afade=t=out:st={max(0.0, ln - 0.012):.3f}:d=0.012' if b and g else '')
    # trim INSIDE the filter graph so the fades see segment-local time (an output -ss kept the source clock and the
    # fade-out silenced every segment after the first: V01b bug found 7 Dec 22:50Z)
    trim = f'atrim=start={a}' + (f':end={b}' if b else '') + ',asetpts=PTS-STARTPTS'
    args = ['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-af', trim + ',' + fx, '-ar', '48000', '-ac', '1', f'{tmp}/s{k}.wav']
    subprocess.run(args, check=True); parts.append(f'{tmp}/s{k}.wav')
    if g:
        sil(g, f'g{k}'); parts.append(f'{tmp}/g{k}.wav')
open(f'{tmp}/l.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-c:a', 'pcm_s16le', OUT], check=True)
# shifted words
shift0 = LEAD - segs[0][0]
out = []
for j, w in enumerate(W):
    s = shift0 + sum(g for c, g, idx in cuts if idx < j)
    out.append({'text': w['text'], 'start': round(w['start'] + s, 3), 'end': round(w['end'] + s, 3)})
json.dump(out, open(os.path.join(E, 'blindpigref.words.json'), 'w'), indent=0)
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', OUT], capture_output=True, text=True).stdout)
print('voice', OUT, round(dur, 3), 'last word end', out[-1]['end'])
