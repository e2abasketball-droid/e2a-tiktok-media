#!/usr/bin/env python3
"""E2A SPORTS - THE HIDDEN LAYUP V3 (owner brief 2026-11-28 23:55Z, "Ultimate tactical clarity & cinematic rebuild").
ONE question drives every shot: HOW DID NUMBER 4 GET OPEN?
  the defender is there -> the screen changes his path -> the cutter gets away -> the pass is open.
Play: tactical/plays/hidden-layup-v3.json (tactical/specs/_gen-hidden-layup-v3.py; X4 stays home, the SECOND screen frees
O4), validated by tools/hidden_layup_validate.py and tools/screen_advantage.py (copies in hidden-layup-v3/validation/).
Narration: one Nathaniel take (eleven_v4, 561 cr), edited only by inserting silences (_voice-hidden-layup-v3.py).
Storyboard (~29.3 s):
 01 HOOK        O4 escaping over the top of O5 with X4 trailing, same shot; freeze before the finish
 02 BOX         tight overhead, O3 the inbounder, O4 the player to watch
 03 FIRST       O4 screens for O1, O1 to the corner, X1 follows (setup only)
 04 TURN        rewind to O4's release; NOW WATCH FOUR; roles: CUTTER / SCREENER / DEFENDER
 05 SCREEN 2    camera A (approach) -> B (screen angle): O5 set, O4 sells and bursts
 06 DELAY       X4 runs into O5 (slow), short desaturated freeze with X4's real long route vs O4's route, then the
                race in one shot, speeding back up as O4 accelerates
 07 PASS        camera C: thrower, corridor, cutter, trailing X4 and X5 in one view; catch, layup, make
 08 REPLAY      overhead, decisive part only: SCREEN / SEPARATION / FINISH with X4's actual route
 09 TAKEAWAY    back to the hook frame (loop)
Graphics are sequenced (one new element at a time) and gated by the validator truth windows. No debug text.
  python3 tactical/episodes/_gen-hidden-layup-v3.py --out props.json [--fit ep.json] [--music p]"""
import argparse, json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PLAY = json.load(open(os.path.join(T, "tactical", "plays", "hidden-layup-v3.json")))
VAL = json.load(open(os.path.join(D, "hidden-layup-v3", "validation", "hidden-layup-v3-tactical-validation.json")))
CAN = json.load(open(os.path.join(T, "tactical", "hidden-layup", "e2a_hidden_layup_v3.json")))
OFF = CAN["coordinates"]["engine_offset_s"]
PL = {"A": PLAY}
M = PLAY["marks"]                                   # engine seconds
OW = lambda t: t + OFF                              # owner -> engine
GOLD, NAVY, WHITE, RED, GREEN = "#C9A24D", "#0B1C3D", "#FFFFFF", "#E5483A", "#3BC46B"
TRUTH = {k: [[a + OFF, b + OFF] for a, b in v] for k, v in VAL["truth_windows_owner_s"].items()}
E = lambda p: [round(-p[0], 3), p[1]]
CATCH = E(CAN["designed_spots"]["O4_catch"])
HOOK_PT = OW(3.98)

LINES = [("hook", "Watch how number four gets wide open."), ("box", "Box set. Four sets the first screen."),
         ("one", "One cuts to the corner, and his defender follows."), ("real", "But the real target is the screener."),
         ("now", "Now five screens for four."), ("long", "His defender runs into five... and has to take the long way around!"),
         ("rim", "Four is already at the rim. One pass. Easy finish."), ("thats", "That's screen the screener."),
         ("sets", "The first screen sets up the second.")]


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

