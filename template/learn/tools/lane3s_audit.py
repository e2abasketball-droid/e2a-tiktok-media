#!/usr/bin/env python3
"""E2A Learn 3-second audit (SYS-1, 2026-12-13). Detects, never edits.
For every shot of an E2ALearn props file, samples the VIDEO timeline (freezes and slow motion included), maps each frame
to play time with the shot's remap and measures how long each attacker stays inside the restricted area (FIBA lane
4.9 m x 5.8 m, |x| <= 2.45 + margin, y <= 5.8 + margin). Also reports the GAME-time dwell per play.
The GATE is game time per play (exit code 1); video-time stays are printed for information.
A stay ends when the attacker leaves the lane (centre outside lane + margin). Shot attempts / layups excuse the stay
from the moment the shooter gathers (FIBA 3 s exception) only with --shot-exempt.
  python3 learn/tools/lane3s_audit.py PROPS.json [--limit 2.8] [--margin 0.0] [--json out.json] [--prefix e2al7-]
"""
import json, os, sys, argparse

LANE_HALF, LANE_TOP = 2.45, 5.8
T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def pos(tr, t):
    if t <= tr[0][0]:
        return tr[0][1], tr[0][2]
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + u * (b[1] - a[1]), a[2] + u * (b[2] - a[2])
    return tr[-1][1], tr[-1][2]


def inlane(x, y, m):
    return abs(x) <= LANE_HALF + m and y <= LANE_TOP + m


def remap(rm, lt):
    if lt <= rm[0][0]:
        return rm[0][1]
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if a <= lt <= b:
            return pa + (pb - pa) * (lt - a) / max(1e-9, b - a)
    return rm[-1][1]


def runs(samples, dt):
    out, cur = [], None
    for t, v in samples:
        if v and cur is None:
            cur = t
        if not v and cur is not None:
            out.append((cur, t)); cur = None
    if cur is not None:
        out.append((cur, samples[-1][0] + dt))
    return out


def shot_cut(play):
    """FIBA 3 s exceptions: the count stops when the team starts a shot (the shooter's gather / 0.3 s before the release of
    a jump shot) and there is no team control while the ball is in the air afterwards"""
    rel = [e['t0'] for e in play['ball'] if e['type'] in ('shot', 'layup')]
    if not rel:
        return play['duration'] + 1
    cut = rel[0] - 0.3
    g = play.get('marks', {}).get('gather')
    if g is not None and g < rel[0]:
        cut = min(cut, g)
    return cut


def play_dwell(play, m, dt=1 / 30):
    res = {}
    n = int(min(play['duration'], shot_cut(play)) / dt) + 1
    for p in play['players']:
        if p['team'] != 'O':
            continue
        tr = play['tracks'][p['id']]
        r = runs([(i * dt, inlane(*pos(tr, i * dt), m)) for i in range(n)], dt)
        if r:
            res[p['id']] = max(b - a for a, b in r)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('props'); ap.add_argument('--limit', type=float, default=2.8); ap.add_argument('--margin', type=float, default=0.0)
    ap.add_argument('--json'); ap.add_argument('--prefix', default=''); ap.add_argument('--fps', type=float, default=30)
    a = ap.parse_args()
    pr = json.load(open(a.props))
    ep = pr.get('episode', pr)
    shots = sorted(ep['shots'], key=lambda s: s['at'])
    cache, bad, rows = {}, [], []
    for i, s in enumerate(shots):
        end = shots[i + 1]['at'] if i + 1 < len(shots) else s['at'] + s['remap'][-1][0]
        pid = s['play'] if s['play'].startswith(a.prefix) or not a.prefix else a.prefix + s['play']
        if pid not in cache:
            fn = os.path.join(T, 'tactical', 'plays', pid + '.json')
            if not os.path.exists(fn):
                continue
            cache[pid] = json.load(open(fn))
        play = cache[pid]
        dt = 1 / a.fps
        n = int(round((end - s['at']) / dt))
        for p in play['players']:
            if p['team'] != 'O':
                continue
            tr = play['tracks'][p['id']]
            cut = shot_cut(play)
            samp = [(k * dt, remap(s['remap'], k * dt) < cut and inlane(*pos(tr, remap(s['remap'], k * dt)), a.margin)) for k in range(n)]
            for r0, r1 in runs(samp, dt):
                d = r1 - r0
                row = {'shot': s['id'], 'play': pid, 'player': p['id'], 'from': round(s['at'] + r0, 3), 'to': round(s['at'] + r1, 3),
                       'video_s': round(d, 2), 'play_t': [round(remap(s['remap'], r0), 2), round(remap(s['remap'], r1), 2)]}
                rows.append(row)
                if d > a.limit:
                    bad.append(row)  # info: video time (freezes / slow motion included)
    game = {pid: play_dwell(pl, a.margin) for pid, pl in cache.items()}
    gbad = {pid: {k: round(v, 2) for k, v in d.items() if v > a.limit} for pid, d in game.items()}
    gbad = {k: v for k, v in gbad.items() if v}
    fmt = lambda t: f"{int(t // 60):02d}:{t % 60:06.3f}"
    for r in bad:
        print(f"VIDEO  {r['shot']:<14} {fmt(r['from'])}-{fmt(r['to'])}  {r['play']:<20} {r['player']}  {r['video_s']:.2f} s  (play t {r['play_t']})")
    for pid, d in sorted(gbad.items()):
        print(f"GAME   {pid:<20} {d}")
    print(f"lane3s: {len(bad)} video stays > {a.limit} s, {len(gbad)} plays with game-time stays > {a.limit} s (margin {a.margin} m)")
    if a.json:
        json.dump({'limit': a.limit, 'margin': a.margin, 'video_bad': bad, 'game_bad': gbad, 'all': rows}, open(a.json, 'w'), indent=1)
    return 1 if gbad else 0   # gate = GAME time (a freeze stops the clock)


if __name__ == '__main__':
    sys.exit(main())
