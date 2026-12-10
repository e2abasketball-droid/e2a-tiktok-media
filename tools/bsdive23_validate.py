#!/usr/bin/env python3
"""E2A tactical validator: "DESTROY THE 2-3 ZONE: BASELINE BACKSCREEN DIVE" (owner brief 2026-12-01 20:07Z).

Checks what the ENGINE draws (template/scripts/dump-play-frames.mts, 120 fps) for tactical/plays/bsdive23.json against
the canonical file template/tactical/bsdive23/e2a_bsdive23.json. Deterministic; exit 1 on any FAIL. Derived from the
2-1-2 / 2-3 V6 validators (same physics, reach-envelope and cause checks) plus the brief's CAUSAL ORDER gates (Part 73),
DEFENSIVE ANTICIPATION gates (Part 74) and HARD FAILURE conditions (Part 89), and it writes the truth windows that
gate every graphic in the edit (tactical/episodes/_gen-bsdive23.py).

  python3 tools/bsdive23_validate.py --canonical template/tactical/bsdive23/e2a_bsdive23.json \
     --play template/tactical/plays/bsdive23.json --frames template/tactical/episodes/bsdive23/bsdive23.frames.json \
     --out template/tactical/episodes/bsdive23/validation/bsdive23-validation.json --md .../bsdive23-validation.md
"""
import argparse, json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import court_geometry as G  # noqa: E402

V_WARN, V_MAX = 6.8, 7.5
A_WARN, A_MAX = 14.0, 20.0
MIN_GAP = 0.5
REACT = 0.15
SPACE = (0.95, 2.35)   # the front-of-rim pocket X5 leaves (where O5 finishes)


class Report:
    def __init__(self):
        self.rows, self.fail, self.warn = [], 0, 0

    def add(self, section, name, ok, value, warn=False):
        st = "PASS" if ok and not warn else ("WARN" if ok else "FAIL")
        self.rows.append({"section": section, "check": name, "status": st, "value": value})
        self.fail += st == "FAIL"
        self.warn += st == "WARN"
        print(f"{st}  [{section}] {name} - {value}")


