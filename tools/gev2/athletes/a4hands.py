"""E2A Graphics Engine V2 / athletes "A4": hand poses. The 27-bone rig moves a hand as one piece (three finger bones with one curl for four
fingers look like a claw), so the finger poses live in the mesh: a relaxed rest hand and the morph targets of CONTRACTS.md 1b
(`grip open flick fist`, per side). All five fingers are posed joint by joint on the MakeHuman hand skeleton and its weights.

`grip` is solved, not drawn: every phalanx closes until its skin touches a ball of 24.2 cm that lies where tools/gev2/ball puts it
(palm point of the rig + normal x (radius + 12 mm)).
"""
from a4lib import *  # noqa

R_BALL, SKIN = 0.121, 0.012                 # tools/gev2/ball/common.py: R, SKIN
# scale of the profile in the baked plays (rig 2.10 m -> body on court): the ball is this much smaller than the hand space
GAME_SC = {'base': 0.861, 'escolta': 0.902, 'alero': 0.912, 'ala-pivot': 0.934, 'pivot': 0.955}
HANDS = ('grip', 'open', 'flick', 'fist')
# degrees. abd: spread away from the middle finger, flex: (knuckle, middle joint, end joint) relative to the MakeHuman hand (almost flat)
# thumb: cmc = rotation vector (about the finger direction, palm normal, thumb side), flex = (knuckle, end joint). wrist: + = bends to the palm
POSES = {
    'relaxed': dict(abd={2: -5.0, 3: -1.0, 4: -6.0, 5: -11.0}, flex={2: (10, 14, 8), 3: (14, 19, 10), 4: (17, 22, 11), 5: (18, 23, 12)}, cmc=(16, -14, 4), tflex=(6, 12), wrist=0),
    'open': dict(abd={2: 1.0, 3: 0.0, 4: 1.0, 5: 2.0}, flex={2: (-11, -7, -4), 3: (-12, -9, -5), 4: (-11, -9, -5), 5: (-9, -7, -4)}, cmc=(-8, 10, -4), tflex=(-8, -10), wrist=-7),
    'flick': dict(abd={2: -6.0, 3: -1.0, 4: -7.0, 5: -12.0}, flex={2: (30, 9, 4), 3: (33, 11, 5), 4: (35, 12, 5), 5: (36, 13, 6)}, cmc=(10, -10, 8), tflex=(4, 8), wrist=12),
    'fist': dict(abd={2: -7.0, 3: -1.0, 4: -8.0, 5: -14.0}, flex={2: (66, 84, 48), 3: (70, 88, 50), 4: (72, 88, 50), 5: (72, 84, 48)}, cmc=(46, -34, 18), tflex=(30, 44), wrist=-6),
    'grip': dict(abd={2: 7.0, 3: 0.0, 4: 6.0, 5: 12.0}, cmc=(-6, 16, -4), tflex=(0, 0), wrist=9),
}


def rod(ax, deg):
    ax = np.asarray(ax, float); n = np.linalg.norm(ax)
    if n < 1e-9 or abs(deg) < 1e-9:
        return np.eye(3)
    k = ax / n; th = math.radians(deg)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(th) * K + (1 - math.cos(th)) * K @ K


unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)


