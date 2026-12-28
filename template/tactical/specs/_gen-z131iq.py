#!/usr/bin/env python3
"""E2A SPORTS - BASKETBALL IQ "HOW TO BEAT A 1-3-1 ZONE" (owner brief 2026-11-29 22:45Z). Original E2A possession.

ONE DEFENDER. TWO THREATS. One common 5v5 action (two-guard front, O1 engages the left gap, reversal to O3, O2 runs the
baseline from the left corner to the right corner) and TWO canonical branches that start from the SAME decision state:
  z131iq-corner   X5 STAYS INSIDE on O5 (right block)          -> O3 skips it to O2 in the right corner, three
  z131iq-inside   X5 FLIES OUT to O2 (takes the corner three)   -> O5 steps into the space he left, O3 hits him over the top

Selected defensive coverage (one coherent scheme, written in ZONE below):
  - X1 (top) influences the ball, follows it to a slot; X1 is the first defender on a slot reversal.
  - X2 / X4 (wings) stop the ball at the wings, and stay HIGH on the wings when the ball is at the slots (deny the wing,
    ready to trap a dribble). They do NOT drop to the corners: the corners belong to X5.
  - X3 (middle) owns the high post. He never leaves O4 alone at the free-throw line.
  - X5 (baseline) covers the lane AND both corners, side to side. That is the scheme's trade-off the offense attacks:
    a runner under the zone + an interior threat on the same side = two threats for one defender.
  - Weak-side wing sinks to the weak-side elbow (help + skip-pass watch).

Coordinates (owner): FIBA half court, metres, origin = centre of the attacking baseline, x lateral (negative = LEFT of
the overhead with the basket at the top), y toward half court, basket (0, 1.575, 3.05).
Engine mapping (same as Zone V6 / Shuffle Cut): engine x = -owner x, engine y = owner y, engine t = owner t + PRE.

Coaching basis (principles only; the coach sites are DNS-blocked from this container -> "not live-verified"):
  baseline runner vs the 1-3-1 (bottom defender covers corner to corner), two-guard front vs a one-man top, quick
  reversal, high-post occupation of the middle defender, short-corner / block threat on the runner's side.
  python3 tactical/specs/_gen-z131iq.py
"""
import json, math, os, subprocess

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PRE = 0.6
r3 = lambda x: round(x, 3)
E = lambda p: [r3(-p[0]), r3(p[1])]
HOOP = (0.0, 1.575)

# ------------------------------------------------------------------------------------------------ owner timeline
M = {"start": -PRE, "k0": 0.0, "engage": 0.75, "rel1": 0.90, "run": 0.80, "c1": 1.50, "x1_on": 2.20, "decision": 2.60}
BR = {
    "corner": {"rel": 2.75, "catch": 3.45, "shot": 3.80, "make": 4.80, "end": 5.40},
    "inside": {"x5_out": 2.62, "rel": 3.40, "catch": 4.00, "lay": 4.65, "make": 5.05, "end": 5.30},
}
DEC = M["decision"]

O3C = (3.00, 7.95)      # O3 catch spot (right slot)
O5B = (2.55, 2.45)      # O5 right block
O4H = (0.15, 6.15)      # O4 high post (just above the free-throw line)
CORNER = (6.88, 1.32)   # O2 catch spot: 0.28 m outside the 6.60 m corner line, 0.62 m from the sideline
WING4 = (5.15, 6.45)    # X4 high on the right wing (ball at the slot)
ELB2 = (-2.60, 5.00)    # X2 weak-side elbow

