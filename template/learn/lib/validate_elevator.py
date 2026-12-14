#!/usr/bin/env python3
"""E2A LEARN - elevator screen legality validator (2026-12-10, E2AL-037). Additive to validate_man.py.

FIBA Art. 33.7: a legal screen is stationary (inside the screener's cylinder, both feet on the floor) at contact; against
a MOVING opponent time and distance apply (1 to 2 normal steps). For every door closing recorded by learn/lib/elevator.py:
  doors still        both screeners <= 0.35 m/s from the closing's t_set (+0.14 s) until each door screen ends
  time and distance  the chasing defender is >= td_min (2 normal steps, 1.6 m) from the wall when the doors are set
  no early contact   the chaser never comes within 0.9 m of a door while it is still moving
A closing that fails is only accepted in a play that declares the illegal screen (a learnMeta screen with legal False).
  python3 learn/lib/validate_elevator.py tactical/plays/e2al37-*.json
"""
import json, sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate import pos, dist  # noqa: E402


def speed(pl, pid, t, w=0.1):
    return dist(pos(pl, pid, t - w / 2), pos(pl, pid, t + w / 2)) / w


def check(pl):
    R = []
    meta = pl.get('learnMeta', {})
    el = meta.get('elevator')
    if not el:
        return R
    taught_illegal = any(not s['legal'] for s in meta.get('screens', []))
    for c in el['closings']:
        tag = f"{pl['id']} doors {c['t0']}-{c['t_set']}"
        ok_td = c['dist'] >= el['td_min']
        moving = [c['t0'] + i * 0.02 for i in range(int((c['t_set'] - c['t0']) / 0.02) + 1)]
        early = min(min(dist(pos(pl, c['chaser'], t), pos(pl, s, t)) for s in ('O4', 'O5')) for t in moving)
        ok_early = early >= 0.9
        evs = [s for s in meta.get('screens', []) if s['screener'] in ('O4', 'O5') and s['legal'] and abs(s['t_set'] - c['t_set']) < 0.3]
        vm = 0.0
        for s in evs:
            ts = [s['t_set'] + 0.05 + i * 0.05 for i in range(int((s['t_off'] - s['t_set'] - 0.1) / 0.05) + 1)]
            vm = max([vm] + [speed(pl, s['screener'], t) for t in ts])
        legal = ok_td and ok_early and vm <= 0.35
        R.append({'play': pl['id'], 'check': f'{tag}: time and distance {c["dist"]:.2f} m (>= {el["td_min"]}), '
                  f'closest while closing {early:.2f} m, doors still max {vm:.2f} m/s',
                  'pass': legal or taught_illegal, 'info': 'LEGAL' if legal else ('TAUGHT ILLEGAL (mistake clip)' if taught_illegal else 'ILLEGAL')})
    return R


if __name__ == '__main__':
    allr = []
    for f in sys.argv[1:]:
        allr += check(json.load(open(f)))
    for r in allr:
        print(('PASS' if r['pass'] else 'FAIL'), r['check'], '|', r['info'])
    print(f"{sum(r['pass'] for r in allr)}/{len(allr)} closings pass")
    sys.exit(0 if all(r['pass'] for r in allr) else 1)
