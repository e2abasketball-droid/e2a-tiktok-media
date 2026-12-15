#!/usr/bin/env python3
"""E2A ORIGINALS EP03 - THE HAMMER ACTION V3 "The Art of Collective Basketball" (owner V3 brief 2026-12-15 00:13Z). E2ACinematic props.

ONE SCREEN. ONE FOCUS (permanent owner rule): no split, no detail window, no picture-in-picture, the real broadcast appears in ONE
'reel' view (whole picture first, then a motivated push; never deformed, never cropping the ball handler / ball / receiving
corner while they matter) and never twice at the same time. New script + new single Nathaniel take (E2A_Hammer_V3_Audio_Spec.json),
subtitles from the REAL Scribe STT words (voice/hammer-v3.stt.words.json). Typography system B, white subtitles, no boxes.

  python3 tactical/episodes/hammer/_gen-hammer-cinematic-v3.py --out /tmp/hm3/props.json [--opening A|B] [--cover]
"""
import argparse, importlib.util, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('HM_PLATES_META', '/tmp/hm3/plates-meta.json')
os.environ.setdefault('HM_V1_META', '/tmp/hm2/plates-v2-meta.json')
_s = importlib.util.spec_from_file_location('v1', os.path.join(HERE, '_gen-hammer-cinematic.py'))
_e = dict(os.environ); os.environ['HM_PLATES_META'] = os.environ['HM_V1_META']
V1 = importlib.util.module_from_spec(_s); _s.loader.exec_module(V1)
os.environ['HM_PLATES_META'] = _e['HM_PLATES_META']

SPEC = json.load(open(os.path.join(HERE, 'E2A_Hammer_V3_Audio_Spec.json')))
WORDS = [w for w in json.load(open(os.path.join(HERE, 'voice', 'hammer-v3.stt.words.json')))['words'] if w.get('type', 'word') == 'word']
META = json.load(open(os.environ['HM_PLATES_META']))
PLATES = 'hammer/v3/plates.mp4'
REAL, RW, RH = V1.REAL, V1.RW, V1.RH
CHAMP, HUDDLE = V1.CHAMP, V1.HUDDLE
POP = ('hammer/v2/E2A_Hammer_Cutout_Popovich.png', 538, 1127)
BRAND = V1.BRAND
SILVER, GOLD, WHITE = V1.SILVER, V1.GOLD, V1.WHITE
CORAL = '#E06C5A'
DUR = 58.5
KICK = '2014 WEST FINALS · GAME 2 · OKC @ SAS'
SRC = 'TNT broadcast · via NBA highlights · not licensed · internal preview'
r3 = lambda x: round(x, 3)
PLATE_AT = {m['id']: (m['edit'][0], m['plate']) for m in META['map']}
ADV_M = META.get('adv_distance_m', 3.9)

# ---- real game, measured on the owner's recording (recording seconds; FEET points in source px of real.mp4 1636x896, +-15 px).
#      V2 keys re-verified 15 Dec on frames 15.5-19.0 (jersey #21 read at 18.0 s next to #35; #4 catches in the far corner at 18.0 s)
DUNCAN = [(15.9, 743, 342), (16.2, 870, 375), (16.5, 957, 375), (16.8, 990, 382), (17.1, 1027, 375), (17.4, 1057, 375), (17.7, 1083, 375),
          (18.0, 1110, 372), (18.5, 1170, 378)]
DURANT = [(15.9, 930, 340), (16.2, 997, 362), (16.5, 1033, 395), (16.8, 1043, 382), (17.1, 1073, 402), (17.4, 1123, 368), (17.7, 1170, 360)]
GREEN = [(15.9, 1043, 295), (16.2, 1017, 275), (16.5, 963, 248), (16.8, 860, 275), (17.1, 777, 262), (17.4, 743, 268), (17.7, 743, 255),
         (18.1, 760, 262), (18.4, 760, 262)]
GINO = [(15.1, 880, 560), (15.5, 480, 700), (16.0, 200, 715), (16.5, 175, 760), (16.9, 110, 735)]

