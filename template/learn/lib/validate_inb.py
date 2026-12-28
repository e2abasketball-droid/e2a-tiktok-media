#!/usr/bin/env python3
"""E2A LEARN - INBOUNDER RULE VALIDATOR (reusable, 2026-12-10, pilot E2AL-055 "Press Break Using the Inbounder").

Additive (no other kit changes). Runs on engine-frame full-court play JSON (fullcourt.py frame: offence attacks y = 0,
throw-in from behind the far endline y = 28, engine x = -sx) whose pbMeta carries
    'inbounder': {'player': 'O4', 'throwIn': 'made-basket' | 'designated', 'spot': [sx, y], 'mistake': ...}

FIBA Official Basketball Rules (Art. 17 throw-in, Art. 23 player out of bounds, Art. 33 screening):
  release out of bounds     the thrower-in is behind the endline (y > 28) at the release (17.3: no step onto the court)
  designated 1 m            designated throw-in: no lateral movement of more than 1 m in total from the spot before the
                            release (moving straight back is allowed) - unless the play declares mistake 'illegal-throw-in'
  made basket endline       after a made basket the thrower may run along the endline: he stays out of bounds (y > 28)
                            until the release (any lateral distance)
  no second touch           the thrower-in does not touch the ball again before another player has touched it: the first
                            pass goes to a teammate on the court (17.3)
  in court before catch     every catch by the thrower-in after the throw-in happens INSIDE the court (|sx| <= 7.3,
                            y <= 27.9): a player out of bounds who touches the ball = ball out of bounds (Art. 23)
  steps in                  after the release the thrower-in is inside the court within 1.6 s (teaching rule of the lesson),
                            unless the play declares mistake 'stay-out'
  screens                   screens set by the thrower-in (learnMeta.screens) are set inside the court
  safety support            while a teammate holds the ball in the backcourt (from 1.2 s after his catch), at least one
                            ON-COURT teammate is >= 0.8 m behind the ball (further from the attacked basket). Not checked while the
                            inbounder holds the ball (he is the back of the formation), inside declared action windows
                            (pbMeta.inbounder.actions: give-and-go cut, screen) or in mistake demos ('stay-out', 'no-safety',
                            'lane')

  python3 learn/lib/validate_inb.py tactical/plays/e2al55-*.json [--json report.json]
"""
import json, math, sys

OFF = ['O1', 'O2', 'O3', 'O4', 'O5']
ENDLINE, HALF = 28.0, 14.0


def pos(pl, pid, t):
    w = pl['tracks'][pid]
    if t <= w[0][0]:
        return (-w[0][1], w[0][2])
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return (-(a[1] + f * (b[1] - a[1])), a[2] + f * (b[2] - a[2]))
    return (-w[-1][1], w[-1][2])


def inside(p):
    return abs(p[0]) <= 7.3 and p[1] <= ENDLINE - 0.1


