#!/usr/bin/env python3
"""E2A MINDSET EP10 - RESPECT YOUR COACH (owner brief 20 Dec 2026). The basketball is THE X-OUT V2 possession
(tactical/episodes/xout/v2/plays_xout_v2.py, validated): baseline drive, the low man X4 helps correctly, the skip goes to
the weak corner. The episode's mistake is the weak-side wing X3 who does not sink (he stays "on his man") -> open corner
three; the correction is "sink early, don't wait for the catch" -> X3 sinks, rotates on the pass, no open three.
Plays (generic players only; no real player is shown making the mistake):
  ep10-fail    = xout2-fail + a dead-ball tail: X3 walks up to the bench-side wing, breath out with his back to the coach,
                 then turns and opens his hands (the excuse: "he was my man").
  ep10-listen  = the same possession + a different tail: X3 walks to the same spot, turns his chest to the coach and holds it
                 (listens), taps his chest (my fault), then opens his hands at head height (asks the question).
  xout2        = the successful rotation (reused file, unchanged).
  python3 tactical/episodes/mindset10/plays_ep10.py -> tactical/plays/ep10-*.json + plays-index.json"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
XO = os.path.join(HERE, '..', 'xout', 'v2')
sys.path.insert(0, XO)
import plays_xout_v2 as XV  # noqa: E402
from plays_xout_v2 import shared, finish_shared, toward, r3  # noqa: E402

BENCH = (-5.9, 6.9)        # where X3 stops after the shot (bench-side wing, facing the coach on the left sideline)
COACH_DIR = 0.0            # engine heading (rad) towards the bench / coach on the left sideline (coach frame x = -7.5)
AWAY = 3.1416              # back to the coach (looks into the paint)


def base(pid, title):
    p, t_pick = shared(pid, title)
    p.move('X3', 0.9, [(-4.25, 6.15)], 'adjust', tag='glued to O3: no sink (the mistake)')
    rel, c = finish_shared(p, t_pick)
    p.move('X3', r3(c + 0.08), [toward((-4.25, 6.15), (-6.85, 1.3), 1.9)], 'sprint', vmax=5.4, tag='leaves on the catch: too late')
    p.move('X4', r3(c - 0.15), [(-3.9, 2.0)], 'sprint', vmax=5.6, tag='tries to get back to his corner: 6 m away')
    p.guard('X4', 'O4', r3(c - 0.15))
    p.shot('O4', r3(c + 0.5), three=True, make=True)
    p.claim(type='open', player='O4', at='shot', min=2.5, says='the weak side waited for the catch: open corner three')
    t_in = r3(c + 0.5 + 1.07)
    p.move('O3', r3(t_in + 0.1), [(-3.4, 9.0), (-1.6, 10.6)], 'run', tag='dead ball: jogs back on offence, clears the bench side')
    e = p.move('X3', r3(t_in + 0.15), [(-5.0, 4.6), BENCH], 'adjust', tag='dead ball: walks to the bench-side wing')
    taught = [{'x': 'X3', 't0': 0.9, 't1': 30.0, 'why': 'the mistake the episode teaches: the weak-side wing waits for the catch'},
              {'x': 'X4', 't0': r3(c - 0.15), 't1': 30.0, 'why': 'correct help, impossible recovery; dead ball after the make'}]
    return p, t_in, e, taught


def fail():
    p, t_in, e, taught = base('ep10-fail', 'EP10: no sink, open three, the excuse')
    p.act('X3', {'from': r3(e - 0.2), 'to': r3(e + 1.1), 'type': 'exhale'})
    p.act('X3', {'from': r3(e - 0.2), 'to': r3(e + 1.0), 'type': 'face', 'face': AWAY})          # back turned to the coach
    p.act('X3', {'from': r3(e + 1.1), 'to': r3(e + 2.2), 'type': 'call', 'face': COACH_DIR})     # turns, hands open: the excuse
    p.mark('REACT_START', e)
    return XV.reg(p, end=r3(e + 2.8), branch='EP10_FAIL_EXCUSE', taught=taught)


def listen():
    p, t_in, e, taught = base('ep10-listen', 'EP10: same possession, the player who listens')
    p.act('X3', {'from': r3(e - 0.3), 'to': r3(e + 4.6), 'type': 'face', 'face': COACH_DIR})     # chest to the coach, still
    p.act('X3', {'from': r3(e + 0.7), 'to': r3(e + 1.6), 'type': 'tap'})                          # "my fault"
    p.act('X3', {'from': r3(e + 2.6), 'to': r3(e + 3.6), 'type': 'call', 'face': COACH_DIR})     # asks the question
    p.mark('REACT_START', e)
    return XV.reg(p, end=r3(e + 4.8), branch='EP10_LISTEN', taught=taught)


if __name__ == '__main__':
    XV.ALL.clear()
    fail()
    listen()
    json.dump(XV.ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    for k, v in XV.ALL.items():
        print(k, round(v['duration'], 2), {m: round(t, 2) for m, t in v['marks'].items()})
