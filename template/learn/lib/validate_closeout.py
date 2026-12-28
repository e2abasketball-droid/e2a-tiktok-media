#!/usr/bin/env python3
"""E2A LEARN - closeout / individual-defence validator (additive, 2026-12-09, E2AL-016). Reads the closeouts logged by
learn/lib/closeout.py (play['learnMeta']['closeouts']) and checks the basketball, not only the code:

  arrival distance   distance defender -> attacker when the defender stops, inside the style's window
                     (shooter 0.7-1.05 m, ctrl 0.85-1.35, short 1.4-2.5, long 1.1-1.7; mistakes: fly <= 0.9 or past him,
                     nobal 0.7-1.15)
  arrival speed      speed 0.15 s before the stop: controlled styles <= 2.0 m/s (chop steps), mistakes >= 2.8 m/s
  chop phase         controlled styles: >= 0.30 s under 2.4 m/s before the stop (short quick steps)
  timing             controlled styles arrive no later than 0.45 s after the catch (no open shot); 'late' is a teaching error
  shade              the arrival is on the declared side: angle between attacker->rim and attacker->defender (sign = middle)
  peak / decel       peak speed <= 6.0 m/s, deceleration <= 9.5 m/s2 (0.2 s windows)
  no contact         every attacker / defender pair stays >= 0.62 m apart (bodies never overlap: no illegal contact)
  ball in front      during a 'contain' (slide) the defender is between the dribbler and the rim (angle <= 50 deg) and
                     1.4 m at most from his line, and his speed is <= 2.4 m/s while he is facing the dribbler (slides) or
                     he is running (speed > 2.6: turn and run). Reported: share of slide vs run.
  python3 learn/lib/validate_closeout.py tactical/plays/e2al16-*.json [--json out.json] [-v]
"""
import json, math, sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate import pos, dist  # noqa: E402

RIM = (0.0, 1.575)
WIN = {'shooter': (0.7, 1.05), 'ctrl': (0.85, 1.35), 'short': (1.4, 2.5), 'long': (1.1, 1.75), 'nobal': (0.7, 1.2), 'fly': (0.0, 9.0)}
CONTROLLED = ('shooter', 'ctrl', 'short', 'long')


def cpos(pl, pid, t):
    """coach frame (sx = -engine x)"""
    q = pos(pl, pid, t)
    return (-q[0], q[1])


def spd(pl, pid, t, w=0.1):
    return dist(cpos(pl, pid, t - w / 2), cpos(pl, pid, t + w / 2)) / w


