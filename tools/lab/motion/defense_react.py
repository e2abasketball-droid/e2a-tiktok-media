#!/usr/bin/env python3
"""E2A INNOVATION LAB - opt-in DEFENSIVE REACTION layer (session 2, motion6, 2026-12-21).

Owner problem: "static defenders" - a defender stands frozen while the ball and his man move. This layer keeps every
authored defender MOVE untouched and only animates the authored STANDING intervals (a stop of >= 0.8 s in his track, as
play.ts splits runs) with a small, lagged, feasibility-limited reaction toward the man-to-man ideal spot:

  on the ball      1.0 m off the man on the man->rim line (lateral SLIDE as the ball handler moves)
  one pass away    DENY: 1.0 m off the man, shaded 25 % toward the ball (on the passing line), <= 1.8 m from the man
  two passes away  HELP: shaded 40 % toward the ball (sag into the lane), <= 4.0 m from the man

  delta(t) = gain * (ideal(t - lag) - ideal(stop start)), spring-filtered (critically damped), capped at 1.6 m,
  enveloped to 0 at both ends of the stop (so the authored run before / after starts and ends at the authored spot) and
  dipped to 0 around every claim mark / ball event / screen of the play (anchors: what the narration says stays true).
  Feasibility: slide speed <= 3.5 m/s, acceleration <= 6 m/s^2 (else the whole delta is scaled down), separation:
  never closer than 0.8 m to any player where the authored play was not already that close (else scaled down).

Help-and-recover and chase-over-screens are authored moves in the catalogue plays, so they are kept as authored; this
layer adds the reaction BETWEEN them (where the owner sees statues). Zone plays (no 'guards') are left unchanged.

Output: a NEW play id '<id>-dr' (never overwrites; refuses template/tactical/plays/<existing id>.json) with
`defenseReact: {version, params, windows}`; the engine draws it unchanged (dense 30 Hz keys inside the stops).

  python3 -I tools/lab/motion/defense_react.py horns-rp-a-help --out /tmp/lab/motion6/dr/horns-rp-a-help-dr.json
  python3 -I tools/lab/motion/defense_react.py --battery --out-dir /tmp/lab/motion6/dr [--recent] [--no-node]
"""
import argparse
import copy
import json
import math
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TEMPLATE = os.path.join(REPO, 'template')
PLAYS = os.path.join(TEMPLATE, 'tactical', 'plays')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import feasible as F  # noqa: E402
import states as ST  # noqa: E402

VERSION = 'dr1'
P = dict(min_stop=0.8, lag=0.25, gain=1.3, cap=1.6, lam=3000.0, ramp=0.5, anchor=0.3, screen_anchor=0.45, lane=0.8,
         v_max=3.5, a_max=6.0, sep=0.8, on_gap=1.0, deny=0.25, deny_max=1.8, help=0.40, help_max=4.0, one_pass=6.0, step_thr=0.12, a_step=5.0)
HZ = 30


def _u(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy) or 1.0
    return dx / n, dy / n


def ideal(play, K, d, man, i, holder):
    M = K.pos[man][i]
    B = ST.ball_xy(play, K, i)[0] or M
    ux, uy = _u(M, ST.HOOP)
    base = (M[0] + P['on_gap'] * ux, M[1] + P['on_gap'] * uy)
    if holder == man:
        return base
    # one pass away (<= 5 m) -> deny shading, two passes away (>= 8 m) -> help shading, continuous in between
    u = min(1.0, max(0.0, (math.dist(M, B) - (P['one_pass'] - 1.0)) / 3.0))
    k = P['deny'] + (P['help'] - P['deny']) * u
    lim = P['deny_max'] + (P['help_max'] - P['deny_max']) * u
    q = (base[0] + k * (B[0] - base[0]), base[1] + k * (B[1] - base[1]))
    r = math.dist(q, M)
    if r > lim:
        q = (M[0] + (q[0] - M[0]) * lim / r, M[1] + (q[1] - M[1]) * lim / r)
    return q


