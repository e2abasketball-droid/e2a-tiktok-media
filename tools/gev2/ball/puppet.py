#!/usr/bin/env python3
"""BALL / puppets: small synthetic clips (rest-pose bodies that slide, real arms by IK, scripted foot plants) to exercise the
dribble / pass / shot engines and the validator without a body engine.

  python3 tools/gev2/ball/puppet.py --out /tmp/x --strip        writes every scene of SCENES as .anim.json (+ strips)
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')))      # tools/: these modules are the package gev2.ball (tools/lab has its own `common` and `states`)
from gev2.ball import dribble as D  # noqa: E402
from gev2.ball import passes as PS  # noqa: E402
from gev2.ball import shot as S  # noqa: E402
from gev2.ball.common import HOLD, RIM, UP, Anim, Rig, arm_ik, chest_frame, norm, qmul, qnorm, rle, smooth  # noqa: E402
import anim as AN  # noqa: E402
from gev2.ball.refit import Refit  # noqa: E402

FPS = 60


def body(n, xy, yaw, team='O', sc=0.9, crouch=0.0, feet=None):
    """rest pose standing at xy (n,2) or (2,), facing yaw (rad, 0 = +x). feet: (n,2,4) scripted plants or None"""
    r = Rig.get('e2a-off-v32' if team == 'O' else 'e2a-def-v32')
    xy = np.broadcast_to(np.asarray(xy, float), (n, 2))
    yaw = np.broadcast_to(np.asarray(yaw, float), (n,))
    a = (yaw + np.pi / 2) / 2
    qz = np.stack([a * 0, a * 0, np.sin(a), np.cos(a)], -1)
    q = np.stack([qnorm(qmul(qz, np.broadcast_to(R0, (n, 4)))) for R0 in r.R], 1)
    h = r.head[r.index['hips']] * sc
    c, s = np.cos(yaw + np.pi / 2), np.sin(yaw + np.pi / 2)
    hips = np.stack([xy[:, 0] + c * h[0] - s * h[1], xy[:, 1] + s * h[0] + c * h[1], np.full(n, h[2] - crouch)], -1)
    if feet is None:
        rt = np.stack([np.sin(yaw), -np.cos(yaw)], -1)
        feet = np.zeros((n, 2, 4))
        for i, k in ((0, -0.2), (1, 0.2)):
            feet[:, i, :2], feet[:, i, 3] = xy + rt * k * sc, 1.0
    return AN.PlayerAnim(team, 'e2a-off-v32' if team == 'O' else 'e2a-def-v32', sc, q, hips, feet, source='puppet')


def chest_spot(p, f, r, sc, height=1.24, ahead=0.40, side=0.0):
    return p * [1, 1, 0] + f * ahead * sc + r * side * sc + UP * height * sc


def scene(name, ball, bodies, duration, style='normal', rough=False, wrist=1.2):
    """bodies: {id: PlayerAnim}; ball: play-style events. A dribble event may carry `moves`: [[floor index, 'crossover'], ...],
    `per` (cycle s), `style`, `hand`. A hold may carry `spot`: 'chest' | 'over' | 'low' | 'high'. Returns (Anim, play)"""
    n = int(round(duration * FPS)) + 1
    t = np.arange(n) / FPS
    X = np.zeros((n, 3))
    hold, fl = np.array([None] * n, object), np.array([None] * n, object)
    A = Anim(name, FPS, duration, bodies, AN.BallAnim(X, [[0, None]], [[0, None]]), 'puppet')
    spots, side_of = {}, {}
    fr = {k: chest_frame(A, k) for k in bodies}

    def spot(pid, kind='chest'):
        f, r = fr[pid]
        p, sc = bodies[pid].hips, bodies[pid].sc
        z, a, s = {'chest': (1.24, 0.42, 0.0), 'over': (2.12, 0.20, 0.10), 'low': (0.95, 0.44, 0.0), 'high': (2.30, 0.30, 0.16)}[kind]
        return chest_spot(p, f, r, sc, z, a, s)
    two, pump = [], []
    for i, e in enumerate(ball):
        if e['type'] != 'hold':
            continue
        pid = e['player']
        m = (t >= e['from'] - 1e-9) & (t <= e['to'] + 1e-9)
        hold[m] = pid
        nx = ball[i + 1] if i + 1 < len(ball) else None
        if e.get('dribble'):
            st = e.get('style', style)
            f = fr[pid][0]
            pv = bodies[pid].hips
            per = e.get('per', D.STYLE[st][3])
            sp = np.linalg.norm(np.gradient(pv[:, :2], axis=0), axis=1) * FPS
            fls = D.plan_rhythm(e['from'], e['to'], per, 0.30, 0.20)
            tr0 = D.body_tracks(pv, f, bodies[pid].sc, st, None, 0.03, sp)
            hand = 'R' if e.get('hand', 1) > 0 else 'L'
            mv = dict((int(a), b) for a, b in e.get('moves', []))
            sides, cur, cross = [], hand, []
            for k, x in enumerate(fls):
                nxs = ('L' if cur == 'R' else 'R') if k in mv else cur
                sides.append((cur, nxs))
                if k in mv:
                    cross.append(round(x, 3))
                cur = nxs
            # the hand pumps: down to the release, up to the catch
            ph = np.zeros(n)
            for x in fls:
                ph = np.maximum(ph, np.clip(1 - np.abs(t - x) / 0.24, 0, 1))
            tr = {s: v - UP * (0.13 * smooth(ph))[:, None] for s, v in tr0.items()}
            tr = D.switch_tracks(tr, pv, f, FPS, fls, sides, mv, bodies[pid].sc)
            d = D.Dribble(tr, FPS, e['from'], e['to'], fls, sides, kinds=[mv.get(k, 'dribble') for k in range(len(fls))])
            X[m] = d.pos(t[m])
            e.update(hand=1 if hand == 'R' else -1, cross=cross)
            pump.append((pid, m, tr))
            side_of[pid] = sides
        else:
            k = e.get('spot', 'chest')
            a = spot(pid, k)
            b = spot(pid, 'high' if nx and nx['type'] in ('shot', 'layup') else 'over' if nx and nx.get('style') in ('overhead', 'skip') else k)
            w = smooth((t - (e['to'] - 0.32)) / 0.26)[:, None]
            X[m] = (a * (1 - w) + b * w)[m]
            two.append((pid, m))
    for e in ball:
        if e['type'] == 'hold':
            continue
        m = (t > e['t0'] + 1e-9) & (t < e['t1'] - 1e-9)
        a, b = int(round(e['t0'] * FPS)), min(n - 1, int(round(e['t1'] * FPS)))
        if e['type'] == 'pass':
            if e.get('style') == 'handoff':
                u = ((t - e['t0']) / (e['t1'] - e['t0']))[:, None]
                X[m] = (spot(e['from'], 'low') * (1 - u) + spot(e['to'], 'low') * u)[m]
                hold[m] = np.where(u[m][:, 0] < 0.5, e['from'], e['to'])
            else:
                X[m] = PS.solve(e.get('style', 'chest'), X[a], X[b], e['t0'], e['t1']).pos(t[m])
            fl[m] = 'pass'
        else:
            s = S.arc(X[a], e['t0'], e['t1'] - e['t0'])
            X[m] = s.pos(t[m])
            fl[m] = e['type']
            hold[t > e['t1']] = None
            X[t >= e['t1']] = RIM
    A.ball.holder_rle, A.ball.flight_rle = rle(list(hold)), rle(list(fl))
    # arms: two hands beside the ball in holds, the dribbling hands on their tracks
    for pid in bodies:
        rt, fw = fr[pid][1], fr[pid][0]
        for s, sg in (('L', -1), ('R', 1)):
            tgt = np.full((n, 3), np.nan)
            nn = np.zeros((n, 3))
            for q, m in two:
                if q == pid:
                    u = norm(rt * sg * 0.92 - fw * 0.38)
                    tgt[m], nn[m] = (X + u * HOLD)[m], -u[m]
            for q, m, tr in pump:
                if q == pid:
                    u = D.palm_dir(fw, s)
                    tgt[m], nn[m] = (tr[s] + u * HOLD)[m], -u[m]
            for e in ball:
                if e['type'] == 'pass' and pid in (e['from'], e['to']):
                    if e.get('style') == 'handoff':
                        m = (t > e['t0']) & (t < e['t1'])
                        u = norm(rt * sg * 0.92 - fw * 0.38)
                        tgt[m], nn[m] = (spot(pid, 'low') + u * HOLD)[m], -u[m]
            # carry the nearest known target into the gaps
            ok = np.where(np.isfinite(tgt[:, 0]))[0]
            if not len(ok):
                continue
            j = ok[np.argmin(np.abs(np.arange(n)[:, None] - ok[None, :]), 1)]
            rel = tgt[j] - bodies[pid].hips[j]
            g = np.arange(-6, 7)
            w = np.exp(-0.5 * (g / 2.0) ** 2)
            w /= w.sum()
            rel = np.stack([np.convolve(np.pad(rel[:, c], 6, mode='edge'), w, 'valid') for c in range(3)], 1)
            nn = norm(np.stack([np.convolve(np.pad(nn[j][:, c], 6, mode='edge'), w, 'valid') for c in range(3)], 1))
            arm_ik(A, pid, s, bodies[pid].hips + rel, nn)
    A.ball.pos = X
    play = {'id': name, 'duration': duration, 'ball': ball, 'players': [{'id': k, 'team': p.team} for k, p in bodies.items()]}
    if rough:
        return A, play, None
    rf = Refit(A, play, wrist=wrist, dribble_wrist=wrist, rhythm='file')
    return rf.run(), play, rf.rep


def walk(n, p0, p1, t0, t1):
    """smooth centre path from p0 to p1 between t0 and t1"""
    t = np.arange(n) / FPS
    u = smooth((t - t0) / (t1 - t0))[:, None]
    return np.asarray(p0, float) * (1 - u) + np.asarray(p1, float) * u


def plants(n, script):
    """foot script: [(t, foot 0/1, 'up' | (x, y))]: feet start planted at the first two landings given at t = 0"""
    f = np.zeros((n, 2, 4))
    pos, up = [np.zeros(2), np.zeros(2)], [0.0, 0.0]
    ev = sorted(script, key=lambda e: e[0])
    j = 0
    for i in range(n):
        while j < len(ev) and ev[j][0] <= i / FPS + 1e-9:
            _, k, w = ev[j]
            if isinstance(w, str):
                up[k] = 0.0
            else:
                pos[k], up[k] = np.asarray(w, float), 1.0
            j += 1
        for k in (0, 1):
            f[i, k, :2], f[i, k, 3] = pos[k], up[k]
    return f


# ------------------------------------------------------------------------------------------------ scenes (all legal)
def _n(T):
    return int(round(T * FPS)) + 1


def dribble_in_place(style='normal', moves=(), T=3.0, crouch=0.10, stagger=False, hand=1):
    n = _n(T)
    b = {'O1': body(n, (0, 7), -np.pi / 2, crouch=crouch)}
    ev = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 0.4}, {'type': 'hold', 'player': 'O1', 'from': 0.4, 'to': T - 0.4, 'dribble': True, 'style': style, 'moves': list(moves), 'hand': hand},
          {'type': 'hold', 'player': 'O1', 'from': T - 0.4, 'to': T}]
    return ev, b, T


def sc_standing():
    return dribble_in_place()


def sc_low():
    return dribble_in_place('low', crouch=0.28)


def sc_run():
    T = 3.0
    n = _n(T)
    b = {'O1': body(n, walk(n, (0, 12), (0, 4), 0.3, 2.9), -np.pi / 2, crouch=0.12)}
    return [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': T, 'dribble': True, 'style': 'speed'}], b, T


def sc_crossover():
    return dribble_in_place('low', [(2, 'crossover'), (4, 'crossover')], crouch=0.28)


def sc_between():
    return dribble_in_place('low', [(2, 'between')], crouch=0.34)


def sc_behind():
    return dribble_in_place('low', [(2, 'behind')], crouch=0.28)


def sc_hesitation():
    ev, b, T = dribble_in_place('hesitation', T=3.6)
    return ev, b, T


def sc_jump_stop():
    """drive, last bounce, gather in the air, both feet land together, then a chest pass"""
    T = 3.4
    n = _n(T)
    xy = walk(n, (0, 10), (0, 6.5), 0.2, 2.0)
    rt = 0.18
    feet = plants(n, [(0, 0, (rt, 10)), (0, 1, (-rt, 10)), (1.55, 0, 'up'), (1.62, 1, 'up'), (1.90, 0, (rt, 6.45)), (1.90, 1, (-rt, 6.45))])
    b = {'O1': body(n, xy, -np.pi / 2, crouch=0.12, feet=feet), 'O2': body(n, (4.5, 5.5), np.pi - 0.2)}
    return [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 1.75, 'dribble': True}, {'type': 'hold', 'player': 'O1', 'from': 1.75, 'to': 2.5},
            {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 2.5, 't1': 2.98, 'style': 'chest'}, {'type': 'hold', 'player': 'O2', 'from': 2.98, 'to': T}], b, T


def sc_pivot(slide=0.0):
    """standing catch, the left foot steps around the right pivot foot twice, bounce pass"""
    T = 3.2
    n = _n(T)
    feet = plants(n, [(0, 0, (0.18, 6.9)), (0, 1, (-0.18, 6.9)), (0.95, 0, 'up'), (1.15, 0, (0.35, 6.5)), (1.5, 0, 'up'), (1.7, 0, (0.25, 7.2))] + ([(1.3, 1, 'up'), (1.4, 1, (-0.18 - slide, 6.9))] if slide else []))
    b = {'O2': body(n, (-4.4, 6.2), 0.1), 'O1': body(n, (0, 7), np.pi + 0.15, crouch=0.08, feet=feet), 'X1': body(n, (-2.2, 7.5), 0.1, 'X')}
    return [{'type': 'hold', 'player': 'O2', 'from': 0.0, 'to': 0.35}, {'type': 'pass', 'from': 'O2', 'to': 'O1', 't0': 0.35, 't1': 0.8, 'style': 'chest'}, {'type': 'hold', 'player': 'O1', 'from': 0.8, 'to': 2.2},
            {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 2.2, 't1': 2.8, 'style': 'bounce'}, {'type': 'hold', 'player': 'O2', 'from': 2.8, 'to': T}], b, T


def sc_handoff():
    T = 2.6
    n = _n(T)
    b = {'O5': body(n, (0, 7), 0.0), 'O1': body(n, walk(n, (0.95, 9.4), (0.95, 6.9), 0.0, 1.5), np.pi)}
    return [{'type': 'hold', 'player': 'O5', 'from': 0.0, 'to': 1.35, 'spot': 'low'}, {'type': 'pass', 'from': 'O5', 'to': 'O1', 't0': 1.35, 't1': 1.6, 'style': 'handoff'},
            {'type': 'hold', 'player': 'O1', 'from': 1.6, 'to': T, 'spot': 'low'}], b, T


def sc_shot(make=True):
    T = 4.0
    n = _n(T)
    b = {'O2': body(n, (0.5, 8.6), -np.pi / 2 + 0.05), 'O1': body(n, (4.4, 6.0), np.pi - 0.3)}
    return [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 0.4}, {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 0.4, 't1': 0.9, 'style': 'chest'}, {'type': 'hold', 'player': 'O2', 'from': 0.9, 'to': 1.6},
            {'type': 'shot', 'player': 'O2', 't0': 1.6, 't1': 2.75, 'make': make}], b, T


def sc_miss():
    return sc_shot(False)


def sc_rebound():
    """a miss that comes off the iron into the hands of the player who boxed out"""
    ev, b, T = sc_shot(False)
    t1 = ev[-1]['t1']
    n = _n(T)
    b['X5'] = body(n, (1.1, 3.1), np.pi / 2, 'X')
    return [*ev, {'type': 'reb', 'player': 'X5', 't0': t1, 't1': t1 + 0.95}, {'type': 'hold', 'player': 'X5', 'from': t1 + 0.95, 'to': T}], b, T


def sc_glass():
    T = 3.0
    n = _n(T)
    b = {'O2': body(n, (1.5, 2.75), np.arctan2(1.575 - 2.75, -1.5))}
    return [{'type': 'hold', 'player': 'O2', 'from': 0.0, 'to': 0.7}, {'type': 'layup', 'player': 'O2', 't0': 0.7, 't1': 1.4, 'make': True}], b, T


def sc_skip():
    T = 2.6
    n = _n(T)
    b = {'O1': body(n, (-4.5, 6.5), 0.0), 'O3': body(n, (5.2, 5.6), np.pi), 'X2': body(n, (0.5, 5.2), 0.0, 'X')}
    return [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 0.6}, {'type': 'pass', 'from': 'O1', 'to': 'O3', 't0': 0.6, 't1': 1.4, 'style': 'overhead'}, {'type': 'hold', 'player': 'O3', 'from': 1.4, 'to': T}], b, T


SCENES = {'standing': sc_standing, 'low': sc_low, 'run': sc_run, 'crossover': sc_crossover, 'between': sc_between, 'behind': sc_behind, 'hesitation': sc_hesitation, 'jump_stop': sc_jump_stop, 'pivot': sc_pivot,
          'handoff': sc_handoff, 'shot': sc_shot, 'miss': sc_miss, 'rebound': sc_rebound, 'glass': sc_glass, 'skip': sc_skip}


def build(name, *a):
    ev, b, T = SCENES[name](*a)
    return scene(name, ev, b, T)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--strip', action='store_true'); ap.add_argument('--only')
    a = ap.parse_args()
    from gev2.ball import validate as V
    os.makedirs(a.out, exist_ok=True)
    for k in SCENES:
        if a.only and k not in a.only.split(','):
            continue
        A, play, rep = build(k)
        A.save(os.path.join(a.out, f'{k}.anim.json'))
        json.dump(play, open(os.path.join(a.out, f'{k}.play.json'), 'w'))
        r = V.validate(A, play)
        print(f"{k:11s} {r['verdict']:5s} errors {r['errors']} warnings {r['warnings']} " + ' | '.join(f"{e['level']} {e['t']} {e['code']} {e['info']}" for e in r['findings'][:6]))
        if a.strip:
            from gev2.ball import strip as ST2
            ST2.strip([os.path.join(a.out, f'{k}.anim.json')], os.path.join(a.out, f'{k}.png'), cells=14)
