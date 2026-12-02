#!/usr/bin/env python3
"""E2A SPORTS - BASKETBALL IQ "DOUBLE PIN" vs the 2-3 zone (owner brief 2026-12-02 10:11Z).

Reconstructed from the owner's reference Reel (WhatsApp 2026-12-02 10.54.08, Dustin Aubert "Double Pin", UConn clips) by
VISUAL analysis only (owner chose no transcription). Evidence and confidence per element:
tactical/episodes/dpin/docs/double-pin-reference-analysis.md. The creator's own half-court diagram (reference 18.5-22 s)
fixes the base geometry; clips at 0-5 / 33-38 s (shooter), 72-87 s ("Over", "Help", screener finishes) and 88-102 s
("Seal") fix the three reads. Orientation: the creator's diagram (basket at the top) = owner overhead, owner x = diagram x.

  COMMON   2-3 zone. O1 top-left slot with the ball, O2 left wing, O5 left block, O3 right slot, O4 right short corner.
           BOOMERANG  O1 -> O2 -> back to O1 (the top of the zone jumps out and back), then O1 -> O2 again: the zone shifts
                      to the left, X4 sinks to the middle of the back line, the right side is thin.
           EXCHANGE   O3 (right slot) runs DOWN and O4 (right short corner) runs UP: their paths cross.
           DOUBLE PIN O4 pins the top-right defender X2 (at the elbow, from the outside), O3 pins the back-right defender
                      X4 (in the lane, from the outside). O1 relocates behind them to the right wing (the spot O3 left).
           SKIP       O2 throws the overhead skip pass over the zone to O1.
  READ A   SHOOTER    both pins hold -> nobody can close out -> catch-and-shoot three.
  READ B   SCREENER   X2 goes OVER the top of O4's pin and closes out hard -> O1 attacks the closeout baseline,
                      X5 must HELP -> O4 (the screener nobody guards) dives down the lane -> pass -> layup.
  READ C   SEAL       X4 fights over the top of O3's pin to close out -> X5 slides to the block -> O3 SEALS X5 on his
                      back -> O1 one dribble to the baseline side, bounce pass -> drop step -> layup.

Coordinates (owner): FIBA half court, metres, origin = centre of the attacking baseline, x lateral (negative = LEFT of
the overhead with the basket at the top), y toward half court, basket (0, 1.575, 3.05). Engine: x = -x, t = t + PRE.
Every move is a minimum-jerk move along a rounded polyline (tactical/specs/_e2a_locomotion.py).
  python3 tactical/specs/_gen-dpin.py   -> tactical/plays/dpin-{shooter,over,seal}.json + tactical/dpin/e2a_dpin-*.json
"""
import copy, json, math, os, subprocess, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
sys.path.insert(0, D)
import _e2a_locomotion as LOC  # noqa: E402

PRE = 5.0
STEP = 0.04
r3 = lambda x: round(x, 3)
E = lambda p: [r3(-p[0]), r3(p[1])]
et = lambda t: r3(t + PRE)

START = {"O1": (-1.00, 8.60), "O2": (-6.00, 5.60), "O3": (4.30, 7.00), "O4": (5.60, 2.90), "O5": (-2.85, 1.90),
         "X1": (-1.40, 6.30), "X2": (1.70, 6.60), "X3": (-3.00, 2.60), "X4": (3.10, 2.60), "X5": (0.10, 2.50)}

# ----------------------------------------------------------------------------------------------- common timeline (owner s)
C = {"p1": 0.00, "p1c": 0.55,        # O1 -> O2
     "p2": 0.95, "p2c": 1.45,        # BOOMERANG: O2 -> O1
     "p3": 2.05, "p3c": 2.60,        # O1 -> O2 again: the zone shifts left
     "exch": 1.95,                   # EXCHANGE starts (O3 down, O4 up)
     "reloc": 2.20,                  # O1 starts relocating to the right wing
     "pins": 4.00,                   # both pins established (stationary)
     "skip": 4.10, "catch": 4.95}    # overhead skip O2 -> O1

PIN_O4 = (1.25, 5.60)   # O4 on X2's outside (right) shoulder at the elbow
PIN_O3 = (2.55, 2.95)   # O3 on X4's outside (right / top) shoulder in the lane
WING = (5.20, 6.50)     # O1's catch spot (the right wing O3 left): 7.17 m from the hoop, outside the arc

