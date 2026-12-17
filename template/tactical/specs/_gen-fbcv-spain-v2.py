#!/usr/bin/env python3
"""FBCV x E2A Spain Pick & Roll Reel V2 (owner brief 2026-12-03 16:21Z "V2 professional animation, character realism").
Same tactical story as the V1 reel (tactical/plays/spain-{a-roll,b-pop}-fbcv.json, kept untouched): ball screen at the
top, X5 drops, O2 sets a BLIND back screen on X5, then the defence chooses:
  A (fbcv-v2-a-roll)  X2 stays attached to O2: nobody picks up the roller -> pass TO THE ROLL (chest pass, in the air),
                      catch on the move, two-step gather, right-hand layup off the right side of the rim
  B (fbcv-v2-b-pop)   X2 jumps the roller: O2 pops to the top of the arc (feet behind the line), turns and opens to the
                      passer BEFORE the ball is released, catches with both hands in front of the chest, 1-2 step into a
                      jump shot (Motion Engine V4 coupled jump shot), X5 recovers late and closes out after the release
What changes vs V1 (defect register: /mnt/project-files/fbcv-pilot/internal/v2/defect-register.md):
  * Motion: Realism V3.3 event compiler for every player ("v33": "compile": one ball owner, ballistic flights, anatomical
    contact solver, planted feet) + Motion Engine V4 (layup / burst / look primitives, coupled jump shot) + catchV2,
    squareUp, handBallClear, realism 3 (same flags as Hidden Layup V4, the last validated production).
  * Timed tracks (time, x, y) instead of speed legs: every run starts and ends with a deceleration, no constant-speed
    slides between coordinates, no >~6 m/s bursts; screeners arrive, slow down and are STATIONARY before contact.
  * A: O5 no longer waits at the rim for 0.5 s and finishes from a standstill (V1 held 0.25 s + 0.4 s arm-only finish);
       he catches still rolling at 3.05 s, gathers with two steps and releases at 3.50 s.
  * B: V1 ran O2 away from the passer until the catch (ball arrived behind his shoulder at 24.5 s of the reel); now he
       decelerates at the arc, turns to the ball (catchReady) 0.35 s before the catch, and the pass leaves later.
  * Defence reacts causally (after the trigger), never freezes: X1 is caught by the screen and trails, X5 turns to the
    roll and runs into the blind screen (contact), X2 stays (A) or jumps (B), corner defenders sink on the pass.
Coordinates: engine (basket at (0, 1.575), y toward half court, arc radius 6.75 m). Times in play seconds.
  python3 tactical/specs/_gen-fbcv-spain-v2.py   (writes tactical/plays/fbcv-v2-*.json)
"""
import json, math, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
r3 = lambda x: round(x, 3)
HOOP = (0.0, 1.575)

FLAGS = {"squareUp": True, "catchV2": 2, "handBallClear": True, "v33": "compile", "realism": 3, "v4": True,
         "motionTune": {"capLeg": 0.93}, "kitSet": "fbcv", "garment": "fbcv", "courtLook": {"paint": "rgba(0,56,130,0.88)"}}

PLAYERS = [{"id": "O1", "team": "O", "role": "Ball handler"},
           {"id": "O2", "team": "O", "role": "Blind back-screener (screens X5), then pops (B)"},
           {"id": "O3", "team": "O", "role": "Spacer, right corner"},
           {"id": "O4", "team": "O", "role": "Spacer, left corner"},
           {"id": "O5", "team": "O", "role": "Ball screener, rolls to the rim"},
           {"id": "X1", "team": "X", "role": "On the ball: caught by the screen, trails", "guards": "O1"},
           {"id": "X2", "team": "X", "role": "On O2: stays attached (A) / jumps the roller (B)", "guards": "O2"},
           {"id": "X3", "team": "X", "role": "Right corner", "guards": "O3"},
           {"id": "X4", "team": "X", "role": "Left corner", "guards": "O4"},
           {"id": "X5", "team": "X", "role": "On the roller: drops, then is held by the blind screen", "guards": "O5"}]

