#!/usr/bin/env python3
"""E2A LEARN - triangle-and-two validator (additive, 2026-12-10, E2AL-040). Runs validate_box.check_box (validate_man +
generic hybrid checks: rim, areas, temporary help) with the TRIANGLE areas, and replaces the box-and-one chaser checks
(one chaser who never switches) with the two-chaser rules:

  chasers switch only with each other   every guardLog entry is a chaser taking the OTHER target (logged switch pairs)
  targets always guarded                at every 0.5 s each target has exactly one chaser (start + switches)
  chaser attached                       each chaser is within 3.6 m of his CURRENT man, or on his help line (< 5 m)
  triangle rim                          (from check_box) a zone defender within 2.9 m of the rim
  python3 learn/lib/validate_tri.py tactical/plays/e2al40-*.json [--json report.json] [-v]
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate_box import check_box, cpos, RIM  # noqa: E402
from validate import dist  # noqa: E402
from tri2 import AREA_TRI  # noqa: E402


def check_tri(pl):
    meta = pl.get('learnMeta', {})
    box = meta.get('box', {})
    area = AREA_TRI if box.get('kind', '').startswith('triangle-and-two') and 'two high' not in box.get('kind', '') else \
        {'X3': (-7.2, 3.0), 'X4': (-3.0, 7.2), 'X5': (-7.2, 7.2)}
    R = [r for r in check_box(pl, area=area) if not r['check'].startswith('chaser ')]
    ck = lambda name, ok, info='': R.append({'play': pl['id'], 'check': name, 'pass': bool(ok), 'info': info})
    start = dict(box.get('chasers', {}))
    targets = set(start.values())
    log = sorted(meta.get('guardLog', []), key=lambda g: g['t'])
    bad = [g for g in log if g['x'] not in start or g['o'] not in targets]
    ck('chasers switch only with each other (never a zone defender)', not bad, str(bad[:2]))
    brk = box.get('breaks', [])
    rebs = [e for e in pl['ball'] if e['type'] == 'reb']
    zend = rebs[0]['t0'] if rebs else pl['duration']
    D = pl['duration']
    miss, far = [], []
    for k in range(int(D / 0.5) + 1):
        t = min(D, k * 0.5)
        cur = dict(start)
        for g in log:
            if g['t'] <= t:
                cur[g['x']] = g['o']
        if sorted(cur.values()) != sorted(targets):
            miss.append(round(t, 1))
        if t > zend or any(b['t0'] <= t <= b['t1'] for b in brk):
            continue
        for x, o in cur.items():
            px, po = cpos(pl, x, t), cpos(pl, o, t)
            dd = dist(px, po)
            helpline = dist(px, RIM) < dist(po, RIM) + 0.3 and dd < 5.0
            screened = any(sc.get('hit') and sc['target'] == x and sc.get('contact') is not None
                           and sc['contact'] <= t <= sc['contact'] + 1.8 for sc in meta.get('screens', []))
            if dd > 3.6 and not helpline and not (screened and dd < 6.0):
                far.append((x, o, round(t, 1), round(dd, 1)))
    ck('both targets always guarded by one chaser', not miss, str(miss[:4]))
    ck('chasers attached to their current man (<= 3.6 m or help line)', not far, str(far[:4]))
    return R


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    out = None
    if '--json' in sys.argv:
        out = sys.argv[sys.argv.index('--json') + 1]
        args = [a for a in args if a != out]
    allr = []
    for f in args:
        allr += check_tri(json.load(open(f)))
    nf = sum(1 for r in allr if not r['pass'])
    for r in allr:
        if not r['pass'] or '-v' in sys.argv:
            print(('PASS ' if r['pass'] else 'FAIL ') + r['play'] + ' | ' + r['check'] + ' | ' + r['info'])
    print(f"{len(allr) - nf}/{len(allr)} checks pass")
    if out:
        json.dump({'pass': len(allr) - nf, 'total': len(allr), 'checks': allr}, open(out, 'w'), indent=1)
    sys.exit(1 if nf else 0)
