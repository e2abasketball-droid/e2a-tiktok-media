#!/usr/bin/env python3
"""E2A DEFENSIVE MASTERCLASS - PART 1 (owner brief 2026-12-01 22:12Z): the 1v1 scenes.
  python3 tactical/specs/_gen-dm1.py            -> tactical/plays/dm1-*.json + tactical/episodes/dm1/plays-qc.json
Same two athletes in every scene (O1 attacker 1.88 m, light kit; X1 defender 1.91 m, navy kit), same court spot (top of
the key; Fix 4 is the same local scene rotated onto the left wing so the baseline and the help exist), authored footwork
(src/t3d/choreo.ts via tactical/specs/_dm1_lib.py).

Scenes (play ids):
  dm1-hook       X1 badly set (high, narrow, LEFT foot forward, 0.75 m): O1 hesitates, crosses over to the left hand and
                 attacks X1's right side; X1 has to swing his forward foot round, lunges and loses his balance.
  dm1-t1-close   FIX 1 wrong, too close (0.62 m): one sharp first step to O1's right, X1 reacts 0.3 s late and trails.
  dm1-t1-far     FIX 1 wrong, too far (2.3 m): O1 rises into an uncontested three; X1's late closeout cannot contest.
  dm1-contain    FIX 1 + FIX 2 right: 1.1 m cushion; the same first step; X1 reads the direction early, push-steps
                 (lead foot first, feet never cross), hips open, chest stays on the ball: O1 is cut off and retreats.
  dm1-t2-reach   FIX 2 wrong: same drive from 1.1 m, X1's feet stay planted, the left arm reaches across - late, it
                 swipes behind the ball (no contact) and O1 is gone.
  dm1-t3-passive FIX 3 wrong: hands hang, O1 looks at the open wing (O2), then rises into a comfortable jumper.
  dm1-t3-active  FIX 3 right: lead hand in the passing lane to O2, the other hand mirrors the ball; O1 picks up and
                 shoots, X1 closes one short step and contests VERTICALLY (no contact): the shot misses.
  dm1-t4-square  FIX 4 wrong (left wing): X1 square, O1 attacks the middle (no help there).
  dm1-t4-angle   FIX 4 right: X1 changes stance (top foot up, hips angled to the baseline, half a body to the middle),
                 O1 takes the baseline lane he was given, X1 rides his hip, the help X2 steps up: O1 stops.
  dm1-t5-lunge   FIX 5 wrong: X1 recovers from help with long strides and a final lunge; O1 drives past his momentum.
  dm1-t5-chop    FIX 5 right: sprint, then short braking steps (weight back over the feet), stance at 1.1 m, the
                 same drive, push-off and slide: contained.
  dm1-close      CLOSING: 1.1 m, active hands, O1 crosses over and drives, X1 slides and stays in front, O1 crosses
                 back low - the ball is exposed for a moment (the next episode starts here; nothing is taken)."""
import importlib.util, json, math, os, sys

D = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("dm1lib", os.path.join(D, "_dm1_lib.py"))
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
Actor, PI = L.Actor, L.PI
OUT = os.path.join(os.path.dirname(D), "plays")
EP = os.path.join(os.path.dirname(D), "episodes", "dm1")
HO, HX = -PI / 2, PI / 2           # attacker / defender headings at the top of the key
V2 = "--v2" in sys.argv            # V2 realism pass (owner brief 2026-12-02): python3 _gen-dm1.py --v2
SEP = {"dm1-t1-close": lambda t: 0.72 if t < 0.55 else 0.97, "dm1-hook": 0.97}   # per-play minimum pelvis distance (m)
XS = (0.0, 6.9)                    # X1's set spot (pelvis) in every top-of-the-key scene
RIM = [0.0, 1.575, 3.05]
FAR = 9.9                          # gather time used when the attacker keeps his dribble to the end


def attacker(y, x=0.0, z=0.87):
    a = Actor("O1", "O", x, y, HO, z, lean=0.22, width=0.21, toe=0.14)
    return a


def defender(x=XS[0], y=XS[1], z=0.79, width=0.31, lean=0.32, heading=HX):
    return Actor("X1", "X", x, y, heading, z, lean=lean, width=width, toe=0.18)


def dribble(a, floor, side=None, k0=(0.3, 0.2, 0.08)):
    a.extra["ballKeys"] = [[0.0, *k0]]
    a.extra["dribble"] = {"from": 0.0, "n": len(floor), "floor": floor, **({"side": side} if side else {})}
    a.ev["gather"] = FAR


def look_follow(a, other, t0, t1, z=1.05, dt=0.2):
    t = t0
    while t <= t1 + 1e-9:
        p = other.pos(t)
        a.lk(t, p[0], p[1], z)
        t = round(t + dt, 4)


def stance_idle(a, t0, t1, amp=0.012, z=None, x=None, y=None):
    """active feet: small weight shifts in the stance (no frozen bodies)"""
    p0 = a.pos(t0)
    x = p0[0] if x is None else x
    y = p0[1] if y is None else y
    z = p0[2] if z is None else z
    t, k = t0 + 0.35, 1
    while t < t1 - 0.2:
        a.p(t, x + amp * k, y, z - 0.008 * (k > 0))
        k = -k
        t += 0.38


def play(pid, title, concept, actors, dur, holder="O1", marks=None, **extra):
    ch = {a.pid: a.choreo("attacker" if a is actors[0] and holder == a.pid else "defender") for a in actors}
    p = {"id": pid, "title": title, "duration": dur, "kitSet": "iq", "concept": concept,
         "source": "Original E2A scene (owner brief 2026-12-01 22:12Z, Defensive Masterclass Part 1)",
         "players": [{"id": a.pid, "team": a.team, "role": a.extra.pop("_role", "")} for a in actors],
         "ball": [{"type": "hold", "player": holder, "from": 0, "to": dur}], "ballHolder": holder,
         "marks": marks or {}, "actions": {}, "choreo": ch, "series": "E2A Defensive Masterclass", "episode": "Part 1"}
    p.update(extra)
    for c in ch.values():
        c.pop("_role", None)
    if V2:  # V2 (2026-12-02): capsule-aware spacing on the choreography (qc-dm-collide.mts), "too close" shots keep 0.72 m
        p["separation"] = L.separate(ch, dur, dmin=SEP.get(pid, 0.86))
        p["armAvoid"] = True  # choreo.ts opt-in: free arms clear the other bodies
        p["ballAvoid"] = True  # choreo.ts opt-in: the dribble clears the dribbler's own legs
    p["tracks"] = L.tracks(ch, dur)
    return p


def rotate(p, th):
    p["choreo"] = {k: L.rotate_choreo(c, th) for k, c in p["choreo"].items()}
    p["tracks"] = L.tracks(p["choreo"], p["duration"])
    p["stage"] = {"rotation": th, "about": list(L.BASKET)}
    return p


# =========================================================================================== the attacker's drive
def drive_right(a, t0, y0, x0=0.0, depth=6, outside=0.0):
    """explosive first step to O1's right (-x) from (x0, y0): right foot first, then a straight-line attack downhill.
    returns the key times. `outside` widens the path (m)."""
    s = [(1, t0, t0 + 0.24, x0 - 0.62 - outside, y0 - 0.42),            # first step: long, low, right foot
         (0, t0 + 0.12, t0 + 0.48, x0 - 0.92 - outside, y0 - 1.05),      # push foot comes through
         (1, t0 + 0.4, t0 + 0.7, x0 - 0.86 - outside, y0 - 1.8),
         (0, t0 + 0.62, t0 + 0.92, x0 - 0.58 - outside * 0.7, y0 - 2.5),
         (1, t0 + 0.84, t0 + 1.14, x0 - 0.36 - outside * 0.4, y0 - 3.2),
         (0, t0 + 1.06, t0 + 1.36, x0 - 0.06, y0 - 3.85),
         (1, t0 + 1.28, t0 + 1.58, x0 - 0.02, y0 - 4.5)][:depth]
    pel = [(t0 - 0.06, x0 + 0.03, y0 + 0.02, 0.84),                     # load: sink before the push
           (t0 + 0.24, x0 - 0.4 - outside, y0 - 0.28, 0.79),
           (t0 + 0.48, x0 - 0.86 - outside, y0 - 0.82, 0.83),
           (t0 + 0.7, x0 - 0.88 - outside, y0 - 1.55, 0.87),
           (t0 + 0.92, x0 - 0.68 - outside * 0.8, y0 - 2.25, 0.88),
           (t0 + 1.14, x0 - 0.45 - outside * 0.5, y0 - 2.95, 0.89),
           (t0 + 1.36, x0 - 0.2, y0 - 3.62, 0.89),
           (t0 + 1.58, x0 - 0.03, y0 - 4.28, 0.89)][:depth + 1]
    for f, li, la, x, y in s:
        a.st(f, li, la, at=(x, y), yaw=HO - 0.35 if la < t0 + 0.6 else HO - 0.15)
    for k in pel:
        a.p(*k)
    a.b(t0 - 0.06, HO + 0.05, 0, 0.08, 0.3).b(t0 + 0.24, HO - 0.55, -0.05, -0.1, 0.52, -0.06).b(t0 + 0.5, HO - 0.45, 0, -0.05, 0.42)
    a.b(t0 + 0.9, HO - 0.2, 0, 0, 0.32).b(t0 + 1.4, HO - 0.05, 0, 0, 0.28)
    return {"step1": t0 + 0.24, "by": t0 + 0.48}


