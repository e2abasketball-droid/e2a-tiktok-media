#!/usr/bin/env python3
"""E2A tactical validator: "HORNS: THE DEFENSIVE READ" (owner brief 2026-12-01 21:41Z). Two branches, one action.

Checks what the ENGINE draws (template/scripts/dump-play-frames.mts, 120 fps) for tactical/plays/hornsdr-roll.json
(read A: the low man STAYS -> pocket pass to the roller) and hornsdr-corner.json (read B: the low man TAGS the roll ->
skip to the corner) against the canonical file template/tactical/hornsdr/e2a_hornsdr.json. Deterministic; exit 1 on any
FAIL. Same physics / reach-envelope / cause audit as the 2-3 and 2-1-2 validators, plus HORNS alignment, screen
legality, the branch-replay contract (identical frames before the decision) and the brief's QC list (sec. 19). It writes
the TRUTH WINDOWS that gate every graphic of the edit (Decision Lens labels, open corner, roll window...).

  python3 tools/hornsdr_validate.py --canonical template/tactical/hornsdr/e2a_hornsdr.json \
     --dir template/tactical/episodes/hornsdr --out .../validation/hornsdr-validation.json --md .../hornsdr-validation.md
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


def main():
    ap = argparse.ArgumentParser()
    for k in ("--canonical", "--dir", "--out"):
        ap.add_argument(k, required=True)
    ap.add_argument("--md")
    a = ap.parse_args()
    can = json.load(open(a.canonical))
    T_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(a.canonical))))
    off = can["coordinates"]["engine_offset_s"]
    M, BR, DEC = can["timeline_owner_s"], can["branches_owner_s"], can["decision_owner_s"]
    R = Report()
    data = {}
    for br in ("roll", "corner"):
        play = json.load(open(os.path.join(T_ROOT, "tactical", "plays", f"hornsdr-{br}.json")))
        dump = json.load(open(os.path.join(a.dir, f"hornsdr-{br}.frames.json")))
        data[br] = (play, dump)
    ids = [p["id"] for p in can["players"]]
    O = [i for i in ids if i[0] == "O"]
    X = [i for i in ids if i[0] == "X"]
    out = {"branches": {}}

    for br, (play, dump) in data.items():
        fps, H, F = dump["fps"], dump["heights"], dump["frames"]
        b = BR[br]
        pos = lambda f, i: (-f["P"][i][0], f["P"][i][1])
        vel = lambda f, i: (-f["P"][i][2], f["P"][i][3])
        spd = lambda f, i: math.hypot(*vel(f, i))
        fdir = lambda f, i: G.engine_heading_to_owner_dir(f["P"][i][4])
        ball = lambda f: (-f["B"][0], f["B"][1], f["B"][2])
        T = lambda f: f["t"] - off
        at = lambda t: F[min(len(F) - 1, max(0, round((t + off) * fps)))]
        Dd = lambda f, i, j: G.dist(pos(f, i), pos(f, j))
        near = lambda f, i, pool=None: min((Dd(f, i, x), x) for x in (pool or X))
        tag = f"{br.upper()}"

        def onsets(pid):
            res, still = [], 0
            for f in F:
                s_ = spd(f, pid)
                if s_ < 0.3:
                    still += 1
                    continue
                if s_ >= 0.6 and still >= round(0.1 * fps):
                    res.append(T(f))
                if s_ >= 0.6:
                    still = 0
            return res

        # ------------------------------------------------------------ physics
        S = f"{tag} PHYSICS"
        R.add(S, "10 players tracked for the whole play", len(O) == 5 and len(X) == 5 and all(len(f["P"]) == 10 for f in F), f"{len(F)} frames, {F[-1]['t']:.2f} s")
        oob = sorted({i for f in F for i in ids if not G.in_bounds(pos(f, i), 0.15)})
        R.add(S, "everyone in bounds (centre >= 0.15 m inside the lines)", not oob, ",".join(oob) or "ok")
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
            lanes[f"{e['from']}->{e['to']}"] = {"state": st, "closest": mn[0], "clearance_m": round(mn[1][0], 3), "at_owner_s": round(mn[1][1], 3), "ball_z": round(mn[1][2], 2)}
            R.add(f"{tag} PASS", f"pass {e['from']}->{e['to']} ({e.get('style')}) clears every reach envelope (OPEN)", st == "OPEN", f"{st}: closest {mn[0]} {mn[1][0]:.2f} m at {mn[1][1]:+.2f} s (ball z {mn[1][2]:.2f})")
            R.add(f"{tag} PASS", f"pass {e['from']}->{e['to']} never passes through a body", not through, ", ".join(through[:4]) or "ok")
            fa, fb = at(e["t0"] - off), at(e["t1"] - off)
            L = G.dist(pos(fa, e["from"]), ball(fb))
            R.add(f"{tag} PASS", f"pass {e['from']}->{e['to']} speed 6-14 m/s", 6 <= L / (e["t1"] - e["t0"]) <= 14, f"{L / (e['t1'] - e['t0']):.1f} m/s over {L:.2f} m")

        # ------------------------------------------------------------ HORNS alignment (sec. 5)
        S = f"{tag} HORNS"
        f0 = F[0]
        p0 = {i: pos(f0, i) for i in ids}
        R.add(S, "O1 central slot above the arc (|x| <= 1.0, outside 6.75 m)", abs(p0["O1"][0]) <= 1.0 and G.is_three(p0["O1"]), f"O1 {p0['O1']}")
        R.add(S, "O4 LEFT elbow, O5 RIGHT elbow (|x| 2.0-2.9, y 5.4-6.2)", -2.9 <= p0["O4"][0] <= -2.0 and 2.0 <= p0["O5"][0] <= 2.9 and all(5.4 <= p0[k][1] <= 6.2 for k in ("O4", "O5")),
              f"O4 {p0['O4']}, O5 {p0['O5']}")
        R.add(S, "O2 weak-side LEFT corner three, O3 strong-side RIGHT corner three", p0["O2"][0] < -G.CORNER_X and p0["O3"][0] > G.CORNER_X and max(p0["O2"][1], p0["O3"][1]) < 2.0,
              f"O2 {p0['O2']}, O3 {p0['O3']}")
        man = {"X1": "O1", "X2": "O2", "X3": "O3", "X4": "O4", "X5": "O5"}
        R.add(S, "every defender starts between his man and the rim (closer to the hoop than his man)",
              all(G.dist_to_hoop(p0[x]) < G.dist_to_hoop(p0[o]) for x, o in man.items()), ", ".join(f"{x} {G.dist_to_hoop(p0[x]):.1f}<{G.dist_to_hoop(p0[o]):.1f}" for x, o in man.items()))
        R.add(S, "X2 = the LOW MAN: sagged off O2 (1.5-3.5 m) toward the lane on the split line", 1.5 <= G.dist(p0["X2"], p0["O2"]) <= 3.5 and p0["X2"][0] > p0["O2"][0] + 1.0,
              f"X2-O2 {G.dist(p0['X2'], p0['O2']):.2f} m")
        setf = [f for f in F if T(f) <= -0.05]
        dset = max((G.dist(pos(f, x), p0[x]), x) for f in setf for x in ids)
        R.add(S, "nobody moves during the set (<= 0.05 m before the action)", dset[0] <= 0.05, f"max {dset[0]:.3f} m ({dset[1]})")

        # ------------------------------------------------------------ screen and the shared action
        S = f"{tag} SCREEN"
        seg = [f for f in F if M["screen"] + 0.02 <= T(f) <= M["roll"] - 0.02]
        vmax = max(spd(f, "O5") for f in seg)
        dmin = min(Dd(f, "O5", "X1") for f in seg)
        R.add(S, "O5's screen is stationary (legal) from set to roll", vmax <= 0.15, f"max speed {vmax:.3f} m/s ({M['screen']:.2f}-{M['roll']:.2f} s)")
        R.add(S, "O5 screens X1 (X1 within 1.2 m and the nearest defender except X5, O5's own man who shows)", all(near(f, "O5", [x for x in X if x != "X5"])[1] == "X1" for f in seg[::12]) and dmin <= 1.2, f"min {dmin:.2f} m")
        fs = at(M["screen"])
        R.add(S, "screen on X1's RIGHT hip (O5 right of X1, within 0.4 m in depth)", pos(fs, "O5")[0] > pos(fs, "X1")[0] and abs(pos(fs, "O5")[1] - pos(fs, "X1")[1]) <= 0.4,
              f"O5 {pos(fs, 'O5')[0]:.2f},{pos(fs, 'O5')[1]:.2f} / X1 {pos(fs, 'X1')[0]:.2f},{pos(fs, 'X1')[1]:.2f}")
        use = [f for f in F if M["use"] <= T(f) <= M["o1stop"]]
        o1x = [pos(f, "O1") for f in use]
        R.add(S, "O1 attacks over the screen to the RIGHT (from x < 0 to x > 3, passing above the screener)", o1x[0][0] < 0 < o1x[-1][0] - 3 and
              all(p[1] > can["spots"]["screen"][1] for p, f in zip(o1x, use) if abs(p[0] - can["spots"]["screen"][0]) < 0.6),
              f"O1 {o1x[0][0]:.2f} -> {o1x[-1][0]:.2f}")
        R.add(S, "O1 never closer than 0.7 m to his screener (uses the screen, no collision)", min(Dd(f, "O1", "O5") for f in use) >= 0.7, f"min {min(Dd(f, 'O1', 'O5') for f in use):.2f} m")
        trail = [f for f in F if M["use"] + 1.05 <= T(f) <= M["o1stop"]]
        R.add(S, "X1 goes OVER the top and TRAILS (behind O1: farther from the rim, 0.8-2.6 m away)",
              all(G.dist_to_hoop(pos(f, "X1")) > G.dist_to_hoop(pos(f, "O1")) and 0.8 <= Dd(f, "X1", "O1") <= 2.6 for f in trail[::6]),
              f"X1-O1 {min(Dd(f, 'X1', 'O1') for f in trail):.2f}-{max(Dd(f, 'X1', 'O1') for f in trail):.2f} m")
        fh = at(M["use"] + 0.5)
        R.add(S, "X5 shows high to contain O1 (>= 6.0 m from the rim, in O1's path) when O1 turns the corner",
              G.dist_to_hoop(pos(fh, "X5")) >= 6.0 and pos(fh, "X5")[0] > pos(fh, "O5")[0], f"X5 {G.dist_to_hoop(pos(fh, 'X5')):.2f} m from the rim")
        fr_ = at(M["roll"] + 0.8)
        R.add(S, "O5 rolls (moves toward the rim, X5 still higher than him)", G.dist_to_hoop(pos(fr_, "O5")) < G.dist_to_hoop(pos(fs, "O5")) - 0.6 and pos(fr_, "X5")[1] > pos(fr_, "O5")[1],
              f"O5 {G.dist_to_hoop(pos(fr_, 'O5')):.2f} m, X5 y {pos(fr_, 'X5')[1]:.2f} > O5 y {pos(fr_, 'O5')[1]:.2f}")
        fd = at(DEC + 0.6)
        R.add(S, "O4 lifts to the left wing behind the arc and takes X4 with him (X4 <= 1.4 m from O4, >= 4 m from the roll)",
              G.is_three(pos(fd, "O4")) and pos(fd, "O4")[0] < -3.5 and Dd(fd, "X4", "O4") <= 1.4 and Dd(fd, "X4", "O5") >= 4.0,
              f"O4 ({pos(fd, 'O4')[0]:.2f},{pos(fd, 'O4')[1]:.2f}), X4-O4 {Dd(fd, 'X4', 'O4'):.2f}, X4-O5 {Dd(fd, 'X4', 'O5'):.2f}")
        R.add(S, "X3 stays attached to the strong-side corner (<= 1.8 m from O3 until the finish)", all(Dd(f, "X3", "O3") <= 1.8 for f in F if T(f) <= fin["t0"] - off),
              f"max {max(Dd(f, 'X3', 'O3') for f in F if T(f) <= fin['t0'] - off):.2f} m")
        R.add(S, "O2 and O3 keep the corners (spacing) until the decision is made", all(G.dist(pos(f, k), p0[k]) <= 0.3 for f in F if T(f) <= DEC + 0.8 for k in ("O2", "O3")), "ok")

        # ------------------------------------------------------------ the decision
        S = f"{tag} DECISION"
        x2_on = [t for t in onsets("X2") if t > M["roll"] - 0.3]
        x2_go = x2_on[0] if x2_on else None
        R.add(S, "X2 reacts to the ROLL (first move >= 0.15 s after the roll starts, not before)", x2_go is not None and x2_go >= M["roll"] + REACT - 1e-6,
              f"roll {M['roll']:+.2f}, X2 {x2_go if x2_go is None else round(x2_go, 2)} s")
        rel, fin_t = b["rel"], fin["t0"] - off
        frl = at(rel)
        if br == "roll":
            stay = [f for f in F if DEC + 1.1 <= T(f) <= b["catch"]]
            R.add(S, "READ A: X2 STAYS home (<= 2.0 m from O2 from 1.1 s after the decision to the catch)", all(Dd(f, "X2", "O2") <= 2.0 for f in stay),
                  f"max X2-O2 {max(Dd(f, 'X2', 'O2') for f in stay):.2f} m")
            R.add(S, "READ A: nobody tags the roll (nearest defender to O5 >= 1.3 m at release and catch)", near(frl, "O5")[0] >= 1.3 and near(at(b["catch"]), "O5")[0] >= 1.3,
                  f"rel {near(frl, 'O5')[1]} {near(frl, 'O5')[0]:.2f} m, catch {near(at(b['catch']), 'O5')[1]} {near(at(b['catch']), 'O5')[0]:.2f} m")
            fc = at(b["catch"])
            R.add(S, "READ A: O5 catches IN MOTION (>= 1.5 m/s), below the free-throw line, closer to the rim than X5", spd(fc, "O5") >= 1.5 and pos(fc, "O5")[1] < 5.0 and
                  G.dist_to_hoop(pos(fc, "O5")) < G.dist_to_hoop(pos(fc, "X5")), f"{spd(fc, 'O5'):.2f} m/s at ({pos(fc, 'O5')[0]:.2f},{pos(fc, 'O5')[1]:.2f})")
            fl = at(fin_t)
            R.add(S, "READ A: layup released <= 1.5 m from the hoop, nearest defender >= 1.0 m (real window, not automatic)",
                  G.dist_to_hoop(pos(fl, "O5")) <= 1.5 and near(fl, "O5")[0] >= 1.0, f"{G.dist_to_hoop(pos(fl, 'O5')):.2f} m, {near(fl, 'O5')[1]} {near(fl, 'O5')[0]:.2f} m")
        else:
            R.add(S, "READ B: X2 has LEFT the corner before the pass (>= 4.0 m from O2 at release)", Dd(frl, "X2", "O2") >= 4.0, f"X2-O2 {Dd(frl, 'X2', 'O2'):.2f} m")
            R.add(S, "READ B: X2 is TAGGING the roll at the release (<= 2.2 m from O5, between O5 and the rim side)",
                  Dd(frl, "X2", "O5") <= 2.2 and G.dist_to_hoop(pos(frl, "X2")) <= G.dist_to_hoop(pos(frl, "O5")) + 0.6, f"X2-O5 {Dd(frl, 'X2', 'O5'):.2f} m")
            R.add(S, "READ B: O1 releases only after X2 has visibly committed (>= 0.6 s after his first step)", x2_go is not None and rel >= x2_go + 0.6,
                  f"X2 {x2_go:+.2f}, release {rel:+.2f}")
            fc = at(b["catch"])
            R.add(S, "READ B: O2 catches behind the corner three line (|x| > 6.6, y < 3.0)", abs(pos(fc, "O2")[0]) > G.CORNER_X + 0.1 and pos(fc, "O2")[1] < 3.0,
                  f"O2 ({pos(fc, 'O2')[0]:.2f},{pos(fc, 'O2')[1]:.2f})")
            fl = at(fin_t)
            R.add(S, "READ B: catch-and-shoot before the closeout lands (nearest defender >= 1.2 m at release, X2 still running)",
                  near(fl, "O2")[0] >= 1.2 and spd(fl, "X2") >= 1.5, f"{near(fl, 'O2')[1]} {near(fl, 'O2')[0]:.2f} m, X2 {spd(fl, 'X2'):.2f} m/s")
            R.add(S, "READ B: shot is a real catch-and-shoot (release >= 0.55 s after the catch)", b["shot"] - b["catch"] >= 0.55, f"{b['shot'] - b['catch']:.2f} s")
            R.add(S, "READ B: X2 closes out (moves >= 3 m toward O2 after the pass)", G.dist(pos(at(b["make"]), "X2"), pos(frl, "X2")) >= 3.0, f"{G.dist(pos(at(b['make']), 'X2'), pos(frl, 'X2')):.2f} m")
        moved = {x: sum(G.dist(pos(fa, x), pos(fb, x)) for fa, fb in zip(F[::6], F[6::6]) if T(fa) >= rel) for x in X}
        R.add(S, "defenders do not freeze for the finish (X2, X5 move >= 0.5 m after the pass)", all(moved[x] >= 0.5 for x in ("X2", "X5")), ", ".join(f"{x} {m:.2f}" for x, m in moved.items()))
        audit = {}
        for x in X:
            rows = []
            for t0 in onsets(x):
                prev = [cc for cc in can["defensive_causes"].get(x, []) if cc["t"] <= t0 - REACT + 1e-6]
                cc = max(prev, key=lambda c: c["t"]) if prev else None
                rows.append({"onset": round(t0, 3), "cause": cc["cause"] if cc else None})
            audit[x] = rows
            R.add(f"{tag} DEFENSE", f"{x}: every movement onset follows a declared basketball cause by >= {REACT} s", all(r["cause"] for r in rows),
                  "; ".join(f"{r['onset']:+.2f}s <- {(r['cause'] or 'NO CAUSE')[:40]}" for r in rows) or "no onsets")

        def windows(pred):
            res, cur = [], None
            for f in F:
                ok = pred(f)
                if ok and cur is None:
                    cur = T(f)
                if not ok and cur is not None:
                    res.append([round(cur, 3), round(T(f), 3)])
                    cur = None
            if cur is not None:
                res.append([round(cur, 3), round(T(F[-1]), 3)])
            return res
        x2_0 = p0["X2"]
        TW = {"horns_set": windows(lambda f: T(f) <= 0.0),
              "screen_set": windows(lambda f: M["screen"] <= T(f) <= M["roll"] and spd(f, "O5") <= 0.15),
              "x1_trails": windows(lambda f: M["use"] + 0.4 <= T(f) <= M["o1stop"] and G.dist_to_hoop(pos(f, "X1")) > G.dist_to_hoop(pos(f, "O1")) + 0.3),
              "x5_high": windows(lambda f: G.dist_to_hoop(pos(f, "X5")) >= 5.8),
              "o5_rolling": windows(lambda f: T(f) >= M["roll"] and spd(f, "O5") >= 1.0),
              "x2_home": windows(lambda f: G.dist(pos(f, "X2"), x2_0) <= 0.35 or Dd(f, "X2", "O2") <= 2.0),
              "x2_stays": windows(lambda f: T(f) >= DEC and Dd(f, "X2", "O2") <= 2.0),
              "x2_left_corner": windows(lambda f: Dd(f, "X2", "O2") >= 3.4),
              "x2_tag": windows(lambda f: Dd(f, "X2", "O5") <= 2.4 and Dd(f, "X2", "O2") >= 4.0),
              "corner_open": windows(lambda f: near(f, "O2")[0] >= 4.0),
              "roll_window": windows(lambda f: T(f) >= M["roll"] and near(f, "O5")[0] >= 1.3 and G.dist_to_hoop(pos(f, "O5")) < G.dist_to_hoop(pos(f, "X5")) and pos(f, "O5")[1] < 6.2)}
        if br == "corner":
            first_open = TW["corner_open"][0][0] if TW["corner_open"] else None
            left = TW["x2_left_corner"][0][0] if TW["x2_left_corner"] else None
            R.add(f"{tag} GRAPHICS", "the corner is measured OPEN only AFTER X2 has left it (no premature reveal)", first_open is not None and left is not None and first_open >= left,
                  f"X2 left {left}, corner open {first_open}")
        else:
            R.add(f"{tag} GRAPHICS", "the corner is never open in read A (X2 stays)", not [w for w in TW["corner_open"] if w[0] < b["make"]], str(TW["corner_open"][:2]))
        out["branches"][br] = {"lanes": lanes, "truth_windows_owner_s": TW, "defensive_audit": audit, "x2_first_move": x2_go}

    # ------------------------------------------------------------ BRANCH REPLAY contract
    S = "BRANCH REPLAY"
    Fa, Fb = data["roll"][1]["frames"], data["corner"][1]["frames"]
    worst = (0.0, "")
    for fa, fb in zip(Fa, Fb):
        if fa["t"] - off >= DEC:
            break
        for i in ids:
            d = math.dist(fa["P"][i][:2], fb["P"][i][:2])
            if d > worst[0]:
                worst = (d, f"{i} at {fa['t'] - off:+.2f}")
        worst = max(worst, (math.dist(fa["B"], fb["B"]), f"ball at {fa['t'] - off:+.2f}"))
    R.add(S, "both reads are the SAME play until the decision (every player and the ball within 1 mm)", worst[0] <= 0.001, f"max diff {worst[0] * 1000:.2f} mm ({worst[1]})")
    div = next((fa["t"] - off for fa, fb in zip(Fa, Fb) if math.dist(fa["P"]["X2"][:2], fb["P"]["X2"][:2]) > 0.25), None)
    R.add(S, "the first visible difference is the LOW MAN's choice (X2 diverges first, after the decision)",
          div is not None and div >= DEC and all(math.dist(fa["P"][i][:2], fb["P"][i][:2]) <= 0.25 for fa, fb in zip(Fa, Fb) if fa["t"] - off <= div for i in ids if i != "X2"),
          f"X2 differs > 0.25 m from {div if div is None else round(div, 2)} s")
    out["divergence_owner_s"] = div
    rep = {"passed": sum(r["status"] == "PASS" for r in R.rows), "warnings": R.warn, "failed": R.fail, "verdict": "PASS" if R.fail == 0 else "FAIL",
           "rows": R.rows, **out, "decision_owner_s": DEC, "limits": {"speed_max": V_MAX, "accel_max": A_MAX, "min_gap": MIN_GAP, "reaction_min_s": REACT}}
    json.dump(rep, open(a.out, "w"), indent=1)
    if a.md:
        L = ["# Tactical validation: HORNS, the defensive read (two branches)", "", f"Verdict: **{rep['verdict']}** ({rep['passed']} pass, {R.warn} warn, {R.fail} fail).", "",
             "| Section | Check | Status | Value |", "|---|---|---|---|"] + [f"| {r['section']} | {r['check']} | {r['status']} | {r['value']} |" for r in R.rows]
        open(a.md, "w").write("\n".join(L) + "\n")
    print(f"\nVERDICT {rep['verdict']}: {rep['passed']} pass, {R.warn} warn, {R.fail} fail")
    sys.exit(1 if R.fail else 0)


if __name__ == "__main__":
    main()
