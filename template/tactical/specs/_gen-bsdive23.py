#!/usr/bin/env python3
"""E2A SPORTS - BASKETBALL IQ "DESTROY THE 2-3 ZONE: BASELINE BACKSCREEN DIVE" (owner brief 2026-12-01 20:07Z).

ONE possession, no branches. Reconstructed from the owner's reference video (WhatsApp 2026-12-01 20.35.02, a 2D
coaching board "2-3 Baseline Backscreen Dive", hoop on screen-LEFT). Reference breakdown: docs in
tactical/episodes/bsdive23/docs/01-reference-analysis.md. Orientation: reference screen-UPPER = owner RIGHT (x > 0),
reference depth from the baseline = owner y (the reference image rotated 90 deg clockwise, basket at the top).

  set       2-3 zone, ball on the right wing (O1). O3 top, O4 left wing, O5 right short corner / block, O2 left block.
  phase 1   O1 dribbles to the top, O3 sinks to the deep left wing, O4 loops along the free-throw line (under X1/X2)
            to the right side.
  phase 2   O4 sets a stationary screen (pin) on X2's lower/outside shoulder. O1 dribbles back right, turns the corner
            OUTSIDE O4 and attacks the gap between X2 and X4 (right elbow, free-throw line extended). X2 is held on
            top of O4. Meanwhile O2 runs the baseline under the rim and sets a BACKSCREEN on X4 (O2 between X4 and the
            lane, back to the basket): with O2 and O5 both around him, X4 stays home.
  trigger   O1 in the gap with X2 pinned and X4 occupied -> the middle defender X5 must step up to contain him.
  punish    X5 commits -> O5 (who waited at the block) dives behind him into the front of the rim -> O1 bounce pass
            behind X5's step -> O5 catches moving, layup (no dunk). X4 is held by O2's screen; X3 and X5 recover late.

Coordinates (owner): FIBA half court, metres, origin = centre of the attacking baseline, x lateral (negative = LEFT of
the overhead with the basket at the top), y toward half court, basket (0, 1.575, 3.05). Engine: x = -x, t = t + PRE.
Every move is a minimum-jerk move along a polyline (tactical/specs/_e2a_locomotion.py easing): zero speed at its two
ends, no step in speed, peak speed / acceleration checked by the validator (tools/bsdive23_validate.py).
  python3 tactical/specs/_gen-bsdive23.py      -> tactical/plays/bsdive23.json + tactical/bsdive23/e2a_bsdive23.json
"""
import json, math, os, subprocess, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
sys.path.insert(0, D)
import _e2a_locomotion as LOC  # noqa: E402

PRE = 7.5
END = 7.6
STEP = 0.04
r3 = lambda x: round(x, 3)
E = lambda p: [r3(-p[0]), r3(p[1])]
et = lambda t: r3(t + PRE)
HOOP = (0.0, 1.575)

START = {"O1": (4.70, 7.80), "O2": (-2.90, 1.30), "O3": (0.00, 9.20), "O4": (-4.80, 7.30), "O5": (3.10, 0.95),
         "X1": (-1.00, 6.50), "X2": (3.20, 6.40), "X3": (-3.40, 2.50), "X4": (3.60, 2.75), "X5": (0.15, 2.60)}

# ------------------------------------------------------------------------------------------------ event timeline (owner s)
M = {"k0": 0.0,            # T0 O1 starts the attack (dribble from the wing to the top); T1 O3 sinks (0.0)
     "o4go": 0.10,         # T2 O4 starts the loop
     "o1top": 1.90,        # O1 at the top
     "o2go": 2.30,         # O2 starts the baseline run (not before O1 has the ball at the top: no early reveal)
     "o1right": 2.80,      # O1 dribbles back toward the right side
     "screen": 3.95,       # T3 O4's screen on X2 established (stationary from here)
     "corner": 4.05,       # O1 starts turning the corner outside O4
     "pin": 4.50,          # T6 O2's backscreen on X4 established
     "gap": 4.65,          # T4 O1 enters the gap (below y 6.2, outside the lane, X2 pinned, X4 occupied)
     "x5": 4.95,           # T5 X5 commits up toward O1 (reaction 0.30 s)
     "dive": 5.15,         # T7 O5 starts the dive (reaction 0.20 s to X5's first step)
     "pickup": 5.25,       # O1 picks up the dribble (jump stop, balanced)
     "rel": 5.60,          # T8 O1 releases the bounce pass behind X5
     "catch": 6.00,        # T9 O5 catches, still moving, in front of the rim
     "lay": 6.30,          # T10 layup released
     "make": 6.70,         # T11 basket
     "end": END}

