#!/usr/bin/env python3
"""E2A LEARN - dribble handoff validator (additive, 2026-12-10, E2AL-047). Every validate_man.py check (generic
validate.py + screens / defence active) plus, for each handoff recorded by learn/lib/dho.py:

  ho exchange     pass style 'handoff' of 0.15-0.35 s, giver -> receiver, bodies <= 1.0 m apart through the exchange
  ho planted      the giver is planted (<= 0.35 m/s) from 0.3 s before the exchange to its end (no travel, no moving screen)
  ho pocket       before the exchange the giver HOLDS the ball (pocket offer, picked-up dribble), never dribbles into it
  ho receiver     the receiver arrives on the move (0.8-5.5 m/s at the exchange: he takes it, the ball is not thrown)
  ho angle        the receiver passes the giver (shoulder to shoulder), he does not run INTO him: closest approach >= 0.8 m
  fake keep       a fake handoff: no pass in the offer window, the giver keeps the ball and starts his dribble before he
                  moves (<= 0.45 m/s until the dribble starts)
  python3 learn/lib/validate_dho.py tactical/plays/e2al47-*.json [-v]
"""
import json, math, sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate import pos, dist  # noqa: E402
from validate_man import check_man, speed  # noqa: E402


def check_dho(pl):
    R = check_man(pl)
    ck = lambda name, ok, info='': R.append({'play': pl['id'], 'check': name, 'pass': bool(ok), 'info': info})
    meta = pl.get('learnMeta', {}).get('dho', {})
    for h in meta.get('handoffs', []):
        g, r, t0, t1 = h['giver'], h['receiver'], h['t0'], h['t1']
        tag = f'handoff {g}->{r} @{t0}'
        ev = [e for e in pl['ball'] if e['type'] == 'pass' and e['from'] == g and abs(e['t0'] - t0) < 1e-3]
        ok = bool(ev) and ev[0].get('style') == 'handoff' and 0.15 <= ev[0]['t1'] - ev[0]['t0'] <= 0.35 and ev[0]['to'] == r
        far = max(dist(pos(pl, g, t0 + k * 0.02), pos(pl, r, t0 + k * 0.02)) for k in range(int((t1 - t0) / 0.02) + 1))
        ck(f'{tag}: hand to hand (0.15-0.35 s, bodies <= 1.0 m)', ok and far <= 1.0, f'{far:.2f} m')
        vm = max(speed(pl, g, t0 - 0.3 + k * 0.05) for k in range(int((t1 - t0 + 0.3) / 0.05) + 1))
        if h.get('legal', True):
            ck(f'{tag}: giver planted', vm <= 0.35, f'max {vm:.2f} m/s')
        else:  # a moving screen taught as a MISTAKE (legal=False): the giver must visibly move (shown as a foul)
            vm = max(speed(pl, g, t0 + k * 0.05) for k in range(int((t1 - t0 + 0.8) / 0.05) + 1))
            ck(f'{tag}: moving screen shown (illegal by design, giver moves)', vm > 0.35, f'max {vm:.2f} m/s')
        drib = [e for e in pl['ball'] if e['type'] == 'hold' and e['player'] == g and e.get('dribble') and e['to'] > t0 - 0.25 + 1e-3 and e['from'] < t0]
        ck(f'{tag}: ball in the pocket before the exchange (no dribble into it)', not drib, str(drib[:1]))
        vr = speed(pl, r, (t0 + t1) / 2)
        ck(f'{tag}: receiver takes it on the move', 0.8 <= vr <= 5.5, f'{vr:.2f} m/s')
        dm = min(dist(pos(pl, g, t0 - 0.4 + k * 0.02), pos(pl, r, t0 - 0.4 + k * 0.02)) for k in range(int((t1 - t0 + 0.8) / 0.02) + 1))
        ck(f'{tag}: shoulder to shoulder (closest >= 0.8 m)', dm >= (0.8 if h.get('legal', True) else 0.65), f'{dm:.2f} m')
    for f in meta.get('fakes', []):
        g, t = f['giver'], f['t']
        tag = f'fake {g} @{t}'
        p = [e for e in pl['ball'] if e['type'] == 'pass' and t - 0.3 <= e['t0'] <= t + 0.4]
        ck(f'{tag}: no pass in the offer (he keeps it)', not p, str(p[:1]))
        d0 = [e for e in pl['ball'] if e['type'] == 'hold' and e['player'] == g and e.get('dribble') and e['from'] >= t - 1e-3]
        if d0:
            ts = d0[0]['from']
            vm = max([speed(pl, g, t + k * 0.05) for k in range(int((ts - t) / 0.05) + 1)] or [0])
            ck(f'{tag}: dribble starts before the pivot foot moves', vm <= 0.45, f'max {vm:.2f} m/s before {ts}')
    return R


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    v = '-v' in sys.argv
    tot = bad = 0
    for f in args:
        pl = json.load(open(f))
        for r in check_dho(pl):
            tot += 1
            if not r['pass']:
                bad += 1
                print('FAIL', r['play'], '|', r['check'], '|', r['info'])
            elif v:
                print('ok  ', r['play'], '|', r['check'], '|', r['info'])
    print(f'{tot - bad}/{tot} checks pass')


if __name__ == '__main__':
    main()
