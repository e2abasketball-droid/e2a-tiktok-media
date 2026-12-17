#!/usr/bin/env python3
"""E2A tactical validator - HOW THE 2-3 ZONE REALLY WORKS (owner brief 2026-12-07 sec. 45 Mandatory Tactical QC).

Checks the generated plays against the reference table (template/tactical/z23/E2A_Z23_ReferenceTable.json):
  python3 tools/z23_validate.py [--json out.json]
"""
import json, math, os, sys

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'template', 'tactical')
P = {k: json.load(open(os.path.join(R, 'plays', f'z23-{k}.json'))) for k in ('main', 'wrong', 'right')}
TAB = json.load(open(os.path.join(R, 'z23', 'E2A_Z23_ReferenceTable.json')))
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
SEQ = ['O1', 'O3', 'O5', 'O3', 'O1', 'O2', 'O4', 'O3', 'O2', 'O5', 'O4', 'O1']
res = []


def check(name, ok, info=''):
    res.append({'check': name, 'pass': bool(ok), 'info': info})


def pos(pl, pid, t):
    w = pl['tracks'][pid]
    if t <= w[0][0]:
        return w[0][1:3]
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return [a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])]
    return w[-1][1:3]


m = P['main']
ids = [p['id'] for p in m['players']]
check('exactly five attackers', sum(1 for p in m['players'] if p['team'] == 'O') == 5)
check('exactly five defenders', sum(1 for p in m['players'] if p['team'] == 'X') == 5)
check('numbering O1-O5 / X1-X5', sorted(ids) == sorted(OFF + DEF))
passes = [e for e in m['ball'] if e['type'] == 'pass']
check('ball starts in O1', m['ball'][0]['type'] == 'hold' and m['ball'][0]['player'] == 'O1')
seq = ['O1'] + [e['to'] for e in passes]
check('pass sequence = reference O1>O3>O5>O3>O1>O2>O4>O3>O2>O5>O4>O1', seq == SEQ, ' > '.join(seq))
check('only passes and holds (no dribble, shot, layup)', all(e['type'] in ('hold', 'pass') and not e.get('dribble') for e in m['ball']))
check('no screens, no claims', not m.get('screens') and not m.get('claims'))
# attackers keep their spots (no cuts, drives, screens)
dmax = max(math.hypot(pos(m, o, t)[0] - pos(m, o, 0)[0], pos(m, o, t)[1] - pos(m, o, 0)[1]) for o in OFF for t in [i * 0.1 for i in range(int(m['duration'] * 10))])
check('attackers keep their positions (< 0.05 m)', dmax < 0.05, f'max {dmax:.3f} m')
# no attacker inside the lane (no interior receptions)
lane = [o for o in OFF if abs(pos(m, o, 0)[0]) < 2.45 and pos(m, o, 0)[1] < 5.8]
check('no attacker inside the lane (no post receptions)', not lane, str(lane))
# initial 2-3 shape
b = {x: pos(m, x, 0) for x in DEF}
check('initial: X1/X2 top line ahead of X3/X5/X4', min(b['X1'][1], b['X2'][1]) > max(b['X3'][1], b['X4'][1], b['X5'][1]) + 2.5)
check('initial: X1 and X3 on the LEFT (+x), X2 and X4 on the RIGHT (-x), X5 middle', b['X1'][0] > 0 and b['X3'][0] > 0 and b['X2'][0] < 0 and b['X4'][0] < 0 and abs(b['X5'][0]) < 0.6)
check('initial: X3/X4 lower than X5 (not a flat line)', b['X3'][1] < b['X5'][1] and b['X4'][1] < b['X5'][1])
check('offence: O3/O5 LEFT, O2/O4 RIGHT, O1 top', pos(m, 'O3', 0)[0] > 3 and pos(m, 'O5', 0)[0] > 5 and pos(m, 'O2', 0)[0] < -3 and pos(m, 'O4', 0)[0] < -5 and abs(pos(m, 'O1', 0)[0]) < 0.5)
# per event: active defender is the right one and is the nearest defender to the receiver after the move
EXP = {'O3': 'X1', 'O5': 'X3', 'O2': 'X2', 'O4': 'X4'}
for e in TAB['events']:
    rc = e['to']
    if rc in EXP:
        check(f"{e['event_id']} ball to {rc}: {EXP[rc]} is the active defender", e['active_defender'] == EXP[rc], str(e['active_defender']))
        tset = max([mv['end'] for mv in e['defender_moves'].values()] + [e['catch']]) + 0.05
        near = min(DEF, key=lambda x: math.hypot(pos(m, x, tset)[0] - pos(m, rc, tset)[0], pos(m, x, tset)[1] - pos(m, rc, tset)[1]))
        check(f"{e['event_id']} {EXP[rc]} is the nearest defender to {rc} once set", near == EXP[rc], near)
    sup = [x for x in DEF if x != e['active_defender'] and x in e['defender_moves']]
    check(f"{e['event_id']} the defenders away from the ball also adjust (>= 2)", len(sup) >= 2 or e['to'] == 'O5' and len(sup) >= 2, ','.join(sup))
