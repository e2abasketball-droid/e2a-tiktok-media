#!/usr/bin/env python3
"""E2A Creative Studio V3: edit decision lists for reels A/B/C -> StudioV3 props (commercial + internal reference) + cue sheets.
Music grid: E2A_Hammer_Action_Music.wav entered at source 1.15 s; measured phrase downbeats every 3.24 s (148 BPM, 2 bars):
timeline 3.27, 6.51, 9.75, 12.99, 16.23, 19.47, 22.71, 25.95, 29.19, 32.43 (source track stops 0.1 s just before 6.51, 12.99,
19.47 and 29.19: used as cut accents). Voice: the chosen Nathaniel take of each version, placed in phrase blocks cut in
measured silences (never inside a word, never re-timed); 1-2 "visual breaths" per version open space for the music.
Phrase times = local STT segmentation of the take (10_NARRATION/*_phr.json)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f'{ROOT}/12_REMOTION_COMPOSITIONS'; os.makedirs(OUT, exist_ok=True)
K2 = 'studio2/clips/'; K3 = 'studio3/clips/'; BR = 'studio3/brands/'
LAI = K3 + 'laieta4k.mp4'; GYM = K2 + 'gym.mp4'; ELEV = K2 + 'elev_clean.mp4'; VAL = K3 + 'val_hero.mp4'
# soft blur patches over captions burned into source clips (x, y, w, h); our own subtitles replace them
B_GYM = [[20, 1395, 1040, 230]]; B_TAC = [[140, 1455, 800, 140]]; B_PF3 = [[140, 1580, 800, 150]]
MARKS = [round(3.27 + 3.24 * k, 2) for k in range(10)]
TAKES = {'A': 'A1', 'B': 'B2', 'C': 'C2'}  # chosen interpretation per version (see 06_DOCS/E2A_Studio_V3_Voice_Selection.md)

VALB = dict(id='vallencourt', name='VALLENCOURT', sub='BASKETBALL CLUB', handle='vallencourt.bc', bg='#13213F', fg='#F2EBDD', accent='#C8A15A',
            crest=BR + 'vallencourt_crest.png', icon=BR + 'vallencourt_icon.png', lockup=BR + 'vallencourt_lockup.png', word=BR + 'vallencourt_wordmark_light.png')
VERB = dict(id='vertex', name='VERTEX', sub='TRAINING', handle='vertex.training', bg='#1B1D20', fg='#FFFFFF', accent='#C6FF3D',
            crest=BR + 'vertex_icon.png', icon=BR + 'vertex_icon.png', lockup=BR + 'vertex_lockup.png', word=BR + 'vertex_wordmark_light.png')

def mapper(blocks):  # blocks: (src_a, src_b, timeline_start)
    def m(t):
        for a, b, v in blocks:
            if a - 1e-6 <= t <= b + 1e-6: return round(t - a + v, 3)
        a, b, v = min(blocks, key=lambda c: min(abs(t - c[0]), abs(t - c[1])))
        return round(min(max(t, a), b) - a + v, 3)
    return m

def split_units(units, maxw=6):
    """Brief V3: subtitles in 2-6 word semantic units. Longer phrases are split at the best boundary (punctuation first,
    then the most balanced point); times are interpolated by character count (no word timings: error typically < 0.2 s)."""
    res = []
    for u in units:
        a, b, txt = u[:3]; em = u[3] if len(u) > 3 else None
        if '|' in txt:  # editorial split marker
            t1, t2 = [x.strip() for x in txt.split('|', 1)]; cut = a + (b - a) * len(t1) / (len(t1) + len(t2))
            for (x, y, t) in ((a, cut, t1), (cut, b, t2)):
                e = [em] if em and em in t else []
                res.extend(split_units([(x, y, t, *e)], maxw))
            continue
        w = txt.split()
        if len(w) <= maxw: res.append(u); continue
        best = None
        for i in range(2, len(w) - 1):
            l, r = len(w[:i]), len(w[i:])
            if l > maxw and r > maxw: continue
            score = abs(l - r) - (3 if w[i - 1][-1] in ',.;?' else 0) - (2 if w[i].lower() in ('to', 'into', 'by', 'for', 'and', 'or', 'but') else 0)
            if best is None or score < best[0]: best = (score, i)
        i = best[1] if best else len(w) // 2
        t1, t2 = ' '.join(w[:i]), ' '.join(w[i:]); cut = a + (b - a) * len(t1) / (len(t1) + len(t2))
        for (x, y, t) in ((a, cut, t1), (cut, b, t2)):
            e = [em] if em and em in t else []
            res.extend(split_units([(x, y, t, *e)], maxw))
    return res

def subs(units, m):
    """units: (src_start, src_end, text[, em]) -> timeline subtitles, no overlaps, no flicker gaps < 0.15 s"""
    out = []
    for u in split_units(units):
        a, b, txt = u[:3]
        s = {'from': m(a), 'to': m(b) + 0.1, 'text': txt}
        if len(u) > 3: s['em'] = u[3]
        out.append(s)
    for x, y in zip(out, out[1:]):
        if y['from'] - x['to'] < 0.15: x['to'] = y['from']
    return out

def seg(kind, a, b, **k): return dict(kind=kind, **{'from': round(a, 3), 'to': round(b, 3)}, **k)

# ------------------------------------------------------------------ A: MAKE THEM STOP (take A1, 28.92 s)
A_BL = [(0.0, 5.45, 0.0), (5.45, 19.30, 6.45), (19.30, 28.92, 21.10)]
A_UNITS = [(0.21, 1.90, 'What makes you stop scrolling?'), (2.51, 3.69, 'Not just a great play.'), (4.08, 5.33, "The way it's told.", 'told.'),
           (5.70, 7.30, 'We turn real sport'), (7.30, 9.02, 'into stories people want to watch.'), (9.31, 11.27, 'From documentaries and athlete training'),
           (11.46, 14.16, 'to real-game analysis and 3D animation.'), (14.52, 17.10, 'We built a community of over'), (17.10, 19.10, '70,000 people by making the game visual.', '70,000'),
           (19.50, 21.83, 'Now imagine what that could look like for your club,'), (22.15, 23.83, 'your academy, or your brand.'),
           (24.17, 26.63, 'Make your sport impossible to ignore.', 'impossible')]
def reel_A(internal):
    m = mapper(A_BL)
    ana = (seg('full', 12.46, 14.30, src=K3 + 'curry_INTERNAL.mp4', at=1.6, label='GAME ANALYSIS', sub='Real game · internal reference', internalTag='NBA FOOTAGE · NOT LICENSED · INTERNAL ONLY')
           if internal else
           seg('full', 12.46, 14.30, src=ELEV, at=12.0, label='GAME ANALYSIS', sub='Elevator screen · 3D recreation', freezeAt=0.5, freezeDur=0.5,
               ann=dict(circle=[480, 862, 78], arrow=[[486, 950], [500, 1180], [560, 1330]]), trans='line', under=dict(src=GYM, at=11.4)))
    segs = [
        seg('ig', 0.0, 3.27, src=LAI, at=0.0, variant='A', pushAt=2.5, pushDur=0.77, countDur=2.5, caption='It all started right here. 1922.'),
        seg('full', 3.27, 4.86, src=LAI, at=3.27, label='DOCUMENTARY', sub='Europa vs Laietà · 1922'),
        seg('full', 4.86, 6.51, src=LAI, at=25.7, grade='natural'),
        seg('full', 6.51, 8.13, src=GYM, at=22.2),
        seg('full', 8.13, 9.75, src=LAI, at=8.2),
        seg('full', 9.75, 11.25, src=LAI, at=18.1),
        seg('full', 11.25, 12.46, src=GYM, at=12.0, label='ATHLETE CONTENT'),
        ana,
        seg('full', 14.30, 15.20, src=K2 + 'hammer.mp4', at=2.0, label='3D ANIMATION', trans='zoom'),
        seg('full', 15.20, 16.23, src=K2 + 'miami.mp4', at=14.95, label='TACTICS', blur=B_TAC),
        seg('wall', 16.23, 19.47, statAt=1.35, tiles=[dict(src=LAI, at=11.0), dict(src=K2 + 'pf7.mp4', at=22.0), dict(src=GYM, at=33.0),
             dict(src=K2 + 'pf3.mp4', at=27.0), dict(src=K2 + 'hammer.mp4', at=20.5), dict(src=K2 + 'pf4.mp4', at=13.8)]),
        seg('reveal', 19.47, 20.62, brand=VALB, src=VAL, at=0.2),
        seg('full', 20.62, 23.92, src=VAL, at=0.3, brand=VALB, overlay='matchday'),
        seg('full', 23.92, 24.86, src=GYM, at=19.2, brand=VERB, overlay='training', trans='push', blur=B_GYM),
        seg('full', 24.86, 25.95, src=VAL, at=2.6, brand=VALB, overlay='breakdown'),
        seg('full', 25.95, 26.76, src=GYM, at=24.0),
        seg('full', 26.76, 27.57, src=LAI, at=34.3),
        seg('full', 27.57, 28.45, src=K2 + 'hammer.mp4', at=11.4),
    ]
    return dict(duration=33.0, segs=segs, cta=dict(**{'from': 28.45, 'to': 33.0}, lineAt=[0.12, 0.32, 0.52], dmAt=0.74),
                subs=subs(A_UNITS, m), music=dict(src_in=1.15, end_hit=32.43, fade=[32.43, 33.0]), blocks=A_BL)

# ------------------------------------------------------------------ B: 70,000 REASONS (take B2, 27.72 s)
B_BL = [(0.0, 16.50, 0.0), (16.50, 27.72, 17.75)]
B_UNITS = [(0.04, 3.27, "70,000 people | didn't follow us by accident.", '70,000'), (3.64, 5.93, 'They came for the stories, the training,'),
           (6.09, 8.62, 'and the details of the game | most people miss.', 'miss.'), (8.94, 10.30, 'Real moments.'), (10.30, 11.60, 'Real analysis.'),
           (11.60, 13.17, 'New worlds built in 3D.'), (13.56, 16.30, 'At E2A, we make sport worth watching.'),
           (16.75, 18.88, 'Your club already has the stories.'), (19.13, 21.28, 'Your athletes already have the talent.'),
           (21.54, 23.71, 'Let us show the world | why they matter.', 'matter.')]
def reel_B(internal):
    m = mapper(B_BL)
    ana = (seg('full', 6.51, 9.75, src=K3 + 'curry_INTERNAL.mp4', at=0.4, label='GAME ANALYSIS', sub='Real game · internal reference', internalTag='NBA FOOTAGE · NOT LICENSED · INTERNAL ONLY')
           if internal else
           seg('full', 6.51, 9.75, src=ELEV, at=15.8, label='GAME ANALYSIS', sub='Elevator screen · 3D recreation', freezeAt=1.1, freezeDur=0.5,
               ann=dict(circle=[690, 790, 200], arrow=[[640, 1010], [420, 1110], [300, 1290]], tag=dict(x=470, y=560, text='TWO SCREENS'))))
    segs = [
        seg('ig', 0.0, 3.6, src=LAI, at=1.0, variant='B', pushAt=2.95, pushDur=0.65, countDur=2.45, caption='The first official game in Spain.'),
        seg('full', 3.6, 4.95, src=LAI, at=9.6, label='DOCUMENTARY', sub='Europa vs Laietà · 1922'),
        seg('full', 4.95, 6.51, src=GYM, at=28.4, label='TRAINING', blur=B_GYM),
        ana,
        seg('full', 9.75, 10.95, src=LAI, at=26.6, grade='natural'),
        seg('full', 10.95, 12.2, src=K2 + 'miami.mp4', at=14.85, label='TACTICS', blur=B_TAC),
        seg('full', 12.2, 13.56, src=K2 + 'hammer.mp4', at=11.0, label='3D', trans='zoom'),
        seg('wall', 13.56, 16.23, statAt=99, tiles=[dict(src=K2 + 'pf1.mp4', at=8.0), dict(src=LAI, at=20.0), dict(src=K2 + 'hammer.mp4', at=20.0),
             dict(src=GYM, at=15.6), dict(src=K2 + 'pf6.mp4', at=20.5), dict(src=K2 + 'pf7.mp4', at=10.0)]),
        seg('reveal', 16.23, 17.55, brand=VERB, src=GYM, at=19.0),
        seg('full', 17.55, 19.47, src=GYM, at=19.3, brand=VERB, overlay='training', blur=B_GYM),
        seg('full', 19.47, 21.3, src=GYM, at=12.0, brand=VERB, overlay='program'),
        seg('full', 21.3, 22.71, src=GYM, at=22.3),
        seg('full', 22.71, 23.95, src=LAI, at=34.2),
        seg('full', 23.95, 25.42, src=VAL, at=1.6, brand=VALB, overlay='matchday', trans='line', under=dict(src=LAI, at=35.4)),
    ]
    return dict(duration=31.2, segs=segs, cta=dict(**{'from': 25.42, 'to': 31.2}, lines=['BUILT AROUND', 'YOUR IDENTITY.', ''], lineAt=[0.12, 0.32, 9], dmAt=2.35),
                subs=subs(B_UNITS, m), music=dict(src_in=1.15, end_hit=29.19, fade=[29.3, 31.2]), blocks=B_BL)

# ------------------------------------------------------------------ C: BUILT DIFFERENT (take C2, 25.39 s)
C_BL = [(0.0, 7.95, 0.0), (7.95, 14.42, 8.85), (14.42, 25.39, 16.52)]
C_UNITS = [(0.04, 2.79, "Your club shouldn't look like every other club.", 'every other club.'), (3.14, 4.00, 'Your story.'), (4.19, 5.12, 'Your athletes.'),
           (5.31, 6.38, 'Your way of playing.'), (6.73, 7.77, "That's where we start."), (8.10, 10.40, 'At E2A, we turn real footage,'),
           (10.40, 12.10, 'game analysis and 3D'), (12.10, 14.27, 'into content built around your identity.', 'your identity.'),
           (17.57, 18.97, 'Not just another template,'), (19.14, 21.56, 'but a creative team that understands the game.')]
def reel_C(internal):
    m = mapper(C_BL)
    ana = (seg('full', 10.25, 12.0, src=K3 + 'curry_INTERNAL.mp4', at=2.2, label='GAME ANALYSIS', sub='Real game · internal reference', internalTag='NBA FOOTAGE · NOT LICENSED · INTERNAL ONLY')
           if internal else
           seg('full', 10.25, 12.0, src=ELEV, at=11.6, label='GAME ANALYSIS', sub='3D recreation', freezeAt=0.9, freezeDur=0.4,
               ann=dict(circle=[480, 862, 78], arrow=[[486, 950], [500, 1180], [560, 1330]])))
    segs = [
        seg('ig', 0.0, 3.0, src=LAI, at=3.6, variant='C', pushAt=2.25, pushDur=0.75, countDur=2.5),
        seg('full', 3.0, 4.1, src=LAI, at=26.2, grade='natural', label='DOCUMENTARY'),
        seg('full', 4.1, 5.2, src=GYM, at=16.0),
        seg('full', 5.2, 6.51, src=K2 + 'pf3.mp4', at=17.0, label='YOUR SYSTEM', blur=B_PF3),
        seg('full', 6.51, 8.0, src=LAI, at=18.2),
        seg('full', 8.0, 9.75, src=GYM, at=12.0, trans='push', under=dict(src=LAI, at=19.7)),
        seg('full', 9.75, 10.25, src=LAI, at=27.0, grade='natural'),
        ana,
        seg('full', 12.0, 12.99, src=K2 + 'hammer.mp4', at=7.0, label='3D', trans='zoom'),
        seg('reveal', 12.99, 14.3, brand=VALB, src=VAL, at=0.4),
        seg('full', 14.3, 16.23, src=VAL, at=0.5, brand=VALB, overlay='matchday'),
        seg('full', 16.23, 19.47, src=GYM, at=19.0, brand=VERB, overlay='training', trans='line', under=dict(src=VAL, at=2.43), blur=B_GYM),
        seg('full', 19.47, 21.3, src=VAL, at=2.2, brand=VALB, overlay='breakdown'),
        seg('full', 21.3, 22.71, src=K2 + 'hammer.mp4', at=16.0, label='READ THE GAME'),
        seg('full', 22.71, 24.06, src=VAL, at=1.2, brand=VALB),
    ]
    titles = [dict(**{'from': 16.67, 'to': 17.55}, lines=['YOUR', 'COLOURS.'], accent=[1], color='#C8A15A', pos='center'),
              dict(**{'from': 17.55, 'to': 18.55}, lines=['YOUR', 'CULTURE.'], accent=[1], color='#C6FF3D', pos='center'),
              dict(**{'from': 18.55, 'to': 19.45}, lines=['YOUR', 'SPORT.'], accent=[1], color='#C6FF3D', pos='center'),
              dict(**{'from': 22.71, 'to': 24.06}, lines=['YOUR GAME.', 'YOUR IDENTITY.'], accent=[1], color='#C8A15A', pos='upper', size=120)]
    return dict(duration=30.0, segs=segs, titles=titles, cta=dict(**{'from': 24.06, 'to': 30.0}, lineAt=[0.15, 0.4, 0.65], dmAt=2.21),
                subs=subs(C_UNITS, m), music=dict(src_in=1.15, end_hit=29.19, fade=[29.3, 30.0]), blocks=C_BL)

INTERNAL_BANNER = 'INTERNAL REFERENCE · NBA FOOTAGE NOT LICENSED · DO NOT PUBLISH'
if __name__ == '__main__':
    for x, fn in [('A', reel_A), ('B', reel_B), ('C', reel_C)]:
        for internal in (False, True):
            p = fn(internal)
            meta = {k: p.pop(k) for k in ('music', 'blocks')}
            if internal: p['internal'] = INTERNAL_BANNER
            json.dump(p, open(f'{OUT}/{x}_V3_{"INTERNAL" if internal else "COMMERCIAL"}_props.json', 'w'), indent=1)
        json.dump({'take': TAKES[x], **meta, 'marks': MARKS}, open(f'{OUT}/{x}_V3_audio_plan.json', 'w'), indent=1)
        # cue sheet
        p = fn(False)
        rows = ['| # | frame | timecode | segment | source | in | transition / note |', '|---|---|---|---|---|---|---|']
        for i, s in enumerate(p['segs']):
            f = round(s['from'] * 30)
            rows.append(f"| {i+1} | {f} | {int(s['from']//60):02d}:{s['from']%60:05.2f} | {s['kind']}{' · '+s.get('label','') if s.get('label') else ''} | {s.get('src','-')} | {s.get('at','-')} | {s.get('trans','cut')}{' · freeze' if 'freezeAt' in s else ''}{' · '+s['brand']['name']+' '+s.get('overlay','') if s.get('brand') else ''}{' · on music mark' if round(s['from'],2) in MARKS else ''} |")
        rows += ['', '**Narration (timeline):**', ''] + [f"- {u['from']:.2f}–{u['to']:.2f} {u['text']}" for u in p['subs']]
        rows += ['', f"End card {p['cta']['from']:.2f}–{p['cta']['to']:.2f} s · video {p['duration']} s"]
        os.makedirs(f'{ROOT}/06_DOCS/cue_sheets', exist_ok=True)
        open(f'{ROOT}/06_DOCS/cue_sheets/{x}_V3_cue_sheet.md', 'w').write(f'# {x} V3 cue sheet (30 fps)\n\n' + '\n'.join(rows) + '\n')
    print('ok')
