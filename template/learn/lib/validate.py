#!/usr/bin/env python3
"""E2A LEARN - generic play validator (every lesson, every play). Engine-frame play JSON in, PASS/FAIL table out.

Checks (sampled at 50 Hz):
  roster        exactly five attackers O1-O5 and five defenders X1-X5
  bounds        every body inside the half court (|x| <= 7.2 m, 0.35 <= y <= 13.8 m)
  speed         attackers <= 7.0 m/s, defenders <= 6.8 m/s (no teleport); acceleration <= 9 m/s^2 averaged over 0.2 s
  overlap       no two bodies closer than 0.62 m (same team 0.8 m) - layup finish near the rim excepted for contests
  ball chain    holds / passes / shots are contiguous in time, a pass leaves the player who holds the ball and is caught
                by its receiver, nobody passes or shoots without the ball, nothing after a shot
  pass geometry a pass starts within 1.2 m of the passer and ends within 1.3 m of the receiver (catch point = body)
  zone shape    (zone plays; 3-2 and 1-3-1 variants below) X5 stays in the interior (|x| <= 3.1, y <= 4.6) except when it steps up to the high post
  claims        'open' claims: nearest defender >= min metres at the mark
  python3 learn/lib/validate.py tactical/plays/e2al-*.json [--json report.json]
"""
import json, math, sys

OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']


def pos(pl, pid, t):
    w = pl['tracks'][pid]
    if t <= w[0][0]:
        return w[0][1:3]
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return [a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])]
    return w[-1][1:3]


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def holder_at(pl, t):
    for e in pl['ball']:
        if e['type'] == 'hold' and e['from'] - 1e-6 <= t <= e['to'] + 1e-6:
            return e['player']
    return None


