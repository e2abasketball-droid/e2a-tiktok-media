#!/usr/bin/env python3
"""E2A SPORTS - THE HIDDEN LAYUP (owner brief 2026-11-28 22:47Z, "Ultimate cinematic basketball production directive").
Box baseline out-of-bounds (BLOB), SCREEN THE SCREENER: the player who sets the first screen becomes the scorer.

ONE canonical 5v5 possession. This file is the single source of truth: it writes
  tactical/hidden-layup/e2a_hidden_layup.json   canonical play (anchors, K0..K7, states, causes, corrections, lesson data)
  tactical/plays/hidden-layup.json               engine play (Motion Engine V4) that every shot, replay and graphic uses

Coordinates (owner, as in the brief sec. 4): origin = centre of the attacking endline, x lateral (negative = LEFT of the
overhead diagram, basket at the top), y toward half court, basket (0, 1.575, 3.05). Player CENTRES, metres.
Engine mapping (same as Shuffle Cut / Basketball IQ 02): engine x = -owner x, engine y = owner y, engine t = owner t + PRE.

Reference video: NOT available in the project (2026-11-28 22:50Z). Everything below is Class B (reconstructed from the
brief + coaching principles) or Class C (original E2A decision). Nothing here is presented as observed footage.

Coaching / rules basis (principles only, nothing copied):
  - FIBA Official Basketball Rules 2024 art. 17 (throw-in: the thrower is out of bounds at the designated place, must
    release within 5 s once the ball is at his disposal, may not touch the court before the release) and art. 33.7
    (screening: legal when the screener is stationary inside his cylinder with both feet on the floor; outside a
    stationary opponent's field of vision at least one normal step away; vs a moving opponent 1-2 normal steps).
  - FIBA WABC Coaching Manual: box set out of bounds, "screen the screener" (the first screener becomes the second option).
  - Coach's Clipboard / Breakthrough Basketball BLOB box plays: the ball-side block screens for the elbow, the screener is
    then screened for a cut to the rim; the first action must look real to draw help.
  python3 tactical/specs/_gen-hidden-layup.py
"""
import json, math, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PRE = 0.6                       # engine pre-roll (s) before K0: players alive, the official hands the ball to O3
DUR = 6.6                       # engine duration (owner -0.6 .. 6.0)
r3 = lambda x: round(x, 3)
E = lambda p: [r3(-p[0]), r3(p[1])]          # owner -> engine
HOOP = (0.0, 1.575)

# ------------------------------------------------------------------------------------------------ brief anchors (sec. 8)
ANCHOR_BRIEF = {"O1": (2.25, 5.65), "O2": (-2.25, 5.65), "O3": (3.00, -1.10), "O4": (2.15, 2.80), "O5": (-2.15, 2.80),
                "X1": (2.80, 5.10), "X2": (-2.70, 5.10), "X3": (4.30, 1.10), "X4": (2.75, 3.40), "X5": (-1.25, 3.25)}
ANCHOR = dict(ANCHOR_BRIEF)     # T0 = the brief's anchors (corrections, if any, are logged)

# ------------------------------------------------------------------------------------------------ the designed spots
# Reference diagram (Class A, WhatsApp 23.39.04, 0-6.5 s of its tactical board): O4 steps up and screens on the basket
# side of O1; O1 curls around O4's outside shoulder to the RIGHT CORNER; O2 clears to the top right; O5 crosses to the
# right side of the lane (~(+1.7, 4.8)) and screens; O4 curls OVER THE TOP of O5 and dives to the left of the rim
# (~(-1.6, 2.9)); O3 passes across under the basket; O4 finishes.
J1 = (1.70, 6.30)      # O1's set-up jab up and in (takes X1 up, sells a cut to the top)
S1 = (3.20, 5.12)      # O4's FIRST screen: basket side of O1, behind X1 (blind) -> 1.22 m from X1 when set
P1 = (3.68, 5.66)      # O1 brushes O4's outside shoulder (0.72 m) on his curl to the corner
W1 = (6.90, 2.40)      # O1's right-corner spot (reference), behind the corner three
R4 = (3.45, 5.45)      # O4's step up out of the screen (starts the curl from above)
S2 = (1.70, 4.80)      # O5's SECOND screen (reference): right side of the lane, on X4's chase line (X4 is basket side)
P2 = (1.70, 5.42)      # O4 curls over the top of O5 (0.62 m)
C4 = (-1.50, 2.80)     # O4 catches left of the rim (brief region x -1.8..-0.8, y 1.8..2.8; reference ~(-1.6, 2.9))
R = (-0.92, 2.10)      # layup release, left side of the rim, left hand off the glass
L = (-0.68, 1.78)      # landing
LD = (-0.50, 1.35)     # two decelerating steps under the basket
W2 = (2.60, 9.00)      # O2's clearing spot (reference: top right)

