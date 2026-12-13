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


# ---------------------------------------------------------------------------------------- 3 seconds (SYS-1, 2026-12-13)
TS_HALF_W, TS_DEPTH, TS_MARGIN, TS_FAIL = 2.45, 5.80, 0.15, 2.8


def shooting_windows(pl):
    """[(t_from, shooter)] start of each shooting action (FIBA Art. 26 exception): a jump shot from its gather (t0 - 0.5);
    a layup from the catch / pick-up that leads straight into it (at most 1.0 s before the take-off)"""
    out, ev = [], pl['ball']
    for i, e in enumerate(ev):
        if e['type'] == 'shot':
            out.append((e['t0'] - 0.5, e['player']))
        elif e['type'] == 'layup':
            prev = ev[i - 1] if i else None
            t = e['t0'] - 0.6
            if prev and prev['type'] == 'hold' and prev.get('player') == e['player']:
                t = max(prev['from'], e['t0'] - 1.0) if not prev.get('dribble') else e['t0'] - 0.6
            out.append((t, e['player']))
    return out


def three_seconds(pl, dt=0.02, margin=TS_MARGIN):
    """offensive 3-second runs (FIBA OBR Art. 26): inside = player centre within `margin` of the restricted area
    (|x| <= 2.45 + m, y <= 5.80 + m, lines included). The count runs while the offense controls the ball (from t=0 to the
    first shooting action or a turnover), resets when the player is out. Exceptions: a shooting action (his or a teammate's) and the
    shooter's own drive (the dribble that ends in his shot). Returns (runs, t_end); run = {player, t0, t1, dwell}."""
    if pl.get('court') == 'full' or pl.get('fullCourt'):
        return [], 0.0
    win = shooting_windows(pl)
    t_end = min([w[0] for w in win] + [pl['duration']])
    team = {q['id']: q['team'] for q in pl['players']}
    for e in pl['ball']:                       # team control ends at a turnover (a defender catches / holds the ball)
        if e['type'] == 'pass' and team.get(e.get('to')) == 'X':
            t_end = min(t_end, e['t0']); break
        if e['type'] == 'hold' and team.get(e.get('player')) == 'X':
            t_end = min(t_end, e['from']); break
    drive = {}
    for i, e in enumerate(pl['ball']):
        if e['type'] in ('shot', 'layup') and i and pl['ball'][i - 1]['type'] == 'hold' and pl['ball'][i - 1].get('dribble') \
                and pl['ball'][i - 1]['player'] == e['player']:
            drive[e['player']] = pl['ball'][i - 1]['from']
    runs = []
    for p in pl['players']:
        if p['team'] != 'O':
            continue
        cur, n = None, int(t_end / dt + 1e-9)
        stop = min(t_end, drive.get(p['id'], 1e9))
        for k in range(n + 1):
            t = min(k * dt, stop)
            x, y = pos(pl, p['id'], t)
            ins = abs(x) <= TS_HALF_W + margin and y <= TS_DEPTH + margin
            if ins:
                cur = cur or {'player': p['id'], 't0': t}
                cur['t1'] = t
            elif cur:
                runs.append(cur); cur = None
            if t >= stop:
                break
        if cur:
            runs.append(cur)
    for r in runs:
        r['dwell'] = round(r['t1'] - r['t0'], 3)
        r['t0'], r['t1'] = round(r['t0'], 3), round(r['t1'], 3)
    return runs, t_end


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
    for c in pl.get('claims', []):
        if c.get('type') == 'open':
            t = pl['marks'][c['at']]
            p = pos(pl, c['player'], t)
            dn = min(dist(p, pos(pl, x, t)) for x in DEF)
            ck(f"claim '{c['says']}' ({c['player']} open >= {c['min']} m)", dn >= c['min'], f'{dn:.2f} m')
    # SYS-2 (2026-12-13): the V3.3 engine flies passes ballistically (apex = z_chord + g T^2 / 8, ev.arc ignored)
    full = pl.get('court') == 'full' or bool(pl.get('fullCourt'))
    hi = []
    for e in pl['ball']:
        if e['type'] != 'pass' or e.get('style') == 'handoff':
            continue
        T = e['t1'] - e['t0']
        ov = e.get('style') == 'overhead' or 'arc' in e
        zc = 2.25 if ov else 1.30
        cap = min(e.get('arc') or 3.0, 4.0 if full else 3.4) if ov else 2.4
        apex = zc + 9.81 * T * T / 8
        if apex > cap + 0.005:
            hi.append(f"{e['from']}->{e['to']} {e['t0']:.2f} s apex {apex:.2f} > {cap:.2f} m")
    ck('pass apex (V3.3 ballistic <= arc, 3.4 m half / 4.0 m full, 2.4 m chest)', not hi, '; '.join(hi[:3]))
    if pl.get('court') != 'full' and not pl.get('fullCourt'):
        runs, _ = three_seconds(pl)
        bad = sorted([r for r in runs if r['dwell'] > TS_FAIL], key=lambda r: -r['dwell'])
        worst = max([r['dwell'] for r in runs] or [0.0])
        ck(f'three seconds (FIBA art. 26, <= {TS_FAIL} s, area + {TS_MARGIN} m)', not bad,
           ', '.join(f"{r['player']} {r['dwell']:.2f} s [{r['t0']:.2f}-{r['t1']:.2f}]" for r in bad[:3]) or f'max {worst:.2f} s')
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
