#!/usr/bin/env python3
"""E2A Learn the European Way, Unit 05, L13.04 REJECTING THE SCREEN (owner brief 2026-12-05). Original E2A plays built
from standard FIBA/European half-court ball-screen concepts (generic coaching knowledge, no copied diagram).

Engine coordinates (metres, basket (0, 1.575), y from the baseline). Owner/brief "right" = engine x < 0 (the attack faces
-y, so its right hand is -x). Same engine flags as the FBCV V4 Spain PnR reference (v33 compile, realism 3, Motion V4,
catchV2 2, handBallClear, capLeg 0.93, v33look 2) but E2A kits (default KITS) and continuous straps (garment 'straps').

Shared set-up (identical in every play up to its own decision time):
  O1 right slot with the ball, dribbling LEFT hand; O5 starts on the right block and comes up to set a ball screen on
  X1's middle hip (the screen invites O1 to the middle); O2 left wing, O4 left corner, O3 right corner.
  Defence: X1 on the ball, X5 on the screener, X2/X4 in weak-side help positions, X3 one pass away in the right corner.

Plays (one file each, written to tactical/plays/):
  l1304-r1  reject vs an early overplay: X1 jumps to the screen side (hips to the middle), O1 sells with eyes + two
            dribbles toward the screen, crossover LEFT->RIGHT with a left-foot plant, explodes into the right lane, shoulder
            past X1 (who turns and chases). X5 was up to show middle, so O5 ROLLS into the open middle/left lane (never
            into O1's lane). Help stays home (X3 stays on the strong corner, X4 stays with O4): right-hand layup.
  l1304-r2  same until 2.85 s; the low man X4 leaves O4 to stop the drive: O1 jump-stops and skips overhead to O4 in
            the left corner (lane checked), X4 closes out late, O4 catch-and-shoot three.
  l1304-r3  screener spacing: X5 sits in DROP (paint behind him occupied), so after the reject O5 relocates to the top
            (out of O1's lane), X5 steps up to stop the ball, O1 kicks back to O5 at the top.
  l1304-r4  don't reject: X1 stays balanced (no overplay), X3 sinks to protect the right lane, X5 drops. O1 reads it and
            uses the screen to the middle, X1 fights over and trails, pull-up jumper against the drop.

  python3 tactical/specs/_gen-l1304-reject.py
"""
import copy, json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
PLAYS = os.path.join(HERE, '..', 'plays')
G = 9.81
RIM = (0.0, 1.575)
AIR_UP = math.sqrt(2 * 0.42 / G)


def catmull(keys, dt=0.1):
    """dense waypoints from time keys [(t, x, y)] (centripetal-ish Catmull-Rom in time), sampled every dt; the engine's
    cubic spline through dense samples reproduces the designed speed profile (no rest at intermediate keys)"""
    out = []
    for i in range(len(keys) - 1):
        t0, x0, y0 = keys[i]
        t1, x1, y1 = keys[i + 1]
        pm = keys[i - 1] if i > 0 else keys[i]
        pn = keys[i + 2] if i + 2 < len(keys) else keys[i + 1]
        # tangents (m/s) from neighbours, zero at the ends (rest)
        def tan(a, b, c, end):
            if end:
                return (0.0, 0.0)
            return ((c[1] - a[1]) / max(1e-6, c[0] - a[0]), (c[2] - a[2]) / max(1e-6, c[0] - a[0]))
        m0 = tan(pm, keys[i], keys[i + 1], i == 0)
        m1 = tan(keys[i], keys[i + 1], pn, i + 2 >= len(keys))
        h = t1 - t0
        n = max(1, round(h / dt))
        for k in range(n):
            u = k / n
            h00, h10, h01, h11 = 2*u**3 - 3*u**2 + 1, u**3 - 2*u**2 + u, -2*u**3 + 3*u**2, u**3 - u**2
            x = h00 * x0 + h10 * h * m0[0] + h01 * x1 + h11 * h * m1[0]
            y = h00 * y0 + h10 * h * m0[1] + h01 * y1 + h11 * h * m1[1]
            out.append([round(t0 + u * h, 3), round(x, 3), round(y, 3)])
    out.append([keys[-1][0], keys[-1][1], keys[-1][2]])
    return out


