#!/usr/bin/env python3
"""E2A SPORTS - BASKETBALL IQ "HORNS: THE DEFENSIVE READ" (owner brief 2026-12-01 21:41Z).

ONE original HORNS possession, TWO defensive branches from the same state (E2A BRANCH REPLAY):

  set       HORNS: O1 central slot above the arc, O4 left elbow, O5 right elbow, O2 weak-side LEFT corner, O3 strong-side
            RIGHT corner. X1 on the ball, X4 / X5 lane side of the bigs, X2 = the LOW MAN (weak-side corner defender,
            sagged in help, split line), X3 attached to the strong-side corner.
  action    O1 sets his man up (jab left), O5 walks up from the right elbow and sets a high ball screen on X1's right
            hip. O1 attacks over it to the RIGHT. X1 fights over the top and TRAILS. X5 shows high (hedge) to contain
            the drive, so O1 bends wide. O5 rolls down the middle. O4 lifts from the left elbow to the left wing and takes
            X4 with him (the weak side is empty: only the LOW MAN X2 can help on the roll).
  DECISION  owner 2.30 s, the roll has started: X2 must choose.
  READ A    X2 STAYS HOME (back to O2 in the corner) -> X5 is still high, X1 trails -> pocket (bounce) pass to the roller,
            catch in stride, layup.  (branch "roll")
  READ B    X2 STEPS IN TO TAG THE ROLL (between O5 and the rim) -> the corner he left is empty -> O1 reads it, skip
            (overhead) pass to O2, catch and shoot before X2's closeout arrives.  (branch "corner")

Both branches share every track and ball event before the decision (checked here), so the edit can replay the SAME
action and show only the defensive choice changing.

Coordinates (owner): FIBA half court, metres, origin = centre of the attacking baseline, x lateral (negative = LEFT of
the overhead with the basket at the top), y toward half court, basket (0, 1.575, 3.05). Engine: x = -x, t = t + PRE.
Every move = minimum-jerk along a rounded polyline (tactical/specs/_e2a_locomotion.py); durations are checked against
the kind's speed / acceleration limits below (assert), the physics again by tools/hornsdr_validate.py on the engine dump.
  python3 tactical/specs/_gen-hornsdr.py -> tactical/plays/hornsdr-roll.json, hornsdr-corner.json, tactical/hornsdr/e2a_hornsdr.json
"""
import copy, json, math, os, subprocess, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
sys.path.insert(0, D)
import _e2a_locomotion as LOC  # noqa: E402

PRE = 2.0
END = 7.6
STEP = 0.04
r3 = lambda x: round(x, 3)
E = lambda p: [r3(-p[0]), r3(p[1])]
et = lambda t: r3(t + PRE)
HOOP = (0.0, 1.575)
DECISION = 2.75

START = {"O1": (0.00, 9.30), "O4": (-2.45, 5.80), "O5": (2.45, 5.80), "O2": (-6.95, 1.00), "O3": (6.95, 1.00),
         "X1": (0.00, 8.35), "X4": (-1.95, 5.05), "X5": (1.95, 5.05), "X2": (-4.30, 2.30), "X3": (5.95, 1.45)}
SCREEN = (0.50, 8.35)       # O5's screen spot: on X1's right hip after the jab
HEDGE = (1.60, 8.70)        # X5's show spot: in O1's path, level with the screen
O1_STOP = (3.55, 7.55)      # O1 jump-stops here (right slot / wing area, above the arc)
CORNER = (-6.95, 1.00)      # O2 (weak-side corner three: |x| > 6.6, inside the sideline)

M = {"k0": 0.0, "jab": 0.0, "o5go": 0.0, "screen": 1.75, "use": 1.80, "o4go": 1.90, "roll": 2.60, "decision": DECISION,
     "o1stop": 3.90, "end": END}
BR = {"roll": {"pickup": 3.65, "rel": 3.80, "catch": 4.22, "lay": 4.65, "make": 5.05},
      "corner": {"pickup": 3.65, "rel": 4.05, "catch": 5.05, "shot": 5.65, "make": 6.75}}

