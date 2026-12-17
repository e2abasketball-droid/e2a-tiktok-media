#!/usr/bin/env python3
"""E2A SPORTS - SHUFFLE CUT **V2** (owner brief 2026-11-28 20:09Z "Master creative rebuild & cinematic animation upgrade").
V1 (_gen-shuffle.py, e2a-shuffle-cut-v1.mp4) is untouched.
Play: tactical/plays/shuffle-cut-v2.json (tactical/specs/_gen-shuffle-v2.py: same canonical possession as V1, motion
opt-ins motionTune.capLeg and a decelerating landing). Narration: a NEW Nathaniel take (eleven_v4, 637 cr), new script.
Story (~28.6 s; V1 36.75 s): the payoff now lands at ~22.5 s (V1 26.3 s), the replay + takeaway take 4.9 s (V1 9.3 s).
 01 HOOK      0-1.9   close low action camera on the screen: X1 runs into O5 while O1 attacks; freeze on "cut."
 02 FULL      1.9-6.5 the whole possession in real time, broadcast camera that FOLLOWS the action (players larger)
 03 SETUP     rewind; wing entry; THE BACK SCREEN (screener ring + floor stencil), the defender, the cutter's route
 04 CUT       cutter-follow camera: change of pace, plant, burst, tight around the screener (trail = the real path)
 05 ADVANTAGE replay from a complementary tactical angle: X1's pursuit, separation (gated), open space, passing window
 06 PAYOFF    pass into the stride, catch, layup off the glass (finishing camera, ball tracked)
 07 TAKEAWAY  quick overhead replay SCREEN / CUT / FINISH, "Great offense isn't just about speed. It's about perfect
              timing.", rewinds to the hook frame (loop)
Graphics reveal progressively: screener -> cutter -> defender -> open space -> passing window. Claims gated by the
validator truth windows. Cameras keep the basket at the top (yaw in [-62, 0]).
  python3 tactical/episodes/_gen-shuffle-v2.py --out props.json [--hook A|B] [--fit ep.json] [--music p]"""
import argparse, json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PLAY = json.load(open(os.path.join(T, "tactical", "plays", "shuffle-cut-v2.json")))
VAL = json.load(open(os.path.join(D, "shuffle-v2", "validation", "shuffle-v2-tactical-validation.json")))
CAN = json.load(open(os.path.join(T, "tactical", "shuffle", "e2a_shuffle_cut_v2.json")))
OFF = CAN["coordinates"]["engine_offset_s"]
PL = {"A": PLAY}
M = PLAY["marks"]
GOLD, NAVY, WHITE, RED, GREEN = "#C9A24D", "#0B1C3D", "#FFFFFF", "#E5483A", "#3BC46B"
TRUTH = {k: [[a + OFF, b + OFF] for a, b in v] for k, v in VAL["truth_windows_owner_s"].items()}
E = lambda p: [round(-p[0], 3), p[1]]
CATCH = E(CAN["designed_spots"]["O1_catch"])
HOOK_PT = M["brush"] + 0.02

LINES = [("hook", "One screen. One cut. And the defense is already late!"), ("name", "This is the Shuffle Cut."),
         ("swing", "The ball swings to the wing..."), ("sets", "and the big sets the back screen, right behind the defender."),
         ("watch", "Now watch the cutter!"), ("explodes", "He changes pace... plants... and explodes off the screener's shoulder!"),
         ("chasing", "His defender is stuck chasing, a full step behind."), ("rim", "The pass hits him in stride, and he's straight to the rim!"),
         ("speed", "Great offense isn't just about speed."), ("timing", "It's about perfect timing.")]


def line_words(words):
    res, i = {}, 0
    norm = lambda s: "".join(c for c in s.lower() if c.isalnum())
    for k, text in LINES:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w["text"]) for w in seg] == [norm(x) for x in text.split()], (k, [w["text"] for w in seg])
        res[k] = seg
        i += n
    assert i == len(words), (i, len(words))
    return res


