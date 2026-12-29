"""E2A Padel Studio V2: the judge. Reads the FINISHED animation file (what the renderer reads), not the solver, and measures it again from zero.

    /opt/venv-bpy/bin/python tools/padel/qc002.py [template/public/padel/padel002.anim.json] [--json report.json]

One line per rule, PASS / FAIL with the measured number and the moment; exit code 1 when a rule fails. Limits are written beside each rule."""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'motion'))
sys.path.insert(0, os.path.join(HERE, '..', 'gev2'))
from anim import Anim  # noqa: E402
from court import BALL_R, L, NET_Y, SL_FAR, SL_NEAR, W, net_h, side_wall  # noqa: E402
from skeleton import ATHLETES, FACE, HALF_T, ROOT, Skeleton, qconj, qmul, qnorm, qrot, unit  # noqa: E402
_mine = sys.modules.pop('skeleton')                                              # a4lib has its own module of that name
sys.path.insert(0, os.path.join(HERE, '..', 'gev2', 'athletes'))
from a4lib import read_glb  # noqa: E402
sys.modules['skeleton'] = _mine

args = sys.argv[1:]
PATH = next((a for a in args if a.endswith('.anim.json')), os.path.join(ROOT, 'template', 'public', 'padel', 'padel002.anim.json'))
OWNER = {'serve': 'S1', 'return': 'R1', 'volley': 'S1', 'error': 'R2'}
A = Anim.load(PATH)
P = A.extra['padel']
FPS, N = A.fps, len(next(iter(A.players.values())).q)
T = np.arange(N) / FPS
arr = lambda a: np.asarray(a, float).reshape(-1, 3)
BF = P['ball']['fps']
B = arr(P['ball']['pos'])
TB = np.arange(len(B)) / BF
ball = lambda t: np.stack([np.interp(t, TB, B[:, j]) for j in range(3)], -1)
EV = P['events']
HITS = {k: (v[0], np.array(v[1])) for k, v in P['hits'].items() if k in OWNER}
tD = P['drop']


def mat(q):
    x, y, z, w = np.moveaxis(q, -1, 0)
    return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1).reshape(q.shape[:-1] + (3, 3))


def deg(a, b):
    return np.degrees(np.arccos(np.clip((unit(a) * unit(b)).sum(-1), -1, 1)))


def racket_points():
    """edge and faces of the head and the handle, in the frame of the racket (x across, y along, z normal; metres from the centre of the grip)"""
    a = np.linspace(0, 2 * np.pi, 28, endpoint=False)
    out = [[0.128 * np.cos(k), 0.215 + 0.133 * np.sin(k), z] for k in a for z in (-HALF_T, 0, HALF_T)]
    out += [[0.075 * np.cos(k), 0.215 + 0.08 * np.sin(k), z] for k in a[::3] for z in (-HALF_T, HALF_T)] + [[0, 0.215, HALF_T], [0, 0.215, -HALF_T]]
    return np.array(out)


