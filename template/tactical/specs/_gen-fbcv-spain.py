#!/usr/bin/env python3
"""FBCV pilot (2026-12-03): the extra Spain pick-and-roll plays for the educational video (Video B).
Same starting spots as spain-a-roll / spain-b-pop. kitSet fbcv + FBCV court paint (opt-in, see src/t3d/brandTheme.ts).
  C drive      read 1: nobody contains the ball handler -> he turns the corner and scores
  D drop       coverage: big sits deep; the handler pulls up off the dribble
  E switch     coverage: X1/X5 switch the ball screen; the roller seals the small defender at the rim
  F trap       coverage: sustained 2-on-1 on the ball; short roll, 4-on-3, weak-side rotation, corner three
  G badangle   mistake 1: screen angle lets X1 go over attached (no advantage)
  H early      mistake 2: blind screen too early: X5 sees it, goes around and stays with the roller
  I latepop    mistake 3: screener stays near the paint: X2 covers two attackers
Run: python3 tactical/specs/_gen-fbcv-spain.py  (writes the specs; then scripts/build-play.mts builds the plays)"""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
START = {"O1": [0.0, 9.0], "O2": [1.6, 2.6], "O3": [6.6, 1.3], "O4": [-6.6, 1.3], "O5": [-2.0, 6.4],
         "X1": [0.0, 8.1], "X2": [2.0, 3.6], "X3": [5.6, 2.1], "X4": [-5.6, 2.1], "X5": [-1.4, 5.6]}
PLAYERS = json.load(open(os.path.join(D, 'spain-a-roll.spec.json')))['players']
BASE = {"O5": [{"at": 0.0, "to": [-0.75, 8.1], "speed": 4.0}],
        "O1": [{"at": 0.75, "via": [[-1.6, 9.0], [-2.6, 7.6]], "to": [-3.0, 6.0], "speed": 4.2}]}
STANCE = lambda frm, to, face: {"type": "stance", "from": frm, "to": to, "face": face}

def spec(pid, title, dur, notes, legs, ball, marks, actions, claims, start=None):
    s = {"id": pid, "title": title, "duration": dur, "notes": notes, "players": PLAYERS, "start": start or START,
         "legs": legs, "ball": ball, "screens": [], "marks": marks, "actions": actions, "claims": claims,
         "kitSet": "fbcv", "courtLook": {"paint": "rgba(0,56,130,0.88)"}}
    json.dump(s, open(os.path.join(D, f'{pid}.spec.json'), 'w'), indent=1, ensure_ascii=False)
    print('spec', pid)

# C drive: X1 is caught on the screen and trails; X5 is stuck behind the blind screen; O1 attacks the rim
spec("spain-c-drive", "Spain PnR (FBCV) - read 1: nobody contains the ball, the handler scores", 5.0,
     ["X1 trails over the screen, X5 is held by the blind screen: O1 turns the corner and finishes."],
     {"O5": [{"at": 0.0, "to": [-0.75, 8.1], "speed": 4.0}, {"at": 1.4, "via": [[0.4, 6.8]], "to": [1.6, 5.4], "speed": 4.5}],
      "O1": [{"at": 0.75, "via": [[-1.6, 9.0], [-2.6, 7.6], [-2.2, 5.0]], "to": [-0.6, 2.55], "speed": 5.2}],
      "X1": [{"at": 1.55, "via": [[-0.9, 8.9], [-2.2, 8.3]], "to": [-2.6, 6.4], "speed": 4.0}],
      "O2": [{"at": 0.2, "to": [-1.0, 5.2], "speed": 4.0}], "X2": [{"at": 0.2, "to": [-0.4, 5.9], "speed": 3.6}],
      "X5": [{"at": 0.5, "to": [-1.6, 6.0], "speed": 1.2}]},
     [{"type": "hold", "player": "O1", "from": 0, "to": 3.3, "dribble": True},
      {"type": "layup", "player": "O1", "t0": 3.3, "t1": 3.7, "make": True}],
     {"start": 0, "ballscreen": 0.85, "backscreen": 1.7, "turn": 1.6, "release": 3.3, "make": 3.7, "end": 5.0},
     {"X3": [STANCE(0, 5, "O1")], "X4": [STANCE(0, 5, "O1")], "X5": [STANCE(0, 5, "O1")], "X1": [STANCE(0, 1.2, "O1")],
      "O5": [{"type": "screen", "from": 0.85, "to": 1.4, "face": "X1"}], "O2": [{"type": "screen", "from": 1.7, "to": 5.0, "face": "X5"}],
      "X2": [STANCE(0, 5, "O2")]},
     [{"type": "near_rim", "player": "O1", "at": "release", "max": 1.9, "says": "the handler gets to the rim"},
      {"type": "open", "player": "O1", "at": "release", "min": 1.0, "says": "nobody contains the ball"}])

