#!/usr/bin/env python3
"""2-1-2 zone (owner brief 2026-11-30 15:27Z, STAGE 4): the four basketball diagnostics, one per read, built from the
validated branch plays only (tactical/plays/zone212-<read>.json). No narration, no graphics except one label stamp,
one continuous elevated tactical camera (all ten players visible), no cuts inside a pass: the whole possession at real
time, then the decision window at x0.5.
  python3 tactical/episodes/zone212/_diag-zone212.py
"""
import json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
PRE = 0.6
et = lambda t: round(t + PRE, 3)
CAM = {"type": "orbit", "target": [0.0, 4.6, 0.6], "dist": 23.0, "pitch": 52, "yaw": 0, "fov": 58}
READS = [("shoot", 1, "SHOOT", 0.6), ("dump", 2, "DUMP", 0.6), ("middle", 3, "MIDDLE", 0.6), ("kick", 4, "KICK", 0.6)]


def ep(br, n, name, slow_from):
    play = json.load(open(os.path.join(T, "tactical", "plays", f"zone212-{br}.json")))
    dur = play["duration"]
    a, b = 0.0, dur
    L = b - a
    sa = et(slow_from)
    SL = 2 * (b - sa)
    lab = f"READ {n} · {name}"
    shots = [{"id": "real", "name": "real time", "at": 0.0, "play": "P", "remap": [[0, a], [L, b]], "camera": [{"at": 0, "rig": CAM}], "ov3": [],
              "screen": [{"type": "stamp", "text": f"{lab} · 1.0x", "tone": "gold", "y": 110, "instant": True, "from": 0.0, "to": L}], "neutral": False},
             {"id": "slow", "name": "x0.5", "at": L, "play": "P", "remap": [[0, sa], [SL, b]], "camera": [{"at": 0, "rig": CAM}], "ov3": [],
              "screen": [{"type": "stamp", "text": f"{lab} · x0.5", "tone": "gold", "y": 110, "instant": True, "from": 0.0, "to": SL}], "neutral": False}]
    tot = L + SL
    return {"episode": {"id": f"zone212-diag-{br}", "title": f"e2a-212-read{n}-{br}", "fps": 30, "voice": "iq02/voice.mix.wav", "tail": 0.0, "autoSfx": False,
                        "pinV2": True, "env": "cinema", "athleteRenderer": "v33", "words": [{"word": " ", "text": " ", "start": tot - 0.05, "end": tot - 0.02}],
                        "shots": shots, "plays": {"P": play}}}, tot


if __name__ == "__main__":
    out = os.path.join(D, "diag")
    os.makedirs(out, exist_ok=True)
    for br, n, name, sf in READS:
        e, L = ep(br, n, name, sf)
        json.dump(e, open(os.path.join(out, f"e2a-212-read{n}-{br}.json"), "w"))
        print(f"e2a-212-read{n}-{br}", round(L, 2), "s")
