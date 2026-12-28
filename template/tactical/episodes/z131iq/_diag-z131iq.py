#!/usr/bin/env python3
"""1-3-1 Zone IQ: the three MANDATORY diagnostics (brief section 11), built from the canonical plays only.
  A  full possession: one continuous elevated overhead camera, all ten players, no cuts, no effects, real time only
  B  Read A (corner): one fixed elevated camera with O2, X5, X4 (closing defender), O3 (passer), the corner and the basket;
     real time, then the same camera at x0.5 (labelled)
  C  Read B (inside): one fixed camera with X5 leaving, O5 moving to the rim, X3 / X4 / X2, the passing lane, the finish
Cameras = grid search (scripts/fit-search.mts) over the whole play window with those players. Writes diag/diag-{A,B,C}.json.
  python3 tactical/episodes/z131iq/_diag-z131iq.py
"""
import json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
load = lambda b: json.load(open(os.path.join(T, "tactical", "plays", f"z131iq-{b}.json")))
CAM = {"A": {"type": "orbit", "target": [-0.1, 8.6, 0.6], "dist": 19.5, "pitch": 10, "yaw": 0, "fov": 74},   # V6 tactical overhead family (a 27.5 m camera showed two light pools on the floor)
       "B": {"type": "orbit", "target": [-2.47, 4.56, 0.0], "dist": 18.25, "pitch": 40, "yaw": -20, "fov": 50},
       "C": {"type": "orbit", "target": [-1.13, 6.4, 0.0], "dist": 17.75, "pitch": 44, "yaw": -10, "fov": 50}}


def ep(name, title, play, slow, label):
    dur = play["duration"]
    shots = [{"id": "diag-real", "name": f"{title} real time", "at": 0.0, "play": "P", "remap": [[0, 0.0], [dur, dur]],
              "camera": [{"at": 0, "rig": CAM[name]}], "ov3": [],
              "screen": [{"type": "stamp", "text": label, "tone": "gold", "y": 110, "instant": True, "from": 0.0, "to": dur}], "neutral": False}]
    if slow:
        shots.append({"id": "diag-slow", "name": f"{title} x0.5", "at": dur, "play": "P", "remap": [[0, 0.0], [2 * dur, dur]],
                      "camera": [{"at": 0, "rig": CAM[name]}], "ov3": [],
                      "screen": [{"type": "stamp", "text": f"{label} · x0.5", "tone": "gold", "y": 110, "instant": True, "from": 0.0, "to": 2 * dur}], "neutral": False})
    total = dur * (3 if slow else 1)
    return {"episode": {"id": f"z131iq-diag-{name}", "title": title, "fps": 30, "voice": "iq02/voice.mix.wav", "tail": 0.0, "autoSfx": False,
                        "pinV2": True, "env": "cinema", "athleteRenderer": "v33", "words": [{"word": " ", "text": " ", "start": total - 0.05, "end": total - 0.02}],
                        "shots": shots, "plays": {"P": play}}}


if __name__ == "__main__":
    out = os.path.join(D, "diag")
    os.makedirs(out, exist_ok=True)
    specs = {"A": ("DIAGNOSTIC A full possession", load("corner"), False, "DIAG A · FULL POSSESSION · REAL TIME"),
             "B": ("DIAGNOSTIC B corner read", load("corner"), True, "DIAG B · READ A · X5 STAYS"),
             "C": ("DIAGNOSTIC C interior read", load("inside"), True, "DIAG C · READ B · X5 FLIES OUT")}
    for k, (title, play, slow, label) in specs.items():
        json.dump(ep(k, title, play, slow, label), open(os.path.join(out, f"diag-{k}.json"), "w"))
        print(k, round(play["duration"] * (3 if slow else 1), 2), "s")
