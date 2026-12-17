#!/usr/bin/env python3
"""SRT + ASS subtitles from the fitted word timings (offball.words.json). Cues: one line, <= 46 chars, break on punctuation,
min 0.9 s, never overlap. ASS = discreet burn-in style (Inter 34 px, white, soft navy box, bottom margin 40 px at 1080p).
  python3 tactical/episodes/offball-seal/_subs-offball.py OUTDIR"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(D, 'offball.words.json')))
out = sys.argv[1] if len(sys.argv) > 1 else D
cues, cur = [], []
for i, w in enumerate(W):
    cur.append(w)
    txt = ' '.join(x['text'] for x in cur)
    nxt = W[i + 1] if i + 1 < len(W) else None
    gap = (nxt['start'] - w['end']) if nxt else 9
    nxt_len = len(txt) + 1 + len(nxt['text']) if nxt else 999
    if w['text'][-1] in '.?!' or gap > 0.6 or nxt_len > 46 or (w['text'][-1] in ',:' and len(txt) > 24):
        cues.append([cur[0]['start'], cur[-1]['end'], txt]); cur = []
merged = []
for c in cues:
    if merged and len(c[2].split()) <= 2 and len(merged[-1][2]) + len(c[2]) < 60 and c[0] - merged[-1][1] < 0.5 and merged[-1][2][-1] not in '.?!':
        merged[-1][1] = c[1]; merged[-1][2] += ' ' + c[2]
    else:
        merged.append(c)
cues = merged
for i, c in enumerate(cues):
    c[1] = max(c[1] + 0.15, c[0] + 0.9)
    if i + 1 < len(cues):
        c[1] = min(c[1], cues[i + 1][0] - 0.04)


def ts(t, sep=','):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f'{int(h):02d}:{int(m):02d}:{int(s):02d}{sep}{int(round((s % 1) * 1000)) % 1000:03d}'


with open(os.path.join(out, 'off-ball-screen-to-seal.en.srt'), 'w') as f:
    for i, (a, b, t) in enumerate(cues, 1):
        f.write(f'{i}\n{ts(a)} --> {ts(b)}\n{t}\n\n')
ass = ['[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1920', 'PlayResY: 1080', '', '[V4+ Styles]',
       'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
       'Style: E2A,Inter,34,&H00FFFFFF,&H00FFFFFF,&H603D1C0B,&H603D1C0B,0,0,0,0,100,100,0.5,0,3,10,0,2,80,80,40,1', '',
       '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
for a, b, t in cues:
    ass.append(f'Dialogue: 0,{ts(a, ".")[:-1]},{ts(b, ".")[:-1]},E2A,,0,0,0,,{t}')
open(os.path.join(out, 'off-ball-screen-to-seal.en.ass'), 'w').write('\n'.join(ass) + '\n')
print(len(cues), 'cues')
