#!/usr/bin/env python3
"""E2A Creative Studio V2: edit decision lists for reels A/B/C -> StudioV2 props (commercial + internal reference).
Voice: one Nathaniel take per reel, placed in sentence chunks (never cut inside a word, never re-timed) so the music can
breathe at the key transitions. All times in seconds. Take word times = ElevenLabs alignment (verified later by STT)."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f'{ROOT}/12_REMOTION_COMPOSITIONS'; os.makedirs(OUT, exist_ok=True)
K = 'studio2/clips/'; B_ = 'studio2/brands/'

def brand(i, name, handle, bg, fg, accent, kicker):
    return {'id': i, 'name': name, 'handle': handle, 'bg': bg, 'fg': fg, 'accent': accent, 'kicker': kicker,
            'crest': f'{B_}{i}_crest.png', 'mono': f'{B_}{i}_monogram.png', 'word': f'{B_}{i}_wordmark_light.png' if i != 'vertex' else f'{B_}{i}_wordmark_light.png'}
VAL = brand('vallencourt', 'VALLENCOURT', 'vallencourt.bc', '#13213F', '#F2EBDD', '#B8995A', 'MATCHDAY')
VER = brand('vertex', 'VERTEX', 'vertex.hoops', '#0C0C0D', '#FFFFFF', '#C6FF3D', 'TRAINING')
MER = brand('meridian', 'MERIDIAN', 'meridian.basketball', '#5E1A2B', '#F1E6D2', '#F1E6D2', 'BREAKDOWN')

IG = dict(kind='ig', src=K + 'laieta.mp4', at=0.0, likes=[176, 213], comments=27, shares=47,
          caption='It all started right here.', user='e2a_basketball')

def chunks_map(chunks):
    def f(t):
        for a, b, v in chunks:
            if a - 1e-6 <= t <= b + 1e-6: return round(t - a + v, 3)
        a, b, v = min(chunks, key=lambda c: min(abs(t - c[0]), abs(t - c[1])))  # alignment slack at a cut
        return round(min(max(t, a), b) - a + v, 3)
    return f

def subs(phr, m, skip=(), low=()):
    out = []
    for i, (a, b, txt) in enumerate(phr):
        if txt in skip: continue
        out.append({'from': m(a), 'to': m(b) + 0.12, 'text': txt, **({'low': True} if txt in low else {})})
    for x, y in zip(out, out[1:]):  # no overlap, no flicker gaps < 0.15 s
        if y['from'] - x['to'] < 0.15: x['to'] = y['from']
    return out

# ---------------- A: customer opportunity ----------------
A_CH = [(0.15, 28.90, 0.0), (28.90, 37.60, 29.95)]  # cuts in measured silences (alignment runs ~0.15 s late)
A_PH = [(0.24, 1.92, 'What if this was your content?'), (2.64, 3.72, 'Real stories.'), (3.92, 5.08, 'Real athletes.'),
        (5.28, 6.76, 'Knowledge worth sharing.'), (6.96, 8.96, "But great sport doesn't automatically"), (9.04, 10.48, 'become great content.'),
        (10.72, 12.04, "That's where we come in."), (12.16, 14.32, 'At E2A, we turn sporting knowledge'), (14.40, 16.68, 'into something people can actually see.'),
        (16.80, 18.24, 'From cinematic storytelling'), (18.32, 19.68, 'and athlete education,'), (19.76, 21.16, 'to real-game analysis,'),
        (21.28, 23.76, 'tactical animation and advanced 3D.'), (24.00, 25.04, "We've built a community"), (25.12, 27.12, 'of over seventy thousand people'),
        (27.20, 29.00, 'by making the game visual.'), (29.18, 31.00, 'Now imagine that for your club.'), (31.04, 32.04, 'Your colours.'),
        (32.08, 33.24, 'Your identity.'), (33.28, 34.36, 'Your story.'), (34.40, 36.76, 'So before you create your next sports video,'), (36.80, 37.73, 'ask yourself,')]
def reel_A(internal):
    m = chunks_map(A_CH)
    curry = dict(kind='full', src=K + ('elev_v2_INTERNAL.mp4' if internal else 'elev_clean.mp4'), at=38.8 if internal else 7.4, label='REAL-GAME ANALYSIS', trans='line')
    segs = [
        {**IG, 'from': 0.0, 'to': 2.9, 'pushAt': 1.85, 'pushDur': 1.0},
        dict(kind='full', from_=2.9, to=3.72, src=K + 'laieta.mp4', at=2.9, label='DOCUMENTARY'),
        dict(kind='full', from_=3.72, to=5.08, src=K + 'gym.mp4', at=21.4, label='TRAINING'),
        dict(kind='full', from_=5.08, to=6.76, src=K + 'laieta.mp4', at=25.5, label='STORYTELLING', grade='natural'),
        dict(kind='full', from_=6.76, to=10.52, src=K + 'laieta.mp4', at=15.2, grade='mono'),
        dict(kind='full', from_=10.52, to=11.96, src=K + 'hammer.mp4', at=3.0, label='3D', trans='line'),
        {**curry, 'from_': 11.96, 'to': 16.6},
        dict(kind='gallery', from_=16.6, to=23.7, cards=[
            dict(src=K + 'euroway.mp4', at=14.0, label='DOCUMENTARY'), dict(src=K + 'gym.mp4', at=9.0, label='EDUCATION'),
            dict(src=K + 'elev_clean.mp4', at=10.5, label='ANALYSIS'), dict(src=K + 'miami.mp4', at=16.0, label='TACTICAL ANIMATION'),
            dict(src=K + 'hammer.mp4', at=13.0, label='3D')]),
        dict(kind='profile', from_=23.7, to=28.85, cards=[dict(src=K + s, at=a) for s, a in
             [('laieta.mp4', 0.5), ('pf1.mp4', 2.0), ('elev_clean.mp4', 14.0), ('gym.mp4', 22.0), ('miami.mp4', 10.0), ('euroway.mp4', 14.0)]]),
        dict(kind='crest', from_=28.85, to=31.05, brand=VAL, src=K + 'p_h0.mp4', at=0.2),
        dict(kind='brandwipe', from_=31.05, to=33.1, brand=VAL, src=K + 'p_h0.mp4', src2=K + 'v_h0.mp4', at=1.2, wipeAt=0.9),
        dict(kind='mock', from_=33.1, to=34.3, brand=VER, src=K + 'gym.mp4', at=17.0, overlay='training', trans='cut'),
        dict(kind='mock', from_=34.3, to=38.0, brand=MER, src=K + 'm_ov.mp4', at=0.0, overlay='breakdown', trans='cut'),
        dict(kind='return', from_=38.0, to=39.0, brand=MER, src=K + 'm_ov.mp4', at=3.7, overlay='breakdown', next=dict(src=K + 'laieta.mp4', at=0.0)),
    ]
    titles = [dict(from_=m(31.04), to=m(32.06), lines=['YOUR', 'COLOURS.'], accent=[1], pos='lower'),
              dict(from_=m(32.08), to=m(33.26), lines=['YOUR', 'IDENTITY.'], accent=[1], pos='lower', color='#C6FF3D'),
              dict(from_=m(33.28), to=m(34.38), lines=['YOUR', 'STORY.'], accent=[1], pos='lower', color='#F1E6D2')]
    return dict(duration=39.0, segs=segs, titles=titles, cta=dict(from_=35.35, to=38.0, top=560),
                subs=subs(A_PH, m, skip={'Your colours.', 'Your identity.', 'Your story.'}, low={'So before you create your next sports video,', 'ask yourself,'}))

# ---------------- B: creative journey / authority ----------------
B_CH = [(0.0, 17.60, 0.0), (17.60, 22.58, 18.54), (22.58, 31.81, 24.70)]
B_PH = [(0.16, 1.60, 'Seventy thousand people'), (1.68, 3.36, "didn't follow us by accident."), (3.82, 5.40, 'They came for the stories.'),
        (5.60, 7.36, 'A game played in Barcelona,'), (7.44, 9.33, 'a hundred and four years ago.'), (9.39, 11.72, 'The work that builds real athletes.'),
        (11.76, 12.80, 'The game, explained'), (12.84, 14.20, 'the way coaches see it.'), (14.24, 16.32, 'And worlds we build in 3D,'),
        (16.40, 17.68, 'frame by frame.'), (17.76, 19.92, 'Every format has one job.'), (20.04, 22.64, 'Make the game impossible to ignore.'),
        (22.72, 24.68, 'Now picture that for your club.'), (24.72, 25.64, 'Your colours.'), (25.68, 26.96, 'Your identity.'), (27.08, 28.12, 'Your story.'),
        (28.16, 29.28, 'Because when you make the game'), (29.40, 30.84, 'impossible to ignore,'), (30.88, 31.92, 'you understand why')]
def reel_B(internal):
    m = chunks_map(B_CH)
    curry = dict(kind='full', src=K + ('elev_v2_INTERNAL.mp4' if internal else 'elev_clean.mp4'), at=43.0 if internal else 9.8, label='REAL-GAME ANALYSIS', trans='line')
    segs = [
        {**IG, 'from': 0.0, 'to': 4.4, 'pushAt': 3.25, 'pushDur': 1.1},
        dict(kind='full', from_=4.4, to=7.29, src=K + 'laieta.mp4', at=4.4, label='DOCUMENTARY'),
        dict(kind='full', from_=7.29, to=9.24, src=K + 'laieta.mp4', at=25.5, label='1922 · ARCHIVE'),
        dict(kind='full', from_=9.24, to=11.61, src=K + 'gym.mp4', at=21.4, label='TRAINING'),
        {**curry, 'from_': 11.61, 'to': 14.09},
        dict(kind='full', from_=14.09, to=15.9, src=K + 'hammer.mp4', at=3.0, label='3D', trans='mask'),
        dict(kind='full', from_=15.9, to=17.6, src=K + 'hammer.mp4', at=13.4, label='3D'),
        dict(kind='gallery', from_=17.6, to=23.55, cards=[
            dict(src=K + 'euroway.mp4', at=14.0, label='DOCUMENTARY'), dict(src=K + 'gym.mp4', at=1.0, label='TRAINING'),
            dict(src=K + 'miami.mp4', at=16.0, label='TACTICAL ANALYSIS'), dict(src=K + 'pf3.mp4', at=6.0, label='ANIMATION'),
            dict(src=K + 'pf6.mp4', at=4.0, label='STORYTELLING'), dict(src=K + 'hammer.mp4', at=20.0, label='3D')]),
        dict(kind='crest', from_=23.55, to=26.75, brand=VER, src=K + 'gym.mp4', at=17.0),
        dict(kind='mock', from_=26.75, to=28.97, brand=VER, src=K + 'gym.mp4', at=21.4, overlay='training', trans='cut'),
        dict(kind='mock', from_=28.97, to=33.3, brand=MER, src=K + 'm_ov.mp4', at=0.0, overlay='breakdown', trans='cut'),
        dict(kind='return', from_=33.3, to=34.5, brand=MER, src=K + 'm_ov.mp4', at=3.5, overlay='breakdown', next=dict(src=K + 'laieta.mp4', at=0.0)),
    ]
    titles = [dict(from_=m(24.72), to=m(25.66), lines=['YOUR', 'COLOURS.'], accent=[1], pos='lower', color='#C6FF3D'),
              dict(from_=m(25.68), to=m(26.98), lines=['YOUR', 'IDENTITY.'], accent=[1], pos='lower', color='#C6FF3D'),
              dict(from_=m(27.08), to=m(28.14), lines=['YOUR', 'STORY.'], accent=[1], pos='lower', color='#F1E6D2')]
    return dict(duration=34.5, segs=segs, titles=titles, cta=dict(from_=30.25, to=33.3, top=560),
                subs=subs(B_PH, m, skip={'Your colours.', 'Your identity.', 'Your story.'}, low={'Because when you make the game', 'impossible to ignore,', 'you understand why'}))

# ---------------- C: creative possibilities ----------------
C_CH = [(0.05, 2.85, 0.0), (2.85, 3.84, 3.30), (3.84, 5.30, 4.89), (5.30, 12.0, 9.35), (12.0, 16.82, 18.55), (16.82, 20.40, 24.35), (20.40, 21.95, 30.49)]
C_PH = [(0.16, 2.76, 'What if your sports content could look like this?'), (2.96, 3.76, 'Or this?'), (3.92, 5.16, 'Or even this?'),
        (5.44, 6.48, 'Real stories.'), (6.64, 7.68, 'Real athletes.'), (7.76, 9.04, 'Real-game analysis.'), (9.20, 10.36, 'Digital worlds.'),
        (10.40, 11.88, 'One creative studio.'), (12.16, 13.72, 'Built around your club.'), (13.76, 14.68, 'Your colours.'), (14.72, 15.88, 'Your identity.'),
        (15.92, 16.92, 'Your story.'), (16.96, 17.92, 'Your sport.'), (18.00, 19.04, 'Your identity. '), (19.12, 20.52, 'Our creativity.'), (20.56, 22.04, 'So, one question.')]
def reel_C(internal):
    m = chunks_map(C_CH)
    segs = [
        {**IG, 'from': 0.0, 'to': 2.55, 'pushAt': 1.5, 'pushDur': 0.95},
        dict(kind='full', from_=2.55, to=3.35, src=K + 'laieta.mp4', at=2.55, label='DOCUMENTARY'),
        dict(kind='full', from_=3.35, to=4.93, src=K + 'gym.mp4', at=21.4, label='TRAINING', trans='push'),
        dict(kind='full', from_=4.93, to=6.9, src=K + ('elev_v2_INTERNAL.mp4' if internal else 'elev_clean.mp4'), at=43.0 if internal else 9.8, label='REAL-GAME ANALYSIS', trans='line'),
        dict(kind='full', from_=6.9, to=9.45, src=K + 'hammer.mp4', at=13.3, label='3D', trans='mask'),
        dict(kind='full', from_=9.45, to=10.59, src=K + 'laieta.mp4', at=12.0, label='DOCUMENTARY'),
        dict(kind='full', from_=10.59, to=11.75, src=K + 'gym.mp4', at=1.2, label='TRAINING'),
        dict(kind='full', from_=11.75, to=13.2, src=K + 'miami.mp4', at=16.0, label='TACTICAL ANALYSIS'),
        dict(kind='full', from_=13.2, to=14.45, src=K + 'pf1.mp4', at=4.0, label='3D', trans='line'),
        dict(kind='gallery', from_=14.45, to=18.55, cards=[
            dict(src=K + 'euroway.mp4', at=14.0, label='DOCUMENTARY'), dict(src=K + 'gym.mp4', at=9.0, label='TRAINING'),
            dict(src=K + 'elev_clean.mp4', at=12.0, label='ANALYSIS'), dict(src=K + 'pf3.mp4', at=6.0, label='ANIMATION'),
            dict(src=K + 'hammer.mp4', at=20.0, label='3D')]),
        dict(kind='crest', from_=18.55, to=20.3, brand=MER, src=K + 'e_ov.mp4', at=0.0),
        dict(kind='brandwipe', from_=20.3, to=22.4, brand=MER, src=K + 'e_ov.mp4', src2=K + 'm_ov.mp4', at=0.5, wipeAt=0.0),
        dict(kind='mock', from_=22.4, to=24.35, brand=VAL, src=K + 'v_h0.mp4', at=0.6, overlay='matchday', trans='cut'),
        dict(kind='mock', from_=24.35, to=30.4, brand=VER, src=K + 'gym.mp4', at=17.0, overlay='training', trans='cut'),
        dict(kind='return', from_=30.4, to=32.4, brand=VER, src=K + 'gym.mp4', at=23.05, overlay='training', next=dict(src=K + 'laieta.mp4', at=0.0)),
    ]
    titles = [dict(from_=m(13.76), to=m(14.70), lines=['YOUR', 'COLOURS.'], accent=[1], pos='top', color='#F1E6D2'),
              dict(from_=m(14.72), to=m(15.90), lines=['YOUR', 'IDENTITY.'], accent=[1], pos='top', color='#F1E6D2'),
              dict(from_=m(15.92), to=m(16.94), lines=['YOUR', 'STORY.'], accent=[1], pos='top')]
    c0 = 24.2
    return dict(duration=32.4, segs=segs, titles=titles,
                cta=dict(from_=c0, to=30.4, top=560, lineAt=[m(16.96) - c0, m(18.0) - c0, m(19.12) - c0], dmAt=m(20.52) - c0 - 0.3),
                subs=subs(C_PH, m, skip={'Your colours.', 'Your identity.', 'Your story.', 'Your sport.', 'Your identity. ', 'Our creativity.'}))

def add_under(p):
    segs = p['segs']
    for a, b in zip(segs, segs[1:]):
        if b.get('trans') in ('line', 'mask', 'push') and a.get('src') and a['kind'] in ('full', 'ig'):
            b['under'] = {'src': a['src'], 'at': round(a.get('at', 0) + (a['to'] - a['from']) * a.get('rate', 1), 3)}
    return p

def fix(o):  # from_ -> from
    if isinstance(o, dict): return {('from' if k == 'from_' else k): fix(v) for k, v in o.items()}
    if isinstance(o, list): return [fix(x) for x in o]
    return o

if __name__ == '__main__':
    for name, fn in (('A', reel_A), ('B', reel_B), ('C', reel_C)):
        for internal in (False, True):
            p = add_under(fix(fn(internal)))
            if internal: p['internal'] = 'INTERNAL REFERENCE · NBA FOOTAGE + REFERENCE MUSIC NOT CLEARED · DO NOT PUBLISH'
            segs = p['segs']
            for a, b in zip(segs, segs[1:]): assert abs(a['to'] - b['from']) < 1e-6, (name, a, b)
            assert abs(segs[-1]['to'] - p['duration']) < 1e-6 and segs[0]['from'] == 0
            json.dump(p, open(f'{OUT}/{name}_V2_{"INTERNAL" if internal else "COMMERCIAL"}_props.json', 'w'), indent=1)
    print('ok')