COMMON = {   # pid: [(t0, t1, kind, polyline)]
    "O1": [(2.20, 4.40, "cut", [(-1.00, 8.60), (0.80, 8.90), (3.10, 8.40), (4.60, 7.30), WING])],
    "O3": [(1.95, 3.60, "cut", [(4.30, 7.00), (4.30, 5.30), (3.60, 3.70), PIN_O3])],
    "O4": [(2.40, 4.00, "cut", [(5.60, 2.90), (4.40, 3.20), (2.70, 4.50), PIN_O4])],
    "X1": [(0.25, 1.15, "shuffle", [(-1.40, 6.30), (-3.30, 5.20)]),
           (1.40, 2.25, "shuffle", [(-3.30, 5.20), (-1.50, 6.30)]),
           (2.30, 3.25, "shuffle", [(-1.50, 6.30), (-3.50, 5.05)])],
    "X2": [(0.20, 1.00, "shuffle", [(1.70, 6.60), (-0.30, 6.90)]),
           (1.10, 1.90, "shuffle", [(-0.30, 6.90), (1.20, 6.80)]),
           (2.25, 3.20, "shuffle", [(1.20, 6.80), (0.50, 5.30)])],
    "X3": [(0.20, 0.95, "adjust", [(-3.00, 2.60), (-3.80, 3.10)]),
           (1.10, 1.85, "adjust", [(-3.80, 3.10), (-3.10, 2.65)]),
           (2.25, 3.00, "adjust", [(-3.10, 2.65), (-3.90, 3.20)])],
    "X5": [(0.25, 1.00, "adjust", [(0.10, 2.50), (-0.80, 2.50)]),
           (1.10, 1.90, "adjust", [(-0.80, 2.50), (0.05, 2.50)]),
           (2.30, 3.10, "adjust", [(0.05, 2.50), (-1.00, 2.40)])],
    "X4": [(0.30, 1.05, "adjust", [(3.10, 2.60), (1.90, 2.45)]),
           (1.15, 1.95, "adjust", [(1.90, 2.45), (2.90, 2.55)]),
           (2.35, 3.20, "adjust", [(2.90, 2.55), (1.60, 2.50)])],
}

COMMON_CAUSES = {
    "X1": [{"t": -PRE, "cause": "set: top-left of the 2-3, O1 has the ball in his area"},
           {"t": 0.0, "cause": "O1 passes to the left wing: X1 jumps out to the ball"},
           {"t": 0.95, "cause": "BOOMERANG: the ball comes straight back to O1, X1 recovers to the top"},
           {"t": 2.05, "cause": "O1 swings it to O2 again: X1 closes out to the wing"}],
    "X2": [{"t": -PRE, "cause": "set: top-right of the 2-3"},
           {"t": 0.0, "cause": "ball to the left wing: X2 slides to the middle of the top"},
           {"t": 0.95, "cause": "boomerang back to O1: X2 recovers to his side"},
           {"t": 2.05, "cause": "ball to the left wing again: X2 sinks to the nail / elbow (ball-side help)"}],
    "X3": [{"t": -PRE, "cause": "set: left low area, O5 on his block"},
           {"t": 0.0, "cause": "ball on his wing: X3 steps up toward the wing"},
           {"t": 0.95, "cause": "ball back at the top: X3 returns"},
           {"t": 2.05, "cause": "ball on his wing again: X3 steps up"}],
    "X5": [{"t": -PRE, "cause": "set: middle low, protects the rim"},
           {"t": 0.0, "cause": "ball on the left wing: X5 shades ball-side"},
           {"t": 0.95, "cause": "ball back at the top: X5 back to the middle"},
           {"t": 2.05, "cause": "ball on the left wing again: X5 shades ball-side"}],
    "X4": [{"t": -PRE, "cause": "set: right low area"},
           {"t": 0.0, "cause": "ball on the far wing: X4 sinks to the middle of the back line (weak side)"},
           {"t": 0.95, "cause": "ball back at the top: X4 returns"},
           {"t": 2.05, "cause": "ball on the far wing again: X4 sinks to the middle (the right side is empty)"}],
}

