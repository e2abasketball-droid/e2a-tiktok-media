#!/usr/bin/env python3
"""E2A ball-handling audit (2026-12-09, E2A Learn 001 V2, owner review): finds, in play JSONs, the ball-handling errors
a coach sees at once. Detects, never edits.
  TRAVEL     a non-dribble hold during which the holder covers more ground than a legal gather allows
             (moving catch: 2 steps ~ 1.9 m from the catch; standing catch: pivot only ~ 0.45 m) before he passes / shoots
             or starts a dribble (a dribble started after > 0.45 m of movement = travel before the first bounce)
  HAND       a dribble whose hand (default right) is on the side of the nearest defender within 3 m (ball not protected)
  SHORT      a dribble with a long move and too few bounces (> 1.4 m of travel per bounce)
  POCKET     (v33) a catch / pass arm key that lands inside a live dribble and holds the ball in the pocket
  REDRIB     (2026-12-09) a dribble picked up and restarted by the same player (double dribble on screen)
  CATCH      (2026-12-09, E2AL-003) a dribble that starts ON the catch (no secured two-hand phase >= 0.25 s first):
             the engine bounces the ball within 0.25 s of the contact and it leaves the receiver's hands (playkit secure_catches)
  LAYUP      catch -> take-off of a layup with more ground than a legal gather (> 2.4 m without a dribble)
  python3 learn/tools/ballhandling_audit.py tactical/plays/x.json [...] [--json out.json]
"""
import json, math, sys


def pos(tr, t):
    if t <= tr[0][0]:
        return tr[0][1], tr[0][2]
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + u * (b[1] - a[1]), a[2] + u * (b[2] - a[2])
    return tr[-1][1], tr[-1][2]


def path(tr, t0, t1, dt=0.02):
    L, p, t = 0.0, pos(tr, t0), t0
    while t < t1 - 1e-9:
        t = min(t1, t + dt)
        q = pos(tr, t)
        L += math.dist(p, q)
        p = q
    return L


def speed(tr, t):
    a, b = pos(tr, t - 0.05), pos(tr, t + 0.05)
    return math.dist(a, b) / 0.1


def dribble_hand_side(play, h, t):
    """+1 = nearest defender on the handler's right (relative to the travel direction), -1 = left; distance"""
    tr = play['tracks'][h['player']]
    p = pos(tr, t)
    a, b = pos(tr, t - 0.15), pos(tr, t + 0.15)
    hx, hy = b[0] - a[0], b[1] - a[1]
    if math.hypot(hx, hy) < 0.05:          # standing: heading towards the rim
        hx, hy = -p[0], 1.575 - p[1]
    n = math.hypot(hx, hy) or 1
    hx, hy = hx / n, hy / n
    best = None
    for pid, ttr in play['tracks'].items():
        if not pid.startswith('X'):
            continue
        q = pos(ttr, t)
        d = math.dist(p, q)
        if best is None or d < best[0]:
            best = (d, pid, q)
    d, pid, q = best
    rx, ry = q[0] - p[0], q[1] - p[1]
    # engine frame: right of heading (hx, hy) is (hy, -hx)
    side = 1 if rx * hy - ry * hx > 0 else -1
    return side, d, pid