def anchors(play, d):
    """times where the defender must be exactly where authored (-> (t, half width)): marks of claims that name him or
    check 'open' / shooters, every shot / layup release (shooter-open gate), ball events of his own, screens on him."""
    marks = play.get('marks') or {}
    T = lambda v: marks.get(v) if isinstance(v, str) else (float(v) if isinstance(v, (int, float)) else None)  # noqa: E731
    out = []
    for c in play.get('claims') or []:
        names = {c.get('a'), c.get('b'), c.get('player')}
        if c.get('type') == 'open' or d in names:
            t = T(c.get('at'))
            if t is not None:
                out.append((t, P['anchor']))
    for e in play.get('ball', []):
        if e['type'] in ('shot', 'layup'):
            out.append((e['t0'], P['anchor']))
        if d in (e.get('player'), e.get('to'), e.get('from')):
            for k in ('t0', 't1', 'from', 'to'):
                if isinstance(e.get(k), (int, float)):
                    out.append((float(e[k]), 0.6))
    for pid, acts in (play.get('actions') or {}).items():
        for a in acts:
            if a.get('type') == 'screen' and (a.get('face') == d or pid == d):
                out.append(((a['from'] + a['to']) / 2, (a['to'] - a['from']) / 2 + P['screen_anchor']))
    return out


def frozen_spans(play, d):
    """spans where the defender may not move at all: a reacts_after claim on him (static until event + min)."""
    marks = play.get('marks') or {}
    out = []
    for c in play.get('claims') or []:
        if c.get('type') == 'reacts_after' and c.get('player') == d:
            t = marks.get(c.get('event')) if isinstance(c.get('event'), str) else c.get('event')
            if isinstance(t, (int, float)):
                out.append((-1.0, float(t) + float(c.get('min', 0)) + 0.1))
    return out


def smooth_env(t, a, b, ramp):
    if t <= a or t >= b:
        return 0.0
    x = min(1.0, (t - a) / ramp, (b - t) / ramp)
    return 0.5 - 0.5 * math.cos(math.pi * x)


def dip(t, anc, ramp=None):
    ramp = ramp or P['ramp']
    g = 1.0
    for ta, half in anc:
        x = abs(t - ta)
        if x < half:
            g = 0.0
        elif x < half + ramp:
            g = min(g, 0.5 - 0.5 * math.cos(math.pi * (x - half) / ramp))
    return g


def stops(wp, dur):
    """authored standing intervals [(t0, t1, (x, y))] between engine runs (incl. before the first / after the last run)."""
    runs = F.engine_runs(wp)
    out, prev_t, prev_p = [], wp[0][0], (wp[0][1], wp[0][2])
    for r in runs:
        if r['t'][0] - prev_t >= P['min_stop']:
            out.append((prev_t, r['t'][0], prev_p))
        prev_t, prev_p = r['t'][-1], (r['x'][-1], r['y'][-1])
    if not runs:
        prev_t, prev_p = 0.0, (wp[0][1], wp[0][2])
    if dur - prev_t >= P['min_stop']:
        out.append((prev_t, dur, prev_p))
    return out


def holder_at(play, t):
    return next((e['player'] for e in play.get('ball', []) if e['type'] == 'hold' and e['from'] - 1e-6 <= t <= e['to'] + 1e-6),
                None)


def window_delta(play, K, d, man, s0, s1, anc):
    """-> list of (t, dx, dy) at HZ inside [s0, s1]."""
    i0, i1 = K.idx(s0), K.idx(s1)
    lagn = int(round(P['lag'] * K.hz))
    I0 = ideal(play, K, d, man, max(0, i0 - lagn), holder_at(play, K.t[max(0, i0 - lagn)]))
    raw = []
    for i in range(i0, i1 + 1):
        j = max(0, i - lagn)
        q = ideal(play, K, d, man, j, holder_at(play, K.t[j]))
        raw.append((q[0] - I0[0], q[1] - I0[1]))
    # Whittaker smoother: min |x - target|^2 + lam |D2 x|^2 with x = 0 pinned at the stop ends and at every anchor
    # (exact authored spot there), so the reaction is smooth (low acceleration) and never jumps.
    import numpy as np
    n = len(raw)
    tg = np.array(raw) * P['gain']
    t_arr = np.array([K.t[i0 + k] for k in range(n)])
    w = np.ones(n)
    pin = np.array([(t - s0) < 0.12 or (s1 - t) < 0.12 or dip(t, anc, 1e-6) == 0.0 for t in t_arr])
    soft = np.array([smooth_env(t, s0, s1, P['ramp']) * dip(t, anc) for t in t_arr])
    tg = tg * soft[:, None]
    w[pin] = 1e6
    tg[pin] = 0.0
    D2 = np.diff(np.eye(n), 2, axis=0)
    A = np.diag(w) + P['lam'] * D2.T @ D2
    x = np.linalg.solve(A, w[:, None] * tg)
    x[pin] = 0.0
    x = shuffle_steps(x, pin, K.hz)
    out = []
    for k in range(n):
        dx, dy = float(x[k, 0]), float(x[k, 1])
        nn = math.hypot(dx, dy)
        if nn > P['cap']:
            dx, dy = dx * P['cap'] / nn, dy * P['cap'] / nn
        out.append((float(t_arr[k]), dx, dy))
    return out


