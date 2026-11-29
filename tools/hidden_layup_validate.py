#!/usr/bin/env python3
"""E2A tactical validator for THE HIDDEN LAYUP (BLOB box, screen the screener; 2026-11-28).

Checks what the ENGINE draws (frame dump of template/scripts/dump-play-frames.mts, 120 fps) against the canonical
possession tactical/hidden-layup/e2a_hidden_layup.json. Deterministic. Exit code 1 on any FAIL.

  python3 tools/hidden_layup_validate.py --canonical template/tactical/hidden-layup/e2a_hidden_layup.json \
      --play template/tactical/plays/hidden-layup.json --frames frames.json --out report.json [--md report.md]

Sections: roster, fidelity (T0 anchors + K0..K7), bounds, THROW-IN (thrower out of bounds until the release, 5 s, steps
in only after), speed / acceleration, collisions, ball, the pass (3D ball vs reach envelopes, bodies, the backboard),
BOTH screens (stationary, one step / two steps, the defender moves into the screener), both cuts (timing, tight brush,
never through the screener, change of pace), coverage, finish, defensive causes, and the truth windows that gate every
graphic (SCREEN 1 SET, SCREEN 2 SET, X4 DELAYED, O4 OPEN; read 2: X5 HELPS, 5 ROLLS, O5 OPEN). Tolerances are documented engineering limits for this
animation style (configurable at the top), not biomechanical benchmarks.
"""
import argparse, json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import court_geometry as G  # noqa: E402