# D drop: X5 sits deep (protects drive + roll); the blind screen hits nothing; O1 pulls up in the space
spec("spain-d-drop", "Spain PnR (FBCV) - drop coverage: pull-up off the dribble", 5.4,
     ["X5 drops to the free-throw line: the blind screen barely reaches him; O1 pulls up in the space in front of the drop."],
     {"O5": [{"at": 0.0, "to": [-0.75, 8.1], "speed": 4.0}, {"at": 1.4, "via": [[0.2, 6.6]], "to": [0.6, 4.4], "speed": 4.5}],
      "O1": [{"at": 0.75, "via": [[-1.6, 9.0]], "to": [-2.6, 8.4], "speed": 4.2}],
      "X1": [{"at": 1.45, "to": [-0.8, 9.45], "speed": 3.0}],
      "X5": [{"at": 0.4, "to": [-0.9, 4.2], "speed": 2.6}],
      "O2": [{"at": 0.2, "to": [-1.0, 5.2], "speed": 4.0}], "X2": [{"at": 0.2, "to": [-0.4, 5.9], "speed": 3.6}]},
     [{"type": "hold", "player": "O1", "from": 0, "to": 2.45, "dribble": True},
      {"type": "shot", "player": "O1", "t0": 2.45, "t1": 3.55, "make": True}],
     {"start": 0, "drop": 0.4, "ballscreen": 0.85, "backscreen": 1.7, "release": 2.45, "make": 3.55, "end": 5.4},
     {"X3": [STANCE(0, 5.4, "O1")], "X4": [STANCE(0, 5.4, "O1")], "X5": [STANCE(0, 5.4, "O1")], "X1": [STANCE(0, 1.2, "O1")],
      "O5": [{"type": "screen", "from": 0.85, "to": 1.4, "face": "X1"}], "O2": [{"type": "screen", "from": 1.7, "to": 5.4, "face": "X5"}],
      "X2": [STANCE(0, 5.4, "O2")]},
     [{"type": "far", "a": "X5", "b": "O1", "at": "release", "min": 3.0, "says": "the drop concedes the pull-up"},
      {"type": "open", "player": "O1", "at": "release", "min": 1.6, "says": "space to shoot off the dribble"}])