# ----------------------------------------------------------------------------------------------- the three reads
VARIANTS = {
    "shooter": {
        "title": "READ A - SHOOTER: both pins hold, catch-and-shoot three",
        "M": {"shot": 5.30, "make": 6.35, "end": 7.40},
        "moves": {
            "X2": [(5.00, 5.45, "adjust", [(0.50, 5.30), (0.75, 5.95)]),
                   (5.45, 6.70, "run", [(0.75, 5.95), (1.70, 6.85), (3.50, 7.00)])],
            "X4": [(4.20, 4.90, "adjust", [(1.60, 2.50), (2.05, 3.15)]),
                   (5.50, 6.70, "run", [(2.05, 3.15), (2.30, 4.10), (3.60, 4.60)])],
            "X5": [(4.35, 5.20, "adjust", [(-1.00, 2.40), (0.60, 2.55)])],
            "X3": [(4.40, 5.20, "adjust", [(-3.90, 3.20), (-2.20, 2.60)])],
            "X1": [(4.30, 5.40, "run", [(-3.50, 5.05), (-1.60, 6.90)])],
        },
        "screens": [("O4", "X2", 4.00, 6.20), ("O3", "X4", 3.60, 6.20)],
        "causes": {"X2": [{"t": 4.80, "cause": "O1 catches: X2 tries to get out, runs into O4's pin"},
                          {"t": 5.30, "cause": "shot released: X2 goes around the pin, too late"}],
                   "X4": [{"t": 4.10, "cause": "skip pass in the air: X4 tries to get out, held by O3's pin"},
                          {"t": 5.30, "cause": "shot released: X4 goes around the pin to rebound / contest, too late"}],
                   "X5": [{"t": 4.10, "cause": "skip to the right wing: X5 slides back to the middle"}],
                   "X3": [{"t": 4.10, "cause": "ball leaves his side: X3 sinks back to the lane"}],
                   "X1": [{"t": 4.10, "cause": "skip over his head: X1 sprints back to the top, far too far"}]},
        "ball": lambda: [{"type": "hold", "player": "O1", "from": et(C["catch"]), "to": et(5.30)},
                         {"type": "shot", "player": "O1", "t0": et(5.30), "t1": et(6.35), "make": True, "three": True}],
        "actions": {"X2": [("contest", 5.75, 6.40, "O1")]},
    },
    "over": {
        "title": "READ B - SCREENER: X2 goes over the pin, X5 helps, the screener dives",
        "M": {"drive": 5.15, "pickup": 5.90, "x5help": 5.30, "dive": 5.55, "rel": 6.15, "catch2": 6.75, "lay": 7.15, "make": 7.55, "end": 8.20},
        "moves": {
            "X4": [(4.20, 4.90, "adjust", [(1.60, 2.50), (1.95, 2.75)])],
            "X2": [(3.50, 5.85, "run", [(0.50, 5.30), (1.05, 7.60), (2.60, 8.65), (4.25, 7.60)]),
                   (5.95, 6.85, "run", [(4.25, 7.60), (4.10, 6.80), (3.80, 6.30)])],
            "O1": [(5.10, 5.90, "cut", [WING, (4.20, 6.00), (3.30, 5.30)])],
            "X5": [(4.30, 5.15, "adjust", [(-1.00, 2.40), (0.55, 2.55)]),
                   (5.25, 6.15, "run", [(0.55, 2.55), (2.55, 4.00)]),
                   (6.30, 7.10, "run", [(2.55, 4.00), (1.20, 3.95)])],
            "O4": [(5.55, 7.15, "cut", [PIN_O4, (0.30, 4.70), (-0.60, 3.55), (-0.60, 2.75)])],
            "X3": [(4.40, 5.20, "adjust", [(-3.90, 3.20), (-2.60, 2.70)]),
                   (6.70, 7.35, "run", [(-2.60, 2.70), (-1.55, 2.35)])],
            "X1": [(4.30, 5.40, "run", [(-3.50, 5.05), (-1.40, 6.90)])],
        },
        "screens": [("O3", "X4", 3.60, 6.80)],
        "causes": {"X2": [{"t": 3.45, "cause": "reads O1 relocating to the empty wing: X2 jumps OVER the top before O4's pin is planted"},
                          {"t": 5.60, "cause": "O1 has driven past his closeout: X2 chases from behind"}],
                   "X5": [{"t": 4.10, "cause": "skip to the right wing: X5 slides back to the middle"},
                          {"t": 5.15, "cause": "O1 is driving at the rim with nobody in front: X5 MUST HELP"},
                          {"t": 6.15, "cause": "pass goes past him: X5 turns and chases O4, late"}],
                   "X4": [{"t": 4.10, "cause": "skip pass in the air: X4 tries to get out, held by O3's pin"}],
                   "X3": [{"t": 4.10, "cause": "ball leaves his side: X3 sinks back to the lane"},
                          {"t": 6.50, "cause": "O4 has caught the lob at the rim: X3 leaves O5 to contest, late"}],
                   "X1": [{"t": 4.10, "cause": "skip over his head: X1 sprints back to the top"}]},
        "ball": lambda: [{"type": "hold", "player": "O1", "from": et(C["catch"]), "to": et(5.12)},
                         {"type": "hold", "player": "O1", "from": et(5.12), "to": et(5.90), "dribble": True, "hand": 1},
                         {"type": "hold", "player": "O1", "from": et(5.90), "to": et(6.15)},
                         {"type": "pass", "from": "O1", "to": "O4", "t0": et(6.15), "t1": et(6.75), "style": "overhead", "arc": 3.3, "lead": True, "eyes": 0.2},
                         {"type": "hold", "player": "O4", "from": et(6.75), "to": et(7.15)},
                         {"type": "layup", "player": "O4", "t0": et(7.15), "t1": et(7.55), "make": True, "hand": 1, "H": 0.42}],
        "actions": {"X2": [("closeout", 4.80, 5.60, "O1")], "X5": [("closeout", 5.30, 6.25, "O1")], "X3": [("contest", 6.90, 7.55, "O4")],
                    "O4": [("catchReady", 6.15, 6.75, "O1")]},
    },
    "seal": {
        "title": "READ C - SEAL: X4 fights over the pin, O3 seals X5 on his back",
        "M": {"dribble": 5.15, "pickup": 6.00, "seal": 5.30, "rel": 6.08, "catch2": 6.55, "lay": 7.10, "make": 7.50, "end": 8.28},
        "moves": {
            "X4": [(4.10, 5.55, "closeout", [(1.60, 2.50), (2.00, 3.70), (3.30, 5.00), (4.50, 5.85)]),
                   (5.55, 6.20, "shuffle", [(4.50, 5.85), (5.20, 5.95)])],
            "X5": [(4.25, 5.35, "run", [(-1.00, 2.40), (0.90, 2.70), (1.45, 3.10)]),
                   (6.60, 7.25, "run", [(1.45, 3.10), (0.60, 2.65)])],
            "O3": [(4.60, 5.30, "adjust", [PIN_O3, (2.25, 2.05)]),
                   (6.55, 7.10, "run", [(2.25, 2.05), (1.42, 1.50)])],
            "O1": [(5.15, 6.00, "cut", [WING, (6.35, 4.40)])],
            "X2": [(5.00, 5.45, "adjust", [(0.50, 5.30), (0.75, 5.95)]),
                   (5.60, 6.70, "run", [(0.75, 5.95), (1.70, 6.80), (3.30, 6.80)])],
            "X3": [(4.40, 5.20, "adjust", [(-3.90, 3.20), (-2.20, 2.60)]),
                   (6.30, 7.00, "run", [(-2.20, 2.60), (-0.90, 2.10)])],
            "X1": [(4.30, 5.40, "run", [(-3.50, 5.05), (-1.40, 6.90)])],
        },
        "screens": [("O4", "X2", 4.00, 6.30), ("O3", "X4", 3.60, 4.55)],
        "causes": {"X4": [{"t": 4.05, "cause": "reads the skip: X4 fights OVER the top of O3's pin to close out the shooter"},
                          {"t": 5.15, "cause": "O1 rips to the baseline side: X4 slides with him"}],
                   "X5": [{"t": 4.10, "cause": "X4 has left the back-right: zone rule, X5 slides to cover the block"},
                          {"t": 6.55, "cause": "O3 has the ball sealed under the rim: X5 turns, late"}],
                   "X2": [{"t": 4.80, "cause": "O1 catches: X2 tries to get out, runs into O4's pin"},
                          {"t": 5.45, "cause": "ball goes inside: X2 releases from the pin to help, too late"}],
                   "X3": [{"t": 4.10, "cause": "ball leaves his side: X3 sinks back to the lane"},
                          {"t": 6.08, "cause": "pass goes inside: X3 rotates to the rim, late"}],
                   "X1": [{"t": 4.10, "cause": "skip over his head: X1 sprints back to the top"}]},
        "ball": lambda: [{"type": "hold", "player": "O1", "from": et(C["catch"]), "to": et(5.12)},
                         {"type": "hold", "player": "O1", "from": et(5.12), "to": et(6.00), "dribble": True, "hand": 1},
                         {"type": "hold", "player": "O1", "from": et(6.00), "to": et(6.08)},
                         {"type": "pass", "from": "O1", "to": "O3", "t0": et(6.08), "t1": et(6.55), "style": "bounce", "eyes": 0.2},
                         {"type": "hold", "player": "O3", "from": et(6.55), "to": et(7.10)},
                         {"type": "layup", "player": "O3", "t0": et(7.10), "t1": et(7.50), "make": True, "hand": 1, "H": 0.42}],
        "actions": {"X4": [("closeout", 4.70, 5.55, "O1")], "X3": [("contest", 7.05, 7.50, "O3")],
                    "O3": [("seal", 5.30, 6.50, "O1")]},
    },
}

