#!/usr/bin/env python3
"""E2A SPORTS - BASKETBALL IQ "TWO SCREENS. FOUR WAYS TO SCORE." vs the 2-1-2 zone (owner brief 2026-12-02 23:49Z).

Ground truth = the owner's reference (WhatsApp 2026-12-03 00.09.04, 11.34 s, a 2D half-court diagram that plays the
action twice). Frame-by-frame analysis: tactical/episodes/tsfw/docs/SOURCE-ANALYSIS.md. Read 01 (BASELINE CUT) is the
reference play; reads 02-04 are HYPOTHETICAL variations of the same possession (not in the reference) and are labelled so.

  COMMON   2-1-2 zone: X1 / X2 at the elbows, X5 in the middle, X3 / X4 low. O1 deep left wing with the ball, O2 high post,
           O5 right mid-post, O3 right corner, O4 left corner.
           SCREENS   O2 screens X1 and O5 screens X2, both on the defender's ball-ward (right / top) shoulder, both set
                     before O1 moves (legal, stationary).
           ATTACK    O1 dribbles right, over the top of both screens, to the right wing outside the arc.
           SPACING   O3 lifts from the corner up the sideline; O4 lifts to the weak-side wing.
           DECISION  owner t = D: O1 is past both screens, X1 / X2 are held, X3 / X5 must decide. Identical in all four reads.
  READ cut     X3 steps up to O1 -> O3 cuts behind him along the baseline -> pass -> layup.            (REFERENCE PLAY)
  READ three   X3 stays home, X5 stays in -> nobody closes out -> O1 sets his feet outside the arc -> three. (hypothetical)
  READ inside  X5 steps out to O1 -> O5 leaves the screen and dives into the middle -> lob over X5 -> layup. (hypothetical)
  READ extra   read cut, then X5 rotates to O3 -> O3 does not force it -> extra pass to O5 -> layup.     (hypothetical)

Coordinates (owner): FIBA half court, metres, origin = centre of the attacking baseline, x lateral (negative = LEFT of
the overhead with the basket at the top), y toward half court, basket (0, 1.575, 3.05). Engine: x = -x, t = t + PRE.
Reference mapping: diagram (basket on the left) rotated so the basket is at the top; the diagram's top sideline = owner +x.
  python3 tactical/specs/_gen-tsfw.py   -> tactical/plays/tsfw-{cut,three,inside,extra}.json + tactical/tsfw/e2a_tsfw-*.json
"""
import copy, json, math, os, subprocess, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
sys.path.insert(0, D)
import _e2a_locomotion as LOC  # noqa: E402

PRE = 4.0
STEP = 0.04
r3 = lambda x: round(x, 3)
E = lambda p: [r3(-p[0]), r3(p[1])]
et = lambda t: r3(t + PRE)

START = {"O1": (-4.20, 9.40), "O2": (0.00, 6.60), "O3": (6.55, 1.30), "O4": (-6.55, 1.30), "O5": (2.70, 3.40),
         "X1": (-2.50, 7.00), "X2": (1.55, 6.65), "X3": (3.60, 2.30), "X4": (-3.50, 2.30), "X5": (0.00, 4.20)}

SCR_O2 = (-1.85, 7.65)   # O2 on X1's top-right (ball-ward) shoulder
SCR_O5 = (2.35, 6.85)    # O5 on X2's top-right (ball-ward) shoulder
SPOT = (4.40, 7.30)      # O1's spot on the right wing: 7.23 m from the hoop (outside the 6.75 m arc)
LIFT3 = (6.60, 3.60)     # O3 lifts from the corner up the sideline (reference)
LIFT4 = (-6.10, 4.00)    # O4 lifts to the weak-side wing (reference)

C = {"screens": 1.95,     # both screens planted (stationary from here)
     "drive": 2.10,       # O1 starts the dribble
     "D": 4.00,           # COMMON DECISION POINT (O1 over the top, both top defenders held)
     "arrive": 4.90}      # O1 reaches his spot if nobody stops him

