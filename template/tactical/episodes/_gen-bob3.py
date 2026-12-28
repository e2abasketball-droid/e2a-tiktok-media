#!/usr/bin/env python3
"""E2A Basketball IQ - BASELINE OUT-OF-BOUNDS: ONE ACTION, THREE READS (bob3, owner master prompt 2026-12-04).
Edit generator for Tactical3DV2. Three engine plays that share every frame before their decision:
  r1 = tactical/plays/bob3-r1.json (X2 caught on O5's back screen -> O3 hits O2 at the rim)
  r2 = bob3-r2.json (X5 helps on the cut; stagger O4 + O5 for O1; X5 stays home -> O1 open on the wing, three)
  r3 = bob3-r3.json (same as r2 to owner 3.15 s; X5 switches out onto O1 -> O5 keeps going, layup)
Reads 2 and 3 start with a visible REWIND to the shared decision frame (never one continuous possession).
Graphics are gated by the validator truth windows (tools/bob3_validate.py). Storyboard:
 01 HOOK     inside the action (stagger, O1 flying off, X5 deciding) -> freeze: STOP
 02 PROMISE  formation overhead, the three scorers ringed: 1 SET / 3 WAYS TO SCORE
 03 SETUP    ball left, O5 back screen for O2
 04 READ 1   X2 caught -> 2 OPEN -> pass -> layup
 05 READ 2   rewind to decision 1: X5 helps, 2 clears, stagger, 1 flies off -> OPEN ON THE WING -> three
 06 READ 3   rewind to decision 2: X5 SWITCHES -> 5 KEEPS GOING -> NOBODY AT THE RIM -> layup
 07 LESSON   overhead, O5's whole path: every screen = a second threat
 08 CLOSE    RUN IT. READ IT. / SAVE IT
  python3 tactical/episodes/_gen-bob3.py --words W.json --voice V --out props.json [--mode A|B] [--music M] [--env arena]"""
import argparse, json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PL = {k: json.load(open(os.path.join(T, "tactical", "plays", f"bob3-{k}.json"))) for k in ("r1", "r2", "r3")}
VAL = json.load(open(os.path.join(D, "bob3", "validation", "bob3-validation.json")))
PRE = 0.6
OW = lambda t: round(t + PRE, 4)
MK = {k: v["marks"] for k, v in PL.items()}                       # engine seconds
TRUTH = {f"r{r}": {k: [[a + PRE, b + PRE] for a, b in w] for k, w in v.items()} for r, v in VAL["truth_windows_owner_s"].items()}
D1, D2 = OW(1.15), OW(3.15)
GOLD, WHITE, RED, GREEN = "#C9A24D", "#FFFFFF", "#E5483A", "#3BC46B"
r3 = lambda x: round(x, 3)
E = lambda p: [round(-p[0], 3), p[1]]

LINES = [("hook", "STOP wasting your baseline inbounds."), ("promise", "This one set gives you three ways to score."),
         ("setup", "Ball on the left. Five sets a back screen for two."), ("read1", "If his defender gets caught... two is open at the rim."),
         ("read2", "If not, two clears through. Four and five screen back to back... and one comes flying off them."),
         ("open2", "Wide open on the wing!"), ("read3", "But if five's defender switches out to stop the shot..."),
         ("open3", "five keeps going. Nobody's left at the rim!"), ("lesson", "Every screen here creates a second threat."),
         ("close", "Run it. Read it. Save it for your next game.")]
HOOK_B = ("hook", "The most dangerous player in this inbound isn't the first cutter.")
HOOK_C = ("hook", "Every screen here creates a second threat.")        # preview only (hook comparison)


def lines_for(mode):
    return [{"A": LINES[0], "B": HOOK_B, "C": HOOK_C}[mode]] + LINES[1:]


def line_words(words, mode):
    res, i = {}, 0
    norm = lambda s: "".join(c for c in s.lower() if c.isalnum())
    for k, text in lines_for(mode):
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w["text"]) for w in seg] == [norm(x) for x in text.split()], (k, [w["text"] for w in seg])
        res[k] = seg
        i += n
    assert i == len(words), (i, len(words))
    return res