# =========================================================================================== scenes
def t1_close():
    a, x = attacker(XS[1] + 0.62), defender(z=0.82, lean=0.27)
    dribble(a, [0.22, 0.54, 0.86, 1.2, 1.62, 2.06, 2.5, 2.94], k0=(0.3, 0.22, 0.08))
    a.p(0.5, 0.02, XS[1] + 0.63, 0.86)
    m = drive_right(a, 0.92, XS[1] + 0.62, outside=0.12, depth=7)
    a.p(3.2, 0.05, 1.9, 0.89)
    a.st(0, 2.42, 2.72, at=(0.18, 2.55)).st(1, 2.64, 2.94, at=(0.0, 1.95)).p(2.94, 0.04, 2.15, 0.89)
    look_follow(a, x, 0, 1.0)
    a.lk(1.3, -0.4, 3.0, 1.2).lk(2.0, 0.0, 1.575, 2.6)
    # X1: too close and a touch high; reacts 0.32 s after the step, opens, crossover-runs, trails the hip
    stance_idle(x, 0, 1.1)
    x.p(1.24, 0.0, XS[1], 0.81).p(1.5, -0.12, 6.62, 0.83).p(1.78, -0.2, 6.08, 0.88).p(2.04, -0.08, 5.45, 0.9).p(2.3, 0.12, 4.82, 0.9)
    x.p(2.56, 0.3, 4.2, 0.9).p(2.82, 0.38, 3.6, 0.9).p(3.2, 0.4, 2.9, 0.9)
    x.b(1.24, HX, 0, 0, 0.28).b(1.5, HX + 1.0, 0.25, -0.2, 0.36, 0.1).b(1.8, HX + 2.2, 0.1, -0.35, 0.4, 0.06).b(2.1, HX + 2.95, 0, -0.2, 0.34)
    x.b(2.6, HX + 3.1, 0, 0, 0.3).b(3.2, HX + 3.1, 0, 0, 0.3)
    x.st(0, 1.3, 1.52, at=(-0.36, 6.42), yaw=HX + 1.4)                  # drop step, late
    x.st(1, 1.48, 1.78, at=(-0.12, 5.9), yaw=HX + 2.6)                  # crossover run
    x.st(0, 1.72, 2.02, at=(-0.2, 5.3), yaw=HX + 3.0).st(1, 1.96, 2.26, at=(0.24, 4.7), yaw=HX + 3.1)
    x.st(0, 2.2, 2.5, at=(0.12, 4.08), yaw=HX + 3.1).st(1, 2.44, 2.74, at=(0.55, 3.5), yaw=HX + 3.1)
    x.st(0, 2.68, 2.98, at=(0.28, 2.95), yaw=HX + 3.1)
    look_follow(x, a, 0, 3.2, 1.0)
    return play("dm1-t1-close", "FIX 1 wrong: too close - one sharp step beats you", "Too close: no time to react to a quick first step",
                [a, x], 3.2, marks={"step1": m["step1"], "beaten": 1.55, "react": 1.24}, gap0=0.62)


def t1_far():
    a, x = attacker(XS[1] + 2.4, z=0.88), defender(z=0.8)
    a.extra["ballKeys"] = [[0.0, 0.3, 0.2, 0.08], [0.95, 0.3, 0.08, 0.18], [1.12, 0.26, 0.06, 0.42], [1.3, 0.18, 0.1, 0.95], [1.42, 0.12, 0.14, 1.18]]
    if V2:  # same fix as shot(): the gather in front of the bulky chest, not inside it
        a.extra["ballKeys"] = [[0.0, 0.3, 0.2, 0.08], [0.95, 0.44, 0.1, 0.18], [1.12, 0.42, 0.08, 0.42], [1.3, 0.32, 0.1, 0.95], [1.42, 0.22, 0.14, 1.18]]
    a.extra["dribble"] = {"from": 0.0, "n": 3, "floor": [0.24, 0.56, 0.86]}
    a.ev.update({"gather": 0.95, "release": 1.42, "land": 1.78})
    a.extra["flight"] = {"rim": [0.03, 1.58, 3.06], "tRim": 2.4}
    y0 = XS[1] + 2.4
    a.p(0.95, 0.0, y0, 0.84).p(1.12, 0.0, y0, 0.76).p(1.24, 0.0, y0 - 0.02, 0.95)
    a.p(1.36, 0.0, y0 - 0.04, 1.18).p(1.48, 0.0, y0 - 0.05, 1.24).p(1.62, 0.0, y0 - 0.06, 1.14).p(1.78, 0.0, y0 - 0.07, 0.9)
    a.p(1.92, 0.0, y0 - 0.07, 0.8).p(2.3, 0.0, y0 - 0.07, 0.88).p(2.8, 0.0, y0 - 0.07, 0.9)
    a.b(0.95, HO, 0, 0, 0.18).b(1.12, HO, 0, 0, 0.26).b(1.3, HO, 0, 0, 0.06).b(1.8, HO, 0, 0, 0.1).b(2.8, HO, 0, 0, 0.12)
    a.st(0, 1.24, 1.8, at=(0.21, y0 - 0.06), h=0.3).st(1, 1.24, 1.8, at=(-0.21, y0 - 0.08), h=0.3)
    a.lk(0, 0, 1.575, 2.2).lk(2.8, 0, 1.575, 3.0)
    # X1: too far; a late closeout (three steps) that cannot reach the shot
    stance_idle(x, 0, 1.0)
    x.p(1.06, 0, XS[1], 0.79).p(1.3, 0, XS[1] + 0.5, 0.84).p(1.55, 0, XS[1] + 1.05, 0.88).p(1.8, 0, XS[1] + 1.3, 0.9).p(2.8, 0, XS[1] + 1.33, 0.92)
    x.st(1, 1.08, 1.32, at=(0.18, XS[1] + 0.62)).st(0, 1.26, 1.52, at=(-0.2, XS[1] + 1.15)).st(1, 1.5, 1.74, at=(0.26, XS[1] + 1.3))
    x.b(1.06, HX, 0, 0, 0.3).b(1.4, HX, 0, 0, 0.4).b(1.8, HX, 0, 0, 0.18).b(2.8, HX, 0, 0, 0.15)
    for s in "01":
        x.hand(int(s), 1.3, 0.36, 0.3, -0.25, 0).hand(int(s), 1.6, 0.12, 0.2, 0.5 if s == "1" else 0.1, 1 if s == "1" else 0.5).hand(int(s), 2.3, 0.15, 0.2, 0.45 if s == "1" else 0.0, 0.8 if s == "1" else 0.3)
    look_follow(x, a, 0, 1.4, 1.1)
    x.lk(1.8, 0, 1.575, 3.0)
    return play("dm1-t1-far", "FIX 1 wrong: too far - an uncontested jumper", "Too far: the shooter rises without a contest",
                [a, x], 2.8, marks={"release": 1.42, "rim": 2.4}, gap0=2.4)


