"""CMU motion capture (BVH, 120 fps) -> the E2A 27-bone rig, 60 fps, in rig units (rig scale sc = 1, height 2.10 m).

World rotations are transferred as CHANGES from the T-pose (frame 0), composed with the fixed rotation that brings our rest pose
to that T-pose (direction + hinge axis per limb bone), so left/right and the knee / elbow hinge directions are right by
construction. The root path is scaled by the leg-length ratio. Foot pitch / roll offsets, floor height and the pelvis tilt offset
are calibrated per clip from the flat-foot frames.
"""
import numpy as np

from mx import align, axang, between, frame, gauss, mat2q, qconj, qmul, qnorm, qpow, qrot, unit, wrap  # noqa: F401
from anim import BONES, Rig
from bvh import BVH

C = np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]])  # BVH (x, y up, z front) -> play (x, y, z up); T-pose faces -y
RIG = Rig.get('e2a-off-v32')
IX = RIG.index
FPS = 60


def _rest_dirs():
    """direction and secondary axis (hinge / palm / sole normal) of every limb bone in OUR rest pose"""
    h, t, J = RIG.head, RIG.tail, RIG.restJoints
    fg = RIG.fingers
    out = {}
    for s, k in (('L', 1.0), ('R', -1.0)):
        up = h[IX[f'forearm.{s}']] - h[IX[f'upperarm.{s}']]
        fo = h[IX[f'hand.{s}']] - h[IX[f'forearm.{s}']]
        hinge = unit(np.cross(up, fo))  # elbow flexion axis (positive = flexion)
        out[f'upperarm.{s}'] = (up, hinge)
        out[f'forearm.{s}'] = (fo, hinge)
        palm = np.array(fg[s]['palmN'])
        hd = np.array(fg[s]['K']) - np.array(fg[s]['W'])
        out[f'hand.{s}'] = (hd, palm)
        th = h[IX[f'shin.{s}']] - h[IX[f'thigh.{s}']]
        sh = h[IX[f'foot.{s}']] - h[IX[f'shin.{s}']]
        out[f'thigh.{s}'] = (th, np.array([1.0, 0, 0]))
        out[f'shin.{s}'] = (sh, np.array([1.0, 0, 0]))
        b, he = J[f'ball{s}'], J[f'heel{s}']
        out[f'foot.{s}'] = (b - he, np.array([0, 0, 1.0]))
        out[f'toe.{s}'] = (b - he, np.array([0, 0, 1.0]))
    return out


REST = _rest_dirs()
LEG = np.linalg.norm(REST['thigh.L'][0]) + np.linalg.norm(REST['shin.L'][0])
ANK = RIG.head[IX['foot.L']][2]  # ankle height over the sole at rest


def mirror_q(q):
    """mirror world rotation CHANGES about the x = 0 plane (left <-> right swapped by the caller)"""
    return q * np.array([1.0, -1.0, -1.0, 1.0])


SWAP = np.array([IX[n[:-1] + ('R' if n.endswith('.L') else 'L')] if n[-2:] in ('.L', '.R') else IX[n] for n in BONES])


