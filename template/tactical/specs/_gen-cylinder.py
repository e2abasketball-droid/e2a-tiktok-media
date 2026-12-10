#!/usr/bin/env python3
"""THE CYLINDER PRINCIPLE (owner brief 2026-12-01 15:56Z, E2A Basketball IQ - Rules Explained).
  python3 tactical/specs/_gen-cylinder.py  -> tactical/plays/cyl-legal.json, cyl-illegal.json, cyl-stance.json
Rules source: FIBA Official Basketball Rules 2026 v1.1 (valid 1 Oct 2026), art. 33.1-33.4, 33.10, 33.11 (verified in the
official PDF, see episodes/cylinder/docs/01-RULES-RESEARCH.md).

Footwork, pelvis, body and hands are AUTHORED (src/t3d/choreo.ts): every plant has its own time and spot, so feet cannot
slide, and the contact is placed where the bodies actually meet (checked by scripts/qc-cylinder.mts on the real poses).
Directions: the attacker O1 drives toward the baseline (-y); his RIGHT = -x. The defender X1 faces +y; his RIGHT = +x.

Scenario (identical in both plays until the defender's choice at 1.76 s):
  * X1 retreats in four shuffle steps and is SET at (0.25, 4.25) from 1.16 s: facing O1, both feet on the floor
    (art. 33.3 initial legal guarding position), 2.7 m from the basket: OUTSIDE the no-charge semi-circle (r 1.25 m,
    art. 33.10), so its special provisions never apply.
  * O1 dribbles in, gathers on the right foot (1.46), steps LEFT (1.66) and takes off from the left foot (1.86) into a
    floater. O1 controls the ball until the release.
  LEGAL: X1 loads and jumps STRAIGHT UP (1.95), both arms vertical inside his cylinder; O1 flies forward out of his
    own vertical space and his chest meets X1's chest / raised forearms at ~2.10 -> the airborne attacker caused the
    contact (art. 33.2, 33.3): NO DEFENSIVE FOUL. O1 lands off balance and sits down.
  ILLEGAL: X1 does not jump; he leans out over his feet and his right arm swipes DOWN onto O1's shooting forearm
    (~2.04) while O1 is in the act of shooting -> hand/arm outside his own cylinder causes illegal contact
    (art. 33.1, 33.3, 33.11): DEFENSIVE FOUL. The referee's fist goes up.
  The referee R1 works as the lead on the baseline, 5 m from the contact, and never moves into the play."""
import json, math, os

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(D), "plays")
PI = math.pi
H0 = -PI / 2          # attacker heading (toward the baseline)
HX = PI / 2           # defender heading (toward the attacker)
r3 = lambda v: round(v, 4)

M = {"lastBounce": 1.2775, "rPlant": 1.33, "gather": 1.46, "step1": 1.66, "takeoff": 1.86, "xSet": 1.2,
     "choice": 1.76, "xTake": 2.02, "xLand": 2.55, "contactLegal": 2.21, "contactIllegal": 1.97, "releaseIllegal": 1.99, "release": 2.06, "oLand": 2.42}
DY = 0.6              # the eurostep approach, 0.6 m further from the baseline (contact outside the semi-circle)


def lstep(foot, lift, land, x, y, yaw, **k):
    return {"foot": foot, "lift": r3(lift), "land": r3(land), "at": [r3(x), r3(y)], "yaw": r3(yaw), **k}


def jump(t0, z0, t1, z1, x0, y0, x1, y1, n=8):
    """ballistic pelvis between take-off and touch-down (exact parabola, constant horizontal speed)"""
    T = t1 - t0
    vz = (z1 - z0 + 0.5 * 9.8 * T * T) / T
    out = []
    for i in range(1, n):
        u = i / n
        tt = T * u
        out.append([r3(t0 + tt), r3(x0 + (x1 - x0) * u), r3(y0 + (y1 - y0) * u), r3(z0 + vz * tt - 4.9 * tt * tt)])
    return out