# subtitle groups (max 2 lines, level 2 = key phrase); the words must add up to the 138 STT words
GROUPS = [('One of the smartest ways', 1), ('to create a wide-open three?', 2), ("The San Antonio Spurs'", 1), ('Hammer Action.', 2),
          ("But the secret isn't", 1), ('the player with the ball.', 2), ('In 2014,', 1), ("Gregg Popovich's Spurs", 1), ('showed the world', 1),
          ('the beauty of\ncollective basketball.', 2), ('Watch closely.', 1), ('Manu Ginóbili attacks the baseline,', 1),
          ('forcing the defense to react.', 1), ('But while the defense', 1), ('shifts toward the ball,', 1), ('something happens', 1),
          ('on the opposite side.', 2), ('Tim Duncan sets\na back screen,', 1), ("blocking Danny Green's defender.", 1),
          ('Green moves into the corner.', 1), ('Now look at the space.', 2), ('His defender is behind the play,', 1),
          ('and the passing lane is open.', 1), ('Ginóbili finds Green', 1), ('across the baseline.', 1), ('One catch.', 1), ('One shot.', 1),
          ('Three points.', 2), ('But watch it again.', 2), ('Forget the ball.', 1), ('Watch Duncan.', 2), ('He creates the opportunity', 1),
          ('without ever touching the ball.', 2), ("That's the genius", 1), ('of the Hammer Action.', 1), ('Five players.', 2), ('Thinking as one.', 2)]


def edit_t(t):
    for a, b, off in SPEC['voice']['chunks']:
        if a - 1e-6 <= t <= b + 1e-6:
            return t + off
    raise ValueError(t)


def subs(drop_from):
    out, i = [], 0
    for g, lvl in GROUPS:
        n = len(g.split())
        ws = WORDS[i:i + n]; i += n
        d = {'from': r3(edit_t(ws[0]['start']) - 0.06), 'to': r3(edit_t(ws[-1]['end']) + 0.35), 'text': g, '_w': ws}
        if lvl == 2:
            d['level'] = 2
        out.append(d)
    assert i == len(WORDS), (i, len(WORDS))
    for a, b in zip(out, out[1:]):
        a['to'] = min(a['to'], b['from'])
    return out


def word_t(text, after=0.0):
    for w in WORDS:
        e = edit_t(w['start'])
        if e >= after and w['text'].lower().strip('.,?!') == text:
            return r3(e)
    raise KeyError(text)


def plate(fr, to, shot, **kw):
    e0, p0 = PLATE_AT[shot]
    d = {'type': 'plate', 'from': r3(fr), 'to': r3(to), 'src': PLATES, 'srcFrom': r3(p0 + (fr - e0)), 'tone': {'b': 1.0, 's': 0.98}, 'grade': 0.02}
    d.update(kw)
    return d


def reel(fr, to, rec_s, cam, **kw):
    d = {'type': 'reel', 'from': r3(fr), 'to': r3(to), 'src': REAL, 'srcW': RW, 'srcH': RH, 'srcT': r3(rec_s - 14.0), 'keyOffset': 14.0,
         'cam': [[r3(a), b, c, s] for a, b, c, s in cam], 'screenCy': 760, 'kicker': KICK, 'source': SRC, 'grade': {'c': 1.04, 's': 1.04}}
    d.update(kw)
    return d


def trk(keys, fr, to, label=None, color=GOLD, side='up', r=30):
    d = {'keys': [list(k) for k in keys], 'from': r3(fr), 'to': r3(to), 'color': color, 'labelSide': side, 'r': r}
    if label:
        d['label'] = label
    return d


bg, txt, img = V1.__dict__.get('bg'), None, None
_s2 = importlib.util.spec_from_file_location('c2', os.path.join(HERE, '_gen-hammer-cinematic-v2.py'))
os.environ['HM_PLATES_META'] = os.environ['HM_V1_META']
C2 = importlib.util.module_from_spec(_s2); _s2.loader.exec_module(C2)
os.environ['HM_PLATES_META'] = _e['HM_PLATES_META']
bg, txt, img = C2.bg, C2.txt, C2.img


def hook_a(segs, titles):
    """REAL GAME hook: Ginobili's drive at 0.5x (the screen stays out of frame), freeze under the title, then the ball handler
    turns grey and the frame drifts away from him ('the secret isn't the player with the ball')"""
    rate, r0 = 0.5, 15.1
    t_frz = 3.25
    rec_frz = r3(r0 + t_frz * rate)
    cam = [(0.0, 760, 560, 1.22), (1.4, 470, 600, 1.45), (t_frz, 360, 620, 1.62)]
    segs.append(reel(0.0, t_frz, r0, cam, rate=rate, tracks=[trk(GINO, 0.25, t_frz, None, GOLD, r=30)]))
    t_sec = word_t('but', 5.5)
    segs.append(reel(t_frz, t_sec, rec_frz, [(t_frz, 360, 620, 1.62), (t_sec, 380, 610, 1.7)], freeze=True,
                     grade={'c': 1.04, 's': 0.9, 'b': 0.8}))
    segs.append(reel(t_sec, 8.75, rec_frz, [(t_sec, 380, 610, 1.7), (8.75, 560, 560, 1.5)], freeze=True,
                     grade={'c': 1.02, 's': 0.0, 'b': 0.62}))
    titles.append({'from': r3(word_t('san') - 0.05), 'to': r3(t_sec - 0.1), 'lines': ['THE HAMMER', 'ACTION'], 'accent': [1], 'y': 250, 'size': 150,
                   'kicker': "SAN ANTONIO SPURS · 2014"})


