#!/usr/bin/env python3
"""E2A tactical validator: BASKETBALL IQ "DOUBLE PIN" vs the 2-3 zone (owner brief 2026-12-02).

Checks what the ENGINE draws (template/scripts/dump-play-frames.mts, 120 fps) for one read of the play
(tactical/plays/dpin-<read>.json) against its canonical file (tactical/dpin/e2a_dpin-<read>.json). Deterministic,
exit 1 on any FAIL. Physics / pass-lane / cause checks are the bsdive23 validator's; the structure checks follow the
reference analysis (boomerang, exchange, double pin, skip) and each read's causal order. It writes the truth windows
that gate every graphic in the edit (tactical/episodes/_gen-dpin.py).

  python3 tools/dpin_validate.py --read shooter --canonical template/tactical/dpin/e2a_dpin-shooter.json \
     --play template/tactical/plays/dpin-shooter.json --frames .../dpin-shooter.frames.json --out ... [--md ...]
"""
import argparse, json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import court_geometry as G  # noqa: E402

V_WARN, V_MAX = 6.8, 7.5
A_WARN, A_MAX = 14.0, 20.0
MIN_GAP = 0.5
REACT = 0.15


class Report:
    def __init__(self):
        self.rows, self.fail, self.warn = [], 0, 0

    def add(self, section, name, ok, value, warn=False):
        st = "PASS" if ok and not warn else ("WARN" if ok else "FAIL")
        self.rows.append({"section": section, "check": name, "status": st, "value": value})
        self.fail += st == "FAIL"
        self.warn += st == "WARN"
        print(f"{st}  [{section}] {name} - {value}")


def seg_cross(p1, p2, q1, q2):
    d = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return d(p1, p2, q1) * d(p1, p2, q2) < 0 and d(q1, q2, p1) * d(q1, q2, p2) < 0