def track(segments, dur):
    """segments: list of key lists; each key list is one continuous run (rest at both ends). Between runs the player
    stands. Returns waypoints [t, x, y] with standing pairs."""
    wp = []
    for keys in segments:
        if len(keys) == 1:
            t, x, y = keys[0]
            if not wp or wp[-1][0] < t:
                wp.append([t, x, y])
            continue
        run = catmull(keys)
        if wp and abs(wp[-1][0] - run[0][0]) < 1e-6:
            run = run[1:]
        wp += run
    if wp[0][0] > 0:
        wp.insert(0, [0.0, wp[0][1], wp[0][2]])
    if wp[-1][0] < dur:
        wp.append([dur, wp[-1][1], wp[-1][2]])
    wp[0] = [wp[0][0], wp[0][1], wp[0][2]]
    return wp


def still(p, dur):
    return [[0.0, p[0], p[1]], [dur, p[0], p[1]]]


ENGINE = {"squareUp": True, "catchV2": 2, "handBallClear": True, "v33": "compile", "realism": 3, "v4": True,
          "motionTune": {"capLeg": 0.93}, "garment": "straps", "v33look": 2, "v33shotRecover": "relaxed"}

PLAYERS = [
    {"id": "O1", "team": "O", "role": "Ball handler, right slot"},
    {"id": "O2", "team": "O", "role": "Left wing spacer"},
    {"id": "O3", "team": "O", "role": "Right corner spacer"},
    {"id": "O4", "team": "O", "role": "Left corner spacer"},
    {"id": "O5", "team": "O", "role": "Ball screener (comes up from the right block)"},
    {"id": "X1", "team": "X", "role": "On the ball", "guards": "O1"},
    {"id": "X2", "team": "X", "role": "Weak-side wing, in help", "guards": "O2"},
    {"id": "X3", "team": "X", "role": "Strong-side corner, one pass away", "guards": "O3"},
    {"id": "X4", "team": "X", "role": "Low man, weak-side help", "guards": "O4"},
    {"id": "X5", "team": "X", "role": "On the screener", "guards": "O5"},
]

# ---------------------------------------------------------------- shared set-up
S = {"O1": (-3.0, 9.0), "X1": (-2.62, 8.1), "O5": (-2.75, 3.3), "X5": (-2.0, 3.05),
     "O2": (5.2, 6.7), "X2": (3.0, 5.7), "O3": (-6.65, 1.3), "X3": (-5.7, 2.05), "O4": (6.65, 1.3), "X4": (3.15, 2.45)}
SCREEN = (-1.85, 8.55)       # O5's screen spot: on X1's middle hip, the screen invites O1 to the middle
T_SCREEN = 1.95              # O5 set (feet stopped) -> legal screen until he leaves
T_SELL = 1.30                # O1 starts selling (eyes, two dribbles toward the screen)
T_CROSS = 2.18               # crossover bounce (= left-foot plant)
T_OVER = 1.55                # X1 starts jumping to the screen side (reacts to the sell 0.25 s earlier)
T_REACT = T_CROSS + 0.2      # X1 reacts to the crossover (never before it)


def base(dur, pid, title):
    return {"id": pid, "title": title, "duration": dur, **copy.deepcopy(ENGINE), "players": copy.deepcopy(PLAYERS),
            "tracks": {}, "ball": [], "marks": {}, "actions": {}, "v33extra": {}, "screens": [], "claims": [],
            "source": "original E2A play (standard FIBA/European ball-screen concept, generic coaching knowledge)"}


def o5_up():
    # from the right block up to the screen spot: one continuous run that settles before T_SCREEN
    return [(0.45, *S["O5"]), (1.15, -2.55, 5.9), (T_SCREEN - 0.05, *SCREEN)]


def x5_with(show=True):
    # X5 follows the screener up. show: up to the level of the screen on the middle side (stops the middle drive);
    # drop: stays deep in the paint (protects the rim, the paint behind him is occupied)
    if show:
        return [(0.55, *S["X5"]), (1.3, -2.05, 5.6), (T_SCREEN + 0.05, -1.25, 7.55)]
    return [(0.55, *S["X5"]), (1.4, -1.85, 5.2), (T_SCREEN + 0.1, -1.35, 5.9)]