def audit(play):
    out = []
    ev = play['ball']
    trk = play['tracks']
    for i, e in enumerate(ev):
        if e['type'] != 'hold':
            continue
        tr = trk[e['player']]
        prev = ev[i - 1] if i else None
        nxt = ev[i + 1] if i + 1 < len(ev) else None
        if e.get('dribble'):
            dur = e['to'] - e['from']
            if prev is not None and prev['type'] == 'pass' and prev['to'] == e['player'] and abs(prev['t1'] - e['from']) < 1e-3:
                out.append(('CATCH', e['player'], round(e['from'], 2), round(e['to'], 2), 'dribble starts on the catch frame: secure the ball first (playkit secure_catches)'))
            # POCKET: v33 arm keys of a catch (+0.42 s 'pocket') or a pass (-0.3 s 'pocket') inside the live dribble keep
            # the ball in the chest pocket while the handler moves (renders as a travel) unless play.dribbleGuard
            if not play.get('dribbleGuard') and play.get('v33'):
                cts = [x['t1'] for x in ev if x['type'] == 'pass' and x['to'] == e['player'] and x['t1'] <= e['from'] + 1e-6]
                pts = [x['t0'] for x in ev if x['type'] == 'pass' and x['from'] == e['player'] and x['t0'] >= e['to'] - 1e-6]
                if cts and e['from'] - 0.12 <= max(cts) + 0.42 < e['to'] and e['from'] - max(cts) > 0.05:
                    out.append(('POCKET', e['player'], round(e['from'], 2), round(e['to'], 2), f"catch pocket key {max(cts) + 0.42:.2f} s overrides the dribble: ball carried, no bounce (set play.dribbleGuard)"))
                if pts and min(pts) - 0.3 < e['to'] - 0.02:
                    out.append(('POCKET', e['player'], round(e['from'], 2), round(e['to'], 2), f"pass pocket key {min(pts) - 0.3:.2f} s inside the dribble / gather after the pass key (set play.dribbleGuard)"))
            L = path(tr, e['from'], e['to'])
            n = max(1, round(dur * 2.0))
            hand = e.get('hand', 1)
            # 2026-12-09: crossovers ('cross' times, merge_dribbles) switch the hand inside one live dribble
            hand_at = lambda t: hand * (-1) ** sum(1 for c in e.get('cross', []) if c <= t)
            # side of the nearest defender over the dribble
            bad, worst = 0, None
            for k in range(1, 10):
                t = e['from'] + dur * k / 10
                side, d, pid = dribble_hand_side(play, e, t)
                if d < 3.0 and side == hand_at(t):
                    bad += 1
                    worst = worst or (round(t, 2), pid, round(d, 2))
            if bad >= 3:
                out.append(('HAND', e['player'], round(e['from'], 2), round(e['to'], 2), f"{'right' if hand_at(worst[0]) == 1 else 'left'} hand, defender on that side {worst}"))
            # REDRIBBLE (2026-12-09): a new dribble by the same player right after this one = pick-up + re-dribble on screen
            j = i + 1
            while j < len(ev) and ev[j]['type'] == 'hold' and not ev[j].get('dribble') and ev[j]['player'] == e['player'] and ev[j]['to'] - ev[j]['from'] < 0.35:
                j += 1
            if j < len(ev) and ev[j]['type'] == 'hold' and ev[j].get('dribble') and ev[j]['player'] == e['player']:
                out.append(('REDRIB', e['player'], round(e['to'], 2), round(ev[j]['from'], 2), 'dribble picked up and started again (double dribble): merge (playkit.merge_dribbles)'))
                hk = hand * (-1) ** sum(1 for c in e.get('cross', []) if c <= t)  # crossovers switch the hand (2026-12-09)
                if d < 3.0 and side == hk and all(abs(t - c) > 0.2 for c in e.get('cross', [])):
                    bad += 1
                    worst = worst or (round(t, 2), pid, round(d, 2))
            if bad >= 3:
                out.append(('HAND', e['player'], round(e['from'], 2), round(e['to'], 2), f"{'right' if hand == 1 else 'left'} hand, defender on that side {worst}"))
            if L / n > 1.4:
                out.append(('SHORT', e['player'], round(e['from'], 2), round(e['to'], 2), f'{L:.1f} m for ~{n} bounces'))
            continue
        # non-dribble hold: legal gather allowance
        caught_moving = prev is not None and prev['type'] == 'pass' and speed(tr, e['from']) > 1.2
        allow = 1.9 if caught_moving else 0.45
        L = path(tr, e['from'], e['to'])
        # a hold that continues straight into another non-dribble hold of the same player counts together
        if nxt and nxt['type'] == 'hold' and nxt['player'] == e['player'] and not nxt.get('dribble'):
            continue
        j = i
        while j > 0 and ev[j - 1]['type'] == 'hold' and ev[j - 1]['player'] == e['player'] and not ev[j - 1].get('dribble'):
            j -= 1
        t0 = ev[j]['from']
        L = path(tr, t0, e['to'])
        cm = j > 0 and ev[j - 1]['type'] == 'pass' and speed(tr, t0) > 1.2
        allow = 1.9 if cm else 0.45
        after_drib = j > 0 and ev[j - 1]['type'] == 'hold' and ev[j - 1].get('dribble')
        if after_drib:
            allow = 1.9                    # pick-up of a dribble: gather + 2 steps
        kind = nxt['type'] if nxt else 'end'
        ib = play.get('inbound') or {}
        if j == 0 and ib.get('player') == e['player'] and e['to'] <= ib.get('release', -1) + 1e-6:
            continue                       # throw-in: the inbounder may run the endline after a made basket (FIBA Art. 17, validate_pb)
        if kind == 'layup':
            if L > 2.4:
                out.append(('LAYUP', e['player'], round(t0, 2), round(e['to'], 2), f'{L:.1f} m from the catch to the take-off without a dribble'))
        elif cm and nxt and nxt.get('dribble') and L <= 0.9:
            pass                           # (2026-12-09, E2AL-003) moving catch -> dribble: the ball leaves before the 2nd step (FIBA 25.2.1)
        elif L > allow:
            what = 'before the first bounce' if (nxt and nxt.get('dribble')) else f'before the {kind}'
            out.append(('TRAVEL', e['player'], round(t0, 2), round(e['to'], 2), f'{L:.2f} m with the ball, no dribble, {what} (allowed {allow} m)'))
    return out


if __name__ == '__main__':
    files = [a for a in sys.argv[1:] if a.endswith('.json') and not a.startswith('--')]
    js = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
    files = [f for f in files if f != js]
    res = {}
    for f in files:
        p = json.load(open(f))
        r = audit(p)
        res[p['id']] = r
        for x in r:
            print(f"{p['id']:22s} {x[0]:7s} {x[1]} {x[2]}-{x[3]}  {x[4]}")
    print(f"{sum(len(v) for v in res.values())} issues in {len(files)} plays")
    if js:
        json.dump(res, open(js, 'w'), indent=1)