def contain(pid="dm1-contain", gap=1.1):
    a, x = attacker(XS[1] + gap), defender()
    y0 = XS[1] + gap
    dribble(a, [0.22, 0.54, 0.86, 1.2, 1.58, 1.98, 2.36, 2.72, 3.08, 3.44])
    a.p(0.5, 0.02, y0 + 0.01, 0.86)
    t0 = 0.92
    # same explosive first step as the beaten scenes, then cut off: plant, stop, retreat dribble
    a.st(1, t0, t0 + 0.24, at=(-0.62, y0 - 0.42), yaw=HO - 0.35).st(0, t0 + 0.12, t0 + 0.48, at=(-0.92, y0 - 0.95), yaw=HO - 0.4)
    a.st(1, t0 + 0.4, t0 + 0.68, at=(-1.14, y0 - 1.1), yaw=HO - 0.6)                  # the defender is there: braking plant
    a.st(0, t0 + 0.86, t0 + 1.12, at=(-0.95, y0 - 0.85), yaw=HO - 0.3, h=0.07)        # retreat step 1
    a.st(1, t0 + 1.1, t0 + 1.38, at=(-1.22, y0 - 0.55), yaw=HO - 0.2, h=0.07)         # retreat step 2
    a.st(0, t0 + 1.5, t0 + 1.8, at=(-0.82, y0 - 0.3), yaw=HO - 0.1, h=0.06)
    a.p(t0 - 0.06, 0.03, y0 + 0.02, 0.84).p(t0 + 0.24, -0.4, y0 - 0.28, 0.79).p(t0 + 0.48, -0.86, y0 - 0.82, 0.8)
    a.p(t0 + 0.68, -0.98, y0 - 0.8, 0.79).p(t0 + 0.9, -1.02, y0 - 0.7, 0.82).p(t0 + 1.2, -1.04, y0 - 0.56, 0.85)
    a.p(t0 + 1.5, -1.02, y0 - 0.48, 0.86).p(t0 + 1.9, -1.0, y0 - 0.4, 0.87).p(3.6, -0.98, y0 - 0.38, 0.87)
    a.b(t0 - 0.06, HO + 0.05, 0, 0.08, 0.3).b(t0 + 0.24, HO - 0.55, -0.05, -0.1, 0.5, -0.06).b(t0 + 0.5, HO - 0.5, 0, -0.05, 0.42)
    a.b(t0 + 0.7, HO - 0.35, 0, 0, 0.2).b(t0 + 1.0, HO - 0.15, 0, 0, 0.18).b(t0 + 1.5, HO - 0.05, 0, 0.05, 0.22).b(3.6, HO, 0, 0, 0.22)
    a.lk(0, 0, XS[1], 1.2).lk(t0 + 0.3, -0.6, 4.0, 1.2).lk(t0 + 0.8, -0.8, XS[1], 1.3).lk(3.6, -0.9, XS[1] - 0.3, 1.3)
    # X1: reads the step at once (0.12 s), push-steps with the LEAD (left) foot, the trail foot follows, never crosses
    stance_idle(x, 0, 0.95)
    r = t0 + 0.12
    x.p(r, 0.0, XS[1], 0.78).p(r + 0.2, -0.3, XS[1] - 0.08, 0.76).p(r + 0.38, -0.6, XS[1] - 0.18, 0.77)
    x.p(r + 0.58, -0.88, XS[1] - 0.32, 0.77).p(r + 0.8, -1.06, XS[1] - 0.42, 0.78).p(r + 1.1, -1.12, XS[1] - 0.46, 0.79).p(3.6, -1.12, XS[1] - 0.46, 0.79)
    x.st(0, r, r + 0.18, at=(-0.66, XS[1] - 0.12), yaw=HX + 0.55)          # lead foot: a push step, wide, slightly back
    x.st(1, r + 0.16, r + 0.34, at=(-0.24, XS[1] - 0.2), yaw=HX + 0.3, h=0.05)   # trail foot: a short replace, no cross
    x.st(0, r + 0.32, r + 0.52, at=(-1.24, XS[1] - 0.4), yaw=HX + 0.6)
    x.st(1, r + 0.5, r + 0.7, at=(-0.82, XS[1] - 0.46), yaw=HX + 0.25, h=0.05)
    x.st(0, r + 0.74, r + 0.94, at=(-1.42, XS[1] - 0.48), yaw=HX + 0.35, h=0.05)
    x.b(r, HX, 0, 0, 0.32).b(r + 0.2, HX + 0.45, 0.2, -0.2, 0.36, 0.05).b(r + 0.55, HX + 0.5, 0.15, -0.25, 0.36, 0.03)
    x.b(r + 0.95, HX + 0.3, 0.05, -0.12, 0.33).b(3.6, HX + 0.25, 0, -0.1, 0.32)
    look_follow(x, a, 0, 3.6, 1.0)
    return play(pid, "FIX 1-2 right: cushion + feet first - the same drive is contained",
                "Reaction space and early feet: the defender beats the angle with a push step and stays balanced",
                [a, x], 3.6, marks={"step1": t0 + 0.24, "react": r, "plant": r + 0.18, "cutoff": t0 + 0.68}, gap0=gap)


def t2_reach():
    a, x = attacker(XS[1] + 1.1), defender(z=0.8)
    y0 = XS[1] + 1.1
    dribble(a, [0.22, 0.54, 0.86, 1.22, 1.66, 2.1, 2.54, 2.98])
    a.p(0.5, 0.02, y0 + 0.01, 0.86)
    m = drive_right(a, 0.92, y0, outside=0.1, depth=7)
    a.p(3.1, 0.06, y0 - 5.4, 0.89)
    a.run(2.5, 3.1)
    a.lk(0, 0, XS[1], 1.2).lk(1.3, -0.5, 3.5, 1.2).lk(2.2, 0, 1.575, 2.6)
    # X1: feet stay; at 1.3 the left arm swings across toward the ball, he leans and rolls - the ball is already gone
    stance_idle(x, 0, 1.2)
    x.p(1.3, -0.02, XS[1], 0.79).p(1.55, -0.12, XS[1] + 0.03, 0.77).p(1.8, -0.14, XS[1] - 0.04, 0.79).p(2.1, -0.08, XS[1] - 0.3, 0.84)
    x.p(2.4, 0.0, XS[1] - 0.8, 0.88).p(3.1, 0.15, XS[1] - 1.9, 0.9)
    x.b(1.3, HX, 0, 0, 0.32).b(1.55, HX + 0.25, 0, 0.35, 0.5, 0.22).b(1.8, HX + 0.45, 0.1, 0.3, 0.5, 0.18)
    x.b(2.1, HX + 1.6, 0.2, -0.1, 0.4).b(2.4, HX + 2.8, 0, 0, 0.35).b(3.1, HX + 3.1, 0, 0, 0.3)
    x.hand(0, 1.25, 0.36, 0.3, -0.25, 0).hand(0, 1.42, 0.5, 0.42, -0.32, 1).hand(0, 1.62, 0.62, 0.3, -0.42, 1).hand(0, 1.85, 0.5, 0.1, -0.45, 0.8).hand(0, 2.15, 0.36, 0.3, -0.25, 0)
    x.st(0, 1.92, 2.14, at=(-0.42, XS[1] - 0.45), yaw=HX + 1.8).st(1, 2.08, 2.36, at=(-0.08, XS[1] - 0.95), yaw=HX + 2.8)
    x.st(0, 2.3, 2.6, at=(-0.15, XS[1] - 1.55), yaw=HX + 3.0).st(1, 2.54, 2.84, at=(0.3, XS[1] - 2.1), yaw=HX + 3.1)
    look_follow(x, a, 0, 3.1, 1.0)
    return play("dm1-t2-reach", "FIX 2 wrong: the reach - hands before feet", "Reaching instead of moving the feet: late, off balance, no stop",
                [a, x], 3.1, marks={"step1": m["step1"], "reach": 1.6, "react": 1.3}, gap0=1.1)


def wing_teammate():
    o2 = Actor("O2", "O", -4.6, 6.2, math.atan2(XS[1] + 1.1 - 6.2, 0.2 + 4.6), 0.9, lean=0.15, width=0.22)
    for s in (0, 1):
        o2.hand(s, 0, 0.3, 0.35, 0.05, 1).hand(s, 3.0, 0.3, 0.35, 0.05, 1)
    o2.lk(0, 0.2, XS[1] + 1.1, 1.3)
    o2.extra["_role"] = "Teammate on the wing: the passing target"
    return o2


