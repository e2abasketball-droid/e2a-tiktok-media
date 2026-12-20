#!/usr/bin/env python3
"""E2A LEARN - DEFENDING THE DRIBBLE HANDOFF kit (reusable, additive, 2026-12-10, pilot E2AL-056).

The defensive layer on top of learn/lib/dho.py (DHOPlay / standard()). Nothing in dho.py or the engine changes.
standard(..., x5=<one of the x5_* helpers>) authors the giver's defender BEFORE the receiver's defender chase:

  x5_drop    the classic drop: between the giver and the rim (the defensive PROBLEM / no coverage)
  x5_stepup  CHASE OVER support: he steps up into the driving lane as the receiver turns the corner (th + 0.2)
  x5_open    GO UNDER support: he steps toward the giver and opens a path below for the receiver's defender
  x5_hedge   SHOW / HEDGE: he jumps out high in the receiver's path at the exchange (stays there until th + 0.75)
  x5_level   at the level of the screen (re-screens, consecutive actions)

call(p, x, text, t): a defensive CALL ("HANDOFF!", "SWITCH!", "OVER!" ...) recorded in learnMeta.dho.calls; the edit
draws a talk pin above the defender (communication is taught, not just shown). Coach frame as in dho.py (left slot).
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playkit import r3  # noqa: E402
from dho import T_HO, T_ARR  # noqa: E402

TH = T_HO


def call(p, x, text, t, dur=1.0):
    p.dho.setdefault('calls', []).append({'player': x, 'text': text, 't': r3(t), 'to': r3(t + dur)})
    k = 'call_' + x.lower()
    while k in p.marks:
        k += '_'
    p.marks[k] = r3(t)


def lay(p, pid, tg, finish):
    """drive ends: live dribble to tg - 0.25, then the layup law"""
    p.dribble_to(r3(tg - 0.25), pid)
    p.layup(pid, r3(tg - 0.25), finish=p.M(finish))


def x5_drop(p, to=(-2.35, 7.25), dur=None):
    p.lmove('X5', 0.35, [p.M(to)], 'shuffle', dur=dur or T_ARR - 0.25, tag='with the ball')


def x5_stepup(p, at=(-1.85, 7.85), t=None, hold=0.95):
    p.lmove('X5', 0.35, [p.M((-2.4, 7.3))], 'shuffle', dur=T_ARR - 0.25, tag='with the ball')
    p.lmove('X5', t if t is not None else TH + 0.1, [p.M(at)], 'shuffle', dur=0.6, tag='steps up into the driving lane')
    p.m['X5'].hold(TH + hold)
    p.marks['stepup'] = r3(TH + 0.15)


def x5_open(p):
    p.lmove('X5', 0.35, [p.M((-2.55, 7.35))], 'shuffle', dur=T_ARR - 0.25, tag='with the ball')
    p.lmove('X5', TH - 0.45, [p.M((-3.3, 7.45))], 'shuffle', dur=0.4, tag='opens the path under')
    p.marks['open'] = r3(TH - 0.45)


def x5_hedge(p, at=(-2.0, 9.3)):
    p.lmove('X5', 0.35, [p.M((-1.3, 7.6)), p.M((-2.15, 7.4))], 'shuffle', dur=0.85, tag='with the ball')
    p.lmove('X5', TH - 0.7, [p.M((-1.85, 8.3)), p.M(at)], 'run', dur=0.95, tag='shows hard in the path')
    p.m['X5'].hold(TH + 0.75)
    p.marks['hedge'] = r3(TH - 0.05)


def x5_level(p, at=(-2.75, 7.4)):
    p.lmove('X5', 0.35, [p.M(at)], 'shuffle', dur=1.2, tag='at the level of the screen')