def hook_b(segs, titles):
    """3D hook: the reconstructed drive and the defensive collapse (CAMERA B), freeze at 'the secret' (no screen revealed)"""
    t_sec = word_t('but', 5.5)
    segs.append(plate(0.0, 8.75, 'hb'))
    segs.append({'type': 'plate', 'from': r3(t_sec), 'to': 8.75, 'src': PLATES, 'srcFrom': r3(PLATE_AT['hb'][1] + t_sec), 'tone': {'b': 0.62, 's': 0.0}, 'grade': 0.0})
    segs[-2]['to'] = r3(t_sec)
    titles.append({'from': r3(word_t('san') - 0.05), 'to': r3(t_sec - 0.1), 'lines': ['THE HAMMER', 'ACTION'], 'accent': [1], 'y': 250, 'size': 150,
                   'kicker': "SAN ANTONIO SPURS · 2014"})


def build(opening='A'):
    segs, titles, chips = [], [], []
    (hook_a if opening == 'A' else hook_b)(segs, titles)
    # ------------------------------------------------------------ POPOVICH (graphite board, name behind, coach in front, soft mask)
    t_pop = 8.75
    segs.append({'type': 'compose', 'from': t_pop, 'to': 12.15, 'credit': 'Photo: 2014 NBA Finals G1 · agency · rights pending', 'layers': [
        bg('graphite', (70, 34, 80), 0.45, 0.0, 0.65),
        {'k': 'court', 'x': 330, 'y': 1720, 's': 62, 'o': 0.12, 'at': r3(t_pop + 0.05), 'dur': 1.6, 'color': SILVER, 'width': 2},
        txt('2014', 64, 230, 64, t_pop + 0.05, font='label', color=GOLD, track=10),
        txt('GREGG', 64, 310, 200, t_pop + 0.12),
        txt('POPOVICH', 64, 496, 200, t_pop + 0.24),
        {'k': 'light', 'x': 760, 'y': 980, 'rx': 520, 'ry': 640, 'color': 'rgba(201,206,212,0.14)', 'at': t_pop, 'dur': 0.6},
        img(POP, (470, 600, 580, 1215), t_pop + 0.3, reveal='up', dur=0.7, shadow=0.7,
            fade=[{'edge': 'bottom', 'len': 330}, {'edge': 'left', 'len': 190}, {'edge': 'right', 'len': 60}, {'edge': 'top', 'len': 40}]),
        txt('HEAD COACH', 72, 760, 26, t_pop + 0.7, font='label', reveal='fade', color=GOLD, track=6),
        txt('SAN ANTONIO SPURS', 72, 800, 34, t_pop + 0.8, font='sub', color='rgba(255,255,255,0.86)'),
        {'k': 'rule', 'x': 72, 'y': 860, 'w': 230, 'h': 3, 'color': GOLD, 'at': r3(t_pop + 0.9), 'dur': 0.5},
    ]})
    # ------------------------------------------------------------ COLLECTIVE (full-bleed team photo, the type sits in the dark band)
    t_col = 12.15
    segs.append({'type': 'compose', 'from': t_col, 'to': 15.3, 'credit': 'Photo: 2014 NBA champions · agency · rights pending', 'layers': [
        bg('black', (50, 40, 70), 0.2),
        img(CHAMP, (0, 420, 1080, 1000), t_col, cx=960, cy=540, reveal='right', dur=0.55, line=GOLD, grade={'c': 1.05, 's': 0.8, 'b': 0.92},
            fade=[{'edge': 'top', 'len': 220}, {'edge': 'bottom', 'len': 260}]),
        txt('THE BEAUTY OF', 72, 196, 44, t_col + 0.3, font='label', color=SILVER, track=8),
        txt('COLLECTIVE', 72, 248, 150, t_col + 0.45),
        txt('BASKETBALL.', 72, 392, 150, t_col + 0.6, color=GOLD),
    ]})
    # ------------------------------------------------------------ THE PLAY (3D, one camera at a time)
    segs.append(plate(15.3, 16.45, 'a0', enter={'mode': 'up', 'dur': 0.45, 'line': GOLD}))
    segs.append(plate(16.45, 20.4, 'b'))
    segs.append(plate(20.4, 25.2, 'c'))
    chips.append({'from': r3(word_t('something') - 0.1), 'to': 25.1, 'text': 'THE WEAK SIDE', 'y': 196, 'size': 30})
    segs.append(plate(25.2, 28.7, 'd'))
    segs.append(plate(28.7, 30.7, 'g'))
    segs.append(plate(30.7, 35.5, 'e'))
    chips.append({'from': 30.85, 'to': 32.2, 'text': 'TIME STOPS · THE MOMENT BEFORE THE PASS', 'y': 196, 'size': 26})
    chips.append({'from': 32.3, 'to': 35.4, 'text': f'DURANT ≈ {ADV_M:.1f} M FROM GREEN · 3D RECONSTRUCTION', 'y': 196, 'size': 26})
    segs.append(plate(35.5, 38.1, 'p'))
    # ------------------------------------------------------------ REAL GAME (one view): match cut on the ball in flight; whole picture
    #   (scoreboard + both corners) -> push towards the far corner for the catch, the shot and the make; nothing drawn on the shot
    r0 = 17.3
    e = lambda rec: r3(38.1 + rec - r0)
    segs.append(reel(38.1, 42.2, r0, [(38.1, 818, 448, 0.66), (e(17.55), 818, 448, 0.66), (e(18.3), 760, 330, 1.25), (42.2, 720, 320, 1.3)],
                     tracks=[trk(GREEN, e(17.45), e(18.35), 'GREEN · 4', GOLD, r=30)]))
    # ------------------------------------------------------------ SECOND HOOK + INVISIBLE PLAYER REPLAY (0.5x, one view, the ball forgotten)
    rr, q0 = 0.5, 15.9
    er = lambda rec: r3(42.2 + (rec - q0) / rr)
    t_forget, t_watch = word_t('forget'), word_t('watch', 44.0)
    segs.append(reel(42.2, 49.4, q0, [(42.2, 818, 448, 0.9), (t_forget, 900, 380, 1.15), (t_watch, 960, 350, 1.3), (er(18.3), 980, 330, 1.3),
                                      (49.4, 900, 320, 1.3)], rate=rr,
                     spot={'keys': [list(k) for k in DUNCAN], 'from': r3(t_forget), 'to': er(18.55), 'r': 105, 'dark': 0.3, 'desat': 1.0},
                     tracks=[trk(DUNCAN, r3(t_watch - 0.1), er(18.55), 'DUNCAN · 21', GOLD, r=34),
                             trk(DURANT, r3(t_watch + 0.3), er(17.6), 'DURANT · 35', SILVER, 'down', 28),
                             trk(GREEN, er(17.3), er(18.35), 'GREEN · 4', SILVER, 'up', 28)],
                     kicker='REPLAY · 0.5x', grade={'c': 1.04, 's': 1.0}))
    # ------------------------------------------------------------ RESOLUTION (3D overhead, the five routes, Duncan lit)
    segs.append(plate(49.4, 52.6, 's'))
    # ------------------------------------------------------------ ENDING POSTER: the huddle, one gold line links the five heads
    t_end = 52.6
    s = 1560 / 1411
    PY = 140
    hp = lambda x, y: [r3((x - (1200 - 540 / s)) * s), r3(PY + y * s)]
    heads = [hp(790, 230), hp(1180, 140), hp(1440, 75), hp(1580, 130)]
    t5, t6 = word_t('five', 50), word_t('thinking', 50)
    segs.append({'type': 'compose', 'from': t_end, 'to': DUR, 'credit': 'Photo: 2014 NBA Finals G1 · agency · rights pending · game footage NBA/TNT not licensed', 'layers': [
        bg('black', (50, 40, 70), 0.0),
        img(HUDDLE, (0, PY, 1080, 1560), t_end, cx=1200, cy=705, reveal='fade', dur=0.45, grade={'c': 1.05, 's': 0.82, 'b': 0.9},
            fade=[{'edge': 'bottom', 'len': 520}, {'edge': 'top', 'len': 120}]),
        {'k': 'path', 'pts': [[0, heads[0][1] + 30]] + heads + [[1080, heads[-1][1] + 20]], 'color': GOLD, 'width': 4, 'at': r3(t_end + 0.3), 'dur': 1.1, 'dots': heads, 'dotR': 11, 'glow': False},
        txt('FIVE PLAYERS.', 72, 1250, 128, t5 - 0.05),
        txt('THINKING AS ONE.', 72, 1372, 128, t6 - 0.05, color=GOLD),
        img((BRAND, 873, 759), (72, 1580, 110, 96), 55.4, contain=True, reveal='fade', dur=0.5),
        txt('FOLLOW FOR MORE EUROPEAN BASKETBALL', 190, 1618, 26, 55.5, font='label', reveal='fade', color='rgba(255,255,255,0.9)', track=4),
    ]})
    sub = [dict((k, v) for k, v in x.items() if k != '_w') for x in subs(0) if x['from'] < t_end - 0.2]
    for x in sub:
        x['to'] = min(x['to'], t_end)
    # the hook title carries "Hammer Action": no duplicate subtitle under it
    sub = [x for x in sub if x['text'] not in ("The San Antonio Spurs'", 'Hammer Action.')]
    # mask entries keep the previous picture underneath
    out = []
    for sg in segs:
        en = sg.get('enter')
        if en and out and out[-1]['to'] <= sg['from'] + 1e-6:
            pv, d = out[-1], en.get('dur', 0.45)
            if pv['type'] == 'plate':
                out.append({**pv, 'from': pv['to'], 'to': r3(pv['to'] + d), 'srcFrom': r3(pv['srcFrom'] + pv['to'] - pv['from'] - 1 / 30), 'freeze': True})
            else:
                pv['to'] = r3(pv['to'] + d)
        out.append(sg)
    segs = out
    reels = [{'from': x['from'], 'to': x['to'], 'y': 1560} for x in segs if x['type'] == 'reel']
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': sub, 'chips': chips, 'titles': titles, 'trails': [], 'marks': [], 'bars': [], 'stamps': [],
            'theme': V1.THEME, 'previewTag': V1.TAG, 'previewAll': True, 'subY': 1490, 'typo': 'B', 'subYAt': reels}


