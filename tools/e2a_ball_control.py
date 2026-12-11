#!/usr/bin/env python3
"""E2A BALL CONTROL VALIDATOR + PASS ORIENTATION VALIDATOR + STATIONARY HANDOFF VALIDATOR (2026-12-11, BSTS V3).

Reads a play (tactical/plays/*.json) and the engine dump of what the renderer DRAWS (scripts/dump-play-frames.mts, 60 Hz).
Generic: works on any play; play-specific contracts (stationary hand-off holder) are passed as arguments or read from
the play's optional `contracts` block. It flags, it does not prove legality: a PASS here + visual/sports review is needed.

  python3 -I tools/e2a_ball_control.py --play tactical/plays/bsts-v3.json --dump /tmp/dump.json --out report.md [--json r.json]

Checks (Basketball Action Contracts, see produccion/E2A_BASKETBALL_ACTION_CONTRACTS.md):
  BALL_SINGLE_STATE   every frame has exactly one ball state: held by ONE player, in flight (pass/shot/layup), or free
                      after a make (only after the scoring event)
  BALL_CONTINUITY     ball speed <= 26 m/s every frame (no teleport, no socket jump), never below the floor (z >= 0.10 m)
  NO_TRAVEL           a holder WITHOUT dribble (hold, pocket, gather) moves <= 1.0 m after the catch/gather (two-step
                      gather) and never runs > 1.3 m/s for > 0.30 s while holding; catches on the move get 0.6 s to stop
  DRIBBLE_CONTACT     a dribbling holder moving > 1.0 m/s has a floor contact (ball z < 0.25 m) at least every 0.75 s
  PASS_ORIENTATION    at release, body heading vs direction to the catch point within the style's limit
                      (chest 35, bounce 40, overhead 50 deg; handoff 110 deg = side hand-off) and the body is already
                      within limit + 15 deg 0.20 s before the release (preparation, not a last-frame snap)
  PASS_LOWER_BODY     (not hand-offs) the hips/feet travel facing (play.ts `facing`) within limit + 10 deg at t0-0.2/-0.1/t0:
                      V2 cause of the 'backwards pass' look (upper body to the target, legs 58-63 deg off)
  PASS_FLIGHT         a pass leaves from the passer's hands: first flight frame within 0.6 m of the passer's centre
  STATIONARY_HOLDER   (contract; AUTO for every hand-off giver who caught a pass) holder displacement <= 0.15 m and speed <= 0.35 m/s from catch + settle to the transfer;
                      he starts his next move only AFTER the transfer (speed < 0.5 m/s until t_transfer + 0.05)
"""
import argparse, json, math

ap = argparse.ArgumentParser()
ap.add_argument('--play', required=True); ap.add_argument('--dump', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--json'); ap.add_argument('--stationary', action='append', default=[],
                help='PLAYER:T_CATCH:T_TRANSFER (seconds or mark names), e.g. O4:catch1:hoT0')
a = ap.parse_args()
P = json.load(open(a.play)); D = json.load(open(a.dump)); F = D['frames']; fps = D['fps']; M = P.get('marks', {})
ev = P['ball']
rows = []


def check(scope, name, ok, val):
    rows.append({'scope': scope, 'check': name, 'ok': bool(ok), 'value': val})


def tv(x):
    return float(M[x]) if isinstance(x, str) and x in M else float(x)


def fr(t):
    return F[max(0, min(len(F) - 1, int(round(t * fps))))]


def wrap(x):
    return (x + math.pi) % (2 * math.pi) - math.pi


score_t = min([e['t1'] for e in ev if e['type'] in ('shot', 'layup') and e.get('make')] or [1e9])

# BALL_SINGLE_STATE
bad = [f['t'] for f in F if f['h'] is None and f['fl'] is None and f['t'] < score_t - 1e-6]
check('ball', 'BALL_SINGLE_STATE: one owner or in flight every frame before the score', not bad, bad[:5] or 'ok')