# camera system (engine coordinates: the right side of the overhead diagram is NEGATIVE engine x; basket at the top)
CAM_HOOK0 = orb(fol(["O4", "X4", "O5"], 0.9, 0.08), 9.0, 54, 12, 50)     # elevated 3/4: O4, O5, X4 and the rim
CAM_HOOK1 = orb(fol(["O4", "X4"], 0.9), 7.8, 44, 6, 50)
CAM_BOX = orb([-0.9, 3.4, 0.0], 13.2, 16, 0, 64)                          # tight overhead of the box (thrower included)
CAM_S1 = orb([-2.6, 4.5, 0.4], 10.4, 50, -8, 56)                          # first screen: O4 / O1 / X1
CAM_S1B = orb([-4.3, 4.0, 0.4], 11.0, 50, -18, 58)                        # follows O1 to the corner (setup only)
CAM_A = orb([-1.9, 4.75, 0.3], 9.0, 42, 12, 52)                           # APPROACH: O4, O5, X4 and the basket
CAM_B = orb(fol(["O5", "X4", "O4"], 1.0), 8.6, 56, 20, 50)                # SCREEN: high 3/4, the screener does not hide X4
CAM_C1 = orb(fol(["O4", "X4"], 0.9, 0.15), 9.6, 50, 10, 54)               # ADVANTAGE: trailing, both players in frame
CAM_C = orb([-0.4, 2.7, 0.4], 11.2, 42, -16, 54)                          # PASS WINDOW: O3, corridor, O4, X4, X5, rim
CAM_FIN = orb([0.7, 2.2, 1.3], 7.0, 62, -36, 48)                          # finish: catch, gather, release, rim
CAM_REP = orb([-0.4, 3.7, 0.0], 12.6, 14, 0, 62)                          # overhead replay, cropped to the action
CAM_LOOP = orb(fol(["O4", "X4"], 0.9), 7.8, 44, 6, 50)                    # pushes into the hook frame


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


ttl = lambda lines, gold, fr, to, y=250, size=104, **kw: {"type": "title", "lines": lines, "gold": gold, "reveal": "mask", "from": r3(fr), "to": r3(to), "y": y, "size": size, "noOut": False, **kw}
chip = lambda text, fr, to, tone="gold", y=330, size=52: {"type": "chip", "text": text, "tone": tone, "align": "center", "size": size, "from": r3(fr), "to": r3(to), "y": y}
pin = lambda p, text, fr, to, tone="gold", size=42: {"type": "pin", "player": p, "text": text, "tone": tone, "from": r3(fr), "to": r3(to), "size": size}
ring = lambda p, fr, to, color=GOLD, size=1.0, pulse=False: {"type": "ring", "player": p, "color": color, "size": size, "pulse": pulse, "from": r3(fr), "to": r3(to)}
stamp = lambda text, fr, to, y=110: {"type": "stamp", "text": text, "tone": "gold", "y": y, "instant": True, "from": r3(fr), "to": r3(to)}
dof = lambda p, fr, to, amount=2.6, band=520: {"type": "dof", "player": p, "amount": amount, "band": band, "from": r3(fr), "to": r3(to)}
route = lambda p, t0, t1, fr, to, color, draw=0.5, w=0.13, consume=False, dashed=False, label=None: {
    "type": "route", "player": p, "t0": r3(t0), "t1": r3(t1), "color": color, "draw": draw, "width": w, "consume": consume, "dashed": dashed,
    "from": r3(fr), "to": r3(to), **({"label": label, "labelSize": 0.42} if label else {})}
STAG = lambda who, vs, n, plant, fr, to, yaw=-12, size=0.4: {"type": "screenTag", "player": who, "vs": vs, "n": n, "label": "", "plantAt": plant,
                                                              "yaw": yaw, "labelOffset": [0.9, 0.9], "size": size, "from": r3(fr), "to": r3(to)}
O1_STOP = PLAY["tracks"]["O1"][-2][0]


