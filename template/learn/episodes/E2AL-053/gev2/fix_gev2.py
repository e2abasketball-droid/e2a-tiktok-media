#!/usr/bin/env python3
"""E2AL-053 gev2 remake: two picture fixes applied to the Learn props before the bridge.

1) SPOTS: move attackers who stand ON the 3-point line to a real spot behind it.
2) PINS: on the new engine every pin (ov3 call pins AND shot.screen teaching pins) is drawn over the same head, so two pins
   of the same player that overlap in time print on top of each other (seen 2:26 "FLASH!" over "NO HAND-OFF: GOES WITH HIM").
   Rule: the screen pin (the label the narration teaches) wins; an ov3 call pin of that player is clipped to the part outside
   the screen window (kept only if >= MIN_PIN s). Between two pins of the same kind, the earlier ends GAP_PIN s before the next
   starts (dropped if shorter than MIN_PIN).

Owner rule (Learn remake 031-060): a perimeter player must stand behind the line, not on it (042 found corners at sx 6.7,
line at 6.6). In 053 the matchup kit parks corners at |x| 6.55-6.75 and some wings 0.1-0.25 m inside the arc.

Only HELD spots are moved (the attacker stays within 6 cm for >= 0.4 s) when the spot is between 0.35 m inside and 0.28 m
outside the line. The spot is pushed straight out to GAP metres behind the line (corner: |x| = 6.6 + GAP, arc: r = 6.75 + GAP),
and the offset fades in/out over FADE seconds of the neighbouring keys, so cuts that cross the line keep their path.
Engine coords: basket (0, 1.575), corner line |x| 6.6 below y 2.99, arc r 6.75 above.

usage: fix_gev2.py <props.json> <out.json> [--report r.json]
"""
import json, math, sys, argparse

BASKET_Y = 1.575
GAP = 0.30
FADE = 0.45
BAND = (-0.35, 0.28)       # gap (m outside the line) of the held spots we move


def gap_and_target(x, y):
    """metres outside the 3-pt line (negative = inside) and the spot GAP m behind it"""
    if y < 2.99:
        g = abs(x) - 6.6
        tx = math.copysign(6.6 + GAP, x)
        return g, (tx, y)
    dx, dy = x, y - BASKET_Y
    r = math.hypot(dx, dy)
    g = r - 6.75
    k = (6.75 + GAP) / r
    return g, (dx * k, BASKET_Y + dy * k)


def fix_track(kf):
    n = len(kf)
    off = [[0.0, 0.0] for _ in range(n)]
    w = [0.0] * n
    moved = []
    i = 0
    while i < n:
        j = i
        while j + 1 < n and math.hypot(kf[j + 1][1] - kf[i][1], kf[j + 1][2] - kf[i][2]) < 0.06:
            j += 1
        if kf[j][0] - kf[i][0] >= 0.4:
            x, y = kf[i][1], kf[i][2]
            g, (tx, ty) = gap_and_target(x, y)
            if BAND[0] < g < BAND[1]:
                ox, oy = tx - x, ty - y
                t0, t1 = kf[i][0], kf[j][0]
                for m in range(n):
                    t = kf[m][0]
                    if t0 <= t <= t1:
                        a = 1.0
                    elif t0 - FADE < t < t0:
                        a = 1 - (t0 - t) / FADE
                    elif t1 < t < t1 + FADE:
                        a = 1 - (t - t1) / FADE
                    else:
                        continue
                    if a > w[m]:
                        w[m] = a
                        off[m] = [ox, oy]
                moved.append({'from': [round(x, 2), round(y, 2)], 'to': [round(tx, 2), round(ty, 2)],
                              'gap_before': round(g, 2), 't': [round(t0, 2), round(t1, 2)]})
        i = j + 1
    out = [[k[0], round(k[1] + off[m][0] * w[m], 4), round(k[2] + off[m][1] * w[m], 4)] + list(k[3:])
           for m, k in enumerate(kf)]
    return out, moved


