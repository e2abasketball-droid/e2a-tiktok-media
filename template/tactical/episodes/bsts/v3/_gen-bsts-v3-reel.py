#!/usr/bin/env python3
"""BOX SCREEN THE SCREENER V3 - TOTAL BASKETBALL REALISM OVERHAUL (owner brief 2026-12-11 20:21Z). V1/V2 untouched.

Play: tactical/specs/_gen-bsts-v3.py -> plays/bsts-v3.json (stationary O4 handoff holder, target-aware first pass,
explosive legal dribble exit, X1 dynamic recovery). Gates bsts_v2_gates (play bsts-v3), bsts_validate, test-play,
tools/e2a_ball_control.py (Ball Control + Pass Orientation + Stationary Handoff).
VOICE: the V2 Nathaniel take is REUSED unchanged (0 credits): bsts/v2/main + v2/bsts-v2-main.words.json (Scribe words).

V3 edit rules (brief): big titles ONLY on BOX SET / SCREEN THE SCREENER / THE SCREENER BECOMES THE SCORER; role labels
SCREENER -> CUTTER -> FINISHER small and one at a time; one main effect per moment; no graphics over the handoff hands;
mobile-first tighter cameras; recap 2-3 s (sets / gets / finishes) then the live play continues (no frozen frame);
E2A Minimal White Subtitles (default look of PremiumSubtitles).
  h1-h3 0.00 FAST HOOK match cuts: O5 sets -> O5 cuts -> finish (same gold outline), labels SCREENER/CUTTER/FINISHER
  s2a   3.95 BOX SET (title), s2b two screens (tighter camera, numbered screen tags only)
  s3    9.00 pass to the wing (target-aware) + stationary O4 + HANDOFF (hands/feet/ball camera, floor rings only) + exit, REAL TIME
  s4   13.1 second hook: O5 = SCREENER, anticipated gold path
  s5   15.35 SCREEN THE SCREENER (title, moderate oblique camera)
  s6-s8 cut (CUTTER) -> lob -> finish (FINISHER)
  e1-e3 recap ~3 s, e4 payoff THE SCREENER BECOMES THE SCORER + CTA + logo over the live post-score continuation
  python3 tactical/episodes/bsts/v3/_gen-bsts-v3-reel.py --out /tmp/bsts3/props.json   (run from template/)"""
import argparse, json, math, os, sys

D = os.path.dirname(os.path.abspath(__file__))
V2D = os.path.join(D, '..', 'v2')
T = os.path.abspath(os.path.join(D, '..', '..', '..', '..'))
TI = os.path.join(D, '..', '..', 'ti')
sys.path.insert(0, TI); sys.path.insert(0, os.path.join(TI, 'v2'))
import ti_lib  # noqa: E402
from ti_lib import (GOLD, WHITE, YEL, CYAN, DEF, ALL, Edit, cta, key, logo, pdash, pin, r3, title,  # noqa: E402
                    yroute, glow, trail, pos, episode, inv)

PLAY = os.environ.get('BSTS3_PLAY', 'bsts-v3')
ti_lib.PL.clear(); ti_lib.M.clear()
ti_lib.PL['sts'] = json.load(open(os.path.join(T, 'tactical', 'plays', PLAY + '.json')))
ti_lib.M['sts'] = ti_lib.PL['sts']['marks']
import v2_lib as V  # noqa: E402
from v2_lib import mcam, ring, sub_groups, widx  # noqa: E402

MK = ti_lib.M['sts']
TY = 135
TIGHT = (0.03, 0.10, 0.15, 0.17)
HIGH = (0.04, 0.10, 0.25, 0.19)
FIN = (0.05, 0.10, 0.16, 0.18)
END = float(os.environ.get('BSTS3_END', '2.0'))
O5RING = 1.2
LBL = 32               # small role label (V2 was 40)


def words():
    return json.load(open(os.path.join(V2D, 'bsts-v2-main.words.json')))