def o1_reject_to(t_end_keys):
    """O1: live dribble at the slot, the sell (two dribbles toward the screen), plant + crossover, explosion right"""
    sell = [(T_SELL, *S["O1"]), (1.75, -2.82, 8.93), (T_CROSS, -2.6, 8.83)]
    # one continuous run from the sell through the plant into the burst: the speed dips to ~0.9 m/s at the plant and
    # re-accelerates at ~6 m/s^2 (keys spaced for it); the first burst step crosses X1's right hip, which is open
    burst = [(T_CROSS, -2.6, 8.83), (2.42, -2.98, 8.42), (2.72, -3.48, 7.62), (3.08, -3.55, 6.25)] + t_end_keys
    return [sell[:-1] + burst]


def x1_overplay():
    # X1 jumps to the screen side early: a 0.45 m shuffle to his left (middle), hips opened toward the screen
    return [[(0.0, *S["X1"])], [(T_OVER, *S["X1"]), (1.95, -2.3, 8.12)]]


def x1_chase(keys):
    # reaction 0.2 s after the crossover: drop step, turn and run, a shoulder behind
    return [(T_REACT, -2.3, 8.12), (2.7, -2.55, 7.85)] + keys


def common_actions(p, roll=True):
    A = p["actions"]
    A["O1"] = [{"type": "face", "from": 0.0, "to": T_SELL, "face": "X1"}]
    A["O5"] = [{"type": "face", "from": 0.0, "to": 0.45, "face": "ball"},
               {"type": "screen", "from": T_SCREEN, "to": 2.62, "face": "X1"}]
    A["O2"] = [{"type": "face", "from": 0.0, "to": p["duration"], "face": "ball"}]
    A["O3"] = [{"type": "face", "from": 0.0, "to": p["duration"], "face": "ball"}]
    A["O4"] = [{"type": "face", "from": 0.0, "to": p["duration"], "face": "ball"}]
    A["X2"] = [{"type": "stance", "from": 0.0, "to": p["duration"], "face": "ball"}]
    A["X3"] = [{"type": "stance", "from": 0.0, "to": p["duration"], "face": "O3"}]
    p["v33extra"]["O1"] = [{"k": "look", "t": 0.3, "at": "X1", "b": 0.2}, {"k": "look", "t": 1.05, "at": "O5", "b": 0.25},
                           {"k": "look", "t": T_CROSS - 0.12, "at": "path", "b": 0.12},
                           {"k": "plant", "t": T_CROSS, "side": 0, "cut": -1.15, "wide": 0.32}]
    p["v33extra"]["O5"] = [{"k": "look", "t": 0.5, "at": "X1", "b": 0.2}]
    p["v33extra"]["X1"] = [{"k": "look", "t": 1.45, "at": "O5", "b": 0.18}, {"k": "look", "t": T_REACT - 0.05, "at": "O1", "b": 0.12}]


def layup_finish(p, tk_key, after):
    """running right-hand layup off the right side: take-off at tk_key (left foot), release, make, landing keys"""
    TK = tk_key[0]
    REL = round(TK + AIR_UP - 0.035, 3)
    MAKE = round(REL + 0.40, 3)
    return TK, REL, MAKE


