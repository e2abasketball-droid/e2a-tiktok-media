#!/usr/bin/env python3
"""E2A Innovation Lab S2 wave 4 / ownerfix — DEFENDER PATH AVOIDANCE on a text2play / branches board, measured on the
ENGINE path (not the scheduler's smoothstep model).

Why: the text2play Scheduler checks separation on its own model (smoothstep legs, one leg at a time). The engine
(template/src/tactical/play.ts) draws each player's track as ONE clamped cubic spline through all the waypoints of a run
(consecutive legs without a stop are blended), so a defender chasing over a ball screen can bulge through the dribbler
even when the model said 0.76 m (owner sentence, DROP: X2 through O2 at 4.87 s, centres 0.55 m -> qc2/factory
TRUNK_INTERPENETRATION).

What: compile each branch (tools/playbook/compiler.py), sample every track with the exact port of the engine spline
(tools/lab/motion/feasible.py EngineTrack), find pairs with at least one DEFENDER closer than `clear`, and re-plan the
defender's leg like a real chase: candidates are
  - BEHIND the attacker (a via point behind the moving ball handler / roller, on his trail),
  - AROUND him (both sides), OVER / UNDER the screener (a via on the top or basket side of the screen spot),
  - a short WAIT (0.1-0.7 s) before the leg, alone or with the via,
each with a duration >= max(as written, Scheduler.feasible_dur) = feasible.py human minimum time of the curved path (and
the scheduler's 6L/T^2 cap); later legs of that defender are pushed back only if they would overlap. A change is kept only
if the closest engine pair involving that defender improves; at most `iters` changes per branch.
Only high-level legs (t0/via/to/dur) that start at or after the branch's LOCK time are touched: the shared prefix of
inherited branches (diverge_at) stays byte-identical.

Modes: avoid_defense=False (nothing), True (always try), 'auto' (default in branches.derive / text_to_board): only a board
with a defender-involved engine pair closer than TRIGGER is touched, so every wave-1/2 board that validated is
byte-identical (tested in tools/tests/test_lab_ownerfix.py).

    python3 -I tools/lab/bbintel/def_avoid.py BOARD.playbook.json [--out FIXED.playbook.json] [--force]
"""
import argparse
import copy
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
for _p in (HERE, os.path.join(REPO, 'tools', 'playbook'), os.path.join(REPO, 'tools', 'lab', 'motion')):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import feasible as fz  # noqa: E402
from compiler import compile_branch  # noqa: E402

TRIGGER = 0.56   # m engine centre distance: 'auto' only touches boards with a defender pair below this (owner DROP: 0.55)
FIX_BELOW = 0.70  # m: only pairs closer than this are re-planned (test-play 0.5, BODY_OVERLAP 0.6 + margin)
CLEAR = 0.85     # m: target for a re-planned defender leg (trunk axes ~0.30 m apart at ~0.55 m centres + margin)
STEP = 1 / 30
HOOP = (0.0, 1.575)


