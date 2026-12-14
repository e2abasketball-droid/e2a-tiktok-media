#!/usr/bin/env python3
"""E2A ORIGINALS EP03 - THE HAMMER ACTION V2 (owner V2 brief 2026-12-14 20:15Z): E2ACinematic props. V1 generator untouched.

Same script, same single Nathaniel take, same music + automation (E2A_Hammer_Audio_Spec.json); only the picture is redesigned.
Uses the E2A Elite Sports Editing System v2 (src/cinematic/e2aEditorial.tsx): 'compose' (designed editorial frames), 'broadcast'
(whole broadcast picture + synced detail window + tracked rings), 'split' (Dual Action Sync), and the V2 3D plates
(_gen-hammer-plates-v2.py: arena look, broadcast-side cameras, minimal back screen, ball path behind the ball).

E2A VERTICAL EDITORIAL GRID v1 (1080 x 1920, documented in produccion/E2A_EDITORIAL_GRID_V1.md):
  margins 72 px; platform-safe top 150 / bottom 330; header zone 160-430 (kickers 24-30 px tracked, display 110-210 px);
  hero zone 430-1400; SUBTITLE ZONE top 1450 (white, never moved except on the Dual Sync seam); footer 1600-1790 (CTA, credits).
  Layouts: L1 BROADCAST (full picture y 230 + detail 872-1412), L2 EDITORIAL HERO (type behind cut-outs, light, court lines),
  L3 FULL-BLEED PHOTO + TYPE (photo melts into black by masks, title above or below), plus the 3D plates and the Dual Sync seam.

  python3 tactical/episodes/hammer/_gen-hammer-cinematic-v2.py --out /tmp/hm2/props.json [--opening A|B] [--from S --until S]
"""
import argparse, importlib.util, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('HM_PLATES_META', '/tmp/hm2/plates-v2-meta.json')
spec = importlib.util.spec_from_file_location('v1', os.path.join(HERE, '_gen-hammer-cinematic.py'))
V1 = importlib.util.module_from_spec(spec); spec.loader.exec_module(V1)

META = json.load(open(os.environ['HM_PLATES_META']))
PLATES = 'hammer/v2/plates.mp4'
REAL, RW, RH = V1.REAL, V1.RW, V1.RH
CHAMP, HUDDLE, TROPHY = V1.CHAMP, V1.HUDDLE, V1.TROPHY
LOGO = ('hammer/logo_spurs_history.jpg', 905, 490)
TRIO = ('hammer/v2/E2A_Hammer_Cutout_Champions_Trio.png', 1139, 698)
POP = ('hammer/v2/E2A_Hammer_Cutout_Popovich.png', 538, 1127)
BRAND = V1.BRAND
SILVER, GOLD, WHITE = V1.SILVER, V1.GOLD, V1.WHITE
DUR = 64.0
SIDELINE = float(os.environ.get('HM_SIDELINE', '1600'))   # y of the near sideline in the first frame of plate c0 (line -> court)
KICK = '2014 WEST FINALS · GAME 2 · OKC @ SAS'
SRC = 'TNT broadcast · via NBA highlights · not licensed · internal preview'
CR_PH = 'Photo: agency · rights pending'
r3 = lambda x: round(x, 3)
PLATE_AT = {m['id']: (m['edit'][0], m['plate']) for m in META['map']}
PT = {'b': 1.0, 's': 0.98}

# ---- real game, measured on the owner's recording (seconds of the recording; feet points in source px, +-15 px; see tracks doc)
DUNCAN = [(15.9, 743, 342), (16.2, 870, 375), (16.5, 957, 375), (16.8, 990, 382), (17.1, 1027, 375), (17.4, 1057, 375), (17.7, 1083, 375)]
DURANT = [(15.9, 930, 340), (16.2, 997, 362), (16.5, 1033, 395), (16.8, 1043, 382), (17.1, 1073, 402), (17.4, 1123, 368)]
GREEN = [(15.9, 1043, 295), (16.2, 1017, 275), (16.5, 963, 248), (16.8, 860, 275), (17.1, 777, 262), (17.4, 743, 268), (17.7, 743, 255),
         (18.1, 760, 262), (18.4, 760, 262)]