# ------------------------------------------------------------------------------------------------ shared part (0 - 1.9 s)
# (t, (x, y)); two equal consecutive points = a stop. Engine spline between points.
SH = {
    # O5 walks up, slows down and sets the ball screen on X1's left hip (stationary from 0.80 to 1.40)
    "O5": [(0.0, (-2.0, 6.4)), (0.30, (-1.80, 6.80)), (0.60, (-1.22, 7.55)), (0.78, (-0.92, 7.92)), (0.94, (-0.78, 8.06)),
           (1.40, (-0.78, 8.06))],
    # O1: alive with the dribble, small set-up step right (sells the other way), then uses the screen tight over the top
    "O1": [(0.0, (0.0, 9.0)), (0.35, (0.28, 9.10)), (0.72, (0.22, 9.12)), (1.02, (-0.55, 9.20)), (1.30, (-1.45, 8.98)),
           (1.62, (-2.30, 8.30)), (1.95, (-2.85, 7.30))],
    # X1: guards O1 (follows the set-up step), goes over the screen, makes contact with O5 (1.22) and trails
    "X1": [(0.0, (0.0, 8.15)), (0.38, (0.24, 8.22)), (0.80, (0.10, 8.30)), (1.10, (-0.32, 8.52)), (1.32, (-0.52, 8.70)),
           (1.62, (-1.25, 8.92)), (1.95, (-2.05, 8.45))],
    # X5: drop coverage under the screen, turns toward the roll after 1.40 and runs into the blind screen at ~1.82
    "X5": [(0.0, (-1.40, 5.60)), (0.55, (-1.48, 5.75)), (1.40, (-1.66, 6.08)), (1.62, (-1.50, 5.95)), (1.85, (-1.30, 5.80))],
    # O2: from the right block up the lane, decelerates and is STATIONARY behind X5 (blind side, 0.9 m) from 1.55
    "O2": [(0.0, (1.6, 2.6)), (0.20, (1.58, 2.66)), (0.62, (0.90, 3.50)), (1.05, (-0.30, 4.62)), (1.40, (-0.88, 5.20)),
           (1.55, (-0.98, 5.30))],
    # X2: follows O2 up the lane, stays on his top side (ball side)
    "X2": [(0.0, (2.0, 3.6)), (0.30, (1.95, 3.66)), (0.75, (1.20, 4.35)), (1.20, (0.15, 5.20)), (1.55, (-0.30, 5.62))],
    "O3": [(0.0, (6.6, 1.3)), (1.9, (6.6, 1.35))],
    "O4": [(0.0, (-6.6, 1.3)), (1.9, (-6.6, 1.35))],
    "X3": [(0.0, (5.6, 2.1)), (1.9, (5.45, 2.3))],
    "X4": [(0.0, (-5.6, 2.1)), (1.9, (-5.45, 2.3))],
}


def merge(shared, extra, cut=None):
    out = {}
    for k, v in shared.items():
        pts = [p for p in v if cut is None or p[0] <= cut.get(k, 99)]
        out[k] = pts + extra.get(k, [])
    return out


# ------------------------------------------------------------------------------------------------ A: roll
A_DUR = 5.6
A_M = {"start": 0.0, "ballscreen": 0.94, "contact1": 1.22, "roll": 1.40, "backscreen": 1.55, "contact2": 1.82,
       "pass": 2.55, "catch": 3.08, "gather": 3.08, "release": 3.50, "make": 3.92, "end": A_DUR}
