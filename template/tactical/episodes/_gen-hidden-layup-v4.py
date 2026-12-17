#!/usr/bin/env python3
"""E2A SPORTS - THE HIDDEN LAYUP V4 (owner brief 2026-11-29 11:37Z): ONE action, TWO reads.
"What are the two correct reads after 5 screens for 4?"
  READ 1 (play A = tactical/plays/hidden-layup-v3.json): X5 stays with O5 -> X4 delayed -> O3 hits O4 -> O4 scores.
  READ 2 (play B = tactical/plays/hidden-layup-v4-b.json): X5 helps on O4's cut -> O5 rolls -> O3 hits O5 -> O5 scores.
Both plays are identical until the decision (owner 3.05 s, checked frame by frame), so READ 2 starts with a visible
rewind to the SAME decision frame: two branches from one action, never one continuous possession.
Graphics are gated by each play's validator truth windows (tools/hidden_layup_validate.py). No debug text.
Storyboard (~28.4 s):
 01 HOOK      decision frame, O4 and O5 (gold), X5 (red, the defender who decides): TWO FINISHES
 02 SETUP     box, first screen (4 for 1), second screen (5 for 4)
 03 CHOOSE    camera B on O4 / O5 / X4 / X5, freeze at the decision: READ 1 IF X5 STAYS / READ 2 IF X5 HELPS
 04 READ 1    play A: X5 stays, X4 runs into O5, 4 IS OPEN, pass, layup
 05 READ 2    rewind to the same frame, play B: X5 HELPS (his real route), freeze, 5 ROLLS, OPEN AT THE RIM, pass, layup
 06 RECAP     same overhead camera, read 1 then read 2, real routes
 07 END       READ THE HELP, E2A SPORTS
  python3 tactical/episodes/_gen-hidden-layup-v4.py --out props.json [--fit ep.json] [--music p]"""
import argparse, json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PA = json.load(open(os.path.join(T, "tactical", "plays", "hidden-layup-v3.json")))
PB = json.load(open(os.path.join(T, "tactical", "plays", "hidden-layup-v4-b.json")))
VA = json.load(open(os.path.join(D, "hidden-layup-v4", "validation", "read1-tactical-validation.json")))
VB = json.load(open(os.path.join(D, "hidden-layup-v4", "validation", "read2-tactical-validation.json")))
CB = json.load(open(os.path.join(T, "tactical", "hidden-layup", "e2a_hidden_layup_v4_b.json")))
CA = json.load(open(os.path.join(T, "tactical", "hidden-layup", "e2a_hidden_layup_v3.json")))
OFF = CA["coordinates"]["engine_offset_s"]
PL = {"A": PA, "B": PB}
MA, MB = PA["marks"], PB["marks"]                  # engine seconds
OW = lambda t: round(t + OFF, 4)                   # owner -> engine
GOLD, WHITE, RED, GREEN = "#C9A24D", "#FFFFFF", "#E5483A", "#3BC46B"
TRUTH = {"A": {k: [[a + OFF, b + OFF] for a, b in v] for k, v in VA["truth_windows_owner_s"].items()},
         "B": {k: [[a + OFF, b + OFF] for a, b in v] for k, v in VB["truth_windows_owner_s"].items()}}
E = lambda p: [round(-p[0], 3), p[1]]
CATCH_A = E(CA["designed_spots"]["O4_catch"])
CATCH_B = E(CB["designed_spots"]["O5_catch"])
DEC = OW(3.00)                                     # the decision frame shown (identical in A and B: split at owner 3.05)
assert DEC < OW(CB["coverage"]["decision_owner_s"])

LINES = [("hook", "This action gives you two finishes."), ("setup", "Box set. Four screens for one... then five screens for four."),
         ("choose", "Now the defense has to choose."), ("read1", "If X5 stays home... four is open at the rim."),
         ("read2", "But if X5 jumps to help on the cut..."), ("roll", "five rolls, and now HE's the one wide open!"),
         ("same", "Same action. Two finishes."), ("help", "Read the help.")]


def line_words(words):
    res, i = {}, 0
    norm = lambda s: "".join(c for c in s.lower() if c.isalnum())
    for k, text in LINES:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w["text"]) for w in seg] == [norm(x) for x in text.split()], (k, [w["text"] for w in seg])
        res[k] = seg
        i += n
    assert i == len(words)
    return res


