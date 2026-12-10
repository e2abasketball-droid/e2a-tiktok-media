#!/usr/bin/env python3
"""E2A SPORTS - BASKETBALL IQ "HOW TO BEAT A 3-2 ZONE" V5.0 (owner brief 2026-11-30 11:03Z). Original E2A possession.

ATTACK THE MIDDLE. PUNISH THE ROTATION. ONE continuous 5v5 scoring action (no branches):
  1. 3-2 alignment: X1 top, X2 upper left, X3 upper right, X4 lower left, X5 lower right.
  2. O1 holds X1 with a dribble at the top, passes to O2 on the left wing, then cuts through to the left corner
     (ball-side overload: the corner belongs to the ball-side low defender X4, so X4 goes with him).
  3. The zone shifts left: X2 closes out on O2, X1 sags to the high post (his 3-2 rule), X5 (weak-side low) slides to
     the middle of the lane as the rim protector, X3 stays with the weak-side shooter O3 on the right wing.
  4. O5 flashes from the left block to the free-throw line; O2 hits him BEFORE X1 has finished his sag (the catch
     beats X1 on the shift).
  5. O5 squares up facing the rim (triple threat at the line, 4.3 m from the rim). The only defender between him and
     the rim is X5: X5 steps up to stop the drive (DEFENDER_HELP_COMMIT).
  6. O4, parked in the weak-side short corner (conceded by X5 while he protects the rim), cuts along the baseline into
     the space behind X5. Bounce pass O5 -> O4 past X5's left side, catch on the move, legal 1-2 gather, right-hand
     layup (no dunk).
  7. Recovery: X5 turns and chases (late), X3 takes one step down but honours O3, X4 stays with O1 in the corner,
     X1 trails O5.

Coordinates (owner): FIBA half court, metres, origin = centre of the attacking baseline, x lateral (negative = LEFT of
the overhead with the basket at the top), y toward half court, basket (0, 1.575, 3.05).
Engine mapping (same as Zone V6 / 1-3-1 IQ): engine x = -owner x, engine y = owner y, engine t = owner t + PRE.

Coaching basis (docs 03-tactical-research.md): Coach's Clipboard 3-2 Zone Offense + 3-2 Hi-Lo pages (loaded
2026-11-30): X1 sags into the high post; when a low defender has to leave, the low post / lane behind him opens; if the
opposite low defender helps, the weak-side low player is open. Breakthrough Basketball and Coaching Toolbox were NOT
reachable (DNS), so they are not used.
  python3 tactical/specs/_gen-zone32iq.py
"""
import json, math, os, subprocess

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PRE = 0.6
r3 = lambda x: round(x, 3)
E = lambda p: [r3(-p[0]), r3(p[1])]
HOOP = (0.0, 1.575)
PLAY_ID = "zone32iq"

# ------------------------------------------------------------------------------------------------ owner timeline
M = {"start": -PRE, "k0": 0.0, "pickup1": 0.75, "rel1": 0.90, "c1": 1.45, "o1_cut": 1.05, "flash": 1.20,
     "rel2": 2.00, "c2": 2.50, "threat": 2.62, "commit": 2.68, "cut": 3.00, "rel3": 3.30, "c3": 3.85,
     "lay": 4.52, "make": 4.95, "end": 5.60}

O2W = (-5.25, 6.55)       # O2 left wing catch spot
O5HP = (-0.45, 5.85)      # O5 high-post catch spot (free-throw line, left of centre)
O4SC = (4.70, 1.10)       # O4 weak-side short corner
O3W = (5.05, 6.05)        # O3 right wing (weak-side shooter)
O1C = (-6.30, 1.25)       # O1 left corner after the cut