BASE = {  # shared moves (identical in both branches; every branch move starts after the decision)
    "O1": [(0.00, 0.80, "adjust", [(0.00, 9.30), (-0.50, 9.45)]),
           (1.80, 3.90, "cut", [(-0.50, 9.45), (0.60, 9.55), (1.80, 9.75), (3.00, 9.00), O1_STOP])],
    "X1": [(0.15, 0.85, "shuffle", [(0.00, 8.35), (-0.35, 8.45)]),
           (1.95, 3.95, "run", [(-0.35, 8.45), (-0.45, 9.20), (0.30, 10.05), (1.60, 10.35), (2.75, 9.60)])],
    "O5": [(0.00, 1.75, "cut", [(2.45, 5.80), (1.75, 7.40), SCREEN])],
    "X5": [(0.25, 2.00, "run", [(1.95, 5.05), (1.35, 7.10), HEDGE])],
    "O4": [(1.90, 3.60, "jog", [(-2.45, 5.80), (-3.70, 6.75), (-4.70, 7.50)])],
    "X4": [(2.05, 3.70, "jog", [(-1.95, 5.05), (-3.10, 6.10), (-3.95, 6.75)])],
    "X3": [(2.20, 2.90, "adjust", [(5.95, 1.45), (5.60, 1.70)])],
}
# after the decision (each list is APPENDED to BASE for that branch)
BRANCH = {
    "roll": {
        "O5": [(2.60, 4.85, "cut", [SCREEN, (0.80, 7.10), (0.90, 5.60), (0.72, 4.00), (0.55, 3.20), (0.42, 2.70)])],
        "X2": [(2.90, 3.85, "shuffle", [(-4.30, 2.30), (-5.35, 1.75)]),
               (4.40, 5.90, "run", [(-5.35, 1.75), (-3.60, 2.25), (-2.30, 2.55)])],
        "X5": [(3.50, 5.30, "run", [HEDGE, (1.75, 6.60), (1.30, 5.05), (1.05, 3.85)])],
        "X3": [(4.40, 5.45, "run", [(5.60, 1.70), (4.10, 2.05)])],
        "X4": [(4.40, 5.45, "run", [(-3.95, 6.75), (-3.05, 5.75)])],
        "X1": [(4.00, 4.75, "adjust", [(2.75, 9.60), (2.65, 9.10)])],
    },
    "corner": {
        # O5: the SAME roll as read A (he does not know yet), slowed to a stop by the tag: see WARP
        "X2": [(2.75, 4.28, "run", [(-4.30, 2.30), (-2.40, 3.05), (-0.95, 3.55)]),
               (4.30, 6.35, "closeout", [(-0.95, 3.55), (-3.60, 2.45), (-5.85, 1.45)])],
        "X5": [(3.90, 5.40, "run", [HEDGE, (1.40, 7.60), (1.20, 5.60)])],
        "X4": [(4.30, 5.05, "adjust", [(-3.95, 6.75), (-4.25, 6.45)])],
        "X1": [(4.25, 5.00, "adjust", [(2.75, 9.60), (2.65, 9.10)])],
        "O4": [(4.90, 5.65, "adjust", [(-4.70, 7.50), (-4.95, 7.35)])],
    },
}
# read B: O5 runs read A's roll on a clock that brakes smoothly from TAG_T over TAG_D s (decel <= ~6 m/s^2): the tag
# stops the roll without changing its path, so the two branches stay identical until the tag really happens.
WARP = {("corner", "O5"): ("roll", 3.55, 0.95)}

SCREENS = [{"screener": "O5", "on": "X1", "set": M["screen"], "release": M["roll"], "kind": "high ball screen (HORNS), right hip of X1",
            "purpose": "frees O1 going right; X1 has to fight over the top and trail"}]

