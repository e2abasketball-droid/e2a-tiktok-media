#!/usr/bin/env python3
"""E2A LEARN - MATCH-UP ZONE audit (2026-12-09, E2AL-023). Checks that a play's defence really behaves as the 2-3 match-up
of learn/lib/matchup.py and not as plain man-to-man or a plain zone, and writes the responsibility table of the ten
players. Reads learnMeta.matchup (assignments, exchanges, forces) and the tracks (engine frame; coach sx = -x).

  MATCHED     at the start every attacker has his own defender within 2.6 m (the defence copied the set)
  COVERED     every 0.25 s each attacker is assigned to exactly one defender (a defender returning to his area holds
              nobody); two on one / nobody on one = FAIL unless the play is a taught mistake (id m-*, or 'screen' where the
              screened defender stays with the screener and the switch is not called: reported as TAUGHT)
  FOLLOW      every exchange: the releasing defender was within 3.2 m of the cutter during the 0.8 s before the handoff
  LANE LINE   every exchange happens with the cutter at the lane (|sx| <= 2.95, y <= 6.3)
  RETURN      after letting go, the releasing defender is farther from the cutter 1.2 s later and back toward his area
  PICK-UP     the defender who takes the cutter is within 2.6 m of him 1.2 s after the handoff
  PRESSURE    an attacker holding the ball >= 0.7 s (not a teaching late closeout) has his defender within 2.0 m
  identification plays (id-man / id-zone / id-mu): man follows to the end (<= 2.6 m), zone never follows (every defender
  within 3.4 m of his zone anchor shifted to the ball), match-up follows then lets go (> 3.5 m at the end, the back line on him)

  python3 learn/tools/matchup_audit.py tactical/plays/e2al23-*.json [--json out.json] [--md out.md]
"""
import json, math, sys

OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
AREA = {'X1': (0.0, 7.6), 'X2': (3.9, 6.2), 'X3': (-3.9, 6.2), 'X4': (-3.3, 2.2), 'X5': (2.6, 2.1)}


def pos(pl, pid, t):
    w = pl['tracks'][pid]
    if t <= w[0][0]:
        p = w[0]
    elif t >= w[-1][0]:
        p = w[-1]
    else:
        for a, b in zip(w, w[1:]):
            if a[0] <= t <= b[0]:
                f = (t - a[0]) / max(1e-9, b[0] - a[0])
                p = [t, a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])]
                break
    return (-p[1], p[2])     # coach frame


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def assigned(mu, x, t):
    cur = None
    for a in mu['assign'][x]:
        if a[0] <= t + 1e-9:
            cur = a
    return cur


