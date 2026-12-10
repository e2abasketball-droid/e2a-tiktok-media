#!/usr/bin/env python3
"""ZONE BREAKER - VERSION A "THE AGGRESSIVE ZONE KILLER" (normal Instagram Reel), 9:16. Owner brief 2026-12-10 14:15Z.

AUDIO FIRST: every cut and graphic is anchored to the REAL spoken words (Scribe transcript of the ONE verified take,
zb212a.words.json). No silence added, no speed change of the voice; the reel ends 1.6 s after "Two ways to score."
Storyboard (brief sec. 29): outside circulation, NO ADVANTAGE -> ATTACK BEHIND IT (weak-side space) -> 2-1-2 counted, ball to
the wing, shooter to the corner -> the big man, pin screen impact, blocked recovery path -> skip pass tracking -> shot window,
corner three (+3 only after the make) -> rewind to the decision -> inside read (recovery trail, seal, bounce pass, help late,
+2) -> two-read comparison (split), CTA visual only.
  python3 tactical/episodes/zb212/_gen-zb212-a.py --out /tmp/zba.json   (run from template/)"""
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
    cuts = {'s1': 0.0, 's2': r3(w(ix('Attack')) - 0.1), 's3': r3(w(ix('Against')) - 0.1), 's4': r3(w(ix('Now')) - 0.1),
            's5': r3(w(ix('Throw')) - 0.1), 's6': r3(w(ix('If')) - 0.1), 's7': r3(w(ix('But')) - 0.1), 's8': r3(w(ix('Look')) - 0.1),
            'close': r3(w(ix('One')) - 0.1)}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda i, sh: r3(w(i) - cuts[sh])
    req = lambda d, ids=DEF: {'ids': ids, 'from': 0.0, 'to': d}
    ALLP = DEF + ['O1', 'O2', 'O3', 'O4', 'O5']
    # cameras (Mobile-First, basket at the top unless noted)
    WIDE = mcam('A WIDE circulation (all ten)', [('three', [0.2, 1.0, 2.0])], ALLP, c2=(0, 46, 40), safe=TIGHT)
    OVER = mcam('A NEAR OVERHEAD weak side', [('three', [2.0, 2.9])], ALLP, c3=(0, 20, 42), pick='C3', safe=TIGHT)
    SHIFT = mcam('A SHIFT to the wing', [('three', [2.9, 3.6, 4.4, 4.75])], ALLP, c2=(0, 44, 38), safe=TIGHT)
    BIG = mcam('A ACTION the big man (pin)', [('three', [4.75, 5.4, 5.95])], ['O5', 'X4', 'O3', 'X3', 'X5'], c2=(22, 44, 38), safe=TIGHT)
    SKIP = mcam('A SKIP flight', [('three', [5.95, 6.5, 7.0])], ['O1', 'O3', 'O5', 'X4', 'X1', 'X3', 'X5'], c2=(0, 46, 38), safe=TIGHT)
    SHOT = mcam('A SHOT window corner', [('three', [7.0, 7.7, 8.6])], ['O3', 'X4', 'O5', 'X5'], extra=CORN3, c2=(-12, 42, 38), safe=(0.08, 0.10, 0.15, 0.17))
    INS = mcam('A INSIDE read', [('inside', [6.0, 7.6, 8.3, 9.2])], ['O3', 'O5', 'X4', 'X3', 'X5'], c2=(14, 44, 38), safe=(0.08, 0.10, 0.15, 0.17))
    SPT = mcam('A close split TOP (three)', [('three', [7.6, 8.8])], ['O3', 'X4', 'O5', 'X5'], extra=CORN3, c2=(-8, 42, 38), safe=(0.05, 0.05, 0.16, 0.2), aspect=1080 / 960)
    SPB = mcam('A close split BOTTOM (inside)', [('inside', [8.2, 9.3])], ['O3', 'O5', 'X4', 'X3', 'X5'], c2=(14, 44, 38), safe=(0.05, 0.05, 0.14, 0.3), aspect=1080 / 960)

    # 01 HOOK: frame 0 = ball moving around the outside, zone shifts and resets; NO ADVANTAGE
    d = dur['s1']; p1 = 0.2
    lt = lambda pt: r3(pt - p1)
    E.add('s1', '01 HOOK: outside circulation, zone shifts back, NO ADVANTAGE', 0.0, 'three', [[0, p1], [d, r3(p1 + d)]], hold(d, WIDE),
          [cells(0.0, d, op=0.16, stagger=0.0), pdash('O1', 'O3', M3['p0'], M3['c0'], lt(M3['p0'] - 0.05), lt(M3['c0'] + 0.3)),
           pdash('O3', 'O1', M3['p1'], M3['c1'], lt(M3['p1'] - 0.05), d)],
          [title(['STOP PASSING', 'AROUND THE ZONE!'], [1], -0.6, d, TY, 100, accent=RED, noIn=True, noOut=True),
           chip('NO ADVANTAGE', r3(lt(M3['c0']) - 0.1), d, 56, 'white', CY + 60)], lo=0.6, req=req(d, ALLP))
    # 02 ATTACK BEHIND IT: near overhead, the space behind the zone glows (weak side short corner + corner)
    d = dur['s2']; p2 = r3(p1 + dur['s1'])
    E.add('s2', '02 ATTACK BEHIND IT: near overhead, weak-side space reveal behind X4', cuts['s2'], 'three', [[0, p2], [d, M3['pass1']]], hold(d, OVER),
          [area(WEAK, 1.7, 0.1, d + 0.4, GREEN, rx=2.4), ring('X4', 0.15, d, CYAN, True, 1.0)],
          [title(['ATTACK', 'BEHIND IT.'], [1], 0.0, d, TY, 104, noOut=True)], lo=0.4, req=req(d, ALLP))
    # 03 2-1-2 counted, ball to one side, shooter to the corner
    d = dur['s3']; a3, b3 = M3['pass1'], 4.75
    k3 = (b3 - a3) / d
    lt = lambda pt: r3((pt - a3) / k3)
    t21 = L(ix('two-one-two'), 's3'); tsend = L(ix('send'), 's3')
    E.add('s3', '03 2-1-2 counted 2/1/2, O1->O2 wing pass, zone shifts, O3 drops to the corner', cuts['s3'], 'three', [[0, a3], [d, b3]], hold(d, SHIFT),
          [form212(r3(t21 - 0.05), r3(tsend + 0.2), r3(t21 + 0.2)), pdash('O1', 'O2', M3['pass1'], M3['catch1'], 0.0, lt(M3['catch1'] + 0.4)),
           cells(r3(tsend - 0.3), d, op=0.14, stagger=0.0), yroute('O3', M3['catch1'], M3['o3corner'], r3(tsend - 0.1), d),
           Z.corner_zone(1, r3(tsend + 0.3), d, 'CORNER')],
          [title(['2-1-2 ZONE'], [0], r3(t21 - 0.05), r3(tsend - 0.1), TY, 120), title(['SHOOTER TO', 'THE CORNER'], [1], r3(tsend - 0.1), d, TY, 96, noIn=True)],
          req=req(d, ALLP))
    # 04 the big man: O5 pins X4 (impact + blocked recovery path)
    d = dur['s4']; a4, b4 = 4.75, M3['skip'] - 0.03
    k4 = (b4 - a4) / d
    tbig, tscr, trec = L(ix('big'), 's4'), L(ix('screens'), 's4'), L(ix('recover'), 's4')
    E.add('s4', '04 THE BIG MAN: gold ring on O5, PIN SCREEN IMPACT on X4, BLOCKED RECOVERY PATH', cuts['s4'], 'three', [[0, a4], [d, b4]], hold(d, BIG),
          [*threat('O5', r3(tbig - 0.1), d, 'BIG MAN', GOLD), *screen_hit(r3(tscr - 0.05), r3(tscr + 0.9)), *blocked_path(r3(trec - 0.35), d),
           ring('O3', r3(trec - 0.3), d, GREEN, False, 1.1)],
          [title(['WATCH THE', 'BIG MAN'], [1], 0.0, r3(tscr - 0.05), TY, 100), title(['SCREEN THE', 'RECOVERY'], [1], r3(tscr - 0.05), d, TY, 100, noIn=True)],
          lo=0.25, req=req(d, ['O5', 'X4', 'O3']))
    # 05 skip pass tracking (slow motion flight over the zone)
    d = dur['s5']; a5, b5 = b4, M3['skipCatch'] + 0.02
    k5 = (b5 - a5) / d
    lt = lambda pt: r3((pt - a5) / k5)
    E.add('s5', '05 SKIP PASS TRACKING: overhead pass over the zone (ball trail + dash), X4 still on the pin', cuts['s5'], 'three', [[0, a5], [d, b5]], hold(d, SKIP),
          [pdash('O1', 'O3', M3['skip'], M3['skipCatch'], 0.0, d), trail(0.0, d), droute('X4', M3['skip'], M3['skipCatch'], 0.0, d, RED)],
          [title(['SKIP IT', 'BEFORE THEY RECOVER'], [0], 0.0, d, TY, 92, noOut=True)], lo=0.25, req=req(d, ['O1', 'O3', 'X4']))
    # 06 shot window: corner three, late contest, +3 only after the make
    d = dur['s6']; a6 = b5
    b6 = r3(min(PL['three']['duration'], a6 + d * 0.95))
    lt = lambda pt: r3((pt - a6) / ((b6 - a6) / d))
    E.add('s6', '06 SHOT WINDOW: corner three, X4 recovery trail (late contest), +3 after the make', cuts['s6'], 'three', [[0, a6], [d, b6]], hold(d, SHOT),
          [shot_space('O3', ['X4'], 0.0, lt(M3['release']), 0.9, 1.6), droute('X4', M3['bump'], M3['x4close'], 0.0, d), glow(lt(M3['make']), d)],
          [title(['TAKE THE THREE'], [0], 0.0, d, TY, TS, noOut=True), score('+3', lt(M3['make']), d)], lo=0.6, req=req(d, ['O3', 'X4']))
    # 07 rewind to the decision (same moment, other answer)
    d = dur['s7']; a7 = b6; b7 = r3(M3['skip'] + 0.05)
    E.add('s7', '07 REWIND to the skip: WHAT IF HE GETS THROUGH?', cuts['s7'], 'three', [[0, a7], [d, b7]], hold(d, SKIP), [],
          [{'type': 'rewind', 'from': 0.0, 'to': d}, title(['WHAT IF HE', 'GETS THROUGH?'], [1], 0.05, d, TY + 260, 100, accent=RED, noOut=True)],
          rewind=True, lo=0.25, hi=2.5)
    # 08 inside read: X4 recovers (trail), O5 seals, bounce pass, help late, +2
    d = dur['s8']; a8 = r3(MI['skip'] + 0.05); bm = 8.2
    t1 = r3(d * 0.56)
    b8 = r3(min(PL['inside']['duration'], bm + (d - t1) * 0.62))
    rm = [[0, a8], [t1, bm], [d, b8]]
    lt = lambda pt: r3(Z.ti_lib.inv(rm, pt))
    E.add('s8', '08 LOOK INSIDE: X4 recovery trail, O5 seals, bounce pass, help arrives late, +2 after the make', cuts['s8'], 'inside', rm, hold(d, INS),
          [droute('X4', MI['bump'], MI['x4close'], 0.0, d), yroute('O5', MI['bump'] + 0.2, MI['seal'], lt(MI['bump'] + 0.2), d),
           pdash('O3', 'O5', MI['pass'], MI['catch'], lt(MI['pass'] - 0.05), d), droute('X3', MI['pass'] + 0.2, MI['make'], lt(MI['pass'] + 0.2), d),
           droute('X5', MI['pass'] + 0.15, MI['make'], lt(MI['pass'] + 0.15), d), *threat('O5', lt(MI['seal'] - 0.1), d, None, GREEN), glow(lt(MI['make']), d)],
          [title(['LOOK', 'INSIDE'], [1], 0.0, d, TY, 104, noOut=True), score('+2', lt(MI['make']), d)], lo=0.25, req=req(d, ['O3', 'O5', 'X4', 'X3', 'X5']))
    # 09 two-read comparison: stacked halves (A three on top, B inside below), CTA visual only
    d = dur['close']
    split = {'play': 'inside', 'remap': [[0, 8.3], [d, r3(min(PL['inside']['duration'], 8.3 + d * 0.6))]], 'camera': hold(d, SPB),
             'ov3': [*threat('O5', -0.6, d, None, GREEN)], 'ratio': 0.5, 'seam': 'brand'}
    E.add('close', '09 TWO-READ COMPARISON: three (top) vs inside (bottom), ONE SCREEN. TWO WAYS TO SCORE., CTA + logo', cuts['close'], 'three',
          [[0, 7.6], [d, r3(min(PL['three']['duration'], 7.6 + d * 0.6))]], hold(d, SPT), [*threat('O3', -0.6, d, None, GREEN)],
          [chip('OPTION A · CORNER THREE', 0.0, d, 46, 'gold', 70), chip('OPTION B · INSIDE FINISH', 0.0, d, 46, 'blue', 1045),
           chip('ONE SCREEN. TWO WAYS TO SCORE.', 0.0, d, 58, 'gold', 915), cta(1.5, d, 1600), logo(1.5, d, 1700, 120)], split=split)
    hide = [[r3(cuts['close']), t_end]]
    kw = ['Stop', 'behind', 'two-one-two,', 'corner.', 'big', 'screens', 'skip', 'three.', 'through?', 'inside.', 'finish', 'score']
    props = episode('e2a-212-zone-breaker-a-aggressive', 'ZONE BREAKER A · THE AGGRESSIVE ZONE KILLER', voice, W, sub_groups3(W), E.shots, t_end, hide, kw,
                    plays=['three', 'inside'])
    for wd in props['episode']['words']:
        wd['text'] = wd['text'].replace('two-one-two', '2-1-2').replace('defense', 'defence')
    if nosubs:
        props['episode']['noSubtitles'] = True
    return props, {'duration': t_end, 'cuts': cuts, 'dur': dur, 'speeds': E.speeds, 'req': E.req, 'camera_report': Z.V.CAMERA_REPORT}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--voice', default='zb212/a/mix.final.wav'); ap.add_argument('--req-out')
    ap.add_argument('--nosubs', action='store_true')
    a = ap.parse_args()
    props, meta = build(words('a'), a.voice, a.nosubs)
    if a.req_out:
        json.dump(meta['req'], open(a.req_out, 'w'), indent=1)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps({k: v for k, v in meta.items() if k not in ('req', 'camera_report')}))
