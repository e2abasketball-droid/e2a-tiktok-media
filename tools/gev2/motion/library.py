"""Motion library: retargeted, cleaned, tagged basketball mocap -> one compact npz (template/public/gev2/motion/library.npz), and the
in-memory version with left-right mirrored copies and matching features.

    python3 tools/gev2/motion/library.py build <cmu-mocap/data dir>     (offline, raw BVH never enters the repository)
"""
import glob
import os
import sys

import numpy as np

from mx import axang, between, gauss, qconj, qmul, qnorm, qrot, qz, rotvec, segdist, slerp, smooth01, unit, wrap, yaw_of
from anim import BONES, ROOT, Rig
from retarget import FPS, IX, RIG, SWAP, joints, retarget

PATH = os.path.join(ROOT, 'template', 'public', 'gev2', 'motion', 'library.npz')
MOCAP = BONES[:21]  # the finger bones are not captured
# tag bits
FREE, BALL, HOLD, DEF, SHOOT, LAYUP, JUMP, IDLE, HANDR, HANDL, GAME = [1 << i for i in range(11)]
TAGN = {'free': FREE, 'ball': BALL, 'hold': HOLD, 'def': DEF, 'shoot': SHOOT, 'layup': LAYUP, 'jump': JUMP, 'idle': IDLE}

# clip -> list of (from, to, tags) in 60 fps frames (None = to the end). GAME = recorded as basketball (preferred when equal)
CLIPS = {
    '102_01': [(0, 36, 'hold'), (36, None, 'ball')], '102_02': [(0, None, 'ball')], '102_03': [(0, None, 'ball')], '102_04': [(0, None, 'ball')],
    '102_05': [(0, None, 'ball')], '102_06': [(0, None, 'ball')], '102_07': [(0, None, 'ball')], '102_08': [(0, None, 'ball')], '102_10': [(0, None, 'free')],
    '102_11': [(0, None, 'ball')], '102_12': [(0, None, 'ball')], '102_13': [(0, None, 'ball')], '102_14': [(0, None, 'ball')], '102_15': [(0, None, 'ball')],
    '102_16': [(0, None, 'ball')], '102_17': [(0, None, 'ball')], '102_18': [(0, 34, 'hold'), (34, None, 'ball')], '102_19': [(0, 34, 'hold'), (34, None, 'ball')],
    '102_20': [(0, 205, 'hold'), (205, None, 'ball')], '102_21': [(0, 175, 'hold'), (175, None, 'ball')],
    '102_22': [(0, 45, 'idle free'), (45, None, 'def')], '102_23': [(0, 40, 'idle free'), (40, None, 'def')], '102_24': [(0, 18, 'idle free'), (18, None, 'def')],
    '102_25': [(0, 26, 'idle free'), (26, None, 'def')], '102_26': [(4, None, 'def')], '102_27': [(4, None, 'def')], '102_28': [(4, 338, 'def')],
    '102_29': [(0, None, 'hold')], '102_30': [(0, 20, 'hold'), (20, None, 'ball')], '102_31': [(0, None, 'ball')], '102_32': [(0, 38, 'hold'), (38, None, 'ball')],
    '102_33': [(0, 40, 'hold'), (40, None, 'ball')],
    '06_01': [(0, None, 'free')], '06_14': [(0, 75, 'ball'), (75, None, 'shoot')], '06_15': [(0, 90, 'ball'), (90, None, 'shoot')],
    '124_03': [(0, None, 'shoot')], '124_04': [(0, None, 'shoot')], '124_05': [(0, None, 'shoot')], '124_06': [(0, None, 'layup')],
    '09_12': [(0, None, 'free')], '141_01': [(0, None, 'free')], '141_02': [(0, None, 'free')], '141_03': [(0, None, 'free')], '141_19': [(0, None, 'free')], '141_20': [(0, 345, 'idle free')],
}
for i in range(2, 14):
    CLIPS.setdefault('06_%02d' % i, [(0, None, 'ball')])
