#!/usr/bin/env python3
"""E2A ORIGINALS EP01 - THE WARRIORS' ELEVATOR SCREEN, CINEMATIC V2 (owner directive 2026-12-13 17:53Z + asset rule 18:08Z).

Builds the props of the E2ACinematic composition (src/cinematic/E2ACinematic.tsx). Same owner WAV, same Nathaniel take,
same voice placement as V1 (words come from the V1 props), so V1 mix B stays valid. Real footage = owner-supplied screen
recording of a broadcast compilation: UNLICENSED, internal preview only, every real segment is a slot (src/srcT) to swap for
the licensed source. Hero possession = clip C (GSW at IND, Q2 8:12-8:03), one continuous possession: cut, doors, catch,
release, make (ball through the net at source 34.2-34.45 s). Clips A/B/D only in the hook montage (D shooter never captioned).
Source pixel coordinates (1838x976) of Curry / screeners / defender were read by eye from gridded stills (see
docs/E2A_Elevator_Real_Footage_Analysis.json); they drive the reframe, the spotlight and the freeze marks.

  python3 tactical/episodes/elevcurry/_gen-elevcurry-v2.py --opening B --out /tmp/v2/props-v2.json
  python3 tactical/episodes/elevcurry/_gen-elevcurry-v2.py --opening A --until 6.4 --out /tmp/v2/props-openA.json
"""
import argparse, json

V1_PROPS = '/tmp/elev/props-main.json'
SRC, SW, SH = 'elevcurry/v2/comp.mp4', 1838, 976
CUT, LOGO, BRAND = 'elevcurry/v2/E2A_Curry_Hero_Cutout.png', 'elevcurry/v2/GSW_logo_primary.png', 'brand/e2a-logo-2026.png'
PLATE_MAIN, PLATE_MAIN_T0 = 'elevcurry/v2/plate_main.mp4', 14.6      # edit 14.6-34.37 (V1 shots s3 t1 t2 t3 t4-head)
PLATE_END, PLATE_END_T0 = 'elevcurry/v2/plate_end.mp4', 55.0         # edit 55.0-58.4 (V1 shot r1)
TAG = 'INTERNAL PREVIEW · UNLICENSED BROADCAST FOOTAGE (NBA / ESPN / CSN / FSI / NBA.COM)'
DUR = 63.9
r3 = lambda x: round(x, 3)

# Curry (feet) in clip C, source px, keyed in SOURCE seconds (camera pans: positions are screen positions)
CURRY_C = [(29.4, 1080, 690), (29.6, 1070, 620), (29.8, 1050, 580), (30.0, 1020, 550), (30.2, 990, 530), (30.4, 870, 540), (30.6, 780, 520),
           (30.8, 690, 530), (31.2, 524, 560), (31.4, 455, 590), (31.6, 400, 570), (31.8, 330, 590), (32.0, 290, 600), (32.2, 256, 580),
           (32.4, 240, 580), (32.6, 240, 570), (32.8, 240, 550)]
RIM_C = (1165, 180)                       # rim (source px) while the ball drops, 33.9-34.6


def curry_at(ts):
    pts = CURRY_C
    if ts <= pts[0][0]:
        return pts[0][1:]
    for a, b in zip(pts, pts[1:]):
        if a[0] <= ts <= b[0]:
            f = (ts - a[0]) / (b[0] - a[0])
            return (a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2]))
    return pts[-1][1:]


def edit_keys(e0, e1, s0, rate, step=0.2, fn=None, dx=0.0):
    """keys [edit t, value] following Curry while the source plays from s0 at `rate`"""
    out, t = [], e0
    while t < e1 + 1e-6:
        s = s0 + (t - e0) * rate
        out.append([r3(t), r3(fn(s) + dx)])
        t += step
    return out


def video(fr, to, srcT, rate=1.0, **kw):
    d = {'type': 'video', 'from': r3(fr), 'to': r3(to), 'src': SRC, 'srcW': SW, 'srcH': SH, 'srcT': r3(srcT), 'rate': rate}
    d.update(kw)
    return d


def subs_from_v1(skip):
    ep = json.load(open(V1_PROPS))['episode']
    w, groups = ep['words'], ep['subtitleGroups']
    out, i = [], 0
    for n in groups:
        g = w[i:i + n]; i += n
        text = ' '.join(x['text'] for x in g).replace('’', "'")
        out.append({'from': r3(g[0]['start'] - 0.06), 'to': r3(g[-1]['end'] + 0.3), 'text': text})
    for a, b in zip(out, out[1:]):
        a['to'] = min(a['to'], b['from'])
    return [s for s in out if not any(s['from'] < b and s['to'] > a for a, b in skip)]


