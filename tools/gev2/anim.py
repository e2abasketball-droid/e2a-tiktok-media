"""E2A Graphics Engine V2: reader / writer and forward kinematics for the common baked animation format `e2a.anim/v1`.

The format (docs/graphics-engine-v2/CONTRACTS.md) decouples body motion (any engine, offline) from rendering (three.js,
Blender) and from measuring (QC): everything downstream reads the same file. numpy only.

    from anim import Anim, Rig
    A = Anim.load('x.anim.json')
    J = A.joints('O5')            # dict name -> (n, 3) play-space positions (pelvis, chest, head, shL, elL, wrL, palmL, hipL, knL, anL, heelL, toeL...)
    A.players['O5'].q             # (n, 27, 4) world rotations, play space, xyzw
    A.players['O5'].hands         # None or {'grip.L': (n,), 'open.L', 'flick.L', 'fist.L', 'grip.R', ...} weights 0..1 (CONTRACTS.md 1b)
    A.ball.pos, A.ball.holder(f)  # ball centre, holder id at frame f

Play space: metres, x across, y from the baseline to half court, z up, hoop at (0, 1.575, 3.05).
"""
import base64
import json
import os

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
RIGS = {
    'e2a-off-v32': 'template/src/t3d/realism-v3-2/rigs/e2a-off-v32.rig.json',
    'e2a-def-v32': 'template/src/t3d/realism-v3-2/rigs/e2a-def-v32.rig.json',
}
BONES = ['hips', 'spine', 'chest', 'neck', 'head'] + [f'{b}.{s}' for s in 'LR' for b in ('clavicle', 'upperarm', 'forearm', 'hand', 'thigh', 'shin', 'foot', 'toe')] \
    + [f'{b}.{s}' for s in 'LR' for b in ('fingers1', 'fingers2', 'thumb')]


def qmul(a, b):
    ax, ay, az, aw = np.moveaxis(np.asarray(a, float), -1, 0)
    bx, by, bz, bw = np.moveaxis(np.asarray(b, float), -1, 0)
    return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)


def qconj(q):
    q = np.asarray(q, float)
    return q * np.array([-1, -1, -1, 1.0])


def qrot(q, v):
    q = np.asarray(q, float)
    v = np.asarray(v, float)
    u, w = q[..., :3], q[..., 3:4]
    t = 2 * np.cross(u, v)
    return v + w * t + np.cross(u, t)


def qnorm(q):
    return q / np.linalg.norm(q, axis=-1, keepdims=True)


class Rig:
    """rest skeleton: bones (name, parent, head, tail, R = rest world rotation xyzw), restJoints, H = 2.10 m"""
    _cache = {}

    def __init__(self, path):
        d = json.load(open(path))
        self.raw = d
        self.bones = d['bones']
        self.names = [b['name'] for b in self.bones]
        self.index = {n: i for i, n in enumerate(self.names)}
        self.parent = [self.index[b['parent']] if b['parent'] else -1 for b in self.bones]
        self.head = np.array([b['head'] for b in self.bones], float)
        self.tail = np.array([b['tail'] for b in self.bones], float)
        self.R = np.array([b['R'] for b in self.bones], float)
        self.restJoints = {k: np.array(v, float) for k, v in d['restJoints'].items()}
        # head of every bone in its parent's rest frame
        self.local = np.array([qrot(qconj(self.R[p]), self.head[i] - self.head[p]) if p >= 0 else np.zeros(3) for i, p in enumerate(self.parent)])
        self.fingers = d.get('fingers')
        self.order = sorted(range(len(self.names)), key=self._depth)

    def _depth(self, i):
        d = 0
        while self.parent[i] >= 0:
            i, d = self.parent[i], d + 1
        return d

    @classmethod
    def get(cls, name):
        if name not in cls._cache:
            p = RIGS.get(name)
            cls._cache[name] = cls(os.path.join(ROOT, p) if p else name)
        return cls._cache[name]

    def fk(self, q, hips, sc):
        """world position of every bone head: q (n, B, 4) world rotations, hips (n, 3), sc scale -> (n, B, 3)"""
        n = len(q)
        P = np.zeros((n, len(self.names), 3))
        for i in self.order:
            p = self.parent[i]
            P[:, i] = hips if p < 0 else P[:, p] + qrot(q[:, p], np.broadcast_to(self.local[i] * sc, (n, 3)))
        return P

    def point(self, q, heads, sc, bone, rest):
        """a rest-space point rigidly attached to a bone (heel, ball of the foot, palm...)"""
        i = self.index[bone]
        loc = qrot(qconj(self.R[i]), np.asarray(rest, float) - self.head[i]) * sc
        return heads[:, i] + qrot(q[:, i], np.broadcast_to(loc, (len(q), 3)))


