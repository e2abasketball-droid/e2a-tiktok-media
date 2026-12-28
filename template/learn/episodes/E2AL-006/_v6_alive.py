#!/usr/bin/env python3
"""E2AL-006 V6 — owner general rule (28 Dec 2026): "DESPUES DE UN PASE, LOS JUGADORES NO SE QUEDAN CONGELADOS".

Deterministic post-process of the play JSONs (engine frame: x = -coach sx, offense attacks y -> 0). For every player
that stands still (< 0.25 m/s) for more than 1.0 s while the ball is live, and is not the ball holder, the receiver of a
pass in the air, a trapper of a set trap or a screener:
  * a still run that lasts to the end of the live play becomes a purposeful move:
      offense ahead of the ball  -> fill / keep the lane (wide players toward the wing spot, middle players trail at 8 m),
      offense behind the ball    -> trail the play as the safety (about 4 m behind the ball),
      defense behind the ball    -> retreat (jog) to about 1.5 m behind the ball line,
      defense ahead of the ball  -> sink 1 m toward the ball-basket line;
  * an interior still run (the player must be back on his spot for his next scripted move) becomes one or more
    relocation steps out and back (0.8-1.0 m, away from the nearest player): active, ready, spacing kept.
Paths keep >= 0.9 m from every other player and stay in bounds; otherwise the run is left as it is (logged).

  python3 learn/episodes/E2AL-006/_v6_alive.py PLAY_ID ...      (from template/; rewrites tactical/plays/<id>.json)
"""
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
DT = 0.04
V_STILL, MAX_STILL = 0.25, 1.0
BASKET = (0.0, 1.575)


def mj(u):
    u = min(1.0, max(0.0, u))
    return 10 * u ** 3 - 15 * u ** 4 + 6 * u ** 5


def interp(tr, t):
    a = tr
    if t <= a[0][0]:
        return a[0][1], a[0][2]
    if t >= a[-1][0]:
        return a[-1][1], a[-1][2]
    lo, hi = 0, len(a) - 1
    while hi - lo > 1:
        m = (lo + hi) // 2
        if a[m][0] <= t:
            lo = m
        else:
            hi = m
    f = (t - a[lo][0]) / max(1e-9, a[hi][0] - a[lo][0])
    return a[lo][1] + (a[hi][1] - a[lo][1]) * f, a[lo][2] + (a[hi][2] - a[lo][2]) * f


def ball_pos(p, t):
    for b in p['ball']:
        if b['type'] == 'pass' and b['t0'] <= t <= b['t1']:
            A, B = interp(p['tracks'][b['from']], b['t0']), interp(p['tracks'][b['to']], b['t1'])
            f = (t - b['t0']) / max(1e-6, b['t1'] - b['t0'])
            return A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f
        if b['type'] == 'hold' and b['from'] - 1e-6 <= t <= b['to'] + 1e-6:
            return interp(p['tracks'][b['player']], t)
    last = [b for b in p['ball'] if b.get('player') and b.get('from', b.get('t0', 0)) <= t]
    return interp(p['tracks'][last[-1]['player']], t) if last else (0.0, 14.0)


def exempt_spans(p, pl):
    out = []
    for b in p['ball']:
        if b['type'] == 'hold' and b.get('player') == pl:
            out.append((b['from'] - 0.1, b['to'] + 0.1))
        if b['type'] == 'pass':
            if b['to'] == pl:
                out.append((b['t0'] - 0.5, b['t1'] + 0.1))
            if b['from'] == pl:                  # the passer follows his pass: free again 0.4 s after the release
                out.append((b['t0'] - 0.3, b['t0'] + 0.4))
        if b['type'] in ('layup', 'shot') and b.get('player') == pl:
            out.append((b.get('t0', b.get('from', 0)) - 0.3, p['duration']))
    for e in p.get('learnMeta', {}).get('events', []):
        if e.get('type') == 'trap' and (pl in e.get('by', []) or pl == e.get('ball')):
            out.append((e['t'] - 0.3, e.get('until', e['t']) + 0.2))
    for a in p.get('actions', {}).get(pl, []):
        if a['type'] in ('screen', 'contest'):
            out.append((a['from'], a['to']))
    inb = p.get('inbound') or {}
    if inb.get('player') == pl:
        out.append((0.0, inb.get('release', 0) + 0.6))
    return out


def live_window(p):
    m = p.get('marks', {})
    # MASTER PROMPT v2 §03 (28 Dec gate): nobody stands still during the throw-in either (from 1 s before the release)
    t0 = max(0.0, m.get('inbound', 0.0) - 1.0) if p.get('inbound') else 0.0
    end = p['duration']
    for k in ('layup_in', 'shot_in'):
        if k in m:
            end = min(end, m[k] + 0.6)
    ev = [e['t'] for e in p.get('learnMeta', {}).get('events', []) if e.get('type') == 'turnover']
    if ev:
        end = min(end, ev[0] + 1.0)
    return t0, end


