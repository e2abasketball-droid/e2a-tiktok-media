#!/usr/bin/env python3
"""Lab shotarc: OFFLINE rebound bake for a MISSED jump shot -> keyed ball positions in a NEW play id.

The engine's analytic miss (play.ts missPos) always kicks the ball out the same way (1.3 m/s back, 1.9 m/s side, 2.1 m/s up)
whatever the shot. This tool takes the play's own ring contact (missHitOf) and the flight's arrival velocity (legacy arc, or
the opt-in gravity arc when the play has shotArc 'gravity'), simulates the free ball against FIBA ring / board / floor, and
writes the path into the shot event as `missPath` = [[dt, x, y, z], ...] (dt from t1, 120 Hz), which play.ts samples
instead of missPos (opt-in field; plays without it are unchanged). The bake stops at the next ball event (or the play end).

Physics model "analytic" (default, no dependency, reviewed): ball r 0.121 m / 0.62 kg, g 9.81, quadratic drag Cd 0.47;
ring = torus (tube centre radius 0.234 m, rod r 0.009 m), board = 1.80 x 1.05 m box (front face y 1.2, bottom 2.90 m),
floor z = 0; impulse contacts with restitution e (floor 0.82, rim 0.60, board 0.65) and Coulomb friction capped at the
sphere's rolling limit (tangential loss <= 2/7 |v_t|; spin is not tracked); rolling resistance 0.15 m/s^2 on the floor.
Same geometry and coefficients as tools/lab/research9/ball_physics_bench.mjs. Not modelled: players, net, stanchion, spin.
Model "rapier": the same scene in Rapier (tools/lab/shotarc/rapier_sim.mjs, needs --rapier-modules of a throwaway install;
never a repo dependency). --compare runs both and reports the difference.

  python3 -I tools/lab/shotarc/rebound_bake.py --play zone32d-c-shot-boxout --new-id zone32d-c-shot-boxout-rbake \
      [--gravity] [--model analytic|rapier] [--compare --rapier-modules /tmp/x/node_modules] [--report out.json]
Exit 2 if the simulated ball goes IN (the miss would become a make) or no missed shot exists.
"""
import argparse
import json
import math
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TEMPLATE = os.path.join(ROOT, 'template')
PLAYS = os.path.join(TEMPLATE, 'tactical', 'plays')

C = {'HOOP': [0.0, 1.575, 3.05], 'RING_R': 0.234, 'TUBE': 0.009, 'BOARD_Y': 1.2, 'BOARD_T': 0.03, 'BALL_R': 0.121, 'BALL_M': 0.62,
     'E': {'floor': 0.82, 'rim': 0.60, 'board': 0.65}, 'MU': {'floor': 0.6, 'rim': 0.4, 'board': 0.35}, 'G': 9.81, 'RHO': 1.2,
     'CD': 0.47, 'ROLL': 0.15}
BOARD_BOX = ((-0.9, 0.9), (C['BOARD_Y'] - C['BOARD_T'], C['BOARD_Y']), (2.9, 3.95))


def sub(a, b): return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def norm(a): return math.sqrt(dot(a, a))


def contact(p, v, q, rad, e, mu):
    """sphere centre p (velocity v) against closest surface point q; contact if |p-q| < rad. Returns (p, v, hit?)"""
    d = sub(p, q)
    dist = norm(d)
    if dist >= rad or dist < 1e-12:
        return p, v, False
    n = [c / dist for c in d]
    p = [q[i] + n[i] * rad for i in range(3)]  # push out
    vn = dot(v, n)
    if vn >= 0:
        return p, v, False
    v = [v[i] - (1 + e) * vn * n[i] for i in range(3)]
    vt = [v[i] - dot(v, n) * n[i] for i in range(3)]
    st = norm(vt)
    if st > 1e-9:
        dv = min(mu * (1 + e) * abs(vn), 2.0 / 7.0 * st)  # Coulomb, capped at the rolling limit (spin not tracked)
        v = [v[i] - vt[i] / st * dv for i in range(3)]
    return p, v, True