# ---------------------------------------------------------------- R1: reject, roll, help stays home, layup
def r1():
    dur = 6.6
    p = base(dur, "l1304-r1", "L13.04 R1: reject the screen vs an early overplay, screener rolls, help stays home, layup")
    TK = 3.95
    end = [(3.42, -2.82, 4.6), (TK, -1.68, 3.18), (round(TK + AIR_UP, 3), -0.95, 2.45), (round(TK + 2 * AIR_UP, 3), -0.5, 2.05),
           (round(TK + 2 * AIR_UP + 0.35, 3), -0.62, 1.78), (round(TK + 2 * AIR_UP + 0.8, 3), -0.95, 1.5)]
    p["tracks"]["O1"] = track([[(0.0, *S["O1"])]] + o1_reject_to(end), dur)
    REL = round(TK + AIR_UP - 0.035, 3)
    MAKE = round(REL + 0.40, 3)
    GATHER = round(TK - 0.5, 3)
    p["ball"] = [{"type": "hold", "player": "O1", "from": 0, "to": GATHER, "dribble": True, "hand": -1, "cross": [T_CROSS]},
                 {"type": "hold", "player": "O1", "from": GATHER, "to": REL},
                 {"type": "layup", "player": "O1", "t0": REL, "t1": MAKE, "make": True, "hand": 1, "H": 0.42, "glass": [-0.27, 3.42]}]
    p["tracks"]["X1"] = track(x1_overplay() + [x1_chase([(3.1, -2.8, 6.95), (3.5, -2.6, 5.6), (3.95, -1.95, 4.3), (4.4, -1.5, 3.6)])], dur)
    # O5 rolls into the open middle/left lane (X5 was up on the middle side): away from O1's lane
    p["tracks"]["O5"] = track([o5_up(), [(2.62, *SCREEN), (3.15, -1.3, 7.75), (3.7, 0.1, 5.75), (4.4, 0.85, 4.3)]], dur)
    p["tracks"]["X5"] = track([x5_with(True), [(2.45, -1.25, 7.55), (2.9, -0.85, 6.7), (3.6, -0.1, 5.1), (4.35, 0.25, 3.75)]], dur)
    for k in ("O2", "O3", "O4", "X2", "X3", "X4"):
        p["tracks"][k] = still(S[k], dur)
    common_actions(p)
    A = p["actions"]
    A["O1"] += [{"type": "face", "from": T_SELL, "to": T_CROSS, "face": "O5"}, {"type": "face", "from": T_CROSS + 0.05, "to": dur, "face": "rim"},
                {"type": "celebrate", "from": round(MAKE + 0.35, 3), "to": round(MAKE + 1.1, 3)}]
    A["O5"] += [{"type": "roll", "from": 2.64, "to": 4.3, "face": "O1"}, {"type": "face", "from": 4.32, "to": dur, "face": "ball"}]
    A["X1"] = [{"type": "stance", "from": 0.0, "to": 1.958, "face": "O1"}, {"type": "stance", "from": 1.958, "to": T_REACT, "face": 1.17},
               {"type": "contest", "from": round(REL - 0.3, 3), "to": round(MAKE, 3), "face": "O1"}]
    A["X5"] = [{"type": "stance", "from": 0.0, "to": 1.0, "face": "O5"}, {"type": "stance", "from": T_SCREEN, "to": 2.45, "face": "O1"},
               {"type": "stance", "from": 2.95, "to": dur, "face": "O5"}]
    A["X4"] = [{"type": "stance", "from": 0.0, "to": dur, "face": "ball"}]
    p["marks"] = {"start": 0.0, "up": 0.45, "sell": T_SELL, "over": T_OVER, "screen": T_SCREEN, "cross": T_CROSS, "react": T_REACT,
                  "beat": 2.72, "gather": GATHER, "takeoff": TK, "release": REL, "make": MAKE, "end": dur}
    p["claims"] = [
        {"type": "near", "a": "O5", "b": "X1", "at": "screen", "max": 1.1, "says": "O5 sets the screen on X1's middle hip."},
        {"type": "order", "marks": ["sell", "over", "cross", "react", "beat"], "says": "sell -> X1 overplays -> crossover -> X1 reacts -> beaten"},
        {"type": "far", "a": "X5", "b": "O1", "at": "beat", "min": 2.0, "says": "X5 is up on the middle side, far from the reject lane."},
        {"type": "far", "a": "O5", "b": "O1", "at": "gather", "min": 3.0, "says": "The roller stays out of the driving lane."},
        {"type": "near_rim", "player": "O1", "at": "takeoff", "max": 2.4, "says": "O1 reaches the rim."}]
    return p