def plate(fr, to, shot, **kw):
    e0, p0 = PLATE_AT[shot]
    d = {'type': 'plate', 'from': r3(fr), 'to': r3(to), 'src': PLATES, 'srcFrom': r3(p0 + (fr - e0)), 'tone': PT, 'grade': 0.02}
    d.update(kw)
    return d


def bc(fr, to, rec_s, keys, **kw):
    d = {'type': 'broadcast', 'from': r3(fr), 'to': r3(to), 'src': REAL, 'srcW': RW, 'srcH': RH, 'srcT': r3(rec_s - 14.0), 'keyOffset': 14.0,
         'fullY': 200, 'detail': {'y': 822, 'h': 640, 'keys': [list(k) for k in keys]}, 'kicker': KICK, 'source': SRC, 'grade': {'c': 1.04, 's': 1.04}}
    d.update(kw)
    return d


def trk(keys, fr, to, label=None, color=GOLD, side='up', r=30):
    d = {'keys': [list(k) for k in keys], 'from': r3(fr), 'to': r3(to), 'color': color, 'labelSide': side, 'r': r}
    if label:
        d['label'] = label
    return d


def bg(tone='charcoal', light=(50, 38, 70), texture=0.5, lines=0.0, vignette=0.55):
    return {'k': 'bg', 'tone': tone, 'light': list(light), 'texture': texture, 'lines': lines, 'vignette': vignette}


def txt(text, x, y, size, at, font='display', **kw):
    d = {'k': 'text', 'text': text, 'x': x, 'y': y, 'size': size, 'at': r3(at), 'font': font}
    d.update(kw)
    return d


def img(ph, box, at=None, **kw):
    d = {'k': 'img', 'src': ph[0], 'srcW': ph[1], 'srcH': ph[2], 'box': dict(zip('xywh', box))}
    if at is not None:
        d['at'] = r3(at)
    d.update(kw)
    return d


def hook(segs, to, opening):
    """0 - to: REAL GAME MISDIRECTION in the broadcast layout. The whole picture on top; the detail window first sits on Ginobili and
    the trap (every eye on the ball), then slides to the weak side where Duncan meets Durant and Green starts (gold ring)."""
    rate = 0.56
    keys = [(15.0, 560, 610, 640), (15.8, 330, 600, 660), (16.25, 300, 580, 700), (16.6, 900, 330, 660), (17.2, 860, 300, 700)]
    gk = [k for k in GREEN if k[0] <= 17.3]
    st = lambda rec: r3((rec - 15.0) / rate)                     # edit second of a recording second (hook starts at 0)
    segs.append(bc(0.0, to, 15.0, keys, rate=rate, kicker=KICK,
                   tracks=[trk(DUNCAN, st(16.45), to, color=SILVER, r=28), trk(gk, st(16.5), to, 'GREEN', GOLD, r=30)]))
    segs[-1]['detail']['label'] = 'ALL EYES ON THE BALL'
    segs[-1]['detail']['from'] = -1.0     # the first frame is already the full composition (no black, no build-up)
    if opening == 'A':
        segs[-1]['detail']['label'] = ''