COMMON = {
    "O2": [(0.50, 1.95, "jog", [START["O2"], SCR_O2])],
    "O5": [(0.00, 1.95, "cut", [START["O5"], (2.75, 5.70), SCR_O5])],
    "O1": [(2.10, 4.90, "cut", [START["O1"], (-2.00, 8.80), (0.30, 8.60), (2.60, 8.35), SPOT])],
    "O3": [(2.40, 3.90, "jog", [START["O3"], LIFT3])],
    "O4": [(2.30, 4.25, "jog", [START["O4"], LIFT4])],
    "X1": [(2.25, 2.75, "adjust", [START["X1"], (-2.25, 7.05)])],
    "X2": [(3.00, 3.50, "adjust", [START["X2"], (1.65, 6.75)])],
    "X4": [(2.60, 3.55, "shuffle", [START["X4"], (-2.40, 2.45)])],
    "X5": [(2.90, 3.60, "adjust", [START["X5"], (0.45, 4.20)])],
    "X3": [(2.60, 3.20, "adjust", [START["X3"], (3.90, 2.45)])],
}

COMMON_CAUSES = {
    "X1": [{"t": -PRE, "cause": "set: left elbow of the 2-1-2, ball on his side"},
           {"t": 2.05, "cause": "O1 dribbles right: X1 slides with the ball and runs into O2's screen"}],
    "X2": [{"t": -PRE, "cause": "set: right elbow of the 2-1-2"},
           {"t": 2.80, "cause": "O1 is coming to his side: X2 slides to stay in front and runs into O5's screen"}],
    "X3": [{"t": -PRE, "cause": "set: right low area, O3 in his corner"},
           {"t": 2.40, "cause": "O3 lifts up the sideline: X3 shades up with him"}],
    "X4": [{"t": -PRE, "cause": "set: left low area"},
           {"t": 2.30, "cause": "ball moving to the right and O4 lifting: X4 sinks toward the middle (weak-side help)"}],
    "X5": [{"t": -PRE, "cause": "set: the middle of the 2-1-2, protects the paint"},
           {"t": 2.70, "cause": "ball crossing to the right: X5 shades ball-side"}],
}

# ----------------------------------------------------------------------------------------------- the four reads
X1_REC = (4.50, 5.50, "run", [(-2.25, 7.05), (-0.60, 6.75)])
X1_REC_C = {"t": 4.30, "cause": "O1 is past both screens: X1 releases from O2 and recovers to the top"}
O2_POP = (4.50, 5.65, "jog", [SCR_O2, (-1.20, 8.70)])
O2_POP_NOTE = "O2 pops back to the top after the screen (outlet, spacing)"

O5_ROLL = (4.75, 6.25, "jog", [SCR_O5, (2.25, 6.00), (1.10, 5.80)])     # reference: O5 drifts down from the screen toward the free-throw line
X2_BALL = (5.15, 6.30, "run", [(1.65, 6.75), (2.45, 7.55), (3.40, 7.35)])
X2_BALL_C = {"t": 4.95, "cause": "O5's screen releases: X2 goes around it toward the ball"}

