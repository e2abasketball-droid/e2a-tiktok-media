#!/usr/bin/env python3
"""E2A tactical validator for "HOW TO BEAT A 2-1-2 ZONE" V3 (owner brief 2026-11-30 18:32Z; = the V2 validator
tools/zone212v3_validate.py with the plays zone212v3-* and the V3 FORMATION gate for the longer set pre-roll).
V2 (owner brief 2026-11-30 17:19Z): four reads, one nested,
plus the OPENING gate (X2 holds until O1_PASS_RELEASE) and the event-driven STATE audit (tactical/specs/_e2a_states.py).
V1 validator tools/zone212_validate.py is unchanged.
Derived from tools/zone23v6_validate.py (same generic physics, pass-envelope and cause checks).

Checks what the ENGINE draws (frame dumps of template/scripts/dump-play-frames.mts, 120 fps) for the three canonical
branches against tactical/zone23v6/e2a_zone23_v6.json. Deterministic. Exit code 1 on any FAIL.

  python3 tools/zone23v6_validate.py --canonical template/tactical/zone23v6/e2a_zone23_v6.json \
      --plays template/tactical/plays --frames <dir with zone23v6-{shoot,dump,kick}.frames.json> --out report.json [--md report.md]

Gates (owner brief Part 22): GATE 2 tactical truth (each read answers a genuine defensive reaction), GATE 3 physical
continuity (ten players, bounds, speed, acceleration, collisions, ball continuity, passes clear every reach envelope and
never cross a body), plus: common state identical in every branch, defensive causes (every defender movement follows a
declared cause by >= 0.15 s, zone responsibilities, nobody frozen), truth windows that gate every graphic.
"""
import argparse, json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import court_geometry as G  # noqa: E402