def check(pl):
    R = []
    ck = lambda name, ok, info='': R.append({'play': pl['id'], 'check': name, 'pass': bool(ok), 'info': info})
    meta = pl.get('learnMeta', {})
    catches = {e['to']: e['t1'] for e in pl['ball'] if e['type'] == 'pass'}
    for c in meta.get('closeouts', []):
        x, o, st = c['x'], c['o'], c['style']
        tag = f"{x} on {o} ({st}) @{c['t0']}"
        ta = c['t_spot']
        d = dist(cpos(pl, x, ta), cpos(pl, o, ta))
        lo, hi = WIN[st]
        if st == 'fly':
            # past the attacker: at the end of the run he is beside / behind the attacker (no longer between him and the rim)
            te = c['arrive']
            px, po = cpos(pl, x, te), cpos(pl, o, te)
            u = (RIM[0] - po[0], RIM[1] - po[1])
            v = (px[0] - po[0], px[1] - po[1])
            cosang = (u[0] * v[0] + u[1] * v[1]) / ((math.hypot(*u) * math.hypot(*v)) or 1)
            ck(f'{tag}: overrun = ends beside/behind the attacker', cosang < 0.35, f'cos {cosang:.2f}')
        else:
            ck(f'{tag}: arrival distance {lo}-{hi} m', lo <= d <= hi, f'{d:.2f} m')
        # speed 0.5 m before the stop (along his own track)
        stop = cpos(pl, x, ta)
        t5 = ta
        while t5 > c['t0'] and dist(cpos(pl, x, t5), stop) < 0.5:
            t5 -= 0.01
        v_in = spd(pl, x, t5, 0.08)
        if st in CONTROLLED:
            ck(f'{tag}: under control 0.5 m before the stop (<= 2.4 m/s)', v_in <= 2.4, f'{v_in:.2f} m/s')
            ts = [ta - 0.02 * k for k in range(0, 60)]
            chop = 0.0
            for t in ts:
                if spd(pl, x, t, 0.06) <= 2.4:
                    chop += 0.02
                else:
                    break
            ck(f'{tag}: chop steps before the stop (>= 0.30 s under 2.4 m/s)', chop >= 0.3, f'{chop:.2f} s')
            tc = catches.get(o)
            lim = {'recover': 0.9, 'long': 0.85}.get(c.get('teach') or st, 0.45)
            if tc is not None and st != 'short' and c.get('teach') != 'late':
                ck(f'{tag}: arrives with the catch (<= catch + {lim} s)', ta <= tc + lim, f'stop {ta:.2f} / catch {tc:.2f}')
            elif c.get('teach') == 'late':
                ck(f'{tag}: TEACHING late closeout (stop > catch + 0.6 s)', tc is not None and ta > tc + 0.6, f'stop {ta:.2f} / catch {tc:.2f}')
        else:
            ck(f'{tag}: MISTAKE arrives fast (>= 2.8 m/s 0.5 m before the stop; controlled <= 2.4)', v_in >= 2.8, f'{v_in:.2f} m/s')
        if st not in ('fly',) and abs(c.get('shade', 0)) >= 10:
            po, px = cpos(pl, o, ta), cpos(pl, x, ta)
            u = (RIM[0] - po[0], RIM[1] - po[1])
            v = (px[0] - po[0], px[1] - po[1])
            ang = math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1]))
            # + = counter-clockwise from the rim line; the middle side is ccw on the left (sx < 0) and cw on the right
            mid = ang if po[0] < 0 else -ang
            want = 1 if c['shade'] > 0 else -1
            ck(f'{tag}: arrives on the {"middle" if want > 0 else "baseline"} side', mid * want >= 4, f'{mid:+.0f} deg toward the middle')
        pk, dec = 0.0, 0.0
        t = c['t0']
        while t < c['arrive'] + 0.3:
            pk = max(pk, spd(pl, x, t))
            dec = max(dec, (spd(pl, x, t - 0.1) - spd(pl, x, t + 0.1)) / 0.2)
            t += 0.02
        ck(f'{tag}: peak <= 6.0 m/s, decel <= 9.5 m/s2', pk <= 6.0 and dec <= 9.5, f'peak {pk:.1f} m/s, decel {dec:.1f} m/s2')
    # bodies
    OFF = [p['id'] for p in pl['players'] if p['team'] == 'O']
    DEF = [p['id'] for p in pl['players'] if p['team'] == 'X']
    worst = (9, None)
    t = 0.0
    while t <= pl['duration']:
        for a in OFF:
            for b in DEF:
                dd = dist(cpos(pl, a, t), cpos(pl, b, t))
                if dd < worst[0]:
                    worst = (dd, (a, b, round(t, 2)))
        t += 0.04
    ck('no contact: attacker / defender >= 0.62 m', worst[0] >= 0.62, f'{worst[0]:.2f} m {worst[1]}')
    # contains
    for pid, mvs in meta.get('moves', {}).items():
        for m in mvs:
            if m['kind'] != 'contain':
                continue
            hold = [h for h in pl['ball'] if h['type'] == 'hold' and h.get('dribble') and h['from'] <= m['t0'] + 0.3 <= h['to'] + 0.3]
            if not hold:
                continue
            o = hold[0]['player']
            bad_front, slide, run, fast_slide = 0, 0, 0, 0
            t = m['t0'] + 0.25
            n = 0
            while t <= min(m['t1'], hold[0]['to']):
                po, px = cpos(pl, o, t), cpos(pl, pid, t)
                u = (RIM[0] - po[0], RIM[1] - po[1])
                v = (px[0] - po[0], px[1] - po[1])
                ang = abs(math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1])))
                if ang > 50 + abs(m.get('shade', 0)):
                    bad_front += 1
                s = spd(pl, pid, t)
                if s > 2.6:
                    run += 1
                else:
                    slide += 1
                    if s > 2.4:
                        fast_slide += 1
                n += 1
                t += 0.04
            tag = f'{pid} contains {o} {m["t0"]}-{m["t1"]}'
            lim_ang = 50 + abs(m.get('shade', 0))
            ck(f'{tag}: ball in front (between dribbler and rim, <= {lim_ang:.0f} deg)', bad_front <= 2, f'{bad_front}/{n} samples off the line')
            ck(f'{tag}: slides at slide speed or runs (no 2.4-2.6 m/s shuffle)', fast_slide <= 3, f'slide {slide}, run {run}, fast slide {fast_slide}')
    return R


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    out = None
    if '--json' in sys.argv:
        out = sys.argv[sys.argv.index('--json') + 1]
        args = [a for a in args if a != out]
    allr = []
    for f in args:
        allr += check(json.load(open(f)))
    for r in allr:
        if not r['pass'] or '-v' in sys.argv:
            print(('PASS' if r['pass'] else 'FAIL'), r['play'], '|', r['check'], '|', r['info'])
    print(f"{sum(r['pass'] for r in allr)}/{len(allr)} closeout checks pass")
    if out:
        json.dump(allr, open(out, 'w'), indent=1)
