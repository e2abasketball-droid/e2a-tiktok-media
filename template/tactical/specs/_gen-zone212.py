#!/usr/bin/env python3
"""E2A SPORTS - BASKETBALL IQ "HOW TO BEAT A 2-1-2 ZONE" (owner brief 2026-11-30 15:27Z). Original E2A possession.

ONE WING CATCH. FOUR READS. Built on the 2-3 V6 branch architecture (tactical/specs/_gen-zone23-v6.py): one canonical
common state and branches that share it, here as a DECISION TREE with a nested branch:

  common      O1 drives at the right slot (X2 steps up to stop the ball), passes to O2 on the right wing, in the gap
              between the top line (X2) and the bottom line (X5). The defenders are identical in every branch until
              the ball is in the air (first reaction 0.90 s owner; the pass leaves at 0.75 s).
  shoot       X5 STAYS INSIDE (O5 is behind him in the short corner); X2 closes out from the top, late -> O2 three
  dump        X5 CLOSES OUT to the wing; X3 (middle) is held by O4 at the high post and stays -> bounce pass to O5
              moving along the baseline behind X5, finish; X4 rotates across, late
  middle      X5 closes out AND X3 DROPS to take away O5 -> O4 flashes into the free-throw line X3 left -> O2 finds
              O4; nobody collapses -> O4 rises for the jumper (X1 late)
  kick        NESTED in middle (identical until 2.40 s): O4 catches, X1 AND X2 COLLAPSE onto him -> O4 skips it to
              O3 on the left wing (X1's area) -> catch-and-shoot three; X1 closes out late

Coverage (one rule set, kept in every branch): 2-1-2 with X3 as a separate MIDDLE layer at the free-throw line.
  ball at the top: X1/X2 split the top, X2 steps up to stop dribble penetration into his gap;
  ball on the wing: the ball-side top defender (X2) closes out from above; the ball-side low defender (X5) may BUMP
  (close out from below) when X2 is late, and then the middle (X3) must drop to the ball-side block for him;
  ball in the middle: the top two help on the high post only by choice (well-coached teams stay home: read 4 punishes
  OVERHELP, it is not an automatic weakness of every 2-1-2).

Writes tactical/zone212/e2a_zone212.json (canonical model) and tactical/plays/zone212-<branch>.json.
Coordinates (owner): FIBA half court, metres, origin = centre of the attacking baseline, x lateral (negative = LEFT of
the overhead with the basket at the top), y toward half court, basket (0, 1.575, 3.05). Engine: x = -x, t = t + PRE.
  python3 tactical/specs/_gen-zone212.py
"""
import json, math, os, subprocess

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PRE = 0.6
r3 = lambda x: round(x, 3)
E = lambda p: [r3(-p[0]), r3(p[1])]
HOOP = (0.0, 1.575)

# ------------------------------------------------------------------------------------------------ the wing catch (K)
CATCH = {"O1": (1.80, 8.95), "O2": (5.60, 5.70), "O3": (-6.45, 4.40), "O4": (-1.55, 6.75), "O5": (4.40, 1.30),
         "X1": (-1.25, 7.60), "X2": (0.45, 8.60), "X3": (0.55, 5.25), "X4": (-1.60, 2.35), "X5": (1.85, 2.55)}

M = {"start": -PRE, "k0": 0.0, "drive": 0.55, "rel1": 0.75, "react": 0.90, "k": 1.30, "read": 1.40}
BR = {
    "shoot": {"rel": 1.70, "make": 2.80, "end": 3.40},
    "dump": {"rel": 1.55, "catch": 2.05, "lay": 2.72, "make": 3.12, "end": 3.60},
    "middle": {"rel": 1.50, "catch": 2.10, "shot": 2.60, "make": 3.60, "end": 4.10},
    "kick": {"rel": 1.50, "catch": 2.10, "rel2": 2.90, "catch2": 3.55, "shot": 3.95, "make": 5.00, "end": 5.50},
}
NEST = {"kick": ("middle", 2.25)}   # kick = middle until 2.25 s (O4's catch at 2.10 + reaction)


def ramp(p0, p1, prof):
    """knots along p0 -> p1 following a (time, fraction) speed profile: gradual start and stop, no step in speed"""
    return [(t, (r3(p0[0] + (p1[0] - p0[0]) * f), r3(p0[1] + (p1[1] - p0[1]) * f))) for t, f in prof]


