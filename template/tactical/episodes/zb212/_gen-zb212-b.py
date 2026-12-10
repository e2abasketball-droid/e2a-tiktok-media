#!/usr/bin/env python3
"""ZONE BREAKER - VERSION B "THE IMPOSSIBLE DECISION" (Instagram Trial Reel 1), 9:16. Owner brief 2026-12-10 14:15Z.

AUDIO FIRST: every cut and graphic is anchored to the REAL spoken words (Scribe transcript of the ONE verified take,
zb212b.words.json). No silence added, no speed change of the voice; the reel ends 1.6 s after "Two ways to score."
Storyboard (brief B): PAYOFF FIRST (split: corner three + inside finish, 3 POINTS? 2 POINTS?, +3/+2 only after each make) ->
HERE'S HOW (2-1-2 counted) -> wing + corner -> pin + skip (dynamic diagonal) -> E2A DEFENSIVE DECISION SPLIT (shutter freeze,
WHAT DOES HE DO?, read A) -> read B on the SAME camera -> READ THE DEFENCE (overhead) -> split close, CTA visual only.
  python3 tactical/episodes/zb212/_gen-zb212-b.py --out /tmp/zbb.json   (run from template/)"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import zb_lib as Z  # noqa: E402
from zb_lib import (CORN3, CYAN, DEF, GOLD, GREEN, RED, TY, TS, CY, TIGHT, CORNER, WEAK, M, PL, Edit, area, cells, chip, cta, droute,  # noqa: E402
                    form212, key, logo, mcam, pdash, r3, ring, score, screen_hit, blocked_path, shot_space, sub_groups3, threat, title, trail,
                    widx, words, yroute, glow)
from ti_lib import episode  # noqa: E402

M3, MI = M['three'], M['inside']


def build(W, voice, nosubs=False):
    w = lambda i: W[i]['start']
    we = lambda i: W[i]['end']
    ix = lambda t, o=0: widx(W, t, o)
    t_end = r3(we(len(W) - 1) + 1.6)
    E = Edit()
    hold = lambda d, c: [key(0, c), key(d, c)]
    cuts = {'s1': 0.0, 's2': r3(w(ix("Here's")) - 0.1), 's3': r3(w(ix('Send')) - 0.1), 's4': r3(w(ix('Now')) - 0.1),
            's5': r3(w(ix('Watch')) - 0.1), 's6': r3(w(ix('If', 1)) - 0.1), 's7': r3(w(ix('Read')) - 0.1), 'close': r3(w(ix('One', 1)) - 0.1)}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda i, sh: r3(w(i) - cuts[sh])
    req = lambda d, ids=DEF: {'ids': ids, 'from': 0.0, 'to': d}
    ALLP = DEF + ['O1', 'O2', 'O3', 'O4', 'O5']
    HALF = 1080 / 960
    SA = (0.06, 0.06, 0.16, 0.2); SB = (0.06, 0.06, 0.14, 0.3)
    HT = mcam('B hook split TOP (three)', [('three', [7.0, 8.0, 8.8])], ['O3', 'X4', 'O5', 'X5'], extra=CORN3, c2=(-10, 40, 38), safe=SA, aspect=HALF)
    HB = mcam('B hook split BOTTOM (inside)', [('inside', [7.6, 8.4, 9.3])], ['O3', 'O5', 'X4', 'X3', 'X5'], c2=(10, 44, 38), safe=SB, aspect=HALF)
    WIDE = mcam('B WIDE here is how', [('three', [0.4, 1.6, 2.94])], ALLP, c2=(-14, 46, 40), safe=TIGHT)
    WING = mcam('B wing + corner', [('three', [2.94, 3.8, 4.65])], ALLP, c2=(14, 44, 38), safe=TIGHT)
    SCR = mcam('B screen + skip (dynamic diagonal)', [('three', [4.65, 5.4, 6.2, 7.0])], ['O1', 'O3', 'O5', 'X4', 'X5', 'X3', 'X1'], c1=(-34, 40, 42),
               c1_ids=['O1', 'O3', 'O5', 'X4', 'X5', 'X3', 'X1'], pick='C1', safe=TIGHT)
    DEC = mcam('B DECISION camera (same for both reads)', [('three', [6.9, 7.7, 8.6]), ('inside', [6.6, 7.6, 8.3, 9.2])], ['O3', 'O5', 'X4', 'X5', 'X3'],
               extra=CORN3, c2=(-10, 42, 38), safe=(0.08, 0.10, 0.15, 0.17))
    OVR = mcam('B read the defence (overhead)', [('three', [6.0, 6.7])], ['O3', 'O5', 'X4', 'X5', 'X3', 'O1'], c3=(0, 22, 40), pick='C3', safe=(0.08, 0.10, 0.15, 0.17))

    # 01 PAYOFF FIRST: both endings at once (corner three on top, inside finish below); +3 / +2 only after each make
    d = dur['s1']; at, ai = 7.05, 7.75
    bt, bi = r3(min(PL['three']['duration'], at + d)), r3(min(PL['inside']['duration'], ai + d))
    split = {'play': 'inside', 'remap': [[0, ai], [d, bi]], 'camera': hold(d, HB), 'ov3': [*threat('O5', 0.0, d, None, GREEN)], 'ratio': 0.5, 'seam': 'brand'}
    E.add('s1', '01 PAYOFF FIRST: split, corner three (top) + inside finish (bottom), 3 POINTS? 2 POINTS?, +3/+2 after each make', 0.0, 'three',
          [[0, at], [d, bt]], hold(d, HT), [*threat('O3', 0.0, d, None, GOLD)],
          [chip('3 POINTS?', 0.0, r3(M['three']['make'] - at), 50, 'gold', 70), chip('+3', r3(M['three']['make'] - at), d, 60, 'gold', 70),
           chip('2 POINTS?', 0.0, r3(M['inside']['make'] - ai), 50, 'blue', 1045), chip('+2', r3(M['inside']['make'] - ai), d, 60, 'blue', 1045),
           chip('1 SCREEN. 2 OPTIONS.', 0.0, d, 66, 'gold', 915)], split=split, lo=0.6)
    # 02 HERE'S HOW: the 2-1-2, outside circulation, counted
    d = dur['s2']; a2, b2 = 0.4, M['three']['pass1']
    t21 = L(ix('two-one-two'), 's2')
    E.add('s2', "02 HERE'S HOW: 2-1-2 counted 2/1/2 during the circulation", cuts['s2'], 'three', [[0, a2], [d, b2]], hold(d, WIDE),
          [form212(r3(t21 - 0.1), d, r3(t21 + 0.2))],
          [title(["HERE'S HOW"], [0], 0.0, r3(t21 - 0.1), TY, 110), title(['VS THE 2-1-2'], [0], r3(t21 - 0.1), d, TY, 110, noIn=True)], lo=0.4, req=req(d, ALLP))
    # 03 wing + corner
    d = dur['s3']; a3, b3 = b2, M['three']['pinSet']
    lt = lambda pt: r3((pt - a3) / ((b3 - a3) / d))
    E.add('s3', '03 ball to the wing, O3 drops to the corner (route + corner zone)', cuts['s3'], 'three', [[0, a3], [d, b3]], hold(d, WING),
          [pdash('O1', 'O2', M['three']['pass1'], M['three']['catch1'], 0.0, lt(M['three']['catch1'] + 0.4)),
           yroute('O3', M['three']['catch1'], M['three']['o3corner'], lt(M['three']['catch1']), d), Z.corner_zone(1, r3(d * 0.5), d, 'CORNER')],
          [title(['WING.', 'THEN CORNER.'], [1], 0.0, d, TY, 100, noOut=True)], lo=0.25, req=req(d, ALLP))
    # 04 the big screens the low defender, the ball skips across
    d = dur['s4']; a4, b4 = b3, M['three']['skipCatch']
    lt = lambda pt: r3((pt - a4) / ((b4 - a4) / d))
    tscr = L(ix('screens'), 's4'); tsk = L(ix('skips'), 's4')
    E.add('s4', '04 PIN on the low defender (impact) + SKIP across (dash + ball trail)', cuts['s4'], 'three', [[0, a4], [d, b4]], hold(d, SCR),
          [*screen_hit(r3(tscr - 0.05), r3(tscr + 1.0)), pdash('O1', 'O3', M['three']['skip'], M['three']['skipCatch'], lt(M['three']['skip'] - 0.05), d),
           trail(lt(M['three']['skip']), d)],
          [title(['BIG SCREENS', 'THE LOW DEFENDER'], [1], 0.0, r3(tsk - 0.1), TY, 92), title(['SKIP IT!'], [0], r3(tsk - 0.1), d, TY, 120, noIn=True)],
          lo=0.25, req=req(d, ['O5', 'X4', 'O3', 'O1']))
    # 05 E2A DEFENSIVE DECISION SPLIT: shutter freeze, WHAT DOES HE DO?, then read A (caught -> corner three, +3 after the make)
    d = dur['s5']; fz = 1.1; a5 = M['three']['skipCatch']
    b5 = r3(min(PL['three']['duration'], M['three']['make'] + 0.25))
    rm = [[0, a5], [fz, a5], [d, b5]]
    lt = lambda pt: r3(Z.ti_lib.inv(rm[1:], pt))
    E.add('s5', '05 DECISION SPLIT: freeze (shutter), O3 outer threat / O5 inner threat / X4 / X5 help; then caught -> corner three', cuts['s5'], 'three', rm, hold(d, DEC),
          [*threat('O3', 0.0, fz, '3', GOLD), *threat('O5', 0.0, fz, '2', GREEN), ring('X4', 0.0, d, RED, False, 1.15), ring('X5', 0.0, fz, CYAN, True, 1.0),
           droute('X4', M['three']['bump'], M['three']['x4close'], fz, d, RED), shot_space('O3', ['X4'], fz, lt(M['three']['release']), 0.9, 1.6),
           glow(lt(M['three']['make']), d)],
          [{'type': 'freeze', 'label': '', 'from': 0.0, 'to': fz}, title(['WHAT DOES', 'HE DO?'], [1], 0.0, fz, TY, 104, accent=RED),
           title(['CAUGHT?', 'CORNER THREE'], [1], fz, d, TY, 100, noIn=True, noOut=True), score('+3', lt(M['three']['make']), d)], lo=0.25, req=req(d, ['O3', 'X4', 'O5']))
    # 06 read B, SAME camera: he fights through and closes out -> screener inside, +2 after the make
    d = dur['s6']; a6 = 6.4; b6 = r3(min(PL['inside']['duration'], 9.4))
    lt = lambda pt: r3((pt - a6) / ((b6 - a6) / d))
    E.add('s6', '06 SAME CAMERA, read B: X4 fights through + closes out (trail), O5 opens inside, help late, +2', cuts['s6'], 'inside', [[0, a6], [d, b6]], hold(d, DEC),
          [ring('X4', 0.0, d, RED, False, 1.15), droute('X4', M['inside']['bump'], M['inside']['x4close'], 0.0, d, RED),
           yroute('O5', M['inside']['bump'] + 0.2, M['inside']['seal'], 0.0, d), pdash('O3', 'O5', M['inside']['pass'], M['inside']['catch'], lt(M['inside']['pass'] - 0.05), d),
           *threat('O5', lt(M['inside']['seal'] - 0.1), d, None, GREEN), droute('X3', M['inside']['pass'] + 0.2, M['inside']['make'], lt(M['inside']['pass'] + 0.2), d),
           glow(lt(M['inside']['make']), d)],
          [title(['FIGHTS THROUGH?', 'LOOK INSIDE'], [1], 0.0, d, TY, 96, noOut=True), score('+2', lt(M['inside']['make']), d)], lo=0.25, req=req(d, ['O3', 'O5', 'X4']))
    # 07 read the defence: overhead decision map, both options, no forcing
    d = dur['s7']; a7 = 6.0; b7 = r3(a7 + d * 0.27)
    E.add('s7', "07 READ THE DEFENCE: overhead, X4 = the key, both options marked, DON'T FORCE IT", cuts['s7'], 'three', [[0, a7], [d, b7]], hold(d, OVR),
          [ring('X4', 0.0, d, RED, False, 1.2), *threat('O3', 0.0, d, '3', GOLD), *threat('O5', 0.0, d, '2', GREEN)],
          [title(['READ', 'THE DEFENCE'], [1], 0.0, r3(L(ix("Don't"), 's7') - 0.05), TY, 104),
           title(["DON'T FORCE", 'THE SHOT'], [1], r3(L(ix("Don't"), 's7') - 0.05), d, TY, 104, noIn=True, noOut=True)], lo=0.25, req=req(d, ['X4', 'O3', 'O5']))
    # 08 close: split again, ONE SCREEN. TWO WAYS TO SCORE., CTA visual only
    d = dur['close']
    split = {'play': 'inside', 'remap': [[0, 8.3], [d, r3(min(PL['inside']['duration'], 8.3 + d * 0.6))]], 'camera': hold(d, HB),
             'ov3': [*threat('O5', -0.6, d, None, GREEN)], 'ratio': 0.5, 'seam': 'brand'}
    E.add('close', '08 close split: three vs inside, ONE SCREEN. TWO WAYS TO SCORE., CTA + logo', cuts['close'], 'three',
          [[0, 7.6], [d, r3(min(PL['three']['duration'], 7.6 + d * 0.6))]], hold(d, HT), [*threat('O3', -0.6, d, None, GOLD)],
          [chip('3 POINTS', 0.0, d, 50, 'gold', 70), chip('2 POINTS', 0.0, d, 50, 'blue', 1045),
           chip('ONE SCREEN. TWO WAYS TO SCORE.', 0.0, d, 58, 'gold', 915), cta(1.6, d, 1600), logo(1.6, d, 1700, 120)], split=split)
    hide = [[0.0, cuts['s2']], [r3(cuts['close']), t_end]]
    kw = ['ONE', 'TWO', 'problem', 'corner.', 'screens', 'skips', 'caught', 'three.', 'fights', 'inside.', 'Read', 'force']
    props = episode('e2a-212-zone-breaker-b-decision', 'ZONE BREAKER B · THE IMPOSSIBLE DECISION', voice, W, sub_groups3(W), E.shots, t_end, hide, kw,
                    plays=['three', 'inside'])
    for wd in props['episode']['words']:
        wd['text'] = wd['text'].replace('two-one-two', '2-1-2').replace('defense', 'defence')
    if nosubs:
        props['episode']['noSubtitles'] = True
    return props, {'duration': t_end, 'cuts': cuts, 'dur': dur, 'speeds': E.speeds, 'req': E.req, 'camera_report': Z.V.CAMERA_REPORT}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--voice', default='zb212/b/mix.final.wav'); ap.add_argument('--req-out')
    ap.add_argument('--nosubs', action='store_true')
    a = ap.parse_args()
    props, meta = build(words('b'), a.voice, a.nosubs)
    if a.req_out:
        json.dump(meta['req'], open(a.req_out, 'w'), indent=1)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps({k: v for k, v in meta.items() if k not in ('req', 'camera_report')}))