def still_runs(p, pl, t0, t1):
    tr = p['tracks'][pl]
    ts = np.arange(t0, t1, DT)
    if len(ts) < 3:
        return []
    xy = np.array([interp(tr, t) for t in ts])
    v = np.hypot(*np.gradient(xy, DT, axis=0).T)
    ex = np.zeros(len(ts), bool)
    for a, b in exempt_spans(p, pl):
        ex |= (ts >= a) & (ts <= b)
    st = (v < V_STILL) & ~ex
    runs, i = [], 0
    while i < len(ts):
        if st[i]:
            j = i
            while j + 1 < len(ts) and st[j + 1]:
                j += 1
            if ts[j] - ts[i] > MAX_STILL:
                runs.append((float(ts[i]), float(ts[j])))
            i = j + 1
        else:
            i += 1
    return runs


def clear(p, pl, path):
    """min distance from the candidate path [(t, x, y)] to every other player"""
    d = 99.0
    for o, tr in p['tracks'].items():
        if o == pl:
            continue
        for t, x, y in path[::3]:
            ox, oy = interp(tr, t)
            d = min(d, math.hypot(ox - x, oy - y))
    return d


def inb(x, y):
    return abs(x) <= 7.1 and 0.4 <= y <= 27.6


def splice(tr, a, b, path):
    keep_a = [k for k in tr if k[0] < a - 1e-6]
    keep_b = [k for k in tr if k[0] > b + 1e-6]
    pa = interp(tr, a)
    pb = interp(tr, b)
    return keep_a + [[round(a, 4), round(pa[0], 4), round(pa[1], 4)]] + [[round(t, 4), round(x, 4), round(y, 4)] for t, x, y in path] + \
        ([[round(b, 4), round(pb[0], 4), round(pb[1], 4)]] if keep_b else []) + keep_b


CLEAR_MIN = 0.9


def spaced(p, pl, path, dmin=1.6):
    """MASTER PROMPT §06: an attacker never ends up on a team-mate's spot (>= 1.6 m apart outside screens)"""
    if not pl.startswith('O'):
        return True
    mates = [o for o in ('O1', 'O2', 'O3', 'O4', 'O5') if o != pl]
    for t_, x_, y_ in path[::3]:
        for o in mates:
            ox, oy = interp(p['tracks'][o], t_)
            if math.hypot(ox - x_, oy - y_) < dmin:
                return False
    return True


def basket_safe(p, pl, path):
    """press safety: an attacker's new path is never nearer the basket than every defender (+0.6 m margin)"""
    if not pl.startswith('O'):
        return True
    for t_, x_, y_ in path[::3]:
        dm = min(math.hypot(interp(p['tracks'][d], t_)[0], interp(p['tracks'][d], t_)[1] - 1.575)
                 for d in ('X1', 'X2', 'X3', 'X4', 'X5'))
        if math.hypot(x_, y_ - 1.575) < dm + 0.6:
            return False
    return True