V_WARN, V_MAX = 6.8, 7.5
A_WARN, A_MAX = 10.0, 14.0
FIDELITY = 0.03
MIN_GAP = 0.5
REACT = 0.15
BRS = ("shoot", "dump", "middle", "kick")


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
    for k in ("--canonical", "--plays", "--frames", "--out"):
        ap.add_argument(k, required=True)
    ap.add_argument("--md")
    a = ap.parse_args()
    can = json.load(open(a.canonical))
    off = can["coordinates"]["engine_offset_s"]
    K = can["common"]["until_owner_s"]                 # wing catch
    REACT0 = can["common"]["first_reaction_owner_s"]   # first defensive reaction (ball in the air)
    REL1 = can["common"]["o1_pass_release_owner_s"]    # O1_PASS_RELEASE (from the ball timeline)
    X2S = tuple(can["common"]["x2_start_spot"])
    SS = can["state_system"]
    R = Report()
    plays = {b: json.load(open(os.path.join(a.plays, f"zone212v3-{b}.json"))) for b in BRS}
    dumps = {b: json.load(open(os.path.join(a.frames, f"zone212v3-{b}.frames.json"))) for b in BRS}
    ids = [p["id"] for p in can["players"]]
    O = [i for i in ids if i[0] == "O"]
    X = [i for i in ids if i[0] == "X"]
    pos = lambda f, i: (-f["P"][i][0], f["P"][i][1])
    vel = lambda f, i: (-f["P"][i][2], f["P"][i][3])
    spd = lambda f, i: math.hypot(*vel(f, i))
    fdir = lambda f, i: G.engine_heading_to_owner_dir(f["P"][i][4])
    ball = lambda f: (-f["B"][0], f["B"][1], f["B"][2])
    TW_ALL, lanes, audit = {}, {}, {}
    SMOOTH = 0.08   # the spec smooths every track with a +-0.08 s window: branch differences can show 0.08 s early

    def same(b1, b2, until_players, until_ball, label):
        worst = (0.0, "")
        for fa, fb in zip(dumps[b1]["frames"], dumps[b2]["frames"]):
            t = fa["t"] - off
            if t > until_players + 1e-6:
                break
            for i in ids:
                d = G.dist(pos(fa, i), pos(fb, i))
                if d > worst[0]:
                    worst = (d, f"{b2}:{i}@{t:+.2f}")
            d = G.dist3(ball(fa), ball(fb)) if t <= until_ball else 0.0
            if d > worst[0]:
                worst = (d, f"{b2}:ball@{t:+.2f}")
        R.add("common", label, worst[0] <= 0.005, f"max diff {worst[0]:.4f} m ({worst[1] or '-'})")

    for b in ("dump", "middle", "kick"):
        same("shoot", b, REACT0 - SMOOTH, K - 0.3, f"{b.upper()} draws the SAME common state as SHOOT (players until {REACT0 - SMOOTH:.2f} s; the wing pass leaves at {REL1:.2f} s)")
    nb, nt = "middle", can["branches"]["zone212v3_read_kick"]["branches_from_owner_s"]
    tc = can["branches"]["zone212v3_read_middle"]["timeline_owner_s"]["catch"]
    same(nb, "kick", tc, tc, f"KICK is nested in MIDDLE: identical (players and ball) until O4's catch ({tc:.2f} s); the branches split at {nt:.2f} s")
    ce = []
    for b in BRS:
        ce.append(json.dumps([e for e in plays[b]["ball"] if e.get("t1", e.get("to", 0)) <= K + off + 1e-6], sort_keys=True))
    R.add("common", "ball events identical up to the wing catch in every branch", len(set(ce)) == 1, "identical" if len(set(ce)) == 1 else "DIFFER")

    for b in BRS:
        play, dump = plays[b], dumps[b]
        fps, H, F = dump["fps"], dump["heights"], dump["frames"]
        BT = can["branches"][f"zone212v3_read_{b}"]["timeline_owner_s"]
        at = lambda t: F[min(len(F) - 1, max(0, round((t + off) * fps)))]
        T = lambda f: f["t"] - off
        Dd = lambda f, i, j: G.dist(pos(f, i), pos(f, j))
        near = lambda f, i: min((Dd(f, i, x), x) for x in X)
        S = b.upper()

        R.add(S, "10 players (5 O, 5 X) all tracked for the whole play", len(O) == 5 and len(X) == 5 and all(len(f["P"]) == 10 for f in F), f"{len(F)} frames")
        # 2-1-2 shape (ball at the top and at the wing catch)
        for lab, t in (("ball at the top", 0.0), ("wing pass release", REL1)):
            f = at(t)
            top = min(pos(f, "X1")[1], pos(f, "X2")[1])
            mid = pos(f, "X3")
            low = max(pos(f, "X4")[1], pos(f, "X5")[1])
            ok = top - mid[1] >= 1.5 and mid[1] - low >= 2.0 and abs(mid[0]) <= 1.5 and 4.5 <= mid[1] <= 6.2
            R.add(S, f"genuine 2-1-2 at the {lab}: two up, X3 a separate middle layer at the free-throw line, two low", ok,
                  f"top y {top:.2f} / middle X3 ({mid[0]:.2f}, {mid[1]:.2f}) / low y {low:.2f}")
        fk = at(K)
        R.add(S, "O2 catches in the wing gap (between the top line and the bottom line, >= 2.5 m from every defender)",
              pos(fk, "X5")[1] < pos(fk, "O2")[1] < pos(fk, "X2")[1] and near(fk, "O2")[0] >= 2.5, f"nearest {near(fk, 'O2')[1]} {near(fk, 'O2')[0]:.2f} m")
        R.add(S, "O2 catches behind the three-point line", G.is_three(pos(fk, "O2")), f"{G.dist_to_hoop(pos(fk, 'O2')):.2f} m from the hoop")
        # bounds / motion / collisions
        oob = sorted({i for f in F for i in ids if not G.in_bounds(pos(f, i), 0.2)})
        R.add(S, "everyone in bounds (centre >= 0.2 m inside the lines)", not oob, ",".join(oob) or "ok")
        dt = 1.0 / fps
        W = max(1, round(0.05 * fps))
        vw, aw = [], []
        for i in ids:
            P = [pos(f, i) for f in F]
            Vs = [((P[n + W][0] - P[n - W][0]) / (2 * W * dt), (P[n + W][1] - P[n - W][1]) / (2 * W * dt)) for n in range(W, len(P) - W)]
            vm = max((math.hypot(*v), F[n + W]["t"] - off) for n, v in enumerate(Vs))
            am = max((math.hypot(Vs[n + W][0] - Vs[n - W][0], Vs[n + W][1] - Vs[n - W][1]) / (2 * W * dt), F[n + 2 * W]["t"] - off) for n in range(W, len(Vs) - W))
            vw.append((vm[0], i, vm[1]))
            aw.append((am[0], i, am[1]))
        v, a_ = max(vw), max(aw)
        R.add(S, f"top speed <= {V_MAX} m/s (all ten)", v[0] <= V_MAX, f"max {v[0]:.2f} m/s ({v[1]} at {v[2]:+.2f} s)", warn=v[0] > V_WARN)
        R.add(S, f"acceleration <= {A_MAX} m/s^2 (all ten)", a_[0] <= A_MAX, f"max {a_[0]:.1f} m/s^2 ({a_[1]} at {a_[2]:+.2f} s)", warn=a_[0] > A_WARN)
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
        for e in [e for e in play["ball"] if e["type"] == "pass"]:
            fr = [f for f in F if e["t0"] + 0.02 <= f["t"] <= e["t1"] - 0.02]
            worst_d, through = {}, []
            for f in fr:
                bb = ball(f)
                for x in X:
                    c = G.reach_clearance(bb, pos(f, x), fdir(f, x), H[x], G.lunge_after(f["t"] - e["t0"]))
                    if x not in worst_d or c < worst_d[x][0]:
                        worst_d[x] = (c, T(f), bb[2])
                for i in ids:
                    if i not in (e["from"], e["to"]) and G.dist(bb, pos(f, i)) < G.BODY_R + G.BALL_R and bb[2] < H[i]:
                        through.append(f"{i}@{T(f):+.2f}")
            mn = min(worst_d.items(), key=lambda kv: kv[1][0])
            st = G.lane_state(mn[1][0])
            lanes[f"{b}:{e['from']}->{e['to']}"] = {"state": st, "closest": mn[0], "clearance_m": round(mn[1][0], 3)}
            R.add(S, f"pass {e['from']}->{e['to']} clears every reach envelope (OPEN)", st == "OPEN", f"{st}: closest {mn[0]} {mn[1][0]:.2f} m at {mn[1][1]:+.2f} s")
            R.add(S, f"pass {e['from']}->{e['to']} never passes through a body", not through, ", ".join(through[:4]) or "ok")
            fa, fb = at(e["t0"] - off), at(e["t1"] - off)
            L = G.dist(pos(fa, e["from"]), pos(fb, e["to"]))
            sp = L / (e["t1"] - e["t0"])
            R.add(S, f"pass {e['from']}->{e['to']} speed 6-14 m/s", 6 <= sp <= 14, f"{sp:.1f} m/s over {L:.2f} m")

        # branch truth
        if b == "shoot":
            fl = at(BT["rel"])
            R.add(S, "X5 STAYS INSIDE (never above y 3.3 m, >= 3 m from O2 at the release)", max(pos(f, "X5")[1] for f in F) <= 3.3 and Dd(fl, "X5", "O2") >= 3.0,
                  f"max y {max(pos(f, 'X5')[1] for f in F):.2f}, {Dd(fl, 'X5', 'O2'):.2f} m from O2")
            R.add(S, "X2 is LATE: closing out, 1.6-2.8 m from O2 at the release (a late contest, not a block)", 1.6 <= Dd(fl, "X2", "O2") <= 2.8, f"{Dd(fl, 'X2', 'O2'):.2f} m")
            R.add(S, "X2 is far from the wing when the pass leaves (>= 4.0 m from O2's catch spot): the closeout is long", G.dist(pos(at(REL1), "X2"), pos(fk, "O2")) >= 4.0,
                  f"{G.dist(pos(at(REL1), 'X2'), pos(fk, 'O2')):.2f} m")
            R.add(S, "the shot is open at the release (nearest defender >= 1.8 m)", near(fl, "O2")[0] >= 1.8, f"{near(fl, 'O2')[1]} {near(fl, 'O2')[0]:.2f} m")
            R.add(S, "O2 shoots from behind the three-point line", G.is_three(pos(fl, "O2")), f"{G.dist_to_hoop(pos(fl, 'O2')):.2f} m")
            R.add(S, "catch to release 0.3-0.6 s (catch-and-shoot)", 0.3 <= BT["rel"] - K <= 0.6, f"{BT['rel'] - K:.2f} s")
        if b in ("dump", "middle", "kick"):
            fl = at(BT["rel"])
            R.add(S, "X5 CLOSES OUT to the wing (still closing at >= 2.5 m/s, <= 3.0 m from O2 and up >= 1.4 m from the block when O2 passes)", Dd(fl, "X5", "O2") <= 3.0 and pos(fl, "X5")[1] - 2.55 >= 1.4 and spd(fl, "X5") >= 2.5,
                  f"{Dd(fl, 'X5', 'O2'):.2f} m from O2, y {pos(fl, 'X5')[1]:.2f}")
            on = next(T(f) for f in F if T(f) > 0.3 and spd(f, "X5") > 0.6)
            R.add(S, f"X5 leaves only after O1_PASS_RELEASE (onset >= {REL1:.2f} + 0.15 s - smoothing)", on >= REL1 + 0.15 - SMOOTH - 1e-6, f"onset {on:+.2f} s")
        if b == "dump":
            fl, fc = at(BT["rel"]), at(BT["catch"])
            R.add(S, "X3 STAYS with O4 at the high post (y >= 4.4 m when the dump is thrown)", pos(fl, "X3")[1] >= 4.4, f"X3 y {pos(fl, 'X3')[1]:.2f}")
            R.add(S, "O5 receives BEHIND X5 (closer to the baseline and the rim than X5)", G.dist_to_hoop(pos(fc, "O5")) < G.dist_to_hoop(pos(fc, "X5")) - 1.5,
                  f"O5 {G.dist_to_hoop(pos(fc, 'O5')):.2f} / X5 {G.dist_to_hoop(pos(fc, 'X5')):.2f} m from the hoop")
            R.add(S, "O5 is open at the catch (nearest defender >= 1.4 m)", near(fc, "O5")[0] >= 1.4, f"{near(fc, 'O5')[1]} {near(fc, 'O5')[0]:.2f} m")
            lay = next(e for e in play["ball"] if e["type"] == "layup")
            f2 = at(lay["t0"] - off)
            R.add(S, "finish released within 1.5 m of the hoop", G.dist_to_hoop(pos(f2, "O5")) <= 1.5, f"{G.dist_to_hoop(pos(f2, 'O5')):.2f} m")
            R.add(S, "X4's rotation is late at the release (nearest defender >= 1.0 m)", near(f2, "O5")[0] >= 1.0, f"{near(f2, 'O5')[1]} {near(f2, 'O5')[0]:.2f} m")
            R.add(S, "no dunk: layup with the right hand off the glass", lay.get("hand") == 1 and lay.get("glass") is not None, f"hand {lay.get('hand')}")
        if b in ("middle", "kick"):
            fl, fc = at(BT["rel"]), at(BT["catch"])
            R.add(S, "X3 DROPS (>= 1.3 m below his spot when O2 passes) and takes O5 away (<= 1.6 m from O5 at O4's catch)", 5.25 - pos(fl, "X3")[1] >= 1.3 and Dd(fc, "X3", "O5") <= 1.6,
                  f"y {pos(fl, 'X3')[1]:.2f} at the pass, {Dd(fc, 'X3', 'O5'):.2f} m from O5 at the catch")
            o3 = next(T(f) for f in F if T(f) > REL1 and spd(f, "X3") > 0.6)
            o4 = next(T(f) for f in F if T(f) > REL1 + 0.2 and spd(f, "O4") > 0.6)
            R.add(S, "order: X3 DROPS -> O4 flashes -> pass (onsets in that order)", o3 < o4 < BT["rel"], f"X3 {o3:+.2f}, O4 {o4:+.2f}, pass {BT['rel']:+.2f} s")
            R.add(S, "O4 catches at the free-throw line (<= 0.6 m from the nail)", G.dist(pos(fc, "O4"), G.NAIL) <= 0.6, f"{G.dist(pos(fc, 'O4'), G.NAIL):.2f} m")
            R.add(S, "O4 is open at the catch (nearest defender >= 2.0 m)", near(fc, "O4")[0] >= 2.0, f"{near(fc, 'O4')[1]} {near(fc, 'O4')[0]:.2f} m")
        if b == "middle":
            fs = at(BT["shot"])
            R.add(S, "nobody steps up: the jumper is open at the release (nearest >= 1.8 m)", near(fs, "O4")[0] >= 1.8, f"{near(fs, 'O4')[1]} {near(fs, 'O4')[0]:.2f} m")
            R.add(S, "X1 STAYS HOME (>= 2.0 m from O4 and closer to O3 than at O4's catch)", Dd(fs, "X1", "O4") >= 2.0 and Dd(fs, "X1", "O3") <= Dd(fc, "X1", "O3") + 0.05,
                  f"X1-O4 {Dd(fs, 'X1', 'O4'):.2f} m, X1-O3 {Dd(fc, 'X1', 'O3'):.2f} -> {Dd(fs, 'X1', 'O3'):.2f} m")
            R.add(S, "short jumper from the free-throw line (3.8-5.0 m)", 3.8 <= G.dist_to_hoop(pos(fs, "O4")) <= 5.0, f"{G.dist_to_hoop(pos(fs, 'O4')):.2f} m")
        if b == "kick":
            fr2, fc2, fs = at(BT["rel2"]), at(BT["catch2"]), at(BT["shot"])
            R.add(S, "ONLY X1 helps on O4 (X1 <= 1.4 m from O4 at the kick; X2 >= 2.4 m from O4 and <= 2.6 m from O1: stays home)",
                  Dd(fr2, "X1", "O4") <= 1.4 and Dd(fr2, "X2", "O4") >= 2.4 and Dd(fr2, "X2", "O1") <= 2.6,
                  f"X1-O4 {Dd(fr2, 'X1', 'O4'):.2f} m, X2-O4 {Dd(fr2, 'X2', 'O4'):.2f} m, X2-O1 {Dd(fr2, 'X2', 'O1'):.2f} m")
            fh = at(BT["catch"])
            R.add(S, "X1 left O3 to help (X1 was O3's nearest defender at O4's catch and is >= 0.8 m farther from him at the kick)", near(fh, "O3")[1] == "X1" and Dd(fr2, "X1", "O3") - Dd(fh, "X1", "O3") >= 0.8,
                  f"{Dd(fh, 'X1', 'O3'):.2f} -> {Dd(fr2, 'X1', 'O3'):.2f} m")
            R.add(S, "O3 is open at the catch (nearest defender >= 3.0 m)", near(fc2, "O3")[0] >= 3.0, f"{near(fc2, 'O3')[1]} {near(fc2, 'O3')[0]:.2f} m")
            R.add(S, "X1's closeout is late at the release (1.2-3.0 m: a contest, no block)", 1.2 <= Dd(fs, "X1", "O3") <= 3.0, f"{Dd(fs, 'X1', 'O3'):.2f} m")
            R.add(S, "O3 shoots from behind the three-point line", G.is_three(pos(fs, "O3")), f"{G.dist_to_hoop(pos(fs, 'O3')):.2f} m")
            R.add(S, "catch to release 0.25-0.6 s (catch-and-shoot)", 0.25 <= BT["shot"] - BT["catch2"] <= 0.6, f"{BT['shot'] - BT['catch2']:.2f} s")

        # ---- OPENING gate (owner P1): X2 holds his starting spot until O1_PASS_RELEASE
        pre = [f for f in F if T(f) <= REL1 + 0.10]
        dmax = max(G.dist(pos(f, "X2"), X2S) for f in pre)
        vmax = max(spd(f, "X2") for f in pre if T(f) >= -off + 0.1)   # V3: the whole pre-roll, not only the last 0.4 s
        R.add("OPENING:" + S, "X2 HOLDS his starting spot until O1_PASS_RELEASE + 0.10 s (<= 0.25 m from it, speed <= 0.5 m/s)", dmax <= 0.25 and vmax <= 0.5,
              f"max {dmax:.3f} m from the spot, max speed {vmax:.2f} m/s")
        rel_f = next(f for f in F if T(f) > 0.2 and f["h"] != "O1")
        R.add("OPENING:" + S, "O1_PASS_RELEASE is the frame the ball leaves O1's hands (holder O1 until then)",
              abs(T(rel_f) - REL1) <= 1.5 / fps + 0.005 and all(f["h"] == "O1" for f in F if 0.05 <= T(f) < REL1 - 0.01),
              f"ball leaves O1 at {T(rel_f):+.3f} s (event {REL1:+.3f} s)")
        on2 = next((T(f) for f in F if T(f) > -off + 0.1 and spd(f, "X2") > 0.6), None)
        R.add("OPENING:" + S, "X2's first step comes after the pass (onset >= O1_PASS_RELEASE + 0.10 s)", on2 is not None and on2 >= REL1 + 0.10, f"onset {on2:+.2f} s")
        dpre = max((G.dist(pos(f, x), pos(F[0], x)), x) for f in pre for x in X)
        R.add("OPENING:" + S, "no defender travels before the pass (each <= 0.35 m from his set spot until O1_PASS_RELEASE + 0.10 s)", dpre[0] <= 0.35, f"max {dpre[0]:.2f} m ({dpre[1]})")
        # ---- V3 FORMATION gate (owner brief 18:32Z): the video opens on the SET 2-1-2 and explains it in real time
        setf = [f for f in F if T(f) <= -0.6]
        dset = max((G.dist(pos(f, x), pos(F[0], x)), x) for f in setf for x in X)
        vset = max((spd(f, x), x) for f in setf[12:] for x in X)
        R.add("FORMATION:" + S, f"the five defenders stand in their 2-1-2 spots for the whole set pre-roll ({-off:.1f} to -0.6 s: <= 0.05 m, <= 0.1 m/s)",
              dset[0] <= 0.05 and vset[0] <= 0.1, f"max {dset[0]:.3f} m ({dset[1]}), max speed {vset[0]:.2f} m/s ({vset[1]})")
        f0 = F[0]
        top = sorted(X, key=lambda x: -pos(f0, x)[1])
        R.add("FORMATION:" + S, "first frame reads 2-1-2: X1/X2 highest, X3 in the middle, X4/X5 lowest",
              set(top[:2]) == {"X1", "X2"} and top[2] == "X3" and set(top[3:]) == {"X4", "X5"}, " > ".join(f"{x} {pos(f0, x)[1]:.2f}" for x in top))
        R.add("FORMATION:" + S, "O1 has the ball at the top for the whole set (holder O1, dribbling in place)",
              all(f["h"] == "O1" for f in setf if T(f) > -off + 0.05) and max(G.dist(pos(f, "O1"), pos(f0, "O1")) for f in setf) <= 0.05,
              f"O1 moves {max(G.dist(pos(f, 'O1'), pos(f0, 'O1')) for f in setf):.3f} m")
        o1in = min(G.dist_to_hoop(pos(f, "O1")) for f in pre)
        o1x2 = min(Dd(f, "O1", "X2") for f in pre)
        R.add("OPENING:" + S, "O1 never attacks X2 before the pass (O1 stays outside the arc, >= 1.3 m from X2)", G.is_three(min(((G.dist_to_hoop(pos(f, 'O1')), pos(f, 'O1')) for f in pre))[1]) and o1x2 >= 1.3,
              f"O1 closest to the hoop {o1in:.2f} m, O1-X2 min {o1x2:.2f} m")
        # ---- STATE audit (owner P2): hold states keep the spot; every defender onset lies in a moving state
        ms = can["branches"][f"zone212v3_read_{b}"]["movement_states"]
        bad = []
        for pid, rows in ms.items():
            for r in rows:
                if r["state"] in SS["hold_states"] and r["to"] - r["from"] >= 0.2:
                    seg = [f for f in F if r["from"] + SMOOTH <= T(f) <= r["to"] - SMOOTH]
                    if seg:
                        d = max(G.dist(pos(f, pid), pos(seg[0], pid)) for f in seg)
                        if d > SS["hold_max_m"]:
                            bad.append(f"{pid} {r['state']} {r['from']:+.2f}..{r['to']:+.2f} moves {d:.2f} m")
        R.add("STATES:" + S, f"every hold state keeps its spot (<= {SS['hold_max_m']} m): {sum(len(v) for v in ms.values())} states", not bad, "; ".join(bad[:4]) or "ok")
        unexpl = []
        for x in X:
            still = 0
            for f in F:
                s_ = spd(f, x)
                if s_ < 0.3:
                    still += 1
                    continue
                if s_ >= 0.6 and still >= round(0.1 * fps):
                    t0 = T(f)
                    cur = [r for r in ms[x] if r["from"] - SMOOTH - 0.02 <= t0 < r["to"] + 1e-6]
                    if not cur or all(r["state"] in SS["hold_states"] for r in cur[-1:]):
                        unexpl.append(f"{x}@{t0:+.2f} in {cur[-1]['state'] if cur else '-'}")
                if s_ >= 0.6:
                    still = 0
        R.add("STATES:" + S, "every defender movement onset happens in a moving state (not in ZONE_HOLD / BALL_TRACK)", not unexpl, "; ".join(unexpl[:5]) or "ok")

        frozen = [x for x in X if sum(G.dist(pos(fa, x), pos(fb, x)) for fa, fb in zip(F[::6], F[6::6]) if T(fa) >= K) < 0.3]
        R.add(S, "no defender is motionless after the catch (each moves >= 0.3 m)", not frozen, ",".join(frozen) or "all move")
        causes = can["branches"][f"zone212v3_read_{b}"]["defensive_causes"]
        rows_b = {}
        for x in X:
            onsets, still = [], 0
            for n, f in enumerate(F):
                s_ = spd(f, x)
                if s_ < 0.3:
                    still += 1
                else:
                    if s_ >= 0.6 and still >= round(0.1 * fps):
                        onsets.append(T(f))
                    if s_ >= 0.6:
                        still = 0
            rows = []
            for t0 in onsets:
                prev = [cc for cc in causes.get(x, []) if cc["t"] <= t0 - REACT + SMOOTH + 1e-6]
                cc = max(prev, key=lambda cc: cc["t"]) if prev else None
                rows.append({"onset": round(t0, 3), "cause": cc["cause"] if cc else None, "reaction": round(t0 - cc["t"], 3) if cc else None})
            rows_b[x] = rows
            R.add(S, f"{x}: every movement onset follows a declared cause (>= {REACT} s, minus the {SMOOTH} s smoothing lead)", all(r["cause"] for r in rows),
                  "; ".join(f"{r['onset']:+.2f}s <- {r['cause'][:38]}" if r["cause"] else f"{r['onset']:+.2f}s <- NO CAUSE" for r in rows) or "no onsets")
        audit[b] = rows_b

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
        TW_ALL[b] = {
            "shape_212": windows(lambda f: min(pos(f, "X1")[1], pos(f, "X2")[1]) - pos(f, "X3")[1] >= 1.5 and pos(f, "X3")[1] - max(pos(f, "X4")[1], pos(f, "X5")[1]) >= 2.0),
            "o2_open": windows(lambda f: T(f) >= REL1 and near(f, "O2")[0] >= 1.8),
            "x5_inside": windows(lambda f: T(f) >= K - 0.1 and pos(f, "X5")[1] <= 3.3),
            "x5_out": windows(lambda f: pos(f, "X5")[1] >= 3.6),
            "o5_open": windows(lambda f: T(f) >= K and near(f, "O5")[0] >= 1.4 and G.dist_to_hoop(pos(f, "O5")) < G.dist_to_hoop(pos(f, "X5"))),
            "x3_dropped": windows(lambda f: pos(f, "X3")[1] <= 4.0),
            "x3_home": windows(lambda f: pos(f, "X3")[1] >= 4.4),
            "o4_open": windows(lambda f: T(f) >= 1.6 and near(f, "O4")[0] >= 2.0),
            "x1_help": windows(lambda f: Dd(f, "X1", "O4") <= 1.6),
            "x2_hold": windows(lambda f: G.dist(pos(f, "X2"), X2S) <= 0.25),
            "o3_open": windows(lambda f: T(f) >= 2.8 and near(f, "O3")[0] >= 3.0),
        }

    rep = {"passed": sum(r["status"] == "PASS" for r in R.rows), "warnings": R.warn, "failed": R.fail, "verdict": "PASS" if R.fail == 0 else "FAIL",
           "rows": R.rows, "lanes": lanes, "truth_windows_owner_s": TW_ALL, "defensive_audit": audit,
           "limits": {"speed_max": V_MAX, "accel_max": A_MAX, "min_gap": MIN_GAP, "reaction_min_s": REACT}}
    json.dump(rep, open(a.out, "w"), indent=1)
    if a.md:
        L = ["# Tactical validation: How to beat a 2-1-2 zone V2 (four reads, opening gate, state audit)", "", f"Verdict: **{rep['verdict']}** ({rep['passed']} pass, {R.warn} warn, {R.fail} fail).", "",
             "| Section | Check | Status | Value |", "|---|---|---|---|"] + [f"| {r['section']} | {r['check']} | {r['status']} | {r['value']} |" for r in R.rows]
        open(a.md, "w").write("\n".join(L) + "\n")
    print(f"\nVERDICT {rep['verdict']}: {rep['passed']} pass, {R.warn} warn, {R.fail} fail")
    sys.exit(1 if R.fail else 0)


if __name__ == "__main__":
    main()
