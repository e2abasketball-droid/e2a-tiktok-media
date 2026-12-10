#!/usr/bin/env python3
"""PROJECT TRIPLE IMPACT - VERSION C "THE BASKETBALL EXPERIMENT" (Trial Reel 2), 9:16, ~40 s. Owner brief 2026-12-10.

Personality: a controlled experiment. Near-overhead cameras, E2A TACTICAL BLUEPRINT MODE (screen look: navy tint, grid,
corner ticks), E2A TACTICAL COMPARISON LAB = stacked live views (top 2-3 / bottom 3-2) running the SAME offence at the same
clock, so only the defence changes. Every number on screen is computed here from the validated play coordinates
(geometric proximity in metres, labelled as such), never a statistic. Modern / technological bed (drive_b).
AUDIO FIRST: ONE Nathaniel take (public/ti/nathaniel-ti-c-take-raw.mp3) fitted by _voice-ti.py.
  python3 tactical/episodes/_gen-ti-c.py --out /tmp/tic.json [--req-out req.json] [--nosubs]"""
import argparse, json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ti'))
from ti_lib import (ALL, CYAN, DEF, GOLD, GREEN, M, PL, RED, RIM3, Edit, area, cam, chip, droute, episode, key, lines_ov,  # noqa: E402
                    logo, pdash, protect, r3, ring, sep, title, words, yroute, cta, dist, rim_dist, pos)

TITLE_Y, CHIP_Y = 150, 330
GROUPS = [3, 4, 3, 4, 3, 5, 3, 3, 5, 6, 6, 5, 4, 3, 3, 5, 5, 5, 3, 2, 5]
YAW, PITCH, FOV = (float(x) for x in os.environ.get('TIC_CAM', '90,16,44').split(','))
HALF = 1080 / 960
SAFE_T = (0.05, 0.12, 0.17, 0.06)      # top panel
SAFE_B = (0.05, 0.12, 0.1, 0.16)       # bottom panel (subtitles at the bottom of the frame)


def m(x):
    return f'{x:.1f} m'


def facts():
    """lab numbers from the validated plays (asserted against the brief's tactical claims)"""
    near = {z: [x for x in DEF if rim_dist(p, x, 1.0) <= 3.5] for z, p in (('2-3', 'form23'), ('3-2', 'form32'))}
    wing = {z: [x for x in DEF if abs(pos(p, x, 1.0)[0]) >= 3.0 and 4.5 <= pos(p, x, 1.0)[1] <= 8.5] for z, p in (('2-3', 'form23'), ('3-2', 'form32'))}
    kick = {z: dist(p, 'X4', 'O4', M[p]['catch2']) for z, p in (('2-3', 'drive23'), ('3-2', 'drive32'))}
    clo = {z: dist(p, 'X1', 'O3', M[p]['catch1']) for z, p in (('2-3', 'wing23'), ('3-2', 'wing32'))}
    mw = M['wing32']
    a, b = pos('wing32', 'X3', mw['x3go']), pos('wing32', 'X3', mw['x3set'])
    run = ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
    assert len(near['2-3']) == 3 and len(near['3-2']) == 2 and len(wing['2-3']) == 0 and len(wing['3-2']) == 2
    assert kick['3-2'] > kick['2-3'] + 1.0 and clo['3-2'] < clo['2-3'] - 0.5
    return {'near': {k: len(v) for k, v in near.items()}, 'wing': {k: len(v) for k, v in wing.items()}, 'kick': kick, 'clo': clo, 'run': run}