# ------------------------------------------------------------------------------------------------ tracks (owner)
TR = {
    # O1: top, dribbles left to hold X1, passes to O2, cuts through (lane-line side) to the left corner
    "O1": [(-PRE, (-0.20, 9.00)), (0.0, (-0.40, 8.90)), (M["pickup1"], (-1.50, 8.35)), (M["o1_cut"], (-1.50, 8.35)),
           (1.25, (-1.56, 8.18)), (1.45, (-1.80, 7.65)), (1.70, (-2.28, 6.70)), (2.02, (-2.95, 5.05)), (2.42, (-3.95, 3.10)), (2.85, (-5.35, 1.75)), (3.20, (-6.05, 1.33)),
           (3.50, O1C), (M["end"], O1C)],
    # O2: left wing, steps to the catch, catch-and-pass to the high post, spaces
    "O2": [(-PRE, (-5.30, 6.70)), (0.0, (-5.25, 6.60)), (1.00, (-5.05, 6.30)), (M["c1"], O2W), (M["end"], O2W)],
    # O3: weak-side shooter on the right wing (occupies X3)
    "O3": [(-PRE, (5.20, 6.30)), (0.0, (5.15, 6.20)), (1.50, O3W), (M["end"], O3W)],
    # O4: weak-side short corner, then the baseline cut behind X5, catch on the move, 1-2, right-hand layup
    "O4": [(-PRE, (4.85, 1.20)), (0.0, (4.80, 1.15)), (1.40, O4SC), (2.75, O4SC), (M["cut"], (4.55, 1.12)), (3.25, (4.20, 1.17)), (3.50, (3.60, 1.25)),
           (3.70, (3.05, 1.35)), (M["c3"], (2.50, 1.45)), (4.10, (1.85, 1.50)), (4.35, (1.25, 1.50)), (4.60, (0.85, 1.50)),
           (4.95, (0.62, 1.55)), (M["end"], (0.55, 1.60))],
    # O5: left block, flashes to the free-throw line, catches, squares up (triple threat), bounce pass to O4
    "O5": [(-PRE, (-2.10, 2.30)), (0.0, (-2.05, 2.25)), (M["flash"], (-2.05, 2.25)), (1.40, (-1.98, 2.47)), (1.60, (-1.75, 3.05)), (1.85, (-1.28, 4.05)),
           (2.10, (-0.80, 5.15)), (2.35, (-0.52, 5.72)), (M["c2"], O5HP), (M["end"], O5HP)],
    # X1: top on the ball, follows the dribble, then sags to the high post (rule) and trails O5 from above
    "X1": [(-PRE, (-0.10, 8.00)), (0.0, (-0.30, 7.95)), (M["pickup1"], (-1.00, 7.52)), (1.10, (-1.00, 7.52)), (1.50, (-1.02, 7.64)),
           (2.00, (-1.10, 7.80)), (2.50, (-1.02, 7.80)), (2.75, (-0.85, 7.40)), (3.05, (-0.65, 6.98)), (M["end"], (-0.62, 6.95))],
    # X2: upper left; closes out on O2 at the wing (low hand side), sinks one step when O5 catches
    "X2": [(-PRE, (-3.35, 5.35)), (0.0, (-3.40, 5.30)), (1.35, (-3.40, 5.30)), (1.55, (-3.55, 5.20)), (1.80, (-3.85, 5.00)),
           (2.05, (-4.05, 4.80)), (2.30, (-4.10, 4.75)), (2.65, (-4.10, 4.75)), (2.90, (-3.96, 4.65)), (3.20, (-3.85, 4.58)), (M["end"], (-3.85, 4.58))],
    # X3: upper right; on the reversal side with O3: sinks a little toward the elbow but stays with his shooter
    "X3": [(-PRE, (3.55, 5.70)), (0.0, (3.55, 5.65)), (0.95, (3.55, 5.65)), (1.30, (3.40, 5.55)), (1.80, (3.20, 5.40)),
           (3.40, (3.20, 5.40)), (3.70, (3.15, 4.95)), (4.05, (3.25, 4.75)), (M["end"], (3.25, 4.75))],
    # X4: lower left; on the wing pass to the ball-side short corner, then out with O1 to the corner (his area)
    "X4": [(-PRE, (-2.70, 2.70)), (0.0, (-2.75, 2.65)), (1.10, (-2.75, 2.65)), (1.45, (-2.95, 2.40)), (2.10, (-3.25, 2.05)),
           (2.55, (-4.05, 1.90)), (3.00, (-4.80, 1.80)), (3.35, (-5.10, 1.78)), (3.95, (-5.10, 1.78)), (4.35, (-4.85, 1.80)),
           (M["end"], (-4.80, 1.80))],
    # X5: lower right; ball goes left -> slides to the middle of the lane (rim protector, concedes the weak short corner);
    # O5 faces up at the line -> steps up to stop the drive (shading O5's left hand); pass released -> turns, chases late
    "X5": [(-PRE, (2.25, 2.25)), (0.0, (2.20, 2.20)), (1.10, (2.20, 2.20)), (1.35, (1.85, 2.25)), (1.65, (1.15, 2.30)),
           (1.95, (0.68, 2.27)), (2.10, (0.65, 2.25)), (M["commit"], (0.65, 2.25)), (2.80, (0.61, 2.34)), (2.95, (0.44, 2.66)), (3.12, (0.05, 3.20)),
           (3.35, (-0.60, 3.78)), (3.55, (-1.05, 4.13)), (3.75, (-1.25, 4.26)), (3.85, (-1.25, 4.26)), (4.05, (-1.10, 4.02)),
           (4.30, (-0.70, 3.50)), (4.55, (-0.25, 3.00)), (4.80, (0.20, 2.65)), (5.05, (0.35, 2.45)), (M["end"], (0.40, 2.40))],
}

