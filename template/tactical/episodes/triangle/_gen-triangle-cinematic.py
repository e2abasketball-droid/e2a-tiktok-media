#!/usr/bin/env python3
"""E2A ORIGINALS EP04 - THE TRIANGLE OFFENSE, "The System Behind the Dynasty" (owner brief 2026-12-14). E2ACinematic props.

Narrative (owner script unchanged + one bridge line): hook question -> Jordan reveal (THE TRIANGLE OFFENSE) -> the architects
(typographic, no photo provided) -> the team is the threat (one static photo) -> 3D: the formation (corner / wing / low post +
weak-side two-man game) -> post entry -> THE DECISION POINT (one shared frame, three defensive choices) -> 01 stay home /
02 send help / 03 overplay the cutter (each from the same frame, match cut, no rewind) -> SAME FORMATION. DIFFERENT ANSWERS.
-> reading the game (live passing network) -> the real Bulls possession (vertical broadcast composition, observed triangle on a
freeze) -> six championships -> legacy close + visual CTA (not spoken).
Rules: no automatic photo zoom (stills static, mask reveals), typography system B, white subtitles only (SubsV4), reserved zones
(titles <= 380 px, subtitles at 1480 px), real footage never cropped to fake a vertical shot: the picture is enlarged around the
action with the same footage blurred behind it (no empty black), nothing removed (no watermark / scorebug removal).
Openings: --opening A = real archival first (0.8 s of the broadcast baseline camera at 0.6x) -> 3D;  --opening B = 3D only.

  python3 tactical/episodes/triangle/_gen-triangle-cinematic.py --out /tmp/tri/props.json [--opening A|B] [--clean-tag]
"""
import argparse, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = json.load(open(os.path.join(HERE, 'E2A_Triangle_Audio_Spec.json')))
WORDS = json.load(open(os.path.join(HERE, 'voice', 'triangle-main.words.json')))
WORDS = [w for w in (WORDS['words'] if isinstance(WORDS, dict) else WORDS) if w.get('type', 'word') == 'word']
META = json.load(open(os.environ.get('TRI_PLATES_META', '/tmp/tri/plates-meta.json')))
PLATES, BRAND, REAL = 'triangle/plates.mp4', 'brand/e2a-logo-2026.png', 'triangle/real.mp4'
RW, RH = 1568, 950                     # real.mp4 = the owner's recording, source 0-16 s (real t = source t)
TRIO, TROPHY = ('triangle/photo_p4_trio_white.jpg', 1296, 729), ('triangle/photo_p7_trophy.jpg', 1280, 720)
CUT = 'triangle/cut_jordan_portrait.png'      # rembg cut-out of the agency portrait (p2), 822 x 976
TAG = 'INTERNAL PREVIEW · UNLICENSED NBA FOOTAGE · PHOTO + MUSIC RIGHTS PENDING'
RED, BLACK, WHITE, SILVER, GOLD = '#CE1141', '#090909', '#FFFFFF', '#BFC0C2', '#C9A24D'
THEME = {'accent': RED, 'bg0': '#1A1214', 'bg1': '#0E0B0C', 'bg2': '#050505', 'stroke': '206,17,65', 'rule': RED}
SRC = 'Broadcast footage · Bulls vs Jazz, United Center · via owner screen recording · not licensed · internal preview'
DUR = 64.0
PLATE_TONE = {'b': 0.97, 's': 0.95}
G_PHOTO = {'c': 1.05, 's': 0.85, 'b': 0.97}
r3 = lambda x: round(x, 3)
PLATE_AT = {m['id']: (m['edit'][0], m['plate']) for m in META['map']}

# subtitle groups (natural phrases, max 2 lines); level 2 = key phrase. Words must add up to the 162 words of the take.
GROUPS = [('One of the deadliest', 1), ('offensive systems', 1), ('in basketball history?', 2), ('The triangle offense', 1), ('that helped Michael Jordan', 1),
          ('win six championships.', 1), ('Phil Jackson and Tex Winter', 1), ('understood something', 1), ('fundamental about basketball.', 1),
          ('Even the greatest player', 1), ('in the world', 1), ('becomes more dangerous', 1), ('when the entire team', 1), ('is a threat.', 2),
          ('Watch closely.', 1), ('Three players', 1), ('form a triangle.', 2), ('One in the corner.', 1), ('One on the wing.', 1), ('One in the low post.', 1),
          ('The other two', 1), ('keep the defense occupied', 1), ('on the opposite side.', 1), ('Once the ball enters the post,', 1), ('the movement begins.', 1),
          ("But here's what made it", 1), ('so difficult to defend.', 1), ('Stay home,', 2), ('and Jordan can attack', 1), ('one-on-one.', 1),
          ('Send help,', 2), ('and he can find', 1), ('the open man.', 1), ('Overplay the cutter,', 2), ('and a backdoor cut', 1), ('can open up the lane.', 1),
          ('Same formation.', 2), ('Different answers.', 2), ("It wasn't about", 1), ('memorizing a play.', 1), ('It was about', 1), ('reading the game.', 2),
          ('Now watch the Bulls', 1), ('bring it to life.', 1), ('Jordan brought the greatness.', 1), ('The triangle brought', 1), ('it all together.', 1),
          ('Six championships.', 2), ('One legendary offense.', 2)]


