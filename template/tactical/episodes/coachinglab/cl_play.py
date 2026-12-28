#!/usr/bin/env python3
"""E2A COACHING LAB - reusable drill-play helpers (series kit, 2026-12-21, pilot E2A-CL-001 Continuous 3v2).

Drills are not 5 v 5 plays: few active players, role swaps between phases, a coach / feeder, a queue of waiting players.
The engine keeps its 10 ids (O1-O5 attack, X1-X5 defence: the id decides the body behaviour, attack actions vs defensive
stance), so a drill is written as PHASES (one play per phase) and PEOPLE (who is who on the floor):

  PEOPLE = {'P1': {'skin': 0, 'kit': 'O', 'num': '1'}, ...}       # one entry per real person on the floor
  phase play: ids -> people  {'O1': 'P1', 'X1': 'P4', 'X3': 'COACH', 'X5': None (hidden)}
  people_meta(d, cast) writes per-player opt-ins (engine Scene.tsx 2026-12-21): skin index, kitTeam ('O' | 'X' | 'C' = coach),
  jersey number -> the same person keeps the same body colour, kit and number when a later phase gives him another id.

Directions: a phase that attacks the OTHER basket is written in its own coach frame (attack toward y = 0, as playkit expects)
and rendered with the camera turned 180 deg around the centre circle (mirror_pt / mirror_cam): the court is symmetric, the
centre logo is flipped with courtLook.logoFlip, so the picture is the real one and the attack direction on screen reverses.

CLPlay = FCPlay (full court, out-of-bounds people) + MPlay (screens, roles, guard log, timed tracks).
"""
import math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, '..', '..', '..', 'learn', 'lib')
sys.path.insert(0, LIB)
sys.path.insert(0, os.path.join(HERE, '..', 'veer'))
from playkit import r3  # noqa: E402,F401
from fullcourt import FCPlay  # noqa: E402
from mankit import MPlay  # noqa: E402
from plays_veer_v2 import flow  # noqa: E402,F401

L_COURT = 28.0


class CLPlay(FCPlay, MPlay):
    """full-court drill phase"""

    def __init__(self, pid, title, concept='e2a-coaching-lab'):
        super().__init__(pid, title, concept=concept)

    def start(self, off, deff, ball='O1'):
        FCPlay.start(self, off, deff, ball)
        return self


def mirror_pt(p):
    """a point of one end's coach frame in the other end's coach frame (180 deg turn around the centre circle)"""
    return (r3(-p[0]), r3(L_COURT - p[1]))


def mirror_cam(cam):
    """engine-frame orbit camera of a phase written in the mirrored frame, seen as the real (unmirrored) world"""
    c = dict(cam)
    t = cam['target']
    c['target'] = [r3(-t[0]), r3(L_COURT - t[1]), t[2]]
    c['yaw'] = r3(((cam['yaw'] + 180 + 180) % 360) - 180)
    return c


def end_state(p, pid, t=None, dt=0.08):
    """position and speed vector (coach frame) of pid at t (default: end of his track)"""
    mv = p.m[pid]
    t = mv.t if t is None else t
    a, b = mv.at(t - dt), mv.at(t)
    return b, ((b[0] - a[0]) / dt, (b[1] - a[1]) / dt)


def people_meta(d, cast, people, hidden=()):
    """per-player engine opt-ins from the cast (id -> person); hidden ids are listed in d['clHidden'] for the shot builder"""
    for pl in d['players']:
        who = cast.get(pl['id'])
        if who is None:
            continue
        pm = people[who]
        pl['skin'] = pm['skin']
        pl['num'] = pm['num']
        if pm['kit'] != pl['team']:
            pl['kitTeam'] = pm['kit']
        pl['person'] = who
        pl['role'] = pm.get('role', pl.get('role'))
    d['clCast'] = cast
    d['clHidden'] = list(hidden)
    return d