ZONE = {"type": "2-3", "variant": "half-court 2-3",
        "areas": {"X1": "top-left", "X2": "top-right (pinned by O4 at the elbow)", "X3": "left low", "X4": "right low (pinned by O3)",
                  "X5": "middle low, the rim protector"}}
PLAYERS = [{"id": "O1", "team": "O", "role": "Top: starts the boomerang, then relocates behind the pins to the right wing (the shooter)"},
           {"id": "O2", "team": "O", "role": "Left wing: boomerang partner, throws the skip pass over the zone"},
           {"id": "O3", "team": "O", "role": "Right slot -> down into the lane: pins X4 (back line) / seals"},
           {"id": "O4", "team": "O", "role": "Right short corner -> up to the elbow: pins X2 (top) / the screener who dives"},
           {"id": "O5", "team": "O", "role": "Left block: occupies X3 and X5 on the ball side"},
           {"id": "X1", "team": "X", "zone": "top-left", "role": "Top-left"}, {"id": "X2", "team": "X", "zone": "top-right", "role": "Top-right"},
           {"id": "X3", "team": "X", "zone": "left low", "role": "Left low"}, {"id": "X4", "team": "X", "zone": "right low", "role": "Right low"},
           {"id": "X5", "team": "X", "zone": "middle low", "role": "Middle / rim protector"}]


