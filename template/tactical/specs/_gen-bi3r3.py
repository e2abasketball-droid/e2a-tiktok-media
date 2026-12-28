#!/usr/bin/env python3
"""E2A Basketball IQ - BASELINE OUT-OF-BOUNDS: ONE ACTION, THREE READS (owner master prompt 2026-12-04, thread
"Producir video Baseline Out-of-Bounds Breakdown"). Short name: bi3r3.

Reference (Class A = OBSERVED in the supplied 2D tactical board, WhatsApp 2026-12-04 11.57.47, 19.44 s, 60 fps):
  formation: O3 inbounds from the baseline LEFT of the basket; O5 left mid-post; O2 deep left wing; O4 top of the key;
  O1 right wing. Red man-to-man defenders, each next to his man.
  read 1: O5 screens O2's defender; O2 cuts to the rim; O3 -> O2 layup ("pase y bandeja").
  read 2 ("si no"): O2 keeps going through to the right side; O4 then O5 set STAGGERED screens at the top ("bloquean
          seguidos"); O1 runs from the right wing over the top of both screens to the left wing; O3 -> O1 open shot.
  read 3: O5's defender SWITCHES out to cover O1 ("cambia para tapar"); O5 keeps going to the rim ("el cinco continúa")
          and is alone; O3 -> O5 layup.
Class C (E2A design, not in the board): every coordinate and timing, X2's route in read 1 vs reads 2/3, X3 and X4, the
pass styles, footwork. The 5 s throw-in count is respected in every read.

Coordinates (owner): origin = centre of the attacking endline, x lateral (negative = LEFT of the overhead diagram, basket
at the top), y toward half court, basket (0, 1.575). Engine x = -owner x, engine y = owner y, engine t = owner t + PRE.
Writes tactical/plays/bi3r3-r1.json, bi3r3-r2.json, bi3r3-r3.json (+ --events: episodes/bi3r3/baseline_inbound_events.json).
  python3 tactical/specs/_gen-bi3r3.py
"""
import copy, json, math, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PRE = 0.6
END = 6.9
DUR = round(END + PRE, 3)
r3 = lambda x: round(x, 3)
E = lambda p: [r3(-p[0]), r3(p[1])]
et = lambda t: r3(t + PRE)
G = 9.81
H = 0.42
AIR_UP = math.sqrt(2 * H / G)          # 0.293 s take-off -> apex
TK_GAP = 0.41                          # catch -> take-off (FBCV V4 method A, validated: catch lands on the gather step)
D1, D2 = 1.15, 3.15                    # decision 1 (X2 reads O5's screen), decision 2 (X5 stays / switches)

ANCHOR = {"O3": (-3.00, -0.55), "O5": (-3.40, 4.10), "O2": (-5.20, 7.60), "O4": (0.60, 7.20), "O1": (6.30, 4.40),
          "X3": (-3.30, 1.00), "X5": (-2.75, 3.45), "X2": (-4.55, 6.95), "X4": (0.45, 6.20), "X1": (5.55, 4.00)}
S1 = (-4.05, 6.30)      # O5's first screen (on X2, after O2's jab took him up): blind, behind X2
S4 = (1.35, 7.55)       # stagger screen 1 (O4)
S5 = (-2.15, 7.55)      # stagger screen 2 (O5)
C2 = (-1.25, 3.35)      # read 1: O2 catches left of the rim, in stride
C1 = (-6.00, 5.30)      # read 2: O1's catch on the left wing (7.06 m from the basket, behind the arc)
C5 = (-0.75, 3.70)      # read 3: O5 catches on the dive


def finish(catch_t, catch_p, tk_p, rel_p, land_p, stop_p):
    """layup body timing tied to the catch (TK = catch + 0.41; release = TK + 0.293 - 0.035; make = release + 0.40)"""
    tk = catch_t + TK_GAP
    rel = r3(tk + AIR_UP - 0.035)
    land = tk + 2 * AIR_UP
    wps = [(catch_t, catch_p), (r3(tk), tk_p), (r3(tk + AIR_UP), rel_p), (r3(land), land_p), (r3(land + 0.35), stop_p), (END, stop_p)]
    return wps, rel, r3(rel + 0.40)


