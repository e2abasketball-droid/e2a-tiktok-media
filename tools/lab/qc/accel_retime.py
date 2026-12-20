#!/usr/bin/env python3
"""E2A QC V2 - OPT-IN prototype fix for the worst-ranked transitions (start / stop / closeout): "human acceleration
retime" of a play's tracks. Nothing in the engine changes; the tool writes a NEW play file under a NEW id and never
touches template/tactical/plays/.

Why: generators key every run (a stretch between two standing points) with a minimum-jerk-like ease. For a run of length
D in time T, a minimum-jerk profile peaks at 5.77*D/T^2 of acceleration; when the choreography gives a short time for a
long run (closeouts, starts out of a screen) the body centre reaches 15-20 m/s^2, above the floor-friction bound.
The lowest possible peak for the SAME path, the SAME start and end times and rest at both ends is a bang-bang profile
(4*D/T^2). This tool re-parametrizes each such run along its own path (positions untouched, only WHEN the player is
where along the path) with a smoothed bang-bang profile: acceleration = two Tukey pulses (taper ALPHA), peak
4*D/(T^2*(1-ALPHA/2)). Start/end times and positions of every run are kept, so every stop, screen and catch spot is
reached on time; only positions INSIDE a run shift (reported as sync deviation at ball events).

Only runs that are (a) longer than 0.5 m, (b) unimodal in speed (one acceleration phase, one braking phase: multi-phase
runs keep their designed timing), and (c) predicted to drop their peak by >= 10 % are retimed.

  python3 -I tools/lab/qc/accel_retime.py --play horns-rp-a-help --out /tmp/x/horns-rp-a-help--qcaccel.json [--alpha 0.3]
          [--min-acc 8] [--players X4,X1]
"""
import argparse
import copy
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')


def profile(alpha, n=4001):
    """normalized arc-length s(tau), tau in [0,1], s(0)=0, s(1)=1, rest at both ends, accel = +Tukey on [0,.5], -Tukey on [.5,1]"""
    tau = np.linspace(0, 1, n)

    def tukey(u):  # u in [0,1]
        a = np.ones_like(u)
        if alpha > 0:
            e = alpha / 2
            lo, hi = u < e, u > 1 - e
            a[lo] = 0.5 * (1 - np.cos(np.pi * u[lo] / e))
            a[hi] = 0.5 * (1 - np.cos(np.pi * (1 - u[hi]) / e))
        return a
    acc = np.where(tau <= 0.5, tukey(np.clip(tau / 0.5, 0, 1)), -tukey(np.clip((tau - 0.5) / 0.5, 0, 1)))
    v = np.concatenate([[0], np.cumsum((acc[1:] + acc[:-1]) / 2 * np.diff(tau))])
    s = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(tau))])
    return tau, s / s[-1]


def clamped(t, y, free_start=False):
    """port of play.ts clamped(): second derivatives M of the clamped cubic spline (y'(t0) = y'(tn) = 0)"""
    n = len(t)
    h = np.diff(t)
    a, b, c, d = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
    b[0] = 1 if free_start else 2 * h[0]
    c[0] = 0 if free_start else h[0]
    d[0] = 0 if free_start else 6 * ((y[1] - y[0]) / h[0])
    for i in range(1, n - 1):
        a[i], b[i], c[i] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
        d[i] = 6 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1])
    a[n - 1], b[n - 1] = h[n - 2], 2 * h[n - 2]
    d[n - 1] = 6 * (0 - (y[n - 1] - y[n - 2]) / h[n - 2])
    for i in range(1, n):
        w = a[i] / b[i - 1]
        b[i] -= w * c[i - 1]
        d[i] -= w * d[i - 1]
    M = np.zeros(n)
    M[n - 1] = d[n - 1] / b[n - 1]
    for i in range(n - 2, -1, -1):
        M[i] = (d[i] - c[i] * M[i + 1]) / b[i]
    return M


def run_peak_acc(T, P, hz=240, win=0.10):
    """peak horizontal acceleration (0.1 s central window, as qc2 series) of the spline the sampler draws through keys"""
    Mx, My = clamped(T, P[:, 0]), clamped(T, P[:, 1])
    ts = np.arange(T[0] - 0.1, T[-1] + 0.1, 1 / hz)
    tc = np.clip(ts, T[0], T[-1])
    i = np.clip(np.searchsorted(T, tc, side='right') - 1, 0, len(T) - 2)
    h = T[i + 1] - T[i]
    A, B = (T[i + 1] - tc) / h, (tc - T[i]) / h
    ev = lambda y, M: A * y[i] + B * y[i + 1] + ((A ** 3 - A) * M[i] + (B ** 3 - B) * M[i + 1]) * h * h / 6  # noqa: E731
    pos = np.stack([ev(P[:, 0], Mx), ev(P[:, 1], My)], 1)
    v = np.gradient(pos, 1 / hz, axis=0)
    w = int(round(win * hz / 2))
    acc = (v[2 * w:] - v[:-2 * w]) / (2 * w / hz)
    return float(np.hypot(*acc.T).max()), float(np.hypot(*v.T).max())


