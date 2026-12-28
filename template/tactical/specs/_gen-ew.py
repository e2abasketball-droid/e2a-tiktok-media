#!/usr/bin/env python3
"""E2A THE EUROPEAN WAY (documentary V01, 7 Dec 2026): ONE continuous 4v4 possession, no screens, three readable beats that
match the narration "Read the game: see the help coming. Move without the ball: cut into space. Make the right decision:
the extra pass."
  1 READ:   O1 drives from the right slot, X2 (O2's defender) steps in to help -> O1 kicks to O2 on the right wing.
            O1 then fills the right corner (X1 follows), X2 closes out on O2 (no shot).
  2 CUT:    X4 sags to the help side and watches the ball -> O4 basket-cuts behind him into the open lane -> O2 hits the cut.
  3 EXTRA:  X3 (low man) steps up to stop O4 at the catch -> O4 makes the extra pass to O3 in the left corner -> three.
Causal timing (no precognition): every defender reacts >= 0.2 s after the event that triggers him.
Coordinates as _gen-iq01.py: brief x = lateral (+ = offence's RIGHT), repo x = -brief x; basket (0, 1.575); FIBA half court.
  python3 tactical/specs/_gen-ew.py   (writes tactical/specs/ew-three-skills.spec.json + tactical/plays/ew-three-skills.json)"""
import json, os, subprocess

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
P = lambda i, t, r, g=None: {"id": i, "team": t, "role": r, **({"guards": g} if g else {})}
st = lambda f, a, b: {"type": "stance", "from": a, "to": b, "face": f}
B = lambda x, y: [round(-x, 3), y]
SRC = ("original E2A 4v4 staging of three universal fundamentals (gap help and kick, basket cut behind a ball-watching "
       "help defender, low-man help and the extra pass); FIBA/WABC coaching principles; production coordinates, no diagram copied")

PLAYERS = [P("O1", "O", "Ball handler: right slot, drives, reads X2's help, kicks to O2, fills the right corner"),
           P("O2", "O", "Right wing: catches the kick, hits O4's cut"),
           P("O3", "O", "Left corner shooter: receives the extra pass"),
           P("O4", "O", "Left wing: basket cut behind X4, catches in the lane, makes the extra pass"),
           P("X1", "X", "On O1: beaten on the drive, follows him to the corner", "O1"),
           P("X2", "X", "On O2: steps in to help on the drive, closes out late", "O2"),
           P("X3", "X", "On O3: low man, steps up to stop the cutter, closes out late", "O3"),
           P("X4", "X", "On O4: help side, ball-watching, beaten by the back cut", "O4")]

START = {"O1": B(1.6, 8.1), "X1": B(1.4, 7.2),
         "O2": B(5.7, 5.7), "X2": B(4.8, 5.2),
         "O3": B(-6.9, 2.2), "X3": B(-3.6, 3.0),
         "O4": B(-5.6, 5.9), "X4": B(-3.1, 5.4)}
GATHER = B(1.6, 4.7)
HELP2 = B(2.8, 3.95)
CLOSE2 = B(5.1, 5.1)
CORNER1 = B(6.7, 1.8)
SAG4 = B(-2.7, 5.25)
CUT = B(-1.2, 3.7)
STEP3 = B(-1.8, 2.95)
TRAIL4 = B(-2.2, 4.75)
CLOSE3 = B(-5.35, 2.45)
K = {"drive": 0.2, "x1": 0.5, "help": 0.5, "gather": 1.45, "kick": 1.75, "catch2": 2.35, "fill": 2.0, "close2": 2.05,
     "sag": 1.98, "cut": 3.1, "x4": 3.4, "pass2": 3.7, "catch4": 4.5, "step3": 3.95, "pass3": 5.7, "catch3": 6.42,
     "close3": 5.92, "rel": 6.75}
DUR = 8.6


