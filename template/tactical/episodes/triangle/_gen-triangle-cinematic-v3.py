#!/usr/bin/env python3
"""E2A ORIGINALS EP04 V3 - THE TRIANGLE OFFENSE (owner V3 brief 15 Dec 2026: basketball first). E2ACinematic props.

V3 = the V2 edit, narration take, timeline and mix C kept (owner: art direction / narrative / hook OK); the 3D plates are
the rebuilt tri3 reconstruction (_gen-triangle-plates-v3.py); the opening is the post seal -> entry -> catch at 1x (camera A,
no extreme close-up); the real-game freeze is a VERIFIABLE event: the ball leaving the high-post area at src 10.95 s.

ONE SCREEN. ONE FOCUS: every shot is one full-frame picture (3D plate, editorial plate or the real broadcast); no split, no
panels, no picture-in-picture, the V1 three-window beat is replaced by three consecutive full-screen beats.
Timeline (64.3 s): 0-8.4 hook (opening A / B / C) · 8.4-11.9 the architects · 11.9-14.6 every player a threat · 14.6-24 the
formation · 24-28 the dilemma · 28-33.6 01 stay home · 33.6-39.3 02 send help · 39.3-45 03 backdoor · 45-47.8 same formation,
different answers · 47.8-56.4 the real Bulls possession (restored copy, one wide view, designed background, freeze on the
observed shape) · 56.4-64.3 dynasty + visual CTA (not spoken).
Subtitles: white only (SubsV4), phrase groups timed from the REAL Scribe STT phrase times of the V2 take (word times inside a
phrase are interpolated by characters), skipped only where an editorial title shows the same words.

  python3 tactical/episodes/triangle/_gen-triangle-cinematic-v2.py --out /tmp/tri2/props.json [--opening A|B|C] [--until 8.4]
"""
import argparse, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = json.load(open(os.path.join(HERE, 'E2A_Triangle_V2_Audio_Spec.json')))
PM = json.load(open(os.environ.get('TRI3_PLATES_META', '/tmp/tri3/plates/plates-meta.json')))
EM = json.load(open(os.environ.get('TRI2_EDITORIAL_META', '/tmp/tri2/editorial-meta.json')))
PLATES, EDIT, REAL, RBG = 'triangle/v3/plates.mp4', os.environ.get('TRI3_EDIT', 'triangle/v2/editorial.mp4'), 'triangle/v2/real_v2.mp4', 'triangle/v2/real_bg.png'
RW, RH = 1568, 950
TAG = 'INTERNAL PREVIEW · UNLICENSED NBA FOOTAGE · PHOTO + MUSIC RIGHTS PENDING'
RED, WHITE, SILVER = '#CE1141', '#FFFFFF', '#BFC0C2'
THEME = {'accent': RED, 'bg0': '#1A1214', 'bg1': '#0E0B0C', 'bg2': '#050505', 'stroke': '206,17,65', 'rule': RED}
SRC = 'Broadcast footage · Bulls (white) vs Jazz · owner screen recording · not licensed · restored copy (denoise, light sharpen)'
DUR = SPEC['duration']
r3 = lambda x: round(x, 3)
P3D = {m['id']: m['plate'] for m in PM['map']}
PED = {m['id']: m['plate'] for m in EM['map']}