MOVES = {   # pid: [(t0, t1, kind, polyline)]  (kind = _e2a_locomotion KINDS, only used for the report / limits)
    "O1": [(0.00, 1.90, "jog", [(4.70, 7.80), (3.40, 8.60), (1.60, 9.00), (0.50, 8.95)]),
           (2.80, 5.30, "cut", [(0.50, 8.95), (2.10, 8.65), (3.40, 7.95), (3.98, 7.05), (3.95, 5.95), (3.85, 5.15)])],
    "O3": [(0.00, 2.80, "jog", [(0.00, 9.20), (-2.40, 8.90), (-4.60, 7.70), (-5.85, 6.45)])],
    "O4": [(0.10, 3.30, "cut", [(-4.80, 7.30), (-3.20, 6.00), (-1.00, 5.30), (1.40, 5.30), (3.40, 5.60), (3.90, 6.05)]),
           (3.30, 3.95, "adjust", [(3.90, 6.05), (3.20, 6.60)]),
           (5.75, 6.60, "jog", [(3.20, 6.60), (4.40, 7.35)])],
    "O2": [(2.30, 4.50, "cut", [(-2.90, 1.30), (-1.90, 0.85), (0.00, 0.70), (1.50, 1.15), (2.40, 1.90), (2.85, 2.30)])],
    "O5": [(5.15, 6.40, "cut", [(3.10, 0.95), (2.45, 1.50), (1.80, 2.05), (0.90, 2.05)])],
    "X1": [(0.30, 1.60, "adjust", [(-1.00, 6.50), (-0.90, 7.00)]),
           (3.05, 3.90, "shuffle", [(-0.90, 7.00), (-0.20, 6.60)]),
           (4.95, 5.65, "shuffle", [(-0.20, 6.60), (0.55, 5.90)])],
    "X2": [(0.20, 1.90, "shuffle", [(3.20, 6.40), (2.40, 6.90), (1.50, 7.15)]),
           (2.95, 3.80, "shuffle", [(1.50, 7.15), (2.55, 7.40)]),
           (4.25, 4.70, "adjust", [(2.55, 7.40), (2.60, 7.10)]),
           (5.25, 6.45, "run", [(2.60, 7.10), (2.45, 6.50), (2.85, 5.95)])],
    "X3": [(2.85, 3.80, "run", [(-3.40, 2.50), (-1.90, 2.45)]),
           (5.40, 6.30, "run", [(-1.90, 2.45), (-0.55, 2.15)])],
    "X4": [(5.40, 6.45, "run", [(3.60, 2.75), (3.30, 3.30), (2.45, 3.30)])],
    "X5": [(3.45, 4.00, "adjust", [(0.15, 2.60), (0.45, 2.70)]),
           (4.95, 5.80, "run", [(0.45, 2.70), (1.30, 4.30)]),
           (5.92, 6.60, "run", [(1.30, 4.30), (1.05, 3.25)])],
}
SCREENS = [{"screener": "O4", "on": "X2", "set": M["screen"], "release": 5.70, "kind": "pin / on-ball side screen",
            "purpose": "keeps X2 on top of the screen so he cannot slide down into the gap O1 attacks"},
           {"screener": "O2", "on": "X4", "set": M["pin"], "release": 6.40, "kind": "baseline backscreen",
            "purpose": "O2 arrives along the baseline and screens X4 from the lane side (back to the basket): X4 stays home "
                       "and cannot slide into the lane to take O5's dive"}]