def simulate(p0, v0, T, hz=120, sub_hz=2400):
    R, H, RR, TB = C['BALL_R'], C['HOOP'], C['RING_R'], C['TUBE']
    k_drag = 0.5 * C['RHO'] * C['CD'] * math.pi * R * R / C['BALL_M']
    dt = 1.0 / sub_hz
    every = sub_hz // hz
    p, v = list(p0), list(v0)
    out, events, made = [], [], False
    n = int(round(T * sub_hz))
    for i in range(n + 1):
        t = i * dt
        if i % every == 0:
            out.append([round(t, 6), p[0], p[1], p[2]])
        if i == n:
            break
        s = norm(v)
        v = [v[0] - k_drag * s * v[0] * dt, v[1] - k_drag * s * v[1] * dt, v[2] - (C['G'] + k_drag * s * v[2]) * dt]
        on_floor = p[2] <= R + 1e-4 and abs(v[2]) < 0.05
        if on_floor:
            v[2] = 0.0
            sh = math.hypot(v[0], v[1])
            if sh > 1e-9:
                f = max(0.0, sh - C['ROLL'] * dt) / sh
                v[0] *= f
                v[1] *= f
        pz_prev = p[2]
        p = [p[j] + v[j] * dt for j in range(3)]
        # made detection: centre crosses the ring plane downward well inside the ring
        rho = math.hypot(p[0] - H[0], p[1] - H[1])
        if pz_prev >= H[2] > p[2] and rho < RR - TB - 0.03:
            made = True
        # floor
        if p[2] < R:
            p, v, h = contact(p, v, [p[0], p[1], 0.0], R, C['E']['floor'], C['MU']['floor'])
            if h and abs(v[2]) > 0.2:
                events.append(('floor', round(t, 4), [round(c, 3) for c in p]))
        # board (closest point on the box)
        q = [min(max(p[j], BOARD_BOX[j][0]), BOARD_BOX[j][1]) for j in range(3)]
        p, v, h = contact(p, v, q, R, C['E']['board'], C['MU']['board'])
        if h:
            events.append(('board', round(t, 4), [round(c, 3) for c in p]))
        # ring (torus)
        dx, dy = p[0] - H[0], p[1] - H[1]
        rho = math.hypot(dx, dy)
        if rho < 1e-9:  # on the axis: every tube point is equidistant; pick +x (the old 1e-9 fallback put q at the centre)
            dx, dy, rho = 1.0, 0.0, 1.0
        q = [H[0] + dx / rho * RR, H[1] + dy / rho * RR, H[2]]
        p, v, h = contact(p, v, q, R + TB, C['E']['rim'], C['MU']['rim'])
        if h:
            events.append(('rim', round(t, 4), [round(c, 3) for c in p]))
    return out, events, made


def node(args, stdin=None):
    r = subprocess.run(['node', '--experimental-strip-types', *args], cwd=TEMPLATE, input=stdin, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f'node failed: {r.stderr[-800:]}')
    return r.stdout


def rapier(p0, v0, T, modules, hz=120):
    inp = json.dumps({'p0': p0, 'v0': v0, 'T': T, 'hz': hz, 'const': C})
    out = node([os.path.join(HERE, 'rapier_sim.mjs'), '--modules', modules], inp)
    return json.loads(out)