COMMON = {
    # O1: dribble from the top into the right slot (attacks X2's gap), stops, passes to the wing
    "O1": [(-PRE, (0.20, 10.60)), (0.0, (0.60, 9.95)), (0.30, (1.30, 9.35)), (0.50, (1.70, 9.03)), (0.65, CATCH["O1"]), (M["react"], CATCH["O1"])],
    # O2: lifts from below the free-throw line extended into the wing gap, hands ready
    "O2": [(-PRE, (6.40, 4.60)), (0.30, (6.40, 4.60)), (0.75, (6.05, 5.10)), (1.25, CATCH["O2"]), (M["k"], CATCH["O2"])],
    "O3": [(-PRE, (-6.50, 4.30)), (M["react"], (-6.47, 4.36))],
    # O4: high post on the left side of the middle defender
    "O4": [(-PRE, (-1.90, 6.80)), (0.0, (-1.80, 6.75)), (0.60, CATCH["O4"]), (M["react"], CATCH["O4"])],
    # O5: right short corner, behind the low defender
    "O5": [(-PRE, (4.50, 1.40)), (M["react"], (4.43, 1.33))],
    "X1": [(-PRE, (-1.80, 7.60)), (0.0, (-1.70, 7.55)), (0.60, CATCH["X1"]), (M["react"], CATCH["X1"])],
    # X2: steps up on O1's inside shoulder (no dribble into the middle)
    "X2": [(-PRE, (1.85, 7.70)), (0.0, (1.60, 7.90)), (0.55, CATCH["X2"]), (M["react"], CATCH["X2"])],
    "X3": [(-PRE, (0.0, 5.50)), (0.0, (0.10, 5.45)), (0.75, (0.50, 5.30)), (M["react"], CATCH["X3"])],
    "X4": [(-PRE, (-2.10, 2.40)), (0.10, (-2.10, 2.40)), (M["react"], CATCH["X4"])],
    "X5": [(-PRE, (2.00, 2.50)), (0.0, (1.95, 2.52)), (M["react"], CATCH["X5"])],
}

X5_END = (4.70, 5.40)   # closeout: O2's inside shoulder, from below
X5_CLOSE = ramp(CATCH["X5"], X5_END, [(0.90, 0), (1.00, 0.025), (1.10, 0.08), (1.20, 0.17), (1.35, 0.33), (1.60, 0.62), (1.85, 0.845), (2.00, 0.955), (2.15, 1.0)])
X2_CLOSE = ramp(CATCH["X2"], (4.88, 6.08), [(0.95, 0), (1.05, 0.02), (1.15, 0.065), (1.30, 0.18), (1.50, 0.38), (1.75, 0.67), (1.95, 0.86), (2.15, 0.965), (2.35, 1.0)])
O4_SPOT = (-0.12, 5.98)
# middle / kick shared part after the reaction (until NEST)
MID = {
    "O1": [(1.00, CATCH["O1"]), (1.15, (1.68, 8.99)), (1.35, (1.15, 9.16)), (1.55, (0.60, 9.34)), (1.75, (0.40, 9.40))],
    "O2": [(1.30, CATCH["O2"])],
    "O3": [(1.30, CATCH["O3"])],
    "O4": [(1.15, CATCH["O4"]), (1.40, (-1.20, 6.45)), (1.70, (-0.45, 6.10)), (1.95, (-0.15, 5.99)), (2.25, O4_SPOT)],
    "O5": [(1.20, CATCH["O5"]), (1.60, (4.05, 1.40)), (1.95, (3.80, 1.45)), (2.25, (3.80, 1.45))],
    "X1": [(1.00, CATCH["X1"]), (1.60, (-1.60, 7.60)), (2.25, (-1.60, 7.60))],
    "X2": [(1.00, CATCH["X2"]), (1.60, (1.10, 7.90)), (2.25, (1.10, 7.90))],
    "X3": [(1.00, CATCH["X3"]), (1.12, (0.60, 5.15)), (1.25, (0.78, 4.85)), (1.40, (1.12, 4.30)), (1.55, (1.60, 3.66)), (1.80, (2.40, 2.62)), (2.00, (2.78, 2.22)), (2.25, (2.88, 2.12))],
    "X4": [(1.30, CATCH["X4"]), (2.05, (-0.40, 2.10)), (2.25, (-0.40, 2.10))],
    "X5": X5_CLOSE + [(2.25, X5_END)],
}

