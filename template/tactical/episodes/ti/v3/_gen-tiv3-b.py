#!/usr/bin/env python3
"""COACHING CHALLENGE V3 - VERSION B (Instagram Trial Reel), 9:16. Owner brief V3 2026-12-10 12:52Z.

AUDIO FIRST: every cut and graphic is anchored to the REAL spoken words (Scribe transcript of the ONE verified take,
v3/tiv3b.words.json). No silence added, no speed-up of the voice; the reel ends 0.9 s after "Which one would you use?".
Retention framework: PROBLEM (rim attack) -> QUESTION (short freeze) -> SOLUTION (zone, 2-3 counted) -> VISUAL PROOF (drive
window closes) -> NEW PROBLEM (wing shooter) -> NEW SOLUTION (decision, reorganisation, 3-2 counted, closeout, corners) ->
COMPARISON (same camera, same graphic language) -> FINAL QUESTION (stacked halves, CTA visual only).
Three camera families: ACTION (elevated sports angle, moderate diagonal), FORMATION (basket up, stable), COMPARISON (one
identical basket-up camera for both recap shots). One main graphic per moment; graphics enter, explain, leave.
  python3 tactical/episodes/ti/v3/_gen-tiv3-b.py --out /tmp/tiv3b.json [--req-out r.json] [--hook A|B] [--nosubs]"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
V2D = os.path.join(os.path.dirname(D), 'v2')
sys.path.insert(0, V2D); sys.path.insert(0, os.path.dirname(D))
from ti_lib import (CYAN, DEF, GOLD, GREEN, M, PL, RED, Edit, area, chip, cta, episode, key, logo, pdash, prev, r3, title, yroute)  # noqa: E402
import v2_lib as V  # noqa: E402
from v2_lib import cells, corner_zone, count_ov, drive_win, droute, mcam, pass_win, ring, shot_space, sub_groups, threat, widx  # noqa: E402

TY, TS, CY = 135, 92, 245
LOW23, TOP32 = ['X3', 'X5', 'X4'], ['X1', 'X5', 'X2']
CARDS = [{'label': '2-3', 'mini': '2-3'}, {'label': '3-2', 'mini': '3-2'}]
TIGHT = (0.03, 0.10, 0.15, 0.17)
RIM = (0.0, 1.575)


def sub_groups3(W):
    """V2 blocks (max 4 words, break at punctuation) but a lone word is merged into the previous block (max 5),
    so no card shows a single word ('them?', 'drive.', 'use?')."""
    g = []
    for k in sub_groups(W):
        if k == 1 and g and g[-1] <= 4:
            g[-1] += 1
        else:
            g.append(k)
    return g


def words3():
    return json.load(open(os.path.join(D, 'tiv3b.words.json')))


def score(text, fr, to, y=600, size=150):
    return {'type': 'score', 'text': text, 'size': size, 'y': y, 'from': r3(fr), 'to': r3(to)}


def build(W, voice, nosubs=False, hook='A'):
    w = lambda i: W[i]['start']
    we = lambda i: W[i]['end']
    ix = lambda t, o=0: widx(W, t, o)
    t_end = r3(we(len(W) - 1) + 0.9)
    E = Edit()
    hold = lambda d, c: [key(0, c), key(d, c)]
    mm, md, mw2, mw3, mk, mr = M['m2m'], M['drive23'], M['wing23'], M['wing32'], M['morph'], M['reorg23']
    FREEZE = 0.42
    t_how = w(ix('How'))
    cuts = {'s1': 0.0, 's2': r3(t_how - 0.24), 's3': r3(t_how - 0.24 + FREEZE), 's4': r3(w(ix('With')) - 0.12),
            's5': r3(we(ix('two-three')) + 0.06), 's6': r3(w(ix('But')) - 0.1), 's7': r3(w(ix('Try')) - 0.1),
            's8': r3(w(ix('You')) - 0.1), 's9': r3(w(ix('Protect')) - 0.1), 's10': r3(w(ix('Pressure')) - 0.1),
            'close': r3(w(ix('Which')) - 0.12)}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda i, sh: r3(w(i) - cuts[sh])
    req = lambda d, ids=DEF: {'ids': ids, 'from': 0.0, 'to': d}
    # camera families
    FORMW = mcam('B3 FORMATION wide (defenders reorganising)', [('reorg23', [0.4, 1.0, 1.5, mr['set']])], DEF, c2=(0, 46, 36), safe=TIGHT)
    FORM = mcam('B3 FORMATION 2-3 set (basket up, stable)', [('form23', [0, 4]), ('reorg23', [mr['set'], 5.4])], DEF, c2=(0, 48, 35), safe=TIGHT)
    FORM32 = mcam('B3 FORMATION 3-2 (morph + set)', [('morph', [0, 1.2, 2.2, 3.5]), ('form32', [0, 4])], DEF, c2=(0, 48, 35), safe=TIGHT)
    FORMC = mcam('B3 FORMATION under decision cards', [('morph', [0, 1.2, 2.2, 3.5])], DEF, c2=(0, 48, 35), safe=(0.03, 0.10, 0.36, 0.17))
    p1 = r3(mm['make'] + 0.12 - cuts['s2'])
    ACT1 = mcam('B3 ACTION hook (rim attack)', [('m2m', [p1, mm['gather'], mm['make']])], ['O2', 'X2', 'X5', 'X3'], c2=(14, 48, 40))
    ACT2 = mcam('B3 ACTION 2-3 drive proof', [('drive23', [1.46, 2.6, 3.4, 4.1, 4.9])], ['O2', 'O4', 'X2', 'X5', 'X1', 'X4', 'X3'], c2=(16, 46, 36), safe=TIGHT)
    ACT3 = mcam('B3 ACTION wing threat vs 2-3', [('wing23', [0.6, 1.0, 1.6, 2.2, 3.2])], ['O1', 'O3', 'X1', 'X3', 'X2'], c2=(-18, 46, 36), safe=TIGHT)
    ACT4 = mcam('B3 ACTION 3-2 closeout + corner', [('wing32', [0.35, 1.5, 2.4, 3.0, mw3['x3set']])], ['O1', 'O3', 'O5', 'X1', 'X3', 'X5'], c2=(-18, 46, 36), safe=TIGHT)
    CMP = mcam('B3 COMPARISON (same camera both recaps)', [('drive23', [2.0, 3.0, 4.1]), ('wing32', [0.6, 1.6, 2.9])], DEF + ['O2', 'O3'], c2=(0, 46, 36), safe=TIGHT)
    SPT = mcam('B3 close split TOP (1080x960)', [('form23', [6.0, 9.0])], DEF, c2=(0, 46, 36), safe=(0.05, 0.05, 0.16, 0.2), aspect=1080 / 960)
    SPB = mcam('B3 close split BOTTOM (1080x960)', [('form32', [6.0, 9.0])], DEF, c2=(0, 46, 36), safe=(0.05, 0.05, 0.14, 0.3), aspect=1080 / 960)

    # 01 PROBLEM: first frame = O2 already attacking the rim with the ball; layup goes in (m2m validated make), +2
    d = dur['s1']
    hook_title = (['THEY KEEP', 'SCORING INSIDE.'] if hook == 'A' else ['FIVE DEFENDERS.', 'STOP THIS?'])
    E.add('s1', '01 PROBLEM: rim attack from frame 0, rim space glows red, layup +2', cuts['s1'], 'm2m', [[0, p1], [d, r3(p1 + d)]], hold(d, ACT1),
          [yroute('O2', max(0.0, p1), mm['gather'], 0.0, d), *threat('O2', 0.0, r3(mm['gather'] - p1), None, RED),
           area(RIM, 1.6, r3(mm['gather'] - p1 - 0.2), d + FREEZE, RED)],
          [title(hook_title, [1], -0.6, d + FREEZE, TY, 104, accent=RED, noIn=True, noOut=True), score('+2', r3(mm['make'] - p1), d + FREEZE)],
          lo=0.0, req=req(d, ['O2', 'X2']))
    # 02 QUESTION: short editorial freeze (0.42 s) on the basket while the voice asks; the rim space stays highlighted
    d = dur['s2']
    pf = r3(p1 + cuts['s2'])
    E.add('s2', '02 QUESTION: 0.42 s freeze, HOW DO YOU STOP THEM?', cuts['s2'], 'm2m', [[0, pf], [d, pf]], hold(d, ACT1),
          [area(RIM, 1.6, -0.6, d, RED)],
          [{'type': 'freeze', 'label': '', 'from': 0.0, 'to': d}, title(['HOW DO YOU', 'STOP THEM?'], [1], 0.0, r3(d + 0.9), TY, 104, noOut=True)], lo=0.0)
    # 03 SOLUTION starts: five defenders identified, they reorganise TOGETHER (ball moves), YOUR CALL, then 5 PLAYERS. ONE DEFENCE.
    d = dur['s3']
    t5 = L(ix('all'), 's3')
    E.add('s3', '03 ZONE = five defenders move together (reorg), rings -> cells that follow the players, 5 PLAYERS. ONE DEFENCE.', cuts['s3'], 'reorg23',
          [[0, 0.35], [d, r3(min(PL['reorg23']['duration'], 0.35 + d))]],
          [key(0, FORMW), key(r3(mr['set'] - 0.35 - 0.2), FORMW), key(r3(mr['set'] - 0.35 + 0.7), FORM, 'inOut'), key(d, FORM)],
          [*[ring(p, 0.0, r3(t5 - 0.05), GOLD, True, 1.05) for p in DEF], cells(r3(t5 - 0.1), d, op=0.2, stagger=0.1)],
          [title(['HOW DO YOU', 'STOP THEM?'], [1], -0.9, 0.55, TY, 104, noIn=True),
           {'type': 'micro', 'text': 'YOUR CALL', 'y': 395, 'from': 0.1, 'to': r3(t5 - 0.1)},
           chip('5 PLAYERS. ONE DEFENCE.', r3(t5 - 0.1), d, 54, 'blue', CY)], req=req(d))
    # 04 2-3 COUNTED: 2 up top (gold chain + 2), 3 near the basket (chain + 3), then 2-3 ZONE when it is said
    d = dur['s4']
    t2, t3, tz = L(ix('two'), 's4'), L(ix('three'), 's4'), L(ix('two-three'), 's4')
    pt0 = 1.0
    cnt, _ = count_ov('2-3', 'form23', [pt0, pt0 + d], r3(t2 - 0.05), r3(t3 - 0.05), d)
    E.add('s4', '04 FORMATION COUNTING: 2 UP TOP, 3 NEAR THE BASKET, 2-3 ZONE', cuts['s4'], 'form23', [[0, pt0], [d, r3(pt0 + d)]], hold(d, FORM),
          [cells(-0.6, d, op=0.1, stagger=0.0), *cnt],
          [title(['2 UP TOP'], [0], r3(t2 - 0.05), r3(t3 - 0.05), TY, TS), title(['3 NEAR THE BASKET'], [0], r3(t3 - 0.05), r3(tz - 0.05), TY, TS, noIn=True),
           title(['2-3 ZONE'], [0], r3(tz - 0.05), d + 0.6, TY, 120, noIn=True, noOut=True)], req=req(d))
    # 05 VISUAL PROOF: same drive vs the 2-3: low three merge (MORE HELP INSIDE), drive window closes as X5/X4 help, kick-out
    d = dur['s5']
    p5, p5e = r3(md['catch1'] - 0.1), r3(md['catch1'] - 0.1 + d)
    lt = lambda pt: r3(pt - p5)
    t_hard = L(ix('harder'), 's5')
    E.add('s5', '05 PROOF: MORE HELP INSIDE merge, Dynamic Space Compression (drive window shrinks), help trails, kick-out', cuts['s5'], 'drive23', [[0, p5], [d, p5e]],
          hold(d, ACT2),
          [cells(-0.6, d, op=0.1, stagger=0.0, focus=[(-0.6, LOW23, 0.25)], merge={'ids': LOW23, 'at': 0.0, 'out': lt(md['drive'] + 0.3), 'color': CYAN}),
           yroute('O2', md['drive'], md['decide'], lt(md['drive'] - 0.1), d),
           drive_win('O2', ['X1', 'X2', 'X3', 'X4', 'X5'], md['drive'] - 0.15, md['decide'] + 0.15, 0.0, d),
           droute('X5', md['drive'], md['decide'] + 0.2, lt(md['drive']), d), droute('X4', md['drive'], md['decide'] + 0.2, lt(md['drive']), d),
           pdash('O2', 'O4', md['pass2'], md['catch2'], lt(md['pass2'] - 0.05), d)],
          [title(['2-3 ZONE'], [0], -0.6, 0.35, TY, 120, noIn=True), title(['MORE HELP INSIDE'], [0], 0.35, r3(t_hard - 0.05), TY, TS, noIn=True),
           title(['USE IT AGAINST', 'INSIDE ATTACKS'], [1], r3(t_hard - 0.05), d, TY, 84, noIn=True)],
          lo=0.6, req=req(d, ['O2', 'X2', 'X5', 'X4', 'X3']))
    # 06 NEW PROBLEM: ball swings to the wing; passing window, shooter, his space, X1 has to recover from far (2-3 has nobody there)
    d = dur['s6']
    p6 = r3(max(0.4, mw2['make'] + 0.05 - d))
    lt = lambda pt: r3(pt - p6)
    E.add('s6', '06 NEW PROBLEM: O1->O3 window, SHOOTER, shot space vs X1 recovery trail', cuts['s6'], 'wing23', [[0, p6], [d, r3(p6 + d)]], hold(d, ACT3),
          [pass_win('O1', 'O3', ['X1', 'X2'], mw2['pass1'], 0.0, lt(mw2['pass1'] + 0.15)), pdash('O1', 'O3', mw2['pass1'], mw2['catch1'], lt(mw2['pass1'] - 0.05), lt(mw2['catch1'] + 0.4)),
           *threat('O3', lt(mw2['pass1']), d, 'SHOOTER', RED), shot_space('O3', ['X1', 'X3'], lt(mw2['catch1'] - 0.1), d, 0.9, 1.6),
           droute('X1', mw2['x1go'], mw2['x1set'], lt(mw2['x1go']), d), ring('X1', lt(mw2['x1go']), d, CYAN, True, 1.0)],
          [title(['BUT FROM', 'OUTSIDE?'], [1], 0.0, d, TY, 104, accent=RED)], lo=0.6, req=req(d, ['O1', 'O3', 'X1', 'X3']))
    # 07 NEW SOLUTION: DECISION (cards, pick 3-2) -> REORGANISATION (morph, NEXT POSSESSION) -> NEW FORMATION (3 then 2) -> 3-2 ZONE
    d = dur['s7']
    t32 = L(ix('three-two'), 's7')
    lead = r3(max(0.2, L(ix('three'), 's7') - mk['go'] - 0.25))
    t_set = r3(lead + mk['set'])
    rm = [[0, 0.0], [lead, 0.0], [t_set, mk['set']], [d, r3(mk['set'] + max(0.0, d - t_set))]]
    c32, _ = count_ov('3-2', 'morph', [mk['set'], PL['morph']['duration']], r3(t_set + 0.02), r3(t_set + 0.35), d)
    t_lab = r3(t_set + 0.75)
    E.add('s7', '07 DECISION (cards) -> REORGANISATION (live morph) -> 3 HIGHER / 2 near the basket counted AFTER the move -> 3-2 ZONE', cuts['s7'], 'morph', rm,
          [key(0, FORMC), key(r3(lead + 0.25), FORMC), key(r3(lead + 1.0), FORM32, 'inOut'), key(d, FORM32)],
          [cells(-0.6, d, op=0.14, stagger=0.0), prev(DEF, mk['go'], mk['set'], r3(lead + 0.2), t_set), *c32],
          [{'type': 'choice', 'options': CARDS, 'pick': 1, 'pickAt': r3(t32 - 0.05), 'y': 250, 'compact': True, 'from': 0.0, 'to': r3(lead + 0.25)},
           {'type': 'micro', 'text': 'NEXT POSSESSION', 'y': 395, 'from': r3(lead + 0.3), 'to': t_set},
           title(['3 HIGHER'], [0], r3(t_set + 0.02), t_lab, TY, TS), title(['3-2 ZONE'], [0], t_lab, d + 0.6, TY, 120, noIn=True, noOut=True)], lo=0.0, req=req(d))
    # 08 3-2 PROOF + CORNERS: X1 closes out on the catch (trail), space shrinks; ball to the corner, X3 (low) recovers, corner zone
    d = dur['s8']
    p8e = r3(min(PL['wing32']['duration'], mw3['x3set'] + 0.1))
    p8 = r3(max(0.35, p8e - d))          # real speed (never faster than the validated play)
    k8 = (p8e - p8) / d
    lt = lambda pt: r3((pt - p8) / k8)
    tb = L(ix('but'), 's8')
    E.add('s8', '08 3-2: X1 closeout tracked (trail + rings), shot space shrinks; WATCH THE CORNERS: pass to O5, X3 recovery, corner zone', cuts['s8'], 'wing32',
          [[0, p8], [d, p8e]], hold(d, ACT4),
          [cells(-0.6, r3(tb), op=0.1, stagger=0.0, focus=[(-0.6, TOP32, 0.2)], merge={'ids': TOP32, 'at': 0.0, 'out': r3(tb - 0.3), 'color': GOLD}),
           pdash('O1', 'O3', mw3['pass1'], mw3['catch1'], 0.0, lt(mw3['catch1'] + 0.3)), *threat('O3', 0.0, lt(mw3['pass2'] + 0.1), 'SHOOTER', RED),
           shot_space('O3', ['X1', 'X3'], lt(mw3['catch1'] - 0.1), lt(mw3['pass2']), 0.9, 1.6),
           droute('X1', mw3['x1go'], mw3['x1set'], 0.0, lt(mw3['pass2'] + 0.2)), ring('X1', 0.0, lt(mw3['pass2']), CYAN, True, 1.0),
           corner_zone(1, r3(lt(mw3['pass2']) - 0.1), d), pdash('O3', 'O5', mw3['pass2'], mw3['catch2'], lt(mw3['pass2'] - 0.05), d),
           *threat('O5', r3(lt(mw3['pass2'])), d, None, GREEN), droute('X3', mw3['x3go'], mw3['x3set'], lt(mw3['x3go']), d), ring('X3', lt(mw3['x3go']), d, CYAN, True, 1.0)],
          [title(['PRESSURE', 'THE WINGS'], [1], -0.6, r3(tb - 0.05), TY, 96, noIn=True), title(['WATCH THE CORNERS'], [0], r3(tb - 0.05), d, TY, TS, accent=RED, noIn=True)],
          lo=0.6, req=req(d, ['O1', 'O3', 'O5', 'X1', 'X3']))
    # 09 / 10 VISUAL DECISION RECAP: identical COMPARISON camera; inside attack vs 2-3 (low three), wing threat vs 3-2 (top three)
    d = dur['s9']
    p9 = 2.0
    E.add('s9', '09 RECAP: rim attack vs 2-3, low three merged = PROTECT THE BASKET', cuts['s9'], 'drive23', [[0, p9], [d, r3(p9 + d)]], hold(d, CMP),
          [cells(-0.6, d, op=0.1, stagger=0.0, focus=[(-0.6, LOW23, 0.25)], merge={'ids': LOW23, 'at': -0.6, 'color': CYAN}),
           yroute('O2', md['drive'], md['decide'], 0.0, d)],
          [title(['2-3'], [0], -0.6, d, TY, 130, noIn=True), chip('PROTECT THE BASKET', 0.0, d, 60, 'blue', CY + 30)], req=req(d))
    d = dur['s10']
    p10 = 0.6
    E.add('s10', '10 RECAP: wing threat vs 3-2, top three merged = PRESSURE THE WINGS (X1 closeout)', cuts['s10'], 'wing32', [[0, p10], [d, r3(p10 + d)]], hold(d, CMP),
          [cells(-0.6, d, op=0.1, stagger=0.0, focus=[(-0.6, TOP32, 0.25)], merge={'ids': TOP32, 'at': -0.6, 'color': GOLD}),
           pdash('O1', 'O3', mw3['pass1'], mw3['catch1'], 0.0, r3(mw3['catch1'] - p10 + 0.3)), droute('X1', mw3['x1go'], mw3['x1set'], 0.0, d)],
          [title(['3-2'], [0], -0.6, d, TY, 130, noIn=True), chip('PRESSURE THE WINGS', 0.0, d, 60, 'gold', CY + 30)], req=req(d))
    # 11 FINAL QUESTION: stacked halves (2-3 top / 3-2 bottom) with their priorities, question on the seam, CTA visual only
    d = dur['close']
    split = {'play': 'form32', 'remap': [[0, 7.0], [d, r3(7.0 + d)]], 'camera': hold(d, SPB),
             'ov3': [cells(-0.6, d, op=0.12, stagger=0.0, focus=[(-0.6, TOP32, 0.3)], merge={'ids': TOP32, 'at': -0.6, 'color': GOLD})], 'ratio': 0.5, 'seam': 'brand'}
    E.add('close', '11 FINAL QUESTION: stacked halves, 2-3 PROTECT THE BASKET / 3-2 PRESSURE THE WINGS, CTA + logo', cuts['close'], 'form23',
          [[0, 7.0], [d, r3(7.0 + d)]], hold(d, SPT),
          [cells(-0.6, d, op=0.12, stagger=0.0, focus=[(-0.6, LOW23, 0.3)], merge={'ids': LOW23, 'at': -0.6, 'color': CYAN})],
          [chip('2-3 · PROTECT THE BASKET', 0.0, d, 46, 'blue', 70), chip('3-2 · PRESSURE THE WINGS', 0.0, d, 46, 'gold', 1045),
           chip('WHICH ONE WOULD YOU USE?', 0.0, d, 64, 'gold', 915), cta(0.25, d, 1600), logo(0.25, d, 1700, 120)], split=split)
    hide = [[r3(cuts['close']), t_end]]
    kw = ['inside.', 'stop', 'five', 'two', 'top', 'three', 'two-three', 'inside', 'drive.', 'outside?', 'three-two:', 'higher,', 'wing', 'shooters',
          'corners.', 'basket', 'Pressure', 'use?']
    props = episode('e2a-zone-comparison-b-coaching-challenge-v3', 'COACHING CHALLENGE V3 (B)', voice, W, sub_groups3(W), E.shots, t_end, hide, kw,
                    plays=['m2m', 'reorg23', 'form23', 'form32', 'morph', 'drive23', 'wing23', 'wing32'])
    if nosubs:
        props['episode']['noSubtitles'] = True
    return props, {'duration': t_end, 'cuts': cuts, 'dur': dur, 'speeds': E.speeds, 'req': E.req, 'camera_report': V.CAMERA_REPORT}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--voice', default='ti/v3/b/mix.final.wav'); ap.add_argument('--req-out')
    ap.add_argument('--nosubs', action='store_true'); ap.add_argument('--hook', default='A', choices='AB')
    a = ap.parse_args()
    props, meta = build(words3(), a.voice, a.nosubs, a.hook)
    if a.req_out:
        json.dump(meta['req'], open(a.req_out, 'w'), indent=1)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps({k: v for k, v in meta.items() if k not in ('req', 'camera_report')}))