def summary(keys, events=None):
    """first floor contact, highest point after the first 0.05 s, end point"""
    R = C['BALL_R']
    first_floor = next(([k[0], round(k[1], 3), round(k[2], 3)] for k in keys if k[3] <= R + 0.005), None)
    top = max(keys[6:], key=lambda k: k[3]) if len(keys) > 6 else keys[-1]
    hoop = C['HOOP']
    s = {'first_floor_contact': first_floor,
         'first_floor_dist_from_hoop_m': round(math.hypot(first_floor[1] - hoop[0], first_floor[2] - hoop[1]), 2) if first_floor else None,
         'max_height_after_contact': round(top[3], 3), 'end': [round(c, 3) for c in keys[-1][1:]]}
    if events is not None:
        s['contacts'] = [e[0] + '@' + str(e[1]) for e in events[:12]]
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--play', required=True)
    ap.add_argument('--new-id', required=True)
    ap.add_argument('--gravity', action='store_true', help="also set play.shotArc = 'gravity' (arrival velocity of the true arc)")
    ap.add_argument('--model', choices=['analytic', 'rapier'], default='analytic')
    ap.add_argument('--compare', action='store_true')
    ap.add_argument('--rapier-modules', default='')
    ap.add_argument('--hz', type=int, default=120)
    ap.add_argument('--report')
    ap.add_argument('--force', action='store_true', help='overwrite --new-id if it exists (never an existing library id you did not create)')
    a = ap.parse_args()
    src = a.play if a.play.endswith('.json') else os.path.join(PLAYS, a.play + '.json')
    play = json.load(open(src))
    dst = os.path.join(PLAYS, a.new_id + '.json')
    if os.path.exists(dst) and not a.force:
        raise SystemExit(f'{dst} exists: new ids only (use --force only for your own bake id)')
    play['id'] = a.new_id
    if a.gravity:
        play['shotArc'] = 'gravity'
    with tempfile.TemporaryDirectory() as td:
        tmp = os.path.join(td, 'p.json')
        json.dump(play, open(tmp, 'w'))
        r = subprocess.run(['node', '--experimental-strip-types', os.path.join(HERE, 'bake_state.mts'), tmp], cwd=TEMPLATE, capture_output=True, text=True)
        if r.returncode:
            print(r.stderr.strip().splitlines()[-1] if r.stderr.strip() else 'bake_state failed')
            return 2
        st = json.loads(r.stdout)
    if st['hasReb']:
        print('note: the play has a reb event; the bake only covers the free ball until the next event', file=sys.stderr)
    T = round(st['until'] - st['t1'], 6)
    p0, v0 = st['hit'], st['vIn']
    keys_a, events, made = simulate(p0, v0, T, a.hz)
    rep = {'source': os.path.basename(src)[:-5], 'new_id': a.new_id, 'gravity': a.gravity, 't1': st['t1'], 'until': st['until'],
           'hit': [round(c, 4) for c in p0], 'v_in': [round(c, 3) for c in v0], 'analytic': summary(keys_a, events), 'made_in_sim': made}
    keys = keys_a
    if a.model == 'rapier' or a.compare:
        if not a.rapier_modules or not os.path.isdir(a.rapier_modules):
            raise SystemExit('--rapier-modules <dir>/node_modules with @dimforge/rapier3d-compat is required for rapier / --compare')
        keys_r = rapier(p0, v0, T, a.rapier_modules, a.hz)
        rep['rapier'] = summary(keys_r)
        nn = min(len(keys_a), len(keys_r))
        dev = [math.dist(keys_a[i][1:], keys_r[i][1:]) for i in range(nn)]
        w08 = [d for i, d in enumerate(dev) if keys_a[i][0] <= 0.8]
        rep['analytic_vs_rapier'] = {'rms_first_0.8s_m': round(math.sqrt(sum(d * d for d in w08) / len(w08)), 3),
                                     'max_first_0.8s_m': round(max(w08), 3), 'max_all_m': round(max(dev), 3)}
        if a.model == 'rapier':
            keys = keys_r
    if made:
        print(json.dumps(rep, indent=1))
        print('REFUSED: the simulated ball goes in; this miss cannot be baked as a miss (change hit/hitLat)', file=sys.stderr)
        return 2
    keys[0] = [0.0, *p0]  # exact continuity with the flight's end
    e = play['ball'][st['shotIndex']]
    e['missPath'] = [[round(k[0], 5), round(k[1], 5), round(k[2], 5), round(k[3], 5)] for k in keys]
    play['title'] = play.get('title', '') + f" (Lab shotarc rebound bake, {a.model}{', gravity arc' if a.gravity else ''})"
    play.setdefault('notes', []).append(
        f"2026-12-21 Lab shotarc: copy of {rep['source']} with an OFFLINE rebound bake ({a.model} model, tools/lab/shotarc/rebound_bake.py) "
        f"in the missed shot's missPath{' and play.shotArc = gravity' if a.gravity else ''}. Players and timing unchanged. Not for production without owner review.")
    rep['model_used'] = a.model
    rep['keys'] = len(keys)
    json.dump(play, open(dst, 'w'), indent=1)
    rep['written'] = os.path.relpath(dst, ROOT)
    if a.report:
        json.dump(rep, open(a.report, 'w'), indent=1)
    print(json.dumps(rep, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
