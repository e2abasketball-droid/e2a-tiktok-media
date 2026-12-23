#!/usr/bin/env python3
"""E2A ORIGINALS EP03 - THE HAMMER ACTION, "When Five Players Think as One" (owner brief 2026-12-14 18:37Z). E2ACinematic props.

Narrative (owner part V, script unchanged): unexpected hook -> historical authority -> collective philosophy -> tactical 3D ->
weak-side reveal -> real-game proof -> second hook "But watch it again." -> Duncan-centred replay (the invisible contribution)
-> payoff "Five players. Thinking as one." + visual CTA (not spoken).
Rules applied (EP02 V3 standard + EP03 brief): no automatic photo zoom / Ken Burns (every still is static; movement = mask
reveals and typography), typography system B, white subtitles only (SubsV4), titles / labels / subtitles in reserved zones,
real footage in a clean full-picture broadcast frame (no vertical crop, no watermark or scorebug removed, discreet kicker +
source line), few graphics on the real shot, black / silver / white identity with selective E2A gold.
Openings: --opening A = real-game curiosity hook (the trap in slow motion, attention spotlight on the ball);
          --opening B = cinematic 3D hook (overhead, every defender's attention bends to the ball).

  python3 tactical/episodes/hammer/_gen-hammer-cinematic.py --out /tmp/hm/props.json [--opening A|B] [--until S] [--from S]
"""
import argparse, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = json.load(open(os.path.join(HERE, 'E2A_Hammer_Audio_Spec.json')))
WORDS = [w for w in json.load(open(os.path.join(HERE, 'voice', 'hammer-main.stt.words.json')))['words'] if w.get('type', 'word') == 'word']
META = json.load(open(os.environ.get('HM_PLATES_META', '/tmp/hm/plates-meta.json')))
PLATES, BRAND, REAL = 'hammer/plates.mp4', 'brand/e2a-logo-2026.png', 'hammer/real.mp4'
RW, RH = 1636, 896                     # real.mp4 = the owner's recording, source 14.0-28.5 s (real t = source - 14.0)
CHAMP, HUDDLE, TROPHY = ('hammer/photo_champions_2014.jpg', 1920, 1080), ('hammer/photo_huddle_finals_g1.jpg', 2048, 1411), ('hammer/photo_trophy_pop_duncan.jpg', 750, 499)
TAG = 'INTERNAL PREVIEW · UNLICENSED NBA FOOTAGE · PHOTO + MUSIC RIGHTS PENDING'
SILVER, GOLD, WHITE = '#C9CED4', '#C9A24D', '#FFFFFF'
THEME = {'accent': SILVER, 'bg0': '#1A1C1F', 'bg1': '#0E0F11', 'bg2': '#050506', 'stroke': '201,206,212', 'rule': SILVER}
SRC = 'TNT broadcast · 2014 West Finals G2 · via NBA highlights · not licensed · internal preview'
KICK = '2014 WEST FINALS · GAME 2 · OKC @ SAS'
DUR = 64.0
PLATE_TONE = {'b': 0.95, 's': 0.92}
G_PHOTO = {'c': 1.05, 's': 0.85, 'b': 0.97}
FRAME = {'y': 640, 'zoom': 1.0, 'cx': RW / 2, 'kicker': KICK, 'source': SRC, 'minimal': True}
r3 = lambda x: round(x, 3)
PLATE_AT = {m['id']: (m['edit'][0], m['plate']) for m in META['map']}

# subtitle groups (natural phrases, max 2 lines); level 2 = key phrase. Words must add up to the 129 STT words.
GROUPS = [('While the entire defense', 1), ('was watching the ball,', 1), ('the San Antonio Spurs', 1), ('were already creating', 1),
          ('their next three-pointer.', 1), ('In 2014,', 1), ("Gregg Popovich's Spurs", 1), ('showed the world', 1),
          ('the beauty of\ncollective basketball,', 2), ('and the Hammer Action', 1), ('was a perfect example.', 1), ('Watch Manu Ginóbili', 1),
          ('attack the baseline.', 1), ('The defense shifts', 1), ('toward the ball.', 1), ('But the most important action', 1),
          ('is happening on the other\nside of the court.', 1), ('Tim Duncan sets\na back screen,', 1), ('freeing Danny Green', 1),
          ('in the opposite corner.', 1), ('Ginóbili delivers the pass', 1), ('along the baseline.', 1), ('One catch,', 1), ('one shot,', 1),
          ('three points.', 2), ('But watch it again.', 2), ('The real genius', 1), ("isn't the pass.", 1), ("It isn't even the shot.", 1),
          ("It's the movement of a player", 1), ('who never touches the ball.', 2), ("That's what made the Spurs", 1), ('so special.', 1),
          ('Five players.', 2), ('Thinking as one.', 2)]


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
        d = {'from': r3(edit_t(ws[0]['start']) - 0.06), 'to': r3(edit_t(ws[-1]['end']) + 0.35), 'text': g}
        if lvl == 2:
            d['level'] = 2
        out.append(d)
    assert i == len(WORDS), (i, len(WORDS))
    for a, b in zip(out, out[1:]):
        a['to'] = min(a['to'], b['from'])
    return [s for s in out if not any(a - 0.1 <= s['from'] < b for a, b in skip)]