# ================= ATTACKER O1 (1.88 m) =================
O1_FEET0 = [[0.47, 10.45 + DY, r3(H0 + 0.12)], [0.2, 10.28 + DY, r3(H0 - 0.12)]]
O1_APPROACH = [
    lstep(0, 0.02, 0.30, 0.40, 9.72 + DY, H0 + 0.1),
    lstep(1, 0.20, 0.52, 0.22, 9.00 + DY, H0 - 0.1),
    lstep(0, 0.42, 0.74, 0.42, 8.15 + DY, H0 + 0.1),
    lstep(1, 0.64, 0.96, 0.20, 7.25 + DY, H0 - 0.1),
    lstep(0, 0.86, 1.16, 0.42, 6.35 + DY, H0 + 0.1),
    lstep(1, 1.06, M["rPlant"], 0.22, 5.50 + DY, H0 - 0.08),        # right foot down before the gather (step 0)
    lstep(0, 1.25, M["step1"], 0.40, 5.22, H0 + 0.06, h=0.14),       # step 1: LEFT, the take-off foot
]
# legal: the right knee drives through the jump, then both feet come down off balance and he sits
O1_LEGAL = O1_APPROACH + [
    lstep(1, 1.50, 2.50, 0.16, 4.44, H0 - 0.1, h=0.3, drive=0.45),  # right: knee drive, lands first (heel, off balance)
    lstep(0, M["takeoff"], 2.56, 0.44, 4.58, H0 + 0.15, h=0.22),     # left: take-off foot, lands beside it
    lstep(1, 2.64, 2.90, 0.12, 4.24, H0 - 0.05, h=0.08),             # right slides out in front as he sits down
]
O1_ILLEGAL = O1_APPROACH + [
    lstep(1, 1.50, 2.46, 0.04, 4.62, H0 - 0.18, h=0.28, drive=0.45),  # hit on the arm: lands short, drifting to his right
    lstep(0, M["takeoff"], 2.52, 0.34, 4.78, H0 + 0.05, h=0.2),
    lstep(1, 2.62, 2.86, -0.04, 4.56, H0 - 0.25, h=0.07),             # one balance step, stays up
]
O1_PEL_COMMON = [
    [0.00, 0.33, 10.25 + DY, 0.95], [0.30, 0.32, 9.62 + DY, 0.91], [0.52, 0.31, 8.93 + DY, 0.905], [0.74, 0.32, 8.10 + DY, 0.9],
    [0.96, 0.30, 7.22 + DY, 0.9], [1.16, 0.33, 6.38 + DY, 0.9], [1.33, 0.30, 5.62 + DY, 0.885], [1.46, 0.32, 5.82, 0.86],
    [1.66, 0.36, 5.38, 0.84], [1.76, 0.37, 5.26, 0.82],   # plant on the left foot: load
    [M["takeoff"], 0.36, 5.13, 0.96],
]
# airborne: forward 2.2 m/s up to the contact, then the defender's body stops him (legal) / the hit checks him (illegal)
O1_AIR = jump(M["takeoff"], 0.96, 2.46, 0.94, 0.36, 5.13, 0.2, 3.5, n=20)
cut = lambda keys, t1: [k for k in keys if k[0] < t1 - 1e-6]
O1_PEL_LEGAL = O1_PEL_COMMON + cut(O1_AIR, M["contactLegal"]) + [
    [2.26, 0.26, 4.185, 1.36], [2.34, 0.25, 4.25, 1.28], [2.44, 0.23, 4.4, 1.12], [2.52, 0.22, 4.5, 0.96],
    [2.62, 0.21, 4.62, 0.76], [2.74, 0.21, 4.76, 0.54], [2.90, 0.22, 4.87, 0.32], [3.05, 0.22, 4.91, 0.22], [3.4, 0.22, 4.92, 0.2],
    [4.2, 0.22, 4.92, 0.2]]
O1_PEL_ILLEGAL = O1_PEL_COMMON + cut(O1_AIR, M["contactIllegal"]) + [
    [2.08, 0.28, 4.66, 1.33], [2.18, 0.25, 4.65, 1.33], [2.28, 0.22, 4.64, 1.25], [2.38, 0.2, 4.64, 1.12], [2.48, 0.19, 4.66, 0.97],
    [2.58, 0.17, 4.7, 0.82], [2.72, 0.15, 4.7, 0.86], [2.95, 0.14, 4.68, 0.9], [3.6, 0.14, 4.68, 0.92]]
# body keys [t, heading, hipOff, chestOff, lean, roll]
O1_BODY_COMMON = [[0.0, H0, 0, 0, 0.22, 0], [1.33, H0, 0, 0, 0.3, 0], [1.46, H0, 0, 0.03, 0.26, 0.02],
                  [1.66, H0 + 0.04, 0.03, 0.06, 0.2, 0.03], [M["takeoff"], H0, 0, 0.0, 0.1, 0]]
