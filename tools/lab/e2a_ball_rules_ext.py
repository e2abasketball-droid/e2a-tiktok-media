#!/usr/bin/env python3
"""E2A INNOVATION LAB - A2 ball / pass / body rules, EXTENSION of tools/e2a_ball_control.py (2026-12-19, opt-in).

Same inputs as e2a_ball_control.py: a play (tactical/plays/*.json) and the engine dump of what the renderer DRAWS
(scripts/dump-play-frames.mts). It adds the checks that the base validator does not cover. It changes no engine
default and no approved render: it only reads and flags. A PASS here is structural/physical evidence, never proof of
natural motion (that needs a human visual + sports review).

  python3 -I tools/lab/e2a_ball_rules_ext.py --play P.json --dump D.json --out report.md [--json rows.json]

Checks (scope / id):
  passing    PASS_TARGET_TEAMMATE   every pass goes to a team-mate of the passer (no pass to a defender)
  passing    PASS_LANE_CLEAR        while a (non hand-off) pass is in flight below 2.3 m, no opponent centre is closer than
                                    0.35 m to the ball's floor projection (the ball does not fly through a body)
  catching   CATCH_ARRIVAL          at the pass end the ball is within 0.75 m of the receiver's centre
  catching   CATCH_CONTROL          after a catch the receiver controls the ball >= 0.12 s before the next pass/shot
  possession HOLDER_DISTANCE        whenever a player holds the ball it stays within 0.95 m of his centre (no floating ball)
  possession DRIBBLE_POCKET         a holder marked dribble=true touches the floor at least every 1.6 s even when slow
                                    (a "dribble" with the ball glued to the wrist for seconds is a carry)
  body       BODY_OVERLAP           no two players' centres closer than 0.42 m for more than 0.10 s (bodies interpenetrate)
  shooting   SHOT_ORIENTATION       at a shot/layup start the shooter's body heading is within 60 deg of the rim
NOT covered (reported as NOT_COVERED, never as PASS): foot skating (the dump has no feet), hand-ball contact radius
(use template/learn/tools/ball_contact_audit.mts), overlay anchoring (needs reel props).
"""
import argparse
import json
import math

HOOP = (0.0, 1.575)
LIM = dict(lane=0.35, lane_z=2.3, arrive=0.75, control=0.12, holder=0.95, pocket=1.6, overlap=0.42,
           overlap_s=0.10, shot_deg=60.0, floor_z=0.25)


def wrap(x):
    return (x + math.pi) % (2 * math.pi) - math.pi


