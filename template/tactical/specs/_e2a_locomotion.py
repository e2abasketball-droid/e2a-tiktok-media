#!/usr/bin/env python3
"""E2A_ATHLETIC_LOCOMOTION, spec side (2026-11-30, 2-1-2 defense V2). Reusable by any play spec.

The engine side (src/t3d/realism-v3-3: compile33 / library33 / motion33, opt-in `play.loco5`) turns a track into
footwork; this module makes the TRACK itself athletic:

  * movement-specific easing: every move has a kind, and the kind sets its speed profile and its limits
      shuffle    lateral slide facing the ball: symmetric minimum-jerk, peak <= 2.4 m/s (the engine shuffles up to 2.5)
      adjust     a short re-set (< 0.7 m): minimum-jerk, peak <= 1.6 m/s
      backpedal  minimum-jerk, peak <= 2.6 m/s
      run        recovery / rotation run (crossover start): minimum-jerk, peak <= 5.4 m/s, |a| <= 9.0 m/s^2
      closeout   sprint then chop: EARLY peak (time-warped minimum-jerk), long braking tail, peak <= 6.0 m/s, |a| <= 9.2;
                 the engine splits it at 55 % of the peak into sprint + chop steps (E2A_ELITE_CLOSEOUT)
      boxout     contact step into the man: minimum-jerk, peak <= 1.8 m/s, >= 0.35 s
      cut        offence cut: minimum-jerk, peak <= 6.0 m/s, |a| <= 7 m/s^2
      jog        offence spacing move: peak <= 3.2 m/s
  * staggered, deterministic reactions: reaction(pid, k) = 0.15 s floor + a per-player constant + a per-event jitter,
    so five defenders never start on the same frame
  * the duration is the LONGEST of: the requested T, the acceleration limit, the speed limit (never faster than the kind)
"""
import math

KINDS = {  # peak speed (m/s), peak |accel| (m/s^2), minimum duration (s), easing
    "shuffle": (2.4, 8.0, 0.45, "mj"),
    "adjust": (1.6, 6.0, 0.4, "mj"),
    "backpedal": (2.6, 8.0, 0.45, "mj"),
    "run": (5.4, 9.0, 0.5, "mj"),
    "closeout": (6.0, 9.2, 0.7, "early"),
    "boxout": (1.8, 7.0, 0.35, "mj"),
    "cut": (6.0, 7.0, 0.6, "mj"),
    "jog": (3.2, 6.0, 0.5, "mj"),
}
EARLY_K = 1.15  # closeout time warp w(u) = 1 - (1 - u)^K: the peak comes at ~ 1/3 of the move, braking takes the rest


def mj(u):
    return 10 * u ** 3 - 15 * u ** 4 + 6 * u ** 5


def ease(kind, u):
    u = min(1.0, max(0.0, u))
    if KINDS[kind][3] == "early":
        # minimum-jerk on a warped clock: zero speed at both ends, sprint early, controlled deceleration late
        return mj(1 - (1 - u) ** EARLY_K)
    return mj(u)


def _peaks(kind):
    """peak |ds/du| and |d2s/du2| of the unit easing (numerical, cached)"""
    if kind in _PK:
        return _PK[kind]
    n = 2000
    s = [ease(kind, i / n) for i in range(n + 1)]
    v = max(abs(s[i + 1] - s[i - 1]) * n / 2 for i in range(1, n))
    a = max(abs(s[i + 1] - 2 * s[i] + s[i - 1]) * n * n for i in range(1, n))
    _PK[kind] = (v, a)
    return _PK[kind]


_PK = {}


def duration(kind, L, T=None):
    vmax, amax, tmin, _ = KINDS[kind]
    pv, pa = _peaks(kind)
    return max(T or 0.0, tmin, pv * L / vmax, math.sqrt(pa * L / amax))


def peak_speed(kind, L, T):
    return _peaks(kind)[0] * L / T


# per-player reaction constants (s above the 0.15 s floor): deterministic, different for every defender
REACT = {"X1": 0.03, "X2": 0.0, "X3": 0.02, "X4": 0.06, "X5": 0.01, "O1": 0.05, "O2": 0.04, "O3": 0.03, "O4": 0.05, "O5": 0.02}


def reaction(pid, k=0, extra=0.0):
    """reaction time after a ball event: floor 0.15 s + player constant + a small per-event jitter (0-40 ms)"""
    h = math.sin((sum(map(ord, pid)) * 12.9898 + k * 78.233)) * 43758.5453
    j = (h - math.floor(h)) * 0.04
    return round(0.15 + REACT.get(pid, 0.03) + j + extra, 3)