# ------------------------------------------------------------------------------------------------ COMMON tracks (owner)
COMMON = {
    # O1: left slot, dribbles into the gap between X1 and X2 (engage), picks up, reverses to O3, relocates (safety)
    "O1": [(-PRE, (-2.30, 9.20)), (0.0, (-2.60, 8.50)), (M["engage"], (-3.50, 7.70)), (M["rel1"], (-3.50, 7.70)),
           (1.80, (-2.70, 8.60)), (DEC, (-2.70, 8.60))],
    # O2: left corner (ball side), then the baseline run under the zone to the right corner (continuous, decelerates)
    "O2": [(-PRE, (-6.85, 1.45)), (0.0, (-6.90, 1.35)), (M["run"], (-6.90, 1.35)), (1.00, (-6.64, 1.27)), (1.25, (-5.75, 1.05)),
           (1.50, (-4.40, 0.86)), (1.75, (-2.85, 0.76)), (2.15, (-0.30, 0.70)), (2.55, (2.30, 0.79)), (DEC, (2.62, 0.80))],
    # O3: right slot (two-guard front), steps to the catch, catches, squares up and reads
    "O3": [(-PRE, (2.75, 8.55)), (0.0, (2.80, 8.40)), (1.00, (2.90, 8.20)), (M["c1"], O3C), (DEC, O3C)],
    # O4: high post, faces the ball, keeps X3 home
    "O4": [(-PRE, (0.30, 6.40)), (0.0, O4H), (1.60, (0.25, 6.10)), (DEC, (0.25, 6.10))],
    # O5: right block, interior threat on the runner's side (never in O2's running or receiving lane)
    "O5": [(-PRE, (2.70, 2.60)), (0.0, O5B), (DEC, O5B)],
    # X1: top; follows the dribble to the left gap (above O1), then sprints to the reversal and pressures O3 from the top
    "X1": [(-PRE, (-0.80, 9.10)), (0.0, (-1.20, 8.75)), (0.70, (-2.95, 9.05)), (1.05, (-2.95, 9.05)), (1.20, (-2.80, 9.02)), (1.45, (-2.05, 8.90)), (1.75, (-0.50, 8.78)),
           (M["x1_on"], (2.00, 8.80)), (DEC, (2.95, 8.85))],
    # X2: left wing; steps up to stop the dribble, then sinks to the weak-side elbow on the reversal
    "X2": [(-PRE, (-4.30, 5.80)), (0.0, (-4.40, 6.00)), (0.70, (-4.05, 6.75)), (1.10, (-4.05, 6.75)), (1.30, (-3.88, 6.52)), (1.65, (-3.15, 5.65)), (2.05, (-2.68, 5.08)), (2.25, ELB2), (DEC, ELB2)],
    # X3: middle; behind O4 at the high post, shades the ball side, never leaves O4
    "X3": [(-PRE, (0.00, 5.20)), (0.0, (-0.10, 5.25)), (0.70, (-0.70, 5.35)), (1.05, (-0.70, 5.35)), (1.90, (0.45, 5.40)), (DEC, (0.45, 5.40))],
    # X4: right wing; sinks to the weak-side help spot while the ball is left, then takes his high wing spot on the reversal
    "X4": [(-PRE, (4.30, 5.90)), (0.0, (4.40, 6.00)), (0.75, (3.00, 5.20)), (0.95, (3.00, 5.20)), (1.15, (3.18, 5.31)), (1.45, (3.98, 5.80)), (1.80, (4.85, 6.30)), (2.10, WING4), (DEC, WING4)],
    # X5: baseline; to the ball-side short corner (O2), then tracks the runner under the basket: at the decision he is
    # between O5 (block) and O2 (arriving at the corner)
    "X5": [(-PRE, (-1.40, 1.90)), (0.0, (-2.00, 1.90)), (0.70, (-4.00, 1.90)), (1.00, (-3.90, 1.85)), (1.45, (-2.60, 1.62)),
           (1.85, (-0.90, 1.56)), (2.20, (0.45, 1.64)), (DEC, (1.25, 1.78))],
}