CAUSES = {
    "X1": [{"t": -PRE, "cause": "pre-roll: top of the 3-2, on the ball"},
           {"t": 0.0, "cause": "O1 dribbles left at the top: follows the ball"},
           {"t": 0.90, "cause": "first pass released to the wing: turns to the ball and tracks O1 cutting through the middle (his eyes go to the cutter)"},
           {"t": 2.50, "cause": "O5 catches at the line: sags onto the high post behind him (3-2 rule), trails from above"}],
    "X2": [{"t": -PRE, "cause": "pre-roll: upper left"},
           {"t": 0.90, "cause": "first pass released to O2: closes out on the wing (ball defender)"},
           {"t": 2.50, "cause": "ball inside to O5: sinks one step toward the lane (pinch), stays near O2"}],
    "X3": [{"t": -PRE, "cause": "pre-roll: upper right"},
           {"t": 0.90, "cause": "ball moves to the far wing: sinks toward the weak elbow, stays with O3 (weak-side shooter)"},
           {"t": 3.30, "cause": "bounce pass to the baseline: one step down, but O3 is his (a further drop leaves the three)"}],
    "X4": [{"t": -PRE, "cause": "pre-roll: lower left, O5 on his block"},
           {"t": 0.90, "cause": "ball to the wing + O1 cutting to the ball-side corner: slides out to the short corner / corner (his area)"},
           {"t": 3.85, "cause": "ball caught at the rim on the far side: sinks one step, too far to help"}],
    "X5": [{"t": -PRE, "cause": "pre-roll: lower right"},
           {"t": 0.90, "cause": "ball moves to the far wing: slides to the middle of the lane (weak-side low = rim protector, concedes the weak short corner)"},
           {"t": 2.50, "cause": "O5 catches at the free-throw line and faces the rim: steps up to stop the drive (nobody else between O5 and the rim)"},
           {"t": 3.30, "cause": "bounce pass released behind him: turns and chases, late"}],
}

KEYS = [("K0", 0.0, "the 3-2 set: three up (X1 top, X2/X3 wings), two down (X4/X5); O1 at the top with the ball"),
        ("K1", M["rel1"], "first pass released O1 -> O2 (left wing)"),
        ("K2", M["c1"], "O2 catches on the wing; the zone shifts left; O5 flashing; O1 cutting to the corner"),
        ("K3", M["c2"], "HIGH_POST_CATCH: O5 at the free-throw line, X1 still sagging"),
        ("K4", M["rel3"], "X5 has stepped up; bounce pass released to O4 on the baseline"),
        ("K5", M["c3"], "O4 catches behind the rotation"),
        ("K6", M["lay"], "O4 releases the layup")]


def et(t):
    return r3(t + PRE)


ST = lambda f, a, b, pose=None: {"type": "stance", "from": et(a), "to": et(b), "face": f, **({"pose": pose} if pose else {})}
FACE = lambda f, a, b: {"type": "face", "from": et(a), "to": et(b), "face": f}


