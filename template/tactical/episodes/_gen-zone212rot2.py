#!/usr/bin/env python3
"""E2A Basketball IQ - 2-1-2 ZONE ROTATIONS V2 (owner brief 2026-12-05 10:35Z, opening hook + clarity): edit.

Same engine, same choreography as V1 (tactical/specs/_gen-zone212rot.py --id zone212rot2, re-timed to the V2 take).
V2 changes: closer camera for the whole reel (one orbit, no zoom back), E2A_ZoneFormationReveal (2 / 1 / 2 floor groups that
track the real players), the first pass drawn (ball path) with the active defender's floor arrow vs thinner support lines
(E2A_ZoneResponsibilityVisualizer), smaller headline, ring crossfade between active defenders.

V1 notes:

ONE shot, ONE camera, REAL TIME from frame 0 to the end: video time = play time (tactical/plays/zone212rot.json). No
slow motion, rewind, freeze, replay or cut. The narration words decide WHEN things are lit, never where players go.

Graphics vocabulary (max two families at once, all world-anchored on the real defenders):
  E2A_ActiveZoneDefender  gold ring under the defender who takes the ball (moves with the ball)
  E2A_ZoneShiftLines      thin gold floor routes of the on-ball defender + ONE supporting defender, faded after the move
  E2A_PaintProtection     soft gold light on the paint when the ball is in a corner (low opacity, under the players)
  connected shape         thin gold links between the five defenders on the skip passes and at the end (ROTATE TOGETHER)
Text: hook title, small 2-1-2 ZONE chip, CLOSE OUT / PROTECT THE MIDDLE pins, ROTATE TOGETHER, MOVE TOGETHER; word
subtitles in the stands area (top), never over the court.

  python3 tactical/episodes/_gen-zone212rot.py --hook A|B|C --words <words.json> --voice <mix.wav> --out props.json
         [--preview 4.0]   (hook previews: first N seconds only)
"""
import argparse, json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PLAY = json.load(open(os.path.join(T, "tactical", "plays", "zone212rot2.json")))
CAN = json.load(open(os.path.join(T, "tactical", "zone212rot2", "E2A_212_RotationEvents.json")))
EV = CAN["events"]
GOLD, WHITE, RED = "#C9A24D", "#FFFFFF", "#E5483A"
DEF = ["X1", "X2", "X3", "X4", "X5"]
r3 = lambda x: round(x, 3)
CAM = {"type": "orbit", "target": [0.0, 4.6, 0.5], "dist": 18.0, "pitch": 58, "yaw": 90, "fov": 54}    # basket RIGHT, V2: ~15 % closer
CAM_IN = {"type": "orbit", "target": [0.0, 4.6, 0.5], "dist": 19.0, "pitch": 58, "yaw": 90, "fov": 54}  # 0.8 s gentle push-in

ttl = lambda lines, gold, fr, to, y=250, size=96, **kw: {"type": "title", "lines": lines, "gold": gold, "reveal": "mask", "from": r3(fr), "to": r3(to), "y": y, "size": size, **kw}
chip = lambda text, fr, to, tone="gold", y=330, size=56: {"type": "chip", "text": text, "tone": tone, "align": "center", "size": size, "from": r3(fr), "to": r3(to), "y": y}
pin = lambda p, text, fr, to, tone="gold", size=38: {"type": "pin", "player": p, "text": text, "tone": tone, "from": r3(fr), "to": r3(to), "size": size}
mk = lambda p, fr, to: {"type": "marker", "player": p, "team": "attack" if p[0] == "O" else "defense", "from": r3(fr), "to": r3(to)}
ring = lambda p, fr, to: {"type": "ring", "player": p, "color": GOLD, "pulse": False, "size": 1.05, "from": r3(fr), "to": r3(to)}
route = lambda p, t0, t1, fr, to: {"type": "route", "player": p, "t0": r3(t0), "t1": r3(t1), "color": GOLD, "width": 0.09, "trail": True, "from": r3(fr), "to": r3(to)}
link = lambda a, b, fr, to: {"type": "covLink", "a": a, "b": b, "color": GOLD, "from": r3(fr), "to": r3(to)}
paint = lambda fr, to: {"type": "glow", "at": [0.0, 3.1], "r": 2.4, "color": GOLD, "strength": 0.6, "from": r3(fr), "to": r3(to)}