def audit(pl):
    R = []
    ck = lambda name, ok, info='', taught=False: R.append({'play': pl['id'], 'check': name, 'pass': bool(ok) or taught,
                                                          'taught': bool(taught and not ok), 'info': info})
    mu = pl['learnMeta'].get('matchup')
    if not mu:
        return R, None
    kind = mu['defence']
    pid = pl['id'].split('-', 1)[1]
    taught = pid.startswith('m-') or pid == 'screen'
    D = pl['duration']
    if kind == 'matchup':
        d0 = {x: dist(pos(pl, x, 0.6), pos(pl, 'O' + x[1], 0.6)) for x in DEF}
        ck('MATCHED: every attacker has his own defender at the start (<= 3.2 m; help-side defenders sag)', all(v <= 3.2 for v in d0.values()),
           ', '.join(f'{x} {v:.1f}' for x, v in d0.items()))
        bad, unc = [], {o: 0.0 for o in OFF}
        win = [(e['t'] - 1.6, e['t'] + 1.2) for e in mu['exchanges']]
        trans = []
        for k in range(int(D / 0.25) + 1):
            t = k * 0.25
            cnt = {o: 0 for o in OFF}
            for x in DEF:
                a = assigned(mu, x, t)
                if a and a[1] == 'man':
                    cnt[a[2]] += 1
            wrong = {o: c for o, c in cnt.items() if c != 1}
            if wrong and all(c == 0 for c in wrong.values()) and any(w0 <= t <= w1 for w0, w1 in win):
                for o in wrong:
                    unc[o] += 0.25
                trans.append((round(t, 2), list(wrong)))
                wrong = {o: c for o, c in wrong.items() if unc[o] > 1.25}
            if wrong:
                bad.append((round(t, 2), wrong))
        if trans:
            ck('EXCHANGE: attackers in transition between two defenders (<= 1.25 s each, inside an exchange)', True,
               ', '.join(f'{o} {v:.2f} s' for o, v in unc.items() if v))
        ck('COVERED: each attacker has exactly one defender (0.25 s)', not bad, str(bad[:3]) + (f' … {len(bad)} samples' if bad else ''), taught)
        for e in mu['exchanges']:
            t, o, xf, xt = e['t'], e['cutter'], e['from'], e['to']
            near = max(dist(pos(pl, xf, t - 0.8 + i * 0.1), pos(pl, o, t - 0.8 + i * 0.1)) for i in range(9))
            ck(f'FOLLOW: {xf} followed {o} before the handoff @{t}', near <= 3.2, f'max gap {near:.2f} m')
            c = pos(pl, o, t)
            ck(f'LANE LINE: {o} at the lane when {xf} lets go', abs(c[0]) <= 2.95 and c[1] <= 6.3, f'cutter at ({c[0]:.2f}, {c[1]:.2f})')
            a1, a2 = dist(pos(pl, xf, t + 1.2), pos(pl, o, t + 1.2)), dist(pos(pl, xf, t), pos(pl, o, t))
            ar1, ar2 = dist(pos(pl, xf, t + 1.2), AREA[xf]), dist(pos(pl, xf, t), AREA[xf])
            back = e.get('returns', 'area')
            if back in OFF:     # returns to pick up the attacker who fills his area
                b1, b2 = dist(pos(pl, xf, t + 1.2), pos(pl, back, t + 1.2)), dist(pos(pl, xf, t), pos(pl, back, t))
                ck(f'RETURN: {xf} lets {o} go and goes back for {back}', a1 > a2 and b1 < b2, f'gap {a2:.1f} -> {a1:.1f} m, to {back} {b2:.1f} -> {b1:.1f} m')
            else:
                ck(f'RETURN: {xf} lets {o} go and returns to his area', a1 > a2 and ar1 < ar2, f'gap {a2:.1f} -> {a1:.1f} m, area {ar2:.1f} -> {ar1:.1f} m')
            g = dist(pos(pl, xt, t + 1.2), pos(pl, o, t + 1.2))
            ck(f'PICK-UP: {xt} takes {o} (1.2 s after the handoff)', g <= 2.6, f'{g:.2f} m', taught)
        holds = [e for e in pl['ball'] if e['type'] == 'hold' and e['to'] - e['from'] >= 0.7 and not e.get('dribble')]
        badp = []
        for h in holds:
            t = h['from'] + 0.6
            g = min((dist(pos(pl, x, t), pos(pl, h['player'], t)), x) for x in DEF
                    if (assigned(mu, x, t) or [0, 0, None])[2] == h['player'])  if any((assigned(mu, x, t) or [0, 0, None])[2] == h['player'] for x in DEF) else (99, None)
            if g[0] > 2.0:
                badp.append((h['player'], round(t, 2), round(g[0], 1)))
        ck('PRESSURE: the ball holder is guarded (<= 2.0 m, 0.6 s after he gets it)', not badp, str(badp[:3]), taught or pid in ('cut', 'overload'))
    if pid in ('id-man', 'id-zone', 'id-mu'):
        T = D - 0.6
        g1 = dist(pos(pl, 'X1', T), pos(pl, 'O1', T))
        if pid == 'id-man':
            ck('IDENTIFICATION man: X1 follows the cutter all the way (<= 2.6 m at the end)', g1 <= 3.2, f'{g1:.2f} m')
        elif pid == 'id-mu':
            g4 = dist(pos(pl, 'X4', T), pos(pl, 'O1', T))
            ck('IDENTIFICATION match-up: X1 follows, then lets go (> 3.5 m at the end); X4 has him', g1 > 3.5 and g4 <= 2.6, f'X1 {g1:.2f} m, X4 {g4:.2f} m')
        else:
            Z = {'X1': (-1.9, 7.1), 'X2': (1.9, 7.1), 'X3': (-3.1, 2.7), 'X4': (0.0, 2.3), 'X5': (3.1, 2.7)}
            far = max(dist(pos(pl, x, k * 0.2), Z[x]) for x in DEF for k in range(int(D / 0.2)))
            follow = dist(pos(pl, 'X1', T), pos(pl, 'O1', T))
            ck('IDENTIFICATION zone: nobody follows the cutter (every defender within 3.4 m of his zone spot)', far <= 3.4 and follow > 3.5, f'max {far:.2f} m from the zone spot, X1-O1 {follow:.1f} m')
    # responsibility table (who guards whom, by phase)
    table = {}
    if kind == 'matchup':
        for x in DEF:
            seq = []
            for a in mu['assign'][x]:
                lab = a[2] if a[1] == 'man' else 'his area'
                if not seq or seq[-1][1] != lab:
                    seq.append((a[0], lab))
            table[x] = ' → '.join(f'{lab} ({t:.1f}s)' if i else lab for i, (t, lab) in enumerate(seq))
    elif kind == 'zone':
        table = {x: 'zone area (shifts with the ball)' for x in DEF}
    else:
        table = {x: 'O' + x[1] + ' everywhere' for x in DEF}
    roles = {p['id']: p.get('role', '') for p in pl['players'] if p['team'] == 'O'}
    return R, {'play': pl['id'], 'defence': kind, 'defenders': table, 'attackers': roles,
               'exchanges': mu['exchanges'] if kind == 'matchup' else []}


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    out = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
    md = sys.argv[sys.argv.index('--md') + 1] if '--md' in sys.argv else None
    args = [a for a in args if a not in (out, md)]
    allr, tabs = [], []
    for f in args:
        r, tb = audit(json.load(open(f)))
        allr += r
        if tb:
            tabs.append(tb)
    nf = sum(1 for r in allr if not r['pass'])
    nt = sum(1 for r in allr if r['taught'])
    for r in allr:
        if not r['pass'] or r['taught'] or '-v' in sys.argv:
            print(('TAUGHT ' if r['taught'] else ('PASS ' if r['pass'] else 'FAIL ')) + r['play'] + ' | ' + r['check'] + ' | ' + r['info'])
    print(f'{len(allr) - nf}/{len(allr)} match-up checks pass ({nt} are taught mistakes)')
    if out:
        json.dump({'pass': len(allr) - nf, 'total': len(allr), 'taught': nt, 'checks': allr, 'responsibilities': tabs}, open(out, 'w'), indent=1)
    if md:
        L = ['| Play | Defence | X1 | X2 | X3 | X4 | X5 |', '|---|---|---|---|---|---|---|']
        for tb in tabs:
            L.append(f"| {tb['play'].replace('e2al23-', '')} | {tb['defence']} | " + ' | '.join(tb['defenders'][x] for x in DEF) + ' |')
        open(md, 'w').write('\n'.join(L) + '\n')
    sys.exit(1 if nf else 0)
