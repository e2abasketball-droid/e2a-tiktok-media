#!/usr/bin/env python3
"""E2A Creative Studio V4 "Make Them Stop": edit decision list -> StudioV4 props, audio plan, cue sheet.
Voice: Nathaniel take A4a (flow NodBOtD9yf2cQZhYqsXF, 30.51 s; never regenerated), placed in 5 blocks cut in measured silences
(never inside a word, never re-timed). Music: E2A_Hammer_Action_Music.wav recut from scratch (see mix_v4.py): intro from
source 1.15 s (event map in-point), splice into the phrase downbeat at source 36.94 s exactly on "Your colours" (23.16 s),
closing downbeat from source 64.10 s at 32.88 s with the track's own breakdown as tail (details in mix_v4.py).
Phrase times = local STT of the take (10_NARRATION/A4a_take_phr.json)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f'{ROOT}/12_REMOTION_COMPOSITIONS'; os.makedirs(OUT, exist_ok=True)
K2, K3, K4, D3 = 'studio2/clips/', 'studio3/clips/', 'studio4/clips/', 'studio4/3d/'

# (src_from, src_to, timeline_start): cut points sit inside measured silences of A4a
BLOCKS = [(0.0, 5.50, 0.0), (5.50, 14.89, 6.0), (14.89, 18.83, 16.10), (18.83, 25.28, 19.98), (25.28, 30.51, 27.0)]
def m(t):
    for a, b, v in BLOCKS:
        if a - 1e-6 <= t <= b + 1e-6: return round(t - a + v, 3)
    raise ValueError(t)
PHR = [(0.09, 1.93, 'What makes you stop scrolling?'), (2.41, 3.70, "It's not just the game."), (3.99, 5.26, "It's the way it's shown."),
       (5.64, 9.43, 'At E2A, we turn real sport | into powerful content.'), (9.68, 12.27, 'From cinematic storytelling | and athlete training'),
       (12.45, 14.74, 'to game analysis | and advanced 3D.'), (15.03, 18.68, 'Over 70,000 people | already follow what we create.'),
       (18.98, 21.67, 'Now imagine that content | built around your club.'), (22.01, 22.83, 'Your colours.'), (22.99, 23.85, 'Your players.'),
       (24.02, 25.11, 'Your identity.'), (25.41, 26.91, 'We understand your sport.'), (27.16, 28.29, 'We bring it to life.'),
       (28.57, 30.36, 'DM us the word “content”.')]
DUR = 34.3

def subs():
    out = []
    for a, b, txt in PHR:
        a2, b2 = m(a), m(b)
        parts = [p.strip() for p in txt.split('|')]
        if len(parts) == 1: out.append([a2, b2, parts[0]]); continue
        cut = a2 + (b2 - a2) * len(parts[0]) / (len(parts[0]) + len(parts[1]))
        out += [[a2, cut, parts[0]], [cut, b2, parts[1]]]
    # hold each line until the next starts when the gap is short (no flicker), max +0.35 s
    for i in range(len(out)):
        nxt = out[i + 1][0] if i + 1 < len(out) else DUR
        out[i][1] = round(min(nxt - 0.02, out[i][1] + 0.35), 3)
    res = []
    for a, b, t in out:
        s = dict(from_=round(a, 3), to=b, text=t)
        if a >= 30.0: s['y'] = 1500  # under the CTA block
        if a < 3.0: s.update(x=96, w=740)  # inside the Reels card, clear of the action rail
        res.append({'from': s['from_'], 'to': s['to'], 'text': t, **{k: s[k] for k in ('y', 'x', 'w') if k in s}})
    return res

def seg(kind, a, b, **k): return dict(kind=kind, **{'from': a, 'to': b}, **k)

# transformation: one continuous 3D action, piecewise time map (normal -> slow-motion -> normal), local time of the segment
T0 = 19.98
RAMP = [[0, 2.85, 0.0, 0.912], [2.85, 5.17, 2.6, 0.35], [5.17, 5.85, 3.412, 1.0]]
segs = [
    seg('hook', 0.0, 3.27, srcs=[K4 + 'au_drive.mp4', K4 + 'au_shot.mp4'], pieces=[[0, 1.3, 0.3], [1.3, 3.27, 0.0]], grade='natural'),
    seg('shot', 3.27, 4.95, src=K4 + 'lai_talk.mp4', at=0.2, fmt='story', grade='cine', move=[1.0, 1.06], tag=dict(n='01', title='CINEMATIC STORYTELLING')),
    seg('shot', 4.95, 6.51, src=K4 + 'lai_pitch.mp4', at=0.3, fmt='story', grade='cine', trans='match', move=[1.06, 1.0]),
    seg('shot', 6.51, 7.72, src=K4 + 'gym_walk.mp4', at=0.5, fmt='athlete', move=[1.0, 1.07], tag=dict(n='02', title='ATHLETE CONTENT')),
    seg('shot', 7.72, 8.94, src=K4 + 'au_shot2.mp4', at=0.0, fmt='athlete', trans='whip', under=dict(src=K4 + 'gym_walk.mp4', at=1.71), move=[1.02, 1.08],
        call=[dict(x=400, y=440, label='HIGH RELEASE', sub='ELBOW UNDER THE BALL', at=0.55, side='r')]),
    seg('shot', 8.94, 9.75, src=K4 + 'au_dribble.mp4', at=0.2, fmt='athlete', trans='whipL', under=dict(src=K4 + 'au_shot2.mp4', at=1.22), move=[1.08, 1.02]),
    seg('shot', 9.75, 11.40, src=K4 + 'lai_toss.mp4', at=0.0, fmt='story', grade='cine', move=[1.0, 1.05, 0, -20]),
    seg('shot', 11.40, 12.99, src=K4 + 'gym_catch.mp4', at=0.12, rate=0.6, under=dict(src=K4 + 'lai_toss.mp4', at=1.38), fmt='athlete', trans='rise', move=[1.0, 1.05],
        call=[dict(x=350, y=870, label='CATCH & SHOOT', sub='SET FEET BEFORE THE BALL', at=0.35, side='r')]),
    seg('analysis', 12.99, 14.90, src=K4 + 'gym_1v1.mp4', at=0.0, freezeAt=0.70, freezeDur=0.5, spot=[330, 720, 560], ring=[125, 868, 108],
        arrow=[[300, 1120], [240, 1330], [110, 1440]], note='KEY PLAYER · FIRST STEP', tag=dict(n='03', title='REAL-GAME ANALYSIS'),
        scanAt=1.15, scanSrc=K2 + 'hammer.mp4', scanSrcAt=9.8),
    seg('shot', 14.90, 16.23, src=K2 + 'elev_clean.mp4', at=11.0, fmt='3d', grade='cool3d', trans='match', move=[1.08, 1.0],
        hud='CAM 01 · OVERHEAD', tag=dict(n='04', title='ADVANCED 3D')),
    seg('proof', 16.23, T0, tiles=[dict(src=K2 + f'pf{i}.mp4', at=a) for i, a in zip(range(1, 9), [8, 22, 27, 13.8, 6, 10, 22, 9])]
        + [dict(src=K3 + 'laieta4k.mp4', at=11.0), dict(src=K2 + 'gym.mp4', at=33.0), dict(src=K2 + 'hammer.mp4', at=20.5), dict(src=K2 + 'miami.mp4', at=14.0)]),
    seg('transform', T0, 27.0, idAt=5.17, postAt=6.05,
        tac=dict(**{'from': 5.2}, to=5.85, ring=[690, 1240, 105, 42], arrow=[[640, 1150], [520, 960], [600, 760]], label='NGT 1 · DRIVE'), layers=[
        dict(src=D3 + 'R0_e2a.mp4', pieces=RAMP, show=[0, 3.65]),
        dict(src=D3 + 'R1_ng_court.mp4', pieces=RAMP, show=[3.1, 4.65], wipeIn=3.16, ng=True),
        dict(src=D3 + 'R2_ng_full.mp4', pieces=RAMP, show=[4.1, 5.85], wipeIn=4.14, ng=True),
        dict(src=D3 + 'R3_ng_low.mp4', pieces=[[5.85, 7.02, 4.08, 0.95]], show=[5.85, 7.02], ng=True)]),
    seg('vertex', 27.0, 29.95, shots=[
        dict(src=K4 + 'vx_sled.mp4', **{'from': 0.42}, to=1.55, at=0.3, title='SLED PUSH', cue='Drive through the hips', stat='REPS · SET 2/4', mode='reps'),
        dict(src=K4 + 'vx_bosu.mp4', **{'from': 1.55}, to=2.95, at=0.4, title='SINGLE-LEG\nBALANCE', cue='Stay tall. Soft knee.', stat='HOLD · 0:30', mode='timer')]),
    seg('close', 29.95, DUR, cards=[dict(src=K4 + 'lai_talk.mp4', at=0.5), dict(src=K4 + 'gym_1v1.mp4', at=0.3),
                                    dict(src=D3 + 'R2_ng_full.mp4', at=3.0), dict(src=K4 + 'vx_sled.mp4', at=0.5)]),
]
props = dict(duration=DUR, segs=segs, subs=subs())
json.dump(props, open(f'{OUT}/A_V4_props.json', 'w'), indent=1)
json.dump(dict(take='A4a', blocks=BLOCKS, duration=DUR), open(f'{OUT}/A_V4_audio_plan.json', 'w'), indent=1)
rows = ['| # | Timeline | Section | Source | Notes |', '|---|---|---|---|---|']
for i, s in enumerate(segs):
    rows.append(f"| {i+1} | {s['from']:.2f}–{s['to']:.2f} | {s['kind']}{' · ' + s['tag']['title'] if s.get('tag') else ''} | {s.get('src') or ', '.join(x.get('src', '') for x in s.get('layers', []) or s.get('shots', []) or s.get('cards', []) or [])} | {s.get('trans', 'cut')} |")
open(f'{OUT}/A_V4_cue_sheet.md', 'w').write('# V4 cue sheet\n\n' + '\n'.join(rows) + '\n\n## Subtitles\n\n' + '\n'.join(f"- {s['from']:.2f}–{s['to']:.2f} {s['text']}" for s in props['subs']) + '\n')
print('segs', len(segs), 'subs', len(props['subs']))
for s in props['subs']: print(f"{s['from']:6.2f} {s['to']:6.2f} {s['text']}")
