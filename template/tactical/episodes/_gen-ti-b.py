#!/usr/bin/env python3
"""PROJECT TRIPLE IMPACT - VERSION B "THE COACHING CHALLENGE" (Trial Reel 1), 9:16, ~39 s. Owner brief 2026-12-10.

Personality: the viewer is the coach. Starts on a real score (man-to-man drive + layup), a second short possession on the
other side (clearly labelled AGAIN), freeze + YOUR CALL, then E2A TACTICAL DECISION CHALLENGE cards (2-3 / 3-2, broadcast
style, tripleimpact.tsx `choice`). Faster cuts and four cameras (B1 broadcast, B2 high tactical, B3 tight action, B4
diagonal), impact typography, energetic bed (trap_a). Same validated plays and the same conclusion as A and C.
AUDIO FIRST: ONE Nathaniel take (public/ti/nathaniel-ti-b-take-raw.mp3) fitted by _voice-ti.py.
  python3 tactical/episodes/_gen-ti-b.py --out /tmp/tib.json [--req-out req.json] [--nosubs]"""
import argparse, json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ti'))
from ti_lib import (ALL, CYAN, DEF, GOLD, GREEN, M, PL, RED, RIM3, Edit, area, cam, chip, droute, episode, glow, key, lines_ov,  # noqa: E402
                    logo, pdash, prev, protect, r3, ring, sep, title, words, yroute, cta)

TITLE_Y, CHIP_Y = 165, 335
GROUPS = [3, 4, 3, 3, 3, 7, 5, 5, 3, 3, 4, 4, 3, 3, 3, 4, 6, 4, 2, 2, 5]
B1 = (6, 50, 40)      # broadcast: lower angle from the top of the floor
B2 = (-14, 30, 46)    # high tactical
B4 = (38, 44, 44)     # diagonal from the right
CARDS = [{'label': '2-3', 'sub': '2 UP · 3 DOWN'}, {'label': '3-2', 'sub': '3 UP · 2 DOWN'}]


def score(text, fr, to, sub=None, y=640, size=150):
    o = {'type': 'score', 'text': text, 'size': size, 'y': y, 'from': r3(fr), 'to': r3(to)}
    if sub:
        o['sub'] = sub
    return o


