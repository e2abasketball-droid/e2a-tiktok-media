#!/usr/bin/env python3
"""PROJECT TRIPLE IMPACT - VERSION A "THE TRANSFORMATION" (normal IG Reel), 9:16, ~40 s. Owner brief 2026-12-10.

Personality: premium tactical documentary. ONE elevated diagonal master camera for the whole story (same scale, so the
2-3 -> 3-2 change reads as a transformation), smooth graphics, cinematic bed (cine_a).
Signature effect: E2A LIVE ZONE MORPHING = the real morph play (ti-morph: X5 sprints up the key at human speed, the four
others adjust) + live gold line bands with their numbers (2 / 3) that follow the players and swap 2+3 -> 3+2 as the
defenders arrive. Shown as a coach's adjustment between possessions (ball held at the top), never as an in-play rotation.
AUDIO FIRST: ONE Nathaniel take (public/ti/nathaniel-ti-a-take-raw.mp3), fitted by _voice-ti.py (pauses only between
sentences). Words: tactical/episodes/ti/a/tia.words.json.
  python3 tactical/episodes/_gen-ti-a.py --out /tmp/tia.json [--req-out req.json] [--nosubs]"""
import argparse, json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ti'))
from ti_lib import (ALL, CYAN, DEF, GOLD, GREEN, M, PL, RED, RIM3, Edit, area, cam, chip, droute, episode, ftext, glow, key, lines_ov,  # noqa: E402
                    links, logo, pdash, pin, prev, protect, r3, ring, sep, title, words, yroute, cta, dist)

YAW, PITCH, FOV = (float(x) for x in os.environ.get("TIA_CAM", "-40,40,44").split(","))   # elevated diagonal documentary camera (pitch from straight down)
TITLE_Y, CHIP_Y = 165, 335
GROUPS = [3, 3, 3, 4, 3, 4, 3, 6, 5, 3, 4, 4, 4, 4, 4, 5, 5, 3, 2, 5]