# ------------------------------------------------------------------------------------------------ BRANCH tracks (after DEC)
O2_REST = [(2.95, (4.85, 0.96)), (3.20, (6.15, 1.14)), (3.40, (6.73, 1.27)), (3.55, CORNER)]
BRANCH = {
    "corner": {
        "O1": [(5.40, (-2.70, 8.60))],
        "O2": O2_REST + [(5.40, CORNER)],
        "O3": [(5.40, O3C)],
        "O4": [(5.40, (0.25, 6.10))],
        "O5": [(2.90, O5B), (3.10, (2.45, 2.35)), (3.80, (2.45, 2.35)), (4.30, (1.80, 2.10)), (5.40, (1.80, 2.10))],   # seals X5, then crashes
        "X1": [(2.80, (2.95, 8.85)), (3.30, (2.90, 8.62)), (5.40, (2.90, 8.62))],
        "X2": [(3.20, ELB2), (3.90, (-2.20, 4.50)), (5.40, (-2.20, 4.50))],
        "X3": [(3.10, (0.45, 5.40)), (3.70, (0.70, 5.10)), (5.40, (0.70, 5.10))],
        # X4: stays high on the wing (coverage rule), drops after the skip pass: late
        "X4": [(2.95, WING4), (3.15, (5.20, 6.30)), (3.45, (5.50, 5.30)), (3.80, (5.95, 3.85)), (4.20, (6.25, 2.70)), (4.45, (6.32, 2.48)), (5.40, (6.32, 2.48))],
        # X5: STAYS INSIDE (body on O5), reacts to the skip pass late, closes out: late
        "X5": [(2.85, (1.55, 1.88)), (3.10, (1.75, 1.93)), (3.30, (2.25, 1.73)), (3.50, (3.20, 1.64)), (3.75, (4.55, 1.56)),
               (4.00, (5.45, 1.51)), (4.30, (5.92, 1.50)), (5.40, (5.92, 1.50))],
    },
    "inside": {
        "O1": [(5.30, (-2.70, 8.60))],
        "O2": O2_REST + [(5.30, CORNER)],
        "O3": [(5.30, O3C)],
        "O4": [(3.00, (0.25, 6.10)), (3.30, (0.20, 6.00)), (5.30, (0.20, 6.00))],   # shows hands at the line: X3 must stay
        # O5: reads X5 leaving, steps into the lane behind him, target hands, catch, gather, right-hand finish
        "O5": [(2.90, O5B), (3.08, (2.44, 2.40)), (3.25, (2.12, 2.27)), (3.42, (1.70, 2.10)), (3.62, (1.36, 1.97)), (3.82, (1.18, 1.90)), (4.00, (1.12, 1.88)),
               (4.30, (0.95, 1.86)), (4.65, (0.72, 1.85)), (5.00, (0.50, 1.45)), (5.30, (0.50, 1.45))],
        # catch on the move, 1-2 gather AFTER the catch, finish 0.65 s later (a layup 0.35 s after the catch put the V4
        # gather steps BEFORE the catch: his feet froze during the run and the solver sat him on the floor)
        "X1": [(2.80, (2.95, 8.85)), (3.50, (2.90, 8.65)), (5.30, (2.90, 8.65))],
        # X2: weak-side help, late
        "X2": [(3.55, ELB2), (3.72, (-2.52, 4.93)), (3.92, (-2.10, 4.55)), (4.15, (-1.30, 3.80)), (4.40, (-0.50, 3.00)), (4.75, (-0.20, 2.55)), (5.05, (-0.12, 2.42)), (5.30, (-0.12, 2.42))],
        # X3: one step toward the ball, stays with O4 (his rule)
        "X3": [(3.35, (0.45, 5.40)), (3.75, (0.35, 5.05)), (4.35, (0.35, 5.25)), (5.30, (0.35, 5.25))],
        "X4": [(3.50, WING4), (4.10, (4.92, 6.12)), (5.30, (4.92, 6.12))],
        # X5: FLIES OUT with the runner and takes the corner three away; turns to the pass too late
        "X5": [(2.80, (1.42, 1.73)), (3.00, (1.90, 1.65)), (3.20, (2.80, 1.55)), (3.45, (4.20, 1.46)), (3.70, (5.32, 1.42)),
               (4.00, (5.78, 1.43)), (4.15, (5.78, 1.43)), (4.50, (5.55, 1.52)), (4.85, (5.35, 1.58)), (5.30, (5.35, 1.58))],
    },
}

