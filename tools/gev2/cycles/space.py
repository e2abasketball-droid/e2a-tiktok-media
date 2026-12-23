"""E2A Graphics Engine V2 / Cycles: the maths between the three.js world and Blender (numpy only, tested in tools/tests/test_gev2_cycles.py).

Play space IS Blender space: metres, x across, y from the baseline to half court, z up. three.js position = (x, z, -y), quaternion
(qx, qz, -qy, qw): a rotation of -90 degrees about x, so handedness, lengths and angles stay the same and a camera keeps its axes.
"""
import math

import numpy as np


def to3(p):
    """play / Blender -> three.js"""
    p = np.asarray(p, float)
    return np.stack([p[..., 0], p[..., 2], -p[..., 1]], -1)


def from3(p):
    """three.js -> play / Blender"""
    p = np.asarray(p, float)
    return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)


def mat_from3(m):
    """column-major 4x4 of three.js (Matrix4.elements) -> 4x4 of play space (row-major numpy)"""
    C = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])   # from3 as a matrix
    M = np.asarray(m, float).reshape(m.shape[:-1] + (4, 4)) if hasattr(m, 'shape') else np.asarray(m, float).reshape(4, 4)
    return C @ np.swapaxes(M, -1, -2) @ C.T


def camera_matrix(cam):
    """world matrix of a camera {pos, target, up, fov, roll}: columns right, up, back, position. Same as THREE lookAt + rotateZ, and the
    convention of a Blender camera (looks along its -z)"""
    pos, tgt, up = (np.asarray(cam[k], float) for k in ('pos', 'target', 'up'))
    z = pos - tgt
    z /= np.linalg.norm(z)
    x = np.cross(up, z)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    a = math.radians(cam.get('roll') or 0)
    x, y = math.cos(a) * x + math.sin(a) * y, -math.sin(a) * x + math.cos(a) * y
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, pos
    return M


def lens_mm(fov, sensor_height=24.0):
    """focal length for a vertical field of view in degrees (Blender: sensor_fit VERTICAL)"""
    return sensor_height / 2 / math.tan(math.radians(fov) / 2)


def project(cam, p, W, H):
    """pixel (x right, y down) and depth of play points, the same numbers as World.projector()"""
    M = camera_matrix(cam)
    q = (np.atleast_2d(np.asarray(p, float)) - M[:3, 3]) @ M[:3, :3]
    f = H / 2 / math.tan(math.radians(cam['fov']) / 2)
    d = -q[:, 2]
    return np.stack([W / 2 + f * q[:, 0] / d, H / 2 - f * q[:, 1] / d, d], 1)


def floor_region(cam, W, H, far=16.0, pad=0.4, clip=(-9.7, 9.7, -2.6, 30.6)):
    """bounding box [x0, x1, y0, y1] of the floor a camera sees up to `far` metres"""
    M = camera_matrix(cam)
    f = H / 2 / math.tan(math.radians(cam['fov']) / 2)
    P = []
    for u in np.linspace(0, W, 9):
        for v in np.linspace(0, H, 33):
            d = M[:3, :3] @ np.array([(u - W / 2) / f, (H / 2 - v) / f, -1.0])
            if d[2] < -1e-4:
                t = min(-M[2, 3] / d[2], far)
                P.append(M[:2, 3] + d[:2] * t)
    if not P:
        return [clip[0], clip[1], clip[2], 14.0]
    P = np.array(P)
    return [max(clip[0], P[:, 0].min() - pad), min(clip[1], P[:, 0].max() + pad), max(clip[2], P[:, 1].min() - pad), min(clip[3], P[:, 1].max() + pad)]


def spot_power(k, dist):
    """watts of a Blender point / spot light that gives the irradiance of a three.js light of intensity k at `dist` metres.
    three.js: irradiance = k. Blender: P / (4 pi d^2) for a spot, P / (pi d^2) for a one-sided disc, k for a sun (measured: within 0.4 %)"""
    return k * 4 * math.pi * dist * dist


def lin(h):
    """'#RRGGBB' -> linear rgb"""
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return srgb_to_linear(c)


def srgb_to_linear(c):
    c = np.asarray(c)
    return np.where(c <= 0.04045, c / 12.92, ((np.maximum(c, 0) + 0.055) / 1.055) ** 2.4)


def linear_to_srgb(c):
    c = np.maximum(np.asarray(c), 0)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
