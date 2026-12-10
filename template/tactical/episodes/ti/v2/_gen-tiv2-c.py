#!/usr/bin/env python3
"""TRIPLE IMPACT V2 - VERSION C "THE BASKETBALL EXPERIMENT" (Trial Reel 2), 9:16. Owner brief V2 2026-12-10 10:51Z, sec. 48-58.

AUDIO FIRST / CONTINUOUS NARRATION: cut on the words of ONE continuous take (v2/tiv2c.words.json), used as is.
Look: high-end sports visualisation (NOT an analytics dashboard): near-overhead camera with the basket ALWAYS at the top
(Mobile-First C3), light blueprint look, SYNCHRONIZED TACTICAL COMPARISON = sequential full-screen match cuts (same camera,
same attack, same frame; only the defence changes). NO data tables: the V1 numbers stay internal (ti_validate) and are shown
as images (highlighted defenders, real recovery trails, shrinking spaces). Bed drive_b.
  python3 tactical/episodes/ti/v2/_gen-tiv2-c.py --out /tmp/tiv2c.json [--req-out r.json] [--nosubs]"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D); sys.path.insert(0, os.path.dirname(D))
from ti_lib import (ALL, CYAN, DEF, GOLD, GREEN, M, PL, RED, Edit, chip, episode, key, logo, pdash, prev, r3, title, yroute, cta)  # noqa: E402
import v2_lib as V  # noqa: E402
from v2_lib import cells, corner_zone, count_ov, drive_win, droute, mcam, pass_win, ring, shot_space, sub_groups, threat, widx  # noqa: E402

TY, TS, CY = 135, 84, 245
LOW23, TOP32, LOW32 = ['X3', 'X5', 'X4'], ['X1', 'X5', 'X2'], ['X3', 'X4']
C3 = (0, 30, 40)


def tag(text, fr, to, y=245):
    return {'type': 'micro', 'text': text, 'y': y, 'from': r3(fr), 'to': r3(to)}


def build(W, voice, nosubs=False):
    w = lambda i: W[i]['start']
    we = lambda i: W[i]['end']
    ix = lambda t, o=0: widx(W, t, o)
    t_end = 34.5
    E = Edit()
    hold = lambda d, c: [key(0, c), key(d, c)]
    md, mw2, mw3, mk = M['drive23'], M['wing23'], M['wing32'], M['morph']
    pick = lambda: 'C3'
    CF = mcam('C formations', [('form23', [0, 4]), ('form32', [0, 4]), ('morph', [0, 1.2, 2.2])], DEF + ['O1', 'O2', 'O3'], c3=C3, pick='C3')
    CT1 = mcam('C TEST 01 inside (same camera for 2-3 and 3-2)', [('drive23', [1.9, 2.6, 3.3, 3.9]), ('drive32', [1.9, 2.6, 3.3, 3.9])],
               ['O2', 'X1', 'X2', 'X3', 'X4', 'X5', 'O1'], c3=C3, pick='C3')
    CH = mcam('C hook first frame (inside)', [('drive23', [1.9, 2.6, 3.3, 3.8])], ['O2', 'X1', 'X2', 'X3', 'X4', 'X5'], c3=C3, pick='C3')
    CHW = mcam('C hook end (kick-out to the corner)', [('drive23', [3.6, 4.2, 4.9])], ['O2', 'O4', 'X1', 'X2', 'X3', 'X4', 'X5'], c3=C3, pick='C3')
    CT2 = mcam('C TEST 02 wing (same camera for 2-3 and 3-2) + corner', [('wing23', [0.6, 1.6, 2.4]), ('wing32', [0.6, 1.6, 2.6, 3.4, 4.4])],
               ['O1', 'O3', 'O5', 'X1', 'X3', 'X5'], c3=C3, pick='C3')
    SPT = mcam('C final split TOP (1080x960)', [('form23', [6.0, 9.0])], DEF, c3=(0, 30, 40), pick='C3', safe=(0.06, 0.06, 0.2, 0.18), aspect=1080 / 960)
    SPB = mcam('C final split BOTTOM (1080x960)', [('form32', [6.0, 9.0])], DEF, c3=(0, 30, 40), pick='C3', safe=(0.06, 0.06, 0.16, 0.34), aspect=1080 / 960)
    cuts = {'hook': 0.0, 'eq': r3(w(ix('Because')) - 0.12), 'start': r3(w(ix('All')) - 0.1), 'z23': r3(w(ix('A')) - 0.1),
            't1a': r3(w(ix('giving')) - 0.12), 't1b': r3(w(ix('against')) - 0.12), 't2a': r3(w(ix('Now')) - 0.1), 'z32': r3(w(ix('A', 1)) - 0.08),
            't2b': r3(w(ix('helping')) - 0.1), 'final': r3(w(ix('Same')) - 0.1)}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda i, sh: r3(w(i) - cuts[sh])
    # formation shots frame the defence + the top attackers (players bigger); corner attackers may sit outside
    req = lambda d, ids=DEF + ['O1', 'O2', 'O3']: {'ids': ids, 'from': 0.0, 'to': d}
    bp = lambda d: {'type': 'blueprint', 'label': 'E2A LAB', 'strength': 0.55, 'from': 0.0, 'to': d}

    # 01 HOOK: first frame = interior defence (drive, defenders adjusting, drive window shrinking) -> the ball goes out = TRADE-OFF
    d = dur['hook']
    p0 = r3(md['drive'] - 0.15)
    p1 = r3(min(md['catch2'] + 0.15, p0 + d))
    rm = [[0, p0], [d, p1]]
    lt = lambda pt: r3((pt - p0) * d / (p1 - p0))
    E.add('hook', '01 HOOK: drive window shrinks as the 2-3 helps inside -> kick-out, the outside threat appears (trade-off)', cuts['hook'], 'drive23', rm,
          [key(0, CH), key(r3(lt(md['decide']) - 0.1), CH), key(r3(lt(md['pass2']) + 0.35), CHW, 'inOut'), key(d, CHW)],
          [*threat('O2', 0.0, lt(md['pass2']), None, RED), yroute('O2', md['drive'], md['decide'], 0.0, d),
           drive_win('O2', ['X1', 'X2', 'X3', 'X4', 'X5'], p0, md['decide'] + 0.15, 0.0, d), droute('X5', md['drive'], md['decide'] + 0.2, 0.0, d),
           droute('X4', md['drive'], md['decide'] + 0.2, 0.0, d), pdash('O2', 'O4', md['pass2'], md['catch2'], lt(md['pass2'] - 0.05), d),
           *threat('O4', lt(md['pass2']), d, None, GREEN)],
          [bp(d), title(['WHY NOT ALWAYS', 'DEFEND LIKE THIS?'], [1], -0.6, lt(md['pass2']), TY, 80, noIn=True),
           title(['EVERY DEFENCE', 'HAS A TRADE-OFF'], [1], lt(md['pass2']), d + 0.6, TY, 80, noOut=True)], lo=0.6, req=req(d, ['O2', 'X4', 'X5', 'X3']))  # O4 enters frame with the camera widening on the kick-out
    # 02 BECAUSE NO ZONE PROTECTS EVERY SPACE EQUALLY: 2-3 + five cells (uneven by design)
    d = dur['eq']
    E.add('eq', '02 NO ZONE PROTECTS EVERY SPACE EQUALLY: Responsibility Map V2 on the 2-3 (cells pop)', cuts['eq'], 'form23', [[0, 0.5], [d, r3(0.5 + d)]], hold(d, CF),
          [cells(0.1, d, op=0.24, stagger=0.14)], [bp(d), title(['EVERY DEFENCE', 'HAS A TRADE-OFF'], [1], -0.6, r3(L(ix('equally'), 'eq') - 0.1), TY, 80, noIn=True),
                                                  title(['NOT EVERY SPACE', 'IS EQUAL'], [1], r3(L(ix('equally'), 'eq') - 0.1), d, TY, 80, noIn=True)], req=req(d))
    # 03 SAME FIVE DEFENDERS, STARTING POSITIONS CHANGE THE PRIORITY: live morph 2-3 -> 3-2, cells transform, ghost marks
    d = dur['start']
    t_st = L(ix('starting'), 'start')
    lead = r3(max(0.1, t_st - mk['go']))
    rm = [[0, 0.0], [lead, 0.0], [r3(lead + mk['set']), mk['set']], [d, r3(mk['set'] + max(0.05, d - lead - mk['set']))]]
    E.add('start', '03 STARTING POSITIONS: live morph 2-3 -> 3-2 (cells transform, ghost marks of the old spots)', cuts['start'], 'morph', rm, hold(d, CF),
          [cells(-0.6, d, op=0.22, stagger=0.0), prev(DEF, mk['go'], mk['set'], r3(lead + mk['go'] + 0.2), d)],
          [bp(d), title(['SAME FIVE'], [0], 0.0, r3(t_st - 0.05), TY, TS), title(['NEW START = NEW PRIORITY'], [0], r3(t_st - 0.05), d, TY, 74, noIn=True)],
          lo=0.0, req=req(d))
    # 04 A TWO-THREE: Formation Counting V2 (2 high, then 3 near the basket)
    d = dur['z23']
    t2, t3 = L(ix('two'), 'z23'), L(ix('three'), 'z23')
    cnt, _ = count_ov('2-3', 'form23', [1.0, 1.0 + d], r3(t2 - 0.05), r3(t3 - 0.05), d)
    E.add('z23', '04 FORMATION COUNTING V2: 2 high, 3 near the basket -> 2-3', cuts['z23'], 'form23', [[0, 1.0], [d, r3(1.0 + d)]], hold(d, CF), [*cnt],
          [bp(d), title(['2-3'], [0], -0.3, d, TY, 120)], req=req(d))
    # 05 TEST 01 INSIDE (same drive, same camera): 2-3 then 3-2 match cut; drive window + highlighted low defenders
    for k, pl, z, grp, colr in (('t1a', 'drive23', '2-3', LOW23, CYAN), ('t1b', 'drive32', '3-2', LOW32, CYAN)):
        d = dur[k]
        p0 = r3(md['drive'] - 0.25)
        rm = [[0, p0], [d, r3(p0 + d)]]
        last = k == 't1b'
        E.add(k, f'05 TEST 01 INSIDE vs {z}: same drive, drive window (live), the low defenders highlighted', cuts[k], pl, rm, hold(d, CT1),
              [cells(-0.6, d, op=0.1, stagger=0.0, focus=[(-0.6, grp, 0.15)], merge={'ids': grp, 'at': -0.3, 'color': colr}),
               *threat('O2', 0.0, d, None, RED), yroute('O2', md['drive'], md['decide'], 0.0, d),
               drive_win('O2', ['X1', 'X2', 'X3', 'X4', 'X5'], p0, md['decide'] + 0.15, 0.0, d), *[ring(x, 0.0, d, GOLD, False, 1.05) for x in grp]],
              [bp(d), tag('TEST 01 · INSIDE', 0.0, d), title([z], [0], -0.6 if last else 0.0, d, TY, 120, noIn=last),
               *([chip('MORE PRESENCE INSIDE → 2-3', r3(d - 0.95), d, 46, 'blue', 1480)] if last else [])], lo=0.6, req=req(d, ['O2', 'X1', 'X2', 'X3', 'X4', 'X5']))
    # 06 TEST 02 WING SHOOTER, 2-3 first: same pass, the shooter's space and X1's real recovery trail
    d = dur['t2a']
    p0 = 0.6
    rm = [[0, p0], [d, r3(min(PL['wing23']['duration'], p0 + d))]]
    lt = lambda pt: r3(pt - p0)
    E.add('t2a', '06 TEST 02 WING vs 2-3: passing window, shooter, shot space vs X1 recovery trail', cuts['t2a'], 'wing23', rm, hold(d, CT2),
          [pass_win('O1', 'O3', ['X1', 'X2'], mw2['pass1'], 0.0, lt(mw2['pass1'] + 0.1)), pdash('O1', 'O3', mw2['pass1'], mw2['catch1'], lt(mw2['pass1'] - 0.05), d),
           *threat('O3', lt(mw2['pass1']), d, None, RED), shot_space('O3', ['X1', 'X3'], lt(mw2['catch1'] - 0.1), d, 0.9, 1.6),
           droute('X1', mw2['x1go'], mw2['x1set'], lt(mw2['x1go']), d), ring('X1', lt(mw2['x1go']), d, GOLD, False, 1.05)],
          [bp(d), tag('TEST 02 · WING SHOOTER', 0.0, d), title(['2-3'], [0], 0.0, d, TY, 120)], req=req(d, ['O1', 'O3', 'X1', 'X3']))
    # 07 A THREE-TWO: Formation Counting V2 (3 higher, 2 near the basket)
    d = dur['z32']
    t3b, t2b = L(ix('three', 1), 'z32'), L(ix('two', 1), 'z32')
    cnt, _ = count_ov('3-2', 'form32', [1.0, 1.0 + d], r3(t3b - 0.05), r3(t2b - 0.05), d)
    E.add('z32', '07 FORMATION COUNTING V2: 3 higher, 2 near the basket -> 3-2', cuts['z32'], 'form32', [[0, 1.0], [d, r3(1.0 + d)]], hold(d, CF), [*cnt],
          [bp(d), title(['3-2'], [0], -0.3, d, TY, 120)], req=req(d))
    # 08 TEST 02 vs 3-2 (same pass, same camera): X1 meets the catch, space shrinks -> MORE PRESENCE ON THE WINGS;
    #    then the corner: O3 -> O5, corner zone, X3's real recovery trail (more responsibility in the corners)
    d = dur['t2b']
    p0 = 0.6
    p1 = r3(min(PL['wing32']['duration'], mw3['x3set'] + 0.35))
    rm = [[0, p0], [d, p1]]
    lt = lambda pt: r3((pt - p0) * d / (p1 - p0))
    tc = L(ix('while'), 't2b')
    E.add('t2b', '08 TEST 02 WING vs 3-2: X1 meets the catch (trail), space shrinks -> corner: O5, corner zone, X3 recovery trail', cuts['t2b'], 'wing32', rm, hold(d, CT2),
          [pdash('O1', 'O3', mw3['pass1'], mw3['catch1'], 0.0, lt(mw3['catch1'] + 0.3)), *threat('O3', 0.0, lt(mw3['pass2'] + 0.1), None, RED),
           shot_space('O3', ['X1', 'X3'], lt(mw3['catch1'] - 0.1), lt(mw3['pass2']), 0.9, 1.6),
           droute('X1', mw3['x1go'], mw3['x1set'], 0.0, lt(mw3['pass2'] + 0.2)), ring('X1', 0.0, lt(mw3['pass2'] + 0.2), GOLD, False, 1.05),
           corner_zone(1, r3(tc - 0.1), d), pdash('O3', 'O5', mw3['pass2'], mw3['catch2'], lt(mw3['pass2'] - 0.05), d), *threat('O5', r3(tc - 0.05), d, None, GREEN),
           droute('X3', mw3['x3go'], mw3['x3set'], lt(mw3['x3go']), d), ring('X3', lt(mw3['x3go']), d, GOLD, False, 1.05)],
          [bp(d), tag('TEST 02 · WING SHOOTER', 0.0, r3(tc - 0.1)), title(['3-2'], [0], 0.0, r3(tc - 0.1), TY, 120),
           chip('MORE PRESENCE ON THE WINGS → 3-2', 0.35, r3(tc - 0.1), 44, 'gold', 1480),
           title(['CORNERS NEED HELP'], [0], r3(tc - 0.1), d, TY, TS, accent=RED, noIn=True)], lo=0.6, req=req(d, ['O1', 'O3', 'O5', 'X1', 'X3']))
    # 09 RESULT (screenshot-ready) + CLOSE: 2-3 (top, low three) PROTECT THE BASKET / 3-2 (bottom, top three) PRESSURE THE WINGS
    d = dur['final']
    split = {'play': 'form32', 'remap': [[0, 7.0], [d, r3(7.0 + d)]], 'camera': hold(d, SPB), 'ratio': 0.5, 'seam': 'brand',
             'ov3': [cells(-0.6, d, op=0.1, stagger=0.0, focus=[(-0.6, TOP32, 0.2)], merge={'ids': TOP32, 'at': -0.3, 'color': GOLD}),
                     *[ring(x, -0.6, d, GOLD, False, 1.05) for x in TOP32]]}
    t_q = L(ix('Which'), 'final')
    t_cta = r3(we(len(W) - 1) - cuts['final'] + 0.1)
    E.add('final', '09 RESULT split: 2-3 PROTECT THE BASKET / 3-2 PRESSURE THE WINGS + WHICH ONE WOULD YOU USE? + CTA + logo', cuts['final'], 'form23',
          [[0, 7.0], [d, r3(7.0 + d)]], hold(d, SPT),
          [cells(-0.6, d, op=0.1, stagger=0.0, focus=[(-0.6, LOW23, 0.2)], merge={'ids': LOW23, 'at': -0.3, 'color': CYAN}), *[ring(x, -0.6, d, GOLD, False, 1.05) for x in LOW23]],
          [chip('2-3 · PROTECT THE BASKET', 0.0, d, 46, 'blue', 70), chip('3-2 · PRESSURE THE WINGS', 0.0, d, 46, 'gold', 1030),
           title(['WHICH ONE', 'WOULD YOU USE?'], [1], r3(t_q - 0.1), d, 845, 80), cta(t_cta, d, 1590), logo(r3(d - 1.3), d, 1690, 130)], split=split)
    hide = [[0.0, r3(cuts['eq'] + 0.05)], [r3(cuts['final'] + dur['final'] - 4.3), t_end]]
    kw = ['equally.', 'together,', 'prioritise.', '2-3', 'two', 'high', 'three', 'inside', 'rim.', 'outside.', '3-2', 'higher', 'wing', 'shooters,', 'corners.', 'spaces.']
    props = episode('e2a-zone-comparison-c-basketball-experiment-v2', 'TRIPLE IMPACT C V2 - THE BASKETBALL EXPERIMENT', voice, W, sub_groups(W), E.shots, t_end, hide, kw,
                    plays=['form23', 'form32', 'morph', 'drive23', 'drive32', 'wing23', 'wing32'])
    if nosubs:
        props['episode']['noSubtitles'] = True
    return props, {'duration': t_end, 'cuts': cuts, 'dur': dur, 'speeds': E.speeds, 'req': E.req, 'camera_report': V.CAMERA_REPORT}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--voice', default='ti/v2/c/mix.final.wav'); ap.add_argument('--req-out')
    ap.add_argument('--nosubs', action='store_true')
    a = ap.parse_args()
    props, meta = build(V.words2('c'), a.voice, a.nosubs)
    if a.req_out:
        json.dump(meta['req'], open(a.req_out, 'w'), indent=1)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps({k: v for k, v in meta.items() if k not in ('req',)}))