CAUSES_COMMON = {
    "X1": [{"t": -PRE, "cause": "pre-roll: top of the zone, shades the ball (left slot)"},
           {"t": 0.0, "cause": "O1 dribbles into the left gap: follows him from the top (influences him to the wing)"},
           {"t": 0.90, "cause": "reversal pass released: sprints from the left gap to the ball at the right slot"}],
    "X2": [{"t": -PRE, "cause": "pre-roll: left wing"},
           {"t": 0.0, "cause": "O1 attacks the gap: steps up to stop the ball"},
           {"t": 0.90, "cause": "reversal pass released: ball away -> sinks to the weak-side elbow (help + skip watch)"}],
    "X3": [{"t": -PRE, "cause": "pre-roll: middle, behind O4 at the high post"},
           {"t": 0.0, "cause": "ball moves left: shades the ball side, stays on O4"},
           {"t": 0.90, "cause": "reversal pass released: shades right, stays on O4"}],
    "X4": [{"t": -PRE, "cause": "pre-roll: right wing"},
           {"t": 0.0, "cause": "ball on the far side: sinks to the weak-side help spot"},
           {"t": 0.90, "cause": "reversal pass released: back up to his high wing spot (X1 takes the ball at the slot)"}],
    "X5": [{"t": -PRE, "cause": "pre-roll: baseline, ball-side"},
           {"t": 0.0, "cause": "ball moves to the left: slides to the ball-side short corner (O2 in the left corner)"},
           {"t": 0.80, "cause": "O2 starts the baseline run: tracks him under the basket"}],
}
CAUSES_BRANCH = {
    "corner": {"X1": [{"t": 2.75, "cause": "skip pass released: turns, sinks one step"}],
               "X2": [{"t": 2.75, "cause": "ball skipped to the far corner: sinks one more step"}],
               "X3": [{"t": 2.75, "cause": "ball in the corner: drops one step, O4 still at the line"}],
               "X4": [{"t": 2.75, "cause": "skip pass released over his head: drops from the wing toward the corner, late"}],
               "X5": [{"t": DEC, "cause": "O5 is on the block and the ball is at the slot: STAYS INSIDE (body on O5)"},
                      {"t": 2.75, "cause": "skip pass released: closes out to the corner, late"}]},
    "inside": {"X1": [{"t": 3.35, "cause": "pass released over the top: turns, sinks one step"}],
               "X2": [{"t": 3.35, "cause": "pass released to O5: rotates across from the weak side, late"}],
               "X3": [{"t": 3.35, "cause": "pass released inside: one step toward O5, back to O4 (never leaves the high post)"}],
               "X4": [{"t": 3.35, "cause": "pass released inside: sinks one step from the wing"}],
               "X5": [{"t": DEC, "cause": "O2 is about to reach the corner: FLIES OUT to take the three away"},
                      {"t": 3.35, "cause": "pass released to O5 behind him: turns, too far to recover"}]},
}

KEYS_COMMON = [("K0", 0.0, "the 1-3-1 set: one top, three across the middle, one on the baseline; two-guard front"),
               ("K1", 0.75, "O1 has engaged the left gap: X1 and X2 on the ball, X5 on the ball-side short corner"),
               ("K2", 0.90, "reversal pass released O1 -> O3; O2 already running the baseline"),
               ("K3", 1.50, "O3 catches at the right slot, X1 still recovering"),
               ("K4", DEC, "DECISION: O2 passes the right block, X5 between O5 (block) and O2 (corner)")]
