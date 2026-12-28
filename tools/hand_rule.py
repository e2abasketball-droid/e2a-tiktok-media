#!/usr/bin/env python3
"""E2A dribbling-hand rule (owner, 28 Dec 2026, Learn 007 V6 brief point 1).

Every dribble hold of a play JSON gets an explicit `hand` (+1 right, -1 left) and `cross` (times of the changes of hands),
which the ball refit of Graphics Engine V3 (tools/gev2/ball/refit.py sides()/natural()) and the V3.3 bake honour:
the changes of hands become animated crossover bounces in front of the knees, never an instant switch through the body.

Rule, seen from the dribbler (he faces the basket; x > 0 of the engine is HIS left):
  1. drive to his left  -> left hand; drive to his right -> right hand (lateral share of the run >= LAT).
  2. straight at the rim, standing, or going away -> the hand away from the nearest defender (ball protected by the body).
  3. a hand lasts at least MIN_SEG s (no flip-flop); a change happens at least LEAD s before the new direction,
     never in the first or last GUARD s of the hold.
A hold with "handRule": false (or a play with "handRule": false) keeps what the author wrote.

    python3 tools/hand_rule.py apply <play.json> [...]       rewrite the holds in place (prints what changed)
    python3 tools/hand_rule.py audit <play.json> [...]       only report; exit 1 if a hold disagrees with the rule
    python3 tools/hand_rule.py check <play.json> <ball.report.json>   compare the BAKED bounces (refit report) with the rule
"""
import json
import math
import sys

BASKET = (0.0, 1.575)
LAT = 0.38        # share of the speed that is sideways to call it a left/right drive
MOVING = 1.1      # m/s
MIN_SEG = 0.55
LEAD = 0.12
GUARD = 0.22
STEP = 0.05


def pos(track, t):
    if t <= track[0][0]:
        return track[0][1], track[0][2]
    for a, b in zip(track, track[1:]):
        if a[0] <= t <= b[0]:
            u = 0 if b[0] == a[0] else (t - a[0]) / (b[0] - a[0])
            return a[1] + u * (b[1] - a[1]), a[2] + u * (b[2] - a[2])
    return track[-1][1], track[-1][2]


def basis(p):
    fx, fy = BASKET[0] - p[0], BASKET[1] - p[1]
    n = math.hypot(fx, fy) or 1.0
    f = (fx / n, fy / n)
    return f, (f[1], -f[0])           # forward to the rim, HIS right


def want(play, pid, t, prev):
    """('L'|'R', why) at time t"""
    tr = play['tracks'][pid]
    p = pos(tr, t)
    a, b = pos(tr, t - 0.15), pos(tr, t + 0.15)
    v = ((b[0] - a[0]) / 0.3, (b[1] - a[1]) / 0.3)
    sp = math.hypot(*v)
    f, r = basis(p)
    fwd, lat = v[0] * f[0] + v[1] * f[1], v[0] * r[0] + v[1] * r[1]
    if sp > MOVING and abs(lat) >= LAT * sp and fwd > -0.5 * sp:
        return ('R' if lat > 0 else 'L'), 'drive %s' % ('right' if lat > 0 else 'left')
    team = next(q['team'] for q in play['players'] if q['id'] == pid)
    foes = [q['id'] for q in play['players'] if q['team'] != team and q['id'] in play['tracks']]
    best = None
    for k in foes:
        d = pos(play['tracks'][k], t)
        dx, dy = d[0] - p[0], d[1] - p[1]
        dist = math.hypot(dx, dy)
        if best is None or dist < best[0]:
            best = (dist, dx * r[0] + dy * r[1])
    if best and best[0] < 2.6 and abs(best[1]) > 0.15:
        return ('L' if best[1] > 0 else 'R'), 'protect (defender %.1f m on his %s)' % (best[0], 'right' if best[1] > 0 else 'left')
    return prev, 'keep'