def shot(a, y0, x0, tg, tr, rim, miss=None, dribble_floor=None):
    a.extra["ballKeys"] = [[0.0, 0.3, 0.2, 0.08], [tg, 0.3, 0.08, 0.18], [tg + 0.17, 0.26, 0.06, 0.42], [tr - 0.12, 0.18, 0.1, 0.95], [tr, 0.12, 0.14, 1.18]]
    if V2:  # the gather / dip in front of the BULKY V3.2 chest (the V1 keys put the ball 0.18 m into the trunk mesh)
        a.extra["ballKeys"] = [[0.0, 0.3, 0.2, 0.08], [tg, 0.44, 0.1, 0.18], [tg + 0.17, 0.42, 0.08, 0.42], [tr - 0.12, 0.32, 0.1, 0.95], [tr, 0.22, 0.14, 1.18]]
    a.extra["dribble"] = {"from": 0.0, "n": len(dribble_floor), "floor": dribble_floor}
    a.ev.update({"gather": tg, "release": tr, "land": tr + 0.36})
    fl = {"rim": rim, "tRim": tr + 0.95}
    if miss:
        fl["miss"] = miss
    a.extra["flight"] = fl
    a.p(tg, x0, y0, 0.84).p(tg + 0.17, x0, y0, 0.76).p(tr - 0.18, x0, y0 - 0.02, 0.95)
    a.p(tr - 0.06, x0, y0 - 0.04, 1.18).p(tr + 0.06, x0, y0 - 0.05, 1.24).p(tr + 0.2, x0, y0 - 0.06, 1.14).p(tr + 0.36, x0, y0 - 0.07, 0.9)
    a.p(tr + 0.5, x0, y0 - 0.07, 0.8).p(tr + 0.9, x0, y0 - 0.07, 0.88).p(tr + 1.4, x0, y0 - 0.07, 0.9)
    a.b(tg, HO, 0, 0, 0.18).b(tg + 0.17, HO, 0, 0, 0.26).b(tr - 0.12, HO, 0, 0, 0.06).b(tr + 0.4, HO, 0, 0, 0.1).b(tr + 1.4, HO, 0, 0, 0.12)
    a.st(0, tr - 0.18, tr + 0.38, at=(x0 + 0.21, y0 - 0.06), h=0.3).st(1, tr - 0.18, tr + 0.38, at=(x0 - 0.21, y0 - 0.08), h=0.3)


def t3(active):
    y0, x0 = XS[1] + 1.15, 0.2
    a = attacker(y0, x=x0)
    o2 = wing_teammate()
    if active:
        x = defender(x=-0.08, z=0.78, lean=0.33)
    else:
        x = defender(z=0.9, lean=0.14, width=0.24)
    tg, tr = (1.15, 1.6) if active else (1.0, 1.45)
    shot(a, y0, x0, tg, tr, [0.03, 1.58, 3.06] if not active else [-0.12, 1.42, 3.08],
         miss={"out": [-0.9, 3.4, 0.121], "tOut": tr + 1.5} if active else None,
         dribble_floor=[0.24, 0.56, 0.88] if not active else [0.24, 0.56, 0.88, 1.06])
    # O1 looks at the wing (the pass), then decides
    a.lk(0, 0, XS[1], 1.3).lk(0.45, -4.6, 6.2, 1.5).lk(0.8, -4.6, 6.2, 1.5).lk(1.0 if not active else 1.05, 0, 1.575, 3.0).lk(3.2, 0, 1.575, 3.0)
    a.b(0.45, HO - 0.35, 0, -0.25, 0.2).b(0.85, HO - 0.35, 0, -0.25, 0.2)
    if active:
        stance_idle(x, 0, 1.1)
        # lead (left) hand up in the lane toward the wing, right hand mirrors the ball; then a short step and a VERTICAL contest
        x.hand(0, 0.0, 0.5, 0.38, 0.12, 1).hand(0, 0.5, 0.56, 0.4, 0.2, 1).hand(0, 1.0, 0.52, 0.38, 0.14, 1).hand(0, 1.35, 0.36, 0.3, -0.2, 0.6).hand(0, 2.2, 0.36, 0.3, -0.25, 0.3)
        x.hand(1, 0.0, 0.32, 0.36, -0.12, 1).hand(1, 0.9, 0.3, 0.36, -0.08, 1).hand(1, 1.32, 0.12, 0.2, 0.3, 1).hand(1, tr - 0.06, 0.06, 0.12, 0.56, 1)
        x.hand(1, tr + 0.4, 0.06, 0.12, 0.56, 1).hand(1, tr + 0.8, 0.3, 0.3, -0.1, 0.6)
        x.p(1.15, -0.08, XS[1], 0.78).p(1.42, -0.02, XS[1] + 0.16, 0.86).p(tr, 0.0, XS[1] + 0.2, 0.98).p(tr + 0.25, 0.0, XS[1] + 0.2, 1.08)
        x.p(tr + 0.5, 0.0, XS[1] + 0.18, 0.92).p(3.2, 0.0, XS[1] + 0.18, 0.86)
        x.st(1, 1.18, 1.38, at=(0.24, XS[1] + 0.2), yaw=HX - 0.12, h=0.05).st(0, 1.3, 1.48, at=(-0.3, XS[1] + 0.12), yaw=HX + 0.12, h=0.05)
        x.b(1.15, HX, 0, 0, 0.33).b(1.42, HX, 0, 0, 0.2).b(tr, HX, 0, 0, 0.04).b(tr + 0.6, HX, 0, 0, 0.12).b(3.2, HX, 0, 0, 0.18)
    else:
        stance_idle(x, 0, 1.3, amp=0.006)
        for s in (0, 1):
            x.hand(s, 0.0, 0.1, 0.06, -0.56, 1).hand(s, 1.3, 0.1, 0.06, -0.56, 1).hand(s, 1.7, 0.2, 0.25, 0.1 if s else -0.3, 0.7).hand(s, 2.4, 0.2, 0.25, 0.0 if s else -0.3, 0.6)
        x.b(1.3, HX, 0, 0, 0.14).b(1.7, HX, 0, 0, 0.18).b(3.2, HX, 0, 0, 0.18)
    look_follow(x, a, 0, 3.2, 1.2)
    mk = {"look": 0.45, "gather": tg, "release": tr, "rim": tr + 0.95}
    return play("dm1-t3-active" if active else "dm1-t3-passive",
                "FIX 3 right: active hands - lane pressured, legal vertical contest" if active else "FIX 3 wrong: hands hanging - easy pass, easy shot",
                "Active hands disrupt options without gambling" if active else "Passive hands: the passing lane and the shot are free",
                [a, x, o2], 3.2, marks=mk, gap0=1.15, laneTo="O2")