orb = lambda tg, dist, pitch, yaw=0, fov=50: {"type": "orbit", "target": tg, "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
fol = lambda ids, z=1.0, lead=0.0, win=0.45: {"follow": ids, "z": z, "lead": lead, "window": win}
key = lambda at, rig, ease=None: {"at": round(at, 3), "rig": rig, **({"ease": ease} if ease else {})}
r3 = lambda x: round(x, 3)

# cameras (engine coordinates: owner-right = negative engine x; basket at the top of the overhead)
CAM_HOOK = orb([-0.4, 4.2, 0.4], 10.2, 48, 10, 52)                         # O4, O5, X4, X5 and the rim
CAM_BOX = orb([-0.9, 3.4, 0.0], 13.2, 16, 0, 64)                           # A: tight overhead of the box
CAM_S1 = orb([-2.6, 4.5, 0.4], 10.4, 50, -8, 56)                           # first screen
CAM_B = orb([-0.9, 4.3, 0.4], 9.6, 50, 14, 52)                             # B: second screen, O4 / O5 / X4 / X5
CAM_C = orb([-0.4, 2.9, 0.4], 11.4, 44, -14, 54)                           # C: read 1, O4 escaping, X4 late, X5 home, O3
CAM_D = orb([-0.1, 3.3, 0.4], 10.6, 46, -10, 54)                           # D: read 2, X5's help, O5's roll, the rim, O3
CAM_FIN_A = orb([0.7, 2.2, 1.3], 7.0, 62, -36, 48)                         # E: O4's left-side finish
CAM_FIN_B = orb([-0.7, 2.2, 1.3], 7.0, 62, 30, 48)                         # E: O5's right-side finish
CAM_REP = orb([-0.2, 3.5, 0.0], 12.0, 14, 0, 62)                           # recap overhead (same frame for both reads)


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
    ok = [et / 30 for et in range(int(fr * 30), int(to * 30) + 1) if any(a <= ptime(remap, et / 30) <= b for a, b in TRUTH[play][name])]
    assert ok, f"claim {name} ({play}) is never true in [{fr}, {to}]"
    return r3(max(fr, ok[0])), r3(min(to, ok[-1]))


ttl = lambda lines, gold, fr, to, y=250, size=104, **kw: {"type": "title", "lines": lines, "gold": gold, "reveal": "mask", "from": r3(fr), "to": r3(to), "y": y, "size": size, "noOut": False, **kw}
chip = lambda text, fr, to, tone="gold", y=330, size=52: {"type": "chip", "text": text, "tone": tone, "align": "center", "size": size, "from": r3(fr), "to": r3(to), "y": y}
pin = lambda p, text, fr, to, tone="gold", size=42: {"type": "pin", "player": p, "text": text, "tone": tone, "from": r3(fr), "to": r3(to), "size": size}
ring = lambda p, fr, to, color=GOLD, size=1.0, pulse=False: {"type": "ring", "player": p, "color": color, "size": size, "pulse": pulse, "from": r3(fr), "to": r3(to)}
stamp = lambda text, fr, to, y=110: {"type": "stamp", "text": text, "tone": "gold", "y": y, "instant": True, "from": r3(fr), "to": r3(to)}
route = lambda p, t0, t1, fr, to, color, draw=0.5, w=0.13, consume=False, dashed=False: {
    "type": "route", "player": p, "t0": r3(t0), "t1": r3(t1), "color": color, "draw": draw, "width": w, "consume": consume, "dashed": dashed,
    "from": r3(fr), "to": r3(to)}
STAG = lambda who, vs, n, plant, fr, to, yaw=-12, size=0.4: {"type": "screenTag", "player": who, "vs": vs, "n": n, "label": "", "plantAt": plant,
                                                              "yaw": yaw, "labelOffset": [0.9, 0.9], "size": size, "from": r3(fr), "to": r3(to)}


def build(words, voice, music, env):
    W = line_words(words)
    s0 = lambda k: W[k][0]["start"]
    e0 = lambda k: W[k][-1]["end"]
    wd = lambda k, i: W[k][i]["start"]
    we = lambda k, i: W[k][i]["end"]
    t_end = r3(e0("help") + 1.3)
    cuts = {"hook": 0.0, "setup": s0("setup") - 0.1, "choose": s0("choose") - 0.1, "read1": s0("read1") - 0.1, "read2": s0("read2") - 0.1,
            "recapA": e0("roll") + 0.8, "recapB": wd("same", 2) - 0.1, "end": s0("help") - 0.15}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: wd(k, i) - cuts[sh]
    Le = lambda k, i, sh: we(k, i) - cuts[sh]
    shots = []

    # 01 HOOK: the decision frame; the two possible finishers (gold) and the defender who decides (red) ------------------------------
    d = dur["hook"]
    rm = [[0, OW(2.55)], [L("hook", 4, "hook"), DEC], [d, DEC]]                # freeze on "two"
    tfz = L("hook", 4, "hook")
    shots.append({"id": "hook", "name": "01 HOOK: This action gives you two finishes.", "at": 0.0, "play": "A", "remap": rm,
                  "camera": [key(0, CAM_HOOK), key(d, CAM_HOOK)],
                  "ov3": [ring("O4", 0.2, d + 0.1, GOLD, 1.0), ring("O5", 0.35, d + 0.1, GOLD, 1.0), ring("X5", tfz, d + 0.1, RED, 0.95, True)],
                  "screen": [stamp("E2A SPORTS", 0.0, d), {"type": "freeze", "from": r3(tfz), "to": r3(d)},
                             ttl(["ONE ACTION.", "TWO FINISHES."], [1], 0.15, d, 250, 104),
                             pin("O4", "4", 0.3, d, "gold", 46), pin("O5", "5", 0.45, d, "gold", 46)]})

    # 02 SETUP: box, first screen, second screen ---------------------------------------------------------------------------------------
    d = dur["setup"]
    tF, tthen, tfour = L("setup", 2, "setup"), L("setup", 6, "setup"), L("setup", 10, "setup")
    rm = [[0, OW(0.05)], [tF, OW(1.10)], [tthen, OW(2.00)], [tfour, OW(2.55)], [d, OW(2.75)]]
    s1a, s1b = gate("A", "screen1_set", rm, inv(rm, MA["screen1_set"]) - 0.02, inv(rm, MA["screen1_release"]))
    q0, q1 = gate("A", "screen2_set", rm, tthen, d)
    assert inv(rm, MA["screen2_set"]) < d
    shots.append({"id": "setup", "name": "02 SETUP: Box set. Four screens for one... then five screens for four.", "at": cuts["setup"], "play": "A", "remap": rm,
                  "camera": [key(0, CAM_BOX), key(0.7, CAM_BOX), key(tF + 0.2, CAM_S1, "inOut"), key(tthen + 0.2, CAM_S1, "inOut"), key(d, CAM_B, "inOut")],
                  "ov3": [ring("O4", 0.1, d + 0.2, GOLD, 1.0), STAG("O4", "X1", 1, MA["screen1_set"], s1a - 0.1, s1b + 0.2, -8),
                          ring("O5", tthen - 0.1, d + 0.2, GOLD, 0.95), STAG("O5", "X4", 2, MA["screen2_set"], q0, d + 0.2, -10, 0.42)],
                  "screen": [{"type": "rewind", "from": 0.0, "to": 0.2}, chip("BOX SET", 0.15, tF - 0.05, "gold", 330, 56),
                             pin("O3", "INBOUNDER", 0.25, tF - 0.05, "white", 38),
                             pin("O4", "4 SCREENS FOR 1", max(s1a, tF), min(s1b, tthen - 0.1), "gold", 40),
                             pin("O5", "5 SCREENS FOR 4", max(q0, tfour - 0.4), d, "gold", 40)]})

    # 03 CHOOSE: camera B on O4 / O5 / X4 / X5, freeze at the decision -----------------------------------------------------------------
    d = dur["choose"]
    tch = L("choose", 5, "choose")                                          # "choose."
    rm = [[0, OW(2.45)], [tch, DEC], [d, DEC]]
    shots.append({"id": "choose", "name": "03 CHOOSE: Now the defense has to choose.", "at": cuts["choose"], "play": "A", "remap": rm,
                  "camera": [key(0, CAM_B), key(d, CAM_B)],
                  "ov3": [ring("O4", 0.0, d + 0.2, GOLD, 1.0), ring("O5", 0.0, d + 0.2, GOLD, 0.95), ring("X5", 0.25, d + 0.2, RED, 0.95, True),
                          STAG("O5", "X4", 2, MA["screen2_set"], 0.0, d + 0.2, -10, 0.42)],
                  "screen": [{"type": "freeze", "from": r3(tch), "to": r3(d)}, pin("X5", "X5", 0.3, d, "red", 40),
                             pin("O5", "5 SCREENS FOR 4", *gate("A", "screen2_set", rm, 0.0, tch - 0.25), "gold", 40),
                             chip("READ 1   IF X5 STAYS", tch - 0.2, d, "gold", 300, 50), chip("READ 2   IF X5 HELPS", tch + 0.25, d, "red", 380, 50)]})

    # 04 READ 1 (play A): X5 stays, X4 delayed, 4 is open, pass, layup ---------------------------------------------------------------
    d = dur["read1"]
    tfour1, trim = L("read1", 4, "read1"), L("read1", 9, "read1")
    rm = [[0, DEC], [tfour1, OW(3.80)], [trim, MA["catch"]], [d, MA["make"] + 0.25]]
    t_rel, t_catch, t_make = inv(rm, MA["rel"]), inv(rm, MA["catch"]), inv(rm, MA["make"])
    o0, o1 = gate("A", "o4_open", rm, 0.0, t_catch + 0.2)
    shots.append({"id": "read1", "name": "04 READ 1: If X5 stays home... four is open at the rim.", "at": cuts["read1"], "play": "A", "remap": rm,
                  "camera": [key(0, CAM_B), key(1.3, CAM_C, "inOut"), key(t_catch, CAM_C), key(t_catch + 0.55, CAM_FIN_A, "inOut"), key(d, CAM_FIN_A)],
                  "ov3": [ring("O4", 0.0, t_make, GOLD, 1.0), ring("X5", 0.0, t_rel, WHITE, 0.9), ring("X4", 0.6, t_catch + 0.3, RED, 0.9),
                          route("X4", MA["x4_contact"], OW(4.45), 0.9, t_catch + 0.2, RED, 0.6, 0.10, dashed=True),
                          route("O4", MA["o4_plant"], MA["catch"], 0.3, t_catch + 0.1, GOLD, 0.6, 0.13, consume=True),
                          {"type": "passLane", "src": "O3", "dst": CATCH_A, "color": GREEN, "w": 1.4, "from": r3(t_rel), "to": r3(t_catch + 0.1)},
                          {"type": "ballPath", "src": "O3", "dst": "O4", "color": GOLD, "draw": 0.2, "from": r3(t_rel), "to": r3(t_catch + 0.2)},
                          {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(t_make), "to": r3(d)}],
                  "screen": [ttl(["READ 1"], [0], 0.0, 1.6, 250, 96), chip("IF X5 STAYS", 0.1, 1.6, "gold", 360, 50),
                             pin("X5", "X5 STAYS", 0.3, min(t_rel, tfour1), "white", 38),
                             pin("O4", "4 IS OPEN", max(o0, tfour1 - 0.1), min(o1, t_catch + 0.2), "gold", 42)]})

    # 05 READ 2 (play B): rewind to the same frame; X5 helps, freeze, 5 rolls, open at the rim, pass, layup -----------------------------
    d = dur["read2"]
    rw = 0.4
    tcut, tfive2, the = Le("read2", 7, "read2"), L("roll", 0, "read2"), L("roll", 4, "read2")     # "cut..." end, "five", "HE's"
    fz = OW(3.76)
    rm = [[0, MA["make"] + 0.25], [rw, DEC], [tcut, fz], [tfive2, fz], [the, MB["catch"]], [d, min(PB["duration"], MB["make"] + 0.25)]]
    b_rel, b_catch, b_make = inv(rm, MB["rel"]), inv(rm, MB["catch"]), inv(rm, MB["make"])
    h0, h1 = gate("B", "x5_help", rm, rw, b_catch)
    r0, r1 = gate("B", "o5_roll", rm, tcut - 0.1, b_catch + 0.2)
    p0, p1 = gate("B", "o5_open", rm, b_rel - 0.2, b_catch + 0.2)
    shots.append({"id": "read2", "name": "05 READ 2: But if X5 jumps to help on the cut... five rolls, and now HE's the one wide open!",
                  "at": cuts["read2"], "play": "B", "remap": rm,
                  "camera": [key(0, CAM_FIN_A), key(rw, CAM_B), key(rw + 0.9, CAM_D, "inOut"), key(b_catch, CAM_D), key(b_catch + 0.55, CAM_FIN_B, "inOut"), key(d, CAM_FIN_B)],
                  "ov3": [ring("O5", rw, b_make, GOLD, 1.0), ring("O4", rw, b_catch, GOLD, 0.9), ring("X5", rw, b_catch + 0.2, RED, 0.95),
                          route("X5", OW(3.05), OW(4.00), rw + 0.5, b_catch, RED, 1.2, 0.11, dashed=True),
                          route("O5", MB["roll"], MB["catch"], tcut - 0.05, b_catch + 0.1, GOLD, 0.6, 0.14),
                          {"type": "passLane", "src": "O3", "dst": CATCH_B, "color": GREEN, "w": 1.4, "from": r3(b_rel), "to": r3(b_catch + 0.1)},
                          {"type": "ballPath", "src": "O3", "dst": "O5", "color": GOLD, "draw": 0.2, "from": r3(b_rel), "to": r3(b_catch + 0.2)},
                          {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(b_make), "to": r3(d)}],
                  "screen": [{"type": "rewind", "from": 0.0, "to": rw}, ttl(["READ 2"], [0], rw, tcut, 250, 96), chip("IF X5 HELPS", rw + 0.1, tcut, "red", 360, 50),
                             {"type": "freeze", "from": r3(tcut), "to": r3(tfive2)},
                             chip("X5 HELPS", max(h0, tcut - 0.4), min(h1, b_rel + 0.3), "red", 300, 52),
                             pin("O5", "5 ROLLS", max(r0, tcut), min(r1, b_rel), "gold", 42),
                             pin("O5", "OPEN AT THE RIM", max(p0, b_rel), min(p1, b_catch + 0.2), "gold", 42)]})

    # 06 RECAP: same overhead camera, read 1 then read 2 ---------------------------------------------------------------------------------
    for sid, play, txt, k in (("recapA", "A", "X5 STAYS: HIT 4", "same"), ("recapB", "B", "X5 HELPS: HIT 5", "same")):
        d = dur[sid]
        Mx = MA if play == "A" else MB
        rm = [[0, OW(2.85)], [d, Mx["catch"] + 0.25]]
        ov = [ring("O4" if play == "A" else "O5", 0.0, d, GOLD, 1.0), ring("X4" if play == "A" else "X5", 0.0, d, RED, 0.95)]
        if play == "A":
            ov += [route("X4", MA["x4_contact"], OW(4.45), 0.1, d, RED, 0.5, 0.10, dashed=True), route("O4", MA["o4_plant"], MA["catch"], 0.1, d, GOLD, 0.5, 0.14)]
        else:
            ov += [route("X5", OW(3.05), OW(4.00), 0.1, d, RED, 0.5, 0.10, dashed=True), route("O5", MB["roll"], MB["catch"], 0.1, d, GOLD, 0.5, 0.14)]
        shots.append({"id": sid, "name": f"06 RECAP {play}", "at": cuts[sid], "play": play, "remap": rm,
                      "camera": [key(0, CAM_REP), key(d, CAM_REP)], "ov3": ov,
                      "screen": ([{"type": "rewind", "from": 0.0, "to": 0.25}] if play == "A" else []) +
                                [ttl(["READ 1" if play == "A" else "READ 2"], [0], 0.05, d, 250, 96), chip(txt, 0.1, d, "gold" if play == "A" else "red", 360, 50)]})

    # 07 END: READ THE HELP on the decision frame -----------------------------------------------------------------------------------------
    d = dur["end"]
    rm = [[0, DEC], [d, DEC]]
    shots.append({"id": "end", "name": "07 END: Read the help.", "at": cuts["end"], "play": "A", "remap": rm,
                  "camera": [key(0, CAM_HOOK), key(d, CAM_HOOK)],
                  "ov3": [ring("O4", 0.0, d, GOLD, 1.0), ring("O5", 0.0, d, GOLD, 1.0), ring("X5", 0.0, d, RED, 0.95, True)],
                  "screen": [{"type": "freeze", "from": 0.0, "to": r3(d)}, ttl(["READ", "THE HELP."], [1], 0.1, d, 250, 112), stamp("E2A SPORTS", 0.3, d)]})

    kw = ["two", "finishes.", "Box", "Four", "one...", "five", "four.", "choose.", "X5", "stays", "open", "rim.", "help", "cut...", "rolls,",
          "HE's", "open!", "Same", "Two", "Read", "help."]
    ep = {"id": "e2a-hidden-layup-blob-v4", "title": "THE HIDDEN LAYUP: TWO READS", "fps": 30, "voice": voice, "tail": r3(t_end - words[-1]["end"]),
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
    words = json.load(open(os.path.join(D, "hidden-layup-v4", "hidden-layup-v4.words.json")))
    props, meta = build(words, a.voice or "hidden-layup-v4/voice.mix.wav", a.music, a.env)
    json.dump(props, open(a.out, "w"))
    if a.fit:
        ep = dict(props["episode"]); ep["plays"] = {k: v["id"] for k, v in PL.items()}
        json.dump(ep, open(a.fit, "w")); json.dump(words, open(a.fit.replace(".json", ".words.json"), "w"))
    print(json.dumps(meta))