V_WARN, V_MAX = 6.8, 7.5
A_WARN, A_MAX = 10.0, 14.0
FIDELITY = 0.03
MIN_GAP = 0.5
REACT = 0.15
VISION_HALF = 60.0
STEP_STILL = 1.2        # m centre to centre: one normal step + two half-bodies (stationary defender, outside his vision)
STEP_MOVING = 1.6       # m centre to centre vs a MOVING defender (FIBA: 1 to 2 normal steps, depending on his speed)
SCREEN_STILL = 0.15     # m/s
BOARD = {"x": 0.90, "y": 1.20, "z_low": 2.90}   # FIBA backboard: 1.80 m wide, face 1.20 m from the endline, bottom 2.90 m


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
    fps = dump["fps"]
    H = dump["heights"]
    F = dump["frames"]
    M = can["timeline_owner_s"]
    ids = [p["id"] for p in can["players"]]
    O = [i for i in ids if i[0] == "O"]
    X = [i for i in ids if i[0] == "X"]
    R = Report()
    pos = lambda f, i: (-f["P"][i][0], f["P"][i][1])
    vel = lambda f, i: (-f["P"][i][2], f["P"][i][3])
    spd = lambda f, i: math.hypot(*vel(f, i))
    fdir = lambda f, i: G.engine_heading_to_owner_dir(f["P"][i][4])
    ball = lambda f: (-f["B"][0], f["B"][1], f["B"][2])
    at = lambda t: F[min(len(F) - 1, max(0, round((t + off) * fps)))]
    T = lambda f: f["t"] - off
    D = lambda f, i, j: G.dist(pos(f, i), pos(f, j))
    span = lambda t0, t1: [f for f in F if t0 <= T(f) <= t1]
    rel = M["rel"]

    # 1 roster
    R.add("roster", "10 players: 5 offence, 5 defence, all tracked", len(O) == 5 and len(X) == 5 and set(ids) == set(play["tracks"]), f"{len(O)} O / {len(X)} X")
    R.add("roster", "every defender guards one distinct attacker", sorted(p.get("guards") for p in can["players"] if p["team"] == "X") == sorted(O),
          ",".join(p.get("guards", "?") for p in can["players"] if p["team"] == "X"))

    # 2 fidelity
    f0 = at(0.0)
    e0 = max((G.dist(pos(f0, i), can["anchors_T0"][i]), i) for i in ids)
    R.add("fidelity", f"T0 anchors reproduced within {FIDELITY} m", e0[0] <= FIDELITY, f"max {e0[0]:.3f} m ({e0[1]})")
    moved = {i: G.dist(can["anchors_brief"][i], can["anchors_T0"][i]) for i in ids}
    moved = {i: d for i, d in moved.items() if d > 1e-6}
    logged = " ".join(json.dumps(c) for c in can.get("corrections_log", []))
    R.add("fidelity", "brief T0 anchors kept except documented corrections", all(i in logged for i in moved),
          ", ".join(f"{i} moved {d:.2f} m" for i, d in moved.items()) or "none moved (all ten anchors exactly as in the brief)")
    worst = (0.0, "")
    for k in can["keyframes"]:
        f = at(k["t"])
        for i in ids:
            e = G.dist(pos(f, i), k["players"][i]["pos"])
            if e > worst[0]:
                worst = (e, f"{i}@{k['k']}")
    R.add("fidelity", f"K0..K7 reproduced within {FIDELITY} m (all ten players)", worst[0] <= FIDELITY, f"max {worst[0]:.3f} m ({worst[1]})")

    # 3 bounds (the thrower is exempt until he has released the ball and stepped in)
    oob = sorted({i for f in F for i in ids if i != "O3" and not G.in_bounds(pos(f, i), 0.2)})
    R.add("bounds", "everyone except the thrower in bounds (centre >= 0.2 m inside the lines)", not oob, ",".join(oob) or "ok")

    # 4 throw-in (FIBA art. 17)
    pre = [f for f in F if T(f) <= rel]
    ymax = max(pos(f, "O3")[1] for f in pre)
    R.add("throw-in", "thrower out of bounds until the release (body centre >= 0.30 m behind the endline)", ymax <= -0.30, f"max y {ymax:+.2f} m")
    x3 = abs(pos(f0, "O3")[0])
    R.add("throw-in", "throw-in spot beside the backboard, not directly behind it (|x| > 0.9 m)", x3 > BOARD["x"], f"x {pos(f0, 'O3')[0]:+.2f} m")
    R.add("throw-in", "released within 5 s of the ball being at his disposal (margin >= 0.5 s)", rel <= 4.5, f"release {rel:.2f} s (limit 5.00)")
    holder = [f["h"] for f in pre if T(f) >= 0 and T(f) < rel - 0.02]
    R.add("throw-in", "the ball stays in the thrower's hands until the release", all(h == "O3" for h in holder), f"{sum(h == 'O3' for h in holder)}/{len(holder)} frames")
    stepin = next((T(f) for f in F if pos(f, "O3")[1] >= 0.0), None)
    R.add("throw-in", "the thrower steps onto the court only after the release", stepin is None or stepin > rel, f"first on court {stepin:+.2f} s" if stepin else "stays out")
    xin = min(pos(f, "X3")[1] for f in pre)
    R.add("throw-in", "the thrower's defender stays on the court (y >= 0.2 m)", xin >= 0.2, f"min y {xin:.2f} m")

    # 5 speed / acceleration
    dt = 1.0 / fps
    W = max(1, round(0.05 * fps))
    for i in ids:
        P = [pos(f, i) for f in F]
        Vs = [((P[n + W][0] - P[n - W][0]) / (2 * W * dt), (P[n + W][1] - P[n - W][1]) / (2 * W * dt)) for n in range(W, len(P) - W)]
        vm = max((math.hypot(*v), F[n + W]["t"] - off) for n, v in enumerate(Vs))
        am = max((math.hypot(Vs[n + W][0] - Vs[n - W][0], Vs[n + W][1] - Vs[n - W][1]) / (2 * W * dt), F[n + 2 * W]["t"] - off) for n in range(W, len(Vs) - W))
        R.add("motion", f"{i} top speed <= {V_MAX} m/s", vm[0] <= V_MAX, f"{vm[0]:.2f} m/s at {vm[1]:+.2f} s", warn=vm[0] > V_WARN)
        R.add("motion", f"{i} acceleration <= {A_MAX} m/s^2", am[0] <= A_MAX, f"{am[0]:.1f} m/s^2 at {am[1]:+.2f} s", warn=am[0] > A_WARN)

    # 6 collisions
    g = (99.0, "")
    for f in F[::2]:
        for x in range(len(ids)):
            for y in range(x + 1, len(ids)):
                d = D(f, ids[x], ids[y])
                if d < g[0]:
                    g = (d, f"{ids[x]}-{ids[y]} at {T(f):+.2f} s")
    R.add("collisions", f"no bodies overlap (>= {MIN_GAP} m centre to centre)", g[0] >= MIN_GAP, f"min {g[0]:.2f} m ({g[1]})")

    # 7 ball
    jump, orphan = 0.0, 0
    for fa, fb in zip(F, F[1:]):
        jump = max(jump, G.dist3(ball(fa), ball(fb)) * fps)
        if not fb["h"] and not fb["fl"] and 0 <= T(fb) < M["lay"]:
            orphan += 1
    R.add("ball", "ball 3D speed <= 16 m/s frame to frame (no teleports)", jump <= 16, f"max {jump:.1f} m/s")
    R.add("ball", "ball always in a hand or in flight until the layup", orphan == 0, f"{orphan} orphan frames")

    # 8 the throw-in pass
    lanes = {}
    for e in [e for e in play["ball"] if e["type"] == "pass"]:
        fr = [f for f in F if e["t0"] + 0.02 <= f["t"] <= e["t1"] - 0.02]
        worst, through, board = {}, [], 9.0
        for f in fr:
            b = ball(f)
            for x in X:
                c = G.reach_clearance(b, pos(f, x), fdir(f, x), H[x], G.lunge_after(f["t"] - e["t0"]))
                if x not in worst or c < worst[x][0]:
                    worst[x] = (c, T(f), b[2])
            for i in ids:
                if i not in (e["from"], e["to"]) and G.dist(b, pos(f, i)) < G.BODY_R + G.BALL_R and b[2] < H[i]:
                    through.append(f"{i}@{T(f):+.2f}")
            if abs(b[0]) <= BOARD["x"] + G.BALL_R and abs(b[1] - BOARD["y"]) <= 0.1:
                board = min(board, BOARD["z_low"] - (b[2] + G.BALL_R))
        mn = min(worst.items(), key=lambda kv: kv[1][0])
        st = G.lane_state(mn[1][0])
        key = f"{e['from']}->{e['to']}"
        lanes[key] = {"state": st, "closest": mn[0], "clearance_m": round(mn[1][0], 3), "per_defender": {k: round(v[0], 3) for k, v in worst.items()}}
        R.add("pass", f"pass {key} clears every reach envelope (OPEN)", st == "OPEN", f"{st}: closest {mn[0]} {mn[1][0]:.2f} m at {mn[1][1]:+.2f} s, ball {mn[1][2]:.2f} m")
        R.add("pass", f"pass {key} never passes through a body", not through, ", ".join(through[:4]) or "ok")
        R.add("pass", f"pass {key} passes under the backboard (>= 0.5 m below its lower edge)", board >= 0.5, f"{board:.2f} m below" if board < 9 else "never under the board plane")
        fa, fb = at(e["t0"] - off), at(e["t1"] - off)
        Ln = G.dist(pos(fa, e["from"]), pos(fb, e["to"]))
        sp = Ln / (e["t1"] - e["t0"])
        R.add("pass", f"pass {key} speed 6-14 m/s", 6 <= sp <= 14, f"{sp:.1f} m/s over {Ln:.2f} m")

    # 9 the two screens
    def screen(sc, moving_ok):
        n, s, d = sc["n"], sc["screener"], sc["screened"]
        t_set, t_rel = sc["set_at"], sc["released_at"]
        vs = max(spd(f, s) for f in span(t_set + 0.05, t_rel - 0.05))
        R.add(f"screen{n}", f"{s} is stationary while screen {n} is set (<= {SCREEN_STILL} m/s)", vs <= SCREEN_STILL, f"max {vs:.3f} m/s from {t_set:.2f} to {t_rel:.2f} s")
        fs = at(t_set)
        dset = D(fs, s, d)
        to_s = (pos(fs, s)[0] - pos(fs, d)[0], pos(fs, s)[1] - pos(fs, d)[1])
        ang = G.angle_deg(fdir(fs, d), to_s)
        vd = max(spd(f, d) for f in span(t_set - 0.1, t_set + 0.1))
        need = STEP_MOVING if vd > 0.6 else (STEP_STILL if ang > VISION_HALF else 0.6)
        R.add(f"screen{n}", f"set with legal space from {d} ({'moving' if vd > 0.6 else 'stationary'}, {'outside' if ang > VISION_HALF else 'inside'} his vision: >= {need} m)",
              dset >= need, f"{dset:.2f} m at {t_set:.2f} s; {d} {vd:.2f} m/s, screener at {ang:.0f} deg from his facing")
        win = span(t_set, t_rel)
        dmin = min((D(f, s, d), T(f)) for f in win)
        R.add(f"screen{n}", f"screen {n} is effective: {d} reaches {s}'s body (contact <= 0.65 m)", dmin[0] <= 0.65, f"min {dmin[0]:.2f} m at {dmin[1]:+.2f} s")
        fc = at(dmin[1])
        R.add(f"screen{n}", f"{d} moves into the screener, not the reverse", spd(fc, s) <= SCREEN_STILL and spd(fc, d) > 0.3,
              f"at contact {s} {spd(fc, s):.2f} m/s, {d} {spd(fc, d):.2f} m/s")
        return dmin[1]
    sc1, sc2 = can["screens"]
    c1 = screen(sc1, False)
    c2 = screen(sc2, True)
    R.add("screen-the-screener", "the first screener is the one screened for (O4 sets screen 1, uses screen 2)",
          sc1["screener"] == sc2["for"] == "O4", f"screen 1 by {sc1['screener']}, screen 2 for {sc2['for']}")
    burst4 = next(T(f) for f in F if T(f) >= M["o4_plant"] - 0.2 and spd(f, "O4") > 2.0)
    R.add("screen-the-screener", "screen 2 is set after screen 1 is released and before the cutter uses it (>= 0.15 s before his burst)",
          sc1["released_at"] <= sc2["set_at"] and sc2["set_at"] + 0.15 <= burst4, f"release 1 {sc1['released_at']:.2f}, set 2 {sc2['set_at']:.2f}, O4 burst {burst4:.2f}")

    # 10 the cuts
    def cut(player, screener, t_set, t_plant, t_end, label):
        on = next(T(f) for f in F if T(f) > t_set - 0.3 and T(f) >= t_plant - 0.2 and spd(f, player) > 2.0)
        R.add("cuts", f"{label}: {player} does not burst before the screen is set (+0.15 s)", on >= t_set + 0.15, f"burst onset {on:+.2f} s; set {t_set:.2f}")
        dd = min((D(f, player, screener), T(f)) for f in span(t_plant, t_end))
        R.add("cuts", f"{label}: {player} never passes through {screener} (>= 0.5 m)", dd[0] >= 0.5, f"min {dd[0]:.2f} m at {dd[1]:+.2f} s")
        R.add("cuts", f"{label}: {player} cuts tight off {screener} (brush <= 0.75 m)", dd[0] <= 0.75, f"min {dd[0]:.2f} m")
        vset = max(spd(f, player) for f in span(t_plant - 0.12, t_plant + 0.03))
        vcut = max(spd(f, player) for f in span(t_plant, t_end))
        R.add("cuts", f"{label}: change of pace at the plant (cut >= 2.5x plant speed)", vcut >= 2.5 * max(vset, 0.3), f"plant {vset:.2f} m/s, cut {vcut:.2f} m/s")
    cut("O1", "O4", sc1["set_at"], M["o1_plant"], M["k2"], "exit")
    cut("O4", "O5", sc2["set_at"], M["o4_plant"], M["catch"], "hidden cut")
    bursts = {p: [s for s in play.get("v33extra", {}).get(p, []) if s["k"] == "burst"] for p in ("O1", "O4")}
    R.add("cuts", "a plant / first-step burst at the start of both cuts", all(bursts.values()), ", ".join(f"{p} {b[0]['t'] - off:+.2f} s" for p, b in bursts.items() if b))

    # 11 coverage
    branch = can["coverage"].get("branch", "stay")     # V4: "stay" = read 1 (X5 stays, O4 scores), "help" = read 2 (X5 helps, O5 rolls)
    fc = at(M["catch"])
    sep = D(fc, "X4", "O4")
    if branch == "stay":
        R.add("coverage", "X4 is delayed: >= 1.2 m from O4 at the catch", sep >= 1.2, f"{sep:.2f} m")
    R.add("coverage", "X4 trails (farther from the hoop than O4) at the catch", G.dist_to_hoop(pos(fc, "X4")) > G.dist_to_hoop(pos(fc, "O4")),
          f"X4 {G.dist_to_hoop(pos(fc, 'X4')):.2f} / O4 {G.dist_to_hoop(pos(fc, 'O4')):.2f} m from the hoop")
    show = min(D(f, "X4", "O1") for f in span(1.2, 2.0))
    if can["coverage"].get("x4_show", True):
        R.add("coverage", "X4 shows on O1's exit (the first action draws him: <= 1.6 m from O1)", show <= 1.6, f"min {show:.2f} m")
    else:   # V3 coverage: X4 stays home on O4 through the first action (one scenario, no help on O1)
        home = max(D(f, "X4", "O4") for f in span(M["screen1_set"], M["screen1_release"]))
        R.add("coverage", "X4 stays home: <= 1.4 m from O4 for the whole first screen", home <= 1.4, f"max {home:.2f} m")
        R.add("coverage", "X4 does not help on O1 (>= 1.8 m from O1 while he exits)", show >= 1.8, f"min {show:.2f} m")
        pre2 = max(D(f, "X4", "O4") for f in span(M["screen2_set"] - 0.6, M["screen2_set"]))
        R.add("coverage", "X4 is on O4 before the second screen (<= 1.5 m): the screen, not the help, frees O4", pre2 <= 1.5, f"max {pre2:.2f} m")
    if branch == "stay":
        x5 = max(D(f, "X5", "O5") for f in F if T(f) >= 0)
        R.add("coverage", "X5 never leaves O5 (<= 2.4 m: one hedge step, not a rotation)", x5 <= 2.4, f"max {x5:.2f} m")
        x5r = D(at(M["lay"]), "X5", "O4")
        R.add("coverage", "X5 does not switch onto O4 (>= 1.5 m from him at the release)", x5r >= 1.5, f"{x5r:.2f} m")
        x5p = D(at(M["rel"]), "X5", "O4")
        R.add("coverage", "X5 does not switch onto O4 (>= 1.5 m from him at the throw-in release)", x5p >= 1.5, f"{x5p:.2f} m")
        x5o4 = D(fc, "X5", "O4")
        R.add("coverage", "X5 is too late to take O4 (>= 1.2 m at the catch)", x5o4 >= 1.2, f"{x5o4:.2f} m")
    else:   # read 2: X5 helps on O4's cut, O5 rolls into the space X5 left
        dec = can["coverage"]["decision_owner_s"]
        pre = max(D(f, "X5", "O5") for f in span(0.0, dec))
        R.add("coverage", "X5 is attached to O5 until the decision (<= 1.2 m)", pre <= 1.2, f"max {pre:.2f} m")
        fr = at(M["rel"])
        R.add("coverage", "X5 has left O5 at the throw-in release (>= 2.0 m from O5)", D(fr, "X5", "O5") >= 2.0, f"{D(fr, 'X5', 'O5'):.2f} m")
        R.add("coverage", "X5 takes O4 away at the release (<= 1.0 m from O4)", D(fr, "X5", "O4") <= 1.0, f"{D(fr, 'X5', 'O4'):.2f} m")
        R.add("coverage", "X5 is between O4 and the hoop at the release (closer to the hoop)", G.dist_to_hoop(pos(fr, "X5")) < G.dist_to_hoop(pos(fr, "O4")),
              f"X5 {G.dist_to_hoop(pos(fr, 'X5')):.2f} / O4 {G.dist_to_hoop(pos(fr, 'O4')):.2f} m from the hoop")
        lane4 = min(D(f, "O4", x) for f in span(M["rel"], M["catch"]) for x in ("X4", "X5"))
        R.add("coverage", "O4 is covered while the ball is in the air (X4 or X5 <= 1.0 m)", lane4 <= 1.0, f"min {lane4:.2f} m")
        t_leave = next(T(f) for f in F if T(f) >= dec and D(f, "X5", "O5") >= 1.5)
        t_roll = next(T(f) for f in F if T(f) >= M["screen2_set"] + 0.3 and spd(f, "O5") >= 1.0)
        R.add("coverage", "O5 rolls as X5 commits (roll onset within 0.4 s of X5 leaving him, never before X4's contact)",
              abs(t_roll - t_leave) <= 0.4 and t_roll >= M["x4_contact"], f"X5 leaves {t_leave:+.2f} s, roll {t_roll:+.2f} s, X4 contact {M['x4_contact']:.2f}")
        o5c = min((D(fc, "O5", x), x) for x in X)
        R.add("coverage", "O5 is open at the catch (nearest defender >= 1.5 m)", o5c[0] >= 1.5, f"{o5c[1]} {o5c[0]:.2f} m")
        x5c = D(fc, "X5", "O5")
        R.add("coverage", "X5 recovers but is late (closer than at the release, still >= 1.2 m at the catch)", 1.2 <= x5c < D(fr, "X5", "O5"), f"{x5c:.2f} m")
    t_w1 = next(T(f) for f in F if T(f) > M["o1_brush"] and spd(f, "O1") < 0.2)
    x1 = max(D(f, "X1", "O1") for f in span(t_w1 + 0.3, M["end"]))
    R.add("coverage", "X1 stays with O1 on the wing (<= 1.2 m once he arrives)", x1 <= 1.2, f"max {x1:.2f} m")
    x2 = max(D(f, "X2", "O2") for f in F if T(f) >= 0)
    R.add("coverage", "X2 stays connected to O2 (<= 1.6 m)", x2 <= 1.6, f"max {x2:.2f} m")
    p3 = [D(f, "X3", "O3") for f in span(0.0, rel)]
    R.add("coverage", "X3 guards the thrower from the court (0.9-2.6 m until the pass)", 0.9 <= min(p3) and max(p3) <= 2.6, f"{min(p3):.2f}-{max(p3):.2f} m")
    frozen = [x for x in X if sum(G.dist(pos(fa, x), pos(fb, x)) for fa, fb in zip(F[::6], F[6::6]) if T(fa) >= 0) < 0.3]
    R.add("coverage", "no defender is motionless (each moves >= 0.3 m)", not frozen, ",".join(frozen) or "all move")

    # 12 finish
    lay = next(e for e in play["ball"] if e["type"] == "layup")
    fin = lay["player"]
    fl = at(lay["t0"] - off)
    R.add("finish", f"{fin}'s layup released within 1.5 m of the hoop", G.dist_to_hoop(pos(fl, fin)) <= 1.5, f"{G.dist_to_hoop(pos(fl, fin)):.2f} m")
    nl = min((D(fl, fin, x), x) for x in X)
    R.add("finish", "nearest defender >= 1.0 m at the release (late contest only)", nl[0] >= 1.0, f"{nl[1]} {nl[0]:.2f} m")
    catch = next(e for e in play["ball"] if e["type"] == "pass" and e["to"] == fin)["t1"]
    R.add("finish", "catch to release 0.4-0.9 s (gather + two steps, no dribble)", 0.4 <= lay["t0"] - catch <= 0.9, f"{lay['t0'] - catch:.2f} s")
    if fin == "O4":
        R.add("finish", "left-side finish with the left hand off the glass", lay.get("hand") == -1 and "glass" in lay and pos(fl, "O4")[0] < 0, f"hand {lay.get('hand')}, x {pos(fl, 'O4')[0]:.2f}")
    else:
        R.add("finish", f"{fin} finishes on the right side with the right hand", lay.get("hand") == 1 and pos(fl, fin)[0] > 0, f"hand {lay.get('hand')}, x {pos(fl, fin)[0]:.2f}")

    # 13 defensive causes
    audit = {}
    for x in X:
        sp = [spd(f, x) for f in F]
        onsets, still = [], 0
        for n, s in enumerate(sp):
            if s < 0.3:
                still += 1
            else:
                if s >= 0.6 and still >= round(0.1 * fps):
                    onsets.append(T(F[n]))
                if s >= 0.6:
                    still = 0
        rows = []
        for t0 in onsets:
            prev = [c for c in can["defensive_causes"].get(x, []) if c["t"] <= t0 - REACT + 1e-6]
            c = max(prev, key=lambda c: c["t"]) if prev else None
            rows.append({"onset": round(t0, 3), "cause": c["cause"] if c else None, "reaction": round(t0 - c["t"], 3) if c else None})
        audit[x] = rows
        R.add("causes", f"{x}: every movement onset follows a declared cause by >= {REACT} s", all(r["cause"] for r in rows),
              "; ".join(f"{r['onset']:+.2f}s <- {r['cause']} (+{r['reaction']}s)" if r["cause"] else f"{r['onset']:+.2f}s <- NO CAUSE" for r in rows) or "no onsets")

    # 14 truth windows (gate the graphics)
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
    TW = {"screen1_set": windows(lambda f: sc1["set_at"] <= T(f) <= sc1["released_at"] and G.dist(pos(f, "O4"), sc1["spot"]) <= 0.05 and spd(f, "O4") <= SCREEN_STILL),
          "screen2_set": windows(lambda f: sc2["set_at"] <= T(f) <= sc2["released_at"] and G.dist(pos(f, "O5"), sc2["spot"]) <= 0.05 and spd(f, "O5") <= SCREEN_STILL),
          "x4_delayed": windows(lambda f: M["brush2"] - 0.1 <= T(f) <= M["lay"] and (D(f, "X4", "O5") <= 0.75 or D(f, "X4", "O4") >= 1.2)),
          "o4_open": windows(lambda f: M["brush2"] - 0.1 <= T(f) <= M["lay"] and min(D(f, "O4", x) for x in X) >= 1.0)}
    R.add("truth", "SCREEN 1 SET is true from the set to O1's brush", any(w[0] <= sc1["set_at"] + 0.05 and w[1] >= M["o1_brush"] for w in TW["screen1_set"]), json.dumps(TW["screen1_set"]))
    R.add("truth", "SCREEN 2 SET is true from the set to X4's contact", any(w[0] <= sc2["set_at"] + 0.05 and w[1] >= c2 for w in TW["screen2_set"]), json.dumps(TW["screen2_set"]))
    R.add("truth", "X4 DELAYED is true from the contact to the catch", any(w[0] <= c2 and w[1] >= M["catch"] for w in TW["x4_delayed"]), json.dumps(TW["x4_delayed"]))
    if branch == "stay":
        R.add("truth", "O4 OPEN (every defender >= 1.0 m) at the catch", any(w[0] <= M["catch"] <= w[1] for w in TW["o4_open"]), json.dumps(TW["o4_open"]))
    else:
        TW["x5_help"] = windows(lambda f: T(f) >= can["coverage"]["decision_owner_s"] and T(f) <= M["catch"] and D(f, "X5", "O5") >= 1.5 and D(f, "X5", "O4") <= 1.3)
        TW["o5_roll"] = windows(lambda f: M["screen2_release"] <= T(f) <= M["lay"] and spd(f, "O5") >= 0.8)
        TW["o5_open"] = windows(lambda f: M["screen2_release"] <= T(f) <= M["lay"] and min(D(f, "O5", x) for x in X) >= 1.5)
        R.add("truth", "X5 HELPS is true at the throw-in release", any(w[0] <= M["rel"] <= w[1] for w in TW["x5_help"]), json.dumps(TW["x5_help"]))
        R.add("truth", "5 ROLLS is true from the release of the screen to the catch", any(w[0] <= M["screen2_release"] + 0.15 and w[1] >= M["catch"] - 0.1 for w in TW["o5_roll"]), json.dumps(TW["o5_roll"]))
        R.add("truth", "O5 OPEN (every defender >= 1.5 m) at the catch", any(w[0] <= M["catch"] <= w[1] for w in TW["o5_open"]), json.dumps(TW["o5_open"]))
        R.add("truth", "O4 is NOT open at the throw-in release (the help took him away)", not any(w[0] <= M["rel"] <= w[1] for w in TW["o4_open"]), json.dumps(TW["o4_open"]))

    rep = {"play": play["id"], "passed": sum(r["status"] == "PASS" for r in R.rows), "warnings": R.warn, "failed": R.fail,
           "verdict": "PASS" if R.fail == 0 else "FAIL", "rows": R.rows, "lanes": lanes, "truth_windows_owner_s": TW, "defensive_audit": audit,
           "contacts_owner_s": {"screen1": c1, "screen2": c2},
           "limits": {"speed_max": V_MAX, "accel_max": A_MAX, "step_still_m": STEP_STILL, "step_moving_m": STEP_MOVING, "screen_still_mps": SCREEN_STILL, "reaction_min_s": REACT}}
    json.dump(rep, open(a.out, "w"), indent=1)
    if a.md:
        L = [f"# Tactical validation: {play['id']}", "", f"Verdict: **{rep['verdict']}** ({rep['passed']} pass, {R.warn} warn, {R.fail} fail).", "",
             "| Section | Check | Status | Value |", "|---|---|---|---|"] + [f"| {r['section']} | {r['check']} | {r['status']} | {r['value']} |" for r in R.rows]
        open(a.md, "w").write("\n".join(L) + "\n")
    print(f"\nVERDICT {rep['verdict']}: {rep['passed']} pass, {R.warn} warn, {R.fail} fail")
    sys.exit(1 if R.fail else 0)


if __name__ == "__main__":
    main()