def build(W, voice, nosubs=False):
    w = lambda i: W[i]['start']
    we = lambda i: W[i]['end']
    t_end = 40.25
    F = facts()
    E = Edit()
    hold = lambda d, cm: [key(0, cm), key(d, cm)]
    LY = YAW  # floor labels face the full-screen camera
    OV = cam([('form23', [1.0]), ('form32', [1.0]), ('wing23', [1.6, 2.4]), ('wing32', [1.6, 3.0, 4.0]), ('morph', [1.0, 3.0])], ALL, YAW, PITCH, FOV,
             extra=RIM3, safe=(0.05, 0.12, 0.24, 0.24))
    TOPC = cam([('drive23', [0.5, 2.5, 4.8]), ('wing23', [1.6, 3.0]), ('form23', [1.0])], ALL, 0, 20, FOV, aspect=HALF, extra=RIM3, safe=SAFE_T)
    BOTC = cam([('drive32', [0.5, 2.5, 4.8]), ('wing32', [1.6, 3.0, 4.2]), ('form32', [1.0])], ALL, 0, 20, FOV, aspect=HALF, extra=RIM3, safe=SAFE_B)
    md2, md3, mw2, mw3, mk = M['drive23'], M['drive32'], M['wing23'], M['wing32'], M['morph']
    BP = lambda d, lab=True: {'type': 'blueprint', **({'label': 'E2A COMPARISON LAB'} if lab else {}), 'from': 0.0, 'to': r3(d)}
    cuts = {'hook': 0.0, 'same': r3(w(14) - 0.15), 'c23': r3(w(22) - 0.12), 't1': r3(w(33) - 0.12), 'pivot': r3(w(45) - 0.12),
            'c32': r3(w(54) - 0.12), 't2': r3(w(65) - 0.12), 'cmp': r3(w(75) - 0.12), 'close': r3(w(80) - 0.15)}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda i, sh: r3(w(i) - cuts[sh])
    req = lambda d, ids=ALL: {'ids': ids, 'from': 0.0, 'to': d}

    # 01 HOOK: the 2-3 shrinks the inside... then the ball goes to the wing (reveal the threat) -> EVERY DEFENCE HAS A TRADE-OFF
    d = dur['hook']
    t_bec = L(7, 'hook')
    rm = [[0, 0.0], [1.0, 0.0], [r3(1.0 + mw2['release'] + 0.1), r3(mw2['release'] + 0.1)], [d, r3(min(PL['wing23']['duration'], mw2['release'] + 0.1 + (d - 1.0 - mw2['release'] - 0.1) * 0.5))]]
    E.add('hook', '01 HOOK: 2-3 packs the paint (cyan) -> swing to the wing, X1 late (measured, red) -> EVERY DEFENCE HAS A TRADE-OFF', cuts['hook'], 'wing23',
          rm, hold(d, OV),
          [area((0.0, 2.6), 2.5, 0.0, r3(1.0 + mw2['catch1'])), pdash('O1', 'O3', mw2['pass1'], mw2['catch1'], 0.9, 3.0),
           ring('O3', r3(1.0 + mw2['catch1'] - 0.3), d, RED, lite=False), sep('X1', 'O3', r3(1.0 + mw2['catch1'] - 0.25), d, RED)],
          [title(["WHY DOESN'T EVERY TEAM", 'DEFEND LIKE THIS?'], [1], -0.6, r3(t_bec - 0.05), TITLE_Y, 84, noIn=True),
           title(['EVERY DEFENCE HAS', 'A TRADE-OFF'], [1], r3(t_bec - 0.05), d, TITLE_Y, 84),
           chip('INSIDE: PACKED', 0.2, r3(1.0 + mw2['catch1']), 48, 'blue', 1180, look=None),
           chip('WING: LATE CLOSEOUT', r3(1.0 + mw2['catch1']), d, 48, 'red', 1180, look=None)], lo=0.0, req=req(d))
    # 02 SAME FIVE DEFENDERS -> blueprint mode switches on
    d = dur['same']
    E.add('same', '02 BLUEPRINT MODE ON: SAME FIVE DEFENDERS, protect spaces together', cuts['same'], 'form23', [[0, 1.0], [d, r3(1.0 + d)]], hold(d, OV),
          [*[ring(x, L(17, 'same') - 0.05, d, GOLD) for x in DEF], protect(r3(L(19, 'same') - 0.05), d)],
          [BP(d), title(['SAME FIVE', 'DEFENDERS'], [1], r3(L(17, 'same') - 0.1), d, TITLE_Y, 96)], req=req(d))
    # 03 COUNT: 2 HIGH + 3 NEAR THE BASKET
    d = dur['c23']
    t2, t3 = L(25, 'c23'), L(29, 'c23')
    E.add('c23', '03 COUNT 2 + 3 (live line bands + numbers)', cuts['c23'], 'form23', [[0, r3(1.0 + dur['same'])], [d, r3(1.0 + dur['same'] + d)]], hold(d, OV),
          [lines_ov('2-3', r3(t2 - 0.05), d, stagger=r3(t3 - t2), yaw=LY)],
          [BP(d), title(['THE 2-3'], [0], -0.2, d, TITLE_Y, 110),
           {'type': 'score', 'text': '2 + 3', 'size': 150, 'y': 1150, 'from': r3(t3 + 0.2), 'to': d}], req=req(d))
    # 04 TEST 01 - INSIDE: same drive vs 2-3 (top) and 3-2 (bottom), same clock; numbers at the end
    d = dur['t1']
    p0 = 1.25
    rm = [[0, p0], [r3(d - 1.5), r3(md2['catch2'] + 0.3)], [d, r3(md2['catch2'] + 0.3)]]
    tt = r3(d - 1.6)
    split = {'play': 'drive32', 'remap': rm, 'camera': hold(d, BOTC), 'ratio': 0.5, 'seam': 'brand',
             'ov3': [lines_ov('3-2', -0.6, 1.2, labels=False, stagger=0.0), yroute('O2', md3['drive'], md3['decide'], 0.6, tt),
                     sep('X4', 'O4', r3(tt - 0.2), d, RED)]}
    E.add('t1', '05 TEST 01 INSIDE: identical drive, 2-3 top / 3-2 bottom; corner closeout after the kick-out measured', cuts['t1'], 'drive23', rm, hold(d, TOPC),
          [lines_ov('2-3', -0.6, 1.2, labels=False, stagger=0.0), yroute('O2', md2['drive'], md2['decide'], 0.6, tt), sep('X4', 'O4', r3(tt - 0.2), d, CYAN)],
          [BP(d, False), chip('2-3', 0.0, d, 60, 'gold', 60, look=None), chip('3-2', 0.0, d, 60, 'gold', 1000, look=None),
           chip('TEST 01 — INSIDE', 0.0, d, 44, 'white', 905, look=None),
           {'type': 'scrim', 'opacity': 0.55, 'from': tt, 'to': d},
           {'type': 'labTable', 'cols': ['2-3', '3-2'], 'y': 640, 'from': tt, 'to': d, 'note': 'GEOMETRIC PROXIMITY FROM THE PLAY COORDINATES',
            'rows': [{'label': 'NEAR THE RIM AT THE SET (≤ 3.5 m)', 'a': str(F['near']['2-3']), 'b': str(F['near']['3-2']), 'hi': 'a'},
                     {'label': 'CORNER CLOSEOUT AFTER THE KICK-OUT', 'a': m(F['kick']['2-3']), 'b': m(F['kick']['3-2']), 'hi': 'a'}]}], lo=0.3, hi=1.0,
          req=req(d, ['O2', 'X2', 'X5', 'X3']), split=split)
    # 05 BUT MOVE THE BALL OUTSIDE... (2-3, ball to the wing)
    d = dur['pivot']
    p5 = 0.45
    E.add('pivot', '06 BUT MOVE THE BALL OUTSIDE: swing to the wing vs the 2-3', cuts['pivot'], 'wing23', [[0, p5], [d, r3(min(mw2['release'] - 0.05, p5 + d * 0.45))]],
          hold(d, OV), [pdash('O1', 'O3', mw2['pass1'], mw2['catch1'], 0.0, d), ring('O3', r3((mw2['catch1'] - p5) / 0.45 - 0.2), d, RED, lite=False)],
          [BP(d), title(['MOVE THE BALL', 'OUTSIDE…'], [1], 0.0, d, TITLE_Y, 96)], req=req(d))
    # 06 A 3-2: three higher, two near the basket (live morph, counted)
    d = dur['c32']
    t3h, t2n = L(57, 'c32'), L(61, 'c32')
    rm = [[0, 0.55], [r3(mk['set'] - 0.55), mk['set']], [d, r3(mk['set'] + d - (mk['set'] - 0.55))]]
    E.add('c32', '07 THE 3-2: live morph (next possession), count 3 + 2', cuts['c32'], 'morph', rm, hold(d, OV),
          [ring('X5', 0.0, d, GOLD, lite=False, size=1.15), lines_ov('3-2', r3(t3h - 0.05), d, stagger=r3(t2n - t3h), yaw=LY)],
          [BP(d), title(['THE 3-2'], [0], -0.2, d, TITLE_Y, 110), {'type': 'micro', 'text': 'NEXT POSSESSION · NEW DEFENCE', 'y': 330, 'from': 0.0, 'to': d},
           {'type': 'score', 'text': '3 + 2', 'size': 150, 'y': 1150, 'from': r3(t2n + 0.2), 'to': d}], lo=0.0, req=req(d))
    # 07 TEST 02 - WING SHOOTER: identical swing vs 2-3 (top) / 3-2 (bottom); then the 3-2 corner
    d = dur['t2']
    p7 = 0.4
    tc = L(72, 't2')
    rmT = [[0, p7], [d, r3(min(PL['wing23']['duration'], p7 + d * 0.86))]]
    rmB = [[0, p7], [d, r3(min(PL['wing32']['duration'], p7 + d * 0.86))]]
    tcat = r3((mw2['catch1'] - p7) / 0.86)
    split = {'play': 'wing32', 'remap': rmB, 'camera': hold(d, BOTC), 'ratio': 0.5, 'seam': 'brand',
             'ov3': [sep('X1', 'O3', r3(tcat - 0.4), r3(tc - 0.1), CYAN), pdash('O3', 'O5', mw3['pass2'], mw3['catch2'], r3(tc - 0.6), d),
                     ring('O5', r3(tc - 0.3), d, GREEN, lite=False), droute('X3', mw3['x3go'], mw3['x3set'], r3(tc - 0.4), d, RED)]}
    E.add('t2', '08 TEST 02 WING SHOOTER: same swing; closeout at the catch measured (2-3 vs 3-2) -> WATCH THE CORNERS', cuts['t2'], 'wing23', rmT,
          hold(d, TOPC), [sep('X1', 'O3', r3(tcat - 0.4), d, RED)],
          [BP(d, False), chip('2-3', 0.0, d, 60, 'gold', 60, look=None), chip('3-2', 0.0, d, 60, 'gold', 1000, look=None),
           chip('TEST 02 — WING SHOOTER', 0.0, r3(tc - 0.05), 44, 'white', 905, look=None),
           chip('WATCH THE CORNERS', r3(tc - 0.05), d, 50, 'red', 895, look=None)], req=req(d, ['O1', 'O3', 'X1']), split=split)
    # 08 SAME FIVE DEFENDERS. DIFFERENT SPACES. lab table over both structures
    d = dur['cmp']
    split = {'play': 'form32', 'remap': [[0, 4.0], [d, r3(4.0 + d)]], 'camera': hold(d, BOTC), 'ratio': 0.5, 'seam': 'brand',
             'ov3': [lines_ov('3-2', -0.6, d, stagger=0.0)]}
    E.add('cmp', '09 RESULTS: MORE PRESENCE INSIDE (2-3) / MORE PRESENCE ON THE WINGS (3-2), lab table', cuts['cmp'], 'form23', [[0, 4.0], [d, r3(4.0 + d)]],
          hold(d, TOPC), [lines_ov('2-3', -0.6, d, stagger=0.0)],
          [BP(d, False), {'type': 'scrim', 'opacity': 0.5, 'from': 0.0, 'to': d},
           {'type': 'labTable', 'cols': ['2-3', '3-2'], 'y': 560, 'from': 0.0, 'to': d, 'rowAt': [0.1, 0.45, 0.8, 1.15],
            'note': 'GEOMETRIC PROXIMITY FROM THE PLAY COORDINATES',
            'rows': [{'label': 'DEFENDERS NEAR THE RIM (≤ 3.5 m)', 'a': str(F['near']['2-3']), 'b': str(F['near']['3-2']), 'hi': 'a'},
                     {'label': 'DEFENDERS ON THE WINGS', 'a': str(F['wing']['2-3']), 'b': str(F['wing']['3-2']), 'hi': 'b'},
                     {'label': 'CLOSEOUT AT THE WING CATCH', 'a': m(F['clo']['2-3']), 'b': m(F['clo']['3-2']), 'hi': 'b'},
                     {'label': 'CORNER DEFENDER RUN (3-2)', 'a': '—', 'b': m(F['run'])}]},
           chip('MORE PRESENCE INSIDE', 0.2, d, 46, 'gold', 60, look=None), chip('MORE PRESENCE ON THE WINGS', 0.5, d, 46, 'gold', 1460, look=None)], split=split)
    # 09 CLOSE
    d = dur['close']
    t_cta = r3(we(84) - cuts['close'] + 0.05)
    split = {'play': 'form32', 'remap': [[0, 8.0], [d, r3(8.0 + d)]], 'camera': hold(d, BOTC), 'ratio': 0.5, 'seam': 'brand',
             'ov3': [lines_ov('3-2', -0.6, d, stagger=0.0)]}
    E.add('close', '10 CLOSE: WHICH ONE WOULD YOU USE? + CTA + logo', cuts['close'], 'form23', [[0, 8.0], [d, r3(8.0 + d)]], hold(d, TOPC),
          [lines_ov('2-3', -0.6, d, stagger=0.0)],
          [BP(d, False), chip('2-3', 0.0, d, 60, 'gold', 60, look=None), chip('3-2', 0.0, d, 60, 'gold', 1000, look=None),
           title(['WHICH ONE', 'WOULD YOU USE?'], [1], 0.0, d, 845, 84), cta(t_cta, d, 1590), logo(r3(d - 1.2), d, 1690, 130)], split=split)
    hide = [[0.0, r3(cuts['same'] + 0.1)], [r3(cuts['close']), t_end]]
    kw = ['priority.', 'five', '2-3', 'two', 'high', 'three', 'basket.', 'inside', 'rim.', 'outside,', 'changes.', '3-2', 'higher', 'wing',
          'shooters,', 'corners', 'spaces.']
    props = episode('e2a-zone-comparison-c-basketball-experiment', 'TRIPLE IMPACT C - THE BASKETBALL EXPERIMENT', voice, W, GROUPS, E.shots, t_end, hide, kw)
    if nosubs:
        props['episode']['noSubtitles'] = True
    return props, {'duration': t_end, 'cuts': cuts, 'dur': dur, 'speeds': E.speeds, 'req': E.req, 'facts': F}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--voice', default='ti/c/mix.final.wav'); ap.add_argument('--req-out')
    ap.add_argument('--nosubs', action='store_true')
    a = ap.parse_args()
    props, meta = build(words('c'), a.voice, a.nosubs)
    if a.req_out:
        json.dump(meta['req'], open(a.req_out, 'w'), indent=1)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps({k: v for k, v in meta.items() if k != 'req'}))