def plen(poly):
    return sum(math.dist(a, b) for a, b in zip(poly, poly[1:]))


def along(poly, s):
    for a, b in zip(poly, poly[1:]):
        L = math.dist(a, b)
        if s <= L or b is poly[-1]:
            u = 0 if L == 0 else min(1.0, s / L)
            return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
        s -= L
    return poly[-1]


def round_corners(poly, r=1.2, n=12):
    if len(poly) < 3:
        return poly
    out = [poly[0]]
    for a, b, c in zip(poly, poly[1:], poly[2:]):
        la, lc = math.dist(a, b), math.dist(b, c)
        k1, k2 = min(r, la * 0.45), min(r, lc * 0.45)
        p0 = (b[0] + (a[0] - b[0]) * k1 / la, b[1] + (a[1] - b[1]) * k1 / la)
        p2 = (b[0] + (c[0] - b[0]) * k2 / lc, b[1] + (c[1] - b[1]) * k2 / lc)
        for i in range(n + 1):
            u = i / n
            out.append(((1 - u) ** 2 * p0[0] + 2 * u * (1 - u) * b[0] + u * u * p2[0], (1 - u) ** 2 * p0[1] + 2 * u * (1 - u) * b[1] + u * u * p2[1]))
    out.append(poly[-1])
    return out


def moves_for(v):
    mv = copy.deepcopy(COMMON)
    for pid, extra in VARIANTS[v]["moves"].items():
        mv[pid] = sorted(mv.get(pid, []) + extra, key=lambda m: m[0])
    return mv