def build(opening='B'):
    segs, marks, emph, titles, chips, iris = [], [], [], [], [], []
    # ------------------------------------------------------------ ACT I hook 0-6.38 (real from frame 1, no black, no logo intro)
    if opening in ('A', 'B', 'C'):
        segs.append(video(0.0, 0.8, 40.5, cx=1300, tag=None))                                     # D: doors action (shooter not captioned)
        segs.append(video(0.8, 1.7, 21.5, cx=[[0.8, 1430], [1.7, 1510]]))                        # B: Curry #30 comes off, catch
        segs.append(video(1.7, 2.4, 9.1, cx=330, zoom=[[1.7, 1.0], [2.4, 1.12]]))                 # A: Curry catch + rise
        segs.append(video(2.4, 2.75, 9.8, freeze=True, cx=330, zoom=1.12))                        # freeze 0.35 s: player ID
        chips.append({'from': 2.4, 'to': 2.78, 'index': '#30', 'text': 'STEPHEN CURRY', 'y': 1250, 'size': 52})
    if opening == 'B':       # hero reveal + team identity + title (depth typography)
        segs.append({'type': 'hero', 'variant': 'intro', 'from': 2.75, 'to': 5.42, 'cutout': CUT, 'logo': LOGO, 'num': '30',
                     'at': {'logo': 2.85, 'num': 2.8, 'cut': 2.95, 'sweep': 3.5, 'title': 3.55, 'name': 4.5},
                     'title': ['THE ELEVATOR', 'SCREEN'], 'name': 'STEPHEN CURRY'})
        segs.append(video(5.42, 6.38, 1.62, cx=[[5.42, 920], [6.38, 980]], zoom=[[5.42, 1.0], [6.38, 1.06]]))   # A: Oracle Arena centre-court logo
    elif opening == 'A':     # aggressive real: title over real footage, no photo
        segs.append(video(2.75, 4.0, 22.0, cx=1500, zoom=[[2.75, 1.0], [4.0, 1.15]]))
        segs.append(video(4.0, 6.38, 1.62, cx=[[4.0, 900], [6.38, 980]]))
        titles.append({'from': 3.55, 'to': 6.2, 'lines': ['THE ELEVATOR', 'SCREEN'], 'accent': [1], 'y': 230, 'size': 150, 'kicker': "THE WARRIORS'"})
    elif opening == 'C':     # real -> 3D match cut (doors) with the title on the 3D
        segs.append(video(2.75, 3.55, 30.3, cx=[[2.75, 900], [3.55, 760]]))                       # C: through the doors (real)
        segs.append({'type': 'plate', 'from': 3.55, 'to': 6.38, 'src': PLATE_MAIN, 'srcFrom': 24.9 - PLATE_MAIN_T0 + 0.6})
        iris.append({'from': 3.1, 'peak': 3.5, 'to': 3.75, 'logo': LOGO})
        titles.append({'from': 3.6, 'to': 6.2, 'lines': ['THE ELEVATOR', 'SCREEN'], 'accent': [1], 'y': 230, 'size': 150, 'kicker': "THE WARRIORS'"})
    # ------------------------------------------------------------ ACT II story 6.38-20.72 (real + 3D, not 3D only)
    segs.append(video(6.38, 10.6, 4.0, frame={'y': 640, 'kicker': 'GOLDEN STATE WARRIORS', 'label': 'THE CURRY PROBLEM'}))
    segs.append(video(10.6, 12.62, 22.0, cx=[[10.6, 1520], [12.62, 1480]], zoom=[[10.6, 1.05], [12.62, 1.15]]))
    segs.append(video(12.62, 14.6, 21.55, rate=0.45, cx=[[12.62, 1440], [14.6, 1500]], zoom=[[12.62, 1.1], [14.6, 1.25]]))
    emph.append({'from': 13.85, 'to': 14.6, 'text': 'A MOMENT.', 'y': 1330, 'size': 150, 'mode': 'track'})
    segs.append({'type': 'plate', 'from': 14.6, 'to': 32.7, 'src': PLATE_MAIN, 'srcFrom': 0.0})
    emph.append({'from': 18.55, 'to': 20.6, 'text': 'BEFORE THE BALL', 'y': 300, 'size': 104, 'tone': 'yellow'})
    # ------------------------------------------------------------ ACT III tactical reveal 20.72-32.7 (3D, Elevator Gap states)
    chips += [{'from': 22.05, 'to': 24.9, 'index': '01', 'text': 'GAP OPEN', 'y': 250},
              {'from': 25.05, 'to': 26.5, 'index': '02', 'text': 'CURRY THROUGH', 'y': 250},
              {'from': 26.55, 'to': 28.5, 'index': '03', 'text': 'SCREENERS SET', 'y': 250},
              {'from': 28.55, 'to': 30.9, 'index': '04', 'text': 'DEFENDER REDIRECTS', 'y': 250}]
    titles.append({'from': 31.05, 'to': 33.3, 'lines': ['THE ELEVATOR', 'SCREEN'], 'accent': [1], 'y': 220, 'size': 128})
    # transition: team mark iris 3D -> REAL (one of three logo uses)
    segs.append({'type': 'plate', 'from': 32.7, 'to': 34.55, 'src': PLATE_MAIN, 'srcFrom': 32.7 - PLATE_MAIN_T0})
    iris.append({'from': 33.55, 'peak': 34.5, 'to': 34.85, 'logo': LOGO})
    # ------------------------------------------------------------ ACT IV "Now watch the Warriors bring it to life" -> REAL
    segs.append(video(34.55, 38.47, 26.4, frame={'y': 600, 'kicker': 'GOLDEN STATE AT INDIANA', 'label': 'THE REAL POSSESSION'}, tag=None))
    fol = lambda s: curry_at(s)[0]
    segs.append(video(38.47, 40.5, 30.32, cx=edit_keys(38.47, 40.5, 30.32, 1.0, fn=fol, dx=60), zoom=[[38.47, 1.0], [40.5, 1.05]]))
    i_follow = len(segs) - 1
    marks.append({'type': 'spot', 'from': 38.6, 'to': 40.5, 'seg': i_follow, 'x': edit_keys(38.47, 40.5, 30.32, 1.0, fn=fol), 'y': edit_keys(38.47, 40.5, 30.32, 1.0, fn=lambda s: curry_at(s)[1] - 70), 'r': 150, 'dark': 0.45})
    # ------------------------------------------------------------ ACT V breakdown 40.5-50.1 (0.5x, freezes, marks)
    s = video(40.5, 43.9, 29.3, rate=0.5, cx=edit_keys(40.5, 43.9, 29.3, 0.5, fn=fol, dx=40), zoom=1.08); segs.append(s); ib = len(segs) - 1
    marks.append({'type': 'spot', 'from': 40.55, 'to': 43.9, 'seg': ib, 'x': edit_keys(40.5, 43.9, 29.3, 0.5, fn=fol), 'y': edit_keys(40.5, 43.9, 29.3, 0.5, fn=lambda q: curry_at(q)[1] - 70), 'r': 140, 'dark': 0.5})
    emph += [{'from': 40.55, 'to': 42.45, 'text': 'THE MOVEMENT.', 'y': 1400, 'size': 112},
             {'from': 42.55, 'to': 43.88, 'text': 'THE TIMING.', 'y': 1400, 'size': 112}]
    segs.append(video(43.9, 44.7, 31.0, rate=0.5, cx=edit_keys(43.9, 44.7, 31.0, 0.5, fn=fol, dx=120), zoom=1.08))
    segs.append(video(44.7, 45.8, 31.4, freeze=True, cx=560, zoom=1.08)); ifz1 = len(segs) - 1
    emph.append({'from': 43.92, 'to': 45.75, 'text': 'THE PRECISION.', 'y': 1400, 'size': 112})
    marks += [{'type': 'ring', 'from': 44.7, 'to': 45.8, 'seg': ifz1, 'x': 455, 'y': 592, 'r': 38, 'label': 'CURRY'},
              {'type': 'bar', 'from': 44.78, 'to': 45.8, 'seg': ifz1, 'x1': 585, 'y1': 600, 'x2': 640, 'y2': 560, 'label': 'DOORS SHUT'},
              {'type': 'ring', 'from': 44.86, 'to': 45.8, 'seg': ifz1, 'x': 685, 'y': 552, 'r': 32, 'color': '#3FE0FF', 'label': 'DEFENDER', 'labelDy': -150}]
    segs.append(video(45.8, 47.6, 31.4, rate=0.5, cx=[[45.8, 560], [47.6, 430]], zoom=1.08)); idr = len(segs) - 1
    marks.append({'type': 'ring', 'from': 45.8, 'to': 47.0, 'seg': idr, 'x': 685, 'y': 552, 'r': 32, 'color': '#3FE0FF'})
    segs.append(video(47.6, 47.8, 32.3, rate=0.5, cx=430, zoom=1.08))
    segs.append(video(47.8, 50.1, 32.4, freeze=True, cx=430, zoom=1.08)); ifz2 = len(segs) - 1
    marks += [{'type': 'window', 'from': 47.85, 'to': 50.1, 'seg': ifz2, 'x': 240, 'y': 582, 'r': 150},
              {'type': 'ring', 'from': 47.95, 'to': 50.1, 'seg': ifz2, 'x': 555, 'y': 585, 'r': 34, 'color': '#3FE0FF', 'label': 'STILL RECOVERING', 'labelDy': -165}]
    titles.append({'from': 47.85, 'to': 50.1, 'lines': ['SHOOTING', 'WINDOW'], 'accent': [1], 'y': 210, 'size': 120})
    # ------------------------------------------------------------ ACT VI climax 50.1-55.0: the real make, graphics off, music forward
    # source 30.30 -> 34.97 at 1.0x : ball through the net (34.24) lands on the music accent at 54.04
    cxk = [[50.1, 990], [50.6, 900], [51.0, 640], [51.3, 470], [51.7, 340], [52.4, 300], [52.75, 300], [53.55, 900], [54.0, RIM_C[0]], [54.97, RIM_C[0]]]
    zk = [[50.1, 1.12], [52.4, 1.2], [52.75, 1.2], [53.55, 1.05], [54.0, 1.4], [54.6, 1.46]]
    segs.append(video(50.1, 54.77, 30.30, cx=cxk, zoom=zk, cy=[[50.1, 560], [52.75, 520], [53.55, 420], [54.0, 300], [54.97, 300]]))
    segs.append(video(54.77, 55.0, 34.95, freeze=True, cx=RIM_C[0], zoom=1.46, cy=300))
    # ------------------------------------------------------------ ACT VII 55-63.9 resolution + legacy composition
    segs.append({'type': 'plate', 'from': 55.0, 'to': 58.34, 'src': PLATE_END, 'srcFrom': 0.0})
    emph += [{'from': 55.0, 'to': 58.3, 'text': 'TWO SCREENS.', 'y': 1210, 'size': 128},
             {'from': 56.04, 'to': 58.3, 'text': 'A SPLIT SECOND OF SPACE.', 'y': 1380, 'size': 86, 'tone': 'yellow'}]
    segs.append({'type': 'hero', 'variant': 'outro', 'from': 58.34, 'to': DUR, 'cutout': CUT, 'logo': LOGO, 'num': '30',
                 'at': {'logo': 58.5, 'num': 58.34, 'cut': 58.45, 'sweep': 59.2, 'name': 59.7, 'lines': 60.85, 'cta': 61.9},
                 'name': 'STEPHEN CURRY', 'lines': ['TWO SCREENS.', 'ONE WINDOW.'], 'cta': 'FOLLOW FOR MORE EUROPEAN BASKETBALL', 'brand': BRAND,
                 'credit': 'Photo: Keith Allison, CC BY-SA 2.0 (Wikimedia Commons) · Warriors mark used for identification only, no affiliation'})
    skip = [(13.8, 14.4), (40.5, 45.8), (55.0, 58.3)]   # lines carried by emphasis typography (no duplicate subtitle)
    subs = subs_from_v1(skip)
    subs = [x for x in subs if not (2.7 < x['from'] < 5.4 and opening in ('A', 'B', 'C'))]   # the title carries "The Warriors' Elevator Screen for Curry"
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subs': subs, 'emph': emph, 'titles': titles, 'chips': chips, 'marks': marks, 'iris': iris,
            'previewTag': TAG, 'subY': 1440}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--opening', default='B', choices=['A', 'B', 'C'])
    ap.add_argument('--until', type=float)
    ap.add_argument('--public', action='store_true', help='owner-ordered publication copy: no internal-preview tag')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    p = build(a.opening)
    if a.public:
        p.pop('previewTag', None)
    if a.until:
        p['duration'] = a.until
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, len(p['segs']), 'segs', len(p['subs']), 'subs', len(p['marks']), 'marks')
