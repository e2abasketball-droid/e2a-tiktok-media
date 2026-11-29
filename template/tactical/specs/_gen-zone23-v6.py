#!/usr/bin/env python3
"""E2A SPORTS - PRODUCTION V6.0 "THE 2-3 ZONE BREAKER" (owner brief 2026-11-28 22:55Z). Original E2A possession.

ONE common 5v5 situation (ball at the top, the big flashes to the free-throw line, entry pass, catch, square up) and
THREE independent canonical branches that all start from the SAME common state (identical tracks and ball events up to
the decision moment), never one continuous possession:
  zone23v6-shoot   X4 (middle of the back line) STAYS LOW, the top two close late   -> O4 shoots the jumper
  zone23v6-dump    X4 STEPS UP to the catch, X5 stays home on the corner shooter    -> O4 dumps it to O5 behind X4
  zone23v6-kick    X4 steps up AND X5 COLLAPSES onto O5 (takes the dump away)        -> O4 kicks it to O2 in the corner
plus a short intro play
  zone23v6-perimeter  the ball swings around the outside and the zone simply shifts (no advantage): "the mistake"

This file is the single source of truth. It writes
  tactical/zone23v6/e2a_zone23_v6.json        canonical model: common state, three branches, keyframes, causes, corrections
  tactical/plays/zone23v6-<branch>.json        the engine plays every shot, replay and graphic uses

Coordinates (owner, as in the brief): FIBA half court, metres, origin = centre of the attacking baseline, x lateral
(negative = LEFT of the overhead with the basket at the top), y toward half court, basket (0, 1.575, 3.05).
Engine mapping (same as Shuffle Cut / Basketball IQ 02): engine x = -owner x, engine y = owner y, engine t = owner t + PRE.

The brief's position table is "an illustrative static moment": we use it as the HIGH-POST CATCH state (K3), the moment
the decision is read. Departures are logged in corrections_log (O2 corner, O5 mirrored, X1/X2 0.2 m narrower).

Coaching basis (principles only, nothing copied; see produccion/zone23-v6/03-research.md):
  - a 2-3 zone has two defenders high and three low; the gap between the top two and the free-throw line is the
    classic soft spot (Coach's Clipboard "Attacking the 2-3 zone"; The Hoops Geek "2-3 zone defense")
  - a high-post catch forces the middle of the back line to choose: step up (opens the space behind him) or stay low
    (gives the short jumper); when the low line pinches in to cover the dump, the perimeter opens (Teach Hoops,
    "Attacking a 2-3 zone"; FIBA WABC coaching manuals, zone offence principles: occupy the gaps, high-low, short corner)
  python3 tactical/specs/_gen-zone23-v6.py
"""
import json, math, os, subprocess

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PRE = 0.6
r3 = lambda x: round(x, 3)
E = lambda p: [r3(-p[0]), r3(p[1])]
HOOP = (0.0, 1.575)

# ------------------------------------------------------------------------------------------------ brief table (K3 = catch)
BRIEF = {"O1": (0.00, 10.80), "O2": (6.55, 5.00), "O3": (-6.55, 5.00), "O4": (0.25, 6.10), "O5": (-2.70, 2.20),
         "X1": (-2.15, 8.20), "X2": (2.15, 8.20), "X3": (-4.30, 3.35), "X4": (0.00, 3.25), "X5": (4.30, 3.35)}
CATCH = {**BRIEF, "O2": (6.95, 1.90), "O5": (2.70, 2.20), "X1": (-1.957, 8.399), "X2": (1.962, 8.411)}  # X1/X2: engine sample at K3 (mid-drop)
XB = {"X1": (-1.97, 8.30), "X2": (1.97, 8.31)}   # X1/X2 at the end of their drop (1.65 s), where every branch starts

# ------------------------------------------------------------------------------------------------ owner timeline
M = {"start": -PRE, "k0": 0.0, "o1_set": 0.35, "flash": 0.15, "rel1": 1.05, "k3": 1.50, "square": 1.85, "read": 1.65}
BR = {
    "shoot": {"rel": 2.15, "make": 3.05, "end": 3.75},
    "dump": {"rel": 2.40, "catch": 2.80, "lay": 3.20, "make": 3.60, "end": 4.30},
    "kick": {"rel": 2.60, "catch": 3.25, "shot": 3.60, "make": 4.65, "end": 5.25},
}

