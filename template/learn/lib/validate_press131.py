#!/usr/bin/env python3
"""E2A LEARN - 1-3-1 THREE-QUARTER COURT PRESS validator (2026-12-10, E2AL-045; reusable for E2AL-049). Engine-frame play
JSON in (coach frame sx = -x). Rules of learn/lib/press131.py, sampled at 50 Hz:

  (from validate_press.py, every zone press) trap legal 0.75-1.6 m / no gap <= 1.7 m / middle lane owned during each
           trap; basket: a defender is always nearer the attacked basket than every attacker (except around a shot).
           Its 'D5 deepest' check is replaced by 'deep' below (in this press the weak wing becomes the deep man while the
           safety plays up the line).
  inbound  the inbound is ALLOWED: X1 stays at or below the pick-up line (y <= 24.6) until the inbound catch, and no
           defender is within 2.0 m of the receiver at the catch
  deep     while the ball is in the backcourt (before marks long / broken / zone131 / beat / steal): the deepest defender
           is X5 or a WING (X2 / X4), and he is deeper than the deepest attacker (+0.3 m)
  middle   from 0.6 s after the inbound catch, a defender who is not guarding the ball (> 2.2 m from it) is in the middle
           lane (|sx| <= 2.6 m, from 1 m above the ball to 8.0 m below it: the 3/4 press guards the middle at the middle line); a ball caught IN the middle lane needs a
           defender in front of it (<= 2.5 m) instead
  trap site every trap is a SIDELINE trap BEFORE half court: ball |sx| >= 4.6 m and 14.0 < y <= 19.5 at the trap start,
           trappers = X1 + the ball-side wing
  trap timing the wing trapper is not within 2.2 m of the ball handler earlier than 0.9 s before the trap
  8 s      (informational per play) time from the inbound catch to the ball in the frontcourt (FIBA Art. 28); plays with
           mark 'eight' expect a violation (> 8 s), the others report the value
Plays flagged learnMeta.flags.mistake are TEACHING MISTAKES: their failures are listed as expected, not as errors.
  python3 learn/lib/validate_press131.py tactical/plays/e2al45-*.json [--json report.json]
"""
import json, math, sys
from validate import pos, holder_at
from validate_press import check as check_press, coach

DEF = ['X1', 'X2', 'X3', 'X4', 'X5']
OFF = ['O1', 'O2', 'O3', 'O4', 'O5']