def retarget(path, spans=None, foot_cal=None):
    """returns dict(q (n,27,4) world CHANGES from the rest pose, hips (n,3) rig units, fps 60)"""
    b = BVH(path)
    R, P = b.globals(stride=2)
    P = np.einsum('ab,njb->nja', C, P)
    R0T = np.swapaxes(R[0], -1, -2)
    D = np.einsum('ab,njbc,jcd,ed->njae', C, R, R0T, C)  # change from the T-pose, in play axes
    P0 = P[0]
    P, D = P[1:], D[1:]
    n = len(P)
    bi = b.index
    dq = lambda name: mat2q(D[:, bi[name]])
    q = np.zeros((n, len(BONES), 4)); q[..., 3] = 1
    # trunk
    q[:, IX['hips']] = dq('Hips')
    q[:, IX['spine']] = dq('LowerBack')
    q[:, IX['chest']] = qnorm(_mid(dq('Spine'), dq('Spine1'), 0.6))
    q[:, IX['neck']] = dq('Neck1')
    q[:, IX['head']] = dq('Head')
    for s, S in (('L', 'Left'), ('R', 'Right')):
        k = 1.0 if s == 'L' else -1.0
        T = lambda a, c: P0[bi[c]] - P0[bi[a]]
        q[:, IX[f'clavicle.{s}']] = dq(f'{S}Shoulder')
        # arms: T-pose direction and hinge (palm down, thumb forward: elbow flexion axis = arm x forward)
        ua, fa = T(f'{S}Arm', f'{S}ForeArm'), T(f'{S}ForeArm', f'{S}Hand')
        hinge = unit(np.cross(ua, [0, -1.0, 0]))
        q[:, IX[f'upperarm.{s}']] = qmul(dq(f'{S}Arm'), align(*REST[f'upperarm.{s}'], ua, hinge))
        down = np.array([0, 0, -1.0])
        A = align(REST[f'forearm.{s}'][0], REST[f'forearm.{s}'][1], fa, hinge)
        qf = qmul(dq(f'{S}ForeArm'), A)
        hd = T(f'{S}FingerBase', f'{S}HandIndex1')
        qh = qmul(dq(f'{S}FingerBase'), align(*REST[f'hand.{s}'], hd, down))
        # forearm twist follows 60 % of the hand's pronation relative to our rest relation
        fdir = qrot(qf, np.broadcast_to(unit(REST[f'forearm.{s}'][0]), (n, 3)))
        rel = qmul(qh, qconj(qf))
        tw = _twist(rel, fdir)
        q[:, IX[f'forearm.{s}']] = qmul(qpow(tw, 0.6), qf)
        q[:, IX[f'hand.{s}']] = qh
        # legs
        th, sh = T(f'{S}UpLeg', f'{S}Leg'), T(f'{S}Leg', f'{S}Foot')
        x = np.array([1.0, 0, 0])
        q[:, IX[f'thigh.{s}']] = qmul(dq(f'{S}UpLeg'), align(*REST[f'thigh.{s}'], th, x))
        q[:, IX[f'shin.{s}']] = qmul(dq(f'{S}Leg'), align(*REST[f'shin.{s}'], sh, x))
        up = np.array([0, 0, 1.0])
        ft = T(f'{S}Foot', f'{S}ToeBase') * np.array([1, 1, 0])
        q[:, IX[f'foot.{s}']] = qmul(dq(f'{S}Foot'), align(*REST[f'foot.{s}'], ft, up))
        q[:, IX[f'toe.{s}']] = qmul(dq(f'{S}ToeBase'), align(*REST[f'toe.{s}'], ft, up))
    # scale: leg length ratio (hip joint to ankle)
    leg = np.mean([np.linalg.norm(P[:, bi[f'{S}UpLeg']] - P[:, bi[f'{S}Leg']], axis=-1).mean() + np.linalg.norm(P[:, bi[f'{S}Leg']] - P[:, bi[f'{S}Foot']], axis=-1).mean() for S in ('Left', 'Right')])
    k = LEG / leg
    mid = 0.5 * (P[:, bi['LeftUpLeg']] + P[:, bi['RightUpLeg']]) * k
    # our hips bone head is the middle of the hip joints (rest: both at z 1.187, x +-0.115)
    out = dict(q=q, hips=mid, scale=k, leg_units=leg, n=n)
    return out


def _mid(a, b, k):
    return qmul(qpow(qmul(b, qconj(a)), k), a)


def _twist(q, axis):
    p = (q[..., :3] * axis).sum(-1, keepdims=True)
    t = np.concatenate([axis * p, q[..., 3:4]], -1)
    t = np.where(t[..., 3:4] < 0, -t, t)
    return qnorm(t + np.array([0, 0, 0, 1e-12]))


REL = None


def to_world(qc):
    """rotation changes -> world bone rotations of the rig"""
    return qmul(qc, np.broadcast_to(RIG.R, qc.shape))


def joints(qc, hips, sc=1.0, rig=RIG):
    """named joint positions from rotation changes"""
    q = qmul(qc, np.broadcast_to(rig.R, qc.shape))
    H = rig.fk(q, hips, sc)
    I = rig.index
    J = {'pelvis': H[:, I['hips']], 'spine': H[:, I['spine']], 'chest': H[:, I['chest']], 'neck': H[:, I['neck']], 'head': H[:, I['head']]}
    J['headtop'] = rig.point(q, H, sc, 'head', rig.tail[I['head']])
    J['nose'] = rig.point(q, H, sc, 'head', rig.head[I['head']] + np.array([0, -0.13, 0.06]))
    for s in 'LR':
        for k, b in (('sh', 'upperarm'), ('el', 'forearm'), ('wr', 'hand'), ('hip', 'thigh'), ('kn', 'shin'), ('an', 'foot'), ('tj', 'toe'), ('cl', 'clavicle')):
            J[k + s] = H[:, I[f'{b}.{s}']]
        J['heel' + s] = rig.point(q, H, sc, f'foot.{s}', rig.restJoints[f'heel{s}'])
        J['toe' + s] = rig.point(q, H, sc, f'foot.{s}', rig.restJoints[f'ball{s}'])
        J['tip' + s] = rig.point(q, H, sc, f'toe.{s}', rig.restJoints[f'ball{s}'] + np.array([0, -0.09, 0.0]))
        J['palm' + s] = rig.point(q, H, sc, f'hand.{s}', rig.restJoints[f'hand{s}'])
        J['knk' + s] = rig.point(q, H, sc, f'hand.{s}', np.array(rig.fingers[s]['K']))
        J['fing' + s] = rig.point(q, H, sc, f'fingers2.{s}', np.array(rig.fingers[s]['T']))
        J['thumb' + s] = rig.point(q, H, sc, f'thumb.{s}', np.array(rig.fingers[s]['TT']))
    return J
