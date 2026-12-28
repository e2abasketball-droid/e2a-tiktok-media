#!/usr/bin/env python3
"""E2A SPORTS - BASKETBALL IQ V5.0 - HOW TO BEAT A 3-2 ZONE ("Attack the middle. Punish the rotation.", owner brief
2026-11-30 11:03Z). Original E2A edit (no graphics, colours, captions, voice, layout or edit order of any other creator).
ONE continuous scoring action (tactical/specs/_gen-zone32iq.py, validator tools/zone32iq_validate.py): O1 holds X1,
O1 -> O2 (left wing), O5 flashes to the high post, catch beats X1, O5 faces up, X5 (weak-side low) steps up, O4 cuts
along the baseline behind him, bounce pass, layup. No branches, no rewind-to-alternatives: one action + one replay.
Cameras A-H (brief part 13): A hook push-in, B formation overhead, C circulation, D high-post flash, E rotation
(continuous, NO cut from the catch to the cutter's catch), F passing window (= the end of the same E shot), G finish,
H replay. Basket at the top of every shot. Every on-screen claim is gated by the validator truth windows.
Two structures from the same Nathaniel take (never regenerated):
  M master (31.6 s): A / B / C / D / E+F / G / H replay / close (takeaway + logo on the court, no dark card)
  S short  (21.0 s): A+B (alt hook C) / C / D / E+F / G / close
  python3 tactical/episodes/_gen-zone32iq.py --mode M|S --out props.json [--voice p] [--music p] [--fit ep.json]"""
import argparse, json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
ZD = os.path.join(D, "zone32iq")
PLAY = json.load(open(os.path.join(T, "tactical", "plays", "zone32iq.json")))
PLAYS = {"P": PLAY}
VAL = json.load(open(os.path.join(ZD, "validation", "zone32iq-validation.json")))
CAN = json.load(open(os.path.join(T, "tactical", "zone32iq", "E2A_ZONE_32_HIGH_POST_CUT.json")))
OFF = CAN["coordinates"]["engine_offset_s"]
GOLD, NAVY, WHITE, RED, BLUE = "#C9A24D", "#0B1C3D", "#FFFFFF", "#E5483A", "#8EC5F0"
TRUTH = {k: [[a + OFF, c + OFF] for a, c in v] for k, v in VAL["truth_windows_owner_s"].items()}
EV = {k: (v + OFF if v is not None else None) for k, v in VAL["events_owner_s"].items()}   # measured events, engine s
MK = PLAY["marks"]
E = lambda p: [round(-p[0], 3), p[1]]
SPACE = E((1.2, 1.5))           # the space behind X5 (owner) = the validator's space_open probe point
HP = E((-0.45, 5.85))           # O5's high-post catch spot

LINES = {"hook": "This is how you break a three-two zone.",
         "shape": "Three up top. Two down low.",
         "move": "Move the ball... and flash your big to the high post.",
         "watch": "Now watch what happens when the defense reacts.",
         "help": "The help steps up...",
         "space": "and the space behind him opens.",
         "finish": "Time the cut, make the pass, and finish at the rim!",
         "recap": "Help steps up. Space opens. Baseline cut.",
         "close": "Attack the middle. Punish the rotation.",
         "alt1": "Stop shooting over the three-two zone. Go through the middle!"}
ORDER = {"M": ["hook", "shape", "move", "watch", "help", "space", "finish", "recap", "close"],
         "S": ["alt1", "move", "help", "space", "finish", "close"]}
TOTAL = {"M": 31.6, "S": 21.0}


def line_words(words, mode):
    res, i = {}, 0
    norm = lambda s: "".join(c for c in s.lower() if c.isalnum())
    for k in ORDER[mode]:
        n = len(LINES[k].split())
        seg = words[i:i + n]
        assert [norm(w["text"]) for w in seg] == [norm(x) for x in LINES[k].split()], (k, [w["text"] for w in seg])
        res[k] = seg
        i += n
    assert i == len(words), (i, len(words))
    return res