# E switch: X5 switches out onto O1, X1 takes the roller; X2 switches with X5 on the blind screen side; O5 seals X1
spec("spain-e-switch", "Spain PnR (FBCV) - switch everything: the roller seals the small defender", 5.4,
     ["X1 and X5 switch the ball screen (and say it). X2 stays with O2, who pops. O5 rolls and seals the smaller X1 near the rim."],
     {"O5": [{"at": 0.0, "to": [-0.75, 8.1], "speed": 4.0}, {"at": 1.4, "via": [[-1.6, 6.4]], "to": [-0.4, 3.0], "speed": 4.8}],
      "O1": [{"at": 0.75, "via": [[-1.6, 9.0]], "to": [-3.0, 7.2], "speed": 4.0}],
      "X5": [{"at": 0.55, "to": [-1.7, 7.9], "speed": 3.6}, {"at": "+0.1", "to": [-2.35, 7.85], "speed": 3.0}],
      "X1": [{"at": 1.3, "via": [[0.6, 6.8], [0.9, 4.8]], "to": [0.8, 4.1], "speed": 4.6}],
      "O2": [{"at": 0.2, "to": [-1.0, 5.2], "speed": 4.0}, {"at": 1.9, "to": [0.4, 8.7], "speed": 5.0}],
      "X2": [{"at": 0.2, "to": [0.1, 5.6], "speed": 3.6}, {"at": 2.2, "to": [0.6, 7.7], "speed": 4.6}]},
     [{"type": "hold", "player": "O1", "from": 0, "to": 2.7, "dribble": True},
      {"type": "pass", "from": "O1", "to": "O5", "t0": 2.7, "t1": 3.3, "style": "bounce"},
      {"type": "hold", "player": "O5", "from": 3.3, "to": 3.55},
      {"type": "layup", "player": "O5", "t0": 3.55, "t1": 3.95, "make": True}],
     {"start": 0, "ballscreen": 0.85, "switch": 1.0, "backscreen": 1.7, "seal": 2.5, "pass": 2.7, "catch": 3.3, "release": 3.55, "make": 3.95, "end": 5.4},
     {"X3": [STANCE(0, 5.4, "O1")], "X4": [STANCE(0, 5.4, "O1")], "X5": [STANCE(0, 5.4, "O1")], "X1": [STANCE(0, 1.2, "O1"), STANCE(2.3, 5.4, "O5")],
      "O5": [{"type": "screen", "from": 0.85, "to": 1.4, "face": "X1"}], "O2": [{"type": "screen", "from": 1.7, "to": 1.9, "face": "X5"}],
      "X2": [STANCE(0, 5.4, "O2")]},
     [{"type": "near", "a": "X5", "b": "O1", "at": "pass", "max": 1.6, "says": "X5 switched onto the ball"},
      {"type": "near", "a": "X1", "b": "O5", "at": "pass", "max": 1.7, "says": "the small defender is on the roller"},
      {"type": "near_rim", "player": "O5", "at": "release", "max": 1.6, "says": "seal near the rim"}])

