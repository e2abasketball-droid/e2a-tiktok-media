#!/usr/bin/env python3
"""3-2 Zone V6: the three MANDATORY diagnostics (V6 brief part 15), built from the V6 play only (tactical/plays/zone32v6.json).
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
PLAY = json.load(open(os.path.join(T, "tactical", "plays", "zone32v6.json")))
PRE = 0.6
et = lambda t: round(t + PRE, 3)
CAM = {"A": {"type": "orbit", "target": [0.09, 6.0, 0.6], "dist": 20.5, "pitch": 44, "yaw": 0, "fov": 58},          # elevated, all ten
       "B": {"type": "orbit", "target": [-1.21, 3.93, 0.6], "dist": 11.9, "pitch": 48, "yaw": -20, "fov": 52},      # = V6 camera E (stable)
       "C": {"type": "orbit", "target": [-0.7, 2.2, 0.9], "dist": 9.2, "pitch": 58, "yaw": -24, "fov": 54}}         # scoring angle, fixed
NAMES = {"A": "32_zone_v6_diag_A_complete_play", "B": "32_zone_v6_diag_B_defensive_decision", "C": "32_zone_v6_diag_C_scoring_animation"}


def ep(key, a, b, slow_only=False, both=False, label="", ov=None, k=2):
    """a, b = engine window"""
    L = b - a
    shots = []
    at = 0.0
    if not slow_only:
        shots.append({"id": "real", "name": f"{key} real time", "at": at, "play": "P", "remap": [[0, a], [L, b]], "camera": [{"at": 0, "rig": CAM[key]}],
                      "ov3": ov or [], "screen": [{"type": "stamp", "text": f"{label} · 1.0x", "tone": "gold", "y": 110, "instant": True, "from": 0.0, "to": L}], "neutral": False})
        at += L
    if slow_only or both:
        shots.append({"id": "slow", "name": f"{key} slow", "at": at, "play": "P", "remap": [[0, a], [k * L, b]], "camera": [{"at": 0, "rig": CAM[key]}],
                      "ov3": ov or [], "screen": [{"type": "stamp", "text": f"{label} · x{1/k:g}", "tone": "gold", "y": 110, "instant": True, "from": 0.0, "to": k * L}], "neutral": False})
        at += k * L
    return {"episode": {"id": f"zone32v6-diag-{key}", "title": NAMES[key], "fps": 30, "voice": "iq02/voice.mix.wav", "tail": 0.0, "autoSfx": False,
                        "pinV2": True, "env": "cinema", "athleteRenderer": "v33", "words": [{"word": " ", "text": " ", "start": at - 0.05, "end": at - 0.02}],
                        "shots": shots, "plays": {"P": PLAY}}}, at


if __name__ == "__main__":
    out = os.path.join(D, "diag")
    os.makedirs(out, exist_ok=True)
    dur = PLAY["duration"]
    bp = lambda s, d, a, b: {"type": "ballPath", "src": s, "dst": d, "color": "#FFFFFF", "draw": 0.25, "from": a, "to": b}
    passes = [e for e in PLAY["ball"] if e["type"] == "pass"]
    ballov = [bp(e["from"], e["to"], round(2 * (e["t0"] - 0.0) - 0.1, 2), round(2 * (e["t1"]) + 0.8, 2)) for e in passes]
    specs = {"A": ep("A", et(1.0), dur, both=True, label="A · COMPLETE PLAY"),
             "B": ep("B", et(2.45), et(3.9), both=True, label="B · DEFENSIVE DECISION", k=3),
             "C": ep("C", et(3.2), dur, both=True, label="C · SCORING")}
    for k, (e, L) in specs.items():
        json.dump(e, open(os.path.join(out, f"{NAMES[k]}.json"), "w"))
        print(NAMES[k], round(L, 2), "s")