A_X = {
    # O5 opens to the ball and rolls hard down the right side of the lane; catches still moving (3.05), two-step gather,
    # right-hand layup, lands and decelerates under the rim
    "O5": [(1.58, (-0.62, 7.86)), (1.80, (-0.25, 7.40)), (2.10, (0.30, 6.62)), (2.45, (0.72, 5.45)), (2.80, (0.80, 4.30)),
           (3.05, (0.74, 3.55)), (3.28, (0.62, 2.92)), (3.50, (0.50, 2.45)), (3.72, (0.48, 2.12)), (4.00, (0.62, 1.95)),
           (4.40, (0.78, 1.90)), (A_DUR, (0.80, 1.90))],
    # O1 turns the corner, decelerates (2 braking steps) and passes at 2.48 to the roll; stays alive after
    "O1": [(2.25, (-3.15, 6.55)), (2.48, (-3.27, 6.00)), (2.62, (-3.30, 5.84)), (2.90, (-3.30, 5.82)), (A_DUR, (-3.25, 5.90))],

    # X1 keeps trailing O1 (one step behind), stops when the ball goes
    "X1": [(2.30, (-2.85, 7.40)), (2.70, (-3.00, 6.75)), (3.00, (-3.02, 6.62)), (A_DUR, (-3.02, 6.62))],

    # X5 is held by O2's blind screen (contact 1.82-2.30), goes around the low side, recovers LATE behind the roller
    "X5": [(2.20, (-1.40, 5.95)), (2.60, (-1.58, 5.98)), (2.90, (-1.85, 5.70)), (3.15, (-1.88, 5.10)), (3.45, (-1.45, 4.38)),
           (3.80, (-0.95, 3.66)), (4.15, (-0.55, 3.10)), (A_DUR, (-0.55, 3.10))],

    # O2 holds the screen until 2.45 (X5 has run into it), then releases and steps out to the left elbow
    "O2": [(3.00, (-0.98, 5.30)), (3.35, (-1.30, 5.90)), (3.80, (-1.70, 6.50)), (A_DUR, (-1.72, 6.55))],

    # X2 STAYS attached to O2 (the read of A): nobody picks up the roller
    "X2": [(3.00, (-0.36, 5.66)), (3.30, (-0.66, 6.12)), (3.70, (-0.98, 6.68)), (4.05, (-1.07, 6.85)), (A_DUR, (-1.07, 6.85))],

    # corners: X3 sinks one step on the pass (too far to help), X4 stays
    "O3": [(A_DUR, (6.6, 1.35))], "O4": [(A_DUR, (-6.6, 1.35))],
    "X3": [(2.55, (5.45, 2.30)), (3.10, (4.80, 2.45)), (A_DUR, (4.75, 2.45))],
    "X4": [(2.55, (-5.45, 2.30)), (3.10, (-5.15, 2.40)), (A_DUR, (-5.15, 2.40))],
}

# ------------------------------------------------------------------------------------------------ B: pop
B_DUR = 6.1
B_M = {"start": 0.0, "ballscreen": 0.94, "contact1": 1.22, "roll": 1.40, "backscreen": 1.55, "contact2": 1.82,
       "jump": 1.95, "pop": 2.05, "set": 2.78, "pass": 2.85, "catch": 3.35, "release": 3.88, "make": 4.95, "end": B_DUR}
# O2's spot: top of the key, feet behind the arc (centre 7.15 m from the basket)
POP = (0.85, 8.55)   # right slot, 7.03 m from the basket (feet behind the 6.75 m arc)
B_X = {
    # O5 rolls, slows when X2 arrives in front of him (2.55) and seals, open to the ball
    "O5": [(1.58, (-0.62, 7.86)), (1.80, (-0.25, 7.40)), (2.10, (0.30, 6.62)), (2.45, (0.72, 5.45)), (2.80, (0.86, 4.98)), (3.10, (0.95, 4.95)),
           (B_DUR, (0.95, 4.95))],
    # X2 reads the roll at 1.95 (O5 already past O2), leaves O2 and jumps in front of the roller
    "X2": [(1.95, (-0.22, 5.66)), (2.30, (0.10, 5.25)), (2.70, (0.42, 4.55)), (3.10, (0.55, 4.35)), (B_DUR, (0.55, 4.32))],
    # O2 releases the screen at 2.05 (X2 gone), pops to the top: accelerates, decelerates in two steps, turns to the
    # passer before the release (2.85) and is set at 2.78
    "O2": [(2.05, (-0.98, 5.30)), (2.22, (-0.88, 5.52)), (2.42, (-0.55, 6.20)), (2.62, (-0.05, 7.15)), (2.78, (0.40, 7.90)),
           (2.92, (0.70, 8.35)), (3.08, POP), (B_DUR, POP)],
    # O1 turns the corner (same as A), keeps a live dribble a little longer, braking steps, passes at 2.85
    "O1": [(2.30, (-3.10, 6.62)), (2.60, (-3.18, 6.42)), (2.95, (-3.20, 6.38)), (B_DUR, (-3.15, 6.42))],
    "X1": [(2.30, (-2.72, 7.95)), (2.70, (-3.05, 7.58)), (3.00, (-3.25, 7.42)), (B_DUR, (-3.28, 7.40))],
    # X5 is held by the blind screen, recovers to the lane (his man is rolling); when O2 catches he turns and closes out
    # LATE (arrives 1.7 m away after the release)
    "X5": [(2.10, (-1.42, 5.80)), (2.45, (-1.55, 5.45)), (2.90, (-1.40, 5.05)), (3.35, (-1.15, 5.10)), (3.70, (-0.55, 6.10)),
           (4.05, (0.05, 7.05)), (4.35, (0.15, 7.25)), (B_DUR, (0.15, 7.25))],
    "O3": [(B_DUR, (6.6, 1.35))], "O4": [(B_DUR, (-6.6, 1.35))],
    "X3": [(2.90, (5.45, 2.30)), (3.40, (4.90, 2.50)), (B_DUR, (4.90, 2.50))],
    "X4": [(2.90, (-5.45, 2.30)), (3.40, (-5.05, 2.55)), (B_DUR, (-5.05, 2.55))],
}
CUT_B = {"X2": 1.55}  # X2's shared track ends at 1.55 (then the B branch)