def main():
    ap = argparse.ArgumentParser()
    for k in ("--canonical", "--play", "--frames", "--out"):
        ap.add_argument(k, required=True)
    ap.add_argument("--md")
    a = ap.parse_args()
    can, play, dump = (json.load(open(p)) for p in (a.canonical, a.play, a.frames))
    off = can["coordinates"]["engine_offset_s"]
    M = can["timeline_owner_s"]
    fps, H, F = dump["fps"], dump["heights"], dump["frames"]
    ids = [p["id"] for p in can["players"]]
    O = [i for i in ids if i[0] == "O"]
    X = [i for i in ids if i[0] == "X"]
    R = Report()
    pos = lambda f, i: (-f["P"][i][0], f["P"][i][1])
    vel = lambda f, i: (-f["P"][i][2], f["P"][i][3])
    spd = lambda f, i: math.hypot(*vel(f, i))
    fdir = lambda f, i: G.engine_heading_to_owner_dir(f["P"][i][4])
    ball = lambda f: (-f["B"][0], f["B"][1], f["B"][2])
    T = lambda f: f["t"] - off
    at = lambda t: F[min(len(F) - 1, max(0, round((t + off) * fps)))]
    Dd = lambda f, i, j: G.dist(pos(f, i), pos(f, j))
    near = lambda f, i, pool=None: min((Dd(f, i, x), x) for x in (pool or X))

    def onsets(pid, t_from=-99.0):
        out, still = [], 0
        for f in F:
            s_ = spd(f, pid)
            if s_ < 0.3:
                still += 1
                continue
            if s_ >= 0.6 and still >= round(0.1 * fps) and T(f) >= t_from:
                out.append(T(f))
            if s_ >= 0.6:
                still = 0
        return out

    first_move = lambda pid, t_from, thr=0.6: next((T(f) for f in F if T(f) >= t_from and spd(f, pid) > thr), None)

    # ---------------------------------------------------------------- generic physics (GATE 3)
    S = "PHYSICS"
    R.add(S, "10 players (5 O, 5 X) tracked for the whole play", len(O) == 5 and len(X) == 5 and all(len(f["P"]) == 10 for f in F), f"{len(F)} frames, {F[-1]['t']:.2f} s")
    oob = sorted({i for f in F for i in ids if not G.in_bounds(pos(f, i), 0.2)})
    R.add(S, "everyone in bounds (centre >= 0.2 m inside the lines)", not oob, ",".join(oob) or "ok")
    dt, W = 1.0 / fps, max(1, round(0.05 * fps))
    vw, aw = [], []
    for i in ids:
        P = [pos(f, i) for f in F]
        Vs = [((P[n + W][0] - P[n - W][0]) / (2 * W * dt), (P[n + W][1] - P[n - W][1]) / (2 * W * dt)) for n in range(W, len(P) - W)]
        vw.append(max((math.hypot(*v), i, F[n + W]["t"] - off) for n, v in enumerate(Vs)))
        aw.append(max((math.hypot(Vs[n + W][0] - Vs[n - W][0], Vs[n + W][1] - Vs[n - W][1]) / (2 * W * dt), i, F[n + 2 * W]["t"] - off) for n in range(W, len(Vs) - W)))
    v, a_ = max(vw), max(aw)
    R.add(S, f"top speed <= {V_MAX} m/s", v[0] <= V_MAX, f"max {v[0]:.2f} m/s ({v[1]} at {v[2]:+.2f} s)", warn=v[0] > V_WARN)
    R.add(S, f"acceleration <= {A_MAX} m/s^2", a_[0] <= A_MAX, f"max {a_[0]:.1f} m/s^2 ({a_[1]} at {a_[2]:+.2f} s)", warn=a_[0] > A_WARN)
    g = (99.0, "")
    for f in F[::2]:
        for x in range(len(ids)):
            for y in range(x + 1, len(ids)):
                d = Dd(f, ids[x], ids[y])
                if d < g[0]:
                    g = (d, f"{ids[x]}-{ids[y]} at {T(f):+.2f} s")
    R.add(S, f"no bodies overlap (>= {MIN_GAP} m centre to centre)", g[0] >= MIN_GAP, f"min {g[0]:.2f} m ({g[1]})")
    fin = next(e for e in play["ball"] if e["type"] in ("shot", "layup"))
    jump, orphan = 0.0, 0
    for fa, fb in zip(F, F[1:]):
        jump = max(jump, G.dist3(ball(fa), ball(fb)) * fps)
        if not fb["h"] and not fb["fl"] and fb["t"] < fin["t0"]:
            orphan += 1
    R.add(S, "ball 3D speed <= 16 m/s frame to frame (no teleports)", jump <= 16, f"max {jump:.1f} m/s")
    R.add(S, "ball always in a hand or in flight until the finish", orphan == 0, f"{orphan} orphan frames")
    lanes = {}
    for e in [e for e in play["ball"] if e["type"] == "pass"]:
        fr = [f for f in F if e["t0"] + 0.02 <= f["t"] <= e["t1"] - 0.02]
        worst, through = {}, []
        for f in fr:
            bb = ball(f)
            for x in X:
                c = G.reach_clearance(bb, pos(f, x), fdir(f, x), H[x], G.lunge_after(f["t"] - e["t0"]))
                if x not in worst or c < worst[x][0]:
                    worst[x] = (c, T(f), bb[2])
            for i in ids:
                if i not in (e["from"], e["to"]) and G.dist(bb, pos(f, i)) < G.BODY_R + G.BALL_R and bb[2] < H[i]:
                    through.append(f"{i}@{T(f):+.2f}")
        mn = min(worst.items(), key=lambda kv: kv[1][0])
        st = G.lane_state(mn[1][0])
        lanes[f"{e['from']}->{e['to']}"] = {"state": st, "closest": mn[0], "clearance_m": round(mn[1][0], 3), "at_owner_s": round(mn[1][1], 3)}
        R.add("PASS", f"pass {e['from']}->{e['to']} ({e.get('style')}) clears every reach envelope (OPEN)", st == "OPEN", f"{st}: closest {mn[0]} {mn[1][0]:.2f} m at {mn[1][1]:+.2f} s")
        R.add("PASS", f"pass {e['from']}->{e['to']} never passes through a body", not through, ", ".join(through[:4]) or "ok")
        fa, fb = at(e["t0"] - off), at(e["t1"] - off)
        L = G.dist(pos(fa, e["from"]), ball(fb))
        R.add("PASS", f"pass {e['from']}->{e['to']} speed 6-14 m/s", 6 <= L / (e["t1"] - e["t0"]) <= 14, f"{L / (e['t1'] - e['t0']):.1f} m/s over {L:.2f} m")

    # ---------------------------------------------------------------- formation (Part 10 / 12)
    S = "FORMATION"
    f0 = F[0]
    top = sorted(X, key=lambda x: -pos(f0, x)[1])
    R.add(S, "first frame reads 2-3: X1 / X2 highest (two up), X3 / X4 / X5 the back line (three back)",
          set(top[:2]) == {"X1", "X2"} and min(pos(f0, "X1")[1], pos(f0, "X2")[1]) - max(pos(f0, x)[1] for x in ("X3", "X4", "X5")) >= 3.0,
          " > ".join(f"{x} {pos(f0, x)[1]:.2f}" for x in top))
    back = sorted(("X3", "X5", "X4"), key=lambda x: pos(f0, x)[0])
    R.add(S, "back line ordered X3 (left) - X5 (middle, in front of the rim) - X4 (right), within 0.5 m in depth",
          back == ["X3", "X5", "X4"] and abs(pos(f0, "X5")[0]) <= 0.4 and max(pos(f0, x)[1] for x in back) - min(pos(f0, x)[1] for x in back) <= 0.5,
          ", ".join(f"{x} ({pos(f0, x)[0]:.2f}, {pos(f0, x)[1]:.2f})" for x in back))
    setf = [f for f in F if T(f) <= -0.1]
    dset = max((G.dist(pos(f, x), pos(f0, x)), x) for f in setf for x in X)
    R.add(S, "nobody moves during the set (defenders <= 0.05 m before O1 starts)", dset[0] <= 0.05, f"max {dset[0]:.3f} m ({dset[1]})")
    R.add(S, "O1 has the ball on the right wing during the set", all(f["h"] == "O1" for f in setf if T(f) > -off + 0.05) and pos(f0, "O1")[0] > 3.5, f"O1 ({pos(f0, 'O1')[0]:.2f}, {pos(f0, 'O1')[1]:.2f})")

    # ---------------------------------------------------------------- reference structure / offensive actions
    S = "OFFENSE"
    ftop = at(M["o1top"])
    R.add(S, "O1 dribbles from the right wing to the top (|x| <= 0.8, outside the arc)", abs(pos(ftop, "O1")[0]) <= 0.8 and G.is_three(pos(ftop, "O1")), f"({pos(ftop, 'O1')[0]:.2f}, {pos(ftop, 'O1')[1]:.2f})")
    fo3 = at(M["gap"])
    R.add(S, "O3 sinks to the deep left wing and stays wide (outside the arc, >= 4 m from O1, never in O1's lane)",
          G.is_three(pos(fo3, "O3")) and pos(fo3, "O3")[0] < -4.5 and min(Dd(f, "O3", "O1") for f in F) >= 4.0, f"({pos(fo3, 'O3')[0]:.2f}, {pos(fo3, 'O3')[1]:.2f}), min to O1 {min(Dd(f, 'O3', 'O1') for f in F):.2f} m")
    loop = [pos(f, "O4") for f in F if M["o4go"] <= T(f) <= M["screen"]]
    R.add(S, "O4 loops along the free-throw line UNDER the top defenders (crosses x = 0 at y 4.6-6.2)",
          any(abs(p[0]) < 0.2 and 4.6 <= p[1] <= 6.2 for p in loop), "crosses at y " + ", ".join(f"{p[1]:.2f}" for p in loop if abs(p[0]) < 0.2)[:30])
    R.add(S, "O2 runs the BASELINE (under the rim, y < 1.2 at x = 0) to the ball side", any(abs(p[0]) < 0.2 and p[1] < 1.2 for p in [pos(f, "O2") for f in F]), "ok")
    sc = {s["screener"]: s for s in can["screens"]}
    for s in can["screens"]:
        seg = [f for f in F if s["set"] + 0.02 <= T(f) <= s["release"] - 0.02]
        vmax = max(spd(f, s["screener"]) for f in seg)
        dmin = min(Dd(f, s["screener"], s["on"]) for f in seg)
        R.add("SCREENS", f"{s['screener']} screen on {s['on']} is stationary (legal) from {s['set']:.2f} to {s['release']:.2f} s", vmax <= 0.15, f"max speed {vmax:.3f} m/s")
        R.add("SCREENS", f"{s['screener']} screens the RIGHT defender ({s['on']} is his nearest defender, <= 1.1 m, while set)",
              all(near(f, s["screener"])[1] == s["on"] for f in seg[:: 12]) and dmin <= 1.1, f"min {dmin:.2f} m")
    fsc = at(M["screen"])
    R.add("SCREENS", "O4 is set on X2's lower / outside shoulder (between X2 and the gap O1 attacks)",
          pos(fsc, "O4")[1] < pos(fsc, "X2")[1] and pos(fsc, "O4")[0] > pos(fsc, "X2")[0], f"O4 ({pos(fsc, 'O4')[0]:.2f}, {pos(fsc, 'O4')[1]:.2f}) / X2 ({pos(fsc, 'X2')[0]:.2f}, {pos(fsc, 'X2')[1]:.2f})")
    fpn = at(M["pin"])
    R.add("SCREENS", "O2 is set on X4's lane side, between X4 and the rim (backscreen)",
          pos(fpn, "O2")[0] < pos(fpn, "X4")[0] and G.dist_to_hoop(pos(fpn, "O2")) < G.dist_to_hoop(pos(fpn, "X4")), f"O2 ({pos(fpn, 'O2')[0]:.2f}, {pos(fpn, 'O2')[1]:.2f}) / X4 ({pos(fpn, 'X4')[0]:.2f}, {pos(fpn, 'X4')[1]:.2f})")
    fg = at(M["pickup"])
    o1 = pos(fg, "O1")
    R.add(S, "O1 reaches a threatening spot in the gap: <= 5.5 m from the hoop, between X2 (above) and X4 (below)",
          G.dist_to_hoop(o1) <= 5.5 and pos(fg, "X4")[1] < o1[1] < pos(fg, "X2")[1], f"{G.dist_to_hoop(o1):.2f} m from the hoop at ({o1[0]:.2f}, {o1[1]:.2f})")
    R.add(S, "O1 arrives under control (<= 0.6 m/s at the pickup, balanced jump stop)", spd(fg, "O1") <= 0.6, f"{spd(fg, 'O1'):.2f} m/s")
    R.add(S, "O1 turns the corner OUTSIDE O4 (never closer than 0.7 m to his screener)", min(Dd(f, "O1", "O4") for f in F if M["corner"] <= T(f) <= M["pickup"]) >= 0.7,
          f"min {min(Dd(f, 'O1', 'O4') for f in F if M['corner'] <= T(f) <= M['pickup']):.2f} m")

    # ---------------------------------------------------------------- CAUSAL ORDER (Part 73) and anticipation (Part 74)
    S = "CAUSAL"
    gap_t = next(T(f) for f in F if T(f) > M["o1right"] and pos(f, "O1")[1] <= 6.2 and pos(f, "O1")[0] > 2.45)
    x2_try = first_move("X2", M["o1right"] + 0.9)
    x5_on = [t for t in onsets("X5") if t > M["o4go"]]
    x5_commit = next(t for t in x5_on if t >= M["gap"] - 0.3)
    o5_on = first_move("O5", -off + 0.1)
    rel = M["rel"]
    tl = {"T3 screen set (O4 stationary)": M["screen"], "X2 first reaction to the corner": x2_try, "T6 backscreen set (O2 stationary)": M["pin"],
          "T4 O1 in the gap (y <= 6.2, outside the lane)": gap_t, "T5 X5 commits": x5_commit, "T7 O5 starts the dive": o5_on, "T8 pass release": rel,
          "T9 catch": M["catch"], "T10 layup release": M["lay"], "T11 make": M["make"]}
    R.add(S, "O4's screen is established BEFORE X2 reacts to it", M["screen"] + 0.05 <= x2_try, f"screen {M['screen']:+.2f}, X2 {x2_try:+.2f} s")
    R.add(S, "O2's backscreen is established BEFORE X5 commits (the back line is occupied first)", M["pin"] <= x5_commit, f"pin {M['pin']:+.2f}, X5 {x5_commit:+.2f} s")
    R.add(S, "O1 is a genuine threat in the gap BEFORE X5 commits (>= 0.15 s reaction)", gap_t + REACT <= x5_commit + 1e-6, f"gap {gap_t:+.2f}, X5 {x5_commit:+.2f} s")
    R.add(S, "X5 does NOT leave the rim early (<= 0.45 m from the paint middle until O1 is in the gap)",
          max(G.dist(pos(f, "X5"), pos(at(M["k0"]), "X5")) for f in F if T(f) <= gap_t) <= 0.45, f"max {max(G.dist(pos(f, 'X5'), pos(at(M['k0']), 'X5')) for f in F if T(f) <= gap_t):.2f} m")
    R.add(S, "O5 does NOT dive early: no movement before X5 commits, start >= 0.15 s after X5's first step", o5_on is not None and o5_on >= x5_commit + REACT - 1e-6,
          f"X5 {x5_commit:+.2f}, O5 {o5_on:+.2f} s")
    fr_ = at(rel)
    R.add(S, "X5 is committed when the pass leaves (>= 1.2 m up from his spot, y >= 3.8)", G.dist(pos(fr_, "X5"), pos(at(M["k0"]), "X5")) >= 1.2 and pos(fr_, "X5")[1] >= 3.8,
          f"X5 ({pos(fr_, 'X5')[0]:.2f}, {pos(fr_, 'X5')[1]:.2f})")
    fc = at(M["catch"])
    R.add(S, "the pass arrives while the window is open: O5 open at the catch (nearest defender >= 1.3 m) and still moving (>= 1.5 m/s)",
          near(fc, "O5")[0] >= 1.3 and spd(fc, "O5") >= 1.5, f"{near(fc, 'O5')[1]} {near(fc, 'O5')[0]:.2f} m, {spd(fc, 'O5'):.2f} m/s")
    R.add(S, "O5 catches in FRONT of the rim (y >= 1.7, <= 2.2 m from the hoop; never under / behind the board)",
          pos(fc, "O5")[1] >= 1.7 and G.dist_to_hoop(pos(fc, "O5")) <= 2.2, f"({pos(fc, 'O5')[0]:.2f}, {pos(fc, 'O5')[1]:.2f}), {G.dist_to_hoop(pos(fc, 'O5')):.2f} m")
    R.add(S, "O5 receives BEHIND X5 (closer to the rim than X5 by >= 1.5 m)", G.dist_to_hoop(pos(fc, "X5")) - G.dist_to_hoop(pos(fc, "O5")) >= 1.5,
          f"O5 {G.dist_to_hoop(pos(fc, 'O5')):.2f} / X5 {G.dist_to_hoop(pos(fc, 'X5')):.2f} m")
    lay = next(e for e in play["ball"] if e["type"] == "layup")
    fl = at(lay["t0"] - off)
    R.add(S, "finish: layup released <= 1.5 m from the hoop, right hand off the glass, no dunk", G.dist_to_hoop(pos(fl, "O5")) <= 1.5 and lay.get("glass") is not None,
          f"{G.dist_to_hoop(pos(fl, 'O5')):.2f} m")
    R.add(S, "the finish beats the recovery (nearest defender >= 1.0 m at the release)", near(fl, "O5")[0] >= 1.0, f"{near(fl, 'O5')[1]} {near(fl, 'O5')[0]:.2f} m")
    R.add(S, "X2 is held by the pin while O1 attacks (<= 1.0 m from O4 and >= 1.8 m from O1 at the pickup)", Dd(fg, "X2", "O4") <= 1.0 and Dd(fg, "X2", "O1") >= 1.8,
          f"X2-O4 {Dd(fg, 'X2', 'O4'):.2f} m, X2-O1 {Dd(fg, 'X2', 'O1'):.2f} m")
    R.add(S, "X4 is occupied by the backscreen (<= 1.0 m from O2 at X5's commitment)", Dd(at(x5_commit), "X4", "O2") <= 1.0, f"{Dd(at(x5_commit), 'X4', 'O2'):.2f} m")
    moved = {x: sum(G.dist(pos(fa, x), pos(fb, x)) for fa, fb in zip(F[::6], F[6::6]) if T(fa) >= rel) for x in X}
    R.add(S, "defenders do NOT freeze for the score: X2, X3, X4 and X5 all move >= 0.5 m after the pass", all(moved[x] >= 0.5 for x in ("X2", "X3", "X4", "X5")),
          ", ".join(f"{x} {m:.2f}" for x, m in moved.items()))
    # every defender onset follows a declared cause
    audit = {}
    for x in X:
        rows = []
        for t0 in onsets(x):
            prev = [cc for cc in can["defensive_causes"].get(x, []) if cc["t"] <= t0 - REACT + 1e-6]
            cc = max(prev, key=lambda c: c["t"]) if prev else None
            rows.append({"onset": round(t0, 3), "cause": cc["cause"] if cc else None, "reaction": round(t0 - cc["t"], 3) if cc else None})
        audit[x] = rows
        R.add("DEFENSE", f"{x}: every movement onset follows a declared basketball cause by >= {REACT} s", all(r["cause"] for r in rows),
              "; ".join(f"{r['onset']:+.2f}s <- {r['cause'][:44]}" if r["cause"] else f"{r['onset']:+.2f}s <- NO CAUSE" for r in rows) or "no onsets")

    def windows(pred):
        out, cur = [], None
        for f in F:
            ok = pred(f)
            if ok and cur is None:
                cur = T(f)
            if not ok and cur is not None:
                out.append([round(cur, 3), round(T(f), 3)])
                cur = None
        if cur is not None:
            out.append([round(cur, 3), round(T(F[-1]), 3)])
        return out
    x5_0 = pos(F[0], "X5")
    TW = {"shape_23": windows(lambda f: min(pos(f, "X1")[1], pos(f, "X2")[1]) - max(pos(f, x)[1] for x in ("X3", "X4", "X5")) >= 3.0),
          "x5_home": windows(lambda f: G.dist(pos(f, "X5"), x5_0) <= 0.45),
          "x5_up": windows(lambda f: pos(f, "X5")[1] >= 3.5),
          "space_open": windows(lambda f: min(G.dist(pos(f, x), SPACE) for x in X) >= 1.4),
          "x2_pinned": windows(lambda f: Dd(f, "X2", "O4") <= 1.0 and spd(f, "O4") <= 0.15),
          "x4_screened": windows(lambda f: Dd(f, "X4", "O2") <= 1.05 and spd(f, "O2") <= 0.15),
          "o1_gap": windows(lambda f: pos(f, "O1")[1] <= 6.2 and pos(f, "O1")[0] > 2.45 and T(f) > M["o1right"]),
          "o5_open": windows(lambda f: near(f, "O5")[0] >= 1.3 and G.dist_to_hoop(pos(f, "O5")) < G.dist_to_hoop(pos(f, "X5")))}
    R.add("GRAPHICS", "the SPACE behind X5 is closed while X5 is home and opens only after he commits", all(w[0] >= x5_commit for w in TW["space_open"] if w[0] > -off + 0.1) and TW["space_open"],
          f"space windows {TW['space_open'][:3]}, X5 commits {x5_commit:+.2f}")
    rep = {"passed": sum(r["status"] == "PASS" for r in R.rows), "warnings": R.warn, "failed": R.fail, "verdict": "PASS" if R.fail == 0 else "FAIL",
           "rows": R.rows, "lanes": lanes, "event_timeline_owner_s": {k: (round(v, 3) if v is not None else None) for k, v in tl.items()},
           "truth_windows_owner_s": TW, "defensive_audit": audit, "space_point": SPACE,
           "limits": {"speed_max": V_MAX, "accel_max": A_MAX, "min_gap": MIN_GAP, "reaction_min_s": REACT}}
    json.dump(rep, open(a.out, "w"), indent=1)
    if a.md:
        L = ["# Tactical validation: Destroy the 2-3 zone (baseline backscreen dive)", "", f"Verdict: **{rep['verdict']}** ({rep['passed']} pass, {R.warn} warn, {R.fail} fail).", "",
             "## Event timeline (owner seconds, measured on the engine dump)", "", "| Event | t (s) |", "|---|---|"]
        L += [f"| {k} | {v:+.2f} |" if v is not None else f"| {k} | - |" for k, v in tl.items()]
        L += ["", "| Section | Check | Status | Value |", "|---|---|---|---|"] + [f"| {r['section']} | {r['check']} | {r['status']} | {r['value']} |" for r in R.rows]
        open(a.md, "w").write("\n".join(L) + "\n")
    print(f"\nVERDICT {rep['verdict']}: {rep['passed']} pass, {R.warn} warn, {R.fail} fail")
    sys.exit(1 if R.fail else 0)


if __name__ == "__main__":
    main()