def accel(poly, t0, t1, p=1.7, n=8):
    """start-at-rest move that ends AT SPEED (a dive out of a screen): position fraction 1.5u^2 - 0.5u^3 (zero speed and
    finite acceleration at the start, 1.5x the mean speed at the end); p is unused (kept for the call signature)"""
    L = [0.0]
    for a_, b_ in zip(poly, poly[1:]):
        L.append(L[-1] + math.dist(a_, b_))
    def at(w):
        d = w * L[-1]
        for i in range(len(poly) - 1):
            if d <= L[i + 1] or i == len(poly) - 2:
                v = 0 if L[i + 1] == L[i] else (d - L[i]) / (L[i + 1] - L[i])
                return (r3(poly[i][0] + v * (poly[i + 1][0] - poly[i][0])), r3(poly[i][1] + v * (poly[i + 1][1] - poly[i][1])))
    return [(r3(t0 + k / n * (t1 - t0)), at(1.5 * (k / n) ** 2 - 0.5 * (k / n) ** 3)) for k in range(n + 1)]


def ease(poly, t0, t1, n=5):
    """start-at-rest / end-at-rest move along a polyline with smoothstep timing (the engine's run spline then has no
    jerk at either end)"""
    L = [0.0]
    for a_, b_ in zip(poly, poly[1:]):
        L.append(L[-1] + math.dist(a_, b_))
    def at(u):
        d = u * L[-1]
        for i in range(len(poly) - 1):
            if d <= L[i + 1] or i == len(poly) - 2:
                v = 0 if L[i + 1] == L[i] else (d - L[i]) / (L[i + 1] - L[i])
                return (r3(poly[i][0] + v * (poly[i + 1][0] - poly[i][0])), r3(poly[i][1] + v * (poly[i + 1][1] - poly[i][1])))
    out = []
    for k in range(n + 1):
        u = k / n
        w = u * u * (3 - 2 * u)
        # invert smoothstep timing: position fraction w at time fraction u
        out.append((r3(t0 + u * (t1 - t0)), at(w)))
    return out


# ---------------------------------------------------------------------------------------------------- shared prefix
def base():
    A = ANCHOR
    return {
        "O3": [(-PRE, (-3.02, -0.60)), (0.0, A["O3"]), (END, A["O3"])],
        "X3": [(-PRE, (-3.27, 1.05)), (0.0, A["X3"]), (END, A["X3"])],
        # O2: holds, jabs UP and OUT (takes X2 high), plants
        "O2": [(-PRE, (-5.15, 7.55)), (0.0, A["O2"]), (0.25, A["O2"]), (0.85, (-5.75, 8.35)), (0.98, (-5.75, 8.35))],
        "X2": [(-PRE, (-4.50, 6.90)), (0.0, A["X2"]), (0.10, A["X2"]), (1.10, (-5.05, 7.65)), (D1, (-5.05, 7.65))],
        # O5: walks up behind X2 and sets the blind screen (one normal step away), stationary 0.90 -> 1.70
        "O5": [(-PRE, (-3.35, 4.05)), (0.0, A["O5"]), (0.05, A["O5"]), (0.52, (-3.70, 5.25)), (0.80, (-3.98, 6.08)), (1.00, S1), (1.78, S1)],
        "X5": [(-PRE, (-2.72, 3.40)), (0.0, A["X5"])] + ease([A["X5"], (-3.40, 4.35), (-4.30, 5.40)], 0.25, 1.12),
        "O4": [(-PRE, (0.62, 7.15)), (0.0, A["O4"]), (0.95, A["O4"])] + ease([A["O4"], S4], 0.95, 1.70, 6)[1:],   # V03: eased set (V02 0.5 s dash left a 0.78 m split, pelvis 0.74 m)
        "X4": [(-PRE, (0.47, 6.15)), (0.0, A["X4"]), (1.20, A["X4"]), (1.95, (0.95, 6.45))],   # V02: slower, shorter step (V01 1.38-1.85 + stance = leg split)
        "O1": [(-PRE, (6.28, 4.35)), (0.0, A["O1"]), (1.25, A["O1"]), (1.55, (6.40, 4.15))],
        "X1": [(-PRE, (5.52, 3.95)), (0.0, A["X1"]), (1.45, A["X1"])],
    }


