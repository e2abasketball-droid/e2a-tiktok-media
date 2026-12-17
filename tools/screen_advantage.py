#!/usr/bin/env python3
"""E2A_ScreenAdvantageValidator + E2A_DefenderRecoveryTracker (2026-11-29, Hidden Layup V3).

Answers, from the SOLVED play frames (scripts/dump-play-frames.mts), whether a screen really creates the scoring
advantage that a video claims. Generic: any cutter / screener / defender / help defender / passer.

  python3 tools/screen_advantage.py --frames frames.json --config advantage.json --out report.json [--md report.md]

config (engine coordinates and engine seconds, as in the play JSON):
  {"cutter": "O4", "screener": "O5", "defender": "X4", "help": "X5", "passer": "O3",
   "screen_set": 3.35, "screen_release": 4.2, "release": 4.52, "catch": 5.02, "catch_spot": [1.5, 2.8],
   "defenders": ["X1", "X2", "X3", "X4", "X5"], "basket": [0, 1.575]}

Measurements (no universal basketball thresholds are claimed; the pass/fail lines below are E2A editorial gates,
documented in the report so a reader can disagree with them):
  Q1 defender close enough BEFORE the screen for it to matter  (cutter-defender distance in the 0.6 s before set)
  Q2 screen legal                                              (screener drift while set, space to the moving defender)
  Q3 the defender's route changes BECAUSE of the screener      (heading change + speed dip within 0.4 s of closest
                                                                approach to the screener, closest approach <= 0.9 m)
  Q4 the cutter gains an advantage after the screen           (separation growth from contact to release / catch)
  Q5 can the defender recover before the pass?                 (shortest legal path around screener/help bodies at the
                                                                defender's own observed top speed, vs time to release)
  Q6 could the help defender switch?                           (help-to-cutter distance at the brush and at release)
  Q7 cutter available to receive                               (nearest defender at catch, defender behind the cutter
                                                                relative to the passer)
  Q8 passing angle feasible                                    (ball segment clearance from every defender during flight)
  Q9 pass released legally / Q10 finish plausible              (taken from the play validator; reported as references)
"""
import argparse, json, math

dist = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])


def load(frames_path):
    f = json.load(open(frames_path))
    fps = f["fps"]
    T = [fr["t"] for fr in f["frames"]]
    P = {pid: [(fr["P"][pid][0], fr["P"][pid][1]) for fr in f["frames"]] for pid in f["frames"][0]["P"]}
    ball = [fr.get("B") for fr in f["frames"]]
    return fps, T, P, ball


def idx(T, t):
    return min(range(len(T)), key=lambda i: abs(T[i] - t))


def speed(P, pid, i, T):
    j0, j1 = max(0, i - 1), min(len(T) - 1, i + 1)
    return dist(P[pid][j1], P[pid][j0]) / max(1e-9, T[j1] - T[j0])


def heading(P, pid, i, T, w=6):
    j0, j1 = max(0, i - w), min(len(T) - 1, i + w)
    dx, dy = P[pid][j1][0] - P[pid][j0][0], P[pid][j1][1] - P[pid][j0][1]
    return math.atan2(dy, dx) if math.hypot(dx, dy) > 1e-3 else None


def angdiff(a, b):
    d = (a - b + math.pi) % (2 * math.pi) - math.pi
    return abs(math.degrees(d))


def seg_point_dist(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]
    L2 = ax * ax + ay * ay
    u = 0 if L2 == 0 else max(0, min(1, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / L2))
    return dist(p, (a[0] + ax * u, a[1] + ay * u))


def around_path(a, b, obstacles, r):
    """shortest 2D path a->b that keeps r from every obstacle centre (one detour around the worst one, tangent
    construction approximated by a sampled arc). Good enough for a 2-3 body screen geometry."""
    blocking = [o for o in obstacles if seg_point_dist(o, a, b) < r]
    if not blocking:
        return dist(a, b), "direct"
    best = None
    for o in blocking:
        for side in (-1, 1):
            # candidate waypoint: perpendicular offset from the obstacle centre, r + 0.05
            ax, ay = b[0] - a[0], b[1] - a[1]
            n = math.hypot(ax, ay) or 1
            px, py = -ay / n * side, ax / n * side
            w = (o[0] + px * (r + 0.05), o[1] + py * (r + 0.05))
            L = dist(a, w) + dist(w, b)
            if any(seg_point_dist(q, a, w) < r - 1e-6 or seg_point_dist(q, w, b) < r - 1e-6 for q in obstacles if q is not o):
                L += 0.6     # second body in the way: penalise (another step around it)
            if best is None or L < best[0]:
                best = (L, f"around {'left' if side > 0 else 'right'} of body at ({o[0]:.2f},{o[1]:.2f})")
    return best