# F trap: X1 + X5 trap O1 above the screen; short roll; X4 rotates; corner three
spec("spain-f-trap", "Spain PnR (FBCV) - sustained 2-on-1: short roll, 4-on-3, weak-side rotation", 6.4,
     ["X5 jumps out and traps with X1. O1 gives it up early to O5 on the short roll; X4 has to rotate; O5 finds O4 in the corner."],
     {"O5": [{"at": 0.0, "to": [-0.75, 8.1], "speed": 4.0}, {"at": 1.4, "to": [-1.9, 6.2], "speed": 4.2}],
      "O1": [{"at": 0.75, "via": [[-1.6, 9.1]], "to": [-2.6, 9.4], "speed": 3.4}, {"at": "+0.05", "to": [-3.2, 10.0], "speed": 1.8}],
      "X1": [{"at": 1.35, "via": [[-1.2, 9.8]], "to": [-3.3, 10.8], "speed": 3.6}],
      "X5": [{"at": 0.55, "to": [-2.05, 9.55], "speed": 4.0}],
      "O2": [{"at": 0.2, "to": [-0.6, 4.8], "speed": 4.0}, {"at": 1.7, "to": [2.8, 7.6], "speed": 4.5}],
      "X2": [{"at": 0.2, "to": [0.5, 4.5], "speed": 3.6}, {"at": 2.1, "to": [2.0, 6.4], "speed": 4.0}],
      "X4": [{"at": 2.3, "to": [-1.4, 4.6], "speed": 6.0}, {"at": 4.15, "to": [-5.3, 2.1], "speed": 5.5}],
      "O4": [{"at": 1.8, "to": [-6.65, 1.35], "speed": 1.0}]},
     [{"type": "hold", "player": "O1", "from": 0, "to": 2.25, "dribble": True},
      {"type": "pass", "from": "O1", "to": "O5", "t0": 2.25, "t1": 2.8, "style": "overhead"},
      {"type": "hold", "player": "O5", "from": 2.8, "to": 3.6},
      {"type": "pass", "from": "O5", "to": "O4", "t0": 3.6, "t1": 4.3, "style": "chest"},
      {"type": "hold", "player": "O4", "from": 4.3, "to": 4.55},
      {"type": "shot", "player": "O4", "t0": 4.55, "t1": 5.65, "make": True}],
     {"start": 0, "ballscreen": 0.85, "trap": 1.6, "pass": 2.25, "catch": 2.8, "rotate": 3.0, "kick": 3.6, "catch2": 4.3, "release": 4.55, "make": 5.65, "end": 6.4},
     {"X3": [STANCE(0, 6.4, "O1")], "X4": [STANCE(0, 2.5, "O1"), STANCE(2.5, 6.4, "O5")], "X5": [STANCE(0, 2.4, "O1")], "X1": [STANCE(0, 2.4, "O1")],
      "O5": [{"type": "screen", "from": 0.85, "to": 1.4, "face": "X1"}], "X2": [STANCE(0, 6.4, "O2")]},
     [{"type": "near", "a": "X5", "b": "O1", "at": "pass", "max": 1.5, "says": "two on the ball"},
      {"type": "near", "a": "X1", "b": "O1", "at": "pass", "max": 1.5, "says": "two on the ball"},
      {"type": "behind_arc", "player": "O4", "at": "catch2", "says": "corner three"},
      {"type": "open", "player": "O4", "at": "release", "min": 1.6, "says": "the rotation arrives late"}])

# G bad angle: screen set square to the sideline; X1 stays attached, no advantage
spec("spain-g-badangle", "Spain PnR (FBCV) - mistake: bad ball-screen angle, X1 goes over attached", 4.2,
     ["The screen is set flat; X1 slides over it without losing contact and stays on O1's hip: no advantage."],
     {"O5": [{"at": 0.0, "to": [-0.9, 7.6], "speed": 4.0}, {"at": 1.8, "to": [0.7, 6.6], "speed": 2.5}],
      "O1": [{"at": 0.75, "via": [[-1.5, 9.1], [-2.5, 8.1]], "to": [-3.0, 7.0], "speed": 3.6}],
      "X1": [{"at": 0.85, "via": [[-0.9, 8.6], [-2.0, 7.7]], "to": [-2.5, 6.7], "speed": 3.6}],
      "O2": [{"at": 0.2, "to": [-1.0, 5.2], "speed": 4.0}], "X2": [{"at": 0.2, "to": [-0.4, 5.9], "speed": 3.6}],
      "X5": [{"at": 0.5, "to": [-1.6, 6.0], "speed": 1.2}]},
     [{"type": "hold", "player": "O1", "from": 0, "to": 4.2, "dribble": True}],
     {"start": 0, "ballscreen": 0.85, "contact": 1.6, "end": 4.2},
     {"X3": [STANCE(0, 4.2, "O1")], "X4": [STANCE(0, 4.2, "O1")], "X5": [STANCE(0, 4.2, "O1")], "X1": [STANCE(0, 4.2, "O1")],
      "O5": [{"type": "screen", "from": 0.85, "to": 1.6, "face": "X1"}], "O2": [{"type": "screen", "from": 1.7, "to": 4.2, "face": "X5"}],
      "X2": [STANCE(0, 4.2, "O2")]},
     [{"type": "near", "a": "X1", "b": "O1", "at": "end", "max": 1.3, "says": "X1 stays attached"}])

