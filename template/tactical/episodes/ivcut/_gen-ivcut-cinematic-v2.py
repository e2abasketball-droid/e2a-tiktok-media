#!/usr/bin/env python3
"""E2A ORIGINALS EP02 - THE IVERSON CUT **V2** cinematic edit (owner directive 2026-12-14 12:26Z, "extreme cinematic editing").

Same voice take, same owner music, same script and voice placement as V1 (E2A_Iverson_V2_Audio_Spec.json chunks = V1 chunks).
Changes vs V1 (_gen-ivcut-cinematic.py, kept untouched):
  * openings A/B/C rebuilt (faster cutting, flashes on the music, real images in B), HISTORY BOOKS = E2A archive book page
  * MVP: tilt-up "six feet tall" -> face push + LEAGUE MVP -> full photo breath with letterbox (music-only)
  * Philadelphia 12.2-20.6 split in five shots, each with one function (identity, #3, face, MVP face, isolation -> 3D trail)
  * 3D = V2 plates (_gen-ivcut-plates-v2.py: SCREEN 1 / SCREEN 2 tags, DEFENDER pin, focus, proportional window)
  * REAL GAME PROOF (option A) 32.0-34.75: Utah Jazz classic cut, live -> freeze with telestration -> live (no outcome shown)
  * second hook 34.75: freeze + flash + letterbox + white typography + music dip (automation) -> focus shift in the 3D
  * 51.1-54.6: EuroLeague real application (Barcelona, Palau) replaces the 3D stand-in, cut before the attempt (no outcome)
  * new close: MVP face -> isolation -> HE LEFT US A PLAY -> overhead 3D callback with title + CTA + small brand
  * subtitles V3: 56 px, weight 700, gentle rise, white only (E2A Minimal White Subtitle Standard)
Real footage = screen recording of a Basketball Minds compilation (NBA / EuroLeague broadcasts): NOT LICENSED -> internal preview.

  python3 tactical/episodes/ivcut/_gen-ivcut-cinematic-v2.py --opening A --out /tmp/iv2/props-v2.json
  python3 tactical/episodes/ivcut/_gen-ivcut-cinematic-v2.py --opening B --until 10 --out /tmp/iv2/props-openB.json
"""
import argparse, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = json.load(open(os.path.join(HERE, 'E2A_Iverson_V2_Audio_Spec.json')))
WORDS = json.load(open(os.path.join(HERE, 'voice', 'ivcut-main.words.json')))
PLATES, BRAND, COMP = 'ivcut/plates_v2.mp4', 'brand/e2a-logo-2026.png', 'ivcut/v2/comp.mp4'
FINALS, MVP, COMMONS = ('ivcut/photo_finals_2001.jpg', 1365, 2048), ('ivcut/photo_mvp_2001.jpg', 1250, 700), ('ivcut/photo_commons_2009.jpg', 2622, 2357)
CUT_FINALS = 'ivcut/v2/E2A_Iverson_Hero_Cutout_v2.png'       # 869x1908 from FINALS at (134,108); alpha eroded 1 px (no halo)
CUT_COMMONS = 'ivcut/v2/E2A_Iverson_Commons_Cutout_v2.png'   # 630x1020 from COMMONS at (520,80)
TAG = 'INTERNAL PREVIEW · UNLICENSED GAME FOOTAGE · PHOTO + MUSIC RIGHTS PENDING'
THEME = {'accent': '#E31837', 'bg0': '#3A0A12', 'bg1': '#14080C', 'bg2': '#050507', 'stroke': '227,24,55', 'rule': '#E31837'}
CREDIT_CC = 'Photo: Kevin Burkett, CC BY-SA 2.0 (Wikimedia Commons)'
GOLD, CYAN, WHITE = '#C9A24D', '#3FD3F2', '#FFFFFF'
SRC_NBA = 'Source: NBA broadcast via a Basketball Minds compilation · not licensed · internal preview'
SRC_EL = 'Source: EuroLeague broadcast via a Basketball Minds compilation · not licensed · internal preview'
DUR = 64.0
r3 = lambda x: round(x, 3)