# ------------------------------------------------------------------------------------------------ COMMON tracks (owner)
# each list: (owner t, (x, y)); two equal consecutive points = a stop. Common part ends at K3 (+ the square-up hold).
COMMON = {
    # O1: dribbles into the top, stops, holds, passes into the high post, then relocates one step (safety)
    "O1": [(-PRE, (0.95, 11.45)), (0.0, (0.18, 10.90)), (M["o1_set"], CATCH["O1"]), (1.25, CATCH["O1"])],
    # O2: right corner shooter, ready (weight shifts only)
    "O2": [(-PRE, (6.92, 1.95)), (0.0, (6.95, 1.90)), (1.5, CATCH["O2"])],
    # O3: left wing spacer, steps to the ball when it reaches the top
    "O3": [(-PRE, (-6.70, 4.70)), (0.0, (-6.62, 4.85)), (0.5, CATCH["O3"]), (1.5, CATCH["O3"])],
    # O4: from the left block, flashes HIGH into the gap between the top two, decelerates, jump-stops facing the ball
    "O4": [(-PRE, (-2.30, 2.70)), (M["flash"], (-2.25, 2.78)), (0.62, (-1.30, 4.30)), (1.02, (-0.05, 5.70)),
           (1.38, CATCH["O4"]), (1.5, CATCH["O4"])],
    # O5: right short corner / low block (the dump target), alive
    "O5": [(-PRE, (2.85, 2.05)), (0.0, (2.78, 2.12)), (0.6, CATCH["O5"]), (1.5, CATCH["O5"])],
    # X1 / X2: split the ball at the top (too much attention on the ball), drop a step on the entry pass
    # (their drop runs 1.20 -> 1.65: at the catch K3 they are still dropping; the branches start from their 1.65 stop XB)
    "X1": [(-PRE, (-1.35, 9.30)), (0.0, (-1.55, 9.05)), (0.55, (-1.92, 8.68)), (1.20, (-1.92, 8.68)), (1.65, XB["X1"])],
    "X2": [(-PRE, (1.60, 9.35)), (0.0, (1.75, 9.05)), (0.55, (1.94, 8.70)), (1.20, (1.94, 8.70)), (1.65, XB["X2"])],
    # X3: protects the left block while O4 is there; when O4 flashes out of his area he drifts out toward O3
    "X3": [(-PRE, (-3.70, 3.00)), (0.0, (-3.72, 3.02)), (0.32, (-3.72, 3.02)), (1.20, CATCH["X3"]), (1.5, CATCH["X3"])],
    # X4: middle of the back line: one step up when the flash starts, then holds (eyes on the ball)
    "X4": [(-PRE, (0.15, 2.95)), (0.0, (0.10, 3.00)), (0.32, (0.10, 3.00)), (0.85, CATCH["X4"]), (1.5, CATCH["X4"])],
    # X5: right low: between O5 and the corner, shades toward the corner when the ball reaches the top
    "X5": [(-PRE, (4.00, 2.95)), (0.0, (4.05, 3.00)), (0.52, (4.05, 3.00)), (1.10, CATCH["X5"]), (1.5, CATCH["X5"])],
}
K3 = M["k3"]