def pos(mv, pid, t):
    p = START[pid]
    for t0, t1, kind, poly in mv.get(pid, []):
        if t < t0:
            return p
        pl = round_corners(poly)
        if t >= t1:
            p = pl[-1]
            continue
        return along(pl, LOC.ease(kind, (t - t0) / (t1 - t0)) * plen(pl))
    return p


def track(mv, pid, end):
    pts = []
    for k in range(int(round((end + PRE) / STEP)) + 1):
        t = -PRE + k * STEP
        p = pos(mv, pid, t)
        if len(pts) >= 2 and math.dist(pts[-1][1], p) < 0.001 and math.dist(pts[-2][1], p) < 0.001:
            pts[-1] = (r3(t), pts[-1][1])
            continue
        pts.append((r3(t), (r3(p[0]), r3(p[1]))))
    return pts


ST = lambda f, a, b: {"type": "stance", "from": et(a), "to": et(b), "face": f}
FACE = lambda f, a, b: {"type": "face", "from": et(a), "to": et(b), "face": f}


def ball_events(v):
    return [{"type": "hold", "player": "O1", "from": 0, "to": et(C["p1"])},
            {"type": "pass", "from": "O1", "to": "O2", "t0": et(C["p1"]), "t1": et(C["p1c"]), "style": "chest"},
            {"type": "hold", "player": "O2", "from": et(C["p1c"]), "to": et(C["p2"])},
            {"type": "pass", "from": "O2", "to": "O1", "t0": et(C["p2"]), "t1": et(C["p2c"]), "style": "chest"},
            {"type": "hold", "player": "O1", "from": et(C["p2c"]), "to": et(C["p3"])},
            {"type": "pass", "from": "O1", "to": "O2", "t0": et(C["p3"]), "t1": et(C["p3c"]), "style": "chest"},
            {"type": "hold", "player": "O2", "from": et(C["p3c"]), "to": et(C["skip"])},
            {"type": "pass", "from": "O2", "to": "O1", "t0": et(C["skip"]), "t1": et(C["catch"]), "style": "overhead", "eyes": 0.4, "arc": 3.6}] + VARIANTS[v]["ball"]()


def actions(v):
    end = VARIANTS[v]["M"]["end"]
    acts = {p: [] for p in START}
    special = {p: [(k, a, b, f) for k, a, b, f in VARIANTS[v]["actions"].get(p, [])] for p in START}
    for s, on, t0, t1 in VARIANTS[v]["screens"]:
        special[s].append(("screen", t0 + 0.02, t1, on))
    for p in START:
        segs = sorted(special[p], key=lambda x: x[1])
        cur = -PRE
        base = ST if p[0] == "X" else FACE
        for k, a, b, f in segs:
            if a - 0.03 > cur:
                acts[p].append(base("ball", cur, a - 0.03))
            acts[p].append({"type": k, "from": et(a), "to": et(b), "face": f})
            cur = b + 0.03
        if cur < end:
            acts[p].append(base("ball", cur, end))
    return acts


def v33extra(v):
    lk = lambda t, at, b=0.15: {"k": "look", "t": et(t), "at": at, "b": b}
    ex = {"O1": [lk(-0.2, "O2"), lk(2.9, "O2"), lk(4.2, "ball")], "O2": [lk(0.2, "ball"), lk(3.6, "O1")],
          "O3": [lk(0.2, "ball"), lk(2.6, "X4")], "O4": [lk(0.2, "ball"), lk(2.7, "X2")], "O5": [lk(0.2, "ball")],
          "X1": [lk(0.1, "ball")], "X2": [lk(0.1, "ball"), lk(3.3, "O4")], "X3": [lk(0.1, "ball")], "X4": [lk(0.1, "ball"), lk(3.0, "O3")],
          "X5": [lk(0.1, "ball")]}
    if v == "over":
        ex["O1"].append(lk(5.5, "X5"))
        ex["O1"].append(lk(5.85, "O4"))
        ex["O4"].append(lk(5.4, "ball"))
    if v == "seal":
        ex["O3"].append(lk(4.8, "X5"))
        ex["O3"].append(lk(5.4, "ball"))
        ex["O1"].append(lk(5.4, "O3"))
    return ex