# ------------------------------------------------------------------------------------------------ owner timeline
# First pass used the brief's target clock (sec. 9): the validator measured bursts of 25-32 m/s^2 (no human accelerates
# like that), so the possession was re-timed (+0.6 s overall) and the dead stops at the plants became decelerations.
# The throw-in is still released 0.58 s inside the 5 s count.
M = {"start": -PRE, "k0": 0.0, "o4_go": 0.10, "o1_jab": 0.23, "k1": 1.15, "screen1_set": 1.15, "o1_plant": 1.30,
     "x1_contact": 1.90, "o1_brush": 2.00, "o2_go": 1.27, "o5_go": 1.10, "x4_show": 1.50, "screen1_release": 2.25, "k2": 2.25,
     "screen2_set": 2.75, "k3": 2.75, "o4_plant": 2.72, "x4_contact": 3.38, "brush2": 3.34, "k4": 3.34,
     "screen2_release": 3.60, "rel": 3.92, "k5": 3.92, "catch": 4.42, "k6": 4.42, "lay": 4.92, "k7": 4.92, "make": 5.38, "end": DUR - PRE}

# ------------------------------------------------------------------------------------------------ tracks (owner)
# each list: (owner t, (x, y)); two equal consecutive points = a stop (the engine spline starts/ends a run at rest)
END = DUR - PRE
TR = {
    # O1: alive, slow jab up and in (takes X1 up), STOP = plant, curls hard around O4's outside shoulder to the right corner
    "O1": [(-PRE, (2.30, 5.72)), (0.0, ANCHOR["O1"]), (0.23, ANCHOR["O1"]), (1.15, J1), (1.30, J1), (1.50, (1.98, 6.37)),
           (1.75, (2.80, 6.30)), (2.00, P1), (2.27, (4.75, 4.95)), (2.60, (5.85, 3.75)), (3.15, W1), (END, W1)],
    # O2: clears from the left elbow to the top right (spacing, takes X2 out of the lane)
    "O2": [(-PRE, (-2.30, 5.70)), (0.0, ANCHOR["O2"]), (1.27, ANCHOR["O2"]), (2.19, (-0.60, 7.10)), (3.16, W2), (END, W2)],
    # O3: inbounder out of bounds right of the basket; holds, reads, passes at 3.92, then steps in
    "O3": [(-PRE, (3.05, -1.15)), (0.0, ANCHOR["O3"]), (4.05, ANCHOR["O3"]), (4.72, (2.90, 0.40)), (END, (2.85, 0.55))],
    # O4: right block -> up the lane side of X4 -> FIRST screen (set 1.15, stationary to 2.25) -> steps up out of it and,
    #     without a dead stop, turns into his curl over the top of O5, dives to the left of the rim -> catch -> layup
    "O4": [(-PRE, (2.12, 2.75)), (0.0, ANCHOR["O4"]), (0.10, ANCHOR["O4"]), (0.56, (2.25, 3.90)), (1.15, S1), (2.25, S1),
           (2.65, (3.32, 5.38)), (2.92, (3.15, 5.50)), (3.15, (2.45, 5.52)), (3.34, P2), (3.58, (0.60, 5.15)), (3.86, (-0.45, 4.45)),
           (4.13, (-1.15, 3.55)), (4.42, C4), (4.92, R), (5.20, L), (5.70, LD), (END, LD)],
    # O5: left block; reads the first screen, crosses over X5 to the right side of the lane, SECOND screen (set 2.75,
    #     stationary to 3.60), then pops to the right elbow (outlet)
    "O5": [(-PRE, (-2.18, 2.75)), (0.0, ANCHOR["O5"]), (1.10, ANCHOR["O5"]), (1.60, (-1.40, 3.75)), (2.05, (-0.05, 4.40)),
           (2.42, (1.20, 4.72)), (2.75, S2), (3.60, S2), (4.30, (1.95, 5.55)), (END, (1.95, 5.55))],
    # X1: follows O1's jab (basket side), chases the curl, runs into O4's screen, slides over the top, trails to the corner
    "X1": [(-PRE, (2.85, 5.05)), (0.0, ANCHOR["X1"]), (0.36, ANCHOR["X1"]), (1.02, (2.15, 5.75)), (1.50, (2.15, 5.75)),
           (1.90, (2.70, 5.45)), (2.20, (3.15, 5.85)), (2.48, (3.85, 5.70)), (2.78, (4.75, 4.90)), (3.10, (5.55, 3.75)), (3.42, (6.10, 2.98)),
           (3.62, (6.25, 2.75)), (END, (6.25, 2.75))],
    # X2: follows O2's clear between him and the basket, sinks a step to help after the catch
    "X2": [(-PRE, (-2.75, 5.05)), (0.0, ANCHOR["X2"]), (1.47, ANCHOR["X2"]), (2.35, (-0.80, 6.55)), (3.34, (2.25, 8.35)),
           (4.60, (2.25, 8.35)), (5.15, (1.80, 7.80)), (END, (1.80, 7.80))],
    # X3: on the court facing the thrower; shades the right-corner outlet, reacts to the pass, sinks
    "X3": [(-PRE, (4.32, 1.15)), (0.0, ANCHOR["X3"]), (0.56, ANCHOR["X3"]), (1.79, (3.60, 0.55)), (4.10, (3.60, 0.55)),
           (4.75, (2.50, 1.60)), (END, (2.45, 1.65))],
    # X4: opens to let O4 up (basket side), SHOWS on O1's curl (drawn by the first action), recovers basket side of O4,
    #     chases the curl, runs into O5's screen, reroutes under it, late contest from behind
    "X4": [(-PRE, (2.78, 3.35)), (0.0, ANCHOR["X4"]), (0.30, ANCHOR["X4"]), (1.08, (3.55, 4.30)), (1.50, (3.55, 4.30)),
           (1.93, (4.05, 4.45)), (2.40, (4.05, 4.45)), (2.85, (3.45, 4.60)), (3.12, (2.85, 4.66)), (3.38, (2.33, 4.70)),
           (3.58, (2.24, 4.52)), (3.85, (1.70, 4.22)), (4.14, (0.85, 3.98)), (4.42, (0.10, 3.76)), (4.77, (-0.50, 3.30)),
           (5.15, (-0.70, 3.00)), (END, (-0.70, 3.00))],
    # X5: slides with O5 on his basket side, sees the dive late, one hedge step toward O4 (no switch), back to O5
    "X5": [(-PRE, (-1.28, 3.20)), (0.0, ANCHOR["X5"]), (1.25, ANCHOR["X5"]), (1.70, (-0.55, 3.35)), (2.25, (0.65, 3.95)),
           (2.80, (1.15, 4.15)), (3.40, (1.15, 4.15)), (3.75, (0.55, 4.33)), (4.20, (0.00, 4.35)), (4.85, (0.60, 4.60)),
           (END, (0.70, 4.70))],
}