O1_BODY_LEGAL = O1_BODY_COMMON + [[2.16, H0, 0, 0, 0.08, 0], [2.24, H0, 0, 0, -0.05, 0], [2.4, H0 + 0.05, 0, 0.05, -0.18, 0.04],
                                  [2.6, H0 + 0.08, 0, 0.06, -0.3, 0.05], [2.85, H0 + 0.08, 0, 0.05, -0.45, 0.03],
                                  [3.1, H0 + 0.06, 0, 0.04, -0.55, 0.02], [4.2, H0 + 0.06, 0, 0.04, -0.52, 0.02]]
O1_BODY_ILLEGAL = O1_BODY_COMMON + [[1.98, H0, 0, 0, 0.08, 0], [2.08, H0 - 0.08, 0, -0.12, 0.05, -0.08],
                                    [2.3, H0 - 0.15, 0, -0.18, 0.0, -0.1], [2.5, H0 - 0.18, 0, -0.15, 0.12, -0.05],
                                    [2.8, H0 - 0.2, 0, -0.1, 0.2, 0], [3.6, H0 - 0.2, 0, -0.08, 0.18, 0]]
RIMP = [0, 1.575, 3.05]
O1_LOOK = [[0, 0.1, 2.6, 2.0], [1.4, 0.1, 2.4, 2.4], [1.8, *RIMP], [2.3, *RIMP]]
O1_LOOK_LEGAL = O1_LOOK + [[2.6, 0.3, 3.4, 1.6], [3.2, 0.6, 3.6, 1.2], [4.2, 0.6, 3.6, 1.2]]
O1_LOOK_ILLEGAL = O1_LOOK + [[2.7, 1.2, 3.8, 1.5], [3.6, 2.4, 2.0, 1.6]]   # turns his head toward the referee
# ball in O1's body frame [t, fwd, side(+ = his right), zRel to the pelvis]: gather low, carried up the middle to a
# one-hand floater release above the head (right hand)
O1_BALL = [[M["gather"], 0.32, 0.18, 0.06], [1.66, 0.3, 0.1, 0.2], [1.8, 0.27, 0.12, 0.42], [1.92, 0.24, 0.14, 0.68],
           [M["release"], 0.22, 0.16, 0.92]]
# legal: soft floater, too long after the bump: front-rim... out; illegal: knocked short and right
FLIGHT_LEGAL = {"rim": [0.12, 1.33, 3.12], "tRim": 2.66, "miss": {"out": [0.6, 2.9, 0.121], "tOut": 3.18}}
FLIGHT_ILLEGAL = {"rim": [-0.2, 1.36, 3.1], "tRim": 2.72, "miss": {"out": [-1.1, 2.6, 0.121], "tOut": 3.3}}
# O1 hands after the release (keys [t, out, fwd, up, w]): legal - both hands back to break the sit-down
O1_HANDS_LEGAL = {
    "0": [[2.4, 0.25, 0.2, -0.2, 0], [2.7, 0.32, -0.05, -0.45, 0.8], [3.0, 0.3, -0.28, -0.52, 1], [4.2, 0.3, -0.3, -0.52, 1]],
    "1": [[2.06, 0.12, 0.2, 0.5, 0], [2.1, 0.12, 0.08, 0.42, 1], [2.2, 0.2, 0.2, 0.15, 1], [2.3, 0.25, 0.25, -0.05, 1], [2.45, 0.28, 0.1, -0.3, 1],
          [2.7, 0.32, -0.05, -0.45, 1], [3.0, 0.3, -0.28, -0.52, 1], [4.2, 0.3, -0.3, -0.52, 1]],
}
# illegal: the hit forearm drops, then both palms open toward the referee (asking for the call)
O1_HANDS_ILLEGAL = {
    "1": [[1.97, 0.2, 0.3, 0.3, 0], [2.05, 0.3, 0.32, -0.05, 0.9], [2.4, 0.3, 0.3, -0.35, 1], [2.9, 0.35, 0.35, -0.25, 1],
          [3.6, 0.35, 0.35, -0.25, 1]],
    "0": [[2.2, 0.2, 0.2, -0.3, 0], [2.5, 0.32, 0.25, -0.35, 0.8], [2.9, 0.35, 0.35, -0.25, 1], [3.6, 0.35, 0.35, -0.25, 1]],
}