CAUSES = {
    "X1": [{"t": -PRE, "cause": "set: on the ball, between O1 and the rim"},
           {"t": 0.0, "cause": "O1 jabs left: X1 mirrors him"},
           {"t": 1.80, "cause": "O1 uses the screen to the right: X1 fights OVER the top and trails"},
           {"t": 3.80, "cause": "the ball leaves O1 (pocket pass): X1 stops and sinks"},
           {"t": 4.05, "cause": "the ball leaves O1 (skip): X1 stops and sinks"}],
    "X5": [{"t": -PRE, "cause": "set: lane side of O5 at the right elbow"},
           {"t": 0.0, "cause": "O5 walks up to screen: X5 follows him up and shows (hedges) in O1's path to contain the drive"},
           {"t": 2.60, "cause": "O5 rolls behind him: X5 has to recover from the hedge (late)"}],
    "X4": [{"t": -PRE, "cause": "set: lane side of O4 at the left elbow"},
           {"t": 1.90, "cause": "O4 lifts to the left wing: X4 goes with him (cannot help on the roll)"},
           {"t": 4.05, "cause": "the skip pass is in the air: X4 squares up to O4"},
           {"t": 4.22, "cause": "O5 catches at the rim: X4 sinks late"}],
    "X3": [{"t": -PRE, "cause": "set: attached to the strong-side corner shooter"},
           {"t": 1.80, "cause": "O1 drives to his side: X3 shades a step toward the ball, still attached to O3"},
           {"t": 4.22, "cause": "O5 catches at the rim: X3 sinks late"}],
    "X2": [{"t": -PRE, "cause": "set: the LOW MAN, sagged off the weak-side corner on the split line"},
           {"t": 2.60, "cause": "O5 starts the roll: X2 must decide (stay with O2 or tag the roller)"},
           {"t": 4.05, "cause": "the skip pass leaves O1: X2 closes out to the corner (late)"},
           {"t": 4.22, "cause": "O5 catches at the rim: X2 rotates late"}],
}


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


def round_corners(poly, r=0.55, n=6):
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


def moves(br):
    mv = copy.deepcopy(BASE)
    for (b_, pid), (src, *_w) in WARP.items():
        if b_ == br:
            mv[pid] = mv[pid] + copy.deepcopy(BRANCH[src][pid])
    for pid, extra in BRANCH[br].items():
        mv.setdefault(pid, [])
        mv[pid] = mv[pid] + extra
    for pid, lst in mv.items():
        lst.sort(key=lambda m: m[0])
        for (a0, a1, *_), (b0, *_r) in zip(lst, lst[1:]):
            assert a1 <= b0 + 1e-9, (br, pid, "overlapping moves", a0, a1, b0)
        for i in range(1, len(lst)):    # continuity: each move starts where the previous ended
            assert math.dist(lst[i - 1][3][-1], lst[i][3][0]) < 1e-6, (br, pid, i)
        if lst:
            assert math.dist(lst[0][3][0], START[pid]) < 1e-6, (br, pid, "first move must start at START")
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
        u = (t - t0) / (t1 - t0)
        return along(pl, LOC.ease(kind, u) * plen(pl))
    return p


def warp_t(br, pid, t):
    w = WARP.get((br, pid))
    if not w or t <= w[1]:
        return t
    ts, Dd = w[1], w[2]
    x = min(t - ts, Dd)
    return ts + x - x * x / (2 * Dd)


def track(mv, pid, br=None):
    n = int(round((END + PRE) / STEP))
    pts = []
    for k in range(n + 1):
        t = -PRE + k * STEP
        p = pos(mv, pid, warp_t(br, pid, t))
        if len(pts) >= 2 and math.dist(pts[-1][1], p) < 0.001 and math.dist(pts[-2][1], p) < 0.001:
            pts[-1] = (r3(t), pts[-1][1])
            continue
        pts.append((r3(t), (r3(p[0]), r3(p[1]))))
    return pts


ST = lambda f, a, b: {"type": "stance", "from": et(a), "to": et(b), "face": f}
FACE = lambda f, a, b: {"type": "face", "from": et(a), "to": et(b), "face": f}