def tracks(tr):
    out = {}
    for pid, pts in tr.items():
        pts = sorted(pts, key=lambda p: p[0])
        wps = []
        for i, (t, p) in enumerate(pts):
            if wps and abs(wps[-1][0] - t) < 1e-6:
                continue
            w = [r3(t), r3(p[0]), r3(p[1])]
            if i == 0:
                w.append("fly")
            wps.append(w)
        out[pid] = wps
    return out


FACE = lambda f, a, b: {"type": "face", "from": a, "to": b, "face": f}
ST = lambda f, a, b: {"type": "stance", "from": a, "to": b, "face": f}


def play_a():
    m = A_M
    acts = {
        "O1": [FACE("O5", 1.70, 2.70), FACE("ball", 2.75, A_DUR)],
        "O2": [FACE("ball", 0.0, 1.20), {"type": "screen", "from": 1.56, "to": 3.00, "face": "X5"}, FACE("ball", 3.05, A_DUR)],
        "O3": [FACE("ball", 0.0, A_DUR)], "O4": [FACE("ball", 0.0, A_DUR)],
        "O5": [FACE("ball", 0.0, 0.55), {"type": "screen", "from": 0.95, "to": 1.40, "face": "X1"},
               {"type": "roll", "from": 1.42, "to": 2.75, "face": "O1"}, {"type": "catchReady", "from": 2.60, "to": 3.10, "face": "O1"},
               {"type": "celebrate", "from": 4.45, "to": 5.2}],
        "X1": [ST("O1", 0.0, 1.10), {"type": "bump", "from": 1.18, "to": 1.42}, ST("O1", 1.50, A_DUR)],
        "X2": [ST("O2", 0.0, 3.55), FACE("ball", 3.60, A_DUR)],
        "X3": [ST("ball", 0.0, A_DUR)], "X4": [ST("ball", 0.0, A_DUR)],
        "X5": [ST("O1", 0.0, 1.40), ST("O5", 1.45, 1.78), {"type": "bump", "from": 1.80, "to": 2.20}, ST("O5", 2.25, 3.30),
               {"type": "contest", "from": 3.32, "to": 3.95, "face": "O5"}],
    }
    ball = [{"type": "hold", "player": "O1", "from": 0, "to": m["pass"], "dribble": True},
            {"type": "pass", "from": "O1", "to": "O5", "t0": m["pass"], "t1": m["catch"], "style": "chest", "lead": True, "eyes": 0.3},
            {"type": "hold", "player": "O5", "from": m["catch"], "to": m["release"], "pocket": True},
            {"type": "layup", "player": "O5", "t0": m["release"], "t1": m["make"], "make": True, "hand": 1}]
    extra = {
        "O1": [{"k": "look", "t": 0.30, "at": "X1", "b": 0.2}, {"k": "burst", "t": 0.74, "side": 1, "wide": 0.3},
               {"k": "look", "t": 1.70, "at": "O5", "b": 0.2}],
        "O5": [{"k": "look", "t": 0.5, "at": "X1", "b": 0.2}, {"k": "burst", "t": 1.44, "side": 0, "wide": 0.3},
               {"k": "look", "t": 2.2, "at": "O1", "b": 0.2}],
        "O2": [{"k": "look", "t": 0.9, "at": "X5", "b": 0.2}, {"k": "look", "t": 2.3, "at": "O1", "b": 0.2}],
        "X5": [{"k": "look", "t": 1.42, "at": "O5", "b": 0.15}, {"k": "look", "t": 2.6, "at": "O5", "b": 0.15}],
        "X2": [{"k": "look", "t": 1.6, "at": "O2", "b": 0.2}, {"k": "look", "t": 2.6, "at": "ball", "b": 0.2}],
    }
    return {"id": "fbcv-v2-a-roll", "title": "FBCV Spain PnR V2, read A: X2 stays with O2, pass to the roll, layup",
            "duration": A_DUR, **FLAGS, "players": PLAYERS, "tracks": tracks(merge(SH, A_X)), "ball": ball,
            "marks": m, "actions": acts, "v33extra": extra, "screens": [],
            "claims": [{"type": "near", "a": "O2", "b": "X5", "at": "contact2", "max": 0.75, "says": "the blind screen hits X5"},
                       {"type": "far", "a": "X5", "b": "O5", "at": "catch", "min": 1.8, "says": "nobody picks up the roller"},
                       {"type": "far", "a": "X5", "b": "O2", "at": "release", "min": 0.5, "says": "no body overlap after the screen"},
                       {"type": "near_rim", "player": "O5", "at": "release", "max": 1.0, "says": "finish at the rim"},
                       {"type": "open", "player": "O5", "at": "release", "min": 1.0, "says": "easy two at the rim"},
                       {"type": "order", "marks": ["ballscreen", "roll", "backscreen", "pass", "catch", "release", "make"], "says": "order"}],
            "notes": ["Generated by tactical/specs/_gen-fbcv-spain-v2.py (FBCV V2 brief 2026-12-03)."]}