BRANCH = {
    "shoot": {
        "O1": MID["O1"] + [(3.40, (0.40, 9.40))],
        "O2": [(3.40, CATCH["O2"])],
        "O3": [(3.40, CATCH["O3"])],
        "O4": [(3.40, CATCH["O4"])],
        "O5": [(1.90, CATCH["O5"]), (2.40, (3.55, 1.45)), (3.40, (3.55, 1.45))],     # steps in to rebound
        "X1": [(1.00, CATCH["X1"]), (1.60, (-1.70, 7.50)), (2.30, (-2.20, 7.50)), (3.40, (-2.20, 7.50))],
        "X2": X2_CLOSE + [(3.40, (4.88, 6.08))],   # closes out from the top, late (he had stepped up to stop O1)
        "X3": [(1.00, CATCH["X3"]), (1.50, (1.20, 5.00)), (2.20, (1.50, 4.70)), (3.40, (1.50, 4.70))],
        "X4": [(1.00, CATCH["X4"]), (1.50, (-1.10, 2.30)), (2.90, (-0.60, 2.00)), (3.40, (-0.60, 2.00))],
        # X5: one show step toward the wing, then back: STAYS INSIDE (O5 behind him)
        "X5": [(1.00, CATCH["X5"]), (1.40, (2.30, 2.90)), (1.90, (2.10, 2.60)), (3.40, (2.10, 2.60))],
    },
    "dump": {
        "O1": MID["O1"] + [(3.60, (0.40, 9.40))],
        "O2": [(3.60, CATCH["O2"])],
        "O3": [(3.60, CATCH["O3"])],
        "O4": [(1.30, CATCH["O4"]), (1.70, (-1.30, 6.40)), (3.60, (-1.30, 6.40))],   # holds X3 at the high post
        # O5: reads X5 leaving, slides along the baseline into the window, catch, two steps, right-hand finish
        "O5": [(1.20, CATCH["O5"]), (1.60, (4.05, 1.40)), (1.92, (3.82, 1.45))]
              + ramp((3.80, 1.45), (1.00, 1.60), [(2.00, 0), (2.10, 0.02), (2.20, 0.075), (2.32, 0.19), (2.45, 0.38), (2.58, 0.62), (2.72, 0.864)])
              + [(2.90, (0.78, 1.60)), (3.10, (0.50, 1.56)), (3.30, (0.42, 1.55)), (3.60, (0.42, 1.55))],
        "X1": [(1.00, CATCH["X1"]), (1.60, (-1.50, 7.40)), (2.40, (-1.90, 7.05)), (3.60, (-1.90, 7.05))],
        "X2": ramp(CATCH["X2"], (1.60, 7.60), [(0.95, 0), (1.10, 0.04), (1.25, 0.14), (1.45, 0.38), (1.65, 0.66), (1.85, 0.88), (2.05, 0.98), (2.20, 1.0)]) + [(3.60, (1.60, 7.60))],
        "X3": [(1.00, CATCH["X3"]), (1.60, (0.90, 4.90)), (2.10, (1.10, 4.50)), (3.60, (1.10, 4.50))],   # held by O4, late
        "X4": ramp(CATCH["X4"], (-0.40, 2.10), [(1.40, 0), (1.52, 0.05), (1.65, 0.18), (1.80, 0.42), (1.95, 0.68), (2.10, 0.88)]) + [(2.30, (-0.10, 2.05)), (2.55, (0.20, 2.00)), (2.85, (0.40, 2.10)), (3.60, (0.40, 2.10))],
        "X5": X5_CLOSE + [(2.25, X5_END), (2.40, (4.62, 5.22)), (2.70, (4.30, 4.40)), (3.10, (4.10, 4.05)), (3.60, (4.10, 4.05))],
    },
}
# middle after the nest point: nobody collapses -> O4 jumper; X1 steps up late
BRANCH["middle"] = {k: list(v) for k, v in MID.items()}
for k, end in (("O1", (0.40, 9.40)), ("O2", CATCH["O2"]), ("O3", CATCH["O3"]), ("O4", O4_SPOT), ("O5", (3.80, 1.45)), ("X4", (-0.40, 2.10)), ("X5", X5_END)):
    BRANCH["middle"][k] += [(5.50, end)]   # held to the kick end: identical knots to KICK (the engine path spline sees the same neighbours)
BRANCH["middle"]["X1"] += [(2.45, (-1.60, 7.60)), (2.90, (-1.00, 7.00)), (5.50, (-1.00, 7.00))]
BRANCH["middle"]["X2"] += [(2.40, (1.10, 7.90)), (2.85, (0.70, 7.10)), (5.50, (0.70, 7.10))]
BRANCH["middle"]["X3"] += [(2.70, (2.88, 2.12)), (2.82, (2.75, 2.25)), (3.20, (1.90, 3.10)), (3.45, (1.75, 3.27)), (5.50, (1.70, 3.30))]
# kick after the nest point: X1 and X2 collapse onto O4; skip pass to O3; X1 closes out late
BRANCH["kick"] = {k: list(v) for k, v in MID.items()}
for k, end in (("O1", (0.40, 9.40)), ("O2", CATCH["O2"]), ("O4", O4_SPOT), ("O5", (3.80, 1.45)), ("X3", (2.88, 2.12)), ("X5", X5_END)):
    BRANCH["kick"][k] += [(5.50, end)]
BRANCH["kick"]["O3"] += [(5.50, CATCH["O3"])]   # O3 holds his spot: catch-and-shoot (identical knots to MIDDLE)
BRANCH["kick"]["X1"] += [(2.40, (-1.48, 7.52)), (2.55, (-1.10, 7.37)), (2.70, (-0.62, 7.22)), (2.83, (-0.30, 7.15)), (2.95, (-0.12, 7.12)), (3.05, (-0.07, 7.11)), (3.13, (-0.10, 7.10)),
                         (3.23, (-0.24, 7.05)), (3.35, (-0.55, 6.94)), (3.48, (-1.05, 6.75)), (3.63, (-1.85, 6.42)), (3.90, (-3.55, 5.65)), (4.08, (-4.50, 5.21)), (4.25, (-5.10, 4.95)), (4.42, (-5.38, 4.83)), (4.60, (-5.47, 4.80)), (5.50, (-5.47, 4.80))]