def build(words, voice, music, env):
    W = line_words(words)
    s0 = lambda k: W[k][0]["start"]
    e0 = lambda k: W[k][-1]["end"]
    wd = lambda k, i: W[k][i]["start"]
    we = lambda k, i: W[k][i]["end"]
    t_end = r3(e0("sets") + 0.82)
    cuts = {"hook": 0.0, "box": s0("box") - 0.1, "first": wd("box", 2) - 0.12, "turn": s0("real") - 0.12, "screen2": s0("now") - 0.1,
            "delay": s0("long") - 0.1, "pass": s0("rim") - 0.1, "rep": s0("thats") - 0.1, "take": s0("sets") - 0.1}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: wd(k, i) - cuts[sh]
    Le = lambda k, i, sh: we(k, i) - cuts[sh]
    shots = []

    # 01 HOOK: O4 escaping with X4 trailing (same shot), freeze before the finish ---------------------------------------------------
    d = dur["hook"]
    topen = L("hook", 6, "hook")                                        # "open."
    rm = [[0, OW(3.10)], [topen, HOOK_PT], [d, HOOK_PT]]
    shots.append({"id": "hook", "name": "01 HOOK: Watch how number four gets wide open.", "at": 0.0, "play": "A", "remap": rm,
                  "camera": [key(0, CAM_HOOK0), key(d, CAM_HOOK1, "inOut")],
                  "ov3": [ring("O4", L("hook", 3, "hook") - 0.1, d + 0.1, GOLD, 1.0), ring("X4", L("hook", 4, "hook"), d + 0.1, RED, 0.9),
                          {"type": "separation", "a": "O4", "b": "X4", "color": GOLD, "from": r3(topen), "to": r3(d + 0.1)}],
                  "screen": [stamp("E2A SPORTS", 0.0, d), {"type": "freeze", "from": r3(topen + 0.05), "to": r3(d)},
                             {"type": "punch", "amount": 0.025, "from": r3(topen), "to": r3(topen + 0.26)},
                             ttl(["HOW DID #4", "GET OPEN?"], [1], L("hook", 1, "hook"), d, 250, 108)]})

    # 02 BOX: tight overhead, O3 the inbounder, O4 the player to watch ---------------------------------------------------------------
    d = dur["box"]
    rm = [[0, OW(-0.60)], [d, OW(0.40)]]
    shots.append({"id": "box", "name": "02 BOX SET: Box set.", "at": cuts["box"], "play": "A", "remap": rm,
                  "camera": [key(0, CAM_BOX), key(d, CAM_BOX)],
                  "ov3": [ring("O4", 0.15, d + 0.4, GOLD, 1.0)],
                  "screen": [{"type": "rewind", "from": 0.0, "to": 0.2}, chip("BOX SET", 0.2, d, "gold", 330, 56),
                             pin("O3", "INBOUNDER", 0.35, d, "white", 38), pin("O4", "4", 0.2, d, "gold", 46)]})

    # 03 FIRST SCREEN: setup only ----------------------------------------------------------------------------------------------------
    d = dur["first"]
    tscr, tcor, tfol = L("box", 6, "first"), L("one", 4, "first"), L("one", 8, "first")     # "screen.", "corner,", "follows."
    rm = [[0, OW(0.40)], [tscr, OW(1.27)], [tcor, OW(2.30)], [tfol, OW(3.05)], [d, OW(3.70)]]
    s1a, s1b = gate("screen1_set", rm, inv(rm, M["screen1_set"]) - 0.02, inv(rm, M["screen1_release"]))
    shots.append({"id": "first", "name": "03 FIRST SCREEN: Four sets the first screen. One cuts to the corner, and his defender follows.",
                  "at": cuts["first"], "play": "A", "remap": rm,
                  "camera": [key(0, CAM_BOX), key(0.55, CAM_S1, "inOut"), key(tcor - 0.3, CAM_S1, "inOut"), key(d, CAM_S1B, "inOut")],
                  "ov3": [ring("O4", 0.0, s1b, GOLD, 1.0), STAG("O4", "X1", 1, M["screen1_set"], s1a - 0.1, s1b + 0.3, -8),
                          route("O1", M["o1_plant"], O1_STOP, tcor - 0.45, d + 0.2, WHITE, 0.6, 0.11, consume=True),
                          ring("X1", L("one", 7, "first") - 0.1, d + 0.2, RED, 0.85)],
                  "screen": [pin("O4", "FIRST SCREEN", s1a, min(s1b, tcor), "gold", 40)]})

    # 04 THE TURN: back to O4; roles -------------------------------------------------------------------------------------------------
    d = dur["turn"]
    rw = 0.3
    ttar, tscn = L("real", 3, "turn"), L("real", 6, "turn")             # "target", "screener."
    tfz = Le("real", 6, "turn") - 0.15
    rm = [[0, OW(3.70)], [rw, OW(1.40)], [tfz, OW(2.40)], [d, OW(2.40)]]
    shots.append({"id": "turn", "name": "04 THE TURN: But the real target is the screener.", "at": cuts["turn"], "play": "A", "remap": rm,
                  "camera": [key(0, CAM_S1B), key(rw + 0.35, CAM_A, "inOut"), key(d, CAM_A)],
                  "ov3": [ring("O4", rw, d + 0.2, GOLD, 1.1, True), ring("O5", tfz, d + 0.2, WHITE, 0.95), ring("X4", tfz + 0.25, d + 0.2, RED, 0.95)],
                  "screen": [{"type": "rewind", "from": 0.0, "to": rw}, ttl(["NOW WATCH", "FOUR"], [1], ttar - 0.1, tfz, 250, 110),
                             {"type": "freeze", "from": r3(tfz), "to": r3(d)},
                             pin("O4", "4  CUTTER", tfz - 0.05, d, "gold", 40), pin("O5", "5  SCREENER", tfz + 0.12, d, "white", 38),
                             pin("X4", "DEFENDER", tfz + 0.3, d, "red", 38)]})

    # 05 SECOND SCREEN: approach (A) -> screen angle (B) ---------------------------------------------------------------------------------
    d = dur["screen2"]
    tfive, tfour = L("now", 1, "screen2"), L("now", 4, "screen2")
    rm = [[0, OW(2.40)], [d, OW(3.45)]]
    q0, q1 = gate("screen2_set", rm, 0.0, d)
    shots.append({"id": "screen2", "name": "05 SECOND SCREEN: Now five screens for four.", "at": cuts["screen2"], "play": "A", "remap": rm,
                  "camera": [key(0, CAM_A), key(tfour - 0.2, CAM_A, "inOut"), key(d, CAM_B, "inOut")],
                  "ov3": [ring("O4", 0.0, d + 0.2, GOLD, 1.0), ring("X4", 0.0, d + 0.2, RED, 0.95),
                          STAG("O5", "X4", 2, M["screen2_set"], q0 + 0.05, d + 0.2, -10, 0.42),
                          route("O4", M["o4_plant"], M["catch"], tfour - 0.1, d + 0.2, GOLD, 0.55, 0.13)],
                  "screen": [pin("O5", "SECOND SCREEN", q0 + 0.1, tfour, "white", 40)]})

    # 06 THE DELAY: X4 runs into O5 (slow), freeze with the real routes, the race in one shot ---------------------------------------------
    d = dur["delay"]
    tinto, tfive2 = L("long", 3, "delay"), L("long", 4, "delay")        # "into", "five..."
    tand, tlong, tarnd = L("long", 5, "delay"), L("long", 10, "delay"), Le("long", 12, "delay")
    fz0 = tinto + 1.0                                                 # proof freeze: X4 still behind O5, O4 already gone
    fz1 = tarnd                                                       # hold the proof graphics until "around!" ends
    rm = [[0, OW(2.80)], [tinto + 0.36, OW(3.48)], [fz0, OW(3.80)], [fz1, OW(3.80)], [d, OW(4.25)]]
    x0, x1 = gate("x4_delayed", rm, tinto, d)
    o0, o1 = gate("o4_open", rm, tarnd - 0.3, d)
    shots.append({"id": "delay", "name": "06 THE DELAY: His defender runs into five... and has to take the long way around!", "at": cuts["delay"],
                  "play": "A", "remap": rm,
                  "camera": [key(0, CAM_B), key(fz0, CAM_B, "inOut"), key(fz1 + 0.5, CAM_C1, "inOut"), key(d, CAM_C1)],
                  "ov3": [ring("O4", 0.0, d + 0.2, GOLD, 1.0), ring("X4", 0.0, d + 0.2, RED, 0.95), ring("O5", 0.0, fz1 + 0.8, WHITE, 0.95),
                          route("O4", M["o4_plant"], M["catch"], 0.0, d + 0.2, GOLD, 0.01, 0.13, consume=True),
                          {"type": "ripple", "player": "O5", "color": WHITE, "from": r3(tinto), "to": r3(tinto + 0.6)},
                          route("X4", M["x4_contact"], OW(4.45), fz0 + 0.1, fz1 + 0.4, RED, 0.7, 0.10, dashed=True),
                          {"type": "separation", "a": "O4", "b": "X4", "color": GOLD, "from": max(x0, tlong), "to": r3(d + 0.2)}],
                  "screen": [{"type": "freeze", "from": r3(fz0), "to": r3(fz1)}, {"type": "grade", "from": r3(fz0), "to": r3(fz1)},
                             chip("DEFENDER DELAYED", max(x0, fz0), fz1 + 0.6, "red", 330, 52),
                             stamp("SLOW MOTION", 0.05, fz0), pin("O4", "OPEN AT THE RIM", max(o0, tarnd), d, "gold", 40)]})

    # 07 PASS AND FINISH: camera C, one view of thrower, corridor, cutter, trailing X4 and X5 ------------------------------------------------
    d = dur["pass"]
    trim, tpass, tfin = L("rim", 5, "pass"), L("rim", 7, "pass"), L("rim", 9, "pass")
    p_end = min(PLAY["duration"], M["make"] + 0.6)
    t_stop = tpass + (p_end - M["catch"]) / 0.8                      # 0.8x continuous: race, pass, catch, layup, make
    rm = [[0, M["catch"] - 0.8 * tpass], [tpass, M["catch"]], [t_stop, p_end], [d, p_end]]
    t_rel, t_catch, t_make = inv(rm, M["rel"]), inv(rm, M["catch"]), inv(rm, M["make"])
    shots.append({"id": "pass", "name": "07 PASS AND FINISH: Four is already at the rim. One pass. Easy finish.", "at": cuts["pass"], "play": "A", "remap": rm,
                  "camera": [key(0, CAM_C), key(t_catch, CAM_C, "inOut"), key(t_catch + 0.55, CAM_FIN, "inOut"), key(d, CAM_FIN)],
                  "ov3": [ring("O4", 0.0, t_make, GOLD, 1.0), ring("X4", 0.0, t_catch + 0.3, RED, 0.9),
                          {"type": "passLane", "src": "O3", "dst": CATCH, "color": GREEN, "w": 1.4, "from": r3(t_rel), "to": r3(t_catch + 0.1)},
                          {"type": "ballPath", "src": "O3", "dst": "O4", "color": GOLD, "draw": 0.2, "from": r3(t_rel), "to": r3(t_catch + 0.2)},
                          {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(t_make), "to": r3(d)}],
                  "screen": [pin("O3", "INBOUNDER", 0.0, t_rel + 0.3, "white", 38), dof("O4", t_catch - 0.2, t_make, 2.2, 560)]})

    # 08 REPLAY: decisive part only, overhead ------------------------------------------------------------------------------------------------
    d = dur["rep"]
    rw = 0.25
    rm = [[0, min(PLAY["duration"], M["make"] + 0.6)], [rw, OW(2.50)], [d, M["lay"]]]
    tS2, tX, tL = inv(rm, M["x4_contact"]), inv(rm, OW(3.75)), inv(rm, M["catch"])
    shots.append({"id": "rep", "name": "08 REPLAY: That's screen the screener.", "at": cuts["rep"], "play": "A", "remap": rm,
                  "camera": [key(0, CAM_FIN), key(rw + 0.2, CAM_REP, "inOut"), key(d, CAM_REP)],
                  "ov3": [ring("O4", rw, d + 0.2, GOLD, 1.0), ring("X4", rw, d + 0.2, RED, 0.95),
                          STAG("O5", "X4", 2, M["screen2_set"], rw, d + 0.2, 0, 0.5),
                          route("X4", OW(3.0), OW(4.45), tS2 - 0.1, d + 0.2, RED, 0.6, 0.10, dashed=True),
                          route("O4", M["o4_plant"], M["lay"], rw + 0.1, d + 0.2, GOLD, 0.6, 0.14)],
                  "screen": [{"type": "rewind", "from": 0.0, "to": rw}, stamp("REPLAY", rw, d),
                             ttl(["SCREEN"], [0], rw + 0.05, tS2 + 0.1, 250, 112), ttl(["SEPARATION"], [0], tS2 + 0.12, tL - 0.05, 250, 112),
                             ttl(["FINISH"], [0], tL - 0.03, d, 250, 112)]})

    # 09 TAKEAWAY: loop to the hook frame -----------------------------------------------------------------------------------------------------
    d = dur["take"]
    rm = [[0, M["lay"]], [0.35, HOOK_PT], [d, HOOK_PT]]
    shots.append({"id": "take", "name": "09 TAKEAWAY: The first screen sets up the second.", "at": cuts["take"], "play": "A", "remap": rm,
                  "camera": [key(0, CAM_REP), key(0.5, CAM_LOOP, "inOut"), key(d, CAM_LOOP)],
                  "ov3": [ring("O4", 0.35, d, GOLD, 1.0), ring("X4", 0.35, d, RED, 0.9),
                          {"type": "separation", "a": "O4", "b": "X4", "color": GOLD, "from": 0.4, "to": r3(d)}],
                  "screen": [{"type": "rewind", "from": 0.0, "to": 0.35}, {"type": "freeze", "from": 0.35, "to": r3(d)},
                             ttl(["THE HIDDEN", "LAYUP"], [1], 0.3, d, 250, 112), stamp("E2A SPORTS", 0.45, d)]})

    kw = ["four", "open.", "Box", "first", "screen.", "corner,", "follows.", "real", "target", "screener.", "five", "four.", "defender", "five...",
          "long", "around!", "rim.", "pass.", "finish.", "screener.", "sets", "second."]
    ep = {"id": "e2a-hidden-layup-blob-v3", "title": "THE HIDDEN LAYUP", "fps": 30, "voice": voice, "tail": r3(t_end - words[-1]["end"]),
          "autoSfx": False, "pinV2": True, "env": env, "athleteRenderer": "v33", "words": words,
          "subtitleGroups": [len(t.split()) for _, t in LINES], "subtitleBlock": True, "subtitleCommas": True, "subtitleY": 1420,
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
    ap.add_argument("--env", default="arena")
    a = ap.parse_args()
    words = json.load(open(os.path.join(D, "hidden-layup-v3", "hidden-layup-v3.words.json")))
    props, meta = build(words, a.voice or "hidden-layup-v3/voice.mix.wav", a.music, a.env)
    json.dump(props, open(a.out, "w"))
    if a.fit:
        ep = dict(props["episode"]); ep["plays"] = {k: v["id"] for k, v in PL.items()}
        json.dump(ep, open(a.fit, "w")); json.dump(words, open(a.fit.replace(".json", ".words.json"), "w"))
    print(json.dumps(meta))