CAUSES = {
    "X1": [{"t": -PRE, "cause": "set: top-left area of the 2-3, ball on the right wing"},
           {"t": 0.0, "cause": "O1 dribbles toward the top: X1 steps up to split the top with X2"},
           {"t": 2.80, "cause": "O1 dribbles back to the right: X1 sinks toward the middle (ball-side shift)"},
           {"t": 4.65, "cause": "O1 is in the gap: X1 drops to the nail to help (O3 is deep on the weak side)"}],
    "X2": [{"t": -PRE, "cause": "set: ball-side top defender, guarding the ball on the wing"},
           {"t": 0.0, "cause": "O1 dribbles to the top: X2 shuffles with the ball"},
           {"t": 2.80, "cause": "O1 dribbles back at him: X2 shuffles right to keep the ball in front"},
           {"t": 4.05, "cause": "O1 turns the corner outside O4: X2 tries to slide down, runs into O4's established pin"},
           {"t": 5.05, "cause": "X5 has stepped up: X2 fights under the pin to recover, late"}],
    "X3": [{"t": -PRE, "cause": "set: left low area, O2 on his block"},
           {"t": 2.60, "cause": "O2 leaves his area along the baseline: X3 sinks to the middle of the lane"},
           {"t": 5.15, "cause": "O5 dives to the rim: X3 rotates toward the rim, late"}],
    "X4": [{"t": -PRE, "cause": "set: right low area, O5 behind him at the block"},
           {"t": 5.15, "cause": "O5 dives: X4 tries to get over O2's backscreen, late"}],
    "X5": [{"t": -PRE, "cause": "set: middle low defender, protects the rim"},
           {"t": 3.20, "cause": "O2 crosses under the rim toward the ball side: X5 shades a step ball-side"},
           {"t": 4.65, "cause": "O1 is in the gap, X2 is pinned, X4 is occupied: X5 MUST step up to contain O1"},
           {"t": 5.60, "cause": "bounce pass released behind him: X5 turns and recovers to the rim, late"}],
}

KEYS = [("T0", M["k0"], "O1 starts the attack; 2-3 set (two up, three back)"),
        ("T2", M["o4go"], "O4 starts the loop along the free-throw line"),
        ("TOP", M["o1top"], "O1 at the top, O3 deep left wing, O4 crossing under X1 / X2"),
        ("T3", M["screen"], "O4's pin on X2 is established (stationary)"),
        ("T6", M["pin"], "O2's baseline backscreen on X4 is established"),
        ("T4", M["gap"], "O1 enters the gap between X2 and X4"),
        ("T5", M["x5"], "X5 commits up toward O1"),
        ("T7", M["dive"], "O5 starts the dive behind X5"),
        ("T8", M["rel"], "O1 releases the bounce pass"),
        ("T9", M["catch"], "O5 catches in front of the rim"),
        ("T10", M["lay"], "O5 releases the layup"),
        ("T11", M["make"], "the ball goes in")]


EARLY_O5 = [(4.20, 5.10, "cut", [(3.10, 0.95), (2.45, 1.45), (1.75, 1.95)])]   # teaching ghost: dives before X5 commits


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
    """replace every inner corner by a short quadratic curve (players run curves, not polygons)"""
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


def pos(pid, t):
    p = START[pid]
    for t0, t1, kind, poly in MOVES.get(pid, []):
        if t < t0:
            return p
        pl = round_corners(poly)
        if t >= t1:
            p = pl[-1]
            continue
        u = (t - t0) / (t1 - t0)
        return along(pl, LOC.ease(kind, u) * plen(pl))
    return p


def track(pid):
    n = int(round((END + PRE) / STEP))
    pts = []
    for k in range(n + 1):
        t = -PRE + k * STEP
        p = pos(pid, t)
        if len(pts) >= 2 and math.dist(pts[-1][1], p) < 0.001 and math.dist(pts[-2][1], p) < 0.001:
            pts[-1] = (r3(t), pts[-1][1])
            continue
        pts.append((r3(t), (r3(p[0]), r3(p[1]))))
    return pts


