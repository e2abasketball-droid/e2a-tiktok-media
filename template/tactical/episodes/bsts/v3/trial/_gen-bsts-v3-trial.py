#!/usr/bin/env python3
"""BOX SCREEN THE SCREENER V3 - TRIAL REEL, a VERY DIFFERENT version (owner 12 Dec 2026 00:48 Madrid).
Same validated V3 play (plays/bsts-v3.json: stationary O4, target-aware pass, legal exit), but a NEW take and script
("Guess who scores?" challenge), a different structure (question -> elimination -> watch -> reveal -> 'did you guess right?'),
different cameras (sideline obliques, alternating sides, no top-down mobile cam), different graphics (question pins, NOT HIM / NOT THEM,
gold reveal only at the score), different titles, music hiphop_a. White subtitle standard.
  python3 tactical/episodes/bsts/v3/trial/_gen-bsts-v3-trial.py --out /tmp/bsts3/trial/props.json   (run from template/)"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(D, '..', '..', '..', '..', '..'))
TI = os.path.join(D, '..', '..', '..', 'ti')
sys.path.insert(0, TI); sys.path.insert(0, os.path.join(TI, 'v2'))
import ti_lib  # noqa: E402
from ti_lib import GOLD, WHITE, ALL, Edit, cta, key, logo, pdash, pin, r3, title, yroute, glow, episode, inv  # noqa: E402

ti_lib.PL.clear(); ti_lib.M.clear()
ti_lib.PL['sts'] = json.load(open(os.path.join(T, 'tactical', 'plays', 'bsts-v3.json')))
ti_lib.M['sts'] = ti_lib.PL['sts']['marks']
import v2_lib as V  # noqa: E402
from v2_lib import mcam, ring, sub_groups, widx  # noqa: E402

MK = ti_lib.M['sts']
TY = 150
SAFE = (0.04, 0.10, 0.22, 0.20)
END = float(os.environ.get('BSTS3T_END', '1.7'))
OFF = ['O1', 'O2', 'O3', 'O4', 'O5']


def words():
    return json.load(open(os.path.join(D, 'bsts-v3-trial.words.json')))


def groups(W):
    g = []
    for k in sub_groups(W):
        if k == 1 and g and g[-1] <= 4:
            g[-1] += 1
        else:
            g.append(k)
    return g


def build(W, voice, nosubs=False):
    w = lambda i: W[i]['start']
    we = lambda i: W[i]['end']
    ix = lambda t, o=0: widx(W, t, o)
    t_end = r3(we(len(W) - 1) + END)
    E = Edit()
    hold = lambda d, c: [key(0, c), key(d, c)]
    cuts = {'q': 0.0, 'n': r3(w(ix('Not')) - 0.1), 'w': r3(w(ix('Watch')) - 0.1), 'h': r3(w(ix('passes')) - 0.45),
            'l': r3(w(ix('Now')) - 0.08), 'b': r3(w(ix('His')) - 0.1), 'c': r3(w(ix('cuts')) - 0.1), 'r': r3(w(ix('screener')) - 0.3),
            'e': r3(w(ix('Did')) - 0.1)}
    order = ['q', 'n', 'w', 'h', 'l', 'b', 'c', 'r', 'e']
    cuts = {k: cuts[k] for k in order}
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda word, sh: r3(w(ix(word)) - cuts[sh])
    C = {
        'Q': mcam('Q all ten, sideline oblique', [('sts', [0.0, 2.0, 4.0, 6.0])], ALL, c2=(-38, 58, 42), safe=SAFE),
        'W': mcam('WATCH screens, other sideline', [('sts', [1.4, 2.6, 3.9])], ALL, c2=(36, 56, 40), safe=SAFE),
        'H': mcam('HANDOFF low oblique', [('sts', [3.8, 4.6, 5.9, 6.8])], ['O1', 'O4', 'X1'], extra=[], c2=(-42, 60, 30), safe=SAFE),
        'L': mcam('LOOK at the big', [('sts', [7.6, 8.0, 8.4])], ['O5', 'O2', 'X5', 'O1'], c2=(30, 55, 34), safe=SAFE),
        'B': mcam('BLIND back screen', [('sts', [8.4, 9.0, 9.6])], ['O5', 'O2', 'X5', 'X2'], c2=(-30, 56, 28), safe=SAFE),
        'C': mcam('CUT + lob', [('sts', [9.6, 10.4, 11.2])], ['O5', 'O1', 'X5', 'O2'], c2=(20, 52, 34), safe=SAFE),
        'R': mcam('REVEAL score', [('sts', [11.2, 11.8, 12.4])], ['O5', 'X5', 'X3'], c2=(-25, 50, 26), safe=SAFE),
        'E': mcam('END continuation', [('sts', [12.2, 13.0, 13.8])], ['O5', 'X5', 'X3', 'O2'], c2=(0, 48, 34), safe=SAFE),
    }
    req = lambda d, ids: {'ids': ids, 'from': 0.0, 'to': d}
    # Q: question, every attacker gets a "?"
    d = dur['q']; rm = [[0, 0.0], [d, d]]
    E.add('q', 'Q GUESS WHO SCORES (? on all five)', 0.0, 'sts', rm, [key(0, C['Q']), key(d, C['Q'])], [],
          [title(['GUESS WHO', 'SCORES?'], [1], -0.5, d, TY, 112, noIn=True, noOut=True)] + [pin(p, '?', r3(0.25 + 0.12 * i), d, 'white', 40) for i, p in enumerate(OFF)],
          lo=0.2, req=req(d, ALL))
    # N: elimination: not the point guard, not the shooters
    d = dur['n']; q0 = dur['q']; rm = [[0, q0], [d, r3(q0 + d)]]; tsh = L('shooters', 'n') - 0.3
    E.add('n', 'N elimination NOT HIM / NOT THEM', cuts['n'], 'sts', rm, [key(0, C['Q']), key(d, C['Q'])], [],
          [pin('O1', 'NOT HIM', 0.05, d, 'tagRed', 34)] + [pin(p, 'NOT HIM', r3(tsh), d, 'tagRed', 34) for p in ('O3', 'O4')] +
          [pin(p, '?', 0.0, d, 'white', 40) for p in ('O2', 'O5')], lo=0.2, req=req(d, ALL))
    # W: watch the action, other sideline, near real time
    d = dur['w']; rm = [[0, 0.9], [d, 4.0]]; lt = lambda pt: r3(inv(rm, pt))
    # (replay from the start, other sideline: 'Watch.')
    E.add('w', 'W WATCH: box, two cross screens, opposite sides', cuts['w'], 'sts', rm, hold(d, C['W']),
          [yroute('O4', MK['o4go'], MK['o4wing'], lt(MK['scr1Hit']), d), yroute('O3', MK['o3go'], MK['o3wing'], lt(MK['scr2Hit']), d)],
          [], lo=0.5, req=req(d, ALL))
    # H: pass + stationary O4 + handoff + clear-out, real time, low oblique (hands, feet, ball), no graphics over hands
    d = dur['h']; p0 = 3.7; rm = [[0, p0], [d, 7.6]]; lt = lambda pt: r3(inv(rm, pt))
    E.add('h', 'H PASS + HANDOFF + clear-out, real time', cuts['h'], 'sts', rm, hold(d, C['H']),
          [pdash('O1', 'O4', MK['pass1'], MK['catch1'], 0.0, lt(MK['catch1'] + 0.3))], [], lo=0.9, hi=1.05, req=req(d, ['O1', 'O4', 'X1']))
    pe = 7.6
    # L: look at the big (O5 '?', gold for the first time)
    d = dur['l']; rm = [[0, pe], [d, 8.4]]
    E.add('l', 'L LOOK at the big who set the screen', cuts['l'], 'sts', rm, hold(d, C['L']),
          [ring('O5', 0.2, d, GOLD, False, 1.15)], [pin('O5', 'HIM?', 0.2, d, 'gold', 40)], lo=0.3, req=req(d, ['O5', 'O2', 'X5']))
    # B: blind back screen
    d = dur['b']; rm = [[0, 8.4], [d, 9.62]]
    E.add('b', 'B BLIND BACK SCREEN', cuts['b'], 'sts', rm, hold(d, C['B']),
          [ring('O5', 0.0, d, GOLD, False, 1.15), {'type': 'screenTag', 'player': 'O2', 'vs': 'X5', 'plantAt': r3(MK['bsSet']), 'n': 3, 'label': '',
                                                   'size': 0.5, 'labelOffset': [0.0, 0.0], 'yaw': 0, 'from': 0.0, 'to': r3(d)}],
          [title(['BLIND', 'BACK SCREEN'], [1], 0.0, d, TY, 96, noOut=True)], lo=0.3, req=req(d, ['O5', 'O2', 'X5']))
    # C: cut + lob
    d = dur['c']; rm = [[0, 9.62], [d, 11.15]]
    E.add('c', 'C CUT + LOB', cuts['c'], 'sts', rm, hold(d, C['C']),
          [ring('O5', 0.0, d, GOLD, False, 1.15), yroute('O5', MK['o5cut'], MK['catch5'], 0.0, d), pdash('O1', 'O5', MK['lob'], MK['catch5'], 0.0, d)],
          [], lo=0.3, req=req(d, ['O5', 'O1', 'X5']))
    # R: reveal
    d = dur['r']; rm = [[0, 11.15], [d, 12.4]]
    E.add('r', 'R REVEAL: THE SCREENER SCORES', cuts['r'], 'sts', rm, hold(d, C['R']),
          [ring('O5', 0.0, d, GOLD, False, 1.15), glow(r3(inv(rm, MK['make'])), d)],
          [title(['THE', 'SCREENER!'], [1], 0.3, d, TY, 120, noOut=True)], lo=0.3, req=req(d, ['O5', 'X5']))
    # E: did you guess right? live continuation + logo
    d = dur['e']; rm = [[0, 12.4], [d, 13.8]]
    E.add('e', 'E DID YOU GUESS RIGHT? + logo', cuts['e'], 'sts', rm, [key(0, C['R']), key(d, C['E'])],
          [ring('O5', 0.0, d, GOLD, False, 1.15)],
          [title(['DID YOU', 'GUESS RIGHT?'], [1], 0.0, d, TY, 104, noOut=True), logo(1.2, d, 1680, 120)], lo=0.3)
    props = episode('e2a-bsts-v3-trial', 'BSTS V3 TRIAL - GUESS WHO SCORES', voice, W, groups(W), E.shots, t_end, [], [], plays=['sts'])
    ep = props['episode']; ep['pinV2'] = True; ep['subtitleStyle'] = 'white'
    if nosubs:
        ep['noSubtitles'] = True
    return props, {'duration': t_end, 'cuts': cuts, 'dur': dur, 'speeds': E.speeds, 'req': E.req}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--voice', default='bsts/v3/trial/mix.final.wav')
    ap.add_argument('--nosubs', action='store_true'); a = ap.parse_args()
    props, meta = build(words(), a.voice, a.nosubs)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps({k: v for k, v in meta.items() if k != 'req'}))
