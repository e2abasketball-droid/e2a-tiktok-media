#!/usr/bin/env python3
"""Stories V2 (8 + native-poll story): StudioV2 props, music bed only (stories are mostly watched muted; titles carry the copy)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_v2 import K, IG, VAL, VER, MER, fix, add_under
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '12_REMOTION_COMPOSITIONS', 'stories'); os.makedirs(OUT, exist_ok=True)
T = lambda a, b, lines, acc=(1,), pos='top', color=None: dict(from_=a, to=b, lines=lines, accent=list(acc), pos=pos, size=118, **({'color': color} if color else {}))
S = {
 '01_Your_Content': dict(duration=6.0, segs=[{**IG, 'from': 0, 'to': 6.0, 'pushAt': 9, 'pushDur': 1}],
     titles=[T(1.2, 6.0, ['WHAT IF THIS WAS', 'YOUR CONTENT?'], pos='lower')]),
 '02_Real_Stories': dict(duration=6.0, segs=[dict(kind='full', from_=0, to=3.0, src=K + 'laieta.mp4', at=25.5, label='DOCUMENTARY'),
     dict(kind='full', from_=3.0, to=6.0, src=K + 'euroway.mp4', at=14.0, label='STORYTELLING', trans='line')], titles=[T(0.4, 6.0, ['REAL', 'STORIES.'], pos='lower')]),
 '03_Real_Athletes': dict(duration=6.0, segs=[dict(kind='full', from_=0, to=6.0, src=K + 'gym.mp4', at=19.4, label='TRAINING')], titles=[T(0.4, 6.0, ['REAL', 'ATHLETES.'], pos='lower')]),
 '04_The_Game_Explained': dict(duration=6.0, segs=[dict(kind='full', from_=0, to=3.0, src=K + 'elev_clean.mp4', at=7.4, label='REAL-GAME ANALYSIS'),
     dict(kind='full', from_=3.0, to=6.0, src=K + 'miami.mp4', at=4.4, label='TACTICAL ANIMATION', trans='line')], titles=[T(0.4, 6.0, ['THE GAME,', 'EXPLAINED.'], pos='lower')]),
 '05_Digital_Worlds': dict(duration=6.0, segs=[dict(kind='full', from_=0, to=3.2, src=K + 'hammer.mp4', at=3.0, label='3D'),
     dict(kind='full', from_=3.2, to=6.0, src=K + 'hammer.mp4', at=13.4, label='3D', trans='mask')], titles=[T(0.4, 6.0, ['DIGITAL', 'WORLDS.'], pos='lower')]),
 '06_Your_Identity': dict(duration=7.0, segs=[dict(kind='crest', from_=0, to=2.6, brand=VAL, src=K + 'p_h0.mp4', at=0.2),
     dict(kind='brandwipe', from_=2.6, to=7.0, brand=VAL, src=K + 'p_h0.mp4', src2=K + 'v_h0.mp4', at=0.3, wipeAt=0.6)], titles=[T(3.6, 7.0, ['YOUR CLUB.', 'YOUR COLOURS.'], pos='lower', color='#F2EBDD')]),
 '07_Community': dict(duration=6.0, segs=[dict(kind='profile', from_=0, to=6.0, cards=[dict(src=K + s, at=a) for s, a in
     [('laieta.mp4', 0.5), ('pf1.mp4', 2.0), ('elev_clean.mp4', 14.0), ('gym.mp4', 22.0), ('miami.mp4', 10.0), ('euroway.mp4', 14.0)]])],
     titles=[T(2.2, 6.0, ['MAKING THE', 'GAME VISUAL.'], pos='lower')]),
 '08_Work_With_E2A': dict(duration=7.0, segs=[dict(kind='mock', from_=0, to=7.0, brand=VER, src=K + 'gym.mp4', at=17.0, overlay='training')],
     cta=dict(from_=1.0, to=7.0, top=560)),
 '09_Poll_Qualification': dict(duration=7.0, segs=[dict(kind='full', from_=0, to=7.0, src=K + 'hammer.mp4', at=8.0, grade='cine')],
     titles=[T(0.3, 7.0, ['DO YOU WORK FOR', 'A CLUB, ACADEMY', 'OR ORGANISATION?'], acc=(2,), pos='top', )]),  # poll sticker area left EMPTY (y 1150-1550): add the native IG poll when posting
}
for n, p in S.items():
    p = add_under(fix(p)); json.dump(p, open(f'{OUT}/Story_{n}_props.json', 'w'), indent=1)
print(len(S), 'stories')