# O1's run over the top of the stagger (reads 2/3); brush points 0.75 m from each screener
O1_RUN = [(2.05, (5.75, 5.45)), (2.45, (4.35, 7.20)), (2.80, (2.75, 8.40)), (3.06, (1.35, 8.30)), (3.38, (-0.40, 8.75)),
          (3.71, (-2.20, 8.30)), (4.05, (-3.90, 7.50))]
# X1 chases: runs into O4 (contact 3.12), goes over late, then into O5 (contact 3.78): two steps behind
X1_RUN = [(2.10, (5.35, 5.00)), (2.50, (4.05, 6.75)), (2.86, (2.55, 7.75)), (3.12, (1.75, 7.98)), (3.30, (1.62, 8.12)),
          (3.52, (1.10, 8.80)), (3.76, (0.00, 9.00))]
X1_R2 = [(4.02, (-1.25, 8.60)), (4.25, (-2.00, 8.50)), (4.50, (-2.85, 8.55)), (4.78, (-3.85, 7.85)), (5.08, (-4.45, 7.20)),
         (5.38, (-5.00, 6.60)), (5.62, (-5.15, 6.40)), (END, (-5.15, 6.40))]
# O2's continuation through the lane to the right corner (reads 2/3)
O2_CUT = [(1.25, (-5.15, 8.35)), (1.45, (-4.30, 7.85)), (1.65, (-3.50, 6.95))]
O2_THRU = [(1.88, (-2.50, 6.30)), (2.15, (-1.40, 5.00)), (2.45, (-0.20, 3.60)), (2.80, (1.60, 2.40)), (3.20, (3.60, 1.50)),
           (3.55, (5.20, 1.12)), (3.90, (6.20, 1.02)), (4.15, (6.40, 1.00)), (END, (6.40, 1.00))]
# X2 chases the cut, runs into O5 (contact 1.58), plants, goes over the top (same in every read)
X2_CHASE = [(1.38, (-4.92, 7.52)), (1.62, (-4.62, 7.06)), (1.84, (-4.50, 6.98)), (2.05, (-4.15, 7.22)), (2.30, (-3.35, 6.70))]   # V02: softer stop on the screen (V01 deep-squat plant)


def delayed(track, dt, off=(0.0, 0.0), t_from=None):
    out = []
    for t, p in track:
        if t_from is not None and t + dt < t_from:
            continue
        out.append((r3(t + dt), (r3(p[0] + off[0]), r3(p[1] + off[1]))))
    return out