# REAL STT phrase times of the V2 take (take seconds) -> subtitle groups (max 2 lines, level 2 = key phrase)
PHRASES = [
    (0.16, 3.34, [('One of the deadliest', 1), ('offensive systems', 1), ('in basketball history?', 2)]),
    (3.78, 7.56, [('The triangle offense', 1), ('that helped Michael Jordan', 1), ('win six championships.', 1)]),
    (8.16, 10.98, [('Phil Jackson and Tex Winter', 1), ('understood one thing.', 1)]),
    (11.44, 13.76, [('Every player on the floor', 1), ('had to be a threat.', 2)]),
    (14.18, 14.86, [('Watch closely.', 1)]),
    (15.24, 16.78, [('Three players', 1), ('form a triangle.', 2)]),
    (17.16, 17.82, [('One in the corner.', 1)]),
    (18.18, 18.76, [('One on the wing.', 1)]),
    (19.14, 20.08, [('One in the low post.', 1)]),
    (20.40, 22.78, [('The other two', 1), ('create space on the opposite side.', 1)]),
    (23.24, 26.60, [('Once the ball enters the post,', 1), ('the defense has', 1), ('a decision to make.', 2)]),
    (27.10, 29.94, [('Stay home,', 2), ('and Jordan has room', 1), ('to attack one-on-one.', 1)]),
    (30.36, 32.64, [('Send help,', 2), ('and someone else is left open.', 1)]),
    (33.00, 36.16, [('Deny the cutter,', 2), ('and the space behind', 1), ('the defender opens up.', 1)]),
    (36.64, 38.56, [('Same formation.', 2), ('Different answers.', 2)]),
    (38.96, 40.66, [('Now watch the Bulls', 1), ('bring it to life.', 1)]),
    (41.00, 42.78, [("It wasn't about", 1), ('memorizing a play.', 1)]),
    (43.12, 44.64, [('It was about', 1), ('reading the game.', 2)]),
    (45.08, 46.32, [('Jordan brought the greatness.', 1)]),
    (46.68, 48.62, [('The triangle brought', 1), ('it all together.', 1)]),
    (49.16, 50.18, [('Six championships.', 2)]),
    (50.62, 52.24, [('One legendary offense.', 2)]),
]
SKIP = {'Stay home,', 'Send help,', 'Deny the cutter,', 'Same formation.', 'Different answers.', 'Six championships.', 'One legendary offense.'}


def edit_t(t):
    for a, b, off in SPEC['voice']['chunks']:
        if a - 1e-6 <= t <= b + 1e-6:
            return t + off
    raise ValueError(t)


def subs():
    out = []
    for a, b, groups in PHRASES:
        n = sum(len(g) for g, _ in groups)
        k = 0
        for g, lvl in groups:
            ga = a + (b - a) * k / n
            k += len(g)
            gb = a + (b - a) * k / n
            if g in SKIP:
                continue
            d = {'from': r3(edit_t(ga) - 0.06), 'to': r3(edit_t(gb) + 0.3), 'text': g}
            if lvl == 2:
                d['level'] = 2
            out.append(d)
    for x, y in zip(out, out[1:]):
        x['to'] = min(x['to'], y['from'])
    return out


def plate(fr, to, shot, at=0.0, src=PLATES, **kw):
    """`at` = seconds into the shot at which this segment starts."""
    base = (P3D if src == PLATES else PED)[shot]
    d = {'type': 'plate', 'from': r3(fr), 'to': r3(to), 'src': src, 'srcFrom': r3(base + at), 'tone': {'b': 0.98, 's': 0.97}, 'grade': 0.03}
    d.update(kw)
    return d


def ed(fr, to, shot, at=0.0, **kw):
    d = plate(fr, to, shot, at, EDIT, **kw)
    d.pop('tone'); d['grade'] = 0.0
    return d


FRAME = {'y': 470, 'zoom': 1.45, 'cx': 900, 'source': SRC, 'minimal': True, 'bg': 'image', 'bgSrc': RBG}


def real(fr, to, src_s, **kw):
    d = {'type': 'video', 'from': r3(fr), 'to': r3(to), 'src': REAL, 'srcW': RW, 'srcH': RH, 'srcT': r3(src_s), 'frame': dict(FRAME), 'grade': 0.02}
    d.update(kw)
    return d


def T(fr, to, lines, kicker=None, accent=(1,), y=150, size=104):
    d = {'from': r3(fr), 'to': r3(to), 'lines': lines, 'accent': list(accent), 'y': y, 'size': size}
    if kicker:
        d['kicker'] = kicker
    return d


