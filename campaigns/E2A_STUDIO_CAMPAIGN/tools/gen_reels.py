#!/usr/bin/env python3
"""E2A Studio campaign: build StudioReel props for reels A/B/C from the Nathaniel word timings (Scribe) + shot plans.
   python3 campaigns/E2A_STUDIO_CAMPAIGN/tools/gen_reels.py  -> 12_REMOTION_COMPOSITIONS/{A,B,C}_props.json + {A,B,C}.srt"""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAR = os.path.join(ROOT, '10_NARRATION'); OUT = os.path.join(ROOT, '12_REMOTION_COMPOSITIONS'); os.makedirs(OUT, exist_ok=True)
H0, PM, PA, PB, OSE, GYM = 'studio/p_h0.mp4', 'studio/p_m.mp4', 'studio/p_a.mp4', 'studio/p_b.mp4', 'studio/ose.mp4', 'studio/gym.mp4'
PF = {k: f'studio/pf{i}.mp4' for i, k in enumerate(['twirl', 'xout', 'z131', 'stack', 'triple', 'hide', 'euro', 'break'], 1)}
PFAT = {'twirl': 5.0, 'xout': 10.5, 'z131': 13.0, 'stack': 8.5, 'triple': 9.0, 'hide': 12.5, 'euro': 5.5, 'break': 4.5}
def ph(k, a, b, at=None): return dict(from_=a, to=b, src=PF[k], at=PFAT[k] if at is None else at, mode='phone')
def v(src, a, b, at=0.0, **kw): return dict(from_=a, to=b, src=src, at=at, **kw)
def navy(a, b): return dict(from_=a, to=b, mode='navy')
# 3D plate sub-shots (seconds inside the plate files)
M1, M2, A1, A2 = 0.0, 2.2, 0.0, 3.0

def words(x):
    w = json.load(open(os.path.join(NAR, f'{x}_words.json')))['words']
    return [q for q in w if q['type'] == 'word' and not q['text'].startswith('[') and not q['text'].endswith(']')]

def subs(x, cut, skip=()):
    out, cur = [], []
    for q in words(x):
        if q['start'] >= cut: break
        cur.append(q)
        t = q['text']
        if re.search(r'[.?!:]$', t) or (t.endswith(',') and len(cur) >= 3) or len(cur) >= 9:
            out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for g in out:
        a, b = g[0]['start'], g[-1]['end']
        if any(s0 <= a < s1 for s0, s1 in skip): continue
        txt = ' '.join(q['text'] for q in g).replace('seventy thousand', '70,000').replace('Seventy thousand', '70,000')
        res.append({'from': round(a, 3), 'to': round(min(b + 0.15, cut), 3), 'text': txt})
    for i in range(len(res) - 1):
        res[i]['to'] = min(res[i]['to'], res[i + 1]['from'])
    return res

def fin(shots):
    out = []
    for s in shots:
        s = dict(s); s['from'] = s.pop('from_'); out.append(s)
    return out

def srt(items, path):
    def ts(t):
        ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
        return f'{h:02}:{m:02}:{s:02},{ms:03}'
    with open(path, 'w') as f:
        for i, s in enumerate(items, 1): f.write(f"{i}\n{ts(s['from'])} --> {ts(s['to'])}\n{s['text']}\n\n")

