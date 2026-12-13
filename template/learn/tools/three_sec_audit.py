#!/usr/bin/env python3
"""E2A Learn - FIBA 3-second audit (added 13 Dec 2026, E2AL-001 V4, audit finding F-016).

For every attacker: the longest continuous stay in the restricted area (lane |x| <= 2.45 m, baseline to the
free-throw line y <= 5.8 m) while the offence controls a live ball (a hold or a pass by an attacker). A foot on the
line counts as inside, so the body centre is tested with a margin (default 0.10 m). The count stops at the release of
a shot / layup (shooting exception) and restarts only after the player leaves the area.

  python3 learn/tools/three_sec_audit.py tactical/plays/e2al-*.json [--limit 2.8] [--margin 0.10] [--json out.json]
Exit code 1 when any streak is above --limit (default 2.8 s: FIBA allows < 3 s, keep a safety margin).
"""
import json, sys, os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from validate import pos, OFF  # noqa: E402


def control_windows(pl):
    """[(t0, t1)] with the offence controlling the ball (holds and passes by attackers, until a shot / layup release)"""
    W = []
    for e in pl['ball']:
        if e['type'] == 'hold' and e.get('player', '').startswith('O'):
            W.append((e['from'], e['to']))
        elif e['type'] == 'pass' and e['from'].startswith('O') and not e.get('intercept'):
            W.append((e['t0'], e['t1']))
    return W


def audit(pl, margin=0.10, dt=0.02):
    W = control_windows(pl)
    ctl = lambda t: any(a - 1e-6 <= t <= b + 1e-6 for a, b in W)
    D = pl['duration']
    n = int(D / dt) + 1
    out = {}
    for o in OFF:
        best, cur, start, bstart = 0.0, 0.0, None, None
        for i in range(n):
            t = i * dt
            x, y = pos(pl, o, t)
            inside = abs(x) <= 2.45 + margin and y <= 5.8 + margin
            if not inside:
                cur, start = 0.0, None
                continue
            if ctl(t):
                if start is None:
                    start = t
                cur += dt
                if cur > best:
                    best, bstart = cur, start
        out[o] = {'max_s': round(best, 2), 'from': None if bstart is None else round(bstart, 2)}
    return out


def main():
    a = sys.argv[1:]
    lim = float(a[a.index('--limit') + 1]) if '--limit' in a else 2.8
    mg = float(a[a.index('--margin') + 1]) if '--margin' in a else 0.10
    js = a[a.index('--json') + 1] if '--json' in a else None
    files = [f for i, f in enumerate(a) if f.endswith('.json') and (i == 0 or a[i - 1] != '--json')]
    rep, bad = {}, 0
    for f in sorted(files):
        pl = json.load(open(f))
        r = audit(pl, mg)
        worst = max(r.items(), key=lambda kv: kv[1]['max_s'])
        ok = worst[1]['max_s'] <= lim
        bad += not ok
        rep[pl['id']] = {'pass': ok, 'worst': worst[0], **{k: v for k, v in r.items()}}
        print(f"{'PASS' if ok else 'FAIL'} {pl['id']:22s} worst {worst[0]} {worst[1]['max_s']:5.2f} s (from t={worst[1]['from']})")
    if js:
        json.dump({'limit_s': lim, 'margin_m': mg, 'plays': rep}, open(js, 'w'), indent=1)
    print(f"{len(files) - bad}/{len(files)} PASS (limit {lim} s)")
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