def check_play(pl):
    R = []
    ck = lambda name, ok, info='': R.append({'play': pl['id'], 'check': name, 'pass': ok if ok == 'n/a' else bool(ok), 'info': info})
    meta = (pl.get('pbMeta') or {}).get('inbounder')
    if not meta:
        return R
    inb, kind, mis = meta.get('player', 'O4'), meta.get('throwIn', 'made-basket'), meta.get('mistake')
    passes = [e for e in pl['ball'] if e['type'] == 'pass']
    holds = [e for e in pl['ball'] if e['type'] == 'hold']
    if not passes or passes[0]['from'] != inb:
        ck('throw-in by the inbounder', 'n/a', 'no throw-in in this play')
        return R
    p0 = passes[0]
    rel = p0['t0']
    tp = pos(pl, inb, rel)
    ck('release from out of bounds (Art. 17.3)', tp[1] > ENDLINE + 0.05, f'y {tp[1]:.2f} at {rel:.2f} s')
    ts = [i * 0.02 for i in range(int(rel / 0.02) + 1)]
    if kind == 'designated':
        sp = meta.get('spot') or list(pos(pl, inb, 0.0))
        lat = max(abs(pos(pl, inb, t)[0] - sp[0]) for t in ts)
        ok = lat <= 1.0
        if mis == 'illegal-throw-in':
            ck('designated throw-in: illegal lateral move shown (mistake)', not ok, f'max lateral {lat:.2f} m')
        else:
            ck('designated throw-in: <= 1 m sideways (Art. 17.3)', ok, f'max lateral {lat:.2f} m')
    else:
        lo = min(pos(pl, inb, t)[1] for t in ts)
        ck('made-basket throw-in: out of bounds while running the endline', lo > ENDLINE + 0.05, f'min y {lo:.2f}')
    ck('first pass to a teammate on the court (no second touch)', p0['to'] in OFF and p0['to'] != inb and inside(pos(pl, p0['to'], p0['t1'])),
       f"{p0['to']} at {pos(pl, p0['to'], p0['t1'])}")
    bad = [(round(e['t1'], 2), [round(v, 2) for v in pos(pl, inb, e['t1'])]) for e in passes[1:] if e['to'] == inb and not inside(pos(pl, inb, e['t1']))]
    n = sum(1 for e in passes[1:] if e['to'] == inb)
    ck('inbounder inside the court before every catch (Art. 23)', not bad, f'{n} catches; out: {bad}')
    if mis == 'illegal-throw-in':
        return R
    t_in = next((t for t in [rel + i * 0.02 for i in range(int((pl['duration'] - rel) / 0.02))] if inside(pos(pl, inb, t))), None)
    if mis == 'stay-out':
        ck('stays out of bounds (mistake shown)', t_in is None, 'never steps in' if t_in is None else f'in at {t_in:.2f}')
    else:
        ck('steps in <= 1.6 s after the release', t_in is not None and t_in - rel <= 1.6, f'in after {(t_in - rel) if t_in else -1:.2f} s')
    for s in (pl.get('learnMeta') or {}).get('screens', []):
        if s['screener'] == inb:
            p = pos(pl, inb, s['t_set'])
            ck(f"screen @{s['t_set']} set inside the court", inside(p), f'{p}')
    # safety support
    miss = []
    acts = meta.get('actions', [])         # [[t0, t1, 'cut'|'screen'|...]]: the inbounder leaves the back spot on purpose
    if mis not in ('stay-out', 'no-safety', 'lane'):
        for h in holds:
            if h['player'] not in OFF or h['player'] == inb:      # the inbounder himself is the back of the formation
                continue
            t = h['from'] + 1.2
            while t <= h['to']:
                if any(a0 <= t <= a1 for a0, a1, *_ in acts):
                    t += 0.1
                    continue
                b = pos(pl, h['player'], t)
                if b[1] > HALF + 1.0:
                    behind = [k for k in OFF if k != h['player'] and inside(pos(pl, k, t)) and pos(pl, k, t)[1] >= b[1] + 0.8]
                    if not behind:
                        miss.append((h['player'], round(t, 2)))
                t += 0.1
    ck('safety support: an on-court teammate behind the ball', not miss, str(miss[:5]) + (f' (actions {acts})' if acts else ''))
    return R


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    out = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
    if out in args:
        args.remove(out)
    allr = []
    for f in args:
        allr += check_play(json.load(open(f)))
    bad = [r for r in allr if r['pass'] is False]
    for r in allr:
        if r['pass'] is not True:
            print(f"{'n/a ' if r['pass'] == 'n/a' else 'FAIL'} {r['play']:28s} {r['check']}: {r['info']}")
    print(f"inbounder rules: {sum(1 for r in allr if r['pass'] is True)}/{len(allr)} pass, {len(bad)} fail")
    if out:
        json.dump(allr, open(out, 'w'), indent=1)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
