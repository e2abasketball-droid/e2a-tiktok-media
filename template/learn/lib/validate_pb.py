#!/usr/bin/env python3
"""E2A LEARN - PRESS-BREAK / FULL-COURT OFFENCE RULE VALIDATOR (reusable, 2026-12-08, pilot E2AL-006).

Runs on engine-frame play JSON written by learn/lib/pressbreak.py (or any full-court play that uses the E2AL-005 frame:
the offence attacks the basket at y = 0, the half-court line is y = 14, the throw-in comes from behind the far endline
y = 28; engine x = -sx). It adds the FIBA (Official Basketball Rules 2026, valid 1 Oct 2026) and press-break teaching
checks on top of learn/lib/validate.py (speed, overlap, ball chain, pass geometry):

  throw-in 5 s       Art. 17.3.1  the thrower-in releases the ball within 5 s of the start (ball at his disposal)
  thrower out        Art. 17.3.1  the thrower-in is behind the endline (y > 28) when he releases
  receiver in court  the first catch is inside the court (no foot out of bounds: |sx| <= 7.3, y <= 27.9)
  8 seconds          Art. 28      from the first touch on court (throw-in catch) the ball reaches the frontcourt in <= 8 s
                     (catch / dribble with the player at y < 13.9). Teaching plays that end in the backcourt are 'n/a'.
  backcourt          Art. 30      once the team controls the ball in the frontcourt no player catches it in the backcourt
  closely guarded    Art. 27      no hold (not dribbling) longer than 5 s with a defender within 1 m
  corner catch       teaching     no catch inside the backcourt corner box (|sx| >= 5.2 and y >= 24.5) unless the play
                                  declares meta 'cornerCatch' (mistake demos)
  defence active     brief        while the ball is live in the backcourt every defender moves >= 0.25 m within each 1.5 s
                                  window, or is within 1.6 m of the ball (on-ball pressure) or 1.2 m of an attacker (denial)
  claims             'advantage' claims {'type':'advantage','t':..,'off':4,'def':3,'ahead_of':'ball'} are recounted:
                                  attackers / defenders between the ball and the attacked basket (y < ball y + 0.5)

  python3 learn/lib/validate_pb.py tactical/plays/e2al6-*.json [--json report.json]
"""
import json, math, sys

OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
HALF, ENDLINE, SIDELINE = 14.0, 28.0, 7.5


def pos(pl, pid, t):
    w = pl['tracks'][pid]
    if t <= w[0][0]:
        return (-w[0][1], w[0][2])
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return (-(a[1] + f * (b[1] - a[1])), a[2] + f * (b[2] - a[2]))
    return (-w[-1][1], w[-1][2])


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def ball_pos(pl, t):
    for e in pl['ball']:
        if e['type'] == 'hold' and e['from'] - 1e-6 <= t <= e['to'] + 1e-6:
            return pos(pl, e['player'], t), e['player']
        if e['type'] == 'pass' and e['t0'] <= t <= e['t1']:
            a, b = pos(pl, e['from'], e['t0']), pos(pl, e['to'], e['t1'])
            f = (t - e['t0']) / max(1e-6, e['t1'] - e['t0'])
            return (a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1])), None
    return None, None


def count_ahead(pl, t, margin=0.5):
    b, _ = ball_pos(pl, t)
    if b is None:
        return None
    o = sum(1 for k in OFF if pos(pl, k, t)[1] < b[1] + margin)
    d = sum(1 for k in DEF if pos(pl, k, t)[1] < b[1] + margin)
    return o, d


