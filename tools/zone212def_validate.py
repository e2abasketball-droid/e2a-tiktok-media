#!/usr/bin/env python3
"""E2A 2-1-2 zone DEFENSE V1: defensive movement + coverage audit (owner brief 2026-11-30 19:23Z).

Reads the canonical file (events, states, calls) + the play + the engine frame dump (scripts/dump-play-frames.mts,
120 fps) and checks the basketball BEFORE any animation work:

  FORMATION   the first frame reads 2-1-2 (two up, one middle, two low) and nobody moves during the set
  X2_HOLD     X2 does not move before O1_PASS_RELEASE (+ reaction): the V1 offence error must never come back
  EVENTS      every defensive movement onset happens >= 0.15 s after a ball event, inside a moving state;
              no hold state drifts more than 0.30 m
  COVERAGE    per ball position (wing, corner, flash, top, left wing, shot, box-out, rebound): who is where, from the
              rotation rules of the spec docstring
  CALLS       every BALL / CUTTER / HELP / SHOT call is backed by the action it names at that moment
  KINEMATICS  speeds / accelerations / player spacing (no interpenetration), ball continuity (no teleport)

usage: python3 tools/zone212def_validate.py --canonical C --play P --frames F --out J --md M
"""
import argparse, json, math, sys

RIM = (0.0, 1.575)
d2 = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])


class R:
    def __init__(self):
        self.rows = []

    def add(self, sec, name, ok, val, warn=False):
        self.rows.append({"section": sec, "check": name, "status": "PASS" if ok else ("WARN" if warn else "FAIL"), "value": val})