KEYS_BRANCH = {
    "corner": [("A1", 2.75, "X5 stayed on O5: O3 releases the skip pass to the corner"), ("A2", 3.45, "O2 catches behind the corner line"),
               ("A3", 3.80, "O2 releases the three; X5 still closing"), ("A4", 4.80, "the ball goes in")],
    "inside": [("B1", 3.10, "X5 is flying out to the corner"), ("B2", 3.35, "O3 releases the pass over the top to O5"),
               ("B3", 4.00, "O5 catches in the space X5 left"), ("B4", 4.35, "O5 releases the finish")],
}


def join(common, branch, pid=""):
    """common points, then the branch points after DEC. Every runner except O2 (identical in both branches) PLANTS at
    the decision (duplicate point = the end of a clamped spline run), so a branch change can never bend the common part."""
    out = list(common)
    if out[-1][0] < DEC - 1e-9 or pid != "O2":
        out.append((DEC, out[-1][1]))
    last = out[-1][0]
    return out + [p for p in branch if p[0] > last + 1e-9]


def tracks(br):
    return {pid: join(COMMON[pid], BRANCH[br][pid], pid) for pid in COMMON}


def et(t):
    return r3(t + PRE)


ST = lambda f, a, b: {"type": "stance", "from": et(a), "to": et(b), "face": f}
FACE = lambda f, a, b: {"type": "face", "from": et(a), "to": et(b), "face": f}


def ball_events(br):
    b = BR[br]
    ev = [{"type": "hold", "player": "O1", "from": 0, "to": et(M["engage"]), "dribble": True, "hand": -1},
          {"type": "hold", "player": "O1", "from": et(M["engage"]), "to": et(M["rel1"])},
          {"type": "pass", "from": "O1", "to": "O3", "t0": et(M["rel1"]), "t1": et(M["c1"]), "style": "overhead", "arc": 2.9, "eyes": 0.2},
          {"type": "hold", "player": "O3", "from": et(M["c1"]), "to": et(b["rel"])}]
    if br == "corner":
        ev += [{"type": "pass", "from": "O3", "to": "O2", "t0": et(b["rel"]), "t1": et(b["catch"]), "style": "overhead", "arc": 3.4,
                "lead": True, "eyes": 0.15, "load": 0.15},
               {"type": "hold", "player": "O2", "from": et(b["catch"]), "to": et(b["shot"])},
               {"type": "shot", "player": "O2", "t0": et(b["shot"]), "t1": et(b["make"]), "make": True, "side": 1}]
    else:
        ev += [{"type": "pass", "from": "O3", "to": "O5", "t0": et(b["rel"]), "t1": et(b["catch"]), "style": "overhead", "arc": 3.3,
                "lead": True, "eyes": 0.12},
               {"type": "hold", "player": "O5", "from": et(b["catch"]), "to": et(b["lay"])},
               {"type": "layup", "player": "O5", "t0": et(b["lay"]), "t1": et(b["make"]), "make": True, "hand": 1, "H": 0.42}]
    return ev