REELS = {}
# ---------------- A  MAKE THEM STOP (problem-led, normal Reel). Voice cut 36.04 (before the repeated hook line).
A_CUT, A_DUR = 36.04, 36.4
REELS['A'] = dict(cut=A_CUT, duration=A_DUR, skip=[(0, 2.8)], shots=[
    v(OSE, 0.0, 2.84, 2.8, grade='mono'),  # loop: the last shot ends on this exact frame
    v(GYM, 2.84, 4.76, 25.0, rate=0.75),
    v(GYM, 4.76, 5.96, 0.6),
    v(GYM, 5.96, 7.70, 35.0, rate=0.65),
    dict(from_=7.70, to=12.70, src=OSE, at=3.84, mode='wipe', grade='normal', src2=PM, at2=M1 + 0.2, wipeAt=10.3, wipeDur=1.3),
    navy(12.70, 14.50),
    v(H0, 14.50, 16.54, 0.3),
    v(PM, 16.54, 17.98, M2 + 0.6, tag='TACTICAL ANIMATION'),
    v(PA, 17.98, 19.58, A1 + 1.0, tag='CINEMATIC STORYTELLING'),
    ph('twirl', 19.58, 22.28),
    v(GYM, 22.28, 23.36, 2.0, tag='REAL PEOPLE'),
    ph('z131', 23.36, 24.66),
    v(H0, 24.66, 27.80, 1.0, grade='dark'),
    v(PA, 27.80, 29.66, A2 + 0.2),
    v(PB, 29.66, 30.30, 0.6),
    v(PM, 30.30, 31.38, M2 + 3.0),
    v(PA, 31.38, 32.06, A2 + 2.2),
    v(H0, 32.06, 34.60, 2.0, grade='dark'),
    v(OSE, 34.60, A_DUR, 2.8 - (A_DUR - 34.60), grade='mono'),
], titles=[
    dict(from_=0.12, to=2.80, lines=['Your best content', 'might not', 'exist yet.'], gold=[2], pos='top', size=124),
    dict(from_=29.66, to=30.30, lines=['Your club.'], pos='center', size=150),
    dict(from_=30.30, to=31.38, lines=['Your academy.'], pos='center', size=150),
    dict(from_=31.38, to=32.06, lines=['Your brand.'], gold=[0], pos='center', size=150),
], counter=dict(from_=24.66, to=27.80, value=70000, label='PEOPLE · ONE COMMUNITY', plus=True, countDur=1.4),
   logo=[dict(from_=12.70, to=14.50)], cta=[dict(from_=32.06, to=34.60, big=True)])

# ---------------- B  70,000 REASONS (authority-led, Trial Reel). Voice cut 36.68.
B_CUT, B_DUR = 36.68, 36.9
REELS['B'] = dict(cut=B_CUT, duration=B_DUR, skip=[(0, 3.4)], shots=[
    v(H0, 0.0, 3.56, 0.2, grade='dark'),
    v(H0, 3.56, 5.64, 0.4),
    ph('z131', 5.64, 8.76),
    v(PM, 8.76, 12.28, M2 + 0.3, tag='COMPLEX TACTICS'),
    dict(from_=12.28, to=14.65, src=OSE, at=6.0, mode='wipe', src2=PM, at2=M1, wipeAt=13.2, wipeDur=1.0),
    ph('hide', 14.65, 18.12),
    ph('stack', 18.12, 19.56),
    v(GYM, 19.56, 21.12, 25.0, rate=0.9, tag='HUMAN CREATIVITY'),
    v(PA, 21.12, 22.52, A1 + 0.6, tag='ADVANCED PRODUCTION'),
    v(PM, 22.52, 24.44, M1 + 0.4, grade='dim'),
    v(PA, 24.44, 25.16, A2 + 0.4, grade='dim'),
    v(PB, 25.16, 25.92, 0.8, grade='dim'),
    v(H0, 25.92, 27.04, 1.2, grade='dim'),
    v(PM, 27.04, 28.24, M2 + 2.0, grade='dim'),
    ph('xout', 28.24, 29.24),
    navy(29.24, 30.44),
    v(GYM, 30.44, 31.56, 34.95, rate=0.7),
    v(OSE, 31.56, 34.28, 8.0, grade='mono'),
    v(PA, 34.28, 35.88, A2 + 1.6),
    v(H0, 35.88, B_DUR, 0.2, grade='dark'),
], titles=[
    dict(from_=24.44, to=25.16, lines=['Clubs.'], pos='center', size=150),
    dict(from_=25.16, to=25.92, lines=['Academies.'], pos='center', size=150),
    dict(from_=25.92, to=27.04, lines=['Federations.'], pos='center', size=150),
    dict(from_=27.04, to=28.24, lines=['Sports brands.'], gold=[0], pos='center', size=150),
    dict(from_=31.60, to=34.24, lines=['Attention', 'is earned.'], gold=[1], pos='top', size=124),
], counter=dict(from_=0.0, to=3.56, value=70000, label='PEOPLE FOLLOW E2A', plus=True, countDur=2.2),
   identity=[dict(from_=29.24, to=30.44)], concept=[dict(from_=29.24, to=30.44, text='CONCEPT · FICTIONAL CLUB')],
   cta=[dict(from_=35.88, to=B_DUR, big=False)])