# ================= DEFENDER X1 (1.91 m) =================
SY = -0.30         # set spot 0.3 m nearer the baseline than the first draft (O1 needs ~1.3 m of flight)
XS = (0.25, 4.25 + SY)     # the set spot (pelvis xy); feet 0.48 m apart, square to the attacker
# facing +y, the player's left is -x: left foot (0) at x 0.01, right foot (1) at x 0.49
X1_FEET0 = [[0.01, 5.55 + SY, r3(HX + 0.1)], [0.49, 5.55 + SY, r3(HX - 0.1)]]
X1_BACK = []
ys = [v + SY for v in (5.2, 5.18, 4.86, 4.84, 4.55, 4.53, 4.26, 4.25)]     # backward shuffle: right foot leads back, left follows
for i, y in enumerate(ys):
    foot = 1 if i % 2 == 0 else 0
    lift = 0.12 + 0.13 * i
    X1_BACK.append(lstep(foot, lift, lift + 0.12, 0.49 if foot else 0.01, y, HX - 0.1 if foot else HX + 0.1, h=0.05))
X1_PEL_COMMON = [[0.0, 0.25, 5.58 + SY, 0.82]] + [[r3(0.2 + 0.13 * i), 0.25, r3(ys[i] + 0.04), 0.8 - 0.01 * (i % 2)] for i in range(len(ys))] + \
                [[1.16, 0.25, 4.27 + SY, 0.79], [1.4, 0.25, 4.26 + SY, 0.78], [1.6, 0.25, 4.255 + SY, 0.785], [M["choice"], 0.25, 4.25 + SY, 0.78]]
X1_BODY_COMMON = [[0, HX, 0, 0, 0.3, 0], [1.16, HX, 0, 0, 0.28, 0], [M["choice"], HX, 0, 0, 0.26, 0]]
X1_LOOK = [[0, 0.3, 9.0, 1.3], [1.5, 0.3, 5.6, 1.4], [1.9, 0.3, 5.0, 2.0], [2.2, 0.3, 4.5, 2.2]]
# LEGAL: load, vertical take-off, airborne 0.5 s; after the contact he drifts 9 cm back (the attacker's momentum)
UP = 0.57             # hands overhead: ~0.95 of the arm length above the shoulder
X1_LEGAL = X1_BACK + [
    lstep(0, M["xTake"], M["xLand"], 0.02, XS[1] - 0.08, HX + 0.1, h=0.34),
    lstep(1, M["xTake"], M["xLand"], 0.5, XS[1] - 0.09, HX - 0.1, h=0.34),
]
X1_AIR = jump(M["xTake"], 0.97, M["xLand"], 0.96, 0.25, XS[1], 0.25, XS[1], n=12)
X1_AIR = [[t, x, (y if t <= M["contactLegal"] else r3(XS[1] - 0.09 * min(1, (t - M["contactLegal"]) / 0.3))), z] for t, x, y, z in X1_AIR]
X1_PEL_LEGAL = X1_PEL_COMMON + [[M["xTake"] - 0.11, 0.25, XS[1], 0.7], [M["xTake"] - 0.05, 0.25, XS[1], 0.76], [M["xTake"], 0.25, XS[1], 0.97]] + X1_AIR + \
               [[M["xLand"], 0.25, XS[1] - 0.085, 0.94], [M["xLand"] + 0.11, 0.25, XS[1] - 0.085, 0.8], [M["xLand"] + 0.3, 0.25, XS[1] - 0.085, 0.82], [3.2, 0.25, XS[1] - 0.085, 0.86], [4.2, 0.25, XS[1] - 0.085, 0.88]]
X1_BODY_LEGAL = X1_BODY_COMMON + [[M["xTake"] - 0.07, HX, 0, 0, 0.32, 0], [M["xTake"], HX, 0, 0, 0.08, 0], [M["contactLegal"], HX, 0, 0, 0.0, 0],
                                  [M["contactLegal"] + 0.1, HX, 0, 0, -0.06, 0], [M["xLand"], HX, 0, 0, 0.05, 0], [M["xLand"] + 0.15, HX, 0, 0, 0.22, 0], [4.2, HX, 0, 0, 0.18, 0]]