def ball_events(br):
    b = BR[br]
    ev = [{"type": "hold", "player": "O1", "from": 0, "to": et(b["pickup"]), "dribble": True, "hand": 1},
          {"type": "hold", "player": "O1", "from": et(b["pickup"]), "to": et(b["rel"])}]
    if br == "roll":
        ev += [{"type": "pass", "from": "O1", "to": "O5", "t0": et(b["rel"]), "t1": et(b["catch"]), "style": "bounce", "lead": True, "eyes": 0.15},
               {"type": "hold", "player": "O5", "from": et(b["catch"]), "to": et(b["lay"])},
               {"type": "layup", "player": "O5", "t0": et(b["lay"]), "t1": et(b["make"]), "make": True, "hand": 1, "H": 0.42, "glass": [-0.27, 3.42]}]
    else:
        ev += [{"type": "pass", "from": "O1", "to": "O2", "t0": et(b["rel"]), "t1": et(b["catch"]), "style": "overhead", "arc": 3.4, "eyes": 0.25},
               {"type": "hold", "player": "O2", "from": et(b["catch"]), "to": et(b["shot"])},
               {"type": "shot", "player": "O2", "t0": et(b["shot"]), "t1": et(b["make"]), "make": True, "side": 1}]
    return ev


def actions(br):
    e, b = END, BR[br]
    acts = {
        "O1": [FACE("ball", -PRE, e)],
        "O4": [FACE("ball", -PRE, e)],
        "O3": [FACE("ball", -PRE, e)],
        "O5": [FACE("ball", -PRE, 1.0), {"type": "screen", "from": et(M["screen"] + 0.02), "to": et(M["roll"] - 0.02), "face": "X1"}],
        "X1": [ST("ball", -PRE, e)],
        "X4": [ST("ball", -PRE, e)],
        "X3": [ST("ball", -PRE, e)],
        "X5": [ST("ball", -PRE, e)],
        "X2": [ST("ball", -PRE, e)],
        "O2": [FACE("ball", -PRE, e)],
    }
    if br == "roll":
        acts["O5"] += [FACE("rim", M["roll"] + 0.02, 2.95), {"type": "catchReady", "from": et(3.4), "to": et(b["catch"] + 0.05), "face": "O1"},
                       FACE("rim", b["catch"] + 0.1, e)]
        acts["X5"] = [ST("ball", -PRE, 4.75), {"type": "contest", "from": et(4.8), "to": et(b["make"]), "face": "O5"}, ST("ball", b["make"] + 0.05, e)]
        acts["X2"] = [ST("ball", -PRE, 2.85), ST("O2", 2.9, 4.35), ST("ball", 4.4, e)]
    else:
        acts["O5"] += [FACE("rim", M["roll"] + 0.02, 2.95), {"type": "catchReady", "from": et(3.4), "to": et(4.1), "face": "O1"}, FACE("ball", 4.15, e)]
        acts["O2"] = [FACE("ball", -PRE, 3.4), {"type": "catchReady", "from": et(3.45), "to": et(b["catch"] + 0.05), "face": "O1"}, FACE("rim", b["catch"] + 0.1, e)]
        acts["X2"] = [ST("ball", -PRE, 2.7), ST("O5", 2.75, 4.25), {"type": "closeout", "from": et(4.3), "to": et(6.35), "face": "O2"}, ST("O2", 6.4, e)]
    return acts


def v33extra(br):
    ex = {"O1": [{"k": "look", "t": et(0.2), "at": "X1", "b": 0.2}, {"k": "look", "t": et(1.6), "at": "X5", "b": 0.15},
                 {"k": "look", "t": et(2.9), "at": "X2", "b": 0.12}],
          "O5": [{"k": "look", "t": et(0.2), "at": "X1", "b": 0.2}, {"k": "look", "t": et(2.4), "at": "ball", "b": 0.12}],
          "X2": [{"k": "look", "t": et(0.2), "at": "ball", "b": 0.2}, {"k": "look", "t": et(2.75), "at": "O5", "b": 0.1}],
          "X5": [{"k": "look", "t": et(0.2), "at": "ball", "b": 0.2}, {"k": "look", "t": et(2.4), "at": "O5", "b": 0.12}],
          "X4": [{"k": "look", "t": et(0.2), "at": "ball", "b": 0.2}], "X3": [{"k": "look", "t": et(0.2), "at": "ball", "b": 0.2}],
          "O4": [{"k": "look", "t": et(0.2), "at": "ball", "b": 0.2}], "O3": [{"k": "look", "t": et(0.2), "at": "ball", "b": 0.2}],
          "O2": [{"k": "look", "t": et(0.2), "at": "ball", "b": 0.2}]}
    if br == "roll":
        ex["O1"].append({"k": "look", "t": et(3.3), "at": "O5", "b": 0.1})
        ex["X2"].append({"k": "look", "t": et(3.0), "at": "O2", "b": 0.12})
    else:
        ex["O1"].append({"k": "look", "t": et(3.6), "at": "O2", "b": 0.1})
        ex["O2"].append({"k": "look", "t": et(3.8), "at": "ball", "b": 0.1})
        ex["X2"].append({"k": "look", "t": et(4.2), "at": "O2", "b": 0.1})
    return ex