BRANCH["kick"]["X2"] += [(2.40, (1.00, 7.65)), (2.60, (0.80, 7.05)), (2.75, (0.75, 6.78)), (3.05, (0.75, 6.75)), (3.30, (0.70, 7.10)), (3.70, (0.50, 8.20)),
                         (4.00, (0.45, 8.50)), (5.50, (0.45, 8.50))]
BRANCH["kick"]["X4"] += [(3.05, (-0.40, 2.10)), (3.60, (-1.60, 2.40)), (5.50, (-1.70, 2.45))]

CAUSES_COMMON = {
    "X1": [{"t": -PRE, "cause": "pre-roll: top-left area, the ball arriving at the top"},
           {"t": 0.0, "cause": "O1 dribbles right: X1 sinks toward the middle (O4 at the high post)"}],
    "X2": [{"t": -PRE, "cause": "pre-roll: top-right area, the ball arriving at the top"},
           {"t": 0.0, "cause": "O1 attacks the right slot: X2 steps up to stop the ball"}],
    "X3": [{"t": -PRE, "cause": "pre-roll: middle layer at the free-throw line"},
           {"t": 0.0, "cause": "the ball moves right: X3 shifts ball-side"}],
    "X4": [{"t": -PRE, "cause": "pre-roll: left low area"},
           {"t": 0.0, "cause": "the ball moves right: X4 sinks to the middle of the lane"}],
    "X5": [{"t": -PRE, "cause": "pre-roll: right low area, O5 in the short corner behind him"}],
}
CAUSES_BRANCH = {
    "shoot": {"X1": [{"t": 0.75, "cause": "wing pass in the air: X1 drops back toward O4 / O3"}],
              "X2": [{"t": 0.75, "cause": "wing pass released: X2 closes out from the top, late (he had stepped up to O1)"}],
              "X3": [{"t": 0.75, "cause": "wing pass: X3 shifts to the ball-side high post"}],
              "X4": [{"t": 0.75, "cause": "wing pass: X4 sinks ball-side"}],
              "X5": [{"t": 0.75, "cause": "wing pass: X5 shows a step but STAYS INSIDE (O5 behind him)"}]},
    "dump": {"X1": [{"t": 0.75, "cause": "wing pass: X1 drops toward O4"}],
             "X2": [{"t": 0.75, "cause": "wing pass: X5 takes the wing, X2 sinks into the slot"}],
             "X3": [{"t": 0.75, "cause": "wing pass: X3 stays with O4 at the high post"}, {"t": 1.55, "cause": "dump pass released: X3 turns, late"}],
             "X4": [{"t": 1.30, "cause": "X5 has left the block: X4 starts across"}],
             "X5": [{"t": 0.75, "cause": "wing pass in the air, X2 is late: X5 CLOSES OUT (bump)"}, {"t": 1.55, "cause": "dump pass released: X5 turns to recover"}]},
    "middle": {"X1": [{"t": 0.75, "cause": "wing pass: X1 holds the top-left (O3, O1)"}, {"t": 2.10, "cause": "O4 catches in the middle: X1 steps up, late"}],
               "X2": [{"t": 0.75, "cause": "wing pass: X5 takes the wing, X2 holds the slot with O1"}, {"t": 2.10, "cause": "O4 catches: X2 sinks, late"}],
               "X3": [{"t": 0.75, "cause": "X5 closes out: X3 DROPS to the ball-side block (takes O5 away)"}, {"t": 2.10, "cause": "O4 catches the jumper: X3 recovers up, late"}],
               "X4": [{"t": 1.30, "cause": "X3 has dropped: X4 protects the rim"}],
               "X5": [{"t": 0.75, "cause": "wing pass in the air, X2 is late: X5 CLOSES OUT (bump)"}]},
    "kick": {"X1": [{"t": 0.75, "cause": "wing pass: X1 holds the top-left (O3, O1)"}, {"t": 2.10, "cause": "O4 catches in the middle: X1 COLLAPSES onto him (overhelp)"},
                    {"t": 2.90, "cause": "skip pass released: X1 closes out to O3, late"}],
             "X2": [{"t": 0.75, "cause": "wing pass: X5 takes the wing, X2 holds the slot with O1"}, {"t": 2.10, "cause": "O4 catches: X2 COLLAPSES onto him (overhelp)"},
                    {"t": 2.90, "cause": "skip pass released: X2 recovers to O1"}],
             "X3": [{"t": 0.75, "cause": "X5 closes out: X3 DROPS to the ball-side block (takes O5 away)"}],
             "X4": [{"t": 1.30, "cause": "X3 has dropped: X4 protects the rim"}, {"t": 2.90, "cause": "skip pass released: X4 slides toward the weak side, late"}],
             "X5": [{"t": 0.75, "cause": "wing pass in the air, X2 is late: X5 CLOSES OUT (bump)"}]},
}

KEYS_COMMON = [("K0", 0.0, "O1 at the top; 2-1-2 set: two up, one middle, two low"),
               ("K1", 0.55, "O1 has attacked the right slot: X2 stepped up to stop him"),
               ("K2", 0.75, "wing pass released O1 -> O2 (the branch point: the defense decides while the ball is in the air)"),
               ("K3", 1.30, "O2 catches on the right wing, in the gap between X2 and X5")]
