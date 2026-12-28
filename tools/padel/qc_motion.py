"""E2A Padel Studio: numeric judge of a play module (default play001). Prints one line per rule; exit code 1 when a hard rule fails.
Rules: ball (serve legal, net clearance, contacts), paddle on the ball at the contact frame, planted feet do not slide, limbs reach, joints turn at
human speed, nobody goes through a wall, the net, a paddle or another player."""
import importlib
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import body as BD  # noqa: E402
from court import BALL_R, L, NET_Y, SL_FAR, SL_NEAR, W, net_h  # noqa: E402

M = importlib.import_module(sys.argv[1] if len(sys.argv) > 1 else 'play001')
B = M.build()
T, FPS, bad = M.T, BD.FPS, 0


def rule(ok, name, text, hard=True):
    global bad
    bad += (not ok) and hard
    print(('PASS' if ok else ('FAIL' if hard else 'warn')), name + ':', text)


ev, H = M.EVENTS, M.HITS
ts, ps = H['serve']
b = {x.pid: x for x in B}
i = M.frame(ts)
S = b['S1']
waist = S.H[i, BD.IX['hips'], 2]
first = [e for e in ev if e['t'] > ts][0]
rule(ps[2] <= 1.08 * S.sc * 1.0, 'serve height', f'contact {ps[2]:.2f} m, hips {waist:.2f} m, standing waist {1.27*S.sc:.2f} m')
own = [e for e in ev if e['k'] == 'bounce' and e['t'] < ts]
rule(len(own) == 1, 'serve bounce', f'{len(own)} bounce before the strike')
toes = max(S.joints()[k][i, 1] for k in ('toeL', 'toeR'))
rule(toes + 0.10 < SL_NEAR, 'serve feet', f'front toe at y={toes:.2f}, service line {SL_NEAR:.2f}')
rule(first['k'] == 'bounce' and -W / 2 < first['p'][0] < 0 and NET_Y < first['p'][1] < SL_FAR, 'serve box', f"first contact {first['k']} at {np.round(first['p'], 2)}")
nxt = [e for e in ev if e['t'] > first['t']][0]
rule(nxt['surf'] == 'glass', 'serve wall', f"then {nxt['surf']} at {np.round(nxt['p'], 2)}")
for a, z in (('serve', 'return'), ('return', 'volley'), ('volley', 'error')):
    m = (T >= H[a][0]) & (T <= H[z][0])
    P = M.POS[m]
    k = np.where(np.diff(np.sign(P[:, 1] - NET_Y)))[0][0]
    u = (NET_Y - P[k, 1]) / (P[k + 1, 1] - P[k, 1])
    q = P[k] + (P[k + 1] - P[k]) * u
    v = np.linalg.norm(np.diff(P, axis=0), axis=1) * FPS
    rule(q[2] - BALL_R > net_h(q[0]) + 0.05, f'{a} over the net', f'{q[2]-BALL_R-net_h(q[0]):.2f} m above it, speed {v.max():.1f} -> {v.min():.1f} m/s')

who = {'serve': 'S1', 'return': 'R1', 'volley': 'S1', 'error': 'R2'}
for k, pid in who.items():
    p, (t, c) = b[pid], H[k]
    C, A, N, g = p.paddle_world()
    j = M.frame(t)
    d = c - C[j]
    off, inp = abs(d @ N[j]), np.linalg.norm(d - (d @ N[j]) * N[j])
    want = BALL_R + BD.PADDLE_HALF_T
    rule(abs(off - want) < 0.012 and inp < 0.05, f'contact {k}', f'face distance {off*100:.1f} cm (want {want*100:.1f}), off centre {inp*100:.1f} cm')
    v = np.linalg.norm(C[j + 1] - C[j - 1]) * FPS / 2
    print(f'       paddle speed at contact {v:.1f} m/s, max {np.max(np.linalg.norm(np.diff(C[max(0,j-30):j+20],axis=0),axis=1))*FPS:.1f}')

