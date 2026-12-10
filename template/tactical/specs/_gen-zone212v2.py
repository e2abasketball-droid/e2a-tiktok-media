#!/usr/bin/env python3
"""E2A SPORTS - BASKETBALL IQ "HOW TO BEAT A 2-1-2 ZONE" V2 (owner brief 2026-11-30 17:19Z, critical rebuild of V1).

V1 (tactical/specs/_gen-zone212.py, plays zone212-*) is kept untouched. V2 writes NEW plays zone212v2-* and the new
canonical tactical/zone212v2/e2a_zone212v2.json.

What changes from V1 (owner priorities):
  P1  X2 HOLDS HIS STARTING SPOT until O1_PASS_RELEASE. O1 no longer drives into X2's gap: he dribbles at the top,
      outside the arc, and makes the wing pass. X2 stays in a ZONE_HOLD stance (weight shifts only). His first step
      is tied to the event O1_PASS_RELEASE (derived from the ball timeline, not a frame number) + a reaction delay.
  P2  every player has an event-driven STATE PLAN (tactical/specs/_e2a_states.py); the canonical file stores it and the
      validator (tools/zone212v2_validate.py) checks it: no displacement in hold states, every move after its trigger.
  P3  SHOOT: X5 stays (O5 behind him); the nearest top defender X2 starts 4.7 m away and only after the pass -> late.
      DUMP: longer (O2 holds the ball 0.6 s while X5 commits), O5 times the cut. MIDDLE: X3 drops first, then O4 flashes.
      KICK: ONLY X1 helps on O4 (X2 stays with O1, the ball-side top), X1 leaves O3 -> skip -> X1 recovers late.
  Branch timing comes from V1's validated knots through a time warp (V1 time -> V2 time), so the V1 motion quality
  (ramps, accelerations, catch spots) is kept, and every changed player is re-authored with event-tied knots.
"""
import importlib.util, json, math, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
sys.path.insert(0, D)
import _e2a_states as S  # noqa: E402

_spec = importlib.util.spec_from_file_location("z212v1", os.path.join(D, "_gen-zone212.py"))
V1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V1)
PRE, r3, E, ramp, join, smooth = V1.PRE, V1.r3, V1.E, V1.ramp, V1.join, V1.smooth
et = V1.et
ST, FACE = V1.ST, V1.FACE

# ------------------------------------------------------------------------------------------------ timeline (owner s)
M = {"start": -PRE, "k0": 0.0, "gather": 0.60, "rel1": 0.90, "react": 1.05, "k": 1.45}
BR = {
    "shoot": {"rel": 1.90, "make": 3.00, "end": 3.70},
    "dump": {"rel": 1.80, "catch": 2.30, "lay": 2.97, "make": 3.37, "end": 4.00},
    "middle": {"rel": 1.85, "catch": 2.45, "shot": 2.95, "make": 3.95, "end": 5.85},
    "kick": {"rel": 1.85, "catch": 2.45, "rel2": 3.25, "catch2": 3.90, "shot": 4.30, "make": 5.35, "end": 5.85},
}
NEST = {"kick": ("middle", 2.60)}
WARP = {   # V1 owner time -> V2 owner time (piecewise linear, anchored on the ball events of each read)
    "shoot": [(0.90, 1.05), (1.30, 1.45), (1.70, 1.90), (2.80, 3.00), (3.40, 3.70)],
    "dump": [(0.90, 1.05), (1.30, 1.45), (1.55, 1.80), (2.05, 2.30), (2.72, 2.97), (3.12, 3.37), (3.60, 3.85)],
    "middle": [(0.90, 1.05), (1.30, 1.45), (1.50, 1.85), (2.10, 2.45), (5.50, 5.85)],
}
WARP["kick"] = WARP["middle"]


def warp(br, t):
    """piecewise-linear V1 -> V2 time map (a moving-average C1 version was tried: motion audit got worse, 32 -> 41)"""
    return _warp_pl(br, t)


def _warp_pl(br, t):
    A = WARP[br]
    if t <= A[0][0]:
        return t + (A[0][1] - A[0][0])
    for (a0, b0), (a1, b1) in zip(A, A[1:]):
        if a0 <= t <= a1:
            return b0 + (t - a0) * (b1 - b0) / (a1 - a0)
    return t + (A[-1][1] - A[-1][0])


def W(br, knots):
    return [(r3(warp(br, t)), p) for t, p in knots]


# ------------------------------------------------------------------------------------------------ positions
CATCH = dict(V1.CATCH)
CATCH["O1"] = (1.60, 9.30)          # O1 passes from the top-right slot, OUTSIDE the arc (no drive into the gap)
CATCH["X2"] = (0.95, 8.05)          # X2's starting spot: top-right of the zone, on the ball's inside shoulder, inside the arc (the wing pass goes around him)
O1_TOP = (0.45, 9.55)               # O1 relocates to the top as the safety after the pass
X2_SLOT = (2.30, 7.50)              # X2 when X5 takes the wing: holds the slot / return-pass lane
X2_HOME = (1.60, 7.92)              # X2 after O4's catch: stays home with O1 (ball-side top, no help)
X5_END = V1.X5_END