PLAYERS = [{"id": "O1", "team": "O", "role": "Ball handler: central slot, jab left, uses O5's high screen to the right, reads the LOW MAN"},
           {"id": "O2", "team": "O", "role": "Weak-side (left) corner shooter"},
           {"id": "O3", "team": "O", "role": "Strong-side (right) corner shooter, keeps X3 attached"},
           {"id": "O4", "team": "O", "role": "Left elbow big: lifts to the left wing, takes X4 away from the roll"},
           {"id": "O5", "team": "O", "role": "Right elbow big: high ball screen on X1, rolls to the rim"},
           {"id": "X1", "team": "X", "guards": "O1", "role": "On-ball defender: over the top of the screen, trails"},
           {"id": "X2", "team": "X", "guards": "O2", "role": "THE LOW MAN: weak-side corner defender, must choose (stay with O2 / tag the roll)"},
           {"id": "X3", "team": "X", "guards": "O3", "role": "Strong-side corner defender, stays attached"},
           {"id": "X4", "team": "X", "guards": "O4", "role": "Guards O4, goes with the lift"},
           {"id": "X5", "team": "X", "guards": "O5", "role": "Guards the screener: shows high to contain O1, recovers late to the roll"}]
TITLES = {"roll": "HORNS defensive read A: the low man STAYS home -> pocket pass to the roller",
          "corner": "HORNS defensive read B: the low man TAGS the roll -> skip to the corner"}


def play(br):
    mv = moves(br)
    dur = r3(END + PRE)
    tr = {pid: [[et(t), *E(p)] + (["fly"] if i == 0 else []) for i, (t, p) in enumerate(track(mv, pid, br))] for pid in START}
    marks = {"start": 0.0, "end": dur, **{k: et(v) for k, v in M.items() if k != "end"}, **{k: et(v) for k, v in BR[br].items()}}
    return {"id": f"hornsdr-{br}", "title": TITLES[br], "duration": dur, "concept": "horns-high-pnr-low-man-read",
            "kitSet": "iq", "source": "Original E2A 5v5 HORNS possession (owner brief 2026-12-01 21:41Z); no reference track, diagram or choreography copied.",
            "squareUp": True, "catchV2": 2, "handBallClear": True, "v33": "compile", "realism": 3, "v4": True, "loco5": True,
            "loco5calm": {x: [[0.0, et(-0.1)]] for x in ("X1", "X2", "X3", "X4", "X5")},
            "motionTune": {"capLeg": 0.93}, "lookChain": True, "canonical": "tactical/hornsdr/e2a_hornsdr.json",
            "branch": {"group": "hornsdr", "read": br, "reader": "X2", "split_owner_s": DECISION, "shared_before_split": True},
            "players": PLAYERS, "tracks": tr, "ball": ball_events(br), "marks": marks, "actions": actions(br), "claims": [], "screens": [],
            "coords": {"system": "repo (engine)", "owner_to_engine": f"x = -owner x, y = owner y, t = owner t + {PRE}", "basket": [0, 1.575]},
            "v33extra": v33extra(br), "notes": ["Generated by tactical/specs/_gen-hornsdr.py."]}