def ball_events():
    return [{"type": "hold", "player": "O1", "from": 0, "to": et(M["pickup1"]), "dribble": True, "hand": -1},
            {"type": "hold", "player": "O1", "from": et(M["pickup1"]), "to": et(M["rel1"])},
            {"type": "pass", "from": "O1", "to": "O2", "t0": et(M["rel1"]), "t1": et(M["c1"]), "style": "chest", "eyes": 0.2},
            {"type": "hold", "player": "O2", "from": et(M["c1"]), "to": et(M["rel2"])},
            {"type": "pass", "from": "O2", "to": "O5", "t0": et(M["rel2"]), "t1": et(M["c2"]), "style": "chest", "lead": True, "eyes": 0.15},
            {"type": "hold", "player": "O5", "from": et(M["c2"]), "to": et(M["rel3"])},
            {"type": "pass", "from": "O5", "to": "O4", "t0": et(M["rel3"]), "t1": et(M["c3"]), "style": "bounce", "lead": True, "eyes": 0.12},
            {"type": "hold", "player": "O4", "from": et(M["c3"]), "to": et(M["lay"])},
            {"type": "layup", "player": "O4", "t0": et(M["lay"]), "t1": et(M["make"]), "make": True, "hand": 1, "H": 0.42}]


def actions():
    end = M["end"]
    return {
        "O1": [FACE("ball", -PRE, end)],
        "O2": [FACE("ball", -PRE, 0.95), {"type": "catchReady", "from": et(1.0), "to": et(M["c1"] + 0.05), "face": "O1"},
               FACE("O5", M["c1"] + 0.1, M["rel2"] + 0.1), FACE("ball", M["rel2"] + 0.15, end)],
        "O3": [FACE("ball", -PRE, end)],
        "O4": [FACE("ball", -PRE, M["cut"] - 0.05), FACE("rim", M["cut"], 3.35), {"type": "catchReady", "from": et(3.4), "to": et(M["c3"] + 0.05), "face": "O5"},
               FACE("rim", M["c3"] + 0.1, end)],
        # O5 runs FACING the rim/line for the flash (>= 0.6 s run window), shows hands to O2 for the last slow steps
        "O5": [FACE("ball", -PRE, M["flash"] - 0.05), {"type": "catchReady", "from": et(2.0), "to": et(M["c2"] + 0.05), "face": "O2"},
               FACE("rim", M["c2"] + 0.1, M["rel3"] - 0.12), FACE("O4", M["rel3"] - 0.1, end)],
        "X1": [ST("ball", -PRE, end)],
        "X2": [ST("ball", -PRE, 0.95), {"type": "closeout", "from": et(1.0), "to": et(1.7), "face": "O2"}, ST("ball", 1.75, end)],
        "X3": [ST("ball", -PRE, end)],
        "X4": [ST("ball", -PRE, end)],
        "X5": [ST("ball", -PRE, M["commit"] - 0.05), {"type": "closeout", "from": et(M["commit"]), "to": et(3.7), "face": "O5"},
               ST("ball", 3.75, 4.6), {"type": "contest", "from": et(4.6), "to": et(M["make"]), "face": "O4"}, ST("ball", M["make"] + 0.05, end)],
    }


def v33extra():
    return {"O1": [{"k": "look", "t": et(0.4), "at": "O2", "b": 0.2}],
            "O2": [{"k": "look", "t": et(1.65), "at": "O5", "b": 0.15}],
            "O5": [{"k": "burst", "t": et(M["flash"] + 0.02), "side": 0, "wide": 0.25}, {"k": "look", "t": et(2.62), "at": "rim", "b": 0.12}, {"k": "look", "t": et(2.95), "at": "X5", "b": 0.12},
                   {"k": "look", "t": et(3.15), "at": "O4", "b": 0.1}],
            "O4": [{"k": "look", "t": et(2.7), "at": "X5", "b": 0.15}, {"k": "look", "t": et(3.3), "at": "ball", "b": 0.12}],
            "X5": [{"k": "look", "t": et(1.0), "at": "ball", "b": 0.2}, {"k": "burst", "t": et(M["commit"] + 0.02), "side": 0, "wide": 0.25},
                   {"k": "look", "t": et(3.45), "at": "ball", "b": 0.1}],
            "X1": [{"k": "look", "t": et(0.2), "at": "ball", "b": 0.2}], "X3": [{"k": "look", "t": et(0.3), "at": "O3", "b": 0.2}],
            "X4": [{"k": "look", "t": et(1.2), "at": "O1", "b": 0.2}]}