def play_b():
    m = B_M
    acts = {
        "O1": [FACE("O2", 1.70, 3.00), FACE("ball", 3.05, B_DUR)],
        "O2": [FACE("ball", 0.0, 1.20), {"type": "screen", "from": 1.56, "to": 2.05, "face": "X5"},
               {"type": "catchReady", "from": 2.92, "to": 3.40, "face": "O1"}, {"type": "celebrate", "from": 5.15, "to": 5.9}],
        "O3": [FACE("ball", 0.0, B_DUR)], "O4": [FACE("ball", 0.0, B_DUR)],
        "O5": [FACE("ball", 0.0, 0.55), {"type": "screen", "from": 0.95, "to": 1.40, "face": "X1"},
               {"type": "roll", "from": 1.42, "to": 2.75, "face": "O1"}, {"type": "seal", "from": 2.80, "to": 3.80, "face": "X2"},
               FACE("ball", 3.85, B_DUR)],
        "X1": [ST("O1", 0.0, 1.10), {"type": "bump", "from": 1.18, "to": 1.42}, ST("O1", 1.50, B_DUR)],
        "X2": [ST("O2", 0.0, 1.90), ST("O5", 1.98, B_DUR)],
        "X3": [ST("ball", 0.0, B_DUR)], "X4": [ST("ball", 0.0, B_DUR)],
        "X5": [ST("O1", 0.0, 1.40), ST("O5", 1.45, 1.78), {"type": "bump", "from": 1.80, "to": 2.20}, ST("O5", 2.25, 3.35),
               {"type": "closeout", "from": 3.40, "to": 4.10, "face": "O2"}, {"type": "contest", "from": 4.10, "to": 4.60, "face": "O2"}],
    }
    ball = [{"type": "hold", "player": "O1", "from": 0, "to": m["pass"], "dribble": True},
            {"type": "pass", "from": "O1", "to": "O2", "t0": m["pass"], "t1": m["catch"], "style": "chest", "eyes": 0.3},
            {"type": "hold", "player": "O2", "from": m["catch"], "to": m["release"], "pocket": True},
            {"type": "shot", "player": "O2", "t0": m["release"], "t1": m["make"], "make": True}]
    extra = {
        "O1": [{"k": "look", "t": 0.30, "at": "X1", "b": 0.2}, {"k": "burst", "t": 0.74, "side": 1, "wide": 0.3},
               {"k": "look", "t": 1.70, "at": "O5", "b": 0.2}, {"k": "look", "t": 2.35, "at": "O2", "b": 0.2}],
        "O5": [{"k": "look", "t": 0.5, "at": "X1", "b": 0.2}, {"k": "burst", "t": 1.44, "side": 0, "wide": 0.3},
               {"k": "look", "t": 2.2, "at": "O1", "b": 0.2}],
        "O2": [{"k": "look", "t": 0.9, "at": "X5", "b": 0.2}, {"k": "burst", "t": 2.06, "side": 0, "wide": 0.25},
               {"k": "look", "t": 2.62, "at": "O1", "b": 0.18}],
        "X2": [{"k": "look", "t": 1.6, "at": "O2", "b": 0.2}, {"k": "look", "t": 1.92, "at": "O5", "b": 0.15}],
        "X5": [{"k": "look", "t": 1.42, "at": "O5", "b": 0.15}, {"k": "look", "t": 3.30, "at": "O2", "b": 0.15}],
    }
    return {"id": "fbcv-v2-b-pop", "title": "FBCV Spain PnR V2, read B: X2 jumps the roller, O2 pops, catch and shoot three",
            "duration": B_DUR, **FLAGS, "players": PLAYERS, "tracks": tracks(merge(SH, B_X, CUT_B)), "ball": ball,
            "marks": m, "actions": acts, "v33extra": extra, "screens": [],
            "claims": [{"type": "near", "a": "X2", "b": "O5", "at": "pass", "max": 1.4, "says": "X2 jumps the roller"},
                       {"type": "far", "a": "X2", "b": "O2", "at": "catch", "min": 3.5, "says": "the screener is left alone"},
                       {"type": "open", "player": "O2", "at": "release", "min": 1.6, "says": "open three"},
                       {"type": "behind_arc", "player": "O2", "at": "catch", "says": "feet behind the line"},
                       {"type": "order", "marks": ["ballscreen", "roll", "backscreen", "jump", "pop", "pass", "catch", "release", "make"], "says": "order"}],
            "notes": ["Generated by tactical/specs/_gen-fbcv-spain-v2.py (FBCV V2 brief 2026-12-03)."]}