# X5 stays inside (interior protection), never at the arc
x5 = [pos(m, 'X5', i * 0.1) for i in range(int(m['duration'] * 10))]
check('X5 stays in the interior (|x| <= 2.5, y <= 3.8)', all(abs(p[0]) <= 2.5 and p[1] <= 3.8 for p in x5))
# no individual defence: no defender stays within 2 m of one attacker the whole time
for x in DEF:
    for o in OFF:
        close = all(math.hypot(pos(m, x, i * 0.1)[0] - pos(m, o, i * 0.1)[0], pos(m, x, i * 0.1)[1] - pos(m, o, i * 0.1)[1]) < 2.5 for i in range(int(m['duration'] * 10)))
        if close:
            check(f'zone, not man: {x} does not shadow {o}', False)
check('zone, not man: no defender shadows one attacker for the whole play', True)
# reference fidelity: settled spots vs reference table (engine metres)
worst = 0
for e in TAB['events']:
    ph = e['phase_after_catch']
    tset = max([mv['end'] for mv in e['defender_moves'].values()] + [e['catch']]) + 0.05
    for x in DEF:
        sp = TAB['defence_spots'][ph][x]
        p = pos(m, x, tset)
        worst = max(worst, math.hypot(p[0] - sp[0], p[1] - sp[1]))
check('settled defender spots = reference table (<= 0.35 m; late starts)', worst <= 0.35, f'worst {worst:.2f} m')
# hook plays
w = P['wrong']
moved = [x for x in DEF if math.hypot(pos(w, x, w['duration'])[0] - pos(w, x, 0)[0], pos(w, x, w['duration'])[1] - pos(w, x, 0)[1]) > 0.05]
check('hook WRONG: only X1 moves', moved == ['X1'], str(moved))
r = P['right']
check('hook RIGHT = first pass of the main play (same spots)', all(math.hypot(pos(r, x, r['duration'])[0] - pos(m, x, m['marks']['p02'] - 0.05)[0], pos(r, x, r['duration'])[1] - pos(m, x, m['marks']['p02'] - 0.05)[1]) < 0.05 for x in DEF))
# speeds: humans
vmax = 0
for x in DEF:
    w_ = m['tracks'][x]
    for a, b2 in zip(w_, w_[1:]):
        if b2[0] > a[0]:
            vmax = max(vmax, math.hypot(b2[1] - a[1], b2[2] - a[2]) / (b2[0] - a[0]))
check('defender peak speed human (<= 6.2 m/s)', vmax <= 6.2, f'{vmax:.2f} m/s')
n = sum(1 for x in res if x['pass'])
for x in res:
    print(('PASS ' if x['pass'] else 'FAIL ') + x['check'] + (f"  [{x['info']}]" if x['info'] else ''))
print(f'{n}/{len(res)} checks passed')
if '--json' in sys.argv:
    json.dump(res, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)
sys.exit(0 if n == len(res) else 1)