COMMON = {
    # O1: dribbles at the top, drifts right OUTSIDE the arc, gathers, passes. Never attacks X2.
    "O1": [(-PRE, (0.30, 9.85)), (0.0, (0.70, 9.68)), (0.30, (1.15, 9.48)), (0.52, (1.50, 9.34)), (M["gather"], CATCH["O1"]), (M["react"], CATCH["O1"])],
    # O2: lifts from below the free-throw line extended into the wing gap, stops, hands ready
    "O2": [(-PRE, (6.40, 4.60)), (0.40, (6.40, 4.60)), (0.85, (6.05, 5.10)), (1.30, CATCH["O2"]), (M["k"], CATCH["O2"])],
    "O3": [(-PRE, CATCH["O3"]), (M["react"], CATCH["O3"])],
    "O4": [(-PRE, CATCH["O4"]), (M["react"], CATCH["O4"])],
    "O5": [(-PRE, CATCH["O5"]), (M["react"], CATCH["O5"])],
    # defenders: ZONE_HOLD. Only weight shifts with the ball (< 0.25 m) until the wing pass leaves O1's hands.
    "X1": [(-PRE, (-1.40, 7.68)), (0.0, (-1.40, 7.68)), (0.70, CATCH["X1"]), (M["react"], CATCH["X1"])],
    "X2": [(-PRE, (0.92, 8.07)), (0.0, (0.92, 8.07)), (0.55, CATCH["X2"]), (M["react"], CATCH["X2"])],
    "X3": [(-PRE, (0.35, 5.35)), (0.0, (0.35, 5.35)), (0.70, (0.48, 5.29)), (M["react"], CATCH["X3"])],
    "X4": [(-PRE, CATCH["X4"]), (M["react"], CATCH["X4"])],
    "X5": [(-PRE, CATCH["X5"]), (M["react"], CATCH["X5"])],
}

# ------------------------------------------------------------------------------------------------ events
EXTRA = {"SET": -PRE, "O1_DRIBBLE": 0.0}