def stag(player, vs, plant, n, label, fr, to, size=0.42):
    return {'type': 'screenTag', 'player': player, 'vs': vs, 'plantAt': r3(plant), 'n': n, 'label': label, 'size': size,
            'labelOffset': [0.0, 0.0], 'yaw': 0, 'from': r3(fr), 'to': r3(to)}


def box(fr, to):
    return {'type': 'zoneLinks', 'chains': [['O4', 'O2', 'O3', 'O5', 'O4']], 'links2': [], 'color': GOLD, 'width': 0.09, 'gap': 0.55,
            'opacity': 0.9, 'nodes': False, 'from': r3(fr), 'to': r3(to)}


def o5(fr, to):
    return ring('O5', fr, to, GOLD, False, O5RING)


def role(text, fr, to):
    return pin('O5', text, fr, to, 'gold', LBL)


def sub_groups3(W):
    g = []
    for k in sub_groups(W):
        if k == 1 and g and g[-1] <= 4:
            g[-1] += 1
        else:
            g.append(k)
    return g


def cams():
    C = {}
    C['H1'] = mcam('HOOK 1 O5 sets the screen', [('sts', [2.3, 2.7, 3.1])], ['O5', 'X3', 'O3'], c2=(0, 42, 28), safe=HIGH)
    C['H2'] = mcam('HOOK 2 O5 cuts', [('sts', [9.6, 10.0, 10.5])], ['O5', 'O2', 'X5'], c2=(0, 42, 30), safe=HIGH)
    C['H3'] = mcam('HOOK 3 finish', [('sts', [11.0, 11.6, 12.2])], ['O5', 'X5'], c2=(0, 40, 28), safe=HIGH)
    C['BOX'] = mcam('BOX reveal', [('sts', [0.0, 0.8])], ['O1', 'O2', 'O3', 'O4', 'O5', 'X2', 'X3', 'X4', 'X5'], c2=(0, 46, 36), safe=TIGHT)
    C['SCR'] = mcam('TWO SCREENS (tight)', [('sts', [1.4, 2.3, 3.2])], ['O2', 'X4', 'O4', 'O5', 'X3', 'O3'], c2=(0, 46, 34), safe=TIGHT)
    C['WING'] = mcam('PASS to the wing (O1 squared to O4)', [('sts', [3.75, 4.1, 4.55])], ['O1', 'O4'], extra=[], c2=(0, 46, 30), safe=TIGHT)
    C['HO'] = mcam('HANDOFF close: hands, feet, ball', [('sts', [5.55, 5.85, 6.05])], ['O1', 'O4'], extra=[], c2=(0, 52, 22), safe=TIGHT)
    C['EXIT'] = mcam('EXPLOSIVE EXIT + stop', [('sts', [6.0, 6.6, 7.2])], ['O1', 'X1'], extra=[], c2=(0, 46, 30), safe=TIGHT)
    C['SH'] = mcam('SECOND HOOK O5 + O2', [('sts', [7.6, 8.05, 8.5])], ['O5', 'O2', 'X5', 'O1'], c2=(0, 44, 32), safe=HIGH)
    C['STS'] = mcam('SCREEN THE SCREENER (moderate oblique)', [('sts', [8.5, 9.0, 9.5])], ['O5', 'O2', 'X5', 'X2'], c2=(-28, 50, 30), safe=HIGH)
    C['CUT'] = mcam('CUT', [('sts', [9.5, 10.0, 10.45])], ['O5', 'O2', 'X5', 'O1'], c2=(0, 44, 34), safe=HIGH)
    C['LOB'] = mcam('LOB + catch', [('sts', [10.4, 10.8, 11.25])], ['O1', 'O5', 'X5'], c2=(0, 44, 34), safe=HIGH)
    C['FIN'] = mcam('FINISH', [('sts', [11.2, 11.7, 12.25])], ['O5', 'X5', 'X3'], c2=(0, 40, 28), safe=FIN)
    C['REC'] = mcam('POST-SCORE continuation', [('sts', [12.0, 12.9, 13.8])], ['O5', 'X5', 'X3', 'O2'], c2=(0, 42, 32), safe=(0.04, 0.10, 0.25, 0.24))
    return C


