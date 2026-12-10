#!/usr/bin/env python3
"""E2A LEARN - Iverson cut screen validator (2026-12-10, E2AL-041). Additive to validate_man.py.

For every elbow screen recorded by learn/lib/iverson.py:
  stationary         the screener <= 0.35 m/s from t_set (+0.05) until the screen ends (legal screens)
  time and distance  his target defender is >= td_min (2 normal steps, 1.6 m) from him when the screen is set
  shoulder to shoulder  the cutter's centre passes within close_max (1.25 m) of the screener's centre
A failing check is only accepted in a play that shows that mistake (an illegal screen, or learnMeta.iverson.wide).
  python3 learn/lib/validate_iverson.py tactical/plays/e2al41-*.json
"""
import json, sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate import pos, dist  # noqa: E402


def speed(pl, pid, t, w=0.1):
    return dist(pos(pl, pid, t - w / 2), pos(pl, pid, t + w / 2)) / w


def check(pl):
    R = []
    iv = pl.get('learnMeta', {}).get('iverson')
    if not iv:
        return R
    for s in iv['screens']:
        tag = f"{pl['id']} {s['label']} {s['screener']}"
        if s['legal']:
            ts = [s['t_set'] + 0.05 + i * 0.05 for i in range(int((s['t_off'] - s['t_set'] - 0.1) / 0.05) + 1)]
            vm = max([0.0] + [speed(pl, s['screener'], t) for t in ts])
            R.append({'check': f'{tag}: stationary {vm:.2f} m/s', 'pass': vm <= 0.35})
        R.append({'check': f"{tag}: time and distance at set {s['td_at_set']:.2f} m (>= {iv['td_min']})",
                  'pass': s['td_at_set'] >= iv['td_min'] or not s['legal']})
        if not s.get('used', True):
            continue
        ok = s['cutter_closest'] <= iv['close_max']
        R.append({'check': f"{tag}: cutter closest {s['cutter_closest']:.2f} m (<= {iv['close_max']})" + ('' if ok else ' TAUGHT WIDE' if iv.get('wide') else ''),
                  'pass': ok or iv.get('wide', False)})
    return R


if __name__ == '__main__':
    allr = []
    for f in sys.argv[1:]:
        allr += check(json.load(open(f)))
    for r in allr:
        if not r['pass'] or '-v' in sys.argv:
            print(('PASS ' if r['pass'] else 'FAIL ') + r['check'])
    print(f"{sum(r['pass'] for r in allr)}/{len(allr)} Iverson screen checks pass")
    sys.exit(0 if all(r['pass'] for r in allr) else 1)