def edit_t(t):
    for a, b, off in SPEC['voice']['chunks']:
        if a - 1e-6 <= t <= b + 1e-6:
            return t + off
    raise ValueError(t)


def subs(skip):
    out, i = [], 0
    for g, lvl in GROUPS:
        n = len(g.split())
        ws = WORDS[i:i + n]; i += n
        assert ' '.join(w['text'] for w in ws).replace('\n', ' ') == g.replace('\n', ' '), (g, [w['text'] for w in ws])
        d = {'from': r3(edit_t(ws[0]['start']) - 0.06), 'to': r3(edit_t(ws[-1]['end']) + 0.35), 'text': g}
        if lvl == 2:
            d['level'] = 2
        out.append(d)
    assert i == len(WORDS), (i, len(WORDS))
    for a, b in zip(out, out[1:]):
        a['to'] = min(a['to'], b['from'])
    return [s for s in out if not any(a <= s['from'] < b for a, b in skip)]


def wt(word, nth=1):
    k = 0
    for w in WORDS:
        if w['text'].strip('.,?') == word:
            k += 1
            if k == nth:
                return edit_t(w['start'])
    raise KeyError(word)


def still(fr, to, ph, **kw):
    d = {'type': 'still', 'from': r3(fr), 'to': r3(to), 'src': ph[0], 'srcW': ph[1], 'srcH': ph[2], 'grade': G_PHOTO}
    d.update(kw)
    return d


def plate(fr, to, shot, **kw):
    e0, p0 = PLATE_AT[shot]
    d = {'type': 'plate', 'from': r3(fr), 'to': r3(to), 'src': PLATES, 'srcFrom': r3(p0 + (fr - e0)), 'tone': PLATE_TONE, 'grade': 0.03}
    d.update(kw)
    return d


FRAME = {'y': 430, 'zoom': 1.35, 'cx': 900, 'source': SRC, 'minimal': True, 'bg': 'blur'}


def real(fr, to, src_s, **kw):
    d = {'type': 'video', 'from': r3(fr), 'to': r3(to), 'src': REAL, 'srcW': RW, 'srcH': RH, 'srcT': r3(src_s), 'frame': dict(FRAME), 'grade': 0.04}
    d.update(kw)
    return d