def shuffle_steps(x, pin, hz):
    """A defender adjusts with SLIDE STEPS, not a slow creep (a 0.1-0.5 m/s drift reads as skating feet, qc2
    FOOT_SKATE_PROXY): hold the spot until the smooth target is > step_thr away, then slide there in one min-jerk burst
    (T = max(0.5 s, sqrt(5.77 D / a_step))), then hold again. A burst never runs into a pinned frame (it then goes to 0)."""
    import numpy as np
    n = len(x)
    out = np.zeros_like(x)
    nxt = [n] * (n + 1)
    for j in range(n - 1, -1, -1):
        nxt[j] = j if pin[j] else nxt[j + 1]
    dur = lambda D: max(2, int(round(max(0.5, math.sqrt(5.77 * D / P['a_step'])) * hz)))  # noqa: E731

    def burst(k, a, b, m):
        for j in range(m):
            if k + j < n:
                u = (j + 1) / m
                out[k + j] = a + (b - a) * (10 * u ** 3 - 15 * u ** 4 + 6 * u ** 5)
        return b.copy(), k + m
    cur = np.zeros(2)
    k = 0
    while k < n:
        if pin[k]:
            out[k] = 0.0; cur[:] = 0.0; k += 1
            continue
        r = float(np.hypot(*cur))
        if r > 1e-9 and nxt[k] - k <= dur(r) + 1:            # time to slide back to the authored spot
            cur, k = burst(k, cur, np.zeros(2), max(2, min(dur(r), nxt[k] - k)))
            continue
        if np.hypot(*(x[k] - cur)) > P['step_thr']:
            tgt = x[min(n - 1, k + int(0.3 * hz))].copy()
            m = dur(float(np.hypot(*(tgt - cur))))
            if k + m + dur(float(np.hypot(*tgt))) + 1 < nxt[k]:
                cur, k = burst(k, cur, tgt, m)
                continue
        out[k] = cur; k += 1
    return out


def kin_ok(base, delta, hz):
    pts = [(base[0] + dx, base[1] + dy) for _, dx, dy in delta]
    if len(pts) < 3:
        return True, 0.0, 0.0
    v = [math.dist(pts[i], pts[i + 1]) * hz for i in range(len(pts) - 1)]
    vx = [((pts[i + 1][0] - pts[i][0]) * hz, (pts[i + 1][1] - pts[i][1]) * hz) for i in range(len(pts) - 1)]
    a = [math.dist(vx[i], vx[i + 1]) * hz for i in range(len(vx) - 1)]
    # 0.1 s window acceleration like qc2
    w = 3
    a10 = [math.dist(vx[i], vx[i + w]) * hz / w for i in range(len(vx) - w)] or [0.0]
    return max(v) <= P['v_max'] and max(a10) <= P['a_max'], max(v), max(a10)


def sep_scale(play, K, tracks_new, d, base, delta):
    """largest scale in (0, 1] keeping >= sep m from everybody where the authored play was not already closer."""
    for s in (1.0, 0.75, 0.5, 0.3, 0.0):
        ok = True
        for t, dx, dy in delta:
            if dx == 0 and dy == 0:
                continue
            me = (base[0] + s * dx, base[1] + s * dy)
            i = K.idx(t)
            for o in K.pos:
                if o == d:
                    continue
                po = tracks_new[o].pos(t) if o in tracks_new else K.pos[o][i]
                dn = math.dist(me, po)
                da = math.dist(base, K.pos[o][i])
                if dn < P['sep'] and dn < da - 0.02:
                    ok = False
                    break
            if ok:
                bxy, holder = ST.ball_xy(play, K, i)
                if bxy is not None and holder is None:      # ball in the air: keep the lane open
                    if math.dist(me, bxy) < P['lane'] and math.dist(me, bxy) < math.dist(base, bxy) - 0.02:
                        ok = False
            if not ok:
                break
        if ok:
            return s
    return 0.0