def analyse(cfg, frames_path):
    fps, T, P, ball = load(frames_path)
    c, s, d, h, pa = cfg["cutter"], cfg["screener"], cfg["defender"], cfg.get("help"), cfg["passer"]
    tset, trel_s, trel, tcatch = cfg["screen_set"], cfg["screen_release"], cfg["release"], cfg["catch"]
    spot = tuple(cfg["catch_spot"])
    defenders = cfg.get("defenders", [k for k in P if k.startswith("X")])
    i_set, i_rs, i_rel, i_c = idx(T, tset), idx(T, trel_s), idx(T, trel), idx(T, tcatch)
    sep = [dist(P[c][i], P[d][i]) for i in range(len(T))]
    rep = {"config": cfg, "fps": fps, "gates": {}, "answers": {}, "series": {}}

    # Q1 defender close before the screen
    w0 = idx(T, tset - 0.6)
    pre = sep[w0:i_set + 1]
    rep["answers"]["Q1_defender_close_before_screen"] = {"max_sep_m": round(max(pre), 2), "mean_sep_m": round(sum(pre) / len(pre), 2),
                                                         "gate": "max <= 1.5 m in the 0.6 s before the screen is set", "pass": max(pre) <= 1.5}

    # Q2 screen legal
    drift = max(dist(P[s][i], P[s][i_set]) for i in range(i_set, i_rs + 1))
    i_close = min(range(i_set, idx(T, trel_s + 0.4) + 1), key=lambda i: dist(P[s][i], P[d][i]))
    d_close = dist(P[s][i_close], P[d][i_close])
    space_at_set = dist(P[s][i_set], P[d][i_set])
    rep["answers"]["Q2_screen_legal"] = {"screener_drift_while_set_m": round(drift, 3), "space_to_defender_at_set_m": round(space_at_set, 2),
                                         "closest_defender_screener_m": round(d_close, 2), "closest_at_s": round(T[i_close], 3),
                                         "gate": "drift <= 0.15 m and >= 1.0 m of space when set (moving defender)",
                                         "pass": drift <= 0.15 and space_at_set >= 1.0}

    # Q3 route changes because of the screener
    hb, ha = heading(P, d, max(0, i_close - int(0.25 * fps)), T), heading(P, d, min(len(T) - 1, i_close + int(0.25 * fps)), T)
    turn = angdiff(ha, hb) if hb is not None and ha is not None else 0.0
    v_before = max(speed(P, d, i, T) for i in range(max(0, i_close - int(0.4 * fps)), i_close))
    v_min = min(speed(P, d, i, T) for i in range(i_close, min(len(T), i_close + int(0.4 * fps))))
    rep["answers"]["Q3_defender_route_changes"] = {"closest_to_screener_m": round(d_close, 2), "heading_change_deg": round(turn, 1),
                                                   "speed_before_mps": round(v_before, 2), "min_speed_after_mps": round(v_min, 2),
                                                   "gate": "closest <= 0.9 m AND (heading change >= 35 deg OR speed dip >= 40 %)",
                                                   "pass": d_close <= 0.9 and (turn >= 35 or v_min <= 0.6 * v_before)}

    # Q4 advantage grows after the screen
    s_contact, s_rel, s_catch = sep[i_close], sep[i_rel], sep[i_c]
    rep["answers"]["Q4_cutter_gains_advantage"] = {"sep_at_contact_m": round(s_contact, 2), "sep_at_release_m": round(s_rel, 2),
                                                   "sep_at_catch_m": round(s_catch, 2), "growth_m": round(s_catch - min(pre), 2),
                                                   "gate": "separation at catch >= 2x the closest pre-screen separation and >= 1.8 m",
                                                   "pass": s_catch >= 2 * min(pre) and s_catch >= 1.8}

    # Q5 can the defender recover before the pass? (time to reach a guarding spot between cutter-at-catch and basket)
    vmax_d = max(speed(P, d, i, T) for i in range(len(T)))
    guard = (spot[0] + (cfg["basket"][0] - spot[0]) * 0.25, spot[1] + (cfg["basket"][1] - spot[1]) * 0.25)
    obstacles = [P[s][i_close]] + ([P[h][i_close]] if h else [])
    L, how = around_path(P[d][i_close], guard, obstacles, 0.55)
    t_def = T[i_close] + L / max(vmax_d, 1e-6)
    rep["answers"]["Q5_defender_recovery"] = {"defender_top_speed_observed_mps": round(vmax_d, 2), "shortest_path_m": round(L, 2), "route": how,
                                              "earliest_guarding_arrival_s": round(t_def, 2), "pass_release_s": trel, "catch_s": tcatch,
                                              "gate": "even at his own top speed on the shortest path around the bodies, the defender arrives after the catch",
                                              "pass": t_def > tcatch}

    # Q6 could the help defender switch?
    if h:
        i_b = min(range(i_set, i_rel + 1), key=lambda i: dist(P[c][i], P[s][i]))
        hb_d, hr_d, hc_d = dist(P[h][i_b], P[c][i_b]), dist(P[h][i_rel], P[c][i_rel]), dist(P[h][i_c], P[c][i_c])
        rep["answers"]["Q6_help_switch"] = {"help_to_cutter_at_brush_m": round(hb_d, 2), "at_release_m": round(hr_d, 2), "at_catch_m": round(hc_d, 2),
                                            "note": "a switch needs the help defender to leave the screener; at the brush he is this far from the cutter",
                                            "gate": "help defender >= 1.5 m from the cutter at release (did not complete a switch)", "pass": hr_d >= 1.5}

    # Q7 cutter available, defender behind
    near = min(defenders, key=lambda x: dist(P[x][i_c], P[c][i_c]))
    pc, pp, pd = P[c][i_c], P[pa][i_rel], P[d][i_c]
    behind = dist(pd, pp) > dist(pc, pp)
    rep["answers"]["Q7_cutter_available"] = {"nearest_defender": near, "nearest_m": round(dist(P[near][i_c], pc), 2),
                                             "defender_farther_from_passer_than_cutter": behind,
                                             "gate": "nearest defender >= 1.5 m at the catch and the defender is behind the cutter (farther from the passer)",
                                             "pass": dist(P[near][i_c], pc) >= 1.5 and behind}

    # Q8 passing lane
    worst = (9e9, None, None)
    for i in range(i_rel, i_c + 1):
        a, b = P[pa][i_rel], P[c][i_c]
        u = (T[i] - trel) / max(1e-6, tcatch - trel)
        bp = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
        for x in defenders:
            dd = dist(P[x][i], bp)
            if dd < worst[0]:
                worst = (dd, x, T[i])
    rep["answers"]["Q8_passing_lane"] = {"min_defender_to_ball_m": round(worst[0], 2), "defender": worst[1], "at_s": round(worst[2], 3),
                                         "gate": "no defender within 1.0 m of the ball's flight (2D, ball moving at release->catch)", "pass": worst[0] >= 1.0}

    for k in ("Q9_pass_legal", "Q10_finish"):
        rep["answers"][k] = {"source": "tools/hidden_layup_validate.py (throw-in and finish sections)"}

    step = max(1, int(fps / 20))
    rep["series"] = {"t": [round(T[i], 3) for i in range(0, len(T), step)], "sep_cutter_defender": [round(sep[i], 3) for i in range(0, len(T), step)],
                     "defender_speed": [round(speed(P, d, i, T), 3) for i in range(0, len(T), step)],
                     "cutter_speed": [round(speed(P, c, i, T), 3) for i in range(0, len(T), step)]}
    qs = [v for k, v in rep["answers"].items() if "pass" in v]
    rep["verdict"] = "PASS" if all(v["pass"] for v in qs) else "FAIL"
    return rep


def md(rep):
    out = [f"# Screen advantage: {rep['config']['cutter']} off {rep['config']['screener']}'s screen on {rep['config']['defender']}", "",
           f"Verdict: **{rep['verdict']}**. Gates are E2A editorial lines, not universal basketball thresholds.", "",
           "| Question | Result | Measurements | Gate |", "|---|---|---|---|"]
    for k, v in rep["answers"].items():
        if "pass" not in v:
            out.append(f"| {k} | ref | {v.get('source', '')} | |")
            continue
        meas = ", ".join(f"{a}={b}" for a, b in v.items() if a not in ("pass", "gate", "note"))
        out.append(f"| {k} | {'PASS' if v['pass'] else 'FAIL'} | {meas} | {v['gate']} |")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--md")
    a = ap.parse_args()
    rep = analyse(json.load(open(a.config)), a.frames)
    json.dump(rep, open(a.out, "w"), indent=1)
    if a.md:
        open(a.md, "w").write(md(rep))
    print(rep["verdict"])
    for k, v in rep["answers"].items():
        if "pass" in v:
            print(("PASS " if v["pass"] else "FAIL ") + k, {x: y for x, y in v.items() if x not in ("pass", "gate", "note")})
