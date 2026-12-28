#!/usr/bin/env python3
"""Double Pin diagnostics, built from the three validated reads only. ONE props file with one stamped section per read:
full possession at 1.0x, one stable elevated camera, NO tactical graphics (continuous-animation / ball-ownership test).
  python3 tactical/episodes/dpin/_diag-dpin.py   -> tactical/episodes/dpin/diag/dpin-diagnostics.json + cuts.json"""
import json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
r3 = lambda x: round(x, 3)
orb = lambda tg, dist, pitch, yaw=0, fov=56: {"type": "orbit", "target": [tg[0], tg[1], 0.6], "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
WIDE = orb([0.0, 5.4], 21.5, 56, 0, 56)
stamp = lambda text, a, b, y=110: {"type": "stamp", "text": text, "tone": "gold", "y": y, "instant": True, "from": r3(a), "to": r3(b)}

shots, cuts, t, plays = [], [], 0.0, {}
for k in ("shooter", "over", "seal"):
    P = json.load(open(os.path.join(T, "tactical", "plays", f"dpin-{k}.json")))
    V = json.load(open(os.path.join(D, "validation", f"dpin-{k}-validation.json")))
    assert V["verdict"] == "PASS", k
    plays[k] = P
    L = P["duration"]
    shots.append({"id": k, "name": f"{k} full possession 1.0x", "at": r3(t), "play": k, "remap": [[0, 0.0], [L, L]], "camera": [{"at": 0, "rig": WIDE}],
                  "ov3": [], "screen": [stamp(f"DIAG · READ {k.upper()} · 1.0x · NO GRAPHICS", 0, L)], "neutral": False})
    cuts.append((k, r3(t), r3(t + L)))
    t += L
ep = {"episode": {"id": "dpin-diagnostics", "title": "dpin diagnostics", "fps": 30, "voice": "iq02/voice.mix.wav", "tail": 0.0, "autoSfx": False,
                  "pinV2": True, "env": "cinema", "athleteRenderer": "v33", "words": [{"word": " ", "text": " ", "start": t - 0.05, "end": t - 0.02}],
                  "shots": shots, "plays": plays}}
os.makedirs(os.path.join(D, "diag"), exist_ok=True)
json.dump(ep, open(os.path.join(D, "diag", "dpin-diagnostics.json"), "w"))
json.dump({"cuts": cuts, "total": r3(t)}, open(os.path.join(D, "diag", "cuts.json"), "w"), indent=1)
print(cuts, round(t, 2))
