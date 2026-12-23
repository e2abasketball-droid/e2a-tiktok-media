#!/usr/bin/env python3
"""E2A ORIGINALS EP02 - THE IVERSON CUT **V3** (owner brief 2026-12-14 16:54Z: world-class sports editing, premium art direction,
new sports typography, audio rebalancing). LESS NOISE, MORE INTENTION.

Same voice take, music, script and voice placement as V1/V2. V2 (_gen-ivcut-cinematic-v2.py) is untouched.
V3 decisions (see docs/E2A_Iverson_V3_Visual_Improvements.md):
  * NO automatic photo zoom: every still is a static composition. ONE motivated push in the whole film (the face, "highlights").
  * movement comes from masks and typography (mask reveals, depth typography behind the player, headline reveals)
  * typography system B (Barlow Condensed display + Barlow Semi Condensed text), Subtitles V4 (white, 3 levels, 56-72 px)
  * reserved zones (1080x1920): editorial titles 200-480 (or 1010-1360 in poster compositions), subtitles 1330-1500,
    player identification = court-anchored marks in the 3D, real-game info one discreet kicker line above the picture
  * no flashes, no grain, letterbox once (second hook), photos graded per source, 3D plates graded calmer (tone)
  * signature transitions: HISTORY -> PLAYBOOK (the cut line drawn over the poster becomes the 3D trail),
    THEORY -> REALITY (the gold trail continues over the real-game freeze), PLAYER -> LEGACY (the play's line drawn by the athlete)
  * new close: no court callback; a minimal legacy composition (number, athlete, the cut line, white type, discreet CTA)

  python3 tactical/episodes/ivcut/_gen-ivcut-cinematic-v3.py --out /tmp/iv3/props-v3.json [--typo A|B|C] [--frame A|B] [--until S]
"""
import argparse, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = json.load(open(os.path.join(HERE, 'E2A_Iverson_V3_Audio_Spec.json')))
WORDS = json.load(open(os.path.join(HERE, 'voice', 'ivcut-main.words.json')))
PLATES, BRAND, COMP = 'ivcut/plates_v3.mp4', 'brand/e2a-logo-2026.png', 'ivcut/v2/comp.mp4'
FINALS, MVP, COMMONS = ('ivcut/photo_finals_2001.jpg', 1365, 2048), ('ivcut/photo_mvp_2001.jpg', 1250, 700), ('ivcut/photo_commons_2009.jpg', 2622, 2357)
CUT_FINALS = 'ivcut/v2/E2A_Iverson_Hero_Cutout_v2.png'       # 869x1908 from FINALS at (134,108)
CUT_COMMONS = 'ivcut/v2/E2A_Iverson_Commons_Cutout_v2.png'   # 630x1020 from COMMONS at (520,80)
TAG = 'INTERNAL PREVIEW · UNLICENSED GAME FOOTAGE · PHOTO + MUSIC RIGHTS PENDING'
RED, GOLD, CYAN, WHITE = '#E31837', '#C9A24D', '#5CC8FF', '#FFFFFF'
THEME = {'accent': RED, 'bg0': '#2A0A10', 'bg1': '#100709', 'bg2': '#050506', 'stroke': '227,24,55', 'rule': RED}
CREDIT_CC = 'Photo: Kevin Burkett, CC BY-SA 2.0'
SRC_NBA = 'NBA broadcast via a Basketball Minds compilation · not licensed · internal preview'
SRC_EL = 'EuroLeague broadcast via a Basketball Minds compilation · not licensed · internal preview'
DUR = 64.0
PLATE_TONE = {'b': 0.93, 's': 0.9}                           # 3D grade: calmer parquet, same look in every 3D shot
G_FINALS, G_MVP, G_COMMONS = {'c': 1.06, 's': 0.92, 'b': 0.98}, {'c': 1.05, 's': 0.9}, {'c': 1.06, 's': 0.94, 'b': 0.96}   # per-source photo grade
r3 = lambda x: round(x, 3)

