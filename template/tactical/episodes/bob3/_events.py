#!/usr/bin/env python3
"""Writes episodes/bob3/baseline_inbound_events.json: the authoritative event timeline of the three reads (owner seconds),
from the engine plays (tactical/plays/bob3-r*.json) and the validator truth windows (validation/bob3-validation.json).
The edit generator, graphics gates and narration anchors all read the same plays/windows.
  python3 tactical/episodes/bob3/_events.py"""
import json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(D))))
PRE = 0.6
P = {r: json.load(open(os.path.join(T, "template", "tactical", "plays", f"bob3-r{r}.json"))) for r in (1, 2, 3)}
V = json.load(open(os.path.join(D, "validation", "bob3-validation.json")))
TW = V["truth_windows_owner_s"]
M = {r: {k: round(v - PRE, 3) for k, v in P[r]["marks"].items()} for r in (1, 2, 3)}


def ev(i, read, t, typ, players, what, cls, cue=None):
    return {"id": f"E{i:02d}", "read": read, "t_owner_s": round(t, 3), "production_frame_30fps_in_play": round((t + PRE) * 30),
            "type": typ, "players": players, "what": what, "evidence": cls, "graphic_cue": cue}


E, i = [], 0
def add(*a, **k):
    global i
    i += 1
    E.append(ev(i, *a, **k))

add("all", 0.0, "INITIAL_ALIGNMENT", ["O1", "O2", "O3", "O4", "O5", "X1", "X2", "X3", "X4", "X5"], "O3 out of bounds left of the basket; O5 left post, O2 deep left wing, O4 top, O1 right wing; man-to-man", "OBSERVED (spots INFERRED)", "label INBOUNDER")
add("all", 0.0, "THROW_IN_READY", ["O3"], "ball at the thrower's disposal: 5 s count starts", "SUPPORTED (FIBA art. 17)")
add("all", 0.25, "CUT_START", ["O2"], "O2 jabs up and out, takes X2 high", "INFERRED")
add("all", 1.00, "SCREEN_ESTABLISHED", ["O5", "X2"], "O5 back screen behind X2 (blind, one step away), stationary 1.00-1.78", "OBSERVED", "screen marker 5 -> X2")
add("all", 1.15, "DEFENSIVE_REACTION", ["X5"], "DECISION 1 (X5): stays home (read 1) or steps in to help on the cut (reads 2/3)", "INFERRED")
add(1, 1.64, "SCREEN_USED", ["O2", "O5", "X2"], "O2 brushes O5's inside shoulder; X2 runs into O5", "OBSERVED", "X2 CAUGHT")
add(1, M[1]["pass"], "PASS_RELEASE", ["O3", "O2"], "overhead lead pass over X3 to the cutter", "OBSERVED (style INFERRED)", "pass lane")
add(1, M[1]["catch"], "PASS_RECEIVE", ["O2"], "catch in stride left of the rim, on the gather step", "OBSERVED")
add(1, M[1]["rel"], "SHOT_RELEASE", ["O2"], "left-hand layup off the glass", "OBSERVED (hand INFERRED)")
add(1, M[1]["make"], "NET_PASSAGE", ["O2"], "make", "OBSERVED")
add("2,3", 1.72, "HELP_COMMITMENT", ["X5", "O2"], "X5 steps into the lane in front of O2's cut: no pass", "INFERRED", "X5 HELPS")
add("2,3", 1.88, "CUT_DIRECTION_CHANGE", ["O2"], "O2 bends around the help and clears through to the right corner", "OBSERVED")
add("2,3", 1.78, "SCREEN_ESTABLISHED", ["O4", "X1"], "stagger screen 1: O4 set at the top right, stationary to 3.30", "OBSERVED")
add("2,3", 3.08, "SCREEN_ESTABLISHED", ["O5", "X1"], "stagger screen 2: O5 set at the top left", "OBSERVED", "2 SCREENS")
add("2,3", 1.55, "CUT_START", ["O1"], "O1 starts his run from the right wing over the top of both screens", "OBSERVED")
add("2,3", 3.12, "SCREEN_USED", ["O1", "O4", "X1"], "X1 runs into O4", "OBSERVED")
add("2,3", 3.15, "DEFENSIVE_REACTION", ["X5"], "DECISION 2 (X5): stay home (read 2) or switch out onto O1 (read 3)", "OBSERVED (read 3 caption)")
add(2, M[2]["x1_contact2"], "SCREEN_USED", ["O1", "O5", "X1"], "X1 runs into O5: two steps behind", "OBSERVED")
add(2, M[2]["pass"], "PASS_RELEASE", ["O3", "O1"], "overhead skip pass to the left wing (within 5 s)", "OBSERVED")
add(2, M[2]["catch"], "PASS_RECEIVE", ["O1"], "catch on the left wing, 7.06 m from the basket, feet set", "OBSERVED (distance INFERRED)", "OPEN")
add(2, M[2]["shot"], "SHOT_RELEASE", ["O1"], "catch-and-shoot three, X1 closes out late", "OBSERVED")
add(2, M[2]["make"], "NET_PASSAGE", ["O1"], "make", "INFERRED")
add(3, 3.50, "DEFENSIVE_SWITCH", ["X5", "O1"], "X5 switches out to stop O1's shot", "OBSERVED", "X5 SWITCHES")
add(3, 3.72, "SCREEN_RELEASE", ["O5"], "O5 keeps going: dives down the lane", "OBSERVED", "5 KEEPS GOING")
add(3, M[3]["pass"], "PASS_RELEASE", ["O3", "O5"], "overhead lead pass inside", "OBSERVED")
add(3, M[3]["catch"], "PASS_RECEIVE", ["O5"], "catch on the dive, nobody at the rim (X1 trailing)", "OBSERVED", "NOBODY AT THE RIM")
add(3, M[3]["rel"], "SHOT_RELEASE", ["O5"], "layup", "OBSERVED")
add(3, M[3]["make"], "NET_PASSAGE", ["O5"], "make", "OBSERVED")
add("all", 6.9, "PLAY_END", [], "end of possession", "-")
E.sort(key=lambda e: (e["t_owner_s"], str(e["read"])))
out = {"schema": "e2a-events/1", "play": "bob3", "coordinates": "owner (origin centre of the endline, x left negative, y to half court); engine t = owner t + 0.6",
       "decisions_owner_s": V["decisions_owner_s"], "plays": {r: P[r]["id"] for r in P}, "marks_owner_s": M, "truth_windows_owner_s": TW, "events": E}
json.dump(out, open(os.path.join(D, "baseline_inbound_events.json"), "w"), indent=1)
print("wrote", len(E), "events")