orb = lambda tg, dist, pitch, yaw=0, fov=50: {"type": "orbit", "target": tg, "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
fol = lambda ids, z=1.0, lead=0.0, win=0.45: {"follow": ids, "z": z, "lead": lead, "window": win}
key = lambda at, rig, ease=None: {"at": round(at, 3), "rig": rig, **({"ease": ease} if ease else {})}
r3 = lambda x: round(x, 3)

# camera system V2 (brief: A low action, B broadcast, C cutter follow, D tactical overhead, E finishing, F replay)
CAM_A = orb(fol(["X1", "O5", "O1"], 1.0), 5.2, 74, -42, 48)                 # A low action: defender meets the screener
CAM_A2 = orb(fol(["X1", "O5", "O1"], 1.0), 4.6, 76, -48, 46)
CAM_B = orb([0.2, 5.8, 0.0], 15.6, 50, -56, 64)  # B broadcast (8 of 10 in frame: the static corner pair O4/X4 is shown in D and the overhead)
CAM_B_END = orb([0.6, 4.6, 0.4], 11.0, 56, -44, 58)
CAM_D = orb([0.0, 5.9, 0.0], 17.2, 24, 0, 74)                              # D tactical overhead (assignments)
CAM_C = orb(fol(["O1", "O5", "X1"], 1.0, 0.1), 6.2, 66, -36, 50)            # C cutter follow
CAM_C2 = orb(fol(["O1", "X1"], 1.0, 0.22), 6.6, 64, -30, 50)
CAM_F = orb([-0.6, 6.0, 0.2], 15.0, 52, -56, 62)                              # F replay, complementary tactical angle
CAM_F2 = orb([-0.6, 5.9, 0.2], 14.6, 52, -58, 62)
CAM_E0 = orb([-1.8, 5.6, 0.5], 13.4, 56, -56, 62)           # E: pass from the wing into the stride
CAM_E = orb([0.4, 3.6, 0.9], 8.4, 66, -58, 54)                              # E: catch, take-off, glass
CAM_E2 = orb([0.45, 2.4, 1.4], 6.2, 77, -62, 46)
CAM_TOP = orb([-0.1, 5.6, 0.0], 17.4, 10, 0, 74)                             # overhead replay
CAM_TOP2 = orb([1.4, 6.6, 0.0], 9.0, 18, -6, 60)                            # pushes into the hook frame (loop)


def inv(remap, pt):
    for (a, pa), (b, pb) in zip(remap, remap[1:]):
        if pa <= pt <= pb and pb > pa:
            return a + (b - a) * (pt - pa) / (pb - pa)
    raise ValueError(pt)


def ptime(remap, et):
    for (a, pa), (b, pb) in zip(remap, remap[1:]):
        if a <= et <= b:
            return pa + (pb - pa) * (et - a) / max(1e-9, b - a)
    return remap[-1][1] if et > remap[-1][0] else remap[0][1]


def gate(name, remap, fr, to):
    ok = [et / 30 for et in range(int(fr * 30), int(to * 30) + 1) if any(a <= ptime(remap, et / 30) <= b for a, b in TRUTH[name])]
    assert ok, f"claim {name} is never true in [{fr}, {to}]"
    return r3(max(fr, ok[0])), r3(min(to, ok[-1]))


ttl = lambda lines, gold, fr, to, y=250, size=110, **kw: {"type": "title", "lines": lines, "gold": gold, "reveal": "mask", "from": r3(fr), "to": r3(to), "y": y, "size": size, **kw}
chip = lambda text, fr, to, tone="gold", y=330, size=56: {"type": "chip", "text": text, "tone": tone, "align": "center", "size": size, "from": r3(fr), "to": r3(to), "y": y}
pin = lambda p, text, fr, to, tone="gold", size=44: {"type": "pin", "player": p, "text": text, "tone": tone, "from": r3(fr), "to": r3(to), "size": size}
trail = lambda p, fr, to, ln=0.8: {"type": "motionTrail", "player": p, "len": ln, "color": GOLD if p[0] == "O" else RED, "from": r3(fr), "to": r3(to)}
mk = lambda p, fr, to: {"type": "marker", "player": p, "team": "attack" if p[0] == "O" else "defense", "from": r3(fr), "to": r3(to)}
lane = lambda src, dst, col, fr, to, w=1.6: {"type": "passLane", "src": src, "dst": dst, "color": col, "w": w, "from": r3(fr), "to": r3(to)}
stamp = lambda text, fr, to, y=110: {"type": "stamp", "text": text, "tone": "gold", "y": y, "instant": True, "from": r3(fr), "to": r3(to)}
dof = lambda p, fr, to, amount=3.0, band=470: {"type": "dof", "player": p, "amount": amount, "band": band, "from": r3(fr), "to": r3(to)}
SCREENTAG = lambda fr, to, yaw=-30, off=(0.9, 0.9), size=0.4, label="THE BACK SCREEN": {"type": "screenTag", "player": "O5", "vs": "X1", "n": 1, "label": label,
                                                                                        "plantAt": M["screen_set"], "yaw": yaw, "labelOffset": list(off), "size": size, "from": r3(fr), "to": r3(to)}
ROUTE = lambda fr, to, t0=None, draw=0.55: {"type": "route", "player": "O1", "t0": t0 if t0 is not None else M["k3"], "t1": M["k5"], "color": GOLD, "draw": draw, "width": 0.16,
                                           "consume": True, "from": r3(fr), "to": r3(to)}


def build(words, voice, music, env, hook):
    W = line_words(words)
    s0 = lambda k: W[k][0]["start"]
    e0 = lambda k: W[k][-1]["end"]
    wd = lambda k, i: W[k][i]["start"]
    t_end = r3(e0("timing") + 0.8)
    cuts = {"hook": 0.0, "full": wd("hook", 4) - 0.02, "setup": s0("swing") - 0.12, "cut": s0("watch") - 0.12, "adv": s0("chasing") - 0.13,
            "payoff": s0("rim") - 0.13, "take": s0("speed") - 0.17}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    Lw = lambda k, i, sh: wd(k, i) - cuts[sh]
    Ew = lambda k, i, sh: W[k][i]["end"] - cuts[sh]
    shots = []

    # 01 HOOK ---------------------------------------------------------------------------------------------------------------
    d = dur["hook"]
    tcut = Lw("hook", 3, "hook")                                         # "cut."
    if hook == "A":   # A: low action camera on the collision, slow motion into the freeze
        rm = [[0, M["contact"] - 0.22], [tcut + 0.08, HOOK_PT], [d, HOOK_PT]]
        cam = [key(0, CAM_A), key(d, CAM_A2, "inOut")]
        focus_p = "X1"
    else:             # B: cutter-follow camera from the plant, burst at real speed, freeze on the brush
        rm = [[0, M["k3"] - 0.02], [tcut + 0.08, HOOK_PT], [d, HOOK_PT]]
        cam = [key(0, orb(fol(["O1", "O5"], 1.0, 0.1), 5.6, 68, -30, 48)), key(d, orb(fol(["O1", "X1", "O5"], 1.0), 5.0, 72, -40, 46), "inOut")]
        focus_p = "O1"
    tfz = tcut + 0.08
    b0, b1 = gate("o1_behind_x1", rm, tfz, d)
    shots.append({"id": "hook", "name": f"01 HOOK ({hook}): One screen. One cut. (freeze on the cut)", "at": 0.0, "play": "A", "remap": rm, "camera": cam,
                  "ov3": [{"type": "spot", "player": "O1", "r": 0.75, "from": r3(tfz), "to": r3(d)}, mk("X1", tfz, d + 0.2)],
                  "screen": [dof(focus_p, 0.0, d + 0.1, 3.2, 520),
                             {"type": "freeze", "from": r3(tfz), "to": r3(d)}, {"type": "punch", "amount": 0.03, "from": r3(tfz), "to": r3(tfz + 0.28)},
                             stamp("E2A SPORTS", 0.0, d),
                             {**ttl(["ONE SCREEN.", "ONE CUT."], [1], Lw("hook", 0, "hook") - 0.05, d, 250, 116), "noOut": False},
                             pin("X1", "LATE", max(b0, tfz + 0.1), b1, "red", 44)]})

    # 02 FULL: the whole possession in real time --------------------------------------------------------------------------------
    d = dur["full"]
    p0 = M["k0"]
    rm = [[0, p0], [d, min(PLAY["duration"], p0 + d)]]
    tname = Lw("name", 3, "full")
    shots.append({"id": "full", "name": "02 FULL PLAY in real time (broadcast camera following the action)", "at": cuts["full"], "play": "A", "remap": rm,
                  "camera": [key(0, CAM_B), key(inv(rm, M["k5"]), CAM_B, "inOut"), key(d, CAM_B_END, "inOut")],
                  "ov3": [],
                  "screen": [{"type": "whip", "amount": 8, "dir": 1, "from": 0.0, "to": 0.18}, stamp("REAL TIME", 0.1, d),
                             {**ttl(["THE", "SHUFFLE CUT"], [1], tname - 0.1, d - 0.2, 250, 108), "noOut": False}]})

    # 03 SETUP: wing entry, THE BACK SCREEN, the defender, the cutter's route ---------------------------------------------------------
    d = dur["setup"]
    rw = 0.3
    tsw, twg = Lw("swing", 2, "setup"), Ew("swing", 4, "setup")         # "swings", end of "wing..."
    tbig = Lw("sets", 2, "setup")                                       # "big"
    tscr = Lw("sets", 6, "setup")                                       # "screen,"
    tdef = Lw("sets", 10, "setup")                                      # "defender."
    rm = [[0, min(PLAY["duration"], p0 + dur["full"])], [rw, M["k0"] + 0.02], [tsw, M["rel1"]], [twg, M["k1"]], [tscr, M["screen_set"] + 0.02],
          [Ew("sets", 10, "setup"), M["screen_set"] + 0.12], [d, M["screen_set"] + 0.12]]
    s0_, s1_ = gate("screen_set", rm, tscr - 0.2, d)
    tfr = Ew("sets", 10, "setup")
    shots.append({"id": "setup", "name": "03 SETUP: the ball swings to the wing, the big sets THE BACK SCREEN behind the defender", "at": cuts["setup"],
                  "play": "A", "remap": rm,
                  "camera": [key(0, CAM_B_END), key(rw + 0.25, CAM_D, "inOut"), key(tbig - 0.1, CAM_D, "inOut"), key(tscr + 0.2, CAM_A2, "inOut"),
                             key(d, orb(fol(["O5", "X1", "O1"], 1.0), 6.0, 66, -26, 50), "inOut")],
                  "ov3": [{"type": "ballPath", "src": "O2", "dst": "O3", "color": GOLD, "draw": 0.25, "from": r3(tsw - 0.25), "to": r3(twg + 0.4)},
                          mk("O5", tbig - 0.1, d + 0.3), trail("O5", tbig - 0.05, tscr, 0.6), SCREENTAG(s0_, d + 0.3, label=""),
                          mk("O1", tscr + 0.3, d + 0.3), ROUTE(tscr + 0.35, d + 0.3, M["k2"], 0.6),
                          mk("X1", tdef - 0.1, d + 0.3),
                          {"type": "vision", "player": "X1", "man": "O1", "split": 70, "len": 2.0, "from": r3(tdef), "to": r3(d + 0.3)}],
                  "screen": [{"type": "rewind", "from": 0.0, "to": rw}, pin("O3", "WING", twg - 0.35, twg + 0.6, "gold", 42),
                             pin("O5", "SCREENER", tbig - 0.05, tscr - 0.05, "gold", 44),
                             {**ttl(["THE BACK", "SCREEN"], [1], s0_, d - 0.05, 250, 108), "noOut": False},
                             pin("X1", "WATCHING THE BALL", tdef, min(d, s1_), "red", 40),
                             {"type": "freeze", "from": r3(tfr), "to": r3(d)}]})

    # 04 CUT: change of pace, plant, burst, tight around the screener -----------------------------------------------------------------
    d = dur["cut"]
    rw = 0.3
    tcu = Lw("watch", 3, "cut")                                         # "cutter!"
    tpace = Lw("explodes", 2, "cut")                                    # "pace..."
    tplant = Lw("explodes", 3, "cut")                                   # "plants..."
    tex = Lw("explodes", 5, "cut")                                      # "explodes"
    tsh = Lw("explodes", 9, "cut")                                      # "shoulder!"
    rm = [[0, M["screen_set"] + 0.12], [rw, M["k0"] + 0.62], [tpace, M["k3"] - 0.42], [tplant, M["k3"] - 0.08], [tex, M["k3"] + 0.02],
          [tsh, M["brush"]], [d, M["brush"] + 0.16]]
    shots.append({"id": "cut", "name": "04 CUT: Now watch the cutter! He changes pace... plants... and explodes off the screener's shoulder!",
                  "at": cuts["cut"], "play": "A", "remap": rm,
                  "camera": [key(0, orb(fol(["O5", "X1", "O1"], 1.0), 6.0, 66, -26, 50)), key(rw + 0.3, CAM_C, "inOut"), key(tex - 0.1, CAM_C, "inOut"),
                             key(d, CAM_C2, "inOut")],
                  "ov3": [mk("O1", rw, d + 0.3), mk("O5", 0.0, tex), SCREENTAG(0.0, tex + 0.4, label=""), trail("O1", tex - 0.1, d + 0.3, 0.9),
                          ROUTE(tex - 0.2, d + 0.3)],
                  "screen": [{"type": "rewind", "from": 0.0, "to": rw}, dof("O1", rw, d, 2.6, 520),
                             pin("O1", "CUTTER", rw + 0.1, tpace - 0.1, "gold", 44),
                             chip("CHANGE OF PACE", tpace - 0.05, tex - 0.1, "gold", 330, 54),
                             {"type": "punch", "amount": 0.025, "from": r3(tex), "to": r3(tex + 0.28)},
                             {**ttl(["EXPLODE"], [0], tex - 0.02, d - 0.1, 250, 120), "noOut": False},
                             stamp("x0.4", tex, d)]})

    # 05 ADVANTAGE: replay from a complementary angle ------------------------------------------------------------------------------
    d = dur["adv"]
    rw = 0.28
    tdf = Lw("chasing", 1, "adv")                                       # "defender"
    tch = Lw("chasing", 4, "adv")                                       # "chasing,"
    tstep = Lw("chasing", 7, "adv")                                     # "step"
    rm = [[0, M["brush"] + 0.16], [rw, M["k3"] + 0.05], [tch, M["contact"] - 0.04], [tstep, M["contact"] + 0.22], [d, M["contact"] + 0.36]]
    x0, x1 = gate("x1_delayed", rm, tdf, d)
    shots.append({"id": "adv", "name": "05 ADVANTAGE (replay): His defender is stuck chasing, a full step behind.", "at": cuts["adv"], "play": "A", "remap": rm,
                  "camera": [key(0, CAM_C2), key(rw + 0.2, CAM_F, "inOut"), key(d, CAM_F2, "inOut")],
                  "ov3": [mk("O1", rw, d + 0.3), mk("X1", rw, d + 0.3), mk("O5", rw, d + 0.3),
                          {"type": "ghostTrail", "player": "X1", "len": 0.5, "n": 5, "color": RED, "from": r3(max(rw, tdf)), "to": r3(d + 0.3)},
                          {"type": "separation", "a": "X1", "b": "O1", "color": RED, "from": x0, "to": x1},
                          {"type": "openSpace", "at": CATCH, "r": 1.1, "color": GOLD, "from": r3(tch + 0.1), "to": r3(d + 0.3)},
                          lane("O3", CATCH, GREEN, tstep - 0.1, d + 0.3, 1.8)],
                  "screen": [{"type": "rewind", "from": 0.0, "to": rw}, stamp("REPLAY", rw, d),
                             pin("X1", "CHASING", max(rw + 0.05, tdf), tstep - 0.15, "red", 44),
                             chip("PASSING WINDOW", tstep, d, "gold", 330, 52)]})

    # 06 PAYOFF: pass into the stride, layup -----------------------------------------------------------------------------------------
    d = dur["payoff"]
    tpass = Lw("rim", 1, "payoff")                                      # "pass"
    tstr = Lw("rim", 5, "payoff")                                       # "stride,"
    tstraight = Lw("rim", 8, "payoff")                                  # "straight"
    trim = Lw("rim", 11, "payoff")                                      # "rim!"
    rm = [[0, M["rel2"] - 0.06], [tpass + 0.05, M["rel2"] + 0.02], [Ew("rim", 5, "payoff") - 0.05, M["k5"]], [tstraight, M["k6"]], [trim + 0.12, M["make"]],
          [d, min(PLAY["duration"], M["make"] + 0.6)]]
    t_catch, t_make = inv(rm, M["k5"]), inv(rm, M["make"])
    shots.append({"id": "payoff", "name": "06 PAYOFF: The pass hits him in stride, and he's straight to the rim!", "at": cuts["payoff"], "play": "A", "remap": rm,
                  "camera": [key(0, CAM_E0), key(t_catch - 0.4, CAM_E0, "inOut"), key(t_catch + 0.1, CAM_E, "inOut"), key(d, CAM_E2, "inOut")],
                  "ov3": [{"type": "ballPath", "src": "O3", "dst": "O1", "color": GOLD, "draw": 0.25, "from": 0.0, "to": r3(t_catch + 0.25)},
                          mk("O1", 0.0, t_make), {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(t_make), "to": r3(d)}],
                  "screen": [dof("O1", t_catch - 0.2, t_make, 2.4, 560), pin("O1", "IN STRIDE", t_catch - 0.1, tstraight - 0.05, "gold", 42),
                             chip("LAYUP.", t_make + 0.05, d, "gold", 330, 80),
                             {"type": "micro", "text": "VS. THIS COVERAGE: X1 CHASES, NO SWITCH", "y": 430, "from": r3(t_make + 0.1), "to": r3(d)}]})

    # 07 TAKEAWAY: quick overhead replay + statement, loops to the hook frame -----------------------------------------------------------
    d = dur["take"]
    rw = 0.25
    tits = Lw("timing", 0, "take")                                      # "It's"
    tperf = Lw("timing", 2, "take")                                     # "perfect"
    rm = [[0, min(PLAY["duration"], M["make"] + 0.6)], [rw, M["screen_set"] - 0.25], [0.85, M["screen_set"] + 0.1], [1.45, M["k3"] + 0.3],
          [2.2, M["make"]], [tits - 0.05, M["make"]], [tits + 0.35, HOOK_PT], [d, HOOK_PT]]
    tS, tC, tF = inv(rm, M["screen_set"]), inv(rm, M["k3"]), inv(rm, M["k6"])
    shots.append({"id": "take", "name": "07 TAKEAWAY: overhead replay SCREEN / CUT / FINISH; Great offense isn't just about speed. It's about perfect timing.",
                  "at": cuts["take"], "play": "A", "remap": rm,
                  "camera": [key(0, CAM_E2), key(rw + 0.1, CAM_TOP, "inOut"), key(tits, CAM_TOP, "inOut"), key(tits + 0.45, CAM_TOP2, "inOut"), key(d, CAM_TOP2)],
                  "ov3": [SCREENTAG(tS - 0.05, tits, 0, (1.2, 0.6), 0.5, "SCREEN"), mk("O5", tS - 0.05, tits), mk("X1", tC - 0.1, tits),
                          {"type": "arrow3d", "player": "O1", "t0": M["k2"], "t1": M["k6"], "color": GOLD, "width": 0.17, "draw": 0.5, "from": r3(tC - 0.05), "to": r3(tits)},
                          {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": 2.2, "to": r3(tits)},
                          {"type": "spot", "player": "O1", "r": 0.75, "from": r3(tits + 0.35), "to": r3(d)}],
                  "screen": [{"type": "rewind", "from": 0.0, "to": rw}, stamp("REPLAY", rw, tits - 0.05),
                             ttl(["SCREEN"], [0], tS - 0.04, tC - 0.06, 250, 120), ttl(["CUT"], [0], tC - 0.04, tF - 0.06, 250, 120),
                             ttl(["FINISH"], [0], tF - 0.04, tits - 0.06, 250, 120),
                             {"type": "rewind", "from": r3(tits - 0.05), "to": r3(tits + 0.35)},
                             {"type": "freeze", "from": r3(tits + 0.35), "to": r3(d)},
                             {**ttl(["PERFECT", "TIMING."], [1], tperf - 0.1, d, 250, 120), "noOut": False},
                             stamp("E2A SPORTS", tits + 0.4, d)]})

    kw = ["screen.", "cut.", "late!", "Shuffle", "wing...", "big", "back", "behind", "cutter!", "pace...", "plants...", "explodes", "shoulder!",
          "chasing,", "step", "stride,", "rim!", "speed.", "perfect", "timing."]
    ep = {"id": f"e2a-shuffle-cut-v2-{hook}", "title": "THE SHUFFLE CUT", "fps": 30, "voice": voice, "tail": r3(t_end - words[-1]["end"]),
          "autoSfx": False, "pinV2": True, "env": env, "athleteRenderer": "v33", "words": words,
          "subtitleGroups": [len(t.split()) for _, t in LINES], "subtitleBlock": True, "subtitleCommas": True, "subtitleY": 1400,
          "keywords": kw, "gradeBottom": 0.3, "shots": shots, "plays": PL}
    if music:
        ep["music"] = {"src": music, "volume": 1}
    return {"episode": ep}, {"duration": t_end, "cuts": {k: r3(v) for k, v in cuts.items()}, "dur": dur}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--voice")
    ap.add_argument("--music")
    ap.add_argument("--fit")
    ap.add_argument("--hook", default="A", choices=["A", "B"])
    ap.add_argument("--env", default="arena")
    a = ap.parse_args()
    words = json.load(open(os.path.join(D, "shuffle-v2", "shuffle-v2.words.json")))
    props, meta = build(words, a.voice or "shuffle-v2/voice.mix.wav", a.music, a.env, a.hook)
    json.dump(props, open(a.out, "w"))
    if a.fit:
        ep = dict(props["episode"]); ep["plays"] = {k: v["id"] for k, v in PL.items()}
        json.dump(ep, open(a.fit, "w")); json.dump(words, open(a.fit.replace(".json", ".words.json"), "w"))
    print(json.dumps(meta))