orb = lambda tg, dist, pitch, yaw=0, fov=52: {"type": "orbit", "target": tg, "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
key = lambda at, rig, ease=None: {"at": round(at, 3), "rig": rig, **({"ease": ease} if ease else {})}
r3 = lambda x: round(x, 3)

# cameras: pitch FROM VERTICAL; basket at the top (yaw in [-40, 0]); engine coordinates (x = -owner x).
# Fitted with scripts/fit-search.mts on each shot window, checked with scripts/frame-fit.mts.
CAM_A0 = orb([0.35, 6.1, 0.6], 19.2, 52, -30, 58)       # A hook: elevated 3/4, all ten (push-in to A1)
CAM_A1 = orb([0.35, 6.1, 0.6], 17.9, 52, -30, 58)
CAM_B = orb([-0.05, 7.3, 0.6], 19.0, 22, 0, 62)         # B formation: near-overhead, centred, all ten
CAM_B2 = orb([-0.05, 7.3, 0.6], 18.6, 22, 0, 62)
CAM_C = orb([2.63, 6.6, 0.6], 12.2, 56, -20, 52)        # C circulation: O1 -> O2, X1, X2, O5 starting the flash
CAM_D = orb([2.6, 6.0, 0.6], 13.2, 52, -15, 52)         # D high-post flash + entry: O2, O5, X1, X2, X5
CAM_E = orb([-0.6, 5.6, 0.6], 12.0, 56, -10, 52)        # E rotation: O5, X5, O4, X3 + the rim (continuous)
CAM_F = orb([-1.0, 4.2, 0.6], 12.0, 52, -15, 52)        # F passing window (same shot as E, the camera glides down)
CAM_G = orb([-1.31, 3.2, 0.6], 11.6, 50, -20, 52)       # G finish: O4, X5, X3, the rim
CAM_H = orb([0.79, 5.2, 0.6], 14.4, 38, -12, 60)        # H replay: high, wide, the whole rotation
CAM_H2 = orb([0.79, 5.0, 0.6], 13.6, 38, -12, 60)
CAM_CL = orb([0.3, 3.6, 0.6], 20.4, 22, 0, 62)         # close: near-overhead, O1 in the left corner inside the frame
CAM_CL2 = orb([0.3, 3.6, 0.6], 20.0, 22, 0, 62)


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
    """first/last frame in [fr, to] (shot time) where the validator says the claim is true"""
    win = TRUTH[name]
    ok = [x / 30 for x in range(int(fr * 30), int(to * 30) + 1) if any(a <= ptime(remap, x / 30) <= b for a, b in win)]
    assert ok, f"claim {name} is never true in [{fr}, {to}]"
    return r3(max(fr, ok[0])), r3(min(to, ok[-1]))


def check_speed(rm, sid):
    """no fast-forward: play time never runs faster than 1.05x real time (slow motion is allowed)"""
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if b > a and (pb - pa) / (b - a) > 1.05:
            raise AssertionError(f"{sid}: remap segment {a}->{b} runs at {(pb - pa) / (b - a):.2f}x")


ttl = lambda lines, gold, fr, to, y=250, size=110, **kw: {"type": "title", "lines": lines, "gold": gold, "reveal": "mask", "from": r3(fr), "to": r3(to), "y": y, "size": size, **kw}
chip = lambda text, fr, to, tone="gold", y=330, size=60: {"type": "chip", "text": text, "tone": tone, "align": "center", "size": size, "from": r3(fr), "to": r3(to), "y": y}
pin = lambda p, text, fr, to, tone="gold", size=44: {"type": "pin", "player": p, "text": text, "tone": tone, "from": r3(fr), "to": r3(to), "size": size}
mk = lambda p, fr, to: {"type": "marker", "player": p, "team": "attack" if p[0] == "O" else "defense", "from": r3(fr), "to": r3(to)}
lane = lambda src, dst, col, fr, to, w=1.6, **kw: {"type": "passLane", "src": src, "dst": dst, "color": col, "w": w, "from": r3(fr), "to": r3(to), **kw}
cov = lambda fr, to, **kw: {"type": "coverage", "scheme": "3-2", "stable": True, "labelYaw": 90, "from": r3(fr), "to": r3(to), **kw}
space = lambda at, fr, to, r=1.0, col=GOLD: {"type": "openSpace", "at": at, "r": r, "color": col, "from": r3(fr), "to": r3(to)}
spot = lambda p, fr, to, r=0.8: {"type": "spot", "player": p, "r": r, "from": r3(fr), "to": r3(to)}
route = lambda p, t0, t1, col, fr, to, draw=1.2, width=0.15, consume=False: {"type": "route", "player": p, "t0": r3(t0), "t1": r3(t1), "color": col, "draw": draw, "width": width, "consume": consume, "from": r3(fr), "to": r3(to)}
tether = lambda a, b, fr, to: {"type": "tether", "a": a, "b": b, "rest": 12.0, "snap": 20.0, "from": r3(fr), "to": r3(to)}
glow = lambda fr, to: {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(fr), "to": r3(to)}


def build(words, voice, music, env, mode):
    W = line_words(words, mode)
    s0 = lambda k: W[k][0]["start"]
    t_end = TOTAL[mode]
    if mode == "M":
        cuts = {"hook": 0.0, "form": s0("shape") - 0.25, "circ": s0("move") - 1.05, "flash": W["move"][3]["start"] - 0.15,
                "rot": s0("watch") - 0.1, "fin": W["finish"][-1]["start"] - 0.25, "replay": s0("recap") - 0.6, "close": s0("close") - 0.5}
    else:
        cuts = {"hook": 0.0, "circ": W["alt1"][-1]["start"], "flash": W["move"][3]["start"] - 0.15,
                "rot": s0("help") - 0.9, "fin": W["finish"][-1]["start"] - 0.75, "close": s0("close") - 0.5}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: W[k][i]["start"] - cuts[sh]
    Le = lambda k, i, sh: W[k][i]["end"] - cuts[sh]
    shots = []

    def add(sid, name, rm, camera, ov3, screen):
        check_speed(rm, sid)
        shots.append({"id": sid, "name": name, "at": r3(cuts[sid]), "play": "P", "remap": [[r3(a), r3(b)] for a, b in rm],
                      "camera": camera, "ov3": ov3, "screen": screen})

    c1, c2, rel1, rel2, rel3, c3 = MK["c1"], MK["c2"], MK["rel1"], MK["rel2"], MK["rel3"], MK["c3"]
    lay, make = MK["lay"], MK["make"]
    help_on, cut_on = EV["DEFENDER_HELP_COMMIT"], EV["BASELINE_CUT_START"]

    # A HOOK (+ B formation in S) ----------------------------------------------------------------------------------------
    sid = "hook"
    d = dur[sid]
    if mode == "M":
        rm = [[0, 0.0], [d, 0.45]]
        add(sid, "A HOOK: elevated 3/4 push-in on the 3-2, title readable on frame 0", rm,
            [key(0, CAM_A0), key(d, CAM_A1, "inOut")],
            [cov(0.0, d + 0.3, mode="full")],
            [{**ttl(["BEAT THE", "3-2 ZONE"], [1], 0.0, d, 250, 112, sub="E2A BASKETBALL IQ"), "reveal": "block", "hold": 2, "noOut": False}])
    else:
        rm = [[0, 0.0], [d, 0.75]]
        h0, h1 = gate("shape_32", rm, 0.0, d)
        add(sid, "A+B HOOK (alt hook C): push-in into the near-overhead, the 3-2 shape (top three / bottom two)", rm,
            [key(0, CAM_A0), key(1.2, CAM_B, "inOut"), key(d, CAM_B2, "inOut")],
            [cov(h0, d + 0.3, mode="full"), tether("X2", "X1", 1.3, d + 0.3), tether("X1", "X3", 1.38, d + 0.3), tether("X4", "X5", 1.6, d + 0.3)],
            [{**ttl(["BEAT THE", "3-2 ZONE"], [1], 0.0, 1.9, 250, 112, sub="E2A BASKETBALL IQ"), "reveal": "block", "hold": 2, "noOut": False},
             {**ttl(["THREE UP.", "TWO DOWN."], [1], 1.95, d, 250, 104), "noOut": False}])

    # B FORMATION (M): near-overhead, "3-2 ZONE" guide: top three connected, bottom two connected ---------------------------
    if mode == "M":
        sid = "form"
        d = dur[sid]
        rm = [[0, 0.45], [d, 0.95]]
        t3, t2 = L("shape", 0, sid), L("shape", 3, sid)
        h0, h1 = gate("shape_32", rm, 0.0, d)
        add(sid, "B FORMATION: 3-2 shape, top three tethered (X2-X1-X3), bottom two tethered (X4-X5)", rm,
            [key(0, CAM_A1), key(0.7, CAM_B, "inOut"), key(d, CAM_B2, "inOut")],
            [cov(h0, d + 0.3, mode="active", labels="active", active=["X1", "X2", "X3"], dim=0.35,
                 activeKeys=[[r3(t3 - 0.1), ["X1", "X2", "X3"]], [r3(t2 - 0.1), ["X1", "X2", "X3", "X4", "X5"]]]),
             tether("X2", "X1", t3, d + 0.3), tether("X1", "X3", t3 + 0.08, d + 0.3), tether("X4", "X5", t2, d + 0.3)],
            [{**ttl(["3-2 ZONE"], [0], 0.1, t3 - 0.05, 250, 120), "noOut": False},
             {**ttl(["THREE UP."], [0], t3 - 0.05, t2 - 0.05, 250, 112), "noOut": False},
             {**ttl(["TWO DOWN."], [0], t2 - 0.05, d, 250, 112), "noOut": False}])

    # C CIRCULATION: O1 holds X1, O1 -> O2 on the left wing, the zone shifts ---------------------------------------------------
    sid = "circ"
    d = dur[sid]
    rm = [[0, 0.95 if mode == "M" else 0.75], [d, c1]]
    t_rel1, t_c1 = inv(rm, rel1), inv(rm, c1)
    prev = CAM_B2 if mode == "M" else CAM_B2
    add(sid, "C CIRCULATION: first pass O1 -> O2 (left wing), X2 closes out, X1 tracks O1's cut, X5 slides to the middle", rm,
        [key(0, prev), key(0.55, CAM_C, "inOut"), key(d, CAM_C)],
        [cov(0.0, d + 0.3, mode="active", active=["X1", "X2", "X5"], dim=0.45),
         {"type": "ballPath", "src": "O1", "dst": "O2", "color": WHITE, "draw": 0.3, "from": r3(t_rel1 - 0.2), "to": r3(t_c1 + 0.4)}],
        [])

    # D HIGH-POST FLASH: gold O5 path + HIGH POST + circle on the catch (the catch beats X1) --------------------------------------
    sid = "flash"
    d = dur[sid]
    rm = [[0, c1], [d, c2]]
    t_rel2, t_c2 = inv(rm, rel2), inv(rm, c2)
    tf0, tf1 = gate("o5_flash", rm, 0.0, d)
    hp_word = L("move", 8, sid) if mode in ("M", "S") else t_c2
    add(sid, "D HIGH-POST FLASH: O5 flashes from the left block, O2 hits him on the shift, catch beats X1", rm,
        [key(0, CAM_C), key(0.5, CAM_D, "inOut"), key(d, CAM_D)],
        [mk("O5", 0.0, d + 0.3), route("O5", c1, c2, GOLD, tf0, d + 0.3, 1.0, 0.16),
         lane("O2", "O5", GOLD, t_rel2 - 0.35, t_c2 + 0.2, 1.6, dstAt=c2), spot("O5", t_c2 - 0.05, d + 0.3, 0.85)],
        [pin("O5", "HIGH POST", min(hp_word - 0.05, t_c2 - 0.3), d, "gold", 46)])

    # E+F ROTATION -> PASSING WINDOW (ONE continuous shot, no cut from the catch to the cutter's catch) -----------------------
    sid = "rot"
    d = dur[sid]
    if mode == "M":
        t_help, t_space = L("help", 0, sid), L("space", 0, sid)
        rm = [[0, c2], [2.6, c2 + 0.20], [5.9, rel3], [d, c3 + 0.10]]
    else:
        t_help, t_space = L("help", 0, sid), L("space", 0, sid)
        rm = [[0, c2], [0.8, c2 + 0.20], [3.9, rel3], [d, c3 + 0.10]]
    check_speed(rm, sid)
    t_rel3, t_c3, t_cut = inv(rm, rel3), inv(rm, c3), inv(rm, cut_on)
    hc0, hc1 = gate("help_commit", rm, 0.0, d)
    sp0, sp1 = gate("space_open", rm, 0.0, d)
    ln0, ln1 = gate("lane_open", rm, 0.0, d)
    add(sid, "E+F ROTATION: O5 faces up, X5 steps up (HELP ROTATION, red, only once he commits), the space behind him opens (gold), "
             "O4 cuts (gold arrow), bounce pass along the measured open lane, catch", rm,
        [key(0, CAM_D), key(0.7, CAM_E, "inOut"), key(t_rel3 - 0.4, CAM_E, "inOut"), key(t_c3, CAM_F, "inOut"), key(d, CAM_F)],
        [mk("O5", 0.0, d + 0.3), spot("O5", 0.0, hc0 + 0.3, 0.85), mk("X5", hc0, d + 0.3), mk("O4", t_cut - 0.3, d + 0.3),
         route("X5", help_on, rel3, RED, hc0, d + 0.3, 0.8, 0.12),
         space(SPACE, sp0, min(sp1, t_c3 + 0.1), 1.25, GOLD),
         route("O4", cut_on, c3, GOLD, t_cut, d + 0.3, 1.0, 0.17),
         lane("O5", "O4", GOLD, max(ln0, t_rel3 - 0.35), t_c3 + 0.2, 1.7, dstAt=c3)],
        [pin("X5", "HELP ROTATION", hc0, min(hc1, t_rel3 + 0.6), "red", 44)])

    # G FINISH: catch on the move, legal 1-2, right-hand layup, restrained finish ---------------------------------------------
    sid = "fin"
    d = dur[sid]
    rm = [[0, c3 + 0.10], [d, min(PLAY["duration"], make + 0.6)]]
    t_lay, t_make = inv(rm, lay), inv(rm, make)
    add(sid, "G FINISH: O4 finishes at the rim (layup, no dunk), help late", rm,
        [key(0, CAM_F), key(0.6, CAM_G, "inOut"), key(d, CAM_G)],
        [mk("O4", 0.0, d + 0.3), glow(t_make, d + 0.3)],
        [chip("FINISH.", t_make - 0.05, d, "gold", 330, 70)] if mode == "M" else [chip("FINISH.", t_make - 0.05, d, "gold", 330, 70)])

    # H REPLAY (M): high wide replay of the rotation at ~0.45x with the three labels -------------------------------------------
    if mode == "M":
        sid = "replay"
        d = dur[sid]
        rm = [[0, c2 + 0.75], [0.3, c2 + 0.1], [d, lay + 0.45]]
        a1, a2, a3 = L("recap", 0, sid), L("recap", 3, sid), L("recap", 5, sid)
        hc0, hc1 = gate("help_commit", rm, 0.3, d)
        t_rel3, t_c3, t_cut = inv(rm, rel3), inv(rm, c3), inv(rm, cut_on)
        add(sid, "H REPLAY: DEFENDER HELPS / SPACE OPENS / CUT + FINISH (labels on the narration, in motion, no freeze)", rm,
            [key(0, CAM_G), key(0.3, CAM_H, "inOut"), key(d, CAM_H2, "inOut")],
            [{"type": "covGhost", "id": "X5", "at": c2, "from": r3(hc0), "to": r3(t_c3)}, mk("X5", 0.3, d + 0.3), mk("O4", 0.3, d + 0.3),
             route("X5", help_on, rel3, RED, max(0.3, a1 - 0.1), d + 0.3, 0.8, 0.12),
             space(SPACE, max(0.3, a2 - 0.15), t_c3 + 0.1, 1.25, GOLD),
             route("O4", cut_on, c3, GOLD, max(0.3, a3 - 0.4), d + 0.3, 0.9, 0.17)],
            [{"type": "rewind", "from": 0.0, "to": 0.3},
             chip("HELP STEPS UP", a1 - 0.05, a2 - 0.05, "red", 300, 66), chip("SPACE OPENS", a2 - 0.05, a3 - 0.05, "gold", 300, 66),
             chip("BASELINE CUT", a3 - 0.05, d, "gold", 300, 66)])

    # CLOSE: takeaway on the court (no dark card), logo, follow line ------------------------------------------------------------
    sid = "close"
    d = dur[sid]
    ta, tp = L("close", 0, sid), L("close", 3, sid)
    tl = Le("close", 4, sid) + 0.25
    rm = [[0, lay + 0.45 if mode == "M" else make + 0.6], [d, PLAY["duration"]]]
    cam0 = CAM_H2 if mode == "M" else CAM_G
    add(sid, "CLOSE: ATTACK THE MIDDLE. / PUNISH THE ROTATION. + E2A logo + FOLLOW FOR MORE EUROPEAN BASKETBALL. (on the court)", rm,
        [key(0, cam0), key(0.6, CAM_CL, "inOut"), key(d, CAM_CL2, "inOut")],
        [mk("O4", 0.5, d + 0.3)],
        [{**ttl(["ATTACK", "THE MIDDLE."], [1], ta - 0.08, tp - 0.08, 250, 112), "noOut": False},
         {**ttl(["PUNISH", "THE ROTATION."], [1], tp - 0.08, tl, 250, 112), "noOut": False},
         {**ttl(["E2A", "BASKETBALL IQ"], [1], tl, d, 250, 104, sub="FOLLOW FOR MORE EUROPEAN BASKETBALL."), "noOut": True},
         {"type": "logo", "from": r3(tl + 0.15), "to": r3(d)}])

    kw = ["break", "three-two", "Three", "Two", "flash", "high", "post.", "defense", "help", "space", "opens.", "cut,", "pass,",
          "finish", "rim!", "Help", "Space", "Baseline", "cut.", "middle.", "rotation.", "Stop", "middle!"]
    ep = {"id": f"e2a-beat-32-zone-v5-{'master' if mode == 'M' else 'short'}", "title": "HOW TO BEAT A 3-2 ZONE", "fps": 30,
          "voice": voice, "tail": r3(t_end - words[-1]["end"]), "autoSfx": False, "pinV2": True, "env": env, "athleteRenderer": "v33",
          "words": words, "subtitleGroups": [len(LINES[k].split()) for k in ORDER[mode]], "subtitleBlock": True, "subtitleCommas": True,
          "subtitleY": 1400, "keywords": kw, "gradeBottom": 0.3, "shots": shots, "plays": PLAYS}
    if music:
        ep["music"] = {"src": music, "volume": 1}
    return {"episode": ep}, {"duration": t_end, "cuts": {k: r3(v) for k, v in cuts.items()}, "dur": dur}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", default="M", choices=["M", "S"])
    ap.add_argument("--voice")
    ap.add_argument("--music")
    ap.add_argument("--fit")
    ap.add_argument("--env", default="cinema")
    a = ap.parse_args()
    words = json.load(open(os.path.join(ZD, f"zone32iq-{a.mode}.words.json")))
    props, meta = build(words, a.voice or f"zone32iq/mix-{a.mode}.wav", a.music, a.env, a.mode)
    json.dump(props, open(a.out, "w"))
    if a.fit:
        ep = dict(props["episode"]); ep["plays"] = {k: v["id"] for k, v in PLAYS.items()}
        json.dump(ep, open(a.fit, "w")); json.dump(words, open(a.fit.replace(".json", ".words.json"), "w"))
    print(json.dumps(meta))