def run(play, dump):
    F, fps = dump['frames'], dump['fps']
    team = {p['id']: p.get('team', p['id'][0]) for p in play['players']}
    ev = play['ball']
    rows = []

    def check(scope, cid, ok, val):
        rows.append({'scope': scope, 'check': cid, 'ok': bool(ok), 'value': val})

    def fr(t):
        return F[max(0, min(len(F) - 1, int(round(t * fps))))]

    passes = [e for e in ev if e['type'] == 'pass']

    bad = [f"{e['from']}->{e['to']}" for e in passes if team.get(e['to']) != team.get(e['from'])]
    check('passing', 'PASS_TARGET_TEAMMATE', not bad, bad or 'ok')

    lane = []
    for e in passes:
        if e.get('style') == 'handoff':
            continue
        opp = [p for p in team if team[p] != team[e['from']]]
        worst = None
        for f in F:
            if not (e['t0'] + 0.05 <= f['t'] <= e['t1'] - 0.05) or f['B'][2] > LIM['lane_z']:
                continue
            for p in opp:
                d = math.dist(f['B'][:2], f['P'][p][:2])
                if d < LIM['lane'] and (worst is None or d < worst[2]):
                    worst = (f['t'], p, round(d, 2))
        if worst:
            lane.append({'pass': f"{e['from']}->{e['to']}", 't': worst[0], 'through': worst[1], 'dist_m': worst[2]})
    check('passing', 'PASS_LANE_CLEAR', not lane, lane or 'ok')

    arr, ctl = [], []
    for e in passes:
        # last frame still in flight: the ball must ARRIVE at the receiver (ownership snapping at t1 hides a miss)
        fl_ = [f for f in F if f['fl'] and e['t0'] < f['t'] < e['t1'] + 1e-6] or [fr(e['t1'])]
        f1 = fl_[-1]
        d = math.dist(f1['B'][:2], f1['P'][e['to']][:2])
        if d > LIM['arrive']:
            arr.append({'pass': f"{e['from']}->{e['to']}", 't1': e['t1'], 'miss_m': round(d, 2)})
        nxt = min((q.get('t0', 1e9) for q in ev if q['type'] in ('pass', 'shot', 'layup')
                   and q.get('from', q.get('player')) == e['to'] and q.get('t0', -1) >= e['t1'] - 1e-6), default=None)
        if nxt is not None and nxt - e['t1'] < LIM['control']:
            ctl.append({'catch': f"{e['from']}->{e['to']}", 'control_s': round(nxt - e['t1'], 3)})
    check('catching', 'CATCH_ARRIVAL', not arr, arr or 'ok')
    check('catching', 'CATCH_CONTROL', not ctl, ctl or 'ok')

    far = []
    for f in F:
        if f['h'] and f['fl'] is None:
            d = math.dist(f['B'][:2], f['P'][f['h']][:2])
            if d > LIM['holder']:
                far.append((f['t'], f['h'], round(d, 2)))
    check('possession', 'HOLDER_DISTANCE', not far, far[:5] or 'ok')

    pocket = []
    for e in ev:
        if e['type'] != 'hold' or not e.get('dribble'):
            continue
        seg = [f for f in F if e['from'] <= f['t'] <= e['to']]
        last, gap = seg[0]['t'] if seg else 0, 0.0
        for f in seg:
            if f['B'][2] < LIM['floor_z']:
                last = f['t']
            gap = max(gap, f['t'] - last)
        if gap > LIM['pocket']:
            pocket.append({'player': e['player'], 'from': e['from'], 'longest_no_floor_s': round(gap, 2)})
    check('possession', 'DRIBBLE_POCKET', not pocket, pocket or 'ok')

    ids = list(team)
    over, run_ = [], {}
    for f in F:
        for i, a in enumerate(ids):
            for b in ids[i + 1:]:
                k = (a, b)
                if math.dist(f['P'][a][:2], f['P'][b][:2]) < LIM['overlap']:
                    run_[k] = run_.get(k, 0) + 1 / fps
                    if run_[k] > LIM['overlap_s'] and not any(o['pair'] == f'{a}/{b}' for o in over):
                        over.append({'pair': f'{a}/{b}', 't': f['t']})
                else:
                    run_[k] = 0
    check('body', 'BODY_OVERLAP', not over, over or 'ok')

    sh = []
    for e in ev:
        if e['type'] not in ('shot', 'layup'):
            continue
        p = fr(e['t0'])['P'][e['player']]
        ang = math.atan2(HOOP[1] - p[1], HOOP[0] - p[0])
        d = abs(math.degrees(wrap(p[4] - ang)))
        if d > LIM['shot_deg']:
            sh.append({'shooter': e['player'], 't0': e['t0'], 'off_rim_deg': round(d, 1)})
    check('shooting', 'SHOT_ORIENTATION', not sh, sh or 'ok')

    for cid in ('FOOT_SKATE', 'HAND_BALL_CONTACT_RADIUS', 'OVERLAY_ANCHOR'):
        rows.append({'scope': 'not_covered', 'check': cid, 'ok': None, 'value': 'NOT_COVERED by this tool'})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--play', required=True); ap.add_argument('--dump', required=True)
    ap.add_argument('--out', required=True); ap.add_argument('--json')
    a = ap.parse_args()
    P = json.load(open(a.play)); D = json.load(open(a.dump))
    rows = run(P, D)
    cov = [r for r in rows if r['ok'] is not None]
    n = sum(r['ok'] for r in cov)
    md = [f"# E2A Lab A2 - extended ball/pass/body rules - {P['id']}", '',
          f"{n}/{len(cov)} PASS (+{len(rows) - len(cov)} NOT_COVERED). Flags only: combine with visual + sports review.", '',
          '| | scope | check | value |', '|---|---|---|---|']
    md += [f"| {'NOT_COVERED' if r['ok'] is None else ('PASS' if r['ok'] else 'FAIL')} | {r['scope']} | {r['check']} | "
           f"{json.dumps(r['value'])[:300]} |" for r in rows]
    open(a.out, 'w').write('\n'.join(md) + '\n')
    if a.json:
        json.dump(rows, open(a.json, 'w'), indent=1)
    print(f'{n}/{len(cov)} PASS')


if __name__ == '__main__':
    main()