MIN_PIN = 0.5
GAP_PIN = 0.12


def fix_pins(shot):
    """returns a list of changes; edits shot['ov3'] and shot['screen'] in place"""
    changes = []
    ov = [o for o in shot.get('ov3', []) if o.get('type') == 'pin']
    sc = [o for o in (shot.get('screen') or []) if o.get('type') == 'pin']
    drop = set()

    def chain(pins):
        by = {}
        for o in pins:
            by.setdefault(o.get('player'), []).append(o)
        for lst in by.values():
            lst.sort(key=lambda o: o.get('from', 0))
            for a, b in zip(lst, lst[1:]):
                if id(a) in drop:
                    continue
                if a.get('to', 1e9) > b.get('from', 0) - GAP_PIN:
                    new_to = b.get('from', 0) - GAP_PIN
                    if new_to - a.get('from', 0) < MIN_PIN:
                        drop.add(id(a)); changes.append(f"drop {a['player']} '{a['text']}' (inside '{b['text']}')")
                    else:
                        changes.append(f"{a['player']} '{a['text']}' to {a.get('to')} -> {round(new_to, 3)} (next '{b['text']}')")
                        a['to'] = round(new_to, 3)
    chain(sc)
    for o in ov:
        for w in sc:
            if w.get('player') != o.get('player') or id(w) in drop:
                continue
            f, t, wf, wt = o.get('from', 0), o.get('to', 1e9), w.get('from', 0), w.get('to', 1e9)
            if f >= wt + GAP_PIN or t <= wf - GAP_PIN:
                continue
            before = (f, wf - GAP_PIN) if wf - GAP_PIN - f >= MIN_PIN else None
            after = (wt + GAP_PIN, t) if t - (wt + GAP_PIN) >= MIN_PIN else None
            part = before or after
            if part is None:
                drop.add(id(o)); changes.append(f"drop {o['player']} '{o['text']}' (under '{w['text']}')"); break
            changes.append(f"{o['player']} '{o['text']}' {f}-{t} -> {round(part[0], 3)}-{round(part[1], 3)} (around '{w['text']}')")
            o['from'], o['to'] = round(part[0], 3), round(part[1], 3)
    chain([o for o in ov if id(o) not in drop])
    shot['ov3'] = [o for o in shot.get('ov3', []) if id(o) not in drop]
    if shot.get('screen'):
        shot['screen'] = [o for o in shot['screen'] if id(o) not in drop]
    return changes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('props')
    ap.add_argument('out')
    ap.add_argument('--report')
    a = ap.parse_args()
    p = json.load(open(a.props))
    rep = {}
    for pid_play, play in p['episode']['plays'].items():
        for pid, kf in play['tracks'].items():
            if not pid.startswith('O'):
                continue
            new, moved = fix_track(kf)
            if moved:
                play['tracks'][pid] = new
                rep.setdefault(pid_play, {})[pid] = moved
    pins = {}
    for shot in p['episode']['shots']:
        ch = fix_pins(shot)
        if ch:
            pins[shot['id']] = ch
    rep['_pins'] = pins
    json.dump(p, open(a.out, 'w'))
    n = sum(len(v) for k, d in rep.items() if k != '_pins' for v in d.values())
    print(f'fix_spots: {n} held spots moved behind the line in {len(rep)} plays')
    print(f"fix_pins: {sum(len(v) for v in pins.values())} pin changes in {len(pins)} shots")
    for k, ch in pins.items():
        for c in ch:
            print(f'  {k:16s} {c}')
    for k, d in rep.items():
        if k == '_pins':
            continue
        for pid, mv in d.items():
            for m in mv:
                print(f'  {k:22s} {pid} {m["from"]} -> {m["to"]} (was {m["gap_before"]:+.2f} m, t {m["t"]})')
    if a.report:
        json.dump(rep, open(a.report, 'w'), indent=1)


if __name__ == '__main__':
    main()