# ------------------------------------------------------------------------------------------------ BRANCH tracks (after K3)
BRANCH = {
    "shoot": {
        "O1": [(1.60, CATCH["O1"]), (2.45, (-0.55, 10.55)), (3.75, (-0.55, 10.55))],
        "O2": [(3.75, CATCH["O2"])],
        "O3": [(3.75, CATCH["O3"])],
        "O4": [(3.75, CATCH["O4"])],                                  # shot from the spot (square-up done by the engine)
        "O5": [(2.2, CATCH["O5"]), (2.75, (2.20, 2.05)), (3.75, (2.20, 2.05))],   # steps in to rebound position
        "X1": [(1.68, XB["X1"]), (2.55, (-1.15, 7.45)), (3.75, (-1.10, 7.40))],
        "X2": [(1.70, XB["X2"]), (2.50, (1.10, 7.25)), (3.75, (1.05, 7.20))],   # late closeout from above
        "X3": [(1.75, CATCH["X3"]), (2.45, (-3.95, 3.10)), (3.75, (-3.95, 3.10))],
        "X4": [(1.68, CATCH["X4"]), (2.15, (0.12, 3.68)), (2.85, (0.0, 3.30)), (3.75, (0.0, 3.30))],  # STAYS LOW (one show step, no closeout)
        "X5": [(1.72, CATCH["X5"]), (2.40, (3.95, 3.15)), (3.75, (3.95, 3.15))],
    },
    "dump": {
        "O1": [(1.60, CATCH["O1"]), (2.45, (-0.55, 10.55)), (4.30, (-0.55, 10.55))],
        "O2": [(4.30, CATCH["O2"])],
        "O3": [(4.30, CATCH["O3"])],
        "O4": [(4.30, CATCH["O4"])],
        # O5: reads X4 leaving, steps into the space behind him, target hands, catch, gather, right-hand finish
        "O5": [(1.85, CATCH["O5"]), (2.05, (2.55, 2.24)), (2.40, (1.85, 2.36)), (2.80, (1.52, 2.32)),
               (3.20, (0.80, 2.10)), (3.45, (0.62, 1.92)), (3.95, (1.10, 1.40)), (4.30, (1.10, 1.40))],
        "X1": [(1.75, XB["X1"]), (2.60, (-1.55, 7.70)), (4.30, (-1.55, 7.70))],
        "X2": [(1.72, XB["X2"]), (2.60, (1.45, 7.60)), (4.30, (1.45, 7.60))],
        "X3": [(2.55, CATCH["X3"]), (3.35, (-2.30, 2.55)), (4.30, (-2.15, 2.45))],     # late weak-side help
        "X4": [(1.65, CATCH["X4"]), (1.85, (-0.08, 3.45)), (2.20, (-0.52, 4.38)), (2.42, (-0.66, 4.62)), (2.85, (-0.66, 4.62)),
               (3.62, (-0.20, 3.55)), (4.30, (-0.20, 3.55))],  # STEPS UP (left of O4's passing angle)
        "X5": [(1.80, CATCH["X5"]), (2.30, (3.95, 3.12)), (2.58, (3.95, 3.12)), (2.85, (3.72, 3.01)), (3.30, (2.68, 2.53)), (3.62, (2.38, 2.42)), (4.30, (2.38, 2.42))],  # stays home, late
    },
    "kick": {
        "O1": [(1.60, CATCH["O1"]), (2.45, (-0.55, 10.55)), (5.25, (-0.55, 10.55))],
        "O2": [(2.65, CATCH["O2"]), (3.15, (6.90, 2.05)), (5.25, (6.90, 2.05))],     # hands ready, small step up to the catch
        "O3": [(5.25, CATCH["O3"])],
        "O4": [(5.25, CATCH["O4"])],
        "O5": [(1.85, CATCH["O5"]), (2.40, (2.35, 2.05)), (5.25, (2.35, 2.05))],    # seals, X5 arrives on top of him
        "X1": [(1.75, XB["X1"]), (2.60, (-1.55, 7.70)), (5.25, (-1.55, 7.70))],
        "X2": [(1.72, XB["X2"]), (2.60, (1.45, 7.60)), (2.75, (1.45, 7.60)), (3.60, (2.05, 7.10)), (5.25, (2.05, 7.10))],
        "X3": [(2.02, CATCH["X3"]), (3.20, (-2.25, 2.70)), (5.25, (-2.25, 2.70))],
        "X4": [(1.65, CATCH["X4"]), (1.85, (-0.08, 3.45)), (2.20, (-0.52, 4.38)), (2.42, (-0.66, 4.62)), (2.90, (-0.66, 4.62)),
               (3.55, (-0.10, 3.50)), (5.25, (-0.10, 3.50))],
        # X5: COLLAPSES onto O5 (takes the dump away), then closes out to the corner after the kick: late
        "X5": [(1.68, CATCH["X5"]), (1.90, (4.10, 3.26)), (2.30, (2.95, 2.98)), (2.55, (2.55, 2.85)), (2.75, (2.55, 2.85)),
               (3.00, (2.85, 2.76)), (3.45, (4.30, 2.42)), (3.80, (5.35, 2.20)), (4.10, (5.80, 2.12)), (5.25, (5.80, 2.12))],
    },
}

CAUSES_COMMON = {
    "X1": [{"t": -PRE, "cause": "pre-roll: top-left area, pressure on the ball arriving at the top"},
           {"t": 0.15, "cause": "O4 flashes and O1 holds at the top: X1 settles between the ball and O3 (left wing)"},
           {"t": 1.05, "cause": "entry pass released: drops a step toward the high post"}],
    "X2": [{"t": -PRE, "cause": "pre-roll: top-right area, pressure on the ball arriving at the top"},
           {"t": 0.15, "cause": "O1 sets at the top: settles in the top-right gap"},
           {"t": 1.05, "cause": "entry pass released: drops a step toward the high post"}],
    "X3": [{"t": -PRE, "cause": "pre-roll: left low area, O4 on the left block"},
           {"t": 0.15, "cause": "O4 flashes out of his area: drifts out toward O3 on the left wing"}],
    "X4": [{"t": -PRE, "cause": "pre-roll: middle of the back line"},
           {"t": 0.15, "cause": "O4 flashes high: one step up, talks"}],
    "X5": [{"t": -PRE, "cause": "pre-roll: right low area (O5 short corner, O2 corner)"},
           {"t": 0.35, "cause": "ball set at the top: shades toward the corner shooter"}],
}
CAUSES_BRANCH = {
    "shoot": {"X1": [{"t": 1.50, "cause": "O4 catches at the free-throw line: closes from above, late"}],
              "X2": [{"t": 1.50, "cause": "O4 catches: closes from above, late (the shot is already up)"}],
              "X3": [{"t": 1.50, "cause": "ball at the high post: sinks one step"}],
              "X4": [{"t": 1.50, "cause": "O4 catches: X4 shows one step but STAYS LOW (guards O5 behind him)"}],
              "X5": [{"t": 1.50, "cause": "ball at the high post: sinks one step, stays between O5 and O2"}]},
    "dump": {"X1": [{"t": 1.50, "cause": "O4 catches: drops toward the high post"}],
             "X2": [{"t": 1.50, "cause": "O4 catches: drops toward the high post"}],
             "X3": [{"t": 2.40, "cause": "dump pass released: rotates across from the weak side, late"}],
             "X4": [{"t": 1.50, "cause": "O4 catches facing the rim: X4 STEPS UP to take the jumper away"},
                    {"t": 2.80, "cause": "O5 catches behind him: recovers toward the rim"}],
             "X5": [{"t": 1.50, "cause": "O4 catches: one step, stays home on the corner shooter O2"},
                    {"t": 2.40, "cause": "dump pass released: rotates to O5, late"}]},
    "kick": {"X1": [{"t": 1.50, "cause": "O4 catches: drops toward the high post"}],
             "X2": [{"t": 1.50, "cause": "O4 catches: drops toward the high post"},
                    {"t": 2.60, "cause": "kick pass released: turns and drifts toward the ball side (too far to help)"}],
             "X3": [{"t": 1.85, "cause": "X4 has left the back line: X3 sinks to protect the rim"}],
             "X4": [{"t": 1.50, "cause": "O4 catches facing the rim: X4 STEPS UP to take the jumper away"},
                    {"t": 2.60, "cause": "kick pass released: recovers toward the rim"}],
             "X5": [{"t": 1.50, "cause": "X4 steps up and O5 is alone behind him: X5 COLLAPSES onto O5 (takes the dump away)"},
                    {"t": 2.60, "cause": "kick pass released: closes out to the corner, late"}]},
}