class HandRig:
    """finger chains of one side: joints, natural flexion axes, vertex weights (rows = vertices `ids`)"""

    def __init__(self, b, s, fingers):
        J = b.J; self.s = s
        B = b.B; names = [x['name'] for x in B['meta']['bones']]
        g = lambda k: np.asarray(J[f'{k}.{s}____head'], float)
        self.P = {f: [g(f'finger{f}-{j}') for j in (1, 2, 3)] + [np.asarray(J[f'finger{f}-3.{s}____tail'], float)] for f in range(1, 6)}
        self.wrist = g('wrist')
        fr = fingers[s]
        self.palm, self.pr = np.array(fr['palm'], float), unit(fr['palmN'])                # where the ball package holds the ball
        self.fwd = unit(self.P[3][0] - self.wrist)
        # anatomical palm normal = plane of the metacarpals (the `palmN` of the rig is the curl direction of the middle finger, ~25 deg off)
        n = unit(np.cross(self.P[2][0] - self.wrist, self.P[5][0] - self.wrist))
        self.pn = n if n @ self.pr > 0 else -n
        self.fwd = unit(self.fwd - self.pn * (self.fwd @ self.pn))
        self.side = unit(np.cross(self.fwd, self.pn)); self.side *= np.sign(self.side @ (self.P[2][0] - self.P[5][0])) or 1.0      # towards the thumb
        self.flex_sign = np.sign(np.cross(self.side, self.fwd) @ self.pn) or 1.0
        self.ax = {}
        for f in range(1, 6):
            p = self.P[f]
            self.ax[f] = unit(np.cross(unit(p[1] - p[0]) if f > 1 else unit(p[2] - p[1]), self.pn))   # hinge square to finger and palm normal
        t = unit(self.P[1][2] - self.P[1][1])                                             # the thumb closes across the palm, not into it
        self.ax[1] = unit(np.cross(t, unit(0.55 * self.pn - 0.83 * self.side)))
        W = np.zeros((NBODY, 17))                                                        # 0 = palm, 1 + 3 (f - 1) + (j - 1), 16 = forearm
        ix = {names.index(f'finger{f}-{j}.{s}'): 1 + 3 * (f - 1) + j - 1 for f in range(1, 6) for j in (1, 2, 3)}
        for i, (bi, bv) in enumerate(B['W'][:NBODY]):
            for q, v in zip(bi, bv):
                if int(q) in ix:
                    W[i, ix[int(q)]] += v
        V = b.V[:NBODY]; arm = unit(self.wrist - np.asarray(J[f'lowerarm01.{s}____head'], float)); u = (V - self.wrist) @ arm
        near = (np.linalg.norm(V - self.wrist, axis=1) < 0.30) & (u > -0.055)
        self.ids = np.where((W.sum(1) > 1e-3) | near)[0]                                 # vertices the poses may move
        W = W[self.ids]; rest_ = np.clip(1 - W[:, 1:16].sum(1), 0, 1); h = smo((u[self.ids] + 0.055) / 0.075)
        W[:, 0] = rest_ * h; W[:, 16] = rest_ * (1 - h)                                  # the wrist turns over 7.5 cm
        self.W = W / W.sum(1, keepdims=True)

    def chains(self, pose):
        """4x4 per bone of the hand"""
        M = np.stack([np.eye(4)] * 17)

        def about(p, R):
            A = np.eye(4); A[:3, :3] = R; A[:3, 3] = p - R @ p
            return A
        out_ = {2: 1.0, 3: 0.0, 4: -1.0, 5: -1.0}                                        # abduction: index towards the thumb, ring and little finger away
        sg = np.sign(np.cross(self.pn, self.fwd) @ self.side) or 1.0                     # + rotation about pn moves the fingers to the thumb side?
        for f in range(1, 6):
            p = self.P[f]
            if f == 1:
                r = pose['cmc']; v = r[0] * self.fwd * -sg + r[1] * self.pn * sg + r[2] * self.side
                ax = self.ax[1] if 'tball' not in pose else unit(np.cross(unit(p[2] - p[1]), self.pn))      # on a ball the thumb closes towards it
                A = about(p[0], rod(v, float(np.linalg.norm(v)))) @ about(p[0], rod(ax, pose.get('tball', 0))); fl = (None,) + tuple(pose['tflex'])
            else:
                A = about(p[0], rod(self.pn, sg * out_[f] * pose['abd'][f]))
                fl = pose['flex'][f]; ax = self.ax[f]
                A = A @ about(p[0], rod(ax, fl[0]))
            M[1 + 3 * (f - 1)] = A
            for j in (1, 2):
                A = A @ about(p[j], rod(ax, fl[j]))
                M[1 + 3 * (f - 1) + j] = A
        root = about(self.wrist, rod(self.side, self.flex_sign * pose.get('wrist', 0)) @ rod(self.fwd, pose.get('roll', 0)))
        root[:3, 3] += pose.get('shift', 0) * self.pn
        M[:16] = root @ M[:16]
        return M

    def apply(self, V, M):
        """linear blend skinning of the hand vertices; V (NBODY, 3) -> copy with the hand moved"""
        X = np.einsum('nk,kij->nij', self.W, M); v = V[self.ids]
        out = V.copy()
        out[self.ids] = np.einsum('nij,nj->ni', X[:, :3, :3], v) + X[:, :3, 3]
        return out

    # ---------------------------------------------------------------- grip
    def ball(self, prof):
        """centre and radius of the held ball in the space of the rest hand"""
        sc = GAME_SC[prof]
        return self.palm + self.pr * (R_BALL + SKIN) / sc, R_BALL / sc

    def solve_grip(self, V, prof, log=None):
        """1 the hand turns at the wrist until the palm faces the ball and its pads touch, 2 every finger closes with a natural ratio of its
        joints until the first skin touches, 3 the end joints close alone, 4 the thumb goes round the side"""
        c, r = self.ball(prof)
        P0 = POSES['grip']
        pose = dict(abd=dict(P0['abd']), flex={f: [-20.0, -16.0, -8.0] for f in range(2, 6)}, cmc=P0['cmc'], tflex=[-6.0, -6.0], wrist=0.0, roll=0.0, tball=0.0, shift=0.0)
        d = unit(c - self.wrist); d = unit(d - self.fwd * (d @ self.fwd))
        pose['roll'] = float(np.degrees(np.arctan2(np.cross(self.pn, d) @ self.fwd, self.pn @ d)))

        def gap(links, w=0.6):
            q = self.apply(V, self.chains(pose))[self.ids[self.W[:, links].sum(1) > w]]
            return np.linalg.norm(q - c, axis=1).min() - r
        u = (V[self.ids] - self.wrist) @ self.fwd
        body = self.ids[(self.W[:, 0] > 0.6) & (u > 0.03)]
        pose['wrist'] = P0['wrist']                                                      # knuckles towards the ball, the hand gives way by some mm
        for a in np.arange(0.012, -0.022, -0.0005):
            pose['shift'] = a
            if np.linalg.norm(self.apply(V, self.chains(pose))[body] - c, axis=1).min() - r > -0.0045:
                break
        base, rat = np.array([-20.0, -16.0, -8.0]), np.array([1.0, 0.62, 0.30])
        for f in range(2, 6):
            L = [1 + 3 * (f - 1) + j for j in range(3)]
            for t in np.arange(0, 95, 1.0):
                pose['flex'][f] = list(base + t * rat)
                if gap(L) < 0.0008:
                    break
            for j in (1, 2):                                                             # what still hangs over the ball closes on it
                a0 = pose['flex'][f][j]
                for a in np.arange(a0, a0 + 45, 1.0):
                    pose['flex'][f][j] = a
                    if gap(L[j:]) < 0.0004:
                        break
        L = [2, 3]
        for a in np.arange(-45, 60, 1.0):                                                # thumb: root, knuckle, end joint
            pose['tball'] = a
            if gap(L) < 0.0008:
                break
        for j in (0, 1):
            for a in np.arange(-14, 40, 1.0):
                pose['tflex'][j] = a
                if gap(L[j:]) < 0.0004:
                    break
        if log:
            log('grip', prof, self.s, 'roll %.0f wrist %.1f shift %.1f mm' % (pose['roll'], pose['wrist'], pose['shift'] * 1000), {k: [round(float(x)) for x in v] for k, v in pose['flex'].items()}, 'thumb', float(pose['tball']), [float(x) for x in pose['tflex']])
        return pose

    def off_ball(self, V, prof, eps=0.0004):
        """what is still inside the ball gives way (soft pads): the skin ends on the surface"""
        c, r = self.ball(prof); V = V.copy(); d = V - c; L = np.linalg.norm(d, axis=1)
        m = (L < r + eps) & (np.linalg.norm(V - self.wrist, axis=1) < 0.30)
        V[m] = c + d[m] / L[m, None] * (r + eps)
        return V


def hand_shapes(b, V, prof, fingers, log=None):
    """V = body vertices (NBODY, 3) of the MakeHuman rest hand. Returns the vertices with the relaxed hands (new rest pose) and the morph
    deltas {'grip.L': (NBODY, 3), ...} on top of it"""
    H = {s: HandRig(b, s, fingers) for s in 'LR'}
    rest = V
    for s in 'LR':
        rest = H[s].apply(rest, H[s].chains(POSES['relaxed']))
    out = {}
    for s in 'LR':
        for nm in HANDS:
            pose = H[s].solve_grip(V, prof, log=log) if nm == 'grip' else POSES[nm]
            P = H[s].apply(V, H[s].chains(pose))
            if nm == 'grip':
                P = H[s].off_ball(P, prof)
            d = P - rest
            m = np.zeros(len(V), bool); m[H[s].ids] = True
            if nm == 'grip':
                m |= (np.abs(P - V).max(1) > 0)
            d[~m] = 0
            out[f'{nm}.{s}'] = d
    return rest, out
