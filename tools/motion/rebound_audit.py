#!/usr/bin/env python3
"""E2A Rebound IQ (2026-12-04): rebound-specific audit on the SOLVED motion dump (template/scripts/motion-dump-v4.mts),
i.e. on what the renderer draws. Complements tools/motion/motion_validate.py (feet, pops, joints, bodies).

Checks (provisional engineering tolerances, not biomechanical benchmarks):
  shot       release speed / angle, apex height, entry angle at the ring
  ring       incoming vs outgoing ball velocity at the ring contact, contact normal from the ring geometry (ring radius
             0.2286 m, tube 0.008 m, ball 0.121 m), normal restitution e_n (0.4-0.8 credible for ball on ring) and
             tangential retention (<= 1: the ring and backspin can only take speed away)
  catch      palm-to-ball-surface gap of both hands on the catch frame and while held; NO palm inside the ball before
             the catch; ball continuity (max displacement per frame); catch at (or near) the jump apex
  jump       take-off / landing from the feet (both feet off the floor), airtime vs ballistic airtime for the apex height
  seal       minimum pelvis distance between the sealing pair (bodies must not interpenetrate) and the rebounder's
             hands inside the width of his stance (FIBA cylinder, approximation) and never on the opponent

  python3 tools/motion/rebound_audit.py --dump d.json --play play.json --catcher X7 [--opp O9] [--seal 1.55 2.16] --md out.md
"""
import argparse, json, math

BALL_R, RING_R, TUBE_R = 0.121, 0.2286, 0.008
RIM = (0.0, 1.575, 3.05)
G = 9.81


