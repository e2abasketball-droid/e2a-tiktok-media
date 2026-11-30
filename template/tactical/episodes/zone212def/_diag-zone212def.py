#!/usr/bin/env python3
"""2-1-2 zone DEFENSE V1 diagnostics (owner brief 2026-11-30 19:23Z), built from the ONE validated possession
(tactical/plays/zone212def.json). Stable continuous cameras, no narration, one label stamp, real time then x0.5.
  python3 tactical/episodes/zone212def/_diag-zone212def.py -> diag/<name>.json (render: _render-diag.sh)
"""
import json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
PLAY = json.load(open(os.path.join(T, "tactical", "plays", "zone212def.json")))
MK = PLAY["marks"]
WIDE = {"type": "orbit", "target": [0.0, 4.8, 0.6], "dist": 22.0, "pitch": 56, "yaw": 0, "fov": 58}
cam = lambda tx, ty, d, p, y: {"type": "orbit", "target": [tx, ty, 0.9], "dist": d, "pitch": p, "yaw": y, "fov": 52}
# name, label, real window (engine s), slow window, camera for the slow part
DIAGS = [("e2a-212-defense-formation", "FORMATION", (0.0, 4.0), (2.8, 4.0), WIDE),
         ("e2a-212-defense-first-pass", "FIRST PASS · MOVE ON THE PASS", (3.0, 6.0), (3.7, 5.6), cam(-1.6, 6.2, 15, 52, -15)),
         ("e2a-212-defense-wing", "BALL ON THE WING", (4.0, 6.4), (4.0, 6.0), cam(-1.5, 4.8, 16, 50, -25)),
         ("e2a-212-defense-corner", "BALL IN THE CORNER · CUTTER", (6.2, 9.2), (6.3, 8.9), cam(-3.2, 2.6, 14, 58, -55)),
         ("e2a-212-defense-high-post", "HIGH POST FLASH · DENIED", (8.9, 12.2), (9.8, 11.9), cam(-1.0, 5.4, 12, 56, -30)),
         ("e2a-212-defense-reversal", "REVERSAL · CLOSEOUT LEFT", (12.1, 15.9), (14.0, 15.9), cam(2.6, 6.8, 13, 58, 25)),
         ("e2a-212-defense-rebound", "SHOT · BOX OUT · REBOUND", (15.5, 19.1), (15.6, 18.4), cam(0.6, 3.6, 15, 60, 0))]


def stamp(text, a, b):
    return {"type": "stamp", "text": text, "tone": "gold", "y": 110, "instant": True, "from": a, "to": b}


def ep(name, label, real, slow, cslow):
    L = real[1] - real[0]
    SL = 2 * (slow[1] - slow[0])
    shots = [{"id": "real", "name": "real time", "at": 0.0, "play": "P", "remap": [[0, real[0]], [L, real[1]]], "camera": [{"at": 0, "rig": WIDE}], "ov3": [],
              "screen": [stamp(f"{label} · 1.0x", 0, L)], "neutral": False},
             {"id": "slow", "name": "x0.5", "at": L, "play": "P", "remap": [[0, slow[0]], [SL, slow[1]]], "camera": [{"at": 0, "rig": cslow}], "ov3": [],
              "screen": [stamp(f"{label} · x0.5", 0, SL)], "neutral": False}]
    tot = L + SL
    return {"episode": {"id": name, "title": name, "fps": 30, "voice": "iq02/voice.mix.wav", "tail": 0.0, "autoSfx": False, "pinV2": True, "env": "cinema",
                        "athleteRenderer": "v33", "words": [{"word": " ", "text": " ", "start": tot - 0.05, "end": tot - 0.02}], "shots": shots, "plays": {"P": PLAY}}}, tot


if __name__ == "__main__":
    out = os.path.join(D, "diag")
    os.makedirs(out, exist_ok=True)
    for d in DIAGS:
        e, L = ep(*d)
        json.dump(e, open(os.path.join(out, f"{d[0]}.json"), "w"))
        print(d[0], round(L, 2), "s")