ZONE = {"type": "3-2", "variant": "half-court 3-2 (1-2-2 family); X1 sags to the high post when the ball leaves the top",
        "rules": ["X1 (top) pressures the ball at the top; when the ball goes to a wing he sags to the high post / middle",
                  "X2 / X3 (upper wings) take the ball at their wing; the weak-side wing sinks toward the elbow but stays with a shooter on his wing",
                  "X4 / X5 (low) cover the blocks, short corners and corners on their side",
                  "ball on a wing: the ball-side low defender takes the short corner / corner; the weak-side low defender slides to the middle of the lane (rim protector) and concedes the weak-side short corner",
                  "a face-up threat at the free-throw line with X1 behind him is stopped by the low defender between him and the rim"],
        "areas": {"X1": "top and high post", "X2": "left wing (upper left)", "X3": "right wing (upper right)",
                  "X4": "left block, left short corner, left corner (lower left)", "X5": "right block, right short corner, right corner (lower right)"}}

PLAYERS = [{"id": "O1", "team": "O", "role": "Lead guard: holds X1 at the top, first pass to the wing, cuts to the ball-side corner (overload)"},
           {"id": "O2", "team": "O", "role": "Wing connector: catches on the left wing, hits the high post on the shift"},
           {"id": "O3", "team": "O", "role": "Weak-side shooter on the right wing: occupies X3"},
           {"id": "O4", "team": "O", "role": "Baseline cutter / primary scorer: weak-side short corner, cuts behind the help"},
           {"id": "O5", "team": "O", "role": "High-post playmaker: flashes, catches, squares up, threatens, makes the bounce pass"},
           {"id": "X1", "team": "X", "zone": "top", "role": "Top defender (high post when the ball is on a wing)"},
           {"id": "X2", "team": "X", "zone": "upper left", "role": "Left wing defender"},
           {"id": "X3", "team": "X", "zone": "upper right", "role": "Right wing defender"},
           {"id": "X4", "team": "X", "zone": "lower left", "role": "Left low defender"},
           {"id": "X5", "team": "X", "zone": "lower right", "role": "Right low defender: rim protector on the weak side, the helper"}]

EVENTS = {"START_ALIGNMENT": 0.0, "FIRST_PASS_RELEASE": M["rel1"], "FIRST_PASS_CATCH": M["c1"], "HIGH_POST_FLASH_START": M["flash"],
          "HIGH_POST_CATCH": M["c2"], "HIGH_POST_THREAT": M["threat"], "DEFENDER_HELP_COMMIT": M["commit"], "BASELINE_CUT_START": M["cut"],
          "PASSING_LANE_OPEN": None, "HIGH_LOW_PASS_RELEASE": M["rel3"], "CUTTER_CATCH": M["c3"], "LAYUP_TAKEOFF": None,
          "SHOT_RELEASE": None, "BALL_THROUGH_RIM": M["make"], "PLAY_END": M["end"]}


def play():
    dur = r3(M["end"] + PRE)
    tr = {pid: [[et(t), *E(p)] + (["fly"] if i == 0 else []) for i, (t, p) in enumerate(pts)] for pid, pts in TR.items()}
    marks = {"start": 0.0, "end": dur, **{k: et(v) for k, v in M.items() if k not in ("start", "end")}}
    return {"id": PLAY_ID, "title": "E2A How to beat a 3-2 zone (high post + baseline cut)", "duration": dur, "concept": "zone-offense-32-high-post-cut",
            "kitSet": "iq", "source": "Original E2A 5v5 possession (owner brief 2026-11-30 11:03Z, Basketball IQ V5.0: How to beat a 3-2 zone).",
            "squareUp": True, "catchV2": 2, "handBallClear": True, "v33": "compile", "realism": 3, "v4": True, "motionTune": {"capLeg": 0.93},
            "zone": ZONE, "canonical": "tactical/zone32iq/E2A_ZONE_32_HIGH_POST_CUT.json", "players": PLAYERS, "tracks": tr, "ball": ball_events(),
            "marks": marks, "actions": actions(), "claims": [], "screens": [],
            "coords": {"system": "repo (engine)", "owner_to_engine": f"x = -owner x, y = owner y, t = owner t + {PRE}", "basket": [0, 1.575]},
            "v33extra": v33extra(), "notes": ["Generated by tactical/specs/_gen-zone32iq.py."]}