def actions(br):
    b, end = BR[br], BR[br]["end"]
    acts = {
        "O1": [FACE("ball", -PRE, end)],
        "O2": [FACE("ball", -PRE, end)],
        "O3": [FACE("ball", -PRE, M["rel1"] - 0.2), {"type": "catchReady", "from": et(M["rel1"] - 0.1), "to": et(M["c1"] + 0.05), "face": "O1"},
               FACE("rim", M["c1"] + 0.1, end)],
        "O4": [FACE("ball", -PRE, end)],
        "O5": [FACE("ball", -PRE, end)],
        "X1": [ST("ball", -PRE, end)], "X2": [ST("ball", -PRE, end)], "X3": [ST("ball", -PRE, end)],
        "X4": [ST("ball", -PRE, end)], "X5": [ST("ball", -PRE, end)],
    }
    if br == "corner":
        acts["O3"][-1] = FACE("rim", M["c1"] + 0.1, DEC)
        acts["O3"].append(FACE("O2", DEC + 0.02, end))
        acts["O2"] = [FACE("ball", -PRE, 3.1), {"type": "catchReady", "from": et(3.15), "to": et(b["catch"] + 0.05), "face": "O3"},
                      FACE("rim", b["catch"] + 0.1, end)]
        acts["O5"] = [FACE("ball", -PRE, 2.7), {"type": "seal", "from": et(2.75), "to": et(3.8), "face": "ball"}, FACE("rim", 3.85, end)]
        acts["X5"] = [ST("ball", -PRE, 3.2), {"type": "closeout", "from": et(3.25), "to": et(3.85), "face": "O2"},
                      {"type": "contest", "from": et(3.87), "to": et(b["make"]), "face": "O2"}]
        acts["X4"] = [ST("ball", -PRE, 3.3), {"type": "closeout", "from": et(3.35), "to": et(4.2), "face": "O2"}, ST("ball", 4.25, end)]
    else:
        acts["O3"][-1] = FACE("rim", M["c1"] + 0.1, 2.85)
        acts["O3"].append(FACE("O5", 2.9, end))
        acts["O2"] = [FACE("ball", -PRE, 3.1), {"type": "catchReady", "from": et(3.15), "to": et(3.6), "face": "O3"}, FACE("ball", 3.65, end)]
        # O5 runs to the rim FACING it for >= 0.6 s (compile33 merges footwork pieces < 0.6 s: a short run window was swallowed
        # into a 2.7 m/s offensive shuffle and he sat on the floor, motion validator pelvis_low 0.09, 2026-11-29); he shows
        # hands to O3 only for the slow last steps (< 1 m/s)
        acts["O5"] = [FACE("ball", -PRE, 2.83), FACE("rim", 2.85, 3.66), {"type": "catchReady", "from": et(3.7), "to": et(b["catch"] + 0.05), "face": "O3"},
                      FACE("rim", b["catch"] + 0.1, end)]
        acts["O4"] = [FACE("ball", -PRE, 3.0), {"type": "catchReady", "from": et(3.05), "to": et(3.6), "face": "O3"}, FACE("ball", 3.65, end)]
        acts["X5"] = [ST("ball", -PRE, DEC), {"type": "closeout", "from": et(DEC + 0.05), "to": et(3.55), "face": "O2"},
                      ST("ball", 3.6, end)]
        acts["X2"] = [ST("ball", -PRE, 4.05), {"type": "contest", "from": et(4.1), "to": et(b["make"]), "face": "O5"}, ST("ball", b["make"] + 0.05, end)]
    return acts


def v33extra(br):
    ex = {"O3": [{"k": "look", "t": et(1.2), "at": "O1", "b": 0.2}, {"k": "look", "t": et(1.9), "at": "rim", "b": 0.2},
                 {"k": "look", "t": et(2.35), "at": "O2", "b": 0.15}],
          "O1": [{"k": "look", "t": et(0.5), "at": "O3", "b": 0.2}],
          "X5": [{"k": "look", "t": et(0.5), "at": "O2", "b": 0.2}, {"k": "look", "t": et(1.6), "at": "O2", "b": 0.15},
                 {"k": "look", "t": et(2.35), "at": "O5", "b": 0.12}],
          "X1": [{"k": "look", "t": et(0.2), "at": "ball", "b": 0.2}], "X3": [{"k": "look", "t": et(0.3), "at": "O4", "b": 0.2}],
          "O5": [{"k": "look", "t": et(0.6), "at": "ball", "b": 0.2}], "O2": [{"k": "look", "t": et(1.9), "at": "ball", "b": 0.2}]}
    if br == "corner":
        ex["X5"].append({"k": "look", "t": et(2.85), "at": "ball", "b": 0.12})
    else:
        ex["X5"].append({"k": "look", "t": et(2.6), "at": "O2", "b": 0.1})
        ex["O3"].append({"k": "look", "t": et(3.05), "at": "O5", "b": 0.12})
        ex["O5"].append({"k": "look", "t": et(2.65), "at": "X5", "b": 0.12})
        ex["O5"].append({"k": "look", "t": et(3.25), "at": "ball", "b": 0.12})
    return ex


