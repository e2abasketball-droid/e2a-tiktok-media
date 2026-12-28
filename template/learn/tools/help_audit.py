#!/usr/bin/env python3
"""E2A LEARN - help-defense coherence audit (2026-12-20, E2AL-009 V6, owner tactical review).

Checks every play that declares a help system in its episode plays-index.json entry ('help': {...}) against the owner's
rules (20 Dec 2026):

  low man first     the helper (low man) is goal side, within 1.7 m of the driver, at or before the driver's pick-up,
                    and the driver never gets within 2.0 m of the rim during the drive (restricted area 1.25 m + margin)
  stunt             the nearest defender ('stunter') never strays more than 3.6 m from his man and is within 2.6 m of him
                    when the kick-out is released (he never leaves the closest pass)
  helper stays      after the kick-out the helper stays within 2.4 m of the driver he stopped (no second effort)
  high to corner    the high defender is within 1.8 m of the kick-out receiver 0.4 s after the catch
  beaten recovers   the beaten defender is within 1.7 m of his new man ('wing', or 'beaten_to') at the next catch (or the end)
  all covered       at the end every attacker has a defender within 3.0 m (one pass away / jump to the ball); V9: an attacker
                    on the far (help) side may be guarded from the help side (3.8 m), and the far CORNER from the low-man spot
  new low man       V9 (owner 28 Dec): at the end, with the ball on one side, a defender stands on the low-man spot of the
                    other side (within 1.0 m of (0.6..0.95, 2.25..2.55) mirrored): the far corner's defender has become the low man

Plays that SHOW a mistake declare 'help_wrong' instead and are reported, not checked.

  python3 learn/tools/help_audit.py learn/episodes/E2AL-009/plays-index.json [--json out.json]
"""
import json, math, os, sys

RIM = (0.0, 1.575)
HERE = os.path.dirname(os.path.abspath(__file__))
PLAYS = os.path.join(HERE, '..', '..', 'tactical', 'plays')


def at(tr, t):
    if t <= tr[0][0]:
        return (-tr[0][1], tr[0][2])
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return (-(a[1] + (b[1] - a[1]) * f), a[2] + (b[2] - a[2]) * f)
    return (-tr[-1][1], tr[-1][2])


d = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])


def audit(pid, h):
    pl = json.load(open(os.path.join(PLAYS, pid + '.json')))
    P = lambda k, t: at(pl['tracks'][k], t)
    ball = pl['ball']
    dr = h['driver']
    drib = [e for e in ball if e['type'] == 'hold' and e.get('dribble') and e['player'] == dr]
    t_go, t_pick = drib[-1]['from'], drib[-1]['to']
    kick = next((e for e in ball if e['type'] == 'pass' and e['from'] == dr and e['t0'] >= t_pick - 1e-6), None)
    passes = [e for e in ball if e['type'] == 'pass']
    END = pl['duration']
    out = []
    ck = lambda name, ok, info: out.append({'play': pid, 'check': name, 'pass': bool(ok), 'info': info})
    hx = h['helper']
    # low man first
    ts = [t_go + i * 0.02 for i in range(int((t_pick - t_go) / 0.02) + 1)]
    mind = min(d(P(dr, t), RIM) for t in ts)
    meet = next((t for t in ts if d(P(hx, t), P(dr, t)) <= 1.7 and d(P(hx, t), RIM) < d(P(dr, t), RIM)), None)
    ck('low man meets the drive before the restricted area', meet is not None and meet <= t_pick + 1e-6 and mind >= 2.0,
       f'meets at {meet if meet is None else round(meet, 2)} s, pick-up {t_pick} s, driver closest to rim {mind:.2f} m')
    if h.get('stunter'):
        sx, so = h['stunter'], h['stunter_man']
        far = max(d(P(sx, t), P(so, t)) for t in [i * 0.05 for i in range(int(END / 0.05))])
        rel = kick['t0'] if kick else t_pick
        ck('stunt: the nearest defender never leaves the closest pass', far <= 3.6 and d(P(sx, rel), P(so, rel)) <= 2.6,
           f'max {far:.2f} m from {so}, {d(P(sx, rel), P(so, rel)):.2f} m at the kick-out')
    if kick:
        # V9: until the next catch + 0.3 s (after a second pass the helper takes his new help spot)
        nx = [e for e in passes if e['t0'] > kick['t0'] + 1e-6]
        t_hi = min(END, nx[0]['t1'] + 0.3) if nx else END
        ts2 = [kick['t0'] + i * 0.05 for i in range(int((t_hi - kick['t0']) / 0.05))]
        mx = max(d(P(hx, t), P(dr, t)) for t in ts2)
        ck('helper stays with the driver he stopped (no second effort)', mx <= 2.4, f'max {mx:.2f} m from {dr} after the kick-out')
        if h.get('high') and h.get('kick_to'):
            tc = kick['t1'] + 0.4
            dd = d(P(h['high'], tc), P(h['kick_to'], tc))
            ck('high defender closes out on the kick-out receiver', dd <= 1.8, f'{dd:.2f} m at catch + 0.4 s')
    if h.get('beaten'):
        tgt = h.get('beaten_to') or h.get('wing')
        if tgt:
            nxt = [e for e in passes if kick and e['t0'] > kick['t0'] + 1e-6]
            tc = nxt[0]['t1'] if nxt else END
            dd = d(P(h['beaten'], tc), P(tgt, tc))
            ck(f"beaten defender recovers to {tgt}", dd <= 1.7, f'{dd:.2f} m at {tc:.2f} s')
    tl = END - 0.05
    holder = passes[-1]['to'] if passes else dr
    bx = P(holder, tl)[0]
    side = 1 if bx > 0 else -1
    lm_spots = [(-side * 0.6, 2.25), (-side * 0.95, 2.55)]
    lm = min((min(d(P(x, tl), q) for q in lm_spots), x) for x in ('X1', 'X2', 'X3', 'X4', 'X5'))
    ck('new low man: help spot on the far side', lm[0] <= 1.0, f'{lm[1]} {lm[0]:.2f} m from the low-man spot (ball {holder})')
    unc = []
    for o in ('O1', 'O2', 'O3', 'O4', 'O5'):
        po = P(o, tl)
        m = min(d(po, P(x, tl)) for x in ('X1', 'X2', 'X3', 'X4', 'X5'))
        far = po[0] * side < -1.0
        lim = 3.0 if not far else (7.0 if po[1] < 3.2 and lm[0] <= 1.0 else 3.8)
        if m > lim:
            unc.append((o, round(m, 2)))
    ck('all five attackers covered at the end', not unc, str(unc))
    return out


def main():
    idx_path = [a for a in sys.argv[1:] if a.endswith('.json') and 'index' in a][0]
    idx = json.load(open(idx_path))
    R, wrong = [], []
    for pid, e in idx.items():
        if e.get('frozen'):
            wrong.append((pid, 'frozen: ' + e['frozen']))
        elif e.get('help'):
            R += audit(pid, e['help'])
        elif e.get('help_wrong'):
            wrong.append((pid, e['help_wrong']))
    for r in R:
        print(('PASS ' if r['pass'] else 'FAIL ') + r['play'] + ' | ' + r['check'] + ' | ' + r['info'])
    print('mistake plays (not checked, they show the error):', wrong)
    n = sum(r['pass'] for r in R)
    print(f'{n}/{len(R)} help checks pass')
    if '--json' in sys.argv:
        json.dump({'pass': n, 'total': len(R), 'checks': R, 'mistakes': wrong}, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)
    sys.exit(0 if n == len(R) else 1)


if __name__ == '__main__':
    main()