ST = lambda f, a, b: {"type": "stance", "from": et(a), "to": et(b), "face": f}
FACE = lambda f, a, b: {"type": "face", "from": et(a), "to": et(b), "face": f}


def ball_events():
    return [{"type": "hold", "player": "O1", "from": 0, "to": et(M["pickup"]), "dribble": True, "hand": 1},
            {"type": "hold", "player": "O1", "from": et(M["pickup"]), "to": et(M["rel"])},
            {"type": "pass", "from": "O1", "to": "O5", "t0": et(M["rel"]), "t1": et(M["catch"]), "style": "bounce", "lead": True, "eyes": 0.2},
            {"type": "hold", "player": "O5", "from": et(M["catch"]), "to": et(M["lay"])},
            {"type": "layup", "player": "O5", "t0": et(M["lay"]), "t1": et(M["make"]), "make": True, "hand": 1, "H": 0.42, "glass": [-0.27, 3.42]}]


def actions():
    e = END
    return {
        "O1": [FACE("ball", -PRE, e)],
        "O2": [FACE("ball", -PRE, 2.2), FACE("rim", 2.25, 4.2), {"type": "screen", "from": et(M["pin"] + 0.02), "to": et(6.4), "face": "X4"}, FACE("ball", 6.45, e)],
        "O3": [FACE("ball", -PRE, e)],
        "O4": [FACE("ball", -PRE, 3.3), {"type": "screen", "from": et(M["screen"] + 0.02), "to": et(5.7), "face": "X2"}, FACE("ball", 5.75, e)],
        "O5": [FACE("ball", -PRE, 5.1), {"type": "catchReady", "from": et(5.45), "to": et(M["catch"] + 0.05), "face": "O1"}, FACE("rim", M["catch"] + 0.1, e)],
        "X1": [ST("ball", -PRE, e)],
        "X2": [ST("ball", -PRE, e)],
        "X3": [ST("ball", -PRE, 6.2), {"type": "contest", "from": et(6.25), "to": et(M["make"]), "face": "O5"}, ST("ball", M["make"] + 0.05, e)],
        "X4": [ST("ball", -PRE, e)],
        "X5": [ST("ball", -PRE, 4.9), {"type": "closeout", "from": et(4.95), "to": et(5.62), "face": "O1"}, ST("ball", 5.65, e)],
    }


def v33extra():
    return {"O1": [{"k": "look", "t": et(0.3), "at": "X2", "b": 0.2}, {"k": "look", "t": et(3.0), "at": "O4", "b": 0.18},
                   {"k": "look", "t": et(4.7), "at": "X5", "b": 0.12}, {"k": "look", "t": et(5.2), "at": "O5", "b": 0.1}],
            "O5": [{"k": "look", "t": et(0.3), "at": "ball", "b": 0.2}, {"k": "look", "t": et(4.9), "at": "X5", "b": 0.12},
                   {"k": "look", "t": et(5.4), "at": "ball", "b": 0.1}],
            "O4": [{"k": "look", "t": et(0.3), "at": "ball", "b": 0.2}, {"k": "look", "t": et(3.3), "at": "X2", "b": 0.12}],
            "O2": [{"k": "look", "t": et(0.3), "at": "ball", "b": 0.2}, {"k": "look", "t": et(3.7), "at": "X4", "b": 0.12}],
            "X5": [{"k": "look", "t": et(0.2), "at": "ball", "b": 0.2}, {"k": "look", "t": et(3.3), "at": "O2", "b": 0.12},
                   {"k": "look", "t": et(4.7), "at": "O1", "b": 0.12}],
            "X4": [{"k": "look", "t": et(0.2), "at": "ball", "b": 0.2}, {"k": "look", "t": et(4.1), "at": "O2", "b": 0.12}],
            "X2": [{"k": "look", "t": et(0.2), "at": "ball", "b": 0.2}, {"k": "look", "t": et(4.15), "at": "O4", "b": 0.1}],
            "X3": [{"k": "look", "t": et(0.2), "at": "ball", "b": 0.2}, {"k": "look", "t": et(2.5), "at": "O2", "b": 0.12}]}