VARIANTS = {
    "cut": {
        "label": "1/4 BASELINE CUT", "source": "REFERENCE PLAY (owner video 0-6.6 s)",
        "title": "READ 01 - BASELINE CUT: X3 steps up, O3 cuts behind him",
        "M": {"x3out": 4.15, "cut": 4.45, "rel": 5.55, "catch2": 6.05, "lay": 6.55, "make": 6.95, "end": 7.70},
        "moves": {
            "X3": [(4.15, 5.85, "closeout", [(3.90, 2.45), (5.00, 5.95)]),
                   (5.90, 7.40, "run", [(5.00, 5.95), (3.90, 4.10), (2.85, 2.90)])],
            "O3": [(4.45, 6.65, "cut", [LIFT3, (4.40, 2.45), (2.10, 1.90), (1.30, 1.75)])],
            "O5": [O5_ROLL],
            "X5": [(5.70, 6.60, "run", [(0.45, 4.20), (0.75, 3.00)])],
            "X2": [X2_BALL], "X1": [X1_REC], "O2": [O2_POP],
            "X4": [(6.20, 7.15, "run", [(-2.40, 2.45), (-1.30, 2.10)])],
        },
        "screens": [("O2", "X1", 1.95, 4.45), ("O5", "X2", 1.95, 4.70)],
        "causes": {"X3": [{"t": 4.00, "cause": "O1 turns the corner on the wing and nobody can stop him: X3 STEPS UP"},
                          {"t": 5.70, "cause": "pass to the cutter behind him: X3 turns and chases, late"}],
                   "X5": [{"t": 5.55, "cause": "pass to the cutter: X5 turns to help, late"}],
                   "X2": [X2_BALL_C], "X1": [X1_REC_C],
                   "X4": [{"t": 6.05, "cause": "O3 catches at the rim: X4 comes over from the weak side, late"}]},
        "ball": lambda: [{"type": "hold", "player": "O1", "from": et(C["arrive"]), "to": et(5.55)},
                         {"type": "pass", "from": "O1", "to": "O3", "t0": et(5.55), "t1": et(6.05), "style": "bounce", "lead": True, "eyes": 0.2},
                         {"type": "hold", "player": "O3", "from": et(6.05), "to": et(6.55)},
                         {"type": "layup", "player": "O3", "t0": et(6.55), "t1": et(6.95), "make": True, "hand": 0, "H": 0.42}],
        "actions": {"X3": [("closeout", 4.95, 5.85, "O1")], "O3": [("catchReady", 5.55, 6.05, "O1")], "X5": [("contest", 6.55, 6.95, "O3")]},
    },
    "three": {
        "label": "2/4 OPEN THREE", "source": "HYPOTHETICAL variation (not in the reference)",
        "title": "READ 02 - OPEN THREE: the zone stays home, nobody closes out",
        "M": {"shot": 5.15, "make": 6.20, "end": 6.95},
        "moves": {
            "X3": [(5.10, 6.65, "closeout", [(3.90, 2.45), (4.75, 5.45)])],
            "X2": [(5.25, 6.60, "run", [(1.65, 6.75), (2.30, 6.05), (3.40, 6.60)])],
            "X5": [(5.30, 6.25, "adjust", [(0.45, 4.20), (0.55, 3.40)])],
            "X1": [X1_REC], "O2": [O2_POP],
        },
        "screens": [("O2", "X1", 1.95, 4.45), ("O5", "X2", 1.95, 5.20)],
        "causes": {"X3": [{"t": 4.90, "cause": "O1 stops behind the arc: X3 leaves the corner to close out, far too late"}],
                   "X2": [{"t": 5.05, "cause": "O1 rises: X2 fights around O5's screen, too late"}],
                   "X5": [{"t": 5.15, "cause": "shot in the air: X5 finds a body to box out"}],
                   "X1": [X1_REC_C]},
        "ball": lambda: [{"type": "hold", "player": "O1", "from": et(C["arrive"]), "to": et(5.15)},
                         {"type": "shot", "player": "O1", "t0": et(5.15), "t1": et(6.20), "make": True, "three": True}],
        "actions": {"X3": [("contest", 5.95, 6.25, "O1")]},
    },
    "inside": {
        "label": "3/4 INSIDE PASS", "source": "HYPOTHETICAL variation (not in the reference)",
        "title": "READ 03 - INSIDE PASS: X5 steps out, O5 dives into the space he leaves",
        "M": {"x5out": 4.15, "dive": 4.35, "rel": 5.55, "catch2": 6.10, "lay": 6.65, "make": 7.05, "end": 7.80},
        "moves": {
            "X5": [(4.15, 5.65, "closeout", [(0.45, 4.20), (2.80, 5.80)])],
            "O5": [(4.35, 6.95, "cut", [SCR_O5, (1.20, 5.00), (0.35, 3.30), (0.05, 2.15)])],
            "X2": [(5.00, 5.90, "run", [(1.65, 6.75), (1.65, 5.85)])],
            "X4": [(6.15, 7.10, "run", [(-2.40, 2.45), (-1.10, 2.30)])],
            "X3": [(6.15, 7.35, "run", [(3.90, 2.45), (1.75, 2.35)])],
            "X1": [X1_REC], "O2": [O2_POP],
        },
        "screens": [("O2", "X1", 1.95, 4.45), ("O5", "X2", 1.95, 4.33)],
        "causes": {"X5": [{"t": 4.00, "cause": "O1 turns the corner and nobody can stop him: X5 LEAVES THE MIDDLE to step out"}],
                   "X2": [{"t": 4.35, "cause": "O5 leaves the screen and dives: X2 turns to chase him, late"}],
                   "X4": [{"t": 6.00, "cause": "O5 catches in the middle: X4 comes over, late"}],
                   "X3": [{"t": 6.00, "cause": "O5 catches in the middle: X3 leaves the corner to help, late"}],
                   "X1": [X1_REC_C]},
        "ball": lambda: [{"type": "hold", "player": "O1", "from": et(C["arrive"]), "to": et(5.55)},
                         {"type": "pass", "from": "O1", "to": "O5", "t0": et(5.55), "t1": et(6.10), "style": "overhead", "arc": 3.2, "eyes": 0.2},
                         {"type": "hold", "player": "O5", "from": et(6.10), "to": et(6.65)},
                         {"type": "layup", "player": "O5", "t0": et(6.65), "t1": et(7.05), "make": True, "hand": 0, "H": 0.42}],
        "actions": {"X5": [("closeout", 4.95, 5.70, "O1")], "O5": [("catchReady", 5.55, 6.10, "O1")]},
    },
    "extra": {
        "label": "4/4 THE EXTRA PASS", "source": "HYPOTHETICAL variation (not in the reference): read 01 + a second rotation",
        "title": "READ 04 - EXTRA PASS: X3 steps up, O3 cuts, X5 rotates, O3 finds O5",
        "M": {"x3out": 4.15, "cut": 4.45, "rel": 5.55, "catch2": 6.05, "x5rot": 5.70, "rel2": 6.55, "catch3": 6.85, "lay": 7.20, "make": 7.60, "end": 8.35},
        "moves": {
            "X3": [(4.15, 5.85, "closeout", [(3.90, 2.45), (5.00, 5.95)]),
                   (5.90, 7.40, "run", [(5.00, 5.95), (3.90, 4.10), (2.85, 2.90)])],
            "O3": [(4.45, 6.55, "cut", [LIFT3, (4.40, 2.45), (2.10, 1.90), (1.80, 1.85)])],
            "O5": [(4.90, 7.45, "cut", [SCR_O5, (2.25, 6.00), (0.90, 5.20), (-0.20, 3.70), (-0.50, 2.10)])],
            "X5": [(5.70, 6.90, "closeout", [(0.45, 4.20), (1.90, 3.15)])],
            "X2": [X2_BALL], "X1": [X1_REC], "O2": [O2_POP],
            "X4": [(7.00, 7.90, "run", [(-2.40, 2.45), (-1.45, 2.25)])],
        },
        "screens": [("O2", "X1", 1.95, 4.45), ("O5", "X2", 1.95, 4.70)],
        "causes": {"X3": [{"t": 4.00, "cause": "O1 turns the corner on the wing and nobody can stop him: X3 STEPS UP"},
                          {"t": 5.70, "cause": "pass to the cutter behind him: X3 turns and chases, late"}],
                   "X5": [{"t": 5.55, "cause": "pass to the cutter: X5 ROTATES to take the layup away (second rotation)"}],
                   "X2": [X2_BALL_C], "X1": [X1_REC_C],
                   "X4": [{"t": 6.85, "cause": "extra pass to O5: X4 comes over from the weak side, late"}]},
        "ball": lambda: [{"type": "hold", "player": "O1", "from": et(C["arrive"]), "to": et(5.55)},
                         {"type": "pass", "from": "O1", "to": "O3", "t0": et(5.55), "t1": et(6.05), "style": "bounce", "lead": True, "eyes": 0.2},
                         {"type": "hold", "player": "O3", "from": et(6.05), "to": et(6.55)},
                         {"type": "pass", "from": "O3", "to": "O5", "t0": et(6.55), "t1": et(6.85), "style": "bounce", "lead": True, "eyes": 0.15},
                         {"type": "hold", "player": "O5", "from": et(6.85), "to": et(7.20)},
                         {"type": "layup", "player": "O5", "t0": et(7.20), "t1": et(7.60), "make": True, "hand": 0, "H": 0.42}],
        "actions": {"X3": [("closeout", 4.95, 5.85, "O1")], "X5": [("contest", 6.40, 6.90, "O3")], "O3": [("catchReady", 5.55, 6.05, "O1")],
                    "O5": [("catchReady", 6.55, 6.85, "O3")]},
    },
}