def tracks(read):
    B = base()
    TR = {k: list(v) for k, v in B.items()}
    if read == 1:
        # O2 cuts off O5's screen, inside shoulder, to the rim; catch in stride; left-side layup
        cut = O2_CUT + [(1.90, (-2.60, 5.65)), (2.12, (-1.85, 4.45))]
        fin, rel, make = finish(2.36, C2, (-0.85, 2.60), (-0.62, 2.22), (-0.50, 1.95), (-0.40, 1.55))
        TR["O2"] += cut + fin
        # X2: caught on the screen, trails over the top, late contest from behind
        TR["X2"] += X2_CHASE + [(2.55, (-2.45, 5.35)), (2.88, (-1.75, 4.00)), (3.18, (-1.38, 3.25)), (3.45, (-1.25, 3.00)), (END, (-1.25, 3.00))]
        # O5 holds the screen through the contact, then steps toward the ball (rebound / outlet)
        TR["O5"] += [(1.95, (-3.98, 6.20)), (2.35, (-3.60, 5.95)), (END, (-3.60, 5.95))]
        TR["X5"] += [(D1, (-4.30, 5.40)), ] + ease([(-4.30, 5.40), (-3.35, 4.90)], 2.20, 2.95) + [(END, (-3.35, 4.90))]
        # everybody else is already running read 2's stagger (same play, the pass simply comes earlier)
        TR["O4"] += [(END, S4)]
        TR["X4"] += [(END, (0.95, 6.45))]
        TR["O1"] += O1_RUN[:3] + [(3.10, (2.10, 8.45)), (END, (2.10, 8.45))]
        TR["X1"] += X1_RUN[:3] + [(3.15, (2.00, 7.90)), (END, (2.00, 7.90))]
        TR["O3"] = [(-PRE, (-3.02, -0.60)), (0.0, ANCHOR["O3"]), (2.55, ANCHOR["O3"]), (3.15, (-2.95, 0.20)), (3.80, (-2.75, 0.95)), (END, (-2.75, 0.95))]   # V02: holds the follow-through, then walks in (V01 step = lunge pose)
        TR["X3"] = [(-PRE, (-3.27, 1.05)), (0.0, ANCHOR["X3"]), (2.10, ANCHOR["X3"]), (2.75, (-2.20, 1.55)), (END, (-2.20, 1.55))]
        marks = {"pass": 1.95, "catch": 2.36, "rel": rel, "make": make, "x2_contact": 1.62}
        return TR, marks
    # reads 2 and 3 --------------------------------------------------------------------------------------------------
    TR["O2"] += O2_CUT + O2_THRU
    # X2 is caught on the screen too, then chases O2 through the lane to the corner
    TR["X2"] += X2_CHASE[:3] + [(2.10, (-3.85, 6.80)), (2.30, (-3.00, 6.35)), (2.50, (-2.20, 5.60)), (2.80, (-0.85, 4.20)), (3.12, (1.00, 2.90)), (3.47, (3.00, 2.00)),
                            (3.80, (4.80, 1.55)), (4.15, (5.60, 1.40)), (4.40, (5.75, 1.40)), (END, (5.75, 1.40))]
    TR["O4"] += [(3.30, S4)] + ease([S4, (1.00, 7.95)], 3.30, 4.10, 6)[1:] + [(END, (1.00, 7.95))]          # holds the screen, then spaces at the top
    TR["X4"] += [(END, (0.95, 6.45))]                                           # V02: X4 stays (V01 step back into O4 = pelvis pop 1200 m/s2, leg split)
    TR["O5"] += [(2.20, S1)] + ease([S1, (-3.30, 6.82), (-2.50, 7.33), S5], 2.20, 3.05, 8)[1:]   # V03: eased walk-up, at rest on S5 at 3.0 (V02 4.3 m/s stop locked a 1.1 m stride: pelvis 0.42 m lunge)                                                       # releases (1.70) and walks up to the second screen
    # decision 1: X5 HELPS on O2's cut (steps into the lane in front of him), then recovers to O5 at the stagger
    TR["X5"] += [(D1, (-4.30, 5.40)), (1.40, (-4.05, 5.40)), (1.72, (-3.20, 5.45)), (2.45, (-3.10, 5.45)), (2.95, (-2.35, 6.55))]
    TR["O1"] += O1_RUN
    TR["X1"] += X1_RUN
    if read == 2:
        TR["O5"] += [(4.20, S5)] + ease([S5, (-1.70, 6.95)], 4.30, 5.05, 6) + [(END, (-1.70, 6.95))]   # V03: eased step-down (V02 0.5 s dash = lunge)       # holds through X1's contact, then steps down
        TR["X5"] += [(4.25, (-2.35, 6.55)), (4.60, (-2.05, 6.20)), (END, (-2.05, 6.20))]
        # O1 decelerates into the catch on the left wing (square to the thrower), catch-and-shoot
        TR["O1"] += [(4.40, (-5.25, 6.25)), (4.62, (-5.85, 5.50)), (4.80, C1), (END, C1)]
        TR["X1"] += X1_R2
        TR["O3"] = [(-PRE, (-3.02, -0.60)), (0.0, ANCHOR["O3"]), (4.90, ANCHOR["O3"]), (5.50, (-2.95, 0.20)), (6.15, (-2.75, 0.95)), (END, (-2.75, 0.95))]
        TR["X3"] = [(-PRE, (-3.27, 1.05)), (0.0, ANCHOR["X3"]), (2.60, ANCHOR["X3"]), (3.10, (-2.85, 1.00)), (4.42, (-2.85, 1.00)), (4.58, (-2.80, 1.08)), (5.05, (-2.40, 1.75)), (END, (-2.40, 1.75))]
        marks = {"pass": 4.27, "catch": 4.80, "shot": 5.22, "make": 6.29, "x1_contact1": 3.12, "x1_contact2": 4.18}
        return TR, marks
    # read 3: X5 SWITCHES out on O1 (decision 2); O5 slips to the rim
    TR["X5"] += [(D2, (-2.35, 6.55)), (3.50, (-2.70, 6.95)), (3.80, (-3.30, 6.85)), (4.12, (-4.30, 6.30)), (4.48, (-5.00, 5.55)),
                 (4.80, (-5.25, 5.20)), (END, (-5.25, 5.20))]
    TR["O1"] += [(4.40, (-5.25, 6.25)), (4.62, (-5.85, 5.50)), (4.80, C1), (END, C1)]
    TR["O5"] += [(3.90, S5)] + accel([S5, (-1.95, 7.05), (-1.60, 6.10), (-1.15, 4.90), C5], 3.90, 4.85, 1.45)[1:]   # V03: holds until X5 has left, pivots, accelerates
    fin, rel, make = finish(4.85, C5, (-0.55, 2.90), (-0.42, 2.38), (-0.35, 2.05), (-0.30, 1.65))
    TR["O5"] += fin[1:]
    # X1 is stuck behind the stagger: after the switch he takes O5, two steps late
    TR["X1"] += [(4.35, (-0.70, 7.95)), (4.75, (-0.80, 6.45)), (5.10, (-0.85, 5.05)), (5.40, (-0.75, 4.05)), (5.65, (-0.72, 3.80)), (END, (-0.72, 3.80))]   # V03: two steps behind the slower dive
    TR["O3"] = [(-PRE, (-3.02, -0.60)), (0.0, ANCHOR["O3"]), (5.05, ANCHOR["O3"]), (5.65, (-2.95, 0.20)), (6.30, (-2.75, 0.95)), (END, (-2.75, 0.95))]
    TR["X3"] = [(-PRE, (-3.27, 1.05)), (0.0, ANCHOR["X3"]), (2.60, ANCHOR["X3"]), (3.10, (-2.85, 1.00)), (4.55, (-2.85, 1.00)), (4.71, (-2.75, 1.08)), (5.23, (-2.05, 1.70)), (END, (-2.05, 1.70))]
    marks = {"pass": 4.43, "catch": 4.85, "rel": rel, "make": make, "x1_contact1": 3.12, "switch": D2 + 0.3}
    return TR, marks