# subtitle groups: natural phrases, manual line breaks (max 2 lines), level 2 = key phrase (bigger / bolder, still white)
GROUPS = [('Most players leave their name', 1), ('in the history books.', 1), ('Allen Iverson left his', 1), ('in the playbook.', 2), ('Six feet tall.', 1),
          ('League MVP.', 1), ('And the heart\nof Philadelphia.', 1), ('But his impact\non basketball', 1), ('went far beyond', 1), ('what he could do\nwith the ball.', 1),
          ('Watch what happens', 1), ('before he even\ntouches it.', 1), ('Two screens.', 1), ('One explosive cut.', 1), ('The guard moves across\nthe top of the key,', 1),
          ('using both teammates', 1), ('to escape his defender.', 1), ("That's the Iverson Cut.", 1), ("But here's what makes it\neven smarter.", 1),
          ('The player making the cut', 1), ("doesn't always need\nto receive the ball.", 1), ('As the defense shifts,', 1), ('one screener opens up,', 1),
          ('while the other cuts\nto the basket.', 1), ('One movement creates\nanother opportunity.', 2), ("That's the beauty\nof basketball.", 1),
          ("Iverson didn't just\nleave us highlights.", 1), ('He left us a play.', 2)]


def edit_t(t):
    for a, b, off in SPEC['voice']['chunks']:
        if a - 1e-6 <= t <= b + 1e-6:
            return t + off
    if t > SPEC['voice']['chunks'][-1][1]:
        return t + SPEC['voice']['chunks'][-1][2]
    raise ValueError(t)


def subs(skip):
    out, i = [], 0
    for g, lvl in GROUPS:
        n = len(g.split())
        ws = WORDS[i:i + n]; i += n
        d = {'from': r3(edit_t(ws[0]['start']) - 0.06), 'to': r3(edit_t(ws[-1]['end']) + 0.35), 'text': g}
        if lvl == 2:
            d['level'] = 2
        out.append(d)
    assert i == len(WORDS), (i, len(WORDS))
    for a, b in zip(out, out[1:]):
        a['to'] = min(a['to'], b['from'])
    return [s for s in out if not any(a - 0.1 <= s['from'] < b for a, b in skip)]


def still(fr, to, ph, **kw):
    d = {'type': 'still', 'from': r3(fr), 'to': r3(to), 'src': ph[0], 'srcW': ph[1], 'srcH': ph[2]}
    d.update(kw)
    return d


def plate(fr, to, srcFrom, **kw):
    d = {'type': 'plate', 'from': r3(fr), 'to': r3(to), 'src': PLATES, 'srcFrom': r3(srcFrom), 'tone': PLATE_TONE, 'grade': 0.02}
    d.update(kw)
    return d


def real(fr, to, srcT, frame, **kw):
    d = {'type': 'video', 'from': r3(fr), 'to': r3(to), 'src': COMP, 'srcW': 1642, 'srcH': 830, 'srcT': srcT, 'frame': frame, 'grade': 0.03}
    d.update(kw)
    return d


pt = lambda e: e - 18.15           # edit -> plate time (contiguous body 20.6-54.75)
ISO_COMMONS = {'cutout': CUT_COMMONS, 'x': 520, 'y': 80, 'w': 630, 'h': 1020}


