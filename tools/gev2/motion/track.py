"""Port of the tactical track sampler (template/src/tactical/play.ts posAt: clamped cubic splines per run) and play helpers."""
import json

import numpy as np


def _clamped(t, y, free=False):
    n = len(t)
    if n < 2:
        return np.zeros(n)
    h = np.diff(t)
    a, b, c, d = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
    b[0] = 1 if free else 2 * h[0]
    c[0] = 0 if free else h[0]
    d[0] = 0 if free else 6 * ((y[1] - y[0]) / h[0])
    for i in range(1, n - 1):
        a[i] = h[i - 1]; b[i] = 2 * (h[i - 1] + h[i]); c[i] = h[i]
        d[i] = 6 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1])
    a[-1] = h[-1]; b[-1] = 2 * h[-1]; d[-1] = 6 * (0 - (y[-1] - y[-2]) / h[-1])
    for i in range(1, n):
        w = a[i] / b[i - 1]
        b[i] -= w * c[i - 1]; d[i] -= w * d[i - 1]
    M = np.zeros(n)
    M[-1] = d[-1] / b[-1]
    for i in range(n - 2, -1, -1):
        M[i] = (d[i] - c[i] * M[i + 1]) / b[i]
    return M


def sample_track(wp, T):
    """positions (len(T), 2) of a track at the times T"""
    T = np.asarray(T, float)
    out = np.zeros((len(T), 2))
    W = [(float(w[0]), float(w[1]), float(w[2])) for w in wp]
    # standing value: last waypoint at or before t
    tt = np.array([w[0] for w in W])
    k = np.clip(np.searchsorted(tt, T, 'right') - 1, 0, len(W) - 1)
    out[:, 0] = np.array([w[1] for w in W])[k]; out[:, 1] = np.array([w[2] for w in W])[k]
    runs, cur = [], [0]
    for i in range(1, len(W)):
        if abs(W[i][1] - W[i - 1][1]) < 1e-6 and abs(W[i][2] - W[i - 1][2]) < 1e-6:
            if len(cur) > 1:
                runs.append(cur)
            cur = [i]
        else:
            cur.append(i)
    if len(cur) > 1:
        runs.append(cur)
    done = np.zeros(len(T), bool)
    for r in runs:
        t = np.array([W[i][0] for i in r])
        sel = (T >= t[0]) & (T <= t[-1]) & ~done
        if not sel.any():
            continue
        fly = r[0] == 0 and len(wp[0]) > 3 and wp[0][3] == 'fly'
        x = T[sel]
        i = np.clip(np.searchsorted(t, x, 'left') - 1, 0, len(t) - 2)
        h = t[i + 1] - t[i]
        A, B = (t[i + 1] - x) / h, (x - t[i]) / h
        for ax in (0, 1):
            y = np.array([W[j][ax + 1] for j in r])
            M = _clamped(t, y, fly)
            out[sel, ax] = A * y[i] + B * y[i + 1] + ((A ** 3 - A) * M[i] + (B ** 3 - B) * M[i + 1]) * h * h / 6
        done |= sel
    return out


def load_play(path):
    return json.load(open(path))