# BALL_CONTINUITY
jumps, under = [], []
for p_, q_ in zip(F, F[1:]):
    v = math.dist(p_['B'], q_['B']) * fps
    if v > 26 and q_['fl'] not in ('shot',):
        jumps.append((q_['t'], round(v, 1)))
    if q_['B'][2] < 0.10:
        under.append(q_['t'])
check('ball', 'BALL_CONTINUITY: ball speed <= 26 m/s every frame (no teleport / socket jump)', not jumps, jumps[:5] or 'ok')
check('ball', 'BALL_CONTINUITY: ball never below the floor (z >= 0.10 m)', not under, under[:5] or 'ok')

# NO_TRAVEL / DRIBBLE_CONTACT (per hold event)
travel, dcon = [], []
for e in ev:
    if e['type'] != 'hold':
        continue
    pid, t0, t1 = e['player'], e['from'], e['to']
    seg = [f for f in F if t0 <= f['t'] <= t1]
    if not seg:
        continue
    if not e.get('dribble'):
        settle = 0.6
        base = next((f for f in seg if f['t'] >= t0 + settle), seg[-1])
        moved = max(math.dist(f['P'][pid][:2], base['P'][pid][:2]) for f in seg if f['t'] >= base['t'])
        run_s, worst = 0.0, 0.0
        for f in seg:
            if f['t'] < t0 + settle:
                continue
            sp = math.hypot(*f['P'][pid][2:4])
            run_s = run_s + 1 / fps if sp > 1.3 else 0.0
            worst = max(worst, run_s)
        if moved > 1.0 or worst > 0.30:
            travel.append({'player': pid, 'from': t0, 'to': t1, 'moved_m': round(moved, 2), 'run_s': round(worst, 2)})
    else:
        last, gap = None, 0.0
        for f in seg:
            sp = math.hypot(*f['P'][pid][2:4])
            if f['B'][2] < 0.25:
                last = f['t']
            elif sp > 1.0 and last is not None and f['t'] - last > 0.75:
                gap = max(gap, f['t'] - last)
        if gap:
            dcon.append({'player': pid, 'from': t0, 'gap_s': round(gap, 2)})
check('possession', 'NO_TRAVEL: no holder carries the ball without a dribble (<= 1.0 m after the gather, no run > 0.3 s)', not travel, travel or 'ok')
check('possession', 'DRIBBLE_CONTACT: a moving dribbler touches the floor at least every 0.75 s', not dcon, dcon or 'ok')

# PASS_ORIENTATION / PASS_FLIGHT
LIM = {'chest': 35, 'bounce': 40, 'overhead': 50, 'handoff': 110}
porient, pflight, plog, pface = [], [], [], []
for e in ev:
    if e['type'] != 'pass':
        continue
    st = e.get('style', 'chest'); lim = LIM.get(st, 35)
    f0, f1 = fr(e['t0']), fr(e['t1'])
    A = f0['P'][e['from']]
    tgt = f1['P'][e['to']][:2] if st != 'handoff' else f0['P'][e['to']][:2]
    ang = math.atan2(tgt[1] - A[1], tgt[0] - A[0])
    d0 = abs(math.degrees(wrap(A[4] - ang)))
    Ap = fr(e['t0'] - 0.20)['P'][e['from']]
    angp = math.atan2(tgt[1] - Ap[1], tgt[0] - Ap[0])
    dp = abs(math.degrees(wrap(Ap[4] - angp)))
    plog.append({'pass': f"{e['from']}->{e['to']}", 't0': e['t0'], 'style': st, 'body_vs_target_deg': round(d0, 1),
                 'at_t0_minus_0.2': round(dp, 1), 'limit': lim})
    if d0 > lim or dp > lim + 15:
        porient.append(plog[-1])
    if st != 'handoff':           # the LOWER BODY too: play.ts travel facing (hips/feet) must agree with the upper body
        fz = [abs(math.degrees(wrap(fr(e['t0'] - k)['P'][e['from']][5] - ang))) for k in (0.2, 0.1, 0.0)]
        plog[-1]['travel_facing_deg'] = [round(x) for x in fz]
        if max(fz) > lim + 10:
            pface.append(plog[-1])
    fl = next((f for f in F if f['t'] >= e['t0'] and f['fl']), None)
    if fl is not None:
        dd = math.dist(fl['B'][:2], fl['P'][e['from']][:2])
        if dd > 0.6:
            pflight.append({'pass': f"{e['from']}->{e['to']}", 'release_dist_m': round(dd, 2)})
