#!/usr/bin/env python3
"""ZONE BREAKER - VERSION C "THE HIDDEN WEAKNESS" (Instagram Trial Reel 2), 9:16. Owner brief 2026-12-10 14:15Z.

AUDIO FIRST: every cut and graphic is anchored to the REAL spoken words (Scribe transcript of the ONE verified take,
zb212c.words.json). No silence added, no speed change of the voice; the reel ends 1.6 s after "Two ways to score."
Storyboard (brief C): near-overhead DEFENSIVE MAP from frame 0, responsibility cells, WEAK-SIDE SPACE REVEAL on "blind spot" ->
dynamic responsibility map (X4 protects the inside) -> far corner + predicted vs blocked recovery -> skip, corner three (+3 after
the make) -> if he recovers: screener inside -> beat the help (+2) -> map recap SHIFT / SCREEN / ATTACK, CTA visual only. No fake
heat maps: every area is computed from the validated play positions.
  python3 tactical/episodes/zb212/_gen-zb212-c.py --out /tmp/zbc.json   (run from template/)"""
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
    cuts = {'s1': 0.0, 's2': r3(w(ix('When')) - 0.1), 's3': r3(w(ix('Send')) - 0.1), 's4': r3(w(ix('Now')) - 0.1),
            's5': r3(w(ix('But')) - 0.1), 's6': r3(w(ix('Find')) - 0.1), 'close': r3(w(ix('Shift')) - 0.1)}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda i, sh: r3(w(i) - cuts[sh])
    req = lambda d, ids=DEF: {'ids': ids, 'from': 0.0, 'to': d}
    ALLP = DEF + ['O1', 'O2', 'O3', 'O4', 'O5']
    MAP = mcam('C MAP near overhead (all ten)', [('three', [0.0, 1.0, 2.0, 3.6, 4.6])], ALLP, c3=(0, 30, 40), pick='C3', safe=TIGHT)
    MAPW = mcam('C MAP weak side (overhead, tighter)', [('three', [4.6, 5.4, 5.95])], ['O3', 'O5', 'X4', 'X5', 'X3', 'O1', 'X1'], extra=CORN3, c3=(0, 30, 40), pick='C3', safe=(0.08, 0.10, 0.15, 0.17))
    SK = mcam('C skip + corner three (elevated)', [('three', [5.95, 7.0, 8.0, 8.8])], ['O1', 'O3', 'O5', 'X4', 'X5', 'X3'], extra=CORN3, c2=(0, 40, 38), safe=(0.08, 0.10, 0.15, 0.17))
    IN = mcam('C inside read (elevated, same family)', [('inside', [6.0, 7.6, 8.3, 9.3])], ['O3', 'O5', 'X4', 'X3', 'X5'], c2=(0, 42, 38), safe=(0.08, 0.10, 0.15, 0.17))

    # 01 HOOK: tactical map from frame 0, responsibility cells, the weak-side space behind X4 lights up on BLIND SPOT
    d = dur['s1']; a1, b1 = 0.0, 2.0
    tb = L(ix('blind'), 's1')
    E.add('s1', '01 HOOK: near-overhead map, responsibility cells, WEAK-SIDE SPACE REVEAL behind X4 on "blind spot"', 0.0, 'three', [[0, a1], [d, b1]], hold(d, MAP),
          [cells(0.0, d, op=0.2, stagger=0.0), area(WEAK, 1.7, r3(tb - 0.1), d + 0.6, GREEN, rx=2.4),
           Z.ftext('BLIND SPOT', (WEAK[0] - 0.2, WEAK[1] + 2.2), r3(tb), d + 0.6, 0.62, GREEN)],
          [title(['THE 2-1-2 HAS', 'A BLIND SPOT'], [1], -0.6, r3(L(ix('Attack'), 's1') - 0.05), TY, 100, accent=GREEN, noIn=True),
           title(['ATTACK IT!'], [0], r3(L(ix('Attack'), 's1') - 0.05), d, TY, 130, noIn=True)], lo=0.25, req=req(d, ALLP))
    # 02 the zone shifts to the wing; the opposite low defender (X4) has to protect the inside (dynamic responsibility map)
    d = dur['s2']; a2, b2 = b1, 4.6
    lt = lambda pt: r3((pt - a2) / ((b2 - a2) / d))
    top = L(ix('opposite'), 's2'); tins = L(ix('inside'), 's2')
    E.add('s2', '02 DYNAMIC RESPONSIBILITY MAP: wing pass, cells shift with the zone, X4 focus -> protects the inside (help route)', cuts['s2'], 'three', [[0, a2], [d, b2]], hold(d, MAP),
          [cells(0.0, d, op=0.2, stagger=0.0, focus=[(r3(top - 0.1), ['X4'], 0.3)]), pdash('O1', 'O2', M['three']['pass1'], M['three']['catch1'], lt(M['three']['pass1'] - 0.05), lt(M['three']['catch1'] + 0.4)),
           droute('X4', M['three']['catch1'], M['three']['x4help'], lt(M['three']['catch1']), d), ring('X4', r3(top - 0.1), d, CYAN, False, 1.15),
           area(Z.RIM, 1.5, r3(tins - 0.1), d, Z.CYAN)],
          [title(['THE ZONE', 'SHIFTS'], [1], 0.0, r3(top - 0.1), TY, 104), title(['LOW DEFENDER', 'PROTECTS INSIDE'], [1], r3(top - 0.1), d, TY, 92, noIn=True, noOut=True)],
          lo=0.25, req=req(d, ALLP))
    # 03 shooter to the far corner (predicted route) + big man screens the recovery (blocked path)
    d = dur['s3']; a3, b3 = b2, r3(M['three']['skip'] - 0.03)
    lt = lambda pt: r3((pt - a3) / ((b3 - a3) / d))
    tscr = L(ix('screen'), 's3'); trec = L(ix('recovery'), 's3')
    E.add('s3', '03 O3 to the far corner (route), O5 pins X4: PREDICTED recovery (red dashed) vs blocked', cuts['s3'], 'three', [[0, a3], [d, b3]], hold(d, MAPW),
          [cells(0.0, d, op=0.12, stagger=0.0), yroute('O3', a3, M['three']['o3corner'], 0.0, d), Z.corner_zone(1, 0.4, d, 'CORNER'),
           *threat('O5', r3(tscr - 0.4), d, None, GOLD), *blocked_path(r3(tscr - 0.1), d)],
          [title(['FAR CORNER'], [0], 0.0, r3(tscr - 0.4), TY, TS), title(['SCREEN THE', 'RECOVERY'], [1], r3(tscr - 0.4), d, TY, 100, noIn=True, noOut=True)],
          lo=0.25, req=req(d, ['O3', 'O5', 'X4']))
    # 04 skip across, the screen buys time, corner three (+3 after the make)
    d = dur['s4']; a4 = b3; b4 = r3(min(PL['three']['duration'], M['three']['make'] + 0.12))
    lt = lambda pt: r3((pt - a4) / ((b4 - a4) / d))
    E.add('s4', '04 SKIP (dash + trail), X4 delayed (trail), shot window, corner three, +3', cuts['s4'], 'three', [[0, a4], [d, b4]], hold(d, SK),
          [pdash('O1', 'O3', M['three']['skip'], M['three']['skipCatch'], 0.0, lt(M['three']['skipCatch'] + 0.3)), trail(0.0, lt(M['three']['skipCatch'])),
           droute('X4', M['three']['bump'], M['three']['x4close'], lt(M['three']['bump']), d, RED), shot_space('O3', ['X4'], lt(M['three']['skipCatch']), lt(M['three']['release']), 0.9, 1.6),
           glow(lt(M['three']['make']), d)],
          [title(['SKIP', 'IT ACROSS'], [1], 0.0, lt(M['three']['skipCatch']), TY, 104), title(['TIME = THREE'], [0], lt(M['three']['skipCatch']), d, TY, TS, noIn=True, noOut=True),
           score('+3', lt(M['three']['make']), d)], lo=0.25, req=req(d, ['O3', 'X4']))
    # 05 but if he recovers: inside read (X4 recovery trail, O5 opens)
    d = dur['s5']; a5 = r3(M['inside']['skip'] + 0.05); b5 = 8.25
    lt = lambda pt: r3((pt - a5) / ((b5 - a5) / d))
    E.add('s5', '05 IF HE RECOVERS: X4 trail, O5 reverse pivot + seal, bounce pass', cuts['s5'], 'inside', [[0, a5], [d, b5]], hold(d, IN),
          [droute('X4', M['inside']['bump'], M['inside']['x4close'], 0.0, d, RED), ring('X4', 0.0, d, RED, False, 1.15),
           yroute('O5', M['inside']['bump'] + 0.2, M['inside']['seal'], lt(M['inside']['bump'] + 0.2), d), *threat('O5', lt(M['inside']['seal'] - 0.1), d, None, GREEN),
           pdash('O3', 'O5', M['inside']['pass'], M['inside']['catch'], lt(M['inside']['pass'] - 0.05), d)],
          [title(['IF HE', 'RECOVERS...'], [1], 0.0, r3(L(ix('screener'), 's5') - 0.1), TY, 104, accent=RED),
           title(['SCREENER', 'OPENS INSIDE'], [1], r3(L(ix('screener'), 's5') - 0.1), d, TY, 100, noIn=True, noOut=True)], lo=0.25, req=req(d, ['O3', 'O5', 'X4']))
    # 06 find him before the help closes the gap (help routes converge, gap shrinks), +2
    d = dur['s6']; a6 = b5; b6 = r3(min(PL['inside']['duration'], M['inside']['make'] + 0.12))
    lt = lambda pt: r3((pt - a6) / ((b6 - a6) / d))
    E.add('s6', '06 BEFORE THE HELP CLOSES THE GAP: X3/X5 help routes converge on O5, finish, +2', cuts['s6'], 'inside', [[0, a6], [d, b6]], hold(d, IN),
          [*threat('O5', 0.0, d, None, GREEN), droute('X3', M['inside']['pass'] + 0.2, M['inside']['make'], 0.0, d), droute('X5', M['inside']['pass'] + 0.15, M['inside']['make'], 0.0, d),
           glow(lt(M['inside']['make']), d)],
          [title(['BEAT THE HELP'], [0], 0.0, d, TY, TS, noOut=True), score('+2', lt(M['inside']['make']), d)], lo=0.25, req=req(d, ['O5', 'X3', 'X5']))
    # 07 close: the map again, three-step recap synced to each phrase, CTA visual only
    d = dur['close']; a7 = 4.4; b7 = r3(a7 + d * 0.3)
    t1, t2, t3 = 0.0, r3(L(ix('screen', 2), 'close') - 0.05), r3(L(ix('attack', 1), 'close') - 0.05)
    E.add('close', '07 RECAP on the map: SHIFT THE ZONE / SCREEN THE RECOVERY / ATTACK THE SPACE, CTA + logo', cuts['close'], 'three', [[0, a7], [d, b7]], hold(d, MAPW),
          [cells(0.0, d, op=0.16, stagger=0.0), *threat('O5', t2, d, None, GOLD), area(WEAK, 1.6, t3, d, GREEN, rx=2.3)],
          [chip('1 · SHIFT THE ZONE', t1, d, 50, 'blue', 250), chip('2 · SCREEN THE RECOVERY', t2, d, 50, 'gold', 330),
           chip('3 · ATTACK THE SPACE', t3, d, 50, 'gold', 410), cta(r3(d - 1.7), d, 1600), logo(r3(d - 1.7), d, 1700, 120)], lo=0.25)
    hide = [[r3(cuts['close'] + d - 1.7), t_end]]
    kw = ['blind', 'Attack', 'shifts', 'inside.', 'corner', 'screen', 'skip', 'three.', 'recovers.', 'gap.', 'space.']
    props = episode('e2a-212-zone-breaker-c-hidden-weakness', 'ZONE BREAKER C · THE HIDDEN WEAKNESS', voice, W, sub_groups3(W), E.shots, t_end, hide, kw,
                    plays=['three', 'inside'])
    for wd in props['episode']['words']:
        wd['text'] = wd['text'].replace('two-one-two', '2-1-2').replace('defense', 'defence')
    if nosubs:
        props['episode']['noSubtitles'] = True
    return props, {'duration': t_end, 'cuts': cuts, 'dur': dur, 'speeds': E.speeds, 'req': E.req, 'camera_report': Z.V.CAMERA_REPORT}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--voice', default='zb212/c/mix.final.wav'); ap.add_argument('--req-out')
    ap.add_argument('--nosubs', action='store_true')
    a = ap.parse_args()
    props, meta = build(words('c'), a.voice, a.nosubs)
    if a.req_out:
        json.dump(meta['req'], open(a.req_out, 'w'), indent=1)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps({k: v for k, v in meta.items() if k not in ('req', 'camera_report')}))