def react(play, params=None):
    """-> (new_play, report)."""
    if params:
        P.update(params)
    K = ST.Kin(play, HZ)
    team = ST.team_of(play)
    asg = ST.assignments(play)
    new = copy.deepcopy(play)
    rep = {'version': VERSION, 'windows': [], 'skipped': []}
    moved = {}
    for d, man in asg.items():
        if team.get(d) == 'O' or d not in K.pos or man not in K.pos:
            continue
        wp = play['tracks'][d]
        anc = anchors(play, d)
        frz = frozen_spans(play, d)
        t_last = min([e['t0'] for e in play.get('ball', []) if e['type'] in ('shot', 'layup')] or [float(play['duration'])])
        keys = [list(w) for w in wp]
        changed = False
        for s0, s1, A in stops(wp, float(play['duration'])):
            a, b = s0 + 0.04, s1 - 0.04
            for f0, f1 in frz:
                if f0 < b and a < f1:
                    a = max(a, f1)
            b = min(b, t_last)          # after the last shot release the man-to-man ideal is undefined (rebound phase)
            if b - a < P['min_stop']:
                continue
            delta = window_delta(play, K, d, man, a, b, anc)
            if not delta or max(math.hypot(dx, dy) for _, dx, dy in delta) < 0.08:
                continue
            sc = 1.0
            ok, vmax, amax = kin_ok(A, delta, K.hz)
            while not ok and sc > 0.2:
                sc *= 0.8
                ok, vmax, amax = kin_ok(A, [(t, dx * sc, dy * sc) for t, dx, dy in delta], K.hz)
            if not ok:
                rep['skipped'].append({'player': d, 't0': round(a, 2), 't1': round(b, 2), 'why': 'kinematics'})
                continue
            delta = [(t, dx * sc, dy * sc) for t, dx, dy in delta]
            s2 = sep_scale(play, K, moved, d, A, delta)
            if s2 <= 0.0:
                rep['skipped'].append({'player': d, 't0': round(a, 2), 't1': round(b, 2), 'why': 'separation'})
                continue
            delta = [(t, dx * s2, dy * s2) for t, dx, dy in delta]
            peak = max(math.hypot(dx, dy) for _, dx, dy in delta)
            if peak < 0.08:
                continue
            # splice: drop authored keys strictly inside (a, b) (all at A: a stop), add dense keys
            same = lambda w: abs(w[1] - A[0]) < 1e-6 and abs(w[2] - A[1]) < 1e-6  # noqa: E731
            inside = [w for w in keys if a - 1e-9 <= w[0] <= b + 1e-9]
            if not all(same(w) for w in inside):
                rep['skipped'].append({'player': d, 't0': round(a, 2), 't1': round(b, 2), 'why': 'not a clean stop'})
                continue
            keys = [w for w in keys if not (a - 1e-9 <= w[0] <= b + 1e-9)]
            dense = [[round(a, 4), round(A[0], 4), round(A[1], 4)]]
            dense += [[round(t, 4), round(A[0] + dx, 4), round(A[1] + dy, 4)] for t, dx, dy in delta if a + 0.02 < t < b - 0.02]
            dense += [[round(b, 4), round(A[0], 4), round(A[1], 4)]]
            keys = sorted(keys + dense, key=lambda w: w[0])
            changed = True
            rep['windows'].append({'player': d, 'man': man, 't0': round(a, 2), 't1': round(b, 2), 'peak_m': round(peak, 2),
                                   'scale': round(sc * s2, 2), 'v_max': round(vmax * s2, 2), 'a10_max': round(amax * s2, 2)})
        if changed:
            # authored keys exactly at a/b may duplicate the splice ends: dedupe identical times
            ded = []
            for w in keys:
                if ded and abs(ded[-1][0] - w[0]) < 1e-6:
                    continue
                ded.append(w)
            new['tracks'][d] = ded
            moved[d] = F.EngineTrack(ded)
    new['id'] = f"{play.get('id', 'play')}-dr"
    new['title'] = f"{play.get('title', '')} [defense react {VERSION}]"
    new['defenseReact'] = {'version': VERSION, 'source': play.get('id'), 'params': dict(P),
                           'windows': len(rep['windows'])}
    return new, rep


