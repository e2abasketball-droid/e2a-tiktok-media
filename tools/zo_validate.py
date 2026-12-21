#!/usr/bin/env python3
"""E2A ZONE OVERLOAD (2-3 zone, step-up + double pin + baseline runner) play validator, 21 Dec 2026.
Runs every generic check of learn/lib/validate.py + the screen checks of validate_man.py (legal = stationary screener,
contact 0.6-1.3 m), drops validate_man's MAN-TO-MAN "defence active" rule (this is a zone), and adds the zone-overload rules:
  2-3 shape at the start | step-up screen on the top-left defender | X3 steps up (main) / stays home (stay) |
  both pins set BEFORE the cut starts and the cut starts after X3 commits | pinned defenders fight (never freeze) |
  cutter in bounds and in front of the endline (never behind the basket) | pass lane clear of every defender |
  open catch (claim) | at the catch nobody guards the left side of the rim | driver never beyond the arc at the pass (no three)
  python3 tools/zo_validate.py template/tactical/plays/zo-main.json template/tactical/plays/zo-stay.json [-v]
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'template', 'learn', 'lib'))
from validate_man import check_man  # noqa: E402
from validate import pos as _pos, dist  # noqa: E402


def pos(pl, pid, t):
    """coach frame (sx = metres RIGHT of the basket seen from half court); the engine track x is mirrored"""
    p = _pos(pl, pid, t)
    return [-p[0], p[1]]

RIM = (0.0, 1.575)
DEF = ['X1', 'X2', 'X3', 'X4', 'X5']


def seg_dist(p, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    L2 = vx * vx + vy * vy or 1e-9
    u = max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L2))
    return dist(p, (a[0] + u * vx, a[1] + u * vy))


def check_zo(pl):
    R = [r for r in check_man(pl) if not r['check'].startswith('defence active')]
    ck = lambda name, ok, info='': R.append({'play': pl['id'], 'check': name, 'pass': bool(ok), 'info': info})
    M = pl['marks']
    P0 = {x: pos(pl, x, 0.0) for x in DEF}
    ck('2-3 at the start: X1/X2 high (y > 6), X3/X5/X4 low (y < 3.2)',
       min(P0['X1'][1], P0['X2'][1]) > 6 and max(P0[x][1] for x in ('X3', 'X4', 'X5')) < 3.2, str({k: [round(v, 2) for v in p] for k, p in P0.items()}))
    ck('2-3 at the start: X3 left, X5 middle, X4 right', P0['X3'][0] < -2 < 2 < P0['X4'][0] and abs(P0['X5'][0]) < 1.0)
    scr = {s['kind']: s for s in pl['learnMeta']['screens']}
    ck('step-up screen by O2 on X1 (top-left)', 'stepup' in scr and scr['stepup']['screener'] == 'O2' and scr['stepup']['target'] == 'X1')
    ck('O1 uses the step-up only after it is set (>= 0.3 s)', M['USE_SCREEN'] - M['STEPUP_SET'] >= 0.3, f"{M['USE_SCREEN'] - M['STEPUP_SET']:.2f} s")
    x3a, x3b = pos(pl, 'X3', M['FORK']), pos(pl, 'X3', M['FORK'] + 1.2)
    if pl['id'] == 'zo-main':
        x3s = pos(pl, 'X3', M['X3_SET']); o1d = pos(pl, 'O1', M['DRIVE_END'])
        ck('X3 (low defender) steps FORWARD to the ball >= 0.8 m (V002: mostly toward half court, never a sideline slide)',
           dist(x3a, x3s) >= 0.8 and (x3s[1] - x3a[1]) >= abs(x3s[0] - x3a[0]), f'{dist(x3a, x3s):.2f} m, d={x3s[0]-x3a[0]:.2f},{x3s[1]-x3a[1]:.2f}')
        dball, drim = dist(x3s, o1d), dist(o1d, RIM)
        ck('X3 contains: 0.85-1.4 m from the ball and between the ball and the basket (closer to the rim than O1)',
           0.85 <= dball <= 1.4 and dist(x3s, RIM) < drim, f'ball {dball:.2f} m, rim {dist(x3s, RIM):.2f} < {drim:.2f}')
        ck('X3 is set before O1 stops (the drive slows because of the help)', M['X3_SET'] <= M['DRIVE_END'], f"{M['X3_SET']} <= {M['DRIVE_END']}")
        ck('O1 drive stays off the sideline and the baseline (x >= -4.0, y >= 4.3)', o1d[0] >= -4.0 and o1d[1] >= 4.3, str([round(v, 2) for v in o1d]))
        ck('X3 reacts to the real drive (steps after O1 turns the corner, not before)', M['X3_STEP'] >= M['USE_SCREEN'] + 0.5)
        ck('pin 1: O4 on X5 (middle)', 'pinMid' in scr and scr['pinMid']['screener'] == 'O4' and scr['pinMid']['target'] == 'X5')
        ck('pin 2: O5 on X4 (weak low)', 'pinLow' in scr and scr['pinLow']['screener'] == 'O5' and scr['pinLow']['target'] == 'X4')
        ck('both pins SET before the cut starts', M['CUT'] >= max(M['PIN_MID_SET'], M['PIN_LOW_SET']), f"cut {M['CUT']} pins {M['PIN_MID_SET']}/{M['PIN_LOW_SET']}")
        ck('the cut starts after the low defender commits (X3_STEP)', M['CUT'] >= M['X3_STEP'] + 0.5, f"{M['CUT'] - M['X3_STEP']:.2f} s")
        for x, hit in (('X5', 'pinMid_hit'), ('X4', 'pinLow_hit')):
            a, b = pos(pl, x, M[hit]), pos(pl, x, M['CATCH'])
            ck(f'{x} fights the pin (moves >= 0.5 m after contact, never frozen)', dist(a, b) >= 0.5, f'{dist(a, b):.2f} m')
        ts = [M['CUT'] + i * 0.04 for i in range(int((M['CATCH'] - M['CUT']) / 0.04) + 1)]
        ys = [pos(pl, 'O3', t)[1] for t in ts]
        ck('cutter in bounds, in front of the endline (y >= 0.45 m, never behind the basket)', min(ys) >= 0.45, f'min y {min(ys):.2f}')
        a, b = pos(pl, 'O1', M['pass']), pos(pl, 'O3', M['pass_c'])
        lane = [(x, round(min(seg_dist(pos(pl, x, M['pass'] + f * (M['pass_c'] - M['pass'])), a, b) for f in (0, .25, .5, .75, 1)), 2)) for x in DEF]
        ck('pass lane clear: every defender >= 0.85 m from the ball line, the on-ball helper X3 >= 0.5 m (bounce pass past his rim-side hip)',
           all(v >= (0.5 if x == 'X3' else 0.85) for x, v in lane), str(lane))
        ck('driver inside the arc at the pass (no three-point look)', dist(a, RIM) < 6.6, f'{dist(a, RIM):.2f} m')
        blk = (-0.9, 1.1)
        dn = min(dist(pos(pl, x, M['CATCH']), blk) for x in DEF)
        ck('at the catch nobody guards the left side of the rim (>= 1.4 m)', dn >= 1.4, f'{dn:.2f} m')
    else:
        ck('X3 stays home (moves <= 0.5 m)', dist(x3a, x3b) <= 0.5, f'{dist(x3a, x3b):.2f} m')
        sp = pos(pl, 'O1', M['pullup'])
        ck('pull-up is a two (inside the arc)', dist(sp, RIM) < 6.4, f'{dist(sp, RIM):.2f} m')
    return R


if __name__ == '__main__':
    allr = []
    for f in [a for a in sys.argv[1:] if not a.startswith('-')]:
        allr += check_zo(json.load(open(f)))
    nf = sum(1 for r in allr if not r['pass'])
    for r in allr:
        if not r['pass'] or '-v' in sys.argv:
            print(('PASS ' if r['pass'] else 'FAIL ') + r['play'] + ' | ' + r['check'] + ' | ' + r['info'])
    print(f'{len(allr) - nf}/{len(allr)} checks pass')
    sys.exit(1 if nf else 0)
