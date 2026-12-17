#!/usr/bin/env python3
"""E2A SPAIN PnR HYBRID V002: spec of the REAL-FOOTAGE plates (INTERNAL REVIEW ONLY: NBA broadcast recorded by the owner, rights
not cleared). Rendered by tools/film_breakdown/fbk_real.py (V002 additions: navy editorial layout, frame-blended slow motion,
explicit crop-centre / band keys, kinetic typography). Only what was read on the frames is drawn (tracks_court.json, homography.json).
Vertical composition V002: no blurred copy of the frame. The crop is narrower than V001 (W 900 / 700 vs 1200 = players 1.3-1.7x
bigger), it follows the action (crop centre computed from the tracked players of each act, smoothed), the free space above is the
typography zone and the space below the subtitle zone (clean navy gradient). Never a warp, never an invented player.
  python3 v2/_gen-spainhybrid-v2-real.py --clip /tmp/sp/src/real.mp4 --plates /tmp/sp2/plates.mp4 --meta /tmp/sp2/plates-meta.json \
      --bc /tmp/sp/fit/broadcast-fit.json --out /tmp/sp2/real-spec.json --dir /tmp/sp2/real
"""
import argparse, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(EP, '..', '..', '..', '..', 'tools', 'film_breakdown'))
import spainhybrid_edit_v2 as SE  # noqa: E402
import fbk_real as R  # noqa: E402

r3 = lambda x: round(float(x), 3)
YC = 950                        # band centre of the editorial layout (typography above, subtitles below the band and the scorebug)
W_HOOK, W_TIGHT = 900, 760
GOLD, WHITE = 'gold', 'white'


def tmap(m, lt):
    for (a, pa), (b, pb) in zip(m, m[1:]):
        if a <= lt <= b:
            return pa + (pb - pa) * (lt - a) / max(1e-9, b - a)
    return m[-1][1] if lt > m[-1][0] else m[0][1]


def cx_keys(M, T, m, dur, keysel, W, sig=6, step=1 / 30, margin=60):
    """crop centre per local time: midpoint of the act's key players (image px), clamped so the first key (the ball) stays inside"""
    ts = np.arange(0, dur + 1e-6, step)
    cx = []
    for lt in ts:
        ct = tmap(m, lt)
        ks = keysel(lt, ct)
        xs = M.img(ct * 30, [T.at(k, ct) for k in ks])[:, 0]
        c = (xs.min() + xs.max()) / 2
        b = xs[0]                                             # keep the first key inside with a margin
        w = W(lt) if callable(W) else W
        c = min(max(c, b - w / 2 + margin), b + w / 2 - margin)
        cx.append(c)
    cx = np.array(cx)
    k = np.exp(-0.5 * (np.arange(-3 * sig, 3 * sig + 1) / sig) ** 2)
    k /= k.sum()
    cx = np.convolve(np.r_[np.full(3 * sig, cx[0]), cx, np.full(3 * sig, cx[-1])], k, mode='valid')
    wv = np.array([W(lt) if callable(W) else W for lt in ts])
    cx = np.clip(cx, wv / 2, 1768 - wv / 2)
    return [[r3(t), r3(c)] for t, c in zip(ts[::3], cx[::3])] + [[r3(ts[-1]), r3(cx[-1])]]


def hook_type(alt=False, until=2.47):
    if alt:
        lines = [{'text': 'THE DEADLIEST', 'size': 150, 'y': 70, 'color': GOLD, 'pop': 0.27},
                 {'text': 'PLAY IN BASKETBALL?', 'size': 104, 'y': 250, 'color': WHITE, 'pop': 0.73}]
    else:
        lines = [{'text': 'ONE OF THE', 'size': 92, 'y': 52, 'color': WHITE},
                 {'text': 'DEADLIEST', 'size': 196, 'y': 140, 'color': GOLD, 'pop': 0.50},
                 {'text': 'PLAYS IN BASKETBALL', 'size': 92, 'y': 372, 'color': WHITE, 'pop': 1.14}]
    return [{'from': 0.0, 'to': until, 'lines': lines}]


