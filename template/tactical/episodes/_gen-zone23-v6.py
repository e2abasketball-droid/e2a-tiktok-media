#!/usr/bin/env python3
"""E2A SPORTS - HOW TO BEAT THE 2-3 ZONE (V6.0 "The 2-3 Zone Breaker", owner brief 2026-11-28). Original E2A edit:
no graphics, colours, captions, voice, layout or edit order of the reference creator.
Plays (tactical/specs/_gen-zone23-v6.py, validator tools/zone23v6_validate.py PASS):
  P zone23v6-perimeter  the ball swings around the outside, the 2-3 shifts (what NOT to do)
  S zone23v6-shoot      common state -> branch A: X4 STAYS LOW  -> O4 shoots at the nail
  D zone23v6-dump       common state -> branch B: X4 STEPS UP   -> bounce pass to O5 behind him, layup
  K zone23v6-kick       common state -> branch C: X4 up + X5 COLLAPSES -> overhead pass to O2, corner three
The three branches are INDEPENDENT outcomes of the SAME catch (identical common state until the read): every branch
shot opens with a RESET (rewind to the catch, "RESET" stamp, numbered read tag), never as a sequel of the previous one.
Story (narration-locked cuts, Script A hook; --hook C = the alternative opening from the same take):
 01 HOOK    perimeter swing, the zone just shifts             "Stop passing around the two-three zone!"
 02 ZONE    overhead: two up, three down, the shift            "Two up top. Three down low. They just shift."
 03 HERE    flash + entry between the two high defenders       "Want to beat it? Get the ball HERE... at the free-throw line."
 04 CHOOSE  freeze at the catch, the middle defender, 3 lanes  "Now the middle defender has to choose."
 05 READ 01 X4 stays low -> SHOOT                             "If he stays low... SHOOT IT!"
 06 READ 02 RESET, X4 steps up -> DUMP to the short corner    "If he steps up... DUMP IT DOWN!"
 07 READ 03 RESET, X5 collapses -> KICK to the corner          "And if the corner defender collapses... KICK IT OUT!"
 08 RECAP   overhead, the catch, three rules                   "One catch. Three reads."
 09 CLOSE   entry replay into the catch, statement             "Don't just move the ball. Make the zone choose."
Every on-screen claim is gated by the validator truth windows. Basket at the top in every shot.
  python3 tactical/episodes/_gen-zone23-v6.py --out props.json [--hook A|C] [--fit ep.json] [--music p]"""
import argparse, json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
ZD = os.path.join(D, "zone23v6")
PLAYS = {k: json.load(open(os.path.join(T, "tactical", "plays", f"zone23v6-{n}.json")))
         for k, n in {"P": "perimeter", "S": "shoot", "D": "dump", "K": "kick"}.items()}
VAL = json.load(open(os.path.join(ZD, "validation", "zone23v6-tactical-validation.json")))
CAN = json.load(open(os.path.join(T, "tactical", "zone23v6", "e2a_zone23_v6.json")))
OFF = CAN["coordinates"]["engine_offset_s"]
GOLD, NAVY, WHITE, RED, GREEN, BLUE = "#C9A24D", "#0B1C3D", "#FFFFFF", "#E5483A", "#3BC46B", "#8EC5F0"
TRUTH = {b: {k: [[a + OFF, c + OFF] for a, c in v] for k, v in w.items()} for b, w in VAL["truth_windows_owner_s"].items()}
BRANCH = {"S": "shoot", "D": "dump", "K": "kick"}
E = lambda p: [round(-p[0], 3), p[1]]
CATCH_T = 1.50 + OFF                                     # K3: O4 catches at the nail (identical in S/D/K)
HOOP = [0.0, 1.575]
NAIL = E((0.25, 6.10))
O5_CATCH = E((1.52, 2.32))
O2_SPOT = E((6.95, 1.90))
MS, MD, MK = PLAYS["S"]["marks"], PLAYS["D"]["marks"], PLAYS["K"]["marks"]
MP = PLAYS["P"]["marks"]

LINES = {"A": [("hook", "Stop passing around the two-three zone!")],
         "C": [("hook", "One catch. Three ways to punish a two-three zone.")]}