KEYS_BRANCH = {
    "shoot": [("S1", 1.75, "X5 stayed inside, X2 is late: O2 releases the three"), ("S2", 2.85, "the ball goes in")],
    "dump": [("D1", 1.55, "X5 closes out: O2 releases the bounce pass behind him"), ("D2", 2.05, "O5 catches on the baseline"),
             ("D3", 2.72, "O5 takes off; X4 rotating, late"), ("D4", 3.12, "the ball goes in")],
    "middle": [("M1", 1.50, "X3 has dropped onto O5: O2 passes to O4 at the free-throw line"), ("M2", 2.10, "O4 catches in the middle"),
               ("M3", 2.60, "nobody collapses: O4 releases the jumper"), ("M4", 3.60, "the ball goes in")],
    "kick": [("K4", 2.10, "O4 catches in the middle (same as MIDDLE)"), ("K5", 2.90, "X1 and X2 collapsed: O4 skips it to O3"),
             ("K6", 3.55, "O3 catches on the left wing"), ("K7", 3.95, "O3 releases the three; X1 closing out late")],
}


def join(common, branch):
    out = list(common)
    last = out[-1][0]
    return out + [p for p in branch if p[0] > last + 1e-9]


def lerp(tr, t):
    if t <= tr[0][0]:
        return tr[0][1]
    for (t0, p0), (t1, p1) in zip(tr, tr[1:]):
        if t0 <= t <= t1:
            u = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            return (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u)
    return tr[-1][1]


def smooth(tr, w=0.16, step=0.04):
    """moving average of the piecewise-linear path (window w): velocity changes spread over w, so no step in speed
    (a defender starting from a stance accelerates over ~0.16 s instead of one frame); stops longer than w are kept"""
    t0, t1 = tr[0][0], tr[-1][0]
    n = int(round((t1 - t0) / step))
    out = []
    for k in range(n + 1):
        t = t0 + k * step
        ss = [lerp(tr, min(t1, max(t0, t + (j / 8 - 0.5) * w))) for j in range(9)]
        p = (sum(q[0] for q in ss) / 9, sum(q[1] for q in ss) / 9)
        if out and math.dist(out[-1][1], p) < 0.002:
            if len(out) >= 2 and math.dist(out[-2][1], p) < 0.002:
                out[-1] = (r3(t), out[-1][1])
                continue
        out.append((r3(t), (r3(p[0]), r3(p[1]))))
    if out[-1][0] < t1:
        out.append((r3(t1), out[-1][1]))
    return out


def tracks(br, raw=False):
    tr = {pid: join(COMMON[pid], BRANCH[br][pid]) for pid in COMMON}
    return tr if raw else {pid: smooth(v) for pid, v in tr.items()}


def et(t):
    return r3(t + PRE)


ST = lambda f, a, b: {"type": "stance", "from": et(a), "to": et(b), "face": f}
FACE = lambda f, a, b: {"type": "face", "from": et(a), "to": et(b), "face": f}


def ball_events(br):
    b = BR[br]
    ev = [{"type": "hold", "player": "O1", "from": 0, "to": et(M["drive"]), "dribble": True, "hand": 1},
          {"type": "hold", "player": "O1", "from": et(M["drive"]), "to": et(M["rel1"])},
          {"type": "pass", "from": "O1", "to": "O2", "t0": et(M["rel1"]), "t1": et(M["k"]), "style": "chest", "eyes": 0.25}]
    if br == "shoot":
        ev += [{"type": "hold", "player": "O2", "from": et(M["k"]), "to": et(b["rel"])},
               {"type": "shot", "player": "O2", "t0": et(b["rel"]), "t1": et(b["make"]), "make": True, "side": 1}]
    elif br == "dump":
        ev += [{"type": "hold", "player": "O2", "from": et(M["k"]), "to": et(b["rel"])},
               {"type": "pass", "from": "O2", "to": "O5", "t0": et(b["rel"]), "t1": et(b["catch"]), "style": "bounce", "lead": True, "eyes": 0.12},
               {"type": "hold", "player": "O5", "from": et(b["catch"]), "to": et(b["lay"])},
               {"type": "layup", "player": "O5", "t0": et(b["lay"]), "t1": et(b["make"]), "make": True, "hand": 1, "H": 0.42, "glass": [-0.27, 3.42]}]
    else:
        ev += [{"type": "hold", "player": "O2", "from": et(M["k"]), "to": et(b["rel"])},
               {"type": "pass", "from": "O2", "to": "O4", "t0": et(b["rel"]), "t1": et(b["catch"]), "style": "overhead", "arc": 3.0, "eyes": 0.15}]
        if br == "middle":
            ev += [{"type": "hold", "player": "O4", "from": et(b["catch"]), "to": et(b["shot"])},
                   {"type": "shot", "player": "O4", "t0": et(b["shot"]), "t1": et(b["make"]), "make": True, "side": 1, "three": False}]
        else:
            ev += [{"type": "hold", "player": "O4", "from": et(b["catch"]), "to": et(b["rel2"])},
                   {"type": "pass", "from": "O4", "to": "O3", "t0": et(b["rel2"]), "t1": et(b["catch2"]), "style": "overhead", "arc": 2.9, "eyes": 0.15},
                   {"type": "hold", "player": "O3", "from": et(b["catch2"]), "to": et(b["shot"])},
                   {"type": "shot", "player": "O3", "t0": et(b["shot"]), "t1": et(b["make"]), "make": True, "side": 1}]
    return ev


