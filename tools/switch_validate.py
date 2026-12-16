#!/usr/bin/env python3
"""E2A SWITCH ASSIGNMENT VALIDATOR + DEFENSIVE DECISION QUALITY GATE (reusable, 2026-12-15, Veer Action V2 brief parts
VIII and XVI). Reads the defensive assignment timeline written by template/learn/lib/defassign.py (play['defAssign']) and
the real tracks of any play.

  python3 tools/switch_validate.py template/tactical/plays/veer2-switch.json [more plays] [--maker X5] [--json out.json]

Checks (0.05 s steps, while the ball is live = until the shot / layup release):
  covered     every attacker has a responsible defender (no attacker unguarded by the assignment table)
  double      two defenders responsible for the same attacker outside HELP / CONTEST / trap states
  oldman      after a change of assignment a defender does not keep running at his OLD man (velocity >= 1.2 m/s toward the old
              man and closer to him than to the new one for > 0.3 s, from 0.5 s after the change)
  commit      the decision maker moves toward his chosen assignment within 0.40 s of the decision (speed >= 0.6 m/s, heading
              within 60 deg of the target) - a visible commitment, not a drift
  midpoint    the decision maker does not hang between two attackers after the decision: within 0.7 m of the segment
              midpoint of his assignment and the other candidate while > 1.5 m from both, for > 0.3 s
  wrongway    in SWITCH_COMMIT / ON_BALL / STAY_ATTACHED a defender running (>= 1.5 m/s) toward an attacker that is NOT his
              assignment while moving away from his own (cos < 0)
  distance    a defender in OFF_BALL / ON_BALL / STAY_ATTACHED more than 4.0 m from his man for > 0.6 s without closing
The body heading itself (hips / chest) is checked by scripts/qc-movement-intel33.mts on the rendered motion.
"""
import argparse, json, math, sys

ST_FREE = ('HELP', 'CONTEST', 'REBOUND', 'COMMITTED_HELP', 'CLOSEOUT', 'BOX_OUT')


def track_at(tr, t):
    if t <= tr[0][0]:
        return (tr[0][1], tr[0][2])
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return (a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f)
    return (tr[-1][1], tr[-1][2])


def vel(tr, t, h=0.05):
    a, b = track_at(tr, t - h), track_at(tr, t + h)
    return ((b[0] - a[0]) / (2 * h), (b[1] - a[1]) / (2 * h))


def asg(log, t):
    cur = log[0]
    for e in log:
        if e['t'] <= t + 1e-9:
            cur = e
    return cur


def live_end(d):
    ts = [e['t0'] for e in d['ball'] if e['type'] in ('shot', 'layup')]
    return min(ts) if ts else d['duration']


