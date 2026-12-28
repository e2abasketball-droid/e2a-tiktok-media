#!/usr/bin/env python3
"""E2A tactical validator for PRODUCTION V6.0 "THE 2-3 ZONE BREAKER" (2026-11-28).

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
BRS = ("shoot", "dump", "kick")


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
    K3 = can["common"]["until_owner_s"]
    R = Report()
    plays = {b: json.load(open(os.path.join(a.plays, f"zone23v6-{b}.json"))) for b in BRS}
    dumps = {b: json.load(open(os.path.join(a.frames, f"zone23v6-{b}.frames.json"))) for b in BRS}
    ids = [p["id"] for p in can["players"]]
    O = [i for i in ids if i[0] == "O"]
    X = [i for i in ids if i[0] == "X"]
    pos = lambda f, i: (-f["P"][i][0], f["P"][i][1])
    vel = lambda f, i: (-f["P"][i][2], f["P"][i][3])
    spd = lambda f, i: math.hypot(*vel(f, i))
    fdir = lambda f, i: G.engine_heading_to_owner_dir(f["P"][i][4])
    ball = lambda f: (-f["B"][0], f["B"][1], f["B"][2])
    TW_ALL, lanes, audit = {}, {}, {}

    # 0 common state identical in every branch (up to the first branch reaction)
    first_react = 1.65
    worst = (0.0, "")
    ref = dumps["shoot"]["frames"]
    for b in ("dump", "kick"):
        for fa, fb in zip(ref, dumps[b]["frames"]):
            if fa["t"] - off > first_react - 1e-6:
                break
            for i in ids:
                d = G.dist(pos(fa, i), pos(fb, i))
                if d > worst[0]:
                    worst = (d, f"{b}:{i}@{fa['t'] - off:+.2f}")
            d = G.dist3(ball(fa), ball(fb)) if fa["t"] - off <= K3 + 1e-6 else 0.0   # the ball's hold pose anticipates the next event
            if d > worst[0]:
                worst = (d, f"{b}:ball@{fa['t'] - off:+.2f}")
    R.add("common", f"all three branches draw the SAME common state (players until {first_react} s, ball until the catch)", worst[0] <= 0.005, f"max diff {worst[0]:.4f} m ({worst[1] or '-'})")
    ce = []
    for b in BRS:
        evs = [e for e in plays[b]["ball"] if (e.get("t1", e.get("to", 0)) <= K3 + off + 1e-6)]
        ce.append(json.dumps(evs, sort_keys=True))
    R.add("common", "ball events identical up to the catch (K3) in every branch", len(set(ce)) == 1, "identical" if len(set(ce)) == 1 else "DIFFER")

    for b in BRS:
        play, dump = plays[b], dumps[b]
        fps, H, F = dump["fps"], dump["heights"], dump["frames"]
        BT = can["branches"][f"zone23_read_{b}"]["timeline_owner_s"]
        at = lambda t: F[min(len(F) - 1, max(0, round((t + off) * fps)))]
        T = lambda f: f["t"] - off
        D = lambda f, i, j: G.dist(pos(f, i), pos(f, j))
        span = lambda t0, t1: [f for f in F if t0 <= T(f) <= t1]
        S = b.upper()

        # 1 roster + fidelity at K3
        R.add(S, "10 players (5 O, 5 X) all tracked for the whole play", len(O) == 5 and len(X) == 5 and set(ids) == set(play["tracks"]) and all(len(f["P"]) == 10 for f in F), f"{len(F)} frames")
        fk = at(K3)
        e0 = max((G.dist(pos(fk, i), can["catch_state_K3"][i]), i) for i in ids)
        R.add(S, f"catch state K3 reproduced within {FIDELITY} m", e0[0] <= FIDELITY, f"max {e0[0]:.3f} m ({e0[1]})")
        if b == "shoot":
            moved = {i: G.dist(can["anchors_brief_catch_state"][i], can["catch_state_K3"][i]) for i in ids}
            moved = {i: d for i, d in moved.items() if d > 1e-6}
            logged = " ".join(json.dumps(c) for c in can["corrections_log"])
            undoc = [i for i in moved if i not in logged]
            R.add("common", "brief table kept at the catch except documented corrections", not undoc, ", ".join(f"{i} {d:.2f} m" for i, d in moved.items()))
        # 2 bounds / motion / collisions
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
                    d = D(f, ids[x], ids[y])
                    if d < g[0]:
                        g = (d, f"{ids[x]}-{ids[y]} at {T(f):+.2f} s")
        R.add(S, f"no bodies overlap (>= {MIN_GAP} m centre to centre)", g[0] >= MIN_GAP, f"min {g[0]:.2f} m ({g[1]})")
        # 3 ball
        fin = next(e for e in play["ball"] if e["type"] in ("shot", "layup"))
        jump, orphan = 0.0, 0
        for fa, fb in zip(F, F[1:]):
            jump = max(jump, G.dist3(ball(fa), ball(fb)) * fps)
            if not fb["h"] and not fb["fl"] and fb["t"] < fin["t0"]:
                orphan += 1
        R.add(S, "ball 3D speed <= 16 m/s frame to frame (no teleports)", jump <= 16, f"max {jump:.1f} m/s")
        R.add(S, "ball always in a hand or in flight until the finish", orphan == 0, f"{orphan} orphan frames")
        # 4 passes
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
            key = f"{b}:{e['from']}->{e['to']}"
            lanes[key] = {"state": st, "closest": mn[0], "clearance_m": round(mn[1][0], 3), "per_defender": {k: round(v[0], 3) for k, v in worst_d.items()}}
            R.add(S, f"pass {e['from']}->{e['to']} clears every reach envelope (OPEN)", st == "OPEN", f"{st}: closest {mn[0]} {mn[1][0]:.2f} m at {mn[1][1]:+.2f} s, ball {mn[1][2]:.2f} m")
            R.add(S, f"pass {e['from']}->{e['to']} never passes through a body", not through, ", ".join(through[:4]) or "ok")
            fa, fb = at(e["t0"] - off), at(e["t1"] - off)
            L = G.dist(pos(fa, e["from"]), pos(fb, e["to"]))
            sp = L / (e["t1"] - e["t0"])
            R.add(S, f"pass {e['from']}->{e['to']} speed 6-14 m/s", 6 <= sp <= 14, f"{sp:.1f} m/s over {L:.2f} m")
        # entry pass window: it goes BETWEEN the top two
        fr = at(can["common"]["timeline_owner_s"]["rel1"])
        R.add(S, "entry pass thrown between X1 and X2 (O4 in the gap, below their line)",
              pos(fr, "X1")[0] < pos(at(K3), "O4")[0] < pos(fr, "X2")[0] and pos(at(K3), "O4")[1] < min(pos(fr, "X1")[1], pos(fr, "X2")[1]),
              f"X1 x {pos(fr, 'X1')[0]:.2f}, O4 x {pos(at(K3), 'O4')[0]:.2f}, X2 x {pos(fr, 'X2')[0]:.2f}")
        R.add(S, "O4 catches at the free-throw line (<= 0.6 m from the nail)", G.dist(pos(at(K3), "O4"), G.NAIL) <= 0.6, f"{G.dist(pos(at(K3), 'O4'), G.NAIL):.2f} m")
        R.add(S, "O4 is stopped (balanced) at the catch (<= 0.3 m/s)", spd(at(K3), "O4") <= 0.3, f"{spd(at(K3), 'O4'):.2f} m/s")

        # 5 branch truth (GATE 2)
        x4_y0 = pos(at(K3), "X4")[1]
        if b == "shoot":
            rel = BT["rel"]
            fl = at(rel)
            x4max = max(pos(f, "X4")[1] for f in F if T(f) >= K3)
            R.add(S, "X4 STAYS LOW (never above y 3.8 m after the catch)", x4max <= 3.8, f"max y {x4max:.2f} m")
            nd = min((D(fl, "O4", x), x) for x in X)
            R.add(S, "the jumper is open at the release (nearest defender >= 1.3 m)", nd[0] >= 1.3, f"{nd[1]} {nd[0]:.2f} m")
            R.add(S, "the top two are late (both >= 1.5 m from O4 at the catch + 0.4 s)", min(D(at(K3 + 0.4), "O4", x) for x in ("X1", "X2")) >= 1.5,
                  f"X1 {D(at(K3 + 0.4), 'O4', 'X1'):.2f} m, X2 {D(at(K3 + 0.4), 'O4', 'X2'):.2f} m")
            R.add(S, "X4 cannot block it: >= 2.0 m from O4 at the release", D(fl, "O4", "X4") >= 2.0, f"{D(fl, 'O4', 'X4'):.2f} m")
            R.add(S, "short jumper from the free-throw line (3.8-5.2 m from the hoop)", 3.8 <= G.dist_to_hoop(pos(fl, "O4")) <= 5.2, f"{G.dist_to_hoop(pos(fl, 'O4')):.2f} m")
            R.add(S, "catch to release 0.5-0.9 s (catch, square, shoot)", 0.5 <= rel - K3 <= 0.9, f"{rel - K3:.2f} s")
        if b in ("dump", "kick"):
            rel = BT["rel"]
            fl = at(rel)
            up = x4_y0 and pos(fl, "X4")[1] - x4_y0
            R.add(S, "X4 STEPS UP to the catch (>= 1.2 m up before the pass)", up >= 1.2, f"+{up:.2f} m (to y {pos(fl, 'X4')[1]:.2f})")
            R.add(S, "X4 takes the jumper away (<= 1.8 m from O4 at the pass)", D(fl, "X4", "O4") <= 1.8, f"{D(fl, 'X4', 'O4'):.2f} m")
        if b == "dump":
            c = BT["catch"]
            fc = at(c)
            R.add(S, "O5 receives BEHIND X4 (closer to the hoop than X4)", G.dist_to_hoop(pos(fc, "O5")) < G.dist_to_hoop(pos(fc, "X4")) - 0.8,
                  f"O5 {G.dist_to_hoop(pos(fc, 'O5')):.2f} / X4 {G.dist_to_hoop(pos(fc, 'X4')):.2f} m from the hoop")
            nd = min((D(fc, "O5", x), x) for x in X)
            R.add(S, "O5 is open at the catch (nearest defender >= 1.4 m)", nd[0] >= 1.4, f"{nd[1]} {nd[0]:.2f} m")
            R.add(S, "X5 stayed home: >= 1.5 m from O5 when the pass is thrown", D(fl, "X5", "O5") >= 1.5, f"{D(fl, 'X5', 'O5'):.2f} m")
            R.add(S, "O5 moves only AFTER X4 commits (onset >= 0.15 s after the catch)",
                  next(T(f) for f in F if T(f) > K3 and spd(f, "O5") > 0.6) >= K3 + 0.15, f"onset {next(T(f) for f in F if T(f) > K3 and spd(f, 'O5') > 0.6):+.2f} s")
            lay = next(e for e in play["ball"] if e["type"] == "layup")
            fl2 = at(lay["t0"] - off)
            R.add(S, "finish released within 1.5 m of the hoop", G.dist_to_hoop(pos(fl2, "O5")) <= 1.5, f"{G.dist_to_hoop(pos(fl2, 'O5')):.2f} m")
            nl = min((D(fl2, "O5", x), x) for x in X)
            R.add(S, "help is late at the release (nearest defender >= 1.0 m)", nl[0] >= 1.0, f"{nl[1]} {nl[0]:.2f} m")
            R.add(S, "right-side finish with the right hand off the glass", lay.get("hand") == 1 and pos(fl2, "O5")[0] > 0, f"hand {lay.get('hand')}, x {pos(fl2, 'O5')[0]:.2f}")
        if b == "kick":
            c, sh = BT["catch"], BT["shot"]
            R.add(S, "X5 COLLAPSES onto O5 (<= 1.0 m from O5 when the kick is thrown)", D(fl, "X5", "O5") <= 1.0, f"{D(fl, 'X5', 'O5'):.2f} m")
            R.add(S, "X5 started inside only after X4 stepped up (cause >= 0.15 s)", next(T(f) for f in F if T(f) > K3 and spd(f, "X5") > 0.6) >= K3 + 0.15,
                  f"onset {next(T(f) for f in F if T(f) > K3 and spd(f, 'X5') > 0.6):+.2f} s")
            fc = at(c)
            nd = min((D(fc, "O2", x), x) for x in X)
            R.add(S, "O2 is open at the catch (nearest defender >= 2.0 m)", nd[0] >= 2.0, f"{nd[1]} {nd[0]:.2f} m")
            fs = at(sh)
            nd2 = min((D(fs, "O2", x), x) for x in X)
            R.add(S, "closeout is late at the release (nearest defender 0.9-2.5 m: contest, no block)", 0.9 <= nd2[0] <= 2.5, f"{nd2[1]} {nd2[0]:.2f} m")
            R.add(S, "O2 shoots from behind the three-point line", G.is_three(pos(fs, "O2")), f"pos {pos(fs, 'O2')[0]:.2f}, {pos(fs, 'O2')[1]:.2f}")
            R.add(S, "catch to release 0.25-0.6 s (catch-and-shoot)", 0.25 <= sh - c <= 0.6, f"{sh - c:.2f} s")
            x2 = D(fc, "X2", "O2")
            R.add(S, "the top defender on that side cannot recover to the corner (>= 4 m at the catch)", x2 >= 4.0, f"X2 {x2:.2f} m")

        # 6 zone behaviour + causes
        frozen = [x for x in X if sum(G.dist(pos(fa, x), pos(fb, x)) for fa, fb in zip(F[::6], F[6::6]) if T(fa) >= K3) < 0.3]
        R.add(S, "no defender is motionless after the catch (each moves >= 0.3 m)", not frozen, ",".join(frozen) or "all move")
        causes = can["branches"][f"zone23_read_{b}"]["defensive_causes"]
        rows_b = {}
        for x in X:
            sp_ = [spd(f, x) for f in F]
            onsets, still = [], 0
            for n, s in enumerate(sp_):
                if s < 0.3:
                    still += 1
                else:
                    if s >= 0.6 and still >= round(0.1 * fps):
                        onsets.append(T(F[n]))
                    if s >= 0.6:
                        still = 0
            rows = []
            for t0 in onsets:
                prev = [cc for cc in causes.get(x, []) if cc["t"] <= t0 - REACT + 1e-6]
                cc = max(prev, key=lambda cc: cc["t"]) if prev else None
                rows.append({"onset": round(t0, 3), "cause": cc["cause"] if cc else None, "reaction": round(t0 - cc["t"], 3) if cc else None})
            rows_b[x] = rows
            R.add(S, f"{x}: every movement onset follows a declared cause by >= {REACT} s", all(r["cause"] for r in rows),
                  "; ".join(f"{r['onset']:+.2f}s <- {r['cause'][:40]} (+{r['reaction']}s)" if r["cause"] else f"{r['onset']:+.2f}s <- NO CAUSE" for r in rows) or "no onsets")
        audit[b] = rows_b

        # 7 truth windows (gate the graphics)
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
        tw = {"two_high_three_low": windows(lambda f: min(pos(f, "X1")[1], pos(f, "X2")[1]) > 6.5 and max(pos(f, x)[1] for x in ("X3", "X4", "X5")) < 4.2),
              "o4_in_gap": windows(lambda f: T(f) >= 0.9 and pos(f, "X1")[0] < pos(f, "O4")[0] < pos(f, "X2")[0] and G.dist(pos(f, "O4"), G.NAIL) <= 0.8),
              "x4_low": windows(lambda f: T(f) >= K3 and pos(f, "X4")[1] <= 3.8),
              "x4_up": windows(lambda f: T(f) >= K3 and pos(f, "X4")[1] >= x4_y0 + 1.0),
              "o5_open": windows(lambda f: T(f) >= K3 and min(D(f, "O5", x) for x in X) >= 1.4 and G.dist_to_hoop(pos(f, "O5")) < G.dist_to_hoop(pos(f, "X4"))),
              "x5_collapsed": windows(lambda f: T(f) >= K3 and D(f, "X5", "O5") <= 1.0),
              "o2_open": windows(lambda f: T(f) >= K3 and min(D(f, "O2", x) for x in X) >= 2.0),
              "o4_open": windows(lambda f: T(f) >= K3 and min(D(f, "O4", x) for x in X) >= 1.3)}
        TW_ALL[b] = tw

    rep = {"passed": sum(r["status"] == "PASS" for r in R.rows), "warnings": R.warn, "failed": R.fail, "verdict": "PASS" if R.fail == 0 else "FAIL",
           "rows": R.rows, "lanes": lanes, "truth_windows_owner_s": TW_ALL, "defensive_audit": audit,
           "limits": {"speed_max": V_MAX, "accel_max": A_MAX, "min_gap": MIN_GAP, "reaction_min_s": REACT}}
    json.dump(rep, open(a.out, "w"), indent=1)
    if a.md:
        L = ["# Tactical validation: The 2-3 Zone Breaker (V6.0)", "", f"Verdict: **{rep['verdict']}** ({rep['passed']} pass, {R.warn} warn, {R.fail} fail).", "",
             "| Section | Check | Status | Value |", "|---|---|---|---|"] + [f"| {r['section']} | {r['check']} | {r['status']} | {r['value']} |" for r in R.rows]
        open(a.md, "w").write("\n".join(L) + "\n")
    print(f"\nVERDICT {rep['verdict']}: {rep['passed']} pass, {R.warn} warn, {R.fail} fail")
    sys.exit(1 if R.fail else 0)


if __name__ == "__main__":
    main()