def t4(angle):
    """local scene at the top of the key, rotated onto the left wing: O1's right (-x local) = baseline, his left = middle"""
    y0 = XS[1] + 1.15
    a = attacker(y0)
    x = defender()
    h2 = Actor("X2", "X", -2.3, 3.4, math.atan2(y0 - 3.4, 2.3), 0.84, lean=0.25, width=0.28)
    h2.extra["_role"] = "Help defender on the baseline side"
    dur = 3.6
    if not angle:
        dribble(a, [0.22, 0.54, 0.86, 1.2, 1.62, 2.06, 2.5, 2.94], side=[[0, 0.2], [0.55, 0.2], [0.78, -0.2], [dur, -0.2]])
        a.p(0.5, 0.02, y0, 0.86)
        t0 = 1.0
        # drive to his LEFT (+x local = the middle): left foot first (mirror of drive_right)
        s = [(0, t0, t0 + 0.24, 0.62, y0 - 0.42), (1, t0 + 0.12, t0 + 0.48, 0.95, y0 - 1.05), (0, t0 + 0.4, t0 + 0.7, 0.92, y0 - 1.8),
             (1, t0 + 0.62, t0 + 0.92, 0.7, y0 - 2.5), (0, t0 + 0.84, t0 + 1.14, 0.55, y0 - 3.2), (1, t0 + 1.06, t0 + 1.36, 0.25, y0 - 3.85),
             (0, t0 + 1.28, t0 + 1.58, 0.3, y0 - 4.5)]
        for f, li, la, xx, yy in s:
            a.st(f, li, la, at=(xx, yy), yaw=HO + 0.3)
        for k in [(t0 - 0.06, -0.03, y0 + 0.02, 0.84), (t0 + 0.24, 0.42, y0 - 0.28, 0.79), (t0 + 0.48, 0.9, y0 - 0.82, 0.83), (t0 + 0.7, 0.92, y0 - 1.55, 0.87),
                  (t0 + 0.92, 0.75, y0 - 2.25, 0.88), (t0 + 1.14, 0.6, y0 - 2.95, 0.89), (t0 + 1.36, 0.42, y0 - 3.62, 0.89), (t0 + 1.58, 0.35, y0 - 4.28, 0.89), (dur, 0.3, y0 - 5.2, 0.89)]:
            a.p(*k)
        a.b(t0 - 0.06, HO - 0.05, 0, -0.08, 0.3).b(t0 + 0.24, HO + 0.55, 0.05, 0.1, 0.52, 0.06).b(t0 + 0.5, HO + 0.45, 0, 0.05, 0.42).b(t0 + 0.9, HO + 0.2, 0, 0, 0.32).b(t0 + 1.4, HO + 0.1, 0, 0, 0.28)
        a.lk(0, 0, XS[1], 1.2).lk(0.6, 0.9, 4.5, 1.2).lk(t0 + 0.4, 0.6, 3.0, 1.3).lk(dur, 0.2, 1.575, 2.5)
        a.run(t0 + 1.58, dur)
        stance_idle(x, 0, 1.25)
        x.p(1.32, 0.0, XS[1], 0.8).p(1.6, 0.2, XS[1] - 0.25, 0.84).p(1.9, 0.38, XS[1] - 0.8, 0.88).p(2.2, 0.35, XS[1] - 1.45, 0.9).p(2.6, 0.3, XS[1] - 2.2, 0.9).p(dur, 0.2, XS[1] - 3.4, 0.9)
        x.b(1.32, HX, 0, 0, 0.32).b(1.6, HX - 1.0, -0.25, 0.2, 0.38, -0.1).b(1.9, HX - 2.3, 0, 0.3, 0.4).b(2.3, HX - 3.0, 0, 0, 0.33).b(dur, HX - 3.1, 0, 0, 0.3)
        x.st(1, 1.36, 1.58, at=(0.42, XS[1] - 0.4), yaw=HX - 1.3).st(0, 1.54, 1.84, at=(0.18, XS[1] - 0.95), yaw=HX - 2.5)
        x.st(1, 1.78, 2.08, at=(0.55, XS[1] - 1.5), yaw=HX - 3.0).st(0, 2.02, 2.32, at=(0.15, XS[1] - 2.05), yaw=HX - 3.1)
        x.st(1, 2.26, 2.56, at=(0.5, XS[1] - 2.6), yaw=HX - 3.1).st(0, 2.5, 2.8, at=(0.1, XS[1] - 3.15), yaw=HX - 3.1)
        x.run(2.8, dur)
        mk = {"step1": t0 + 0.24, "beaten": 1.7}
        # help stays home, too far from the middle drive
        stance_idle(h2, 0, dur)
        look_follow(h2, a, 0, dur, 1.1)
    else:
        dribble(a, [0.22, 0.54, 0.86, 1.2, 1.55, 1.95, 2.35, 2.72, 3.08, 3.44])
        a.p(0.5, 0.02, y0, 0.86)
        # O1 looks middle (closed), then takes the baseline lane the stance gives him: the contain drive, X2 steps up
        t0 = 1.5
        a.st(1, t0, t0 + 0.24, at=(-0.62, y0 - 0.42), yaw=HO - 0.35).st(0, t0 + 0.12, t0 + 0.48, at=(-0.92, y0 - 0.98), yaw=HO - 0.45)
        a.st(1, t0 + 0.4, t0 + 0.68, at=(-1.12, y0 - 1.5), yaw=HO - 0.7)
        a.st(0, t0 + 0.9, t0 + 1.16, at=(-0.9, y0 - 1.05), yaw=HO - 0.3, h=0.07)
        a.st(1, t0 + 1.14, t0 + 1.42, at=(-1.2, y0 - 0.8), yaw=HO - 0.2, h=0.07)
        a.p(t0 - 0.06, 0.03, y0 + 0.02, 0.84).p(t0 + 0.24, -0.4, y0 - 0.28, 0.79).p(t0 + 0.48, -0.84, y0 - 0.86, 0.8)
        a.p(t0 + 0.68, -0.98, y0 - 1.2, 0.79).p(t0 + 0.95, -1.02, y0 - 1.05, 0.82).p(t0 + 1.3, -1.02, y0 - 0.85, 0.85).p(dur + 0.4, -1.0, y0 - 0.75, 0.87)
        a.b(0.5, HO + 0.2, 0, 0.15, 0.24).b(1.0, HO + 0.15, 0, 0.1, 0.24).b(t0 - 0.06, HO + 0.05, 0, 0.08, 0.3).b(t0 + 0.24, HO - 0.55, -0.05, -0.1, 0.5, -0.06)
        a.b(t0 + 0.5, HO - 0.55, 0, -0.05, 0.42).b(t0 + 0.75, HO - 0.4, 0, 0, 0.2).b(t0 + 1.1, HO - 0.2, 0, 0, 0.2).b(dur + 0.4, HO - 0.1, 0, 0, 0.22)
        a.lk(0, 0, XS[1], 1.2).lk(0.5, 1.2, 4.5, 1.2).lk(1.1, 0.8, 4.2, 1.2).lk(1.4, -1.5, 4.5, 1.2).lk(t0 + 0.7, -1.4, 3.5, 1.3).lk(dur, -0.6, XS[1], 1.3)
        # X1: change of stance 0.55-1.15 (top foot up toward the middle, hips angled to the baseline, half a body middle)
        x.st(1, 0.55, 0.8, at=(0.5, XS[1] + 0.16), yaw=HX - 0.05, h=0.05).st(0, 0.75, 1.0, at=(-0.02, XS[1] - 0.26), yaw=HX + 0.55, h=0.05)
        x.p(0.55, 0.0, XS[1], 0.79).p(0.85, 0.15, XS[1] - 0.02, 0.78).p(1.15, 0.24, XS[1] - 0.05, 0.78).p(1.4, 0.25, XS[1] - 0.05, 0.78)
        x.b(0.55, HX, 0, 0, 0.32).b(1.0, HX + 0.42, 0.12, -0.22, 0.33).b(1.4, HX + 0.45, 0.12, -0.25, 0.33)
        r = t0 + 0.1
        x.p(r, 0.25, XS[1] - 0.05, 0.77).p(r + 0.2, -0.08, XS[1] - 0.18, 0.76).p(r + 0.4, -0.4, XS[1] - 0.36, 0.77).p(r + 0.62, -0.68, XS[1] - 0.6, 0.78)
        x.p(r + 0.9, -0.82, XS[1] - 0.72, 0.79).p(dur + 0.4, -0.84, XS[1] - 0.74, 0.79)
        x.st(0, r, r + 0.18, at=(-0.48, XS[1] - 0.42), yaw=HX + 0.7).st(1, r + 0.16, r + 0.34, at=(0.06, XS[1] - 0.3), yaw=HX + 0.4, h=0.05)
        x.st(0, r + 0.34, r + 0.56, at=(-1.0, XS[1] - 0.8), yaw=HX + 0.75).st(1, r + 0.54, r + 0.74, at=(-0.5, XS[1] - 0.66), yaw=HX + 0.45, h=0.05)
        x.b(r, HX + 0.45, 0.12, -0.25, 0.33).b(r + 0.3, HX + 0.75, 0.2, -0.35, 0.36, 0.04).b(r + 0.8, HX + 0.6, 0.1, -0.25, 0.34).b(dur + 0.4, HX + 0.5, 0.05, -0.2, 0.33)
        mk = {"stance": 0.55, "stanceSet": 1.15, "step1": t0 + 0.24, "react": r, "help": t0 + 0.3}
        # X2 steps up to the drive (two steps), arms wide: the help is there
        stance_idle(h2, 0, t0 + 0.2)
        h2.p(t0 + 0.3, -2.3, 3.4, 0.84).p(t0 + 0.65, -1.95, 3.95, 0.8).p(t0 + 0.95, -1.75, 4.25, 0.8).p(dur + 0.4, -1.72, 4.3, 0.82)
        h2.st(1, t0 + 0.32, t0 + 0.56, dx=0.05, dy=0.1, w=0.3, at=None).st(0, t0 + 0.54, t0 + 0.82, w=0.3)
        h2.b(t0 + 0.3, h2.head(0), 0, 0, 0.25).b(t0 + 0.8, h2.head(0) + 0.15, 0, 0, 0.3)
        look_follow(h2, a, 0, dur + 0.4, 1.1)
        dur += 0.4
    look_follow(x, a, 0, dur, 1.0)
    p = play("dm1-t4-angle" if angle else "dm1-t4-square",
             "FIX 4 right: the stance chooses the lane - baseline into the help" if angle else "FIX 4 wrong: square stance - the dangerous middle is open",
             "Influence the drive: foot, hip and shoulder angle take away one lane and give the other (toward help)" if angle else
             "A square stance protects no lane: the attacker picks the dangerous one",
             [a, x, h2], dur, marks=mk, gap0=1.15, lanes={"danger": "middle", "given": "baseline"})
    return rotate(p, 0.85)