KEYS = [("K0", 0.0, "Initial box: O3 has the ball out of bounds, O1/O2 at the elbows, O4/O5 on the blocks"),
        ("K1", 1.15, "FIRST screen set: O4 stationary on the basket side of O1, behind X1; O1 at the end of his jab"),
        ("K2", 2.25, "First action complete: O1 curls to the right corner, X1 trails, X4 has shown on him; O4 releases"),
        ("K3", 2.75, "SECOND screen set: O5 stationary on the right side of the lane; O4 steps up to start his curl"),
        ("K4", 3.34, "O4 curls over the top of O5; X4 (basket side) runs into O5's screen"),
        ("K5", 3.92, "O4 dives to the left of the rim; O3 releases the throw-in"),
        ("K6", 4.42, "O4 catches left of the rim"),
        ("K7", 4.92, "O4 releases the left-hand layup off the glass")]

STATE = {
    "K0": {"O1": "set (alive)", "O2": "set", "O3": "holding (out of bounds)", "O4": "set", "O5": "set", "X1": "stance (basket side)",
           "X2": "stance", "X3": "pressure stance (in court)", "X4": "stance", "X5": "stance"},
    "K1": {"O1": "end of jab (plant)", "O2": "set", "O3": "holding, reading", "O4": "FIRST SCREEN SET (stationary)", "O5": "set",
           "X1": "followed O1 up (basket side)", "X2": "stance", "X3": "shading the right outlet", "X4": "opened, basket side", "X5": "stance"},
    "K2": {"O1": "curling to the corner", "O2": "clearing", "O3": "holding", "O4": "releasing the screen", "O5": "crossing to the second screen",
           "X1": "trailing over the top", "X2": "following O2", "X3": "shading the outlet", "X4": "SHOW on O1 (drawn by the first action)", "X5": "sliding with O5"},
    "K3": {"O1": "corner", "O2": "top right", "O3": "reading", "O4": "step up, plant", "O5": "SECOND SCREEN SET (stationary)",
           "X1": "with O1", "X2": "with O2", "X3": "pressure", "X4": "recovered to O4 (basket side)", "X5": "with O5 (basket side)"},
    "K4": {"O1": "corner", "O2": "top right", "O3": "reading the curl", "O4": "curl (over the top of O5)", "O5": "screen (stationary, contact)",
           "X1": "with O1", "X2": "with O2", "X3": "pressure", "X4": "CONTACT with the screen (delayed)", "X5": "sees the dive late"},
    "K5": {"O1": "corner", "O2": "top right", "O3": "PASS release", "O4": "diving to the rim", "O5": "turning to the ball",
           "X1": "with O1", "X2": "with O2", "X3": "reacting to the pass", "X4": "rerouting under the screen", "X5": "hedge step (no switch)"},
    "K6": {"O1": "corner", "O2": "top right", "O3": "stepping in", "O4": "CATCH", "O5": "popping to the elbow",
           "X1": "with O1", "X2": "help side", "X3": "sinking", "X4": "chasing (trailing)", "X5": "late"},
    "K7": {"O1": "corner", "O2": "top right", "O3": "in court", "O4": "LAYUP release (airborne)", "O5": "outlet at the elbow",
           "X1": "with O1", "X2": "help side", "X3": "sinking", "X4": "late contest from behind", "X5": "back to O5"},
}
BALL_OWNER = {"K0": "O3", "K1": "O3", "K2": "O3", "K3": "O3", "K4": "O3", "K5": "O3 (release)", "K6": "O4", "K7": "O4 (release)"}
SCREEN_STATE = {"K0": "none", "K1": "screen 1 SET (O4 on X1)", "K2": "screen 1 released; O5 approaching", "K3": "screen 2 SET (O5 on X4's line)",
                "K4": "screen 2 set, X4 in contact", "K5": "screen 2 set (X4 rerouting)", "K6": "screen 2 released", "K7": "none"}