X1_HANDS_LEGAL = {k: [[M["xTake"] - 0.2, 0.36, 0.3, -0.25, 0], [M["xTake"] - 0.08, 0.2, 0.18, 0.15, 0.7], [M["xTake"] + 0.03, 0.08, 0.06, UP, 1], [M["xLand"] - 0.05, 0.08, 0.06, UP, 1],
                      [M["xLand"] + 0.17, 0.25, 0.2, 0.0, 0.6], [M["xLand"] + 0.4, 0.36, 0.3, -0.25, 0]] for k in ("0", "1")}
C = M["contactIllegal"]
# ILLEGAL: he leans out over his toes (no jump, feet stay) and the right arm swipes down onto the shooting forearm
X1_ILLEGAL = X1_BACK + [
    lstep(1, C + 0.22, C + 0.42, 0.5, XS[1] + 0.22, HX - 0.1, h=0.06),     # after the hit: the right foot catches the lean (a step in)
]
X1_PEL_ILLEGAL = X1_PEL_COMMON + [[r3(k[0]), k[1], r3(k[2] + SY), k[3]] for k in ([C - 0.14, 0.26, 4.28, 0.77], [C, 0.28, 4.31, 0.76], [C + 0.1, 0.29, 4.33, 0.76], [C + 0.24, 0.3, 4.34, 0.77],
                                  [C + 0.46, 0.31, 4.36, 0.79], [C + 0.75, 0.3, 4.35, 0.82], [3.6, 0.3, 4.35, 0.83])]
X1_BODY_ILLEGAL = X1_BODY_COMMON + [[C - 0.14, HX, 0, 0.04, 0.34, 0.02], [C, HX, 0, 0.1, 0.44, 0.05], [C + 0.1, HX, 0, 0.12, 0.46, 0.06],
                                    [C + 0.24, HX, 0, 0.08, 0.42, 0.03], [C + 0.5, HX, 0, 0.02, 0.32, 0], [3.6, HX, 0, 0, 0.28, 0]]
# right hand: up to the ball height (1.92), then DOWN through the shooting forearm (2.04), follow-through low
# the hit point comes from scripts/qc-cylinder.mts --solve-reach (O1's right forearm in X1's left-shoulder frame at C),
# pulled in to 0.96 of the arm length when the forearm is just out of reach (the palm meets it on the way up)
REACH = json.load(open(os.path.join(D, "_cylinder-reach.json"))) if os.path.exists(os.path.join(D, "_cylinder-reach.json")) else \
    {"hit": [0.01, 0.22, 0.78], "armLen": 0.602}
_h = REACH["hit"]
_k = min(1.0, 0.96 * REACH["armLen"] / math.sqrt(sum(v * v for v in _h)))
hx, hf, hu = (r3(v * _k) for v in _h)
X1_HANDS_ILLEGAL = {
    # LEFT arm (faces O1's right, shooting arm): up to the ball, then DOWN through the forearm, follow-through low
    "0": [[C - 0.26, 0.36, 0.3, -0.25, 0], [C - 0.14, 0.12, 0.24, 0.45, 0.8], [C - 0.06, 0.06, 0.3, 0.6, 1], [C, hx, hf, hu, 1],
          [C + 0.08, 0.05, 0.42, 0.0, 1], [C + 0.26, 0.2, 0.36, -0.35, 0.7], [C + 0.56, 0.36, 0.3, -0.25, 0]],
    "1": [[C - 0.26, 0.36, 0.3, -0.25, 0], [C, 0.4, 0.2, -0.3, 0.5], [C + 0.4, 0.4, 0.2, -0.3, 0.4], [C + 0.7, 0.36, 0.3, -0.25, 0]],
}