def _d(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _u(v):
    n = math.hypot(v[0], v[1])
    return (v[0] / n, v[1] / n) if n > 1e-9 else (0.0, 0.0)


def _r3(v):
    return round(v + 0.0, 3)


def is_def(pid):
    return pid.startswith('X')


def lock_times(pb):
    """per branch: the time before which nothing may change (prefix shared with branches that inherit it / diverge_at)."""
    out = {}
    for b in pb['branches']:
        t = b.get('diverge_at') or 0.0
        kids = [c.get('diverge_at') or 0.0 for c in pb['branches'] if c.get('inherits') == b['id']]
        out[b['id']] = max([t] + kids)
    return out


SCREEN_PRE, SCREEN_POST = 0.4, 0.8   # s: a screener and the defender he screens are MEANT to touch around the screen window


def engine_tracks(pb, bid):
    play = compile_branch(pb, bid)
    tracks = {pid: fz.EngineTrack(wp) for pid, wp in play['tracks'].items()}
    return tracks, play['duration']


def screen_windows(pb, bid):
    """{(a, b) sorted: [(t0, t1)]} screener / screened-defender contact windows of the resolved branch (not collisions)."""
    from compiler import resolve_branch
    out = {}
    for s in resolve_branch(pb, bid).get('screens', []) or []:
        if s.get('target'):
            k = tuple(sorted((s['screener'], s['target'])))
            out.setdefault(k, []).append((s['from'] - SCREEN_PRE, s['to'] + SCREEN_POST))
    return out


def worst_pairs(tracks, t0, t1, step=STEP, only=None, skip=None):
    """closest approach per defender-involved pair over [t0, t1] -> sorted [(d, a, b, t)] (skip: screen_windows)"""
    skip = skip or {}
    ks = sorted(tracks)
    best = {}
    n = max(1, int(math.ceil((t1 - t0) / step)))
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        P = {k: tracks[k].pos(t) for k in ks}
        for ia, a in enumerate(ks):
            for b in ks[ia + 1:]:
                if not (is_def(a) or is_def(b)):
                    continue
                if only and a not in only and b not in only:
                    continue
                if (a, b) in skip and any(w0 <= t <= w1 for w0, w1 in skip[(a, b)]):
                    continue
                d = _d(P[a], P[b])
                if d < best.get((a, b), (9.0,))[0]:
                    best[(a, b)] = (d, a, b, t)
    return sorted(best.values())


def board_min_sep(pb, locks=None):
    """-> {branch: (d, a, b, t)} closest defender-involved engine pair after each branch's lock time."""
    out = {}
    locks = {**lock_times(pb), **(locks or {})}
    for b in pb['branches']:
        tr, dur = engine_tracks(pb, b['id'])
        w = worst_pairs(tr, locks[b['id']], dur, skip=screen_windows(pb, b['id']))
        out[b['id']] = tuple(round(v, 3) if isinstance(v, float) else v for v in w[0]) if w else (9.0, None, None, None)
    return out


def _turn(pl, j):
    p0, p1, p2 = pl[j - 1], pl[j], pl[j + 1]
    a1 = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    a2 = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    return math.degrees(abs((a2 - a1 + math.pi) % (2 * math.pi) - math.pi))


def _feasible_dur(a0, pts, kind):
    import text2play as t2p
    return t2p.Scheduler.feasible_dur(None, a0, pts, kind)


def _seg_dist(p, a, b):
    ab = (b[0] - a[0], b[1] - a[1])
    L2 = ab[0] ** 2 + ab[1] ** 2
    if L2 < 1e-12:
        return _d(p, a)
    w = max(0.0, min(1.0, ((p[0] - a[0]) * ab[0] + (p[1] - a[1]) * ab[1]) / L2))
    return _d(p, (a[0] + ab[0] * w, a[1] + ab[1] * w))


def _clamp(p):
    return [max(-7.2, min(7.2, p[0])), max(0.3, min(13.7, p[1]))]


def _leg_end(m):
    if m.get('kind') == 'hold':
        return m['t1']
    if 'points' in m:
        return m['points'][-1][0]
    return m['t0'] + m['dur']


def apply_leg(legs, i, t0, pts, dur, t_max):
    """new leg list with leg i replaced (start t0, points pts, duration dur); later legs pushed back if they would overlap.
    None if the result does not fit before t_max or a later leg is not a high-level leg."""
    new = copy.deepcopy(legs)
    m = new[i]
    m['t0'], m['via'], m['to'], m['dur'] = _r3(t0), [[_r3(p[0]), _r3(p[1])] for p in pts[:-1]], [_r3(pts[-1][0]), _r3(pts[-1][1])], _r3(dur)
    end = m['t0'] + m['dur']
    for k in range(i + 1, len(new)):
        n = new[k]
        if 't0' not in n or 'dur' not in n:
            return None
        if n['t0'] < end - 1e-9 or (n['t0'] != end and abs(n['t0'] - end) < 0.0015):
            n['t0'] = end   # exactly the previous end (the float compiler.build_track computes: no duplicate track time)
        end = n['t0'] + n['dur']
    if end > t_max + 1e-6:
        return None
    return new


def candidates(leg, a0, q, vq, p, screen_spot):
    """(wait, pts) candidates for one defender leg that comes too close to body q (moving with vq) at point p."""
    pts0 = [list(v) for v in leg.get('via', [])] + [list(leg['to'])]
    dirs = []
    sp = _u(vq)
    if math.hypot(vq[0], vq[1]) > 0.3:
        dirs.append(('behind', (-sp[0], -sp[1])))
    away = _u((p[0] - q[0], p[1] - q[1]))
    if away != (0.0, 0.0):
        dirs.append(('away', away))
    for sg in (1, -1):
        base = sp if sp != (0.0, 0.0) else away
        dirs.append(('side', (-base[1] * sg, base[0] * sg)))
    vias = []
    for name, dv in dirs:
        for off in (0.95, 1.25, 1.6):
            vias.append((name, _clamp([q[0] + dv[0] * off, q[1] + dv[1] * off])))
    if screen_spot:
        h = _u((HOOP[0] - screen_spot[0], HOOP[1] - screen_spot[1]))
        for name, sg in (('under', 1), ('over', -1)):
            for off in (1.0, 1.4):
                vias.append((name, _clamp([screen_spot[0] + h[0] * off * sg, screen_spot[1] + h[1] * off * sg])))
    out = [('as-written', 0.0, pts0)]
    for name, v in vias:
        if _d(v, a0) < 0.4 or _d(v, pts0[-1]) < 0.4:
            continue
        poly = [a0] + pts0
        k = min(range(len(poly) - 1), key=lambda j: _seg_dist(v, poly[j], poly[j + 1]))
        ins = [list(x) for x in pts0]
        ins.insert(k, v)
        out.append((name, 0.0, ins))
        out.append((name + '-only', 0.0, [v, list(pts0[-1])]))      # the bend replaces the written via (one corner)
    res = []
    for name, w, pts in out:
        pl = [a0] + pts
        if len(pl) > 2 and any(_turn(pl, j) > 110 for j in range(1, len(pl) - 1)):
            continue
        res.append((name, w, pts))
    waits = (0.1, 0.2, 0.35, 0.5, 0.7)
    full = list(res)
    for w in waits:
        full += [(name + f'+wait{w}', w, pts) for name, _, pts in res[:1] + res[1:]]
    return full


def fix_branch(pb, bid, lock, clear=CLEAR, iters=10, log=None, fix_below=FIX_BELOW):
    """re-plan defender legs of branch bid (in place) while a defender-involved engine pair after `lock` is closer than
    fix_below (each re-plan aims at `clear`), until nothing improves. Returns the final closest pair."""
    log = log if log is not None else []
    braw = next(b for b in pb['branches'] if b['id'] == bid)
    screen_spot = None
    tr, dur = engine_tracks(pb, bid)
    skip = screen_windows(pb, bid)
    for _ in range(iters):
        pairs = [w for w in worst_pairs(tr, lock, dur, skip=skip) if w[0] < fix_below]
        if not pairs:
            break
        improved = False
        for d, a, b, tc in pairs:
            movers = [x for x in (a, b) if is_def(x)]
            best = None
            for pid in movers:
                other = b if pid == a else a
                legs = braw.get('movements', {}).get(pid, [])
                idx = [i for i, m in enumerate(legs) if 'to' in m and 'dur' in m and m['t0'] >= lock - 1e-6
                       and m['t0'] - 0.3 <= tc <= m['t0'] + m['dur'] + 0.3]
                if not idx:
                    continue
                i = idx[0]
                leg = legs[i]
                a0 = list(tr[pid].pos(leg['t0']))
                q, p = tr[other].pos(tc), tr[pid].pos(tc)
                q2, q1 = tr[other].pos(tc + 0.1), tr[other].pos(tc - 0.1)
                vq = ((q2[0] - q1[0]) / 0.2, (q2[1] - q1[1]) / 0.2)
                if screen_spot is None:
                    sc = [s for s in (braw.get('screens') or []) if s.get('kind') == 'ball']
                    if not sc:
                        for bb in pb['branches']:
                            sc += [s for s in (bb.get('screens') or []) if s.get('kind') == 'ball']
                    if sc:
                        tr_s = tr.get(sc[-1]['screener'])
                        screen_spot = list(tr_s.pos(sc[-1]['from'] + 0.05)) if tr_s else None
                base_score = worst_pairs(tr, lock, dur, only={pid}, skip=skip)[0][0]
                for name, w, pts in candidates(leg, a0, q, vq, p, screen_spot):
                    t0 = leg['t0'] + w
                    nd = max(leg['dur'], _feasible_dur(a0, pts, leg.get('kind', 'move')))
                    new_legs = apply_leg(legs, i, t0, pts, nd, dur)
                    if new_legs is None:
                        continue
                    braw['movements'][pid] = new_legs
                    try:
                        tr2, _ = engine_tracks(pb, bid)
                        sc2 = worst_pairs(tr2, lock, dur, only={pid}, skip=skip)[0][0]
                    except Exception:  # compile error (overlapping legs): not a candidate
                        sc2 = -1.0
                    braw['movements'][pid] = legs
                    if sc2 > base_score + 0.02 and (best is None or sc2 > best[0] + 1e-6):
                        best = (sc2, pid, new_legs, name, d, other, tc)
                    if best and best[0] >= clear and best[1] == pid and name == best[3]:
                        break
            if best:
                sc2, pid, new_legs, name, d0, other, tc0 = best
                braw['movements'][pid] = new_legs
                tr, _ = engine_tracks(pb, bid)
                log.append({'branch': bid, 'pid': pid, 'vs': other, 't': _r3(tc0), 'from': _r3(d0), 'to': _r3(sc2), 'how': name})
                improved = True
                break
        if not improved:
            break
    w = worst_pairs(tr, lock, dur, skip=skip)
    return w[0] if w else (9.0, None, None, None)


def avoid_defense(pb, mode='auto', trigger=TRIGGER, clear=CLEAR, locks=None):
    """-> (board, info). mode False: unchanged; 'auto': only if a defender pair < trigger; True: every branch.
    locks: {branch: t} extra lock times (branches.derive passes the decision time T for every branch)."""
    info = {'mode': mode, 'used': False, 'before': {}, 'after': {}, 'log': []}
    if not mode:
        return pb, info
    before = board_min_sep(pb, locks)
    info['before'] = before
    if mode == 'auto' and all(v[0] >= trigger for v in before.values()):
        return pb, info
    new = copy.deepcopy(pb)
    locks = {**lock_times(new), **(locks or {})}
    for b in new['branches']:
        if mode == 'auto' and before[b['id']][0] >= trigger:
            continue
        fix_branch(new, b['id'], locks[b['id']], clear=clear, log=info['log'])
    after = board_min_sep(new, locks)
    info['after'] = after
    # keep only if no branch got worse and at least one improved
    if any(after[k][0] < before[k][0] - 1e-6 for k in before) or not any(after[k][0] > before[k][0] + 1e-6 for k in before):
        info['log'].append({'rejected': 'no net improvement'})
        return pb, info
    info['used'] = True
    new.setdefault('source', {})['def_avoid'] = {'before': {k: list(v) for k, v in before.items()},
                                                 'after': {k: list(v) for k, v in after.items()}, 'changes': info['log']}
    return new, info


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('board')
    ap.add_argument('--out')
    ap.add_argument('--force', action='store_true', help='re-plan even above the auto trigger')
    a = ap.parse_args(argv)
    pb = json.load(open(a.board))
    new, info = avoid_defense(pb, True if a.force else 'auto')
    for k, v in info['before'].items():
        print(f"  {k:8s} closest defender pair {v[0]:.3f} m ({v[1]}+{v[2]} at {v[3]} s)"
              + (f" -> {info['after'][k][0]:.3f} m" if info.get('after') else ''))
    for e in info['log']:
        print('   ', e)
    if a.out:
        json.dump(new, open(a.out, 'w'), indent=1)
        print('wrote', a.out, '(changed)' if info['used'] else '(unchanged)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