def actions(br):
    b, end = BR[br], BR["kick" if br == "middle" else br]["end"]   # middle and kick share every action end (nested)
    acts = {
        "O1": [FACE("ball", -PRE, end)],
        "O2": [FACE("ball", -PRE, 0.6), {"type": "catchReady", "from": et(0.62), "to": et(M["k"] + 0.05), "face": "O1"}, FACE("rim", M["k"] + 0.1, end)],
        "O3": [FACE("ball", -PRE, end)], "O4": [FACE("ball", -PRE, end)], "O5": [FACE("ball", -PRE, end)],
        "X1": [ST("ball", -PRE, end)], "X2": [ST("ball", -PRE, end)], "X3": [ST("ball", -PRE, end)],
        "X4": [ST("ball", -PRE, end)], "X5": [ST("ball", -PRE, end)],
    }
    close5 = [ST("ball", -PRE, 0.92), {"type": "closeout", "from": et(0.95), "to": et(1.95), "face": "O2"},
              {"type": "contest", "from": et(1.97), "to": et(2.25), "face": "O2"}]
    if br == "shoot":
        acts["X2"] = [ST("ball", -PRE, 0.95), {"type": "closeout", "from": et(1.0), "to": et(b["rel"] - 0.08), "face": "O2"},
                      {"type": "contest", "from": et(b["rel"] - 0.05), "to": et(b["make"]), "face": "O2"}]
    if br == "dump":
        acts["X5"] = close5[:2] + [{"type": "contest", "from": et(1.97), "to": et(2.2), "face": "O2"}, ST("ball", 2.25, end)]
        acts["O2"][-1] = FACE("O5", M["k"] + 0.05, end)
        acts["O5"] = [FACE("ball", -PRE, 1.5), {"type": "catchReady", "from": et(1.55), "to": et(b["catch"] + 0.05), "face": "O2"}, FACE("rim", b["catch"] + 0.1, end)]
        acts["X4"] = [ST("ball", -PRE, 2.5), {"type": "contest", "from": et(2.55), "to": et(b["make"]), "face": "O5"}, ST("ball", b["make"] + 0.05, end)]
    if br in ("middle", "kick"):
        acts["X5"] = close5 + [ST("ball", 2.3, end)]
        acts["O2"][-1] = FACE("O4", M["k"] + 0.05, end)
        acts["O4"] = [FACE("ball", -PRE, 1.2), {"type": "catchReady", "from": et(1.45), "to": et(b["catch"] + 0.05), "face": "O2"}, FACE("rim", b["catch"] + 0.12, end)]
        acts["O5"] = [FACE("ball", -PRE, 1.5), {"type": "seal", "from": et(1.6), "to": et(2.6), "face": "ball"}, FACE("ball", 2.65, end)]
    if br == "middle":
        acts["X1"] = [ST("ball", -PRE, 2.42), {"type": "contest", "from": et(2.47), "to": et(b["make"]), "face": "O4"}, ST("ball", b["make"] + 0.05, end)]
    if br == "kick":
        acts["O4"][-1] = FACE("rim", b["catch"] + 0.12, 2.55)
        acts["O4"].append(FACE("O3", 2.6, end))
        acts["O3"] = [FACE("ball", -PRE, 2.9), {"type": "catchReady", "from": et(2.95), "to": et(b["catch2"] + 0.05), "face": "O4"}, FACE("rim", b["catch2"] + 0.1, end)]
        acts["X1"] = [ST("ball", -PRE, 3.05), {"type": "closeout", "from": et(3.1), "to": et(3.90), "face": "O3"},
                      {"type": "contest", "from": et(3.92), "to": et(b["make"]), "face": "O3"}]
    return acts