def t5(chop):
    y0, x0 = XS[1] + 1.25, 0.25
    a = attacker(y0, x=x0)
    dur = 3.8
    x = Actor("X1", "X", -1.6, 3.9, math.atan2(y0 - 3.9, x0 + 1.6), 0.9, lean=0.2, width=0.24, toe=0.15)
    hdx = math.atan2(y0 - 3.9, x0 + 1.6)
    dribble(a, [0.25, 0.6, 0.95, 1.3, 1.65, 2.02, 2.42, 2.82, 3.22, 3.62])
    a.p(0.6, x0 + 0.02, y0, 0.86).p(1.1, x0, y0 + 0.01, 0.86)
    look_follow(x, a, 0, dur, 1.0)
    if not chop:
        # three long sprint strides, then a long lunge with the hands high: momentum carries him in
        sp = [(0, 0.0, 0.22, -1.4, 4.3), (1, 0.15, 0.42, -1.05, 4.75), (0, 0.38, 0.66, -0.6, 5.65), (1, 0.62, 0.92, -0.12, 6.5), (0, 0.88, 1.2, 0.12, 7.45)]
        for f, li, la, xx, yy in sp:
            x.st(f, li, la, at=(xx, yy), yaw=hdx)
        x.p(0.15, -1.55, 3.98, 0.88).p(0.42, -1.15, 4.6, 0.9).p(0.66, -0.75, 5.4, 0.93).p(0.92, -0.32, 6.2, 0.93).p(1.2, 0.0, 7.08, 0.86)
        x.p(1.38, 0.08, 7.28, 0.8).p(1.6, 0.06, 7.22, 0.8)
        x.b(0.15, hdx, 0, 0, 0.3).b(0.9, hdx, 0, 0, 0.32).b(1.2, hdx, 0, 0, 0.5).b(1.45, hdx, 0, 0, 0.55, 0.05)
        for s in (0, 1):
            x.hand(s, 0.85, 0.36, 0.3, -0.25, 0).hand(s, 1.15, 0.12, 0.25, 0.48, 1).hand(s, 1.6, 0.18, 0.25, 0.3, 0.8).hand(s, 2.2, 0.36, 0.3, -0.25, 0)
        # O1: one hard step to his left (+x) past the lunge (the defender's momentum is still going in)
        t0 = 1.3
        s = [(0, t0, t0 + 0.24, x0 + 0.62, y0 - 0.5), (1, t0 + 0.12, t0 + 0.48, x0 + 0.92, y0 - 1.15), (0, t0 + 0.4, t0 + 0.7, x0 + 0.85, y0 - 1.9),
             (1, t0 + 0.62, t0 + 0.92, x0 + 0.62, y0 - 2.6), (0, t0 + 0.84, t0 + 1.14, x0 + 0.42, y0 - 3.3), (1, t0 + 1.06, t0 + 1.36, x0 + 0.1, y0 - 3.95),
             (0, t0 + 1.28, t0 + 1.58, x0 + 0.2, y0 - 4.6)]
        for f, li, la, xx, yy in s:
            a.st(f, li, la, at=(xx, yy), yaw=HO + 0.3)
        for k in [(t0 - 0.06, x0 - 0.03, y0 + 0.02, 0.84), (t0 + 0.24, x0 + 0.42, y0 - 0.32, 0.79), (t0 + 0.48, x0 + 0.86, y0 - 0.9, 0.83), (t0 + 0.7, x0 + 0.86, y0 - 1.62, 0.87),
                  (t0 + 0.92, x0 + 0.7, y0 - 2.32, 0.88), (t0 + 1.14, x0 + 0.52, y0 - 3.02, 0.89), (t0 + 1.36, x0 + 0.3, y0 - 3.7, 0.89), (t0 + 1.58, x0 + 0.25, y0 - 4.35, 0.89), (dur, x0 + 0.2, y0 - 5.6, 0.89)]:
            a.p(*k)
        a.b(t0 - 0.06, HO - 0.05, 0, -0.08, 0.3).b(t0 + 0.24, HO + 0.55, 0.05, 0.1, 0.52, 0.06).b(t0 + 0.5, HO + 0.45, 0, 0.05, 0.42).b(t0 + 0.9, HO + 0.2, 0, 0, 0.32).b(t0 + 1.4, HO + 0.1, 0, 0, 0.28)
        a.lk(0, -1.6, 4.0, 1.4).lk(1.0, 0, XS[1], 1.4).lk(t0 + 0.4, 0.6, 3.0, 1.3).lk(dur, 0.2, 1.575, 2.5)
        a.run(t0 + 1.58, dur)
        # X1 after the lunge: momentum, a late turn and chase
        x.st(1, 1.28, 1.52, at=(0.3, 7.5), yaw=hdx - 0.5, h=0.05)
        x.st(0, 1.62, 1.86, at=(0.05, 6.95), yaw=-1.0).st(1, 1.8, 2.06, at=(0.45, 6.38), yaw=-1.5).st(0, 2.0, 2.28, at=(0.15, 5.78), yaw=-1.6)
        x.st(1, 2.22, 2.5, at=(0.55, 5.18), yaw=-1.6).st(0, 2.44, 2.72, at=(0.25, 4.58), yaw=-1.6)
        x.p(1.75, 0.15, 7.15, 0.82).p(2.0, 0.25, 6.6, 0.86).p(2.3, 0.33, 5.95, 0.9).p(2.6, 0.4, 5.3, 0.9).p(2.9, 0.43, 4.7, 0.9).p(dur + 0.4, 0.45, 2.75, 0.9)
        x.run(2.72, dur)
        x.b(1.65, hdx - 0.4, 0, 0.2, 0.4, -0.05).b(1.95, -1.7 + 2 * PI if hdx > 0 else -1.7, 0, 0, 0.36).b(dur, -1.6 + 2 * PI if hdx > 0 else -1.6, 0, 0, 0.3)
        mk = {"lunge": 1.2, "step1": t0 + 0.24, "beaten": 1.6}
    else:
        # sprint (two strides), then FOUR short braking steps: the hips sit, the weight goes back over the feet
        sp = [(0, 0.0, 0.22, -1.4, 4.3), (1, 0.15, 0.42, -1.05, 4.75), (0, 0.38, 0.66, -0.6, 5.62)]
        for f, li, la, xx, yy in sp:
            x.st(f, li, la, at=(xx, yy), yaw=hdx)
        br = [(1, 0.62, 0.8, -0.18, 6.08), (0, 0.78, 0.94, -0.42, 6.34), (1, 0.92, 1.08, -0.02, 6.48), (0, 1.06, 1.22, -0.34, 6.68)]
        for f, li, la, xx, yy in br:
            x.st(f, li, la, at=(xx, yy), yaw=HX + 0.15 if f == 0 else HX - 0.2, h=0.05)
        x.p(0.15, -1.55, 3.98, 0.88).p(0.42, -1.15, 4.6, 0.9).p(0.66, -0.78, 5.38, 0.9).p(0.82, -0.45, 5.92, 0.84).p(0.96, -0.3, 6.2, 0.8)
        x.p(1.1, -0.22, 6.36, 0.78).p(1.26, -0.18, 6.46, 0.77).p(1.45, -0.17, 6.5, 0.78)
        x.b(0.15, hdx, 0, 0, 0.3).b(0.66, hdx, 0, 0, 0.3).b(0.82, hdx, 0, 0, 0.1).b(0.96, HX + 0.25, 0, 0, 0.08).b(1.1, HX + 0.15, 0, 0, 0.22).b(1.3, HX + 0.08, 0, 0, 0.32)
        for s in (0, 1):
            x.hand(s, 0.8, 0.36, 0.3, -0.25, 0).hand(s, 1.0, 0.2, 0.3, 0.1 if s == 1 else -0.1, 0.6).hand(s, 1.4, 0.36, 0.3, -0.2, 0.3)
        # O1: the same hard step to his left, met: X1 pushes off the left foot and slides (lead right foot)
        t0 = 1.6
        a.st(0, t0, t0 + 0.24, at=(x0 + 0.62, y0 - 0.45), yaw=HO + 0.35).st(1, t0 + 0.12, t0 + 0.48, at=(x0 + 0.95, y0 - 1.0), yaw=HO + 0.45)
        a.st(0, t0 + 0.4, t0 + 0.68, at=(x0 + 1.18, y0 - 1.38), yaw=HO + 0.7)
        a.st(1, t0 + 0.9, t0 + 1.16, at=(x0 + 0.95, y0 - 0.9), yaw=HO + 0.3, h=0.07).st(0, t0 + 1.14, t0 + 1.42, at=(x0 + 1.22, y0 - 0.65), yaw=HO + 0.2, h=0.07)
        a.p(t0 - 0.06, x0 - 0.03, y0 + 0.02, 0.84).p(t0 + 0.24, x0 + 0.4, y0 - 0.28, 0.79).p(t0 + 0.48, x0 + 0.84, y0 - 0.84, 0.8).p(t0 + 0.68, x0 + 1.0, y0 - 1.08, 0.79)
        a.p(t0 + 0.95, x0 + 1.03, y0 - 0.92, 0.82).p(t0 + 1.3, x0 + 1.04, y0 - 0.72, 0.85).p(dur, x0 + 1.02, y0 - 0.62, 0.87)
        a.b(t0 - 0.06, HO - 0.05, 0, -0.08, 0.3).b(t0 + 0.24, HO + 0.55, 0.05, 0.1, 0.5, 0.06).b(t0 + 0.5, HO + 0.5, 0, 0.05, 0.42)
        a.b(t0 + 0.75, HO + 0.35, 0, 0, 0.2).b(t0 + 1.1, HO + 0.15, 0, 0, 0.2).b(dur, HO + 0.05, 0, 0, 0.22)
        a.lk(0, -1.6, 4.0, 1.4).lk(1.0, 0, XS[1], 1.4).lk(t0 + 0.4, 0.9, 4.2, 1.3).lk(dur, 0.9, 6.4, 1.3)
        r = t0 + 0.1
        x.p(r, -0.17, 6.5, 0.77).p(r + 0.2, 0.15, 6.42, 0.76).p(r + 0.4, 0.48, 6.3, 0.77).p(r + 0.62, 0.78, 6.18, 0.78).p(r + 0.9, 0.95, 6.1, 0.79).p(dur, 0.98, 6.08, 0.79)
        x.st(1, r, r + 0.18, at=(0.48, 6.38), yaw=HX - 0.55).st(0, r + 0.16, r + 0.34, at=(0.02, 6.4), yaw=HX - 0.25, h=0.05)
        x.st(1, r + 0.34, r + 0.54, at=(1.08, 6.15), yaw=HX - 0.6).st(0, r + 0.52, r + 0.72, at=(0.62, 6.2), yaw=HX - 0.3, h=0.05)
        x.b(r, HX + 0.08, 0, 0, 0.32).b(r + 0.2, HX - 0.45, -0.2, 0.2, 0.36, -0.05).b(r + 0.6, HX - 0.5, -0.15, 0.25, 0.35).b(dur, HX - 0.3, -0.05, 0.12, 0.32)
        mk = {"brake": 0.62, "plant": 1.22, "set": 1.45, "step1": t0 + 0.24, "react": r, "pushoff": r}
    return play("dm1-t5-chop" if chop else "dm1-t5-lunge",
                "FIX 5 right: sprint, brake with short steps, explode again" if chop else "FIX 5 wrong: the long lunge",
                "Speed to recover, short steps to brake, balance to react" if chop else "Uncontrolled momentum: the attacker goes past the lunge",
                [a, x], dur, marks=mk)


