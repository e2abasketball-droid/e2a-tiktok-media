"""Small vectorised quaternion / rotation helpers for the motion engine (xyzw, play space: z up, rest pose faces -y, left = +x)."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from anim import qconj, qmul, qnorm, qrot  # noqa: E402,F401


def unit(v, eps=1e-9):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), eps)


def axang(axis, ang):
    axis = unit(axis)
    ang = np.asarray(ang, float)[..., None]
    return np.concatenate([axis * np.sin(ang / 2), np.cos(ang / 2)], -1)


def qz(a):
    a = np.asarray(a, float)
    z = np.zeros_like(a)
    return np.stack([z, z, np.sin(a / 2), np.cos(a / 2)], -1)


def mat2q(M):
    """rotation matrices (..., 3, 3) -> quaternions xyzw (robust branch per element)"""
    M = np.asarray(M, float)
    m00, m11, m22 = M[..., 0, 0], M[..., 1, 1], M[..., 2, 2]
    q = np.stack([
        np.stack([1 + m00 - m11 - m22, M[..., 0, 1] + M[..., 1, 0], M[..., 0, 2] + M[..., 2, 0], M[..., 2, 1] - M[..., 1, 2]], -1),
        np.stack([M[..., 0, 1] + M[..., 1, 0], 1 - m00 + m11 - m22, M[..., 1, 2] + M[..., 2, 1], M[..., 0, 2] - M[..., 2, 0]], -1),
        np.stack([M[..., 0, 2] + M[..., 2, 0], M[..., 1, 2] + M[..., 2, 1], 1 - m00 - m11 + m22, M[..., 1, 0] - M[..., 0, 1]], -1),
        np.stack([M[..., 2, 1] - M[..., 1, 2], M[..., 0, 2] - M[..., 2, 0], M[..., 1, 0] - M[..., 0, 1], 1 + m00 + m11 + m22], -1)], -2)
    k = np.argmax(np.stack([q[..., i, i] for i in range(4)], -1), -1)
    out = np.take_along_axis(q, k[..., None, None], -2)[..., 0, :]
    return qnorm(out)


def matrices(q):
    """rotation matrices (..., 3, 3) of unit quaternions x, y, z, w"""
    x, y, z, w = np.moveaxis(q, -1, 0)
    return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y),
                     2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x),
                     2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1).reshape(*q.shape[:-1], 3, 3)


def frame(d, s):
    """orthonormal frame matrix with first column d and second column s made orthogonal to d"""
    x = unit(d)
    y = np.asarray(s, float) - (np.asarray(s, float) * x).sum(-1, keepdims=True) * x
    y = unit(y)
    return np.stack([x, y, np.cross(x, y)], -1)


def align(d0, s0, d1, s1):
    """rotation (quaternion) taking the frame (d0, s0) to the frame (d1, s1)"""
    return mat2q(frame(d1, s1) @ np.swapaxes(frame(d0, s0), -1, -2))


def between(a, b):
    """shortest rotation from direction a to direction b"""
    a, b = unit(a), unit(b)
    w = 1 + (a * b).sum(-1, keepdims=True)
    v = np.cross(a, b)
    q = np.concatenate([v, w], -1)
    bad = w[..., 0] < 1e-6
    if np.any(bad):
        q = np.where(bad[..., None], np.concatenate([unit(np.cross(a, np.where(np.abs(a[..., :1]) < 0.9, [1.0, 0, 0], [0, 1.0, 0]))), np.zeros_like(w)], -1), q)
    return qnorm(q)


def qpow(q, k):
    """fraction k of a rotation (shortest arc)"""
    q = np.asarray(q, float)
    q = np.where(q[..., 3:4] < 0, -q, q)
    v = q[..., :3]
    s = np.linalg.norm(v, axis=-1)
    a = 2 * np.arctan2(s, q[..., 3])
    return axang(np.where(s[..., None] > 1e-9, v, [1.0, 0, 0]), a * k)


def slerp(a, b, k):
    k = np.asarray(k, float)
    return qmul(qpow(qmul(b, qconj(a)), k), a)


def rotvec(q):
    """rotation vector (axis * angle, shortest)"""
    q = np.asarray(q, float)
    q = np.where(q[..., 3:4] < 0, -q, q)
    s = np.linalg.norm(q[..., :3], axis=-1)
    a = 2 * np.arctan2(s, q[..., 3])
    return q[..., :3] * np.where(s > 1e-9, a / np.maximum(s, 1e-9), 2.0)[..., None]


def expmap(v):
    v = np.asarray(v, float)
    a = np.linalg.norm(v, axis=-1)
    return np.concatenate([v * np.where(a > 1e-9, np.sin(a / 2) / np.maximum(a, 1e-9), 0.5)[..., None], np.cos(a / 2)[..., None]], -1)


def yaw_of(q, fwd=(0.0, -1.0, 0.0)):
    """heading of a body rotation CHANGE (rest = identity): angle a so that the body faces (cos a, sin a)"""
    f = qrot(q, np.broadcast_to(np.asarray(fwd, float), np.asarray(q).shape[:-1] + (3,)))
    return np.arctan2(f[..., 1], f[..., 0])


def wrap(a):
    return (np.asarray(a) + np.pi) % (2 * np.pi) - np.pi


def twist_about(q, axis):
    """twist part of q about a (unit) world axis"""
    axis = np.asarray(axis, float)
    p = (q[..., :3] * axis).sum(-1, keepdims=True)
    t = np.concatenate([axis * p, q[..., 3:4]], -1)
    n = np.linalg.norm(t, axis=-1, keepdims=True)
    return np.where(n > 1e-9, t / np.maximum(n, 1e-9), np.array([0, 0, 0, 1.0]))


def gauss(x, sig):
    """gaussian low-pass along axis 0 with edge (reflect-odd) padding; sig in frames"""
    if sig <= 0:
        return np.array(x, float)
    r = int(np.ceil(3.5 * sig))
    x = np.asarray(x, float)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2)
    k /= k.sum()
    n = len(x)
    if n == 1:
        return x.copy()
    i0 = np.clip(np.arange(r, 0, -1), 0, n - 1)
    i1 = np.clip(n - 1 - np.arange(1, r + 1), 0, n - 1)
    P = np.concatenate([2 * x[:1] - x[i0], x, 2 * x[-1:] - x[i1]], 0)
    sh = P.shape
    P = P.reshape(sh[0], -1)
    out = np.stack([np.convolve(P[:, j], k, 'valid') for j in range(P.shape[1])], -1)
    return out.reshape((n,) + sh[1:])


def smooth01(x):
    x = np.clip(x, 0, 1)
    return x * x * x * (x * (6 * x - 15) + 10)


def segdist(p1, q1, p2, q2):
    """distance between segments p1q1 and p2q2 (vectorised over frames)"""
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a, e, f = (d1 * d1).sum(-1), (d2 * d2).sum(-1), (d2 * r).sum(-1)
    c, b = (d1 * r).sum(-1), (d1 * d2).sum(-1)
    den = np.maximum(a * e - b * b, 1e-9)
    s = np.clip((b * f - c * e) / den, 0, 1)
    t = np.clip((b * s + f) / np.maximum(e, 1e-9), 0, 1)
    s = np.clip((b * t - c) / np.maximum(a, 1e-9), 0, 1)
    return np.linalg.norm(p1 + d1 * s[..., None] - p2 - d2 * t[..., None], axis=-1)