def main():
    ap = argparse.ArgumentParser()
    for k in ("--read", "--canonical", "--play", "--frames", "--out"):
        ap.add_argument(k, required=True)
    ap.add_argument("--md")
    a = ap.parse_args()
    rd = a.read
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

    # ------------------------------------------------------------------------------------------- physics
    S = "PHYSICS"
    R.add(S, "10 players tracked for the whole play", len(O) == 5 and len(X) == 5 and all(len(f["P"]) == 10 for f in F), f"{len(F)} frames")
    oob = sorted({i for f in F for i in ids if not G.in_bounds(pos(f, i), 0.2)})
    R.add(S, "everyone in bounds", not oob, ",".join(oob) or "ok")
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
    R.add(S, f"no bodies overlap (>= {MIN_GAP} m)", g[0] >= MIN_GAP, f"min {g[0]:.2f} m ({g[1]})")
    fin = next(e for e in play["ball"] if e["type"] in ("shot", "layup"))
    jump, orphan = 0.0, 0
    for fa, fb in zip(F, F[1:]):
        jump = max(jump, G.dist3(ball(fa), ball(fb)) * fps)
        if not fb["h"] and not fb["fl"] and fb["t"] < fin["t0"]:
            orphan += 1
    R.add(S, "ball 3D speed <= 16 m/s frame to frame (no teleports)", jump <= 16, f"max {jump:.1f} m/s")
    R.add(S, "ball always in a hand or in flight until the finish", orphan == 0, f"{orphan} orphan frames")
    # nobody travels: every hold that moves more than 1.2 m must be a dribble
    trav = []
    for e in [e for e in play["ball"] if e["type"] == "hold" and not e.get("dribble")]:
        fa, fb = at(e["from"] - off + 0.02), at(e["to"] - off - 0.02)
        dmv = G.dist(pos(fa, e["player"]), pos(fb, e["player"]))
        if dmv > 1.3:
            trav.append(f"{e['player']} {dmv:.2f} m")
    R.add(S, "no travelling: a player without a dribble moves <= 1.3 m (gather / two steps)", not trav, ", ".join(trav) or "ok")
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
        key = f"{e['from']}->{e['to']}@{e['t0'] - off:.2f}"
        lanes[key] = {"state": st, "closest": mn[0], "clearance_m": round(mn[1][0], 3), "at_owner_s": round(mn[1][1], 3)}
        R.add("PASS", f"pass {key} ({e.get('style')}) clears every reach envelope", st == "OPEN", f"{st}: closest {mn[0]} {mn[1][0]:.2f} m at {mn[1][1]:+.2f} s")
        R.add("PASS", f"pass {key} never passes through a body", not through, ", ".join(through[:4]) or "ok")
        fa, fb = at(e["t0"] - off), at(e["t1"] - off)
        L = G.dist(pos(fa, e["from"]), ball(fb))
        R.add("PASS", f"pass {key} speed 6-14 m/s", 6 <= L / (e["t1"] - e["t0"]) <= 14, f"{L / (e['t1'] - e['t0']):.1f} m/s over {L:.2f} m")

    # ------------------------------------------------------------------------------------------- formation
    S = "FORMATION"
    f0 = F[0]
    top = sorted(X, key=lambda x: -pos(f0, x)[1])
    R.add(S, "first frame reads 2-3 (X1 / X2 up, X3 / X5 / X4 back, >= 3 m apart in depth)",
          set(top[:2]) == {"X1", "X2"} and min(pos(f0, "X1")[1], pos(f0, "X2")[1]) - max(pos(f0, x)[1] for x in ("X3", "X4", "X5")) >= 3.0,
          " > ".join(f"{x} {pos(f0, x)[1]:.2f}" for x in top))
    setf = [f for f in F if T(f) <= -0.1]
    dset = max((G.dist(pos(f, x), pos(f0, x)), x) for f in setf for x in ids)
    R.add(S, "nobody moves during the set", dset[0] <= 0.05, f"max {dset[0]:.3f} m ({dset[1]})")

    # ------------------------------------------------------------------------------------------- common structure
    S = "STRUCTURE"
    passes = [(e["from"], e["to"], e.get("style")) for e in play["ball"] if e["type"] == "pass"]
    R.add(S, "BOOMERANG: O1 -> O2 -> back to O1, then O1 -> O2 again", passes[:3] == [("O1", "O2", "chest"), ("O2", "O1", "chest"), ("O1", "O2", "chest")], str(passes[:3]))
    R.add(S, "SKIP: O2 throws an overhead pass over the zone to O1", passes[3] == ("O2", "O1", "overhead"), str(passes[3]))
    fpass2, fpass3 = at(M["p2"] - 0.1), at(M["p3c"] + 0.4)
    R.add(S, "the boomerang moves the zone: X1 jumps out to the wing ball and is back toward the top before the second swing",
          G.dist(pos(at(M["p1c"] + 0.4), "X1"), pos(f0, "X1")) >= 1.5 and pos(at(M["p3"]), "X1")[0] > pos(at(M["p1c"] + 0.4), "X1")[0] + 1.0,
          f"X1 out ({pos(at(M['p1c'] + 0.4), 'X1')[0]:.2f}), back ({pos(at(M['p3']), 'X1')[0]:.2f})")
    R.add(S, "after the second swing the right side is thin: X4 sinks to the middle (x <= 2.0) and X2 to the nail (x <= 1.0)",
          pos(fpass3, "X4")[0] <= 2.0 and pos(fpass3, "X2")[0] <= 1.0, f"X4 x {pos(fpass3, 'X4')[0]:.2f}, X2 x {pos(fpass3, 'X2')[0]:.2f}")
    p3 = [pos(f, "O3") for f in F if M["exch"] - 0.1 <= T(f) <= M["pins"]]
    p4 = [pos(f, "O4") for f in F if M["exch"] - 0.1 <= T(f) <= M["pins"] + 0.1]
    crossed = any(seg_cross(p3[i], p3[i + 1], p4[j], p4[j + 1]) for i in range(0, len(p3) - 1, 2) for j in range(0, len(p4) - 1, 2))
    R.add(S, "EXCHANGE: O3 runs DOWN and O4 runs UP, their paths cross", crossed and p3[-1][1] < p3[0][1] - 2 and p4[-1][1] > p4[0][1] + 2,
          f"O3 y {p3[0][1]:.1f}->{p3[-1][1]:.1f}, O4 y {p4[0][1]:.1f}->{p4[-1][1]:.1f}")
    for s in can["screens"]:
        seg = [f for f in F if s["set"] + 0.02 <= T(f) <= s["release"] - 0.02]
        vmax = max(spd(f, s["screener"]) for f in seg)
        R.add("SCREENS", f"{s['screener']} pin on {s['on']} is stationary (legal) {s['set']:.2f}-{s['release']:.2f} s", vmax <= 0.15, f"max {vmax:.3f} m/s")
        hold = [f for f in seg if T(f) <= M["catch"]]
        if hold and not (rd == "over" and s["on"] == "X2"):
            dmin = max(Dd(f, s["screener"], s["on"]) for f in hold)
            R.add("SCREENS", f"{s['screener']} keeps {s['on']} pinned until the catch (<= 1.15 m)", dmin <= 1.15, f"max {dmin:.2f} m")
    fp = at(M["pins"])
    R.add("SCREENS", "DOUBLE PIN geometry: O4 on X2's outside (wing side), O3 on X4's outside, both before the skip",
          pos(fp, "O4")[0] > pos(fp, "X2")[0] and pos(fp, "O3")[0] > pos(fp, "X4")[0] and M["pins"] < M["skip"],
          f"O4 {pos(fp, 'O4')} X2 {pos(fp, 'X2')} / O3 {pos(fp, 'O3')} X4 {pos(fp, 'X4')}")
    fc = at(M["catch"])
    R.add(S, "O1 relocates into the wing O3 vacated (O3 >= 3 m away) and catches outside the arc",
          G.is_three(pos(fc, "O1")) and Dd(fc, "O1", "O3") >= 3.0 and G.dist(pos(f0, "O3"), pos(fc, "O1")) <= 1.5,
          f"O1 ({pos(fc, 'O1')[0]:.2f}, {pos(fc, 'O1')[1]:.2f}), {G.dist_to_hoop(pos(fc, 'O1')):.2f} m from the hoop")
    R.add(S, "O1 does not start relocating before his pass is caught (no early reveal)", first_move("O1", -off + 0.1) >= M["p3c"] - 0.45, f"{first_move('O1', -off + 0.1):+.2f} s")

    # ------------------------------------------------------------------------------------------- reads
    S = "READ"
    TW = {}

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
    TW["shape_23"] = windows(lambda f: min(pos(f, "X1")[1], pos(f, "X2")[1]) - max(pos(f, x)[1] for x in ("X3", "X4", "X5")) >= 2.5)
    TW["x2_pinned"] = windows(lambda f: Dd(f, "X2", "O4") <= 1.15 and spd(f, "O4") <= 0.15)
    TW["x4_pinned"] = windows(lambda f: Dd(f, "X4", "O3") <= 1.15 and spd(f, "O3") <= 0.15)
    TW["o1_open"] = windows(lambda f: near(f, "O1")[0] >= 2.5)
    wing = (5.20, 6.50)
    TW["right_empty"] = windows(lambda f: min(math.hypot(pos(f, x)[0] - wing[0], pos(f, x)[1] - wing[1]) for x in X) >= 3.0)
    TW["x1_out"] = windows(lambda f: pos(f, "X1")[0] <= -2.8)
    tl = {"T0 first pass": M["p1"], "boomerang return": M["p2"], "second swing": M["p3"], "exchange starts": M["exch"], "pins set": M["pins"],
          "skip release": M["skip"], "catch": M["catch"]}
    if rd == "shooter":
        shot = next(e for e in play["ball"] if e["type"] == "shot")
        fs = at(shot["t0"] - off)
        R.add(S, "SHOOTER: both pins hold at the catch (X2 <= 1.15 m from O4, X4 <= 1.15 m from O3)", Dd(fc, "X2", "O4") <= 1.15 and Dd(fc, "X4", "O3") <= 1.15,
              f"X2-O4 {Dd(fc, 'X2', 'O4'):.2f}, X4-O3 {Dd(fc, 'X4', 'O3'):.2f}")
        R.add(S, "SHOOTER: catch-and-shoot three, nearest defender >= 2.5 m at the release", shot.get("three") and near(fs, "O1")[0] >= 2.5 and G.is_three(pos(fs, "O1")),
              f"{near(fs, 'O1')[1]} {near(fs, 'O1')[0]:.2f} m")
        x2_try = first_move("X2", M["skip"])
        R.add(S, "X2 reacts to the catch (>= 0.15 s) and is stopped by the pin", x2_try is not None and x2_try >= M["skip"] + REACT, f"{x2_try:+.2f} s")
        tl.update({"shot release": shot["t0"] - off, "make": shot["t1"] - off})
    elif rd == "over":
        x2_go = first_move("X2", M["exch"])
        R.add(S, "OVER: X2 leaves BEFORE the pin is planted (anticipation) and goes over the top (y > 6.3 on his way)",
              x2_go < M["pins"] and any(pos(f, "X2")[1] > 6.3 and 1.0 < pos(f, "X2")[0] < 3.5 for f in F if x2_go <= T(f) <= M["catch"]), f"X2 leaves {x2_go:+.2f}, pins {M['pins']:+.2f}")
        cl = min(Dd(f, "X2", "O1") for f in F if M["catch"] <= T(f) <= M["pickup"])
        R.add(S, "OVER: X2 flies at the catch: <= 1.8 m from O1 before O1 picks up the dribble", cl <= 1.8, f"min {cl:.2f} m")
        x5_on = next(t for t in onsets("X5") if t > M["catch"])
        R.add(S, "HELP: X5 steps up only after O1 starts the drive (>= 0.15 s)", x5_on >= M["drive"] + REACT - 1e-6, f"drive {M['drive']:+.2f}, X5 {x5_on:+.2f}")
        o4_on = first_move("O4", M["pins"] + 0.2)
        R.add(S, "SCREENER: O4 dives only after X5 commits (>= 0.15 s)", o4_on >= x5_on + REACT - 1e-6, f"X5 {x5_on:+.2f}, O4 {o4_on:+.2f}")
        fr = at(M["rel"])
        R.add(S, "the drive is a real threat: O1 dribbles to <= 5.5 m from the hoop and X5 is in front of him at the pass", G.dist_to_hoop(pos(fr, "O1")) <= 5.5 and Dd(fr, "X5", "O1") <= 1.9,
              f"O1 {G.dist_to_hoop(pos(fr, 'O1')):.2f} m, X5-O1 {Dd(fr, 'X5', 'O1'):.2f} m")
        fc2 = at(M["catch2"])
        R.add(S, "O4 catches open (nearest defender >= 1.0 m) and moving to the rim", near(fc2, "O4")[0] >= 1.0 and spd(fc2, "O4") >= 1.0, f"{near(fc2, 'O4')[1]} {near(fc2, 'O4')[0]:.2f} m, {spd(fc2, 'O4'):.2f} m/s")
        lay = next(e for e in play["ball"] if e["type"] == "layup")
        R.add(S, "finish: layup released <= 1.5 m from the hoop", G.dist_to_hoop(pos(at(lay["t0"] - off), "O4")) <= 1.5, f"{G.dist_to_hoop(pos(at(lay['t0'] - off), 'O4')):.2f} m")
        TW["x2_over"] = windows(lambda f: pos(f, "X2")[1] > 6.3 and pos(f, "X2")[0] > 1.0 and T(f) < M["catch"] + 0.3)
        TW["x5_help"] = windows(lambda f: Dd(f, "X5", "O1") <= 2.0 and T(f) > M["drive"])
        TW["o4_open"] = windows(lambda f: near(f, "O4")[0] >= 1.2 and T(f) > M["dive"])
        tl.update({"X2 goes over": x2_go, "drive": M["drive"], "X5 helps": x5_on, "O4 dives": o4_on, "pass": M["rel"], "catch O4": M["catch2"], "layup": lay["t0"] - off})
    else:
        x4_go = first_move("X4", M["skip"] - 0.3)
        R.add(S, "X4 fights over the top of O3's pin only once the skip is coming (>= skip - 0.1 s)", x4_go >= M["skip"] - 0.1, f"{x4_go:+.2f} s")
        R.add(S, "X4 closes out O1 (<= 1.6 m at catch + 0.5 s)", Dd(at(M["catch"] + 0.5), "X4", "O1") <= 1.6, f"{Dd(at(M['catch'] + 0.5), 'X4', 'O1'):.2f} m")
        x5_on = next(t for t in onsets("X5") if t > M["skip"] - 0.2)
        R.add(S, "X5 slides to cover the block only after X4 leaves (>= 0.15 s)", x5_on >= x4_go + REACT - 1e-6, f"X4 {x4_go:+.2f}, X5 {x5_on:+.2f}")
        fc2 = at(M["catch2"])
        R.add(S, "SEAL: X5 is on O3's back (high side, 0.9-1.6 m) at the catch, O3 lower and closer to the baseline",
              0.9 <= Dd(fc2, "X5", "O3") <= 1.6 and pos(fc2, "X5")[1] > pos(fc2, "O3")[1], f"X5 ({pos(fc2, 'X5')[0]:.2f}, {pos(fc2, 'X5')[1]:.2f}) O3 ({pos(fc2, 'O3')[0]:.2f}, {pos(fc2, 'O3')[1]:.2f})")
        R.add(S, "the seal is legal: O3 stationary while X5 arrives (<= 0.2 m/s)", max(spd(f, "O3") for f in F if M["seal"] + 0.05 <= T(f) <= M["catch2"] - 0.05) <= 0.2, "ok")
        lay = next(e for e in play["ball"] if e["type"] == "layup")
        fl = at(lay["t0"] - off)
        R.add(S, "finish: drop step, layup <= 1.5 m from the hoop, nearest defender >= 0.9 m", G.dist_to_hoop(pos(fl, "O3")) <= 1.5 and near(fl, "O3")[0] >= 0.9,
              f"{G.dist_to_hoop(pos(fl, 'O3')):.2f} m, {near(fl, 'O3')[1]} {near(fl, 'O3')[0]:.2f} m")
        TW["x4_over"] = windows(lambda f: Dd(f, "X4", "O3") > 1.3 and T(f) > M["skip"])
        TW["seal"] = windows(lambda f: Dd(f, "X5", "O3") <= 1.6 and pos(f, "X5")[1] > pos(f, "O3")[1] and T(f) >= M["seal"])
        tl.update({"X4 goes over": x4_go, "X5 slides": x5_on, "seal": M["seal"], "pass": M["rel"], "catch O3": M["catch2"], "layup": lay["t0"] - off})
    audit = {}
    for x in X:
        rows = []
        for t0 in onsets(x):
            prev = [cc for cc in can["defensive_causes"].get(x, []) if cc["t"] <= t0 - REACT + 1e-6]
            cc = max(prev, key=lambda c: c["t"]) if prev else None
            rows.append({"onset": round(t0, 3), "cause": cc["cause"] if cc else None, "reaction": round(t0 - cc["t"], 3) if cc else None})
        audit[x] = rows
        R.add("DEFENSE", f"{x}: every movement onset follows a declared cause by >= {REACT} s", all(r["cause"] for r in rows),
              "; ".join(f"{r['onset']:+.2f}s <- {r['cause'][:40]}" if r["cause"] else f"{r['onset']:+.2f}s <- NO CAUSE" for r in rows) or "no onsets")
    rep = {"read": rd, "passed": sum(r["status"] == "PASS" for r in R.rows), "warnings": R.warn, "failed": R.fail, "verdict": "PASS" if R.fail == 0 else "FAIL",
           "rows": R.rows, "lanes": lanes, "event_timeline_owner_s": {k: (round(v, 3) if v is not None else None) for k, v in tl.items()},
           "truth_windows_owner_s": TW, "defensive_audit": audit}
    json.dump(rep, open(a.out, "w"), indent=1)
    if a.md:
        L = [f"# Tactical validation: Double Pin, read {rd}", "", f"Verdict: **{rep['verdict']}** ({rep['passed']} pass, {R.warn} warn, {R.fail} fail).", "",
             "| Event | owner t (s) |", "|---|---|"] + [f"| {k} | {v:+.2f} |" for k, v in tl.items() if v is not None]
        L += ["", "| Section | Check | Status | Value |", "|---|---|---|---|"] + [f"| {r['section']} | {r['check']} | {r['status']} | {r['value']} |" for r in R.rows]
        open(a.md, "w").write("\n".join(L) + "\n")
    print(f"\nVERDICT {rep['verdict']}: {rep['passed']} pass, {R.warn} warn, {R.fail} fail")
    sys.exit(1 if R.fail else 0)


if __name__ == "__main__":
    main()