def hook():
    y0 = XS[1] + 0.78
    a = attacker(y0)
    # X1 badly set: high hips, narrow base, LEFT foot well forward (open to O1's left), too close
    x = Actor("X1", "X", 0.05, XS[1], HX - 0.25, 0.9, lean=0.16, width=0.22, toe=0.1)
    x.feet0 = [[-0.18, XS[1] + 0.2, HX + 0.05], [0.22, XS[1] - 0.2, HX - 0.4]]
    dur = 2.6
    dribble(a, [0.2, 0.5, 0.74, 0.98, 1.36, 1.8, 2.24], side=[[0, 0.21], [0.62, 0.21], [0.86, -0.22], [dur, -0.22]])
    # hesitation (0.4-0.62: rise, eyes up), crossover 0.74 under the hips, attack X1's RIGHT side (O1's left, +x)
    a.p(0.4, 0.0, y0, 0.9).p(0.62, -0.05, y0, 0.88)
    a.b(0.4, HO, 0, 0, 0.12).b(0.62, HO - 0.12, 0, -0.1, 0.16).b(0.8, HO, 0, 0.05, 0.3)
    t0 = 0.84
    s = [(0, t0, t0 + 0.22, 0.8, y0 - 0.45), (1, t0 + 0.12, t0 + 0.44, 1.08, y0 - 1.1), (0, t0 + 0.38, t0 + 0.66, 0.98, y0 - 1.85),
         (1, t0 + 0.6, t0 + 0.88, 0.7, y0 - 2.55), (0, t0 + 0.82, t0 + 1.1, 0.5, y0 - 3.25), (1, t0 + 1.04, t0 + 1.32, 0.2, y0 - 3.9), (0, t0 + 1.26, t0 + 1.54, 0.25, y0 - 4.55)]
    for f, li, la, xx, yy in s:
        a.st(f, li, la, at=(xx, yy), yaw=HO + 0.3)
    for k in [(t0 - 0.04, 0.03, y0 + 0.02, 0.83), (t0 + 0.22, 0.56, y0 - 0.32, 0.79), (t0 + 0.44, 1.02, y0 - 0.88, 0.83), (t0 + 0.66, 0.98, y0 - 1.6, 0.87),
              (t0 + 0.88, 0.75, y0 - 2.3, 0.88), (t0 + 1.1, 0.5, y0 - 3.0, 0.89), (t0 + 1.32, 0.26, y0 - 3.65, 0.89), (t0 + 1.54, 0.22, y0 - 4.3, 0.89), (dur + 0.5, 0.17, y0 - 6.6, 0.89)]:
        a.p(*k)
    a.run(t0 + 1.54, dur)
    a.b(t0 - 0.04, HO - 0.05, 0, -0.1, 0.3).b(t0 + 0.22, HO + 0.55, 0.05, 0.1, 0.52, 0.06).b(t0 + 0.5, HO + 0.4, 0, 0.05, 0.42).b(t0 + 1.0, HO + 0.15, 0, 0, 0.3)
    a.lk(0, 0, XS[1], 1.5).lk(0.5, 0, XS[1], 1.7).lk(t0 + 0.3, 0.6, 3.5, 1.3).lk(dur, 0.1, 1.575, 2.6)
    # X1: bites on the hesitation (weight forward), must swing the forward LEFT foot all the way round: a long lunge,
    # weight over the wrong foot, lean and roll = off balance (freeze ~1.22)
    x.p(0.5, 0.04, XS[1] + 0.03, 0.9).p(0.75, 0.02, XS[1] + 0.08, 0.86).p(1.0, 0.18, XS[1] - 0.02, 0.86).p(1.22, 0.36, XS[1] - 0.26, 0.82)
    x.p(1.45, 0.42, XS[1] - 0.6, 0.84).p(1.75, 0.5, XS[1] - 1.05, 0.88).p(dur, 0.6, XS[1] - 2.2, 0.9)
    x.b(0.5, HX - 0.25, 0, 0, 0.16).b(0.75, HX - 0.25, 0, 0, 0.26).b(1.0, HX - 0.9, -0.3, 0.35, 0.42, -0.18).b(1.22, HX - 1.4, -0.25, 0.45, 0.5, -0.28)
    x.b(1.45, HX - 1.9, 0, 0.3, 0.45, -0.15).b(1.8, HX - 2.6, 0, 0.05, 0.36).b(dur, HX - 3.0, 0, 0, 0.3)
    x.st(0, 0.98, 1.26, at=(0.6, XS[1] - 0.2), yaw=HX - 1.6, h=0.12)       # the misplaced LEFT foot swings round: long, late
    x.st(1, 1.3, 1.6, at=(0.35, XS[1] - 0.8), yaw=HX - 2.3).st(0, 1.55, 1.85, at=(0.85, XS[1] - 1.25), yaw=HX - 2.8)
    x.st(1, 1.8, 2.1, at=(0.45, XS[1] - 1.85), yaw=HX - 3.0).st(0, 2.05, 2.35, at=(0.8, XS[1] - 2.4), yaw=HX - 3.0)
    for s_ in (0, 1):
        x.hand(s_, 0.0, 0.15, 0.15, -0.5, 0.7).hand(s_, 0.9, 0.15, 0.15, -0.5, 0.7).hand(s_, 1.2, 0.45, 0.1, -0.15 if s_ else -0.4, 0.8).hand(s_, 1.9, 0.36, 0.3, -0.25, 0)
    look_follow(x, a, 0, dur, 1.0)
    return play("dm1-hook", "HOOK: the misplaced foot - beaten by one change of direction",
                "Too close, too high, wrong foot forward: one crossover and the defender is off balance", [a, x], dur,
                marks={"hesitation": 0.4, "cross": 0.74, "step1": t0 + 0.22, "offBalance": 1.22, "misplacedFoot": "X1 left"})