def play(v):
    M = VARIANTS[v]["M"]
    end = M["end"]
    mv = moves_for(v)
    dur = r3(end + PRE)
    tr = {pid: [[et(t), *E(p)] + (["fly"] if i == 0 else []) for i, (t, p) in enumerate(track(mv, pid, end))] for pid in START}
    marks = {"start": 0.0, "end": dur, **{k: et(t) for k, t in C.items()}, **{k: et(t) for k, t in M.items() if k != "end"}}
    return {"id": f"dpin-{v}", "title": f"E2A Double Pin vs 2-3: {VARIANTS[v]['title']}", "duration": dur, "concept": "zone-offense-23-double-pin",
            "kitSet": "iq", "source": "Original E2A 5v5 possession reconstructed from the owner's reference Reel (owner brief 2026-12-02).",
            "squareUp": True, "catchV2": 2, "handBallClear": True, "v33": "compile", "realism": 3, "v4": True, "loco5": True,
            "loco5calm": {x: [[0.0, et(-0.1)]] for x in ("X1", "X2", "X3", "X4", "X5")},
            "motionTune": {"capLeg": 0.93}, "lookChain": True, "zone": ZONE, "canonical": f"tactical/dpin/e2a_dpin-{v}.json",
            "players": PLAYERS, "tracks": tr, "ball": ball_events(v), "marks": marks, "actions": actions(v), "claims": [], "screens": [],
            "coords": {"system": "repo (engine)", "owner_to_engine": f"x = -owner x, y = owner y, t = owner t + {PRE}", "basket": [0, 1.575]},
            "v33extra": v33extra(v), "notes": ["Generated by tactical/specs/_gen-dpin.py."]}


def canonical(v, peaks):
    M = VARIANTS[v]["M"]
    mv = moves_for(v)
    causes = {x: COMMON_CAUSES[x] + VARIANTS[v]["causes"].get(x, []) for x in COMMON_CAUSES}
    return {"schema": "e2a-tactical-play/1-single", "id": f"e2a_dpin-{v}", "episode": "BASKETBALL IQ: DOUBLE PIN", "read": v,
            "status": "CANONICAL (owner brief 2026-12-02). Every render, replay and graphic of this read is generated from this file.",
            "originality": "Original E2A 5v5 animation of a public coaching concept (Double Pin vs zone). No copied footage, graphics, captions, voice, music or edit.",
            "coordinates": {"system": "owner", "origin": "centre of the attacking baseline", "x": "negative = LEFT of the overhead (basket at the top)",
                            "y": "metres toward half court", "hoop": [0, 1.575, 3.05], "engine_mapping": "engine x = -owner x, y = owner y, t = owner t + engine_offset_s",
                            "engine_offset_s": PRE, "reference_mapping": "creator's diagram (basket at the top) = owner overhead"},
            "zone": ZONE, "players": PLAYERS, "start": {k: list(p) for k, p in START.items()}, "timeline_owner_s": {**C, **M},
            "pins": {"O4": list(PIN_O4), "O3": list(PIN_O3), "wing": list(WING)},
            "screens": [{"screener": s, "on": on, "set": a, "release": b} for s, on, a, b in VARIANTS[v]["screens"]],
            "moves": {pid: [{"t0": a, "t1": b, "kind": k, "path": [list(p) for p in poly]} for a, b, k, poly in m] for pid, m in mv.items()},
            "move_peaks": peaks, "defensive_causes": causes, "ball_events_engine_s": ball_events(v),
            "honesty": "Teaching model of ONE defensive response per read. A real zone can communicate, switch or stay home; the read follows what the defense does."}


if __name__ == "__main__":
    os.makedirs(os.path.join(T, "tactical", "dpin"), exist_ok=True)
    for v in VARIANTS:
        path = os.path.join(T, "tactical", "plays", f"dpin-{v}.json")
        json.dump(play(v), open(path, "w"), indent=1)
        peaks = {}
        for pid, m in moves_for(v).items():
            for t0, t1, kind, poly in m:
                L = plen(round_corners(poly))
                peaks[f"{pid} {t0:.2f}-{t1:.2f} {kind}"] = {"len_m": r3(L), "peak_mps": r3(LOC.peak_speed(kind, L, t1 - t0))}
        json.dump(canonical(v, peaks), open(os.path.join(T, "tactical", "dpin", f"e2a_dpin-{v}.json"), "w"), indent=1)
        hot = {k: p for k, p in peaks.items() if p["peak_mps"] > 6.0}
        print("wrote", path, "fast moves:", hot or "none")