GROUPS = ['Most players leave their name', 'in the history books.', 'Allen Iverson left his', 'in the playbook.', 'Six feet tall.', 'League MVP.',
          'And the heart of Philadelphia.', 'But his impact on basketball', 'went far beyond', 'what he could do with the ball.', 'Watch what happens',
          'before he even touches it.', 'Two screens.', 'One explosive cut.', 'The guard moves across the top of the key,', 'using both teammates',
          'to escape his defender.', "That's the Iverson Cut.", "But here's what makes it even smarter.", 'The player making the cut', "doesn't always need to receive the ball.",
          'As the defense shifts,', 'one screener opens up,', 'while the other cuts to the basket.', 'One movement creates another opportunity.',
          "That's the beauty of basketball.", "Iverson didn't just leave us highlights.", 'He left us a play.']


def edit_t(t):
    for a, b, off in SPEC['voice']['chunks']:
        if a - 1e-6 <= t <= b + 1e-6:
            return t + off
    if t > SPEC['voice']['chunks'][-1][1]:
        return t + SPEC['voice']['chunks'][-1][2]
    raise ValueError(t)


def subs(skip):
    out, i = [], 0
    for g in GROUPS:
        n = len(g.split())
        ws = WORDS[i:i + n]; i += n
        out.append({'from': r3(edit_t(ws[0]['start']) - 0.06), 'to': r3(edit_t(ws[-1]['end']) + 0.35), 'text': g})
    assert i == len(WORDS), (i, len(WORDS))
    for a, b in zip(out, out[1:]):
        a['to'] = min(a['to'], b['from'])
    return [s for s in out if not any(a - 0.1 <= s['from'] < b for a, b in skip)]


def photo(fr, to, ph, **kw):
    d = {'type': 'photo', 'from': r3(fr), 'to': r3(to), 'src': ph[0], 'srcW': ph[1], 'srcH': ph[2]}
    d.update(kw)
    return d


def plate(fr, to, srcFrom, **kw):
    d = {'type': 'plate', 'from': r3(fr), 'to': r3(to), 'src': PLATES, 'srcFrom': r3(srcFrom)}
    d.update(kw)
    return d


def real(fr, to, srcT, frame, **kw):
    d = {'type': 'video', 'from': r3(fr), 'to': r3(to), 'src': COMP, 'srcW': 1642, 'srcH': 830, 'srcT': srcT, 'frame': frame, 'grade': 0.05}
    d.update(kw)
    return d


def pt(e):  # edit time -> plate time (contiguous body 20.6-54.75, plates-meta)
    return e - 18.15


ISO_FINALS = {'cutout': CUT_FINALS, 'x': 134, 'y': 108, 'w': 869, 'h': 1908}
ISO_COMMONS = {'cutout': CUT_COMMONS, 'x': 520, 'y': 80, 'w': 630, 'h': 1020}
HOOK_TRAIL = {'from': 5.1, 'to': 6.05, 'draw': [5.15, 5.95], 'pts': [[110, 1180], [330, 1150], [540, 1110], [760, 1050], [980, 970]], 'width': 16,
              'dots': [[430, 1080], [650, 1020]]}
PHILLY_TRAIL = {'from': 19.6, 'to': 20.62, 'draw': [19.65, 20.5], 'pts': [[980, 1250], [760, 1200], [540, 1160], [330, 1100], [110, 1020]], 'width': 16,
                'dots': [[650, 1185], [430, 1130]]}
BOOK = dict(style='press', kicker='E2A ORIGINALS · ARCHIVE', date='2000-01', headline=['THE HISTORY', 'BOOKS.'], book={'page': '76', 'chapter': 'THE ANSWER'},
            mono=1.0, grain=0.3)


def hero_intro(fr, to, at):
    return {'type': 'hero', 'variant': 'intro', 'from': fr, 'to': to, 'cutout': CUT_FINALS, 'num': '3', 'cutAspect': 869 / 1908,
            'cutH': 1700, 'at': at, 'title': ['ALLEN', 'IVERSON'], 'name': 'THE ANSWER'}