ST = lambda f, a, b: {"type": "stance", "from": et(a), "to": et(b), "face": f}
FACE = lambda f, a, b: {"type": "face", "from": et(a), "to": et(b), "face": f}
SCR = lambda f, a, b: {"type": "screen", "from": et(a), "to": et(b), "face": f}
# V03: stagger screens hold ONE fixed heading (engine rad), chest square to X1's approach along O1's route (V02 tracked X1
# with the feet planted: hips turned up to 1 rad inside the screen, legs twisted, pelvis 0.72 m)
H_S4, H_S5 = 2.95, 2.35
CR = lambda f, a, b: {"type": "catchReady", "from": et(a), "to": et(b), "face": f}


def settle(pts):
    """the engine draws a natural cubic spline over each run (a run ends at two equal points): a short move followed by a
    long gap would drift and overshoot, so a move into a long gap ends with an explicit stop"""
    out = []
    for i, (t, p) in enumerate(pts):
        if out:
            t0, p0 = out[-1]
            if t - t0 > 0.9 and p != p0 and math.dist(p, p0) < 1.2:
                out.append((r3(t0 + 0.25 + 0.4 * math.dist(p, p0)), p))
        out.append((t, p))
    return out


def engine_tracks(TR):
    out = {}
    for pid, pts in TR.items():
        pts = settle(sorted(pts, key=lambda w: w[0]))
        wps = []
        for i, (t, p) in enumerate(pts):
            if wps and abs(wps[-1][0] - et(t)) < 1e-6:
                continue
            w = [et(t), *E(p)]
            if i == 0:
                w.append("fly")
            wps.append(w)
        out[pid] = wps
    return out


