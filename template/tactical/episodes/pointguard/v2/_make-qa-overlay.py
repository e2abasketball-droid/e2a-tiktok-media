#!/usr/bin/env python3
"""V002 Animation QA: per-frame log overlay (ASS) from the ball_state_audit33 CSV (120 Hz) and the QA edit map.
Each video frame shows: segment, play time, ball owner, state, dribbling hand, floor contact in that frame, feet
(P = planted, - = swing; first char L foot, second R foot of the owner). Usage: META CSV OUT.ass"""
import csv, json, sys, bisect

meta, rows = json.load(open(sys.argv[1])), list(csv.DictReader(open(sys.argv[2])))
ts = [float(r['t']) for r in rows]
FPS = 30


def interp(rm, x):
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if a <= x <= b:
            return pa + (pb - pa) * (x - a) / (b - a)
    return rm[-1][1]


def tc(s):
    h, s = divmod(s, 3600); m, s = divmod(s, 60)
    return f'{int(h)}:{int(m):02d}:{s:05.2f}'


out = ['[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1080', 'PlayResY: 1920', '',
       '[V4+ Styles]', 'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, '
       'Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
       'Style: L,DejaVu Sans Mono,34,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,0,0,0,0,100,100,0,0,3,8,0,7,40,40,40,1',
       'Style: H,DejaVu Sans Mono,30,&H004DA2C9,&H004DA2C9,&H00000000,&HA0000000,1,0,0,0,100,100,0,0,3,8,0,8,40,40,1790,1', '',
       '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
n = int(round(meta['duration'] * FPS))
for k in range(n):
    tv = k / FPS
    seg = next(s for s in meta['map'] if s['edit'][0] - 1e-6 <= tv < s['edit'][1] + 1e-6)
    loc = tv - seg['edit'][0]
    t0, t1 = interp(seg['remap'], loc), interp(seg['remap'], loc + 1 / FPS)
    i = min(len(rows) - 1, bisect.bisect_left(ts, t0 - 1e-6))
    j = max(i + 1, bisect.bisect_left(ts, t1 - 1e-6))
    r = rows[i]
    floor = any(rr['floor'] == '1' for rr in rows[i:j])
    speed = seg['remap'][-1][1] - seg['remap'][0][1]
    speed = speed / (seg['remap'][-1][0] - seg['remap'][0][0])
    txt = (f"{seg['id'].upper()} {speed:.2f}x  frame {k:04d}  play t={t0:6.3f}s\\N"
           f"OWNER {r['owner'] or '-':3s}  {r['state']}\\N"
           f"HAND {r['hand'] or '-'}   BALL z={float(r['ball_z']):.2f} m   {'FLOOR CONTACT' if floor else ''}\\N"
           f"FEET (L,R) {r['feet']}")
    out.append(f'Dialogue: 0,{tc(tv)},{tc(tv + 1 / FPS)},L,,0,0,0,,{txt}')
for s in meta['map']:
    out.append(f"Dialogue: 1,{tc(s['edit'][0])},{tc(s['edit'][1])},H,,0,0,0,,{s['name']}")
open(sys.argv[3], 'w').write('\n'.join(out) + '\n')
print('frames', n)