for i in (1, 2, 3, 4, 5, 6, 7, 8, 9, 11):
    CLIPS['09_%02d' % i] = [(0, None, 'free')]
for i in [8] + list(range(11, 59)):
    CLIPS['16_%02d' % i] = [(0, None, 'free')]
for i in range(3, 23):
    CLIPS['127_%02d' % i] = [(0, None, 'free')]
for i in (2, 3, 5, 6, 7, 8):
    CLIPS['128_%02d' % i] = [(0, None, 'free')]
for i in (4, 6, 8, 9, 10, 19, 22, 27, 37, 48, 53, 54, 55, 56, 57):
    CLIPS['104_%02d' % i] = [(0, None, 'free')]


def contacts(J, dt=1 / FPS):
    """per foot heel / ball-of-foot contact: low and slow, small gaps closed, short blips removed -> bool (n, 2, 2) [foot][heel, toe]"""
    n = len(J['toeL'])
    out = np.zeros((n, 2, 2), bool)
    for i, s in enumerate('LR'):
        for k, name in enumerate(('heel', 'toe')):
            p = J[name + s]
            v = np.linalg.norm(np.gradient(p, axis=0), axis=1) / dt if n > 2 else np.zeros(n)
            v = gauss(v[:, None], 0.8)[:, 0]
            hi = (p[:, 2] < 0.075) & (v < 0.95)
            lo = (p[:, 2] < 0.055) & (v < 0.55)
            # hysteresis: keep 'hi' runs that contain a 'lo' frame
            c = np.zeros(n, bool)
            j = 0
            while j < n:
                if hi[j]:
                    e = j
                    while e < n and hi[e]:
                        e += 1
                    if lo[j:e].any():
                        c[j:e] = True
                    j = e
                else:
                    j += 1
            out[:, i, k] = close_runs(c, 3, 3)
    return out


def close_runs(c, gap, short):
    c = np.array(c, bool)
    n = len(c)
    for val, lim in ((False, gap), (True, short)):
        j = 0
        while j < n:
            e = j
            while e < n and c[e] == c[j]:
                e += 1
            if c[j] == val and e - j <= lim and j > 0 and e < n:
                c[j:e] = not val
            j = e
    return c


def lateral(q):
    """lateral axis (+x of the body part) of a rotation change"""
    return qrot(q, np.broadcast_to([1.0, 0, 0], q.shape[:-1] + (3,)))


def foot_offsets(raw):
    """per subject and foot: sole pitch of flat, still feet (degrees of retarget bias)"""
    out = {}
    for sub in sorted({c.split('_')[0] for c in raw}):
        for i, s in enumerate('LR'):
            v = []
            for c, m in raw.items():
                if c.split('_')[0] != sub:
                    continue
                J = m['J']
                h, t = J['heel' + s], J['toe' + s]
                sp = np.maximum(np.linalg.norm(np.gradient(h, axis=0), axis=1), np.linalg.norm(np.gradient(t, axis=0), axis=1)) * FPS
                ok = (sp < 0.25) & (h[:, 2] < 0.14) & (t[:, 2] < 0.14)
                L = np.linalg.norm(h - t, axis=1)
                v += list(np.arcsin(np.clip((t[ok, 2] - h[ok, 2]) / L[ok], -1, 1)))
            out[(sub, s)] = float(np.median(v)) if len(v) > 20 else np.radians(-4.0)
    return out


