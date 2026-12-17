#!/usr/bin/env python3
"""E2A LEARN - man-to-man play validator (additive, 2026-12-08, E2AL-003). Runs every generic check of validate.py
(roster, bounds, speed, acceleration, overlap, ball chain, pass geometry, open claims) and adds:

  screen legal     a legal screen: the screener is stationary (<= 0.35 m/s, 0.1 s windows) from t_set to t_off
  screen moving    a screen marked illegal (moving-screen mistake): the screener is still moving (>= 0.8 m/s) at contact
  screen contact   a screen that hits: the target defender is 0.6-1.3 m from the screener at the contact time
  screen miss      a screen marked hit=False: the target never comes within 0.75 m (no contact) of the screener while it is set
  defence active   every defender is within 3.2 m of his man OR between his man and the rim/ball (help) at every second
                   (no defender wandering), using the play's guard log for switches;
                   exempt up to 1.8 s after a screen hits him (screened, < 6 m) and inside a declared learnMeta.taught window
  python3 learn/lib/validate_man.py tactical/plays/e2al3-*.json [--json report.json] [-v]
"""
import json, math, sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate import check_play, pos, dist  # noqa: E402

RIM = (0.0, 1.575)


def speed(pl, pid, t, w=0.1):
    a, b = pos(pl, pid, t - w / 2), pos(pl, pid, t + w / 2)
    return dist(a, b) / w


def check_man(pl):
    R = check_play(pl)
    ck = lambda name, ok, info='': R.append({'play': pl['id'], 'check': name, 'pass': bool(ok), 'info': info})
    meta = pl.get('learnMeta', {})
    for s in meta.get('screens', []):
        tag = f"{s['kind']} screen {s['screener']} on {s['target']} @{s['t_set']}"
        if s['legal']:
            ts = [s['t_set'] + 0.05 + i * 0.05 for i in range(int((s['t_off'] - s['t_set'] - 0.1) / 0.05) + 1)]
            vm = max(speed(pl, s['screener'], t) for t in ts) if ts else 0
            ck(f'{tag}: legal (screener stationary)', vm <= 0.35, f'max {vm:.2f} m/s')
        elif s['contact']:
            v = speed(pl, s['screener'], s['contact'])
            ck(f'{tag}: illegal moving screen shown as moving', v >= 0.8, f'{v:.2f} m/s at contact')
        if s['hit'] and s['contact']:
            d = dist(pos(pl, s['screener'], s['contact']), pos(pl, s['target'], s['contact']))
            ck(f'{tag}: contact at {s["contact"]}', 0.6 <= d <= 1.3, f'{d:.2f} m')
        if not s['hit']:
            ts = [s['t_set'] + i * 0.05 for i in range(int((s['t_off'] - s['t_set']) / 0.05) + 1)]
            dm = min(dist(pos(pl, s['screener'], t), pos(pl, s['target'], t)) for t in ts)
            ck(f'{tag}: hits nobody (shown as a miss)', dm >= 0.75, f'closest {dm:.2f} m')
    # defence active: each defender near his man, or in a help position (closer to the rim than his man, within 6 m)
    man = dict(meta.get('man', {}))
    log = sorted(meta.get('guardLog', []), key=lambda g: g['t'])
    bad = []
    D = pl['duration']
    # (2026-12-10, E2AL-052, additive) the defence stops "defending" when it wins the ball: a rebound caught by a defender
    # or an intercepted pass ends the possession (outlet / transition afterwards is not man-to-man defence)
    won = [e['t1'] for e in pl['ball'] if (e['type'] == 'reb' and e['player'].startswith('X'))
           or (e['type'] == 'pass' and (e.get('intercept') or e['to'].startswith('X') and e['from'].startswith('O')))]
    if won:
        D = min(D, min(won))
    for k in range(int(D) + 1):
        t = min(D, float(k))
        cur = dict(man)
        for g in log:
            if g['t'] <= t:
                cur[g['x']] = g['o']
        for x, o in cur.items():
            # (E2AL-023, additive) a match-up defender returning to his AREA (learnMeta.areaSpots): no man to check; he must
            # be on his way (within 5 m of the spot, or getting closer)
            sp = [a for a in meta.get('areaSpots', []) if a['x'] == x and a['t0'] <= t < a['t1']]
            if sp:
                if dist(pos(pl, x, t), sp[0]['at']) > 5.0 and dist(pos(pl, x, t), sp[0]['at']) >= dist(pos(pl, x, max(0, t - 0.3)), sp[0]['at']):
                    bad.append((x, 'area', t))
                continue
            px, po = pos(pl, x, t), pos(pl, o, t)
            d = dist(px, po)
            helpful = dist(px, RIM) < dist(po, RIM) + 0.3 and d < 6.5
            # a defender who has just been hit by a screen is legitimately behind (that is the screen's purpose)
            screened = any(sc.get('hit') and sc['target'] == x and sc.get('contact') is not None
                           and sc['contact'] <= t <= sc['contact'] + 1.8 for sc in meta.get('screens', []))
            # 2026-12-10 E2AL-037 (additive, opt-in): a defender the lesson SHOWS beaten or helping off his man (the read the
            # offense punishes), declared in learnMeta.taught = [{x, t0, t1, why}]
            taught = any(tw['x'] == x and tw['t0'] <= t <= tw['t1'] for tw in meta.get('taught', []))
            # E2AL-060 (additive): two defenders exchanging assignments (learn/lib/scramkit.py log) are in transit
            moving = any(x in (e['init'], e['small']) and e['t_go'] - 0.1 <= t <= max(e['t_arrive'], e['t_small_arrive']) + 0.4
                         for e in meta.get('exchange', {}).get('exchanges', []))
            if d > 3.2 and not helpful and not (screened and d < 6.0) and not moving and not taught:
                bad.append((x, o, t, round(d, 1)))
    ck('defence active (near his man or in help, every second)', not bad, str(bad[:4]))
    return R


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    out = None
    if '--json' in sys.argv:
        out = sys.argv[sys.argv.index('--json') + 1]
        args = [a for a in args if a != out]
    allr = []
    for f in args:
        allr += check_man(json.load(open(f)))
    nf = sum(1 for r in allr if not r['pass'])
    for r in allr:
        if not r['pass'] or '-v' in sys.argv:
            print(('PASS ' if r['pass'] else 'FAIL ') + r['play'] + ' | ' + r['check'] + ' | ' + r['info'])
    print(f"{len(allr) - nf}/{len(allr)} checks pass")
    if out:
        json.dump({'pass': len(allr) - nf, 'total': len(allr), 'checks': allr}, open(out, 'w'), indent=1)
    sys.exit(1 if nf else 0)
