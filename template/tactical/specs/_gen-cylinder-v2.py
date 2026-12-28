#!/usr/bin/env python3
"""THE CYLINDER PRINCIPLE V2 (owner brief 2026-12-01 18:03Z): ONE shared scenario base, two branches.
  python3 tactical/specs/_gen-cylinder-v2.py -> tactical/plays/cyl2-legal.json, cyl2-illegal.json
V1 plays (cyl-*.json) are left untouched.

CONTACT_SCENARIO_BASE (identical in both plays, frame for frame, until BRANCH = 1.76 s):
  * O1 (1.88 m) dribbles in, gathers on the right foot (1.46), steps left (1.66), takes off from the left foot (1.86)
    into a one-hand floater (ball controlled in both hands until the release).
  * X1 (1.91 m) retreats with four backward shuffle steps and is SET at (0.25, 3.95) from 1.16 s: facing O1, both feet
    on the floor (art. 33.3), 2.3 m from the basket (outside the no-charge semicircle, art. 33.10).
  * R1, lead official on the baseline, 4.9 m from the contact.
LEGAL_VERTICALITY_BRANCH (X1 diverges at 1.76): load, vertical jump (2.02), both hands up inside his cylinder; O1 flies
  forward out of his own vertical space into X1: hand on X1's raised forearm (2.16), chest to chest (2.18).
  V2 reaction (replaces the V1 sit-down): O1 lands on both feet off balance, two backward recovery steps, stays up,
  then opens his palms toward the referee (asking for a call that does not come).
ILLEGAL_CONTACT_BRANCH (X1 diverges at 1.76): no jump; he leans out over his feet and his LEFT hand comes down onto
  O1's RIGHT (shooting) forearm at 1.967, while the ball is still in O1's hands (release 1.99): the hand stays on the
  forearm and drags it down for ~0.1 s, the shot comes out short. O1 is the same as the legal branch until the hit.
Directions: O1 drives toward the baseline (-y), his right = -x. X1 faces +y, his left = -x (the shooting-arm side).
"""
import importlib.util, json, os

D = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("cyl1", os.path.join(D, "_gen-cylinder.py"))
V1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V1)
M, H0, lstep, r3 = V1.M, V1.H0, V1.lstep, V1.r3
BRANCH = M["choice"]

# ---- LEGAL branch: O1 recovers with two backward steps instead of sitting down ----
O1_LEGAL = V1.O1_APPROACH + [
    lstep(1, 1.50, 2.50, 0.16, 4.44, H0 - 0.1, h=0.3, drive=0.45),    # right: knee drive, lands first, heel, off balance
    lstep(0, M["takeoff"], 2.56, 0.44, 4.58, H0 + 0.15, h=0.22),       # left: take-off foot lands beside it
    lstep(1, 2.66, 2.86, 0.18, 4.98, H0 - 0.08, h=0.07),               # recovery step back (right)
    lstep(0, 2.86, 3.08, 0.46, 5.24, H0 + 0.1, h=0.07),                # recovery step back (left)
    lstep(1, 3.12, 3.30, 0.2, 5.3, H0 - 0.05, h=0.05),                 # feet back under him
]
O1_PEL_LEGAL = V1.O1_PEL_COMMON + V1.cut(V1.O1_AIR, M["contactLegal"]) + [
    [2.26, 0.26, 4.185, 1.36], [2.34, 0.25, 4.25, 1.28], [2.44, 0.24, 4.38, 1.12], [2.52, 0.24, 4.49, 0.96],
    [2.62, 0.25, 4.6, 0.85], [2.76, 0.27, 4.76, 0.86], [2.9, 0.29, 4.93, 0.88], [3.05, 0.31, 5.08, 0.89],
    [3.25, 0.32, 5.2, 0.92], [3.45, 0.32, 5.25, 0.94], [4.2, 0.32, 5.26, 0.95]]
O1_BODY_LEGAL = V1.O1_BODY_COMMON + [[2.16, H0, 0, 0, 0.08, 0], [2.24, H0, 0, 0, -0.06, 0], [2.4, H0 + 0.03, 0, 0.04, -0.16, 0.03],
                                     [2.6, H0 + 0.05, 0, 0.05, -0.24, 0.04], [2.85, H0 + 0.04, 0, 0.03, -0.18, 0.02],
                                     [3.1, H0 + 0.02, 0, 0.01, -0.04, 0], [3.4, H0 + 0.1, 0, 0, 0.08, 0], [4.2, H0 + 0.25, 0, 0, 0.1, 0]]
O1_LOOK_LEGAL = V1.O1_LOOK + [[2.6, 0.3, 3.4, 1.7], [3.2, 2.2, 0.2, 1.7], [4.2, 2.7, -0.5, 1.7]]   # looks at the referee
O1_HANDS_LEGAL = {
    "1": [[2.06, 0.12, 0.2, 0.5, 0], [2.1, 0.12, 0.08, 0.42, 1], [2.2, 0.2, 0.2, 0.15, 1], [2.36, 0.32, 0.18, -0.02, 1],
          [2.6, 0.45, 0.05, -0.05, 1], [2.9, 0.42, 0.05, -0.15, 1], [3.2, 0.3, 0.1, -0.35, 0.8], [3.5, 0.35, 0.32, -0.22, 1], [4.2, 0.36, 0.35, -0.2, 1]],
    "0": [[2.3, 0.25, 0.2, -0.2, 0], [2.55, 0.45, 0.05, -0.05, 0.9], [2.9, 0.42, 0.05, -0.15, 1], [3.2, 0.3, 0.1, -0.35, 0.8],
          [3.5, 0.35, 0.32, -0.22, 1], [4.2, 0.36, 0.35, -0.2, 1]],
}