def cover():
    L = [bg('black', (50, 40, 70), 0.0),
         img(HUDDLE, (0, 140, 1080, 1560), None, cx=1200, cy=705, reveal='none', grade={'c': 1.05, 's': 0.82, 'b': 0.85},
             fade=[{'edge': 'bottom', 'len': 560}, {'edge': 'top', 'len': 120}]),
         txt('E2A ORIGINALS · EP03', 0, 150, 28, -1, font='label', align='center', color=GOLD, track=8),
         txt('THE HAMMER', 0, 1180, 176, -1, align='center'),
         txt('ACTION', 0, 1338, 176, -1, align='center', color=GOLD),
         txt('THE ART OF COLLECTIVE BASKETBALL', 0, 1540, 30, -1, font='label', align='center', color='rgba(255,255,255,0.88)', track=6),
         img((BRAND, 873, 759), (485, 1640, 110, 96), None, contain=True, reveal='none')]
    return {'fps': 30, 'duration': 1.0, 'segs': [{'type': 'compose', 'from': 0.0, 'to': 1.0, 'layers': L}], 'subsV4': [], 'typo': 'B', 'theme': V1.THEME}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--opening', default='A', choices=['A', 'B'])
    ap.add_argument('--until', type=float)
    ap.add_argument('--out', required=True)
    ap.add_argument('--cover', action='store_true')
    ap.add_argument('--srt')
    a = ap.parse_args()
    p = cover() if a.cover else build(a.opening)
    if a.until:
        p['duration'] = a.until
    json.dump(p, open(a.out, 'w'), indent=1)
    if a.srt:
        ts = lambda x: '%02d:%02d:%02d,%03d' % (int(x // 3600), int(x % 3600 // 60), int(x % 60), int(round(x % 1 * 1000)) % 1000)
        al = [dict((k, v) for k, v in x.items() if k != '_w') for x in subs(0)]
        open(a.srt, 'w').write('\n'.join(f"{i + 1}\n{ts(x['from'])} --> {ts(x['to'])}\n{x['text']}\n" for i, x in enumerate(al)))
    print(a.out, len(p['segs']), 'segs', len(p.get('subsV4', [])), 'subs')