ZONE = {"type": "2-1-2", "variant": "half-court 2-1-2 (X5 ~1.9 m higher than X3 / X4, centred)",
        "areas": {"X1": "top-left / left elbow", "X2": "top-right / right elbow", "X3": "right low (strong side)", "X4": "left low (weak side)",
                  "X5": "middle, protects the paint"}}
PLAYERS = [{"id": "O1", "team": "O", "role": "Primary ball-handler: dribbles right over both screens to the right wing"},
           {"id": "O2", "team": "O", "role": "First screener: screens X1, then pops to the top"},
           {"id": "O3", "team": "O", "role": "Strong-side corner: lifts, then the baseline cutter"},
           {"id": "O4", "team": "O", "role": "Weak-side perimeter: lifts to the weak wing, keeps X4 honest (spacing)"},
           {"id": "O5", "team": "O", "role": "Second screener: screens X2, then the interior option (dive)"},
           {"id": "X1", "team": "X", "zone": "top-left", "role": "First perimeter zone defender"},
           {"id": "X2", "team": "X", "zone": "top-right", "role": "Second perimeter zone defender"},
           {"id": "X3", "team": "X", "zone": "right low", "role": "Strong-side low defender"},
           {"id": "X4", "team": "X", "zone": "left low", "role": "Weak-side low defender"},
           {"id": "X5", "team": "X", "zone": "middle", "role": "Central zone defender"}]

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
    for k in range(math.ceil((end + PRE) / STEP - 1e-9) + 1):
        t = -PRE + k * STEP
        p = pos(mv, pid, t)
        if len(pts) >= 2 and math.dist(pts[-1][1], p) < 0.001 and math.dist(pts[-2][1], p) < 0.001:
            pts[-1] = (r3(t), pts[-1][1])
            continue
        pts.append((r3(t), (r3(p[0]), r3(p[1]))))
    return pts


