#!/usr/bin/env python3
"""TRIPLE IMPACT V2 - VERSION B "THE COACHING CHALLENGE" (Trial Reel 1), 9:16. Owner brief V2 2026-12-10 10:51Z, sec. 37-47.

AUDIO FIRST / CONTINUOUS NARRATION: cut on the words of ONE continuous take (v2/tiv2b.words.json), used as is; the freeze and
the decision cards happen WHILE the narration continues (no vocal pause to hold a card).
Look: fast, competitive, decision-based. Direct cuts, perspective changes (formations basket-up C2, action shots on a slight
diagonal), Tactical Decision Graphics V2 (compact cards with a formation silhouette, never over the players), discreet red
accent, energetic bed (trap_a). Same validated plays and conclusion as A and C.
  python3 tactical/episodes/ti/v2/_gen-tiv2-b.py --out /tmp/tiv2b.json [--req-out r.json] [--nosubs]"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D); sys.path.insert(0, os.path.dirname(D))
from ti_lib import (ALL, CYAN, DEF, GOLD, GREEN, M, PL, RED, Edit, chip, episode, key, lines_ov, logo, pdash, prev, r3, title, yroute, cta)  # noqa: E402
import v2_lib as V  # noqa: E402
from v2_lib import cells, corner_zone, count_ov, drive_win, droute, mcam, pass_win, ring, shot_space, sub_groups, threat, widx  # noqa: E402

TY, TS, CY = 135, 92, 245
LOW23, TOP32 = ['X3', 'X5', 'X4'], ['X1', 'X5', 'X2']
CARDS = [{'label': '2-3', 'mini': '2-3'}, {'label': '3-2', 'mini': '3-2'}]
ACT = (20, 44, 38)       # B action diagonal (identity: perspective changes); formations stay basket-up


def score(text, fr, to, sub=None, y=600, size=150):
    o = {'type': 'score', 'text': text, 'size': size, 'y': y, 'from': r3(fr), 'to': r3(to)}
    if sub:
        o['sub'] = sub
    return o


def build(W, voice, nosubs=False):
    w = lambda i: W[i]['start']
    we = lambda i: W[i]['end']
    ix = lambda t, o=0: widx(W, t, o)
    t_end = 40.267
    E = Edit()
    hold = lambda d, c: [key(0, c), key(d, c)]
    mm, md, mw2, mw3, mk, mr = M['m2m'], M['drive23'], M['wing23'], M['wing32'], M['morph'], M['reorg23']
    cuts = {'s1': 0.0, 's2': r3(we(ix('scoring')) - 0.25), 's3': r3(w(ix('In')) - 0.12), 's4': r3(w(ix('If')) - 0.1),
            's5': r3(w(ix('two')) - 0.12), 's6': r3(w(ix('giving')) - 0.1), 's7': r3(w(ix('But')) - 0.1), 's8': r3(w(ix('Try')) - 0.1),
            's9': r3(w(ix('with')) - 0.12), 's10': r3(w(ix('You')) - 0.1), 's11a': r3(w(ix('Different')) - 0.1), 's11b': r3(w(ix('different', 1)) - 0.1),
            'close': r3(w(ix('Which')) - 0.12)}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda i, sh: r3(w(i) - cuts[sh])
    # formation shots frame the defence + the top attackers (players bigger); corner attackers may sit outside
    req = lambda d, ids=DEF + ['O1']: {'ids': ids, 'from': 0.0, 'to': d}
    BF = mcam('B formations (basket-up)', [('form23', [0, 4]), ('form32', [0, 4]), ('morph', [0, 1.2, 2.2]), ('reorg23', [0.4, 1.5, mr['set']])],
              DEF + ['O1'], c2=(0, 40, 38))
    BFC = mcam('B formation under decision cards', [('form23', [0, 4]), ('form32', [0, 4])], DEF + ['O1'], c2=(0, 42, 38),
               safe=(0.04, 0.1, 0.38, 0.19))

    # 01 THEY KEEP SCORING: the rim attack (man-to-man possession), layup, +2
    d = dur['s1']
    p1 = r3(mm['make'] + 0.12 - d)
    B3a = mcam('B hook layup', [('m2m', [p1, mm['gather'], mm['make']])], ['O2', 'X2', 'X5', 'X3'], c2=(14, 48, 40))
    E.add('s1', '01 THEY KEEP SCORING: rim attack + layup (+2), threat O2 + drive (yellow)', cuts['s1'], 'm2m', [[0, p1], [d, r3(p1 + d)]], hold(d, B3a),
          [yroute('O2', max(0.0, p1), mm['gather'], 0.0, d), *threat('O2', 0.0, r3(mm['gather'] - p1), None, RED)],
          [title(['THEY KEEP SCORING.'], [0], -0.6, d + 0.6, TY, TS, accent=RED, noIn=True, noOut=True), score('+2', r3(mm['make'] - p1), d)],
          lo=0.0, req=req(d, ['O2', 'X2']))
    # 02 WHAT WOULD YOU CHANGE? freeze on the basket (narration continues), YOUR CALL
    d = dur['s2']
    pf = r3(mm['make'] + 0.12)
    E.add('s2', '02 FREEZE on the basket + YOUR CALL (voice keeps flowing)', cuts['s2'], 'm2m', [[0, pf], [d, pf]], hold(d, B3a),
          [*threat('O2', 0.0, d, None, RED)],
          [{'type': 'freeze', 'label': 'YOUR CALL', 'from': 0.0, 'to': d},
           title(['THEY KEEP SCORING.'], [0], -0.6, r3(L(ix('What'), 's2') - 0.05), TY, TS, accent=RED, noIn=True),
           title(['WHAT WOULD YOU CHANGE?'], [0], r3(L(ix('What'), 's2') - 0.05), d, TY, 68, noIn=True),
           title(['YOUR', 'CALL.'], [1], r3(L(ix('you'), 's2') - 0.05), d, 700, 170)], lo=0.0)
    # 03 IN A ZONE, YOUR FIVE DEFENDERS PROTECT SPACES TOGETHER: the five take zone spots, five cells pop
    d = dur['s3']
    t5 = L(ix('five'), 's3')
    E.add('s3', '03 IN A ZONE: five defenders take zone spots, Responsibility Map V2 (five cells)', cuts['s3'], 'reorg23',
          [[0, 0.5], [d, r3(min(PL['reorg23']['duration'], 0.5 + d))]], hold(d, BF),
          [cells(r3(t5 - 0.1), d, op=0.24, stagger=0.14)], [chip('5 DEFENDERS · 5 SPACES', r3(t5 - 0.1), d, 54, 'blue', CY)], req=req(d))
    # 04 IF THEY KEEP ATTACKING THE BASKET, TRY A TWO-THREE: compact decision cards (silhouettes), pick 2-3, cards leave
    d = dur['s4']
    t_try = L(ix('try'), 's4')
    E.add('s4', '04 DECISION: THEY ATTACK THE BASKET? -> pick 2-3 (cards with formation silhouettes, above the players)', cuts['s4'], 'form23',
          [[0, 0.5], [d, r3(0.5 + d)]], hold(d, BFC), [cells(-0.6, d, op=0.12, stagger=0.0, focus=[(r3(t_try), LOW23, 0.3)])],
          [title(['THEY ATTACK THE BASKET?'], [0], 0.0, d, TY, 78, accent=RED),
           {'type': 'choice', 'options': CARDS, 'pick': 0, 'pickAt': r3(t_try + 0.1), 'y': 250, 'compact': True, 'from': 0.05, 'to': r3(d + 0.1)}],
          req=req(d))
    # 05 TWO UP TOP AND THREE NEAR THE RIM: Formation Counting V2
    d = dur['s5']
    t2, t3 = L(ix('two'), 's5'), L(ix('three'), 's5')
    pt0 = r3(0.5 + cuts['s5'] - cuts['s4'])
    cnt, _ = count_ov('2-3', 'form23', [pt0, pt0 + d], r3(t2), r3(t3 - 0.05), d)
    E.add('s5', '05 FORMATION COUNTING V2: 2 UP TOP (gold) then 3 NEAR THE RIM', cuts['s5'], 'form23', [[0, pt0], [d, r3(pt0 + d)]], hold(d, BF),
          [*cnt], [title(['2 UP TOP'], [0], 0.0, r3(t3 - 0.05), TY, TS), title(['3 NEAR THE RIM'], [0], r3(t3 - 0.05), d, TY, TS, noIn=True),
                   {'type': 'stamp', 'text': '2-3', 'y': 270, 'from': r3(t3 + 0.5), 'to': d}], req=req(d))
    # 06 MORE HELP INSIDE AND LESS ROOM TO DRIVE: STOP THE DRIVE V2 (low-three merge, drive window shrinks, help trails, kick-out)
    d = dur['s6']
    p6 = r3(md['catch1'] - 0.1)
    p6e = r3(md['catch2'] + 0.2)
    rm = [[0, p6], [d, p6e]]
    t_less = L(ix('less'), 's6')
    DB = mcam('B stop the drive', [('drive23', [p6, 2.6, 3.4, 4.1, p6e])], ['O2', 'O4', 'X2', 'X5', 'X1', 'X4', 'X3'], c2=ACT)
    lt = lambda pt: r3((pt - p6) * d / (p6e - p6))
    E.add('s6', '06 STOP THE DRIVE V2: threat O2, green drive window shrinks as X5/X1/X4 help (trails), O2 kicks out', cuts['s6'], 'drive23', rm, hold(d, DB),
          [cells(-0.6, d, op=0.12, stagger=0.0, focus=[(-0.6, LOW23, 0.25)], merge={'ids': LOW23, 'at': 0.0, 'out': lt(md['drive']), 'color': CYAN}),
           *threat('O2', lt(md['catch1']), lt(md['pass2'] + 0.2), None, RED), yroute('O2', md['drive'], md['decide'], lt(md['drive'] - 0.1), d),
           drive_win('O2', ['X1', 'X2', 'X3', 'X4', 'X5'], md['drive'] - 0.15, md['decide'] + 0.15, 0.0, d),
           droute('X5', md['drive'], md['decide'] + 0.2, lt(md['drive']), d), droute('X1', md['drive'], md['decide'] + 0.2, lt(md['drive']), d),
           pdash('O2', 'O4', md['pass2'], md['catch2'], lt(md['pass2'] - 0.05), d)],
          [title(['MORE HELP INSIDE'], [0], 0.0, r3(t_less - 0.05), TY, TS), title(['STOP THE DRIVE'], [0], r3(t_less - 0.05), d, TY, 104, noIn=True)],
          lo=0.6, req=req(d, ['O2', 'X2', 'X5', 'X1', 'X4', 'X3']))
    # 07 BUT NOW THEIR WING SHOOTERS ARE CAUSING PROBLEMS: passing window, shooter (red), X1 recovers late, +3 (discreet red accent)
    d = dur['s7']
    p7 = 0.35
    p7e = r3(min(PL['wing23']['duration'], mw2['make'] + 0.2))
    rm = [[0, p7], [d, p7e]]
    lt = lambda pt: r3((pt - p7) * d / (p7e - p7))
    WB = mcam('B wing shooter vs 2-3', [('wing23', [p7, 1.0, 1.6, 2.2, mw2['make']])], ['O1', 'O3', 'X1', 'X3', 'X2'], c2=(-18, 44, 38))
    E.add('s7', '07 WING SHOOTER vs 2-3: window O1->O3, shooter red, shot space vs X1 late recovery (trail), +3', cuts['s7'], 'wing23', rm, hold(d, WB),
          [pass_win('O1', 'O3', ['X1', 'X2'], mw2['pass1'], 0.0, lt(mw2['pass1'] + 0.1)), pdash('O1', 'O3', mw2['pass1'], mw2['catch1'], lt(mw2['pass1'] - 0.05), lt(mw2['catch1'] + 0.4)),
           *threat('O3', lt(mw2['pass1']), d, 'SHOOTER', RED), shot_space('O3', ['X1', 'X3'], lt(mw2['catch1'] - 0.1), lt(mw2['release'] + 0.2), 0.9, 1.6),
           droute('X1', mw2['x1go'], mw2['x1set'], lt(mw2['x1go']), d), ring('X1', lt(mw2['x1go']), d, CYAN, True, 1.0)],
          [{'type': 'tint', 'color': 'rgba(229,72,58,0.9)', 'strength': 0.1, 'from': 0.0, 'to': d},
           title(['WING SHOOTERS'], [0], 0.0, d, TY, 104, accent=RED), score('+3', lt(mw2['make']), d)], lo=0.6, req=req(d, ['O1', 'O3', 'X1', 'X3']))
    # 08 TRY A THREE-TWO: second decision, immediate (DANGEROUS WING SHOOTERS? -> 3-2)
    d = dur['s8']
    E.add('s8', '08 DECISION: DANGEROUS WING SHOOTERS? -> pick 3-2', cuts['s8'], 'morph', [[0, 0.0], [d, 0.0]], hold(d, BFC),
          [cells(-0.6, d, op=0.12, stagger=0.0)],
          [title(['WING SHOOTERS?'], [0], -0.3, d, TY, 92, accent=RED),
           {'type': 'choice', 'options': CARDS, 'pick': 1, 'pickAt': r3(L(ix('three-two'), 's8') - 0.1), 'y': 250, 'compact': True, 'from': 0.0, 'to': r3(d + 0.1)}],
          lo=0.0)
    # 09 THREE DEFENDERS HIGHER AND TWO NEAR THE BASKET: live morph (cells transform) + Formation Counting V2 3 then 2
    d = dur['s9']
    t3h, t2n = L(ix('three', 1), 's9'), L(ix('two', 1), 's9')
    p_go, p_set = mk['go'], mk['set']
    lead = r3(max(0.05, t3h - p_go - 0.2))
    rm = [[0, 0.0], [lead, 0.0], [r3(lead + p_set), p_set], [d, r3(p_set + max(0.0, d - lead - p_set))]]
    c32, _ = count_ov('3-2', 'morph', [p_set, PL['morph']['duration']], r3(lead + p_set - 0.1), r3(max(t2n, lead + p_set + 0.3)), d)
    E.add('s9', '09 LIVE MORPH to the 3-2 (X5 up, cells transform, ghost marks) + counting 3 HIGHER then 2 NEAR THE BASKET', cuts['s9'], 'morph', rm, hold(d, BF),
          [cells(-0.6, d, op=0.18, stagger=0.0), ring('X5', 0.0, d, GOLD, False, 1.2), prev(DEF, p_go, p_set, r3(lead + p_go + 0.2), d), *c32],
          [{'type': 'micro', 'text': "COACH'S ADJUSTMENT · NEXT POSSESSION", 'y': 395, 'from': 0.0, 'to': r3(lead + p_set)},
           title(['3 HIGHER'], [0], r3(lead + p_set - 0.1), r3(max(t2n, lead + p_set + 0.3) - 0.05), TY, TS),
           title(['2 NEAR THE BASKET'], [0], r3(max(t2n, lead + p_set + 0.3) - 0.05), d, TY, TS, noIn=True),
           {'type': 'stamp', 'text': '3-2', 'y': 270, 'from': r3(d - 0.9), 'to': d}], lo=0.0, req=req(d))
    # 10 PRESSURE THOSE SHOOTERS EARLIER (same threat: X1 meets the catch, space shrinks) -> WATCH THE CORNERS (corner, X3 run)
    d = dur['s10']
    p10 = 0.35
    p10e = r3(min(PL['wing32']['duration'], mw3['x3set'] + 0.3))
    rm = [[0, p10], [d, p10e]]
    lt = lambda pt: r3((pt - p10) * d / (p10e - p10))
    tc = L(ix('watch'), 's10')
    WB2 = mcam('B wing pressure + corner vs 3-2', [('wing32', [p10, 1.5, 2.4, 3.0, mw3['x3set']])], ['O1', 'O3', 'O5', 'X1', 'X3', 'X5'], c2=(-18, 44, 38))
    E.add('s10', '10 SAME THREAT vs 3-2: X1 meets the catch (trail), shot space shrinks; WATCH THE CORNERS: corner zone, O5, X3 recovery', cuts['s10'], 'wing32', rm,
          hold(d, WB2),
          [cells(-0.6, r3(tc), op=0.1, stagger=0.0, focus=[(-0.6, TOP32, 0.2)], merge={'ids': TOP32, 'at': 0.0, 'out': r3(tc - 0.3), 'color': GOLD}),
           pdash('O1', 'O3', mw3['pass1'], mw3['catch1'], 0.0, lt(mw3['catch1'] + 0.3)), *threat('O3', 0.0, lt(mw3['pass2'] + 0.1), 'SHOOTER', RED),
           shot_space('O3', ['X1', 'X3'], lt(mw3['catch1'] - 0.1), lt(mw3['pass2']), 0.9, 1.6),
           droute('X1', mw3['x1go'], mw3['x1set'], 0.0, lt(mw3['pass2'] + 0.2)), ring('X1', 0.0, lt(mw3['pass2']), CYAN, True, 1.0),
           corner_zone(1, r3(tc - 0.15), d), pdash('O3', 'O5', mw3['pass2'], mw3['catch2'], lt(mw3['pass2'] - 0.05), d),
           *threat('O5', r3(tc - 0.1), d, None, GREEN), droute('X3', mw3['x3go'], mw3['x3set'], lt(mw3['x3go']), d), ring('X3', lt(mw3['x3go']), d, CYAN, True, 1.0)],
          [title(['PRESSURE EARLIER'], [0], 0.0, r3(tc - 0.05), TY, TS), title(['WATCH THE CORNERS'], [0], r3(tc - 0.05), d, TY, TS, accent=RED, noIn=True)],
          lo=0.6, req=req(d, ['O1', 'O3', 'O5', 'X1', 'X3']))
    # 11 DIFFERENT OPPONENTS, DIFFERENT PRIORITIES: two clear questions, each with its formation full screen
    for k, pl, z, grp, q, colr in (('s11a', 'form23', '2-3', LOW23, 'STRONG INSIDE TEAM?', CYAN), ('s11b', 'form32', '3-2', TOP32, 'DANGEROUS WING SHOOTERS?', GOLD)):
        d = dur[k]
        E.add(k, f'11 {q} -> {z} (formation + merged priority surface, full screen)', cuts[k], pl, [[0, 6.0], [d, r3(6.0 + d)]], hold(d, BF),
              [cells(-0.6, d, op=0.12, stagger=0.0, focus=[(-0.6, grp, 0.25)], merge={'ids': grp, 'at': -0.3, 'color': colr}), lines_ov(z, -0.6, d, stagger=0.0, size=1.7, yaw=0)],
              [title([q], [0], 0.0, d, TY, 76, accent=RED if k == 's11b' else None), {'type': 'stamp', 'text': z, 'y': 280, 'from': 0.2, 'to': d}], req=req(d))
    # 12 CLOSE: WHICH ONE WOULD YOU USE? cards with silhouettes + priorities over a light scrim, CTA, logo
    d = dur['close']
    t_cta = r3(we(len(W) - 1) - cuts['close'] + 0.05)
    E.add('close', '12 CLOSE: cards 2-3 PROTECT THE BASKET / 3-2 PRESSURE THE WINGS + question + CTA + logo', cuts['close'], 'form32', [[0, 3.0], [d, r3(3.0 + d)]],
          hold(d, BF), [lines_ov('3-2', -0.6, d, labels=False, stagger=0.0, yaw=0)],
          [{'type': 'scrim', 'opacity': 0.3, 'from': 0.0, 'to': d},
           title(['WHICH ONE', 'WOULD YOU USE?'], [1], 0.0, d, TY, 96),
           {'type': 'choice', 'options': [{'label': '2-3', 'sub': 'PROTECT THE BASKET', 'mini': '2-3'}, {'label': '3-2', 'sub': 'PRESSURE THE WINGS', 'mini': '3-2'}],
            'y': 520, 'from': 0.0, 'to': d},
           cta(t_cta, d, 1590), logo(r3(d - 1.3), d, 1690, 130)])
    hide = [[0.0, r3(cuts['s3'] + 0.05)], [r3(cuts['close']), t_end]]
    kw = ['scoring.', 'change?', 'five', 'basket,', '2-3:', 'two', 'top', 'three', 'rim,', 'inside', 'drive.', 'wing', 'shooters', '3-2,', 'higher',
          'pressure', 'corners.', 'priorities.']
    props = episode('e2a-zone-comparison-b-coaching-challenge-v2', 'TRIPLE IMPACT B V2 - THE COACHING CHALLENGE', voice, W, sub_groups(W), E.shots, t_end, hide, kw,
                    plays=['m2m', 'reorg23', 'form23', 'form32', 'morph', 'drive23', 'wing23', 'wing32'])
    if nosubs:
        props['episode']['noSubtitles'] = True
    return props, {'duration': t_end, 'cuts': cuts, 'dur': dur, 'speeds': E.speeds, 'req': E.req, 'camera_report': V.CAMERA_REPORT}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--voice', default='ti/v2/b/mix.final.wav'); ap.add_argument('--req-out')
    ap.add_argument('--nosubs', action='store_true')
    a = ap.parse_args()
    props, meta = build(V.words2('b'), a.voice, a.nosubs)
    if a.req_out:
        json.dump(meta['req'], open(a.req_out, 'w'), indent=1)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps({k: v for k, v in meta.items() if k not in ('req',)}))