ZONE = {"type": "2-3", "variant": "half-court 2-3, shifted to the ball (right wing) at the start",
        "areas": {"X1": "top-left: top / left slot", "X2": "top-right: top / right slot and the right wing (guards the ball side)",
                  "X3": "left low: left block and short corner, help in the lane", "X4": "right low: right block and short corner",
                  "X5": "middle low: front of the rim, the paint (the rim protector)"}}
PLAYERS = [{"id": "O1", "team": "O", "role": "Ball handler: right wing -> top -> back right, turns the corner of O4's pin into the gap, bounce pass to O5"},
           {"id": "O2", "team": "O", "role": "Left block: baseline run under the rim, backscreen on X4 (occupies the back line)"},
           {"id": "O3", "team": "O", "role": "Top -> deep left wing: keeps the floor spaced, holds X1 high"},
           {"id": "O4", "team": "O", "role": "Left wing -> loop along the free-throw line -> pin on X2"},
           {"id": "O5", "team": "O", "role": "Right block: waits, dives behind X5 the moment he steps up, layup"},
           {"id": "X1", "team": "X", "zone": "top-left", "role": "Top-left defender"},
           {"id": "X2", "team": "X", "zone": "top-right", "role": "Top-right defender (pinned by O4)"},
           {"id": "X3", "team": "X", "zone": "left low", "role": "Left low defender"},
           {"id": "X4", "team": "X", "zone": "right low", "role": "Right low defender (backscreened by O2)"},
           {"id": "X5", "team": "X", "zone": "middle low", "role": "Middle defender / rim protector (the one who must choose)"}]


def play():
    dur = r3(END + PRE)
    tr = {}
    for pid in START:
        tr[pid] = [[et(t), *E(p)] + (["fly"] if i == 0 else []) for i, (t, p) in enumerate(track(pid))]
    marks = {"start": 0.0, "end": dur, **{k: et(v) for k, v in M.items() if k != "end"}}
    return {"id": "bsdive23", "title": "E2A Destroy the 2-3 zone: baseline backscreen dive", "duration": dur, "concept": "zone-offense-23-baseline-backscreen-dive",
            "kitSet": "iq", "source": "Original E2A 5v5 possession reconstructed from the owner's reference board (owner brief 2026-12-01 20:07Z).",
            "squareUp": True, "catchV2": 2, "handBallClear": True, "v33": "compile", "realism": 3, "v4": True, "loco5": True,
            "loco5calm": {x: [[0.0, et(-0.1)]] for x in ("X1", "X2", "X3", "X4", "X5")},
            "motionTune": {"capLeg": 0.93}, "lookChain": True, "zone": ZONE, "canonical": "tactical/bsdive23/e2a_bsdive23.json",
            "players": PLAYERS, "tracks": tr, "ball": ball_events(), "marks": marks, "actions": actions(), "claims": [], "screens": [],
            "coords": {"system": "repo (engine)", "owner_to_engine": f"x = -owner x, y = owner y, t = owner t + {PRE}", "basket": [0, 1.575]},
            "v33extra": v33extra(), "notes": ["Generated by tactical/specs/_gen-bsdive23.py."]}


def sample_engine(play_path, owner_times):
    out = subprocess.run(["npx", "tsx", "scripts/sample-play-positions.mts", play_path, *[str(et(t)) for t in owner_times]],
                         cwd=T, capture_output=True, text=True, check=True).stdout
    raw = {float(k): v for k, v in json.loads(out).items()}
    return {t: raw[float(et(t))] for t in owner_times}