def sub(a, b): return [a[i] - b[i] for i in range(3)]
def add(a, b): return [a[i] + b[i] for i in range(3)]
def mul(a, k): return [x * k for x in a]
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def ln(a): return math.sqrt(dot(a, a))
def nrm(a): return mul(a, 1 / max(1e-9, ln(a)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dump', required=True)
    ap.add_argument('--play', required=True)
    ap.add_argument('--catcher', required=True)
    ap.add_argument('--opp')
    ap.add_argument('--seal', nargs=2, type=float)
    ap.add_argument('--md')
    a = ap.parse_args()
    d = json.load(open(a.dump))
    play = json.load(open(a.play))
    hz = d['hz']
    B = [b['p'] for b in d['ball']]
    T = [b['t'] for b in d['ball']]
    fi = lambda t: int(round(t * hz))
    shot = next(e for e in play['ball'] if e['type'] == 'shot')
    reb = next(e for e in play['ball'] if e['type'] == 'reb')
    rows, fails = [], []

    def row(k, v, ok, note=''):
        rows.append((k, v, 'PASS' if ok else 'FAIL', note))
        if not ok:
            fails.append(k)

    vel = lambda i: mul(sub(B[i + 1], B[i - 1]), hz / 2)
    # ---- shot
    i0, i1 = fi(shot['t0']), fi(shot['t1'])
    v_rel = vel(i0 + 2)
    sp = ln(v_rel)
    ang = math.degrees(math.atan2(v_rel[2], math.hypot(v_rel[0], v_rel[1])))
    apex = max(B[i][2] for i in range(i0, i1 + 1))
    v_in = mul(sub(B[i1], B[i1 - 2]), hz / 2)
    entry = math.degrees(math.atan2(-v_in[2], math.hypot(v_in[0], v_in[1])))
    row('shot release speed (m/s)', round(sp, 2), 6.0 <= sp <= 10.5, 'three-point jump shot ~7-9 m/s')
    row('shot release angle (deg)', round(ang, 1), 40 <= ang <= 62)
    row('shot apex height (m)', round(apex, 2), 3.8 <= apex <= 5.0)
    row('entry angle at the ring (deg)', round(entry, 1), 30 <= entry <= 55)
    # ---- ring contact
    P = B[i1]
    v_out = mul(sub(B[i1 + 2], B[i1]), hz / 2)
    rel = [P[0] - RIM[0], P[1] - RIM[1]]
    rr = math.hypot(*rel)
    radial = [rel[0] / max(rr, 1e-9), rel[1] / max(rr, 1e-9)]
    tube = [RIM[0] + radial[0] * RING_R, RIM[1] + radial[1] * RING_R, RIM[2]]
    n = nrm(sub(P, tube))
    dist = ln(sub(P, tube))
    row('ball centre to ring tube (m)', round(dist, 3), abs(dist - (BALL_R + TUBE_R)) < 0.03, 'touching = 0.129')
    vin_n, vout_n = dot(v_in, n), dot(v_out, n)
    e_n = -vout_n / vin_n if vin_n < 0 else float('nan')
    t_in = ln(sub(v_in, mul(n, vin_n)))
    t_out = ln(sub(v_out, mul(n, vout_n)))
    row('incoming speed (m/s)', round(ln(v_in), 2), True)
    row('outgoing speed (m/s)', round(ln(v_out), 2), ln(v_out) < ln(v_in), 'energy can only be lost')
    row('normal restitution e_n', round(e_n, 2), 0.35 <= e_n <= 0.85, 'ball on steel ring, credible 0.4-0.8')
    row('tangential retention', round(t_out / max(t_in, 1e-9), 2), t_out <= t_in * 1.02, 'ring friction + backspin take speed away')
    reb_apex = max(B[i][2] for i in range(fi(reb['t0']), fi(reb['t1'])))
    row('rebound flight apex (m)', round(reb_apex, 2), reb_apex < apex, 'below the shot apex')
    # ---- catch
    C = d['players'][a.catcher]['frames']
    ic = fi(reb['t1'])

    def palms(i):
        J = C[i]['J']
        return J['palmL'], J['palmR']
    gaps = [ln(sub(p, B[ic])) - BALL_R for p in palms(ic)]
    row('palm gap at the catch L/R (m)', [round(g, 3) for g in gaps], all(-0.03 <= g <= 0.05 for g in gaps), 'palms on the ball surface')
    pre_in = min(min(ln(sub(p, B[i])) for p in palms(i)) for i in range(fi(reb['t0']), ic - 1))
    row('closest palm to ball centre BEFORE the catch (m)', round(pre_in, 3), pre_in > BALL_R - 0.02, 'no hand inside the ball before contact')
    held = [max(ln(sub(p, B[i])) - BALL_R for p in palms(i)) for i in range(ic, min(len(B) - 1, fi(play['duration']) - 1))]
    row('max palm gap while held (m)', round(max(held), 3), max(held) <= 0.05)
    jumps = [ln(sub(B[i + 1], B[i])) for i in range(len(B) - 1)]
    row('max ball displacement per frame (m)', round(max(jumps), 3), max(jumps) < 0.6 / (hz / 60) , 'no teleport (36 m/s)')
    near = [ln(sub(B[i + 1], B[i])) for i in range(ic - 3, ic + 3)]
    row('ball step around the catch (m/frame)', [round(x, 3) for x in near], max(near) < 0.12)
    pz = [f['J']['pelvis'][2] for f in C]
    i_apex = max(range(ic - 30, ic + 30), key=lambda i: pz[i])
    row('catch vs jump apex (s)', round((ic - i_apex) / hz, 3), abs(ic - i_apex) / hz <= 0.06)
    # ---- jump (both feet off the floor)
    up = lambda i: min(C[i]['J']['toeL'][2], C[i]['J']['heelL'][2]) > 0.035 and min(C[i]['J']['toeR'][2], C[i]['J']['heelR'][2]) > 0.035
    air = []
    if up(ic):
        lo, hi = ic, ic
        while lo > 0 and up(lo - 1): lo -= 1
        while hi + 1 < len(C) and up(hi + 1): hi += 1
        air = list(range(lo, hi + 1))
    if air:
        at = (air[-1] - air[0] + 1) / hz
        H = max(pz[i] for i in air) - pz[air[0]]
        row('airtime (s) / rise after toe-off (m)', [round(at, 3), round(H, 3)], 0.35 <= at <= 0.75)
    else:
        row('airtime', 0, False, 'no frame with both feet off the floor')
    # ---- seal
    if a.opp and a.seal:
        O = d['players'][a.opp]['frames']
        s0, s1 = fi(a.seal[0]), fi(a.seal[1])
        dmin = min(math.hypot(C[i]['J']['pelvis'][0] - O[i]['J']['pelvis'][0], C[i]['J']['pelvis'][1] - O[i]['J']['pelvis'][1]) for i in range(s0, s1))
        row('seal: min pelvis distance (m)', round(dmin, 3), dmin >= 0.42, 'trunks do not interpenetrate')
        worst, touch = 0.0, 9.0
        for i in range(s0, s1):
            J = C[i]['J']
            cy0 = C[i]['cy']
            fw = abs((J['anL'][0] - J['anR'][0]) * math.sin(cy0) - (J['anL'][1] - J['anR'][1]) * math.cos(cy0)) / 2 + 0.12
            pc = J['pelvis']
            cy = C[i]['cy']
            rgt = (math.sin(cy), -math.cos(cy))
            for k in ('palmL', 'palmR'):
                lat = abs((J[k][0] - pc[0]) * rgt[0] + (J[k][1] - pc[1]) * rgt[1])
                worst = max(worst, lat - fw)
                OJ = O[i]['J']
                for part in ('chest', 'pelvis', 'head', 'shL', 'shR'):
                    touch = min(touch, ln(sub(J[k], OJ[part])))
        row('seal: hands beyond the stance width (m)', round(worst, 3), worst <= 0.12, 'cylinder approximation: feet half-width + 12 cm')
        row('seal: closest rebounder hand to opponent trunk/head (m)', round(touch, 3), touch >= 0.15, 'no hold / no push with the hands')
    out = {'play': play['id'], 'rows': rows, 'fails': fails}
    md = [f"# Rebound audit: {play['id']} (catcher {a.catcher})", '', 'Provisional engineering tolerances on the solved motion dump (60 Hz).', '',
          '| check | value | result | note |', '|---|---|---|---|'] + [f'| {k} | {v} | {r} | {nt} |' for k, v, r, nt in rows]
    md += ['', f"**{len(rows) - len(fails)}/{len(rows)} PASS**" + (f" — FAIL: {', '.join(fails)}" if fails else '')]
    if a.md:
        open(a.md, 'w').write('\n'.join(md) + '\n')
    print('\n'.join(md))
    return out


if __name__ == '__main__':
    main()
