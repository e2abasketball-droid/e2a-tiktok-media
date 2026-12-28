#!/usr/bin/env python3
"""E2A LEARN - motion QC of the ten players after every pass (V7 owner review E2AL-005, 28 Dec 2026, item 9).

For each play (engine-frame play JSON), sampled at 25 Hz:
  idle      a DEFENDER standing (< 0.3 m/s) for more than 0.6 s while the action changes (ball in flight, or within 1.2 s
            after a catch / a dribble start) - "no defender standing still while the action changes"
  accel     acceleration above 10.5 m/s2 (playkit bursts peak ~10) (0.2 s window) - artificial bursts
  speed     speed above 7.2 m/s
  turn      a direction change above 100 deg in 0.2 s at more than 2.5 m/s - sudden direction changes
  stopgo    a defender braking under 0.4 m/s and accelerating again above 2.5 m/s within 1.0 s while the ball is live
            (the "stops for a second, then goes on" the owner saw in rotation 2)
Plays flagged learnMeta.flags.mistake still report (a mistake is tactical, not a licence for bad motion).

  python3 learn/tools/press_motion_qc.py tactical/plays/e2al5-*.json [--from T] [--json out.json]
"""
import argparse, json, math

DEF = ['X1', 'X2', 'X3', 'X4', 'X5']


def track_at(tr, t):
    if t <= tr[0][0]:
        return tr[0][1], tr[0][2]
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f
    return tr[-1][1], tr[-1][2]


def windows(pl):
    """times where the action changes: passes in flight, 1.2 s after catches and dribble starts"""
    W = []
    for e in pl['ball']:
        if e['type'] == 'pass':
            W.append((e['t0'], e['t1'] + 1.2))
        elif e['type'] == 'hold' and e.get('dribble'):
            W.append((e['from'], e['from'] + 1.2))
    return W


def qc(pl, t_from=0.0):
    dt = 0.04
    T = pl['duration']
    n = int(T / dt)
    W = windows(pl)
    live = lambda t: any(a <= t <= b for a, b in W)
    out = []
    for pid, tr in pl['tracks'].items():
        P = [track_at(tr, i * dt) for i in range(n + 1)]
        V = [((P[i + 1][0] - P[i - 1][0]) / (2 * dt), (P[i + 1][1] - P[i - 1][1]) / (2 * dt)) for i in range(1, n)]
        V = [V[0]] + V + [V[-1]]
        S = [math.hypot(*v) for v in V]
        k = 5
        idle0, low = None, None
        for i in range(n + 1):
            t = i * dt
            if t < t_from:
                continue
            if i >= k and i + k <= n:
                ax, ay = (V[i + k][0] - V[i - k][0]) / (2 * k * dt), (V[i + k][1] - V[i - k][1]) / (2 * k * dt)
                a = math.hypot(ax, ay)
                if a > 10.5:
                    out.append((pid, 'accel', round(t, 2), round(a, 1)))
                if S[i - k] > 2.5 and S[i + k] > 2.5:
                    c = (V[i - k][0] * V[i + k][0] + V[i - k][1] * V[i + k][1]) / (S[i - k] * S[i + k])
                    ang = math.degrees(math.acos(max(-1, min(1, c))))
                    if ang > 100:
                        out.append((pid, 'turn', round(t, 2), round(ang)))
            if S[i] > 7.2:
                out.append((pid, 'speed', round(t, 2), round(S[i], 1)))
            if pid in DEF:
                if S[i] < 0.3 and live(t):
                    idle0 = t if idle0 is None else idle0
                else:
                    if idle0 is not None and t - idle0 > 0.6:
                        out.append((pid, 'idle', round(idle0, 2), round(t - idle0, 2)))
                    idle0 = None
                if S[i] < 0.4 and live(t):
                    low = t
                if low is not None and S[i] > 2.5:
                    if t - low < 1.0 and any(S[j] > 2.5 for j in range(max(0, int(low / dt) - 25), int(low / dt))):
                        out.append((pid, 'stopgo', round(low, 2), round(t - low, 2)))
                    low = None
        if pid in DEF and idle0 is not None and T - idle0 > 0.6 and live(T - 0.05):
            out.append((pid, 'idle', round(idle0, 2), round(T - idle0, 2)))
    # collapse consecutive samples of the same flag
    res, last = [], {}
    for pid, kind, t, v in out:
        key = (pid, kind)
        if key in last and t - last[key][-1] <= 0.25:
            last[key][-1] = t
            continue
        last[key] = [t, t]
        res.append({'player': pid, 'flag': kind, 't': t, 'value': v})
    return res


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('plays', nargs='+')
    ap.add_argument('--from', dest='t_from', type=float, default=0.0)
    ap.add_argument('--json')
    a = ap.parse_args()
    rep = {}
    for f in a.plays:
        pl = json.load(open(f))
        r = qc(pl, a.t_from)
        rep[pl['id']] = r
        cnt = {}
        for x in r:
            cnt[x['flag']] = cnt.get(x['flag'], 0) + 1
        print(f"{pl['id']:<24} {cnt or 'clean'}")
        for x in r:
            print(f"    {x['player']} {x['flag']:<6} t={x['t']:<6} {x['value']}")
    if a.json:
        json.dump(rep, open(a.json, 'w'), indent=1)