KEYS_COMMON = [("K0", 0.0, "O1 brings the ball to the top; the 2-3 set: two high, three low"),
               ("K1", 0.62, "O4 flashing from the left block into the gap between X1 and X2"),
               ("K2", 1.05, "entry pass released O1 -> O4 (between the top two)"),
               ("K3", 1.50, "O4 catches at the free-throw line (the brief's position table)"),
               ("K4", 1.85, "O4 squared up to the rim, reading the middle defender X4 (decision point)")]
KEYS_BRANCH = {
    "shoot": [("A1", 2.15, "X4 stayed low, the top two late: O4 releases the jumper"), ("A2", 3.05, "the ball goes in")],
    "dump": [("B1", 2.40, "X4 has stepped up: O4 releases the bounce pass to O5 behind him"), ("B2", 2.80, "O5 catches in the space behind X4"),
             ("B3", 3.20, "O5 releases the right-hand finish")],
    "kick": [("C1", 2.55, "X5 has collapsed onto O5: the dump is gone"), ("C2", 2.60, "O4 releases the kick-out to O2"),
             ("C3", 3.25, "O2 catches in the corner, shooting-ready"), ("C4", 3.60, "O2 releases the three; X5 still closing out")],
}


def join(common, branch):
    """all common points (they end at a stop at K3, or at 1.65 for X1/X2), then the branch points after the last one"""
    out = list(common)
    if out[-1][0] < K3 - 1e-9:
        out.append((K3, out[-1][1]))
    last = out[-1][0]
    return out + [p for p in branch if p[0] > last + 1e-9]


def tracks(br):
    return {pid: join(COMMON[pid], BRANCH[br][pid]) for pid in COMMON}


def lerp_track(tr, t):
    if t <= tr[0][0]:
        return tr[0][1]
    for (t0, p0), (t1, p1) in zip(tr, tr[1:]):
        if t0 <= t <= t1:
            u = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            return (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u)
    return tr[-1][1]


def et(t):
    return r3(t + PRE)


ST = lambda f, a, b: {"type": "stance", "from": et(a), "to": et(b), "face": f}
FACE = lambda f, a, b: {"type": "face", "from": et(a), "to": et(b), "face": f}


def ball_events(br):
    b = BR[br]
    ev = [{"type": "hold", "player": "O1", "from": 0, "to": et(M["o1_set"]), "dribble": True, "hand": 1},
          {"type": "hold", "player": "O1", "from": et(M["o1_set"]), "to": et(M["rel1"])},
          {"type": "pass", "from": "O1", "to": "O4", "t0": et(M["rel1"]), "t1": et(K3), "style": "chest", "eyes": 0.25}]
    if br == "shoot":
        ev += [{"type": "hold", "player": "O4", "from": et(K3), "to": et(b["rel"])},
               {"type": "shot", "player": "O4", "t0": et(b["rel"]), "t1": et(b["make"]), "make": True, "side": 1}]
    elif br == "dump":
        ev += [{"type": "hold", "player": "O4", "from": et(K3), "to": et(b["rel"])},
               {"type": "pass", "from": "O4", "to": "O5", "t0": et(b["rel"]), "t1": et(b["catch"]), "style": "bounce", "ballistic": True, "lead": True, "eyes": 0.12},
               {"type": "hold", "player": "O5", "from": et(b["catch"]), "to": et(b["lay"])},
               {"type": "layup", "player": "O5", "t0": et(b["lay"]), "t1": et(b["make"]), "make": True, "hand": 1, "H": 0.42, "glass": [-0.27, 3.42]}]
    else:
        ev += [{"type": "hold", "player": "O4", "from": et(K3), "to": et(b["rel"])},
               {"type": "pass", "from": "O4", "to": "O2", "t0": et(b["rel"]), "t1": et(b["catch"]), "style": "overhead", "arc": 2.9, "eyes": 0.15},
               {"type": "hold", "player": "O2", "from": et(b["catch"]), "to": et(b["shot"])},
               {"type": "shot", "player": "O2", "t0": et(b["shot"]), "t1": et(b["make"]), "make": True, "side": 1}]
    return ev


