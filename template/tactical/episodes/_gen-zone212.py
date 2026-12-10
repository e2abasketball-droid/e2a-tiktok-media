#!/usr/bin/env python3
"""E2A SPORTS - BASKETBALL IQ - HOW TO BEAT A 2-1-2 ZONE V1 (owner brief 2026-11-30 15:27Z, "ONE WING CATCH. FOUR READS.").
Original E2A edit: the reference video (Pick & Read style) was analysed for structure only; none of its footage, graphics,
colours, captions, music or CTA is used.

Plays (tactical/specs/_gen-zone212.py, validator tools/zone212_validate.py PASS; frames = what the engine draws):
  S zone212-shoot   X5 STAYS HOME, X2 late from the top          -> O2 catch-and-shoot three
  D zone212-dump    X5 JUMPS OUT (bump), X3 held by O4           -> bounce pass to O5 behind X5, layup (no dunk)
  M zone212-middle  X5 jumps out, X3 SINKS to the block          -> O4 flashes to the nail, catch, jumper
  K zone212-kick    = MIDDLE until O4's catch (nested), then X1 + X2 BOTH collapse on O4 -> skip to O3, three
All four are identical until the wing pass is in the air (0.82 s): the BRANCH POINT. Every read after the first opens
with a RESET (rewind) to the same pass; READ 4 rewinds only to O4's catch (it is a branch of READ 3).

Story (cuts locked to the narration, one Nathaniel take; --hook B / C = alternative openings from the same take):
 01 HOOK     camera A: the ball at the top, the 2-1-2 waiting      "Here's how you break a two-one-two zone."
 02 SHAPE    camera B overhead, 2 / 1 / 2 lit in turn               "Two on top. One in the middle. Two at the rim."
 03 GAP      the wing between the top and the bottom line           "The hole is on the wing, right between ..."
 04 ENTRY    camera C: O1 attacks the slot, wing pass               "Swing it there."
 05 CHOOSE   camera D: ball in the air, freeze, X5 ring, 4 tabs     "Now the low defender has to choose."
 06 READ 1   camera E: X5 stays home -> SHOOT                       "He stays home? Let it fly."
 07 READ 2   RESET, camera F: X5 jumps out -> DUMP (Space Reveal)    "He jumps out? Drop it in behind him."
 08 READ 3   RESET, camera G: X3 sinks -> MIDDLE                    "He jumps out, and the middle man sinks? Hit the high post."
 09 READ 4   rewind to O4's catch, camera H: top collapse -> KICK   "And if both top guards crash on him? Kick it out. Punish the help."
 10 RECAP    camera I overhead, four arrows, four tabs lit          "One wing catch. Four reads. Shoot. Dump. Middle. Kick."
 11 OUTRO    logo                                                   "Follow for more European basketball."
Every on-screen claim is gated by the validator truth windows (gate()). Basket at the top in every shot, no orbit.
  python3 tactical/episodes/_gen-zone212.py --out props.json [--hook A|B|C] [--fit ep.json] [--music p]"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from _e2a_space_reveal import SpaceReveal  # noqa: E402

T = os.path.dirname(os.path.dirname(D))
ZD = os.path.join(D, "zone212")
PLAYS = {k: json.load(open(os.path.join(T, "tactical", "plays", f"zone212-{n}.json")))
         for k, n in {"S": "shoot", "D": "dump", "M": "middle", "K": "kick"}.items()}
BR = {"S": "shoot", "D": "dump", "M": "middle", "K": "kick"}
VAL = json.load(open(os.path.join(ZD, "validation", "zone212-validation.json")))
OFF = 0.6
GOLD, NAVY, WHITE, RED, BLUE = "#C9A24D", "#0B1C3D", "#FFFFFF", "#E5483A", "#6EA8FF"
TRUTH = {b: {k: [[a + OFF, c + OFF] for a, c in v] for k, v in w.items()} for b, w in VAL["truth_windows_owner_s"].items()}
AUD = VAL["defensive_audit"]
o = lambda t: round(t + OFF, 3)                 # owner -> engine time
E = lambda p: [round(-p[0], 3), p[1]]           # owner -> engine coordinates
r3 = lambda x: round(x, 3)
MS, MD, MM, MK = (PLAYS[k]["marks"] for k in "SDMK")
HOOP = [0.0, 1.575]
BRANCH_T = o(0.80)                               # wing pass in the air, before any branch diverges (validator: 0.82)
NAIL = E((-0.12, 5.98))
WING = E((5.60, 5.70))

# Space Reveal (reused from the 3-2 V6): X5 leaves the block, O5 slides behind him, bounce pass lane (DUMP branch)
x5_on = next(a["onset"] for a in AUD["dump"]["X5"] if "CLOSES OUT" in a["cause"])
EV_D = {"DEFENDER_HELP_COMMIT": o(x5_on), "BASELINE_CUT_START": o(1.20), "PASSING_LANE_OPEN": o(1.52), "HIGH_LOW_PASS_RELEASE": MD["rel"],
        "CUTTER_CATCH": MD["catch"]}
SR = SpaceReveal(os.path.join(ZD, "zone212-dump.frames.json"), EV_D, helper="X5", cutter="O5", passer="O2", min_clear=1.3, r=0.95)

HOOKS = {"A": ("hooka", "Here's how you break a two-one-two zone."), "B": ("hookb", "This one pass gives you four different reads."),
         "C": ("hookc", "Watch how this defender changes everything.")}
BODY = [("form", "Two on top. One in the middle. Two at the rim."),
        ("gap", "The hole is on the wing, right between the top and the bottom."),
        ("swing", "Swing it there."),
        ("choose", "Now the low defender has to choose."),
        ("shoot", "He stays home? Let it fly."),
        ("dump", "He jumps out? Drop it in behind him."),
        ("middle", "He jumps out, and the middle man sinks? Hit the high post."),
        ("kick", "And if both top guards crash on him? Kick it out. Punish the help."),
        ("recap", "One wing catch. Four reads. Shoot. Dump. Middle. Kick."),
        ("follow", "Follow for more European basketball.")]
READS = ["SHOOT", "DUMP", "MIDDLE", "KICK"]

orb = lambda tg, dist, pitch, yaw=0, fov=56: {"type": "orbit", "target": tg, "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
key = lambda at, rig, ease=None: {"at": round(at, 3), "rig": rig, **({"ease": ease} if ease else {})}

# cameras A-I (engine coordinates; scripts/fit-search.mts over each shot's play window, then frame-fit on the episode)
CAM_A0 = orb([-0.4, 9.9, 0.6], 9.4, 60, -6, 58)            # A hook: behind the ball at the top, the 2-1-2 in front
CAM_A1 = orb([-0.4, 9.6, 0.6], 8.7, 60, -6, 58)            #   slow push-in
CAM_B = orb([0.06, 7.8, 0.6], 20.0, 20, 0, 64)             # B formation overhead (all ten)
CAM_B2 = orb([0.06, 7.7, 0.6], 19.4, 20, 0, 64)
CAM_C = orb([-0.9, 8.2, 0.6], 12.0, 56, -20, 56)           # C wing entry: O1, O2, X2, X5, O5, X3, O4
CAM_C2 = orb([-0.9, 8.0, 0.6], 11.6, 56, -20, 56)
CAM_D = orb([-2.4, 6.4, 0.6], 11.6, 58, -22, 56)           # D defender choice: push-in on X5 + O2 + O5
CAM_D2 = orb([-3.0, 5.6, 0.6], 9.6, 58, -24, 56)
CAM_E = orb([-2.2, 5.3, 0.6], 13.6, 60, -22, 56)           # E outside shot: O2, X2 late, X5 home, O5
CAM_F = orb([-2.5, 5.2, 0.6], 13.8, 60, -20, 56)           # F dump: O2, X5 out, O5 baseline, X4, X3
CAM_F2 = orb([-2.2, 4.4, 0.6], 12.6, 60, -20, 56)
CAM_G = orb([-1.6, 6.2, 0.6], 14.0, 58, -20, 56)           # G middle: X5 out, X3 sinks, O4 flash, X1/X2
CAM_H = orb([1.6, 6.1, 0.6], 15.0, 58, 6, 56)              # H kick-out: O4, X1 + X2 collapse, O3 left wing
CAM_I = orb([0.06, 7.6, 0.6], 19.6, 18, 0, 64)             # I recap overhead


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
    win = TRUTH[BR[play]][name]
    ok = [x / 30 for x in range(int(fr * 30), int(to * 30) + 1) if any(a <= ptime(remap, x / 30) <= b for a, b in win)]
    assert ok, f"claim {name} ({play}) is never true in [{fr}, {to}]"
    return r3(max(fr, ok[0])), r3(min(to, ok[-1]))


def check_speed(rm, sid, cap=1.2):
    """forward play never faster than 1.2x real time (slow motion allowed; the rewinds go backwards on purpose)"""
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if b > a and pb > pa and (pb - pa) / (b - a) > cap:
            raise AssertionError(f"{sid}: remap segment {a}->{b} runs at {(pb - pa) / (b - a):.2f}x")


ttl = lambda lines, gold, fr, to, y=250, size=108, **kw: {"type": "title", "lines": lines, "gold": gold, "reveal": "mask", "from": r3(fr), "to": r3(to), "y": y, "size": size, **kw}
chip = lambda text, fr, to, tone="gold", y=380, size=72: {"type": "chip", "text": text, "tone": tone, "align": "center", "size": size, "from": r3(fr), "to": r3(to), "y": y}
pin = lambda p, text, fr, to, tone="gold", size=44: {"type": "pin", "player": p, "text": text, "tone": tone, "from": r3(fr), "to": r3(to), "size": size}
mk = lambda p, fr, to: {"type": "marker", "player": p, "team": "attack" if p[0] == "O" else "defense", "from": r3(fr), "to": r3(to)}
lane = lambda src, dst, col, fr, to, w=1.6, **kw: {"type": "passLane", "src": src, "dst": dst, "color": col, "w": w, "from": r3(fr), "to": r3(to), **kw}
stamp = lambda text, fr, to, y=110: {"type": "stamp", "text": text, "tone": "gold", "y": y, "instant": True, "from": r3(fr), "to": r3(to)}
cov = lambda fr, to, **kw: {"type": "coverage", "scheme": "2-1-2", "stable": True, "labelYaw": 90, "from": r3(fr), "to": r3(to), **kw}
space = lambda at, fr, to, r=1.0, col=GOLD: {"type": "openSpace", "at": at, "r": r, "color": col, "from": r3(fr), "to": r3(to)}
ring = lambda p, fr, to, col=RED, size=0.9: {"type": "lockRing", "player": p, "color": col, "size": size, "from": r3(fr), "to": r3(to)}
glow = lambda fr, to: {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(fr), "to": r3(to)}
reads = lambda keys, fr, to, y=1250: {"type": "reads", "labels": READS, "keys": [[r3(a), n] for a, n in keys], "y": y, "size": 40, "from": r3(fr), "to": r3(to)}


def line_words(words, hook):
    res, i = {}, 0
    norm = lambda s: "".join(c for c in s.lower() if c.isalnum())
    for k, text in [HOOKS[hook]] + BODY:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w["text"]) for w in seg] == [norm(x) for x in text.split()], (k, [w["text"] for w in seg])
        res[k] = seg
        i += n
    assert i == len(words), (i, len(words))
    return res


def build(words, voice, music, env, hook):
    W = line_words(words, hook)
    hk = HOOKS[hook][0]
    s0 = lambda k: W[k][0]["start"]
    t_end = r3(W["follow"][-1]["end"] + 1.1)
    order = ["hook", "form", "gap", "swing", "choose", "shoot", "dump", "middle", "kick", "recap", "follow"]
    cuts = {"hook": 0.0, **{k: r3(s0(k) - 0.12) for k in order[1:]}}
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda line, i, sh: W[line][i]["start"] - cuts[sh]       # word start, shot-local
    shots = []

    def add(sid, name, play, rm, cam, ov3, screen):
        check_speed(rm, sid)
        shots.append({"id": sid, "name": name, "at": cuts[sid], "play": play, "remap": rm, "camera": cam, "ov3": ov3, "screen": screen})

    # 01 HOOK (camera A): the ball at the top, O1 starts to attack, the 2-1-2 waits ------------------------------------
    d = dur["hook"]
    rm = [[0, o(-0.45)], [d, o(0.50)]]     # O1 attacks the right slot in slow motion; the 2-1-2 waits
    title = {"A": ["BEAT THE", "2-1-2 ZONE"], "B": ["ONE PASS.", "FOUR READS."], "C": ["WATCH THIS", "DEFENDER."]}[hook]
    hov = [cov(0.0, d + 0.3, mode="full")]
    if hook == "C":
        hov.append(ring("X5", 0.2, d + 0.3))
    add("hook", f"01 HOOK ({hook}): ball at the top, the 2-1-2 set", "S", rm, [key(0, CAM_A0), key(d, CAM_A1, "inOut")], hov,
        [stamp("BASKETBALL IQ", 0.0, d), {**ttl(title, [1], 0.0, d, 250, 112), "noOut": False}])

    # 02 SHAPE (camera B overhead): two on top, one in the middle, two low --------------------------------------------
    d = dur["form"]
    t2, t1, t3 = L("form", 0, "form"), L("form", 3, "form"), L("form", 7, "form")
    rm = [[0, o(0.50)], [0.3, o(-0.2)], [d, o(0.05)]]   # short rewind: the set before the drive
    s0f, s1f = gate("S", "shape_212", rm, 0.0, d)
    add("form", "02 SHAPE (overhead): two on top / one in the middle / two low, lit in turn", "S", rm,
        [key(0, CAM_A1), key(0.55, CAM_B, "inOut"), key(d, CAM_B2, "inOut")],
        [cov(s0f, d + 0.3, mode="active", labels="active", active=["X1", "X2"], dim=0.35,
             activeKeys=[[r3(t2 - 0.05), ["X1", "X2"]], [r3(t1 - 0.05), ["X3"]], [r3(t3 - 0.05), ["X4", "X5"]]])],
        [{"type": "rewind", "from": 0.0, "to": 0.3}, ttl(["TWO TOP."], [0], t2 - 0.05, t1 - 0.08, 250, 112),
         ttl(["ONE MIDDLE."], [0], t1 - 0.05, t3 - 0.08, 250, 112),
         {**ttl(["TWO LOW."], [0], t3 - 0.05, d, 250, 112), "noOut": False}])

    # 03 GAP: the wing between the top line (X2) and the bottom line (X5) ---------------------------------------------
    d = dur["gap"]
    tw, tb = L("gap", 4, "gap"), L("gap", 6, "gap")
    rm = [[0, o(0.05)], [d, o(0.40)]]
    add("gap", "03 GAP: the right wing, between X2 (top) and X5 (bottom): O2 lifts into it", "S", rm,
        [key(0, CAM_B2), key(0.6, CAM_C, "inOut"), key(d, CAM_C2, "inOut")],
        [cov(0.0, d + 0.3, mode="active", labels="active", active=["X2", "X5"], dim=0.3),
         mk("O2", tw - 0.1, d + 0.3),
         {"type": "spot", "at": WING, "r": 1.25, "from": r3(tw - 0.05), "to": r3(d + 0.3)}],
        [pin("O2", "WING GAP", tb - 0.05, d, "gold", 46),
         {**ttl(["ATTACK THE", "WING GAP"], [1], tw - 0.1, d, 250, 108), "noOut": False}])

    # 04 ENTRY (camera C): O1 attacks the slot, the wing pass goes up ---------------------------------------------------
    d = dur["swing"]
    rm = [[0, o(0.40)], [d, BRANCH_T]]
    add("swing", "04 ENTRY: wing pass O1 -> O2 released (ball in the air at the cut)", "S", rm,
        [key(0, CAM_C2), key(d, CAM_D, "inOut")],
        [mk("O2", 0.0, d + 0.3), lane("O1", "O2", GOLD, 0.0, d + 0.3, 1.8, dstAt=MS["catch1"])],
        [chip("SWING IT.", 0.1, d, "gold", 380, 72)])

    # 05 CHOOSE (camera D): ball in the air, freeze, X5 ringed, four read tabs appear -----------------------------------
    d = dur["choose"]
    tlow, tch = L("choose", 2, "choose"), L("choose", 6, "choose")
    rm = [[0, BRANCH_T], [d, BRANCH_T + 0.02]]
    add("choose", "05 DEFENDER CHOICE: freeze with the ball in the air (the branch point), X5 ringed, the four reads", "S", rm,
        [key(0, CAM_D), key(d, CAM_D2, "inOut")],
        [mk("O2", 0.0, d + 0.3), mk("O5", 0.0, d + 0.3), ring("X5", tlow - 0.1, d + 0.3),
         cov(tlow - 0.15, d + 0.3, mode="active", active=["X5"], labels="active", dim=0.3)],
        [{"type": "freeze", "from": 0.0, "to": r3(d)}, {"type": "focus", "player": "X5", "r": 300, "strength": 0.45, "from": r3(tlow - 0.1), "to": r3(d)},
         pin("X5", "LOW", tlow - 0.05, d, "red", 44),
         {**ttl(["HE HAS TO", "CHOOSE."], [1], tch - 0.1, d, 250, 112), "noOut": False},
         reads([(0.0, -1)], tch + 0.15, d + 0.4)])

    # 06 READ 1 (camera E): X5 stays home -> SHOOT -----------------------------------------------------------------------
    d = dur["shoot"]
    tst, tfly = L("shoot", 1, "shoot"), L("shoot", 4, "shoot")
    rm = [[0, BRANCH_T + 0.02], [tfly + 0.15, MS["rel"]], [d, min(PLAYS["S"]["duration"], MS["make"] + 0.35)]]
    t_rel, t_make = inv(rm, MS["rel"]), inv(rm, MS["make"])
    h0, h1 = gate("S", "x5_inside", rm, 0.0, t_rel)
    w0, w1 = gate("S", "o2_open", rm, 0.0, t_rel)
    add("shoot", "06 READ 1: He stays home? Let it fly. (X5 stays with O5, X2 closes out late from the top: three)", "S", rm,
        [key(0, CAM_D2), key(0.5, CAM_E, "inOut"), key(d, CAM_E)],
        [mk("O2", 0.0, t_rel + 0.3), mk("X5", 0.0, d + 0.3), ring("X5", 0.0, t_rel, RED, 0.85), space(WING, w0, w1, 1.0),
         {"type": "shotWindow", "shooter": "O2", "t0": MS["catch1"], "t1": MS["rel"], "defender": "X2", "from": r3(max(0.2, tst - 0.1)), "to": r3(t_rel + 0.5)},
         glow(t_make, d + 0.3)],
        [pin("X5", "STAYS", h0, min(h1, t_rel + 0.3), "red", 44), chip("SHOOT.", t_make - 0.1, d, "gold", 470, 76),
         reads([(0.0, 0)], 0.0, d + 0.3)])

    # 07 READ 2 (RESET, camera F): X5 jumps out -> DUMP, Space Reveal ----------------------------------------------------
    d = dur["dump"]
    tout, tdrop = L("dump", 2, "dump"), L("dump", 3, "dump")
    R0 = o(1.25)   # reset: the same pass, still in the air (catch 1.30); X5 is just leaving in these branches
    rm = [[0, MS["make"] + 0.35], [0.28, R0], [tdrop + 0.05, MD["rel"]], [d, min(PLAYS["D"]["duration"], MD["make"] + 0.3)]]
    t_rel, t_dc, t_make = inv(rm, MD["rel"]), inv(rm, MD["catch"]), inv(rm, MD["make"])
    u0, u1 = gate("D", "x5_out", rm, 0.3, t_dc)
    assert u0 <= tout + 0.25, ("x5_out must be visible when the narrator says 'out'", u0, tout)
    reveal = [x for x in SR.items(lambda et: ptime_inv(rm, et)) if x["type"] in ("ghost", "openSpace", "route", "passLane")]
    for x in reveal:
        x["from"] = r3(max(0.3, x["from"]))
    add("dump", "07 READ 2 (RESET to the same pass): He jumps out? Drop it in behind him. (bounce pass to O5, layup)", "D", rm,
        [key(0, CAM_E), key(0.35, CAM_F, "inOut"), key(t_rel, CAM_F, "inOut"), key(d, CAM_F2, "inOut")],
        [mk("O2", 0.3, t_rel + 0.3), mk("X5", 0.3, d + 0.3), mk("O5", 0.3, d + 0.3), ring("X5", 0.3, t_rel + 0.25)] + reveal + [glow(t_make, d + 0.3)],
        [{"type": "rewind", "from": 0.0, "to": 0.28}, stamp("RESET · SAME PASS", 0.0, 0.9, 110),
         pin("X5", "JUMPS OUT", u0, min(u1, t_rel + 0.2), "red", 44), chip("DUMP.", t_make - 0.1, d, "blue", 470, 76),
         reads([(0.0, 1)], 0.0, d + 0.3)])

    # 08 READ 3 (RESET, camera G): X5 out, X3 sinks -> the high post opens -> O4 receives -> jumper -----------------------
    d = dur["middle"]
    tsinks, thit = L("middle", 7, "middle"), L("middle", 8, "middle")
    rm = [[0, MD["make"] + 0.3], [0.28, R0], [tsinks + 0.2, MM["rel"]], [thit + 0.45, MM["catch"]], [d, min(PLAYS["M"]["duration"], MM["make"] + 0.15)]]
    t_rel, t_c, t_shot, t_make = inv(rm, MM["rel"]), inv(rm, MM["catch"]), inv(rm, MM["shot"]), inv(rm, MM["make"])
    q0, q1 = gate("M", "x3_dropped", rm, 0.3, t_c)
    v0, v1 = gate("M", "o4_open", rm, 0.3, t_shot)
    x0, x1 = gate("M", "x5_out", rm, 0.3, t_rel)
    assert q0 < t_rel + 0.05 and v0 >= q0, ("order X3 DROPS -> HIGH POST OPENS -> O4 RECEIVES", q0, v0, t_c)
    add("middle", "08 READ 3 (RESET): X5 jumps out, X3 sinks to the block; the high post opens; O4 catches and rises", "M", rm,
        [key(0, CAM_F2), key(0.35, CAM_G, "inOut"), key(d, CAM_G)],
        [mk("X5", 0.3, t_rel), mk("X3", 0.3, d + 0.3), mk("O4", 0.3, d + 0.3),
         {"type": "covGhost", "id": "X3", "at": o(1.0), "from": r3(q0), "to": r3(t_c)},
         space(NAIL, v0, v1, 1.0), lane("O2", "O4", GOLD, t_rel - 0.2, t_c + 0.1, 1.8, dstAt=MM["catch"]), glow(t_make, d + 0.3)],
        [{"type": "rewind", "from": 0.0, "to": 0.28}, stamp("RESET · SAME PASS", 0.0, 0.9, 110),
         pin("X5", "OUT", x0, min(x1, q0 + 0.6), "red", 40), pin("X3", "SINKS", q0, min(q1, t_c), "red", 44),
         chip("MIDDLE.", t_c, d, "gold", 470, 76), reads([(0.0, 2)], 0.0, d + 0.3)])

    # 09 READ 4 (nested: rewind to O4's catch, camera H): X1 + X2 crash on O4 -> skip to O3 -> three -------------------
    d = dur["kick"]
    tcr, tkick, tpun = L("kick", 5, "kick"), L("kick", 8, "kick"), L("kick", 11, "kick")
    R4 = MK["catch"] - 0.05
    rm = [[0, MM["make"] + 0.15], [0.28, R4], [tkick + 0.1, MK["rel2"]], [d, min(PLAYS["K"]["duration"], MK["make"] + 0.15)]]
    t_k, t_kc, t_shot, t_make = inv(rm, MK["rel2"]), inv(rm, MK["catch2"]), inv(rm, MK["shot"]), inv(rm, MK["make"])
    c0, c1 = gate("K", "top_collapse", rm, 0.3, t_k + 0.2)
    f0, f1 = gate("K", "o3_open", rm, 0.3, t_kc + 0.1)
    assert c0 <= tcr + 0.3, ("the collapse must be on screen when the narrator says 'crash'", c0, tcr)
    add("kick", "09 READ 4 (branch of READ 3, rewind to O4's catch): X1 and X2 both collapse on O4 -> skip to O3, three; X1 late", "K", rm,
        [key(0, CAM_G), key(0.35, CAM_H, "inOut"), key(d, CAM_H)],
        [mk("O4", 0.3, t_k + 0.3), mk("X1", 0.3, d + 0.3), mk("X2", 0.3, t_k + 0.3), mk("O3", f0, d + 0.3),
         ring("X1", c0, min(c1, t_k), RED, 0.85), ring("X2", c0, min(c1, t_k), RED, 0.85),
         space(E((-6.45, 4.40)), f0, f1, 1.1), lane("O4", "O3", GOLD, t_k - 0.25, t_kc + 0.1, 1.8, dstAt=MK["catch2"]),
         {"type": "closeout", "id": "X1", "t0": MK["rel2"], "t1": MK["shot"], "late": MK["shot"], "label": True, "from": r3(t_k + 0.1), "to": r3(d + 0.3)},
         glow(t_make, d + 0.3)],
        [{"type": "rewind", "from": 0.0, "to": 0.28}, stamp("READ 3 → IF THE TOP HELPS", 0.0, 1.0, 110),
         pin("X1", "HELP", c0, min(c1, t_k), "red", 40), pin("X2", "HELP", c0, min(c1, t_k), "red", 40),
         chip("KICK.", t_kc, tpun - 0.1, "gold", 470, 76), {**ttl(["PUNISH", "THE HELP."], [1], tpun - 0.05, d, 250, 104), "noOut": False},
         reads([(0.0, 3)], 0.0, d + 0.3)])

    # 10 RECAP (camera I overhead): the wing catch, four arrows, four tabs ----------------------------------------------
    d = dur["recap"]
    ts, tdp, tmi, tki = (L("recap", i, "recap") for i in (5, 6, 7, 8))
    tone = L("recap", 0, "recap")
    rm = [[0, MS["catch1"] + 0.6], [0.28, MS["catch1"] + 0.02], [d, MS["catch1"] + 0.04]]
    add("recap", "10 RECAP (overhead): one wing catch, four reads: shoot / dump / middle / kick", "S", rm,
        [key(0, CAM_H), key(0.4, CAM_I, "inOut"), key(d, CAM_I)],
        [mk("O2", 0.25, d + 0.3), lane("O2", HOOP, GOLD, ts - 0.05, d + 0.3, 1.5), lane("O2", "O5", BLUE, tdp - 0.05, d + 0.3, 1.5),
         lane("O2", "O4", GOLD, tmi - 0.05, d + 0.3, 1.5), lane("O4", "O3", WHITE, tki - 0.05, d + 0.3, 1.5)],
        [{"type": "rewind", "from": 0.0, "to": 0.28}, {"type": "freeze", "from": 0.28, "to": r3(d)},
         {**ttl(["ONE WING CATCH.", "FOUR READS."], [1], tone - 0.05, ts - 0.1, 250, 96), "noOut": False},
         reads([(0.0, -1), (ts - 0.05, 0), (tdp - 0.05, 1), (tmi - 0.05, 2), (tki - 0.05, 3), (tki + 0.35, 99)], 0.2, d + 0.3, 1250)])

    # 11 OUTRO: logo + follow line ----------------------------------------------------------------------------------------
    d = dur["follow"]
    rm = [[0, MS["catch1"] + 0.04], [d, MS["catch1"] + 0.06]]
    add("follow", "11 OUTRO: FOLLOW FOR MORE EUROPEAN BASKETBALL. + E2A logo", "S", rm, [key(0, CAM_I), key(d, CAM_B2, "inOut")], [],
        [{"type": "freeze", "from": 0.0, "to": r3(d)}, {"type": "scrim", "opacity": 0.55, "from": 0.0, "to": r3(d + 0.2)},
         {**ttl(["FOLLOW FOR MORE", "EUROPEAN BASKETBALL."], [1], 0.05, d, 420, 86), "noOut": False},
         {"type": "logo", "from": 0.1, "to": r3(d), "y": 900, "width": 300}])

    kw = ["two-one-two", "wing,", "choose.", "home?", "fly.", "out?", "behind", "sinks?", "high", "post.", "crash", "Kick", "Punish",
          "Shoot.", "Dump.", "Middle.", "Kick.", "four", "defender"]
    ep = {"id": f"e2a-how-to-beat-212-zone-v1-{'master' if hook == 'A' else 'hook' + hook}", "title": "HOW TO BEAT A 2-1-2 ZONE", "fps": 30,
          "voice": voice, "tail": r3(t_end - words[-1]["end"]), "autoSfx": False, "pinV2": True, "env": env, "athleteRenderer": "v33",
          "words": words, "subtitleGroups": [len(t.split()) for _, t in [HOOKS[hook]] + BODY], "subtitleBlock": True, "subtitleCommas": True,
          "subtitleY": 1430, "keywords": kw, "gradeBottom": 0.3, "shots": shots, "plays": PLAYS}
    if music:
        ep["music"] = {"src": music, "volume": 1}
    return {"episode": ep}, {"duration": t_end, "cuts": cuts, "dur": dur, "space_reveal": SR.report}


def ptime_inv(rm, et):
    """engine time -> shot time on the forward part of a remap (after the rewind)"""
    fw = [p for p in rm if True]
    for (a, pa), (b, pb) in zip(fw, fw[1:]):
        if pb > pa and pa <= et <= pb:
            return a + (b - a) * (et - pa) / (pb - pa)
    return fw[-1][0] if et > fw[-1][1] else fw[1][0]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--voice")
    ap.add_argument("--music")
    ap.add_argument("--fit")
    ap.add_argument("--hook", default="A", choices=["A", "B", "C"])
    ap.add_argument("--env", default="cinema")
    a = ap.parse_args()
    words = json.load(open(os.path.join(ZD, f"zone212-{a.hook}.words.json")))
    props, meta = build(words, a.voice or f"zone212/mix-{a.hook}.wav", a.music, a.env, a.hook)
    json.dump(props, open(a.out, "w"))
    if a.fit:
        ep = dict(props["episode"]); ep["plays"] = {k: v["id"] for k, v in PLAYS.items()}
        json.dump(ep, open(a.fit, "w")); json.dump(words, open(a.fit.replace(".json", ".words.json"), "w"))
    print(json.dumps(meta))
