#!/usr/bin/env python3
"""E2A tactical validator for BASKETBALL IQ "HOW TO BEAT A 1-3-1 ZONE" (owner brief 2026-11-29 22:45Z).

Checks what the ENGINE draws (frame dumps of template/scripts/dump-play-frames.mts, 120 fps) for the two canonical
branches (corner / inside) against tactical/z131iq/e2a_z131iq.json. Deterministic. Exit code 1 on any FAIL.

  python3 tools/z131iq_validate.py --canonical template/tactical/z131iq/e2a_z131iq.json \
      --plays template/tactical/plays --frames <dir with z131iq-{corner,inside}.frames.json> --out report.json [--md report.md]

Brief sections 9-10 and 31: coherent 1-3-1 coverage (rules in the canonical file), ADVANTAGE TIMELINE per read (every
number computed from the dump), physical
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
BRS = ("corner", "inside")
CONTEST_R = 1.2      # a defender within 1.2 m of the shooter at the release contests the shot
CLOSE_V = 6.0        # top closing speed used for "time to contest" (m/s)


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
    K3 = can["common"]["until_owner_s"]   # the decision (fork)
    R = Report()
    plays = {b: json.load(open(os.path.join(a.plays, f"z131iq-{b}.json"))) for b in BRS}
    dumps = {b: json.load(open(os.path.join(a.frames, f"z131iq-{b}.frames.json"))) for b in BRS}
    ids = [p["id"] for p in can["players"]]
    O = [i for i in ids if i[0] == "O"]
    X = [i for i in ids if i[0] == "X"]
    pos = lambda f, i: (-f["P"][i][0], f["P"][i][1])
    vel = lambda f, i: (-f["P"][i][2], f["P"][i][3])
    spd = lambda f, i: math.hypot(*vel(f, i))
    fdir = lambda f, i: G.engine_heading_to_owner_dir(f["P"][i][4])
    ball = lambda f: (-f["B"][0], f["B"][1], f["B"][2])
    TW_ALL, lanes, audit = {}, {}, {}

    # 0 common state identical in both branches up to the decision
    worst = (0.0, "")
    for fa, fb in zip(dumps["corner"]["frames"], dumps["inside"]["frames"]):
        if fa["t"] - off > K3 + 1e-6:
            break
        for i in ids:
            d = G.dist(pos(fa, i), pos(fb, i))
            if d > worst[0]:
                worst = (d, f"{i}@{fa['t'] - off:+.2f}")
        d = G.dist3(ball(fa), ball(fb))
        if d > worst[0]:
            worst = (d, f"ball@{fa['t'] - off:+.2f}")
    R.add("common", f"both branches draw the SAME common state (players and ball) until the decision {K3} s", worst[0] <= 0.015, f"max diff {worst[0]:.4f} m ({worst[1] or '-'})")
    ce = [json.dumps([e for e in plays[b]["ball"] if e.get("t1", e.get("to", 0)) <= K3 + off + 1e-6], sort_keys=True) for b in BRS]
    R.add("common", "ball events identical up to the decision", len(set(ce)) == 1, "identical" if len(set(ce)) == 1 else "DIFFER")
    TL = {}
    for b in BRS:
        play, dump = plays[b], dumps[b]
        fps, H, F = dump["fps"], dump["heights"], dump["frames"]
        BT = can["branches"][f"z131_read_{b}"]["timeline_owner_s"]
        CM = can["common"]["timeline_owner_s"]
        at = lambda t: F[min(len(F) - 1, max(0, round((t + off) * fps)))]
        T = lambda f: f["t"] - off
        D = lambda f, i, j: G.dist(pos(f, i), pos(f, j))
        span = lambda t0, t1: [f for f in F if t0 <= T(f) <= t1]
        S = b.upper()

        # 1 roster + fidelity at K3
        R.add(S, "10 players (5 O, 5 X) all tracked for the whole play", len(O) == 5 and len(X) == 5 and set(ids) == set(play["tracks"]) and all(len(f["P"]) == 10 for f in F), f"{len(F)} frames")
        f0 = at(0.0)
        y = {x: pos(f0, x)[1] for x in X}
        ok131 = y["X1"] > 7.8 and all(4.8 <= y[x] <= 7.0 for x in ("X2", "X3", "X4")) and y["X5"] < 2.6 and pos(f0, "X2")[0] < pos(f0, "X3")[0] < pos(f0, "X4")[0]
        R.add(S, "1-3-1 shape at K0: one top, three across the middle (left-middle-right), one on the baseline", ok131,
              " ".join(f"{x} y{y[x]:.1f}" for x in X))
        R.add(S, "two-guard front vs the one-man top (O1 and O3 on opposite slots)", pos(f0, "O1")[0] < -1.5 and pos(f0, "O3")[0] > 1.5 and min(pos(f0, "O1")[1], pos(f0, "O3")[1]) > 7.5,
              f"O1 {pos(f0, 'O1')}, O3 {pos(f0, 'O3')}")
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
        # 5 coverage rules (one coherent scheme)
        aft = [f for f in F if T(f) >= CM["c1"]]
        x3 = max(D(f, "X3", "O4") for f in aft)
        R.add(S, "X3 never leaves O4 at the high post (<= 1.8 m after the reversal catch)", x3 <= 1.8, f"max {x3:.2f} m")
        rel = BT["rel"]
        wings = min(pos(f, x)[1] for f in F for x in ("X2", "X4") if T(f) <= rel)
        R.add(S, "the wings stay high until the read pass (no corner drop: y >= 4.4 m)", wings >= 4.4, f"min y {wings:.2f} m")
        run_on = next(T(f) for f in F if T(f) > 0.5 and spd(f, "O2") > 0.6)
        run_end = next(T(f) for f in F if T(f) > run_on + 0.5 and spd(f, "O2") < 0.6)
        R.add(S, "O2's baseline run is continuous (left corner to right corner, never below 0.6 m/s on the way)", pos(at(run_on), "O2")[0] < -6 and pos(at(run_end), "O2")[0] > 6,
              f"{run_on:+.2f} s x {pos(at(run_on), 'O2')[0]:.2f} -> {run_end:+.2f} s x {pos(at(run_end), 'O2')[0]:.2f}")
        R.add(S, "O2 runs BEHIND the zone (under every defender, y < X5's y while passing the lane)",
              all(pos(f, "O2")[1] < pos(f, "X5")[1] for f in F if run_on <= T(f) <= run_end and abs(pos(f, "O2")[0]) < 2.45), "ok")
        rv_on = next(T(f) for f in F if T(f) > 0.5 and spd(f, "O2") > 0.6)
        R.add(S, "the run starts with the reversal (within 0.2 s of the reversal pass)", abs(rv_on - CM["rel1"]) <= 0.2, f"run {rv_on:+.2f} s, pass {CM['rel1']:+.2f} s")
        fd = at(K3)
        R.add(S, "DECISION state: X5 between the two threats (O5 and O2 each within 2.2 m of him)", D(fd, "X5", "O5") <= 2.2 and D(fd, "X5", "O2") <= 2.2,
              f"X5-O5 {D(fd, 'X5', 'O5'):.2f} m, X5-O2 {D(fd, 'X5', 'O2'):.2f} m")
        R.add(S, "O5 never stands in O2's running lane (>= 1.2 m)", min(D(f, "O5", "O2") for f in F) >= 1.2, f"min {min(D(f, 'O5', 'O2') for f in F):.2f} m")
        x5_dec = pos(fd, "X5")

        def onset_after(pid, t0, v=0.8):
            return next((T(f) for f in F if T(f) > t0 and spd(f, pid) > v), None)

        def t_contest(f, shooter, x):
            d = D(f, shooter, x)
            return max(0.0, (d - CONTEST_R) / CLOSE_V)
        if b == "corner":
            c, sh = BT["catch"], BT["shot"]
            fp, fc, fs = at(rel), at(c), at(sh)
            R.add(S, "X5 STAYS INSIDE: within 1.5 m of O5 (help stance) when the skip pass is thrown", D(fp, "X5", "O5") <= 1.5, f"{D(fp, 'X5', 'O5'):.2f} m")
            x5go = onset_after("X5", rel, 2.0)
            R.add(S, "X5 closes out only AFTER the pass is thrown (cause >= 0.15 s)", x5go is not None and x5go >= rel + REACT, f"sprint onset {x5go:+.2f} s")
            nd = min((D(fc, "O2", x), x) for x in X)
            R.add(S, "O2 is open at the catch (nearest defender >= 3.0 m)", nd[0] >= 3.0, f"{nd[1]} {nd[0]:.2f} m")
            nd2 = min((D(fs, "O2", x), x) for x in X)
            R.add(S, f"closeout late at the release (nearest defender > {CONTEST_R} m, still closing)", nd2[0] > CONTEST_R and spd(fs, nd2[1]) > 2.0,
                  f"{nd2[1]} {nd2[0]:.2f} m at {spd(fs, nd2[1]):.1f} m/s")
            p = pos(fs, "O2")
            R.add(S, "O2's FEET outside the three-point line at the release (centre >= 0.20 m beyond the corner line)", abs(p[0]) - G.CORNER_X >= 0.20 and G.is_three(p),
                  f"centre x {p[0]:.2f} (corner line {G.CORNER_X}), y {p[1]:.2f}")
            R.add(S, "O2 in bounds with his feet (centre <= 7.15 m from the middle)", abs(p[0]) <= 7.15, f"{abs(p[0]):.2f} m")
            R.add(S, "catch to release 0.25-0.6 s (catch-and-shoot)", 0.25 <= sh - c <= 0.6, f"{sh - c:.2f} s")
            R.add(S, "O2 under control at the catch (<= 1.6 m/s)", spd(fc, "O2") <= 1.6, f"{spd(fc, 'O2'):.2f} m/s")
            TL[b] = {"defense_shift_s": CM["engage"], "o2_run_start_s": round(run_on, 3), "decision_s": K3, "x5_at_decision": [round(v, 2) for v in x5_dec],
                     "pass_release_s": rel, "x5_recovery_onset_s": round(x5go, 3), "catch_s": c,
                     "nearest_at_catch": {"id": nd[1], "m": round(nd[0], 2), "time_to_contest_s": round(t_contest(fc, "O2", nd[1]), 2)},
                     "shot_release_s": sh, "nearest_at_release": {"id": nd2[1], "m": round(nd2[0], 2), "closing_mps": round(spd(fs, nd2[1]), 2)},
                     "x4_at_release_m": round(D(fs, "O2", "X4"), 2), "advantage": f"O2 releases {sh - c:.2f} s after the catch; the nearest defender would need {t_contest(fc, 'O2', nd[1]):.2f} s at {CLOSE_V} m/s to reach contest range"}
        if b == "inside":
            c, lay = BT["catch"], BT["lay"]
            fp, fc, fl = at(rel), at(c), at(lay)
            x5o = onset_after("X5", K3, 1.5)
            R.add(S, "X5 FLIES OUT before the pass (corner closeout started before the release)", x5o is not None and x5o < rel, f"onset {x5o:+.2f} s, pass {rel:+.2f} s")
            R.add(S, "the corner three is taken away (X5 would be <= 1.3 m from O2 at a corner catch 0.7 s after the release)",
                  D(at(rel + 0.7), "X5", "O2") <= 1.3, f"{D(at(rel + 0.7), 'X5', 'O2'):.2f} m")
            o5o = onset_after("O5", K3, 0.6)
            R.add(S, "O5 moves into the space only AFTER X5 leaves (onset >= 0.15 s after X5)", o5o is not None and x5o is not None and o5o >= x5o + REACT - 1e-6,
                  f"X5 {x5o:+.2f} s, O5 {o5o:+.2f} s")
            R.add(S, "X5 has left the interior when the pass is thrown (>= 2.0 m from O5)", D(fp, "X5", "O5") >= 2.0, f"{D(fp, 'X5', 'O5'):.2f} m")
            nd = min((D(fc, "O5", x), x) for x in X)
            R.add(S, "O5 is open at the catch (nearest defender >= 2.0 m)", nd[0] >= 2.0, f"{nd[1]} {nd[0]:.2f} m")
            nl = min((D(fl, "O5", x), x) for x in X)
            R.add(S, "help is late at the release (nearest defender >= 1.2 m)", nl[0] >= 1.2, f"{nl[1]} {nl[0]:.2f} m")
            R.add(S, "finish released within 1.5 m of the hoop", G.dist_to_hoop(pos(fl, "O5")) <= 1.5, f"{G.dist_to_hoop(pos(fl, 'O5')):.2f} m")
            R.add(S, "X3 honours O4 at the catch (<= 1.5 m): the next pass is O4 if he helps", D(fc, "X3", "O4") <= 1.5, f"{D(fc, 'X3', 'O4'):.2f} m")
            TL[b] = {"decision_s": K3, "x5_at_decision": [round(v, 2) for v in x5_dec], "x5_closeout_onset_s": round(x5o, 3), "o5_move_onset_s": round(o5o, 3),
                     "pass_release_s": rel, "x5_to_o5_at_release_m": round(D(fp, "X5", "O5"), 2), "catch_s": c,
                     "nearest_at_catch": {"id": nd[1], "m": round(nd[0], 2)}, "x3_to_o4_at_catch_m": round(D(fc, "X3", "O4"), 2),
                     "x4_to_o5_at_catch_m": round(D(fc, "X4", "O5"), 2), "x2_to_o5_at_catch_m": round(D(fc, "X2", "O5"), 2),
                     "finish_release_s": lay, "nearest_at_release": {"id": nl[1], "m": round(nl[0], 2)}}

        # 6 zone behaviour + causes
        frozen = [x for x in X if sum(G.dist(pos(fa, x), pos(fb, x)) for fa, fb in zip(F[::6], F[6::6]) if T(fa) >= CM["c1"]) < 0.3]
        R.add(S, "no defender is motionless after the reversal catch (each moves >= 0.3 m)", not frozen, ",".join(frozen) or "all move")
        causes = can["branches"][f"z131_read_{b}"]["defensive_causes"]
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
        TW_ALL[b] = {"shape_131": windows(lambda f: pos(f, "X1")[1] > 7.5 and pos(f, "X5")[1] < 2.6 and all(4.4 <= pos(f, x)[1] <= 7.2 for x in ("X2", "X3", "X4"))),
                     "x5_between": windows(lambda f: D(f, "X5", "O5") <= 2.3 and D(f, "X5", "O2") <= 2.3),
                     "x5_inside": windows(lambda f: T(f) >= K3 and D(f, "X5", "O5") <= 1.5),
                     "x5_out": windows(lambda f: T(f) >= K3 and D(f, "X5", "O5") >= 2.0 and pos(f, "X5")[0] > 3.0),
                     "o2_open": windows(lambda f: T(f) >= K3 and min(D(f, "O2", x) for x in X) >= 2.0),
                     "o5_open": windows(lambda f: T(f) >= K3 and min(D(f, "O5", x) for x in X) >= 1.8)}

    rep = {"passed": sum(r["status"] == "PASS" for r in R.rows), "warnings": R.warn, "failed": R.fail, "verdict": "PASS" if R.fail == 0 else "FAIL",
           "rows": R.rows, "lanes": lanes, "truth_windows_owner_s": TW_ALL, "defensive_audit": audit, "advantage_timeline": TL,
           "limits": {"speed_max": V_MAX, "accel_max": A_MAX, "min_gap": MIN_GAP, "reaction_min_s": REACT}}
    json.dump(rep, open(a.out, "w"), indent=1)
    if a.md:
        L = ["# Tactical validation: How to beat a 1-3-1 zone (Basketball IQ)", "", f"Verdict: **{rep['verdict']}** ({rep['passed']} pass, {R.warn} warn, {R.fail} fail).", "",
             "| Section | Check | Status | Value |", "|---|---|---|---|"] + [f"| {r['section']} | {r['check']} | {r['status']} | {r['value']} |" for r in R.rows]
        L += ["", "## Advantage timeline (computed from the dump, owner seconds)", "", "```json", json.dumps(TL, indent=1), "```"]
        open(a.md, "w").write("\n".join(L) + "\n")
    print(f"\nVERDICT {rep['verdict']}: {rep['passed']} pass, {R.warn} warn, {R.fail} fail")
    sys.exit(1 if R.fail else 0)


if __name__ == "__main__":
    main()