def actions(br):
    b, end = BR[br], BR[br]["end"]
    acts = {
        "O1": [FACE("ball", -PRE, end)],
        "O2": [FACE("ball", -PRE, end)],
        "O3": [FACE("ball", -PRE, end)],
        "O4": [FACE("O1", -PRE, M["rel1"] - 0.2), {"type": "catchReady", "from": et(M["rel1"] - 0.15), "to": et(K3 + 0.05), "face": "O1"},
               FACE("rim", K3 + 0.1, end)],
        "O5": [FACE("ball", -PRE, end)],
        "X1": [ST("ball", -PRE, end)], "X2": [ST("ball", -PRE, end)], "X3": [ST("ball", -PRE, end)],
        "X4": [ST("ball", -PRE, end)], "X5": [ST("ball", -PRE, end)],
    }
    if br == "shoot":
        acts["X2"] = [ST("ball", -PRE, b["rel"] - 0.1), {"type": "contest", "from": et(b["rel"] - 0.05), "to": et(b["make"]), "face": "O4"}]
    if br == "dump":
        acts["X4"] = [ST("ball", -PRE, 2.0), {"type": "contest", "from": et(2.05), "to": et(2.8), "face": "O4"}, ST("ball", 2.85, end)]
        acts["O4"][-1] = FACE("rim", K3 + 0.1, 2.22)
        acts["O4"].append(FACE("O5", 2.25, end))
        acts["O5"] = [FACE("ball", -PRE, 2.3), {"type": "catchReady", "from": et(2.4), "to": et(b["catch"] + 0.05), "face": "O4"}, FACE("rim", b["catch"] + 0.1, end)]
        acts["X5"] = [ST("ball", -PRE, 3.05), {"type": "contest", "from": et(3.1), "to": et(b["make"]), "face": "O5"}]
    if br == "kick":
        acts["X4"] = [ST("ball", -PRE, 2.0), {"type": "contest", "from": et(2.05), "to": et(2.85), "face": "O4"}, ST("ball", 2.9, end)]
        acts["O4"][-1] = FACE("rim", K3 + 0.1, 2.25)
        acts["O4"].append(FACE("O2", 2.3, end))
        acts["O2"] = [FACE("ball", -PRE, 2.6), {"type": "catchReady", "from": et(2.7), "to": et(b["catch"] + 0.05), "face": "O4"}, FACE("rim", b["catch"] + 0.1, end)]
        acts["O5"] = [FACE("ball", -PRE, 1.9), {"type": "seal", "from": et(1.95), "to": et(2.8), "face": "ball"}, FACE("ball", 2.85, end)]
        acts["X5"] = [ST("ball", -PRE, 2.65), {"type": "closeout", "from": et(2.7), "to": et(3.6), "face": "O2"},
                      {"type": "contest", "from": et(3.62), "to": et(b["make"]), "face": "O2"}]
    return acts


def v33extra(br):
    ex = {"O4": [{"k": "look", "t": et(0.35), "at": "O1", "b": 0.25}, {"k": "look", "t": et(K3 + 0.18), "at": "rim", "b": 0.18},
                 {"k": "look", "t": et(M["read"] + 0.02), "at": "X4", "b": 0.15}],
          "O1": [{"k": "look", "t": et(0.5), "at": "O4", "b": 0.2}],
          "X4": [{"k": "look", "t": et(0.4), "at": "O4", "b": 0.2}, {"k": "look", "t": et(1.1), "at": "ball", "b": 0.2}],
          "X1": [{"k": "look", "t": et(0.2), "at": "ball", "b": 0.2}], "X2": [{"k": "look", "t": et(0.2), "at": "ball", "b": 0.2}],
          "O5": [{"k": "look", "t": et(0.6), "at": "ball", "b": 0.2}], "O2": [{"k": "look", "t": et(0.4), "at": "ball", "b": 0.2}]}
    if br == "dump":
        ex["O4"].append({"k": "look", "t": et(2.2), "at": "O5", "b": 0.12})
        ex["O5"].append({"k": "look", "t": et(1.75), "at": "X4", "b": 0.12})
        ex["O5"].append({"k": "look", "t": et(2.3), "at": "ball", "b": 0.12})
    if br == "kick":
        ex["O4"].append({"k": "look", "t": et(2.15), "at": "O5", "b": 0.1})
        ex["O4"].append({"k": "look", "t": et(2.42), "at": "O2", "b": 0.1})
        ex["X5"] = [{"k": "look", "t": et(1.7), "at": "O5", "b": 0.12}, {"k": "look", "t": et(2.65), "at": "ball", "b": 0.1}]
    return ex