def build(opening='B'):
    segs, chips = [], []
    T_HERO = 3.42 if opening == 'B' else 5.55
    hook(segs, T_HERO, opening)
    # ------------------------------------------------------------ COLLECTIVE HERO REVEAL (L2): champions trio, 2014 behind, court lines
    segs.append({'type': 'compose', 'from': T_HERO, 'to': 8.9, 'credit': 'Photo: 2014 NBA champions · agency · rights pending', 'layers': [
        bg('charcoal', (50, 40, 80), 0.6, 0.18),
        {'k': 'court', 'x': 540, 'y': 1222, 's': 58, 'o': 0.16, 'at': r3(T_HERO + 0.05), 'dur': 1.4, 'color': SILVER, 'width': 2},
        {'k': 'light', 'x': 540, 'y': 860, 'rx': 640, 'ry': 470, 'color': 'rgba(201,206,212,0.20)', 'at': r3(T_HERO), 'dur': 0.6},
        txt('2014', 0, 250, 560, T_HERO + 0.12, align='center', stroke=3, color='rgba(201,206,212,0.55)', dur=0.7),
        img(LOGO, (390, 176, 300, 163), T_HERO + 0.9, contain=True, grade={'invert': 1, 'c': 1.0}, blend='screen', o=0.8, reveal='fade', dur=0.6),
        img(TRIO, (-30, 515, 1140, 699), T_HERO + 0.05, reveal='up', dur=0.75, line=GOLD, shadow=0.55, fade=[{'edge': 'bottom', 'len': 120}, {'edge': 'left', 'len': 170}]),
        txt('PARKER 9      ·      DUNCAN 21      ·      GINÓBILI 20', 0, 1186, 22, T_HERO + 1.0, font='label', align='center', reveal='fade', color='rgba(255,255,255,0.78)'),
        txt('SAN ANTONIO SPURS.', 0, 1246, 112, T_HERO + 0.25, align='center'),
        {'k': 'rule', 'x': 440, 'y': 1362, 'w': 200, 'h': 3, 'color': GOLD, 'at': r3(T_HERO + 0.7), 'dur': 0.5, 'from': 'center'},
        # "creating their next three-pointer": the hammer pass drawn along the baseline of the court lines, corner to corner
        {'k': 'path', 'pts': [[540 + 383, 1222], [540 - 383, 1222]], 'color': GOLD, 'width': 4, 'at': 5.75, 'dur': 0.9, 'dots': [[923, 1222], [157, 1222]], 'dotR': 12, 'o': 0.9},
    ]})
    # ------------------------------------------------------------ POPOVICH (L2 variant): board, name behind, coach in front; the gold rule
    #   under his name extends across the frame at the 3D court's sideline and the 3D court opens from that line (court-line transition)
    p0, ps = PLATE_AT['c0'][1], SIDELINE
    segs.append({'type': 'compose', 'from': 8.9, 'to': 13.3, 'credit': 'Photo: 2014 NBA Finals G1 · agency · rights pending', 'layers': [
        bg('graphite', (72, 36, 75), 0.5, 0.0, 0.6),
        {'k': 'court', 'x': 330, 'y': 1720, 's': 62, 'o': 0.13, 'at': 8.95, 'dur': 1.6, 'color': SILVER, 'width': 2},
        {'k': 'path', 'pts': [[120, 1500], [250, 1380], [470, 1420]], 'color': SILVER, 'width': 3, 'dash': '10 12', 'at': 9.6, 'dur': 0.6, 'o': 0.35},
        txt('GREGG', 64, 300, 210, 9.0),
        txt('POPOVICH', 64, 492, 210, 9.12),
        {'k': 'light', 'x': 760, 'y': 980, 'rx': 520, 'ry': 640, 'color': 'rgba(201,206,212,0.16)', 'at': 9.0, 'dur': 0.6},
        img(POP, (455, 560, 600, 1257), 9.2, reveal='up', dur=0.7, line=SILVER, shadow=0.6, fade=[{'edge': 'bottom', 'len': 260}, {'edge': 'left', 'len': 150}]),
        txt('HEAD COACH', 72, 760, 26, 9.55, font='label', reveal='fade', color=GOLD, track=6),
        txt('SAN ANTONIO SPURS\n2014', 72, 800, 34, 9.65, font='sub', color='rgba(255,255,255,0.86)', lineH=1.2),
        {'k': 'rule', 'x': 72, 'y': 900, 'w': 230, 'h': 3, 'color': GOLD, 'at': 9.8, 'dur': 0.5, 'out': [12.75, 12.85]},
        # the editorial line becomes the court line
        {'k': 'rule', 'x': 0, 'y': r3(ps - 1.5), 'w': 1080, 'h': 3, 'color': GOLD, 'at': 12.7, 'dur': 0.4, 'from': 'left'},
        {'k': 'video', 'src': PLATES, 'srcFrom': p0, 'srcW': 1080, 'srcH': 1920, 'box': {'x': 0, 'y': 0, 'w': 1080, 'h': ps}, 'cy': r3(ps / 2), 'freeze': True,
         'at': 12.95, 'dur': 0.35, 'reveal': 'up', 'line': GOLD, 'grade': {'b': 1.0, 's': 0.98}},
        {'k': 'video', 'src': PLATES, 'srcFrom': p0, 'srcW': 1080, 'srcH': 1920, 'box': {'x': 0, 'y': ps, 'w': 1080, 'h': 1920 - ps}, 'cy': r3(ps + (1920 - ps) / 2), 'freeze': True,
         'at': 12.95, 'dur': 0.35, 'reveal': 'down', 'line': GOLD, 'grade': {'b': 1.0, 's': 0.98}},
    ]})
    # ------------------------------------------------------------ THE PLAY (3D, one continuous play time from 13.3 s to the catch)
    segs.append(plate(13.3, 19.56, 'c0'))
    segs.append(plate(19.56, 22.1, 'd1'))
    segs.append(plate(22.1, 24.6, 'd2'))
    segs.append(plate(24.6, 29.1, 'w1'))
    chips.append({'from': 26.2, 'to': 29.0, 'text': 'THE WEAK SIDE', 'y': 196, 'size': 30})
    a0, b0 = PLATE_AT['dA'][1], PLATE_AT['dB'][1]
    segs.append({'type': 'split', 'from': 29.1, 'to': 31.9, 'src': PLATES, 'seamY': 880, 'seamH': 170, 'clock': [2.2, 0.65 / 2.8],
                 'a': {'srcFrom': a0, 'label': 'BALL SIDE', 'sub': 'GINÓBILI'}, 'b': {'srcFrom': b0, 'label': 'WEAK SIDE', 'sub': 'DUNCAN · GREEN'}})
    segs.append(plate(31.9, 33.9, 's1'))
    segs.append(plate(33.9, 36.4, 'p1'))
    segs.append(plate(36.4, 38.0, 'k1'))
    # ------------------------------------------------------------ REAL GAME (L1 broadcast vertical): whole picture + detail that follows
    #   the action (drive, trap, pass, catch, shot, make), one ring on Green from the screen to the catch, nothing on the shot
    rk = [(15.2, 560, 620, 760), (15.9, 330, 600, 760), (16.5, 300, 560, 820), (16.95, 480, 430, 1060), (17.35, 560, 330, 900),
          (17.7, 660, 240, 700), (18.6, 650, 210, 700), (19.7, 600, 200, 760), (21.6, 600, 220, 800)]
    e = lambda rec: r3(38.0 + rec - 15.2)
    segs.append(bc(38.0, 44.4, 15.2, rk, enter={'mode': 'right', 'dur': 0.4, 'line': GOLD},
                   tracks=[trk(DUNCAN, e(16.25), e(17.3), color=SILVER, r=28), trk(GREEN, e(16.6), e(18.35), 'GREEN · 4')]))
    segs[-1]['detail']['label'] = 'SAME POSSESSION · DETAIL'
    # ------------------------------------------------------------ SECOND HOOK: the moment before the pass, held
    segs.append(bc(44.4, 46.6, 17.0, [(17.0, 900, 320, 760)], freeze=True, grade={'c': 1.04, 's': 0.75, 'b': 0.92}))
    segs[-1]['detail']['from'] = 44.55
    # ------------------------------------------------------------ INVISIBLE PLAYER REPLAY V2: 0.5x, the detail on the screen itself
    rr = 0.5
    er = lambda rec: r3(46.6 + (rec - 15.9) / rr)
    segs.append(bc(46.6, 50.1, 15.9, [(15.9, 880, 330, 640), (16.5, 950, 335, 560), (17.1, 950, 310, 600), (17.65, 930, 300, 680)], rate=rr,
                   spot={'keys': [list(k) for k in DUNCAN], 'from': 46.9, 'to': 50.1, 'r': 95, 'dark': 0.32},
                   tracks=[trk(DUNCAN, 46.75, 50.1, 'DUNCAN · 21', GOLD, r=32), trk(DURANT, er(16.15), er(17.35), 'DURANT · 35', SILVER, 'down', 28),
                           trk(GREEN, er(16.35), 50.1, 'GREEN · 4', SILVER, 'up', 28)]))
    segs[-1]['detail']['label'] = 'REPLAY · 0.5x · NO BALL, ALL THE WORK'
    # ------------------------------------------------------------ THE INVISIBLE PLAYER (3D)
    segs.append(plate(50.1, 54.0, 'r3', enter={'mode': 'left', 'dur': 0.4, 'line': SILVER}))
    # ------------------------------------------------------------ CHAMPIONS (L3 full-bleed photo + type): the coach and the big man
    segs.append({'type': 'compose', 'from': 54.0, 'to': 57.0, 'credit': CR_PH, 'layers': [
        bg('black', (50, 45, 70), 0.3),
        img(TROPHY, (0, 300, 1080, 1010), 54.0, cx=330, cy=255, reveal='right', dur=0.6, line=GOLD, grade={'c': 1.04, 's': 0.92, 'b': 0.98},
            fade=[{'edge': 'top', 'len': 260}, {'edge': 'bottom', 'len': 220}]),
        txt('2014 NBA', 72, 196, 120, 54.08),
        txt('CHAMPIONS.', 72, 304, 120, 54.18, color=SILVER),
        txt('GREGG POPOVICH  ·  TIM DUNCAN', 72, 1330, 24, 54.6, font='label', reveal='fade', color='rgba(255,255,255,0.8)'),
    ]})
    segs.append(plate(57.0, 59.95, 'e1'))
    # ------------------------------------------------------------ ENDING POSTER (L3): the huddle, one gold line links them, the line of the film
    s = 1560 / 1411
    PY = 140   # photo top: the gold line over the heads stays below the platform top UI
    hp = lambda x, y: [r3((x - (1200 - 540 / s)) * s), r3(PY + y * s)]
    heads = [hp(790, 230), hp(1180, 140), hp(1440, 75), hp(1580, 130)]
    segs.append({'type': 'compose', 'from': 59.95, 'to': DUR, 'credit': 'Photo: 2014 NBA Finals G1 · agency · rights pending · game footage NBA/TNT not licensed', 'layers': [
        bg('black', (50, 40, 70), 0.0),
        img(HUDDLE, (0, PY, 1080, 1560), 59.95, cx=1200, cy=705, reveal='fade', dur=0.5, grade={'c': 1.05, 's': 0.82, 'b': 0.9},
            fade=[{'edge': 'bottom', 'len': 520}, {'edge': 'top', 'len': 120}]),
        {'k': 'path', 'pts': [[0, heads[0][1] + 30]] + heads + [[1080, heads[-1][1] + 20]], 'color': GOLD, 'width': 4, 'at': 60.15, 'dur': 1.1, 'dots': heads, 'dotR': 11, 'glow': False},
        txt('FIVE PLAYERS.', 72, 1250, 128, 60.1),
        txt('THINKING AS ONE.', 72, 1372, 128, 60.3, color=GOLD),
        img((BRAND, 873, 759), (72, 1580, 110, 96), 61.2, contain=True, reveal='fade', dur=0.5),
        txt('FOLLOW FOR MORE EUROPEAN BASKETBALL', 190, 1618, 26, 61.3, font='label', reveal='fade', color='rgba(255,255,255,0.9)', track=4),
    ]})
    skip = [(3.0, 3.2), (15.8, 16.0), (59.9, 60.0)]
    sub = V1.subs(skip)
    for x in sub:
        x['to'] = min(x['to'], 59.95)            # the last line ends before the poster title appears
    # a segment entering with a mask keeps the previous picture underneath (no navy flash behind the wipe)
    out = []
    for i, sg in enumerate(segs):
        en = sg.get('enter')
        if en and out and out[-1]['to'] <= sg['from'] + 1e-6:
            pv, d = out[-1], en.get('dur', 0.45)
            if pv['type'] == 'plate':      # a plate cannot run on (the next plate frames belong to another shot): hold its last frame
                out.append({**pv, 'from': pv['to'], 'to': r3(pv['to'] + d), 'srcFrom': r3(pv['srcFrom'] + pv['to'] - pv['from'] - 1 / 30), 'freeze': True})
            else:
                pv['to'] = r3(pv['to'] + d)
        out.append(sg)
    segs = out
    bcw = [{'from': x['from'], 'to': x['to'], 'y': 1515} for x in segs if x['type'] == 'broadcast']
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': sub, 'chips': chips, 'titles': [], 'trails': [], 'marks': [], 'bars': [], 'stamps': [],
            'theme': V1.THEME, 'previewTag': V1.TAG, 'previewAll': True, 'subY': 1490, 'typo': 'B', 'subYAt': [{'from': 29.1, 'to': 31.9, 'y': 893}] + bcw}