def build(W, voice, nosubs=False):
    w = lambda i: W[i]['start']
    we = lambda i: W[i]['end']
    t_end = 40.0
    E = Edit()
    PT = [0.0, 3.0, 8.0]
    MC = cam([('form23', PT), ('form32', PT), ('morph', [0.0, 1.5, 3.0]), ('wing23', [1.6, 2.2]), ('wing32', [1.6, 3.0, 3.8]),
              ('drive23', [2.5, 3.6, 4.8]), ('drive32', [3.6, 4.8])], ALL, YAW, PITCH, FOV, extra=RIM3)
    MCT = cam([('form23', PT), ('form32', PT), ('morph', [0.0, 3.0])], DEF + ['O1'], YAW, PITCH, FOV, extra=RIM3)   # hook: tighter on the zone
    DC = cam([('drive23', [1.0, 2.5, 3.6, 4.8, 5.6])], ['O2', 'O4', 'X2', 'X5', 'X1', 'X4', 'X3'], YAW, PITCH, FOV, extra=RIM3)
    WC23 = cam([('wing23', [0.5, 1.6, 2.4, 3.3])], ['O1', 'O3', 'X1', 'X3', 'O5', 'X2'], YAW, PITCH, FOV, extra=RIM3)
    WC32 = cam([('wing32', [0.5, 1.6, 2.4, 3.3, 4.2])], ['O1', 'O3', 'X1', 'X3', 'O5', 'X5'], YAW, PITCH, FOV, extra=RIM3)
    hold = lambda d, c=MC: [key(0, c), key(d, c)]
    cuts = {'hook': 0.0, 'rw': r3(w(6) - 0.15), 'zone': None, 'lines': r3(w(13) - 0.12), 'drive': r3(w(23) - 0.45), 'out': r3(w(37) - 0.12),
            'morph': r3(w(45) - 0.12), 'z32': r3(w(53) - 0.12), 'wing': r3(w(57) - 0.1), 'c1': r3(w(67) - 0.1), 'c2': None, 'c3': r3(w(70) - 0.08),
            'c4': None, 'close': r3(w(72) - 0.15)}
    cuts['zone'] = r3(cuts['rw'] + 0.55)
    cuts['c2'] = r3(cuts['c1'] + (cuts['c3'] - cuts['c1']) / 2)
    cuts['c4'] = r3(cuts['c3'] + (cuts['close'] - cuts['c3']) / 2)
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda i, sh: r3(w(i) - cuts[sh])
    req = lambda d, ids=ALL: {'ids': ids, 'from': 0.0, 'to': d}

    # ------------------------------------------------------------------ 01 HOOK: 2-3 + numbers -> ONE (X5 gold) -> EVERYTHING CHANGES (live morph)
    d = dur['hook']
    mm = M['morph']
    t_one, t_ev = L(1, 'hook'), L(4, 'hook')
    p_go = mm['go']
    rm = [[0, 0.0], [r3(t_ev - p_go + 0.05), 0.0], [r3(t_ev + 0.05), p_go], [r3(t_ev + 0.05 + (mm['set'] - p_go)), mm['set']], [d, r3(mm['set'] + (d - t_ev - 0.05 - (mm['set'] - p_go)))]]
    E.add('hook', '01 HOOK: 2-3 with live 2/3 numbers, ONE = X5 gold outline, EVERYTHING CHANGES = live morph to the 3-2', cuts['hook'], 'morph', rm,
          [key(0, MCT), key(d, MCT)],
          [lines_ov('2-3', -0.6, r3(t_ev + 0.35), stagger=0.0), ring('X5', r3(t_one - 0.1), d, GOLD, lite=False, size=1.15),
           prev(['X5'], p_go, mm['set'], r3(t_ev + 0.2), d), lines_ov('3-2', r3(t_ev + 0.05 + (mm['set'] - p_go) - 0.15), d, stagger=0.0)],
          [title(['ONE DEFENDER.'], [0], -0.6, r3(t_ev - 0.05), TITLE_Y, 104, noIn=True),
           title(['ONE DEFENDER.', 'BIG DIFFERENCE.'], [1], r3(t_ev - 0.05), d, TITLE_Y, 104)], lo=0.0, req=req(d, DEF + ['O1']))
    # ------------------------------------------------------------------ 02 editorial rewind to the 2-3 (clearly marked)
    d = dur['rw']
    pe = r3(mm['set'] + 0.6)
    E.add('rw', '02 editorial rewind 3-2 -> 2-3 (REWIND tag)', cuts['rw'], 'morph', [[0, pe], [r3(d - 0.05), 0.0], [d, 0.0]], hold(d, MC), [],
          [{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': r3(d)}], lo=0.0, rewind=True)
    # ------------------------------------------------------------------ 03 PROTECT SPACE TOGETHER (2-3, cyan responsibilities, light links)
    d = dur['zone']
    E.add('zone', '03 IN A ZONE: players protect spaces together (cyan responsibility discs + links)', cuts['zone'], 'form23', [[0, 0.3], [d, r3(0.3 + d)]],
          hold(d), [protect(L(9, 'zone') - 0.1, d), links('2-3', L(10, 'zone'), d, op=0.75)],
          [chip('PROTECT SPACE TOGETHER', L(9, 'zone') - 0.1, d, 60, 'blue', CHIP_Y)], req=req(d))
    # ------------------------------------------------------------------ 04 2 UP TOP / 3 NEAR THE BASKET -> THE 2-3
    d = dur['lines']
    t2, t3, t23 = L(13, 'lines'), L(16, 'lines'), L(20, 'lines')
    E.add('lines', '04 TWO UP TOP (gold band + 2) / THREE NEAR THE BASKET (band + 3) -> THE 2-3', cuts['lines'], 'form23',
          [[0, r3(0.3 + cuts['lines'] - cuts['zone'])], [d, r3(0.3 + cuts['lines'] - cuts['zone'] + d)]], hold(d),
          [lines_ov('2-3', t2 - 0.05, d, stagger=r3(t3 - t2))],
          [chip('2 UP TOP', t2 - 0.05, d, 58, 'gold', CHIP_Y), chip('3 NEAR THE BASKET', t3 - 0.05, d, 58, 'gold', CHIP_Y + 82),
           title(['THE 2-3'], [0], t23 - 0.1, d, TITLE_Y, 120)], req=req(d))
    # ------------------------------------------------------------------ 05 rim attack vs the 2-3: credible help, kick-out meets a short closeout
    d = dur['drive']
    md = M['drive23']
    p0 = 0.45
    a1 = md['drive'] + 0.85                       # slow down while the help arrives
    rm = [[0, p0], [r3(a1 - p0), a1], [r3(a1 - p0 + 1.1), r3(a1 + 0.66)]]
    rest = md['end'] - (a1 + 0.66)
    rm.append([r3(min(d, rm[-1][0] + rest)), md['end']])
    if rm[-1][0] < d:
        rm.append([d, md['end']])
    t_help = r3(rm[1][0] - 0.6)
    tk = r3(rm[2][0] + (md['pass2'] - (a1 + 0.66)))
    E.add('drive', '05 ATTACK THE RIM vs 2-3: drive (yellow), X5 + X1 help in front (cyan), kick-out meets X4 short closeout', cuts['drive'], 'drive23', rm,
          hold(d, DC), [yroute('O2', md['drive'], md['decide'], 0.4, tk), droute('X5', md['drive'], md['decide'] + 0.2, t_help - 0.3, tk),
                    area((0.0, 2.4), 2.1, r3(t_help), tk, CYAN), pdash('O2', 'O4', md['pass2'], md['catch2'], tk - 0.05, d), sep('X4', 'O4', r3(tk + 0.3), d)],
          [chip('ATTACK THE RIM', 0.15, r3(L(29, 'drive') - 0.05), 52, 'red', CHIP_Y),
           title(['PROTECT', 'THE BASKET'], [1], r3(L(29, 'drive') - 0.05), d, TITLE_Y, 100)], lo=0.5, req=req(d, ['O2', 'O4', 'X2', 'X5', 'X1', 'X4', 'X3']))
    # ------------------------------------------------------------------ 06 BUT WHAT IF THE DANGER COMES FROM OUTSIDE? wing catch vs the 2-3
    d = dur['out']
    mw = M['wing23']
    rm = [[0, 0.35], [d, r3(min(PL['wing23']['duration'], 0.35 + d))]]
    E.add('out', '06 DANGER OUTSIDE: swing to the wing, X1 closes out from the elbow (measured), contested three', cuts['out'], 'wing23', rm, hold(d, WC23),
          [pdash('O1', 'O3', mw['pass1'], mw['catch1'], 0.0, 1.6), ring('O3', 1.0, d, RED, lite=False),
           sep('X1', 'O3', r3(mw['catch1'] - 0.35), r3(mw['release'] - 0.35 + 0.6), RED)],
          [title(['DANGER', 'OUTSIDE?'], [1], r3(L(41, 'out') - 0.1), d, TITLE_Y, 104, accent=RED)], req=req(d, ['O1', 'O3', 'X1', 'X3', 'O5', 'X2']))
    # ------------------------------------------------------------------ 07 LIVE ZONE MORPHING (same master camera): X5 up, the rest adjust
    d = dur['morph']
    t_up, t_adj = L(48, 'morph'), L(50, 'morph')
    lead = r3(t_up - p_go - 0.05)
    rm = [[0, 0.0], [max(0.05, lead), 0.0], [r3(lead + mm['set']), mm['set']], [d, r3(mm['set'] + d - lead - mm['set'])]]
    E.add('morph', '07 E2A LIVE ZONE MORPHING: next possession, X5 sprints up, wings slide out, posts in; 2+3 -> 3+2 live', cuts['morph'], 'morph', rm,
          hold(d), [lines_ov('2-3', 0.0, r3(t_up + 0.35), labels=True, stagger=0.0), ring('X5', 0.0, d, GOLD, lite=False, size=1.15),
                    prev(DEF, p_go, mm['set'], r3(t_up + 0.25), d), lines_ov('3-2', r3(lead + mm['set'] - 0.15), d, stagger=0.0)],
          [{'type': 'micro', 'text': "COACH'S ADJUSTMENT", 'y': 420, 'from': 0.05, 'to': d},
           title(['MOVE ONE', 'DEFENDER UP'], [1], L(45, 'morph') - 0.05, r3(t_adj - 0.05), TITLE_Y, 100),
           title(['ADJUST', 'THE REST'], [1], r3(t_adj - 0.05), d, TITLE_Y, 100)], lo=0.0, req=req(d))
    # ------------------------------------------------------------------ 08 NOW IT'S A 3-2
    d = dur['z32']
    E.add('z32', "08 NOW IT'S A 3-2 (3 up top, 2 near the basket)", cuts['z32'], 'form32', [[0, 2.0], [d, r3(2.0 + d)]], hold(d),
          [lines_ov('3-2', -0.6, d, stagger=0.0)], [title(['THE 3-2'], [0], r3(L(56, 'z32') - 0.1), d, TITLE_Y, 120)], req=req(d))
    # ------------------------------------------------------------------ 09 wing pressure (X1 on the catch) + the corner (X3 long run)
    d = dur['wing']
    mw = M['wing32']
    rm = [[0, 0.5], [d, r3(min(PL['wing32']['duration'], 0.5 + d))]]
    tc = r3(L(64, 'wing'))
    E.add('wing', '09 PRESSURE WING SHOOTERS (X1 on the catch, measured) -> corners need attention (O5 green, X3 long run)', cuts['wing'], 'wing32', rm,
          hold(d, WC32), [pdash('O1', 'O3', mw['pass1'], mw['catch1'], 0.0, 1.3), sep('X1', 'O3', r3(mw['catch1'] - 0.55), r3(mw['pass2'] - 0.5 + 0.1), CYAN),
                    pdash('O3', 'O5', mw['pass2'], mw['catch2'], r3(mw['pass2'] - 0.5), d), ring('O5', r3(mw['pass2'] - 0.5), d, GREEN, lite=False),
                    droute('X3', mw['x3go'], mw['x3set'], r3(mw['x3go'] - 0.5), d)],
          [chip('PRESSURE WING SHOOTERS', 0.1, tc - 0.05, 56, 'gold', CHIP_Y),
           chip('WATCH THE CORNERS', tc - 0.05, d, 56, 'red', CHIP_Y)], req=req(d, ['O1', 'O3', 'X1', 'X3', 'O5', 'X5']))
    # ------------------------------------------------------------------ 10-13 match cuts 2-3 / 3-2 / 2-3 / 3-2, same camera and scale
    caps = {'c1': ('form23', '2-3', 'PROTECT THE BASKET'), 'c2': ('form32', '3-2', 'PRESSURE THE WINGS'),
            'c3': ('form23', '2-3', 'PROTECT THE BASKET'), 'c4': ('form32', '3-2', 'PRESSURE THE WINGS')}
    for k, (pl, z, cap) in caps.items():
        d = dur[k]
        big = ['SAME FIVE', 'PLAYERS.'] if k in ('c1', 'c2') else ['DIFFERENT', 'PRIORITIES.']
        E.add(k, f'MATCH CUT {z}: {cap}', cuts[k], pl, [[0, 5.0], [d, r3(5.0 + d)]], hold(d),
              [lines_ov(z, -0.6, d, stagger=0.0)],
              [title(big, [1], -0.6, d + 0.6, TITLE_Y, 100, noIn=k in ('c2', 'c4'), noOut=k in ('c1', 'c3')),
               chip(f'{z}  {cap}', 0.0, d, 56, 'gold', CHIP_Y + 60, look=None)], req=req(d))
    # ------------------------------------------------------------------ 14 CLOSE: WHICH ONE WOULD YOU USE? both structures, CTA, short logo
    d = dur['close']
    split = {'play': 'form32', 'remap': [[0, 7.0], [d, r3(7.0 + d)]], 'camera': hold(d, MCT), 'ov3': [lines_ov('3-2', -0.6, d, stagger=0.0)],
             'ratio': 0.5, 'seam': 'brand'}
    t_cta = r3(we(76) - cuts['close'] + 0.05)
    E.add('close', '14 CLOSE: 2-3 (top) / 3-2 (bottom) + WHICH ONE WOULD YOU USE? + CTA + logo', cuts['close'], 'form23', [[0, 7.0], [d, r3(7.0 + d)]],
          hold(d, MCT), [lines_ov('2-3', -0.6, d, stagger=0.0)],
          [chip('2-3', 0.0, d, 64, 'gold', 70, look=None), chip('3-2', 0.0, d, 64, 'gold', 1030, look=None),
           title(['WHICH ONE', 'WOULD YOU USE?'], [1], 0.0, d, 845, 84),
           cta(t_cta, d, 1590), logo(r3(d - 1.2), d, 1690, 130)], split=split)
    hide = [[0.0, r3(cuts['zone'] + 0.1)], [r3(cuts['close']), t_end]]
    kw = ['Two', 'top.', 'Three', 'basket.', '2-3.', 'rim,', 'inside.', 'outside?', 'up', '3-2.', 'wing', 'shooters,', 'corners', 'priorities.']
    props = episode('e2a-zone-comparison-a-transformation', 'TRIPLE IMPACT A - THE TRANSFORMATION', voice, W, GROUPS, E.shots, t_end, hide, kw)
    if nosubs:
        props['episode']['noSubtitles'] = True
    return props, {'duration': t_end, 'cuts': cuts, 'dur': dur, 'speeds': E.speeds, 'req': E.req}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--voice', default='ti/a/mix.final.wav'); ap.add_argument('--req-out')
    ap.add_argument('--nosubs', action='store_true')
    a = ap.parse_args()
    props, meta = build(words('a'), a.voice, a.nosubs)
    if a.req_out:
        json.dump(meta['req'], open(a.req_out, 'w'), indent=1)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps({k: v for k, v in meta.items() if k != 'req'}))