ZONE = {"type": "2-3", "variant": "half-court 2-3; X4 is the MIDDLE of the back line (brief roles)",
        "areas": {"X1": "top-left: the ball at the top / left wing, the left side of the free-throw line",
                  "X2": "top-right: the ball at the top / right wing, the right side of the free-throw line",
                  "X3": "left low: left block, left short corner, left corner",
                  "X4": "middle low: the rim and the lane; steps up only when the high post must be stopped",
                  "X5": "right low: right block, right short corner, right corner"}}

PLAYERS = [{"id": "O1", "team": "O", "role": "Entry guard: brings the ball to the top, passes into the high post, safety"},
           {"id": "O2", "team": "O", "role": "Right-corner shooter: keeps X5 honest, the KICK option"},
           {"id": "O3", "team": "O", "role": "Left-wing spacer: keeps X1/X3 occupied, safety outlet"},
           {"id": "O4", "team": "O", "role": "High-post receiver and decision-maker: flashes to the free-throw line, catches, reads X4"},
           {"id": "O5", "team": "O", "role": "Interior finisher (right short corner / block): the DUMP option behind X4"},
           {"id": "X1", "team": "X", "zone": "top-left", "role": "Upper-left zone defender"},
           {"id": "X2", "team": "X", "zone": "top-right", "role": "Upper-right zone defender"},
           {"id": "X3", "team": "X", "zone": "left low", "role": "Lower-left zone defender"},
           {"id": "X4", "team": "X", "zone": "middle low", "role": "Central back-line defender (the one who has to choose)"},
           {"id": "X5", "team": "X", "zone": "right low", "role": "Lower-right zone defender"}]


def play(br):
    b = BR[br]
    dur = r3(b["end"] + PRE)
    tr = {}
    for pid, pts in tracks(br).items():
        wps = []
        for i, (t, p) in enumerate(pts):
            w = [et(t), *E(p)]
            if i == 0:
                w.append("fly")
            wps.append(w)
        tr[pid] = wps
    marks = {"start": 0.0, "end": dur, "k0": et(0), "flash": et(M["flash"]), "rel1": et(M["rel1"]), "catch": et(K3), "square": et(M["square"]),
             "read": et(M["read"]), **{k: et(v) for k, v in b.items() if k != "end"}}
    return {"id": f"zone23v6-{br}", "title": f"E2A 2-3 Zone Breaker V6 ({br.upper()})", "duration": dur, "concept": "zone-offense-23-high-post",
            "kitSet": "iq", "source": "Original E2A 5v5 possession (owner brief 2026-11-28 22:55Z, PRODUCTION V6.0).",
            "squareUp": True, "catchV2": 2, "handBallClear": True, "v33": "compile", "realism": 3, "v4": True, "motionTune": {"capLeg": 0.93},
            "zone": ZONE, "canonical": "tactical/zone23v6/e2a_zone23_v6.json", "players": PLAYERS, "tracks": tr, "ball": ball_events(br),
            "marks": marks, "actions": actions(br), "claims": [], "screens": [],
            "coords": {"system": "repo (engine)", "owner_to_engine": f"x = -owner x, y = owner y, t = owner t + {PRE}", "basket": [0, 1.575]},
            "v33extra": v33extra(br), "notes": [f"Generated by tactical/specs/_gen-zone23-v6.py (branch {br})."]}


# ------------------------------------------------------------------------------------------------ intro: the perimeter swing
PERIM = {  # owner; 2.6 s: O1 -> O3 (left wing), the zone shifts left; O3 -> O1 back to the top, the zone shifts back. Nothing.
    "O1": [(-PRE, (0.40, 10.95)), (0.0, (0.30, 10.85)), (0.25, (0.30, 10.85)), (0.95, (-0.35, 10.55)), (1.45, (-0.35, 10.55)), (2.30, (0.05, 10.80)), (2.6, (0.05, 10.80))],
    "O2": [(-PRE, (6.95, 1.90)), (2.6, (6.95, 1.90))],
    "O3": [(-PRE, (-6.70, 4.70)), (0.0, (-6.65, 4.85)), (0.55, (-6.55, 5.10)), (2.6, (-6.55, 5.10))],
    "O4": [(-PRE, (-2.30, 2.70)), (2.6, (-2.30, 2.70))],
    "O5": [(-PRE, (2.85, 2.05)), (2.6, (2.85, 2.05))],
    "X1": [(-PRE, (-1.35, 9.30)), (0.25, (-1.35, 9.30)), (0.95, (-4.75, 6.40)), (1.45, (-4.75, 6.40)), (2.30, (-1.50, 9.10)), (2.6, (-1.50, 9.10))],
    "X2": [(-PRE, (1.60, 9.35)), (0.30, (1.60, 9.35)), (1.00, (-0.40, 8.40)), (1.50, (-0.40, 8.40)), (2.30, (1.70, 9.10)), (2.6, (1.70, 9.10))],
    "X3": [(-PRE, (-3.70, 3.00)), (0.35, (-3.70, 3.00)), (1.00, (-4.50, 3.80)), (1.50, (-4.50, 3.80)), (2.30, (-3.70, 3.05)), (2.6, (-3.70, 3.05))],
    "X4": [(-PRE, (0.15, 2.95)), (0.35, (0.15, 2.95)), (1.00, (-1.20, 2.75)), (1.50, (-1.20, 2.75)), (2.30, (0.10, 3.00)), (2.6, (0.10, 3.00))],
    "X5": [(-PRE, (4.00, 2.95)), (0.35, (4.00, 2.95)), (1.05, (2.30, 2.70)), (1.55, (2.30, 2.70)), (2.35, (4.00, 3.00)), (2.6, (4.00, 3.00))],
}