def repair(q, thr=26.0, gap=14):
    """capture glitches: a joint that turns more than `thr` degrees in one 60 fps frame (Euler flips of the foot in the sprints, of the hand and
    forearm in some dribbles) is rebuilt: the forearm as a pure elbow hinge, the others by interpolation in the parent's frame"""
    par, n = RIG.parent, len(q)
    q = q.copy()
    ang = lambda a: np.degrees(np.linalg.norm(rotvec(qmul(a[1:], qconj(a[:-1]))), axis=-1))
    fixed = 0
    for s in 'LR':
        u, f, h = IX['upperarm.' + s], IX['forearm.' + s], IX['hand.' + s]
        if (ang(qmul(qconj(q[:, u]), q[:, f])) > thr).any():
            d0 = np.broadcast_to(unit(RIG.head[RIG.index['hand.' + s]] - RIG.head[RIG.index['forearm.' + s]]), (n, 3))
            q[:, f] = qmul(between(qrot(q[:, u], d0), qrot(q[:, f], d0)), q[:, u])
    loc = np.stack([q[:, i] if par[i] < 0 else qmul(qconj(q[:, par[i]]), q[:, i]) for i in range(q.shape[1])], 1)
    for b in ('thigh', 'shin', 'foot', 'toe', 'upperarm', 'hand'):
        for s in 'LR':
            i = IX[f'{b}.{s}']
            k = np.where(ang(loc[:, i]) > thr)[0]
            if not len(k):
                continue
            for g in np.split(k, np.where(np.diff(k) > gap)[0] + 1):
                lo, hi = g[0] - 2, g[-1] + 3
                fixed += hi - lo
                if g[0] < 12:                    # the clip starts in the flipped state
                    loc[:min(hi, n - 1), i] = loc[min(hi, n - 1), i]
                elif g[-1] > n - 14:
                    loc[lo:, i] = loc[lo, i]
                else:
                    m = np.arange(lo, hi + 1)
                    w = smooth01((m - lo) / (hi - lo))
                    loc[m, i] = slerp(np.broadcast_to(loc[lo, i], (len(m), 4)), np.broadcast_to(loc[hi, i], (len(m), 4)), w)
    for i in RIG.order:
        q[:, i] = loc[:, i] if par[i] < 0 else qmul(q[:, par[i]], loc[:, i])
    # a knee behind the hip-ankle line (one capture subject hyper-extends up to 19 degrees): the mirrored solution of the same leg, same hip and ankle
    for s in 'LR':
        t, k, f = (IX[f'{b}.{s}'] for b in ('thigh', 'shin', 'foot'))
        B = qrot(q[:, t], np.broadcast_to(RIG.head[k] - RIG.head[t], (n, 3)))
        S_ = qrot(q[:, k], np.broadcast_to(RIG.head[f] - RIG.head[k], (n, 3)))
        ln = unit(B + S_)
        fw = unit(np.cross(ln, qrot(q[:, t], np.broadcast_to([1.0, 0, 0], (n, 3)))))
        c = np.minimum((B * fw).sum(-1, keepdims=True), 0)
        B2 = B - 2 * c * fw
        q[:, t] = qmul(between(B, B2), q[:, t])
        q[:, k] = qmul(between(S_, B + S_ - B2), q[:, k])
        fixed += int((c < -0.02).sum())
    return q, fixed


