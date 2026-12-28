#!/usr/bin/env python3
"""E2A LEARN - HALF-COURT TRAP RULE VALIDATOR (reusable, 2026-12-10, pilot E2AL-036 "Breaking Half-Court Traps").

Engine-frame play JSON written by learn/lib/hctrap.py (fullcourt.py frame: the offence attacks y = 0, centre line y = 14,
engine x = -sx). FIBA Official Basketball Rules 2024 (valid from 1 Oct 2024) + E2AL-036 teaching checks:

  lines          Art. 23   the ball handler (holding or dribbling) keeps his body centre >= 0.3 m inside the sidelines
                           and the endline (a foot on the line = out of bounds); nobody is caught out of bounds
  backcourt      Art. 30   once the team controls the ball in the frontcourt (holder's centre < 13.65 m), the ball handler
                           never reaches the centre line (centre <= 13.7 m: feet off the line, the line is backcourt) and
                           no pass is caught in the backcourt. A play may declare pbMeta 'backcourtDemo' (mistake #7): the
                           check then must FAIL (it shows the violation) and is reported as 'demo'.
  pivot          Art. 25   a held ball after a stop (not dribbling, >= 0.45 s, not the gather of a moving catch): the
                           holder's centre moves <= 0.55 m (pivot foot down, step through / step back)
  double dribble Art. 24   no dribble after the same player ended a dribble, without a pass / shot in between
  closely guarded Art. 27  via validate_pb.check_play (holding with a defender <= 1 m: < 5 s)
  trap legal     teaching  each trap, after it is set: both trappers 0.7-1.9 m from the ball handler (no contact, real
                           pressure), the two trappers <= 2.4 m apart (no gap to split) and on different sides (angle
                           between them seen from the ball >= 55 deg)
  advantage      claims    via validate_pb (attackers / defenders between the ball and the basket)

  python3 learn/lib/validate_hct.py tactical/plays/e2al36-*.json [--json report.json]
"""
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate_pb import check_play as pb_check, pos, dist  # noqa: E402

OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
HALF, SIDE = 14.0, 7.5


def holds(pl):
    return [e for e in pl['ball'] if e['type'] == 'hold' and e['player'] in OFF]