check('passing', 'PASS_ORIENTATION: body squared to the target at release and 0.2 s before (style limits)', not porient, porient or plog)
check('passing', 'PASS_LOWER_BODY: hips/feet travel facing agrees with the target at t0-0.2 / -0.1 / t0 (no "passing backwards" look)', not pface, pface or 'ok')
check('passing', 'PASS_FLIGHT: the ball leaves from the passer (first flight frame <= 0.6 m from his centre)', not pflight, pflight or 'ok')

# STATIONARY_HOLDER contracts
specs = list(a.stationary) + [f"{c['player']}:{c['from']}:{c['transfer']}" for c in P.get('contracts', {}).get('stationaryHolder', [])]
# E2A DEFAULT (owner BSTS V3): a hand-off giver who RECEIVED the ball by a pass is a STATIONARY_HANDOFF_HOLDER (catch, set the
# feet, wait, hand off; never walks or dribbles the ball to the hand-off spot). Opt out per play: contracts.autoStationary = false.
if P.get('contracts', {}).get('autoStationary', True):
    named = {x.split(':')[0] for x in specs}
    for e in ev:
        if e['type'] == 'pass' and e.get('style') == 'handoff' and e['from'] not in named:
            prev = [q for q in ev if q['type'] == 'pass' and q.get('to') == e['from'] and q['t1'] <= e['t0']]
            if prev:
                specs.append(f"{e['from']}:{prev[-1]['t1']}:{e['t0']}"); named.add(e['from'])
for sp_ in specs:
    pid, tc, tt = sp_.split(':'); tc, tt = tv(tc), tv(tt)
    settle = tc + 0.25
    seg = [f for f in F if settle <= f['t'] <= tt]
    p0 = seg[0]['P'][pid][:2]
    disp = max(math.dist(f['P'][pid][:2], p0) for f in seg)
    vmax = max(math.hypot(*f['P'][pid][2:4]) for f in seg)
    check('handoff', f'STATIONARY_HOLDER {pid}: established after the catch, no travel until the transfer ({settle:.2f}-{tt:.2f} s)',
          disp <= 0.15 and vmax <= 0.35, {'max_disp_m': round(disp, 3), 'max_speed': round(vmax, 2)})
    early = [f['t'] for f in F if tt - 0.6 <= f['t'] <= tt + 0.05 and math.hypot(*f['P'][pid][2:4]) > 0.5]
    check('handoff', f'STATIONARY_HOLDER {pid}: next move starts only after the transfer', not early, early[:3] or 'ok')

n_ok = sum(r['ok'] for r in rows)
md = [f"# E2A Ball Control / Pass Orientation / Stationary Hand-off - {P['id']}", '',
      f"{n_ok}/{len(rows)} PASS (dump {a.dump.split('/')[-1]}, {fps} Hz). Automatic flags only: combine with visual + sports review.", '',
      '| | scope | check | value |', '|---|---|---|---|']
md += [f"| {'PASS' if r['ok'] else 'FAIL'} | {r['scope']} | {r['check']} | {json.dumps(r['value'])[:400]} |" for r in rows]
open(a.out, 'w').write('\n'.join(md) + '\n')
if a.json:
    json.dump(rows, open(a.json, 'w'), indent=1)
print(f'{n_ok}/{len(rows)} PASS')
