#!/usr/bin/env python3
"""E2A LEARN - defensive ASSIGNMENT EXCHANGE validator (additive, 2026-12-10, E2AL-060). Reads the exchange log that
learn/lib/scramkit.py writes (learnMeta.exchange) and checks every scram / pre-switch:

  communication     the exchange was CALLED before (or as) the first defender moved (call <= t_go + 0.05)
  post protected    while the post player is within 4.5 m of the rim, some defender is within 1.7 m of him at every
                    0.1 s from the start of the exchange until the initiator arrives (and >= 0.6 s after the small
                    defender left): nobody abandons him
  out recovered     the small defender reaches the initiator's man: within 1.8 m of him when he arrives
  no entry during   no pass is caught by the post player while the initiator is still in transit
  legal post        the defender on the post never stands closer than 0.5 m (no body inside the attacker: no push)
  ball away         at the call the ball is NOT in an immediate entry position: >= 5.0 m from the post player, or the
                    post player is fronted (pre-switches: skipped)
A taught mistake declares the check that must FAIL in `expect` ({check: False}); the validator then requires the failure
("shown as a mistake"), like validate_man.py does for an illegal screen.

  python3 learn/lib/validate_exchange.py tactical/plays/e2al60-*.json [--json report.json] [-v]
"""
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate import pos, dist  # noqa: E402

RIM = (0.0, 1.575)
DEFS = ['X1', 'X2', 'X3', 'X4', 'X5']


def ball_xy(pl, t):
    holder = None
    for e in pl['ball']:
        if e['type'] == 'pass':
            if e['t0'] <= t <= e['t1']:
                a, b = pos(pl, e['from'], e['t0']), pos(pl, e['to'], e['t1'])
                f = (t - e['t0']) / max(1e-6, e['t1'] - e['t0'])
                return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f), None
            if e['t1'] <= t:
                holder = e['to']
        elif e.get('player') and e.get('from', e.get('t0', 99)) <= t:
            holder = e['player']
    holder = holder or next((e.get('player') or e.get('from') for e in pl['ball']), 'O1')
    return pos(pl, holder, t), holder


def check_exchange(pl):
    R = []
    ex = pl.get('learnMeta', {}).get('exchange', {})
    calls = ex.get('calls', [])
    for e in ex.get('exchanges', []):
        if e.get('before'):        # an exchange that happened before the play starts (context only)
            continue
        tag = f"{e['kind']} {e['init']}<->{e['small']} ({e['post']}/{e['out']}) @{e['t_go']}"
        expect = e.get('expect', {})

        def ck(name, ok, info=''):
            want = expect.get(name, True)
            R.append({'play': pl['id'], 'check': f'{tag}: {name}' + ('' if want else ' (taught mistake: must fail)'),
                      'pass': bool(ok) == bool(want), 'info': info})
        # communication
        c = [k for k in calls if k['x'] in (e['init'], e['small']) and k['t'] <= e['t_go'] + 0.05]
        ck('communication', bool(c), f"call {c[0]['text']} @{c[0]['t']}" if c else 'no call')
        # post protected
        t0, t1 = e['t_go'], max(e['t_arrive'], e['t_small_go'] + 0.6)
        worst, wt = 0.0, None
        t = t0
        while t <= t1 + 1e-6:
            pp = pos(pl, e['post'], t)
            if dist(pp, RIM) <= 4.5:
                dmin = min(dist(pos(pl, x, t), pp) for x in DEFS)
                if dmin > worst:
                    worst, wt = dmin, t
            t += 0.1
        ck('post protected', worst <= 1.7, f'farthest nearest-defender {worst:.2f} m @{wt}')
        # out man recovered
        d = dist(pos(pl, e['small'], e['t_small_arrive']), pos(pl, e['out'], e['t_small_arrive']))
        ck('out recovered', d <= 1.8, f'{d:.2f} m @{e["t_small_arrive"]}')
        # no entry during transit
        ent = [b for b in pl['ball'] if b['type'] == 'pass' and b['to'] == e['post'] and e['t_go'] - 0.2 <= b['t1'] <= e['t_arrive'] + 0.15]
        ck('no entry during', not ent, f"entry caught @{ent[0]['t1']}" if ent else 'none')
        # legal post spacing (the post defender: the initiator after arrival, the small before he leaves)
        dmin = 9.0
        t = t0
        while t <= e['t_arrive'] + 1.5:
            g = e['init'] if t >= e['t_arrive'] else e['small']
            dmin = min(dmin, dist(pos(pl, g, t), pos(pl, e['post'], t)))
            t += 0.05
        ck('legal post', dmin >= 0.5, f'closest {dmin:.2f} m')
        if not e.get('pre'):
            tc = e['t_call'] if e.get('t_call') is not None else e['t_go']
            bp, _ = ball_xy(pl, tc)
            pp = pos(pl, e['post'], tc)
            db = dist(bp, pp)
            ck('ball away', db >= 5.0, f'ball {db:.1f} m from the post at the call')
    return R


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    out = None
    if '--json' in sys.argv:
        out = sys.argv[sys.argv.index('--json') + 1]
        args = [a for a in args if a != out]
    allr = []
    for f in args:
        allr += check_exchange(json.load(open(f)))
    nf = sum(1 for r in allr if not r['pass'])
    for r in allr:
        if not r['pass'] or '-v' in sys.argv:
            print(('PASS ' if r['pass'] else 'FAIL ') + r['play'] + ' | ' + r['check'] + ' | ' + r['info'])
    print(f"{len(allr) - nf}/{len(allr)} checks pass")
    if out:
        json.dump({'pass': len(allr) - nf, 'total': len(allr), 'checks': allr}, open(out, 'w'), indent=1)
    sys.exit(1 if nf else 0)