# ---------------------------------------------------------------- R2: help commits -> skip to the corner
def r2(p1):
    p = copy.deepcopy(p1)
    dur = 7.2
    p["id"], p["duration"] = "l1304-r2", dur
    p["title"] = "L13.04 R2: reject the screen, the low man helps, skip to the open corner"
    T_HELP = 2.85   # X4 leaves O4 once O1 has turned the corner (beat 2.72 + reaction)
    STOP = 3.62
    PASS, CATCH = 3.78, 4.62
    SHOT = round(CATCH + 0.62, 3)
    stop_keys = [(3.32, -3.3, 5.35), (STOP, -3.12, 4.95)]
    p["tracks"]["O1"] = track([[(0.0, *S["O1"])]] + o1_reject_to(stop_keys), dur)
    p["tracks"]["X1"] = track(x1_overplay() + [x1_chase([(3.1, -2.8, 6.95), (3.55, -2.65, 6.2), (3.9, -2.55, 6.0)])], dur)
    # X4: the low man rotates to stop the drive (in front of the rim, on the driver's line), then closes out late
    p["tracks"]["X4"] = track([[(T_HELP, *S["X4"]), (3.55, 1.25, 2.8), (3.85, 0.1, 3.0), (4.12, -0.35, 3.1)],
                               [(4.2, -0.35, 3.1), (5.0, 2.6, 2.35), (5.75, 5.2, 1.85)]], dur)
    p["tracks"]["O5"] = track([o5_up(), [(2.62, *SCREEN), (3.15, -1.3, 7.75), (3.7, 0.1, 5.75), (4.4, 0.75, 4.6)]], dur)
    p["tracks"]["X5"] = track([x5_with(True), [(2.45, -1.25, 7.55), (2.9, -0.85, 6.7), (3.6, -0.1, 5.1), (4.35, 0.15, 3.95)]], dur)
    for k in ("O2", "O3", "O4", "X2", "X3"):
        p["tracks"][k] = still(S[k], dur)
    GATHER = round(STOP - 0.32, 3)
    p["ball"] = [{"type": "hold", "player": "O1", "from": 0, "to": GATHER, "dribble": True, "hand": -1, "cross": [T_CROSS]},
                 {"type": "hold", "player": "O1", "from": GATHER, "to": PASS},
                 {"type": "pass", "from": "O1", "to": "O4", "t0": PASS, "t1": CATCH, "style": "overhead", "arc": 2.9, "eyes": 0.35},
                 {"type": "hold", "player": "O4", "from": CATCH, "to": SHOT},
                 {"type": "shot", "player": "O4", "t0": SHOT, "t1": round(SHOT + 1.0, 3), "make": True}]
    A = p["actions"]
    A["O1"] = [a for a in A["O1"] if a["type"] != "celebrate" and not (a["type"] == "face" and a["face"] == "rim")] + [
        {"type": "face", "from": T_CROSS + 0.05, "to": 3.2, "face": "rim"}, {"type": "face", "from": 3.22, "to": dur, "face": "ball"}]
    A["O4"] = [{"type": "face", "from": 0.0, "to": 3.6, "face": "ball"}, {"type": "catchReady", "from": 3.7, "to": CATCH + 0.02, "face": "O1"},
               {"type": "face", "from": CATCH + 0.03, "to": dur, "face": "rim"}]
    A["X1"] = [x for x in A["X1"] if x["type"] != "contest"]
    A["X4"] = [{"type": "stance", "from": 0.0, "to": T_HELP, "face": "ball"}, {"type": "help", "from": 3.3, "to": 4.0, "face": "O1"},
               {"type": "contest", "from": round(SHOT - 0.35, 3), "to": round(SHOT + 0.3, 3), "face": "O4"}]
    p["v33extra"]["O1"] = p["v33extra"]["O1"] + [{"k": "look", "t": 3.05, "at": "X4", "b": 0.15}, {"k": "look", "t": 3.45, "at": "O4", "b": 0.15}]
    p["marks"] = {**{k: v for k, v in p1["marks"].items() if k in ("start", "up", "sell", "over", "screen", "cross", "react", "beat")},
                  "help": T_HELP, "stop": STOP, "pass": PASS, "catch": CATCH, "shot": SHOT, "make": round(SHOT + 1.0, 3), "end": dur}
    p["claims"] = [
        {"type": "near", "a": "O5", "b": "X1", "at": "screen", "max": 1.1, "says": "O5 sets the screen on X1's middle hip."},
        {"type": "order", "marks": ["cross", "react", "beat", "help", "pass", "catch"], "says": "reject -> beat X1 -> help commits -> pass"},
        {"type": "far", "a": "X4", "b": "O4", "at": "pass", "min": 4.5, "says": "The low man has left O4 to stop the drive."},
        {"type": "far", "a": "X4", "b": "O4", "at": "catch", "min": 2.5, "says": "O4 catches open."}]
    return p