def build(opening='A'):
    segs, emph, titles, chips, trails, marks, flashes, bars, stamps = [], [], [], [], [], [], [], [], []
    # ------------------------------------------------------------ HOOK 0-8.45
    if opening == 'A':      # editorial historical, cut on the music: #3 detail -> MVP -> archive book page -> hero -> playbook (3D)
        segs.append(photo(0.0, 0.95, FINALS, cx=[[0, 650], [0.95, 655]], cy=[[0, 930], [0.95, 900]], zoom=[[0, 2.3], [0.95, 2.6]], mono=0.6, grain=0.22))
        segs.append(photo(0.95, 1.75, MVP, cx=[[0.95, 620], [1.75, 660]], cy=[[0.95, 320], [1.75, 300]], zoom=[[0.95, 1.15], [1.75, 1.3]], mono=0.8, grain=0.2))
        flashes.append({'t': 0.95, 'dur': 0.14, 'o': 0.35})
        segs.append(photo(1.75, 3.45, MVP, cx=[[1.75, 600], [3.45, 680]], zoom=[[1.75, 1.0], [3.45, 1.08]], **BOOK))
        segs.append(hero_intro(3.45, 6.0, {'num': 3.45, 'cut': 3.55, 'sweep': 4.2, 'title': 3.8, 'name': 4.7}))
        flashes.append({'t': 3.45, 'dur': 0.18, 'o': 0.45})
    elif opening == 'B':    # more real images: the real cut opens the film, then the archive and the hero
        segs.append(real(0.0, 1.75, 35.9, None, cx=[[0, 930], [0.7, 800], [1.3, 650], [1.75, 590]], cy=[[0, 470], [1.75, 620]], zoom=[[0, 1.0], [1.75, 1.08]]))
        segs[-1].pop('frame')
        segs.append(photo(1.75, 3.45, MVP, cx=[[1.75, 600], [3.45, 680]], zoom=[[1.75, 1.0], [3.45, 1.08]], **BOOK))
        flashes.append({'t': 1.75, 'dur': 0.14, 'o': 0.35})
        segs.append(hero_intro(3.45, 6.0, {'num': 3.45, 'cut': 3.55, 'sweep': 4.2, 'title': 3.8, 'name': 4.7}))
    else:                   # C: cinematic Iverson + kinetic typography -> tactical transition
        segs.append(hero_intro(0.0, 3.45, {'num': 0.0, 'cut': 0.1, 'sweep': 0.8, 'title': 99, 'name': 99}))
        emph.append({'from': 1.75, 'to': 3.4, 'text': 'HISTORY BOOKS', 'y': 300, 'size': 150, 'mode': 'track'})
        segs.append(photo(3.45, 6.0, FINALS, cx=[[3.45, 700], [6.0, 720]], cy=[[3.45, 1050], [6.0, 950]], zoom=[[3.45, 1.0], [6.0, 1.1]], grain=0.15,
                          isolate=dict(ISO_FINALS, at=3.7, dim=0.6)))
        titles.append({'from': 3.75, 'to': 5.7, 'lines': ['ALLEN', 'IVERSON'], 'accent': [1], 'y': 200, 'size': 150, 'kicker': 'THE ANSWER'})
        flashes.append({'t': 3.45, 'dur': 0.18, 'o': 0.45})
    emph.append({'from': 5.72, 'to': 6.85, 'text': 'IN THE PLAYBOOK.', 'y': 1290, 'size': 118, 'tone': 'yellow'})
    trails.append(HOOK_TRAIL)
    segs.append(plate(6.0, 8.45, 0.0))
    titles.append({'from': 6.88, 'to': 8.4, 'lines': ['THE IVERSON', 'CUT'], 'accent': [1], 'y': 200, 'size': 150})
    # ------------------------------------------------------------ MVP 8.45-12.2
    segs.append(photo(8.45, 9.62, FINALS, cx=700, cy=[[8.45, 1500], [9.62, 560]], zoom=[[8.45, 1.55], [9.62, 1.6]], grain=0.1))   # "six feet tall": tilt-up
    segs.append(photo(9.62, 11.0, MVP, cx=[[9.62, 640], [11.0, 700]], cy=[[9.62, 300], [11.0, 290]], zoom=[[9.62, 1.1], [11.0, 1.22]], grain=0.1))
    flashes.append({'t': 9.62, 'dur': 0.16, 'o': 0.4})
    titles.append({'from': 9.75, 'to': 11.0, 'lines': ['LEAGUE', 'MVP'], 'accent': [1], 'y': 210, 'size': 160, 'kicker': 'THE ANSWER · 2001'})
    segs.append(photo(11.0, 12.2, MVP, cx=[[11.0, 330], [12.2, 380]], cy=[[11.0, 330], [12.2, 320]], zoom=[[11.0, 1.0], [12.2, 1.06]], grain=0.1))   # music-only breath: the trophy hand-over
    bars.append({'from': 11.0, 'to': 12.25, 'h': 130})
    # ------------------------------------------------------------ PHILADELPHIA 12.2-20.6 (five shots, one function each)
    segs.append(photo(12.2, 14.0, COMMONS, cx=[[12.2, 1310], [14.0, 1260]], cy=[[12.2, 1700], [14.0, 1560]], zoom=[[12.2, 1.0], [14.0, 1.1]], credit=CREDIT_CC))
    segs.append(photo(14.0, 15.15, FINALS, cx=[[14.0, 640], [15.15, 650]], cy=[[14.0, 960], [15.15, 920]], zoom=[[14.0, 2.4], [15.15, 2.7]], grain=0.12))  # #3
    flashes.append({'t': 14.0, 'dur': 0.12, 'o': 0.3})
    segs.append(photo(15.15, 17.4, COMMONS, cx=[[15.15, 1050], [17.4, 830]], cy=[[15.15, 1000], [17.4, 430]], zoom=[[15.15, 1.25], [17.4, 2.1]], credit=CREDIT_CC))
    segs.append(photo(17.4, 19.0, MVP, cx=[[17.4, 800], [19.0, 810]], cy=[[17.4, 280], [19.0, 270]], zoom=[[17.4, 1.35], [19.0, 1.55]], mono=0.45, grain=0.15))
    segs.append(photo(19.0, 20.6, FINALS, cx=[[19.0, 700], [20.6, 700]], cy=[[19.0, 1050], [20.6, 980]], zoom=[[19.0, 1.0], [20.6, 1.08]], grain=0.12,
                      isolate=dict(ISO_FINALS, at=19.15, dim=0.6)))
    trails.append(PHILLY_TRAIL)
    # ------------------------------------------------------------ THE CLASSIC 20.6-32.0 (V2 plates s1 c1 c2 c3)
    segs.append(plate(20.6, 32.0, pt(20.6)))
    emph += [{'from': 22.65, 'to': 23.55, 'text': 'TWO SCREENS.', 'y': 230, 'size': 130},
             {'from': 23.55, 'to': 25.05, 'text': 'ONE EXPLOSIVE CUT.', 'y': 230, 'size': 112}]
    titles.append({'from': 30.45, 'to': 32.0, 'lines': ['THE IVERSON', 'CUT'], 'accent': [1], 'y': 200, 'size': 150})
    # ------------------------------------------------------------ REAL GAME PROOF 32.0-34.75 (option A: the classic cut in a real game)
    JF = {'y': 600, 'zoom': 1.35, 'cx': 810, 'kicker': 'REAL GAME · THE CLASSIC CUT', 'label': 'NBA · UTAH JAZZ OFFENSE', 'source': SRC_NBA}
    segs.append(real(32.0, 32.7, 35.9, JF))
    fz = len(segs)
    segs.append(real(32.7, 33.75, 36.6, JF, freeze=True))
    segs.append(real(33.75, 34.75, 36.6, JF))
    flashes.append({'t': 32.7, 'dur': 0.12, 'o': 0.3})
    marks += [{'type': 'ring', 'from': 32.72, 'to': 33.75, 'seg': fz, 'x': 787, 'y': 630, 'r': 40, 'color': WHITE, 'label': 'CUTTER', 'labelDy': 70},
              {'type': 'ring', 'from': 32.92, 'to': 33.75, 'seg': fz, 'x': 680, 'y': 592, 'r': 40, 'color': GOLD, 'label': 'SCREEN 1', 'labelDy': -40, 'labelDx': -70},
              {'type': 'ring', 'from': 33.12, 'to': 33.75, 'seg': fz, 'x': 292, 'y': 802, 'r': 40, 'color': GOLD, 'label': 'SCREEN 2', 'labelDy': -40, 'labelDx': 40},
              {'type': 'ring', 'from': 33.32, 'to': 33.75, 'seg': fz, 'x': 822, 'y': 572, 'r': 34, 'color': CYAN, 'label': 'DEFENDER', 'labelDy': -30, 'labelDx': 150}]
    # ------------------------------------------------------------ SECOND HOOK 34.75 (freeze + flash + letterbox + white typography; music dip in automation)
    segs.append(plate(34.75, 35.6, pt(35.6), freeze=True, mono=0.7, zoom=1.06))
    flashes.append({'t': 34.75, 'dur': 0.2, 'o': 0.5})
    bars.append({'from': 34.75, 'to': 36.9, 'h': 150})
    titles.append({'from': 34.85, 'to': 36.9, 'lines': ['EVEN', 'SMARTER.'], 'y': 230, 'size': 150, 'kicker': 'THE VARIATION'})
    # ------------------------------------------------------------ THE VARIATION 35.6-51.1 (focus shift O2 -> O4 -> O5 in the plates)
    segs.append(plate(35.6, 51.1, pt(35.6), zoom=[[35.6, 1.04], [37.55, 1.13], [37.6, 1.0]], cy=1000))
    emph.append({'from': 49.45, 'to': 51.05, 'text': 'ANOTHER OPPORTUNITY.', 'y': 230, 'size': 96})
    # ------------------------------------------------------------ REAL GAME 2 51.1-54.6: modern EuroLeague application (cut before the attempt)
    segs.append(real(51.1, 55.04, 13.8, rate=0.9, frame={'y': 600, 'zoom': 1.2, 'cx': 800, 'kicker': 'REAL GAME · EUROLEAGUE', 'label': 'ANOTHER APPLICATION', 'source': SRC_EL}))   # 0.9x: cut on the strongest accent (55.04) before the attempt
    # ------------------------------------------------------------ CLOSE 54.6-64: legacy, the music takes over
    segs.append(photo(55.04, 56.6, MVP, cx=[[55.04, 640], [56.6, 650]], cy=[[55.04, 300], [56.6, 280]], zoom=[[55.04, 1.3], [56.6, 1.6]], mono=0.3, grain=0.15))
    segs.append(photo(56.6, 58.35, FINALS, cx=[[56.6, 700], [58.35, 700]], cy=[[56.6, 900], [58.35, 800]], zoom=[[56.6, 1.05], [58.35, 1.2]], grain=0.12,
                      isolate=dict(ISO_FINALS, at=56.7, dim=0.65)))
    flashes.append({'t': 55.04, 'dur': 0.16, 'o': 0.35})
    segs.append({'type': 'hero', 'variant': 'outro', 'from': 58.35, 'to': 60.3, 'cutout': CUT_FINALS, 'num': '3', 'cutAspect': 869 / 1908,
                 'at': {'num': 58.35, 'cut': 58.4, 'sweep': 59.0, 'name': 99, 'lines': 58.45, 'cta': 99},
                 'name': 'ALLEN IVERSON', 'kicker': 'THE ANSWER', 'lines': ['HE LEFT US', 'A PLAY.']})
    flashes.append({'t': 58.35, 'dur': 0.18, 'o': 0.4})
    segs.append(plate(60.3, 62.7, 0.05))
    segs.append(plate(62.7, DUR, 2.4, freeze=True))
    titles.append({'from': 60.35, 'to': DUR, 'lines': ['THE IVERSON CUT'], 'accent': [], 'y': 200, 'size': 116})
    chips.append({'from': 61.07, 'to': DUR, 'text': 'FOLLOW FOR MORE EUROPEAN BASKETBALL', 'y': 1540, 'size': 30})
    stamps.append({'from': 61.4, 'to': DUR, 'src': BRAND, 'x': 470, 'y': 1640, 'w': 140})
    chips.append({'from': 60.35, 'to': DUR, 'text': 'PHOTOS: RIGHTS PENDING · K. BURKETT CC BY-SA 2.0', 'y': 1860, 'size': 16})
    skip = [(1.7, 1.8), (3.6, 3.7), (5.7, 5.8), (9.5, 9.7), (22.6, 24.0), (30.4, 30.6), (34.7, 34.8), (58.3, 58.5)]
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subs': subs(skip), 'emph': emph, 'titles': titles, 'chips': chips, 'trails': trails, 'marks': marks,
            'flashes': flashes, 'bars': bars, 'stamps': stamps, 'theme': THEME, 'previewTag': TAG, 'previewAll': True,
            'subY': 1430, 'subSize': 56, 'subWeight': 700, 'subRise': True}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--opening', default='A', choices=['A', 'B', 'C'])
    ap.add_argument('--until', type=float)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    p = build(a.opening)
    if a.until:
        p['duration'] = a.until
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, len(p['segs']), 'segs', len(p['subs']), 'subs')
