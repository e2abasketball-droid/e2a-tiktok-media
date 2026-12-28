#!/usr/bin/env python3
"""E2A tactical validator for BASKETBALL IQ "HOW TO BEAT A 3-2 ZONE" V5.0 (owner brief 2026-11-30 11:03Z).

Checks what the ENGINE draws (frame dump of template/scripts/dump-play-frames.mts, 120 fps) for the canonical play
E2A_ZONE_32_HIGH_POST_CUT (template/tactical/zone32iq/E2A_ZONE_32_HIGH_POST_CUT.json). Deterministic; exit 1 on FAIL.

  python3 tools/zone32iq_validate.py --canonical template/tactical/zone32iq/E2A_ZONE_32_HIGH_POST_CUT.json \
      --play template/tactical/plays/zone32iq.json --frames zone32iq.frames.json --out report.json [--md report.md]

Brief parts 7-9 and 33: coherent 3-2 coverage, physical continuity (ten players, bounds, speed, acceleration, collisions,
ball continuity, passes clear every reach envelope and never cross a body), the high-post catch beats X1, the helper is
CHOSEN BY THE SIMULATION (first defender who attacks O5 after the catch), the cut is timed to the commitment, the
passing lane is MEASURED open (PASSING_LANE_OPEN), the cutter is open at the catch and the help is late at the release,
defensive causes (every defender movement follows a declared cause by >= 0.15 s, nobody frozen), event timeline with the
brief's names, and truth windows that gate every graphic.
"""
import argparse, json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import court_geometry as G  # noqa: E402

