#!/usr/bin/env python3
"""frozen spans / shots / cuts of a z131iq props file for scripts/qc-floor-flicker.py"""
import json, sys
ep = json.load(open(sys.argv[1]))["episode"]
fr, sh, cuts, ex = [], [], [], []
for i, s in enumerate(ep["shots"]):
    end = ep["shots"][i + 1]["at"] if i + 1 < len(ep["shots"]) else s["at"] + 6
    sh.append([s["id"], s["at"], round(end, 3)]); cuts.append(s["at"]) if i else None
    for x in s["screen"]:
        if x["type"] == "scrim":            # the navy end card is dark by design: not a render failure
            ex.append([round(s["at"] + x["from"], 3), round(end + 1, 3)])
        if x["type"] == "freeze":
            fr.append([round(s["at"] + x["from"] + 0.1, 3), round(s["at"] + min(x["to"], end - s["at"]) - 0.1, 3)])
if ex:
    fr = [[a, min(b, ex[0][0] - 0.1)] for a, b in fr]
json.dump({"fps": 30, "frozen": [f for f in fr if f[1] - f[0] > 0.3], "shots": sh, "cuts": cuts, "exclude": ex}, open(sys.argv[2], "w"))