def play():
    legs = {
        "O1": [{"at": K["drive"], "via": [B(2.4, 6.6)], "to": GATHER, "speed": 5.2},
               {"at": K["fill"], "via": [B(4.0, 2.7)], "to": CORNER1, "speed": 4.6}],
        "X1": [{"at": K["x1"], "via": [B(1.5, 6.95)], "to": B(1.25, 6.05), "speed": 3.4},
               {"at": K["fill"] + 0.25, "via": [B(4.0, 3.3)], "to": B(5.75, 2.35), "speed": 4.4}],
        "X2": [{"at": K["help"], "to": HELP2, "speed": 4.2},
               {"at": K["close2"], "to": CLOSE2, "speed": 4.6}],
        "X4": [{"at": K["x4"], "to": TRAIL4, "speed": 4.6}],
        "O4": [{"at": K["cut"], "via": [B(-4.3, 4.55)], "to": CUT, "speed": 5.6}],
        "X3": [{"at": K["step3"], "to": STEP3, "speed": 4.4},
               {"at": K["close3"], "via": [B(-3.4, 2.55)], "to": CLOSE3, "speed": 6.4}],
        "O2": [], "O3": [],
    }
    acts = {
        "O1": [{"type": "face", "from": 0, "to": K["drive"], "face": "X1"}],
        "X1": [st("O1", 0, K["x1"]), st("O1", K["gather"] + 0.1, K["fill"] + 0.25), st("O1", 3.6, DUR)],
        "X2": [st("O2", 0, K["help"]), st("O1", K["help"] + 0.8, K["kick"] + 0.2),
               {"type": "closeout", "from": K["close2"], "to": K["catch2"] + 0.45}, st("O2", K["catch2"] + 0.5, DUR)],
        "X3": [st("O1", 0, K["kick"] + 0.2), st("O2", K["kick"] + 0.25, K["step3"]), st("O4", K["step3"] + 0.65, K["close3"]),
               {"type": "closeout", "from": K["close3"] + 0.05, "to": K["rel"] + 0.1},
               {"type": "contest", "from": K["rel"], "to": K["rel"] + 0.5}],
        "X4": [st("O1", 0, K["kick"] + 0.2), st("O2", K["kick"] + 0.25, K["x4"]), st("O4", K["x4"] + 1.0, DUR)],
        "O2": [{"type": "face", "from": 0, "to": K["kick"], "face": "O1"},
               {"type": "catchReady", "from": K["kick"] + 0.05, "to": K["catch2"] + 0.05, "face": "O1"},
               {"type": "face", "from": K["catch2"] + 0.4, "to": K["pass2"], "face": "O4"}],
        "O3": [{"type": "face", "from": 0, "to": K["pass3"], "face": "O4"},
               {"type": "catchReady", "from": K["pass3"] + 0.05, "to": K["catch3"] + 0.05, "face": "O4"},
               {"type": "celebrate", "from": K["rel"] + 1.3, "to": DUR - 0.05}],
        "O4": [{"type": "face", "from": 0, "to": K["cut"], "face": "O1"},
               {"type": "catchReady", "from": K["pass2"] + 0.05, "to": K["catch4"] + 0.05, "face": "O2"}],
    }
    ball = [{"type": "hold", "player": "O1", "from": 0, "to": K["gather"], "dribble": True, "hand": 1},
            {"type": "hold", "player": "O1", "from": K["gather"], "to": K["kick"]},
            {"type": "pass", "from": "O1", "to": "O2", "t0": K["kick"], "t1": K["catch2"], "style": "chest", "eyes": 0.3},
            {"type": "hold", "player": "O2", "from": K["catch2"], "to": K["pass2"]},
            {"type": "pass", "from": "O2", "to": "O4", "t0": K["pass2"], "t1": K["catch4"], "style": "overhead", "arc": 2.7, "eyes": 0.35},
            {"type": "hold", "player": "O4", "from": K["catch4"], "to": K["pass3"]},
            {"type": "pass", "from": "O4", "to": "O3", "t0": K["pass3"], "t1": K["catch3"], "style": "chest", "eyes": 0.3},
            {"type": "hold", "player": "O3", "from": K["catch3"], "to": K["rel"]},
            {"type": "shot", "player": "O3", "t0": K["rel"], "t1": K["rel"] + 1.05, "make": True, "three": True}]
    marks = {"start": 0, "drive": K["drive"], "help": K["help"], "gather": K["gather"], "kick": K["kick"], "catch2": K["catch2"],
             "cut": K["cut"], "pass2": K["pass2"], "catch4": K["catch4"], "step3": K["step3"], "pass3": K["pass3"],
             "catch3": K["catch3"], "release": K["rel"], "make": K["rel"] + 1.05, "end": DUR}
    claims = [
        {"type": "reacts_after", "player": "X2", "event": "drive", "min": 0.25, "says": "see the help coming (X2 steps in after the drive)"},
        {"type": "far", "a": "X2", "b": "O2", "at": "kick", "min": 2.4, "says": "read the game: O2's defender has left him"},
        {"type": "reacts_after", "player": "X4", "event": "cut", "min": 0.25, "says": "X4 is ball-watching: he reacts late to the cut"},
        {"type": "far", "a": "X4", "b": "O4", "at": "pass2", "min": 1.0, "says": "move without the ball: the cutter is open"},
        {"type": "near", "a": "X3", "b": "O4", "at": "pass3", "max": 1.4, "says": "the low man steps up to stop the cutter"},
        {"type": "far", "a": "X3", "b": "O3", "at": "pass3", "min": 4.0, "says": "the right decision: the corner is open"},
        {"type": "behind_arc", "player": "O3", "at": "catch3", "says": "the extra pass to the corner three"},
        {"type": "order", "marks": ["drive", "help", "kick", "catch2", "cut", "pass2", "catch4", "pass3", "catch3", "release", "make"],
         "says": "drive, help, kick, cut, pass, extra pass, shot"}]
    return {"id": "ew-three-skills", "title": "The European Way: read the help, cut into space, make the extra pass (4v4, no screens)",
            "duration": DUR, "concept": "read-cut-extra-pass", "format": "4v4", "kitSet": "iq", "source": SRC, "squareUp": True,
            "catchV2": 2, "handBallClear": True, "v33": "compile", "realism": 3, "v4": True, "turnSteps": True, "turnStepsThr": 0.42,
            "courtLook": {"matte": 1.0}, "motionTune": {"capLeg": 0.93},
            "players": PLAYERS, "start": START, "legs": legs, "ball": ball, "marks": marks, "actions": acts,
            "claims": claims, "screens": [],
            "coords": {"system": "repo", "x": "lateral, x < 0 = offence's right", "y": "depth from the baseline", "basket": [0, 1.575],
                       "brief": "repo x = -brief x"},
            "notes": ["4 v 4, one ball, no screens (brief: no unnecessary screens).",
                      "Each beat readable in ~2 s; one continuous possession so there is no continuity break between concepts."]}


def build(s):
    sp = os.path.join(D, f"{s['id']}.spec.json")
    json.dump(s, open(sp, "w"), indent=1)
    out = os.path.join(T, "tactical", "plays", f"{s['id']}.json")
    r = subprocess.run(["node", "--experimental-strip-types", "scripts/build-play.mts", sp, out], cwd=T, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[-2500:])
    return json.load(open(out))


if __name__ == "__main__":
    p = build(play())
    print("built", p["id"], p["duration"])