def split_runs(wp):
    """index ranges [i0..i1] of runs exactly as play.ts runs(): consecutive keys at the same spot break a run"""
    out, cur = [], [0]
    same = lambda p, q: abs(p[1] - q[1]) < 1e-6 and abs(p[2] - q[2]) < 1e-6  # noqa: E731
    for i in range(1, len(wp)):
        if same(wp[i], wp[i - 1]):
            if len(cur) >= 2:
                out.append((cur[0], cur[-1]))
            cur = [i]
        else:
            cur.append(i)
    if len(cur) >= 2:
        out.append((cur[0], cur[-1]))
    return out


def unimodal(v, dip=0.7, rise=0.85):
    peak = 0.0
    low = False
    for x in v:
        if peak > 0 and x < dip * peak:
            low = True
        if low and x > rise * peak and x > 0.5:
            return False
        if not low:
            peak = max(peak, x)
    return True


def retime(play, alpha=0.3, min_acc=8.0, players=None, max_sync=0.25, max_speed_gain=1.10):
    tau, s = profile(alpha)
    k_new = 4.0 / (1 - alpha / 2)
    out = copy.deepcopy(play)
    log = []
    # moments the choreography is synchronised on (ball events + marks): a retimed run may move the player by at most
    # max_sync metres at any of them, otherwise the candidate is rejected
    ev_t = sorted({float(e[k]) for e in play.get('ball', []) for k in ('t0', 't1', 'from', 'to') if isinstance(e.get(k), (int, float))} |
                  {float(v) for v in (play.get('marks') or {}).values() if isinstance(v, (int, float))})
    for pid, wp in out['tracks'].items():
        if players and pid not in players:
            continue
        for i0, i1 in split_runs(wp):
            seg = wp[i0:i1 + 1]
            T = np.array([w[0] for w in seg], float)
            P = np.array([[w[1], w[2]] for w in seg], float)
            C = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
            D, Td = C[-1], T[-1] - T[0]
            if D < 0.5 or Td <= 0 or len(seg) < 3:
                continue
            v = np.diff(C) / np.maximum(np.diff(T), 1e-6)
            # measured peak acceleration of the keyed profile (central differences of key speeds)
            tv = (T[1:] + T[:-1]) / 2
            a_old = float(np.max(np.abs(np.diff(np.r_[0, v, 0]) / np.diff(np.r_[T[0], tv, T[-1]])))) if len(v) else 0.0
            if not unimodal(v) or run_peak_acc(T, P)[0] < min_acc:
                continue
            a_meas, v_meas = run_peak_acc(T, P)
            best = None
            for al in (alpha, 0.5, 0.8):
                ta, sa = profile(al)
                for lam in (1.0, 0.75, 0.5, 0.25):
                    Cn = (1 - lam) * C + lam * D * np.interp((T - T[0]) / Td, ta, sa)
                    xn, yn = np.interp(Cn, C, P[:, 0]), np.interp(Cn, C, P[:, 1])
                    pk, vk = run_peak_acc(T, np.stack([xn, yn], 1))
                    inside = [t for t in ev_t if T[0] < t < T[-1]]
                    dev = max([float(np.hypot(np.interp(t, T, xn) - np.interp(t, T, P[:, 0]), np.interp(t, T, yn) - np.interp(t, T, P[:, 1])))
                               for t in inside] or [0.0])
                    if vk <= min(8.0, max_speed_gain * v_meas) and dev <= max_sync and (best is None or pk < best[0]):
                        best = (pk, vk, al, lam, xn, yn, dev)
            if best is None or best[0] > 0.9 * a_meas:      # accept only a measured >= 10 % gain on the drawn spline
                continue
            pk, vk, al, lam, xn, yn, dv = best
            for j, w in enumerate(seg[1:-1], start=1):
                w[1], w[2] = round(float(xn[j]), 4), round(float(yn[j]), 4)
            log.append({'player': pid, 't0': round(T[0], 3), 't1': round(T[-1], 3), 'D_m': round(D, 2), 'T_s': round(Td, 2),
                        'spline_peak_acc_before': round(a_meas, 1), 'spline_peak_acc_after': round(pk, 1),
                        'peak_speed_before': round(v_meas, 2), 'peak_speed_after': round(vk, 2), 'alpha': al, 'blend': lam,
                        'sync_dev_m': round(dv, 3)})
    out['id'] = play['id'] + '--qcaccel'
    out.setdefault('notes', []).append(f'Innovation Lab QC V2 accel_retime (alpha {alpha}): {len(log)} runs re-parametrized along '
                                       'their own path; run start/end times and spots unchanged. PROTOTYPE, not approved.')
    return out, log


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--play', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--alpha', type=float, default=0.3); ap.add_argument('--min-acc', type=float, default=8.0)
    ap.add_argument('--players'); ap.add_argument('--max-sync', type=float, default=0.25)
    a = ap.parse_args()
    src = a.play if os.path.exists(a.play) else os.path.join(PLAYS, f'{a.play}.json')
    if os.path.abspath(a.out).startswith(os.path.abspath(PLAYS)):
        raise SystemExit('refusing to write into template/tactical/plays (prototype output only)')
    play = json.load(open(src))
    new, log = retime(play, a.alpha, a.min_acc, set(a.players.split(',')) if a.players else None, a.max_sync)
    json.dump(new, open(a.out, 'w'), indent=1)
    print(json.dumps({'id': new['id'], 'runs': log}, indent=1))


if __name__ == '__main__':
    main()