def v33extra(br):
    ex = {"O1": [{"k": "look", "t": et(0.25), "at": "X2", "b": 0.2}, {"k": "look", "t": et(0.5), "at": "O2", "b": 0.18}],
          "O2": [{"k": "look", "t": et(0.3), "at": "ball", "b": 0.2}, {"k": "look", "t": et(M["k"] + 0.06), "at": "X5", "b": 0.14}],
          "X5": [{"k": "look", "t": et(0.2), "at": "ball", "b": 0.2}],
          "X3": [{"k": "look", "t": et(0.2), "at": "ball", "b": 0.2}],
          "O4": [{"k": "look", "t": et(0.3), "at": "ball", "b": 0.2}],
          "O5": [{"k": "look", "t": et(0.4), "at": "ball", "b": 0.2}]}
    if br == "shoot":
        ex["O2"].append({"k": "look", "t": et(M["k"] + 0.2), "at": "rim", "b": 0.12})
    if br == "dump":
        ex["O2"].append({"k": "look", "t": et(1.42), "at": "O5", "b": 0.1})
        ex["O5"].append({"k": "look", "t": et(1.05), "at": "X5", "b": 0.12})
        ex["O5"].append({"k": "look", "t": et(1.45), "at": "ball", "b": 0.12})
    if br in ("middle", "kick"):
        ex["O4"].append({"k": "look", "t": et(1.15), "at": "X3", "b": 0.12})
        ex["O4"].append({"k": "look", "t": et(1.40), "at": "ball", "b": 0.12})
        ex["O2"].append({"k": "look", "t": et(1.38), "at": "O4", "b": 0.1})
        ex["X3"].append({"k": "look", "t": et(1.0), "at": "O5", "b": 0.12})
    if br == "middle":
        ex["O4"].append({"k": "look", "t": et(2.25), "at": "rim", "b": 0.12})
    if br == "kick":
        ex["O4"].append({"k": "look", "t": et(2.27), "at": "X1", "b": 0.1})
        ex["O4"].append({"k": "look", "t": et(2.7), "at": "O3", "b": 0.1})
    return ex


ZONE = {"type": "2-1-2", "variant": "half-court 2-1-2; X3 is a separate MIDDLE layer at the free-throw line (higher than a 2-3 centre)",
        "areas": {"X1": "top-left: the top / left slot and the left wing above the free-throw line extended",
                  "X2": "top-right: the top / right slot and the right wing above the free-throw line extended (closes out from above)",
                  "X3": "middle: the free-throw line and the high post; drops to the ball-side block when the low defender bumps out",
                  "X4": "left low: left block, short corner, the rim from the weak side",
                  "X5": "right low: right block and short corner; bumps out to the wing when X2 is late"}}

PLAYERS = [{"id": "O1", "team": "O", "role": "Initial ball handler: attacks the right slot, makes the wing entry, then safety at the top"},
           {"id": "O2", "team": "O", "role": "Right-wing decision maker: catches in the wing gap and reads X5 / X3"},
           {"id": "O3", "team": "O", "role": "Weak-side perimeter threat (left wing): the KICK option"},
           {"id": "O4", "team": "O", "role": "High-post player: holds X3, flashes into the middle when X3 drops (MIDDLE), kicks out (KICK)"},
           {"id": "O5", "team": "O", "role": "Interior / short-corner threat: the DUMP option behind X5"},
           {"id": "X1", "team": "X", "zone": "top-left", "role": "Upper-left defender"},
           {"id": "X2", "team": "X", "zone": "top-right", "role": "Upper-right defender (wing closeout from above)"},
           {"id": "X3", "team": "X", "zone": "middle", "role": "Middle defender (free-throw line / high post)"},
           {"id": "X4", "team": "X", "zone": "left low", "role": "Lower-left defender"},
           {"id": "X5", "team": "X", "zone": "right low", "role": "Lower-right defender (the one who chooses on the wing catch)"}]


def play(br):
    b = BR[br]
    dur = r3(b["end"] + PRE)
    tr = {}
    for pid, pts in tracks(br).items():
        tr[pid] = [[et(t), *E(p)] + (["fly"] if i == 0 else []) for i, (t, p) in enumerate(pts)]
    marks = {"start": 0.0, "end": dur, "k0": et(0), "drive": et(M["drive"]), "rel1": et(M["rel1"]), "catch1": et(M["k"]), "read": et(M["read"]),
             **{k: et(v) for k, v in b.items() if k != "end"}}
    return {"id": f"zone212-{br}", "title": f"E2A How to beat a 2-1-2 zone ({br.upper()})", "duration": dur, "concept": "zone-offense-212-wing",
            "kitSet": "iq", "source": "Original E2A 5v5 possession (owner brief 2026-11-30 15:27Z).",
            "squareUp": True, "catchV2": 2, "handBallClear": True, "v33": "compile", "realism": 3, "v4": True, "motionTune": {"capLeg": 0.93},
            "lookChain": True, "zone": ZONE, "canonical": "tactical/zone212/e2a_zone212.json", "players": PLAYERS, "tracks": tr, "ball": ball_events(br),
            "marks": marks, "actions": actions(br), "claims": [], "screens": [],
            "coords": {"system": "repo (engine)", "owner_to_engine": f"x = -owner x, y = owner y, t = owner t + {PRE}", "basket": [0, 1.575]},
            "v33extra": v33extra(br), "notes": [f"Generated by tactical/specs/_gen-zone212.py (branch {br})."]}


def sample_engine(play_path, owner_times):
    out = subprocess.run(["npx", "tsx", "scripts/sample-play-positions.mts", play_path, *[str(et(t)) for t in owner_times]],
                         cwd=T, capture_output=True, text=True, check=True).stdout
    raw = {float(k): v for k, v in json.loads(out).items()}
    return {t: raw[float(et(t))] for t in owner_times}


