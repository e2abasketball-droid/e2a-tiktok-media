#!/usr/bin/env python3
"""E2A Learn audit "ALL TEN PLAYERS STAY INVOLVED" (owner rule, E2AL-011 V7, 28 Dec 2026).

When the ball goes forward (a pass that gains >= GAIN m towards the attacked basket, or a dribble that gains it), nobody may
stay frozen on his old spot: in the WINDOW s after the catch (or the dribble end) every attacker and every defender that the ball left behind
(defender above the ball, attacker > 4 m behind it) must move at least MOVE m, unless the play ends first (then the window is what is left; windows < 0.8 s are not judged).

Frame: tactical play JSON (tracks [t, engine x, y], the offence attacks y = 0).

  python3 learn/tools/all_ten_audit.py template/tactical/plays/e2al11-*.json [--gain 5] [--window 2.0] [--move 0.6]
Exit 1 when a play has a frozen player.
"""
import argparse, json, math, sys


def pos(tr, t):
    if t <= tr[0][0]:
        return tr[0][1], tr[0][2]
    for p, q in zip(tr, tr[1:]):
        if p[0] <= t <= q[0]:
            u = (t - p[0]) / max(1e-6, q[0] - p[0])
            return p[1] + u * (q[1] - p[1]), p[2] + u * (q[2] - p[2])
    return tr[-1][1], tr[-1][2]


def path_len(tr, a, b, step=0.05):
    L, t, prev = 0.0, a, pos(tr, a)
    while t < b:
        t = min(b, t + step)
        cur = pos(tr, t)
        L += math.hypot(cur[0] - prev[0], cur[1] - prev[1])
        prev = cur
    return L


def audit(d, gain=5.0, window=2.0, move=0.6):
    T, END = d['tracks'], d['duration']
    out = []
    for e in d['ball']:
        if e['type'] == 'pass' and abs(e['t0'] - (d.get('marks') or {}).get('inbound', -9)) < 1e-3:
            continue                          # the throw-in: the press is set, nobody has to run yet
        if e['type'] == 'pass':
            a, b, t = pos(T[e['from']], e['t0']), pos(T[e['to']], e['t1']), e['t1']
            what = '%s->%s' % (e['from'], e['to'])
        elif e['type'] == 'hold' and e.get('dribble') and any(k.startswith('trap') and
                                                               e['from'] <= v <= e['to'] + 0.8 for k, v in (d.get('marks') or {}).items()):
            continue                          # a dribble INTO a trap (teaching the trap): the ball is not going forward
        elif e['type'] == 'hold' and e.get('dribble'):
            a, b, t = pos(T[e['player']], e['from']), pos(T[e['player']], e['to']), e['to']
            what = 'dribble %s' % e['player']
        else:
            continue
        if a[1] - b[1] < gain:
            continue
        w = min(window, END - t)
        if w < 0.8:
            continue
        hold = [h['player'] for h in d['ball'] if h['type'] == 'hold' and h['from'] <= t + 0.3 and h['to'] >= t + 0.3]
        # frozen = does not move AND was left behind by the ball: a defender above the ball (not recovered), an attacker
        # more than 4 m behind it (not joining). A recovered defender who protects the rim, or a spaced attacker, may stand.
        def behind(k):
            y = pos(T[k], t + w)[1]
            return y > b[1] + 1.0 if k.startswith('X') else y > b[1] + 4.0
        frozen = [k for k in T if k not in hold and path_len(T[k], t, t + w) < move * w / window and behind(k)]
        if frozen:
            out.append({'t': round(t, 2), 'what': what, 'gain': round(a[1] - b[1], 1), 'window': round(w, 2), 'frozen': frozen})
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('plays', nargs='+')
    ap.add_argument('--gain', type=float, default=5.0)
    ap.add_argument('--window', type=float, default=2.0)
    ap.add_argument('--move', type=float, default=0.6)
    a = ap.parse_args()
    bad = 0
    for f in a.plays:
        d = json.load(open(f))
        r = audit(d, a.gain, a.window, a.move)
        for x in r:
            print('%-22s t=%5.2f %-14s +%4.1f m  frozen: %s' % (d['id'], x['t'], x['what'], x['gain'], ' '.join(x['frozen'])))
        bad += bool(r)
    print('ALL-TEN: %d of %d plays with frozen players' % (bad, len(a.plays)))
    sys.exit(1 if bad else 0)
