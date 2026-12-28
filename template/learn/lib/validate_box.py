#!/usr/bin/env python3
"""E2A LEARN - box-and-one (hybrid zone + chaser) validator (additive, 2026-12-10, E2AL-032). Runs validate_man.check_man
(every generic check of validate.py + screens + 'defence active' for the CHASERS only: learnMeta.man = chasers) and adds,
until the first rebound and outside the taught-mistake windows (learnMeta.box.breaks):

  box low line    the two low defenders stay low (y <= 4.6 m)
  box top line    the top line is never behind the low line (min top y >= max low y - 0.3)
  box rim         a zone defender is always within 2.9 m of the rim
  box areas       each zone defender stays in his half (learnMeta / boxone.AREA_X, coach frame)
  chaser no swap  a chaser never changes his man (guardLog empty for chasers, outside taught-mistake windows)
  chaser attached a chaser is within 3.6 m of his man, or between his man and the rim (help line), every 0.5 s
  temporary help  every bump / show / stunt is back on its spot (<= 0.6 m) <= 2.6 s after it started
  python3 learn/lib/validate_box.py tactical/plays/e2al32-*.json [--json report.json] [-v]
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate import pos, dist  # noqa: E402
from validate_man import check_man  # noqa: E402

RIM = (0.0, 1.575)
AREA_X = {'X2': (-7.2, 1.9), 'X3': (-1.9, 7.2), 'X4': (-7.2, 3.3), 'X5': (-3.3, 7.2)}


def cpos(pl, pid, t):
    p = pos(pl, pid, t)
    return (-p[0], p[1])           # engine -> coach frame


def check_box(pl, area=None):
    R = check_man(pl)
    ck = lambda name, ok, info='': R.append({'play': pl['id'], 'check': name, 'pass': bool(ok), 'info': info})
    meta = pl.get('learnMeta', {})
    box = meta.get('box', {})
    chasers = box.get('chasers', {'X1': 'O2'})
    zone = box.get('zone', ['X2', 'X3', 'X4', 'X5'])
    area = area or AREA_X
    rebs = [e for e in pl['ball'] if e['type'] == 'reb']
    zend = rebs[0]['t0'] if rebs else pl['duration']
    brk = box.get('breaks', [])
    D = pl['duration']
    ts = [i * 0.05 for i in range(int(min(zend, D) / 0.05) + 1)]
    ts = [t for t in ts if not any(b['t0'] <= t <= b['t1'] for b in brk)]
    if len(zone) == 4:
        lows, tops = zone[2:], zone[:2]
        bad = [round(t, 2) for t in ts if max(cpos(pl, x, t)[1] for x in lows) > 4.6]
        ck('box: low defenders stay low (y <= 4.6 m)', not bad, str(bad[:3]))
        bad = [round(t, 2) for t in ts if min(cpos(pl, x, t)[1] for x in tops) < max(cpos(pl, x, t)[1] for x in lows) - 0.3]
        ck('box: top line never behind the low line', not bad, str(bad[:3]))
    bad = [round(t, 2) for t in ts if min(dist(cpos(pl, x, t), RIM) for x in zone) > 2.9]
    ck('box: a zone defender always near the rim (<= 2.9 m)', not bad, str(bad[:3]))
    for x in zone:
        if x not in area:
            continue
        lo, hi = area[x]
        bad = [round(t, 2) for t in ts if not lo <= cpos(pl, x, t)[0] <= hi]
        ck(f'box: {x} stays in his area ({lo}..{hi} m)', not bad, str(bad[:3]))
    for x, o in chasers.items():
        sw = [g for g in meta.get('guardLog', []) if g['x'] == x and not any(b['t0'] <= g['t'] <= b['t1'] for b in brk)]
        ck(f'chaser {x} never switches', not sw, str(sw[:2]))
        bad = []
        for k in range(int(D / 0.5) + 1):
            t = min(D, k * 0.5)
            if t > zend or any(b['t0'] <= t <= b['t1'] for b in brk):
                continue
            px, po = cpos(pl, x, t), cpos(pl, o, t)
            dd = dist(px, po)
            helpline = dist(px, RIM) < dist(po, RIM) + 0.3 and dd < 5.0
            if dd > 3.6 and not helpline:
                bad.append((round(t, 1), round(dd, 1)))
        ck(f'chaser {x} attached to {o} (<= 3.6 m or on his help line)', not bad, str(bad[:4]))
    for h in box.get('help', []):
        tb = h['t_back']
        d = dist(cpos(pl, h['x'], tb), h['back'])
        ck(f"temporary help {h['what']} {h['x']} @{h['t0']}: back on his spot <= 2.6 s", d <= 0.6 and tb - h["t0"] <= 2.6,
           f'{tb - h["t0"]:.2f} s, {d:.2f} m')
    return R


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    out = None
    if '--json' in sys.argv:
        out = sys.argv[sys.argv.index('--json') + 1]
        args = [a for a in args if a != out]
    allr = []
    for f in args:
        allr += check_box(json.load(open(f)))
    nf = sum(1 for r in allr if not r['pass'])
    for r in allr:
        if not r['pass'] or '-v' in sys.argv:
            print(('PASS ' if r['pass'] else 'FAIL ') + r['play'] + ' | ' + r['check'] + ' | ' + r['info'])
    print(f"{len(allr) - nf}/{len(allr)} checks pass")
    if out:
        json.dump({'pass': len(allr) - nf, 'total': len(allr), 'checks': allr}, open(out, 'w'), indent=1)
    sys.exit(1 if nf else 0)