HOOKS = {"A": "One pass. Watch the whole zone shift.", "B": "Stop watching the ball. Watch the defense.", "C": "Five defenders. One connected system."}
PALE = "#EFE3C2"
sroute = lambda p, t0, t1, fr, to: {**route(p, t0, t1, fr, to), "color": PALE, "width": 0.05}
arrow = lambda p, t0, t1, fr, to: {"type": "arrow3d", "player": p, "t0": r3(t0), "t1": r3(t1), "color": GOLD, "width": 0.16, "h": 0.05, "draw": 0.45, "consume": True, "from": r3(fr), "to": r3(to)}
formation = lambda fr, to, stagger=0.13: {"type": "formation", "groups": [{"ids": ["X1", "X2"], "label": "2"}, {"ids": ["X3"], "label": "1"}, {"ids": ["X5", "X4"], "label": "2"}], "stagger": stagger, "yaw": 90, "color": GOLD, "band": 1.3, "labelSize": 1.0, "from": r3(fr), "to": r3(to)}
ballpath = lambda a, b, fr, to: {"type": "ballPath", "src": a, "dst": b, "color": "#FFE3A3", "draw": 0.35, "from": r3(fr), "to": r3(to)}
shape = lambda a, b: [link("X1", "X2", a, b), link("X2", "X3", a + 0.06, b), link("X1", "X3", a + 0.12, b), link("X3", "X4", a + 0.18, b), link("X3", "X5", a + 0.24, b)]
SUPPORT = {"E01": "X2", "E02": "X3", "E03": None, "E04": "X1", "E05": "X1", "E06": "X3", "E07": "X2", "E08": "X3", "E09": "X1", "E10": None}


def find(words, phrase, after=0.0):
    """start index of the first occurrence of `phrase` (normalised) at or after time `after`"""
    n = lambda s: "".join(c for c in s.lower() if c.isalnum())
    ph = [n(x) for x in phrase.split()]
    for i in range(len(words) - len(ph) + 1):
        if words[i]["start"] >= after - 1e-6 and [n(w["text"]) for w in words[i:i + len(ph)]] == ph:
            return i
    raise KeyError(phrase)