REACTION = {
    "K0": "none (formation)", "K1": "X1 follows O1's jab up; X4 opens to let O4 up and stays basket side",
    "K2": "X1 runs into the first screen and trails; X4 SHOWS on O1's curl (the first action draws him)",
    "K3": "X4 recovers to O4 on his basket side; X5 slides with O5 on his basket side",
    "K4": "X4 chases O4's curl on the basket side and runs into O5's chest: delayed", "K5": "X4 reroutes under the screen; X5 one hedge step at O4, no switch",
    "K6": "X4 trails ~1.8 m; X5 ~2.3 m", "K7": "late contest from behind (X4 ~1.1 m)"}

CAUSES = {  # owner times; every defender movement onset must follow a declared cause by >= 0.15 s
    "X1": [{"t": -PRE, "cause": "pre-roll: guards O1"}, {"t": 0.23, "cause": "O1 jabs up and in: follows, basket side"},
           {"t": 1.30, "cause": "O1 plants and curls: chases"}],
    "X2": [{"t": -PRE, "cause": "pre-roll: guards O2"}, {"t": 1.27, "cause": "O2 clears: follows"}, {"t": 4.42, "cause": "O4 catches: sinks to help"}],
    "X3": [{"t": -PRE, "cause": "pre-roll: guards the thrower"}, {"t": 0.23, "cause": "O1/O4 action on the right: shades the right-side outlet"},
           {"t": 3.92, "cause": "O3 passes: turns and sinks"}],
    "X4": [{"t": -PRE, "cause": "pre-roll: guards O4"}, {"t": 0.10, "cause": "O4 walks up to screen: opens to let him up, basket side"},
           {"t": 1.30, "cause": "O1 curls over the screen: shows (help)"}, {"t": 2.25, "cause": "O4 releases: recovers to him"},
           {"t": 2.72, "cause": "O4 plants and curls: chases"}, {"t": 3.38, "cause": "hits O5's screen: reroutes under it"}],
    "X5": [{"t": -PRE, "cause": "pre-roll: guards O5"}, {"t": 1.10, "cause": "O5 crosses: slides with him, basket side"},
           {"t": 3.32, "cause": "O4 curls past O5: hedge step at him (no switch)"}, {"t": 4.42, "cause": "O4 has caught: back to O5"}],
}