# ---------------------------------------------------------------- R3: X5 in drop, screener relocates to the top
def r3(p1):
    p = copy.deepcopy(p1)
    dur = 6.0
    p["id"], p["duration"] = "l1304-r3", dur
    p["title"] = "L13.04 R3: reject vs a drop big, the screener relocates to the top (spacing outlet)"
    STOP = 3.82
    PASS, CATCH = 3.98, 4.62
    keys = [(3.36, -3.0, 5.0), (STOP, -2.62, 4.32)]
    p["tracks"]["O1"] = track([[(0.0, *S["O1"])]] + o1_reject_to(keys), dur)
    p["tracks"]["X1"] = track(x1_overplay() + [x1_chase([(3.1, -2.8, 6.95), (3.6, -2.85, 5.85), (3.9, -2.8, 5.55)])], dur)
    # X5 in drop: deep in the paint, then steps up to stop the ball
    p["tracks"]["X5"] = track([x5_with(False), [(2.5, -1.35, 5.9), (3.25, -1.7, 4.5), (3.85, -1.9, 3.6)]], dur)
    # O5: relocates up and away to the top of the key (out of O1's lane), the outlet behind the play
    p["tracks"]["O5"] = track([o5_up(), [(2.62, *SCREEN), (3.05, -1.25, 8.75), (3.65, 0.2, 8.9)]], dur)
    for k in ("O2", "O3", "O4", "X2", "X3", "X4"):
        p["tracks"][k] = still(S[k], dur)
    GATHER = round(STOP - 0.32, 3)
    p["ball"] = [{"type": "hold", "player": "O1", "from": 0, "to": GATHER, "dribble": True, "hand": -1, "cross": [T_CROSS]},
                 {"type": "hold", "player": "O1", "from": GATHER, "to": PASS},
                 {"type": "pass", "from": "O1", "to": "O5", "t0": PASS, "t1": CATCH, "style": "chest", "eyes": 0.35},
                 {"type": "hold", "player": "O5", "from": CATCH, "to": dur}]
    A = p["actions"]
    A["O1"] = [a for a in A["O1"] if a["type"] != "celebrate" and not (a["type"] == "face" and a["face"] == "rim")] + [
        {"type": "face", "from": T_CROSS + 0.05, "to": 3.1, "face": "rim"}, {"type": "face", "from": 3.12, "to": dur, "face": "ball"}]
    A["O5"] = [a for a in A["O5"] if a["type"] in ("face", "screen") and a["from"] < 2.7] + [
        {"type": "catchReady", "from": 3.7, "to": CATCH + 0.02, "face": "O1"}, {"type": "face", "from": CATCH + 0.03, "to": dur, "face": "rim"}]
    A["X1"] = [x for x in A["X1"] if x["type"] != "contest"]
    A["X5"] = [{"type": "stance", "from": 0.0, "to": 1.0, "face": "O5"}, {"type": "stance", "from": T_SCREEN, "to": dur, "face": "O1"}]
    p["v33extra"]["O1"] = p["v33extra"]["O1"] + [{"k": "look", "t": 3.2, "at": "O5", "b": 0.15}]
    p["marks"] = {**{k: v for k, v in p1["marks"].items() if k in ("start", "up", "sell", "over", "screen", "cross", "react", "beat")},
                  "relocate": 2.62, "stop": STOP, "pass": PASS, "catch": CATCH, "end": dur}
    p["claims"] = [
        {"type": "far", "a": "O5", "b": "O1", "at": "stop", "min": 3.0, "says": "The screener relocates out of the driving lane."},
        {"type": "near", "a": "X5", "b": "O1", "at": "stop", "max": 1.6, "says": "X5 steps up to stop the ball."},
        {"type": "far", "a": "X5", "b": "O5", "at": "catch", "min": 3.0, "says": "O5 is open at the top."}]
    return p


