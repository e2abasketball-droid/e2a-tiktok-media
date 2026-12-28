#!/usr/bin/env python3
"""E2AL-024 MATCH-UP RULES check (the E2A 2-3 match-up shared with E2AL-023, learn/lib/matchup.py; plays.py header).

On every CORRECT play (not the comparison plays cut-zone / cut-man, not the mistakes), sampled every 0.1 s:
  one man, one defender   no attacker is ASSIGNED to two defenders (handoff overlap <= 0.3 s) and no attacker has two
                          defenders within 1.4 m for more than 1.0 s (a help step on the ball excepted: 'help' mark)
  nobody left over        every attacker is assigned to a defender, except while a defender returns to his area
                          after a handoff (<= 1.2 s)
  pressure                0.9 s after every catch a defender is within 1.9 m of the ball
  rim                     0.9 s after every catch a defender is within 3.4 m of the rim (the weak side protects it)
  high post               an attacker in the high-post box (|x| < 2.2, 4.4 < y < 6.4) has a defender within 1.7 m
  handoff                 a cutter is handed off at the lane line (|x| 1.6-3.1 m) with the receiving back-line
                          defender within 2.6 m of him
Mistake plays must SHOW their mistake (their open claims are validated by validate_man.py; here: the named fault).

  python3 learn/episodes/E2AL-024/rules.py   (from template/) -> learn/episodes/E2AL-024/rules-report.json
"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
PL = os.path.join(HERE, '..', '..', '..', 'tactical', 'plays')
RIM = (0.0, 1.575)
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']


def pos(pl, k, t):
    w = pl['tracks'][k]
    if t <= w[0][0]:
        return (-w[0][1], w[0][2])
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return (-(a[1] + f * (b[1] - a[1])), a[2] + f * (b[2] - a[2]))
    return (-w[-1][1], w[-1][2])


d = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])


def assigned(pl, t):
    out = {}
    for x, seq in pl['learnMeta']['matchup']['assign'].items():
        cur = None
        for a in seq:
            if a[0] <= t + 1e-9:
                cur = a
        out[x] = cur
    return out


def holder(pl, t):
    for e in pl['ball']:
        if e['type'] == 'hold' and e['from'] <= t <= e['to']:
            return e['player']
    return None


def check(pl):
    R = []
    ck = lambda name, ok, info='': R.append({'play': pl['id'], 'check': name, 'pass': bool(ok), 'info': info})
    D = pl['duration']
    shot = min([e['t0'] for e in pl['ball'] if e['type'] in ('shot', 'layup')] + [D])
    marks = pl['marks']
    helpw = (marks.get('help', -9) - 0.6, marks.get('help', -9) + 1.2)
    showw = (marks.get('show', -9) - 0.8, marks.get('recover', -9) + 0.6)
    t_from = marks.get('match', -1.0) + 1.0 if 'match' in marks else 0.0
    ts = [round(i * 0.1, 2) for i in range(int(min(D, shot) / 0.1)) if i * 0.1 >= t_from]
    dbl, left, two = [], [], {}
    for t in ts:
        A = assigned(pl, t)
        mans = [a[2] for a in A.values() if a and a[1] == 'man']
        for o in OFF:
            if mans.count(o) > 1:
                dbl.append((o, t))
            if o not in mans:
                left.append((o, t))
            near = [x for x in DEF if d(pos(pl, x, t), pos(pl, o, t)) < 1.4]
            if len(near) > 1 and not (helpw[0] <= t <= helpw[1]) and not (showw[0] <= t <= showw[1]):
                two.setdefault(o, []).append(t)
    # handoff overlap tolerance: a double assignment lasting <= 0.3 s
    ck('one man, one defender (assignments)', len(dbl) <= 3, str(dbl[:4]))
    runs = {o: max([0] + [sum(1 for _ in g) for g in _runs(v)]) * 0.1 for o, v in two.items()}
    ck('one man, one defender (no two defenders within 1.4 m > 1.0 s)', all(v <= 1.0 for v in runs.values()), str({k: round(v, 1) for k, v in runs.items()}))
    lo = {}
    for o, t in left:
        lo.setdefault(o, []).append(t)
    lrun = {o: max(sum(1 for _ in g) for g in _runs(v)) * 0.1 for o, v in lo.items()}
    ck('nobody left over (returning to the area <= 1.2 s)', all(v <= 1.2 for v in lrun.values()), str({k: round(v, 1) for k, v in lrun.items()}))
    for e in pl['ball']:
        if e['type'] != 'pass':
            continue
        t = e['t1'] + 0.9
        if t >= shot or t >= D:
            continue
        b = pos(pl, e['to'], t)
        pm = min(d(pos(pl, x, t), b) for x in DEF)
        rm = min(d(pos(pl, x, t), RIM) for x in DEF)
        ck(f'pressure on {e["to"]} @{t:.1f}', pm <= 1.9, f'{pm:.2f} m')
        ck(f'rim protected @{t:.1f}', rm <= 3.4, f'{rm:.2f} m')
    hp = []
    for t in ts:
        for o in OFF:
            p = pos(pl, o, t)
            if abs(p[0]) < 2.2 and 4.4 < p[1] < 6.4 and holder(pl, t) != o:
                if min(d(pos(pl, x, t), p) for x in DEF) > 1.7:
                    hp.append((o, t))
    ck('high post never empty (a flash may lead by 0.5 s)', len(hp) <= 5, str(hp[:4]))
    for ex in pl['learnMeta']['matchup'].get('exchanges', []):
        if ex.get('late'):
            continue
        t = ex['t']
        c = pos(pl, ex['cutter'], t)
        dr = d(pos(pl, ex['to'], t + 0.3), pos(pl, ex['cutter'], t + 0.3))
        ck(f'handoff {ex["from"]}->{ex["to"]} at the lane line', 1.6 <= abs(c[0]) <= 3.1 and dr <= 2.6, f'x {c[0]:.2f}, receiver {dr:.2f} m')
    return R


def _runs(ts):
    g = []
    for t in ts:
        if g and abs(t - g[-1] - 0.1) < 1e-6:
            g.append(t)
        else:
            if g:
                yield g
            g = [t]
    if g:
        yield g


MISTAKES = {  # play -> (what the clip must show, check)
    'cut-double': ('two defenders on the cutter', lambda pl: min(max(d(pos(pl, 'X3', t), pos(pl, 'O3', t)), d(pos(pl, 'X4', t), pos(pl, 'O3', t))) for t in [pl['marks']['p_open'] - 0.2 + 0.1 * i for i in range(4)]) < 2.7),
    'cut-nocall': ('nobody takes the cutter', lambda pl: min(d(pos(pl, x, pl['marks']['p_layup_c']), pos(pl, 'O3', pl['marks']['p_layup_c'])) for x in ('X3', 'X4')) > 2.0),
    'cut-late': ('let go in the middle of the paint', lambda pl: abs(pos(pl, 'O3', pl['marks']['letgo'])[0]) < 2.3 and pos(pl, 'O3', pl['marks']['letgo'])[1] < 4.5),   # inside the paint, past the lane line
    'hp-empty': ('high post empty', lambda pl: min(d(pos(pl, x, pl['marks']['p_hp_c']), pos(pl, 'O5', pl['marks']['p_hp_c'])) for x in DEF) > 1.7),
    'screen-late': ('X2 stuck on the screen, nobody switches', lambda pl: d(pos(pl, 'X2', pl['marks']['stuck']), pos(pl, 'O5', pl['marks']['stuck'])) < 1.3),
    'weak-bad': ('X3 loses the back-door cutter', lambda pl: d(pos(pl, 'X3', pl['marks']['p_layup_c']), pos(pl, 'O3', pl['marks']['p_layup_c'])) > 2.5),
    'reb-nobox': ('O5 gets the offensive rebound', lambda pl: any(e['type'] == 'reb' and e['player'] == 'O5' for e in pl['ball'])),
}


if __name__ == '__main__':
    idx = json.load(open(os.path.join(HERE, 'plays-index.json')))
    allr = []
    for pid, meta in idx.items():
        pl = json.load(open(os.path.join(PL, pid + '.json')))
        short = pid[len('e2al24-'):]
        if short in MISTAKES:
            name, f = MISTAKES[short]
            allr.append({'play': pid, 'check': 'mistake shown: ' + name, 'pass': bool(f(pl)), 'info': ''})
            continue
        if short in ('cut-zone', 'cut-man'):
            continue
        if short == 'form':
            pl['duration'] = pl['duration']
        allr += check(pl)
    nf = [r for r in allr if not r['pass']]
    for r in nf:
        print('FAIL', r['play'], '|', r['check'], '|', r['info'])
    print(f'{len(allr) - len(nf)}/{len(allr)} match-up rule checks pass')
    json.dump({'pass': len(allr) - len(nf), 'total': len(allr), 'checks': allr}, open(os.path.join(HERE, 'rules-report.json'), 'w'), indent=1)