def out_back(p, pl, a, b):
    """relocation steps out and back on [a, b] (start and end on the original spot)"""
    x0, y0 = interp(p['tracks'][pl], a)
    n = max(1, int((b - a) // 2.0))
    seg = (b - a) / n
    best = None
    amax = min(1.0, 5.0 * (seg / 2) ** 2 / 5.77)          # min-jerk legs: peak acceleration <= 5 m/s2
    if amax < 0.2:
        return None
    for k in range(12):
        ang = k * math.pi / 6
        for amp in (amax, amax * 0.8, amax * 0.6):
            ux, uy = math.cos(ang) * amp, math.sin(ang) * amp
            if not inb(x0 + ux, y0 + uy):
                continue
            path = []
            for i in range(n):
                s0 = a + i * seg
                for t in np.arange(s0 + DT, s0 + seg - 1e-6, DT):
                    u = (t - s0) / seg
                    f = mj(u / 0.5) if u < 0.5 else mj((1 - u) / 0.5)
                    path.append((float(t), x0 + ux * f, y0 + uy * f))
            c = clear(p, pl, path)
            if not basket_safe(p, pl, path):
                continue                                         # never nearer the basket than every defender (press safety)
            # prefer: toward the attacking direction for offense / toward the ball for defense, then clearance
            bx, by = ball_pos(p, a)
            pref = (-uy if pl.startswith('O') else (ux * (bx - x0) + uy * (by - y0)) / (math.hypot(bx - x0, by - y0) + 1e-6)) * 0.3
            if c >= CLEAR_MIN:
                sc = min(c, 3.0) + pref
                if best is None or sc > best[0]:
                    best = (sc, path)
            if c >= CLEAR_MIN:
                break
    return best[1] if best else None


def tail_target(p, pl, a):
    x, y = interp(p['tracks'][pl], a)
    bx, by = ball_pos(p, a + 0.6)
    if pl.startswith('O'):
        if y > by + 2.0:                                     # behind the ball: trail as the safety
            tx, ty = x * 0.6 + bx * 0.4, by + 4.0
        elif abs(x) > 2.5:                                   # wide and ahead: keep the lane, run to the wing spot
            tx, ty = math.copysign(5.4, x), max(4.0, y - 3.5)
        else:                                                # middle, ahead: trail at about 8 m, open angle
            tx, ty = x + (0.8 if x <= 0 else -0.8), max(7.6, y - 2.5)
    else:
        if y > by + 1.0:                                     # beaten: retreat behind... toward the ball line
            tx, ty = x * 0.8 + bx * 0.2, by + 1.5
        else:                                                # in front: sink toward the ball-basket line
            mx, my = (bx + BASKET[0]) / 2, (by + BASKET[1]) / 2
            L = math.hypot(mx - x, my - y) or 1
            tx, ty = x + (mx - x) / L * min(1.0, L), y + (my - y) / L * min(1.0, L)
    # offense: never run past the last defender while the press is not beaten (the safety stays deeper than every attacker)
    ydef = min(min(interp(p['tracks'][d], a)[1], interp(p['tracks'][d], a + 2.0)[1]) for d in p['tracks'] if d.startswith('X'))
    if pl.startswith('O') and by > 14.0:
        ty = max(ty, min(y, ydef + 1.2))
    L = math.hypot(tx - x, ty - y)
    if L > 4.0:
        tx, ty = x + (tx - x) / L * 4.0, y + (ty - y) / L * 4.0
    tx, ty = max(-7.0, min(7.0, tx)), max(0.6, min(27.4, ty))
    return (x, y), (tx, ty)


def tail_move(p, pl, a, b):
    (x0, y0), (TX, TY) = tail_target(p, pl, a)
    for frac in (1.0, 0.6, 0.35):                            # the full trail first, then a shorter one if it is blocked
        tx, ty = x0 + (TX - x0) * frac, y0 + (TY - y0) * frac
        path = _tail_path(p, pl, a, b, x0, y0, tx, ty)
        if path:
            return path
    return out_back(p, pl, a, b)


def _tail_path(p, pl, a, b, x0, y0, tx, ty):
    L = math.hypot(tx - x0, ty - y0)
    if L < 0.4:
        return None
    dur = max(1.0, 1.875 * L / 3.2)                         # jog, peak <= 3.2 m/s
    room = p['duration'] - a - 0.05
    if dur > room:                                           # near the end of the play: a shorter run, same pace
        if room < 1.0:
            return None
        f = room * 3.2 / 1.875 / L
        tx, ty, dur = x0 + (tx - x0) * f, y0 + (ty - y0) * f, room
    path = [(float(t), x0 + (tx - x0) * mj((t - a) / dur), y0 + (ty - y0) * mj((t - a) / dur)) for t in np.arange(a + DT, a + dur, DT)]
    path.append((a + dur, tx, ty))
    hold = [(float(t), tx, ty) for t in np.arange(a + dur, p['duration'], DT)]   # ... and the spot where he then stays
    if clear(p, pl, path + hold) < 0.8 or not basket_safe(p, pl, path + hold[::5]) or not spaced(p, pl, path + hold):
        return None
    return path


def process(pid):
    f = os.path.join(T, 'tactical', 'plays', pid + '.json')
    p = json.load(open(f))
    t0, t1 = live_window(p)
    log = []
    for rnd in range(3):
        changed = False
        for pl in sorted(p['tracks']):
            for a, b in still_runs(p, pl, t0, t1):
                tr = p['tracks'][pl]
                last_move = max((k[0] for k, k2 in zip(tr, tr[1:]) if math.hypot(k2[1] - k[1], k2[2] - k[2]) > 0.002), default=0)
                trailing = last_move <= a + 1e-3
                path = tail_move(p, pl, a + 0.05, b) if trailing else out_back(p, pl, a + 0.05, b - 0.05)
                if not path and not trailing:      # tight spots (deny before the throw-in): small steps, 0.75 m clear
                    global CLEAR_MIN
                    CLEAR_MIN = 0.75
                    path = out_back(p, pl, a + 0.05, b - 0.05)
                    CLEAR_MIN = 0.9
                if not path:
                    log.append(f'{pl} {a:.2f}-{b:.2f} kept (no clear path)')
                    continue
                if trailing:
                    end = path[-1]
                    p['tracks'][pl] = [k for k in tr if k[0] < a + 0.05 - 1e-6] + [[round(a + 0.05, 4), *[round(v, 4) for v in interp(tr, a + 0.05)]]] + \
                        [[round(t, 4), round(x, 4), round(y, 4)] for t, x, y in path] + ([[round(p['duration'], 4), round(end[1], 4), round(end[2], 4)]] if end[0] < p['duration'] - 1e-6 else [])
                else:
                    p['tracks'][pl] = splice(tr, a + 0.05, b - 0.05, path)
                log.append(f"{pl} {a:.2f}-{b:.2f} {'tail' if trailing else 'steps'}")
                changed = True
        if not changed:
            break
    p.setdefault('learnMeta', {})['v6alive'] = log
    json.dump(p, open(f, 'w'), indent=1)
    return log


if __name__ == '__main__':
    for pid in sys.argv[1:]:
        pid = pid if pid.startswith('e2al6-') else 'e2al6-' + pid
        lg = process(pid)
        print(pid, len(lg), '; '.join(lg))
