#!/usr/bin/env python3
"""E2A Learn: audit of floor SPOTS (openSpace discs / gold circles) against the play actually rendered.

Born from the E2AL-001 V5 review (15 Dec 2026): two gold circles that show where attacker 5 goes were drawn on the
mirrored side of the court (2:31 and 4:42), under a defender. Cause: their coordinates were typed by hand in the coach
frame instead of being read from the play, and the sign of x was flipped (coach x = -engine x). The generator now derives
player spots from the play tracks (_gen helper spot()); this audit makes the error class detectable on ANY episode.

For each openSpace in a shot that has a play (props embed the plays, engine frame):
  * DESTINATION check (gold spots, not in --concept): some attacker must stand on the spot (<= --tol m) at some time
    between the spot's appearance and the end of the shot (the spot shows where a player goes or stands).
  * DEFENDER check (gold spots): no defender may stand on the spot (< --dtol m) while it is visible, unless an attacker
    is closer than him at that moment (spot is then about the attacker, e.g. a contested catch).
  * Red spots (defence errors) are only listed.
Concept spots (e.g. chapter "weak spots": high post, gaps, weak side, short corner, baseline = AREAS, not a player's
destination) are skipped with --concept <shot id> (repeatable); list them by hand after checking their side.

  python3 learn/tools/spot_audit.py learn/episodes/E2AL-001/e2al001.props.json --concept 02-spots [--json out.json]
Exit code 1 if any check fails.
"""
import argparse, json, math, sys


def pos(tr, t):
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / (b[0] - a[0]) if b[0] > a[0] else 0.0
            return a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f
    a = tr[-1] if t > tr[-1][0] else tr[0]
    return a[1], a[2]


def play_t(rm, loc):
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if a <= loc <= b:
            return pa + (pb - pa) * (loc - a) / (b - a) if b > a else pa
    return rm[-1][1] if loc > rm[-1][0] else rm[0][1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('props')
    ap.add_argument('--concept', action='append', default=[])
    ap.add_argument('--tol', type=float, default=0.6)
    ap.add_argument('--dtol', type=float, default=1.0)
    ap.add_argument('--json')
    a = ap.parse_args()
    e = json.load(open(a.props))['episode']
    shots = e['shots']
    rows, bad = [], 0
    for i, s in enumerate(shots):
        if not s.get('play') or s['play'] not in e['plays']:
            continue
        tracks = e['plays'][s['play']]['tracks']
        end = (shots[i + 1]['at'] - s['at']) if i + 1 < len(shots) else max((o.get('to') or 0) for o in s['ov3'])
        for o in s['ov3']:
            if o['type'] != 'openSpace':
                continue
            cx, cy = o['at']
            gold = (o.get('color') or '#C9A24D').upper() == '#C9A24D'
            n = 40
            vis = [o['from'] + (o['to'] - o['from']) * k / n for k in range(n + 1)]
            dest = [o['from'] + (max(end, o['to']) - o['from']) * k / n for k in range(n + 1)]
            near_o = min((math.hypot(*(p - q for p, q in zip(pos(tr, play_t(s['remap'], l)), (cx, cy)))), pid)
                         for l in dest for pid, tr in tracks.items() if pid.startswith('O'))
            worst_x = None
            for l in vis:
                t = play_t(s['remap'], l)
                d = {pid: math.hypot(*(p - q for p, q in zip(pos(tr, t), (cx, cy)))) for pid, tr in tracks.items()}
                dx = min((v, k) for k, v in d.items() if k.startswith('X'))
                do = min(v for k, v in d.items() if k.startswith('O'))
                if dx[0] < a.dtol and dx[0] < do and (worst_x is None or dx[0] < worst_x[0]):
                    worst_x = (dx[0], dx[1], round(s['at'] + l, 2))
            kind = 'concept' if s['id'] in a.concept else ('red' if not gold else 'player')
            ok = True
            if kind == 'player':
                ok = near_o[0] <= a.tol and worst_x is None
            bad += not ok
            r = {'shot': s['id'], 'play': s['play'], 'from': round(s['at'] + o['from'], 2), 'to': round(s['at'] + o['to'], 2),
                 'coach': [round(-cx, 2), round(cy, 2)], 'kind': kind, 'attacker': near_o[1], 'attacker_dist': round(near_o[0], 2),
                 'defender_on_spot': worst_x, 'pass': ok}
            rows.append(r)
            print(('PASS ' if ok else 'FAIL ') + f"{r['from']:7.2f}-{r['to']:7.2f} {s['id']:12s} {kind:7s} coach=({-cx:+.2f},{cy:.2f}) "
                  f"attacker {near_o[1]} {near_o[0]:.2f} m" + (f"  DEFENDER {worst_x[1]} {worst_x[0]:.2f} m @ {worst_x[2]} s" if worst_x else ''))
    print(f"{len(rows)} spots, {bad} FAIL")
    if a.json:
        json.dump({'spots': rows, 'fail': bad}, open(a.json, 'w'), indent=1)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