ST = lambda f, a, b: {"type": "stance", "from": et(a), "to": et(b), "face": f}
FACE = lambda f, a, b: {"type": "face", "from": et(a), "to": et(b), "face": f}


ST = lambda f, a, b: {"type": "stance", "from": et(a), "to": et(b), "face": f}
FACE = lambda f, a, b: {"type": "face", "from": et(a), "to": et(b), "face": f}


def ball_events(v):
    return [{"type": "hold", "player": "O1", "from": 0, "to": et(C["drive"])},
            {"type": "hold", "player": "O1", "from": et(C["drive"]), "to": et(C["arrive"]), "dribble": True, "hand": 1}] + VARIANTS[v]["ball"]()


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
    ex = {p: [lk(-0.3, "ball")] for p in START}
    ex["O1"] += [lk(1.6, "X2"), lk(2.4, "X3" if v in ("cut", "extra") else "X5" if v == "inside" else "ball")]
    ex["O2"] += [lk(0.2, "X1")]
    ex["O5"] += [lk(0.2, "X2")]
    ex["O3"] += [lk(1.9, "X3")]
    if v in ("cut", "extra"):
        ex["O1"].append(lk(2.9, "O3"))
        ex["O3"].append(lk(3.0, "ball"))
    if v == "extra":
        ex["O3"].append(lk(4.2, "O5"))
        ex["O5"].append(lk(3.2, "ball"))
    if v == "inside":
        ex["O1"].append(lk(3.0, "O5"))
        ex["O5"].append(lk(2.9, "ball"))
    return ex