def build(W, voice, nosubs=False):
    w = lambda i: W[i]['start']
    we = lambda i: W[i]['end']
    t_end = r3(W[-1]['end'] + 1.6)
    E = Edit()
    c = lambda pts, ids, cm, extra=RIM3: cam(pts, ids, cm[0], cm[1], cm[2], extra=extra)
    hold = lambda d, cm: [key(0, cm), key(d, cm)]
    mm, md, mw2, mw3, mk = M['m2m'], M['drive23'], M['wing23'], M['wing32'], M['morph']
    cuts = {'s1': 0.0, 's2': r3(we(2) + 0.08), 's3': r3(w(5) - 0.3), 's4': r3(w(7) - 0.1), 's5': r3(w(16) - 0.12), 's6': r3(w(33) - 0.1),
            's7': r3(w(36) - 0.12), 's8': r3(w(43) - 0.1), 's9': r3(w(50) - 0.1), 's9b': r3(w(53) - 0.22), 's10': r3(w(60) - 0.12),
            's11': r3(w(70) - 0.1), 'close': r3(w(74) - 0.12)}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda i, sh: r3(w(i) - cuts[sh])
    req = lambda d, ids=ALL: {'ids': ids, 'from': 0.0, 'to': d}

    # 01 THEY KEEP SCORING: man-to-man drive + layup (tight action camera B3)
    d = dur['s1']
    p1 = r3(mm['make'] + 0.05 - d)
    B3a = c([('m2m', [p1, mm['gather'], mm['make']])], ['O2', 'X2', 'X5'], (14, 50, 44))
    E.add('s1', '01 B3 THEY KEEP SCORING: drive + layup (man-to-man possession)', cuts['s1'], 'm2m', [[0, p1], [d, r3(p1 + d)]], hold(d, B3a),
          [yroute('O2', p1, mm['gather'], 0.0, d)],
          [title(['THEY KEEP', 'SCORING.'], [1], -0.6, d, TITLE_Y, 108, accent=RED, noIn=True), score('+2', r3(mm['make'] - p1), d)],
          lo=0.0, req=req(d, ['O2', 'X2']))
    # 02 AGAIN: second possession, other side (mirrored play, clearly labelled), diagonal camera B4
    d = dur['s2']
    p2 = r3(mm['make'] + 0.1 - d)
    B4a = c([('m2m2', [p2, mm['make']])], ['O3', 'X1', 'X5'], B4)
    E.add('s2', '02 B4 AGAIN: second possession, mirrored side', cuts['s2'], 'm2m2', [[0, p2], [d, r3(p2 + d)]], hold(d, B4a), [],
          [title(['THEY KEEP', 'SCORING.'], [1], -0.6, d + 0.6, TITLE_Y, 108, accent=RED, noIn=True, noOut=True),
           {'type': 'micro', 'text': 'NEXT POSSESSION', 'y': 420, 'from': 0.0, 'to': d}, score('+2', r3(mm['make'] - p2), d, 'AGAIN')],
          lo=0.0, req=req(d, ['O3', 'X1']))
    # 03 WHAT WOULD YOU CHANGE? freeze on the make, YOUR CALL on "you"
    d = dur['s3']
    E.add('s3', '03 FREEZE + YOUR CALL', cuts['s3'], 'm2m2', [[0, r3(mm['make'] + 0.1)], [d, r3(mm['make'] + 0.1)]], hold(d, B4a), [],
          [{'type': 'freeze', 'label': 'YOUR CALL', 'from': 0.0, 'to': d},
           title(['YOUR', 'CALL.'], [1], L(5, 's3') - 0.05, d, 700, 170),
           chip('WHAT WOULD YOU CHANGE?', L(3, 's3') - 0.05, d, 54, 'white', CHIP_Y)], lo=0.0)
    # 04 SAME FIVE DEFENDERS: the five take their zone spots (B2 high tactical)
    d = dur['s4']
    mr = M['reorg23']
    B2a = c([('reorg23', [0.4, 2.0, mr['set']]), ('form23', [0.0])], ALL, B2)
    E.add('s4', '04 B2 SAME FIVE DEFENDERS take zone spots (editorial set-up of a new possession)', cuts['s4'], 'reorg23',
          [[0, 0.35], [d, r3(min(PL['reorg23']['duration'], 0.35 + d))]], hold(d, B2a),
          [*[ring(x, L(11, 's4') - 0.05, d, GOLD) for x in DEF], protect(r3(L(13, 's4') - 0.05), d)],
          [chip('SAME FIVE DEFENDERS', L(10, 's4') - 0.05, d, 60, 'gold', CHIP_Y),
           chip('PROTECT SPACES TOGETHER', L(13, 's4') - 0.05, d, 46, 'blue', CHIP_Y + 80)], req=req(d))
    # 05 decision cards -> pick the 2-3, then the lines appear live
    d = dur['s5']
    t_put, t_two, t_three = L(23, 's5'), L(24, 's5'), L(29, 's5')
    E.add('s5', '05 DECISION CHALLENGE: STRONG DRIVING TEAM -> pick 2-3, 2 UP TOP / 3 DOWN LOW', cuts['s5'], 'form23', [[0, 1.0], [d, r3(1.0 + d)]],
          hold(d, B2a), [lines_ov('2-3', r3(t_two - 0.05), d, stagger=r3(t_three - t_two))],
          [chip('THEY ATTACK THE BASKET', 0.0, r3(t_two - 0.1), 52, 'red', CHIP_Y),
           {'type': 'choice', 'options': CARDS, 'pick': 0, 'pickAt': r3(t_put), 'y': 420, 'from': 0.05, 'to': r3(t_two + 0.25)},
           chip('2 UP TOP', r3(t_two - 0.05), d, 60, 'gold', CHIP_Y), chip('3 DOWN LOW', r3(t_three - 0.05), d, 60, 'gold', CHIP_Y + 85)], req=req(d))
    # 06 THAT'S THE 2-3 (B1 broadcast)
    d = dur['s6']
    B1a = c([('form23', [3.0, 6.0])], ALL, B1)
    E.add('s6', "06 B1 THAT'S THE 2-3", cuts['s6'], 'form23', [[0, 6.0], [d, r3(6.0 + d)]], hold(d, B1a), [lines_ov('2-3', -0.6, d, stagger=0.0)],
          [{'type': 'stamp', 'text': '2-3', 'y': 330, 'from': r3(L(35, 's6') - 0.1), 'to': d}], req=req(d))
    # 07 STOP THE DRIVE: same interior threat, credible help, ball kicked out to a short closeout (no forced steal)
    d = dur['s7']
    p7 = 0.9
    B4b = c([('drive23', [1.2, 2.6, 3.6, 4.8])], ['O2', 'O4', 'X2', 'X5', 'X1', 'X4', 'X3'], B4)
    rm = [[0, p7], [d, r3(min(md['end'], p7 + d))]]
    E.add('s7', '07 B4 STOP THE DRIVE: X5 + X1 help in front, kick-out meets X4', cuts['s7'], 'drive23', rm, hold(d, B4b),
          [yroute('O2', md['drive'], md['decide'], 0.3, r3(md['pass2'] - p7)), droute('X5', md['drive'], md['decide'], r3(md['drive'] - p7), r3(md['pass2'] - p7)),
           pdash('O2', 'O4', md['pass2'], md['catch2'], r3(md['pass2'] - p7 - 0.05), d), sep('X4', 'O4', r3(md['catch2'] - p7 - 0.3), d)],
          [chip('MORE HELP INSIDE', 0.05, r3(L(39, 's7') - 0.05), 54, 'blue', CHIP_Y),
           title(['STOP', 'THE DRIVE'], [0], r3(L(39, 's7') - 0.05), d, TITLE_Y, 112)], req=req(d, ['O2', 'O4', 'X2', 'X5', 'X1', 'X4', 'X3']))
    # 08 the wing shooter gets a credible look over the late 2-3 closeout (music shifts here)
    d = dur['s8']
    p8 = r3(max(0.0, mw2['make'] + 0.15 - d))
    B3b = c([('wing23', [p8, mw2['catch1'], mw2['release'], mw2['make']])], ['O3', 'X1', 'X3'], (-30, 48, 44))
    E.add('s8', '08 B3 WING SHOOTERS CAUSE PROBLEMS: catch, X1 late from the elbow (measured), three goes in', cuts['s8'], 'wing23',
          [[0, p8], [d, r3(p8 + d)]], hold(d, B3b),
          [ring('O3', 0.0, d, RED, lite=False), sep('X1', 'O3', r3(mw2['catch1'] - p8 - 0.3), r3(mw2['release'] - p8 + 0.3), RED)],
          [{'type': 'tint', 'color': 'rgba(229,72,58,0.9)', 'strength': 0.35, 'from': 0.0, 'to': d},
           title(['WING', 'SHOOTERS'], [1], 0.0, d, TITLE_Y, 108, accent=RED), score('+3', r3(mw2['make'] - p8), d)], lo=0.0,
          req=req(d, ['O3', 'X1']))
    # 09 CHANGE THE DEFENCE: cards -> pick the 3-2, then the live morph (coach's adjustment, next possession)
    d = dur['s9']
    E.add('s9', '09 CHANGE THE DEFENCE: pick 3-2', cuts['s9'], 'morph', [[0, 0.0], [d, 0.0]], hold(d, B2a), [lines_ov('2-3', -0.6, d, stagger=0.0)],
          [{'type': 'choice', 'options': CARDS, 'pick': 1, 'pickAt': r3(L(51, 's9')), 'y': 420, 'title': 'CHANGE THE DEFENCE', 'from': 0.0, 'to': r3(d + 0.15)}],
          lo=0.0)
    d = dur['s9b']
    t3u, t2d = L(53, 's9b'), L(56, 's9b')
    rm = [[0, 0.65], [r3(mk['set'] - 0.65), mk['set']], [d, r3(mk['set'] + d - (mk['set'] - 0.65))]]
    E.add('s9b', '10 B2 live morph to the 3-2 (X5 up, wings out, posts in) + 3 UP TOP / 2 DOWN LOW', cuts['s9b'], 'morph', rm, hold(d, B2a),
          [ring('X5', 0.0, d, GOLD, lite=False, size=1.15), prev(DEF, 0.8, mk['set'], 0.4, d), lines_ov('3-2', r3(t3u - 0.05), d, stagger=r3(t2d - t3u))],
          [{'type': 'micro', 'text': "COACH'S ADJUSTMENT", 'y': 420, 'from': 0.0, 'to': r3(t3u - 0.1)},
           chip('3 UP TOP', r3(t3u - 0.05), d, 60, 'gold', CHIP_Y), chip('2 DOWN LOW', r3(t2d - 0.05), d, 60, 'gold', CHIP_Y + 85)], lo=0.0, req=req(d))
    # 11 PRESSURE THE SHOOTER (closeout trail, measured) -> WATCH THE CORNERS (swing, X3 long run)
    d = dur['s10']
    p10 = 0.3
    B3c = c([('wing32', [0.5, 1.6, 2.6, 3.4, 4.2])], ['O1', 'O3', 'X1', 'X3', 'O5', 'X5'], (-30, 44, 44))
    E.add('s10', '11 B3 LESS TIME TO SHOOT (X1 meets the catch, measured) -> WATCH THE CORNERS (O5 green, X3 run)', cuts['s10'], 'wing32',
          [[0, p10], [d, r3(min(PL['wing32']['duration'], p10 + d * 0.94))]], hold(d, B3c),
          [droute('X1', mw3['x1go'], mw3['x1set'], 0.2, r3(L(66, 's10'))), sep('X1', 'O3', r3(mw3['catch1'] - p10 - 0.4), r3(L(66, 's10'))),
           pdash('O3', 'O5', mw3['pass2'], mw3['catch2'], r3(L(66, 's10') - 0.2), d), ring('O5', r3(L(66, 's10')), d, GREEN, lite=False)],
          [title(['PRESSURE', 'THE SHOOTER'], [1], 0.0, r3(L(62, 's10') + 0.6), TITLE_Y, 100),
           title(['LESS TIME', 'TO SHOOT'], [1], r3(L(62, 's10') + 0.6), r3(L(67, 's10') - 0.05), TITLE_Y, 100),
           title(['WATCH', 'THE CORNERS'], [1], r3(L(67, 's10') - 0.05), d, TITLE_Y, 100, accent=RED)], req=req(d, ['O1', 'O3', 'X1', 'X3', 'O5']))
    # 12 DIFFERENT OPPONENTS. DIFFERENT PRIORITIES. stacked: 2-3 stops the drive (top) / 3-2 pressures the wing (bottom)
    d = dur['s11']
    TOP = cam([('drive23', [1.6, 2.6, 3.6, 4.4])], ['O2', 'X2', 'X5', 'X1', 'X3', 'X4'], 0, 30, 46, aspect=1080 / 960, extra=RIM3,
              safe=(0.05, 0.12, 0.2, 0.08))
    BOT = cam([('wing32', [0.6, 1.6, 2.4, 3.0])], ['O1', 'O3', 'X1', 'X3', 'X5'], 0, 30, 46, aspect=1080 / 960, extra=RIM3,
              safe=(0.05, 0.12, 0.12, 0.25))
    split = {'play': 'wing32', 'remap': [[0, 0.4], [d, r3(min(PL['wing32']['duration'], 0.4 + d * 0.6))]], 'camera': hold(d, BOT), 'ratio': 0.5, 'seam': 'brand',
             'ov3': [lines_ov('3-2', -0.6, d, labels=False, stagger=0.0), sep('X1', 'O3', 1.0, d)]}
    E.add('s11', '12 STRONG INSIDE TEAM? 2-3 (top, drive stopped) / DANGEROUS WING SHOOTERS? 3-2 (bottom, catch pressured)', cuts['s11'], 'drive23',
          [[0, 1.4], [d, r3(min(md['end'], 1.4 + d * 0.62))]], hold(d, TOP),
          [lines_ov('2-3', -0.6, d, labels=False, stagger=0.0), yroute('O2', md['drive'], md['decide'], 0.0, d)],
          [chip('STRONG INSIDE TEAM? → 2-3', 0.0, d, 50, 'gold', 70, look=None), chip('DANGEROUS WING SHOOTERS? → 3-2', 0.25, d, 50, 'gold', 1030, look=None)], split=split)
    # 13 CLOSE: WHICH ONE WOULD YOU USE? the two cards, CTA, short logo
    d = dur['close']
    t_cta = r3(we(78) - cuts['close'] + 0.05)
    E.add('close', '13 CLOSE: cards 2-3 / 3-2 unpicked + question + CTA + logo', cuts['close'], 'form32', [[0, 3.0], [d, r3(3.0 + d)]], hold(d, B2a),
          [lines_ov('3-2', -0.6, d, labels=False, stagger=0.0)],
          [{'type': 'scrim', 'opacity': 0.45, 'from': 0.0, 'to': d},
           title(['WHICH ONE', 'WOULD YOU USE?'], [1], 0.0, d, TITLE_Y, 96),
           {'type': 'choice', 'options': [{'label': '2-3', 'sub': 'PROTECT THE BASKET'}, {'label': '3-2', 'sub': 'PRESSURE THE WINGS'}], 'y': 560, 'from': 0.0, 'to': d},
           cta(t_cta, d, 1590), logo(r3(d - 1.2), d, 1690, 130)])
    hide = [[0.0, r3(cuts['s4'] + 0.1)], [r3(cuts['close']), t_end]]
    kw = ['scoring.', 'change?', 'five', 'two', 'top', 'three', 'rim.', '2-3.', 'inside.', 'drive.', 'wing', 'shooters', '3-2.', 'higher,',
          'pressure', 'corners.', 'opponents.', 'priorities.']
    props = episode('e2a-zone-comparison-b-coaching-challenge', 'TRIPLE IMPACT B - THE COACHING CHALLENGE', voice, W, GROUPS, E.shots, t_end, hide, kw)
    if nosubs:
        props['episode']['noSubtitles'] = True
    return props, {'duration': t_end, 'cuts': cuts, 'dur': dur, 'speeds': E.speeds, 'req': E.req}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--voice', default='ti/b/mix.final.wav'); ap.add_argument('--req-out')
    ap.add_argument('--nosubs', action='store_true')
    a = ap.parse_args()
    props, meta = build(words('b'), a.voice, a.nosubs)
    if a.req_out:
        json.dump(meta['req'], open(a.req_out, 'w'), indent=1)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps({k: v for k, v in meta.items() if k != 'req'}))