def _dec(s, dt, shape):
    return np.frombuffer(base64.b64decode(s), dt).reshape(shape)


def _enc(a, dt):
    return base64.b64encode(np.ascontiguousarray(np.asarray(a, dt)).tobytes()).decode()


HAND_KINDS = ('grip', 'open', 'flick', 'fist')
HAND_NAMES = [f'{k}.{s}' for s in 'LR' for k in HAND_KINDS]


class PlayerAnim:
    def __init__(self, team, rig, sc, q, hips, feet=None, cloth=None, morph=None, morph_names=None, source='', tags=None, hands=None):
        self.team, self.rig, self.sc, self.source = team, rig, float(sc), source
        self.q, self.hips = q, hips
        n = len(q)
        self.feet = feet if feet is not None else np.zeros((n, 2, 4))  # anchor xyz + support 0..1 per foot (L, R)
        self.cloth = cloth if cloth is not None else np.zeros((n, 2, 6))
        self.morph_names = list(morph_names or [])
        self.morph = morph if morph is not None else np.zeros((len(self.morph_names), n))
        self.hands = hands  # optional hand shapes: name -> (n,) weights 0..1
        self.tags = tags  # optional RLE [[frame, "run"], ...]: locomotion state for QC / debugging


class BallAnim:
    def __init__(self, pos, holder, flight, state=None, spin=None):
        self.pos, self.holder_rle, self.flight_rle = pos, holder, flight
        self.state_rle = state  # optional RLE of the possession state machine (tools/gev2/ball)
        self.spin = spin        # optional (n, 4) ball orientation xyzw

    @staticmethod
    def _at(rle, f):
        v = None
        for i, x in rle:
            if i > f:
                break
            v = x
        return v

    def holder(self, f):
        return self._at(self.holder_rle, f)

    def flight(self, f):
        return self._at(self.flight_rle, f)

    def state(self, f):
        return self._at(self.state_rle, f) if self.state_rle else None


def rle(seq):
    out = []
    for i, v in enumerate(seq):
        if not out or out[-1][1] != v:
            out.append([i, v])
    return out