PLAYERS = [
    {"id": "O1", "team": "O", "role": "Right wing: comes off the STAGGER (O4 then O5) to the left wing - read 2 shooter"},
    {"id": "O2", "team": "O", "role": "Deep left wing: jab, cuts off O5's screen to the rim (read 1); else clears through to the right corner"},
    {"id": "O3", "team": "O", "role": "Inbounder, baseline left of the basket: reads the defence, makes every pass"},
    {"id": "O4", "team": "O", "role": "Top of the key: first screen of the stagger"},
    {"id": "O5", "team": "O", "role": "Left mid-post: screens for O2, then second screen of the stagger; slips to the rim on the switch (read 3)"},
    {"id": "X1", "team": "X", "guards": "O1", "role": "Chases O1 through the stagger, caught by both screens"},
    {"id": "X2", "team": "X", "guards": "O2", "role": "Read 1: runs into O5's screen. Reads 2/3: jumps over the top early and stays attached"},
    {"id": "X3", "team": "X", "guards": "O3", "role": "On the court facing the thrower, hands up"},
    {"id": "X4", "team": "X", "guards": "O4", "role": "Stays home on O4 (basket side)"},
    {"id": "X5", "team": "X", "guards": "O5", "role": "Read 2: stays home under O5. Read 3: SWITCHES out to O1 and leaves O5"},
]