def sample_engine(play_path, owner_times):
    out = subprocess.run(["npx", "tsx", "scripts/sample-play-positions.mts", play_path, *[str(et(t)) for t in owner_times]],
                         cwd=T, capture_output=True, text=True, check=True).stdout
    raw = {float(k): v for k, v in json.loads(out).items()}
    return {t: raw[float(et(t))] for t in owner_times}


def kf_rows(keys, sampled):
    rows = []
    for k, t, what in keys:
        row = {"k": k, "t": t, "what": what, "players": {}}
        for pid in TR:
            ex, ey, vx, vy = sampled[t][pid]
            row["players"][pid] = {"pos": [r3(-ex), r3(ey)], "root_velocity": [r3(-vx), r3(vy)], "speed": r3(math.hypot(vx, vy))}
        rows.append(row)
    return rows


if __name__ == "__main__":
    os.makedirs(os.path.join(T, "tactical", "zone32iq"), exist_ok=True)
    path = os.path.join(T, "tactical", "plays", f"{PLAY_ID}.json")
    json.dump(play(), open(path, "w"), indent=1)
    can = {
        "schema": "e2a-tactical-play/1", "play_id": "E2A_ZONE_32_HIGH_POST_CUT", "episode": "How to beat a 3-2 zone: ATTACK THE MIDDLE. PUNISH THE ROTATION.",
        "status": "CANONICAL (owner brief 2026-11-30 11:03Z). Every render, replay and graphic is generated from this file.",
        "originality": "Original E2A 5v5 situation. Teaching concept only (high-post flash + baseline cut behind the low help vs a 3-2); no copied graphics, layout, captions, voice or edit.",
        "coordinates": {"system": "owner", "origin": "centre of the attacking baseline", "x": "negative = LEFT of the overhead (basket at the top)",
                        "y": "metres toward half court", "hoop": [0, 1.575, 3.05], "units": "player centres (metres), time in seconds",
                        "engine_mapping": "engine x = -owner x, engine y = owner y, engine t = owner t + engine_offset_s", "engine_offset_s": PRE,
                        "court": "FIBA half court 15 x 14 m, three-point line 6.75 m (corners 6.60 m), free-throw line y 5.80"},
        "zone": ZONE, "players": PLAYERS, "timeline_owner_s": M,
        "events_planned_owner_s": EVENTS,
        "events_note": "PASSING_LANE_OPEN, LAYUP_TAKEOFF and SHOT_RELEASE are MEASURED by tools/zone32iq_validate.py from the engine dump (see validation).",
        "keyframes": kf_rows(KEYS, sample_engine(path, [k[1] for k in KEYS])),
        "tracks_owner": {k: [[r3(t), [r3(p[0]), r3(p[1])]] for t, p in v] for k, v in TR.items()},
        "ball_events_engine_s": ball_events(), "defensive_causes": CAUSES,
        "teaching_line": "Flash your big to the high post. When the low defender steps up, cut behind him.",
        "honesty": "A teaching model of ONE situation under the coverage written above. A well-drilled 3-2 can drop X1 earlier, front the high post or bump "
                   "a wing down to the baseline; the high-low read is conditional on X5 stepping up, never automatic.",
    }
    json.dump(can, open(os.path.join(T, "tactical", "zone32iq", "E2A_ZONE_32_HIGH_POST_CUT.json"), "w"), indent=1)
    print("wrote", path, "tactical/zone32iq/E2A_ZONE_32_HIGH_POST_CUT.json")
