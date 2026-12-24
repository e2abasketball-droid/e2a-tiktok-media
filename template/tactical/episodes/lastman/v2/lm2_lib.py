#!/usr/bin/env python3
"""THE LAST MAN · ONE DEFENDER. TWO SHOOTERS. V001 (copy of ../osts/v2/osts2_lib.py on the plays lm-wrong / lm-right) - shared helpers: camera fitting, world graphics builders.
Engine-agnostic: every builder returns the Tactical3D overlay dicts the engine already understands (ring, route, ballPath,
pin, focus, separation, ...) plus the Engine 2.0 additions (see src/t3d/veer3d.tsx)."""
import json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(D))))   # template/
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit, master_keys, body_pts  # noqa: E402


_NAMES = (('W', 'lm2-wrong'), ('R', 'lm2-right'))
PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'{n}.json'))) for k, n in _NAMES}
M = {k: v['marks'] for k, v in PL.items()}
FORK = None
GOLD, WHITE, RED, SILVER = '#C9A24D', '#FFFFFF', '#E5483A', '#C9CED4'
r3 = lambda x: round(x, 3)
key = lambda at, rig, ease=None: {'at': r3(at), 'rig': rig, **({'ease': ease} if ease else {})}
ASPECT = 1080 / 1920
ALL = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']
SAFE = (0.06, 0.06, 0.2, 0.24)       # titles above (<= 380 px), subtitles below (>= 1460 px)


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


def pts_at(pk, ids, pt, extra=()):
    out = []
    for i in ids:
        out += body_pts(pos(pk, i, pt))
    return out + list(extra)


def fixed(pk, ids, pts, yaw=0, pitch=30, fov=40, safe=SAFE, dmin=6.0, extra=(), dmax=40.0):
    P = []
    for pt in pts:
        P += pts_at(pk, ids, pt, extra)
    return {'type': 'orbit', **fit_orbit(P, yaw, pitch, fov, ASPECT, safe=safe, dmin=dmin, dmax=dmax)}


def remap_at(rm, lt):
    if lt <= rm[0][0]:
        return rm[0][1]
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if a <= lt <= b:
            return pa + (pb - pa) * (lt - a) / max(1e-9, b - a)
    return rm[-1][1]


def inv(rm, pt):
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if pb > pa and pa - 1e-6 <= pt <= pb + 1e-6:
            return a + (b - a) * (pt - pa) / (pb - pa)
    return None


def tmc(pk, rm, t0, t1, ids, yaw, pitch, fov=40, safe=SAFE, step=0.2, look=(0.0, 0.3), dmin=4.5, max_speed=1.2, max_zoom=0.1, widen_only=True):
    """Tactical Master Camera (scripts/tactical_framing.py) sampled along a shot (local time t0..t1)"""
    samples, lt = [], t0
    while lt <= t1 + 1e-6:
        pt = remap_at(rm, lt)
        P = []
        for la in look:
            P += pts_at(pk, ids, pt + la)
        samples.append((r3(lt), fit_orbit(P, yaw, pitch, fov, ASPECT, safe=safe, dmin=dmin)))
        if lt >= t1 - 1e-6:
            break
        lt = min(t1, lt + step)
    return master_keys(samples, max_speed=max_speed, max_zoom=max_zoom, widen_only=widen_only)


def ring(p, fr, to, color=None, size=1.0):
    return {'type': 'ring', 'player': p, 'lite': True, 'size': size, **({'color': color} if color else {}), 'from': r3(fr), 'to': r3(to)}


def route(p, t0, t1, fr, to, color=WHITE, dashed=False, width=0.12, decay=1.4):
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': dashed, 'trail': True, 'width': width,
            'decay': decay, 'from': r3(fr), 'to': r3(to)}


def bpath(src, dst, fr, to, color=GOLD, draw=0.5):
    return {'type': 'ballPath', 'src': src, 'dst': dst, 'color': color, 'draw': draw, 'from': r3(fr), 'to': r3(to)}


def pin(p, text, fr, to, dy=-40, size=28, tone='mark'):
    return {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'from': r3(fr), 'to': r3(to), 'size': size, 'z': 2.0, 'dy': dy}


def focus(p, fr, to, r=430, s=0.3):
    return {'type': 'focus', 'player': p, 'from': r3(fr), 'to': r3(to), 'r': r, 'strength': s}


def episode(shots, dur, eid, title, env='game', look=None):
    ep = {'id': eid, 'title': title, 'fps': 30, 'voice': 'lm/silence.wav', 'tail': 0.0, 'autoSfx': False, 'pinV2': True, 'env': env,
          'athleteRenderer': 'v33', 'subtitleStyle': 'white', 'noSubtitles': True, 'words': [{'text': '', 'start': 0.0, 'end': dur}],
          'subtitleGroups': [1], 'subtitleHide': [[0.0, dur]], 'keywords': [], 'gradeBottom': 0.1, 'shots': shots, 'plays': PL}
    if look:
        ep['look2'] = look
        ep['plays'] = {k: dict(v, look2=look) for k, v in PL.items()}
    return ep


# ---------------------------------------------------------------- V002 graphics (owner V002 §10)
BLUE_SOFT = '#8DB2F0'


def pass_arrow(pk, src, dst, t_rel, t_catch, fr, to, color=WHITE, trim=0.55):
    """DASHED pass arrow (owner V002 §10: dashed arrows, not opaque lanes): straight floor arrow from the passer at the
    release to the receiver at the catch (real track positions of the play), trimmed so it never sits under the feet"""
    a, b = pos(pk, src, t_rel), pos(pk, dst, t_catch)
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = max(1e-6, (dx * dx + dy * dy) ** 0.5)
    ux, uy = dx / L, dy / L
    p0 = [r3(a[0] + ux * trim), r3(a[1] + uy * trim)]
    p1 = [r3(b[0] - ux * trim), r3(b[1] - uy * trim)]
    return {'type': 'route', 'player': src, 't0': r3(t_rel), 't1': r3(t_catch), 'pts': [p0, p1], 'dashed': True, 'color': color,
            'width': 0.075, 'draw': 0.3, 'from': r3(max(0.0, fr)), 'to': r3(to)}


def pulse(p, fr, to, size=0.95):
    """O4 gold pulse at the screen (owner V002 §10): full gold ring with navy edge, 12 % breathing"""
    return {'type': 'ring', 'player': p, 'size': size, 'color': GOLD, 'edge': True, 'pulse': True, 'from': r3(max(0.0, fr)), 'to': r3(to)}


def blue(p, fr, to, size=0.75):
    """subtle soft-blue ring under the defender whose choice creates the read (X3 / X4)"""
    return {'type': 'ring', 'player': p, 'size': size, 'color': BLUE_SOFT, 'edge': True, 'from': r3(max(0.0, fr)), 'to': r3(to)}