# ================= REFEREE R1 (lead, baseline) =================
RF = (2.75, -0.55)
R1_FEET0 = [[RF[0] - 0.2, RF[1], r3(HX + 0.35)], [RF[0] + 0.2, RF[1] + 0.05, r3(HX + 0.2)]]
R1_PEL = [[0, RF[0], RF[1] + 0.02, 0.97], [1.5, RF[0] - 0.01, RF[1] + 0.03, 0.96], [2.2, RF[0], RF[1] + 0.03, 0.95], [4.2, RF[0], RF[1] + 0.02, 0.96]]
R1_BODY = [[0, HX + 0.3, 0, 0.05, 0.12, 0], [1.5, HX + 0.4, 0, 0.1, 0.14, 0], [2.1, HX + 0.45, 0, 0.12, 0.16, 0], [4.2, HX + 0.45, 0, 0.12, 0.15, 0]]
R1_LOOK = [[0, 0.3, 8.0, 1.2], [1.5, 0.3, 5.4, 1.3], [2.1, 0.3, 4.5, 1.6], [3.0, 0.3, 4.8, 1.0]]
R1_HANDS_LEGAL = {k: [[0, 0.1, 0.05, -0.56, 0.9], [4.2, 0.1, 0.05, -0.56, 0.9]] for k in ("0", "1")}
R1_HANDS_ILLEGAL = {"0": [[0, 0.1, 0.05, -0.56, 0.9], [4.2, 0.1, 0.05, -0.56, 0.9]],
                    "1": [[0, 0.1, 0.05, -0.56, 0.9], [2.2, 0.1, 0.05, -0.56, 0.9], [2.42, 0.05, 0.08, 0.58, 1], [3.6, 0.05, 0.08, 0.58, 1]]}
REF_KIT = {"jersey": "#8C939B", "trim": "#16181C", "number": "#16181C", "shorts": "#16181C", "shoe": "#16181C", "sole": "#2A2C30", "sock": "#16181C"}


def choreo(feet0, steps, pel, body, look, arms, ev, hands=None, **k):
    c = {"feet0": feet0, "steps": steps, "pelvis": pel, "body": [[r3(v) for v in b] for b in body], "look": look, "arms": arms, "ev": ev}
    if hands:
        c["hands"] = hands
    c.update(k)
    return c


def tracks(ch, dur):
    out = {}
    for pid, c in ch.items():
        pel = c["pelvis"]
        out[pid] = []
        t = 0.0
        while t <= dur + 1e-9:
            k = max([i for i in range(len(pel)) if pel[i][0] <= t] or [0])
            a, b = pel[k], pel[min(k + 1, len(pel) - 1)]
            u = 0 if b[0] == a[0] else max(0, min(1, (t - a[0]) / (b[0] - a[0])))
            out[pid].append([r3(t), r3(a[1] + (b[1] - a[1]) * u), r3(a[2] + (b[2] - a[2]) * u)])
            t = round(t + 0.1, 4)
    return out


def play(pid, title, legal, dur):
    o1 = choreo(O1_FEET0, O1_LEGAL if legal else O1_ILLEGAL, O1_PEL_LEGAL if legal else O1_PEL_ILLEGAL,
                O1_BODY_LEGAL if legal else O1_BODY_ILLEGAL, O1_LOOK_LEGAL if legal else O1_LOOK_ILLEGAL, "attacker",
                {"gather": M["gather"], "release": M["release"] if legal else M["releaseIllegal"], "land": M["oLand"]}, O1_HANDS_LEGAL if legal else O1_HANDS_ILLEGAL,
                ballKeys=O1_BALL, dribble={"from": 0.0, "n": 4}, flight=FLIGHT_LEGAL if legal else FLIGHT_ILLEGAL)
    x1 = choreo(X1_FEET0, X1_LEGAL if legal else X1_ILLEGAL, X1_PEL_LEGAL if legal else X1_PEL_ILLEGAL,
                X1_BODY_LEGAL if legal else X1_BODY_ILLEGAL, X1_LOOK, "defender", {}, X1_HANDS_LEGAL if legal else X1_HANDS_ILLEGAL)
    r1 = choreo(R1_FEET0, [], R1_PEL, R1_BODY, R1_LOOK, "defender", {}, R1_HANDS_LEGAL if legal else R1_HANDS_ILLEGAL)
    ch = {"O1": o1, "X1": x1, "R1": r1}
    marks = {k: v for k, v in M.items() if k != ("contactIllegal" if legal else "contactLegal")}
    return {
        "id": pid, "title": title, "duration": dur, "kitSet": "iq", "kitById": {"R1": REF_KIT},
        "concept": "FIBA cylinder principle and verticality (art. 33.1-33.3): " + (
            "legal vertical contest, the airborne attacker causes the contact" if legal else
            "the defender's arm leaves his cylinder and strikes the shooter's forearm"),
        "source": "Original E2A scenario (owner brief 2026-12-01 15:56Z). FIBA Official Basketball Rules 2026 v1.1 art. 33.",
        "players": [{"id": "O1", "team": "O", "role": "Driver: gather, one step, floater off the left foot"},
                    {"id": "X1", "team": "X", "role": "On-ball defender: legal guarding position at (0.25, 4.25)", "guards": "O1"},
                    {"id": "R1", "team": "O", "role": "Referee (lead, baseline): grey shirt via kitById"}],
        "ball": [{"type": "hold", "player": "O1", "from": 0, "to": dur}], "ballHolder": "O1",
        "marks": marks, "actions": {}, "tracks": tracks(ch, dur), "choreo": ch,
        "verdict": "NO DEFENSIVE FOUL" if legal else "DEFENSIVE FOUL",
    }


