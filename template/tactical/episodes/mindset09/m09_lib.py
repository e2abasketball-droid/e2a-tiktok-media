#!/usr/bin/env python3
"""E2A MINDSET EP09 - shared helpers (copy of xout/v2/xout2_lib.py on the EP09 plays).
B = m09-boss, L = m09-leader (both = the X-Out V2 failed possession + the reaction), X = xout2 (the correct rotation)."""
import json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))   # template/
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit, body_pts  # noqa: E402

_NAMES = (('B', 'm09-boss'), ('L', 'm09-leader'), ('X', 'xout2'))
PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'{n}.json'))) for k, n in _NAMES}
M = {k: v['marks'] for k, v in PL.items()}
GOLD, WHITE, RED, BLUE = '#C9A24D', '#FFFFFF', '#E5483A', '#8EC5F0'
r3 = lambda x: round(x, 3)
key = lambda at, rig, ease=None: {'at': r3(at), 'rig': rig, **({'ease': ease} if ease else {})}
ASPECT = 1080 / 1920
ALL = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']
SAFE = (0.06, 0.06, 0.2, 0.26)
RIM = (0.0, 1.575, 3.05)


def pos(pk, pid, t):
    w = PL[pk]['tracks'][pid]
    t = min(PL[pk]['duration'], max(0.0, t))
    if t <= w[0][0]:
        return w[0][1:3]
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return [a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])]
    return w[-1][1:3]


def fixed(pk, ids, pts, yaw=0, pitch=30, fov=40, safe=SAFE, dmin=6.0, extra=()):
    P = []
    for pt in pts:
        for i in ids:
            P += body_pts(pos(pk, i, pt))
    return {'type': 'orbit', **fit_orbit(P + list(extra), yaw, pitch, fov, ASPECT, safe=safe, dmin=dmin)}


def ring(p, fr, to, color=None, size=1.0):
    return {'type': 'ring', 'player': p, 'lite': True, 'size': size, **({'color': color} if color else {}), 'from': r3(fr), 'to': r3(to)}


def route(p, t0, t1, fr, to, color=WHITE, dashed=False, width=0.12, decay=30.0):
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': dashed, 'trail': True, 'width': width,
            'decay': decay, 'from': r3(fr), 'to': r3(to)}


def bpath(src, dst, fr, to, color=WHITE, draw=0.35):
    return {'type': 'ballPath', 'src': src, 'dst': dst, 'color': color, 'draw': draw, 'from': r3(fr), 'to': r3(to)}


def pin(p, text, fr, to, dy=-40, size=28, tone='tag'):
    return {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'from': r3(fr), 'to': r3(to), 'size': size, 'z': 2.0, 'dy': dy}


def open_space(at, fr, to, r=1.25, color=RED):
    return {'type': 'openSpace', 'at': at, 'r': r, 'color': color, 'from': r3(fr), 'to': r3(to)}


def episode(shots, dur, eid, title, env='game', look=None):
    ep = {'id': eid, 'title': title, 'fps': 30, 'voice': 'm09/silence.wav', 'tail': 0.0, 'autoSfx': False, 'pinV2': True, 'env': env,
          'athleteRenderer': 'v33', 'subtitleStyle': 'white', 'noSubtitles': True, 'words': [{'text': '', 'start': 0.0, 'end': dur}],
          'subtitleGroups': [1], 'subtitleHide': [[0.0, dur]], 'keywords': [], 'gradeBottom': 0.1, 'shots': shots, 'plays': PL}
    if look:
        ep['look2'] = look
        ep['plays'] = {k: dict(v, look2=look) for k, v in PL.items()}
    return ep
