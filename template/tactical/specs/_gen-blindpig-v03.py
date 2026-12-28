#!/usr/bin/env python3
"""BLIND PIG V03 (owner brief 2026-12-07 23:33Z, precision fix): = V02 + a real READ beat before the backdoor. After O4
catches, O2 jabs one step UP toward the ball (sells the denial, X2 bites and stays top-side), plants the top foot and cuts.
The V02 cut lasted only ~1.1 s of play time, so the edit had to run it at 0.22x and it looked frozen (12.7-14.5 s).
Everything before O4's catch is identical to V02 (same tracks), so V02 shots 1-4 stay valid.
BLIND PIG V02 (owner brief 2026-12-07 22:24Z) = blindpig-ref-a + a 1.6 s FIGHT phase at the start (O2 fights twice for
the denied pass, X2 keeps the top-side lane, O1 shows the pass and pulls it back). Everything after the fight = ref play.
BLIND PIG — REFERENCE-ACCURATE (owner brief 2026-12-07). Independent of the 2026-11-19 Blind Pig (blindpig*/blindpig2*).

Tactical ground truth = third-party reel (analysed only, never reused), master possession MSU vs Duke, ref 16.0-25.9 s.
Full analysis: /mnt/project-files/tactical-studio/E2A_BLIND_PIG_REFERENCE_ACCURATE/01_REFERENCE/RECONSTRUCTION_SHEET.md

What the reference shows (ball side = offence's RIGHT = repo x < 0, mirrored like the old generator):
  O1 dribbles at the right slot with X1 on him; O2 sits low on the right wing and X2 denies the O1 -> O2 lane;
  O4 flashes from the middle of the lane up to the high post (ref 16.6-18.0 s); O1 enters to O4 (ref 18.6 s);
  O4 catches and faces up; O2 plants and cuts backdoor (ref 20.8-23.2 s); the reference DRAWS the O4 -> O2 pass.
  ASSUMPTION S1 (documented): the drawn pass is completed and O2 lays it in (in the real play X2 recovered).
  NO SCREENS (the stagger curl before ref 16.0 s is a pre-action and is excluded). Weak side (O3, O5, X3, X5) only spaces.
Court: repo metres, x across (-7.5..7.5), y from the baseline, basket (0, 1.575), FT line y = 5.8.
Causal timing: X2 denies after O2 shows for the ball; O4 flashes once the denial exists; O2 plants only when the entry
is out; X2 turns with human latency (+0.28 s); X4 trails the flash.
  python3 tactical/specs/_gen-blindpig-ref.py   (writes specs/blindpig-ref-a.spec.json + plays/blindpig-ref-a.json)"""
import json, os, subprocess

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
P = lambda i, t, r, g=None: {"id": i, "team": t, "role": r, **({"guards": g} if g else {})}
st = lambda f, a, b: {"type": "stance", "from": a, "to": b, "face": f}
SRC = ("Third-party Instagram reel 'Blind Pig Action' (screen recording, analysed only, never reused); master possession "
       "MSU vs Duke ref 16.0-25.9 s; coordinates estimated from broadcast frames (+-1 m); FIBA court")

PLAYERS = [P("O1", "O", "Point guard, right slot: dribbles, cannot reach the denied wing, enters to the high post"),
           P("O2", "O", "Right wing (low): denied, plants and cuts backdoor (the cutter)"),
           P("O3", "O", "Left wing: weak-side spacing (no action)"),
           P("O4", "O", "Big: flashes from the middle of the lane to the high post, the passer"),
           P("O5", "O", "Left block: weak-side spacing (no screen)"),
           P("X1", "X", "On the ball", "O1"),
           P("X2", "X", "Denies the O1 -> O2 pass (ball side, top-side of O2)", "O2"),
           P("X3", "X", "Weak-side help on O3", "O3"),
           P("X4", "X", "Behind O4 in the lane, trails the flash", "O4"),
           P("X5", "X", "On O5, weak-side help", "O5")]

START = {"O1": [-2.6, 8.6], "X1": [-2.95, 7.95],
         "O2": [-5.55, 3.75], "X2": [-4.95, 4.2],
         "O3": [5.0, 6.8], "X3": [3.8, 5.6],
         "O4": [-0.8, 3.0], "X4": [-0.85, 2.35],
         "O5": [2.6, 2.6], "X5": [1.85, 2.2]}

SELL = [-5.95, 4.85]     # O2: one step up toward the ball, target hand out (sells the catch)
DENY = [-5.2, 5.35]      # X2 in the O1 -> O2 lane, top-side, lead foot to the ball
HIGH = [-0.4, 5.8]       # high post (ref: FT line, a step right of the middle)
X4_TRAIL = [0.75, 4.7]  # X4 trails on O4's back (left) hip, off the O4 -> cutter lane
SELL2 = [-6.3, 5.4]    # V03: jab step up toward the ball (the read: sell, then go)
ESC1 = [-5.55, 4.0]      # plant point -> first push-off step toward the rim
CATCH2 = [-2.35, 2.4]    # O2 catches in stride
LAYSPOT = [-0.95, 1.95]