ZONE = {"type": "1-3-1", "variant": "half-court 1-3-1; X5 covers the lane and BOTH corners (bottom defender, corner to corner)",
        "rules": ["X1 (top) influences the ball and takes it at a slot on the reversal",
                  "X2 / X4 stop the ball at the wings; when the ball is at a slot they stay HIGH on their wing (no corner drops)",
                  "X3 owns the high post: he never leaves O4 alone at the free-throw line",
                  "X5 covers the lane and both corners, side to side",
                  "the weak-side wing sinks to the weak-side elbow (help + skip watch)"],
        "areas": {"X1": "top: both slots, the ball above the free-throw line extended",
                  "X2": "left wing (between the slot and the corner, high)", "X3": "middle: high post and free-throw line",
                  "X4": "right wing (between the slot and the corner, high)", "X5": "baseline: lane, blocks and both corners"}}

PLAYERS = [{"id": "O1", "team": "O", "role": "Primary ball handler: engages the top defender, reverses the ball, safety"},
           {"id": "O2", "team": "O", "role": "Baseline runner / shooter: left corner -> right corner under the zone (Read A)"},
           {"id": "O3", "team": "O", "role": "Second guard: catches the reversal at the right slot, makes the read"},
           {"id": "O4", "team": "O", "role": "High-post connector: occupies the middle defender X3"},
           {"id": "O5", "team": "O", "role": "Interior threat on the right block: the counter when X5 flies out (Read B)"},
           {"id": "X1", "team": "X", "zone": "top", "role": "Top defender"},
           {"id": "X2", "team": "X", "zone": "left wing", "role": "Left middle defender"},
           {"id": "X3", "team": "X", "zone": "middle", "role": "Middle defender (high post)"},
           {"id": "X4", "team": "X", "zone": "right wing", "role": "Right middle defender"},
           {"id": "X5", "team": "X", "zone": "baseline", "role": "Baseline defender: the one who has to choose"}]