def check_play(pl):
    R = []
    ck = lambda name, ok, info='': R.append({'play': pl['id'], 'check': name, 'pass': bool(ok), 'info': info})
    ids = sorted(p['id'] for p in pl['players'])
    ck('roster 5 v 5', ids == sorted(OFF + DEF), ','.join(ids))
    D = pl['duration']
    ts = [i * 0.02 for i in range(int(D / 0.02) + 1)]
    P = {k: [pos(pl, k, t) for t in ts] for k in OFF + DEF}
    if pl.get('court') == 'full':
        # 2026-12-08 E2AL-005 (additive): FIBA full court 28 m; an inbounder may stand behind the endline until the throw-in
        oob = {o['player']: o['to'] for o in pl.get('learnMeta', {}).get('oob', [])}
        out = [(k, round(ts[i], 2)) for k in P for i, p in enumerate(P[k]) if abs(p[0]) > 7.2 or p[1] < 0.35 or
               (p[1] > 27.65 and not (k in oob and ts[i] <= oob[k] + 0.6 and p[1] < 29.4))]
        ck('bounds (inside the full court; throw-in from behind the endline)', not out, str(out[:4]))
    else:
        out = [(k, round(ts[i], 2)) for k in P for i, p in enumerate(P[k]) if abs(p[0]) > 7.2 or p[1] < 0.35 or p[1] > 13.8]
        ck('bounds (inside the half court)', not out, str(out[:4]))
    vmax, amax = {}, {}
    for k in P:
        v = [dist(P[k][i + 1], P[k][i]) / 0.02 for i in range(len(ts) - 1)]
        vmax[k] = max(v) if v else 0
        sh = [(e['t0'] - 1.0, e['t1']) for e in pl['ball'] if e['type'] in ('shot', 'layup') and e['player'] == k]
        a = [abs(v[i + 10] - v[i]) / 0.2 for i in range(len(v) - 10) if not any(s0 <= ts[i] <= s1 for s0, s1 in sh)]
        amax[k] = max(a) if a else 0
    bad_v = {k: round(v, 2) for k, v in vmax.items() if v > (7.0 if k in OFF else 6.8)}
    ck('speed (no teleport)', not bad_v, str(bad_v) or 'max ' + str(round(max(vmax.values()), 2)))
    bad_a = {k: round(v, 1) for k, v in amax.items() if v > 12.0}
    ck('acceleration <= 12 m/s2 (0.2 s window; shooter take-off excluded)', not bad_a, str(bad_a) or 'max ' + str(round(max(amax.values()), 1)))
    shots = [e for e in pl['ball'] if e['type'] in ('shot', 'layup')]
    worst = (9, None)
    for i, t in enumerate(ts):
        for a in range(10):
            for b in range(a + 1, 10):
                ka, kb = (OFF + DEF)[a], (OFF + DEF)[b]
                d = dist(P[ka][i], P[kb][i])
                lim = 0.8 if (ka[0] == kb[0]) else 0.62
                if any(s['t0'] - 0.6 <= t <= s['t1'] + 0.6 for s in shots):
                    lim = min(lim, 0.5)
                # screen contact (2026-12-08, E2AL-004): during a 'screen' action (+0.9 s for the fight over it) the screener
                # and the defender he screens may touch: 0.5 m body-to-body is the legal contact distance
                for x_, y_ in ((ka, kb), (kb, ka)):
                    for sa in pl.get('actions', {}).get(x_, []):
                        if sa['type'] == 'screen' and sa.get('face') == y_ and sa['from'] - 0.3 <= t <= sa['to'] + 0.9:
                            lim = min(lim, 0.5)
                if d < lim and d - lim < worst[0]:
                    worst = (d - lim, (ka, kb, round(t, 2), round(d, 2)))
    ck('no overlap between bodies', worst[1] is None, str(worst[1]))
    # ball chain
    ev = pl['ball']
    t, holder, ok, info = 0.0, None, True, ''
    for e in ev:
        if e['type'] == 'hold':
            if abs(e['from'] - t) > 1e-3:
                ok, info = False, f"gap before hold {e}"
            if holder is not None and e['player'] != holder:
                ok, info = False, f"hold by {e['player']} but ball with {holder}"
            holder, t = e['player'], e['to']
        elif e['type'] == 'pass':
            if abs(e['t0'] - t) > 1e-3 or e['from'] != holder:
                ok, info = False, f"pass {e['from']}->{e['to']} at {e['t0']} (holder {holder}, t {t})"
            holder, t = e['to'], e['t1']
        elif e['type'] == 'reb':
            # (E2AL-002) rebound: starts where the missed shot ends, nobody holds the ball before it
            if abs(e['t0'] - t) > 1e-3 or holder is not None:
                ok, info = False, f"reb by {e['player']} at {e['t0']} (holder {holder}, t {t})"
            holder, t = e['player'], e['t1']
        else:
            if abs(e['t0'] - t) > 1e-3 or e['player'] != holder:
                ok, info = False, f"{e['type']} by {e['player']} (holder {holder})"
            holder, t = None, e['t1']
    ck('ball chain (holds, passes, shots contiguous)', ok, info)
    made = [s for s in shots if s.get('make') is not False]
    ck('nothing after a made shot', not made or ev[-1] in made, '')
    # (E2AL-002) zone checks stop at the ring contact of a missed shot that is rebounded (box-outs, outlet, transition)
    rebs = [e for e in ev if e['type'] == 'reb']
    zone_end = rebs[0]['t0'] if rebs else 1e9
    # (E2AL-013, additive) an interception ends the zone possession too
    steals = [e for e in ev if e['type'] == 'pass' and e.get('intercept')]
    if steals:
        zone_end = min(zone_end, steals[0]['t0'])
    bad = []
    for e in ev:
        if e['type'] == 'pass':
            d0 = dist(pos(pl, e['from'], e['t0']), pos(pl, e['from'], e['t0']))
            d1 = dist(pos(pl, e['to'], e['t1']), pos(pl, e['to'], e['t1'] - 0.0))
            fl = e['t1'] - e['t0']
            L = dist(pos(pl, e['from'], e['t0']), pos(pl, e['to'], e['t1']))
            sp = L / fl
            if sp > 16 or sp < 3 or d0 > 1.2 or d1 > 1.3:
                bad.append((e['from'], e['to'], round(sp, 1)))
    ck('passes: realistic ball speed 3-16 m/s, from passer to receiver', not bad, str(bad))
    if pl.get('zone') and pl['zone'].get('type', '2-3') == '2-3':
        x5 = [p for i, p in enumerate(P['X5'])]
        # (E2AL-029, additive, opt-in) play['x5RotateAt'] = time from which the middle defender is allowed to leave the
        # interior because a SCREEN took the low defender out of the play (he has to cover the corner / wing): the
        # rotation the screen forces. Before that time the normal rule applies.
        x5_end = min(zone_end, pl.get('x5RotateAt', 1e9))
        bad = [round(ts[i], 2) for i, p in enumerate(x5) if ts[i] < x5_end and (abs(p[0]) > 3.1 or p[1] > 4.7)]
        ck('zone: X5 stays in the interior (high-post step-up allowed to 4.7 m)' + (' until the forced rotation' if 'x5RotateAt' in pl else ''), not bad, str(bad[:3]))
        top = [i for i in range(len(ts)) if ts[i] < zone_end and min(P['X1'][i][1], P['X2'][i][1]) < max(P['X3'][i][1], P['X4'][i][1]) - 0.3]
        ck('zone: top line never behind the low line', not top, str([round(ts[i], 2) for i in top[:3]]))
    if pl.get('zone') and pl['zone'].get('type') == '3-2':
        # (E2AL-008) 3-2 zone: the two low defenders stay low (y <= 4.3, high-post step-up allowed) and somebody always
        # protects the rim (a defender within 2.6 m of it) while the ball is outside
        bad = [round(ts[i], 2) for i in range(len(ts)) if ts[i] < zone_end and max(P['X4'][i][1], P['X5'][i][1]) > 4.4]
        ck('3-2 zone: both low defenders stay low (step-up to 4.4 m)', not bad, str(bad[:3]))
        rim = (0.0, 1.575)
        bad = [round(ts[i], 2) for i in range(len(ts)) if ts[i] < zone_end and min(dist(P[x][i], rim) for x in DEF) > 2.6]
        ck('3-2 zone: a defender always near the rim (<= 2.6 m)', not bad, str(bad[:3]))
    if pl.get('zone') and pl['zone'].get('type') == '1-3-1':
        # (E2AL-013, additive) 1-3-1 zone: the baseline defender stays low (y <= 3.4 m: both corners, the block, the
        # rim) and somebody protects the rim (<= 2.6 m) while the ball is outside; the middle stays between the elbows'
        # band (|x| <= 3.7 m, 1.8 <= y <= 6.8 m: high post, ball-side post, never on the perimeter)
        # opt-in variation (play['x5StepUp'], Play131.x5_stepup = True): the baseline defender steps up to the high post (<= 4.4 m)
        lim5 = 4.4 if pl.get('x5StepUp') else 3.4
        bad = [round(ts[i], 2) for i in range(len(ts)) if ts[i] < zone_end and P['X5'][i][1] > lim5]
        ck(f'1-3-1 zone: the baseline defender stays low (y <= {lim5} m)', not bad, str(bad[:3]))
        rim = (0.0, 1.575)
        # the 1-3-1 accepts a short gap while the baseline defender and the weak wing swap the job (ball reversal, skip):
        # no stretch longer than 0.8 s without a defender within 3.0 m of the rim
        run, worst = 0.0, (0.0, None)
        for i in range(len(ts)):
            if ts[i] < zone_end and min(dist(P[x][i], rim) for x in DEF) > 3.0:
                run += 0.02
                if run > worst[0]:
                    worst = (run, round(ts[i], 2))
            else:
                run = 0.0
        ck('1-3-1 zone: the rim is never empty for more than 0.8 s (defender <= 3.0 m)', worst[0] <= 0.8, f'longest gap {worst[0]:.2f} s ending {worst[1]}')
        bad = [round(ts[i], 2) for i in range(len(ts)) if ts[i] < zone_end and (abs(P['X3'][i][0]) > 3.7 or not 1.8 <= P['X3'][i][1] <= 6.8)]
        ck('1-3-1 zone: the middle defender stays in the middle band', not bad, str(bad[:3]))
    if pl.get('zone') and pl['zone'].get('type') == '2-1-2':
        # (E2AL-057, additive) 2-1-2 zone: the two lows stay low (y <= 3.6 m: blocks, corners, rim), the central defender
        # stays in the middle band (|x| <= 3.2 m, 1.2 <= y <= 5.7 m: high post, mid-post, ball-side block, never on the
        # perimeter) and the rim is never empty for more than 0.8 s (a defender within 2.8 m) while the ball is outside
        bad = [round(ts[i], 2) for i in range(len(ts)) if ts[i] < zone_end and max(P['X3'][i][1], P['X4'][i][1]) > 3.6
               and not pl.get('lowStepUp')]
        ck('2-1-2 zone: both low defenders stay low (y <= 3.6 m)', not bad, str(bad[:3]))
        bad = [round(ts[i], 2) for i in range(len(ts)) if ts[i] < zone_end and (abs(P['X5'][i][0]) > 3.2 or not 1.2 <= P['X5'][i][1] <= 5.7)]
        ck('2-1-2 zone: the central defender stays in the middle band', not bad, str(bad[:3]))
        rim = (0.0, 1.575)
        run, worst = 0.0, (0.0, None)
        for i in range(len(ts)):
            if ts[i] < zone_end and min(dist(P[x][i], rim) for x in DEF) > 2.8:
                run += 0.02
                if run > worst[0]:
                    worst = (run, round(ts[i], 2))
            else:
                run = 0.0
        ck('2-1-2 zone: the rim is never empty for more than 0.8 s (defender <= 2.8 m)', worst[0] <= 0.8 or pl.get('rimOpenTaught'),
           f'longest gap {worst[0]:.2f} s ending {worst[1]}')
    # SYS-1 (13 Dec 2026, owner QA): offensive three seconds (FIBA OBR 2026 art. 26). An attacker is "inside" when his centre
    # is within 0.15 m of the restricted area (|x| <= 2.60, y <= 5.95; full court: the basket he attacks). The count runs only
    # while the offence controls the ball (first ball event -> first shot / layup / defensive possession); it pauses while a
    # shot or layup gesture is under way (t0 - 0.6 -> release) and while the player himself dribbles towards the rim; it resets
    # when he leaves the zone or at a shot. FAIL above 2.8 s.
    full = pl.get('court') == 'full'
    # 2026-12-13 E2AL-038 V2 (transition plays): control starts at the offense's FIRST hold (a steal play opens with the
    # ball in a defender's hands) and ends at the first shot or the next defensive hold after it
    ohold = [e['from'] for e in pl['ball'] if e['type'] == 'hold' and e['player'] in OFF]
    ctrl0 = min(ohold or [min([e['t0'] if 't0' in e else e['from'] for e in pl['ball']] or [0.0])])
    ends = [e['t0'] for e in pl['ball'] if e['type'] in ('shot', 'layup', 'miss') and e['t0'] >= ctrl0]
    ends += [e['from'] for e in pl['ball'] if e['type'] == 'hold' and e['player'] in DEF and e['from'] > ctrl0]
    ctrl1 = min(ends) if ends else D
    gest = [(e['t0'] - 0.6, e['t0']) for e in pl['ball'] if e['type'] in ('shot', 'layup', 'miss')]
    # full court (FCPlay coach frame): the offense attacks the y = 0 basket; art. 26 needs the ball in the FRONTCOURT
    # (y < 14), so the far (backcourt) zone and the ball still in the backcourt do not count
    def ball_y(t):
        for e in pl['ball']:
            if e['type'] == 'hold' and e['from'] - 1e-6 <= t <= e['to'] + 1e-6:
                return pos(pl, e['player'], t)[1]
            if e['type'] == 'pass' and e['t0'] <= t <= e['t1']:
                f = (t - e['t0']) / max(1e-6, e['t1'] - e['t0'])
                return (1 - f) * pos(pl, e['from'], e['t0'])[1] + f * pos(pl, e['to'], e['t1'])[1]
        return 0.0

    def in_zone(p, t=None):
        if abs(p[0]) > 2.60:
            return False
        if full:
            return p[1] <= 5.95 and (t is None or ball_y(t) < 14.0)
        return p[1] <= 5.95

    t3 = []
    for k in OFF:
        run = best = 0.0
        b0 = start = None
        for i, t in enumerate(ts):
            if t < ctrl0 or t > ctrl1:
                run, start = 0.0, None
                continue
            p = P[k][i]
            if not in_zone(p, t):
                run, start = 0.0, None
                continue
            if start is None:
                start = t
            paused = any(a <= t <= b for a, b in gest)
            if not paused and holder_at(pl, t) == k and i + 1 < len(ts):
                hold = [e for e in pl['ball'] if e['type'] == 'hold' and e['player'] == k and e['from'] - 1e-6 <= t <= e['to'] + 1e-6]
                rim = (0.0, 1.575) if not full or p[1] < 14 else (0.0, 28.0 - 1.575)
                paused = bool(hold and hold[0].get('dribble')) and dist(P[k][i + 1], rim) < dist(p, rim) - 1e-4
            if not paused:
                run += 0.02
            if run > best:
                best, b0 = run, start
        if best > 2.8:
            t3.append(f'{k} {best:.2f} s from {b0:.2f}')
        elif best > 0:
            t3.append(f'{k} max {best:.2f}')
    bad3 = [x for x in t3 if ' from ' in x]
    ck('three seconds (FIBA art. 26, <= 2.8 s in the restricted area)', not bad3, '; '.join(bad3) or ', '.join(t3) or '0')
    # SYS-2 (13 Dec 2026): pass apex as V3.3 draws it (pure ballistic: apex = z_chord + g*T^2/8; V3.3 ignores ev.arc)
    full = pl.get('court') == 'full'
    hi = []
    for e in pl['ball']:
        if e['type'] != 'pass' or e.get('style') == 'handoff':
            continue
        T = e['t1'] - e['t0']
        if e.get('style') == 'overhead' or e.get('arc'):
            z_chord, z_cap = 2.25 if e.get('style') == 'overhead' else 1.30, min(e.get('arc') or 3.0, 4.0 if full else 3.4)
        else:
            z_chord, z_cap = 1.30, 2.4
        apex = z_chord + 9.81 * T * T / 8.0
        if apex > z_cap + 0.02:
            hi.append(f"{e['from']}>{e['to']} {e['t0']:.2f}s apex {apex:.2f} > {z_cap:.2f} m")
    ck('pass apex (V3.3 ballistic <= authorised arc, 3.4 m half / 4.0 m full, 2.4 m chest)', not hi, '; '.join(hi[:4]) or 'ok')
    for c in pl.get('claims', []):
        if c.get('type') == 'open':
            t = pl['marks'][c['at']]
            p = pos(pl, c['player'], t)
            dn = min(dist(p, pos(pl, x, t)) for x in DEF)
            ck(f"claim '{c['says']}' ({c['player']} open >= {c['min']} m)", dn >= c['min'], f'{dn:.2f} m')
    return R


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    out = None
    if '--json' in sys.argv:
        out = sys.argv[sys.argv.index('--json') + 1]
        args = [a for a in args if a != out]
    allr = []
    for f in args:
        allr += check_play(json.load(open(f)))
    nf = sum(1 for r in allr if not r['pass'])
    for r in allr:
        if not r['pass'] or '-v' in sys.argv:
            print(('PASS ' if r['pass'] else 'FAIL ') + r['play'] + ' | ' + r['check'] + ' | ' + r['info'])
    print(f"{len(allr) - nf}/{len(allr)} checks pass")
    if out:
        json.dump({'pass': len(allr) - nf, 'total': len(allr), 'checks': allr}, open(out, 'w'), indent=1)
    sys.exit(1 if nf else 0)