def play(read):
    TR, mk = tracks(read)
    M = dict(mk)
    acts = {
        "O1": [FACE("ball", -PRE, END)],
        "O2": [FACE("ball", -PRE, 0.30), FACE("O3", 0.32, END)],
        "O3": [FACE("O2", -PRE, 1.0), FACE("O1", 1.05, END)],
        "O4": [FACE("ball", -PRE, 0.90), FACE(H_S4, 0.95, 1.70), SCR(H_S4, 1.72, 3.25), FACE("ball", 3.30, END)],
        "O5": [FACE("ball", -PRE, 0.85), SCR("X2", 1.02, 1.78), FACE("ball", 1.75, 2.30)],
        "X1": [ST("O1", -PRE, END)], "X2": [ST("O2", -PRE, END)], "X3": [ST("ball", -PRE, END)],
        "X4": [ST("O4", -PRE, END)], "X5": [ST("O5", -PRE, END)],
    }
    if read == 1:
        acts["O3"] = [FACE("O2", -PRE, M["pass"] + 0.3), FACE("ball", M["pass"] + 0.35, END)]
        acts["O2"] = [FACE("ball", -PRE, 0.30), FACE("O3", 0.32, 1.95), CR("O3", 1.98, M["catch"] + 0.03), FACE("rim", M["catch"] + 0.05, END)]
        acts["O5"] = [FACE("ball", -PRE, 0.85), SCR("X2", 1.02, 1.78), FACE("ball", 1.82, END)]
        acts["X2"] = [ST("O2", -PRE, M["rel"] - 0.25), {"type": "contest", "from": et(M["rel"] - 0.2), "to": et(M["make"]), "face": "O2"}]
        ball = [{"type": "hold", "player": "O3", "from": 0, "to": et(M["pass"]), "pocket": True},
                {"type": "pass", "from": "O3", "to": "O2", "t0": et(M["pass"]), "t1": et(M["catch"]), "style": "overhead", "arc": 2.7, "lead": True, "eyes": 0.3},
                {"type": "hold", "player": "O2", "from": et(M["catch"]), "to": et(M["rel"])},
                {"type": "layup", "player": "O2", "t0": et(M["rel"]), "t1": et(M["make"]), "make": True, "hand": -1, "H": H, "glass": [0.27, 3.42]}]
    elif read == 2:
        acts["O5"] = [FACE("ball", -PRE, 0.85), SCR("X2", 1.02, 1.78), FACE("O1", 1.82, 2.40), FACE(H_S5, 2.45, 3.0), SCR(H_S5, 3.08, 4.20), FACE("ball", 4.25, END)]
        acts["O1"] = [FACE("ball", -PRE, 4.0), CR("O3", 4.05, M["catch"] + 0.03), FACE("rim", M["catch"] + 0.05, END)]
        acts["X1"] = [ST("O1", -PRE, M["shot"] - 0.2), {"type": "contest", "from": et(M["shot"] - 0.15), "to": et(M["shot"] + 0.9), "face": "O1"}]
        ball = [{"type": "hold", "player": "O3", "from": 0, "to": et(M["pass"]), "pocket": True},
                {"type": "pass", "from": "O3", "to": "O1", "t0": et(M["pass"]), "t1": et(M["catch"]), "style": "overhead", "arc": 3.0, "eyes": 0.35},
                {"type": "hold", "player": "O1", "from": et(M["catch"]), "to": et(M["shot"]), "pocket": True},
                {"type": "shot", "player": "O1", "t0": et(M["shot"]), "t1": et(M["make"]), "make": True}]
    else:
        acts["O5"] = [FACE("ball", -PRE, 0.85), SCR("X2", 1.02, 1.78), FACE("O1", 1.82, 2.40), FACE(H_S5, 2.45, 3.0), SCR(H_S5, 3.08, 3.90),
                      CR("O3", 4.05, M["catch"] + 0.03), FACE("rim", M["catch"] + 0.05, END)]
        acts["X5"] = [ST("O5", -PRE, D2), ST("O1", D2 + 0.05, END)]
        acts["X1"] = [ST("O1", -PRE, 3.95), ST("O5", 4.0, M["rel"] - 0.25), {"type": "contest", "from": et(M["rel"] - 0.2), "to": et(M["make"]), "face": "O5"}]
        acts["O3"] = [FACE("O2", -PRE, 1.0), FACE("O1", 1.05, 3.5), FACE("O5", 3.55, M["pass"] + 0.3), FACE("ball", M["pass"] + 0.35, END)]
        ball = [{"type": "hold", "player": "O3", "from": 0, "to": et(M["pass"]), "pocket": True},
                {"type": "pass", "from": "O3", "to": "O5", "t0": et(M["pass"]), "t1": et(M["catch"]), "style": "overhead", "arc": 3.1, "lead": True, "eyes": 0.3},
                {"type": "hold", "player": "O5", "from": et(M["catch"]), "to": et(M["rel"])},
                {"type": "layup", "player": "O5", "t0": et(M["rel"]), "t1": et(M["make"]), "make": True, "hand": -1, "H": H, "glass": [0.27, 3.42]}]
    marks = {k: et(v) for k, v in M.items()}
    marks.update({"start": 0.0, "end": DUR, "d1": et(D1), "d2": et(D2)})
    names = {1: "read 1: O5 screens for O2, O2 cuts to the rim", 2: "read 2: stagger, O1 open on the wing", 3: "read 3: X5 switches, O5 slips to the rim"}
    return {"id": f"bi3r3-r{read}", "title": f"E2A Baseline Out-of-Bounds, three reads - {names[read]}", "duration": DUR,
            "concept": "blob-three-reads", "kitSet": "iq", "garment": "straps",
            "source": "Original E2A 5v5 possession from the owner's reference board (2026-12-04). Class A formation and routes; Class C timings/defence.",
            "squareUp": True, "catchV2": 2, "handBallClear": True, "v33": "compile", "realism": 3, "v4": True, "motionTune": {"capLeg": 0.93},
            "v33look": 2, "v33shotRecover": "relaxed",
            "inbound": {"player": "O3", "release": et(M["pass"]), "limit": round(5.0 + PRE, 3), "margin": 0.5, "count_from": PRE},
            "players": copy.deepcopy(PLAYERS), "tracks": engine_tracks(TR), "ball": ball, "marks": marks, "actions": acts,
            "claims": [], "screens": [], "v33still": {"O3": [[0.0, et(M["pass"] - 0.3)]]},
            "coords": {"system": "repo (engine)", "owner_to_engine": f"x = -owner x, y = owner y, t = owner t + {PRE}", "basket": [0, 1.575]},
            "notes": ["Generated by tactical/specs/_gen-bi3r3.py. Reads share every track before their decision (read1|read2 at "
                      f"owner {D1} s, read2|read3 at owner {D2} s)."]}, M, TR


if __name__ == "__main__":
    out = {}
    for r in (1, 2, 3):
        p, M, TR = play(r)
        path = os.path.join(T, "tactical", "plays", f"bi3r3-r{r}.json")
        json.dump(p, open(path, "w"), indent=1)
        out[r] = (p, M)
        print("wrote", path, json.dumps(M))
    # shared-prefix checks
    for a, b, dt in ((1, 2, D1), (2, 3, D2)):
        ta, tb = out[a][0]["tracks"], out[b][0]["tracks"]
        for pid in ta:
            pa = [w for w in ta[pid] if w[0] < et(dt) - 1e-9]
            pb = [w for w in tb[pid] if w[0] < et(dt) - 1e-9]
            assert pa == pb, f"read {a} vs {b}: {pid} differs before {dt}"
    print("shared prefixes OK")
