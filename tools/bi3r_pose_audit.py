#!/usr/bin/env python3
"""bi3r V02 pose audit (2026-12-06): reads scripts/pose-dump.mts output (all ten players) and flags the defect classes
seen in V01: leg splits (ankle-to-ankle > SPLIT m), low pelvis (< LOW m), pelvis acceleration spikes (> ACC m/s2),
body overlap (pelvis centres < GAP m, x-y). Exit 1 on any flag.
  python3 tools/bi3r_pose_audit.py pose.json [--json out.json]"""
import json, math, sys
SPLIT, LOW, ACC, GAP = 1.15, 0.72, 60.0, 0.5
d = json.load(open(sys.argv[1])); rows = d["rows"]; dt = 1.0 / d["fps"]
flags, worst = [], {}
ids = list(rows[0]["players"])
for i, r in enumerate(rows):
    P = r["players"]
    for k in ids:
        p = P[k]; a = p["ankle"]
        split = math.dist(a[0][:2], a[1][:2]); h = p["pelvis"][2]
        w = worst.setdefault(k, {"split": 0, "low": 9, "acc": 0})
        w["split"] = max(w["split"], round(split, 3)); w["low"] = min(w["low"], round(h, 3))
        if split > SPLIT: flags.append([round(r["t"], 3), k, "split", round(split, 2)])
        if h < LOW: flags.append([round(r["t"], 3), k, "low pelvis", round(h, 2)])
        if 0 < i < len(rows) - 1:
            pr, nx = rows[i - 1]["players"][k]["pelvis"], rows[i + 1]["players"][k]["pelvis"]
            acc = math.sqrt(sum(((nx[j] - 2 * p["pelvis"][j] + pr[j]) / dt ** 2) ** 2 for j in range(3)))
            w["acc"] = max(w["acc"], round(acc, 1))
            if acc > ACC: flags.append([round(r["t"], 3), k, "pelvis acc", round(acc, 1)])
    for x in range(len(ids)):
        for y in range(x + 1, len(ids)):
            g = math.dist(P[ids[x]]["pelvis"][:2], P[ids[y]]["pelvis"][:2])
            if g < GAP: flags.append([round(r["t"], 3), f"{ids[x]}-{ids[y]}", "overlap", round(g, 2)])
out = {"flags": flags, "worst": worst, "n": len(flags)}
if len(sys.argv) > 3: json.dump(out, open(sys.argv[3], "w"), indent=0)
print(json.dumps(worst)); print(len(flags), "flags"); 
import collections; print(collections.Counter((f[1], f[2]) for f in flags).most_common(20))
for f in flags[:0]: print(f)
sys.exit(1 if flags else 0)