# H early: O2 arrives at 0.6 s (before O1 uses the screen); X5 sees it, steps round it and stays with the roller
spec("spain-h-early", "Spain PnR (FBCV) - mistake: early blind screen, X5 avoids it", 4.6,
     ["O2 is already standing there before X5 turns to recover: X5 sees him, steps round and stays between O5 and the rim."],
     {"O5": [{"at": 0.0, "to": [-0.75, 8.1], "speed": 4.0}, {"at": 1.4, "via": [[0.4, 6.8]], "to": [0.9, 4.9], "speed": 4.5}],
      "O1": BASE["O1"],
      "X1": [{"at": 1.45, "via": [[-0.9, 8.9]], "to": [-2.9, 7.6], "speed": 3.5}],
      "O2": [{"at": 0.0, "to": [-1.0, 5.2], "speed": 5.0}],
      "X2": [{"at": 0.0, "to": [-0.4, 5.9], "speed": 4.4}],
      "X5": [{"at": 1.0, "via": [[-0.4, 6.6]], "to": [0.55, 4.0], "speed": 3.8}]},
     [{"type": "hold", "player": "O1", "from": 0, "to": 4.6, "dribble": True}],
     {"start": 0, "early": 0.9, "ballscreen": 0.85, "avoid": 1.6, "end": 4.6},
     {"X3": [STANCE(0, 4.6, "O1")], "X4": [STANCE(0, 4.6, "O1")], "X5": [STANCE(0, 4.6, "O5")], "X1": [STANCE(0, 1.2, "O1")],
      "O5": [{"type": "screen", "from": 0.85, "to": 1.4, "face": "X1"}], "O2": [{"type": "screen", "from": 0.9, "to": 4.6, "face": "X5"}],
      "X2": [STANCE(0, 4.6, "O2")]},
     [{"type": "near", "a": "X5", "b": "O5", "at": "end", "max": 1.4, "says": "X5 recovers to the roller"}])

# I late pop: X2 jumps the roller but O2 stays near the paint: X2 guards both
spec("spain-i-latepop", "Spain PnR (FBCV) - mistake: late pop, one defender guards two", 4.6,
     ["X2 jumps the roller, but O2 stays near the paint after the screen: X2 sits between both, the pass is not there."],
     {"O5": [{"at": 0.0, "to": [-0.75, 8.1], "speed": 4.0}, {"at": 1.4, "via": [[0.6, 6.6]], "to": [1.0, 4.6], "speed": 5.5}],
      "O1": BASE["O1"],
      "X1": [{"at": 1.45, "via": [[-0.9, 8.9]], "to": [-2.9, 7.6], "speed": 3.5}],
      "O2": [{"at": 0.2, "to": [-1.0, 5.2], "speed": 4.0}, {"at": 2.4, "to": [-0.5, 5.7], "speed": 1.0}],
      "X2": [{"at": 0.2, "to": [-0.4, 5.9], "speed": 3.6}, {"at": 1.9, "to": [0.25, 5.0], "speed": 3.2}],
      "X5": [{"at": 0.5, "to": [-1.6, 6.0], "speed": 1.2}]},
     [{"type": "hold", "player": "O1", "from": 0, "to": 4.6, "dribble": True}],
     {"start": 0, "ballscreen": 0.85, "backscreen": 1.7, "switch": 1.9, "stuck": 3.0, "end": 4.6},
     {"X3": [STANCE(0, 4.6, "O1")], "X4": [STANCE(0, 4.6, "O1")], "X5": [STANCE(0, 4.6, "O1")], "X1": [STANCE(0, 1.2, "O1")],
      "O5": [{"type": "screen", "from": 0.85, "to": 1.4, "face": "X1"}], "O2": [{"type": "screen", "from": 1.7, "to": 2.3, "face": "X5"}],
      "X2": [STANCE(0, 1.9, "O2"), STANCE(2.6, 4.6, "O1")]},
     [{"type": "near", "a": "X2", "b": "O5", "at": "stuck", "max": 1.6, "says": "X2 is on the roller"},
      {"type": "near", "a": "X2", "b": "O2", "at": "stuck", "max": 1.6, "says": "and on the screener too"}])