def lerp_track(tr, t):
    if t <= tr[0][0]:
        return tr[0][1]
    for (t0, p0), (t1, p1) in zip(tr, tr[1:]):
        if t0 <= t <= t1:
            u = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            return (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u)
    return tr[-1][1]


def engine_tracks():
    out = {}
    for pid, pts in TR.items():
        wps = []
        for i, (t, p) in enumerate(pts):
            w = [r3(t + PRE), *E(p)]
            if i == 0:
                w.append("fly")
            wps.append(w)
        out[pid] = wps
    return out


et = lambda t: r3(t + PRE)
ST = lambda f, a, b: {"type": "stance", "from": et(a), "to": et(b), "face": f}
FACE = lambda f, a, b: {"type": "face", "from": et(a), "to": et(b), "face": f}


def play():
    acts = {
        "O1": [FACE("ball", -PRE, M["end"])],
        "O2": [FACE("ball", -PRE, M["end"])],
        "O3": [FACE("O4", -PRE, 0.6), FACE("O1", 0.65, 2.30), FACE("O4", 2.35, M["rel"] + 0.3), FACE("ball", M["rel"] + 0.35, M["end"])],
        "O4": [FACE("ball", -PRE, 0.15), {"type": "screen", "from": et(M["screen1_set"] + 0.02), "to": et(M["screen1_release"]), "face": "X1"},
               FACE("O5", M["screen1_release"] + 0.05, M["o4_plant"]),
               {"type": "catchReady", "from": et(M["rel"] - 0.1), "to": et(M["catch"] + 0.05), "face": "O3"}],
        "O5": [FACE("ball", -PRE, 1.25), {"type": "screen", "from": et(M["screen2_set"] + 0.02), "to": et(M["screen2_release"]), "face": "X4"},
               FACE("ball", M["screen2_release"] + 0.05, M["end"])],
        "X1": [ST("O1", -PRE, M["end"])],
        "X2": [ST("O2", -PRE, M["catch"]), ST("ball", M["catch"] + 0.05, M["end"])],
        "X3": [ST("ball", -PRE, M["end"])],
        "X4": [ST("O4", -PRE, 1.15), {"type": "help", "from": et(1.20), "to": et(1.90), "face": "O1"}, ST("O4", 1.95, M["lay"] - 0.2),
               {"type": "contest", "from": et(M["lay"] - 0.15), "to": et(M["make"]), "face": "O4"}],
        "X5": [ST("O5", -PRE, 3.05), {"type": "help", "from": et(3.10), "to": et(3.95), "face": "O4"}, ST("O5", 4.0, M["end"])],
    }
    ball = [{"type": "hold", "player": "O3", "from": 0, "to": et(M["rel"]), "pocket": True},
            {"type": "pass", "from": "O3", "to": "O4", "t0": et(M["rel"]), "t1": et(M["catch"]), "style": "chest", "lead": True, "eyes": 0.25},
            {"type": "hold", "player": "O4", "from": et(M["catch"]), "to": et(M["lay"]), "pocket": True},
            {"type": "layup", "player": "O4", "t0": et(M["lay"]), "t1": et(M["make"]), "make": True, "hand": -1, "H": 0.45,
             "glass": [0.27, 3.42]}]
    players = [{"id": "O1", "team": "O", "role": "Right elbow: first-screen beneficiary; jab, exits over O4 to the right perimeter (the apparent first option)"},
               {"id": "O2", "team": "O", "role": "Left elbow: clears to the top / right of the key (spacing, keeps X2 away)"},
               {"id": "O3", "team": "O", "role": "Inbounder out of bounds right of the basket; reads both screens, passes to O4"},
               {"id": "O4", "team": "O", "role": "Right block: FIRST screener (for O1), then uses O5's screen and scores (the hidden layup)"},
               {"id": "O5", "team": "O", "role": "Left block: SECOND screener (screens O4's defender X4)"},
               {"id": "X1", "team": "X", "guards": "O1", "role": "Follows O1, runs into the first screen, trails to the wing"},
               {"id": "X2", "team": "X", "guards": "O2", "role": "Follows O2's clear, help side"},
               {"id": "X3", "team": "X", "guards": "O3", "role": "On the court facing the thrower, shades the right outlet"},
               {"id": "X4", "team": "X", "guards": "O4", "role": "Shows on O1 (drawn by the first action), recovers late, hit by O5's screen"},
               {"id": "X5", "team": "X", "guards": "O5", "role": "Stays with O5 on his high side; sees the cut late, no switch"}]
    marks = {k: et(v) for k, v in M.items() if k not in ("start", "end")}
    marks.update({"start": 0.0, "end": DUR})
    return {"id": "hidden-layup", "title": "E2A The Hidden Layup (BLOB box, screen the screener, layup)",
            "duration": DUR, "concept": "blob-box-screen-the-screener", "kitSet": "iq",
            "source": "Original E2A 5v5 possession (owner brief 2026-11-28 22:47Z). Reference video not available: reconstructed (Class B/C).",
            "squareUp": True, "catchV2": 2, "handBallClear": True, "v33": "compile", "realism": 3, "v4": True, "motionTune": {"capLeg": 0.93},
            "inbound": {"player": "O3", "release": et(M["rel"]), "limit": 5.0, "margin": 0.5},
            "canonical": "tactical/hidden-layup/e2a_hidden_layup.json", "players": players, "tracks": engine_tracks(),
            "ball": ball, "marks": marks, "actions": acts, "claims": [], "screens": [],
            "coords": {"system": "repo (engine)", "owner_to_engine": f"x = -owner x, y = owner y, t = owner t + {PRE}", "basket": [0, 1.575]},
            "v33extra": v33extra(), "v33still": v33still(),
            "notes": ["Generated by tactical/specs/_gen-hidden-layup.py from the canonical possession."]}