FIGHT = 2.35
K = {"sell2": 4.1, "cutSpeed": 6.2, "_": 0, "show": FIGHT, "deny": 0.9, "flash": 1.1, "entry": 2.2, "catch4": 2.68, "plant": 4.9, "cut": 5.1,
     "x2turn": 5.4, "look4": 5.3, "pass2": 5.6, "catch2": 6.0, "lay": 6.3}
DUR = 8.6

BASE = {"turnSteps": True, "turnStepsThr": 0.42, "courtLook": {"matte": 1.0}, "squareUp": True, "catchV2": 2,
        "handBallClear": True, "v33": "compile", "realism": 3, "v4": True, "motionTune": {"capLeg": 0.93},
        "kitSet": "iqfull", "garment": "straps", "v33look": 2, "v33shotRecover": "relaxed", "v33arms2": True}


def play():
    legs = {
        "O2": [{"at": 0.1, "to": [-6.05, 4.75], "speed": 3.2},          # fight 1: pops up toward the ball
               {"at": 0.9, "to": [-5.6, 4.05], "speed": 2.6},          # denied: steps back down
               {"at": 1.55, "to": [-6.1, 4.95], "speed": 3.4},          # fight 2: pops again, still denied
               {"at": K["show"], "to": SELL, "speed": 1.6},
               {"at": K["sell2"], "to": SELL2, "speed": 2.0},
               {"at": K["cut"], "via": [ESC1, [-4.2, 3.05], CATCH2], "to": LAYSPOT, "speed": K["cutSpeed"]}],
        "X2": [{"at": 0.3, "to": [-5.25, 5.15], "speed": 3.0},          # mirrors fight 1, stays in the lane
               {"at": 1.1, "to": [-5.0, 4.5], "speed": 2.6},
               {"at": 1.75, "to": [-5.3, 5.25], "speed": 3.0},          # mirrors fight 2
               {"at": K["show"] + 0.25, "to": DENY, "speed": 2.4},
               {"at": K["sell2"] + 0.12, "to": [-5.4, 5.75], "speed": 2.2},   # V03: bites on the jab, stays top-side
               {"at": K["x2turn"], "via": [[-5.0, 4.4], [-4.1, 3.4]], "to": [-3.2, 2.85], "speed": 4.6}],
        "O4": [{"at": K["flash"], "via": [[-0.7, 4.3]], "to": HIGH, "speed": 4.6}],
        "X4": [{"at": K["flash"] + 0.25, "via": [[-0.3, 4.0]], "to": X4_TRAIL, "speed": 4.0}],
        "O1": [{"at": 0.3, "to": [-2.3, 8.3], "speed": 1.2}],
        "X1": [{"at": 0.55, "to": [-2.85, 7.6], "speed": 1.2}, {"at": K["entry"] + 0.25, "to": [-2.2, 7.05], "speed": 2.0}],
        "O3": [], "X3": [{"at": K["cut"] + 0.4, "to": [3.3, 5.0], "speed": 1.4}],
        "O5": [], "X5": [{"at": K["cut"] + 0.35, "to": [1.2, 2.3], "speed": 1.6}],
    }
    acts = {
        "O1": [{"type": "face", "from": 0, "to": K["flash"] + 0.3, "face": "O2"}],
        "O2": [{"type": "call", "from": 0.25, "to": K["plant"] - 0.05, "amt": 0.55},
               {"type": "celebrate", "from": K["lay"] + 0.9, "to": DUR - 0.1}],
        "X2": [{"type": "face", "from": 0.0, "to": K["deny"] - 0.2, "face": "O2"},   # V03: no stance while sliding (lunge fix)
               {"type": "topLock", "from": K["deny"] - 0.2, "to": K["x2turn"], "face": "O2"}],
        "X1": [st("O1", 0, K["entry"] + 0.2)],
        "X3": [st("O3", 0, DUR)], "X5": [st("O5", 0, DUR)],
        "X4": [st("O4", K["flash"] + 0.9, DUR)], "O3": [], "O4": [], "O5": [],
    }
    ball = [{"type": "hold", "player": "O1", "from": 0, "to": K["entry"] - 0.35, "dribble": True},
            {"type": "hold", "player": "O1", "from": K["entry"] - 0.35, "to": K["entry"]},
            {"type": "pass", "from": "O1", "to": "O4", "t0": K["entry"], "t1": K["catch4"], "style": "chest"},
            {"type": "hold", "player": "O4", "from": K["catch4"], "to": K["pass2"]},
            {"type": "pass", "from": "O4", "to": "O2", "t0": K["pass2"], "t1": K["catch2"], "style": "bounce", "eyes": 0.45, "lead": True},
            {"type": "hold", "player": "O2", "from": K["catch2"], "to": K["lay"]},
            {"type": "layup", "player": "O2", "t0": K["lay"], "t1": K["lay"] + 0.4, "make": True}]
    marks = {"start": 0, "fight1": 0.6, "fight2": 1.85, "show": K["show"], "deny": K["deny"], "flash": K["flash"], "entry": K["entry"], "catch4": K["catch4"],
             "sell2": K["sell2"], "plant": K["plant"], "cut": K["cut"], "x2turn": K["x2turn"], "look": K["look4"], "pass": K["pass2"],
             "catch": K["catch2"], "finish": K["lay"], "make": K["lay"] + 0.4, "end": DUR}
    claims = [
        {"type": "near", "a": "X2", "b": "O2", "at": "deny", "max": 1.1, "says": "Watch the defender denying the wing"},
        {"type": "reacts_after", "player": "O4", "event": "deny", "min": 0.15, "says": "move the ball to the high post"},
        {"type": "reacts_after", "player": "X4", "event": "flash", "min": 0.2, "says": "X4 trails the flash"},
        {"type": "reacts_after", "player": "X2", "event": "cut", "min": 0.22, "says": "attacks behind his defender (X2 turns late)"},
        {"type": "far", "a": "X2", "b": "O2", "at": "catch", "min": 1.3, "says": "finds him at the rim"},
        {"type": "near_rim", "player": "O2", "at": "finish", "max": 1.5, "says": "finds him at the rim"},
        {"type": "order", "marks": ["fight1", "fight2", "show", "deny", "flash", "entry", "catch4", "sell2", "plant", "cut", "look", "pass", "catch", "finish", "make"],
         "says": "DENIAL -> HIGH POST -> BACKDOOR"}]
    s = {"id": "blindpig-v03", "title": "Blind Pig V03 (read beat before the backdoor): O2 fights the denial (wrong), then high post flash, backdoor, layup",
         "duration": DUR, "concept": "blind-pig", "source": SRC, "players": PLAYERS, "start": START, "legs": legs, "ball": ball,
         "marks": marks, "actions": acts, "claims": claims, "screens": [],
         "notes": ["Ref 16.0 s: O1 right slot with the ball, X2 denies O2 on the right wing.",
                   "Ref 16.6-18.0 s: O4 flashes lane -> high post. Ref 18.6 s: entry O1 -> O4.",
                   "Ref 20.8-23.2 s: O2 plants and cuts backdoor; drawn pass O4 -> O2 (S1: completed here).",
                   "No screens. Weak side only spaces."]}
    s.update(BASE)
    return s