V_WARN, V_MAX = 6.8, 7.5
A_WARN, A_MAX = 10.0, 14.0
MIN_GAP = 0.5
REACT = 0.15
LANE_OPEN_M = 0.9     # passing lane "open": every defender centre >= 0.9 m from the O5 -> O4 segment
CATCH_OPEN_M = 2.0
RELEASE_OPEN_M = 1.0
TAKEOFF_BEFORE_RELEASE = 0.258   # V4 running layup: take-off = layup t0 + 0.035 - sqrt(2 * 0.42 / 9.81)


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
    can = json.load(open(a.canonical))
    play = json.load(open(a.play))
    dump = json.load(open(a.frames))
    off = can["coordinates"]["engine_offset_s"]
    M = can["timeline_owner_s"]
    R = Report()
    ids = [p["id"] for p in can["players"]]
    O = [i for i in ids if i[0] == "O"]
    X = [i for i in ids if i[0] == "X"]
    pos = lambda f, i: (-f["P"][i][0], f["P"][i][1])
    vel = lambda f, i: (-f["P"][i][2], f["P"][i][3])
    spd = lambda f, i: math.hypot(*vel(f, i))
    fdir = lambda f, i: G.engine_heading_to_owner_dir(f["P"][i][4])
    ball = lambda f: (-f["B"][0], f["B"][1], f["B"][2])
    fps, H, F = dump["fps"], dump["heights"], dump["frames"]
    at = lambda t: F[min(len(F) - 1, max(0, round((t + off) * fps)))]
    T = lambda f: f["t"] - off
    Dd = lambda f, i, j: G.dist(pos(f, i), pos(f, j))
    S = "PLAY"
    lanes = {}

    # 1 roster + shape
    R.add(S, "10 players (5 O, 5 X) tracked for the whole play", len(O) == 5 and len(X) == 5 and set(ids) == set(play["tracks"]) and all(len(f["P"]) == 10 for f in F), f"{len(F)} frames")
    f0 = at(0.0)
    p0 = {x: pos(f0, x) for x in X}
    shape = (p0["X1"][1] > 7.3 and abs(p0["X1"][0]) < 1.5 and p0["X2"][0] < -2.0 and p0["X3"][0] > 2.0
             and all(4.6 <= p0[x][1] <= 6.8 for x in ("X2", "X3")) and all(p0[x][1] < 3.3 for x in ("X4", "X5"))
             and p0["X4"][0] < -1.0 and p0["X5"][0] > 1.0)
    R.add(S, "3-2 shape at START_ALIGNMENT: X1 top, X2 upper left, X3 upper right, X4 lower left, X5 lower right", shape,
          " ".join(f"{x}({p0[x][0]:.1f},{p0[x][1]:.1f})" for x in X))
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
                d = Dd(f, ids[x], ids[y])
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
        key = f"{e['from']}->{e['to']}"
        lanes[key] = {"state": st, "closest": mn[0], "clearance_m": round(mn[1][0], 3), "per_defender": {k: round(v[0], 3) for k, v in worst_d.items()}}
        R.add(S, f"pass {key} clears every reach envelope (OPEN)", st == "OPEN", f"{st}: closest {mn[0]} {mn[1][0]:.2f} m at {mn[1][1]:+.2f} s, ball {mn[1][2]:.2f} m")
        R.add(S, f"pass {key} never passes through a body", not through, ", ".join(through[:4]) or "ok")
        fa, fb = at(e["t0"] - off), at(e["t1"] - off)
        L = G.dist(pos(fa, e["from"]), pos(fb, e["to"]))
        sp = L / (e["t1"] - e["t0"])
        R.add(S, f"pass {key} speed 6-14 m/s", 6 <= sp <= 14, f"{sp:.1f} m/s over {L:.2f} m")

    def onset_after(pid, t0, v=0.8):
        return next((T(f) for f in F if T(f) > t0 and spd(f, pid) > v), None)

    # 5 coverage (one coherent 3-2 scheme)
    c1, c2, rel2, rel3, c3, lay = M["c1"], M["c2"], M["rel2"], M["rel3"], M["c3"], M["lay"]
    fr1, fr2, fc2 = at(M["rel1"]), at(rel2), at(c2)
    R.add(S, "X1 sags onto the high post (y drops >= 0.5 m between the first pass and the high-low pass)", pos(fr1, "X1")[1] - pos(at(rel3), "X1")[1] >= 0.5,
          f"y {pos(fr1, 'X1')[1]:.2f} -> {pos(at(rel3), 'X1')[1]:.2f}")
    R.add(S, "the catch BEATS X1: X1 still above O5 (y + 0.5 m) and >= 0.8 m away at the high-post catch",
          pos(fc2, "X1")[1] >= pos(fc2, "O5")[1] + 0.5 and Dd(fc2, "X1", "O5") >= 0.8, f"X1 y {pos(fc2, 'X1')[1]:.2f} vs O5 y {pos(fc2, 'O5')[1]:.2f}, {Dd(fc2, 'X1', 'O5'):.2f} m")
    x5mid = min(abs(pos(f, "X5")[0]) for f in F if M["c1"] <= T(f) <= c2)
    R.add(S, "X5 (weak-side low) slides to the middle of the lane before the high-post catch (|x| <= 1.0 m)", x5mid <= 1.0, f"min |x| {x5mid:.2f} m")
    x3 = max(Dd(f, "X3", "O3") for f in F if T(f) >= 0)
    R.add(S, "X3 stays with the weak-side shooter O3 (<= 2.4 m all play): O3 occupies a real defender", x3 <= 2.4, f"max {x3:.2f} m")
    x4 = max(Dd(f, "X4", "O1") for f in F if T(f) >= 3.2)
    R.add(S, "X4 goes with O1 to the ball-side corner (<= 2.0 m once O1 arrives): the overload occupies him", x4 <= 2.0, f"max {x4:.2f} m")
    lanepos = (0.0, 0.0)
    o5_hp = pos(fc2, "O5")
    R.add(S, "O5 catches at the high post (free-throw line area: |x| <= 1.6, 5.2 <= y <= 6.6)", abs(o5_hp[0]) <= 1.6 and 5.2 <= o5_hp[1] <= 6.6, f"({o5_hp[0]:.2f}, {o5_hp[1]:.2f})")
    fl0 = onset_after("O5", 0.0, 0.6)
    R.add(S, "O5 FLASHES (moves >= 3 m from the block to the catch, not a stationary passer)", G.dist(pos(at(0.0), "O5"), o5_hp) >= 3.0,
          f"{G.dist(pos(at(0.0), 'O5'), o5_hp):.2f} m, onset {fl0:+.2f} s")
    # threat: O5 faces the rim after the catch
    ft = at(M["threat"] + 0.15)
    hv = (G.HOOP[0] - pos(ft, "O5")[0], G.HOOP[1] - pos(ft, "O5")[1])
    ang = G.angle_deg(fdir(ft, "O5"), hv)
    R.add(S, "HIGH_POST_THREAT: O5 squared to the rim (facing within 35 deg) within 4.7 m of the hoop", ang <= 35 and G.dist_to_hoop(pos(ft, "O5")) <= 4.7,
          f"{ang:.0f} deg, {G.dist_to_hoop(pos(ft, 'O5')):.2f} m")
    # helper chosen by the simulation: first defender whose distance to O5 shrinks fast after the catch
    helper, h_on = None, None
    for f in F:
        if T(f) <= c2:
            continue
        for x in X:
            vx, vy = vel(f, x)
            px, py = pos(f, x)
            ox, oy = pos(f, "O5")
            d = math.hypot(ox - px, oy - py) or 1
            closing = (vx * (ox - px) + vy * (oy - py)) / d
            if closing > 1.2 and x != "X1":
                helper, h_on = x, T(f)
                break
        if helper:
            break
    R.add(S, "DEFENDER_HELP_COMMIT: the simulation's helper is a LOW defender (first to attack O5 after the catch, X1 excluded: he trails)",
          helper in ("X4", "X5"), f"{helper} at {h_on:+.2f} s" if helper else "none")
    hx = helper or "X5"
    R.add(S, f"{hx} commits only AFTER the catch (cause >= {REACT} s)", h_on is not None and h_on >= c2 + REACT, f"onset {h_on:+.2f} s, catch {c2:+.2f} s")
    gain = Dd(fc2, hx, "O5") - Dd(at(rel3), hx, "O5")
    R.add(S, f"{hx} REALLY commits (closes >= 1.5 m toward O5 before the high-low pass)", gain >= 1.5, f"{gain:.2f} m")
    cut_on = onset_after("O4", c2, 0.6)
    R.add(S, "BASELINE_CUT is timed to the commitment (O4 starts 0.05-0.5 s after the helper)", cut_on is not None and h_on is not None and 0.05 <= cut_on - h_on <= 0.5,
          f"helper {h_on:+.2f} s, cut {cut_on:+.2f} s")
    R.add(S, "O4 cuts BEHIND the help (along the baseline, y <= 1.8 m, while the helper is above y 3.0 at the pass)",
          max(pos(f, "O4")[1] for f in F if cut_on <= T(f) <= c3) <= 1.8 and pos(at(rel3), hx)[1] >= 3.0,
          f"O4 max y {max(pos(f, 'O4')[1] for f in F if cut_on <= T(f) <= c3):.2f}, {hx} y {pos(at(rel3), hx)[1]:.2f}")
    # PASSING_LANE_OPEN: first frame after the commitment where the O5 -> O4 segment clears every defender by LANE_OPEN_M
    lane_open = None
    for f in F:
        if T(f) < max(h_on, cut_on) or T(f) > c3 or pos(f, hx)[1] < 3.0:
            continue
        clr = min(G.seg_point(pos(f, "O5"), pos(f, "O4"), pos(f, x))[2] for x in X if G.seg_point(pos(f, "O5"), pos(f, "O4"), pos(f, x))[1] > 0.02)
        if clr >= LANE_OPEN_M:
            lane_open = T(f)
            break
    R.add(S, f"PASSING_LANE_OPEN measured (segment O5->O4 clear of every defender by >= {LANE_OPEN_M} m) BEFORE the release",
          lane_open is not None and lane_open <= rel3, f"open {lane_open:+.2f} s, release {rel3:+.2f} s" if lane_open is not None else "never")
    clr_rel = min((G.seg_point(pos(at(rel3), "O5"), pos(at(rel3), "O4"), pos(at(rel3), x))[2], x) for x in X
                  if G.seg_point(pos(at(rel3), "O5"), pos(at(rel3), "O4"), pos(at(rel3), x))[1] > 0.02)   # defenders behind the passer cannot cut a pass forward
    R.add(S, "the lane is still open at the release", clr_rel[0] >= LANE_OPEN_M, f"{clr_rel[1]} {clr_rel[0]:.2f} m")
    rec = next((T(f) for f in F if T(f) > rel3 and vel(f, hx)[1] < -1.0), None)   # turns back toward the rim
    turn_ok = rec is not None and rec >= rel3 + REACT
    R.add(S, f"{hx} turns back to the rim only after the pass (cause >= {REACT} s)", turn_ok, f"{rec:+.2f} s" if rec else "none")
    fc3 = at(c3)
    nd = min((Dd(fc3, "O4", x), x) for x in X)
    R.add(S, f"O4 open at the catch (nearest defender >= {CATCH_OPEN_M} m)", nd[0] >= CATCH_OPEN_M, f"{nd[1]} {nd[0]:.2f} m")
    R.add(S, "catch to layup >= 0.65 s (legal 1-2 gather after the catch, Motion V4 lesson)", lay - c3 >= 0.65, f"{lay - c3:.2f} s")
    # release: first frame after the layup start where the ball leaves O4's hands
    rel_t = next((T(f) for f in F if T(f) >= lay - 0.2 and not f["h"]), lay)
    fl = at(rel_t)
    nl = min((Dd(fl, "O4", x), x) for x in X)
    q = pos(fl, "O4")
    between = G.seg_point(q, G.HOOP[:2], pos(fl, nl[1]))[2] < 0.5 and G.dist_to_hoop(pos(fl, nl[1])) < G.dist_to_hoop(q)
    R.add(S, f"help is late at the release (nearest defender >= {RELEASE_OPEN_M} m and NOT between O4 and the rim)", nl[0] >= RELEASE_OPEN_M and not between,
          f"{nl[1]} {nl[0]:.2f} m, between={between}")
    R.add(S, "layup released within 1.5 m of the hoop (no dunk: layup event, hand 1, H 0.42)", G.dist_to_hoop(q) <= 1.5 and fin["type"] == "layup", f"{G.dist_to_hoop(q):.2f} m")
    thr = next((T(f) for f in F if T(f) > rel_t and G.dist3(ball(f), G.HOOP) < 0.12), None)

    # 6 zone behaviour + causes
    frozen = [x for x in X if sum(G.dist(pos(fa, x), pos(fb, x)) for fa, fb in zip(F[::6], F[6::6]) if T(fa) >= M["rel1"]) < 0.3]
    R.add(S, "no defender is motionless after the first pass (each moves >= 0.3 m)", not frozen, ",".join(frozen) or "all move")
    causes = can["defensive_causes"]
    audit = {}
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
        audit[x] = rows
        R.add(S, f"{x}: every movement onset follows a declared cause by >= {REACT} s", all(r["cause"] for r in rows),
              "; ".join(f"{r['onset']:+.2f}s <- {r['cause'][:40]} (+{r['reaction']}s)" if r["cause"] else f"{r['onset']:+.2f}s <- NO CAUSE" for r in rows) or "no onsets")

    # 7 event timeline (brief part 8), owner seconds; measured where the brief asks to measure
    ev = {"START_ALIGNMENT": 0.0, "FIRST_PASS_RELEASE": M["rel1"], "FIRST_PASS_CATCH": c1, "HIGH_POST_FLASH_START": round(fl0, 3) if fl0 else None,
          "HIGH_POST_CATCH": c2, "HIGH_POST_THREAT": M["threat"], "DEFENDER_HELP_COMMIT": round(h_on, 3) if h_on else None,
          "BASELINE_CUT_START": round(cut_on, 3) if cut_on else None, "PASSING_LANE_OPEN": round(lane_open, 3) if lane_open is not None else None,
          "HIGH_LOW_PASS_RELEASE": rel3, "CUTTER_CATCH": c3, "LAYUP_TAKEOFF": round(lay - TAKEOFF_BEFORE_RELEASE + 0.035, 3),
          "SHOT_RELEASE": round(rel_t, 3), "BALL_THROUGH_RIM": round(thr, 3) if thr else M["make"], "PLAY_END": M["end"]}
    order = list(ev.values())
    R.add(S, "event timeline complete and in order (15 brief events; the flash may start while the first pass is in the air)", all(v is not None for v in order) and all(order[i] <= order[i + 1] + 1e-6 for i in range(len(order) - 1) if i not in (2, 5, 6)),
          " ".join(f"{k}={v}" for k, v in ev.items()))
    adv = {"helper": hx, "helper_onset_s": ev["DEFENDER_HELP_COMMIT"], "helper_gain_toward_O5_m": round(gain, 2),
           "lane_open_s": ev["PASSING_LANE_OPEN"], "lane_clearance_at_release_m": round(clr_rel[0], 2), "lane_closest_at_release": clr_rel[1],
           "nearest_at_catch": {"id": nd[1], "m": round(nd[0], 2)}, "nearest_at_release": {"id": nl[1], "m": round(nl[0], 2)},
           "helper_to_O4_at_catch_m": round(Dd(fc3, "O4", hx), 2), "X3_to_O4_at_catch_m": round(Dd(fc3, "O4", "X3"), 2),
           "X4_to_O4_at_catch_m": round(Dd(fc3, "O4", "X4"), 2), "x1_to_O5_at_hp_catch_m": round(Dd(fc2, "X1", "O5"), 2),
           "advantage": f"{hx} commits {gain:.2f} m toward O5; the lane opens at {lane_open:+.2f} s; O4 catches {nd[0]:.2f} m from the nearest defender ({nd[1]}) and releases {nl[0]:.2f} m from {nl[1]}" if lane_open is not None else "no lane"}

    # 8 truth windows (gate the graphics)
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
    SPACE = (1.2, 1.5)
    TW = {"shape_32": windows(lambda f: pos(f, "X1")[1] > 6.6 and all(pos(f, x)[1] < 3.4 for x in ("X4", "X5")) and pos(f, "X2")[0] < -2 and pos(f, "X3")[0] > 2 and T(f) <= c2),
          "o5_flash": windows(lambda f: fl0 is not None and fl0 <= T(f) <= c2),
          "hp_catch": windows(lambda f: c2 <= T(f) <= rel3 and Dd(f, "O5", "X1") >= 0.7),
          "help_commit": windows(lambda f: h_on is not None and T(f) >= h_on and T(f) <= c3 and pos(f, hx)[1] >= pos(at(h_on), hx)[1] + 0.3),
          "space_open": windows(lambda f: h_on is not None and T(f) >= h_on and min(G.dist(pos(f, x), SPACE) for x in X) >= 2.0 and T(f) <= c3 + 0.1),
          "lane_open": windows(lambda f: lane_open is not None and lane_open <= T(f) <= rel3 + 0.6 and T(f) >= h_on and min(G.seg_point(pos(f, "O5"), pos(f, "O4"), pos(f, x))[2] for x in X) >= LANE_OPEN_M),
          "o4_open": windows(lambda f: T(f) >= cut_on and min(Dd(f, "O4", x) for x in X) >= 1.5)}

    rep = {"passed": sum(r["status"] == "PASS" for r in R.rows), "warnings": R.warn, "failed": R.fail, "verdict": "PASS" if R.fail == 0 else "FAIL",
           "rows": R.rows, "lanes": lanes, "events_owner_s": ev, "advantage": adv, "truth_windows_owner_s": TW, "defensive_audit": audit,
           "limits": {"speed_max": V_MAX, "accel_max": A_MAX, "min_gap": MIN_GAP, "reaction_min_s": REACT, "lane_open_m": LANE_OPEN_M,
                      "catch_open_m": CATCH_OPEN_M, "release_open_m": RELEASE_OPEN_M}}
    json.dump(rep, open(a.out, "w"), indent=1)
    if a.md:
        L = ["# Tactical validation: How to beat a 3-2 zone (Basketball IQ V5.0)", "", f"Verdict: **{rep['verdict']}** ({rep['passed']} pass, {R.warn} warn, {R.fail} fail).", "",
             "| Section | Check | Status | Value |", "|---|---|---|---|"] + [f"| {r['section']} | {r['check']} | {r['status']} | {r['value']} |" for r in R.rows]
        L += ["", "## Event timeline (owner seconds, measured from the engine dump where marked in the brief)", "", "```json", json.dumps(ev, indent=1), "```",
              "", "## Advantage", "", "```json", json.dumps(adv, indent=1), "```"]
        open(a.md, "w").write("\n".join(L) + "\n")
    print(f"\nVERDICT {rep['verdict']}: {rep['passed']} pass, {R.warn} warn, {R.fail} fail")
    sys.exit(1 if R.fail else 0)


if __name__ == "__main__":
    main()