def main():
    ap = argparse.ArgumentParser()
    for k in ("canonical", "play", "frames", "out", "md"):
        ap.add_argument("--" + k, required=True)
    a = ap.parse_args()
    can, play, fr = json.load(open(a.canonical)), json.load(open(a.play)), json.load(open(a.frames))
    F, fps = fr["frames"], fr["fps"]
    ev, mk = can["events"], can["marks"]
    r = R()
    X = ["X1", "X2", "X3", "X4", "X5"]
    O = ["O1", "O2", "O3", "O4", "O5"]

    def at(t):
        return F[max(0, min(len(F) - 1, int(round(t * fps))))]

    def pos(pid, t):
        p = at(t)["P"][pid]
        return (p[0], p[1])

    def spd(pid, t):
        p = at(t)["P"][pid]
        return math.hypot(p[2], p[3])

    # ---------------------------------------------------------------- FORMATION
    f0 = F[0]["P"]
    p = {k: (f0[k][0], f0[k][1]) for k in X}
    two_up = min(p["X1"][1], p["X2"][1]) > p["X3"][1] + 1.0
    one_mid = abs(p["X3"][0]) < 0.6 and p["X3"][1] > max(p["X4"][1], p["X5"][1]) + 1.8
    two_low = max(p["X4"][1], p["X5"][1]) < 3.0 and p["X4"][0] > 1.2 and p["X5"][0] < -1.2
    sides = p["X1"][0] > 1.0 and p["X2"][0] < -1.0
    r.add("FORMATION", "frame 0 reads 2-1-2 (two up / one middle / two low, X1 left, X2 right)", two_up and one_mid and two_low and sides,
          {k: [round(v, 2) for v in p[k]] for k in X})
    p1 = ev["O1_PASS_RELEASE"]
    for k in X:
        mx = max(d2(pos(k, i / fps), p[k]) for i in range(int(p1 * fps)))
        r.add("FORMATION", f"{k} holds his spot during the set (0-{p1} s)", mx <= 0.05, f"max drift {mx:.3f} m")
    r.add("FORMATION", "O1 has the ball during the set", all(F[i]["h"] == "O1" for i in range(int(p1 * fps))), "holder O1")

    # ---------------------------------------------------------------- X2 HOLD
    first = None
    for i in range(len(F)):
        if d2(pos("X2", i / fps), p["X2"]) > 0.03:
            first = i / fps
            break
    r.add("X2_HOLD", "X2 does not move before O1_PASS_RELEASE + 0.15 s", first is not None and first >= p1 + 0.15 - 1e-6,
          f"first displacement {first:.3f} s, O1_PASS_RELEASE {p1} s")

    # ---------------------------------------------------------------- EVENTS (movement onsets vs ball events)
    ball_ev = sorted(v for k, v in ev.items() if not k.startswith("O3_") and not k.startswith("O5_"))
    all_ev = sorted(ev.values())
    states = can["states"]
    hold = set(can["state_system"]["hold_states"])
    for k in X:
        moving, onsets = False, []
        for i in range(len(F)):
            s = spd(k, i / fps)
            if not moving and s > 0.3:
                moving = True
                onsets.append(i / fps)
            elif moving and s < 0.08:
                moving = False
        bad = []
        for t in onsets:
            prior = [e for e in all_ev if e <= t - 0.15 + 1e-6]
            st = [x for x in states[k] if x["from"] - 0.25 <= t < x["to"]]
            in_move = any(x["state"] not in hold for x in st)
            if not prior or not in_move:
                bad.append(round(t, 2))
        r.add("EVENTS", f"{k}: every movement onset follows an event (>= 0.15 s) inside a moving state", not bad,
              f"{len(onsets)} onsets {[round(t, 2) for t in onsets]}; bad {bad}")
        drift = []
        for x in states[k]:
            if x["state"] in hold:
                a0 = pos(k, x["from"] + 0.05)
                mxd = max((d2(pos(k, (x["from"] + 0.05) + j / fps), a0) for j in range(int(max(0, x["to"] - x["from"] - 0.1) * fps))), default=0)
                if mxd > can["state_system"]["hold_max_m"]:
                    drift.append((x["state"], x["from"], round(mxd, 2)))
        r.add("EVENTS", f"{k}: no hold state drifts more than {can['state_system']['hold_max_m']} m", not drift, drift or "ok")

    # ---------------------------------------------------------------- COVERAGE
    def cov(tag, t, checks):
        for name, ok, val in checks:
            r.add("COVERAGE", f"[{tag} {t:.2f} s] {name}", ok, val)

    t = mk["wing"]
    cov("BALL WING", t, [
        ("X2 contains the ball (<= 1.4 m from O2)", d2(pos("X2", t), pos("O2", t)) <= 1.4, round(d2(pos("X2", t), pos("O2", t)), 2)),
        ("X1 drops to the middle lane / high post (<= 0.9 m from the nail)", d2(pos("X1", t), (0, 5.9)) <= 0.9, round(d2(pos("X1", t), (0, 5.9)), 2)),
        ("X3 shades to the ball side (x < -0.8)", pos("X3", t)[0] < -0.8, round(pos("X3", t)[0], 2)),
        ("X5 ready for the corner (ball-side low, x < -2.4)", pos("X5", t)[0] < -2.4, round(pos("X5", t)[0], 2)),
        ("X4 protects the rim (<= 1.1 m)", d2(pos("X4", t), RIM) <= 1.1, round(d2(pos("X4", t), RIM), 2)),
        ("nobody else within 2.5 m of O2 (one contains, four cover)", all(d2(pos(k, t), pos("O2", t)) > 2.5 for k in X if k != "X2"),
         {k: round(d2(pos(k, t), pos("O2", t)), 2) for k in X if k != "X2"})])
    t = mk["corner"]
    o4, x5 = pos("O4", t), pos("X5", t)
    cov("BALL CORNER", t, [
        ("X5 closes out on O4 (<= 1.3 m)", d2(x5, o4) <= 1.3, round(d2(x5, o4), 2)),
        ("X5 protects the baseline (not above O4 by > 0.6 m: no straight line drive past the baseline side)", x5[1] - o4[1] <= 0.6, round(x5[1] - o4[1], 2)),
        ("X3 in front of the ball-side low post (<= 1.0 m from the right block)", d2(pos("X3", t), (-2.6, 1.6)) <= 1.0, round(d2(pos("X3", t), (-2.6, 1.6)), 2)),
        ("X4 stays at the rim (<= 1.2 m)", d2(pos("X4", t), RIM) <= 1.2, round(d2(pos("X4", t), RIM), 2)),
        ("X2 at the elbow / return lane (<= 1.0 m from the right elbow)", d2(pos("X2", t), (-2.45, 5.8)) <= 1.0, round(d2(pos("X2", t), (-2.45, 5.8)), 2)),
        ("X1 covers the high post (<= 0.8 m from the free-throw line middle)", d2(pos("X1", t), (0, 5.8)) <= 0.8, round(d2(pos("X1", t), (0, 5.8)), 2)),
        ("X3 is not a second trapper (> 2.5 m from O4)", d2(pos("X3", t), o4) > 2.5, round(d2(pos("X3", t), o4), 2))])
    # the cutter: X3 is between the ball and O5 when O5 arrives on the block
    t = mk.get("block", 8.1)  # V2 marks the moment (its timeline carries real-time holds)
    b, o5, x3 = pos("O4", t), pos("O5", t), pos("X3", t)
    seg = (o5[0] - b[0], o5[1] - b[1])
    u = ((x3[0] - b[0]) * seg[0] + (x3[1] - b[1]) * seg[1]) / (seg[0] ** 2 + seg[1] ** 2)
    off = abs((x3[0] - b[0]) * seg[1] - (x3[1] - b[1]) * seg[0]) / math.hypot(*seg)
    cov("CUTTER ON THE BLOCK", t, [("X3 fronts O5: between the ball and O5 (0.5 < u < 1), <= 0.9 m off the passing line", 0.5 < u < 1 and off <= 0.9, {"u": round(u, 2), "off": round(off, 2)}),
                                   ("no pass to O5 is thrown", not any(e["type"] == "pass" and e["to"] == "O5" for e in play["ball"]), "none")])
    t = mk["flash"]
    b, o3, x3 = pos("O2", t), pos("O3", t), pos("X3", t)
    seg = (o3[0] - b[0], o3[1] - b[1])
    u = ((x3[0] - b[0]) * seg[0] + (x3[1] - b[1]) * seg[1]) / (seg[0] ** 2 + seg[1] ** 2)
    off = abs((x3[0] - b[0]) * seg[1] - (x3[1] - b[1]) * seg[0]) / math.hypot(*seg)
    cov("HIGH-POST FLASH", t, [
        ("O3 is at the high post (<= 0.9 m from the free-throw line middle)", d2(o3, (0, 5.8)) <= 0.9, round(d2(o3, (0, 5.8)), 2)),
        ("X3 denies: on the ball side of O3 (0.6 < u < 1), <= 0.6 m off the lane", 0.6 < u < 1 and off <= 0.6, {"u": round(u, 2), "off": round(off, 2)}),
        ("X3 is in a denial posture (trap arms or V2 deny stance in the lane)", any(x["type"] in ("trap", "deny") and x["from"] <= t <= x["to"] for x in play["actions"]["X3"]), "deny/trap"),
        ("no pass to O3 at the high post; no fake steal (ball stays with O2)", at(t)["h"] == "O2" and at(t + 0.6)["h"] == "O2", at(t)["h"])])
    t = mk["top"]
    cov("BALL TOP", t, [
        ("X2 steps out to O1 (<= 1.7 m)", d2(pos("X2", t), pos("O1", t)) <= 1.7, round(d2(pos("X2", t), pos("O1", t)), 2)),
        ("X1 recovered to his side (x > 1.2)", pos("X1", t)[0] > 1.2, round(pos("X1", t)[0], 2)),
        ("X3 back at the high post (<= 0.7 m)", d2(pos("X3", t), (0, 5.4)) <= 0.7, round(d2(pos("X3", t), (0, 5.4)), 2)),
        ("X4 / X5 back on the blocks", d2(pos("X4", t), (1.95, 2.45)) < 0.6 and d2(pos("X5", t), (-1.95, 2.45)) < 0.6, "ok")])
    sh = ev["O3_SHOT_RELEASE"]
    cl = [round(spd("X1", sh - k * 0.1), 2) for k in (6, 5, 4, 3, 2, 1, 0)]
    cov("LEFT WING CLOSEOUT", sh, [
        ("X1 arrives (<= 1.3 m from O3 at the release)", d2(pos("X1", sh), pos("O3", sh)) <= 1.3, round(d2(pos("X1", sh), pos("O3", sh)), 2)),
        ("controlled: a real closeout (peak > 2.5 m/s in the last 1.6 s) that has stopped (< 0.6 m/s) at the release", cl[-1] < 0.6 and max(spd("X1", sh - k / 20) for k in range(32)) > 2.5, cl),
        ("X1 never runs past O3 (always between O3 and the rim)", all(d2(pos("X1", sh - k / 20), RIM) < d2(pos("O3", sh - k / 20), RIM) for k in range(20)), "ok"),
        ("X5 is the rim helper (<= 1.1 m)", d2(pos("X5", sh), RIM) <= 1.1, round(d2(pos("X5", sh), RIM), 2)),
        ("O3 shoots from behind the arc", d2(pos("O3", sh), RIM) > 6.75, round(d2(pos("O3", sh), RIM), 2))])
    t = mk["box"]
    pairs = [("X5", "O5"), ("X2", "O2"), ("X3", "O1"), ("X1", "O3")]
    for x, o in pairs:
        dx, do = d2(pos(x, t), RIM), d2(pos(o, t), RIM)
        dist = d2(pos(x, t), pos(o, t))
        cov("BOX-OUT", t, [(f"{x} boxes out {o}: contact distance 0.55-0.95 m, {x} closer to the rim", 0.55 <= dist <= 0.95 and dx < do,
                             {"dist": round(dist, 2), "x_rim": round(dx, 2), "o_rim": round(do, 2)})])
    t = ev["X4_REBOUND_SECURED"]
    bz = at(t)["B"]
    cov("REBOUND", t, [
        ("X4 (the free defender in his area) secures it", at(t + 0.05)["h"] == "X4", at(t + 0.05)["h"]),
        ("the ball is caught above the shoulders (z >= 1.5 m) close to X4 (<= 0.75 m)", bz[2] >= 1.5 and d2(bz, pos("X4", t)) <= 0.75,
         {"z": round(bz[2], 2), "dist": round(d2(bz, pos("X4", t)), 2)}),
        ("no offensive player closer to the ball than X4 at the catch", all(d2(bz, pos(o, t)) > d2(bz, pos("X4", t)) for o in O), "ok"),
        ("the ball never touched the floor before the catch", min(F[i]["B"][2] for i in range(int(ev["O3_MISS"] * fps), int(t * fps))) > 1.0,
         round(min(F[i]["B"][2] for i in range(int(ev["O3_MISS"] * fps), int(t * fps))), 2))])

    # ---------------------------------------------------------------- CALLS
    for c in can["calls"]:
        t, w = c["t"], c["word"]
        if w == "BALL!":
            ok = d2(pos(c["who"], t + 0.3), pos(at(t)["h"] or "O2", t)) <= 1.6
        elif w == "CUTTER!":
            ok = spd("O5", t) > 2.5 and d2(pos("O5", t), pos(c["who"], t)) <= 2.2
        elif w == "HELP!":
            ok = d2(pos(c["who"], t + 0.3), RIM) <= 1.2
        else:
            ok = abs(t - sh) <= 0.1
        r.add("CALLS", f"{w} by {c['who']} at {t} s is real: {c['why']}", ok, "ok" if ok else "not backed")

    # ---------------------------------------------------------------- KINEMATICS
    for k in X + O:
        vmax, amax, at_a = 0, 0, 0
        prev = None
        for i in range(0, len(F) - 6, 6):           # 20 Hz differences (smooths the 120 fps sampling)
            s = spd(k, i / fps)
            vmax = max(vmax, s)
            if prev is not None:
                acc = abs(s - prev) * 20
                if acc > amax:
                    amax, at_a = acc, i / fps
            prev = s
        lim = 7.0 if k[0] == "O" else 5.6
        r.add("KINEMATICS", f"{k}: max speed <= {lim} m/s, max |accel| <= 9.5 m/s^2", vmax <= lim and amax <= 9.5,
              f"v {vmax:.2f} m/s, a {amax:.2f} m/s^2 @ {at_a:.2f} s")
    worst = (9, None, None)
    for i in range(0, len(F), 2):
        P = F[i]["P"]
        ids = list(P)
        for x in range(len(ids)):
            for y in range(x + 1, len(ids)):
                dd = math.hypot(P[ids[x]][0] - P[ids[y]][0], P[ids[x]][1] - P[ids[y]][1])
                if dd < worst[0]:
                    worst = (dd, f"{ids[x]}-{ids[y]}", i / fps)
    r.add("KINEMATICS", "no two bodies closer than 0.55 m (no interpenetration)", worst[0] >= 0.55, f"min {worst[0]:.2f} m {worst[1]} @ {worst[2]:.2f} s")
    jump = max((math.dist(F[i]["B"], F[i - 1]["B"]), i / fps) for i in range(1, len(F)))
    r.add("KINEMATICS", "ball continuity: no frame-to-frame jump > 0.2 m at 120 fps (24 m/s)", jump[0] <= 0.2, f"max {jump[0]:.3f} m @ {jump[1]:.3f} s")

    fails = [x for x in r.rows if x["status"] == "FAIL"]
    json.dump({"pass": not fails, "rows": r.rows}, open(a.out, "w"), indent=1)
    with open(a.md, "w") as fh:
        n = {s: sum(1 for x in r.rows if x["status"] == s) for s in ("PASS", "WARN", "FAIL")}
        fh.write(f"# 2-1-2 zone DEFENSE ({play.get('id', '?')}): defensive movement + coverage audit\n\nPASS {n['PASS']} · WARN {n['WARN']} · FAIL {n['FAIL']}\n\n")
        sec = None
        for x in r.rows:
            if x["section"] != sec:
                sec = x["section"]
                fh.write(f"\n## {sec}\n\n| | check | value |\n|---|---|---|\n")
            fh.write(f"| {x['status']} | {x['check']} | `{json.dumps(x['value'])[:160]}` |\n")
    for x in r.rows:
        print(x["status"], x["section"], x["check"], "->", x["value"])
    print("RESULT", "PASS" if not fails else f"FAIL ({len(fails)})")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