def check_limits():
    peaks, bad = {}, []
    for br in BR:
        for pid, mv in moves(br).items():
            for t0, t1, kind, poly in mv:
                L = plen(round_corners(poly))
                need = LOC.duration(kind, L)
                pk = LOC.peak_speed(kind, L, t1 - t0)
                peaks[f"{br} {pid} {t0:.2f}-{t1:.2f} {kind}"] = {"len_m": r3(L), "peak_mps": r3(pk), "min_T": r3(need)}
                if t1 - t0 < need - 0.02:
                    bad.append((br, pid, t0, t1, kind, "needs", round(need, 2)))
    assert not bad, "too fast:\n" + "\n".join(map(str, sorted(set(bad))))
    return peaks


def sample_engine(play_path, owner_times):
    out = subprocess.run(["npx", "tsx", "scripts/sample-play-positions.mts", play_path, *[str(et(t)) for t in owner_times]],
                         cwd=T, capture_output=True, text=True, check=True).stdout
    raw = {float(k): v for k, v in json.loads(out).items()}
    return {t: raw[float(et(t))] for t in owner_times}


if __name__ == "__main__":
    os.makedirs(os.path.join(T, "tactical", "hornsdr"), exist_ok=True)
    peaks = check_limits()
    plays = {br: play(br) for br in BR}
    for br, p in plays.items():
        json.dump(p, open(os.path.join(T, "tactical", "plays", f"hornsdr-{br}.json"), "w"), indent=1)
    # BRANCH REPLAY contract: identical tracks and ball before the decision
    a, b = plays["roll"], plays["corner"]
    cut_t = et(DECISION)
    for pid in START:
        pa = [w for w in a["tracks"][pid] if w[0] < cut_t - 1e-9]
        pb = [w for w in b["tracks"][pid] if w[0] < cut_t - 1e-9]
        if pa != pb:
            print("DIFF", pid, next((x, y) for x, y in zip(pa, pb) if x != y))
        assert pa == pb, f"{pid} differs between the branches before the decision"
    assert a["ball"][0]["from"] == b["ball"][0]["from"] and min(BR[x]["pickup"] for x in BR) > DECISION
    can = {"schema": "e2a-tactical-play/2-branch", "id": "e2a_hornsdr", "episode": "HORNS: THE DEFENSIVE READ",
           "status": "CANONICAL (owner brief 2026-12-01 21:41Z). Both branches and every graphic are generated from this file.",
           "originality": "Original E2A 5v5 HORNS possession; the owner's reference (66 s animation) was used only for the concept.",
           "coordinates": {"system": "owner", "origin": "centre of the attacking baseline", "x": "negative = LEFT of the overhead (basket at the top)",
                           "y": "metres toward half court", "hoop": [0, 1.575, 3.05], "engine_mapping": "engine x = -owner x, engine y = owner y, engine t = owner t + engine_offset_s",
                           "engine_offset_s": PRE},
           "players": PLAYERS, "start": {k: list(v) for k, v in START.items()}, "timeline_owner_s": M, "branches_owner_s": BR,
           "decision_owner_s": DECISION, "screens": SCREENS, "spots": {"screen": SCREEN, "hedge": HEDGE, "o1_stop": O1_STOP, "corner": CORNER},
           "moves": {br: {pid: [{"t0": x0, "t1": x1, "k": k, "path": [list(p) for p in poly]} for x0, x1, k, poly in mv] for pid, mv in moves(br).items()} for br in BR},
           "move_peaks": peaks, "defensive_causes": CAUSES, "ball_events_engine_s": {br: ball_events(br) for br in BR},
           "reads": {"roll": {"defense": "X2 STAYS with O2", "answer": "pocket (bounce) pass to the rolling O5, layup"},
                     "corner": {"defense": "X2 TAGS the roll", "answer": "skip (overhead) pass to O2 in the weak-side corner, catch and shoot"}},
           "honesty": "One actionable read from one HORNS entry (high screen, X5 shows, weak side emptied by O4's lift). Other coverages (drop, switch, ice, X3 tagging) change the read; not a universal HORNS rule."}
    json.dump(can, open(os.path.join(T, "tactical", "hornsdr", "e2a_hornsdr.json"), "w"), indent=1)
    print("moves OK (limits), shared prefix OK; wrote hornsdr-roll.json, hornsdr-corner.json, e2a_hornsdr.json")