def play(br):
    b = BR[br]
    dur = r3(b["end"] + PRE)
    tr = {}
    for pid, pts in tracks(br).items():
        tr[pid] = [[et(t), *E(p)] + (["fly"] if i == 0 else []) for i, (t, p) in enumerate(pts)]
    marks = {"start": 0.0, "end": dur, "k0": et(0), "engage": et(M["engage"]), "rel1": et(M["rel1"]), "run": et(M["run"]),
             "c1": et(M["c1"]), "decision": et(DEC), **{k: et(v) for k, v in b.items() if k != "end"}}
    return {"id": f"z131iq-{br}", "title": f"E2A How to beat a 1-3-1 zone ({br.upper()})", "duration": dur, "concept": "zone-offense-131-baseline-runner",
            "kitSet": "iq", "source": "Original E2A 5v5 possession (owner brief 2026-11-29 22:45Z, Basketball IQ: How to beat a 1-3-1 zone).",
            "squareUp": True, "catchV2": 2, "handBallClear": True, "v33": "compile", "realism": 3, "v4": True, "motionTune": {"capLeg": 0.93},
            "zone": ZONE, "canonical": "tactical/z131iq/e2a_z131iq.json", "players": PLAYERS, "tracks": tr, "ball": ball_events(br),
            "marks": marks, "actions": actions(br), "claims": [], "screens": [],
            "coords": {"system": "repo (engine)", "owner_to_engine": f"x = -owner x, y = owner y, t = owner t + {PRE}", "basket": [0, 1.575]},
            "branch": {"group": "z131iq", "read": {"corner": "A: X5 stays inside", "inside": "B: X5 flies out"}[br],
                       "result": {"corner": "three_point_shot", "inside": "rim_finish"}[br], "fork": et(DEC), "offenceSharedUntil": et(DEC),
                       "reader": "X5", "payoff": {"type": "shot" if br == "corner" else "layup", "t": et(b["make"])}},
            "v33extra": v33extra(br), "notes": [f"Generated by tactical/specs/_gen-z131iq.py (branch {br})."]}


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
    os.makedirs(os.path.join(T, "tactical", "z131iq"), exist_ok=True)
    paths = {}
    for br in BR:
        paths[br] = os.path.join(T, "tactical", "plays", f"z131iq-{br}.json")
        json.dump(play(br), open(paths[br], "w"), indent=1)
    common_kf = kf_rows(KEYS_COMMON, sample_engine(paths["corner"], [k[1] for k in KEYS_COMMON]))
    branches = {}
    for br in BR:
        branches[br] = {
            "play": f"tactical/plays/z131iq-{br}.json", "timeline_owner_s": BR[br],
            "defensive_condition": {"corner": "X5 stays inside on O5 (right block); X4 stays high on the wing (coverage rule) and drops late",
                                    "inside": "X5 flies out with the runner and takes the corner away; X3 stays with O4; X2 helps from the weak side, late"}[br],
            "offensive_decision": {"corner": "overhead skip pass O3 -> O2 in the right corner, catch-and-shoot three",
                                   "inside": "pass over the top O3 -> O5 stepping into the lane behind X5, right-hand finish"}[br],
            "teaching_line": {"corner": "If the bottom defender stays inside, hit the corner.",
                              "inside": "If he flies out to the corner, attack the space he leaves inside."}[br],
            "keyframes": kf_rows(KEYS_BRANCH[br], sample_engine(paths[br], [k[1] for k in KEYS_BRANCH[br]])),
            "tracks_owner": {k: [[r3(t), [r3(p[0]), r3(p[1])]] for t, p in v] for k, v in tracks(br).items()},
            "ball_events_engine_s": ball_events(br), "defensive_causes": {x: CAUSES_COMMON[x] + CAUSES_BRANCH[br][x] for x in CAUSES_COMMON}}
    can = {
        "schema": "e2a-tactical-play/2-branches", "id": "e2a_z131iq", "episode": "How to beat a 1-3-1 zone: ONE DEFENDER, TWO THREATS",
        "status": "CANONICAL (owner brief 2026-11-29 22:45Z). Every render, replay and graphic is generated from this file.",
        "originality": "Original E2A 5v5 situation. Teaching concept only (baseline runner vs a 1-3-1); no copied graphics, layout, captions, voice or edit.",
        "coordinates": {"system": "owner", "origin": "centre of the attacking baseline", "x": "negative = LEFT of the overhead (basket at the top)",
                        "y": "metres toward half court", "hoop": [0, 1.575, 3.05], "units": "player centres",
                        "engine_mapping": "engine x = -owner x, engine y = owner y, engine t = owner t + engine_offset_s", "engine_offset_s": PRE},
        "zone": ZONE, "players": PLAYERS,
        "common": {"name": "z131_common_state", "until_owner_s": DEC, "decision_owner_s": DEC, "timeline_owner_s": M,
                   "keyframes": common_kf, "tracks_owner": {k: [[r3(t), [r3(p[0]), r3(p[1])]] for t, p in v] for k, v in COMMON.items()},
                   "identical_in_every_branch": "tracks and ball events are identical up to the decision (2.60 s); the validator checks the dumps frame by frame"},
        "branches": {f"z131_read_{k}": v for k, v in branches.items()},
        "honesty": "A teaching model of ONE baseline-runner situation. A well-drilled 1-3-1 can drop a wing to the corner, trap the corner or deny the "
                   "reversal; the two reads are conditional on what X5 does under THIS coverage, never automatic.",
    }
    json.dump(can, open(os.path.join(T, "tactical", "z131iq", "e2a_z131iq.json"), "w"), indent=1)
    print("wrote", *paths.values(), "tactical/z131iq/e2a_z131iq.json")
