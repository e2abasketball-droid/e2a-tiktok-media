#!/usr/bin/env python3
"""E2A Studio campaign: props for the 8 Instagram Stories, the portfolio teaser, the 3 Reel covers and the highlight covers."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, '12_REMOTION_COMPOSITIONS'); os.makedirs(OUT, exist_ok=True)
H0, PM, PA, PB, OSE = 'studio/p_h0.mp4', 'studio/p_m.mp4', 'studio/p_a.mp4', 'studio/p_b.mp4', 'studio/ose.mp4'
PF = {k: f'studio/pf{i}.mp4' for i, k in enumerate(['twirl', 'xout', 'z131', 'stack', 'triple', 'hide', 'euro', 'break'], 1)}
def v(src, a, b, at=0.0, **kw): return {'from': a, 'to': b, 'src': src, 'at': at, **kw}
def ph(k, a, b, at): return {'from': a, 'to': b, 'src': PF[k], 'at': at, 'mode': 'phone'}
def navy(a, b): return {'from': a, 'to': b, 'mode': 'navy'}
def T(a, b, lines, gold=(), pos='top', size=128, kicker=None):
    d = {'from': a, 'to': b, 'lines': lines, 'gold': list(gold), 'pos': pos, 'size': size}
    if kicker: d['kicker'] = kicker
    return d
D = 7.0
S = {
 'E2A_Story_01_Attention': dict(shots=[v(H0, 0, 3.4, 0.2, grade='dim'), v(PA, 3.4, D, 3.2, grade='dim')],
     titles=[T(0.3, D, ['Your sport', 'deserves', 'to be seen.'], [2], 'center', 150, 'E2A STUDIO')]),
 'E2A_Story_02_Social_Proof': dict(shots=[v(PM, 0, D, 2.4, grade='dark')],
     counter={'from': 0.2, 'to': D, 'value': 70000, 'label': 'PEOPLE. ONE CREATIVE VISION.', 'plus': True, 'countDur': 2.0}),
 'E2A_Story_03_Problem': dict(shots=[v(OSE, 0, D, 1.0, grade='mono')],
     titles=[T(0.3, D, ["Great sport", "isn't always", 'great content.'], [2], 'top', 132)]),
 'E2A_Story_04_Capabilities': dict(shots=[v(PM, 0, 2.4, 2.6, tag='TACTICAL ANIMATION'), v(PA, 2.4, 4.8, 0.8, tag='CINEMATIC STORYTELLING'), ph('hide', 4.8, D, 20.0)],
     titles=[T(0.3, 4.75, ['We make', 'the game', 'visual.'], [2], 'lower', 140)]),
 'E2A_Story_05_Range': dict(shots=[{'from': 0, 'to': D, 'src': OSE, 'at': 2.0, 'mode': 'wipe', 'src2': PM, 'at2': 0.0, 'wipeAt': 2.6, 'wipeDur': 1.4}],
     titles=[T(0.3, D, ['From real courts', 'to digital worlds.'], [1], 'top', 120)]),
 'E2A_Story_06_Custom': dict(shots=[navy(0, D)], identity=[{'from': 0.0, 'to': D}], concept=[{'from': 0.0, 'to': D, 'text': 'CONCEPT · FICTIONAL CLUB'}],
     titles=[T(0.4, D, ['Built for', 'your organisation.'], [1], 'top', 116)]),
 'E2A_Story_07_Qualification': dict(shots=[navy(0, D)],
     titles=[T(0.3, D, ['Do you work', 'in sport?'], [1], 'top', 150)]),   # clean space 1000-1400 px for the native Instagram poll sticker
 'E2A_Story_08_Contact': dict(shots=[v(H0, 0, D, 0.0, grade='dark')],
     titles=[T(0.3, D, ['Imagine what', 'we could create', 'for you.'], [2], 'top', 120)], cta=[{'from': 1.6, 'to': D, 'big': False}]),
}
for k, p in S.items():
    p['duration'] = D; p.setdefault('subs', [])
    json.dump(p, open(f'{OUT}/{k}_props.json', 'w'), indent=1)
# Portfolio teaser 16 s (3D + E2A's own reels + empty court only: no people, no third-party footage, original instrumental)
TZ = 16.0
teaser = dict(duration=TZ, subs=[], shots=[
    v(H0, 0, 2.27, 0.0), v(PM, 2.27, 3.41, 2.4, tag='TACTICAL ANIMATION'), v(PA, 3.41, 4.54, 1.2, tag='CINEMATIC 3D'),
    ph('twirl', 4.54, 5.68, 6.0), ph('hide', 5.68, 6.82, 20.0), ph('xout', 6.82, 7.95, 11.0), ph('euro', 7.95, 9.09, 6.0),
    {'from': 9.09, 'to': 11.36, 'src': OSE, 'at': 2.0, 'mode': 'wipe', 'src2': PM, 'at2': 0.0, 'wipeAt': 9.6, 'wipeDur': 1.0},
    v(PA, 11.36, 12.5, 3.6), navy(12.5, TZ)],
    titles=[T(0.2, 2.25, ['Make your', 'game seen.'], [1], 'top', 140, 'E2A STUDIO'), T(9.2, 11.3, ['Real courts.', 'Digital worlds.'], [1], 'top', 120)],
    logo=[{'from': 12.5, 'to': 13.9}], cta=[{'from': 13.9, 'to': TZ, 'big': True}])
json.dump(teaser, open(f'{OUT}/E2A_Studio_Portfolio_Teaser_props.json', 'w'), indent=1)
# Covers (single still frames, rendered at frame 15) + highlight covers (content kept inside the centre circle)
covers = {
 'E2A_Studio_Cover_A': dict(shots=[v(OSE, 0, 1, 1.0, grade='mono')], titles=[T(0, 1, ['Make', 'them', 'stop.'], [2], 'center', 230, 'E2A STUDIO')]),
 'E2A_Studio_Cover_B': dict(shots=[v(H0, 0, 1, 0.4, grade='dim')], titles=[T(0, 1, ['70,000', 'reasons.'], [1], 'center', 230, 'E2A STUDIO')]),
 'E2A_Studio_Cover_C': dict(shots=[v(PA, 0, 1, 1.4, grade='dim')], titles=[T(0, 1, ['Built', 'different.'], [1], 'center', 230, 'E2A STUDIO')]),
 'E2A_Studio_Highlight_Cover': dict(shots=[navy(0, 1)], logo=[{'from': 0, 'to': 1}]),
 'E2A_Studio_Highlight_Work_With_Us': dict(shots=[navy(0, 1)], titles=[T(0, 1, ['Work', 'with us'], [1], 'center', 150)]),
}
for k, p in covers.items():
    p['duration'] = 1.0; p['subs'] = []
    json.dump(p, open(f'{OUT}/{k}_props.json', 'w'), indent=1)
print('ok', len(S), 'stories + teaser +', len(covers), 'covers')
