#!/usr/bin/env python3
"""TRIPLE IMPACT V2 - VERSION A "THE TRANSFORMATION" (normal IG Reel), 9:16. Owner brief V2 2026-12-10 10:51Z, sec. 28-36.

AUDIO FIRST / CONTINUOUS NARRATION: the edit is cut on the words of ONE continuous take (v2/tiv2a.words.json), used as is
(no inserted pauses). The voice is ONE global track at the root of the composition (Tactical3D <Audio>), never inside a shot.
Look: premium documentary, ONE stable basket-up camera family (Mobile-First C2), smooth progressive graphics, cine_a bed.
Signature: LIVE ZONE MORPHING V2 = the real morph play with the live Responsibility Map V2 (cells follow the defenders, so the
areas transform with them) + Formation Counting V2 (2/3 -> 3/2) + X5 gold outline + ghost marks of the old spots.
  python3 tactical/episodes/ti/v2/_gen-tiv2-a.py --out /tmp/tiv2a.json [--req-out r.json] [--nosubs]"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D); sys.path.insert(0, os.path.dirname(D))
from ti_lib import (ALL, CYAN, DEF, GOLD, GREEN, M, PL, RED, RIM3, Edit, chip, episode, key, lines_ov, logo, pdash, pin, prev,  # noqa: E402
                    r3, title, yroute, cta)
import v2_lib as V  # noqa: E402
from v2_lib import cells, corner_zone, count_ov, drive_win, droute, mcam, pass_win, ring, shot_space, sub_groups, threat, widx  # noqa: E402

TY, TS, CY = 135, 88, 245          # title y / size, chip y (one title line + one chip, inside the mobile top safe band)
LOW23, TOP32 = ['X3', 'X5', 'X4'], ['X1', 'X5', 'X2']


def build(W, voice, nosubs=False):
    w = lambda i: W[i]['start']
    we = lambda i: W[i]['end']
    ix = lambda t, o=0: widx(W, t, o)
    t_end = 32.9
    E = Edit()
    PT = [0.0, 2.0, 4.0]
    # MOBILE-FIRST camera family (basket at the top). C1 = V1 diagonal framing of all ten players, for the report.
    MA = mcam('A master (formations + morph)', [('form23', PT), ('form32', PT), ('morph', [0.0, 1.0, 2.2])], DEF + ['O1', 'O2', 'O3'], c2=(0, 40, 38))
    MH = mcam('A hook (2-3 -> 3-2)', [('morph', [0.0, 1.2, 2.2, 3.0])], DEF + ['O1'], c2=(0, 40, 38))
    DC = mcam('A rim attack vs 2-3', [('drive23', [1.9, 2.6, 3.3, 3.9, 4.3])], ['O2', 'X2', 'X5', 'X1', 'X4', 'X3', 'O1'], c2=(0, 40, 38))
    WC = mcam('A wing threat vs 2-3', [('wing23', [0.2, 1.0, 1.6, 2.2, 2.9])], ['O1', 'O3', 'X1', 'X3', 'X5', 'X2'], c2=(0, 40, 38))
    W32 = mcam('A wing pressure + corner vs 3-2', [('wing32', [0.4, 1.5, 2.4, 3.0, 3.8, 4.15])], ['O1', 'O3', 'O5', 'X1', 'X3', 'X5'], c2=(0, 40, 38))
    SPT = mcam('A close split TOP panel (1080x960)', [('form23', [6.0, 9.0])], DEF, c2=(0, 40, 38), safe=(0.06, 0.06, 0.2, 0.2), aspect=1080 / 960)
    SPB = mcam('A close split BOTTOM panel (1080x960)', [('form32', [6.0, 9.0])], DEF, c2=(0, 40, 38), safe=(0.06, 0.06, 0.16, 0.34), aspect=1080 / 960)
    hold = lambda d, c=MA: [key(0, c), key(d, c)]

    i_in, i_with, i_esp, i_but, i_move2, i_now, i_with2, i_although, i_same, i_diff, i_which = (
        ix('In'), ix('With'), ix('especially'), ix('But'), ix('Move', 1), ix('Now'), ix('with', 1), ix('although'), ix('Same'), ix('different'), ix('Which'))
    cuts = {'hook': 0.0, 'rw': r3(w(i_in) - 0.12), 'zone': None, 'count': r3(w(i_with) - 0.1), 'drive': r3(w(i_esp) - 0.2),
            'out': r3(w(i_but) - 0.12), 'morph': r3(w(i_move2) - 0.12), 'z32': r3(w(i_now) - 0.1), 'wing': r3(w(i_with2) - 0.05),
            'c1': r3(w(i_same) - 0.1), 'c2': r3(w(i_diff) - 0.1), 'close': r3(w(i_which) - 0.12)}
    cuts['zone'] = r3(cuts['rw'] + 0.5)
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda i, sh: r3(w(i) - cuts[sh])
    # formation shots frame the defence + the top attackers (players bigger); corner attackers may sit outside
    req = lambda d, ids=DEF + ['O1', 'O2', 'O3']: {'ids': ids, 'from': 0.0, 'to': d}
    mm = M['morph']; p_go, p_set = mm['go'], mm['set']

    # 01 HOOK - first frame = the 2-3 counted (2 / 3) with its five responsibility cells; ONE = X5 gold outline;
    #    EVERYTHING CHANGES = live morph: X5 up, the four others adjust, cells + numbers transform to the 3-2.
    d = dur['hook']
    t_one, t_ev = L(ix('one'), 'hook'), L(ix('everything'), 'hook')
    lead = r3(t_ev - p_go + 0.1)
    rm = [[0, 0.0], [lead, 0.0], [r3(lead + p_set), p_set], [d, r3(p_set + d - lead - p_set)]]
    cnt23, _ = count_ov('2-3', 'morph', [0.0], -0.6, -0.6, r3(t_ev + 0.25), rings=False, size=1.9)
    cnt32, _ = count_ov('3-2', 'morph', [p_set, d - lead], r3(lead + p_set - 0.1), r3(lead + p_set - 0.1), d, rings=False, size=1.9)
    E.add('hook', '01 HOOK: 2-3 counted + 5 cells -> ONE (X5 gold) -> EVERYTHING CHANGES (live morph, cells/numbers transform)', cuts['hook'], 'morph', rm,
          hold(d, MH), [cells(-0.6, d, op=0.2, stagger=0.0), *cnt23, ring('X5', r3(t_one - 0.05), d, GOLD, False, 1.2),
                        prev(['X5'], p_go, p_set, r3(lead + 0.25), d), *cnt32],
          [title(['ONE DEFENDER.'], [0], -0.6, r3(t_ev - 0.05), TY, TS, noIn=True),
           title(['EVERYTHING CHANGES.'], [0], r3(t_ev - 0.05), d, TY, TS)], lo=0.0, req=req(d, DEF + ['O1']))
    # 02 editorial rewind back to the 2-3 (clearly marked, 0.5 s)
    d = dur['rw']
    E.add('rw', '02 editorial rewind 3-2 -> 2-3 (REWIND tag)', cuts['rw'], 'morph', [[0, r3(p_set + 0.3)], [r3(d - 0.04), 0.0], [d, 0.0]], hold(d),
          [cells(-0.6, d, op=0.2, stagger=0.0)], [{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': r3(d)}], lo=0.0, rewind=True)
    # 03 ALL FIVE DEFENDERS WORK TOGETHER TO PROTECT SPACE: Responsibility Map V2, the five cells pop one by one
    d = dur['zone']
    t5 = L(ix('five'), 'zone')
    E.add('zone', '03 IN A ZONE: five defenders, five responsibility cells (pop one by one), protect space together', cuts['zone'], 'form23',
          [[0, 0.3], [d, r3(0.3 + d)]], hold(d), [cells(r3(t5 - 0.15), d, op=0.24, stagger=0.16)],
          [chip('5 DEFENDERS · 5 SPACES', r3(t5 - 0.1), d, 54, 'blue', CY)], req=req(d))
    # 04 TWO UP TOP / THREE NEAR THE BASKET -> 2-3 ZONE -> MORE HELP INSIDE (cells of the low three merge)
    d = dur['count']
    t2, t3, t23, t_help = L(ix('two'), 'count'), L(ix('three'), 'count'), L(ix('two-three'), 'count'), L(ix('help'), 'count')
    pt0 = r3(0.3 + cuts['count'] - cuts['zone'])
    cnt, _ = count_ov('2-3', 'form23', [pt0, pt0 + d], r3(t2 - 0.05), r3(t3 - 0.05), r3(t_help - 0.05), ring_to=r3(t_help + 0.1))
    E.add('count', '04 FORMATION COUNTING V2: 2 (gold) then 3, 2-3 ZONE; MORE HELP INSIDE = low-three cells merge', cuts['count'], 'form23',
          [[0, pt0], [d, r3(pt0 + d)]], hold(d),
          [cells(-0.6, d, op=0.16, stagger=0.0, focus=[(r3(t2 - 0.1), [], 0.45), (r3(t_help - 0.15), LOW23, 0.3)],
                 merge={'ids': LOW23, 'at': r3(t_help - 0.1), 'color': CYAN}), *cnt],
          [title(['2 UP TOP'], [0], r3(t2 - 0.05), r3(t3 - 0.05), TY, TS), title(['3 NEAR THE BASKET'], [0], r3(t3 - 0.05), r3(t23 - 0.1), TY, TS, noIn=True),
           title(['2-3 ZONE'], [0], r3(t23 - 0.1), r3(t_help - 0.1), TY, 110, noIn=True),
           title(['PROTECT THE BASKET'], [0], r3(t_help - 0.1), r3(d + 0.6), TY, TS, noIn=True, noOut=True)], req=req(d))
    # 05 ESPECIALLY AGAINST TEAMS THAT ATTACK THE RIM: Dynamic Space Compression - the drive window shrinks as X5/X1/X4 help
    d = dur['drive']
    md = M['drive23']
    p0 = r3(md['catch1'] + 0.3)
    rm = [[0, p0], [d, r3(min(md['pass2'] + 0.25, p0 + d))]]
    if rm[-1][1] - p0 < d:
        rm = [[0, p0], [r3(md['pass2'] + 0.25 - p0), r3(md['pass2'] + 0.25)], [d, r3(md['pass2'] + 0.25)]]
    E.add('drive', '05 RIM ATTACK vs 2-3: threat O2 (yellow drive), green drive window shrinks as the low three help (cyan trails)', cuts['drive'], 'drive23', rm,
          hold(d, DC), [cells(-0.6, d, op=0.12, stagger=0.0, focus=[(-0.6, LOW23, 0.25)]),
                        *threat('O2', 0.0, r3(d), None, RED), yroute('O2', md['drive'], md['decide'], 0.1, d),
                        drive_win('O2', ['X1', 'X2', 'X3', 'X4', 'X5'], md['drive'] - 0.1, md['decide'] + 0.15, 0.0, d),
                        droute('X5', md['drive'], md['decide'] + 0.2, 0.2, d), droute('X1', md['drive'], md['decide'] + 0.2, 0.2, d)],
          [title(['PROTECT THE BASKET'], [0], -0.6, r3(d - 0.05), TY, TS, noIn=True)], lo=0.5, req=req(d, ['O2', 'X2', 'X5', 'X1', 'X4', 'X3']))
    # 06 BUT WHAT IF THE DANGER COMES FROM OUTSIDE? passing window -> shooter highlighted -> his space shrinks with X1's closeout
    d = dur['out']
    mw = M['wing23']
    p0 = 0.2
    rm = [[0, p0], [d, r3(min(PL['wing23']['duration'], p0 + d))]]
    lt = lambda pt: r3(pt - p0)
    E.add('out', '06 DANGER OUTSIDE: passing window O1->O3, shooter O3 (red), shot space shrinks with X1 recovery (trail)', cuts['out'], 'wing23', rm, hold(d, WC),
          [pass_win('O1', 'O3', ['X1', 'X2'], mw['pass1'], 0.0, lt(mw['pass1'] + 0.1)), pdash('O1', 'O3', mw['pass1'], mw['catch1'], lt(mw['pass1'] - 0.05), lt(mw['catch1'] + 0.4)),
           *threat('O3', lt(mw['pass1']), d, 'SHOOTER', RED), shot_space('O3', ['X1', 'X3'], lt(mw['catch1'] - 0.1), d, 0.9, 1.6),
           droute('X1', mw['x1go'], mw['x1set'], lt(mw['x1go']), d, CYAN), ring('X1', lt(mw['x1go']), d, CYAN, True, 1.0)],
          [title(['DANGER OUTSIDE?'], [0], r3(L(ix('danger'), 'out') - 0.1), d, TY, TS, accent=RED)], req=req(d, ['O1', 'O3', 'X1', 'X3', 'X2']))
    # 07 LIVE ZONE MORPHING V2: same camera, X5 up, the rest adjust; cells transform live, 2/3 -> 3/2, ghost marks of the old spots
    d = dur['morph']
    t_up, t_adj = L(ix('up', 1), 'morph'), L(ix('adjust'), 'morph')
    lead = r3(max(0.15, t_up - p_go - 0.35))
    rm = [[0, 0.0], [lead, 0.0], [r3(lead + p_set), p_set], [d, r3(p_set + max(0.0, d - lead - p_set))]]
    if rm[-1][0] <= rm[-2][0]:
        rm = rm[:-1]
    c23, _ = count_ov('2-3', 'morph', [0.0], -0.6, -0.6, r3(lead + p_go + 0.1), rings=False, size=1.9)
    c32, _ = count_ov('3-2', 'morph', [p_set, PL['morph']['duration']], r3(lead + p_set - 0.12), r3(lead + p_set - 0.12), d + 0.6, rings=False, size=1.9)
    E.add('morph', '07 LIVE ZONE MORPHING V2: next possession, X5 sprints up, four adjust; cells + numbers transform (2-3 -> 3-2)', cuts['morph'], 'morph', rm,
          hold(d), [cells(-0.6, d, op=0.2, stagger=0.0), *c23, ring('X5', 0.0, d, GOLD, False, 1.2), prev(DEF, p_go, p_set, r3(lead + p_go + 0.2), d), *c32],
          [{'type': 'micro', 'text': "NEXT POSSESSION · COACH'S ADJUSTMENT", 'y': 395, 'from': 0.05, 'to': d},
           title(['MOVE ONE UP'], [0], -0.3, r3(t_adj - 0.05), TY, TS), title(['ADJUST THE REST'], [0], r3(t_adj - 0.05), d, TY, TS, noIn=True)],
          lo=0.0, req=req(d))
    # 08 NOW YOU HAVE A THREE-TWO: counting 3 (top) then 2 (bottom)
    d = dur['z32']
    t3b, t32 = L(ix('Now'), 'z32'), L(ix('three-two'), 'z32')
    cnt, _ = count_ov('3-2', 'form32', [2.0, 2.0 + d], r3(t3b + 0.05), r3(t3b + 0.55), d)
    E.add('z32', '08 FORMATION COUNTING V2: 3 up top, 2 near the basket -> 3-2 ZONE', cuts['z32'], 'form32', [[0, 2.0], [d, r3(2.0 + d)]], hold(d),
          [*cnt], [title(['3-2 ZONE'], [0], r3(t32 - 0.1), d, TY, 110)], req=req(d))
    # 09 MORE PRESSURE ON WING SHOOTERS (top-three merge, X1 meets the catch, space shrinks) -> THE CORNERS NEED ATTENTION (O5, X3 run)
    d = dur['wing']
    mw = M['wing32']
    p0 = 0.4
    rm = [[0, p0], [d, r3(min(PL['wing32']['duration'], p0 + d))]]
    lt = lambda pt: r3(pt - p0)
    tc = L(i_although, 'wing')
    E.add('wing', '09 PRESSURE THE WINGS (top-three merge, X1 trail, shooter space shrinks) -> CORNER (red zone, O5 green, X3 recovery)', cuts['wing'], 'wing32', rm,
          hold(d, W32),
          [cells(-0.4, r3(tc + 0.2), op=0.14, stagger=0.0, focus=[(-0.4, TOP32, 0.25)], merge={'ids': TOP32, 'at': 0.0, 'color': GOLD}),
           pdash('O1', 'O3', mw['pass1'], mw['catch1'], 0.0, lt(mw['catch1'] + 0.3)), *threat('O3', 0.0, lt(mw['pass2'] + 0.1), None, RED),
           shot_space('O3', ['X1', 'X3'], lt(mw['catch1'] - 0.1), lt(mw['pass2']), 0.9, 1.6), droute('X1', mw['x1go'], mw['x1set'], 0.0, lt(mw['pass2'] + 0.2)),
           corner_zone(1, r3(tc - 0.1), d), pdash('O3', 'O5', mw['pass2'], mw['catch2'], lt(mw['pass2'] - 0.05), d),
           *threat('O5', r3(tc - 0.05), d, None, GREEN), droute('X3', mw['x3go'], mw['x3set'], r3(tc), d, CYAN), ring('X3', r3(tc), d, CYAN, True, 1.0)],
          [title(['PRESSURE THE WINGS'], [0], -0.2, r3(tc - 0.08), TY, TS),
           title(['WATCH THE CORNERS'], [0], r3(tc - 0.08), d, TY, TS, accent=RED, noIn=True)], req=req(d, ['O1', 'O3', 'O5', 'X1', 'X3', 'X5']))
    # 10/11 SAME FIVE PLAYERS / DIFFERENT PRIORITIES: two full-screen match cuts, same camera, priority surfaces + matching caption
    for k, pl, z, grp, cap, colr in (('c1', 'form23', '2-3', LOW23, 'PROTECT THE BASKET', CYAN), ('c2', 'form32', '3-2', TOP32, 'PRESSURE THE WINGS', GOLD)):
        d = dur[k]
        E.add(k, f'MATCH CUT {z}: {cap} (merged priority surface)', cuts[k], pl, [[0, 5.0], [d, r3(5.0 + d)]], hold(d),
              [cells(-0.6, d, op=0.14, stagger=0.0, focus=[(-0.6, grp, 0.3)], merge={'ids': grp, 'at': -0.6, 'color': colr}), lines_ov(z, -0.6, d, stagger=0.0, size=1.7, yaw=0)],
              [title([z], [0], -0.6, d + 0.6, TY, 120, noIn=k == 'c2', noOut=k == 'c1'), chip(cap, 0.0, d, 54, 'gold' if k == 'c2' else 'blue', CY + 10)], req=req(d))
    # 12 CLOSE: WHICH ONE WOULD YOU USE? 2-3 (top) / 3-2 (bottom), each with its priority surface, CTA, logo
    d = dur['close']
    split = {'play': 'form32', 'remap': [[0, 7.0], [d, r3(7.0 + d)]], 'camera': hold(d, SPB),
             'ov3': [cells(-0.6, d, op=0.12, stagger=0.0, focus=[(-0.6, TOP32, 0.3)], merge={'ids': TOP32, 'at': -0.6, 'color': GOLD})], 'ratio': 0.5, 'seam': 'brand'}
    t_cta = r3(we(len(W) - 1) - cuts['close'] + 0.1)
    E.add('close', '12 CLOSE: 2-3 PROTECT THE BASKET (top) / 3-2 PRESSURE THE WINGS (bottom) + question + CTA + logo', cuts['close'], 'form23',
          [[0, 7.0], [d, r3(7.0 + d)]], hold(d, SPT),
          [cells(-0.6, d, op=0.12, stagger=0.0, focus=[(-0.6, LOW23, 0.3)], merge={'ids': LOW23, 'at': -0.6, 'color': CYAN})],
          [chip('2-3 · PROTECT THE BASKET', 0.0, d, 46, 'blue', 70), chip('3-2 · PRESSURE THE WINGS', 0.0, d, 46, 'gold', 1030),
           title(['WHICH ONE', 'WOULD YOU USE?'], [1], 0.0, d, 845, 80), cta(t_cta, d, 1590), logo(r3(d - 1.3), d, 1690, 130)], split=split)
    hide = [[0.0, r3(cuts['zone'] + 0.05)], [r3(cuts['close']), t_end]]
    kw = ['two', 'top', 'three', 'basket,', '2-3', 'inside,', 'rim.', 'outside?', 'up', '3-2,', 'wing', 'shooters,', 'corners', 'priorities.']
    props = episode('e2a-zone-comparison-a-transformation-v2', 'TRIPLE IMPACT A V2 - THE TRANSFORMATION', voice, W, sub_groups(W), E.shots, t_end, hide, kw,
                    plays=['form23', 'form32', 'morph', 'drive23', 'wing23', 'wing32'])
    if nosubs:
        props['episode']['noSubtitles'] = True
    return props, {'duration': t_end, 'cuts': cuts, 'dur': dur, 'speeds': E.speeds, 'req': E.req, 'camera_report': V.CAMERA_REPORT}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--voice', default='ti/v2/a/mix.final.wav'); ap.add_argument('--req-out')
    ap.add_argument('--nosubs', action='store_true')
    a = ap.parse_args()
    props, meta = build(V.words2('a'), a.voice, a.nosubs)
    if a.req_out:
        json.dump(meta['req'], open(a.req_out, 'w'), indent=1)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps({k: v for k, v in meta.items() if k not in ('req',)}))