def v33extra():
    return {
        "O1": [{"k": "look", "t": et(0.35), "at": "O3", "b": 0.25}, {"k": "burst", "t": et(M["o1_plant"] + 0.02), "side": 1, "wide": 0.3},
               {"k": "look", "t": et(1.9), "at": "O3", "b": 0.2}],
        "O3": [{"k": "look", "t": et(0.7), "at": "O1", "b": 0.2}, {"k": "look", "t": et(2.4), "at": "O4", "b": 0.18}],
        "O4": [{"k": "look", "t": et(0.45), "at": "X1", "b": 0.2}, {"k": "look", "t": et(1.85), "at": "O5", "b": 0.2},
               {"k": "burst", "t": et(M["o4_plant"] + 0.02), "side": 0, "wide": 0.3},
               {"k": "look", "t": et(2.85), "at": "O3", "b": 0.15}, {"k": "look", "t": et(M["catch"] + 0.12), "at": "rim", "b": 0.15}],
        "O5": [{"k": "look", "t": et(1.4), "at": "X4", "b": 0.2}, {"k": "look", "t": et(3.3), "at": "ball", "b": 0.2}],
        "X1": [{"k": "look", "t": et(1.2), "at": "O1", "b": 0.12}],
        "X4": [{"k": "look", "t": et(1.2), "at": "O1", "b": 0.15}, {"k": "look", "t": et(1.9), "at": "O4", "b": 0.15}],
        "X5": [{"k": "look", "t": et(2.2), "at": "ball", "b": 0.2}, {"k": "look", "t": et(3.05), "at": "O4", "b": 0.12}],
    }


def v33still():
    return {"O3": [[0.0, et(M["rel"] - 0.25)]]}


def sample_engine(play_path, owner_times):
    import subprocess
    out = subprocess.run(["npx", "tsx", "scripts/sample-play-positions.mts", play_path, *[str(et(t)) for t in owner_times]],
                         cwd=T, capture_output=True, text=True, check=True).stdout
    raw = json.loads(out)
    return {t: raw[str(et(t)) if str(et(t)) in raw else repr(float(et(t)))] for t in owner_times}