BODY = [("zone", "Two up top. Three down low. They just shift."),
        ("here", "Want to beat it? Get the ball HERE... at the free-throw line."),
        ("choose", "Now the middle defender has to choose."),
        ("shoot", "If he stays low... SHOOT IT!"),
        ("dump", "If he steps up... DUMP IT DOWN!"),
        ("kick", "And if the corner defender collapses... KICK IT OUT!"),
        ("reads", "One catch. Three reads."),
        ("make", "Don't just move the ball. Make the zone choose.")]


def line_words(words, hook):
    res, i = {}, 0
    norm = lambda s: "".join(c for c in s.lower() if c.isalnum())
    for k, text in LINES[hook] + BODY:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w["text"]) for w in seg] == [norm(x) for x in text.split()], (k, [w["text"] for w in seg])
        res[k] = seg
        i += n
    assert i == len(words), (i, len(words))
    return res


orb = lambda tg, dist, pitch, yaw=0, fov=50: {"type": "orbit", "target": tg, "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
key = lambda at, rig, ease=None: {"at": round(at, 3), "rig": rig, **({"ease": ease} if ease else {})}
r3 = lambda x: round(x, 3)

# cameras (basket at the top: yaw in [-62, 0]); every shot checked with scripts/frame-fit.mts
CAM_HOOK = orb([2.94, 8.96, 0.6], 14.9, 52, -20, 66)       # broadcast, high behind the top: the whole perimeter swing (10/10)
CAM_HOOK2 = orb([2.94, 8.96, 0.6], 14.6, 52, -22, 66)
CAM_TOP = orb([-0.09, 9.97, 0.6], 19.0, 10, 0, 74)           # tactical overhead (10/10)
CAM_TOP2 = orb([-0.09, 9.97, 0.6], 18.7, 10, 0, 74)
CAM_ENTRY = orb([1.09, 8.77, 0.6], 11.6, 44, -10, 64)        # entry: O1 at the top, O4 flashing, X1/X2 split, X3-X5
CAM_ENTRY2 = orb([1.09, 8.77, 0.6], 11.3, 44, -12, 64)
CAM_CHOOSE = orb([2.44, 5.59, 0.6], 11.6, 62, -40, 58)       # behind the catch: O4, X4, both low corners, O2, X3
CAM_CHOOSE2 = orb([2.44, 5.59, 0.6], 11.3, 62, -40, 58)
CAM_SHOOT = orb([-1.07, 6.44, 0.6], 14.0, 62, -30, 56)       # O4, X4 and the late closeouts of X1/X2
CAM_SHOOT2 = orb([-1.07, 6.44, 0.6], 13.9, 62, -30, 56)
CAM_DUMP = orb([-1.17, 4.29, 0.6], 9.8, 62, -30, 58)         # O4, X4 stepping up, O5 behind him, X5
CAM_DUMP2 = orb([-1.17, 4.29, 0.6], 9.7, 62, -30, 58)
CAM_KICK = orb([-2.27, 4.13, 0.6], 13.0, 58, -30, 62)        # O4, X5 collapsing and closing out, O2 in the corner
CAM_KICK2 = orb([-2.27, 4.13, 0.6], 12.9, 58, -30, 62)
CAM_RECAP = orb([0.16, 7.32, 0.6], 19.2, 16, 0, 74)          # overhead, all ten at the catch, below the three rules
CAM_CLOSE = orb([-0.35, 8.92, 0.6], 10.3, 46, -10, 62)
CAM_CLOSE2 = orb([-0.35, 8.92, 0.6], 10.1, 46, -10, 62)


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


def gate(play, name, remap, fr, to):
    """first/last frame in [fr, to] (shot time) where the validator says the claim is true"""
    win = TRUTH[BRANCH[play]][name]
    ok = [et / 30 for et in range(int(fr * 30), int(to * 30) + 1) if any(a <= ptime(remap, et / 30) <= b for a, b in win)]
    assert ok, f"claim {name} ({play}) is never true in [{fr}, {to}]"
    return r3(max(fr, ok[0])), r3(min(to, ok[-1]))


ttl = lambda lines, gold, fr, to, y=250, size=110, **kw: {"type": "title", "lines": lines, "gold": gold, "reveal": "mask", "from": r3(fr), "to": r3(to), "y": y, "size": size, **kw}
chip = lambda text, fr, to, tone="gold", y=330, size=60: {"type": "chip", "text": text, "tone": tone, "align": "center", "size": size, "from": r3(fr), "to": r3(to), "y": y}
pin = lambda p, text, fr, to, tone="gold", size=44: {"type": "pin", "player": p, "text": text, "tone": tone, "from": r3(fr), "to": r3(to), "size": size}
mk = lambda p, fr, to: {"type": "marker", "player": p, "team": "attack" if p[0] == "O" else "defense", "from": r3(fr), "to": r3(to)}
lane = lambda src, dst, col, fr, to, w=1.6, **kw: {"type": "passLane", "src": src, "dst": dst, "color": col, "w": w, "from": r3(fr), "to": r3(to), **kw}
stamp = lambda text, fr, to, y=110: {"type": "stamp", "text": text, "tone": "gold", "y": y, "instant": True, "from": r3(fr), "to": r3(to)}
section = lambda n, text, fr, to, y=250: {"type": "section", "n": n, "text": text, "y": y, "from": r3(fr), "to": r3(to)}
cov = lambda fr, to, **kw: {"type": "coverage", "scheme": "2-3m", "stable": True, "labelYaw": 90, "from": r3(fr), "to": r3(to), **kw}
space = lambda at, fr, to, r=1.0, col=GOLD: {"type": "openSpace", "at": at, "r": r, "color": col, "from": r3(fr), "to": r3(to)}
spot = lambda p, fr, to, r=0.8: {"type": "spot", "player": p, "r": r, "from": r3(fr), "to": r3(to)}
RESET = lambda: [{"type": "rewind", "from": 0.0, "to": 0.28}, stamp("RESET · SAME CATCH", 0.0, 0.9, 110)]


def build(words, voice, music, env, hook):
    W = line_words(words, hook)
    s0 = lambda k: W[k][0]["start"]
    e0 = lambda k: W[k][-1]["end"]
    wd = lambda k, i: W[k][i]["start"]
    t_end = r3(e0("make") + 1.0)
    cuts = {"hook": 0.0, "zone": s0("zone") - 0.10, "here": s0("here") - 0.12, "choose": s0("choose") - 0.12, "shoot": s0("shoot") - 0.12,
            "dump": s0("dump") - 0.12, "kick": s0("kick") - 0.12, "recap": s0("reads") - 0.12, "close": s0("make") - 0.12}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    Lw = lambda k, i, sh: wd(k, i) - cuts[sh]
    Ew = lambda k, i, sh: W[k][i]["end"] - cuts[sh]
    shots = []

    # 01 HOOK: the perimeter swing, the zone just shifts ---------------------------------------------------------------
    d = dur["hook"]
    rm = [[0, 0.45], [d, min(PLAYS["P"]["duration"], 0.45 + d)]]
    if hook == "A":
        title = {**ttl(["STOP PASSING", "AROUND IT."], [1], 0.0, d, 250, 104), "noOut": False}
    else:
        title = {**ttl(["ONE CATCH.", "THREE WAYS."], [1], 0.0, d, 250, 108), "noOut": False}
    shots.append({"id": "hook", "name": f"01 HOOK ({hook}): the ball goes around the outside, the 2-3 just shifts", "at": 0.0, "play": "P", "remap": rm,
                  "camera": [key(0, CAM_HOOK), key(d, CAM_HOOK2, "inOut")],
                  "ov3": [cov(0.0, d + 0.3, mode="full"),
                          {"type": "ballPath", "src": "O1", "dst": "O3", "color": WHITE, "draw": 0.25, "from": r3(inv(rm, MP["rel1"]) - 0.2), "to": r3(inv(rm, MP["c1"]) + 0.3)}],
                  "screen": [stamp("E2A SPORTS", 0.0, d), title]})

    # 02 ZONE: overhead, two up, three down, they shift -------------------------------------------------------------------
    d = dur["zone"]
    rw = 0.3
    ttwo, tthree, tshift = Lw("zone", 0, "zone"), Lw("zone", 3, "zone"), Lw("zone", 8, "zone")
    rm = [[0, min(PLAYS["P"]["duration"], 0.45 + dur["hook"])], [rw, 0.35], [tshift, MP["rel2"]], [d, min(PLAYS["P"]["duration"], MP["c2"] + 0.1)]]
    shots.append({"id": "zone", "name": "02 ZONE (overhead): two up top, three down low, they just shift", "at": r3(cuts["zone"]), "play": "P", "remap": rm,
                  "camera": [key(0, CAM_HOOK2), key(rw + 0.35, CAM_TOP, "inOut"), key(d, CAM_TOP2, "inOut")],
                  "ov3": [cov(0.0, d + 0.3, mode="active", labels="active", active=["X1", "X2"], dim=0.35,
                              activeKeys=[[r3(ttwo - 0.05), ["X1", "X2"]], [r3(tthree - 0.05), ["X3", "X4", "X5"]], [r3(tshift - 0.1), ["X1", "X2", "X3", "X4", "X5"]]])],
                  "screen": [{"type": "rewind", "from": 0.0, "to": rw},
                             ttl(["TWO UP."], [0], ttwo - 0.05, tthree - 0.08, 250, 112),
                             ttl(["THREE DOWN."], [0], tthree - 0.05, tshift - 0.08, 250, 112),
                             {**ttl(["THEY JUST", "SHIFT."], [1], tshift - 0.05, d, 250, 104), "noOut": False}]})

    # 03 HERE: flash + entry pass between the two high defenders, catch at the free-throw line -----------------------------
    d = dur["here"]
    tbeat, there, tat, tline = Lw("here", 2, "here"), Lw("here", 7, "here"), Lw("here", 8, "here"), Lw("here", 11, "here")
    rm = [[0, 0.1], [there, 1.62], [tline + 0.15, CATCH_T], [d, CATCH_T + 0.06]]
    t_rel1, t_catch = inv(rm, MS["rel1"]), inv(rm, CATCH_T)
    g0, g1 = gate("S", "o4_in_gap", rm, there - 0.1, d)
    h0, h1 = gate("S", "two_high_three_low", rm, 0.0, d)
    shots.append({"id": "here", "name": "03 HERE: O4 flashes into the gap, entry pass between X1 and X2, catch at the free-throw line", "at": r3(cuts["here"]),
                  "play": "S", "remap": rm,
                  "camera": [key(0, CAM_TOP2), key(0.45, CAM_ENTRY, "inOut"), key(t_rel1, CAM_ENTRY, "inOut"), key(d, CAM_ENTRY2, "inOut")],
                  "ov3": [cov(h0, min(h1, t_catch + 0.2), mode="active", active=["X1", "X2", "X4"], dim=0.4),
                          mk("O4", tbeat - 0.1, d + 0.3),
                          {"type": "route", "player": "O4", "t0": 0.75, "t1": CATCH_T, "color": GOLD, "draw": 0.55, "width": 0.15, "consume": True,
                           "from": r3(tbeat), "to": r3(t_catch + 0.1)},
                          {"type": "spot", "at": NAIL, "r": 0.95, "from": r3(g0), "to": r3(d + 0.3)},
                          lane("O1", "O4", GOLD, t_rel1 - 0.35, t_catch + 0.05, 1.8, dstAt=CATCH_T)],
                  "screen": [pin("O4", "HERE", g0, tline - 0.1, "gold", 46),
                             {**ttl(["THE", "HIGH POST"], [1], tline - 0.1, d, 250, 108), "noOut": False},
                             {"type": "freeze", "from": r3(t_catch + 0.02), "to": r3(d)}]})

    # 04 CHOOSE: the catch; the middle defender has to choose; three lanes ------------------------------------------------
    d = dur["choose"]
    tmid, tch = Lw("choose", 2, "choose"), Lw("choose", 6, "choose")
    rm = [[0, CATCH_T + 0.06], [d, CATCH_T + 0.12]]
    shots.append({"id": "choose", "name": "04 CHOOSE: freeze at the catch, the middle defender X4, three lanes (rim, short corner, corner)", "at": r3(cuts["choose"]),
                  "play": "S", "remap": rm,
                  "camera": [key(0, CAM_ENTRY2), key(0.6, CAM_CHOOSE, "inOut"), key(d, CAM_CHOOSE2, "inOut")],
                  "ov3": [mk("O4", 0.0, d + 0.3), mk("X4", tmid - 0.15, d + 0.3), spot("X4", tmid - 0.1, d + 0.3, 0.75),
                          cov(tmid - 0.15, d + 0.3, mode="active", active=["X4"], labels="active", dim=0.3),
                          lane("O4", HOOP, GOLD, tch - 0.05, d + 0.3, 1.4), lane("O4", "O5", BLUE, tch + 0.1, d + 0.3, 1.4),
                          lane("O4", "O2", WHITE, tch + 0.25, d + 0.3, 1.4)],
                  "screen": [{"type": "freeze", "from": 0.0, "to": r3(d)},
                             pin("X4", "MIDDLE", tmid - 0.05, d, "red", 44),
                             {**ttl(["HE HAS TO", "CHOOSE."], [1], tch - 0.1, d, 250, 112), "noOut": False}]})

    # 05 READ 01: X4 stays low -> SHOOT -----------------------------------------------------------------------------------
    d = dur["shoot"]
    tst, tlow, tsh = Lw("shoot", 2, "shoot"), Lw("shoot", 3, "shoot"), Lw("shoot", 4, "shoot")
    rm = [[0, CATCH_T + 0.12], [tsh, MS["rel"]], [d, min(PLAYS["S"]["duration"], MS["make"] + 0.45)]]
    t_rel, t_make = inv(rm, MS["rel"]), inv(rm, MS["make"])
    l0, l1 = gate("S", "x4_low", rm, tst - 0.1, t_rel)
    o0, o1 = gate("S", "o4_open", rm, 0.0, t_rel)
    shots.append({"id": "shoot", "name": "05 READ 01: If he stays low... SHOOT IT! (X4 holds the paint, O4 rises at the nail)", "at": r3(cuts["shoot"]),
                  "play": "S", "remap": rm,
                  "camera": [key(0, CAM_CHOOSE2), key(0.5, CAM_SHOOT, "inOut"), key(t_rel, CAM_SHOOT, "inOut"), key(d, CAM_SHOOT2, "inOut")],
                  "ov3": [mk("O4", 0.0, t_rel + 0.3), mk("X4", 0.0, d + 0.3), space(NAIL, o0, o1, 1.05),
                          {"type": "shotWindow", "shooter": "O4", "t0": CATCH_T, "t1": MS["rel"], "defender": "X2", "from": r3(max(0.2, tst - 0.2)), "to": r3(t_rel + 0.5)},
                          {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(t_make), "to": r3(d + 0.3)}],
                  "screen": [section("01", "STAYS LOW", 0.05, d, 250),
                             pin("X4", "LOW", l0, l1, "red", 44),
                             chip("SHOOT IT.", t_make, d, "gold", 380, 72)]})

    # 06 READ 02: RESET, X4 steps up -> DUMP IT DOWN ------------------------------------------------------------------------
    d = dur["dump"]
    tsteps, tdump = Lw("dump", 2, "dump"), Lw("dump", 4, "dump")
    rm = [[0, CATCH_T + 0.18], [0.28, CATCH_T], [tdump, MD["rel"]], [d, min(PLAYS["D"]["duration"], MD["make"] + 0.3)]]
    t_rel, t_dc, t_make = inv(rm, MD["rel"]), inv(rm, MD["catch"]), inv(rm, MD["make"])
    u0, u1 = gate("D", "x4_up", rm, 0.3, t_dc)
    f0, f1 = gate("D", "o5_open", rm, 0.3, t_dc + 0.2)
    shots.append({"id": "dump", "name": "06 READ 02 (RESET to the same catch): If he steps up... DUMP IT DOWN! (bounce pass behind X4, layup)",
                  "at": r3(cuts["dump"]), "play": "D", "remap": rm,
                  "camera": [key(0, CAM_SHOOT2), key(0.35, CAM_DUMP, "inOut"), key(t_rel, CAM_DUMP, "inOut"), key(d, CAM_DUMP2, "inOut")],
                  "ov3": [mk("O4", 0.3, t_rel + 0.3), mk("X4", 0.3, d + 0.3), mk("O5", f0, d + 0.3), {"type": "covGhost", "id": "X4", "at": CATCH_T, "from": r3(u0), "to": r3(t_dc)},
                          space(O5_CATCH, f0, f1, 0.95, BLUE), lane("O4", "O5", BLUE, t_rel - 0.25, t_dc + 0.1, 1.8, dstAt=MD["catch"]),
                          {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(t_make), "to": r3(d + 0.3)}],
                  "screen": RESET() + [section("02", "STEPS UP", 0.3, d, 250),
                                       pin("X4", "UP", u0, min(u1, t_rel + 0.2), "red", 44),
                                       chip("DUMP IT.", t_make, d, "blue", 380, 72)]})

    # 07 READ 03: RESET, X5 collapses -> KICK IT OUT -----------------------------------------------------------------------
    d = dur["kick"]
    tcorner, tcol, tkick = Lw("kick", 3, "kick"), Lw("kick", 5, "kick"), Lw("kick", 6, "kick")
    rm = [[0, CATCH_T + 0.18], [0.28, CATCH_T], [tkick, MK["rel"]], [d, min(PLAYS["K"]["duration"], MK["make"] + 0.25)]]
    t_rel, t_kc, t_shot, t_make = inv(rm, MK["rel"]), inv(rm, MK["catch"]), inv(rm, MK["shot"]), inv(rm, MK["make"])
    c0, c1 = gate("K", "x5_collapsed", rm, 0.3, t_kc)
    w0, w1 = gate("K", "o2_open", rm, 0.3, t_kc + 0.1)
    shots.append({"id": "kick", "name": "07 READ 03 (RESET to the same catch): And if the corner defender collapses... KICK IT OUT! (corner three)",
                  "at": r3(cuts["kick"]), "play": "K", "remap": rm,
                  "camera": [key(0, CAM_DUMP2), key(0.35, CAM_KICK, "inOut"), key(t_rel, CAM_KICK, "inOut"), key(d, CAM_KICK2, "inOut")],
                  "ov3": [mk("O4", 0.3, t_rel + 0.3), mk("X5", 0.3, d + 0.3), mk("O2", w0, d + 0.3), mk("X4", 0.3, tcol),
                          space(O2_SPOT, w0, w1, 1.1, GOLD), lane("O4", "O2", GOLD, t_rel - 0.25, t_kc + 0.1, 1.8, dstAt=MK["catch"]),
                          {"type": "closeout", "id": "X5", "t0": MK["rel"], "t1": MK["shot"], "late": MK["shot"], "label": True, "from": r3(t_rel + 0.1), "to": r3(d + 0.3)},
                          {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(t_make), "to": r3(d + 0.3)}],
                  "screen": RESET() + [section("03", "COLLAPSES", 0.3, d, 250),
                                       pin("X5", "HELP", c0, c1, "red", 44),
                                       chip("KICK IT.", t_make, d, "gold", 380, 72)]})

    # 08 RECAP: overhead, the catch, three rules ----------------------------------------------------------------------------
    d = dur["recap"]
    rm = [[0, CATCH_T + 0.3], [0.25, CATCH_T + 0.1], [d, CATCH_T + 0.12]]
    a1, a2, a3 = 0.2, 0.2 + (d - 0.5) / 3, 0.2 + 2 * (d - 0.5) / 3
    shots.append({"id": "recap", "name": "08 RECAP (overhead): STAYS LOW? SHOOT. / STEPS UP? DUMP. / COLLAPSES? KICK. (the brand font has no arrow glyph)", "at": r3(cuts["recap"]), "play": "S",
                  "remap": rm, "camera": [key(0, CAM_KICK2), key(0.4, CAM_RECAP, "inOut"), key(d, CAM_RECAP)],
                  "ov3": [mk("O4", 0.2, d + 0.3), mk("X4", 0.2, d + 0.3), mk("X5", a3 - 0.1, d + 0.3),
                          lane("O4", HOOP, GOLD, a1, d + 0.3, 1.6), lane("O4", "O5", BLUE, a2, d + 0.3, 1.6), lane("O4", "O2", WHITE, a3, d + 0.3, 1.6)],
                  "screen": [{"type": "rewind", "from": 0.0, "to": 0.25}, {"type": "freeze", "from": 0.25, "to": r3(d)},
                             ttl(["STAYS LOW? SHOOT."], [], a1, d, 230, 84, hold=1),
                             ttl(["STEPS UP? DUMP."], [], a2, d, 340, 84, hold=1),
                             ttl(["COLLAPSES? KICK."], [], a3, d, 450, 84, hold=1)]})

    # 09 CLOSE: entry replay into the catch; Make the zone choose --------------------------------------------------------
    d = dur["close"]
    tmake = Lw("make", 5, "close")
    rm = [[0, 0.5], [tmake + 0.2, CATCH_T], [d, CATCH_T + 0.06]]
    t_c = inv(rm, CATCH_T)
    shots.append({"id": "close", "name": "09 CLOSE: Don't just move the ball. Make the zone choose. (entry replay into the catch, logo)", "at": r3(cuts["close"]),
                  "play": "S", "remap": rm,
                  "camera": [key(0, CAM_CLOSE), key(t_c, CAM_CLOSE2, "inOut"), key(d, CAM_CLOSE2)],
                  "ov3": [mk("O4", 0.0, d + 0.3), {"type": "spot", "at": NAIL, "r": 0.95, "from": r3(t_c - 0.3), "to": r3(d + 0.3)},
                          lane("O1", "O4", GOLD, inv(rm, MS["rel1"]) - 0.3, t_c + 0.1, 1.8, dstAt=CATCH_T)],
                  "screen": [{"type": "freeze", "from": r3(t_c + 0.02), "to": r3(d)},
                             {**ttl(["MAKE THE ZONE", "CHOOSE."], [1], tmake - 0.1, d, 250, 108), "noOut": False},
                             {"type": "logo", "from": r3(d - 0.95), "to": r3(d), "y": 1430, "width": 260}]})

    kw = ["Stop", "zone!", "Two", "Three", "shift.", "HERE...", "free-throw", "middle", "choose.", "low...", "SHOOT", "up...", "DUMP", "corner",
          "collapses...", "KICK", "catch.", "reads.", "Make", "punish"]
    ep = {"id": f"e2a-how-to-beat-23-zone-v1-{hook}", "title": "HOW TO BEAT THE 2-3 ZONE", "fps": 30, "voice": voice, "tail": r3(t_end - words[-1]["end"]),
          "autoSfx": False, "pinV2": True, "env": env, "athleteRenderer": "v33", "words": words,
          "subtitleGroups": [len(t.split()) for _, t in LINES[hook] + BODY], "subtitleBlock": True, "subtitleCommas": True, "subtitleY": 1400,
          "keywords": kw, "gradeBottom": 0.3, "shots": shots, "plays": PLAYS}
    if music:
        ep["music"] = {"src": music, "volume": 1}
    return {"episode": ep}, {"duration": t_end, "cuts": {k: r3(v) for k, v in cuts.items()}, "dur": dur}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--voice")
    ap.add_argument("--music")
    ap.add_argument("--fit")
    ap.add_argument("--hook", default="A", choices=["A", "C"])
    ap.add_argument("--env", default="cinema")
    a = ap.parse_args()
    words = json.load(open(os.path.join(ZD, f"zone23v6-{a.hook}.words.json")))
    props, meta = build(words, a.voice or f"zone23v6/mix-{a.hook}.wav", a.music, a.env, a.hook)
    json.dump(props, open(a.out, "w"))
    if a.fit:
        ep = dict(props["episode"]); ep["plays"] = {k: v["id"] for k, v in PLAYS.items()}
        json.dump(ep, open(a.fit, "w")); json.dump(words, open(a.fit.replace(".json", ".words.json"), "w"))
    print(json.dumps(meta))