# ---------------------------------------------------------------- R4: balanced defender -> use the screen
def r4():
    dur = 6.0
    p = base(dur, "l1304-r4", "L13.04 R4: the defender stays balanced and the right lane is protected: use the screen, pull-up vs drop")
    # O1: the same sell, but the read says no: he keeps going middle off the screen (no crossover)
    T_USE = 2.15
    keys = [(T_SELL, *S["O1"]), (1.75, -2.82, 8.93), (T_USE, -2.55, 8.95), (2.5, -1.75, 9.05), (2.85, -0.85, 8.5),
            (3.2, -0.25, 7.6), (3.58, 0.0, 7.05)]
    p["tracks"]["O1"] = track([[(0.0, *S["O1"])], keys], dur)
    # X1 balanced: square stance, a small slide with the sell only, then fights over the top of the screen and trails
    p["tracks"]["X1"] = track([[(0.0, *S["X1"])], [(1.6, *S["X1"]), (2.1, -2.52, 8.16)],
                               [(2.3, -2.52, 8.16), (2.85, -2.4, 9.15), (3.15, -1.5, 9.25), (3.6, -0.75, 8.5), (4.0, -0.45, 7.9)]], dur)
    p["tracks"]["O5"] = track([o5_up(), [(2.75, *SCREEN), (3.3, -1.75, 7.6), (3.9, -1.3, 6.2)]], dur)
    p["tracks"]["X5"] = track([x5_with(False), [(2.55, -1.35, 5.9), (3.15, -0.7, 5.75), (3.5, -0.5, 5.9)]], dur)
    # X3 sinks from the corner to protect the right lane (the reject side is closed)
    p["tracks"]["X3"] = track([[(0.0, *S["X3"]), (0.9, -4.7, 3.4)]], dur)
    for k in ("O2", "O3", "O4", "X2", "X4"):
        p["tracks"][k] = still(S[k], dur)
    STOPT = 3.5
    SHOT = 3.86
    p["ball"] = [{"type": "hold", "player": "O1", "from": 0, "to": round(STOPT - 0.3, 3), "dribble": True, "hand": -1},
                 {"type": "hold", "player": "O1", "from": round(STOPT - 0.3, 3), "to": SHOT},
                 {"type": "shot", "player": "O1", "t0": SHOT, "t1": round(SHOT + 1.0, 3), "make": True}]
    common_actions(p)
    A = p["actions"]
    A["O5"] = [{"type": "face", "from": 0.0, "to": 0.45, "face": "ball"}, {"type": "screen", "from": T_SCREEN, "to": 2.75, "face": "X1"},
               {"type": "roll", "from": 2.77, "to": 3.7, "face": "O1"}]
    A["O1"] += [{"type": "face", "from": T_SELL, "to": 3.2, "face": "O5"}, {"type": "face", "from": 3.22, "to": dur, "face": "rim"}]
    A["X1"] = [{"type": "stance", "from": 0.0, "to": 2.3, "face": "O1"}, {"type": "stance", "from": 3.4, "to": dur, "face": "O1"}]
    A["X5"] = [{"type": "stance", "from": 0.0, "to": 1.0, "face": "O5"}, {"type": "stance", "from": T_SCREEN, "to": dur, "face": "O1"}]
    A["X3"] = [{"type": "stance", "from": 0.0, "to": dur, "face": "ball"}]
    A["X4"] = [{"type": "stance", "from": 0.0, "to": dur, "face": "ball"}]
    p["v33extra"]["X1"] = [{"k": "look", "t": 1.45, "at": "O1", "b": 0.18}]
    p["marks"] = {"start": 0.0, "up": 0.45, "sell": T_SELL, "screen": T_SCREEN, "read": 2.0, "use": T_USE, "stop": STOPT, "shot": SHOT,
                  "make": round(SHOT + 1.0, 3), "end": dur}
    p["claims"] = [
        {"type": "near", "a": "X3", "b": "O1", "at": "read", "max": 6.5, "says": "X3 has sunk toward the right lane."},
        {"type": "far", "a": "X1", "b": "O1", "at": "stop", "min": 1.2, "says": "X1 trails over the screen."},
        {"type": "far", "a": "X5", "b": "O1", "at": "shot", "min": 1.0, "says": "X5 in drop concedes the pull-up."}]
    return p


def main():
    a = r1()
    out = [a, r2(a), r3(a), r4()]
    for p in out:
        json.dump(p, open(os.path.join(PLAYS, f"{p['id']}.json"), "w"), indent=1)
        print("wrote", p["id"], p["duration"])


main()
