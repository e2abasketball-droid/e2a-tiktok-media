#!/usr/bin/env python3
"""Offensive 3-second check (FIBA half court) for E2A Learn plays and edits.

Restricted area (coach/engine frame, y from the baseline): |x| < 2.45 + M and y < 5.8 + M, M = 0.15 m body margin
(a player standing at |x| >= 2.6 or y >= 5.95 is out). The count runs while the offence controls the ball, resets the
moment the player is out, and stops for good once the player releases a shot / layup (act of shooting) or the ball is
stolen. Gate: < LIMIT (2.8 s) of continuous lane time.

  python3 learn/tools/three_sec.py PLAY_ID_PREFIX [--props props.json] [--limit 2.8] [--json out.json]
    - per play (whole play time) and, with --props, per shot (only the play time the shot actually shows: the remap).
"""
import argparse, glob, json, os, sys

T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LX, LY, M = 2.45, 5.8, 0.15
DT = 0.02


def interp(tr, t):
    if t <= tr[0][0]:
        return tr[0][1], tr[0][2]
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            f = 0 if b[0] == a[0] else (t - a[0]) / (b[0] - a[0])
            return a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f
    return tr[-1][1], tr[-1][2]


def in_lane(x, y):
    return abs(x) < LX + M and y < LY + M


def stops(play):
    """per player: time after which his count can no longer run (shot / layup release, steal = no team control)"""
    end = play['duration']
    stop_all = end
    per = {}
    for e in play['ball']:
        if e['type'] in ('shot', 'layup'):
            per[e['player']] = min(per.get(e['player'], end), e['t0'])
            stop_all = min(stop_all, e['t0'] + 0.01)
        if e['type'] == 'pass' and str(e.get('to', '')).startswith('X'):
            stop_all = min(stop_all, e['t0'])
    return per, stop_all


def lane_runs(play, t_lo=0.0, t_hi=None):
    """{player: [(t_in, t_out, secs)]} continuous lane stays within [t_lo, t_hi] of play time"""
    t_hi = play['duration'] if t_hi is None else t_hi
    per, stop_all = stops(play)
    out = {}
    for pid, tr in play['tracks'].items():
        if not pid.startswith('O'):
            continue
        lim = min(per.get(pid, 9e9), stop_all, t_hi)
        runs, t0, t = [], None, t_lo
        while t <= lim + 1e-9:
            x, y = interp(tr, t)
            if in_lane(x, y):
                t0 = t if t0 is None else t0
            elif t0 is not None:
                runs.append((round(t0, 2), round(t, 2), round(t - t0, 2)))
                t0 = None
            t += DT
        if t0 is not None:
            runs.append((round(t0, 2), round(lim, 2), round(lim - t0, 2)))
        if runs:
            out[pid] = runs
    return out


def flashes(play, runs):
    """passes caught inside the lane: (receiver, catch t, seconds in the lane before the catch). Gate <= 1.5 s."""
    out = []
    for e in play['ball']:
        if e['type'] != 'pass' or not str(e['to']).startswith('O'):
            continue
        for r in runs.get(e['to'], []):
            if r[0] - 1e-6 <= e['t1'] <= r[1] + 1e-6:
                out.append((e['to'], e['t1'], round(e['t1'] - r[0], 2)))
    return out


G, REL = 9.81, 2.3


def apexes(play):
    """overhead passes: flight time and the v33 gravity-arc apex estimate (release/catch ~2.3 m + g T^2 / 8)"""
    return [(e['from'], e['to'], e['t0'], round(e['t1'] - e['t0'], 3), round(REL + G * (e['t1'] - e['t0']) ** 2 / 8, 2))
            for e in play['ball'] if e['type'] == 'pass' and e.get('style') == 'overhead']


def worst(runs):
    best = (None, 0.0, None)
    for pid, rr in runs.items():
        for r in rr:
            if r[2] > best[1]:
                best = (pid, r[2], r)
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('prefix')
    ap.add_argument('--props')
    ap.add_argument('--limit', type=float, default=2.8)
    ap.add_argument('--json')
    a = ap.parse_args()
    plays = {os.path.basename(f)[:-5]: json.load(open(f)) for f in sorted(glob.glob(os.path.join(T, 'tactical', 'plays', a.prefix + '*.json')))}
    rep, bad = {'plays': {}, 'shots': {}}, 0
    print(f'== plays (whole play time), limit {a.limit} s')
    for k, p in plays.items():
        runs = lane_runs(p)
        pid, s, r = worst(runs)
        fl = flashes(p, runs)
        late = [f for f in fl if f[2] > 1.5]
        ok = s < a.limit and not late
        bad += not ok
        rep['plays'][k] = {'player': pid, 'secs': s, 'run': r, 'flash_catches': fl, 'apex': apexes(p), 'ok': ok}
        print(f"{'OK  ' if ok else 'FAIL'} {k:26s} {pid or '-':3s} {s:5.2f} s {r or ''}"
              + (f"  flash catches {fl}" if fl else '') + (f"  overhead apex {[x[4] for x in apexes(p)]}" if apexes(p) else ''))
    if a.props:
        d = json.load(open(a.props))
        shots = d['episode']['shots']
        print(f'== shots (play time shown on screen), limit {a.limit} s')
        for sh in shots:
            k = sh['play']
            if k not in plays:
                continue
            rm = sh['remap']
            lo, hi = min(r[1] for r in rm), max(r[1] for r in rm)
            pid, s, r = worst(lane_runs(plays[k], lo, hi))
            ok = s < a.limit
            bad += not ok
            rep['shots'][sh['id']] = {'play': k, 'at': sh['at'], 'shown': [round(lo, 2), round(hi, 2)], 'player': pid, 'secs': s, 'ok': ok}
            if not ok or s > 2.0:
                mm, ss = divmod(float(sh['at']), 60)
                print(f"{'OK  ' if ok else 'FAIL'} {sh['id']:18s} {int(mm):02d}:{ss:04.1f} {k:24s} {pid or '-':3s} {s:5.2f} s")
    rep['fails'] = bad
    if a.json:
        json.dump(rep, open(a.json, 'w'), indent=1)
    print('FAILS', bad)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
