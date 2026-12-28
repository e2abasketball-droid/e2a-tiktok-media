#!/usr/bin/env python3
"""E2A TACTICAL PRO V2.1: "Drive & kick and the defensive rotation", one possession told three times shorter than a coach would: what happened, why, and what it gave.

    python3 tools/gev2/pieces/tactical21.py --out /tmp/gev2/w5/tac3/edit.json             # play gev2-rotation-b, bodies from $GEV2_ANIM
    cd template && node scripts/gev2-export.mjs /tmp/gev2/w5/tac3/edit.json out.mp4 --preset reel --serve <bundle>

SHOT TABLE (beats of 0.48 s, 125 bpm, cine-01)
 #  shot      beats  what the viewer gets                                   speed                              words
 A  play       12    the whole possession once, one calm ring on the ball   1.0x                               Who is open? (first 2 s)
 B  why        24    the same seconds again in one take, three stops of     1.0x, into and out of a stop       REPLAY, then 1 Advantage, 2 Help, 3 Rotation
                     0.7 s: the beaten man, the helper and the man he       0.33x, the release 0.25x           (metres), the way of the last man runs down live
                     leaves, the way the last man has to run; then the                                         until the ball leaves, then the rule of the lesson
                     camera goes in for the catch, the ball leaves, the net
 C  card        3    logo                                                                                      MORE THAN A GAME
The camera stands high on the strong side, where the drive starts, and goes with the ball: 47 degrees at the duel, 70 at the help (from there the helper stands beside the man with the ball, not
behind him), 86 at the two catches, up to 111 while the shot flies. It turns one way only, at most 20 degrees per second, no cut inside of a look at the play. Before (round 2) it stood on the weak
side and looked along the pass (-107): the duel was 11 to 13 % of the picture, now it is 20 %. The first stop is the last moment of the advantage in which the ball is not behind the legs of the
dribbler (`seen`); the metres of the third stop lie beside their rule on a place where nobody stands before them (`spot`), one place until the catch, one while he shoots.
Every metre on the screen is measured on the drawn bodies; the words that carry a metre are written by the generator.
Another play with the same idea (beaten man, helper, free man, second pass) = its name on the command line: people, moments and metres come from the marks and events of the play.
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools')]
from gev2.pieces import tactical as T  # noqa: E402

FPS, BEAT = 30, 0.48
#: `why` and `shot` are one take: the catch falls on the beat between them (the climax of the track)
BEATS = {'play': 12, 'why': 16, 'shot': 8, 'card': 3}
#: the wipe between the possession and its second look, frames (half before, half after the beat)
WIPE = {'type': 'courtLine', 'frames': 13}
#: speed of the play around a stop and at the release; seconds of a stop
SLOW, HOLD, INTO, OUT = 0.33, 0.70, 0.36, 0.30
#: seconds the film stays on the two men of the duel before the camera has the whole floor
OPEN = 0.6
#: second at which the question goes: only then the light behind the ball comes (two graphics at a time, never three)
HOOK = 1.95
#: beats of the track that are played (first, last): a strong bar, the phrase before the quiet part, the quiet part under the stops, the climax on the shot, its end under the last hit
SCORE = {'src': 'music/cinematic/cine-01.mp3', 'parts': [(8, 12), (16, 44), (52, 60)]}
#: the camera stands on the strong side, high, and goes with the ball to the weak side: degrees round the floor (0 = from half court, 90 = straight across), from straight above, lens
YAW = {'open': 47, 'help': 70, 'shot': 86, 'net': 111}
PITCH = {'open': 73, 'help': 64, 'shot': 58, 'net': 60}
LENS = {'open': 21, 'shot': 26}
#: where the group sits when the picture is higher than it needs (0 = low: more of the hall above, 1 = high: more floor below)
REST = {'catch': 0.6, 'shot': 0.6, 'net': 0.5}
#: seconds the camera looks ahead and back, softness of its way: the possession, the replay
SMOOTH = [(0.25, 0.6), (0.15, 0.55)]
NUM = {'O1': 4, 'O2': 11, 'O3': 23, 'O4': 8, 'O5': 15, 'X1': 7, 'X2': 10, 'X3': 21, 'X4': 9, 'X5': 14}
RIM = T.RIM
#: bones and the thickness of the flesh round them, metres: what hides a ball
FLESH = [('hipL', 'knL', 0.1), ('hipR', 'knR', 0.1), ('knL', 'anL', 0.065), ('knR', 'anR', 0.065), ('shL', 'elL', 0.055), ('shR', 'elR', 0.055), ('elL', 'wrL', 0.045), ('elR', 'wrR', 0.045),
         ('pelvis', 'chest', 0.18), ('chest', 'neck', 0.17), ('neck', 'head', 0.11)]


class Story(T.Story):
    """who does what (from the marks, the ball and the events of the play) and the three moments at which time stops"""

    def __init__(self, name, anim_dir):
        T.LESSON.setdefault(name, {'open': 'start', 'act': 'jab.end', 'freeze': 'KICK'})
        super().__init__(name, anim_dir)
        self.guard = self.near_ball                                   # the beaten man
        self.rotator, self.late = self.chasers[0]['d'], self.chasers[-1]['d']      # who takes the free man, who has to run back
        a = self.beaten
        # advantage: the last moment in which the way to the rim is still as wide open as it gets (within 8 %), he is not behind the ball yet and the camera sees the ball (from the strong side
        # it is behind the body of the dribbler for half of every bounce: a duel without a ball says nothing)
        ts = np.arange(a['t0'], min(a['t1'], a['t0'] + 0.8), 0.02)
        off = [self.off(t) for t in ts]
        best = max(o for o, u in off if u > 0.02)
        full = [t for t, (o, u) in zip(ts, off) if u > 0.02 and o >= 0.92 * best]
        self.t1 = round(float(max([t for t in full if self.seen(t, YAW['open'] + 4, PITCH['open']) > 0.9] or full)), 3)
        self.t2 = round(min(self.M.get('help.set', self.t_key - 0.2) + 0.12, self.t_key - 0.09), 3)
        self.t3 = round(self.last['t0'] - 0.015, 3)
        self.release = self.shot['t0']

    def ground(self, i, t):
        """the point the engine measures from (vfx/geom.ts groundAt, close enough: hips over the feet)"""
        f = t * self.anim.fps
        k = min(self.anim.n - 2, max(0, int(f)))
        h = self.anim.players[i].hips
        return np.array(h[k][:2]) + (np.array(h[k + 1][:2]) - np.array(h[k][:2])) * (f - k)

    def gap(self, a, b, t):
        return float(math.dist(self.ground(a, t), self.ground(b, t)))

    def seen(self, t, yaw, pitch, rad=0.085):
        """share of the ball that no body hides from a camera with this view: nine rays against the bones with their flesh"""
        (f, u, r), q, k = T.axes(yaw, pitch), self.ball(t), self.frame(t)
        A, B, w = (np.array(x) for x in zip(*((J[a][k], J[b][k], g) for J in self.J.values() for a, b, g in FLESH)))
        P = A[:, None] + (B - A)[:, None] * np.linspace(0, 1, 9)[None, :, None]                            # points on the bones
        free = 0
        for a in range(9):
            v = P - (q if a == 8 else q + rad * (r * math.cos(a * math.pi / 4) + u * math.sin(a * math.pi / 4)))
            z = v @ f                                                                                      # < 0: nearer to the camera than the ball
            free += not ((np.linalg.norm(v - z[..., None] * f, axis=-1) < w[:, None]) & (z < -0.05)).any()
        return free / 9

    def off(self, t):
        """the beaten man: metres beside the straight way ball handler - rim, share of that way at which he stands"""
        p, d, h = self.ground(self.handler, t), self.ground(self.guard, t), np.array(T.HOOP[:2])
        v = h - p
        u = float((d - p) @ v / (v @ v))
        return float(np.linalg.norm(d - (p + v * u))), u


# ------------------------------------------------------------------------------------------------ time
def clock(p0, parts, soft=0.12):
    """[[clip second, play second]]: ('run', play second, speed) or ('hold', seconds). The renderer draws a smooth curve through the keys: where a run at real speed meets another speed it gets a
    short piece of its own (`soft` seconds, mean speed half way), so that the speed only falls or only rises there and the rest is exactly 1.0x"""
    V = [v[0] if kind == 'run' else 0.0 for kind, _, *v in parts]

    def mean(w):
        m = 0.5
        for _ in range(30):
            u = (1 + m) / 2
            m = 2 * u * w / max(1e-9, u + w)
        return (1 + m) / 2

    K, c, p = [[0.0, p0]], 0.0, p0
    for i, (kind, x, *v) in enumerate(parts):
        if kind == 'hold':
            c += x
        elif v[0] != 1.0:
            c, p = c + (x - p) / v[0], x
        else:
            u0, u1 = (mean(V[i - 1]) if i and V[i - 1] != 1.0 else 1.0), (mean(V[i + 1]) if i + 1 < len(V) and V[i + 1] != 1.0 else 1.0)
            if u0 < 1:
                c, p = c + soft, p + soft * u0
                K += [[c, p], [c + soft, p + soft]]                    # the second key keeps the bend out of the rest of the run
                c, p = K[-1]
            if u1 < 1:
                q = x - soft * u1
                c, p = c + (q - p), q
                K += [[c - soft, p - soft], [c, p]]
                c, p = c + soft, x
            else:
                c, p = c + (x - p), x
        K.append([c, p])
    return [[round(a, 4), round(b, 4)] for a, b in K]


def play_at(K, c):
    """the curve of the renderer (monotone cubic, vfx/time.ts playAt)"""
    n = len(K)
    if c <= K[0][0]:
        return K[0][1]
    if c >= K[-1][0]:
        return K[-1][1]
    d = [(K[i + 1][1] - K[i][1]) / max(1e-6, K[i + 1][0] - K[i][0]) for i in range(n - 1)]
    m = [d[0]] + [0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]) for i in range(1, n - 1)] + [d[-1]]
    i = next(j for j in range(n - 1) if c <= K[j + 1][0])
    h = K[i + 1][0] - K[i][0]
    u = (c - K[i][0]) / h
    return K[i][1] * (2 * u ** 3 - 3 * u * u + 1) + m[i] * h * (u ** 3 - 2 * u * u + u) + K[i + 1][1] * (3 * u * u - 2 * u ** 3) + m[i + 1] * h * (u ** 3 - u * u)


def clip_at(K, t):
    """first clip second at which the play has reached t"""
    a, b = K[0][0], K[-1][0]
    for _ in range(40):
        m = (a + b) / 2
        a, b = (m, b) if play_at(K, m) < t - 1e-6 else (a, m)
    return b


# ------------------------------------------------------------------------------------------------ camera
def way(keys, c):
    """value of [(clip second, value)] at c, eased between the keys"""
    if c <= keys[0][0]:
        return keys[0][1]
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if c <= b:
            return p + (q - p) * T.ease((c - a) / max(1e-6, b - a))
    return keys[-1][1]


def bowl(x, y):
    """metres behind the front wall of the stands (cam/rules.ts deckAt)"""
    hx, hy, r = 11.2, 19.4, 6.0
    qx, qy = abs(x) - (hx - r), abs(y - 14) - (hy - r)
    return (math.hypot(qx, qy) if qx > 0 and qy > 0 else max(qx, qy)) - r


def deck(x, y):
    """height of the lower stands under a point"""
    d = bowl(x, y)
    return 0.55 + max(0.0, d) * 0.5 if d > -0.35 else -9.0


#: the LED ring hangs 11.07 m behind the front wall, 6.8 to 7.7 m high, the upper deck begins over it (Arena.tsx bowl): a camera farther out sees the back of the ring and nothing else
LED_RING = 10.6


def follow(s, K, length, need, yaw, pitch, fov, look=0.5, calm=0.42, free=False):
    """one camera that stands on one side and follows who matters: for every frame the nearest place that keeps their whole bodies (and the ball, and the rim when asked) in the free part of the
    picture during the next and the last `look` seconds, then a mean over that time. need = [(clip second, {ids, rim, safe, extra})]: valid from this second on. If the way leaves
    the lower bowl (the back of the LED ring would hide the whole floor) the lens gets wider and the camera comes nearer; if it touches the stands it looks down one degree more.
    free = the hall has no bowl (practice court): nothing of that happens"""
    N = int(round(length * FPS)) + 1
    q = lambda c: next(n for t, n in reversed(need) if c >= t - 1e-6)
    pts = []
    for i in range(N):
        n, t = q(i / FPS), play_at(K, i / FPS)
        pts.append([list(p) for k in n['ids'] for p in s.body(k, t)] + ([list(s.ball(t))] if n.get('ball', True) else []) + (RIM if n.get('rim') else []) + [list(p) for p in n.get('extra', [])])
    w = int(look * FPS)
    g = np.array([math.exp(-0.5 * (j / (calm * FPS)) ** 2) for j in range(-int(3 * calm * FPS), int(3 * calm * FPS) + 1)])
    g /= g.sum()
    m = len(g) // 2
    sm = lambda x: np.array([(g[:, None] * x[np.clip(np.arange(i - m, i + m + 1), 0, N - 1)]).sum(0) for i in range(N)])
    down = wide = 0
    while down < 12 and wide < 24:
        ang, pos, D = [(way(yaw, i / FPS), way(pitch, i / FPS) - down, way(fov, i / FPS) + wide) for i in range(N)], [], []
        for i in range(N):
            y, p, v = ang[i]
            L = [k for j in range(max(0, i - w), min(N, i + w + 1), 3) for k in pts[j]]
            r = T.fit(L, y, p, v, q(i / FPS)['safe'], rest=q(i / FPS).get('rest', 0.2))
            pos.append(np.array(r['target']) - T.axes(y, p)[0] * r['dist'])
            D.append(r['dist'])
        # the angles get the same softness as the place: otherwise the lens turns before the camera has moved and whoever stands at the edge is lost
        P, E, ang = sm(np.array(pos)), sm(np.array(D)[:, None])[:, 0], sm(np.array(ang, float))
        if free:
            break
        if any(bowl(x, y) > LED_RING for x, y, z in P):
            wide += 1
        elif any(z < deck(x, y) + 1.5 for x, y, z in P):
            down += 1
        else:
            break
    print(f'camera: lens {wide} degrees wider, {down} degrees more from above than asked')
    keys = []
    for i in range(N):
        y, p, v = ang[i]
        f = T.axes(y, p)[0]
        keys.append({'at': round(i / FPS, 4), 'ease': 'linear', 'rig': {'type': 'orbit', 'target': [round(float(x), 4) for x in P[i] + f * E[i]], 'dist': round(float(E[i]), 4), 'pitch': round(p, 3), 'yaw': round(y, 3), 'fov': round(v, 3)}})
    return keys


# ------------------------------------------------------------------------------------------------ the film
class Film:
    def __init__(self, s, tier=None):
        self.s, self.tier = s, tier
        at, self.T = 0.0, {}
        for k, n in BEATS.items():
            self.T[k] = (round(at, 4), round(at + n * BEAT, 4))
            at += n * BEAT
        self.end, self.half = round(at, 4), WIPE['frames'] / 2 / FPS

    def spec(self, d, time, camera, role, why, essential, **more):
        n = self.s.name
        return {'anim': f'gev2/anim/{n}.anim.json', 'play': self.s.play, 'intel': self.s.intel, 'style': 'tacticalV21', 'look': 'tactical', 'fps': FPS, 'duration': round(d, 4), 'time': time, 'camera': camera,
                'cam': {'role': role, 'why': why, 'essential': essential, **({'allow': more.pop('allow')} if 'allow' in more else {})}, **more}

    def ball_ring(self, a, z, clip):
        """one ring under whoever has the ball between two play seconds; it goes out when the ball leaves and comes when it is caught"""
        out = []
        for b in self.s.play['ball']:
            if b['type'] != 'hold' or b['to'] <= a or b['from'] >= z:
                continue
            if out and out[-1]['args']['ids'] == [b['player']]:
                out[-1]['clip'][1] = round(clip(min(b['to'], z)) + 0.1, 3)
                continue
            out.append({'painter': 'playerRing', 'args': {'ids': [b['player']], 'state': 'handler'}, 'clip': [round(clip(max(b['from'], a)), 3), round(clip(min(b['to'], z)) + 0.1, 3)], 'in': 0.12, 'out': 0.16})
        return out

    # ---- A: the possession
    def whole(self):
        s, d = self.s, self.T['play'][1] + self.half
        p0 = round(s.make + 0.5 - self.T['play'][1], 3)               # the ball is through the net before the wipe comes
        K = [[0, p0], [round(d, 4), round(p0 + d, 4)]]                # 1.0x from the first to the last frame
        self.A = K
        c = lambda t: t - p0
        wide = [s.handler, s.guard, s.helper, s.open_man]
        net = (0.04, 0.08, 0.16, 0.14)
        top, low, go = (0.05, 0.05, 0.27, 0.09), (0.045, 0.045, 0.14, 0.10), (0.06, 0.09, 0.12, 0.14)
        need = [(0, {'ids': [s.handler, s.guard], 'safe': (0.1, 0.1, 0.38, 0.2)}), (OPEN, {'ids': wide, 'safe': top}), (1.6, {'ids': wide, 'safe': low}), (c(s.t_key - 0.35), {'ids': [s.handler, s.helper, s.open_man, s.rotator], 'rim': True, 'safe': go}),
                (c(s.t_key), {'ids': [s.open_man, s.shooter, s.rotator, s.late], 'safe': go, 'rest': REST['catch']}), (c(s.last['t1']), {'ids': [s.shooter, s.late], 'safe': (0.17, 0.09, 0.12, 0.14), 'rest': REST['shot']}), (c(s.release + 0.2), {'ids': [s.shooter], 'rim': True, 'safe': net, 'rest': REST['net'], 'extra': self.arc()})]
        turn, high = [(0, YAW['open']), (c(s.t1 - 0.25), YAW['open'] + 5), (c(s.first['t1'] + 0.1), YAW['shot']), (c(s.release), YAW['shot']), (c(s.make) + 0.2, YAW['net'])], [(0, PITCH['open']), (c(s.t1 - 0.25), PITCH['open']), (c(s.first['t1'] + 0.1), PITCH['shot']), (c(s.release), PITCH['shot']), (c(s.make), PITCH['net'])]
        cam = follow(s, K, d, need, turn, high, [(c(s.t1), LENS['open']), (c(s.first['t1']), LENS['shot'])], *SMOOTH[0])
        ess = [{'ids': wide, 't0': p0, 't1': s.t_key}, {'ids': [s.open_man, s.rotator, s.shooter, s.late], 't0': s.t_key, 't1': s.last['t1']}, {'ids': [s.shooter, s.late], 't0': s.last['t1'], 't1': s.make + 0.3}]
        return self.spec(d, K, cam, 'tactical', 'the whole possession once at real speed from the strong side: the camera goes with the ball to the weak side', ess, floor=self.ball_ring(p0, s.release, c), fx=self.trail((HOOK, d - 2 * self.half)))

    def wait(self, cam, K, d, o, c, size=0.6, most=0.2):
        """seconds until nobody stands before the figure of the distance d - o (at most 0.5): a number that cannot be read does not come"""
        s = self.s
        for k in range(11):
            r, t = cam[min(len(cam) - 1, int(round((c + 0.1 + k * 0.05) * FPS)))]['rig'], play_at(K, c + 0.1 + k * 0.05)
            x0, y0, x1, y1 = T.word(r, T.figure_at(r, s.ground(d, t), s.ground(o, t), size), size)
            if all(max(0, min(x1, b[2]) - max(x0, b[0])) * max(0, min(y1, b[3]) - max(y0, b[1])) < most * (x1 - x0) * (y1 - y0) for b in (T.bounds(r, s.body(i, t)) for i in s.J)):
                return k * 0.05
        return 0.5

    def spot(self, cam, K, d, o, clip, size=0.6, most=0.12):
        """the quiet place on the floor for the figure of the distance d - o during the whole clip: beside its rule and never farther from it than the painter allows, nobody before it, nothing
        under it, as near to the middle as possible (the camera then takes it into the picture). None when there is no such place: then the painter puts the figure into the rule"""
        s, best = self.s, (1e9, None)
        look = []
        for c in np.arange(clip[0] + 0.1, clip[1], 0.1):
            r, t = cam[min(len(cam) - 1, int(round(c * FPS)))]['rig'], play_at(K, c)
            look.append((r, s.ground(d, t), s.ground(o, t), [T.bounds(r, s.body(i, t)) for i in s.J]))
        a, b = look[0][1], look[0][2]
        L = float(np.linalg.norm(b - a))
        u = (b - a) / L
        n = np.array([-u[1], u[0]])
        for k in np.arange(0.3, 1.0, 0.05):
            for off in np.arange(-0.85, 0.86, 0.1):
                m, hide, cost = a + u * L * k + n * off, 0.0, abs(k - 0.5)
                for r, p, q, B in look:
                    dn, rt = T.edges(r)
                    v = (q - p) / np.linalg.norm(q - p)
                    w = np.array([-v[1], v[0]])
                    far = abs(float((m - p) @ w))
                    if far > 0.6 + size / 2 - 0.05:
                        cost = 1e9
                        break
                    cost += max(0.0, size * 1.06 * abs(float(w @ rt)) + size * 0.5 * abs(float(w @ dn)) + 0.04 - far)      # the rule does not run through the figure
                    x0, y0, x1, y1 = T.word(r, m, size)
                    hide = max([hide] + [max(0, min(x1, g[2]) - max(x0, g[0])) * max(0, min(y1, g[3]) - max(y0, g[1])) / ((x1 - x0) * (y1 - y0)) for g in B])
                if cost < 1e8 and hide <= most and cost < best[0]:
                    best = (cost, [round(float(x), 2) for x in m])
        return best[1]

    @staticmethod
    def trail(*clips):
        """the light behind a flying ball, only while less than two other graphics are on"""
        return [{'fx': 'trail', 'args': {}, 'clip': [round(a, 3), round(z, 3)]} for a, z in clips]

    def arc(self, n=9):
        s = self.s
        return [list(s.ball(t)) for t in np.linspace(s.release, s.make, n)]

    # ---- B: the same seconds, three stops, then the shot
    def why(self):
        s, d1 = self.s, self.T['why'][1] - self.T['why'][0] + self.half
        d = d1 + self.T['shot'][1] - self.T['shot'][0]
        stop = lambda t: [('run', round(t - INTO * SLOW, 4), 1.0), ('run', t, SLOW), ('hold', HOLD), ('run', round(t + OUT * SLOW, 4), SLOW)]
        got = round(s.last['t1'] + 0.06, 4)                             # he has it in his hands: on the beat, with the climax of the track
        parts = [*stop(s.t1), *stop(s.t2), *stop(s.t3), ('run', got, 1.0)]
        q0 = s.t1 - 1.0
        q0 -= d1 - clock(q0, parts)[-1][0]                              # the run-up at real speed takes what is left
        # the shot: slow only while the ball leaves the hand, so slow that the ball falls into the net on the beat
        r0, r1 = s.release - 0.22, s.release + 0.12
        q0 = round(q0, 4)

        def take(v):
            K = clock(q0, [*parts, ('run', round(r0, 4), 1.0), ('run', round(r1, 4), v), ('run', round(s.make, 4), 1.0)])
            return K, K[-1][0] - d1 - 5.5 * BEAT                        # seconds the net comes after its beat
        lo, hi = 0.1, 0.9
        for _ in range(40):
            v = (lo + hi) / 2
            lo, hi = (v, hi) if take(v)[1] > 0 else (lo, v)
        self.slow, K = hi, take(hi)[0]
        K.append([round(d, 4), round(s.make + d - K[-1][0], 4)])
        self.K = K
        c = lambda t: clip_at(K, t)
        #: middle of every stop in clip seconds
        S = self.stops = [round(c(t - 0.002) + HOLD / 2, 3) for t in (s.t1, s.t2, s.t3)]
        one, two = [s.handler, s.guard, s.helper, s.open_man], [s.handler, s.helper, s.open_man, s.rotator]
        three = [s.open_man, s.shooter, s.rotator, s.late]
        first, safe, near, low = (0.045, 0.045, 0.2, 0.115), (0.045, 0.045, 0.205, 0.10), (0.08, 0.1, 0.17, 0.20), (0.04, 0.08, 0.17, 0.14)
        end = c(s.release)
        need = [(0, {'ids': one[:3], 'safe': first}), (c(s.help['t0'] - 0.8) - 0.1, {'ids': one, 'safe': first}), (S[0] + 0.75, {'ids': [*two, s.guard], 'rim': True, 'safe': (0.015, 0.025, 0.187, 0.09)}), (S[1] + 0.85, {'ids': three, 'safe': (0.045, 0.075, 0.205, 0.10), 'rest': REST['catch']}),
                (S[2] + HOLD / 2 + 0.5, {'ids': [s.shooter, s.late], 'safe': near, 'rest': REST['shot']}), (end + 0.35, {'ids': [s.shooter], 'rim': True, 'safe': low, 'rest': REST['net'], 'extra': self.arc()})]
        turn, high = [(0, YAW['open']), (S[1], YAW['help']), (S[2], YAW['shot']), (end, YAW['shot']), (c(s.make), YAW['net'])], [(0, PITCH['open']), (S[1], PITCH['help']), (S[2], PITCH['shot']), (end, PITCH['shot']), (c(s.make), PITCH['net'])]
        shoot = lambda: follow(s, K, d, need, turn, high, [(S[0], LENS['open']), (S[1], LENS['shot'])], *SMOOTH[1])
        # the figure of the third stop has its own place on the free floor, one until the catch and one beside the shooter while he shoots: the camera keeps both in the picture
        cam, dn, rt, on = shoot(), *T.edges({'yaw': YAW['shot'], 'pitch': PITCH['shot']}), round(c(s.last['t1']), 3)
        late = [[round(S[2] - HOLD / 2 - INTO, 3), on], [round(on + 0.04, 3), round(end + 0.08, 3)]]
        spots = self.spots = [self.spot(cam, K, s.late, s.shooter, x) for x in late]
        for q in need:
            k = 0 if S[1] + 0.8 < q[0] < S[2] else 1 if S[2] < q[0] < end else None
            if k is not None and spots[k]:
                q[1]['extra'] = [[*(np.array(spots[k]) + rt * 0.66 * x + dn * 0.33 * y), 0] for x in (-1, 1) for y in (-1, 1)]
        cam = shoot()
        a, h, r = [(round(x - HOLD / 2 - INTO, 3), round(x + HOLD / 2 + OUT, 3)) for x in S]
        floor = [{'painter': 'advantagePulse', 'args': {'a': s.handler, 'd': s.guard}, 'clip': [a[0], a[1]], 'in': 0.1, 'out': 0.24},
                 {'painter': 'helpCommit', 'args': {'d': s.helper, 'man': s.open_man, 't0': round(s.help['t0'], 3), 't1': round(s.t2, 3), 'number': True}, 'clip': [round(h[0] + self.wait(cam, K, s.helper, s.open_man, h[0]), 3), h[1]], 'in': 0.1, 'out': 0.24},
                 *({'painter': 'chase', 'args': {'d': s.late, 'o': s.shooter, 'from': round(s.chasers[-1]['t0'] - 0.5, 3), 'size': 0.6, **({'at': p} if p else {}), **({'open': 'still'} if k else {})}, 'clip': x, 'in': 0.02 if k else 0.1, 'out': 0.2 if k else 0.02}
                   for k, (x, p) in enumerate(zip(late, spots)))]
        ring = self.ball_ring(q0, play_at(K, a[0] - 0.12), c)
        calm = [{'clip': [round(x - 0.35, 3), round(y + 0.35, 3)], 'players': who, 'k': 0.7, 'in': 0.5, 'out': 0.5} for (x, y), who in ((a, [s.handler, s.guard]), (h, [s.handler, s.helper, s.open_man]), (r, [s.late, s.shooter, s.open_man]))]
        ess = [{'ids': one, 't0': s.help['t0'] - 0.8, 't1': s.t1 + 0.1}, {'ids': two, 't0': s.t1 + 0.1, 't1': s.t_key}, {'ids': three, 't0': s.t_key, 't1': got}, {'ids': [s.shooter, s.late], 't0': got, 't1': s.release + 0.2}, {'ids': [s.shooter], 't0': s.release + 0.2, 't1': s.make}]
        self.life = [(a[0] - 0.42, a[1] + 0.5), (h[0] - 0.3, h[1] + 0.12), (r[0] - 0.7, r[1] + 0.2)]
        return self.spec(d, K, cam, 'tactical', 'the same seconds again in one take, time stops three times: who is beaten, who helps and whom he leaves, how far the last man has to run; then the shot', ess, floor=[*ring, *floor], calm=calm, fx=self.trail((h[1] + 0.12, r[0] - 0.05), (self.life[2][1] + 0.05, d)))

    def words(self):
        s, b = self.s, self.T['why'][0] - self.half
        n = lambda i: f'#{NUM[i]}'
        m1, m2, m3 = s.off(s.t1)[0], s.gap(s.helper, s.open_man, s.t2), s.gap(s.late, s.shooter, s.t3)
        self.metres = {'advantage': round(m1, 2), 'help': round(m2, 2), 'rotation': round(m3, 2), 'release': round(s.gap(s.late, s.shooter, s.release), 2)}
        # titles are capitals, a unit never is (1.0 M): the word is written out
        length = '1 metre' if round(m1, 1) == 1 else f'{m1:.1f} metres'
        # the sentence is the big line (74 px), the word of the coach the small one (37 px): seen on the real frames, the other way round nobody reads who leaves whom
        L = [('1', f'{n(s.guard)} beaten by {length}', 'Advantage'), ('2', f'{n(s.helper)} leaves {n(s.open_man)}', 'Help'), ('3', f'{n(s.late)} is late to {n(s.shooter)}', 'Rotation')]
        out = [{'type': 'hook', 't0': -0.75, 't1': HOOK, 'args': {'kicker': 'Drive & kick', 'lines': ['Who is open?'], 'size': T.title(['Who is open?'], 0.845, 176), 'scrim': 0.7}},
               {'type': 'replay', 't0': round(b + 0.03, 3), 't1': round(b + self.life[0][0] - 0.03, 3), 'args': {'text': 'Replay'}}]
        out += [{'type': 'chapter', 't0': round(b + x, 3), 't1': round(b + y, 3), 'args': {'n': k, 'title': t, 'sub': u, 'scrim': 0.75}} for (x, y), (k, t, u) in zip(self.life, L)]
        rel = b + clip_at(self.K, s.release)
        # the answer stands where the question stood
        rule = ['Two passes beat one help.']
        out += [{'type': 'hook', 't0': round(rel + 0.3, 3), 't1': round(self.T['card'][0] - 0.2, 3), 'args': {'lines': rule, 'size': T.title(rule, 0.845, 176), 'scrim': 0.7}},
                {'type': 'closing', 't0': round(self.T['card'][0] - 0.24, 3), 'args': {'pace': 1.9, 'cover': 0.42}}]
        return out

    def music(self):
        out, at = [], 0.0
        for i, (a, z) in enumerate(SCORE['parts']):
            n = (z - a) * BEAT
            last = i == len(SCORE['parts']) - 1
            out.append({'src': SCORE['src'], 'from': round(a * BEAT, 4), 'at': round(at, 4), **({} if last else {'dur': round(n + 0.02, 4)}), 'gainDb': 0, 'fadeIn': 0.03 if i == 0 else 0.02, 'fadeOut': 0.5 if last else 0.02})
            at += n
        return out

    def edit(self):
        s = self.s
        shots = [self.whole(), self.why()]
        dc = self.T['card'][1] - self.T['card'][0]
        card = {'anim': shots[0]['anim'], 'play': s.play, 'style': 'tacticalV21', 'fps': FPS, 'duration': round(dc, 4), 'time': [[0, s.make], [dc, s.make + 0.01]], 'camera': shots[1]['camera'][-1:], 'cam': {'role': 'aerial'}, 'still': 'navy'}
        card['camera'] = [{**card['camera'][0], 'at': 0}]
        e = {'format': 'reel', 'fps': FPS, 'id': f'{s.name}-tactical-pro-v21', **({'tier': self.tier} if self.tier else {}), 'shots': [*shots, card], 'cuts': [{'after': 0, **WIPE}], 'layers': self.words(), 'audio': self.music()}
        return e

    def pace(self):
        """share of the pictures of the game at real speed, share of the whole film that stands still, longest stop"""
        real = still = game = 0
        for K, d in ((self.A, self.T['play'][1]), (self.K, self.T['shot'][1] - self.T['why'][0])):
            for i in range(int(round(d * FPS))):
                v = (play_at(K, (i + 1) / FPS) - play_at(K, i / FPS)) * FPS
                game, real, still = game + 1, real + (v > 0.9), still + (v < 0.02)
        return {'real': round(real / game, 3), 'still': round(still / FPS / self.end, 3)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('play', nargs='?', default='gev2-rotation-b')
    ap.add_argument('--out', default='/tmp/gev2/w5/tac3/edit.json')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/w5/anim'), help='folder with <play>.anim.json (read only)')
    ap.add_argument('--tier', choices=['DEVELOPMENT', 'PRODUCTION', 'CINEMATIC_GL'], help='default: the preset of the exporter decides')
    a = ap.parse_args()
    s = Story(a.play, a.anim)
    f = Film(s, a.tier)
    e = f.edit()
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, 'w') as h:
        json.dump(e, h)
    print(f'{a.out}: {f.end:.2f} s; {s.handler} beats {s.guard}, {s.helper} leaves {s.open_man}, {s.rotator} rotates, {s.late} is late to {s.shooter}; stops at play {s.t1}, {s.t2}, {s.t3}; metres {f.metres}; {f.pace()}; release at {f.slow:.2f}x')


if __name__ == '__main__':
    main()
