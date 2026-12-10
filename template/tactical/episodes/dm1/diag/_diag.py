#!/usr/bin/env python3
"""Defensive Masterclass V2 diagnostic renders: SAME plays, SAME cameras, SAME play times, before (V1 engine) / after (V2 fixes).
  python3 tactical/episodes/dm1/diag/_diag.py TEST {v1|v2} out.json
Tests: A hands (FIX 03 lane + contest, front / side / 0.4x), B garments (FIX 04 crouch + rotation, side / rear / 3/4),
C collision (closing 1v1), D feet (FIX 05 chop steps, 1x / 0.4x), H hook/contain (FIX 01 contact)."""
import json, math, os, sys
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(D))))
V1P = os.environ.get("DM1_V1_PLAYS")   # V1 play files (git show 882f441:template/tactical/plays/...) for the "before" renders
PL = lambda n, ver="v2": json.load(open(os.path.join(V1P, f"dm1-{n}.json") if ver == "v1" and V1P else os.path.join(T, "tactical", "plays", f"dm1-{n}.json")))
yaw_from = lambda dx, dy: round(math.degrees(math.atan2(-dx, dy)), 2)
def orb(ids, z, dist, pitch, yaw, fov=34, window=0.3):
    return {"type": "orbit", "target": {"follow": ids if isinstance(ids, list) else [ids], "z": z, "window": window}, "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
key = lambda at, rig: {"at": at, "rig": rig}
TH4 = 0.85
def yaw4(dx, dy):
    c, s = math.cos(TH4), math.sin(TH4)
    return yaw_from(c * dx - s * dy, s * dx + c * dy)

TESTS = {
    # A: hands. X1 active hands in the lane (t3-active 0.3-1.9) from the front-left, from the side, then 0.4x; t3-passive hanging hands
    "A": [("t3-active", [[0, 0.3], [1.6, 1.9]], orb("X1", 1.15, 1.7, 84, yaw_from(-1.0, 0.9))),
          ("t3-active", [[0, 0.3], [1.6, 1.9]], orb("X1", 1.2, 1.7, 86, yaw_from(-1.0, -0.15))),
          ("t3-active", [[0, 0.5], [2.4, 1.46]], orb("X1", 1.2, 1.5, 86, yaw_from(-0.6, 1.0))),
          ("t3-passive", [[0, 0.2], [1.4, 1.6]], orb("X1", 0.95, 1.8, 86, yaw_from(-1.0, 0.7))),
          ("t1-close", [[0, 0.3], [1.4, 1.7]], orb("X1", 1.0, 1.8, 86, yaw_from(1.0, 0.5)))],
    # B: garments. FIX 04 (crouch, stance change, rotation) side, rear, 3/4; FIX 01 too-close crouch
    "B": [("t4-angle", [[0, 0.3], [1.6, 1.3]], orb("X1", 0.85, 1.9, 84, yaw4(1.0, 0.45))),
          ("t4-angle", [[0, 1.3], [1.6, 2.3]], orb("X1", 0.85, 1.9, 84, yaw4(-0.3, -1.0))),
          ("t4-square", [[0, 1.0], [1.6, 2.2]], orb("X1", 0.85, 1.9, 82, yaw4(1.0, 0.0))),
          ("t1-close", [[0, 0.9], [1.6, 1.9]], orb(["X1"], 0.85, 1.9, 84, yaw_from(-1.0, 0.45))),
          ("hook", [[0, 0.4], [1.4, 1.4]], orb(["O1"], 0.95, 2.0, 84, yaw_from(-0.5, 1.0)))],
    # C: collisions. closing 1v1 (the V1 camera of 72-75 s), contain (17 s), hook (0-1 s), t4 replay
    "C": [("close", [[0, 0.6], [2.4, 2.48]], orb(["X1", "O1"], 0.7, 3.7, 83, yaw_from(-1.0, 0.6), 40)),
          ("contain", [[0, 0.7], [2.0, 2.2]], orb(["X1", "O1"], 0.65, 3.6, 83, yaw_from(-1.0, 0.45), 40)),
          ("hook", [[0, 0.3], [1.6, 1.6]], orb(["X1", "O1"], 0.55, 3.4, 83, yaw_from(-1.0, 0.45), 40)),
          ("t4-angle", [[0, 1.5], [1.6, 3.0]], orb(["X1", "O1"], 0.75, 3.9, 83, yaw4(0.3, -1.0), 40)),
          ("t1-close", [[0, 0.9], [1.4, 2.0]], orb(["X1", "O1"], 0.7, 3.6, 83, yaw_from(-1.0, 0.45), 40))],
    # D: feet. FIX 05 chop: 1x then 0.4x macro side; lunge 0.4x; contain plant 0.4x
    "D": [("t5-chop", [[0, 0.3], [2.0, 2.3]], orb("X1", 0.3, 2.6, 87, yaw_from(-1.0, 0.0), 36)),
          ("t5-chop", [[0, 0.55], [3.0, 1.75]], orb("X1", 0.25, 2.2, 88, yaw_from(-1.0, 0.25), 36)),
          ("t5-lunge", [[0, 0.8], [2.0, 1.6]], orb("X1", 0.3, 2.4, 87, yaw_from(-1.0, 0.25), 36)),
          ("contain", [[0, 0.9], [2.0, 1.7]], orb("X1", 0.25, 2.3, 88, yaw_from(-1.0, 0.25), 36))],
}

def build(test, ver):
    shots, t = [], 0.0
    plays = {}
    for i, (pl, rm, cam) in enumerate(TESTS[test]):
        d = rm[-1][0]
        plays[pl] = PL(pl, ver)
        shots.append({"id": f"{test}{i}", "name": f"{test}{i} {pl}", "at": round(t, 3), "play": pl, "remap": rm, "camera": [key(0, cam)], "ov3": [], "screen": []})
        t += d
    ep = {"id": f"dm1-diag-{test}-{ver}", "title": "diag", "fps": 30, "voice": "dm1/voice.wav", "tail": round(t - 0.4, 3), "autoSfx": False, "pinV2": True,
          "env": "cinema", "athleteRenderer": "v33", "words": [{"text": "x", "start": 0.0, "end": 0.4}], "subtitleHide": [[0, 99]], "shots": shots, "plays": plays}
    if ver == "v2":
        ep["athleteFix"] = {"hands": True, "garment": True, "feet": True, "floor": True, "overlay": True}
    return {"episode": ep}, [(s["id"], s["at"], s["remap"][-1][0]) for s in shots]

if __name__ == "__main__":
    test, ver, out = sys.argv[1:4]
    p, info = build(test, ver)
    json.dump(p, open(out, "w"))
    print(json.dumps(info))