def perimeter_play():
    dur = r3(2.6 + PRE)
    tr = {pid: [[et(t), *E(p)] + (["fly"] if i == 0 else []) for i, (t, p) in enumerate(pts)] for pid, pts in PERIM.items()}
    ball = [{"type": "hold", "player": "O1", "from": 0, "to": et(0.25)},
            {"type": "pass", "from": "O1", "to": "O3", "t0": et(0.25), "t1": et(0.85), "style": "chest", "eyes": 0.25},
            {"type": "hold", "player": "O3", "from": et(0.85), "to": et(1.55)},
            {"type": "pass", "from": "O3", "to": "O1", "t0": et(1.55), "t1": et(2.30), "style": "chest", "eyes": 0.25},
            {"type": "hold", "player": "O1", "from": et(2.30), "to": dur}]
    acts = {p: [FACE("ball", -PRE, 2.6)] for p in ("O1", "O2", "O3", "O4", "O5")}
    acts.update({p: [ST("ball", -PRE, 2.6)] for p in ("X1", "X2", "X3", "X4", "X5")})
    acts["O3"] = [FACE("ball", -PRE, 0.5), {"type": "catchReady", "from": et(0.6), "to": et(0.9), "face": "O1"}, FACE("ball", 0.95, 2.6)]
    acts["O1"] = [FACE("ball", -PRE, 2.0), {"type": "catchReady", "from": et(2.0), "to": et(2.35), "face": "O3"}, FACE("ball", 2.4, 2.6)]
    return {"id": "zone23v6-perimeter", "title": "E2A 2-3 Zone Breaker V6 (intro: the perimeter swing, no advantage)", "duration": dur,
            "concept": "zone-offense-23-high-post", "kitSet": "iq", "source": "Original E2A (owner brief 2026-11-28 22:55Z).",
            "squareUp": True, "catchV2": 2, "handBallClear": True, "v33": "compile", "realism": 3, "v4": True, "motionTune": {"capLeg": 0.93},
            "zone": ZONE, "players": PLAYERS, "tracks": tr, "ball": ball, "actions": acts, "claims": [], "screens": [],
            "marks": {"start": 0.0, "end": dur, "rel1": et(0.25), "c1": et(0.85), "rel2": et(1.55), "c2": et(2.30)},
            "notes": ["Intro only: the ball goes around the outside and the zone shifts with it (no advantage)."]}


def sample_engine(play_path, owner_times):
    out = subprocess.run(["npx", "tsx", "scripts/sample-play-positions.mts", play_path, *[str(et(t)) for t in owner_times]],
                         cwd=T, capture_output=True, text=True, check=True).stdout
    raw = {float(k): v for k, v in json.loads(out).items()}
    return {t: raw[float(et(t))] for t in owner_times}


def kf_rows(keys, sampled, label_branch):
    rows = []
    for k, t, what in keys:
        row = {"k": k, "t": t, "what": what, "players": {}}
        for pid in COMMON:
            ex, ey, vx, vy = sampled[t][pid]
            row["players"][pid] = {"pos": [r3(-ex), r3(ey)], "root_velocity": [r3(-vx), r3(vy)], "speed": r3(math.hypot(vx, vy))}
        rows.append(row)
    return rows