def still(fr, to, ph, **kw):
    d = {'type': 'still', 'from': r3(fr), 'to': r3(to), 'src': ph[0], 'srcW': ph[1], 'srcH': ph[2], 'grade': G_PHOTO}
    d.update(kw)
    return d


def plate(fr, to, shot, **kw):
    e0, p0 = PLATE_AT[shot]
    d = {'type': 'plate', 'from': r3(fr), 'to': r3(to), 'src': PLATES, 'srcFrom': r3(p0 + (fr - e0)), 'tone': PLATE_TONE, 'grade': 0.02}
    d.update(kw)
    return d


def real(fr, to, src_s, **kw):
    """the owner's recording; src_s = SOURCE seconds of the recording (the analysed timestamps), real.mp4 t = src_s - 14.0"""
    d = {'type': 'video', 'from': r3(fr), 'to': r3(to), 'src': REAL, 'srcW': RW, 'srcH': RH, 'srcT': r3(src_s - 14.0), 'frame': dict(FRAME), 'grade': 0.03}
    d.update(kw)
    return d


def build(opening='A'):
    segs, titles, trails, marks, bars = [], [], [], [], []
    # ------------------------------------------------------------ HOOK 0-3.42
    if opening == 'A':      # real-game curiosity hook: the trap at 0.5x, a soft spotlight follows the ball (every eye is there)
        segs.append(real(0.0, 3.42, 15.4, rate=0.5, frame=dict(FRAME, kicker='')))
        marks.append({'type': 'spot', 'seg': 0, 'from': 0.15, 'to': 3.42, 'x': [[0.4, 533], [2.0, 330], [3.2, 130]], 'y': [[0.4, 640], [3.2, 627]], 'r': 150, 'dark': 0.55})
    else:                   # cinematic 3D hook: overhead, all eyes on the ball
        segs.append(plate(0.0, 3.42, 'h0'))
    # ------------------------------------------------------------ SPURS REVEAL 3.42-5.55: the frozen possession before the pass; title on the music drop
    fz = len(segs)
    segs.append(real(3.42, 5.55, 17.0, freeze=True, frame=dict(FRAME, kicker='', source=SRC)))
    titles.append({'from': 3.45, 'to': 5.5, 'kicker': '2014 · THE BEAUTIFUL GAME', 'lines': ['SAN ANTONIO', 'SPURS'], 'accent': [1], 'y': 200, 'size': 140})
    marks.append({'type': 'ring', 'thin': True, 'seg': fz, 'from': 4.5, 'to': 5.55, 'x': 820, 'y': 262, 'r': 34, 'color': GOLD, 'label': 'THE NEXT THREE', 'labelDy': -40})
    # ------------------------------------------------------------ TEASER 5.55-7.6 (3D, weak side, gold trail to the corner)
    segs.append(plate(5.55, 7.6, 't1'))
    # ------------------------------------------------------------ HISTORY 7.6-15.6 (static photos, mask reveals, no zoom)
    segs.append(still(7.6, 10.35, CHAMP, box={'x': 0, 'y': 560, 'w': 1080, 'h': 720}, cx=1180, cy=430, reveal={'at': 7.6, 'dur': 0.55, 'mode': 'up'}, bg='#060607',
                      credit='Photo: NBA / agency · rights pending'))
    titles.append({'from': 9.05, 'to': 10.3, 'kicker': 'NBA CHAMPIONS', 'lines': ['2014'], 'y': 230, 'size': 170})
    segs.append(still(10.35, 13.3, HUDDLE, cx=800, cy=560, zoom=1.0, shade=0.55, credit='Photo: 2014 NBA Finals G1 · agency · rights pending'))
    titles.append({'from': 10.45, 'to': 13.2, 'kicker': 'HEAD COACH', 'lines': ['GREGG', 'POPOVICH'], 'y': 200, 'size': 120})
    segs.append(still(13.3, 15.6, HUDDLE, box={'x': 0, 'y': 470, 'w': 1080, 'h': 820}, cx=1024, cy=700, reveal={'at': 13.3, 'dur': 0.6, 'mode': 'up'}, bg='#060607',
                      credit='Photo: 2014 NBA Finals G1 · agency · rights pending'))
    titles.append({'from': 13.4, 'to': 15.55, 'lines': ['COLLECTIVE', 'BASKETBALL.'], 'accent': [1], 'y': 200, 'size': 120})
    # HISTORY -> PLAYBOOK: a gold baseline line drawn across the huddle becomes the 3D pass trail
    trails.append({'from': 14.8, 'to': 15.62, 'draw': [14.85, 15.55], 'pts': [[90, 1180], [400, 1190], [700, 1185], [1000, 1170]], 'width': 8, 'color': GOLD})
    # ------------------------------------------------------------ THE PLAY 15.6-38.0 (one continuous 3D plate block)
    segs.append(plate(15.6, 38.0, 'f1'))
    titles.append({'from': 15.75, 'to': 18.2, 'kicker': 'SAN ANTONIO SPURS · 2014', 'lines': ['THE HAMMER', 'ACTION'], 'accent': [1], 'y': 200, 'size': 140})
    titles.append({'from': 24.75, 'to': 26.6, 'lines': ['THE OTHER', 'SIDE.'], 'accent': [1], 'y': 210, 'size': 120})
    # ------------------------------------------------------------ REAL GAME PROOF 38.0-44.4 (1x, whole picture, no graphics on the shot)
    segs.append(real(38.0, 44.4, 15.2))
    # ------------------------------------------------------------ SECOND HOOK 44.4-46.6: back to the moment before the pass (freeze, letterbox)
    f2 = len(segs)
    segs.append(real(44.4, 46.6, 17.0, freeze=True, grade=-0.25, frame=dict(FRAME, kicker='', source=SRC)))
    bars.append({'from': 44.4, 'to': 46.6, 'h': 170})
    # ------------------------------------------------------------ DUNCAN REPLAY 46.6-50.1: real at 0.5x, spotlight tracked on Duncan #21
    rp = len(segs)
    segs.append(real(46.6, 50.1, 15.9, rate=0.5, frame=dict(FRAME, kicker='REPLAY · 0.5x')))
    marks.append({'type': 'spot', 'seg': rp, 'from': 46.7, 'to': 50.1, 'x': [[46.6, 818], [47.2, 875], [48.4, 990], [49.6, 1060]],
                  'y': [[46.6, 340], [48.4, 340], [49.6, 330]], 'r': 120, 'dark': 0.62})
    marks.append({'type': 'ring', 'thin': True, 'seg': rp, 'from': 47.3, 'to': 48.5, 'x': 880, 'y': 400, 'r': 40, 'color': GOLD, 'label': 'DUNCAN · 21', 'labelDy': 70})
    # ------------------------------------------------------------ THE INVISIBLE PLAYER 50.1-54.0 (3D low camera, spotlight on Duncan)
    segs.append(plate(50.1, 54.0, 'r3'))
    # ------------------------------------------------------------ SPURS 54.0-57.0 (static photo panel, the coach and the big man)
    segs.append(still(54.0, 57.0, TROPHY, box={'x': 0, 'y': 520, 'w': 1080, 'h': 720}, cx=360, cy=250, reveal={'at': 54.0, 'dur': 0.55, 'mode': 'left'}, bg='#060607',
                      grade={'c': 1.04, 's': 0.8, 'b': 0.96}, credit='Photo: NBA / agency · rights pending'))
    # ------------------------------------------------------------ FIVE AS ONE 57.0-59.95 (3D overhead, the band links the five Spurs)
    segs.append(plate(57.0, 59.95, 'e1'))
    # ------------------------------------------------------------ CLOSE 59.95-64 (type-only legacy card, visual CTA, E2A 2026 logo)
    segs.append({'type': 'legacy', 'from': 59.95, 'to': DUR, 'cutout': '', 'cutAspect': 1, 'cutH': 1, 'cutCX': 540, 'cutY': 0, 'num': '5',
                 'path': [[110, 1000], [380, 1012], [650, 1010], [930, 995]], 'dots': [[110, 1000], [300, 1010], [520, 1013], [740, 1006], [930, 995]],
                 'at': {'cut': 59.95, 'path': [60.0, 61.0], 'lines': 60.05, 'cta': 61.3}, 'lines': ['FIVE PLAYERS.', 'THINKING AS ONE.'],
                 'cta': 'FOLLOW FOR MORE EUROPEAN BASKETBALL', 'brand': BRAND, 'credit': 'Game footage + photos: NBA / agencies · rights pending'})
    skip = [(3.0, 3.2), (15.8, 16.0), (59.9, 60.0)]      # subtitle groups whose words are on screen as a title
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': subs(skip), 'titles': titles, 'trails': trails, 'marks': marks, 'bars': bars, 'stamps': [],
            'theme': THEME, 'previewTag': TAG, 'previewAll': True, 'subY': 1330, 'typo': 'B'}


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