def check(d, maker=None):
    res = []
    A = d.get('defAssign')
    if not A:
        return [('FAIL', 'defAssign timeline present', 'missing (generate with defassign.Assign)')]
    tr = d['tracks']
    END = live_end(d)
    off = [p['id'] for p in d['players'] if p['team'] == 'O']
    fork = d.get('branch', {}).get('fork') or d.get('decision', {}).get('fork')
    maker = maker or d.get('decision', {}).get('decisionMaker')
    ts = [round(i * 0.05, 3) for i in range(int(END / 0.05) + 1)]
    # covered / double
    unc, dbl = [], []
    for t in ts:
        g = {}
        for x, log in A.items():
            e = asg(log, t)
            g.setdefault(e['guards'], []).append((x, e['state']))
        for o in off:
            if o not in g:
                unc.append((t, o))
        for o, xs in g.items():
            strict = [x for x, s in xs if s not in ST_FREE]
            if len(strict) > 1:
                dbl.append((t, o, strict))
    res.append(('FAIL' if unc else 'PASS', 'every attacker has a responsible defender', f'{len(unc)} samples unguarded {unc[:3]}' if unc else 'all covered'))
    res.append(('FAIL' if dbl else 'PASS', 'no two defenders on the same attacker (outside help / contest)', f'{dbl[:3]}' if dbl else 'ok'))
    # oldman after a change of assignment
    bad = []
    changes = []
    for x, log in A.items():
        for a, b in zip(log, log[1:]):
            if a['guards'] != b['guards']:
                changes.append({'t': b['t'], 'x': x, 'from': a['guards'], 'to': b['guards'], 'state': b['state']})
                run = 0.0
                t = b['t'] + 0.5
                while t <= END:
                    e = asg(log, t)
                    if e['guards'] != b['guards']:
                        break
                    p, v = track_at(tr[x], t), vel(tr[x], t)
                    po, pn = track_at(tr[a['guards']], t), track_at(tr[b['guards']], t)
                    sp = math.hypot(*v)
                    do = (po[0] - p[0], po[1] - p[1])
                    L = math.hypot(*do) or 1
                    toward_old = sp >= 1.2 and (v[0] * do[0] + v[1] * do[1]) / (sp * L) > 0.7
                    closer_old = math.dist(p, po) < math.dist(p, pn)
                    run = run + 0.05 if (toward_old and closer_old and e['state'] not in ST_FREE) else 0.0
                    if run > 0.3:
                        bad.append((x, round(t, 2), a['guards']))
                        break
                    t += 0.05
    res.append(('FAIL' if bad else 'PASS', 'after a switch nobody keeps chasing his old man', str(bad) if bad else f'{len(changes)} change(s) {[(c["x"], c["from"] + "->" + c["to"], c["t"]) for c in changes]}'))
    # decision maker: commit + midpoint
    if maker and fork is not None:
        e = asg(A[maker], fork + 0.01)
        tgt = e['guards']
        if e['state'] in ('HELP', 'COMMITTED_HELP') and e.get('partner'):
            tgt = e['partner']      # (Twirl 2026-12-15) a HELP decision commits toward the attacker he helps on, keeps responsibility for his man
        cand = [o for o in ('O1', 'O5') if o != tgt] if tgt in ('O1', 'O5') else []
        t_ok = None
        t = fork
        while t <= fork + 0.6:
            p, v = track_at(tr[maker], t), vel(tr[maker], t)
            q = track_at(tr[tgt], t + 0.2)
            dx, dy = q[0] - p[0], q[1] - p[1]
            sp, L = math.hypot(*v), math.hypot(dx, dy) or 1
            if sp >= 0.6 and (v[0] * dx + v[1] * dy) / (sp * L) >= 0.5:
                t_ok = t
                break
            t += 0.02
        lat = None if t_ok is None else round(t_ok - fork, 2)
        res.append(('PASS' if lat is not None and lat <= 0.40 else 'FAIL', f'{maker} commits toward {tgt} within 0.40 s of the decision ({e["state"]})',
                    f'latency {lat} s' if lat is not None else 'no visible commitment in 0.6 s'))
        hang, worst = 0.0, 0.0
        for t in ts:
            if t < fork + 0.35 or not cand:
                continue
            ee = asg(A[maker], t)
            if ee['state'] in ST_FREE:
                hang = 0.0
                continue
            p = track_at(tr[maker], t)
            a, b = track_at(tr[ee['guards']], t), track_at(tr[cand[0]], t)
            mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if math.dist(p, mid) < 0.7 and math.dist(p, a) > 1.5 and math.dist(p, b) > 1.5:
                hang += 0.05
                worst = max(worst, hang)
            else:
                hang = 0.0
        res.append(('FAIL' if worst > 0.3 else 'PASS', f'{maker} never hangs between O1 and O5 after the decision', f'longest {worst:.2f} s'))
    # wrong way + distance
    ww, far = [], []
    for x, log in A.items():
        run_w, run_f, dprev = 0.0, 0.0, None
        for t in ts:
            e = asg(log, t)
            p, v = track_at(tr[x], t), vel(tr[x], t)
            sp = math.hypot(*v)
            own = track_at(tr[e['guards']], t)
            dn = math.dist(p, own)
            if e['state'] in ('SWITCH_COMMIT', 'ON_BALL', 'STAY_ATTACHED') and sp >= 1.5:
                to_own = ((own[0] - p[0]) * v[0] + (own[1] - p[1]) * v[1]) / (sp * (dn or 1))
                other = min((o for o in off if o != e['guards']), key=lambda o: math.dist(p, track_at(tr[o], t)))
                po = track_at(tr[other], t)
                to_oth = ((po[0] - p[0]) * v[0] + (po[1] - p[1]) * v[1]) / (sp * (math.dist(p, po) or 1))
                run_w = run_w + 0.05 if (to_own < 0 and to_oth > 0.8) else 0.0
                if run_w > 0.25:
                    ww.append((x, round(t, 2), e['guards'], other))
                    run_w = -99
            if e['state'] in ('OFF_BALL', 'ON_BALL', 'STAY_ATTACHED', 'TRACK_CUTTER') and dn > 4.0 and (dprev is None or dn >= dprev - 0.01):
                run_f += 0.05
                if run_f > 0.6:
                    far.append((x, round(t, 2), e['guards'], round(dn, 2)))
                    run_f = -99
            else:
                run_f = 0.0 if run_f > -1 else run_f
            dprev = dn
    res.append(('FAIL' if ww else 'PASS', 'no defender runs at the wrong attacker for his state', str(ww[:4]) if ww else 'ok'))
    res.append(('WARN' if far else 'PASS', 'attached defenders stay within 4 m of their man (or close the gap)', str(far[:4]) if far else 'ok'))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('plays', nargs='+')
    ap.add_argument('--maker')
    ap.add_argument('--json')
    ap.add_argument('--infer', action='store_true', help='plays without defAssign: assume Xn guards On for the whole play (V1 audit)')
    a = ap.parse_args()
    out, nf = {}, 0
    for f in a.plays:
        d = json.load(open(f))
        if a.infer and 'defAssign' not in d:
            d['defAssign'] = {f'X{i}': [{'t': 0.0, 'guards': f'O{i}', 'state': 'ON_BALL' if i == 1 else 'OFF_BALL'}] for i in range(1, 6)}
            if d.get('branch'):
                d['branch']['fork'] = d['branch']['fork']
        r = check(d, a.maker)
        out[d['id']] = [{'level': l, 'check': c, 'detail': x} for l, c, x in r]
        for l, c, x in r:
            print(f'{l:4}  [{d["id"]}] {c} - {x}')
            nf += l == 'FAIL'
    n = sum(len(v) for v in out.values())
    print(f'{n - nf}/{n} switch checks without FAIL')
    if a.json:
        json.dump(out, open(a.json, 'w'), indent=1)
    sys.exit(1 if nf else 0)


if __name__ == '__main__':
    main()