def build(data_dir, out=PATH, verbose=True):
    raw, fixes = {}, 0
    for c in CLIPS:
        f = os.path.join(data_dir, '%03d' % int(c.split('_')[0]), c + '.bvh')
        if not os.path.exists(f):
            print('missing', c); continue
        m = retarget(f)
        m['q'], nf = repair(m['q'])
        fixes += nf
        J = joints(m['q'], m['hips'])
        z = np.min([J['heelL'][:, 2], J['heelR'][:, 2], J['toeL'][:, 2], J['toeR'][:, 2]], 0)
        m['hips'] = m['hips'] - [0, 0, np.percentile(z, 8)]
        m['J'] = joints(m['q'], m['hips'])
        raw[c] = m
    off = foot_offsets(raw)
    names, start, Q, Hp, T, Cn = [], [0], [], [], [], []
    for c, m in raw.items():
        q = m['q'].copy()
        for s in 'LR':
            a = off[(c.split('_')[0], s)]
            for b in ('foot', 'toe'):
                k = IX[f'{b}.{s}']
                # rotate the sole back to level: positive about the lateral axis lowers the toes (faces -y): use -a
                q[:, k] = qmul(axang(lateral(q[:, k]), np.full(len(q), a)), q[:, k])
        # smooth capture noise lightly
        hips = gauss(m['hips'], 0.8)
        J = joints(q, hips)
        zf = np.min([J['heelL'][:, 2], J['heelR'][:, 2], J['toeL'][:, 2], J['toeR'][:, 2]], 0)
        # running clips never have flat still feet: floor = mean of the local minima of the lowest point
        hips = hips - [0, 0, np.percentile(zf, 12)]
        J = joints(q, hips)
        n = len(q)
        tag = np.zeros(n, int)
        for a, b, names_ in CLIPS[c]:
            for t in names_.split():
                tag[a:b] |= TAGN[t]
        if c.split('_')[0] in ('102', '06', '124'):
            tag |= GAME
        ok = tag & ~GAME != 0
        a0, a1 = np.argmax(ok), n - np.argmax(ok[::-1])
        # dribbling hand: the wrist that travels lower and more, in front, over +-0.45 s
        if (tag & BALL).any():
            for s, bit in (('R', HANDR), ('L', HANDL)):
                pass
            rel = {}
            for s in 'LR':
                w = J['wr' + s][:, 2] - J['pelvis'][:, 2]
                e = np.linalg.norm(J['wr' + s] - J['sh' + s], axis=1)
                r = 27
                P = lambda x, f: np.array([f(x[max(0, i - r):i + r + 1]) for i in range(n)])
                rel[s] = (P(w, np.max) - P(w, np.min)) - 1.2 * P(w, np.min) + 0.8 * P(e, np.max)
            dR = gauss((rel['R'] - rel['L'])[:, None], 8)[:, 0]
            tag |= np.where(tag & BALL, np.where(dR > 0, HANDR, HANDL), 0)
        names.append(c); start.append(start[-1] + (a1 - a0)); Q.append(q[a0:a1]); Hp.append(hips[a0:a1] - [*hips[a0, :2], 0]); T.append(tag[a0:a1]); Cn.append(contacts(J)[a0:a1])
    Q, Hp, T, Cn = np.concatenate(Q), np.concatenate(Hp), np.concatenate(T), np.concatenate(Cn)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    np.savez_compressed(out, names=np.array(names), start=np.array(start), q=np.round(qnorm(Q[:, :21]) * 32767).astype(np.int16), hips=Hp.astype(np.float32), tag=T.astype(np.int16),
                        contact=np.packbits(Cn.reshape(len(Cn), 4), axis=1).astype(np.uint8), fps=FPS)
    if verbose:
        print('repaired joint-frames', fixes)
        print('library:', len(names), 'clips', len(Q), 'frames', '%.1f min' % (len(Q) / FPS / 60), '%.2f MB' % (os.path.getsize(out) / 1e6))
        for k, v in off.items():
            print('  foot pitch offset', k, '%.1f deg' % np.degrees(v))
    return out


HOR = (-15, 9, 18, 30, 48)  # feature horizons in 60 fps frames