def build(s):
    sp = os.path.join(D, f"{s['id']}.spec.json")
    json.dump(s, open(sp, "w"), indent=1)
    out = os.path.join(T, "tactical", "plays", f"{s['id']}.json")
    r = subprocess.run(["node", "--experimental-strip-types", "scripts/build-play.mts", sp, out], cwd=T, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[-2500:])
    return json.load(open(out))


def pos(tr, t):
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            return [a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u]
    return tr[-1][1:3]


def first_near(tr, pt, r=0.35, after=0.0):
    t = after
    while t <= tr[-1][0]:
        q = pos(tr, t)
        if ((q[0] - pt[0]) ** 2 + (q[1] - pt[1]) ** 2) ** 0.5 <= r:
            return round(t, 3)
        t += 0.005
    return None


if __name__ == "__main__":
    tr = build(play())["tracks"]
    K["deny"] = first_near(tr["X2"], DENY, 0.05) or K["deny"]
    K["flash"] = round(K["deny"] + 0.2, 3)
    tr = build(play())["tracks"]
    arr4 = first_near(tr["O4"], HIGH, 0.08) or K["catch4"]
    K["catch4"] = round(arr4 + 0.02, 3)
    K["entry"] = round(K["catch4"] - 0.5, 3)
    K["sell2"] = round(K["catch4"] + 0.05, 3)     # V03: O2 reads the catch, jabs up toward the ball
    K["plant"] = 6.6; K["cut"] = 6.7
    tr = build(play())["tracks"]
    K["plant"] = first_near(tr["O2"], SELL2, 0.06, K["sell2"])   # top foot lands = plant
    K["cut"] = round(K["plant"] + 0.16, 3)
    K["x2turn"] = round(K["cut"] + 0.28, 3)
    K["pass2"] = round(K["catch4"] + 0.95, 3)     # catch, face up, eyes on the cutter, pass
    K["look4"] = round(K["pass2"] - 0.45, 3)
    K["catch2"] = round(K["pass2"] + 0.42, 3)
    # realistic cut speed (owner: no unnaturally fast players); the pass is timed on the cutter, not the other way round
    K["cutSpeed"] = float(os.environ.get("BPR_CUT", "5.6"))
    K["catch2"] = 99
    tr = build(play())["tracks"]
    c2 = first_near(tr["O2"], CATCH2, 0.05, K["cut"])
    K["catch2"] = c2
    K["pass2"] = round(max(c2 - 0.42, K["catch4"] + 0.9), 3)
    K["look4"] = round(K["pass2"] - 0.45, 3)
    tr = build(play())["tracks"]
    K["lay"] = round((first_near(tr["O2"], LAYSPOT, 0.12, c2) or c2 + 0.2), 3)
    s = play(); build(s)
    print("built", s["id"], json.dumps(s["marks"]), "cutSpeed", K["cutSpeed"])