def player(pid):
    R = []
    rule = lambda ok, name, text: R.append((bool(ok), f'{pid} {name}', text))
    p, sk = A.players[pid], Skeleton(pid)
    r, sc = sk.rig, sk.sc
    q = qnorm(np.asarray(p.q, float)[:, [A.bones.index(n) for n in r.names]])
    Hd = r.fk(q, np.asarray(p.hips, float), sc)
    pt = lambda bone, rest: r.point(q, Hd, sc, bone, rest)
    ix = r.index
    turn = {b: qmul(q[:, ix[b]], qconj(np.broadcast_to(r.R[ix[b]], (N, 4)))) for b in ('hand.R', 'hand.L', 'chest', 'head', 'hips')}
    g, ax, nn = (arr(P['paddles'][pid][k]) for k in 'PAN')
    C = g + FACE * ax
    tl = sk.tool['racket']
    # ---- the hand that owns the racket
    e = np.linalg.norm(pt('hand.R', tl['P']) - g, axis=1)
    ea, en = deg(qrot(turn['hand.R'], np.broadcast_to(tl['A'], (N, 3))), ax), deg(qrot(turn['hand.R'], np.broadcast_to(tl['N'], (N, 3))), nn)
    rule(e.max() < 5e-4 and max(ea.max(), en.max()) < 0.2, 'racket fixed to the right hand', f'offset hand.R-grip varies {1000 * e.max():.2f} mm, {max(ea.max(), en.max()):.2f} deg in {N} frames (limits 0.5 mm, 0.2 deg)')
    dl = np.linalg.norm(pt('hand.L', sk.tool['pads']['P']) - g, axis=1)
    rule(dl.min() > 0.06, 'left hand never on the grip', f'nearest {100 * dl.min():.1f} cm from the centre of the grip at t={T[dl.argmin()]:.2f} (limit 6)')
    hands = p.hands or {}
    rule(np.min(hands['pala.R']) > 0.999, 'right fingers closed on the handle', f"weight of the solved grip {np.min(hands['pala.R']):.3f}..{np.max(hands['pala.R']):.3f}")
    # ---- joints
    J = {n: Hd[:, ix[n]] for n in ix}
    for s in 'LR':
        el = deg(J[f'forearm.{s}'] - J[f'upperarm.{s}'], J[f'hand.{s}'] - J[f'forearm.{s}'])
        kn = deg(J[f'shin.{s}'] - J[f'thigh.{s}'], J[f'foot.{s}'] - J[f'shin.{s}'])
        wr = deg(J[f'hand.{s}'] - J[f'forearm.{s}'], pt(f'hand.{s}', sk.F[s]['K']) - J[f'hand.{s}'])
        rule(el.min() > 1 and el.max() < 148, f'elbow {s}', f'{el.min():.0f}..{el.max():.0f} deg of flexion (0..148)')
        # knees bend forwards only: the shin turns back round the axis to the left of the thigh
        hinge = qrot(qmul(q[:, ix[f'thigh.{s}']], qconj(np.broadcast_to(r.R[ix[f'thigh.{s}']], (N, 4)))), np.broadcast_to([1.0, 0, 0], (N, 3)))
        sg = (np.cross(J[f'shin.{s}'] - J[f'thigh.{s}'], J[f'foot.{s}'] - J[f'shin.{s}']) * hinge).sum(-1)
        rule(kn.max() < 135 and (np.sign(sg[kn > 12]) == np.sign(np.median(sg))).all(), f'knee {s}', f'{kn.min():.0f}..{kn.max():.0f} deg, always to the same side')
        rule(wr.max() < 75, f'wrist {s}', f'bend up to {wr.max():.0f} deg at t={T[wr.argmax()]:.2f} (limit 75)')
        leg = np.linalg.norm(J[f'foot.{s}'] - J[f'thigh.{s}'], axis=1) / (sk.l_th + sk.l_sh)
        rule(leg.max() < 1.001, f'leg {s}', f'longest {100 * leg.max():.1f} % of its length')
    nk = deg(qrot(turn['chest'], np.broadcast_to([0, -1.0, 0], (N, 3))), qrot(turn['head'], np.broadcast_to([0, -1.0, 0], (N, 3))))
    rule(nk.max() < 85, 'neck', f'head turned up to {nk.max():.0f} deg from the chest at t={T[nk.argmax()]:.2f} (limit 85)')
    tw = deg(qrot(turn['hips'], np.broadcast_to([1.0, 0, 0], (N, 3))), qrot(turn['chest'], np.broadcast_to([1.0, 0, 0], (N, 3))))
    rule(tw.max() < 60, 'hips-shoulders', f'separation up to {tw.max():.0f} deg at t={T[tw.argmax()]:.2f} (limit 60)')
    w = np.degrees(2 * np.arccos(np.abs((q[1:] * q[:-1]).sum(-1)).clip(0, 1))) * FPS
    i, k = np.unravel_index(w.argmax(), w.shape)
    a2 = np.abs(np.diff(w, axis=0)).max()
    rule(w.max() < 2300, 'no flips', f'fastest bone {r.names[k]} {w.max():.0f} deg/s at t={T[i]:.2f} (limit 2300), largest change between frames {a2:.0f} deg/s')
    # ---- feet
    F = np.asarray(p.feet, float)
    # the drawn outsole, vertex by vertex: what touches the turf while the foot carries weight does not slide, nothing goes under the turf
    G = read_glb(os.path.join(ATHLETES, f'a4_{sk.profile}.glb'))
    out = next(x for x in G['prims'] if x['name'] == 'E2A_Outsole')
    So = np.stack([out['pos'][:, 0], -out['pos'][:, 2], out['pos'][:, 1]], 1)
    jn = [G['js']['nodes'][i].get('name') for i in G['js']['skins'][out['skin']]['joints']]
    Wj = np.zeros((len(So), len(ix)))
    for c in range(4):
        for v, (jj, ww) in enumerate(zip(out['joints'][:, c], out['weights'][:, c])):
            if ww > 0:
                Wj[v, ix[jn[int(jj)]]] += ww
    M = mat(qmul(q, qconj(np.broadcast_to(r.R, q.shape))))
    t = Hd - sc * np.einsum('nbij,bj->nbi', M, r.head)
    use = np.nonzero(Wj.sum(0) > 0)[0]
    X = sum(Wj[None, :, b, None] * (sc * np.einsum('nij,vj->nvi', M[:, b], So) + t[:, b][:, None]) for b in use)
    slip, st, low, high = 0, 0, X[..., 2].min(), 0
    for j, s in enumerate('LR'):
        me = So[:, 0] > 0 if s == 'L' else So[:, 0] < 0
        x = X[:, me]
        sup = F[:, j, 3] > 0.98
        k = sup[1:] & sup[:-1]
        touch = (x[1:, :, 2] < 0.004) & (x[:-1, :, 2] < 0.004) & k[:, None]
        toe = Wj[me][:, ix[f'toe.{s}']] > 0.9                                   # heel up: the patch is what lies under the toes (the strip behind them bends)
        heel = x[1:, np.argmax(So[me][:, 1]), 2] > 0.012 + 0.006
        touch &= toe[None] | ~heel[:, None]
        v = np.diff(x[..., :2], axis=0) * FPS
        m = (v * touch[..., None]).sum(1) / np.maximum(touch.sum(1), 1)[:, None] * (touch.sum(1) > 6)[:, None]
        way = np.concatenate([[[0, 0]], np.cumsum(m / FPS, 0)])                  # how far the patch travels in a quarter of a second
        d = np.linalg.norm(way[FPS // 4:] - way[:-FPS // 4], axis=1)
        if d.max() > slip:
            slip, st = d.max(), T[d.argmax()]
        high = max(high, x[..., 2].min(1)[sup].max())
    rule(slip < 0.010, 'feet planted', f'the patch of sole that carries weight travels at most {1000 * slip:.1f} mm in a quarter of a second, at t={st:.2f} (limit 10: the bend of the sole)')
    rule(low > -0.006 and high < 0.006, 'feet on the turf', f'lowest point of the soles {1000 * low:.1f} mm, a loaded foot is never higher than {1000 * high:.1f} mm (limit 6)')
    hv = np.linalg.norm(np.diff(J['hips'][:, :2], axis=0), axis=1) * FPS
    ha = np.linalg.norm(np.diff(J['hips'], n=2, axis=0), axis=1) * FPS ** 2
    rule(hv.max() < 5.5 and np.quantile(ha, 0.999) < 32, 'run', f'hips up to {hv.max():.1f} m/s, acceleration 99.9 % {np.quantile(ha, 0.999):.0f} m/s2 (limits 5.5, 32)')
    still = 0
    c = np.concatenate([J['head'], J['hand.R'], J['hips']], 1)
    for a in range(0, N - FPS // 2, FPS // 4):
        if T[a] < 6.6:
            still = max(still, float(np.ptp(c[a:a + FPS // 2], axis=0).max() < 0.004))
    rule(not still, 'alive', 'no half second of the rally without movement of head, hips or hand')
    # ---- the racket against the drawn body, vertex by vertex; the ball against the drawn body
    Z = np.load(os.path.join(ATHLETES, f'body_{pid}.npz'))
    V, Wt, Nv = Z['V'], Z['W'], Z['N']
    own = [n for n in ix if n.split('.')[0] in ('hand',)]
    keep = Wt[:, [ix[n] for n in own]].sum(1) < 0.30
    V, Wt, Nv = V[keep][::2], Wt[keep][::2], Nv[keep][::2]
    I4 = np.argsort(-Wt, 1)[:, :4]
    w4 = np.take_along_axis(Wt, I4, 1)
    w4 /= w4.sum(1, keepdims=True)
    pts = racket_points()
    Xc = np.cross(ax, nn)
    worst, at, bw, bat = 9.0, 0, 9.0, 0
    for f in range(0, N, 3):
        Mv = np.einsum('vk,vkij->vij', w4, M[f][I4])
        x = sc * np.einsum('vij,vj->vi', Mv, V) + np.einsum('vk,vki->vi', w4, t[f][I4])
        n = np.einsum('vij,vj->vi', Mv, Nv)
        tree = cKDTree(x)
        Q = g[f] + pts @ np.stack([Xc[f], ax[f], nn[f]])
        d, i = tree.query(Q)
        near = d < 0.10
        if near.any():
            s = ((Q - x[i]) * n[i]).sum(-1)[near]
            if s.min() < worst:
                worst, at = s.min(), T[f]
        if T[f] > tD + 0.05:
            bp = ball(T[f:f + 1])
            d, i = tree.query(bp)
            s = d[0] if d[0] > 0.12 or ((bp[0] - x[i[0]]) @ n[i[0]]) > 0 else -d[0]
            if s - BALL_R < bw:
                bw, bat = s - BALL_R, T[f]
    rule(worst > -0.004, 'racket outside the body', f'nearest {100 * worst:.1f} cm at t={at:.2f} (skin, {len(pts)} points x {N // 3} frames)' if worst < 9 else 'never nearer than 10 cm')
    rule(bw > 0, 'ball outside the body', f'nearest {100 * bw:.1f} cm at t={bat:.2f}')
    # ---- the one ball against this racket, 480 times a second
    ts = TB
    f = ts * FPS
    I = np.minimum(f.astype(int), N - 2)
    u = (f - I)[:, None]
    lin = lambda a: a[I] * (1 - u) + a[I + 1] * u
    c, aa, na = lin(C), unit(lin(ax)), unit(lin(nn))
    d = B - c
    h = (d * na).sum(-1)
    across = np.linalg.norm(d - h[:, None] * na, axis=1)
    m = (across < 0.125) & (ts > tD + 0.05)
    gap = np.abs(h[m]) - HALF_T - BALL_R
    side = np.sign(h[m])
    jump = (np.diff(side) != 0) & (np.diff(np.nonzero(m)[0]) == 1)
    rule((gap.min() if m.any() else 1) > -0.004 and not jump.any(), 'ball never through the racket', f'deepest {1000 * min(0, gap.min()):.1f} mm (limit 4), face crossed {int(jump.sum())} times' if m.any() else 'ball never in front of this racket')
    for k, o in OWNER.items():
        if o == pid:
            t0, bp = HITS[k]
            j = int(round(t0 * FPS))
            d = bp - C[j]
            off, inp = abs(d @ nn[j]), np.linalg.norm(d - (d @ nn[j]) * nn[j])
            vr = np.linalg.norm(C[j + 1] - C[j - 1]) * FPS / 2
            rule(abs(off - HALF_T - BALL_R) < 0.003 and inp < 0.06, f'contact {k}', f'face to ball {1000 * (off - HALF_T - BALL_R):+.1f} mm (limit 3), {100 * inp:.1f} cm from the centre of the face, racket at {vr:.1f} m/s')
    # ---- walls and net
    al = np.concatenate([Hd, C[:, None], (C + 0.133 * ax)[:, None]], 1)
    side_ok = al[..., 1].max() < NET_Y - 0.10 if pid[0] == 'S' else al[..., 1].min() > NET_Y + 0.10
    rule(np.abs(al[..., 0]).max() < W / 2 - 0.03 and al[..., 1].min() > 0.03 and al[..., 1].max() < L - 0.03 and side_ok, 'inside his court', f'x {al[..., 0].min():.2f}..{al[..., 0].max():.2f}, y {al[..., 1].min():.2f}..{al[..., 1].max():.2f}')
    return R, J['hips'][:, :2]


def rally():
    R = []
    rule = lambda ok, name, text: R.append((bool(ok), name, text))
    ts, ps = HITS['serve']
    before = [e for e in EV if e['k'] == 'bounce' and e['t'] < ts]
    after = [e for e in EV if e['t'] > ts and e['k'] in ('bounce', 'wall', 'net')]
    rule(len(before) == 1, 'serve: ball bounced once before the strike', f"{len(before)} bounce at t={before[0]['t']:.2f}")
    sk = Skeleton('S1')
    waist = 0.62 * sk.sc * 2.1
    rule(ps[2] < waist, 'serve: contact at or below the waist', f'{ps[2]:.2f} m, waist {waist:.2f} m')
    ft = np.asarray(A.players['S1'].feet, float)[int(ts * FPS)]
    rule(ft[:, 1].max() + 0.10 < SL_NEAR and ps[0] > 0, 'serve: feet behind the service line, right side', f'front foot y={ft[:, 1].max() + 0.10:.2f}, line {SL_NEAR:.2f}, contact x={ps[0]:.2f}')
    b = after[0]
    rule(b['k'] == 'bounce' and -W / 2 < b['p'][0] < 0 and NET_Y < b['p'][1] < SL_FAR, 'serve: diagonal, into the right box', f"bounce at x={b['p'][0]:.2f}, y={b['p'][1]:.2f}")
    b = after[1]
    rule(b['k'] == 'wall' and side_wall(b['p'][1], b['p'][2]) == 'glass', 'serve: then the side GLASS, not the mesh', f"x={b['p'][0]:.2f}, y={b['p'][1]:.2f}, z={b['p'][2]:.2f}")
    marks = sorted([(HITS[k][0], k) for k in HITS])
    for (t0, a), (t1, z) in zip(marks[:-1], marks[1:]):
        t = np.arange(t0, t1, 1 / BF)
        p = ball(t)
        k = np.where(np.diff(np.sign(p[:, 1] - NET_Y)))[0]
        q = p[k[0]]
        rule(len(k) == 1 and q[2] - BALL_R > net_h(q[0]) + 0.05, f'{a}: over the net once', f'{100 * (q[2] - BALL_R - net_h(q[0])):.0f} cm above it')
        nb = [e for e in EV if t0 < e['t'] < t1 and e['k'] == 'bounce']
        rule(len(nb) <= 1, f'{a}: at most one bounce before {z}', f'{len(nb)}')
    # free flight: only gravity and air
    free = np.ones(len(TB), bool)
    for t in [e['t'] for e in EV] + [h[0] for h in HITS.values()]:
        free &= np.abs(TB - t) > 3.1 / BF
    end = max(e['t'] for e in EV)
    m = free[1:-1] & (TB[1:-1] > tD + 0.02) & (TB[1:-1] < end - 0.02)
    v = (B[2:] - B[:-2]) * BF / 2
    # file is rounded to 0.1 mm: acceleration over 1/40 s
    s = BF // 40
    ac = (B[2 * s:] - 2 * B[s:-s] + B[:-2 * s]) * (BF / s) ** 2
    ok = np.array([free[i:i + 2 * s + 1].all() for i in range(len(ac))]) & (TB[s:-s] > tD + 0.03) & (TB[s:-s] < end - 0.03)
    res = np.linalg.norm(ac[ok] - [0, 0, -9.81], axis=1)
    sp = np.linalg.norm(v[s - 1:s - 1 + len(ac)][ok], axis=1)
    rule((res < 0.35 + 0.022 * sp ** 2 + 0.25 * sp).all(), 'ball: only gravity, drag and spin between contacts', f'rest acceleration up to {res.max():.1f} m/s2 at speeds up to {sp.max():.1f} m/s')
    st = np.linalg.norm(np.diff(B, axis=0), axis=1)
    rule(st.max() * BF < 40, 'ball: one continuous path', f'largest step {1000 * st.max():.0f} mm in 1/480 s ({st.max() * BF:.1f} m/s), {len(B)} samples')
    k = TB > tD + 0.02
    rule(B[k, 2].min() > BALL_R - 0.002, 'ball: never under the turf', f'lowest centre {1000 * B[k, 2].min():.1f} mm, radius {1000 * BALL_R:.1f}')
    inside = (np.abs(B[:, 0]).max() < W / 2 - BALL_R + 0.002) and B[:, 1].min() > 0 and B[:, 1].max() < L - BALL_R + 0.002
    rule(inside, 'ball: never through the glass', f'|x| up to {np.abs(B[:, 0]).max():.3f} (glass 5 - radius = {W / 2 - BALL_R:.3f}), y up to {B[:, 1].max():.2f}')
    cr = np.where(np.diff(np.sign(B[:, 1] - NET_Y)))[0]
    bad = [TB[c] for c in cr if B[c, 2] - BALL_R < net_h(B[c, 0])]
    rule(not bad, 'ball: never through the net', f'{len(cr)} crossings, all above the tape' if not bad else f'through at {bad}')
    for e in EV:
        if e['k'] in ('bounce', 'wall'):
            q = ball(np.array([e['t']]))[0]
            d = np.linalg.norm(q - np.array(e['p']))
            gap = q[2] - BALL_R if e['k'] == 'bounce' else W / 2 - abs(q[0]) - BALL_R
            rule(d < 0.02 and abs(gap) < 0.004, f"event {e['k']} t={e['t']:.3f}", f'ball {1000 * gap:.1f} mm from the surface')
    return R


if __name__ == '__main__':
    ids = list(A.players)
    with ProcessPoolExecutor(4) as ex:
        res = dict(zip(ids, ex.map(player, ids)))
    R = rally() + [x for i in ids for x in res[i][0]]
    for a, b in (('S1', 'S2'), ('R1', 'R2')):
        d = np.linalg.norm(res[a][1] - res[b][1], axis=1)
        R.append((d.min() > 0.75, f'{a}-{b} apart', f'{d.min():.2f} m at t={T[d.argmin()]:.2f}'))
    for a, b in (('S1', 'S2'), ('R1', 'R2'), ('S2', 'R2')):       # team mates must not be copies of each other
        va, vb = (np.gradient(res[i][1], axis=0).ravel() for i in (a, b))
        c = float(np.corrcoef(va, vb)[0, 1])
        R.append((abs(c) < 0.80, f'{a}/{b} not synchronised', f'correlation of their movement {c:.2f}'))
    for ok, n, t in R:
        print('PASS' if ok else 'FAIL', n + ':', t)
    bad = sum(not r[0] for r in R)
    print(f'{len(R) - bad} of {len(R)} rules pass')
    if '--json' in args:
        json.dump([{'ok': bool(o), 'rule': n, 'text': t} for o, n, t in R], open(args[args.index('--json') + 1], 'w'), indent=1)
    sys.exit(bad > 0)