class Lib:
    """in-memory database (original + mirrored) with features for matching"""

    def __init__(self, path=PATH, mirror=True):
        z = np.load(path)
        self.fps = int(z['fps'])
        n0 = len(z['q'])
        q = np.zeros((n0, len(BONES), 4)); q[..., 3] = 1
        q[:, :21] = qnorm(z['q'].astype(float) / 32767)
        self._fingers(q)
        hips = z['hips'].astype(float)
        tag = z['tag'].astype(int)
        con = np.unpackbits(z['contact'], axis=1)[:, :4].reshape(-1, 2, 2).astype(bool)
        start = z['start']
        names = [str(x) for x in z['names']]
        if mirror:
            qm = (q * np.array([1.0, -1.0, -1.0, 1.0]))[:, SWAP]
            hm = hips * [-1.0, 1, 1]
            tm = tag & ~(HANDL | HANDR)
            tm |= np.where(tag & HANDL, HANDR, 0) | np.where(tag & HANDR, HANDL, 0)
            q = np.concatenate([q, qm]); hips = np.concatenate([hips, hm]); tag = np.concatenate([tag, tm]); con = np.concatenate([con, con[:, ::-1]])
            start = np.concatenate([start, start[1:] + n0]); names = names + [x + 'm' for x in names]
        self.q, self.hips, self.tag, self.contact, self.start, self.names = q, hips, tag, con, np.asarray(start), names
        self.n = len(q)
        self.clip = np.zeros(self.n, int)
        for i in range(len(names)):
            self.clip[self.start[i]:self.start[i + 1]] = i
        self.first, self.last = self.start[self.clip], self.start[self.clip + 1] - 1
        self._features()

    @staticmethod
    def _fingers(q):
        """relaxed natural curl (not captured by CMU)"""
        for s in 'LR':
            fg = RIG.fingers[s]
            ax, ta = np.array(fg['axis']), np.array(fg['thumbAxis'])
            h = q[:, IX[f'hand.{s}']]
            q[:, IX[f'fingers1.{s}']] = qmul(h, np.broadcast_to(axang(ax, np.array(0.38)), h.shape))
            q[:, IX[f'fingers2.{s}']] = qmul(h, np.broadcast_to(axang(ax, np.array(0.38 + 0.52)), h.shape))
            q[:, IX[f'thumb.{s}']] = qmul(h, np.broadcast_to(axang(ta, np.array(0.22)), h.shape))

    def _features(self):
        n = self.n
        J = joints(self.q, self.hips)
        self.yaw = np.zeros(n)
        self.root = np.zeros((n, 2))
        vel = {}
        for i in range(len(self.names)):
            a, b = self.start[i], self.start[i + 1]
            y = np.unwrap(yaw_of(self.q[a:b, 0]))
            self.yaw[a:b] = gauss(y[:, None], 7)[:, 0]
            self.root[a:b] = gauss(self.hips[a:b, :2], 7)
        F, W = [], []
        idx = np.arange(n)
        c, s = np.cos(-self.yaw), np.sin(-self.yaw)
        rot = lambda d: np.stack([c * d[:, 0] - s * d[:, 1], s * d[:, 0] + c * d[:, 1]], -1)
        self.tr, self.dy = [], []
        for h in HOR:
            j = np.clip(idx + h, self.first, self.last)
            over = (idx + h - j).astype(float)
            e = np.where(over > 0, self.last, self.first)
            e2 = np.where(over > 0, np.maximum(e - 6, self.first), np.minimum(e + 6, self.last))
            dv = (self.root[e] - self.root[e2]) / np.maximum(np.abs(e - e2), 1)[:, None] * np.abs(over)[:, None]
            self.tr.append(rot(self.root[j] + dv - self.root[idx]))
            self.dy.append(self.yaw[j] - self.yaw[idx])
        self.tr = np.stack(self.tr, 1).astype(np.float32)   # (n, H, 2)
        self.dy = np.stack(self.dy, 1).astype(np.float32)   # (n, H)
        a, b = np.maximum(idx - 3, self.first), np.minimum(idx + 3, self.last)
        self.v = (rot(self.root[b] - self.root[a]) / np.maximum(b - a, 1)[:, None] * self.fps).astype(np.float32)
        self.speed = np.linalg.norm(self.v, axis=1)
        # pose features (root heading frame) for the jump cost
        root3 = np.concatenate([self.hips[:, :2], np.zeros((n, 1))], 1)
        rot3 = lambda p: np.concatenate([rot(p[:, :2]), p[:, 2:3]], -1)
        pose, wts = [], []
        for k, w in (('anL', 1.0), ('anR', 1.0), ('toeL', .8), ('toeR', .8), ('knL', .6), ('knR', .6), ('pelvis', 1.2), ('chest', .9), ('head', .6), ('elL', .35), ('elR', .35), ('wrL', .35), ('wrR', .35)):
            pose.append(rot3(J[k] - root3)); wts += [w] * 3
        d = 2
        lo, hi = np.maximum(idx - d, self.first), np.minimum(idx + d, self.last)
        dt = np.maximum(hi - lo, 1)[:, None] / self.fps
        for k, w in (('anL', .10), ('anR', .10), ('toeL', .06), ('toeR', .06), ('pelvis', .16), ('chest', .06), ('wrL', .03), ('wrR', .03)):
            pose.append(rot3((J[k][hi] - J[k][lo]) / dt)); wts += [w] * 3
        self.pose = (np.concatenate(pose, 1) * np.array(wts)).astype(np.float32)
        self.J = {k: J[k] for k in ('pelvis', 'anL', 'anR', 'toeL', 'toeR', 'heelL', 'heelR', 'wrL', 'wrR', 'head')}
        # flight: no foot in contact
        self.air = ~self.contact.any((1, 2))
        kn = np.stack([np.linalg.norm(J['hip' + s_] - J['an' + s_], axis=1) for s_ in 'LR'], 1).min(1)
        l1, l2 = np.linalg.norm(RIG.head[IX['shin.L']] - RIG.head[IX['thigh.L']]), np.linalg.norm(RIG.head[IX['foot.L']] - RIG.head[IX['shin.L']])
        self.kflex = np.degrees(np.pi - np.arccos(np.clip((l1 * l1 + l2 * l2 - kn * kn) / (2 * l1 * l2), -1, 1)))   # most bent knee
        self.width = np.linalg.norm((J['anL'] - J['anR'])[:, :2], axis=1)
        self.low = np.min([J[k][:, 2] for k in ('heelL', 'heelR', 'toeL', 'toeR')], 0)
        self.spread = np.linalg.norm((J['wrL'] - J['wrR'])[:, :2], axis=1)
        self.handz = np.minimum(J['wrL'][:, 2], J['wrR'][:, 2])
        self.handtop = np.maximum(J['wrL'][:, 2] - J['shL'][:, 2], J['wrR'][:, 2] - J['shR'][:, 2])      # highest wrist over its shoulder
        self.handgap = np.linalg.norm(J['wrL'] - J['wrR'], axis=1)
        d = J['anL'] - J['anR']
        self.lead = d[:, 0] * np.cos(self.yaw) + d[:, 1] * np.sin(self.yaw)      # metres the left foot is ahead of the right one
        self.lean = np.degrees(np.arccos(np.clip(unit(J['neck'] - J['pelvis'])[:, 2], -1, 1)))
        self.twist = np.degrees(np.abs(wrap(yaw_of(self.q[:, IX['chest']]) - yaw_of(self.q[:, 0]))))
        a, b = J['pelvis'] + 0.25 * (J['chest'] - J['pelvis']), J['chest']
        self.armgap = np.min([segdist(p, J['wr' + s_], a, b) for s_ in 'LR' for p in (J['knk' + s_], 0.5 * (J['el' + s_] + J['wr' + s_]))], 0)
        # quasi-static frames: both feet planted, slow body: may be played slowly forwards and backwards (weight shift of a hold)
        both = self.contact.any(2).all(1)
        jv = np.zeros(n)
        for k in ('wrL', 'wrR', 'head', 'pelvis'):
            jv = np.maximum(jv, np.linalg.norm((J[k][hi] - J[k][lo]) / dt, axis=1))
        lim = np.where(self.tag & DEF, 0.95, 0.35)
        self.qs = both & (self.speed < lim) & (jv < np.where(self.tag & DEF, 1.6, 0.7))
        for i in range(len(self.names)):           # isolated frames are of no use
            a, b = self.start[i], self.start[i + 1]
            self.qs[a:b] = close_runs(self.qs[a:b], 2, 9)


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        build(sys.argv[2])
    L = Lib()
    print('db frames (with mirror)', L.n, 'speed pct', np.percentile(L.speed, [5, 25, 50, 75, 95]).round(2))
    for k, b in TAGN.items():
        print(k, int((L.tag & b > 0).sum()))
    print('contact share', L.contact.any(2).mean(0).round(3), 'air', L.air.mean().round(3))
