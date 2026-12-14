#!/usr/bin/env python3
"""E2A ORIGINALS EP02 - THE IVERSON CUT, cinematic edit (owner directive 2026-12-14 00:46Z).

Builds the props of the E2ACinematic composition (src/cinematic/E2ACinematic.tsx) with the EP02 Philadelphia theme.
Audio is NOT in these props: it is the music-director mix B (E2A_Iverson_Audio_Spec.json), muxed afterwards. Voice placement
(edit time) = take time + chunk offset, read from the same spec, so subtitles follow the real take.
3D = one plate render of _gen-ivcut-plates.py (plates-meta map: edit window -> plate time).
Photos (gitignored, rights in the sources & rights report): Finals 2001 + MVP 2001 = agency photos, RIGHTS PENDING (internal
preview only); Commons 2009 = Kevin Burkett, CC BY-SA 2.0 (credited). No real game footage: the proof slot is a labelled 3D stand-in.

  python3 tactical/episodes/ivcut/_gen-ivcut-cinematic.py --opening A --out /tmp/iv/props-cine.json
  python3 tactical/episodes/ivcut/_gen-ivcut-cinematic.py --opening B --until 8.5 --out /tmp/iv/props-openB.json
"""
import argparse, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = json.load(open(os.path.join(HERE, 'E2A_Iverson_Audio_Spec.json')))
WORDS = json.load(open(os.path.join(HERE, 'voice', 'ivcut-main.words.json')))
PLATES, BRAND = 'ivcut/plates.mp4', 'brand/e2a-logo-2026.png'
FINALS, MVP, COMMONS = ('ivcut/photo_finals_2001.jpg', 1365, 2048), ('ivcut/photo_mvp_2001.jpg', 1250, 700), ('ivcut/photo_commons_2009.jpg', 2622, 2357)
CUT_FINALS = 'ivcut/E2A_Iverson_Hero_Cutout.png'           # 869x1908, from FINALS at (134,108)
CUT_COMMONS = 'ivcut/E2A_Iverson_Commons_Cutout.png'       # 630x1020, from COMMONS at (520,80)
TAG = 'INTERNAL PREVIEW · AGENCY PHOTO + MUSIC RIGHTS PENDING · 3D RECONSTRUCTION'
THEME = {'accent': '#E31837', 'bg0': '#3A0A12', 'bg1': '#14080C', 'bg2': '#050507', 'stroke': '227,24,55', 'rule': '#E31837'}
CREDIT_CC = 'Photo: Kevin Burkett, CC BY-SA 2.0 (Wikimedia Commons)'
DUR = 64.0
r3 = lambda x: round(x, 3)

# subtitle phrase groups (natural phrasing, 1-2 lines); must cover the 129 words of the take in order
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
    return [s for s in out if not any(a - 0.1 <= s['from'] < b for a, b in skip)]   # a group is hidden when it STARTS under typography


def photo(fr, to, ph, **kw):
    d = {'type': 'photo', 'from': r3(fr), 'to': r3(to), 'src': ph[0], 'srcW': ph[1], 'srcH': ph[2]}
    d.update(kw)
    return d


def plate(fr, to, srcFrom, **kw):
    d = {'type': 'plate', 'from': r3(fr), 'to': r3(to), 'src': PLATES, 'srcFrom': r3(srcFrom)}
    d.update(kw)
    return d


def pt(e):  # edit time -> plate time (contiguous body 20.6-54.75, see plates-meta)
    return e - 18.15


ISO_FINALS = {'cutout': CUT_FINALS, 'x': 134, 'y': 108, 'w': 869, 'h': 1908}
ISO_COMMONS = {'cutout': CUT_COMMONS, 'x': 520, 'y': 80, 'w': 630, 'h': 1020}
# hook trajectory (screen px): the horizontal cut past two screeners, drawn across the hero and continued by the 3D trail
HOOK_TRAIL = {'from': 5.15, 'to': 6.75, 'draw': [5.2, 6.3], 'pts': [[110, 1180], [330, 1150], [540, 1110], [760, 1050], [980, 970]], 'width': 16,
              'dots': [[430, 1080], [650, 1020]]}