# ---------------- C  BUILT DIFFERENT (demonstration-led, Trial Reel). Voice cut 35.80.
C_CUT, C_DUR = 35.80, 36.0
REELS['C'] = dict(cut=C_CUT, duration=C_DUR, skip=[(0, 2.9), (3.85, 5.44)], shots=[
    v(H0, 0.0, 2.92, 0.0),
    v(GYM, 2.92, 3.88, 25.2),
    v(PA, 3.88, 5.44, A1 + 1.4),
    dict(from_=5.44, to=8.52, src=OSE, at=1.0, mode='wipe', src2=PM, at2=M1 + 0.3, wipeAt=7.0, wipeDur=1.0),
    v(PM, 8.52, 10.48, M2 + 1.0, tag='VISUAL EXPLANATION'),
    v(PA, 10.48, 11.10, A2 + 0.5, tag='EXPERIENCE'),
    ph('hide', 11.10, 14.70, 20.0),
    navy(14.70, 16.30),
    ph('z131', 16.30, 17.66, 20.0),
    v(GYM, 17.66, 18.94, 0.8),
    v(PA, 18.94, 20.42, A2 + 1.2),
    v(OSE, 20.42, 21.18, 9.0),
    ph('twirl', 21.18, 22.06, 12.0),
    v(H0, 22.06, 24.34, 1.0),
    ph('stack', 24.34, 27.16, 14.0),
    v(PM, 27.16, 28.12, M2 + 3.4, grade='dim'),
    v(PB, 28.12, 29.10, 1.6, grade='dim'),
    v(PA, 29.10, 29.82, A2 + 2.6, grade='dim'),
    v(GYM, 29.82, 30.78, 35.0),
    navy(30.78, 31.90),
    v(PB, 31.90, 33.36, 2.0),
    v(PM, 33.36, 35.40, M1 + 1.0, grade='dark'),
    v(H0, 35.40, C_DUR, 0.0, grade='normal'),
], titles=[
    dict(from_=0.12, to=2.90, lines=['What if', 'your content', 'looked like this?'], gold=[2], pos='top', size=112),
    dict(from_=3.88, to=5.44, lines=['Or even', 'THIS?'], gold=[1], pos='top', size=150),
    dict(from_=27.16, to=28.12, lines=['Understood.'], pos='center', size=150),
    dict(from_=28.12, to=29.10, lines=['Remembered.'], pos='center', size=150),
    dict(from_=29.10, to=29.82, lines=['Seen.'], gold=[0], pos='center', size=170),
], logo=[dict(from_=14.70, to=16.30)], identity=[dict(from_=30.78, to=31.90)],
   concept=[dict(from_=30.78, to=31.90, text='CONCEPT · FICTIONAL CLUB')], cta=[dict(from_=33.36, to=35.40, big=True)])

def fix(lst):
    out = []
    for d in lst or []:
        d = dict(d)
        if 'from_' in d: d['from'] = d.pop('from_')
        out.append(d)
    return out

for x, R in REELS.items():
    su = subs(x, R['cut'], R['skip'])
    props = dict(duration=R['duration'], shots=fin(R['shots']), titles=fix(R.get('titles')), subs=su,
                 logo=fix(R.get('logo')), cta=fix(R.get('cta')), identity=fix(R.get('identity')), concept=fix(R.get('concept')))
    if R.get('counter'): props['counter'] = fix([R['counter']])[0]
    # sanity: shots contiguous
    sh = props['shots']
    assert all(q.get('at', 0) >= 0 for q in sh), x
    for a, b in zip(sh, sh[1:]): assert abs(a['to'] - b['from']) < 1e-6, (x, a, b)
    assert abs(sh[-1]['to'] - R['duration']) < 1e-6 and sh[0]['from'] == 0
    json.dump(props, open(os.path.join(OUT, f'{x}_props.json'), 'w'), indent=1)
    srt(su, os.path.join(OUT, f'{x}.srt'))
    print(x, len(sh), 'shots', len(su), 'subs', R['duration'], 's')
