#!/usr/bin/env python3
"""2-1-2 zone V2 diagnostics (owner brief 2026-11-30 17:19Z, P11), built from the validated V2 plays only.

  A  e2a-212v2-diagA-opening : the opening possession in ONE continuous camera (all ten): O1 with the ball, X2 holding
     his spot, the pass, the ball leaving O1's hands (O1_PASS_RELEASE), X2's reaction, O2's catch. Real time, then
     x0.5 with a closer elevated 3/4 view of X2 / O1 / O2. Only player pins (no graphic over the movement).
  B-E e2a-212v2-diag{B..E}-<read> : each read, real time, then the decision window at x0.5. One elevated camera.
  python3 tactical/episodes/zone212v2/_diag-zone212v2.py
"""
import json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
CAN = json.load(open(os.path.join(T, "tactical", "zone212v2", "e2a_zone212v2.json")))
PRE = CAN["coordinates"]["engine_offset_s"]
REL1 = CAN["common"]["o1_pass_release_owner_s"]
et = lambda t: round(t + PRE, 3)
WIDE = {"type": "orbit", "target": [0.0, 5.6, 0.6], "dist": 24.0, "pitch": 54, "yaw": 0, "fov": 58}
RIGHT34 = {"type": "orbit", "target": [-2.9, 7.0, 0.8], "dist": 15.5, "pitch": 46, "yaw": -18, "fov": 52}
READS = [("B", "shoot", 1, "SHOOT", 1.2), ("C", "dump", 2, "DUMP", 1.2), ("D", "middle", 3, "MIDDLE", 1.2), ("E", "kick", 4, "KICK", 2.2)]


def load(br):
    return json.load(open(os.path.join(T, "tactical", "plays", f"zone212v2-{br}.json")))


def stamp(text, a, b, y=110):
    return {"type": "stamp", "text": text, "tone": "gold", "y": y, "instant": True, "from": a, "to": b}


def pin(pid, text, a, b, tone="red"):
    return {"type": "pin", "player": pid, "text": text, "tone": tone, "from": a, "to": b}


def wrap(name, shots, play, tot):
    return {"episode": {"id": name, "title": name, "fps": 30, "voice": "iq02/voice.mix.wav", "tail": 0.0, "autoSfx": False, "pinV2": True, "env": "cinema",
                        "athleteRenderer": "v33", "words": [{"word": " ", "text": " ", "start": tot - 0.05, "end": tot - 0.02}], "shots": shots, "plays": {"P": play}}}


def diag_a():
    play = load("shoot")
    a, b = 0.0, et(1.95)                        # set -> O2's catch -> X2 closing (the shot itself is diagnostic B)
    L = b - a
    rl = et(REL1)                                # engine time of O1_PASS_RELEASE
    s0, s1 = 0.15, et(1.95)
    SL = 2 * (s1 - s0)
    loc = lambda te: 2 * (te - s0)
    shots = [{"id": "real", "name": "real time", "at": 0.0, "play": "P", "remap": [[0, a], [L, b]], "camera": [{"at": 0, "rig": WIDE}], "ov3": [],
              "screen": [stamp("DIAG A · OPENING · 1.0x", 0, L), pin("X2", "X2 HOLDS", 0.0, rl), pin("O1", "BALL", 0.0, rl, "gold"),
                         pin("X2", "REACTS", rl + 0.18, L)], "neutral": False},
             {"id": "slow", "name": "x0.5", "at": L, "play": "P", "remap": [[0, s0], [SL, s1]], "camera": [{"at": 0, "rig": RIGHT34}], "ov3": [],
              "screen": [stamp("DIAG A · OPENING · x0.5", 0, SL), pin("X2", "X2 HOLDS", 0.0, loc(rl)), stamp("BALL LEAVES O1", loc(rl), loc(rl) + 0.9, 200),
                         pin("X2", "REACTS", loc(rl + 0.18), SL)], "neutral": False}]
    return wrap("e2a-212v2-diagA-opening", shots, play, L + SL), L + SL


def diag_read(letter, br, n, name, slow_from):
    play = load(br)
    dur = play["duration"]
    L = dur
    sa = et(slow_from)
    SL = 2 * (dur - sa)
    lab = f"DIAG {letter} · READ {n} · {name}"
    shots = [{"id": "real", "name": "real time", "at": 0.0, "play": "P", "remap": [[0, 0.0], [L, dur]], "camera": [{"at": 0, "rig": WIDE}], "ov3": [],
              "screen": [stamp(f"{lab} · 1.0x", 0.0, L)], "neutral": False},
             {"id": "slow", "name": "x0.5", "at": L, "play": "P", "remap": [[0, sa], [SL, dur]], "camera": [{"at": 0, "rig": WIDE}], "ov3": [],
              "screen": [stamp(f"{lab} · x0.5", 0.0, SL)], "neutral": False}]
    return wrap(f"e2a-212v2-diag{letter}-{br}", shots, play, L + SL), L + SL


if __name__ == "__main__":
    out = os.path.join(D, "diag")
    os.makedirs(out, exist_ok=True)
    items = [diag_a()] + [diag_read(*r) for r in READS]
    for e, L in items:
        n = e["episode"]["id"]
        json.dump(e, open(os.path.join(out, f"{n}.json"), "w"))
        print(n, round(L, 2), "s")