# ------------------------------------------------------------------ measurement
def metrics(play):
    K = ST.Kin(play, HZ)
    team = ST.team_of(play)
    asg = ST.assignments(play)
    bxy, bsp = ST.ball_track(play, K)
    st_man = st_ball = 0
    dist, dev = [], []
    for d, man in asg.items():
        if d not in K.pos or man not in K.pos:
            continue
        m, _ = ST.static_mask(play, K, d, bsp)
        st_man += sum(m)
        st_ball += sum(1 for i in range(K.n) if K.speed(d, i) < ST.T['static_v'] and bsp[i] > ST.T['ball_moving'])
        for i in range(0, K.n, 3):
            dist.append(math.dist(K.pos[d][i], K.pos[man][i]))
            dev.append(math.dist(K.pos[d][i], ideal(play, K, d, man, i, holder_at(play, K.t[i]))))
    # STATUE frames: inside a 1.5 s window the defender stays within 0.10 m while the ball travels > 3 m
    statue = 0
    W = int(1.5 * K.hz)
    blen = [0.0]
    for i in range(1, K.n):
        a, b = bxy[i - 1], bxy[i]
        blen.append(blen[-1] + (math.dist(a, b) if a is not None and b is not None else 0.0))
    for d in asg:
        if d not in K.pos:
            continue
        cov = [False] * K.n
        for i in range(0, K.n - W):
            seg = K.pos[d][i:i + W + 1]
            c = seg[0]
            if max(math.dist(c, q) for q in seg) < 0.10 and blen[i + W] - blen[i] > 3.0:
                for j in range(i, i + W + 1):
                    cov[j] = True
        statue += sum(cov)
    mean = lambda x: round(sum(x) / len(x), 3) if x else None  # noqa: E731
    return {'statue_frames': statue, 'static_frames_man_and_ball': st_man, 'static_frames_ball': st_ball, 'mean_dist_to_man': mean(dist),
            'mean_dev_from_ideal': mean(dev), 'frames_hz': HZ}


def node_checks(path):
    """test-play claims + generic checks, qc2 ERROR count (no skeleton)."""
    out = {}
    r = subprocess.run(['node', '--experimental-strip-types', 'scripts/test-play.mts', os.path.abspath(path)], cwd=TEMPLATE,
                       capture_output=True, text=True)
    txt = r.stdout
    out['testplay_fail'] = sum(1 for ln in txt.splitlines() if ln.startswith('FAIL'))
    out['claims_fail'] = sum(1 for ln in txt.splitlines() if ln.startswith('FAIL') and 'claim' in ln)
    out['testplay_rc'] = r.returncode
    with tempfile.TemporaryDirectory() as td:
        subprocess.run([sys.executable, '-I', os.path.join(REPO, 'tools', 'lab', 'qc', 'qc2.py'), '--play', os.path.abspath(path),
                        '--no-skeleton', '--out', td], capture_output=True, text=True)
        try:
            q = json.load(open(os.path.join(td, 'qc2.json')))
            out['qc2_error'] = q['counts'].get('ERROR', 0)
            out['qc2_heuristic'] = q['counts'].get('HEURISTIC', 0)
            out['qc2_error_checks'] = sorted({f['check'] for f in q['findings'] if f['cls'] == 'ERROR'})
        except Exception as e:  # noqa: BLE001
            out['qc2_error'] = None; out['qc2_err'] = str(e)
    return out


def lint_errors(play):
    import lint_play as LP
    r = LP.lint_dict(play)
    return {'lint_error': r['errors'], 'lint_warn': r['warns']}


def states_errors(play):
    r = ST.analyse(play)
    return {'states_error': r['errors'], 'states_warn': r['warns'], 'static_defender_spans': r['counts']['STATIC_DEFENDER']}


def guard_out(path, new_id):
    ap = os.path.abspath(path)
    if os.path.dirname(ap) == os.path.abspath(PLAYS) and os.path.basename(ap) != f'{new_id}.json':
        raise SystemExit('refusing to write a play file under another id in template/tactical/plays')
    if os.path.dirname(ap) == os.path.abspath(PLAYS) and os.path.exists(ap):
        raise SystemExit(f'{ap} exists: never overwrite a play file')