def play(v):
    M = VARIANTS[v]["M"]
    end = M["end"]
    mv = moves_for(v)
    dur = r3(end + PRE)
    tr = {pid: [[et(t), *E(p)] + (["fly"] if i == 0 else []) for i, (t, p) in enumerate(track(mv, pid, end))] for pid in START}
    marks = {"start": 0.0, "end": dur, **{k: et(t) for k, t in C.items()}, **{k: et(t) for k, t in M.items() if k != "end"}}
    return {"id": f"tsfw-{v}", "title": f"E2A Two Screens vs 2-1-2: {VARIANTS[v]['title']}", "duration": dur, "concept": "zone-offense-212-two-screens",
            "kitSet": "iq", "source": "Original E2A 5v5 possession reconstructed from the owner's 2D reference diagram (owner brief 2026-12-02 23:49Z).",
            "squareUp": True, "catchV2": 2, "handBallClear": True, "v33": "compile", "realism": 3, "v4": True, "loco5": True,
            "loco5calm": {x: [[0.0, et(-0.1)]] for x in ("X1", "X2", "X3", "X4", "X5")},
            "motionTune": {"capLeg": 0.93}, "lookChain": True, "zone": ZONE, "canonical": f"tactical/tsfw/e2a_tsfw-{v}.json",
            "players": PLAYERS, "tracks": tr, "ball": ball_events(v), "marks": marks, "actions": actions(v), "claims": [], "screens": [],
            "coords": {"system": "repo (engine)", "owner_to_engine": f"x = -owner x, y = owner y, t = owner t + {PRE}", "basket": [0, 1.575]},
            "v33extra": v33extra(v), "notes": ["Generated by tactical/specs/_gen-tsfw.py."]}


def canonical(v, peaks):
    M = VARIANTS[v]["M"]
    mv = moves_for(v)
    causes = {x: COMMON_CAUSES[x] + VARIANTS[v]["causes"].get(x, []) for x in COMMON_CAUSES}
    return {"schema": "e2a-tactical-play/1-single", "id": f"e2a_tsfw-{v}", "episode": "TWO SCREENS. FOUR WAYS TO SCORE.", "read": v,
            "label": VARIANTS[v]["label"], "evidence": VARIANTS[v]["source"],
            "status": "CANONICAL (owner brief 2026-12-02 23:49Z). Every render, replay and graphic of this read is generated from this file.",
            "originality": "Original E2A 5v5 3D animation of a public coaching concept. No copied footage, graphics, captions, voice, music or edit.",
            "coordinates": {"system": "owner", "origin": "centre of the attacking baseline", "x": "negative = LEFT of the overhead (basket at the top)",
                            "y": "metres toward half court", "hoop": [0, 1.575, 3.05], "engine_mapping": "engine x = -owner x, y = owner y, t = owner t + engine_offset_s",
                            "engine_offset_s": PRE, "reference_mapping": "reference diagram (basket on the left) rotated 90 deg: diagram top sideline = owner +x"},
            "zone": ZONE, "players": PLAYERS, "start": {k: list(p) for k, p in START.items()}, "timeline_owner_s": {**C, **M},
            "decision_point_owner_s": C["D"], "spots": {"SCR_O2": list(SCR_O2), "SCR_O5": list(SCR_O5), "SPOT": list(SPOT), "LIFT3": list(LIFT3), "LIFT4": list(LIFT4)},
            "screens": [{"screener": s, "on": on, "set": a, "release": b} for s, on, a, b in VARIANTS[v]["screens"]],
            "moves": {pid: [{"t0": a, "t1": b, "kind": k, "path": [list(p) for p in poly]} for a, b, k, poly in m] for pid, m in mv.items()},
            "move_peaks": peaks, "defensive_causes": causes, "ball_events_engine_s": ball_events(v),
            "honesty": "Teaching model of ONE defensive response per read. Read 01 follows the reference; reads 02-04 are hypothetical. A real zone can communicate, switch or stay home; the read follows what the defense does."}


if __name__ == "__main__":
    os.makedirs(os.path.join(T, "tactical", "tsfw"), exist_ok=True)
    for v in VARIANTS:
        path = os.path.join(T, "tactical", "plays", f"tsfw-{v}.json")
        json.dump(play(v), open(path, "w"), indent=1)
        peaks = {}
        for pid, m in moves_for(v).items():
            for t0, t1, kind, poly in m:
                L = plen(round_corners(poly))
                peaks[f"{pid} {t0:.2f}-{t1:.2f} {kind}"] = {"len_m": r3(L), "peak_mps": r3(LOC.peak_speed(kind, L, t1 - t0)), "min_T": r3(LOC.duration(kind, L))}
        json.dump(canonical(v, peaks), open(os.path.join(T, "tactical", "tsfw", f"e2a_tsfw-{v}.json"), "w"), indent=1)
        hot = {k: p for k, p in peaks.items() if p["min_T"] > float(k.split()[1].split("-")[1]) - float(k.split()[1].split("-")[0]) + 0.01}
        print("wrote", path, "too fast for the kind:", hot or "none")