def canonical(sampled):
    kfs = []
    for k, t, what in KEYS:
        row = {"k": k, "t": t, "what": what, "ball_owner": BALL_OWNER[k], "screen_state": SCREEN_STATE[k],
               "defensive_reaction": REACTION[k], "players": {}}
        for pid in TR:
            ex, ey, vx, vy = sampled[t][pid]
            row["players"][pid] = {"pos": [r3(-ex), r3(ey)], "root_velocity": [r3(-vx), r3(vy)], "speed": r3(math.hypot(vx, vy)),
                                   "state": STATE[k][pid], "assignment": ("guards " + pid.replace("X", "O")) if pid[0] == "X" else "offence"}
        kfs.append(row)
    return {
        "schema": "e2a-tactical-play/1", "id": "e2a_hidden_layup", "episode": "The Hidden Layup: box BLOB, screen the screener",
        "status": "CANONICAL (designed from the owner brief 2026-11-28 22:47Z). Every render, replay and graphic is generated from this file.",
        "reference": {"file": "WhatsApp Video 2026-11-28 at 23.39.04.mp4", "available": True, "frames": "576x1024, 13.37 s, inspected at 4 fps",
                      "note": "Uploaded 2026-11-28 after the first pass. Class A (observed, from its overhead diagram): box set, O3 inbounds from the right of the basket; O4 steps up and screens on the basket side of O1; O1 curls to the right corner; O2 clears to the top right; O5 crosses the lane and screens O4's defender; O4 curls over the top of O5 and dives to the left of the rim; O3 passes across under the basket for the layup. Class B/C: the defence (live footage too small to read), all timings, the exact spots. Watermarked third-party clip: used only as a coaching reference, nothing copied."},
        "originality": "Original E2A 5v5 possession. Coaching principles only; no copied diagrams, footage or graphics.",
        "principle_sources": [
            "FIBA Official Basketball Rules 2024, art. 17 Throw-in (thrower out of bounds, 5 s release, may not touch the court before the release)",
            "FIBA Official Basketball Rules 2024, art. 33.7 Screening: legal and illegal (stationary, both feet, cylinder; one normal step outside vision; 1-2 steps vs a moving opponent)",
            "FIBA WABC Coaching Manual: box set out of bounds, screen the screener (the first screener becomes the second option)",
            "Coach's Clipboard / Breakthrough Basketball: BLOB box plays, the first screen must look real to draw the help"],
        "coordinates": {"system": "owner", "origin": "centre of the attacking endline", "x": "lateral metres; negative = LEFT of the overhead diagram (basket at the top)",
                        "y": "metres from the endline toward half court", "hoop": [0, 1.575, 3.05], "units": "player centres",
                        "engine_mapping": "engine x = -owner x, engine y = owner y, engine t = owner t + engine_offset_s", "engine_offset_s": PRE},
        "anchors_brief": {k: list(v) for k, v in ANCHOR_BRIEF.items()},
        "anchors_T0": {k: list(v) for k, v in ANCHOR.items()},
        "designed_spots": {"O1_jab": list(J1), "screen1_spot_O4": list(S1), "O1_brush": list(P1), "O1_wing": list(W1), "O4_read": list(R4),
                           "screen2_spot_O5": list(S2), "O4_brush": list(P2), "O4_catch": list(C4), "O4_release": list(R), "O4_landing": list(L),
                           "O2_clear": list(W2)},
        "timeline_owner_s": M,
        "players": play()["players"],
        "keyframes": kfs,
        "tracks_owner": {k: [[r3(t), [r3(p[0]), r3(p[1])]] for t, p in v] for k, v in TR.items()},
        "ball_events": [
            {"t": 0.0, "event": "the ball is at O3's disposal out of bounds (5 s count starts)"},
            {"t": M["rel"], "event": "throw-in release O3 -> O4 (chest pass under the basket, lead)"}, {"t": M["catch"], "event": "O4 catches (K6)"},
            {"t": M["lay"], "event": "layup release, left hand, off the glass (K7)"}, {"t": M["make"], "event": "make"}],
        "screens": [
            {"n": 1, "screener": "O4", "screened": "X1", "for": "O1", "type": "blind screen on the ball side of the elbow defender",
             "set_at": M["screen1_set"], "released_at": M["screen1_release"], "spot": list(S1)},
            {"n": 2, "screener": "O5", "screened": "X4", "for": "O4", "type": "screen the screener (in the middle-left of the paint, on X4's recovery line)",
             "set_at": M["screen2_set"], "released_at": M["screen2_release"], "spot": list(S2)}],
        "throw_in": {"thrower": "O3", "spot": list(ANCHOR["O3"]), "release_s": M["rel"], "limit_s": 5.0,
                     "rule": "FIBA art. 17: out of bounds at the designated place, release within 5 s, no court contact before the release"},
        "coverage": {"name": "man-to-man, X4 shows on the first action, no switch on the second screen",
                     "honesty": "This is ONE designed coverage. If X4 stays home on O4 or X5 switches early, the layup is not there and the play becomes a different read (O5 slips / O1 outlet)."},
        "defensive_causes": CAUSES,
        "corrections_log": [
            {"date": "2026-11-28", "what": "anchors T0", "change": "all ten brief anchors kept exactly (validator: no overlap, O3 out of bounds, everyone else in bounds). The reference board draws a slightly wider, higher box (blocks ~(+-2.9, 2.5), elbows ~(+-2.9, 6.2)); the brief's anchors are used because the board is schematic"},
            {"date": "2026-11-28", "what": "O1 destination (brief K2 (+5.6, 6.5)) -> right corner (6.90, 2.40)", "change": "the reference board shows O1 curling around O4 toward the baseline and finishing in the right corner (~(+7.0, 2.4)), not at the right wing. Class A wins over the brief's proposed coordinate"},
            {"date": "2026-11-28", "what": "O2 destination (brief K2 (+0.8, 8.2)) -> top right (2.60, 9.00)", "change": "reference board: O2 clears diagonally to ~(+2.8, 9.2)"},
            {"date": "2026-11-28", "what": "second screen spot (brief K3 (-0.2, 3.7)) -> (1.70, 4.80)", "change": "reference board: O5 crosses to the right side of the lane (~(+1.7, 4.8)) and O4 curls OVER THE TOP of him before diving to the left of the rim. The brief's spot would have O4 cut on the baseline side of O5, a different action"},
            {"date": "2026-11-28", "what": "O4 route to the first screen", "change": "a straight line from the right block to the screen spot runs through X4's anchor. O4 walks up the lane side first (2.25, 3.90) and X4 opens to (3.55, 4.30), basket side"},
            {"date": "2026-11-28", "what": "first screen spot", "change": "basket side of O1 as in the reference, behind X1 at (3.20, 5.12): set 1.22 m from X1 (one normal step, outside his vision) after O1's jab took X1 up"},
            {"date": "2026-11-28", "what": "O5 route", "change": "a straight line from the left block to the screen spot runs through X5's anchor. O5 crosses above him (-1.40, 3.75) while X5 slides on his basket side"},
            {"date": "2026-11-28", "what": "X4 coverage (Class C)", "change": "the reference shows no defence. X4 SHOWS on O1's curl (the first action draws him), recovers on O4's basket side, and O5 sits on that chase line, so X4 runs into the screen while O4 curls over the top"}],
        "lesson": {
            "video_id": "e2a-hidden-layup-blob-v2", "play_name": "The Hidden Layup", "concept": "BLOB box: screen the screener",
            "formation": "box (two elbows, two blocks), thrower right of the basket",
            "phases": ["box set", "first screen (O4 for O1)", "decoy exit + defensive help", "second screen (O5 on X4)", "cut", "throw-in pass", "catch", "layup"],
            "coaching_points": ["the first screen must look real: O1 sells the jab and exits hard", "O4 holds the screen until O1 is gone, then reads O5",
                                "O5 sets on X4's recovery line with time and space (legal)", "O4 brushes O5's shoulder: no gap for X4",
                                "O3 passes when O4 clears the screen, away from X3"],
            "questions": [{"q": "Who is the real scoring target?", "a": "O4, the first screener"},
                          {"q": "Which screen creates the advantage?", "a": "the second (O5 on X4)"},
                          {"q": "Why can't X4 recover?", "a": "he helped on O1's exit, recovered on O4's high side and ran into O5"},
                          {"q": "How could the defence stop it?", "a": "X4 stays home, or X5 switches onto O4 (then O5 slips to the rim)"}]},
    }


if __name__ == "__main__":
    p = play()
    os.makedirs(os.path.join(T, "tactical", "hidden-layup"), exist_ok=True)
    out = os.path.join(T, "tactical", "plays", "hidden-layup.json")
    json.dump(p, open(out, "w"), indent=1)
    can = canonical(sample_engine(out, [k[1] for k in KEYS]))
    cout = os.path.join(T, "tactical", "hidden-layup", "e2a_hidden_layup.json")
    json.dump(can, open(cout, "w"), indent=1)
    print("wrote", out, "and", cout)
