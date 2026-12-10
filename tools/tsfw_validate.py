#!/usr/bin/env python3
"""E2A tactical validator: "TWO SCREENS. FOUR WAYS TO SCORE." vs the 2-1-2 zone (owner brief 2026-12-02 23:49Z).

Checks what the ENGINE draws (template/scripts/dump-play-frames.mts, 120 fps) for one read of the play
(tactical/plays/tsfw-<read>.json) against its canonical file (tactical/tsfw/e2a_tsfw-<read>.json). Deterministic,
exit 1 on any FAIL. Physics / pass-lane / cause checks are the bsdive23 validator's; the structure checks follow the
reference analysis (2-1-2 set, two legal screens, O1 over the top, the common decision point) and each read's causal order. It writes the truth windows
that gate every graphic in the edit (tactical/episodes/_gen-tsfw.py).

  python3 tools/tsfw_validate.py --read cut --canonical template/tactical/tsfw/e2a_tsfw-cut.json \
     --play template/tactical/plays/tsfw-cut.json --frames .../tsfw-cut.frames.json --out ... [--md ...]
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
    jump, orphan, jt = 0.0, 0, None
    for fa, fb in zip(F, F[1:]):
        sp = G.dist3(ball(fa), ball(fb)) * fps
        if sp > jump:
            jump, jt = sp, T(fb)
        if not fb["h"] and not fb["fl"] and fb["t"] < fin["t0"]:
            orphan += 1
    R.add(S, "ball 3D speed <= 16 m/s frame to frame (no teleports)", jump <= 16, f"max {jump:.1f} m/s at {jt:+.2f} s")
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
    P0 = {x: pos(f0, x) for x in X}
    low = max(P0["X3"][1], P0["X4"][1])
    R.add(S, "first frame reads 2-1-2: X1 / X2 highest, X5 centred (|x| <= 1.0) and >= 1.0 m above X3 / X4, X3 / X4 on opposite sides",
          min(P0["X1"][1], P0["X2"][1]) > P0["X5"][1] + 1.5 and abs(P0["X5"][0]) <= 1.0 and P0["X5"][1] >= low + 1.0 and P0["X3"][0] * P0["X4"][0] < 0,
          ", ".join(f"{x} ({P0[x][0]:.1f}, {P0[x][1]:.1f})" for x in X))
    t_set = min(0.0, M.get("approach", 0.0)) - 0.1      # V3: the screeners' approach starts before owner t = 0
    setf = [f for f in F if T(f) <= t_set]
    dset = max((G.dist(pos(f, x), pos(f0, x)), x) for f in setf for x in ids)
    R.add(S, f"nobody moves during the set (until {t_set:+.2f} s)", dset[0] <= 0.05, f"max {dset[0]:.3f} m ({dset[1]})")
    if "approach" in M:   # V3: both screeners start deeper and visibly travel up to the top defenders
        for s_, on in (("O2", "X1"), ("O5", "X2")):
            fs = at(M["screens"])
            dtrav = G.dist(pos(f0, s_), pos(fs, s_))
            R.add(S, f"V3 {s_} starts deeper (closer to the basket) and travels >= 3 m up to {on}",
                  pos(f0, s_)[1] < pos(fs, s_)[1] - 2.5 and dtrav >= 3.0, f"{dtrav:.2f} m, y {pos(f0, s_)[1]:.1f} -> {pos(fs, s_)[1]:.1f}")
            gap = min(Dd(f, s_, x) for f in F if T(f) <= M["screens"] for x in X if x != on)
            R.add(S, f"V3 {s_}'s approach keeps >= {MIN_GAP} m from every other defender", gap >= MIN_GAP, f"min {gap:.2f} m")
        o1 = max(G.dist(pos(f, "O1"), pos(f0, "O1")) for f in F if T(f) <= M["drive"] - 0.05)
        R.add(S, "V3 O1 stays at the top (<= 0.8 m from his spot) until the screens are set", o1 <= 0.8, f"max {o1:.2f} m")

    # ------------------------------------------------------------------------------------------- common structure
    S = "SCREENS"
    for s in can["screens"]:
        seg = [f for f in F if s["set"] + 0.02 <= T(f) <= s["release"] - 0.02]
        vmax = max(spd(f, s["screener"]) for f in seg)
        R.add(S, f"{s['screener']} screen on {s['on']} is stationary (legal) {s['set']:.2f}-{s['release']:.2f} s", vmax <= 0.15, f"max {vmax:.3f} m/s")
        R.add(S, f"{s['screener']} screen is set before O1 starts the dribble (>= 0.1 s)", s["set"] <= M["drive"] - 0.1, f"set {s['set']:.2f}, drive {M['drive']:.2f}")
        fd = at(M["drive"])
        R.add(S, f"{s['screener']} on {s['on']}'s ball-ward shoulder (toward O1's route), 0.6-1.15 m",
              pos(fd, s["screener"])[0] > pos(fd, s["on"])[0] and 0.6 <= Dd(fd, s["screener"], s["on"]) <= 1.15, f"{Dd(fd, s['screener'], s['on']):.2f} m")
        hold = [f for f in F if M["drive"] <= T(f) <= min(M["D"], s["release"] - 0.05)]
        dmax = max(Dd(f, s["screener"], s["on"]) for f in hold)
        R.add(S, f"{s['on']} is held by {s['screener']} until the decision point (<= 1.15 m)", dmax <= 1.15, f"max {dmax:.2f} m")
        dmin = min(Dd(f, "O1", s["screener"]) for f in F if M["drive"] <= T(f) <= M["arrive"])
        R.add(S, f"O1 really uses the {s['screener']} screen (passes <= 1.6 m from the screener)", dmin <= 1.6, f"min {dmin:.2f} m")
    S = "STRUCTURE"
    drv = [f for f in F if M["drive"] + 0.05 <= T(f) <= M["arrive"]]
    R.add(S, "O1 dribbles right, outside the arc the whole way (>= 6.9 m from the hoop)", min(G.dist_to_hoop(pos(f, "O1")) for f in drv) >= 6.9 and pos(drv[-1], "O1")[0] > 4.0,
          f"min {min(G.dist_to_hoop(pos(f, 'O1')) for f in drv):.2f} m, ends x {pos(drv[-1], 'O1')[0]:.2f}")
    fa = at(M["D"])
    R.add(S, "O3 lifts from the strong corner up the sideline, O4 lifts to the weak wing (spacing)", pos(fa, "O3")[1] >= 3.0 and pos(fa, "O3")[0] > 6.0 and pos(fa, "O4")[0] < -5.5 and pos(fa, "O4")[1] >= 3.5,
          f"O3 ({pos(fa, 'O3')[0]:.1f}, {pos(fa, 'O3')[1]:.1f}), O4 ({pos(fa, 'O4')[0]:.1f}, {pos(fa, 'O4')[1]:.1f})")
    fD = at(M["D"])
    R.add(S, "DECISION POINT: O1 past both screens, X1 / X2 still behind them, X3 / X5 in their zone spots",
          pos(fD, "O1")[0] > pos(fD, "X2")[0] - 1.0 and pos(fD, "O1")[0] > pos(fD, "X1")[0] + 2.0 and pos(fD, "X3")[1] < 3.0 and abs(pos(fD, "X5")[0]) < 1.2,
          "; ".join(f"{i} ({pos(fD, i)[0]:.2f}, {pos(fD, i)[1]:.2f})" for i in ids))
    for d in ("X3", "X5"):
        fm = first_move(d, M["D"] - 0.3)
        R.add(S, f"{d} makes no decisive move before the decision point", fm is None or fm >= M["D"] + REACT - 1e-6, f"{fm if fm is None else round(fm, 2)}")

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
    BASE_SPACE, MID_SPACE = (3.10, 2.10), (0.30, 3.80)
    TW["shape_212"] = windows(lambda f: min(pos(f, "X1")[1], pos(f, "X2")[1]) - pos(f, "X5")[1] >= 1.8 and pos(f, "X5")[1] - max(pos(f, "X3")[1], pos(f, "X4")[1]) >= 0.8 and abs(pos(f, "X5")[0]) < 1.2)
    TW["x1_held"] = windows(lambda f: Dd(f, "X1", "O2") <= 1.15 and spd(f, "O2") <= 0.15)
    TW["x2_held"] = windows(lambda f: Dd(f, "X2", "O5") <= 1.15 and spd(f, "O5") <= 0.15)
    TW["o1_open"] = windows(lambda f: near(f, "O1")[0] >= 2.5)
    TW["x3_home"] = windows(lambda f: pos(f, "X3")[1] <= 3.2)
    TW["x5_home"] = windows(lambda f: G.dist(pos(f, "X5"), MID_SPACE) <= 1.0)
    TW["baseline_open"] = windows(lambda f: min(G.dist(pos(f, x), BASE_SPACE) for x in X) >= 1.8)
    TW["middle_open"] = windows(lambda f: min(G.dist(pos(f, x), MID_SPACE) for x in X) >= 1.8)
    tl = {"screens set": M["screens"], "O1 dribble": M["drive"], "DECISION POINT": M["D"], "O1 at his spot": M["arrive"]}
    o3cut = first_move("O3", M["D"])
    if rd in ("cut", "extra"):
        x3_go = first_move("X3", M["D"])
        R.add(S, "X3 STEPS UP after the decision point (reaction >= 0.15 s)", x3_go >= M["D"] + REACT - 1e-6, f"{x3_go:+.2f} s")
        R.add(S, "O3 cuts only after X3 commits (>= 0.15 s, not early)", o3cut >= x3_go + REACT - 1e-6, f"X3 {x3_go:+.2f}, O3 {o3cut:+.2f}")
        fr = at(M["rel"])
        R.add(S, "X3 is really on O1 at the pass (<= 2.0 m): O1 stayed a scoring threat", Dd(fr, "X3", "O1") <= 2.0, f"{Dd(fr, 'X3', 'O1'):.2f} m")
        fc2 = at(M["catch2"])
        R.add(S, "O3 catches BEHIND X3 (closer to the baseline) near the rim", pos(fc2, "O3")[1] < pos(fc2, "X3")[1] - 2.0 and G.dist_to_hoop(pos(fc2, "O3")) <= 2.6,
              f"O3 ({pos(fc2, 'O3')[0]:.2f}, {pos(fc2, 'O3')[1]:.2f}) {G.dist_to_hoop(pos(fc2, 'O3')):.2f} m from the hoop")
        TW["x3_out"] = windows(lambda f: pos(f, "X3")[1] >= 3.6 and T(f) > M["D"])
        TW["o3_open"] = windows(lambda f: near(f, "O3")[0] >= 1.2 and T(f) > M["cut"])
        tl.update({"X3 steps up": x3_go, "O3 cuts": o3cut, "pass O1->O3": M["rel"], "O3 catch": M["catch2"]})
    if rd == "cut":
        R.add(S, "O3 catches open (nearest defender >= 1.0 m)", near(at(M["catch2"]), "O3")[0] >= 1.0, f"{near(at(M['catch2']), 'O3')[1]} {near(at(M['catch2']), 'O3')[0]:.2f} m")
        lay = next(e for e in play["ball"] if e["type"] == "layup")
        R.add(S, "finish: layup released <= 1.5 m from the hoop", G.dist_to_hoop(pos(at(lay["t0"] - off), "O3")) <= 1.5, f"{G.dist_to_hoop(pos(at(lay['t0'] - off), 'O3')):.2f} m")
        tl["layup"] = lay["t0"] - off
    elif rd == "three":
        shot = next(e for e in play["ball"] if e["type"] == "shot")
        fs = at(shot["t0"] - off)
        R.add(S, "THREE: O1's feet behind the arc at the release (>= 6.75 + 0.30 m from the hoop)", shot.get("three") and G.dist_to_hoop(pos(fs, "O1")) >= 7.05, f"{G.dist_to_hoop(pos(fs, 'O1')):.2f} m")
        R.add(S, "THREE: nearest defender >= 2.5 m at the release (window before any recovery)", near(fs, "O1")[0] >= 2.5, f"{near(fs, 'O1')[1]} {near(fs, 'O1')[0]:.2f} m")
        R.add(S, "the zone STAYS HOME: X3 low and X5 in the middle until O1 is on his spot", all(pos(f, "X3")[1] <= 3.2 and G.dist(pos(f, "X5"), MID_SPACE) <= 1.0 for f in F if M["D"] <= T(f) <= M["arrive"]), "ok")
        R.add(S, "O1 is set (<= 0.3 m/s) before he shoots", spd(at(shot["t0"] - off - 0.05), "O1") <= 0.3, f"{spd(at(shot['t0'] - off - 0.05), 'O1'):.2f} m/s")
        tl.update({"shot release": shot["t0"] - off, "make": shot["t1"] - off})
    elif rd == "inside":
        x5_go = first_move("X5", M["D"])
        o5_go = first_move("O5", M["D"])
        R.add(S, "X5 LEAVES THE MIDDLE after the decision point (reaction >= 0.15 s)", x5_go >= M["D"] + REACT - 1e-6, f"{x5_go:+.2f} s")
        R.add(S, "O5 leaves the screen only after X5 commits (>= 0.15 s)", o5_go >= x5_go + REACT - 1e-6, f"X5 {x5_go:+.2f}, O5 {o5_go:+.2f}")
        R.add(S, "X3 stays near the corner threat until the pass", all(pos(f, "X3")[1] <= 3.2 for f in F if M["D"] <= T(f) <= M["rel"]), "ok")
        fr = at(M["rel"])
        R.add(S, "the middle is EMPTY at the pass (no defender within 1.8 m of the middle spot)", min(G.dist(pos(fr, x), MID_SPACE) for x in X) >= 1.8,
              f"{min((G.dist(pos(fr, x), MID_SPACE), x) for x in X)[1]} {min(G.dist(pos(fr, x), MID_SPACE) for x in X):.2f} m")
        fc2 = at(M["catch2"])
        R.add(S, "O5 catches open in the middle (nearest defender >= 1.0 m)", near(fc2, "O5")[0] >= 1.0, f"{near(fc2, 'O5')[1]} {near(fc2, 'O5')[0]:.2f} m")
        lay = next(e for e in play["ball"] if e["type"] == "layup")
        R.add(S, "finish: layup released <= 1.5 m from the hoop", G.dist_to_hoop(pos(at(lay["t0"] - off), "O5")) <= 1.5, f"{G.dist_to_hoop(pos(at(lay['t0'] - off), 'O5')):.2f} m")
        TW["x5_out"] = windows(lambda f: G.dist(pos(f, "X5"), MID_SPACE) >= 1.5 and T(f) > M["D"])
        TW["o5_open"] = windows(lambda f: near(f, "O5")[0] >= 1.2 and T(f) > M["dive"])
        tl.update({"X5 steps out": x5_go, "O5 dives": o5_go, "pass O1->O5": M["rel"], "O5 catch": M["catch2"], "layup": lay["t0"] - off})
    if rd == "extra":
        x5_go = first_move("X5", M["D"])
        o5_go = first_move("O5", M["D"])
        R.add(S, "SECOND ROTATION: X5 rotates to the cutter only after the pass to O3 (>= 0.15 s)", x5_go >= M["rel"] + REACT - 1e-6, f"pass {M['rel']:+.2f}, X5 {x5_go:+.2f}")
        fr2 = at(M["rel2"])
        R.add(S, "X5 takes the finish away: <= 1.6 m from O3 when O3 makes the extra pass", Dd(fr2, "X5", "O3") <= 1.6, f"{Dd(fr2, 'X5', 'O3'):.2f} m")
        R.add(S, "O5 rolls off the screen with the cut (after O3 starts it), like the reference's screener", o5_go >= o3cut + REACT - 1e-6, f"O3 {o3cut:+.2f}, O5 {o5_go:+.2f}")
        t_in = next((T(f) for f in F if T(f) > M["D"] and G.dist(pos(f, "O5"), MID_SPACE) <= 1.0), None)
        R.add(S, "O5 enters the middle only after X5 has left it (>= 0.15 s after X5 commits)", t_in is not None and t_in >= x5_go + REACT - 1e-6, f"X5 {x5_go:+.2f}, O5 in the middle {t_in}")
        fc3 = at(M["catch3"])
        R.add(S, "O5 catches open (nearest defender >= 1.0 m), X4 has not arrived", near(fc3, "O5")[0] >= 1.0, f"{near(fc3, 'O5')[1]} {near(fc3, 'O5')[0]:.2f} m")
        lay = next(e for e in play["ball"] if e["type"] == "layup")
        R.add(S, "finish: layup released <= 1.5 m from the hoop", G.dist_to_hoop(pos(at(lay["t0"] - off), "O5")) <= 1.5, f"{G.dist_to_hoop(pos(at(lay['t0'] - off), 'O5')):.2f} m")
        R.add(S, "O4 keeps X4 honest: O4 >= 4 m from the ball-side action, X4 between O4 and the rim", pos(fc3, "O4")[0] < -5.0 and pos(fc3, "X4")[0] > pos(fc3, "O4")[0], "ok")
        TW["x5_help"] = windows(lambda f: Dd(f, "X5", "O3") <= 1.8 and T(f) > M["x5rot"])
        TW["o5_open"] = windows(lambda f: near(f, "O5")[0] >= 1.2 and T(f) > M["x5rot"])
        tl.update({"X5 rotates": x5_go, "O5 dives": o5_go, "extra pass O3->O5": M["rel2"], "O5 catch": M["catch3"], "layup": lay["t0"] - off})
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
        L = [f"# Tactical validation: Two screens / four ways, read {rd}", "", f"Verdict: **{rep['verdict']}** ({rep['passed']} pass, {R.warn} warn, {R.fail} fail).", "",
             "| Event | owner t (s) |", "|---|---|"] + [f"| {k} | {v:+.2f} |" for k, v in tl.items() if v is not None]
        L += ["", "| Section | Check | Status | Value |", "|---|---|---|---|"] + [f"| {r['section']} | {r['check']} | {r['status']} | {r['value']} |" for r in R.rows]
        open(a.md, "w").write("\n".join(L) + "\n")
    print(f"\nVERDICT {rep['verdict']}: {rep['passed']} pass, {R.warn} warn, {R.fail} fail")
    sys.exit(1 if R.fail else 0)


if __name__ == "__main__":
    main()