for p in B:
    J = p.joints()
    n = p.n
    # feet: the ball of a planted foot does not move
    slip = 0
    for s in 'LR':
        sup = p.support[s] > 0.9
        v = np.linalg.norm(np.diff(J['toe' + s][:, :2], axis=0), axis=1) * FPS
        slip = max(slip, v[sup[1:] & sup[:-1]].max())
    rule(slip < 0.05, f'{p.pid} feet', f'planted toe speed max {slip*100:.1f} cm/s')
    rule(max(np.mean(p.leg_over['L']), np.mean(p.leg_over['R'])) < 0.01, f'{p.pid} legs reach', f"overstretched frames L {p.leg_over['L'].sum()} R {p.leg_over['R'].sum()}, pelvis lowered by {getattr(p,'pel_drop',np.zeros(1)).max()*100:.1f} cm")
    for s in 'RL':
        e = p.reach_err[s]
        rule(e.max() < 0.02, f'{p.pid} arm {s} reach', f'max {e.max()*100:.1f} cm at t={T[e.argmax()]:.2f}, frames > 2 cm: {(e>0.02).sum()}', hard=s == 'R')
    # wrist: angle between forearm and hand, twist
    hd = BD.unit(J['palmR'] - J['wrR'])
    fo = BD.unit(J['wrR'] - J['elR'])
    ang = np.degrees(np.arccos(np.clip((hd * fo).sum(-1), -1, 1)))
    tw = np.degrees(np.abs(p.wrist_twist['R']) / 0.4)
    rule(np.percentile(ang, 99) < 75, f'{p.pid} wrist', f'bend max {ang.max():.0f} deg at t={T[ang.argmax()]:.2f}, forearm twist max {tw.max():.0f} deg at t={T[tw.argmax()]:.2f}', hard=False)
    # arms through the own trunk (skin to skin, the cloth gives way about 2 cm)
    for s in 'RL':
        g = p.arm_gap(p.H, s, J['el' + s], J['wr' + s])
        rule(g.min() > -0.06, f'{p.pid} arm {s} outside the trunk', f'{g.min()*100:.1f} cm at t={T[g.argmin()]:.2f}, frames under -2 cm: {(g<-0.02).sum()}')
    # no bone turns over from one frame to the next
    w = np.degrees(2 * np.arccos(np.abs((p.q[1:] * p.q[:-1]).sum(-1)).clip(0, 1)))
    i, k = np.unravel_index(w.argmax(), w.shape)
    fast = {BD.BONES[j]: f'{w[:, j].max():.0f}@{T[w[:, j].argmax()]:.2f}' for j in range(w.shape[1]) if w[:, j].max() > 15}
    rule(w.max() < 26, f'{p.pid} bones', f'fastest {BD.BONES[k]} {w.max():.0f} deg per frame at t={T[i]:.2f}; over 15: {fast}')
    # speeds
    sp = {k: np.linalg.norm(np.diff(J[k], axis=0), axis=1) * FPS for k in ('pelvis', 'head', 'wrR', 'wrL', 'elR', 'elL', 'knL', 'knR')}
    rule(sp['pelvis'].max() < 5.0 and sp['head'].max() < 6.0, f'{p.pid} speed', 'm/s ' + ' '.join(f'{k} {v.max():.1f}@{T[v.argmax()]:.2f}' for k, v in sp.items()))
    ac = np.linalg.norm(np.diff(J['pelvis'][:, :2], n=2, axis=0), axis=1) * FPS ** 2
    rule(ac.max() < 22, f'{p.pid} pelvis acceleration', f'{ac.max():.1f} m/s2 at t={T[ac.argmax()]:.2f}', hard=False)
    # yaw speed
    yv = np.degrees(np.abs(np.diff(p.yaw))) * FPS
    rule(yv.max() < 420, f'{p.pid} turn', f'{yv.max():.0f} deg/s at t={T[yv.argmax()]:.2f}')
    # walls and net
    C, A, N, g = p.paddle_world()
    tip = C + A * 0.13
    allp = np.concatenate([J[k][None] for k in J] + [C[None], tip[None]])
    x, y = allp[..., 0], allp[..., 1]
    rule(np.abs(x).max() < W / 2 - 0.03 and y.min() > 0.03 and y.max() < L - 0.03, f'{p.pid} inside', f'x {x.min():.2f}..{x.max():.2f} y {y.min():.2f}..{y.max():.2f}')
    # paddle through the own body: distance of the paddle face centre to the trunk segment and to the head
    a, z = J['pelvis'], J['chest']
    ab = z - a
    u = np.clip(((C - a) * ab).sum(-1) / (ab * ab).sum(-1), 0, 1.35)
    d = np.linalg.norm(C - (a + ab * u[:, None]), axis=-1)
    dh = np.linalg.norm(C - (J['head'] + [0, 0, 0.1]), axis=-1)
    rule(d.min() > 0.24 and dh.min() > 0.24, f'{p.pid} paddle clear', f'trunk {d.min():.2f} m at t={T[d.argmin()]:.2f}, head {dh.min():.2f} m at t={T[dh.argmin()]:.2f}', hard=False)
for i1, i2 in ((0, 1), (2, 3)):
    d = np.linalg.norm(B[i1].pel[:, :2] - B[i2].pel[:, :2], axis=-1)
    rule(d.min() > 0.75, f'{B[i1].pid}-{B[i2].pid} distance', f'{d.min():.2f} m at t={T[d.argmin()]:.2f}')
print('hard failures:', bad)
sys.exit(bad > 0)
