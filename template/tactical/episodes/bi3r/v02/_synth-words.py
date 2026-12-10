#!/usr/bin/env python3
"""bi3r V02 animatic: synthetic word timings (no voice, 0 credits) with the same line keys and editorial gaps that
_voice-bi3r2.py will apply to the real take. Only for the animatic / tests; the final edit uses the real take."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(D, "script.json")))
KEYS = ["hook1", "hook2", "r1a", "r1b", "r2a", "r2s", "r2b", "r3a", "r3b", "close"]
sys.path.insert(0, D)
from gaps import GAP_AFTER  # noqa: E402
RATE = {"hook1": 1.0, "r1a": 1.12, "r2s": 1.25, "r3a": 1.12, "close": 1.08}
t, out = 0.12, []
for k, (_, text) in zip(KEYS, S["lines"]):
    for j, w in enumerate(text.split()):
        if k == "close" and j == 5:
            t += GAP_AFTER["close1"]
        kk = ("close1" if j < 5 else "close2") if k == "close" else k
        d = (0.13 + 0.052 * len(w.strip(".,!?"))) * RATE.get(k, 1.0)
        out.append({"text": w, "start": round(t, 3), "end": round(t + d, 3), "line": kk})
        t += d + (0.42 if w.endswith("...") else 0.22 if w.endswith((".", ",", "!")) else 0.04)
    t += GAP_AFTER.get(k, 0.0)
json.dump(out, open(sys.argv[1], "w"), indent=0)
print("voice end", round(out[-1]["end"], 2), "words", len(out))