class Anim:
    def __init__(self, play, fps, duration, players, ball, engine='', bones=None, extra=None):
        self.play, self.fps, self.duration, self.players, self.ball, self.engine = play, fps, duration, players, ball, engine
        self.bones = bones or BONES
        self.extra = extra or {}
        self.n = len(ball.pos)

    @classmethod
    def load(cls, path):
        d = json.load(open(path))
        assert d['schema'] == 'e2a.anim/v1', d.get('schema')
        n, B = d['n'], len(d['bones'])
        P = {}
        for k, p in d['players'].items():
            mn = p.get('morphNames') or []
            P[k] = PlayerAnim(p['team'], p['rig'], p['sc'], qnorm(_dec(p['q'], '<i2', (n, B, 4)).astype(float) / 32767), _dec(p['hips'], '<f4', (n, 3)).astype(float),
                              _dec(p['feet'], '<f4', (n, 2, 4)).astype(float) if p.get('feet') else None,
                              _dec(p['cloth'], '<f4', (n, 2, 6)).astype(float) if p.get('cloth') else None,
                              _dec(p['morph'], '<f4', (len(mn), n)).astype(float) if mn else None, mn, p.get('source', ''), p.get('tags'),
                              {k: _dec(v, 'u1', (n,)).astype(float) / 255 for k, v in p['hands'].items()} if p.get('hands') else None)
        b = d['ball']
        ball = BallAnim(_dec(b['pos'], '<f4', (n, 3)).astype(float), b['holder'], b['flight'], b.get('state'), _dec(b['spin'], '<f4', (n, 4)).astype(float) if b.get('spin') else None)
        return cls(d['play'], d['fps'], d['duration'], P, ball, d.get('engine', ''), d['bones'], d.get('extra'))

    def save(self, path):
        P = {}
        for k, p in self.players.items():
            q = qnorm(p.q)
            # hemisphere continuity keeps int16 slerp safe between neighbours
            for f in range(1, len(q)):
                s = np.sign((q[f] * q[f - 1]).sum(-1, keepdims=True))
                q[f] *= np.where(s == 0, 1, s)
            P[k] = {'team': p.team, 'rig': p.rig, 'sc': p.sc, 'source': p.source, 'q': _enc(np.round(q * 32767), '<i2'), 'hips': _enc(p.hips, '<f4'), 'feet': _enc(p.feet, '<f4'),
                    'morphNames': p.morph_names, 'morph': _enc(p.morph, '<f4'), 'cloth': _enc(p.cloth, '<f4'), **({'tags': p.tags} if p.tags else {}),
                    **({'hands': {h: _enc(np.round(np.clip(w, 0, 1) * 255), 'u1') for h, w in p.hands.items()}} if p.hands else {})}
        b = {'pos': _enc(self.ball.pos, '<f4'), 'holder': self.ball.holder_rle, 'flight': self.ball.flight_rle}
        if self.ball.state_rle:
            b['state'] = self.ball.state_rle
        if self.ball.spin is not None:
            b['spin'] = _enc(self.ball.spin, '<f4')
        json.dump({'schema': 'e2a.anim/v1', 'engine': self.engine, 'play': self.play, 'fps': self.fps, 'n': self.n, 'duration': self.duration, 'bones': self.bones,
                   'players': P, 'ball': b, **({'extra': self.extra} if self.extra else {})}, open(path, 'w'))

    def heads(self, pid):
        p = self.players[pid]
        return Rig.get(p.rig).fk(p.q, p.hips, p.sc)

    def joints(self, pid):
        p = self.players[pid]
        r = Rig.get(p.rig)
        H = r.fk(p.q, p.hips, p.sc)
        I = r.index
        J = {'pelvis': H[:, I['hips']], 'chest': H[:, I['chest']], 'neck': H[:, I['neck']], 'head': H[:, I['head']]}
        for s in 'LR':
            for k, b in (('sh', 'upperarm'), ('el', 'forearm'), ('wr', 'hand'), ('hip', 'thigh'), ('kn', 'shin'), ('an', 'foot'), ('toejoint', 'toe')):
                J[k + s] = H[:, I[f'{b}.{s}']]
            J['heel' + s] = r.point(p.q, H, p.sc, f'foot.{s}', r.restJoints[f'heel{s}'])
            J['toe' + s] = r.point(p.q, H, p.sc, f'foot.{s}', r.restJoints[f'ball{s}'])
            J['palm' + s] = r.point(p.q, H, p.sc, f'hand.{s}', r.restJoints[f'hand{s}'])
        return J


if __name__ == '__main__':
    import sys
    A = Anim.load(sys.argv[1])
    print(A.play, A.engine, 'fps', A.fps, 'frames', A.n, 'players', list(A.players))
    for k in A.players:
        J = A.joints(k)
        print(k, 'sc %.3f' % A.players[k].sc, 'head z %.2f' % J['head'][:, 2].mean(), 'min toe z %.3f' % min(J['toeL'][:, 2].min(), J['toeR'][:, 2].min()))
