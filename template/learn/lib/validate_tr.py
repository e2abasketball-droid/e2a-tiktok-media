#!/usr/bin/env python3
"""E2A LEARN - TRANSITION DEFENSE validator (2026-12-10, E2AL-038). Engine-frame play JSON (learn/lib/transition.py) in,
PASS / FAIL / TAUGHT table out. Generic checks stay in validate.py and scripts/test-play.mts.

  speed parity      no defender is faster than the attack can be: defenders <= 6.0 m/s, attackers <= 6.0 m/s (0.1 s
                    windows). Recovery comes from position and reaction, not from speed.
  reaction          no defender starts a new movement before the change of possession + 0.15 s (unless he was already
                    moving: the authored pre-change track)
  numbers           every numbers claim (claim_n) is true on the floor: attackers at or ahead of the ball line >= claimed,
                    defenders between the ball and the basket <= claimed
  basket            (correct plays) a defender within 4.5 m of the rim (top of the paint) when the ball first gets inside 9 m of it, or at the
                    first shot / layup; a mistake play that teaches 'nobody at the rim' must FAIL it (TAUGHT)
  python3 learn/lib/validate_tr.py tactical/plays/e2al38-*.json [--json out.json]
"""
import json, math, sys

OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
RIM = (0.0, 1.575)


def pos(pl, k, t):
    w = pl['tracks'][k]
    if t <= w[0][0]:
        return (w[0][1], w[0][2])
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return (a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2]))
    return (w[-1][1], w[-1][2])


def speed(pl, k, t, h=0.05):
    a, b = pos(pl, k, t - h), pos(pl, k, t + h)
    return math.hypot(b[0] - a[0], b[1] - a[1]) / (2 * h)


def ball_at(pl, t):
    for e in pl['ball']:
        if e['type'] == 'hold' and e['from'] - 1e-6 <= t <= e['to'] + 1e-6:
            return pos(pl, e['player'], t)
        if e['type'] == 'pass' and e['t0'] <= t <= e['t1']:
            a, b = pos(pl, e['from'], e['t0']), pos(pl, e['to'], e['t1'])
            f = (t - e['t0']) / max(1e-6, e['t1'] - e['t0'])
            return (a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1]))
    return None


def check(pl):
    R = []
    ck = lambda name, ok, info='', taught=False: R.append({'play': pl['id'], 'check': name, 'result': ('TAUGHT' if taught and not ok else ('PASS' if ok else 'FAIL')), 'info': info})
    tr = pl.get('transition', {})
    flags = pl.get('learnMeta', {}).get('flags', {})
    D = pl['duration']
    ts = [i * 0.02 for i in range(3, int((D - 0.06) / 0.02))]
    vx = max((speed(pl, k, t), k, t) for k in DEF for t in ts)
    vo = max((speed(pl, k, t), k, t) for k in OFF for t in ts)
    ck('speed parity: defenders <= 6.0 m/s', vx[0] <= 6.0 + 1e-6, f'{vx[0]:.2f} m/s ({vx[1]} @ {vx[2]:.2f})')
    ck('speed parity: attackers <= 6.0 m/s', vo[0] <= 6.0 + 1e-6, f'{vo[0]:.2f} m/s ({vo[1]} @ {vo[2]:.2f})')
    ch = tr.get('change')
    if ch is not None:
        early = []
        for k in DEF:
            before = max(speed(pl, k, max(0.06, ch - d)) for d in (0.1, 0.2, 0.3))
            during = max(speed(pl, k, ch + d) for d in (0.0, 0.05, 0.1))
            if during > 1.2 and during > before + 0.8:
                early.append((k, round(during, 2)))
        ck('reaction: nobody moves before the change + 0.15 s', not early, str(early))
    for c in tr.get('claims', []):
        t = c['t']
        b = ball_at(pl, t)
        if b is None:
            ck(f"numbers '{c['label']}' @ {t}", False, 'no ball')
            continue
        att = sum(1 for o in OFF if pos(pl, o, t)[1] <= b[1] + 0.5)
        dfn = sum(1 for x in DEF if pos(pl, x, t)[1] < b[1] - 0.3)
        if c['att'] > c['def']:      # an advantage claim: at least that advantage on the floor
            ok = att >= c['att'] and dfn <= c['def']
        else:                         # 'no advantage' / 'cross-match' (even numbers): the defence has the numbers
            ok = dfn >= att
        ck(f"numbers '{c['label']}' @ {t}", ok, f"attackers at/ahead of the ball {att} (claim {c['att']}), defenders below the ball {dfn} (claim {c['def']})")
    # basket protection
    t_in = None
    for t in ts:
        b = ball_at(pl, t)
        if b is not None and math.hypot(b[0] - RIM[0], b[1] - RIM[1]) < 9.0:
            t_in = t
            break
    shots = [e['t0'] for e in pl['ball'] if e['type'] in ('shot', 'layup')]
    if shots and (t_in is None or shots[0] < t_in):
        t_in = shots[0]
    if t_in is not None and not flags.get('halfcourt'):
        dmin = min((math.hypot(pos(pl, x, t_in)[0] - RIM[0], pos(pl, x, t_in)[1] - RIM[1]), x) for x in DEF)
        taught = flags.get('mistake') in ('nobody at the rim', 'committed early', 'watching', 'two on the ball') or flags.get('balance') == 'nobody back'
        ck(f'basket: a defender within 4.5 m of the rim @ {t_in:.2f}', dmin[0] <= 4.5, f'{dmin[1]} {dmin[0]:.2f} m', taught)
    return R


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    out = None
    if '--json' in sys.argv:
        out = sys.argv[sys.argv.index('--json') + 1]
        args = [a for a in args if a != out]
    R = []
    for f in args:
        R += check(json.load(open(f)))
    for r in R:
        if r['result'] != 'PASS':
            print(f"{r['result']:6s} {r['play']} | {r['check']} | {r['info']}")
    n = sum(1 for r in R if r['result'] != 'FAIL')
    print(f'{n}/{len(R)} transition checks pass (TAUGHT = the mistake the clip teaches)')
    if out:
        json.dump(R, open(out, 'w'), indent=1)


if __name__ == '__main__':
    main()