def stance_play(dur=9.0):
    """X1 alone in a legal guarding stance for the cylinder explainer: weight shifts, active hands, then both arms go
    straight up (the space above), then back to the stance. Feet never move."""
    feet0 = [[0.01, 4.25, r3(HX + 0.1)], [0.49, 4.25, r3(HX - 0.1)]]
    pel = [[0, 0.25, 4.25, 0.79], [1.2, 0.235, 4.252, 0.78], [2.4, 0.265, 4.248, 0.785], [3.6, 0.24, 4.25, 0.78], [4.6, 0.25, 4.25, 0.8],
           [5.4, 0.25, 4.25, 0.9], [6.6, 0.25, 4.25, 0.91], [7.4, 0.25, 4.25, 0.8], [dur, 0.255, 4.25, 0.79]]
    body = [[0, HX, 0, 0, 0.28, 0], [1.2, HX, 0, 0.02, 0.27, 0.02], [2.4, HX, 0, -0.02, 0.29, -0.02], [4.6, HX, 0, 0, 0.27, 0],
            [5.4, HX, 0, 0, 0.06, 0], [6.6, HX, 0, 0, 0.05, 0], [7.4, HX, 0, 0, 0.26, 0], [dur, HX, 0, 0, 0.27, 0]]
    hands = {k: [[0, 0.36, 0.3, -0.25, 0], [4.6, 0.36, 0.3, -0.25, 0], [5.3, 0.1, 0.1, UP, 1], [6.7, 0.1, 0.1, UP, 1], [7.4, 0.36, 0.3, -0.25, 0]]
             for k in ("0", "1")}
    look = [[0, 0.25, 9.0, 1.4], [dur, 0.25, 9.0, 1.4]]
    x1 = choreo(feet0, [], pel, body, look, "defender", {}, hands)
    # the attacker in triple threat 2.3 m away, ball held in both hands (gives the stance a reason; mostly off frame)
    o1 = choreo([[0.47, 6.55, r3(H0 + 0.12)], [0.05, 6.5, r3(H0 - 0.12)]], [],
                [[0, 0.26, 6.52, 0.86], [3.0, 0.27, 6.52, 0.85], [6.0, 0.25, 6.52, 0.86], [dur, 0.26, 6.52, 0.86]],
                [[0, H0, 0, 0, 0.3, 0], [dur, H0, 0, 0, 0.3, 0]], [[0, 0.25, 3.9, 1.3], [dur, 0.25, 3.9, 1.3]], "attacker",
                {"gather": 0.0}, ballKeys=[[0, 0.3, 0.12, 0.12], [dur, 0.3, 0.12, 0.12]])
    ch = {"X1": x1, "O1": o1}
    return {"id": "cyl-stance", "title": "Cylinder explainer: legal guarding stance", "duration": dur, "kitSet": "iq",
            "concept": "Cylinder boundaries of a defender (art. 33.1): palms, buttocks, outer edge of arms and legs; space above",
            "source": "Original E2A (owner brief 2026-12-01)", "players": [{"id": "X1", "team": "X", "role": "Defender in stance"}, {"id": "O1", "team": "O", "role": "Attacker, triple threat"}],
            "ball": [{"type": "hold", "player": "O1", "from": 0, "to": dur}], "ballHolder": "O1", "marks": {"armsUp": 5.3, "armsDown": 6.7}, "actions": {}, "tracks": tracks(ch, dur), "choreo": ch}


if __name__ == "__main__":
    for p in (play("cyl-legal", "Cylinder: legal verticality, the attacker causes the contact", True, 4.2),
              play("cyl-illegal", "Cylinder: the defender reaches out of his cylinder", False, 3.6), stance_play()):
        json.dump(p, open(os.path.join(OUT, p["id"] + ".json"), "w"), indent=1)
        print("wrote", p["id"])