def build(opening='V'):
    segs, titles, marks, chips = [], [], [], []
    # ------------------------------------------------------------ HOOK 0-8.4
    if opening == 'A':      # cinematic 3D action: Jordan close in the low post -> elevated reveal of the triangle geometry
        segs += [plate(0.0, 3.6, 'oA1'), plate(3.6, 8.4, 'oA2')]
        titles.append(T(4.0, 8.25, ['THE TRIANGLE', 'OFFENSE'], 'MICHAEL JORDAN · CHICAGO BULLS', size=112))
    elif opening == 'B':    # Jordan hero composition first, then straight to the action
        segs += [ed(0.0, 3.6, 'hero', 0.3), plate(3.6, 8.4, 'oB2')]
    elif opening == 'T':    # TRIAL (very different): Jordan hero + title FIRST, then the post seal / entry at 1x, then the court
        segs += [ed(0.0, 3.6, 'hero', 0.3), plate(3.6, 7.2, 'oV1'), plate(7.2, 8.4, 'oC3', 0.3)]
    elif opening == 'V':    # V3: post seal + entry + catch at 1x (camera A) -> Jordan + title -> back to the court (organising)
        segs += [plate(0.0, 3.6, 'oV1'), ed(3.6, 6.9, 'hero'), plate(6.9, 8.4, 'oC3')]
    else:                   # C: action -> brief triangle -> Jordan + title -> back to the court
        segs += [plate(0.0, 2.3, 'oC1'), plate(2.3, 3.6, 'oC2'), ed(3.6, 6.9, 'hero'), plate(6.9, 8.4, 'oC3')]
    # ------------------------------------------------------------ THE ARCHITECTS 8.4-11.9 / EVERY PLAYER 11.9-14.6 (editorial)
    segs.append(ed(8.4, 11.9, 'arch', 0.0))
    segs.append(ed(11.9, 14.6, 'team', 0.0))
    # ------------------------------------------------------------ THE FORMATION 14.6-24.0 (3D)
    segs.append(plate(14.6, 24.0, 'f1'))
    titles.append(T(15.05, 17.05, ['THREE PLAYERS', 'ONE TRIANGLE'], 'WATCH CLOSELY', accent=()))
    titles.append(T(21.15, 23.8, ['CREATE', 'SPACE'], 'THE WEAK SIDE', accent=()))
    # ------------------------------------------------------------ THE DILEMMA 24.0-28.0
    segs.append(plate(24.0, 28.0, 'p1', enter={'mode': 'down', 'dur': 0.25, 'line': WHITE}))
    titles.append(T(24.35, 27.9, ['THE DEFENSE', 'DECIDES'], 'THE POST ENTRY', accent=()))
    # ------------------------------------------------------------ THREE ANSWERS 28.0-45.0 (each from the same frame)
    segs.append(plate(28.0, 33.6, 's1', enter={'mode': 'left', 'dur': 0.25, 'line': RED}))
    titles.append(T(28.05, 31.3, ['STAY HOME'], '01 · SINGLE COVERAGE', accent=(0,), size=112))
    segs.append(plate(33.6, 39.3, 's2', enter={'mode': 'left', 'dur': 0.25, 'line': RED}))
    titles.append(T(33.65, 36.5, ['SEND HELP'], '02 · HELP DEFENSE', accent=(0,), size=112))
    segs.append(plate(39.3, 45.0, 's3', enter={'mode': 'left', 'dur': 0.25, 'line': RED}))
    titles.append(T(39.35, 42.8, ['DENY THE CUTTER'], '03 · BACKDOOR', accent=(0,), size=104))
    # ------------------------------------------------------------ SAME FORMATION. DIFFERENT ANSWERS. 45.0-47.8 (consecutive full-screen beats)
    segs.append(plate(45.0, 46.0, 'r1a'))
    titles.append(T(45.03, 46.0, ['SAME', 'FORMATION.'], accent=(), size=120))
    for i, (sid, ix, tx) in enumerate([('r1b', '01', 'JORDAN 1-ON-1'), ('r1c', '02', 'THE OPEN MAN'), ('r1d', '03', 'THE BACKDOOR')]):
        a = 46.0 + 0.6 * i
        segs.append(plate(a, a + 0.6, sid))
        chips.append({'from': r3(a + 0.03), 'to': r3(a + 0.6), 'index': ix, 'text': tx, 'y': 1500, 'size': 28})
    titles.append(T(46.0, 47.78, ['DIFFERENT', 'ANSWERS.'], size=120, accent=()))
    # ------------------------------------------------------------ REAL GAME 47.8-56.4 (one wide view, designed background)
    segs.append(real(47.8, 52.0, 6.75, frame=dict(FRAME, kicker='REAL GAME · CHICAGO BULLS (WHITE)', cxK=[[47.8, 880], [50.0, 930], [52.0, 945]])))
    titles.append(T(47.85, 50.2, ['THE REAL BULLS'], 'FROM THE PLAYBOOK TO THE GAME', accent=(), y=220, size=100))
    fz = len(segs)
    segs.append(real(52.0, 53.6, 10.95, freeze=True, frame=dict(FRAME, kicker='REAL GAME · FREEZE', cx=945)))
    # VERIFIABLE EVENT (V3 study, frames 10.6-11.3 s): the ball leaves the hands of the white player at the high post / elbow
    # (source px ~850,335) and is visible in flight at ~740,480 at 10.95 s. No receiver, assist or result is claimed.
    marks.append({'type': 'poly', 'seg': fz, 'from': 52.05, 'to': 53.6, 'keys': [[52.05, [[850, 340], [742, 478]]]], 'color': WHITE, 'draw': 0.5,
                  'fill': 0.0, 'labels': ['HIGH POST', 'BALL'], 'width': 4})
    titles.append(T(52.05, 53.55, ['THE BALL AT THE HIGH POST'], 'REAL GAME · OBSERVED, NOT A DIAGRAM', accent=(), y=220, size=84))
    segs.append(real(53.6, 56.4, 10.95, rate=0.95, frame=dict(FRAME, kicker='REAL GAME · CHICAGO BULLS (WHITE)', cxK=[[53.6, 945], [56.4, 760]])))
    # ------------------------------------------------------------ DYNASTY 56.4-64.3 (editorial)
    segs.append(ed(56.4, 58.0, 'dyn1'))
    segs.append(ed(58.0, 60.4, 'dyn2'))
    segs.append(ed(60.4, 61.95, 'dyn3'))
    segs.append(ed(61.95, DUR, 'end'))
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': subs(), 'titles': titles, 'trails': [], 'marks': marks, 'chips': chips, 'bars': [], 'stamps': [],
            'theme': THEME, 'previewTag': TAG, 'previewAll': True, 'subY': 1480, 'typo': 'B'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--opening', default='V', choices=['A', 'B', 'C', 'V', 'T'])
    ap.add_argument('--public', action='store_true', help='owner order to publish: no internal-preview tag; credits kept')
    ap.add_argument('--typo', default='B', choices=['A', 'B', 'C'])
    ap.add_argument('--until', type=float)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    p = build(a.opening)
    p['typo'] = a.typo
    if a.public:
        p['previewTag'] = None; p['previewAll'] = False
        for sg in p['segs']:
            if isinstance(sg.get('frame'), dict) and sg['frame'].get('source'):
                sg['frame']['source'] = 'Broadcast footage · Chicago Bulls (white) vs Utah Jazz'
    if a.until:
        p['duration'] = a.until
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, len(p['segs']), 'segs', len(p['subsV4']), 'subs')