def check(pl):
    R = [r for r in check_press(pl) if not r['check'].startswith('safety')]
    mistake = pl.get('learnMeta', {}).get('flags', {}).get('mistake')
    ck = lambda name, ok, info='': R.append({'play': pl['id'], 'check': name, 'pass': bool(ok), 'expected_fail': bool(mistake) and not ok, 'info': info})
    D = pl['duration']
    marks = pl.get('marks', {})
    stop = min([marks[k] for k in ('long', 'broken', 'zone131', 'beat', 'steal') if k in marks] + [D])
    tcatch = marks.get('inbound_c')
    ev = pl.get('learnMeta', {}).get('events', [])
    traps = [e for e in ev if e['type'] == 'trap']
    # inbound allowed
    if tcatch is not None:
        hi, t = [], 0.0
        while t <= tcatch:
            y1 = coach(pos(pl, 'X1', t))[1]
            if y1 > 24.6:
                hi.append((round(t, 2), round(y1, 2)))
            t += 0.02
        rec = holder_at(pl, tcatch + 0.03)
        near = []
        if rec in OFF:
            pr = coach(pos(pl, rec, tcatch))
            near = [(x, round(math.dist(coach(pos(pl, x, tcatch)), pr), 2)) for x in DEF if math.dist(coach(pos(pl, x, tcatch)), pr) < 2.0]
        ck('1-3-1 3/4: the inbound is allowed (X1 at or below the pick-up line, nobody on the receiver)', not hi and not near, str(hi[:2] or near))
    deep, mid = [], []
    t = 0.0
    while t <= stop:
        h = holder_at(pl, t)
        if h and pos(pl, h, t)[1] < 14.0:
            break
        X = {x: coach(pos(pl, x, t)) for x in DEF}
        O = {o: coach(pos(pl, o, t)) for o in OFF}
        dx = min(DEF, key=lambda x: X[x][1])
        if dx not in ('X5', 'X2', 'X4') or X[dx][1] > min(v[1] for v in O.values()) + 0.3:
            deep.append((round(t, 2), dx))
        if h and tcatch is not None and t >= tcatch + 0.6 and pos(pl, h, t)[1] < 28.0 and h in OFF:
            pb = coach(pos(pl, h, t))
            stopper = abs(pb[0]) <= 2.6 and any(X[x][1] < pb[1] and math.dist(X[x], pb) <= 2.5 for x in DEF)
            if not stopper and not any(abs(X[x][0]) <= 2.6 and pb[1] - 8.0 <= X[x][1] <= pb[1] + 1.0 and math.dist(X[x], pb) > 2.2 for x in DEF):
                mid.append(round(t, 2))
        t += 0.02
    ck('1-3-1 3/4: the deepest defender (X5 or a wing) is deeper than every attacker', not deep, str(deep[:2]))
    ck('1-3-1 3/4: the middle lane is owned from the first catch', not mid, str(mid[:3]))
    for e in traps:
        pb = coach(pos(pl, e['ball'], e['t']))
        wing = [x for x in e['by'] if x in ('X2', 'X4')]
        okside = (pb[0] > 0 and 'X4' in e['by']) or (pb[0] < 0 and 'X2' in e['by'])
        ck(f"1-3-1 3/4: trap {'+'.join(e['by'])} @ {e['t']}: sideline trap before half court by X1 + ball-side wing",
           abs(pb[0]) >= 4.6 and 14.0 < pb[1] <= 19.5 and 'X1' in e['by'] and okside, f'ball ({pb[0]:.2f}, {pb[1]:.2f})')
        if wing:
            early, tt = [], max(0.0, e['t'] - 3.0)
            while tt < e['t'] - 0.9:
                if math.dist(coach(pos(pl, wing[0], tt)), coach(pos(pl, e['ball'], tt))) < 2.2:
                    early.append(round(tt, 2))
                tt += 0.02
            ck(f"1-3-1 3/4: trap {'+'.join(e['by'])} @ {e['t']}: the wing arrives with the dribble (not early)", not early, str(early[:2]))
    # FIBA 8 s
    if tcatch is not None:
        tx, t = None, tcatch
        while t <= D:
            h = holder_at(pl, t)
            if h in OFF and pos(pl, h, t)[1] < 14.0:
                tx = t
                break
            t += 0.02
        if 'eight' in marks:
            ck('FIBA 8 s: the offence does NOT reach the frontcourt within 8 s (violation shown)', tx is None or tx - tcatch > 8.0,
               f"{(tx - tcatch) if tx else 'never'} / eight mark {marks['eight'] - tcatch:.2f} s after the catch")
            ck('FIBA 8 s: the whistle (mark eight) is at least 8 s after the inbound catch', marks['eight'] - tcatch >= 8.0, f"{marks['eight'] - tcatch:.2f} s")
        elif tx is not None:
            ck('FIBA 8 s: the ball reaches the frontcourt within 8 s of the inbound catch', tx - tcatch <= 8.0, f'{tx - tcatch:.2f} s')
    return R


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    out = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
    args = [a for a in args if a != out]
    allr = []
    for f in args:
        allr += check(json.load(open(f)))
    nf = sum(1 for r in allr if not r['pass'] and not r['expected_fail'])
    ne = sum(1 for r in allr if r['expected_fail'])
    for r in allr:
        if not r['pass']:
            print(('EXPECTED (teaching mistake) ' if r['expected_fail'] else 'FAIL ') + r['play'] + ' | ' + r['check'] + ' | ' + r['info'])
    print(f"{len(allr) - nf - ne}/{len(allr)} 1-3-1 3/4 press checks pass, {ne} expected fails in teaching-mistake plays, {nf} real fails")
    if out:
        json.dump({'pass': len(allr) - nf - ne, 'expected': ne, 'fail': nf, 'total': len(allr), 'checks': allr}, open(out, 'w'), indent=1)
    sys.exit(1 if nf else 0)