def closing():
    y0 = XS[1] + 1.1
    a, x = attacker(y0), defender()
    dur = 3.2
    # crossover to the left hand at 0.74, drive left, cut off, retreat, cross back LOW in front (2.45): exposed ball
    dribble(a, [0.22, 0.52, 0.76, 1.08, 1.44, 1.8, 2.18, 2.46, 2.9], side=[[0, 0.21], [0.62, 0.21], [0.86, -0.22], [2.3, -0.22], [2.5, 0.05], [2.62, 0.2], [dur, 0.2]])
    a.p(0.4, -0.02, y0, 0.87)
    t0 = 0.86
    a.st(0, t0, t0 + 0.24, at=(0.62, y0 - 0.42), yaw=HO + 0.35).st(1, t0 + 0.12, t0 + 0.48, at=(0.92, y0 - 0.95), yaw=HO + 0.4)
    a.st(0, t0 + 0.4, t0 + 0.68, at=(1.14, y0 - 1.1), yaw=HO + 0.6)
    a.st(1, t0 + 0.86, t0 + 1.12, at=(0.95, y0 - 0.85), yaw=HO + 0.3, h=0.07).st(0, t0 + 1.1, t0 + 1.38, at=(1.22, y0 - 0.55), yaw=HO + 0.2, h=0.07)
    a.st(1, t0 + 1.5, t0 + 1.8, at=(0.82, y0 - 0.32), yaw=HO + 0.05, h=0.06)
    a.p(t0 - 0.06, -0.03, y0 + 0.02, 0.84).p(t0 + 0.24, 0.4, y0 - 0.28, 0.79).p(t0 + 0.48, 0.86, y0 - 0.82, 0.8).p(t0 + 0.68, 0.98, y0 - 0.8, 0.79)
    a.p(t0 + 0.9, 1.02, y0 - 0.7, 0.82).p(t0 + 1.2, 1.04, y0 - 0.64, 0.85).p(t0 + 1.55, 1.0, y0 - 0.5, 0.84).p(2.45, 0.98, y0 - 0.45, 0.8).p(dur, 0.96, y0 - 0.45, 0.82)
    a.b(t0 - 0.06, HO - 0.05, 0, -0.08, 0.3).b(t0 + 0.24, HO + 0.55, 0.05, 0.1, 0.5, 0.06).b(t0 + 0.5, HO + 0.5, 0, 0.05, 0.42)
    a.b(t0 + 0.7, HO + 0.35, 0, 0, 0.2).b(t0 + 1.0, HO + 0.15, 0, 0, 0.2).b(2.2, HO + 0.05, 0, 0, 0.3).b(2.45, HO, 0, -0.1, 0.4).b(dur, HO, 0, 0, 0.35)
    a.lk(0, 0, XS[1], 1.2).lk(t0 + 0.3, 0.8, 4.0, 1.2).lk(t0 + 0.8, 0.8, XS[1], 1.3).lk(dur, 1.0, XS[1], 1.3)
    r = t0 + 0.1
    x.p(0.4, 0.0, XS[1], 0.79).p(r, 0.0, XS[1], 0.78).p(r + 0.2, 0.3, XS[1] - 0.08, 0.76).p(r + 0.38, 0.6, XS[1] - 0.18, 0.77)
    x.p(r + 0.58, 0.88, XS[1] - 0.32, 0.77).p(r + 0.8, 1.06, XS[1] - 0.42, 0.78).p(r + 1.1, 1.1, XS[1] - 0.44, 0.78).p(2.3, 1.08, XS[1] - 0.38, 0.77)
    x.p(2.5, 1.04, XS[1] - 0.3, 0.75).p(dur, 1.04, XS[1] - 0.28, 0.75)
    x.st(1, r, r + 0.18, at=(0.66, XS[1] - 0.12), yaw=HX - 0.55).st(0, r + 0.16, r + 0.34, at=(0.24, XS[1] - 0.2), yaw=HX - 0.3, h=0.05)
    x.st(1, r + 0.32, r + 0.52, at=(1.24, XS[1] - 0.4), yaw=HX - 0.6).st(0, r + 0.5, r + 0.7, at=(0.82, XS[1] - 0.46), yaw=HX - 0.25, h=0.05)
    x.st(1, r + 0.74, r + 0.94, at=(1.42, XS[1] - 0.48), yaw=HX - 0.35, h=0.05)
    x.st(0, 2.2, 2.42, at=(0.74, XS[1] - 0.28), yaw=HX - 0.1, h=0.04)              # a short step in, eyes on the ball
    x.b(r, HX, 0, 0, 0.32).b(r + 0.2, HX - 0.45, -0.2, 0.2, 0.36, -0.05).b(r + 0.55, HX - 0.5, -0.15, 0.25, 0.36, -0.03)
    x.b(r + 0.95, HX - 0.3, -0.05, 0.12, 0.33).b(2.2, HX - 0.2, 0, 0.05, 0.36).b(2.5, HX - 0.1, 0, 0, 0.44).b(dur, HX - 0.1, 0, 0, 0.45)
    # active hands throughout; at the cross-back the near (left) hand starts DOWN toward the ball - freeze before it
    x.hand(0, 0, 0.42, 0.36, -0.05, 0.9).hand(0, 1.6, 0.42, 0.36, -0.05, 0.9).hand(0, 2.25, 0.3, 0.4, -0.2, 1).hand(0, 2.5, 0.2, 0.5, -0.55, 1).hand(0, dur, 0.2, 0.5, -0.6, 1)
    x.hand(1, 0, 0.32, 0.36, -0.15, 0.8).hand(1, dur, 0.32, 0.36, -0.15, 0.8)
    x.lk(0, 0, y0, 1.0).lk(1.5, 1.0, y0 - 0.9, 0.9).lk(2.3, 1.0, y0 - 0.5, 0.5).lk(dur, 1.0, y0 - 0.45, 0.4)
    return play("dm1-close", "CLOSING: all five fixes together - and the ball is exposed", "Stay in front, then the next question: can you take it?",
                [a, x], dur, marks={"cross": 0.74, "step1": t0 + 0.24, "cutoff": t0 + 0.68, "crossBack": 2.45, "freeze": 2.48})


SCENES = [hook, t1_close, t1_far, contain, t2_reach, lambda: t3(False), lambda: t3(True), lambda: t4(False), lambda: t4(True),
          lambda: t5(False), lambda: t5(True), closing]

if __name__ == "__main__":
    os.makedirs(EP, exist_ok=True)
    rep = {}
    for f in SCENES:
        p = f()
        iss, st = L.qc(p)
        rep[p["id"]] = {"issues": iss, "stats": st, "duration": p["duration"]}
        json.dump(p, open(os.path.join(OUT, p["id"] + ".json"), "w"), indent=1)
        print(f"{p['id']:16s} {p['duration']:.1f}s  issues {len(iss):2d}  {json.dumps(st)}")
        for s in iss[:12]:
            print("     ", s)
    json.dump(rep, open(os.path.join(EP, "plays-qc.json"), "w"), indent=1)