if __name__ == "__main__":
    os.makedirs(os.path.join(T, "tactical", "zone23v6"), exist_ok=True)
    paths = {}
    for br in BR:
        p = play(br)
        paths[br] = os.path.join(T, "tactical", "plays", f"zone23v6-{br}.json")
        json.dump(p, open(paths[br], "w"), indent=1)
    pp = perimeter_play()
    json.dump(pp, open(os.path.join(T, "tactical", "plays", "zone23v6-perimeter.json"), "w"), indent=1)
    common_kf = kf_rows(KEYS_COMMON, sample_engine(paths["shoot"], [k[1] for k in KEYS_COMMON]), "common")
    branches = {}
    for br in BR:
        branches[br] = {
            "play": f"tactical/plays/zone23v6-{br}.json", "timeline_owner_s": BR[br],
            "defensive_condition": {"shoot": "X4 stays low (guards the space behind him); X1/X2 close from above, late",
                                    "dump": "X4 steps up to the catch; X5 stays home on the corner shooter; X3 is on the weak side, late",
                                    "kick": "X4 steps up; X5 collapses onto O5 (takes the dump away); nobody is left in the corner"}[br],
            "offensive_decision": {"shoot": "short jumper from the free-throw line", "dump": "bounce pass to O5 behind X4, right-hand finish",
                                   "kick": "overhead kick-out to O2 in the right corner, catch-and-shoot three (X5 late)"}[br],
            "teaching_line": {"shoot": "When the middle defender stays low and the top doesn't close, take the jumper.",
                              "dump": "If the middle defender steps up, punish the space behind him.",
                              "kick": "When the wing defender collapses, find the shooter outside."}[br],
            "keyframes": kf_rows(KEYS_BRANCH[br], sample_engine(paths[br], [k[1] for k in KEYS_BRANCH[br]]), br),
            "tracks_owner": {k: [[r3(t), [r3(p[0]), r3(p[1])]] for t, p in v] for k, v in tracks(br).items()},
            "ball_events_engine_s": ball_events(br), "defensive_causes": {x: CAUSES_COMMON[x] + CAUSES_BRANCH[br][x] for x in CAUSES_COMMON}}
    can = {
        "schema": "e2a-tactical-play/2-branches", "id": "e2a_zone23_v6", "episode": "The 2-3 Zone Breaker: SHOOT, DUMP, KICK",
        "status": "CANONICAL (owner brief 2026-11-28 22:55Z). Every render, replay and graphic is generated from this file.",
        "originality": "Original E2A 5v5 situation. Teaching concept only (high-post reads vs a 2-3); no copied graphics, layout, captions, voice or edit.",
        "coordinates": {"system": "owner", "origin": "centre of the attacking baseline", "x": "negative = LEFT of the overhead (basket at the top)",
                        "y": "metres toward half court", "hoop": [0, 1.575, 3.05], "units": "player centres",
                        "engine_mapping": "engine x = -owner x, engine y = owner y, engine t = owner t + engine_offset_s", "engine_offset_s": PRE},
        "zone": ZONE, "players": PLAYERS,
        "anchors_brief_catch_state": {k: list(v) for k, v in BRIEF.items()},
        "catch_state_K3": {k: list(v) for k, v in CATCH.items()},
        "common": {"name": "zone23_common_state", "until_owner_s": K3, "decision_owner_s": M["square"], "timeline_owner_s": M,
                   "keyframes": common_kf, "tracks_owner": {k: [[r3(t), [r3(p[0]), r3(p[1])]] for t, p in v] for k, v in COMMON.items()},
                   "identical_in_every_branch": "tracks and ball events are byte-identical up to K3 (1.50 s); the validator checks the dumps frame by frame up to the first branch reaction (1.65 s)"},
        "branches": {f"zone23_read_{k}": v for k, v in branches.items()},
        "corrections_log": [
            {"date": "2026-11-28", "what": "brief table used as the catch state (K3)", "change": "the table puts O4 already at the free-throw line, which is the decision moment; the common play starts earlier (O4 on the left block, flash, entry pass) and arrives EXACTLY at the table at K3, except the three changes below"},
            {"date": "2026-11-28", "what": "O2 (6.55, 5.00) -> (6.95, 1.90), right corner", "change": "at (6.55, 5.00) O2 is a wing above the free-throw line extended: in a 2-3 that spot belongs to the top defender X2, so X5 collapsing would not open him. In the corner he is X5's responsibility: X5's inward slide is exactly what leaves him open (Branch C), and an X5 that stays home is what keeps the dump open (Branch B). Behind the corner three (0.35 m outside the 6.60 m line, 0.55 m from the sideline)"},
            {"date": "2026-11-28", "what": "O5 (-2.70, 2.20) -> (2.70, 2.20), mirrored to the right short corner", "change": "the dump and the kick must be the SAME defender's dilemma: with O5 on X5's side, X5 either stays with the corner (dump open behind X4) or collapses onto O5 (kick open). On the left, X5 would have to cross the lane (~5 m) to take the dump away: not physically possible in the decision time"},
            {"date": "2026-11-28", "what": "X1/X2 (+-2.15, 8.20) -> (+-1.95, 8.30)", "change": "0.22 m narrower: at the catch they have just dropped a step toward the high post after the entry pass (a zone that does not react at all would be 'stationary cones'). The entry lane is still open between them"}],
        "honesty": "This is a teaching model of ONE high-post situation. A well-drilled 2-3 can deny the flash, front the high post or rotate in time; the reads (shoot / dump / kick) are conditional on what the defense does, never automatic.",
    }
    json.dump(can, open(os.path.join(T, "tactical", "zone23v6", "e2a_zone23_v6.json"), "w"), indent=1)
    print("wrote", *paths.values(), "zone23v6-perimeter.json and tactical/zone23v6/e2a_zone23_v6.json")