def build(words, voice, music, hook, preview=None):
    w = lambda i: words[i]["start"]
    we = lambda i: words[i]["end"]
    END = PLAY["duration"]
    t_end = r3(preview or END)
    allw = words
    if preview:  # composition length = last word end + tail, so clip the words to the preview window
        words = [{**x, "end": min(x["end"], preview - 0.05)} for x in words if x["start"] < preview - 0.2]
    E = {e["event_id"]: e for e in EV}
    mv = lambda eid, p: E[eid]["defender_moves"].get(p)
    rel = lambda eid: E[eid]["production_release_s"]
    cat = lambda eid: E[eid]["production_catch_s"]
    fw = lambda ph, after=0.0: find(allw, ph, after)
    ov3, screen = [], []

    # identity: defender markers all the way
    ov3 += [mk(p, 0.0, t_end + 0.2) for p in DEF]

    # ---------------------------------------------------------------- OPENING (0-4 s): one pass, the whole zone shifts
    hw = HOOKS[hook].split()
    if hook == "A":      # formation first, then the pass, then the response
        f0, f1, bp0, links0 = 0.12, cat("E01") + 0.75, rel("E01") - 0.4, cat("E01") + 0.45
    elif hook == "B":    # the ball first ("stop watching the ball"), then the defence lights up on "Watch the defense"
        f0, f1, bp0, links0 = allw[fw("Watch the defense")]["start"] - 0.05, cat("E01") + 1.2, 0.15, cat("E01") + 0.9
    else:                # the five defenders first ("five defenders"), the connection on "connected"
        f0, f1, bp0, links0 = 0.12, cat("E01") + 0.6, rel("E01") - 0.3, allw[fw("connected")]["start"] - 0.1
    ov3.append(formation(f0, f1))
    ov3.append(ballpath("O1", "O2", bp0, cat("E01") + 0.25))
    ov3 += shape(links0, 3.45)

    # E2A_ZoneResponsibilityVisualizer: gold ring on the on-ball defender (crossfades to the next one), gold floor arrow for
    # the active defender's move, thin pale lines for supporting defenders that really move (>= 1 m)
    evs = list(E.values())
    for i, e in enumerate(evs):
        a = e["production_release_s"] + 0.1
        b = evs[i + 1]["production_release_s"] + 0.3 if i + 1 < len(evs) else t_end + 0.2
        ov3.append(ring(e["active_defender"], a, b))
    for eid, e in E.items():
        m = mv(eid, e["active_defender"])
        if m and m["L"] >= 1.0:
            ov3.append(arrow(e["active_defender"], m["start"], m["end"], m["start"], m["end"] + 0.45))
        for p in e["supporting_defenders"]:
            m = mv(eid, p)
            if m and m["L"] >= 1.0 and (p == SUPPORT.get(eid) or eid == "E01"):
                ov3.append(sroute(p, m["start"], m["end"], m["start"], m["end"] + 0.4))
    # E2A_PaintProtection: ball in a corner (where the back line really protects the rim)
    for eid in ("E02", "E06", "E08"):
        nxt = E["E%02d" % (int(eid[1:]) + 1)]["production_release_s"]
        ov3.append(paint(cat(eid) - 0.1, nxt + 0.35))
    # connected shape on the skip passes and at the finish
    for eid in ("E07", "E09"):
        ov3 += shape(rel(eid) + 0.2, cat(eid) + 1.2)
    ov3 += shape(cat("E10") + 0.5, t_end + 0.2)

    # ---------------------------------------------------------------- text (short, small, above the court)
    TY, TS = 150, 84
    h_mid = fw(hw[0] + " " + hw[1])  # first two words
    if hook == "A":
        k = fw("Watch the whole zone shift")
        screen.append({**ttl(["ONE PASS."], [0], allw[0]["start"] - 0.05, allw[k]["start"] + 0.1, TY, TS), "reveal": "block"})
        screen.append(ttl(["WHOLE ZONE SHIFTS."], [0], allw[k + 2]["start"], 3.35, TY, TS))
    elif hook == "B":
        k = fw("Watch the defense")
        screen.append({**ttl(["STOP WATCHING", "THE BALL."], [0], allw[0]["start"] - 0.05, allw[k]["start"] + 0.05, TY, 76), "reveal": "block"})
        screen.append(ttl(["WATCH THE DEFENSE."], [2] if False else [0], allw[k]["start"], 3.35, TY, TS))
    else:
        k = fw("One connected system")
        screen.append({**ttl(["FIVE DEFENDERS."], [0], allw[0]["start"] - 0.05, allw[k]["start"] + 0.05, TY, TS), "reveal": "block"})
        screen.append(ttl(["ONE CONNECTED", "SYSTEM."], [0], allw[k]["start"], 3.35, TY, 76))
    screen.append(chip("2–1–2 ZONE", 3.4, rel("E05") + 0.2, "gold", 200, 52))
    try:
        k1 = fw("low defender steps out")
        screen.append(pin("X5", "STEPS OUT", allw[k1 + 2]["start"] - 0.05, rel("E03") + 0.2))
        k2 = fw("nearest guard closes")
        k3 = fw("the middle protects")
        screen.append(pin("X2", "CLOSE OUT", allw[k2 + 2]["start"] - 0.05, allw[k3 + 1]["start"] - 0.1))   # never together with X3's pin
        screen.append(pin("X3", "PROTECT THE MIDDLE", allw[k3 + 1]["start"] - 0.05, rel("E06") + 0.2))
        k4 = fw("Other corner?")
        screen.append(pin("X4", "STEPS OUT", allw[k4 + 1]["start"] + 0.1, rel("E07") + 0.2))
        k5 = fw("Reverse the ball")
        screen.append(chip("ROTATE TOGETHER", allw[k5]["start"] - 0.05, cat("E09") + 0.4, "gold", 200, 52))
        k6 = fw("adjusts together.")
        screen.append(ttl(["MOVE TOGETHER"], [0], allw[k6 + 1]["start"] - 0.1, t_end + 0.1, TY, 92))
    except KeyError:
        pass
    screen = [x for x in screen if x["from"] < t_end]
    shot = {"id": "one", "name": "ONE continuous play, one camera, real time", "at": 0.0, "play": "P",
            "remap": [[0, 0.0], [t_end, t_end]], "camera": [{"at": 0, "rig": CAM_IN}, {"at": 0.8, "rig": CAM, "ease": "inOut"}],
            "ov3": ov3, "screen": screen}
    kw = ["One", "pass.", "zone", "shift.", "corner,", "steps", "out.", "recovers.", "wing,", "closes,", "middle", "protects.", "corner?",
          "across.", "Reverse", "together.", "Stop", "defense.", "Five", "connected"]
    ep = {"id": f"E2A_212_Zone_Defense_Rotations_v2_{hook}", "title": "HOW THE 2-1-2 ZONE ROTATES", "fps": 30, "voice": voice,
          "tail": r3(max(0.0, t_end - words[-1]["end"])), "autoSfx": False, "pinV2": True, "env": "cinema", "athleteRenderer": "v33",
          "words": words, "subtitleBlock": True, "subtitleCommas": True, "subtitleY": 400, "subtitleHide": [[0.0, 3.45]], "keywords": kw, "gradeBottom": 0.0,
          "shots": [shot], "plays": {"P": PLAY}}
    if music:
        ep["music"] = {"src": music, "volume": 1}
    return {"episode": ep}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--hook", default="A")
    ap.add_argument("--words", required=True)
    ap.add_argument("--voice", required=True)
    ap.add_argument("--music")
    ap.add_argument("--preview", type=float)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    words = json.load(open(a.words))
    json.dump(build(words, a.voice, a.music, a.hook, a.preview), open(a.out, "w"))
    print("props", a.out)