# ---- ILLEGAL branch: the hand stays on the shooting forearm and drags it down ----
C = M["contactIllegal"]
hx, hf, hu = V1.hx, V1.hf, V1.hu
DW = os.path.join(D, "_cylinder-dwell.json")   # scripts/qc-cylinder.mts --solve-dwell (palm on the forearm at each time)
ARM = V1.REACH["armLen"]


def _fit(h, k=0.97):
    n = sum(v * v for v in h) ** 0.5
    s = min(1.0, k * ARM / n)
    return [r3(v * s) for v in h]


DWELL = [[d["t"]] + (_fit(d["hit"]) if True else None) + [1] for d in json.load(open(DW))] if os.path.exists(DW) else [[C, hx, hf, hu, 1]]
X1_HANDS_ILLEGAL = {
    # LEFT hand: up toward the ball, DOWN onto the shooting forearm (1.967) and it STAYS there ~0.1 s, dragging it down
    "0": [[C - 0.26, 0.36, 0.3, -0.25, 0], [C - 0.14, 0.12, 0.24, 0.45, 0.8], [C - 0.06, 0.06, 0.3, 0.6, 1]] + DWELL +
         [[r3(DWELL[-1][0] + 0.14), 0.2, 0.36, -0.3, 0.7], [r3(DWELL[-1][0] + 0.45), 0.36, 0.3, -0.25, 0]],
    "1": V1.X1_HANDS_ILLEGAL["1"],
}
# the defender's lean carries him 5 cm further in while his hand is on the arm
SY = V1.SY
X1_PEL_ILLEGAL = V1.X1_PEL_COMMON + [[r3(k[0]), k[1], r3(k[2] + SY), k[3]] for k in (
    [C - 0.14, 0.26, 4.28, 0.77], [C, 0.28, 4.32, 0.76], [C + 0.1, 0.29, 4.37, 0.755], [C + 0.24, 0.3, 4.38, 0.77],
    [C + 0.46, 0.31, 4.39, 0.79], [C + 0.75, 0.3, 4.38, 0.82], [3.6, 0.3, 4.38, 0.83])]
X1_BODY_ILLEGAL = V1.X1_BODY_COMMON + [[C - 0.14, V1.HX, 0, 0.04, 0.34, 0.02], [C, V1.HX, 0, 0.1, 0.44, 0.05], [C + 0.1, V1.HX, 0, 0.12, 0.48, 0.06],
                                       [C + 0.24, V1.HX, 0, 0.08, 0.42, 0.03], [C + 0.5, V1.HX, 0, 0.02, 0.32, 0], [3.6, V1.HX, 0, 0, 0.28, 0]]
O1_HANDS_ILLEGAL = {
    # the shooting arm is driven down by the hit (the ball has left a fraction later, short)
    "1": [[1.97, 0.2, 0.3, 0.3, 0], [2.0, 0.2, 0.36, 0.14, 0.85], [2.04, 0.23, 0.35, 0.0, 0.95], [2.1, 0.28, 0.33, -0.12, 1], [2.4, 0.3, 0.3, -0.35, 1],
          [2.9, 0.35, 0.35, -0.25, 1], [3.6, 0.35, 0.35, -0.25, 1]],
    "0": V1.O1_HANDS_ILLEGAL["0"],
}


def build(legal, dur):
    p = V1.play("cyl2-legal" if legal else "cyl2-illegal",
                "Cylinder V2: " + ("LEGAL_VERTICALITY_BRANCH" if legal else "ILLEGAL_CONTACT_BRANCH"), legal, dur)
    ch = p["choreo"]
    if legal:
        ch["O1"].update({"steps": O1_LEGAL, "pelvis": O1_PEL_LEGAL, "body": [[r3(v) for v in b] for b in O1_BODY_LEGAL],
                         "look": O1_LOOK_LEGAL, "hands": O1_HANDS_LEGAL})
    else:
        ch["O1"]["hands"] = O1_HANDS_ILLEGAL
        ch["X1"].update({"hands": X1_HANDS_ILLEGAL, "pelvis": X1_PEL_ILLEGAL, "body": [[r3(v) for v in b] for b in X1_BODY_ILLEGAL]})
    p["marks"]["branch"] = BRANCH
    p["tracks"] = V1.tracks(ch, dur)
    p["base"] = {"id": "CONTACT_SCENARIO_BASE", "branchAt": BRANCH,
                 "branch": "LEGAL_VERTICALITY_BRANCH" if legal else "ILLEGAL_CONTACT_BRANCH"}
    return p


if __name__ == "__main__":
    L, I = build(True, 4.2), build(False, 3.6)
    # the shared base must really be shared: every choreo key of O1 and X1 before the branch is identical
    for pid in ("O1", "X1"):
        for k in ("pelvis", "body"):
            a = [x for x in L["choreo"][pid][k] if x[0] < BRANCH - 1e-6]
            b = [x for x in I["choreo"][pid][k] if x[0] < BRANCH - 1e-6]
            assert a == b, (pid, k)
        sa = [s for s in L["choreo"][pid]["steps"] if s["land"] <= BRANCH]
        sb = [s for s in I["choreo"][pid]["steps"] if s["land"] <= BRANCH]
        assert sa == sb, (pid, "steps")
    for p in (L, I):
        json.dump(p, open(os.path.join(V1.OUT, p["id"] + ".json"), "w"), indent=1)
        print("wrote", p["id"])