orb = lambda tg, dist, pitch, yaw=0, fov=50: {"type": "orbit", "target": tg, "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
key = lambda at, rig, ease=None: {"at": r3(at), "rig": rig, **({"ease": ease} if ease else {})}

# cameras (engine coordinates: owner LEFT = engine +x = screen left; basket at the top of an overhead)
fol = lambda ids, dist, pitch, yaw, fov=50, z=1.0: {"type": "orbit", "target": {"follow": ids, "z": z, "lead": 0.15, "window": 0.5}, "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
# static rigs from scripts/fit-search.mts (ids feet+head inside y 330-1300 over each window), fov 50
CAM_HOOK = orb([1.4, 6.6, 0.0], 15.0, 36, 0, 50)        # r3 3.7-4.2: O1 off the stagger, O5, X5
CAM_ALL = orb([-0.4, 6.61, 0.0], 25.75, 36, 0, 50)        # formation, five attackers
CAM_LEFT = orb([2.35, 5.88, 0.0], 18.5, 30, 0, 50)        # r1 0.6-1.8: O3, O5, O2, X2, X5, X3
CAM_R1 = orb([2.21, 5.59, 0.0], 18.0, 30, 0, 50)         # r1 1.7-3.4: O2's cut, X2, the pass
CAM_FIN1 = fol(["O2"], 7.2, 58, -25)                       # O2's layup
CAM_HELP = orb([2.22, 5.56, 0.0], 17.75, 30, 0, 50)      # r2 1.7-2.8: X5 helps, O2 clears
CAM_TOP = orb([-1.2, 9.53, 0.0], 21.5, 42, 0, 50)        # r2 2.4-4.4: the stagger, O1 flying off
CAM_WING = fol(["O1"], 8.5, 54, -15)                       # O1's catch-and-shoot
CAM_R3 = orb([1.12, 6.24, 0.0], 19.5, 30, 0, 50)           # r3 3.7-5.0: the switch, O5's dive, O3
CAM_FIN3 = fol(["O5"], 7.5, 58, -30)                       # O5's layup
CAM_LESSON = orb([-0.4, 6.61, 0.0], 25.75, 30, 0, 50)    # overhead recap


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
    ok = [x / 30 for x in range(int(fr * 30), int(to * 30) + 1) if any(a <= ptime(remap, x / 30) <= b for a, b in TRUTH[play][name])]
    assert ok, f"claim {name} ({play}) is never true in [{fr}, {to}]"
    return r3(max(fr, ok[0])), r3(min(to, ok[-1]))


def speeds(remap):
    return [round((pb - pa) / (b - a), 2) for (a, pa), (b, pb) in zip(remap, remap[1:]) if b > a and pb != pa]


ttl = lambda lines, gold, fr, to, y=250, size=104, **kw: {"type": "title", "lines": lines, "gold": gold, "reveal": "mask", "from": r3(fr), "to": r3(to), "y": y, "size": size, "noOut": False, **kw}
chip = lambda text, fr, to, tone="gold", y=330, size=52: {"type": "chip", "text": text, "tone": tone, "align": "center", "size": size, "from": r3(fr), "to": r3(to), "y": y}
pin = lambda p, text, fr, to, tone="gold", size=42: {"type": "pin", "player": p, "text": text, "tone": tone, "from": r3(fr), "to": r3(to), "size": size}
ring = lambda p, fr, to, color=GOLD, size=1.0, pulse=False: {"type": "ring", "player": p, "color": color, "size": size, "pulse": pulse, "from": r3(fr), "to": r3(to)}
stamp = lambda text, fr, to, y=110: {"type": "stamp", "text": text, "tone": "gold", "y": y, "instant": True, "from": r3(fr), "to": r3(to)}
route = lambda p, t0, t1, fr, to, color, draw=0.5, w=0.13, consume=False, dashed=False: {
    "type": "route", "player": p, "t0": r3(t0), "t1": r3(t1), "color": color, "draw": draw, "width": w, "consume": consume, "dashed": dashed, "from": r3(fr), "to": r3(to)}
STAG = lambda who, vs, n, plant, fr, to, yaw=-12, size=0.4: {"type": "screenTag", "player": who, "vs": vs, "n": n, "label": "", "plantAt": plant,
                                                              "yaw": yaw, "labelOffset": [0.9, 0.9], "size": size, "from": r3(fr), "to": r3(to)}


def build(words, voice, music, env, mode):
    W = line_words(words, mode)
    s0 = lambda k: W[k][0]["start"]
    e0 = lambda k: W[k][-1]["end"]
    wd = lambda k, i: W[k][i]["start"]
    we = lambda k, i: W[k][i]["end"]
    t_end = r3(e0("close") + 1.2)
    cuts = {"hook": 0.0, "promise": s0("promise") - 0.08, "setup": s0("setup") - 0.1, "read1": s0("read1") - 0.1, "read2": s0("read2") - 0.1,
            "read3": s0("read3") - 0.1, "lesson": s0("lesson") - 0.15, "close": s0("close") - 0.1}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: wd(k, i) - cuts[sh]
    Le = lambda k, i, sh: we(k, i) - cuts[sh]
    shots, report = [], {}

    # 01 HOOK: inside the action (read 3 at the stagger), freeze on the first word ---------------------------------------------
    d = dur["hook"]
    tfz = Le("hook", {"A": 0, "B": 3, "C": 1}[mode], "hook")      # "STOP" / "dangerous" / "screen"
    rm = [[0, OW(3.05)], [tfz, OW(3.05) + tfz * 0.9], [d, OW(3.05) + tfz * 0.9]]
    fz_pt = rm[1][1]
    ov = [ring("O5", 0.0, d + 0.1, GOLD, 1.0), ring("X5", 0.25, d + 0.1, RED, 0.95, True), ring("O1", 0.1, d + 0.1, WHITE, 0.9)]
    sc = [stamp("E2A BASKETBALL IQ", 0.0, d), {"type": "freeze", "from": r3(tfz), "to": r3(d)}]
    if mode == "A":
        sc += [ttl(["STOP"], [0], 0.05, d, 230, 190), ttl(["WASTING YOUR", "BASELINE INBOUNDS"], [1], max(0.3, tfz), d, 470, 84)]
    elif mode == "B":
        sc += [ttl(["THE MOST", "DANGEROUS PLAYER"], [1], 0.05, d, 240, 96), pin("O5", "?", tfz, d, "gold", 54)]
    else:
        sc += [ttl(["EVERY SCREEN", "= A SECOND THREAT"], [1], 0.05, d, 240, 92), pin("O5", "2ND THREAT", tfz, d, "gold", 44)]
    shots.append({"id": "hook", "name": "01 HOOK", "at": 0.0, "play": "r3", "remap": rm, "camera": [key(0, CAM_HOOK), key(d, CAM_HOOK)], "ov3": ov, "screen": sc})

    # 02 PROMISE: the formation, the three scorers ---------------------------------------------------------------------------
    d = dur["promise"]
    rm = [[0, OW(0.0)], [d, OW(0.0)]]
    tthree = L("promise", 5, "promise")
    shots.append({"id": "promise", "name": "02 PROMISE: This one set gives you three ways to score.", "at": cuts["promise"], "play": "r1", "remap": rm,
                  "camera": [key(0, CAM_ALL), key(d, CAM_ALL)],
                  "ov3": [ring("O2", tthree, d + 0.1, GOLD, 1.0), ring("O1", tthree + 0.15, d + 0.1, GOLD, 1.0), ring("O5", tthree + 0.3, d + 0.1, GOLD, 1.0)],
                  "screen": [{"type": "freeze", "from": 0.0, "to": r3(d)}, ttl(["1 SET.", "3 WAYS TO SCORE."], [1], 0.1, d, 250, 96),
                             pin("O2", "1", tthree, d, "gold", 46), pin("O1", "2", tthree + 0.15, d, "gold", 46), pin("O5", "3", tthree + 0.3, d, "gold", 46)]})

    # 03 SETUP: ball left, O5 back screen for O2 -------------------------------------------------------------------------------
    d = dur["setup"]
    tfive = L("setup", 4, "setup")
    rm = [[0, OW(0.0)], [tfive - 0.3, OW(0.0)], [d, OW(1.0)]]
    s1a, s1b = gate("r1", "o5_screen1", rm, 0.0, d)
    shots.append({"id": "setup", "name": "03 SETUP: Ball on the left. Five sets a back screen for two.", "at": cuts["setup"], "play": "r1", "remap": rm,
                  "camera": [key(0, CAM_ALL), key(0.6, CAM_LEFT, "inOut"), key(d, CAM_LEFT)],
                  "ov3": [ring("O3", 0.0, tfive, WHITE, 0.9), ring("O5", tfive - 0.1, d + 0.2, GOLD, 1.0), ring("O2", tfive + 0.4, d + 0.2, GOLD, 0.9),
                          route("O5", OW(0.05), OW(1.0), tfive - 0.1, d + 0.2, GOLD, 0.6, 0.12),
                          STAG("O5", "X2", 1, OW(1.0), s1a, d + 0.2, -10)],
                  "screen": [pin("O3", "INBOUNDER", 0.15, tfive - 0.05, "white", 40), pin("O5", "BACK SCREEN", max(s1a, tfive + 0.3), d, "gold", 40)]})

    # 04 READ 1: X2 caught, 2 open, pass, layup --------------------------------------------------------------------------------
    d = dur["read1"]
    tcaught, ttwo = Le("read1", 4, "read1"), L("read1", 5, "read1")       # "caught..." end, "two"
    M1 = MK["r1"]
    rm = [[0, OW(1.0)], [ttwo, M1["pass"] + 0.3], [d - 0.4, M1["make"]], [d, M1["make"] + 0.3]]
    rel, cat, mak = inv(rm, M1["pass"]), inv(rm, M1["catch"]), inv(rm, M1["make"])
    c0, c1 = gate("r1", "x2_caught", rm, 0.0, cat)
    o0, o1 = gate("r1", "o2_open", rm, 0.0, cat + 0.2)
    shots.append({"id": "read1", "name": "04 READ 1: If his defender gets caught... two is open at the rim.", "at": cuts["read1"], "play": "r1", "remap": rm,
                  "camera": [key(0, CAM_LEFT), key(1.0, CAM_R1, "inOut"), key(cat, CAM_R1), key(cat + 0.5, CAM_FIN1, "inOut"), key(d, CAM_FIN1)],
                  "ov3": [ring("O2", 0.0, mak, GOLD, 1.0), ring("X2", 0.2, cat + 0.2, RED, 0.9),
                          route("O2", OW(1.0), M1["catch"], 0.1, cat + 0.1, GOLD, 0.6, 0.13, consume=True),
                          {"type": "passLane", "src": "O3", "dst": E((-1.25, 3.35)), "color": GREEN, "w": 1.4, "from": r3(rel), "to": r3(cat + 0.1)},
                          {"type": "ballPath", "src": "O3", "dst": "O2", "color": GOLD, "draw": 0.2, "from": r3(rel), "to": r3(cat + 0.2)},
                          {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(mak), "to": r3(d)}],
                  "screen": [chip("READ 1", 0.05, 1.4, "gold", 300, 56), pin("X2", "CAUGHT", c0, min(c1, ttwo + 0.4), "red", 40),
                             pin("O2", "OPEN", max(o0, ttwo), min(o1, cat + 0.2), "gold", 44)]})
    report["read1_speeds"] = speeds(rm)
    report["events"] = [r3(cuts["read1"] + mak)]

    # 05 READ 2: rewind to decision 1; X5 helps, 2 clears, stagger, 1 flies off, open on the wing, three ----------------------
    d = dur["read2"] + 0  # covers read2 + open2
    M2 = MK["r2"]
    rw = 0.4
    tclears, tfour, tone = Le("read2", 4, "read2"), L("read2", 5, "read2"), L("read2", 12, "read2")      # "through." end, "Four", "one"
    twide = wd("open2", 0) - cuts["read2"]
    d = r3((cuts["read3"]) - cuts["read2"])
    rm = [[0, M1["make"] + 0.3], [rw, OW(1.10)], [tclears, OW(2.05)], [tone, OW(3.0)], [twide, M2["catch"]], [d - 0.2, M2["make"]], [d, M2["make"] + 0.2]]
    rel2, cat2, sh2, mak2 = inv(rm, M2["pass"]), inv(rm, M2["catch"]), inv(rm, M2["shot"]), inv(rm, M2["make"])
    h0, h1 = gate("r2", "x5_help_cut", rm, rw, tclears + 0.3)
    q40, q41 = gate("r2", "o4_set", rm, rw, cat2)
    q50, q51 = gate("r2", "o5_set2", rm, rw, cat2)
    op0, op1 = gate("r2", "o1_open", rm, rw, sh2)
    shots.append({"id": "read2", "name": "05 READ 2: If not... wide open on the wing!", "at": cuts["read2"], "play": "r2", "remap": rm,
                  "camera": [key(0, CAM_LEFT), key(rw, CAM_LEFT), key(rw + 0.3, CAM_HELP, "inOut"), key(tclears + 0.2, CAM_TOP, "inOut"), key(tone + 0.4, CAM_TOP), key(cat2 - 0.3, CAM_WING, "inOut"), key(d, CAM_WING)],
                  "ov3": [ring("X5", rw, tclears + 0.4, RED, 0.95), ring("O1", tfour - 0.2, sh2 + 0.2, GOLD, 1.0), ring("X1", tone, cat2, RED, 0.85),
                          STAG("O4", "X1", 1, OW(1.78), max(q40, tfour - 0.1), min(q41, cat2) + 0.1, -8),
                          STAG("O5", "X1", 2, OW(3.08), max(q50, tfour + 0.6), min(q51, cat2) + 0.1, -12),
                          route("O1", OW(1.55), M2["catch"], tone - 0.3, cat2 + 0.1, GOLD, 0.6, 0.13, consume=True),
                          {"type": "passLane", "src": "O3", "dst": E((-6.0, 5.3)), "color": GREEN, "w": 1.4, "from": r3(rel2), "to": r3(cat2 + 0.1)},
                          {"type": "ballPath", "src": "O3", "dst": "O1", "color": GOLD, "draw": 0.2, "from": r3(rel2), "to": r3(cat2 + 0.2)},
                          {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(mak2), "to": r3(d)}],
                  "screen": [{"type": "rewind", "from": 0.0, "to": rw}, chip("READ 2", rw, tfour, "gold", 300, 56),
                             pin("X5", "HELP", max(h0, rw + 0.1), min(h1, tclears + 0.2), "red", 40),
                             chip("2 SCREENS", tfour + 0.2, tone + 0.6, "gold", 300, 52),
                             pin("O1", "OPEN", max(op0, twide - 0.1), min(op1, sh2 + 0.1), "gold", 46)]})
    report["read2_speeds"] = speeds(rm)
    report["events"] += [r3(cuts["read2"] + sh2), r3(cuts["read2"] + mak2)]

    # 06 READ 3: rewind to decision 2; X5 switches, 5 keeps going, nobody at the rim, layup -----------------------------------
    M3 = MK["r3"]
    tsw, tfive3, tnob = L("read3", 4, "read3"), L("open3", 0, "read3"), L("open3", 3, "read3")      # "switches", "five", "Nobody's"
    d = r3(cuts["lesson"] - cuts["read3"])
    tfz3 = r3(tsw + 0.45)
    tgo3 = r3(tfz3 + 1.3)
    rm = [[0, M2["make"] + 0.2], [rw, OW(2.4)], [tfz3, OW(3.55)], [tgo3, OW(3.55)], [tnob, M3["catch"]], [d - 0.25, M3["make"]], [d, M3["make"] + 0.25]]
    rel3, cat3, mak3 = inv(rm, M3["pass"]), inv(rm, M3["catch"]), inv(rm, M3["make"])
    w0, w1 = gate("r3", "x5_switch", rm, rw, cat3)
    v0, v1 = gate("r3", "o5_dive", rm, rw, cat3)
    n0, n1 = gate("r3", "o5_open", rm, rw, cat3 + 0.2)
    shots.append({"id": "read3", "name": "06 READ 3: But if five's defender switches... nobody's left at the rim!", "at": cuts["read3"], "play": "r3", "remap": rm,
                  "camera": [key(0, CAM_TOP), key(rw, CAM_TOP), key(tsw + 0.3, CAM_R3, "inOut"), key(cat3, CAM_R3), key(cat3 + 0.5, CAM_FIN3, "inOut"), key(d, CAM_FIN3)],
                  "ov3": [ring("X5", rw, cat3, RED, 0.95, True), ring("O5", rw, mak3, GOLD, 1.0),
                          route("X5", OW(3.15), OW(4.45), tsw - 0.2, cat3, RED, 0.6, 0.10, dashed=True),
                          route("O5", OW(3.72), M3["catch"], max(v0, tfive3 - 0.2), cat3 + 0.1, GOLD, 0.5, 0.14, consume=True),
                          {"type": "passLane", "src": "O3", "dst": E((-0.75, 3.7)), "color": GREEN, "w": 1.4, "from": r3(rel3), "to": r3(cat3 + 0.1)},
                          {"type": "ballPath", "src": "O3", "dst": "O5", "color": GOLD, "draw": 0.2, "from": r3(rel3), "to": r3(cat3 + 0.2)},
                          {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(mak3), "to": r3(d)}],
                  "screen": [{"type": "rewind", "from": 0.0, "to": rw}, {"type": "freeze", "from": tfz3, "to": tgo3}, chip("READ 3", rw, tsw, "gold", 300, 56),
                             pin("X5", "SWITCH", max(w0, tsw - 0.1), min(w1, tfive3 + 0.3), "red", 40),
                             pin("O5", "KEEPS GOING", max(v0, tfive3), min(v1, tnob), "gold", 42),
                             chip("NOBODY AT THE RIM", max(n0, tnob), min(n1 + 0.4, d), "gold", 1270, 50)]})
    report["read3_speeds"] = speeds(rm)
    report["events"] += [r3(cuts["read3"] + tfz3), r3(cuts["read3"] + mak3)]

    # 07 LESSON: overhead, O5's whole path (screen 1 -> screen 2 -> rim) --------------------------------------------------------
    d = dur["lesson"]
    rm = [[0, OW(3.65)], [d, OW(3.65)]]
    shots.append({"id": "lesson", "name": "07 LESSON: Every screen here creates a second threat.", "at": cuts["lesson"], "play": "r3", "remap": rm,
                  "camera": [key(0, CAM_LESSON), key(d, CAM_LESSON)],
                  "ov3": [ring("O5", 0.0, d + 0.1, GOLD, 1.05, True), route("O5", OW(0.0), OW(4.6), 0.1, d + 0.1, GOLD, 1.4, 0.13),
                          ring("O2", 0.2, d + 0.1, WHITE, 0.85), ring("O1", 0.3, d + 0.1, WHITE, 0.85)],
                  "screen": [{"type": "freeze", "from": 0.0, "to": r3(d)}, ttl(["EVERY SCREEN", "= A SECOND THREAT"], [1], 0.1, d, 250, 92)]})

    # 08 CLOSE -----------------------------------------------------------------------------------------------------------------
    d = dur["close"]
    rm = [[0, OW(3.65)], [d, OW(3.65)]]
    shots.append({"id": "close", "name": "08 CLOSE: Run it. Read it. Save it for your next game.", "at": cuts["close"], "play": "r3", "remap": rm,
                  "camera": [key(0, CAM_LESSON), key(d, CAM_ALL)],
                  "ov3": [ring("O5", 0.0, d, GOLD, 1.0)],
                  "screen": [{"type": "freeze", "from": 0.0, "to": r3(d)}, {"type": "scrim", "opacity": 0.35, "from": 0.0, "to": r3(d)},
                             ttl(["RUN IT.", "READ IT."], [1], 0.05, d, 300, 110), ttl(["SAVE IT"], [0], L("close", 4, "close"), d, 620, 96),
                             {"type": "logo", "big": True, "y": 900, "from": r3(max(0.1, d - 1.6)), "to": r3(d)}]})

    kw = ["STOP", "inbounds.", "three", "score.", "back", "screen", "caught...", "open", "rim.", "back", "flying", "Wide", "open", "wing!",
          "switches", "shot...", "keeps", "going.", "Nobody's", "rim!", "Every", "second", "threat.", "Save", "dangerous", "cutter."]
    ep = {"id": f"e2a-bob3-{mode.lower()}", "title": "BASELINE OUT-OF-BOUNDS: ONE ACTION, THREE READS", "fps": 30, "voice": voice,
          "tail": r3(t_end - words[-1]["end"]), "autoSfx": False, "pinV2": True, "env": env, "athleteRenderer": "v33", "words": words,
          "subtitleGroups": [len(t.split()) for _, t in lines_for(mode)], "subtitleBlock": True, "subtitleCommas": True, "subtitleY": 1420,
          "keywords": kw, "gradeBottom": 0.3, "shots": shots, "plays": PL}
    if music:
        ep["music"] = {"src": music, "volume": 1}
    return {"episode": ep}, {"duration": t_end, "cuts": {k: r3(v) for k, v in cuts.items()}, "dur": dur, **report}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--words", required=True)
    ap.add_argument("--voice", required=True)
    ap.add_argument("--music")
    ap.add_argument("--env", default="arena")
    ap.add_argument("--mode", default="A")
    a = ap.parse_args()
    words = json.load(open(a.words))
    props, meta = build(words, a.voice, a.music, a.env, a.mode)
    json.dump(props, open(a.out, "w"))
    print(json.dumps(meta))