def build(W, voice, nosubs=False, nographics=False):
    w = lambda i: W[i]['start']
    we = lambda i: W[i]['end']
    ix = lambda t, o=0: widx(W, t, o)
    t_end = r3(we(len(W) - 1) + END)
    E = Edit()
    hold = lambda d, c: [key(0, c), key(d, c)]
    cuts = {'h1': 0.0, 'h2': 0.8, 'h3': 1.62, 's2a': r3(w(ix('Start')) - 0.1), 's2b': r3(w(ix('two')) - 0.12),
            's3': r3(w(ix('Pass')) - 0.12), 's4': r3(we(ix('space')) + 0.03), 's5': r3(w(ix('Now')) - 0.09),
            's6': r3(w(ix('freeing')) - 0.07), 's7': r3(w(ix('Deliver')) - 0.02), 's8': r3(w(ix('before')) + 0.15),
            'e1': r3(w(ix('started')) - 0.3), 'e2': r3(w(ix('setting')) + 0.1),
            'e3': r3(w(ix('finishes')) - 0.1), 'e4': r3(w(ix('That\'s')) - 0.12)}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda i, sh: r3(w(i) - cuts[sh])
    req = lambda d, ids=DEF: {'ids': ids, 'from': 0.0, 'to': d}
    C = cams()
    G = (lambda *a: []) if nographics else (lambda *a: list(a))

    # ---- FAST HOOK: O5 sets -> O5 cuts -> finish anticipation (one gold outline)
    d = dur['h1']
    E.add('h1', 'HOOK 1: O5 SETS THE SCREEN', 0.0, 'sts', [[0, 2.35], [d, r3(2.35 + d)]], hold(d, C['H1']),
          G(o5(-0.5, d), stag('O5', 'X3', MK['scr2Set'], 2, '', -0.5, d, 0.45)), G(role('SCREENER', -0.5, d)), lo=0.3,
          req=req(d, ['O5', 'X3']))
    d = dur['h2']
    E.add('h2', 'HOOK 2 match cut: O5 CUTS', cuts['h2'], 'sts', [[0, MK['o5cut']], [d, r3(MK['o5cut'] + d)]], hold(d, C['H2']),
          G(o5(0.0, d)), G(role('CUTTER', 0.0, d)), lo=0.3, req=req(d, ['O5', 'O2', 'X5']))
    d = dur['h3']; rm = [[0, 11.0], [d, 12.3]]
    E.add('h3', 'HOOK 3 match cut: FINISH', cuts['h3'], 'sts', rm, hold(d, C['H3']),
          G(o5(0.0, d), glow(r3(inv(rm, MK['make'])), d)), G(role('FINISHER', 0.0, d)), lo=0.3, req=req(d, ['O5', 'X5']))
    # ---- BOX SET (title) -> two screens (tight)
    d = dur['s2a']; tbox = L(ix('box'), 's2a'); rm2 = [[0, 0.0], [d, 0.8]]
    E.add('s2a', '02a BOX SET', cuts['s2a'], 'sts', rm2, hold(d, C['BOX']),
          G(box(r3(max(0.0, tbox - 0.15)), d), ring('O1', 0.0, d, YEL, False, 1.05)),
          G(title(['BOX SET'], [0], r3(tbox - 0.1), d, TY, 120, noOut=True)), lo=0.3, req=req(d, ALL))
    d = dur['s2b']; rm2b = [[0, 0.8], [d, 3.7]]; lt = lambda pt: r3(inv(rm2b, pt))
    E.add('s2b', '02b TWO SCREENS -> opposite sides (tight)', cuts['s2b'], 'sts', rm2b, hold(d, C['SCR']),
          G(stag('O2', 'X4', MK['scr1Set'], 1, '', 0.0, d, 0.5), stag('O5', 'X3', MK['scr2Set'], 2, '', 0.0, d, 0.5), o5(0.0, d),
            yroute('O4', MK['o4go'], MK['o4wing'], lt(MK['scr1Hit']), d), yroute('O3', MK['o3go'], MK['o3wing'], lt(MK['scr2Hit']), d)),
          G(role('SCREENER', 0.2, d)), lo=0.3, req=req(d, ['O2', 'X4', 'O4', 'O5', 'X3', 'O3']))
    # ---- PASS + STATIONARY O4 + HANDOFF + EXPLOSIVE EXIT, real time; floor rings only (nothing over the hands)
    d = dur['s3']; p0 = 3.7; rm3 = [[0, p0], [d, r3(p0 + d)]]; lt = lambda pt: r3(inv(rm3, pt))
    sw = lt(MK['hoT1'] + 0.15)
    E.add('s3', '03 PASS -> O4 STATIONARY -> HANDOFF (hands/feet/ball) -> EXIT, real time', cuts['s3'], 'sts', rm3,
          [key(0, C['WING']), key(lt(MK['catch1'] + 0.25), C['WING']), key(lt(MK['hoT0'] - 0.75), C['HO']), key(sw, C['HO']),
           key(r3(sw + 0.55), C['EXIT']), key(d, C['EXIT'])],
          G(pdash('O1', 'O4', MK['pass1'], MK['catch1'], 0.0, lt(MK['catch1'] + 0.3)),
            ring('O4', lt(MK['hoT0'] - 0.5), lt(MK['hoT1'] + 0.2), WHITE, False, 1.0),
            ring('O1', lt(MK['hoT0'] - 0.5), lt(MK['hoT1'] + 0.2), YEL, False, 1.0),
            yroute('O1', MK['hoT1'], MK['o1stop'], lt(MK['hoT1'] + 0.05), d, 0.1)), [], lo=0.9, hi=1.05,
          req=req(d, ['O1', 'O4', 'X1']))
    p_end3 = r3(p0 + d)
    # ---- SECOND HOOK: watch the screener
    d = dur['s4']; rm4 = [[0, p_end3], [d, 8.5]]
    E.add('s4', '04 SECOND HOOK: O5 the SCREENER, anticipated path', cuts['s4'], 'sts', rm4, hold(d, C['SH']),
          G(o5(0.0, d), {**yroute('O5', MK['o5cut'], MK['catch5'], 0.7, d, 0.09), 'color': GOLD, 'dashed': True, 'trail': False}),
          G(role('SCREENER', 0.1, d)), lo=0.3, req=req(d, ['O5', 'O2', 'X5']))
    # ---- SCREEN THE SCREENER (key title, moderate oblique)
    d = dur['s5']; rm5 = [[0, 8.5], [d, 9.5]]; lt = lambda pt: r3(inv(rm5, pt))
    E.add('s5', '05 SCREEN THE SCREENER', cuts['s5'], 'sts', rm5, hold(d, C['STS']),
          G(o5(0.0, d), stag('O2', 'X5', MK['bsSet'], 3, '', max(0.0, lt(MK['bsSet'] - 0.05)), d, 0.5)),
          G(title(['SCREEN THE', 'SCREENER'], [1], 0.0, d, TY, 104, noOut=True)), lo=0.3, req=req(d, ['O5', 'O2', 'X5', 'X2']))
    # ---- CUT (one effect: O5's route)
    d = dur['s6']; rm6 = [[0, 9.5], [d, r3(MK['lob'] + 0.03)]]
    E.add('s6', '06 THE CUT', cuts['s6'], 'sts', rm6, hold(d, C['CUT']),
          G(o5(0.0, d), yroute('O5', MK['o5cut'], 10.4, 0.0, d)), G(role('CUTTER', 0.1, d)), lo=0.3,
          req=req(d, ['O5', 'O2', 'X5']))
    # ---- LOB (one effect: the pass line)
    d = dur['s7']; rm7 = [[0, r3(MK['lob'] + 0.03)], [d, 11.25]]
    E.add('s7', '07 LOB + catch', cuts['s7'], 'sts', rm7, hold(d, C['LOB']),
          G(o5(0.0, d), pdash('O1', 'O5', MK['lob'], MK['catch5'], 0.0, d), trail(0.0, d)), G(role('CUTTER', 0.0, d)), lo=0.3,
          req=req(d, ['O1', 'O5', 'X5']))
    # ---- FINISH
    d = dur['s8']; rm8 = [[0, 11.25], [d, 12.35]]
    E.add('s8', '08 FINISH', cuts['s8'], 'sts', rm8, hold(d, C['FIN']),
          G(o5(0.0, d), glow(r3(inv(rm8, MK['make'])), d)), G(role('FINISHER', 0.0, d)), lo=0.3, req=req(d, ['O5', 'X5']))
    # ---- RECAP ~3 s: sets -> gets -> finishes
    d = dur['e1']
    E.add('e1', 'RECAP 1: O5 sets', cuts['e1'], 'sts', [[0, 2.4], [d, r3(2.4 + d)]], hold(d, C['H1']),
          G(o5(0.0, d), stag('O5', 'X3', MK['scr2Set'], 2, '', 0.0, d, 0.45)), G(role('SCREENER', 0.0, d)), lo=0.3)
    d = dur['e2']
    E.add('e2', 'RECAP 2: O5 gets the screen', cuts['e2'], 'sts', [[0, 9.45], [d, r3(9.45 + d)]], hold(d, C['H2']),
          G(o5(0.0, d), stag('O2', 'X5', MK['bsSet'], 3, '', 0.0, d, 0.45)), G(role('CUTTER', 0.0, d)), lo=0.3)
    d = dur['e3']
    E.add('e3', 'RECAP 3: O5 finishes', cuts['e3'], 'sts', [[0, 11.2], [d, r3(11.2 + d)]], hold(d, C['H3']),
          G(o5(0.0, d)), G(role('FINISHER', 0.0, d)), lo=0.3)
    # ---- PAYOFF over the live post-score continuation (no frozen frame)
    d = dur['e4']; st = r3(11.2 + dur['e3'] + 0.04); rm = [[0, st], [d, 13.8]]
    E.add('e4', 'PAYOFF THE SCREENER BECOMES THE SCORER + CTA + logo', cuts['e4'], 'sts', rm, [key(0, C['H3']), key(d, C['REC'])],
          G(o5(0.0, d)),
          G(title(['THE SCREENER', 'BECOMES THE SCORER'], [1], 0.0, d, TY, 88, noOut=True), cta(1.5, d, 1560), logo(1.5, d, 1680, 120))
          if not nographics else [], lo=0.3)
    hide = [[r3(cuts['e4'] + 1.45), t_end]]
    props = episode('e2a-box-screen-the-screener-v3', 'BOX SCREEN THE SCREENER V3', voice, W, sub_groups3(W), E.shots, t_end, hide, [],
                    plays=['sts'])
    ep = props['episode']
    ep['pinV2'] = True
    ep['subtitleStyle'] = 'white'          # E2A Minimal White Subtitle Standard (also the component default)
    ep['words'][4]['text'] = 'screener!'
    if nosubs or nographics:
        ep['noSubtitles'] = True
    return props, {'duration': t_end, 'cuts': cuts, 'dur': dur, 'speeds': E.speeds, 'req': E.req, 'camera_report': V.CAMERA_REPORT}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--voice', default='bsts/v2/main/mix.final.wav'); ap.add_argument('--req-out')
    ap.add_argument('--nosubs', action='store_true'); ap.add_argument('--nographics', action='store_true'); ap.add_argument('--cams-out')
    a = ap.parse_args()
    props, meta = build(words(), a.voice, a.nosubs, a.nographics)
    if a.req_out:
        json.dump(meta['req'], open(a.req_out, 'w'), indent=1)
    if a.cams_out:
        json.dump(meta['camera_report'], open(a.cams_out, 'w'), indent=1)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps({k: v for k, v in meta.items() if k not in ('req', 'camera_report')}))