def build(opening='A'):
    segs, emph, titles, chips, trails = [], [], [], [], []
    # ------------------------------------------------------------ HOOK 0-6.2 (three openings, same voice, same music)
    hero_intro = lambda fr, to, at: {'type': 'hero', 'variant': 'intro', 'from': fr, 'to': to, 'cutout': CUT_FINALS, 'num': '3', 'cutAspect': 869 / 1908,
                                     'cutH': 1700, 'at': at, 'title': ['ALLEN', 'IVERSON'], 'name': 'THE ANSWER'}
    if opening == 'A':      # archive -> history book -> hero reveal
        segs.append(photo(0.0, 1.75, FINALS, cx=[[0, 800], [1.75, 790]], cy=[[0, 520], [1.75, 500]], zoom=[[0, 1.25], [1.75, 1.4]], mono=0.55, grain=0.22))
        segs.append(photo(1.75, 3.3, MVP, style='press', kicker='THE HISTORY BOOKS', date='MAY 2001', headline=['THE HISTORY', 'BOOKS.'],
                          cx=[[1.75, 600], [3.3, 680]], zoom=[[1.75, 1.0], [3.3, 1.08]], mono=1.0, grain=0.3))
        segs.append(hero_intro(3.3, 6.2, {'num': 3.3, 'cut': 3.42, 'sweep': 4.1, 'title': 3.72, 'name': 4.7}))
    elif opening == 'B':    # editorial #3 + cut-out first, the history book second
        segs.append(hero_intro(0.0, 3.3, {'num': 0.0, 'cut': 0.12, 'sweep': 0.9, 'title': 99, 'name': 1.0}))
        emph.append({'from': 1.85, 'to': 3.25, 'text': 'HISTORY BOOKS', 'y': 300, 'size': 150, 'mode': 'track'})
        segs.append(photo(3.3, 6.2, MVP, cx=[[3.3, 560], [6.2, 790]], cy=[[3.3, 330], [6.2, 300]], zoom=[[3.3, 1.0], [6.2, 1.12]], mono=0.35, grain=0.18))
        titles.append({'from': 3.72, 'to': 6.15, 'lines': ['ALLEN', 'IVERSON'], 'accent': [1], 'y': 200, 'size': 150, 'kicker': 'THE ANSWER'})
    else:                   # C: the photo isolates the player, then the hero rises out of it
        segs.append(photo(0.0, 2.1, FINALS, cx=[[0, 700], [2.1, 720]], cy=[[0, 1100], [2.1, 900]], zoom=[[0, 1.0], [2.1, 1.12]], grain=0.15,
                          isolate=dict(ISO_FINALS, at=0.55, dim=0.55)))
        emph.append({'from': 1.1, 'to': 3.25, 'text': 'HISTORY BOOKS', 'y': 1380, 'size': 140, 'mode': 'track'})
        segs.append(photo(2.1, 3.3, MVP, style='press', kicker='THE HISTORY BOOKS', date='MAY 2001', headline=['THE HISTORY', 'BOOKS.'],
                          cx=[[2.1, 620], [3.3, 680]], zoom=[[2.1, 1.02], [3.3, 1.08]], mono=1.0, grain=0.3))
        segs.append(hero_intro(3.3, 6.2, {'num': 3.3, 'cut': 3.42, 'sweep': 4.1, 'title': 3.72, 'name': 4.7}))
    emph.append({'from': 5.75, 'to': 6.2, 'text': 'IN THE PLAYBOOK.', 'y': 1290, 'size': 118, 'tone': 'yellow'})
    trails.append(HOOK_TRAIL)
    # title on the music lift (6.9): the trajectory becomes THE IVERSON CUT
    segs.append(plate(6.2, 8.45, 0.2))
    titles.append({'from': 6.88, 'to': 8.4, 'lines': ['THE IVERSON', 'CUT'], 'accent': [1], 'y': 200, 'size': 150})
    # ------------------------------------------------------------ WHO HE WAS 8.45-20.6 (photos: three facts, one function each)
    segs.append(photo(8.45, 9.65, FINALS, cx=[[8.45, 690], [9.65, 690]], cy=[[8.45, 1150], [9.65, 1000]], zoom=[[8.45, 1.0], [9.65, 1.05]], grain=0.12))
    segs.append(photo(9.65, 12.2, MVP, cx=[[9.65, 600], [12.2, 800]], cy=[[9.65, 330], [12.2, 300]], zoom=[[9.65, 1.0], [12.2, 1.1]], grain=0.12))
    titles.append({'from': 10.05, 'to': 12.15, 'lines': ['LEAGUE', 'MVP'], 'accent': [1], 'y': 210, 'size': 160, 'kicker': '2000-01 SEASON'})
    segs.append(photo(12.2, 15.2, COMMONS, cx=[[12.2, 1310], [15.2, 1250]], cy=[[12.2, 1780], [15.2, 1600]], zoom=[[12.2, 1.0], [15.2, 1.12]], credit=CREDIT_CC))
    segs.append(photo(15.2, 20.6, COMMONS, cx=[[15.2, 1100], [17.2, 860], [20.6, 820]], cy=[[15.2, 1300], [17.2, 700], [20.6, 640]],
                      zoom=[[15.2, 1.15], [17.2, 1.6], [20.6, 1.85]], credit=CREDIT_CC, isolate=dict(ISO_COMMONS, at=18.9, dim=0.5)))
    # ------------------------------------------------------------ THE CLASSIC 20.6-34.8 (3D plates s1 c1 c2 c3)
    segs.append(plate(20.6, 51.1, pt(20.6)))
    emph += [{'from': 22.65, 'to': 23.85, 'text': 'TWO SCREENS.', 'y': 250, 'size': 140},
             {'from': 23.85, 'to': 25.05, 'text': 'ONE EXPLOSIVE CUT.', 'y': 250, 'size': 120}]
    chips += [{'from': 26.2, 'to': 27.7, 'index': '01', 'text': 'FIRST SCREEN', 'y': 250},
              {'from': 27.8, 'to': 29.7, 'index': '02', 'text': 'SECOND SCREEN', 'y': 250}]
    titles.append({'from': 30.95, 'to': 34.6, 'lines': ['THE IVERSON', 'CUT'], 'accent': [1], 'y': 200, 'size': 150})
    # ------------------------------------------------------------ THE SMARTER VERSION 34.8-51.1 (v1-v5; focus O3 -> O5 -> O4)
    chips += [{'from': 42.95, 'to': 44.15, 'index': '01', 'text': 'SCREENER OPENS UP', 'y': 250},
              {'from': 44.2, 'to': 46.2, 'index': '02', 'text': 'SCREENER CUTS TO THE RIM', 'y': 250}]
    # ------------------------------------------------------------ PROOF SLOT 51.1-54.75 (real game clip not licensed: 3D stand-in, labelled)
    segs.append(plate(51.1, 55.04, pt(51.1), tag='REAL GAME CLIP SLOT · 3D STAND-IN'))
    # ------------------------------------------------------------ LEGACY 55.04-64 (cut on the strongest music accent) (hero outro, final line, CTA, no long logo screen)
    segs.append({'type': 'hero', 'variant': 'outro', 'from': 55.04, 'to': DUR, 'cutout': CUT_FINALS, 'num': '3', 'cutAspect': 869 / 1908,
                 'at': {'num': 55.04, 'cut': 55.1, 'sweep': 55.8, 'name': 56.0, 'lines': 58.45, 'cta': 61.07},
                 'name': 'ALLEN IVERSON', 'kicker': 'THE ANSWER', 'lines': ['HE LEFT US', 'A PLAY.'], 'cta': 'FOLLOW FOR MORE EUROPEAN BASKETBALL', 'brand': BRAND,
                 'credit': 'Photos: NBA Finals 2001 + MVP 2001 = rights pending · ' + CREDIT_CC + ' · No affiliation with the NBA or the 76ers'})
    titles.append({'from': 60.2, 'to': DUR, 'lines': ['THE IVERSON CUT'], 'accent': [0], 'y': 190, 'size': 104})
    # kinetic typography only for the owner's list (HISTORY BOOKS, PLAYBOOK, LEAGUE MVP, THE ANSWER, TWO SCREENS, ONE EXPLOSIVE CUT,
    # IVERSON CUT, HE LEFT US A PLAY); tactical chips are graphics, not typography. Subtitles: hidden where typography already carries the same words
    skip = [(1.7, 3.3), (3.6, 6.9), (9.9, 11.1), (22.6, 25.1), (30.4, 32.0), (58.3, 60.2)]
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subs': subs(skip), 'emph': emph, 'titles': titles, 'chips': chips, 'trails': trails,
            'theme': THEME, 'previewTag': TAG, 'previewAll': True, 'subY': 1450, 'subSize': 46}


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