def plan(play, e):
    pid, t0, t1 = e['player'], e['from'], e['to']
    ts = [t0 + i * STEP for i in range(int((t1 - t0) / STEP) + 1)]
    raw, prev = [], None
    for t in ts:
        s, why = want(play, pid, t, prev)
        raw.append((t, s, why))
        prev = s or prev
    first = next((s for _, s, _ in raw if s), 'R')
    raw = [(t, s or first, w) for t, s, w in raw]
    segs = []                                           # [start, end, side]
    for t, s, _ in raw:
        if segs and segs[-1][2] == s:
            segs[-1][1] = t
        else:
            segs.append([t, t, s])
    changed = True
    while changed and len(segs) > 1:                    # drop short segments into the neighbour
        changed = False
        for i, sg in enumerate(segs):
            if sg[1] - sg[0] < MIN_SEG:
                j = i - 1 if i > 0 else i + 1
                if i == 0 and len(segs) > 1 and segs[1][1] - segs[1][0] < MIN_SEG and t1 - t0 > MIN_SEG:
                    pass
                lo, hi = min(i, j), max(i, j)
                keep = segs[j][2]
                segs[lo:hi + 1] = [[segs[lo][0], segs[hi][1], keep]]
                changed = True
                break
        merged = []
        for sg in segs:
            if merged and merged[-1][2] == sg[2]:
                merged[-1][1] = sg[1]
            else:
                merged.append(sg)
        segs = merged
    cross = []
    for sg in segs[1:]:
        c = round(max(t0 + GUARD, sg[0] - LEAD), 3)
        if c < t1 - GUARD and (not cross or c - cross[-1] >= MIN_SEG):
            cross.append(c)
    hand = 1 if segs[0][2] == 'R' else -1
    if t1 - t0 < 2 * GUARD + 0.1:
        cross = []
    why = [next(w for t, s, w in raw if t >= sg[0]) for sg in segs]
    return hand, cross, segs, why


def holds(play):
    if play.get('handRule') is False:
        return []
    return [e for e in play.get('ball', []) if e.get('type') == 'hold' and e.get('dribble') and e.get('handRule') is not False
            and e.get('player') in play.get('tracks', {})]


def side_at(e, t):
    h = e.get('hand')
    if not h:
        return None
    n = sum(1 for c in e.get('cross') or [] if c <= t)
    return 'R' if h * (-1) ** n > 0 else 'L'


def describe(segs, why):
    return ', '.join('%.2f-%.2f %s (%s)' % (a, b, s, w) for (a, b, s), w in zip(segs, why))


def main():
    cmd, files = sys.argv[1], sys.argv[2:]
    bad = 0
    if cmd == 'check':
        play, rep = json.load(open(files[0])), json.load(open(files[1]))
        for e in holds(play):
            hand, cross, segs, why = plan(play, e)
            ref = dict(e, hand=hand, cross=cross)
            for d in rep['dribbles']:
                if d['player'] != e['player'] or d['window'][1] < e['from'] or d['window'][0] > e['to']:
                    continue
                for b in d['bounces']:
                    w = side_at(ref, b['t_floor'])
                    ok = b['hands'][0] == w or b['kind'] == 'crossover' or b['hands'][1] == w
                    bad += not ok
                    print('%s %s t=%.2f hands %s %s rule %s %s' % (play['id'], e['player'], b['t_floor'], b['hands'], b['kind'], w, '' if ok else '<-- WRONG'))
        sys.exit(1 if bad else 0)
    for fn in files:
        play = json.load(open(fn))
        for e in holds(play):
            hand, cross, segs, why = plan(play, e)
            old = (e.get('hand'), e.get('cross') or [])
            same = old[0] == hand and [round(c, 2) for c in old[1]] == [round(c, 2) for c in cross]
            print('%s %s %.2f-%.2f: %s | rule hand %s cross %s | was %s %s%s' % (
                play['id'], e['player'], e['from'], e['to'], describe(segs, why), 'R' if hand > 0 else 'L', cross,
                old[0], old[1], '' if same else '  <-- CHANGE'))
            if not same:
                bad += 1
                if cmd == 'apply':
                    e['hand'] = hand
                    if cross:
                        e['cross'] = cross
                    else:
                        e.pop('cross', None)
        if cmd == 'apply':
            with open(fn, 'w') as f:
                json.dump(play, f, indent=1)
    if cmd == 'audit':
        sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