def cover():
    """pro cover (1080x1920 still): the collective hero composition + the film's title; no subtitles, no tag in the picture area"""
    L = [bg('charcoal', (50, 42, 80), 0.6, 0.18),
         {'k': 'court', 'x': 540, 'y': 1262, 's': 58, 'o': 0.16, 'color': SILVER, 'width': 2},
         {'k': 'light', 'x': 540, 'y': 900, 'rx': 640, 'ry': 470, 'color': 'rgba(201,206,212,0.20)'},
         txt('2014', 0, 300, 560, -1, align='center', stroke=3, color='rgba(201,206,212,0.55)'),
         img(TRIO, (-30, 560, 1140, 699), None, reveal='none', shadow=0.55, fade=[{'edge': 'bottom', 'len': 120}, {'edge': 'left', 'len': 170}]),
         txt('E2A ORIGINALS · EP03', 0, 150, 28, -1, font='label', align='center', color=GOLD, track=8),
         txt('THE HAMMER', 0, 1278, 176, -1, align='center'),
         txt('ACTION', 0, 1436, 176, -1, align='center', color=GOLD),
         txt('WHEN FIVE PLAYERS THINK AS ONE', 0, 1626, 30, -1, font='label', align='center', color='rgba(255,255,255,0.85)', track=6),
         img((BRAND, 873, 759), (485, 1700, 110, 96), None, contain=True, reveal='none')]
    return {'fps': 30, 'duration': 1.0, 'segs': [{'type': 'compose', 'from': 0.0, 'to': 1.0, 'layers': L}], 'subsV4': [], 'typo': 'B', 'theme': V1.THEME}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--opening', default='B', choices=['A', 'B'])
    ap.add_argument('--until', type=float)
    ap.add_argument('--out', required=True)
    ap.add_argument('--cover', action='store_true')
    a = ap.parse_args()
    p = cover() if a.cover else build(a.opening)
    if a.until:
        p['duration'] = a.until
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, len(p['segs']), 'segs', len(p.get('subsV4', [])), 'subs')