def build(clip, plates, meta, d, bc, alt=False):
    E = os.path.join(EP, 'real')
    T = R.Tracks(json.load(open(os.path.join(E, 'tracks_court.json'))))
    Hd = json.load(open(os.path.join(E, 'homography.json')))
    M = R.Mapper(Hd.get('H', Hd))
    t = SE.T
    # ------------------------------------------------ OPEN: hook 1x -> rewind -> the ball screen (slow) -> the third player (freeze)
    m = SE.REAL_OPEN
    dur = t['third'][1]
    h1, b0, b1 = t['hook'][1], t['ballscr'][0], t['ballscr'][1]

    def ksel(lt, ct):
        if lt < h1:
            return ['O13', 'O42'] if ct < 1.9 else ['O13', 'O42', 'O10']
        if lt < b1:
            return ['O13', 'O42', 'X17']
        return ['O10', 'X21'] if lt > b1 + 0.3 else ['O10', 'O42', 'X21']
    wk = [[0, W_HOOK], [h1, W_HOOK], [b0, 780], [b1, W_TIGHT], [dur, 740]]
    W_at = lambda lt: float(np.interp(lt, [k[0] for k in wk], [k[1] for k in wk]))
    cxk = cx_keys(M, T, m, dur, ksel, W_at, margin=150)
    # third-player act: centre on #10 group with the tighter window
    cxk = [[a, c] for a, c in cxk]
    loc = lambda w: r3(SE.wt(w) - 0.0)
    third0 = t['third'][0]
    ov = [{'type': 'screen', 'p': 'O42', 'target': 'X17', 'from': r3(b0 + 0.25), 'to': r3(b1 - 0.05), 'color': 'white'},
          {'type': 'spot', 'p': 'O10', 'from': r3(SE.wt('third') - 0.15), 'to': 9, 'fade': 0.35, 'dim': 0.42},
          {'type': 'ring', 'p': 'O10', 'color': 'gold', 'from': r3(SE.wt('third')), 'to': 9, 'r': 0.62}]
    typ = hook_type(alt) + [{'from': r3(SE.wt('third') - 0.05), 'to': 9, 'fade': 0.12,
                              'lines': [{'text': 'THE THIRD PLAYER', 'size': 120, 'y': 150, 'color': WHITE, 'pop': r3(SE.wt('third'))}]}]
    segs = [{'id': 'open' if not alt else 'open_alt', 'dur': r3(dur), 'map': m, 'blend': True, 'out': f'{d}/{"open" if not alt else "open_alt"}.mp4',
             'bg': 'navy', 'feather': 40, 'hairline': False, 'ycen': YC, 'wkeys': wk, 'cxk': cxk, 'ov': ov, 'type': typ}]
    if alt:
        return segs, (M, T)
    # ------------------------------------------------ REVEAL: the court drawn on the freeze, window opens to the broadcast match, dissolve to 3D
    to3d = [x for x in meta['map'] if x['id'] == 'to3d'][0]
    Wm, Ym = 1200, bc['Y0'] + 962 * 1080 / 1200 / 2
    rv = SE.REVEAL_DUR
    c_end = cxk[-1][1]
    segs.append({'id': 'reveal', 'dur': rv, 'freeze': SE.FREEZE_SRC, 'out': f'{d}/reveal.mp4', 'bg': 'navy', 'feather': 40, 'hairline': False,
                 'wkeys': [[0, 740], [0.45, Wm]], 'ykeys': [[0, YC], [0.45, Ym]], 'cxk': [[0, c_end], [0.45, bc['x0'] + Wm / 2]],
                 'dissolve': {'video': plates, 'from': to3d['plate'], 'at': 0.45, 'dur': 0.3},
                 'ov': [{'type': 'ring', 'p': 'O10', 'color': 'gold', 'from': 0, 'to': 0.45, 'fade': 0.25, 'r': 0.62},
                        {'type': 'spot', 'p': 'O10', 'from': 0, 'to': 0.3, 'fade': 0.25, 'dim': 0.42},
                        {'type': 'court', 'from': 0.0, 'to': 9, 'draw': 0.45, 'fade': 0.15, 'color': 'gold'}]})
    # ------------------------------------------------ PAY: the real possession, two screens, three threats one by one, the real read
    p0 = t['pay'][0]
    L = lambda w, n=1: r3(SE.wt(w, n) - p0)
    pm = SE.PAY
    pd = r3(t['pay'][1] - p0)
    cxp = cx_keys(M, T, pm, pd, lambda lt, ct: ['O13', 'O42', 'O10', 'X21', 'X11'], 860, sig=8)
    segs.append({'id': 'pay', 'dur': pd, 'map': pm, 'blend': True, 'out': f'{d}/pay.mp4', 'bg': 'navy', 'feather': 40, 'hairline': False,
                 'ycen': YC, 'wkeys': [[0, 860], [9, 860]], 'cxk': cxp,
                 'ov': [{'type': 'screen', 'p': 'O42', 'target': 'X17', 'from': 0.0, 'to': 1.0, 'color': 'white'},
                        {'type': 'screen', 'p': 'O10', 'target': 'X21', 'from': 0.75, 'to': 2.2, 'color': 'white'},
                        {'type': 'ring', 'p': 'O13', 'color': 'gold', 'from': L('three'), 'to': 2.55},
                        {'type': 'ring', 'p': 'O42', 'color': 'gold', 'from': L('scoring', 2), 'to': pd},
                        {'type': 'ring', 'p': 'O10', 'color': 'gold', 'from': L('threats'), 'to': 2.9},
                        {'type': 'ring', 'p': 'X11', 'color': 'red', 'from': L('one'), 'to': 3.2},
                        {'type': 'path', 'p': 'O42', 't0': 2.3, 't1': 3.2, 'color': 'gold', 'from': 2.55, 'to': 3.7, 'draw': 0.5, 'w': 0.13},
                        {'type': 'pass', 'a': 'O13', 'ta': 2.95, 'b': 'O42', 'tb': 3.25, 'color': 'gold', 'from': 2.95, 'to': 3.75, 'draw': 0.3}]})
    # ------------------------------------------------ END: the frames just before the opening (clip 0.00 -> 0.90): the visual loop
    e0 = t['end'][0]
    ed = r3(SE.DUR - e0)
    cx0 = segs[0]['cxk'][0][1]
    segs.append({'id': 'end', 'dur': ed, 'map': SE.END, 'blend': True, 'out': f'{d}/end.mp4', 'bg': 'navy', 'feather': 40, 'hairline': False,
                 'ycen': YC, 'wkeys': [[0, W_HOOK], [9, W_HOOK]], 'cxk': [[0, cx0], [9, cx0]], 'ov': [],
                 'type': [{'from': 0.0, 'to': r3(SE.wt('and', 3) - e0 - 0.05), 'fade': 0.15,
                           'lines': [{'text': 'THIS IS THE', 'size': 84, 'y': 70, 'color': WHITE},
                                     {'text': 'SPAIN PICK & ROLL', 'size': 150, 'y': 160, 'color': GOLD, 'pop': r3(SE.wt('spain') - e0)}]},
                          {'from': r3(SE.wt('and', 3) - e0 - 0.05), 'to': r3((SE.wt('one', 3) - e0 - 0.05) if SE.FULL_END else (ed - 0.2)), 'fade': 0.15,
                           'lines': [{'text': 'HOW WOULD YOU', 'size': 104, 'y': 60, 'color': WHITE},
                                     {'text': 'GUARD IT?', 'size': 150, 'y': 170, 'color': GOLD},
                                     {'text': 'SWITCH?   DROP?   BLITZ?', 'size': 66, 'y': 1655, 'color': WHITE}]}]
                 + ([dict(hook_type(until=ed)[0], **{'from': r3(SE.wt('one', 3) - e0 - 0.05), 'fade': 0.15,
                                                     'lines': [dict(l, pop=r3(SE.wt({0: 'one', 1: 'deadliest', 2: 'plays'}[i], {0: 3, 1: 2, 2: 2}[i]) - e0))
                                                               for i, l in enumerate(hook_type()[0]['lines'])]})] if SE.FULL_END else [])})
    return segs, (M, T)


def spec(clip, segs):
    return {'clip': clip, 'fps': 30, 'srcW': 1768, 'tracks': os.path.join(EP, 'real', 'tracks_court.json'),
            'homography': os.path.join(EP, 'real', 'homography.json'), 'body_k': 1.55, 'bg': 'navy',
            'reframe': {'keys': ['O13', 'O42'], 'W': W_HOOK, 'ycen': YC, 'smooth': 8}, 'segments': segs}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--clip', required=True)
    ap.add_argument('--plates', default='')
    ap.add_argument('--meta', default='')
    ap.add_argument('--bc', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--dir', required=True)
    ap.add_argument('--alt', action='store_true', help='alternative hook preview: the opening with THE DEADLIEST PLAY IN BASKETBALL?')
    a = ap.parse_args()
    meta = json.load(open(a.meta)) if a.meta else {'map': [{'id': 'to3d', 'plate': 0.0}]}
    segs, _ = build(a.clip, a.plates, meta, a.dir, json.load(open(a.bc)), a.alt)
    json.dump(spec(a.clip, segs), open(a.out, 'w'), indent=1)
    print(a.out, [(s['id'], s['dur']) for s in segs])