def build(opening='A'):
    segs, titles, marks, chips = [], [], [], []
    skip = []
    # ------------------------------------------------------------ HOOK 0-3.95
    if opening == 'A':     # archival first: the broadcast baseline camera at 0.6x (0.8 s of source, before the player's play icon), then 3D
        segs.append(real(0.0, 1.3, 0.0, rate=0.6, frame=dict(FRAME, kicker='CHICAGO BULLS · UNITED CENTER', zoom=1.25, cx=760, source='Broadcast footage · not licensed · internal preview')))
        segs.append(plate(1.3, 3.95, 'h0', enter={'mode': 'up', 'dur': 0.4, 'line': RED}))
    else:                  # 3D only: the formation assembles and the triangle draws itself
        segs.append(plate(0.0, 3.95, 'h0'))
    # ------------------------------------------------------------ JORDAN REVEAL 3.95-8.45 (poster: cut-out + 23 behind + title)
    segs.append({'type': 'poster', 'from': 3.95, 'to': 8.45, 'cutout': CUT, 'cutAspect': 822 / 976, 'cutH': 1000, 'cutCX': 600, 'cutY': 120, 'num': '23',
                 'at': {'num': 3.98, 'title': 4.05, 'cut': r3(wt('Michael') - 0.1), 'name': r3(wt('Michael') + 0.2)}, 'title': ['THE TRIANGLE', 'OFFENSE'],
                 'name': 'MICHAEL JORDAN · CHICAGO BULLS', 'light': 'rgba(206,17,65,0.34)', 'enter': {'mode': 'left', 'dur': 0.35, 'line': RED}})
    # ------------------------------------------------------------ THE ARCHITECTS 8.45-13.30 (mono 3D diagram + typography; no photo of them provided)
    segs.append(plate(8.45, 13.3, 'a1', mono=0.85, tone={'b': 0.8, 's': 0.6}))
    titles.append({'from': 8.55, 'to': 13.2, 'kicker': 'THE ARCHITECTS', 'lines': ['PHIL JACKSON', 'TEX WINTER'], 'accent': [1], 'y': 190, 'size': 112})
    chips.append({'from': 9.6, 'to': 13.2, 'index': 'E2A', 'text': 'EDITORIAL DIAGRAM · SIDELINE TRIANGLE', 'y': 1790, 'size': 22})
    # ------------------------------------------------------------ THE TEAM 13.30-19.20 (one static photo, mask reveal, no zoom)
    segs.append(still(13.3, 19.2, TRIO, box={'x': 0, 'y': 560, 'w': 1080, 'h': 820}, cx=640, cy=380, reveal={'at': 13.3, 'dur': 0.6, 'mode': 'up'}, bg='#070608',
                      credit='Photo: NBA / agency · rights pending'))
    titles.append({'from': r3(wt('entire') - 0.1), 'to': 19.15, 'kicker': 'MORE THAN ONE PLAYER', 'lines': ['THE ENTIRE', 'TEAM.'], 'accent': [1], 'y': 170, 'size': 110})
    # ------------------------------------------------------------ THE PLAY 19.20-46.00 (3D: formation, entry, decision point, three answers)
    segs.append(plate(19.2, 28.95, 'f1'))
    titles.append({'from': 20.9, 'to': 24.4, 'kicker': 'THE FORMATION', 'lines': ['SIDELINE', 'TRIANGLE'], 'accent': [1], 'y': 150, 'size': 96})
    titles.append({'from': 25.5, 'to': 28.8, 'kicker': 'THE OPPOSITE SIDE', 'lines': ['TWO-MAN', 'GAME'], 'accent': [1], 'y': 150, 'size': 96})
    segs.append(plate(28.95, 31.9, 'p1'))
    segs.append(plate(31.9, 34.75, 'fk', enter={'mode': 'down', 'dur': 0.3, 'line': WHITE}))
    titles.append({'from': 32.2, 'to': 34.7, 'kicker': 'THE DECISION POINT', 'lines': ['3 DEFENSIVE', 'CHOICES'], 'accent': [1], 'y': 150, 'size': 96})
    segs.append(plate(34.75, 38.6, 's1'))
    titles.append({'from': 34.8, 'to': 37.6, 'kicker': '01 · SINGLE COVERAGE', 'lines': ['STAY HOME'], 'accent': [0], 'y': 170, 'size': 110})
    segs.append(plate(38.6, 41.7, 's2', enter={'mode': 'left', 'dur': 0.25, 'line': WHITE}))
    titles.append({'from': 38.65, 'to': 41.0, 'kicker': '02 · HELP DEFENSE', 'lines': ['SEND HELP'], 'accent': [0], 'y': 170, 'size': 110})
    segs.append(plate(41.7, 46.0, 's3', enter={'mode': 'left', 'dur': 0.25, 'line': WHITE}))
    titles.append({'from': 41.75, 'to': 44.6, 'kicker': '03 · BACKDOOR', 'lines': ['OVERPLAY'], 'accent': [0], 'y': 170, 'size': 110})
    skip += [(wt('Stay') - 0.2, wt('Stay') + 0.1), (wt('Send') - 0.2, wt('Send') + 0.1), (wt('Overplay') - 0.2, wt('Overplay') + 0.1)]
    # ------------------------------------------------------------ SAME FORMATION. DIFFERENT ANSWERS. 46.00-48.55
    segs.append(plate(46.0, 47.25, 'r1'))
    titles.append({'from': 46.05, 'to': 47.22, 'lines': ['SAME', 'FORMATION.'], 'y': 170, 'size': 120})
    P = [{'src': f'triangle/panel_{k}.jpg', 'srcW': 1080, 'srcH': 640, 'box': {'x': 0, 'y': 420 + i * 400, 'w': 1080, 'h': 380}, 'at': 47.25 + 0.18 * i, 'mode': 'left'}
         for i, k in enumerate(['stay', 'help', 'back'])]
    segs.append({'type': 'panels', 'from': 47.25, 'to': 48.55, 'panels': P, 'bg': '#070608'})
    titles.append({'from': 47.28, 'to': 48.5, 'lines': ['DIFFERENT', 'ANSWERS.'], 'accent': [1], 'y': 150, 'size': 110})
    for i, (ix, tx) in enumerate([('01', 'JORDAN 1-ON-1'), ('02', 'THE OPEN MAN'), ('03', 'THE BACKDOOR')]):
        chips.append({'from': r3(47.4 + 0.18 * i), 'to': 48.5, 'index': ix, 'text': tx, 'y': 760 + i * 400, 'size': 24})
    skip += [(wt('Same') - 0.2, wt('Same') + 0.1), (wt('Different') - 0.2, wt('Different') + 0.1)]
    # ------------------------------------------------------------ READING THE GAME 48.55-52.60 (behind the post, live passing network)
    segs.append(plate(48.55, 52.6, 'rd'))
    # ------------------------------------------------------------ REAL GAME 52.60-59.90 (vertical broadcast composition, freeze with the observed triangle)
    rg = len(segs)
    segs.append(real(52.6, 56.4, 7.6, frame=dict(FRAME, kicker='REAL GAME · CHICAGO BULLS (WHITE)', cxK=[[52.6, 880], [54.6, 930], [56.4, 945]], zoomK=[[52.6, 1.3], [56.4, 1.4]])))
    fz = len(segs)
    segs.append(real(56.4, 57.5, 11.4, freeze=True, frame=dict(FRAME, kicker='REAL GAME · FREEZE', cx=945, zoom=1.4)))
    poly = [[480, 815], [940, 670], [1410, 780]]          # observed feet: near wing (#33), player in the paint, near corner (source px at 11.4 s)
    marks.append({'type': 'poly', 'seg': fz, 'from': 56.45, 'to': 57.5, 'keys': [[56.45, poly]], 'color': WHITE, 'draw': 0.6, 'fill': 0.12,
                  'labels': ['WING', 'POST', 'CORNER'], 'width': 4})
    titles.append({'from': 56.45, 'to': 57.48, 'kicker': 'OBSERVED SHAPE · NOT A PLAY DIAGRAM', 'lines': ['THE TRIANGLE.'], 'y': 170, 'size': 96})
    segs.append(real(57.5, 59.9, 11.4, rate=0.95, frame=dict(FRAME, kicker='REAL GAME · CHICAGO BULLS (WHITE)', cxK=[[57.5, 945], [59.9, 760]], zoomK=[[57.5, 1.4], [59.9, 1.3]])))
    # ------------------------------------------------------------ SIX CHAMPIONSHIPS 59.90-61.30 (static photo, reveal)
    segs.append(still(59.9, 61.3, TROPHY, box={'x': 0, 'y': 560, 'w': 1080, 'h': 760}, cx=640, cy=360, reveal={'at': 59.9, 'dur': 0.45, 'mode': 'up'}, bg='#070608', shade=0.5,
                      credit='Photo: agency · rights pending'))
    titles.append({'from': 59.95, 'to': 61.25, 'kicker': '1991 · 1992 · 1993 · 1996 · 1997 · 1998', 'lines': ['SIX', 'CHAMPIONSHIPS.'], 'accent': [1], 'y': 170, 'size': 110})
    skip += [(wt('Six') - 0.2, wt('Six') + 0.1)]
    # ------------------------------------------------------------ CLOSE 61.30-64.00 (type-only legacy card; the path draws a triangle; visual CTA)
    segs.append({'type': 'legacy', 'from': 61.3, 'to': DUR, 'cutout': '', 'cutAspect': 1, 'cutH': 1, 'cutCX': 540, 'cutY': 0, 'num': '6',
                 'path': [[250, 980], [830, 980], [540, 560], [250, 980]], 'dots': [[250, 980], [830, 980], [540, 560]],
                 'at': {'cut': 61.3, 'path': [61.35, 62.3], 'lines': 61.4, 'cta': 62.6}, 'lines': ['ONE LEGENDARY', 'OFFENSE.'],
                 'cta': 'FOLLOW FOR MORE BASKETBALL IQ', 'brand': BRAND, 'credit': 'Game footage + photos: NBA / agencies · rights pending · 3D = E2A didactic reconstruction'})
    skip += [(wt('One', 5) - 0.2, wt('One', 5) + 0.1)]
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': subs(skip), 'titles': titles, 'trails': [], 'marks': marks, 'chips': chips, 'bars': [], 'stamps': [],
            'theme': THEME, 'previewTag': TAG, 'previewAll': True, 'subY': 1480, 'typo': 'B'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--opening', default='A', choices=['A', 'B'])
    ap.add_argument('--until', type=float)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    p = build(a.opening)
    if a.until:
        p['duration'] = a.until
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, len(p['segs']), 'segs', len(p['subsV4']), 'subs')