def check_play(pl):
    R = []
    meta = pl.get('pbMeta', {})
    ck = lambda name, ok, info='': R.append({'play': pl['id'], 'check': name, 'pass': ok if ok in ('n/a', 'demo') else bool(ok), 'info': info})
    H = holds(pl)
    # lines (Art. 23)
    worst = None
    for h in H:
        t = h['from']
        while t <= h['to'] + 1e-6:
            p = pos(pl, h['player'], t)
            m = min(SIDE - abs(p[0]), p[1])
            if worst is None or m < worst[0]:
                worst = (m, h['player'], round(t, 2))
            t += 0.04
    ck('ball handler inside the lines (Art. 23)', worst is None or worst[0] >= 0.3, str(worst))
    oob = [(k, round(t, 2)) for k in OFF for t in [i * 0.1 for i in range(int(pl['duration'] / 0.1))] if abs(pos(pl, k, t)[0]) > SIDE - 0.2 or pos(pl, k, t)[1] < 0.15]
    ck('no attacker standing out of bounds', not oob, str(oob[:4]))
    # backcourt (Art. 30)
    t_front, viol = None, []
    for h in H:
        t = h['from']
        while t <= h['to'] + 1e-6:
            y = pos(pl, h['player'], t)[1]
            if t_front is None and y < HALF - 0.35:
                t_front = t
            if t_front is not None and y > HALF - 0.3:
                viol.append((h['player'], round(t, 2), round(y, 2)))
            t += 0.02
    for e in pl['ball']:
        if e['type'] == 'pass' and t_front is not None and e['t1'] > t_front and e['to'] in OFF and pos(pl, e['to'], e['t1'])[1] > HALF - 0.3:
            viol.append((e['to'], e['t1'], 'catch'))
    demo = meta.get('backcourtDemo')
    if demo:
        ck('backcourt violation SHOWN (mistake demo, Art. 30)', 'demo' if viol else False, str(viol[:2]))
    else:
        ck('no backcourt violation (Art. 30, centre line = backcourt)', not viol, str(viol[:3]))
    # pivot (Art. 25) + double dribble (Art. 24)
    catches = {e['t1']: e for e in pl['ball'] if e['type'] == 'pass'}
    bad, dd = [], []
    seq = [e for e in pl['ball'] if e['type'] in ('hold', 'pass', 'shot', 'layup')]
    for i, h in enumerate(seq):
        if h['type'] != 'hold' or h.get('dribble') or h['player'] not in OFF or h['to'] - h['from'] < 0.45:
            continue
        if i + 1 < len(seq) and seq[i + 1]['type'] == 'layup':
            continue                         # gather + two steps of a layup (Art. 25.2.1), checked by ballhandling_audit LAYUP
        t0 = h['from'] + (0.45 if any(abs(h['from'] - c) < 0.05 for c in catches) else 0.15)    # gather of a moving catch
        if t0 >= h['to'] - 0.2:
            continue
        p0 = pos(pl, h['player'], t0)
        # a hold that ends in a dribble: the pivot foot may lift only with the ball released (start of the dribble)
        mx = max(dist(p0, pos(pl, h['player'], t0 + k * 0.04)) for k in range(int((h['to'] - 0.1 - t0) / 0.04) + 1))
        if mx > 0.55:
            bad.append((h['player'], round(h['from'], 2), round(mx, 2)))
        nxt = seq[i + 1] if i + 1 < len(seq) else None
        prv = seq[i - 1] if i > 0 else None
        if nxt and nxt['type'] == 'hold' and nxt.get('dribble') and nxt['player'] == h['player'] and prv and prv['type'] == 'hold' \
                and prv.get('dribble') and prv['player'] == h['player']:
            dd.append((h['player'], round(h['from'], 2)))
    ck('pivot: held ball, pivot foot down (Art. 25)', not bad, str(bad[:3]))
    ck('no double dribble (Art. 24)', not dd, str(dd))
    # trap legality
    for tr in (pl.get('learnMeta', {}).get('hctrap', {}).get('traps') or []):
        t0, t1 = tr['set'] + 0.6, tr['until']
        if t1 - t0 < 0.2:
            ck(f"trap {tr['by']} at {tr['t']} legal", 'n/a', 'released before it was set')
            continue
        issues = []
        t = t0
        while t <= t1:
            b = pos(pl, tr['ball'], t)
            a, c = pos(pl, tr['by'][0], t), pos(pl, tr['by'][1], t)
            da, dc, ac = dist(a, b), dist(c, b), dist(a, c)
            ang = math.degrees(abs(math.atan2(a[1] - b[1], a[0] - b[0]) - math.atan2(c[1] - b[1], c[0] - b[0])))
            ang = min(ang, 360 - ang)
            if not (0.7 <= da <= 1.9 and 0.7 <= dc <= 1.9 and ac <= 2.4 and ang >= 55):
                issues.append((round(t, 2), round(da, 2), round(dc, 2), round(ac, 2), round(ang)))
            t += 0.1
        ck(f"trap {tr['by']} on {tr['ball']} at {tr['t']} legal and closed", not issues, str(issues[:3]))
    # '4 on 3' after the pass out of a trap: two defenders still on the passer, the ball elsewhere
    for c in meta.get('trapAdvantages', []):
        pp = pos(pl, c['passer'], c['t'])
        near = [x for x in DEF if dist(pos(pl, x, c['t']), pp) <= 3.2]
        from validate_pb import ball_pos
        b, h = ball_pos(pl, c['t'])
        ok = len(near) >= 2 and h != c['passer']
        ck(f"4 on 3 after the trap at {c['t']} (trappers left behind)", ok, f'defenders near {c["passer"]}: {near}, holder {h}')
    # FIBA checks shared with the press-break validator (closely guarded, advantage claims)
    for r in pb_check(pl):
        if r['check'].startswith(('closely guarded', 'advantage')):
            R.append(r)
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
        if r['pass'] is not True:
            flag = {'n/a': 'n/a ', 'demo': 'DEMO'}.get(r['pass'], 'FAIL')
            print(f"{flag} {r['play']:28s} {r['check']}: {r['info']}")
    print(f"half-court trap rules: {sum(1 for r in allr if r['pass'] is True)}/{len(allr)} pass, {len(bad)} fail")
    if out:
        json.dump(allr, open(out, 'w'), indent=1)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
