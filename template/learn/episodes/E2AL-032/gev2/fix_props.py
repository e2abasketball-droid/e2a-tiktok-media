#!/usr/bin/env python3
"""E2AL-032 V3 (copy of E2AL-034-gev2/fix_props.py, media dddd2024; 25 Dec 2026): attackers parked ON the 3-point line move behind it.

The V2 plays park the corners at |x| 6.85 (corner line 6.60) and, in three plays, leave an attacker standing just inside
the arc after an action (full O1 6.66 m, r4 O2 6.57 m = he CATCHES the "move it on" pass there, reloc O3 6.58 m). The new
bodies draw feet and lines sharply, so the feet sit on the line (same finding as 017/042/051). A plays.py re-run does not
reproduce the V2 props bit for bit (041), so this is a props post-pass:

every hold of an O player (speed < 0.6 m/s for >= 0.3 s) whose distance to the line is in [-0.35, CLEAR) m moves straight
out (radial on the arc, along x in the corner) to CLEAR behind the line; the offset blends in/out over 0.6 s around the
hold (smoothstep), so timing, catches, passes and the defence are unchanged. ov3 openSpace spots on the line follow.

Also (2D layer): in Mistake #5 the "4 v 3" chip (top centre) opened 0.1 s after the big MISTAKE #5 stamp, so the two
overlapped for 1.7 s (inherited from V2). The stamp now holds 0.55 s (others 1.4 s) and the chip opens when it has gone
(272.25 s); the chip still drains and turns red at the same "gone" second (273.252 s, on "The four on three is gone").

  python3 learn/episodes/E2AL-032/gev2/fix_props.py learn/episodes/E2AL-032/e2al032.props.json learn/episodes/E2AL-032/gev2/e2al032.gev3.props.json     (from template/)
"""
import json, math, sys

BASKET_Y = 1.575
R_ARC, X_CORNER = 6.75, 6.6
Y_BREAK = BASKET_Y + math.sqrt(R_ARC ** 2 - X_CORNER ** 2)
CLEAR_CORNER, CLEAR_ARC = 0.35, 0.22
SLOW, MIN_HOLD, BLEND, BAND = 0.6, 0.3, 0.6, -0.35
# E2AL-032: only the parked corners move (6.85 -> 6.95). The 3 arc holds the generic pass finds are actions, not parked shooters:
# ballscreen O2/O5 = the target and the screener AT the ball screen (moving them 0.4-0.5 m would change the screen against X1 and the
# showing zone defender) and g2 O2 = the target after his shot, boxed out by X1. They stay as in V2.
CORNERS_ONLY = True


def line_d(x, y):
    """signed distance to the 3-pt line (+ = behind it) and the unit vector pointing out"""
    if y <= Y_BREAK:
        return abs(x) - X_CORNER, (math.copysign(1, x), 0.0), CLEAR_CORNER
    r = math.hypot(x, y - BASKET_Y)
    return r - R_ARC, (x / r, (y - BASKET_Y) / r), CLEAR_ARC


def holds(tr):
    n, out, i = len(tr), [], 1
    sp = [0.0] + [math.hypot(tr[k][1] - tr[k - 1][1], tr[k][2] - tr[k - 1][2]) / max(tr[k][0] - tr[k - 1][0], 1e-6) for k in range(1, n)]
    sp[0] = sp[1] if n > 1 else 0
    i = 0
    while i < n:
        if sp[i] < SLOW:
            j = i
            while j + 1 < n and sp[j + 1] < SLOW:
                j += 1
            if tr[j][0] - tr[i][0] >= MIN_HOLD:
                out.append((i, j))
            i = j + 1
        else:
            i += 1
    return out


def fix_track(tr):
    moves = []
    for i, j in holds(tr):
        m = tr[(i + j) // 2]
        d, (ux, uy), clear = line_d(m[1], m[2])
        if CORNERS_ONLY and m[2] > Y_BREAK:
            continue
        if BAND <= d < clear:
            moves.append((tr[i][0], tr[j][0], (clear - d) * ux, (clear - d) * uy, (round(m[1], 2), round(m[2], 2)), round(d, 2)))
    if not moves:
        return []
    for k, (t, x, y) in enumerate(tr):
        dx = dy = 0.0
        for t0, t1, ox, oy, *_ in moves:
            if t0 <= t <= t1:
                f = 1.0
            elif t0 - BLEND < t < t0:
                u = (t0 - t) / BLEND; f = 1 - u * u * (3 - 2 * u)
            elif t1 < t < t1 + BLEND:
                u = (t - t1) / BLEND; f = 1 - u * u * (3 - 2 * u)
            else:
                f = 0.0
            dx, dy = dx + ox * f, dy + oy * f
        tr[k] = [t, round(x + dx, 4), round(y + dy, 4)]
    return moves


def main(src, out):
    p = json.load(open(src))
    n = 0
    for pid, play in p['episode']['plays'].items():
        for who, tr in play['tracks'].items():
            if who.startswith('O'):
                for mv in fix_track(tr):
                    n += 1
                    print(f'{pid:6s} {who} {mv[0]:5.2f}-{mv[1]:5.2f}s at {mv[4]} d {mv[5]:+.2f} -> +{mv[2]:+.2f},{mv[3]:+.2f}')
    for shot in p['episode']['shots']:
        for it in shot.get('ov3') or []:
            a = it.get('at')
            if it.get('type') == 'openSpace' and a:
                d, (ux, uy), clear = line_d(a[0], a[1])
                if BAND <= d < clear:
                    it['at'] = [round(a[0] + (clear - d) * ux, 3), round(a[1] + (clear - d) * uy, 3)]
    # adv chip vs big verdict stamp (both top centre): the stamp leaves at from + hold + 0.35 s
    for v in [i for i in p['learn'] if i['type'] == 'verdict']:
        for a in [i for i in p['learn'] if i['type'] == 'adv']:
            if v['from'] <= a['from'] < v['from'] + v.get('hold', 1.4) + 0.35:
                v['hold'] = 0.55
                a['from'] = round(v['from'] + v['hold'] + 0.45, 3)
                assert a['from'] < a.get('gone', a['to']) - 0.8, a
                print(f"verdict {v['label']} hold 0.55 s; adv chip from {a['from']} (gone {a.get('gone')})")
    json.dump(p, open(out, 'w'))
    print(f'{n} holds moved -> {out}')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