if __name__ == "__main__":
    os.makedirs(os.path.join(T, "tactical", "bsdive23"), exist_ok=True)
    path = os.path.join(T, "tactical", "plays", "bsdive23.json")
    json.dump(play(), open(path, "w"), indent=1)
    # TEACHING GHOST ONLY (never shown as a real player): the same possession with O5 diving TOO EARLY (owner 4.20,
    # before X5 commits). The edit draws only O5's translucent body from this play (ghostBody fromPlay) next to the real
    # possession, while X5 is still home. Everything else is identical to the canonical play.
    _real = MOVES["O5"]
    MOVES["O5"] = EARLY_O5
    ep = play()
    MOVES["O5"] = _real
    ep = {**ep, "id": "bsdive23-early", "title": "TEACHING GHOST: O5 dives too early (not a real possession)", "ball": [ep["ball"][0]],
          "notes": ["Teaching ghost for the 'Don't dive early' beat; only O5 is ever drawn from it (ghostBody)."]}
    json.dump(ep, open(os.path.join(T, "tactical", "plays", "bsdive23-early.json"), "w"), indent=1)
    peaks = {}
    for pid, mv in MOVES.items():
        for t0, t1, kind, poly in mv:
            L = plen(round_corners(poly))
            peaks[f"{pid} {t0:.2f}-{t1:.2f} {kind}"] = {"len_m": r3(L), "peak_mps": r3(LOC.peak_speed(kind, L, t1 - t0))}
    try:
        smp = sample_engine(path, [k[1] for k in KEYS])
        kf = []
        for k, t, what in KEYS:
            row = {"k": k, "t": t, "what": what, "players": {}}
            for pid in START:
                ex, ey, vx, vy = smp[t][pid]
                row["players"][pid] = {"pos": [r3(-ex), r3(ey)], "speed": r3(math.hypot(vx, vy))}
            kf.append(row)
    except Exception as ex:  # noqa: BLE001
        kf = [{"error": str(ex)[:300]}]
    can = {"schema": "e2a-tactical-play/1-single", "id": "e2a_bsdive23", "episode": "DESTROY THE 2-3 ZONE: BASELINE BACKSCREEN DIVE",
           "status": "CANONICAL (owner brief 2026-12-01 20:07Z). Every render, replay and graphic is generated from this file.",
           "originality": "Original E2A 5v5 animation of a public coaching concept ('2-3 Baseline Backscreen Dive', owner's reference board). No copied graphics, layout, captions, voice, music or edit.",
           "coordinates": {"system": "owner", "origin": "centre of the attacking baseline", "x": "negative = LEFT of the overhead (basket at the top)",
                           "y": "metres toward half court", "hoop": [0, 1.575, 3.05], "engine_mapping": "engine x = -owner x, engine y = owner y, engine t = owner t + engine_offset_s",
                           "engine_offset_s": PRE, "reference_mapping": "reference screen-UPPER = owner RIGHT; reference distance from the baseline (screen-left) = owner y"},
           "zone": ZONE, "players": PLAYERS, "start": {k: list(v) for k, v in START.items()}, "timeline_owner_s": M, "screens": SCREENS,
           "moves": {pid: [{"t0": a, "t1": b, "kind": k, "path": [list(p) for p in poly]} for a, b, k, poly in mv] for pid, mv in MOVES.items()},
           "move_peaks": peaks, "keyframes": kf, "defensive_causes": CAUSES, "ball_events_engine_s": ball_events(),
           "causal_chain": ["T3 O4 pin on X2 established", "T6 O2 backscreen on X4 established", "T4 O1 enters the gap",
                            "T5 X5 commits up (only defender left who can stop O1)", "T7 O5 dives behind X5", "T8 bounce pass", "T9 catch", "T11 layup"],
           "honesty": "Teaching model of ONE defensive response. A well-drilled 2-3 can switch the pin, have X4 fight over the backscreen or keep X5 home and let X2 recover; the dive only works when X5 commits."}
    json.dump(can, open(os.path.join(T, "tactical", "bsdive23", "e2a_bsdive23.json"), "w"), indent=1)
    print(json.dumps(peaks, indent=0))
    print("wrote", path)