def ball_events(br):
    b = BR[br]
    ev = [{"type": "hold", "player": "O1", "from": 0, "to": et(M["gather"]), "dribble": True, "hand": 1},
          {"type": "hold", "player": "O1", "from": et(M["gather"]), "to": et(M["rel1"])},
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


def events(br):
    ev = S.events_from_ball(ball_events(br), PRE, EXTRA)
    assert abs(ev["O1_PASS_RELEASE"] - M["rel1"]) < 1e-6
    return ev


EV0 = events("shoot")
REL1 = EV0["O1_PASS_RELEASE"]                 # THE trigger for every defender
X2_GO = REL1 + 0.18                            # X2 recognises the pass (0.18 s) and starts his first lateral step
X5_GO = REL1 + 0.20                            # X5 recognises it too (dump / middle / kick: he bumps out)

# ------------------------------------------------------------------------------------------------ branch tracks
X2_CLOSE = ramp(CATCH["X2"], (4.88, 6.08), [(X2_GO, 0), (X2_GO + 0.10, 0.016), (X2_GO + 0.22, 0.062), (X2_GO + 0.37, 0.175), (X2_GO + 0.57, 0.41),
                                            (X2_GO + 0.82, 0.66), (X2_GO + 1.02, 0.84), (X2_GO + 1.22, 0.955), (X2_GO + 1.40, 1.0)])
X2_TO_SLOT = ramp(CATCH["X2"], X2_SLOT, [(X2_GO, 0), (X2_GO + 0.12, 0.035), (X2_GO + 0.27, 0.18), (X2_GO + 0.42, 0.47), (X2_GO + 0.57, 0.77),
                                         (X2_GO + 0.72, 0.93), (X2_GO + 0.87, 1.0)])
X5_CLOSE = ramp(CATCH["X5"], X5_END, [(X5_GO, 0), (X5_GO + 0.10, 0.02), (X5_GO + 0.22, 0.068), (X5_GO + 0.35, 0.155), (X5_GO + 0.55, 0.36),
                                      (X5_GO + 0.80, 0.62), (X5_GO + 1.00, 0.80), (X5_GO + 1.20, 0.93), (X5_GO + 1.40, 1.0)])
O1_RELOC = ramp(CATCH["O1"], O1_TOP, [(1.15, 0), (1.27, 0.06), (1.42, 0.25), (1.60, 0.58), (1.78, 0.86), (1.95, 1.0)])

BRANCH = {}
for br in BR:
    src = V1.BRANCH[br]
    BRANCH[br] = {pid: W(br, kn) for pid, kn in src.items()}
    BRANCH[br]["O1"] = O1_RELOC + [(BR[br]["end"], O1_TOP)]
    if br == "shoot":
        BRANCH[br]["X2"] = X2_CLOSE + [(BR[br]["end"], X2_CLOSE[-1][1])]
    else:
        BRANCH[br]["X2"] = X2_TO_SLOT + [(2.65, X2_SLOT)]
    if br != "shoot":
        BRANCH[br]["X5"] = list(X5_CLOSE)
end_d = BR["dump"]["end"]
for pid in BRANCH["dump"]:
    if BRANCH["dump"][pid][-1][0] < end_d:
        BRANCH["dump"][pid].append((end_d, BRANCH["dump"][pid][-1][1]))
BRANCH["dump"]["X2"] += [(end_d, X2_SLOT)]
# X5 in DUMP: closeout, the bounce pass goes by him (O2_PASS_RELEASE 2.05) -> stops, turns, recovers toward the rim
BRANCH["dump"]["X5"] = ramp(CATCH["X5"], X5_END, [(X5_GO, 0), (X5_GO + 0.10, 0.02), (X5_GO + 0.22, 0.068), (X5_GO + 0.35, 0.155), (X5_GO + 0.55, 0.36), (X5_GO + 0.80, 0.62), (X5_GO + 1.00, 0.80)])[:-1] + [
    (2.12, (4.10, 4.75)), (2.30, (4.22, 4.85)), (2.50, (4.18, 4.70)), (2.78, (3.95, 4.20)), (3.10, (3.70, 3.70)), (3.45, (3.55, 3.40)), (end_d, (3.55, 3.40))]
for br in ("middle", "kick"):
    # X2 after O4's catch: shades toward O1 and the O4 gap but STAYS HOME (identical in MIDDLE and KICK)
    BRANCH[br]["X2"] += [(2.90, (2.15, 7.60)), (3.15, (1.85, 7.78)), (3.40, X2_HOME), (5.85, X2_HOME)]
    BRANCH[br]["X5"] += [(5.85, X5_END)]
# MIDDLE: X1 STAYS HOME on his side (O3): nobody steps up -> open jumper
BRANCH["middle"]["X1"] = [k for k in BRANCH["middle"]["X1"] if k[0] <= 2.60 + 1e-9] + [(2.80, (-1.66, 7.56)), (3.05, (-1.85, 7.45)), (3.35, (-2.02, 7.33)), (3.60, (-2.08, 7.30)), (5.85, (-2.08, 7.30))]
# KICK: X1's help on O4 is the V1 knots, warped; X2 no longer collapses (above); X4 as V1


def tracks(br, raw=False):
    tr = {pid: join(COMMON[pid], BRANCH[br][pid]) for pid in COMMON}
    return tr if raw else {pid: smooth(v) for pid, v in tr.items()}


# ------------------------------------------------------------------------------------------------ state plans
def plans(br):
    ev = dict(events(br))
    b = BR[br]
    ev.update({"X5_LEAVES_BLOCK": X5_GO, "X2_LEAVES_TOP": X2_GO})
    P = {
        "O1": [("DRIBBLE", "SET", 0, "ball at the top, outside the arc; drifts right, never attacks X2"),
               ("PASS_RELEASE", "O1_PASS_RELEASE", -(M["rel1"] - M["gather"]), "gathers, eyes to the wing"),
               ("RELOCATE", "O1_PASS_RELEASE", 0.25, "relocates to the top as the safety")],
        "O2": [("SET", "SET", 0, "below the free-throw line extended"),
               ("RELOCATE", "O1_DRIBBLE", 0.40, "the ball is at the top: lifts into the gap between X2 and X5"),
               ("CATCH_PREPARATION", "O2_CATCH", -0.15, "stops, hands ready, catches facing the rim")],
        "O3": [("SET", "SET", 0, "weak-side wing spot, spacing")],
        "O4": [("SET", "SET", 0, "high post, left of X3"), ("RELOCATE", "O1_DRIBBLE", 0.0, "adjusts to the ball side of the high post"),
               ("SET", "O1_DRIBBLE", 0.70, "holds the high post (occupies X3)")],
        "O5": [("SET", "SET", 0, "short corner, behind X5")],
        "X1": [("ZONE_HOLD", "SET", 0, "top-left area"), ("BALL_TRACK", "O1_DRIBBLE", 0.0, "O1 drifts right: X1 shades a step to the middle")],
        "X2": [("ZONE_HOLD", "SET", 0, "top-right spot inside the arc, in front of O1: holds, no chase"),
               ("PASS_RECOGNITION", "O1_PASS_RELEASE", 0.0, "the ball leaves O1's hands: X2 reads the pass")],
        "X3": [("ZONE_HOLD", "SET", 0, "middle layer at the free-throw line"), ("BALL_TRACK", "O1_DRIBBLE", 0.0, "shifts a step ball-side with O1")],
        "X4": [("ZONE_HOLD", "SET", 0, "left low area")],
        "X5": [("ZONE_HOLD", "SET", 0, "right low area, O5 behind him")],
    }
    add = lambda pid, *rows: P[pid].extend(rows)
    if br == "shoot":
        add("O1", ("SET", 1.95, 0, "safety at the top"))
        add("O2", ("SHOT_PREPARATION", "O2_CATCH", 0.0, "X5 stayed in, X2 is far: catch-and-shoot footwork"),
            ("SHOT_RELEASE", "O2_SHOT_RELEASE", 0.0, "three from the wing"), ("LANDING", "O2_SHOT_RELEASE", 0.55, "lands in balance"))
        add("O3", ("BALL_TRACK", "O2_CATCH", 0.0, "spaced on the weak side"))
        add("O4", ("BALL_TRACK", "O2_CATCH", 0.0, "holds the high post"))
        add("O5", ("RELOCATE", "O2_SHOT_RELEASE", 0.05, "steps in for the rebound"))
        add("X1", ("HELP_ROTATION", "O1_PASS_RELEASE", 0.16, "wing pass: drops back toward O4 / O3"), ("ZONE_HOLD", 2.45, 0, "holds the weak-side top"))
        add("X2", ("LATERAL_ADJUSTMENT", "O1_PASS_RELEASE", 0.18, "first lateral steps toward the wing, hips open"),
            ("CLOSEOUT", "O1_PASS_RELEASE", 0.45, "the wing is his area and X5 stays in: long closeout from the top, late"),
            ("BALL_TRACK", 2.62, 0, "contests the shot, high hand"))
        add("X3", ("LATERAL_ADJUSTMENT", "O1_PASS_RELEASE", 0.16, "wing pass: slides to the ball-side high post"), ("ZONE_HOLD", 2.45, 0, "holds the high post"))
        add("X4", ("LATERAL_ADJUSTMENT", "O1_PASS_RELEASE", 0.16, "wing pass: sinks ball-side"), ("ZONE_HOLD", 3.20, 0, "protects the rim"))
        add("X5", ("LATERAL_ADJUSTMENT", "O1_PASS_RELEASE", 0.16, "shows one step to the wing, then back: STAYS INSIDE (O5 behind him)"),
            ("ZONE_HOLD", 2.20, 0, "stays on the block"))
    else:
        add("X5", ("PASS_RECOGNITION", "O1_PASS_RELEASE", 0.0, "reads the pass: X2 is 4.7 m from the wing"),
            ("CLOSEOUT", "X5_LEAVES_BLOCK", 0.0, "BUMPS OUT to the wing because X2 cannot get there"))
        add("X2", ("LATERAL_ADJUSTMENT", "O1_PASS_RELEASE", 0.18, "first lateral steps toward the wing"),
            ("ZONE_HOLD", X2_GO + 0.87, 0, "X5 has the wing: holds the slot (return-pass lane)"))
    if br == "dump":
        add("O1", ("SET", 1.95, 0, "safety at the top"))
        add("O2", ("BALL_TRACK", "O2_CATCH", 0.0, "holds the ball, eyes X5 coming"), ("PASS_RELEASE", "O2_PASS_RELEASE", -0.12, "bounce pass behind X5"),
            ("SET", "O2_PASS_RELEASE", 0.30, "follows the play"))
        add("O3", ("BALL_TRACK", "O2_CATCH", 0.0, "spaced on the weak side"))
        add("O4", ("RELOCATE", "O2_CATCH", -0.05, "steps into X3: holds him at the high post"), ("SET", 2.20, 0, "holds X3"))
        add("O5", ("CUT_PREPARATION", "X5_LEAVES_BLOCK", 0.05, "sees X5 leave: slides into the window behind him"),
            ("CATCH_PREPARATION", "O5_CATCH", -0.10, "stops, target hand, catches"),
            ("CUT_ACCELERATION", "O5_CATCH", 0.0, "two steps along the baseline to the rim"),
            ("SHOT_RELEASE", "O5_SHOT_RELEASE", 0.0, "right-hand layup off the glass"), ("LANDING", "O5_MAKE", -0.15, "lands under the rim"))
        add("X1", ("HELP_ROTATION", "O1_PASS_RELEASE", 0.16, "wing pass: drops toward O4 / the middle"))
        add("X3", ("LATERAL_ADJUSTMENT", "O1_PASS_RELEASE", 0.16, "wing pass: stays with O4 at the high post (held)"),
            ("RECOVERY", "O2_PASS_RELEASE", 0.15, "dump pass: turns, late"))
        add("X4", ("HELP_ROTATION", "X5_LEAVES_BLOCK", 0.30, "X5 has left the block: rotates across to the rim, late"))
        add("X5", ("RECOVERY", "O2_PASS_RELEASE", 0.45, "the bounce pass goes by him: stops, turns, recovers"))
    if br in ("middle", "kick"):
        add("O1", ("SET", 1.95, 0, "safety at the top"))
        add("O2", ("BALL_TRACK", "O2_CATCH", 0.0, "holds the ball while X3 drops"), ("PASS_RELEASE", "O2_PASS_RELEASE", -0.10, "overhead pass to O4 in the middle"),
            ("SET", "O2_PASS_RELEASE", 0.30, "spaced on the wing"))
        add("O3", ("SET", "O2_CATCH", 0.0, "spaced on the weak side"))
        add("O4", ("CUT_PREPARATION", "O2_CATCH", -0.30, "sees X3 leaving the middle"), ("CUT_ACCELERATION", "O2_CATCH", -0.05, "flashes into the space X3 left"),
            ("CATCH_PREPARATION", "O4_CATCH", -0.25, "stops at the free-throw line, hands ready"))
        add("O5", ("RELOCATE", "O2_CATCH", -0.15, "steps up the baseline: the interior threat X3 must take"), ("SET", 2.35, 0, "seals X3 on the block (pins the drop)"))
        add("X1", ("LATERAL_ADJUSTMENT", "O1_PASS_RELEASE", 0.16, "wing pass: sinks a step toward the middle"), ("ZONE_HOLD", 2.0, 0, "holds the top-left (O3)"))
        add("X3", ("HELP_ROTATION", "X5_LEAVES_BLOCK", -0.05, "X5 has left the block: X3 DROPS to take O5 away"),
            ("ZONE_HOLD", 2.60, 0, "on the block with O5"))
        add("X4", ("HELP_ROTATION", "X5_LEAVES_BLOCK", 0.40, "X3 has dropped: X4 protects the rim"), ("ZONE_HOLD", 2.60, 0, "protects the rim"))
        add("X2", ("LATERAL_ADJUSTMENT", "O4_CATCH", 0.15, "O4 catches: shades toward O1 / O4 but STAYS HOME with O1"), ("ZONE_HOLD", 3.45, 0, "home with O1"))
        add("X5", ("CLOSEOUT", "O2_PASS_RELEASE", 0.0, "arrives on O2 as the ball leaves"))
    if br == "middle":
        add("O4", ("SHOT_PREPARATION", "O4_CATCH", 0.0, "squares up, nobody comes"), ("SHOT_RELEASE", "O4_SHOT_RELEASE", 0.0, "free-throw-line jumper"),
            ("LANDING", "O4_SHOT_RELEASE", 0.55, "lands in balance"))
        add("X1", ("LATERAL_ADJUSTMENT", "O4_CATCH", 0.20, "O4 catches: X1 STAYS HOME, slides toward O3; nobody steps up"), ("ZONE_HOLD", 3.65, 0, "home"))
        add("X3", ("RECOVERY", "O4_CATCH", 0.50, "O4 squares up: X3 leaves the block to contest, late"))
    if br == "kick":
        add("O4", ("SHOT_PREPARATION", "O4_CATCH", 0.0, "squares up, reads X1"), ("PASS_RELEASE", "O4_PASS_RELEASE", -0.30, "X1 left O3: skip pass"),
            ("SET", "O4_PASS_RELEASE", 0.30, "follows the pass"))
        add("O3", ("CATCH_PREPARATION", "O4_PASS_RELEASE", 0.10, "hands ready, feet set"), ("SHOT_PREPARATION", "O3_CATCH", 0.0, "catch-and-shoot"),
            ("SHOT_RELEASE", "O3_SHOT_RELEASE", 0.0, "three from the left wing"), ("LANDING", "O3_SHOT_RELEASE", 0.55, "lands in balance"))
        add("X1", ("HELP_ROTATION", "O4_CATCH", 0.15, "O4 catches at the nail: X1 steps in to stop him (the ONE top help) and leaves O3"),
            ("RECOVERY", "O4_PASS_RELEASE", 0.15, "skip pass: X1 closes out to O3, late"))
        add("X4", ("LATERAL_ADJUSTMENT", "O4_PASS_RELEASE", 0.15, "skip pass: slides to the weak side, late"))
    for pid in P:
        P[pid] = [(st, (tr if isinstance(tr, str) else tr), dl, why) for st, tr, dl, why in P[pid]]
    return {pid: S.resolve(rows, ev, b["end"]) for pid, rows in P.items()}, ev


# ------------------------------------------------------------------------------------------------ actions / looks
def actions(br):
    b, end = BR[br], BR["kick" if br == "middle" else br]["end"]
    acts = {
        "O1": [FACE("ball", -PRE, end)],
        "O2": [FACE("ball", -PRE, 0.75), {"type": "catchReady", "from": et(0.77), "to": et(M["k"] + 0.05), "face": "O1"}, FACE("rim", M["k"] + 0.1, end)],
        "O3": [FACE("ball", -PRE, end)], "O4": [FACE("ball", -PRE, end)], "O5": [FACE("ball", -PRE, end)],
        "X1": [ST("ball", -PRE, end)], "X2": [ST("ball", -PRE, end)], "X3": [ST("ball", -PRE, end)],
        "X4": [ST("ball", -PRE, end)], "X5": [ST("ball", -PRE, end)],
    }
    c0, c1 = X5_GO - 0.03, X5_GO + 1.0
    close5 = [ST("ball", -PRE, c0 - 0.03), {"type": "closeout", "from": et(c0), "to": et(c1), "face": "O2"},
              {"type": "contest", "from": et(c1 + 0.02), "to": et(X5_GO + 1.45), "face": "O2"}]
    if br == "shoot":
        acts["X2"] = [ST("ball", -PRE, X2_GO - 0.03), {"type": "closeout", "from": et(X2_GO + 0.02), "to": et(b["rel"] - 0.08), "face": "O2"},
                      {"type": "contest", "from": et(b["rel"] - 0.05), "to": et(b["make"]), "face": "O2"}]
    if br == "dump":
        acts["X5"] = close5[:2] + [{"type": "contest", "from": et(c1 + 0.02), "to": et(2.68), "face": "O2"}, ST("ball", 2.72, end)]
        acts["O2"][-1] = FACE("rim", M["k"] + 0.1, b["rel"] - 0.35)
        acts["O2"].append(FACE("O5", b["rel"] - 0.30, end))
        acts["O5"] = [FACE("ball", -PRE, 1.9), {"type": "catchReady", "from": et(2.0), "to": et(b["catch"] + 0.05), "face": "O2"}, FACE("rim", b["catch"] + 0.1, end)]
        acts["X4"] = [ST("ball", -PRE, 3.0), {"type": "contest", "from": et(3.05), "to": et(b["make"]), "face": "O5"}, ST("ball", b["make"] + 0.05, end)]
    if br in ("middle", "kick"):
        acts["X5"] = close5 + [ST("ball", X5_GO + 1.5, end)]
        acts["O2"][-1] = FACE("rim", M["k"] + 0.1, b["rel"] - 0.35)
        acts["O2"].append(FACE("O4", b["rel"] - 0.30, end))
        acts["O4"] = [FACE("ball", -PRE, 1.6), {"type": "catchReady", "from": et(1.80), "to": et(b["catch"] + 0.05), "face": "O2"}, FACE("rim", b["catch"] + 0.12, end)]
        acts["O5"] = [FACE("ball", -PRE, 1.85), {"type": "seal", "from": et(1.95), "to": et(2.95), "face": "ball"}, FACE("ball", 3.0, end)]
    if br == "middle":
        acts["X1"] = [ST("ball", -PRE, end)]
    if br == "kick":
        acts["O4"][-1] = FACE("rim", b["catch"] + 0.12, 2.90)
        acts["O4"].append(FACE("O3", 2.95, end))
        acts["O3"] = [FACE("ball", -PRE, 3.25), {"type": "catchReady", "from": et(3.30), "to": et(b["catch2"] + 0.05), "face": "O4"}, FACE("rim", b["catch2"] + 0.1, end)]
        acts["X1"] = [ST("ball", -PRE, 3.40), {"type": "closeout", "from": et(3.45), "to": et(4.25), "face": "O3"},
                      {"type": "contest", "from": et(4.27), "to": et(b["make"]), "face": "O3"}]
    return acts


def v33extra(br):
    ex = {"O1": [{"k": "look", "t": et(0.10), "at": "X2", "b": 0.2}, {"k": "look", "t": et(0.62), "at": "O2", "b": 0.18}],
          "O2": [{"k": "look", "t": et(0.3), "at": "ball", "b": 0.2}, {"k": "look", "t": et(M["k"] + 0.06), "at": "X5", "b": 0.14}],
          "X2": [{"k": "look", "t": et(-0.4), "at": "ball", "b": 0.2}],
          "X5": [{"k": "look", "t": et(0.2), "at": "ball", "b": 0.2}],
          "X3": [{"k": "look", "t": et(0.2), "at": "ball", "b": 0.2}],
          "O4": [{"k": "look", "t": et(0.3), "at": "ball", "b": 0.2}],
          "O5": [{"k": "look", "t": et(0.4), "at": "ball", "b": 0.2}]}
    if br == "shoot":
        ex["O2"].append({"k": "look", "t": et(M["k"] + 0.12), "at": "rim", "b": 0.12})
    if br == "dump":
        ex["O2"].append({"k": "look", "t": et(1.80), "at": "O5", "b": 0.1})
        ex["O5"].append({"k": "look", "t": et(1.25), "at": "X5", "b": 0.12})
        ex["O5"].append({"k": "look", "t": et(1.90), "at": "ball", "b": 0.12})
    if br in ("middle", "kick"):
        ex["O4"].append({"k": "look", "t": et(1.30), "at": "X3", "b": 0.12})
        ex["O4"].append({"k": "look", "t": et(1.70), "at": "ball", "b": 0.12})
        ex["O2"].append({"k": "look", "t": et(1.70), "at": "O4", "b": 0.1})
        ex["X3"].append({"k": "look", "t": et(1.15), "at": "O5", "b": 0.12})
    if br == "middle":
        ex["O4"].append({"k": "look", "t": et(2.60), "at": "rim", "b": 0.12})
    if br == "kick":
        ex["O4"].append({"k": "look", "t": et(2.62), "at": "X1", "b": 0.1})
        ex["O4"].append({"k": "look", "t": et(3.00), "at": "O3", "b": 0.1})
    return ex


PLAYERS = [dict(p) for p in V1.PLAYERS]
PLAYERS[0]["role"] = "Initial ball handler: dribbles at the top OUTSIDE the arc (never attacks X2), makes the wing entry, then safety at the top"
ZONE = dict(V1.ZONE)


def play(br):
    b = BR[br]
    dur = r3(b["end"] + PRE)
    tr = {}
    for pid, pts in tracks(br).items():
        tr[pid] = [[et(t), *E(p)] + (["fly"] if i == 0 else []) for i, (t, p) in enumerate(pts)]
    marks = {"start": 0.0, "end": dur, "k0": et(0), "gather": et(M["gather"]), "rel1": et(M["rel1"]), "catch1": et(M["k"]),
             **{k: et(v) for k, v in b.items() if k != "end"}}
    return {"id": f"zone212v2-{br}", "title": f"E2A How to beat a 2-1-2 zone V2 ({br.upper()})", "duration": dur, "concept": "zone-offense-212-wing",
            "kitSet": "iq", "source": "Original E2A 5v5 possession (owner briefs 2026-11-30 15:27Z and 17:19Z).",
            "squareUp": True, "catchV2": 2, "handBallClear": True, "v33": "compile", "realism": 3, "v4": True, "motionTune": {"capLeg": 0.93},
            "lookChain": True, "zone": ZONE, "canonical": "tactical/zone212v2/e2a_zone212v2.json", "players": PLAYERS, "tracks": tr, "ball": ball_events(br),
            "marks": marks, "actions": actions(br), "claims": [], "screens": [],
            "coords": {"system": "repo (engine)", "owner_to_engine": f"x = -owner x, y = owner y, t = owner t + {PRE}", "basket": [0, 1.575]},
            "v33extra": v33extra(br), "notes": [f"Generated by tactical/specs/_gen-zone212v2.py (branch {br})."]}


COND = {"shoot": "X5 stays inside (O5 behind him); X2 held his spot until the pass and closes out from 4.7 m: late",
        "dump": "X5 bumps out to the wing; X3 is held by O4 at the high post; X4 rotates across, late",
        "middle": "X5 bumps out AND X3 drops onto O5; X1 stays home on O3: nobody steps up to O4",
        "kick": "as MIDDLE, then X1 (the one top defender on O4's side) steps in to stop O4 and leaves O3; X2 stays with O1"}
DECISION = {"shoot": "catch-and-shoot three from the right wing", "dump": "bounce pass to O5 on the baseline behind X5, right-hand layup",
            "middle": "overhead pass to O4 at the free-throw line, face up, jumper", "kick": "skip pass from O4 to O3 on the left wing, catch-and-shoot three"}
KEYS = {"common": [("K0", 0.0, "O1 at the top outside the arc; 2-1-2 set: two up, one middle, two low; X2 holds his spot"),
                   ("K1", M["rel1"], "O1_PASS_RELEASE: the ball leaves O1's hands; X2 has not moved"),
                   ("K2", M["k"], "O2 catches on the right wing, in the gap between X2 and X5")],
        "shoot": [("S1", BR["shoot"]["rel"], "X5 stayed inside, X2 is late: O2 releases the three"), ("S2", BR["shoot"]["make"], "the ball goes in")],
        "dump": [("D1", BR["dump"]["rel"], "X5 has bumped out: O2 releases the bounce pass behind him"), ("D2", BR["dump"]["catch"], "O5 catches on the baseline"),
                 ("D3", BR["dump"]["lay"], "O5 takes off; X4 rotating, late"), ("D4", BR["dump"]["make"], "the ball goes in")],
        "middle": [("M1", BR["middle"]["rel"], "X3 has dropped onto O5: O2 passes to O4"), ("M2", BR["middle"]["catch"], "O4 catches at the free-throw line"),
                   ("M3", BR["middle"]["shot"], "X1 stays home, nobody steps up: O4 releases the jumper"), ("M4", BR["middle"]["make"], "the ball goes in")],
        "kick": [("K4", BR["kick"]["catch"], "O4 catches in the middle (same as MIDDLE)"), ("K5", BR["kick"]["rel2"], "X1 stepped in on O4: O4 skips it to O3"),
                 ("K6", BR["kick"]["catch2"], "O3 catches on the left wing"), ("K7", BR["kick"]["shot"], "O3 releases the three; X1 closing out late")]}


if __name__ == "__main__":
    os.makedirs(os.path.join(T, "tactical", "zone212v2"), exist_ok=True)
    paths = {br: os.path.join(T, "tactical", "plays", f"zone212v2-{br}.json") for br in BR}
    for br in BR:
        json.dump(play(br), open(paths[br], "w"), indent=1)
    branches = {}
    for br in BR:
        pl, ev = plans(br)
        branches[br] = {
            "play": f"tactical/plays/zone212v2-{br}.json", "timeline_owner_s": BR[br], "parent": NEST.get(br, ("common", M["react"]))[0],
            "branches_from_owner_s": NEST.get(br, ("common", M["react"]))[1], "defensive_condition": COND[br], "offensive_decision": DECISION[br],
            "events_owner_s": ev, "movement_states": S.export(pl),
            "keyframes": V1.kf_rows(KEYS[br], V1.sample_engine(paths[br], [k[1] for k in KEYS[br]])),
            "tracks_owner": {k: [[r3(t), [r3(p[0]), r3(p[1])]] for t, p in v] for k, v in tracks(br).items()},
            "ball_events_engine_s": ball_events(br),
            "defensive_causes": {x: S.causes(pl[x]) for x in ("X1", "X2", "X3", "X4", "X5")}}
    can = {
        "schema": "e2a-tactical-play/2-branches-nested+states", "id": "e2a_zone212v2", "episode": "How to beat a 2-1-2 zone V2: ONE WING CATCH. FOUR READS.",
        "status": "CANONICAL V2 (owner brief 2026-11-30 17:19Z). V1 canonical tactical/zone212/e2a_zone212.json is kept unchanged.",
        "originality": "Original E2A 5v5 situation. No copied graphics, layout, captions, voice or edit from any reference.",
        "coordinates": {"system": "owner", "origin": "centre of the attacking baseline", "x": "negative = LEFT of the overhead (basket at the top)",
                        "y": "metres toward half court", "hoop": [0, 1.575, 3.05], "engine_mapping": "engine x = -owner x, engine y = owner y, engine t = owner t + engine_offset_s",
                        "engine_offset_s": PRE},
        "zone": ZONE, "players": PLAYERS, "catch_state": {k: list(v) for k, v in CATCH.items()},
        "state_system": {"module": "tactical/specs/_e2a_states.py", "states": S.STATES, "hold_states": S.HOLD_STATES, "hold_max_m": S.HOLD_MAX_M,
                         "reaction_min_s": S.REACTION_MIN_S},
        "common": {"name": "zone212_wing_entry_v2", "until_owner_s": M["k"], "first_reaction_owner_s": M["react"], "timeline_owner_s": M,
                   "o1_pass_release_owner_s": REL1, "x2_first_step_owner_s": X2_GO, "x2_start_spot": list(CATCH["X2"]),
                   "keyframes": V1.kf_rows(KEYS["common"], V1.sample_engine(paths["shoot"], [k[1] for k in KEYS["common"]])),
                   "tracks_owner": {k: [[r3(t), [r3(p[0]), r3(p[1])]] for t, p in v] for k, v in COMMON.items()},
                   "identical_in_every_branch": "players identical until the first defensive reaction (1.05 s; the pass leaves at 0.90 s); ball events identical until the wing catch (1.45 s)"},
        "decision_tree": {"STATE_A_wing_entry": {"X5 stays inside": "READ 1 SHOOT", "X5 bumps out": "STATE_B"},
                          "STATE_B_low_defender_closes": {"X3 stays at the high post": "READ 2 DUMP", "X3 drops onto O5": "STATE_C"},
                          "STATE_C_middle_drops": {"pass to O4, X1 stays home": "READ 3 MIDDLE (jumper)", "X1 steps in on O4": "READ 4 KICK (nested, from 2.60 s)"}},
        "branches": {f"zone212v2_read_{k}": v for k, v in branches.items()},
        "honesty": "Teaching model of ONE wing-entry situation. A well-drilled 2-1-2 can deny the wing, front the post, or keep the top defenders home; every read is conditional on what the defense does, never automatic.",
    }
    json.dump(can, open(os.path.join(T, "tactical", "zone212v2", "e2a_zone212v2.json"), "w"), indent=1)
    print("wrote", *paths.values(), "tactical/zone212v2/e2a_zone212v2.json")
