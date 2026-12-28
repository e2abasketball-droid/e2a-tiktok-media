#!/usr/bin/env python3
"""2-1-2 ZONE ROTATIONS V1 diagnostics. From the ONE play tactical/plays/zone212rot.json (spec _gen-zone212rot.py).
  proof   E2A_212_ReferenceMotionProof: the whole sequence, one fixed near-overhead camera, real time, no narration,
          no music, only small player labels (to compare with the reference)
  tac     the same sequence from the tactical three-quarter camera planned for the master (camera check)
  python3 tactical/episodes/zone212rot/_diag-zone212rot.py
"""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
PLAY = json.load(open(os.path.join(T, "tactical", "plays", "zone212rot.json")))
END = PLAY["duration"]
cam = lambda tx, ty, tz, d, p, y, fov=50: {"type": "orbit", "target": [tx, ty, tz], "dist": d, "pitch": p, "yaw": y, "fov": fov}
OVER = cam(0.0, 4.4, 0.0, 22.0, 6, 90, 54)     # near-overhead, basket on the RIGHT like the reference
TAC = cam(0.0, 4.0, 0.5, 19.0, 52, 90, 54)     # master camera: elevated three-quarter from the sideline, basket right


def ep(name, rig, labels):
    ov3 = [{"type": "pin", "player": p, "text": p, "tone": "red" if p[0] == "X" else "white", "from": 0, "to": END, "size": 34} for p in labels]
    shot = {"id": "s0", "name": "s0", "at": 0.0, "play": "P", "remap": [[0, 0.0], [END, END]], "camera": [{"at": 0, "rig": rig}],
            "ov3": [], "screen": ov3, "neutral": False}
    return {"episode": {"id": name, "title": name, "fps": 30, "voice": "iq02/voice.mix.wav", "tail": 0.0, "autoSfx": False, "pinV2": True,
                        "env": "cinema", "athleteRenderer": "v33", "words": [{"word": " ", "text": " ", "start": END - 0.05, "end": END - 0.02}],
                        "shots": [shot], "plays": {"P": PLAY}}}


ALL = ["X1", "X2", "X3", "X4", "X5", "O1", "O2", "O3", "O4", "O5"]
for name, rig, lab in (("E2A_212_ReferenceMotionProof", OVER, ALL), ("e2a-212rot-tac-camera", TAC, [])):
    json.dump(ep(name, rig, lab), open(os.path.join(D, "diag", name + ".json"), "w"))
    print(name, END)
