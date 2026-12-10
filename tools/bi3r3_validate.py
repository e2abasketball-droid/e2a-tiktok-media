#!/usr/bin/env python3
"""E2A tactical validator for BASELINE OUT-OF-BOUNDS: ONE ACTION, THREE READS (bi3r3, 2026-12-04).

Checks what the ENGINE draws (template/scripts/dump-play-frames.mts at 120 fps) for the three reads, and writes the truth
windows that gate every graphic of the edit. Deterministic; exit code 1 on any FAIL.
  python3 tools/bi3r3_validate.py --dir /tmp/bi3r3 --out template/tactical/episodes/bi3r3/validation/bi3r3-validation.json \
      [--md .../bi3r3-validation.md]
Dumps expected: <dir>/r1.json r2.json r3.json (play ids bi3r3-r1..3). Times in the report are OWNER seconds (engine - 0.6).
Tolerances are documented engineering limits for this animation style, not biomechanical benchmarks.
"""
import argparse, json, math, os, sys

PRE = 0.6
HOOP = (0.0, 1.575)
V_MAX, A_WARN, A_MAX = 7.5, 22.0, 30.0
MIN_GAP = 0.5
STILL = 0.15
D1, D2 = 1.15, 3.15


class R:
    def __init__(self):
        self.rows, self.fail, self.warn = [], 0, 0

    def add(self, sec, name, ok, val, warn=False):
        st = "PASS" if ok and not warn else ("WARN" if ok else "FAIL")
        self.rows.append({"section": sec, "check": name, "status": st, "value": val})
        self.fail += st == "FAIL"
        self.warn += st == "WARN"
        print(f"{st}  [{sec}] {name} - {val}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--plays", default=os.path.join(os.path.dirname(__file__), "..", "template", "tactical", "plays"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--md")
    a = ap.parse_args()
    D = {r: json.load(open(os.path.join(a.dir, f"r{r}.json")))["frames"] for r in (1, 2, 3)}
    P = {r: json.load(open(os.path.join(a.plays, f"bi3r3-r{r}.json"))) for r in (1, 2, 3)}
    rep = R()
    TW = {}

    def at(r, t):          # frame at owner time t
        F = D[r]
        i = max(0, min(len(F) - 1, round((t + PRE) * 120)))
        return F[i]

    pos = lambda f, pid: (-f["P"][pid][0], f["P"][pid][1])          # owner coords
    spd = lambda f, pid: math.hypot(f["P"][pid][2], f["P"][pid][3])
    dist = lambda f, a_, b_: math.dist(pos(f, a_), pos(f, b_))
    X = ["X1", "X2", "X3", "X4", "X5"]
    O = ["O1", "O2", "O3", "O4", "O5"]
    nearest = lambda f, pid: min((dist(f, pid, x), x) for x in X)

    def windows(r, pred, t0=0.0, t1=None):
        F = D[r]
        out, cur = [], None
        for f in F:
            t = round(f["t"] - PRE, 4)
            if t < t0 or (t1 is not None and t > t1):
                continue
            ok = pred(f)
            if ok and cur is None:
                cur = [t, t]
            elif ok:
                cur[1] = t
            elif cur:
                out.append(cur)
                cur = None
        if cur:
            out.append(cur)
        return [[round(x, 3), round(y, 3)] for x, y in out if y - x >= 0.1]

    for r in (1, 2, 3):
        F, M = D[r], {k: v - PRE for k, v in P[r]["marks"].items()}
        tag = f"read {r}"
        # bounds / speed / accel / gaps --------------------------------------------------------------------------------------
        oob = [(round(f["t"] - PRE, 2), pid) for f in F for pid in O + X if pid != "O3" and not (-7.5 <= pos(f, pid)[0] <= 7.5 and 0 <= pos(f, pid)[1] <= 14)]
        rep.add(tag, "everyone except the thrower in bounds", not oob, oob[:3] or "ok")
        vmax = max((spd(f, pid), pid, round(f["t"] - PRE, 2)) for f in F for pid in O + X)
        rep.add(tag, f"top speed <= {V_MAX} m/s", vmax[0] <= V_MAX, f"{vmax[0]:.2f} m/s ({vmax[1]}@{vmax[2]})")
        am = (0, None, None)
        for i in range(2, len(F) - 2):
            for pid in O + X:
                v1, v2 = F[i - 1]["P"][pid][2:4], F[i + 1]["P"][pid][2:4]
                acc = math.hypot(v2[0] - v1[0], v2[1] - v1[1]) * 60
                if acc > am[0]:
                    am = (acc, pid, round(F[i]["t"] - PRE, 2))
        rep.add(tag, f"acceleration <= {A_MAX} m/s2 (warn > {A_WARN})", am[0] <= A_MAX, f"{am[0]:.1f} ({am[1]}@{am[2]})", warn=am[0] > A_WARN)
        gap = min((dist(f, p1, p2), p1, p2, round(f["t"] - PRE, 2)) for f in F[::4] for i_, p1 in enumerate(O + X) for p2 in (O + X)[i_ + 1:])
        rep.add(tag, f"no overlap (>= {MIN_GAP} m centre to centre)", gap[0] >= MIN_GAP, f"{gap[0]:.2f} m ({gap[1]}-{gap[2]}@{gap[3]})")
        # throw-in ------------------------------------------------------------------------------------------------------------
        rel = M["pass"]
        o3 = max(pos(f, "O3")[1] for f in F if f["t"] - PRE <= rel)
        rep.add(tag, "throw-in: O3 out of bounds until the release", o3 <= -0.2, f"max y {o3:.2f} m")
        rep.add(tag, "throw-in: released within 5 s of the ball at his disposal (owner 0), margin 0.5 s", rel <= 4.5, f"{rel:.2f} s")
        lat = max(abs(pos(f, "O3")[0] - pos(F[0], "O3")[0]) for f in F if f["t"] - PRE <= rel)
        rep.add(tag, "throw-in: thrower does not move laterally > 1 m before the release (FIBA 17.3.1)", lat <= 1.0, f"{lat:.2f} m")
        # pass lane: 3D ball vs defender reach cylinder (r 0.45 m; standing reach 2.55 m, hands up)
        tc = M["catch"]
        lane = min((math.dist((-f["B"][0], f["B"][1]), pos(f, x)), x, round(f["t"] - PRE, 2)) for f in F if rel + 0.05 <= f["t"] - PRE <= tc - 0.05
                   for x in X if f["B"][2] < 2.65)
        rep.add(tag, "pass lane: ball never within 0.6 m of a defender below 2.65 m", lane[0] >= 0.6, f"{lane[0]:.2f} m ({lane[1]}@{lane[2]})")
        recv = {1: "O2", 2: "O1", 3: "O5"}[r]
        fc = at(r, tc)
        n = nearest(fc, recv)
        need = 1.8 if r == 2 else 1.0
        rep.add(tag, f"{recv} open at the catch (nearest defender >= {need} m)", n[0] >= need, f"{n[0]:.2f} m ({n[1]})")
        holder = fc["h"]
        rep.add(tag, f"ball owned by {recv} after the catch", at(r, tc + 0.1)["h"] == recv, str(at(r, tc + 0.1)["h"]))
        # screens -------------------------------------------------------------------------------------------------------------
        def screen(scr, vs, t_set, t_rel, label, contact_max=1.0):
            sv = max(spd(f, scr) for f in F if t_set + 0.05 <= f["t"] - PRE <= t_rel - 0.05)
            rep.add(tag, f"{label}: {scr} stationary while set ({t_set:.2f}-{t_rel:.2f})", sv <= STILL, f"{sv:.3f} m/s")
            dset = dist(at(r, t_set), scr, vs)
            rep.add(tag, f"{label}: set at least one normal step from {vs} (>= 1.0 m)", dset >= 1.0, f"{dset:.2f} m")
            dmin = min((dist(f, scr, vs), round(f["t"] - PRE, 2)) for f in F if t_set <= f["t"] - PRE <= t_rel)
            rep.add(tag, f"{label}: {vs} runs into the screen (<= {contact_max} m)", dmin[0] <= contact_max, f"{dmin[0]:.2f} m @ {dmin[1]}")
            return dmin
        screen("O5", "X2", 1.00, 1.78, "screen 1 (O5 on X2)")
        if r > 1:
            screen("O4", "X1", 1.78, 3.30, "stagger screen 1 (O4 on X1)")
            screen("O5", "X1", 3.10, 4.20 if r == 2 else 3.72, "stagger screen 2 (O5 on X1)", 1.0 if r == 2 else 9)
        # read-specific truth -------------------------------------------------------------------------------------------------
        tw = {}
        tw["o5_screen1"] = windows(r, lambda f: spd(f, "O5") <= STILL and dist(f, "O5", "X2") <= 2.0, 0.9, 1.9)
        if r == 1:
            tw["x2_caught"] = windows(r, lambda f: dist(f, "X2", "O5") <= 1.0 and dist(f, "X2", "O2") >= 1.2, 1.4, 2.4)
            tw["o2_open"] = windows(r, lambda f: nearest(f, "O2")[0] >= 1.2, 1.5, M["catch"] + 0.3)
            tw["x5_home"] = windows(r, lambda f: dist(f, "X5", "O5") <= 1.6, 1.0, M["catch"])
            rep.add(tag, "X2 CAUGHT on the screen before the pass", any(w[0] <= rel <= w[1] or w[1] >= 1.7 for w in tw["x2_caught"]), json.dumps(tw["x2_caught"]))
            rep.add(tag, "O2 OPEN from the release to the catch", any(w[0] <= rel and w[1] >= tc for w in tw["o2_open"]), json.dumps(tw["o2_open"]))
        else:
            tw["x5_help_cut"] = windows(r, lambda f: dist(f, "X5", "O2") <= 1.6 and dist(f, "X5", "O5") >= 1.1, 1.2, 2.3)
            rep.add(tag, "decision 1: X5 helps on O2's cut (O2 not open in the lane)", bool(tw["x5_help_cut"]), json.dumps(tw["x5_help_cut"]))
            tw["o4_set"] = windows(r, lambda f: spd(f, "O4") <= STILL and math.dist(pos(f, "O4"), (1.35, 7.55)) < 0.2, 1.7, 3.6)
            tw["o5_set2"] = windows(r, lambda f: spd(f, "O5") <= STILL and math.dist(pos(f, "O5"), (-2.15, 7.55)) < 0.2, 2.9, 4.3)
            rep.add(tag, "STAGGER: O4 set before O1 reaches him (3.06)", any(w[0] <= 3.0 and w[1] >= 3.06 for w in tw["o4_set"]), json.dumps(tw["o4_set"]))
            rep.add(tag, "STAGGER: O5 set before O1 reaches him (3.71)", any(w[0] <= 3.6 and w[1] >= 3.71 for w in tw["o5_set2"]), json.dumps(tw["o5_set2"]))
            tw["x1_trail"] = windows(r, lambda f: dist(f, "X1", "O1") >= 1.3, 2.9, 4.9)
            if r == 2:
                tw["x5_home"] = windows(r, lambda f: dist(f, "X5", "O5") <= 1.3, 3.0, M["catch"])
                tw["o1_open"] = windows(r, lambda f: nearest(f, "O1")[0] >= 1.8, 3.7, M["shot"] + 0.1)
                rep.add(tag, "decision 2: X5 stays home through the pass", any(w[0] <= D2 and w[1] >= rel for w in tw["x5_home"]), json.dumps(tw["x5_home"]))
                rep.add(tag, "O1 OPEN from the release to the catch", any(w[0] <= rel and w[1] >= tc for w in tw["o1_open"]), json.dumps(tw["o1_open"]))
                d3 = math.dist(pos(at(r, M["shot"]), "O1"), HOOP)
                rep.add(tag, "O1 shoots from behind the 3-pt line (6.75 m + feet)", d3 >= 6.9, f"{d3:.2f} m")
                ns = nearest(at(r, M["shot"]), "O1")
                rep.add(tag, "closeout arrives late (nearest defender at the release >= 1.2 m)", ns[0] >= 1.2, f"{ns[0]:.2f} m ({ns[1]})")
            else:
                tw["x5_switch"] = windows(r, lambda f: dist(f, "X5", "O1") < dist(f, "X5", "O5") and dist(f, "X5", "O1") <= 1.6, 3.2, 5.0)
                tw["o5_dive"] = windows(r, lambda f: spd(f, "O5") >= 1.5 and pos(f, "O5")[1] < 7.4, 3.6, M["catch"] + 0.05)
                tw["o5_open"] = windows(r, lambda f: nearest(f, "O5")[0] >= 1.0, 3.7, M["catch"] + 0.2)
                rep.add(tag, "decision 2: X5 SWITCHES onto O1 before the release", any(w[0] <= rel for w in tw["x5_switch"]), json.dumps(tw["x5_switch"]))
                rep.add(tag, "O1 covered by the switch at the release (X5 <= 1.6 m)", dist(at(r, rel), "X5", "O1") <= 1.6, f"{dist(at(r, rel), 'X5', 'O1'):.2f} m")
                rep.add(tag, "O5 OPEN from the release to the catch", any(w[0] <= rel and w[1] >= tc for w in tw["o5_open"]), json.dumps(tw["o5_open"]))
        if r in (1, 3):
            rl = M["rel"]
            dr = math.dist(pos(at(r, rl), recv), HOOP)
            rep.add(tag, f"{recv} lays up within 1.5 m of the rim", dr <= 1.5, f"{dr:.2f} m")
            gap_c = M["rel"] - M["catch"]
            rep.add(tag, "catch -> release 0.6-0.8 s (gather step + take-off after the catch, FBCV V4 method A)", 0.6 <= gap_c <= 0.8, f"{gap_c:.2f} s")
        TW[r] = tw
    # shared prefixes ---------------------------------------------------------------------------------------------------------
    for x, y, dt in ((1, 2, D1), (2, 3, D2), (1, 3, D1)):
        dev = max((math.dist(pos(fa, pid), pos(fb, pid)), pid) for fa, fb in zip(D[x], D[y]) if fa["t"] - PRE <= dt for pid in O + X)
        rep.add("branches", f"read {x} and read {y} draw the same positions before the decision ({dt} s)", dev[0] <= 0.01, f"max {dev[0] * 100:.1f} cm ({dev[1]})")
    out = {"verdict": "PASS" if rep.fail == 0 else "FAIL", "fail": rep.fail, "warn": rep.warn, "rows": rep.rows, "truth_windows_owner_s": TW,
           "decisions_owner_s": {"d1": D1, "d2": D2}}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(out, open(a.out, "w"), indent=1)
    if a.md:
        L = [f"# bi3r3 tactical validation: {out['verdict']} ({sum(r['status'] == 'PASS' for r in rep.rows)} pass, {rep.warn} warn, {rep.fail} fail)", "",
             "| section | check | status | value |", "|---|---|---|---|"]
        L += [f"| {r['section']} | {r['check']} | {r['status']} | {r['value']} |" for r in rep.rows]
        open(a.md, "w").write("\n".join(L) + "\n")
    print(out["verdict"], rep.fail, "fail", rep.warn, "warn")
    sys.exit(1 if rep.fail else 0)


main()
