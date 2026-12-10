#!/usr/bin/env python3
"""3-2 Zone IQ V5.0: the five MANDATORY diagnostics (brief part 35), built from the canonical play only.
No narration, no graphics except one label stamp, no cuts inside a pass. Cameras = grid search (scripts/fit-search.mts).
  32_zone_initial_alignment     overhead (V6 family, centred): alignment + first pass + the zone shift, real time
  32_zone_high_post_entry       fixed oblique on O2, O5, X1, X2, X5: flash, entry pass, catch, threat; real time then x0.5
  32_zone_help_rotation         fixed oblique on O5, X5, O4, X3 and the rim: commitment, cut, pass, finish; real time then x0.5
  32_zone_full_scoring_action   overhead, the whole possession, real time, all ten players
  32_zone_ball_continuity       elevated wide camera, whole possession at x0.5 with the ball's path drawn for each pass
  python3 tactical/episodes/zone32iq/_diag-zone32iq.py
"""
import json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
PLAY = json.load(open(os.path.join(T, "tactical", "plays", "zone32iq.json")))
PRE = 0.6
et = lambda t: round(t + PRE, 3)
OVER = {"type": "orbit", "target": [0.0, 8.4, 0.6], "dist": 19.0, "pitch": 10, "yaw": 0, "fov": 74}   # V6 overhead family, centred
CAM = {"alignment": OVER, "full": OVER,
       "entry": {"type": "orbit", "target": [2.12, 5.25, 0.0], "dist": 12.0, "pitch": 56, "yaw": -30, "fov": 52},
       "help": {"type": "orbit", "target": [-1.26, 3.84, 0.0], "dist": 12.75, "pitch": 56, "yaw": -30, "fov": 52},
       "ball": {"type": "orbit", "target": [0.09, 6.54, 0.6], "dist": 20.5, "pitch": 44, "yaw": 0, "fov": 58}}
NAMES = {"alignment": "32_zone_initial_alignment", "entry": "32_zone_high_post_entry", "help": "32_zone_help_rotation",
         "full": "32_zone_full_scoring_action", "ball": "32_zone_ball_continuity"}


def ep(key, a, b, slow_only=False, both=False, label="", ov=None):
    """a, b = engine window"""
    L = b - a
    shots = []
    at = 0.0
    if not slow_only:
        shots.append({"id": "real", "name": f"{key} real time", "at": at, "play": "P", "remap": [[0, a], [L, b]], "camera": [{"at": 0, "rig": CAM[key]}],
                      "ov3": ov or [], "screen": [{"type": "stamp", "text": f"{label} · 1.0x", "tone": "gold", "y": 110, "instant": True, "from": 0.0, "to": L}], "neutral": False})
        at += L
    if slow_only or both:
        shots.append({"id": "slow", "name": f"{key} x0.5", "at": at, "play": "P", "remap": [[0, a], [2 * L, b]], "camera": [{"at": 0, "rig": CAM[key]}],
                      "ov3": ov or [], "screen": [{"type": "stamp", "text": f"{label} · x0.5", "tone": "gold", "y": 110, "instant": True, "from": 0.0, "to": 2 * L}], "neutral": False})
        at += 2 * L
    return {"episode": {"id": f"zone32iq-diag-{key}", "title": NAMES[key], "fps": 30, "voice": "iq02/voice.mix.wav", "tail": 0.0, "autoSfx": False,
                        "pinV2": True, "env": "cinema", "athleteRenderer": "v33", "words": [{"word": " ", "text": " ", "start": at - 0.05, "end": at - 0.02}],
                        "shots": shots, "plays": {"P": PLAY}}}, at


if __name__ == "__main__":
    out = os.path.join(D, "diag")
    os.makedirs(out, exist_ok=True)
    dur = PLAY["duration"]
    bp = lambda s, d, a, b: {"type": "ballPath", "src": s, "dst": d, "color": "#FFFFFF", "draw": 0.25, "from": a, "to": b}
    passes = [e for e in PLAY["ball"] if e["type"] == "pass"]
    ballov = [bp(e["from"], e["to"], round(2 * (e["t0"] - 0.0) - 0.1, 2), round(2 * (e["t1"]) + 0.8, 2)) for e in passes]
    specs = {"alignment": ep("alignment", 0.0, et(2.0), label="1 · ALIGNMENT"),
             "entry": ep("entry", et(0.9), et(3.3), both=True, label="2 · HIGH-POST ENTRY"),
             "help": ep("help", et(2.3), dur, both=True, label="3 · HELP ROTATION"),
             "full": ep("full", 0.0, dur, label="4 · FULL ACTION"),
             "ball": ep("ball", 0.0, dur, slow_only=True, label="5 · BALL", ov=ballov)}
    for k, (e, L) in specs.items():
        json.dump(e, open(os.path.join(out, f"{NAMES[k]}.json"), "w"))
        print(NAMES[k], round(L, 2), "s")