def play_jersey_lab():
    """isolated garment test (brief sec. 29 test J): one attacker and one defender, no tactics: stance, run, pass,
    catch, jump shot; the defender slides with arms out and contests with both arms up"""
    pl = [{"id": "O1", "team": "O", "role": "garment test"}, {"id": "O2", "team": "O", "role": "passer (off camera)"},
          {"id": "X1", "team": "X", "role": "garment test (defence)", "guards": "O1"}]
    tr = {"O1": [(0.0, (0.0, 7.6)), (0.6, (0.0, 7.6)), (1.0, (0.9, 7.9)), (1.5, (1.8, 8.0)), (1.8, (1.95, 8.0)), (4.6, (1.95, 8.0))],
          "O2": [(0.0, (-3.5, 9.5)), (4.6, (-3.5, 9.5))],
          "X1": [(0.0, (0.0, 6.7)), (0.8, (0.0, 6.7)), (1.3, (0.9, 6.95)), (1.9, (1.75, 7.05)), (2.6, (1.85, 7.1)), (4.6, (1.85, 7.1))]}
    ball = [{"type": "hold", "player": "O2", "from": 0, "to": 1.75, "pocket": True},
            {"type": "pass", "from": "O2", "to": "O1", "t0": 1.75, "t1": 2.3, "style": "chest", "eyes": 0.3},
            {"type": "hold", "player": "O1", "from": 2.3, "to": 2.85, "pocket": True},
            {"type": "shot", "player": "O1", "t0": 2.85, "t1": 3.9, "make": True}]
    acts = {"O1": [FACE("O2", 1.6, 2.4)], "O2": [FACE("O1", 0, 4.6)],
            "X1": [ST("O1", 0.0, 2.5), {"type": "contest", "from": 2.6, "to": 3.3, "face": "O1"}, ST("O1", 3.4, 4.6)]}
    return {"id": "fbcv-v2-lab-jersey", "title": "FBCV V2 garment test J (stance, run, catch, jump shot, contest)",
            "duration": 4.6, **FLAGS, "players": pl, "tracks": tracks(tr), "ball": ball,
            "marks": {"start": 0, "run": 0.6, "pass": 1.75, "catch": 2.3, "release": 2.85, "make": 3.9, "end": 4.6},
            "actions": acts, "screens": [], "claims": [], "notes": ["garment / pose test, not a tactical play"]}


if __name__ == "__main__":
    for p in (play_a(), play_b(), play_jersey_lab()):
        path = os.path.join(T, "tactical", "plays", f"{p['id']}.json")
        json.dump(p, open(path, "w"), indent=1, ensure_ascii=False)
        print("wrote", path)