def battery(ids, out_dir, node=True):
    os.makedirs(out_dir, exist_ok=True)
    rows = []
    for pid in ids:
        src = json.load(open(ST.resolve(pid)))
        new, rep = react(src)
        p_new = os.path.join(out_dir, f"{new['id']}.json")
        json.dump(new, open(p_new, 'w'))
        row = {'play': pid, 'windows': len(rep['windows']), 'skipped': len(rep['skipped'])}
        for tag, pl, path in (('before', src, ST.resolve(pid)), ('after', new, p_new)):
            m = metrics(pl); m.update(lint_errors(pl)); m.update(states_errors(pl))
            if node:
                m.update(node_checks(path))
            row[tag] = m
        rows.append(row)
        print(json.dumps({'play': pid, 'windows': row['windows'],
                          'statue': [row['before']['statue_frames'], row['after']['statue_frames']],
                          'qc2_heur': [row['before'].get('qc2_heuristic'), row['after'].get('qc2_heuristic')],
                          'qc2': [row['before'].get('qc2_error'), row['after'].get('qc2_error')],
                          'claims_fail': [row['before'].get('claims_fail'), row['after'].get('claims_fail')]}), flush=True)
    return rows


def md(rows):
    h = ('| play | windows | statue b/a | static (ball) b/a | static (man+ball) b/a | dist to man b/a | dev ideal b/a | lint ERR b/a | '
         'qc2 ERR b/a | qc2 HEUR b/a | test-play FAIL b/a | states ERR b/a |\n|' + '---|' * 12 + '\n')
    tot = {}
    for r in rows:
        b, a = r['before'], r['after']
        g = lambda k: f"{b.get(k)} / {a.get(k)}"  # noqa: E731
        h += (f"| {r['play']} | {r['windows']} | {g('statue_frames')} | {g('static_frames_ball')} | {g('static_frames_man_and_ball')} | "
              f"{g('mean_dist_to_man')} | {g('mean_dev_from_ideal')} | {g('lint_error')} | {g('qc2_error')} | {g('qc2_heuristic')} | "
              f"{g('testplay_fail')} | {g('states_error')} |\n")
        for k in ('statue_frames', 'static_frames_ball', 'static_frames_man_and_ball', 'lint_error', 'qc2_error', 'qc2_heuristic',
                  'testplay_fail', 'states_error'):
            for tag in ('before', 'after'):
                v = r[tag].get(k)
                if isinstance(v, (int, float)):
                    tot[(k, tag)] = tot.get((k, tag), 0) + v
    t = lambda k: f"**{tot.get((k, 'before'), '-')} / {tot.get((k, 'after'), '-')}**"  # noqa: E731
    h += (f"| **total ({len(rows)})** | {sum(r['windows'] for r in rows)} | {t('statue_frames')} | {t('static_frames_ball')} | "
          f"{t('static_frames_man_and_ball')} | | | {t('lint_error')} | {t('qc2_error')} | {t('qc2_heuristic')} | {t('testplay_fail')} | "
          f"{t('states_error')} |\n")
    return h


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('play', nargs='?'); ap.add_argument('--out')
    ap.add_argument('--battery', action='store_true'); ap.add_argument('--recent', action='store_true')
    ap.add_argument('--plays', nargs='*'); ap.add_argument('--out-dir', default='/tmp/lab/motion6/dr')
    ap.add_argument('--no-node', action='store_true'); ap.add_argument('--report')
    a = ap.parse_args()
    if a.battery:
        ids = a.plays or ST.catalog_ids(a.recent)
        rows = battery(ids, a.out_dir, node=not a.no_node)
        json.dump(rows, open(os.path.join(a.out_dir, 'battery.json'), 'w'), indent=1)
        t = md(rows)
        open(os.path.join(a.out_dir, 'battery.md'), 'w').write(t)
        print(t)
        return 0
    if not a.play or not a.out:
        ap.error('give a play and --out (or --battery)')
    src = json.load(open(ST.resolve(a.play)))
    new, rep = react(src)
    guard_out(a.out, new['id'])
    json.dump(new, open(a.out, 'w'), indent=1)
    if a.report:
        json.dump(rep, open(a.report, 'w'), indent=1)
    print(json.dumps({'out': a.out, 'windows': len(rep['windows']), 'skipped': rep['skipped'],
                      'before': metrics(src), 'after': metrics(new)}, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