def build(frame_opt='A', trial=False):
    segs, titles, trails, marks, bars, stamps = [], [], [], [], [], []
    # ------------------------------------------------------------ HOOK 0-6.0: the archive page (static; the headline and the photo are revealed by masks)
    if not trial:
        segs.append({'type': 'photo', 'from': 0.0, 'to': 3.45, 'src': MVP[0], 'srcW': MVP[1], 'srcH': MVP[2], 'style': 'press', 'cx': 640, 'zoom': 1.0,
                     'kicker': 'E2A ORIGINALS · ARCHIVE', 'date': '2000-01', 'headline': ['THE HISTORY', 'BOOKS.'], 'book': {'page': '76', 'chapter': 'THE ANSWER'}, 'mono': 1.0})
        # poster: static cut-out, number and title revealed by masks (no zoom); the cut line is drawn across it -> the 3D trail (HISTORY -> PLAYBOOK)
        segs.append({'type': 'poster', 'from': 3.45, 'to': 6.0, 'cutout': CUT_FINALS, 'cutAspect': 869 / 1908, 'cutH': 1480, 'cutCX': 650, 'cutY': 250, 'num': '3',
                     'at': {'num': 3.45, 'cut': 3.5, 'title': 3.95, 'name': 3.7}, 'title': ['THE', 'ANSWER.'], 'name': 'ALLEN IVERSON'})
    else:   # TRIAL opening (very different): hero poster FIRST (who), then the archive page turns into THE PLAYBOOK (what)
        segs.append({'type': 'poster', 'from': 0.0, 'to': 3.45, 'cutout': CUT_FINALS, 'cutAspect': 869 / 1908, 'cutH': 1480, 'cutCX': 650, 'cutY': 250, 'num': '3',
                     'at': {'num': 0.0, 'cut': 0.05, 'title': 0.5, 'name': 0.25}, 'title': ['THE', 'ANSWER.'], 'name': 'ALLEN IVERSON'})
        segs.append({'type': 'photo', 'from': 3.45, 'to': 6.0, 'src': MVP[0], 'srcW': MVP[1], 'srcH': MVP[2], 'style': 'press', 'cx': 640, 'zoom': 1.0,
                     'kicker': 'E2A ORIGINALS · ARCHIVE', 'date': '2000-01', 'headline': ['THE', 'PLAYBOOK.'], 'book': {'page': '76', 'chapter': 'THE ANSWER'}, 'mono': 1.0})
    trails.append({'from': 5.05, 'to': 6.02, 'draw': [5.1, 5.95], 'pts': [[60, 900], [330, 870], [540, 835], [760, 785], [1020, 720]], 'width': 10, 'color': GOLD,
                   'dots': [[430, 855], [650, 810]]})
    segs.append(plate(6.0, 8.45, 0.0))
    titles.append({'from': 6.88, 'to': 8.4, 'lines': ['THE IVERSON', 'CUT'], 'accent': [1], 'y': 210, 'size': 150})
    # ------------------------------------------------------------ MVP 8.45-15.13: three editorial events, no zoom
    segs.append(still(8.45, 9.62, COMMONS, cx=1180, cy=1178, grade=G_COMMONS, credit=CREDIT_CC, shade=0.55))                       # six feet tall: a small man, a big arena
    segs.append(still(9.62, 12.2, MVP, box={'x': 0, 'y': 400, 'w': 1080, 'h': 900}, cx=640, cy=330, grade=G_MVP, reveal={'at': 9.62, 'dur': 0.55, 'mode': 'up'}, bg='#070608'))
    titles.append({'from': 9.75, 'to': 12.15, 'lines': ['MVP 2001'], 'y': 230, 'size': 130})
    segs.append(still(12.2, 15.13, COMMONS, cx=835, cy=736, zoom=1.6, grade=G_COMMONS, credit=CREDIT_CC,
                      isolate=dict(ISO_COMMONS, at=12.2, dim=0.45), depth={'text': 'PHILADELPHIA', 'at': 12.35, 'x': 0, 'y': 330, 'size': 172, 'color': RED, 'align': 'center'}, shade=0.5))
    # ------------------------------------------------------------ BEFORE THE BALL 15.13-20.6: impact (three photos, one grid) -> the player alone -> the line into the court
    segs.append({'type': 'panels', 'from': 15.13, 'to': 17.8, 'bg': '#060607', 'panels': [
        {'src': FINALS[0], 'srcW': FINALS[1], 'srcH': FINALS[2], 'box': {'x': 60, 'y': 300, 'w': 470, 'h': 980}, 'cx': 640, 'cy': 980, 'at': 15.15, 'mode': 'up', 'grade': G_FINALS},
        {'src': MVP[0], 'srcW': MVP[1], 'srcH': MVP[2], 'box': {'x': 550, 'y': 300, 'w': 470, 'h': 480}, 'cx': 380, 'cy': 330, 'at': 15.5, 'mode': 'left', 'grade': G_MVP},
        {'src': COMMONS[0], 'srcW': COMMONS[1], 'srcH': COMMONS[2], 'box': {'x': 550, 'y': 800, 'w': 470, 'h': 480}, 'cx': 814, 'cy': 240, 'zoom': 4.0, 'at': 15.85, 'mode': 'left', 'grade': G_COMMONS}]})
    segs.append(still(17.8, 20.6, COMMONS, cx=835, cy=873, zoom=1.35, grade=G_COMMONS, isolate=dict(ISO_COMMONS, at=17.85, dim=0.86), credit=CREDIT_CC))
    trails.append({'from': 19.6, 'to': 20.62, 'draw': [19.65, 20.5], 'pts': [[560, 1215], [760, 1190], [960, 1150], [1080, 1130]], 'width': 9, 'color': GOLD})
    # ------------------------------------------------------------ THE CLASSIC 20.6-32.0 (V3 plates: screen 1 -> screen 2 -> defender -> passing window)
    segs.append(plate(20.6, 32.0, pt(20.6)))
    titles += [{'from': 22.65, 'to': 23.55, 'lines': ['TWO SCREENS.'], 'y': 230, 'size': 130},
               {'from': 23.55, 'to': 25.05, 'lines': ['ONE EXPLOSIVE CUT.'], 'y': 230, 'size': 118}]
    titles.append({'from': 30.45, 'to': 32.0, 'lines': ['THE IVERSON', 'CUT'], 'accent': [1], 'y': 210, 'size': 150})
    # ------------------------------------------------------------ REAL GAME PROOF 32.0-34.75 (THEORY -> REALITY: the gold trail continues over the freeze)
    if frame_opt == 'A':     # premium broadcast frame: whole picture, one discreet kicker, source line
        JF = {'y': 600, 'zoom': 1.35, 'cx': 810, 'kicker': 'NBA · UTAH JAZZ · THE CLASSIC CUT', 'source': SRC_NBA, 'minimal': True}
        s, left, top = 1080 / 1642 * 1.35, 540 - 810 * (1080 / 1642 * 1.35), 600
    else:                    # B: tracked vertical reframe (kept as a lab option: it cannot keep the passer and screen 2 in frame)
        JF = None
        s, left, top = 1920 / 830, 0, 0
    P = lambda x, y: [r3(left + x * s), r3(top + y * s)]
    segs.append(real(32.0, 32.7, 35.9, JF) if JF else dict(real(32.0, 32.7, 35.9, None), cx=[[32.0, 900], [32.7, 790]], cy=500))
    fz = len(segs)
    segs.append(real(32.7, 33.75, 36.6, JF, freeze=True) if JF else dict(real(32.7, 33.75, 36.6, None, freeze=True), cx=790, cy=600))
    segs.append(real(33.75, 34.75, 36.6, JF) if JF else dict(real(33.75, 34.75, 36.6, None), cx=[[33.75, 790], [34.75, 560]], cy=650))
    if JF:
        trails.append({'from': 32.72, 'to': 33.75, 'draw': [32.75, 33.25], 'pts': [P(940, 505), P(860, 570), P(787, 630)], 'width': 7, 'color': GOLD})
        marks += [{'type': 'ring', 'thin': True, 'from': 32.78, 'to': 33.75, 'seg': fz, 'x': 787, 'y': 632, 'r': 36, 'color': WHITE, 'label': 'CUTTER', 'labelDy': 62},
                  {'type': 'ring', 'thin': True, 'from': 33.0, 'to': 33.75, 'seg': fz, 'x': 680, 'y': 592, 'r': 36, 'color': GOLD, 'label': '1', 'labelDy': -24},
                  {'type': 'ring', 'thin': True, 'from': 33.18, 'to': 33.75, 'seg': fz, 'x': 292, 'y': 802, 'r': 36, 'color': GOLD, 'label': '2', 'labelDy': -24},
                  {'type': 'ring', 'thin': True, 'from': 33.36, 'to': 33.75, 'seg': fz, 'x': 822, 'y': 572, 'r': 30, 'color': CYAN}]
    # ------------------------------------------------------------ SECOND HOOK 34.75: freeze (no flash) + letterbox + white typography + music dip
    segs.append(plate(34.75, 35.6, pt(35.6), freeze=True, mono=0.75))
    bars.append({'from': 34.75, 'to': 36.9, 'h': 150})
    titles.append({'from': 34.85, 'to': 36.9, 'lines': ['EVEN', 'SMARTER.'], 'y': 230, 'size': 150})
    # ------------------------------------------------------------ THE VARIATION 35.6-51.1 (focus shift O2 -> O4 -> O5 in the plates; no digital zoom)
    segs.append(plate(35.6, 51.1, pt(35.6)))
    # ------------------------------------------------------------ REAL GAME 2 51.1-55.04: modern EuroLeague application (0.9x, cut before the attempt)
    segs.append(real(51.1, 55.04, 13.8, {'y': 600, 'zoom': 1.2, 'cx': 800, 'kicker': 'EUROLEAGUE · A MODERN APPLICATION', 'source': SRC_EL, 'minimal': True}, rate=0.9))
    # ------------------------------------------------------------ CLOSE 55.04-64: ONE motivated push (the face, "highlights") -> PLAYER -> LEGACY
    segs.append(still(55.04, 58.35, MVP, cx=780, cy=290, grade={'c': 1.05, 's': 0.75}, shade=0.45,
                      push={'a': 55.04, 'b': 58.35, 'z0': 1.3, 'z1': 1.5, 'cx1': 800, 'why': 'the only push of the film: towards his face on the emotional line'}))
    segs.append({'type': 'legacy', 'from': 58.35, 'to': DUR, 'cutout': CUT_FINALS, 'cutAspect': 869 / 1908, 'cutH': 1250, 'cutCX': 760, 'cutY': 170, 'num': '3',
                 'path': [[80, 1100], [330, 1060], [540, 1010], [760, 940], [1000, 860]], 'dots': [[430, 1040], [650, 975]],
                 'at': {'cut': 58.35, 'path': [58.5, 60.1], 'lines': 58.45, 'cta': 61.0}, 'lines': ['HE LEFT US', 'A PLAY.'],
                 'cta': 'FOLLOW FOR MORE EUROPEAN BASKETBALL', 'brand': BRAND, 'credit': 'Photos: rights pending · ' + CREDIT_CC})
    skip = [(1.7, 1.8)] if not trial else []
    skip += [(22.6, 24.0), (30.4, 30.6), (34.7, 34.8), (58.3, 58.5)]
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': subs(skip), 'titles': titles, 'trails': trails, 'marks': marks, 'bars': bars, 'stamps': stamps,
            'theme': THEME, 'previewTag': TAG, 'previewAll': True, 'subY': 1330, 'typo': 'B'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--typo', default='B', choices=['A', 'B', 'C'])
    ap.add_argument('--frame', default='A', choices=['A', 'B'])
    ap.add_argument('--until', type=float)
    ap.add_argument('--public', action='store_true', help='no preview tag; credit only the CC photo (owner order to publish)')
    ap.add_argument('--trial', action='store_true', help='very different trial-reel opening (poster first, playbook page)')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    p = build(a.frame, trial=a.trial)
    if a.public:
        p['previewTag'] = None; p['previewAll'] = False
        for sg in p['segs']:
            if sg.get('type') == 'legacy':
                sg['credit'] = CREDIT_CC
    p['typo'] = a.typo
    if a.until:
        p['duration'] = a.until
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, len(p['segs']), 'segs', len(p['subsV4']), 'subs')