def kf_rows(keys, sampled):
    rows = []
    for k, t, what in keys:
        row = {"k": k, "t": t, "what": what, "players": {}}
        for pid in COMMON:
            ex, ey, vx, vy = sampled[t][pid]
            row["players"][pid] = {"pos": [r3(-ex), r3(ey)], "root_velocity": [r3(-vx), r3(vy)], "speed": r3(math.hypot(vx, vy))}
        rows.append(row)
    return rows


if __name__ == "__main__":
    os.makedirs(os.path.join(T, "tactical", "zone212"), exist_ok=True)
    paths = {}
    for br in BR:
        paths[br] = os.path.join(T, "tactical", "plays", f"zone212-{br}.json")
        json.dump(play(br), open(paths[br], "w"), indent=1)
    branches = {}
    for br in BR:
        branches[br] = {
            "play": f"tactical/plays/zone212-{br}.json", "timeline_owner_s": BR[br], "parent": NEST.get(br, ("common", M["react"]))[0],
            "branches_from_owner_s": NEST.get(br, ("common", M["react"]))[1],
            "defensive_condition": {"shoot": "X5 stays inside (O5 behind him); X2 closes out from the top, late",
                                    "dump": "X5 closes out to the wing; X3 stays with O4 at the high post; X4 rotates across, late",
                                    "middle": "X5 closes out AND X3 drops onto O5; nobody collapses on O4",
                                    "kick": "as MIDDLE, then X1 and X2 both collapse onto O4 (overhelp)"}[br],
            "offensive_decision": {"shoot": "catch-and-shoot three from the right wing", "dump": "bounce pass to O5 on the baseline behind X5, right-hand finish",
                                   "middle": "chest pass to O4 at the free-throw line, face up, jumper",
                                   "kick": "skip pass from O4 to O3 on the left wing, catch-and-shoot three"}[br],
            "keyframes": kf_rows(KEYS_BRANCH[br], sample_engine(paths[br], [k[1] for k in KEYS_BRANCH[br]])),
            "tracks_owner": {k: [[r3(t), [r3(p[0]), r3(p[1])]] for t, p in v] for k, v in tracks(br).items()},
            "ball_events_engine_s": ball_events(br), "defensive_causes": {x: CAUSES_COMMON[x] + CAUSES_BRANCH[br][x] for x in CAUSES_COMMON}}
    can = {
        "schema": "e2a-tactical-play/2-branches-nested", "id": "e2a_zone212", "episode": "How to beat a 2-1-2 zone: ONE WING CATCH. FOUR READS.",
        "status": "CANONICAL (owner brief 2026-11-30 15:27Z). Every render, replay and graphic is generated from this file.",
        "originality": "Original E2A 5v5 situation. Teaching concept from a public social-media breakdown (wing entry, four reads); no copied graphics, layout, captions, voice or edit.",
        "coordinates": {"system": "owner", "origin": "centre of the attacking baseline", "x": "negative = LEFT of the overhead (basket at the top)",
                        "y": "metres toward half court", "hoop": [0, 1.575, 3.05], "engine_mapping": "engine x = -owner x, engine y = owner y, engine t = owner t + engine_offset_s",
                        "engine_offset_s": PRE},
        "zone": ZONE, "players": PLAYERS, "catch_state_K3": {k: list(v) for k, v in CATCH.items()},
        "common": {"name": "zone212_wing_entry", "until_owner_s": M["k"], "first_reaction_owner_s": M["react"], "timeline_owner_s": M,
                   "keyframes": kf_rows(KEYS_COMMON, sample_engine(paths["shoot"], [k[1] for k in KEYS_COMMON])),
                   "tracks_owner": {k: [[r3(t), [r3(p[0]), r3(p[1])]] for t, p in v] for k, v in COMMON.items()},
                   "identical_in_every_branch": "players identical until the first defensive reaction (0.90 s, the wing pass is in the air); ball events identical until the wing catch (1.30 s)"},
        "decision_tree": {"STATE_A_wing_entry": {"X5 stays inside": "READ 1 SHOOT", "X5 closes out": "STATE_B"},
                          "STATE_B_low_defender_closes": {"X3 stays at the high post": "READ 2 DUMP", "X3 drops onto O5": "STATE_C"},
                          "STATE_C_middle_drops": {"pass to O4, nobody collapses": "READ 3 MIDDLE (jumper)", "X1 + X2 collapse onto O4": "READ 4 KICK (nested, from 2.40 s)"}},
        "branches": {f"zone212_read_{k}": v for k, v in branches.items()},
        "honesty": "Teaching model of ONE wing-entry situation. A well-drilled 2-1-2 can deny the wing, front the post, or keep the top defenders home; every read is conditional on what the defense does, never automatic.",
    }
    json.dump(can, open(os.path.join(T, "tactical", "zone212", "e2a_zone212.json"), "w"), indent=1)
    print("wrote", *paths.values(), "tactical/zone212/e2a_zone212.json")
