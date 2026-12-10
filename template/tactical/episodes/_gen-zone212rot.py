#!/usr/bin/env python3
"""E2A Basketball IQ - 2-1-2 ZONE ROTATIONS V1 (owner master brief 2026-12-05 00:07Z): edit.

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
PLAY = json.load(open(os.path.join(T, "tactical", "plays", "zone212rot.json")))
CAN = json.load(open(os.path.join(T, "tactical", "zone212rot", "E2A_212_RotationEvents.json")))
EV = CAN["events"]
GOLD, WHITE, RED = "#C9A24D", "#FFFFFF", "#E5483A"
DEF = ["X1", "X2", "X3", "X4", "X5"]
r3 = lambda x: round(x, 3)
CAM = {"type": "orbit", "target": [0.0, 4.75, 0.5], "dist": 20.5, "pitch": 52, "yaw": 90, "fov": 54}   # basket RIGHT
CAM_IN = {"type": "orbit", "target": [0.0, 4.75, 0.5], "dist": 22.0, "pitch": 52, "yaw": 90, "fov": 54}  # 0.8 s push-in

ttl = lambda lines, gold, fr, to, y=250, size=96, **kw: {"type": "title", "lines": lines, "gold": gold, "reveal": "mask", "from": r3(fr), "to": r3(to), "y": y, "size": size, **kw}
chip = lambda text, fr, to, tone="gold", y=330, size=56: {"type": "chip", "text": text, "tone": tone, "align": "center", "size": size, "from": r3(fr), "to": r3(to), "y": y}
pin = lambda p, text, fr, to, tone="gold", size=38: {"type": "pin", "player": p, "text": text, "tone": tone, "from": r3(fr), "to": r3(to), "size": size}
mk = lambda p, fr, to: {"type": "marker", "player": p, "team": "attack" if p[0] == "O" else "defense", "from": r3(fr), "to": r3(to)}
ring = lambda p, fr, to: {"type": "ring", "player": p, "color": GOLD, "pulse": False, "size": 1.05, "from": r3(fr), "to": r3(to)}
route = lambda p, t0, t1, fr, to: {"type": "route", "player": p, "t0": r3(t0), "t1": r3(t1), "color": GOLD, "width": 0.09, "trail": True, "from": r3(fr), "to": r3(to)}
link = lambda a, b, fr, to: {"type": "covLink", "a": a, "b": b, "color": GOLD, "from": r3(fr), "to": r3(to)}
paint = lambda fr, to: {"type": "glow", "at": [0.0, 3.1], "r": 2.4, "color": GOLD, "strength": 0.6, "from": r3(fr), "to": r3(to)}

HOOKS = {"A": ["STOP chasing the ball."], "B": ["Watch how five defenders move as one."], "C": ["This is what a connected zone looks like."]}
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
    if preview:  # composition length = last word end + tail, so clip the words to the preview window
        words = [{**x, "end": min(x["end"], preview - 0.05)} for x in words if x["start"] < preview - 0.2]
    E = {e["event_id"]: e for e in EV}
    mv = lambda eid, p: E[eid]["defender_moves"].get(p)
    ov3, screen = [], []

    # identity: defender markers all the way (white segmented rings), attackers' gold markers
    ov3 += [mk(p, 0.0, t_end + 0.2) for p in DEF]
    # E2A_ActiveZoneDefender: the gold ring is on whoever has the ball, from the release that sends it to him
    evs = list(E.values())
    for i, e in enumerate(evs):
        a = e["production_release_s"] + 0.15
        b = evs[i + 1]["production_release_s"] + 0.15 if i + 1 < len(evs) else t_end + 0.2
        ov3.append(ring(e["active_defender"], a, b))
    # E2A_ZoneShiftLines: on-ball defender + one supporting defender per pass, faded 0.5 s after the arrival
    for eid, e in E.items():
        for p in [e["active_defender"], SUPPORT[eid]]:
            m = mv(eid, p) if p else None
            if m and m["L"] >= 1.0:
                ov3.append(route(p, m["start"], m["end"], m["start"], m["end"] + 0.5))
    # E2A_PaintProtection: ball in a corner
    for eid in ("E02", "E06", "E08"):
        c = E[eid]["production_catch_s"]
        nxt = E["E%02d" % (int(eid[1:]) + 1)]["production_release_s"]
        ov3.append(paint(c - 0.1, nxt + 0.35))
    # connected shape: skip passes and the finish
    for eid in ("E07", "E09"):
        a, b = E[eid]["production_release_s"] + 0.2, E[eid]["production_catch_s"] + 1.2
        ov3 += [link("X1", "X2", a, b), link("X2", "X3", a + 0.06, b), link("X1", "X3", a + 0.12, b), link("X3", "X4", a + 0.18, b), link("X3", "X5", a + 0.24, b)]
    tset = E["E10"]["production_catch_s"] + 0.5
    ov3 += [link("X1", "X2", tset, t_end + 0.2), link("X2", "X3", tset + 0.06, t_end + 0.2), link("X1", "X3", tset + 0.12, t_end + 0.2),
            link("X3", "X4", tset + 0.18, t_end + 0.2), link("X3", "X5", tset + 0.24, t_end + 0.2)]

    # ---------------------------------------------------------------- text
    i0 = 0
    h_end = we(len(HOOKS[hook][0].split()) - 1)
    if hook == "A":
        screen.append({**ttl(["STOP", "CHASING THE BALL"], [0], 0.0, h_end + 0.25, 150, 100), "reveal": "block", "noOut": False})
    elif hook == "B":
        screen.append({**ttl(["FIVE DEFENDERS.", "ONE MOVE."], [1], 0.0, h_end + 0.25, 150, 92), "reveal": "block", "noOut": False})
    else:
        screen.append({**ttl(["A CONNECTED", "ZONE"], [1], 0.0, h_end + 0.25, 150, 100), "reveal": "block", "noOut": False})
    if not preview or preview > 3.0:
        try:
            ids = find(words, "Defend the space", 0.5)
            screen.append(ttl(["DEFEND THE SPACE"], [0], w(ids) - 0.05, we(ids + 2) + 0.4, 150, 92))
            z0 = we(ids + 2) + 0.45
        except KeyError:
            z0 = h_end + 0.3
        screen.append(chip("2–1–2 ZONE", z0, z0 + 1.8, "gold", 200, 60))
    try:
        k = find(words, "nearest guard steps out")
        screen.append(pin("X2", "CLOSE OUT", w(k + 2) - 0.05, E["E06"]["production_release_s"] + 0.3))
        k2 = find(words, "protects the middle")
        screen.append(pin("X1", "PROTECT THE MIDDLE", w(k2) - 0.05, max(E["E06"]["production_release_s"] + 0.3, we(k2 + 2) + 0.9)))
        k3 = find(words, "low defender closes out")
        screen.append(pin("X4", "CLOSE OUT", w(k3 + 2) - 0.05, E["E07"]["production_release_s"] + 0.2))
        k4 = find(words, "Reverse the ball")
        screen.append(chip("ROTATE TOGETHER", w(k4) - 0.05, E["E09"]["production_catch_s"] + 0.6, "gold", 200, 60))
        k5 = find(words, "All five move together", E["E08"]["production_catch_s"])
        screen.append(ttl(["MOVE TOGETHER"], [0], w(k5 + 2) - 0.1, t_end + 0.1, 150, 100))
    except KeyError:
        pass
    shot = {"id": "one", "name": "ONE continuous play, one camera, real time", "at": 0.0, "play": "P",
            "remap": [[0, 0.0], [t_end, t_end]], "camera": [{"at": 0, "rig": CAM_IN}, {"at": 0.8, "rig": CAM, "ease": "inOut"}],
            "ov3": ov3, "screen": screen}
    kw = ["STOP", "space.", "wing:", "steps", "out,", "middle.", "corner?", "closes", "across.", "Reverse", "Skip", "five", "together.", "one.", "connected"]
    ep = {"id": f"E2A_212_Zone_Defense_Rotations_v1_{hook}", "title": "HOW THE 2-1-2 ZONE ROTATES", "fps": 30, "voice": voice,
          "tail": r3(max(0.0, t_end - words[-1]["end"])), "autoSfx": False, "pinV2": True, "env": "cinema", "athleteRenderer": "v33",
          "words": words, "subtitleBlock": True, "subtitleCommas": True, "subtitleY": 480, "keywords": kw, "gradeBottom": 0.0,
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
    words = [{**x, "text": ("2-1-2" + x["text"][11:]) if x["text"].lower().startswith("two-one-two") else x["text"]} for x in words]
    json.dump(build(words, a.voice, a.music, a.hook, a.preview), open(a.out, "w"))
    print("props", a.out)