def check_play(pl):
    R = []
    meta = pl.get('pbMeta', {})
    ck = lambda name, ok, info='': R.append({'play': pl['id'], 'check': name, 'pass': ok if ok == 'n/a' else bool(ok), 'info': info})
    passes = [e for e in pl['ball'] if e['type'] == 'pass']
    holds = [e for e in pl['ball'] if e['type'] == 'hold']
    D = pl['duration']
    inbound = meta.get('inbound', True)
    first_touch = None
    if inbound and passes:
        p0 = passes[0]
        thrower = p0['from']
        tp = pos(pl, thrower, p0['t0'])
        ck('throw-in released <= 5 s (Art. 17.3.1)', p0['t0'] - meta.get('ballReady', 0.0) <= 5.0, f"release {p0['t0']:.2f} s")
        ck('thrower-in behind the endline at release', tp[1] > ENDLINE + 0.05, f'y {tp[1]:.2f}')
        rc = pos(pl, p0['to'], p0['t1'])
        ck('first receiver inside the court', abs(rc[0]) <= 7.3 and rc[1] <= ENDLINE - 0.1, f'({rc[0]:.2f}, {rc[1]:.2f})')
        first_touch = p0['t1']
    # frontcourt control time
    t_front = None
    for e in pl['ball']:
        if e['type'] == 'pass' and pos(pl, e['to'], e['t1'])[1] < HALF - 0.1:
            t_front = e['t1'] if t_front is None else min(t_front, e['t1'])
        if e['type'] == 'hold' and e.get('dribble'):
            ts = [e['from'] + i * 0.02 for i in range(int((e['to'] - e['from']) / 0.02) + 1)]
            for t in ts:
                if pos(pl, e['player'], t)[1] < HALF - 0.35:      # both feet + ball over the line (body centre 0.35 m past it)
                    t_front = t if t_front is None else min(t_front, t)
                    break
    if first_touch is not None:
        if t_front is None:
            ck('8 seconds (Art. 28)', 'n/a' if meta.get('endsInBackcourt') else D - first_touch <= 8.0,
               f'ball stays in the backcourt ({D - first_touch:.1f} s shown)')
        else:
            ck('8 seconds (Art. 28)', t_front - first_touch <= 8.0 or meta.get('eightSecondDemo'), f'{t_front - first_touch:.2f} s')
    if t_front is not None:
        back = [e for e in passes if e['t1'] > t_front + 1e-3 and pos(pl, e['to'], e['t1'])[1] > HALF + 0.05]
        ck('no backcourt return (Art. 30)', not back, str([(e['to'], e['t1']) for e in back]))
    # closely guarded
    worst = 0.0
    for h in holds:
        if h.get('dribble') or h['player'] not in OFF:
            continue
        run = 0.0
        t = h['from']
        while t <= h['to']:
            p = pos(pl, h['player'], t)
            if p[1] > ENDLINE:            # thrower-in: Art. 17 (5 s) applies, not Art. 27
                run = 0.0
            elif min(dist(p, pos(pl, x, t)) for x in DEF) <= 1.0:
                run += 0.02
                worst = max(worst, run)
            else:
                run = 0.0
            t += 0.02
    ck('closely guarded < 5 s (Art. 27)', worst < 5.0, f'longest {worst:.2f} s')
    # corner catches
    cc = [(e['to'], e['t1']) for e in passes if (lambda p: abs(p[0]) >= 5.2 and p[1] >= 24.5)(pos(pl, e['to'], e['t1']))]
    ck('no catch in the backcourt corner box', (not cc) or meta.get('cornerCatch'), str(cc) + (' (declared mistake demo)' if cc and meta.get('cornerCatch') else ''))
    # defence active while the ball is live in the backcourt
    lazy = []
    t = first_touch if first_touch is not None else (0.0 if meta.get('live') else 999.0)
    end_bc = min(D, t_front if t_front is not None else D)
    while t + 1.5 <= end_bc:
        b, _ = ball_pos(pl, t)
        for x in DEF:
            mv = max(dist(pos(pl, x, t), pos(pl, x, t + k * 0.1)) for k in range(1, 16))    # moved >= 0.25 m inside the window
            near = b is not None and min(dist(pos(pl, x, t + s), ball_pos(pl, t + s)[0] or b) for s in (0, 0.75, 1.5)) < 1.6
            deny = min(dist(pos(pl, x, t + 0.75), pos(pl, o, t + 0.75)) for o in OFF) < 1.2      # tight denial = active
            if mv < 0.25 and not near and not deny and not meta.get('freezeOk'):
                lazy.append((x, round(t, 2)))
        t += 0.5
    ck('defence active (no static defender while the ball is live in the backcourt)', not lazy, str(lazy[:6]))
    for c in pl.get('claims', []) + (pl.get('pbMeta') or {}).get('advantages', []):
        if c.get('type') != 'advantage':
            continue
        r = count_ahead(pl, c['t'])
        ok = r is not None and r[0] >= c['off'] and r[1] <= c['def']
        ck(f"advantage claim {c['off']}v{c['def']} at {c['t']}", ok, f'counted {r}')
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
        flag = 'n/a ' if r['pass'] == 'n/a' else ('PASS' if r['pass'] else 'FAIL')
        if r['pass'] is not True:
            print(f"{flag} {r['play']:28s} {r['check']}: {r['info']}")
    print(f"press-break rules: {sum(1 for r in allr if r['pass'] is True)}/{len(allr)} pass, {len(bad)} fail")
    if out:
        json.dump(allr, open(out, 'w'), indent=1)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
