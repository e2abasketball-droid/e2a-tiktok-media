#!/usr/bin/env python3
"""E2A_BASELINE_INBOUND_THREE_READS (bi3r, owner brief 2026-12-05 "ONE BASELINE INBOUND. THREE WAYS TO SCORE.").
Isolated copy of the bob3 choreography (plays bi3r-r1/r2/r3, validator tools/bi3r_validate.py), new edit + new script.
 01 HOOK     read 3 in motion: X5 switches out to O1, O5 dives -> freeze just before the pass reaches O5: 3 WAYS TO SCORE / ONE INBOUND
 02 SETUP    pull back to the formation: inbounder, cutter
 03 READ 1   O2 cuts to the rim off O5's screen -> pass -> layup (BASKET CUT / LAYUP)
 04 READ 2   rewind: X5 takes the cut away, stagger O4 + O5 -> O1 open three (STAGGERED SCREENS / OPEN THREE)
 05 READ 3   rewind: X5 switches out -> freeze -> O5 dives -> pass -> finish (DEFENSE SWITCHES / BIG DIVES / OPEN FINISH)
 06 RECAP    three frozen panels (CUT -> LAYUP, STAGGER -> THREE, SWITCH -> BIG DIVE) + overhead diagram ONE INBOUND / THREE READS + logo
  python3 tactical/episodes/_gen-bi3r.py --words W.json --voice V --out props.json [--music M] [--env arena]"""
import argparse, json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PL = {k: json.load(open(os.path.join(T, "tactical", "plays", f"bi3r-{k}.json"))) for k in ("r1", "r2", "r3")}
VAL = json.load(open(os.path.join(D, "bi3r", "validation", "bi3r-validation.json")))
PRE = 0.6
OW = lambda t: round(t + PRE, 4)
MK = {k: v["marks"] for k, v in PL.items()}                       # engine seconds
TRUTH = {f"r{r}": {k: [[a + PRE, b + PRE] for a, b in w] for k, w in v.items()} for r, v in VAL["truth_windows_owner_s"].items()}
D1, D2 = OW(1.15), OW(3.15)
GOLD, WHITE, RED, GREEN = "#C9A24D", "#FFFFFF", "#E5483A", "#3BC46B"
r3 = lambda x: round(x, 3)
E = lambda p: [round(-p[0], 3), p[1]]

LINES = [("hook1", "Think you've stopped this baseline inbound?"), ("hook2", "Watch the third read."), ("setup", "Here's how it works."),
         ("read1", "First, the two cuts to the rim. If he's open, it's a quick pass and an easy layup."),
         ("read2", "Take that away, and the four and five set staggered screens."), ("open2", "The one comes off for an open three."),
         ("read3", "But if the five's defender switches out to stop the shooter..."),
         ("open3", "the five dives straight to the rim. Nobody's left to stop him."),
         ("recap", "Three options. Same inbound."), ("close", "Which one is your defense giving up?")]


def lines_for(mode="A"):
    return LINES


def line_words(words, mode="A"):
    res = {}
    for k, _ in LINES:
        res[k] = [w for w in words if w.get("line") == k]
        assert res[k], k
    return res


def _old_line_words(words, mode):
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

# cameras (engine coordinates: owner LEFT = engine +x = screen left; basket at the top). Elevated three-quarter rigs
# (pitch 46-48 from straight down, yaw 0 = one court geography for the whole video), fitted with scripts/fit-search.mts
# (feet+head of the listed players and the ball inside y 380-1300, side 60 px) over each window, fov 50.
fol = lambda ids, dist, pitch, yaw, fov=50, z=1.0: {"type": "orbit", "target": {"follow": ids, "z": z, "lead": 0.15, "window": 0.5}, "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
CAM_ALL = orb([-0.4, 6.4, 0.0], 25.0, 47, 0, 50)          # r1 0.6-1.8: all ten
CAM_R1 = orb([2.9, 5.4, 0.0], 15.5, 48, 0, 50)          # r1 1.2-3.4: O2's cut, X2, O5, X5, O3
CAM_FIN1 = fol(["O2"], 7.2, 58, -25)                       # O2's layup (basket side)
CAM_R2 = orb([-1.04, 7.6, 0.0], 21.0, 48, 0, 50)
CAM_R2P = orb([0.08, 7.3, 0.0], 24.5, 48, 0, 50)      # r2 pass: O3 -> O1 in one frame         # r2 1.7-4.9: both screens, O1, X1, X5, O3
CAM_WING = fol(["O1"], 8.5, 54, -15)                       # O1 catch-and-shoot (perimeter)
CAM_R3 = orb([-0.04, 6.0, 0.0], 17.5, 48, 0, 50)          # r3 2.5-4.7: stagger again, the switch
CAM_SW = orb([1.9, 4.6, 0.0], 15.5, 47, 0, 50)          # r3 3.0-4.5: X5 leaves O5, O5 dives, O3
CAM_FIN3 = fol(["O5"], 7.5, 58, -30)                       # O5's finish
CAM_SHOT = orb([3.2, 3.4, 1.2], 11.5, 58, -15, 50)        # r2: O1's shot arc and the rim
CAM_DIAG = orb([-0.4, 6.2, 0.0], 24.0, 40, 0, 50)         # recap diagram (higher, still not flat)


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


def build(words, voice, music, env):
    W = line_words(words)
    s0 = lambda k: W[k][0]["start"]
    wd = lambda k, i: W[k][i]["start"]
    we = lambda k, i: W[k][i]["end"]
    t_end = r3(W["close"][-1]["end"] + 1.4)
    cuts = {"hook": 0.0, "setup": s0("setup") - 0.12, "read1": s0("read1") - 0.1, "read2": s0("read2") - 0.1, "read3": s0("read3") - 0.1,
            "recap1": s0("recap") - 0.1}
    cuts["recap2"] = cuts["recap1"] + 0.8
    cuts["recap3"] = cuts["recap1"] + 1.6
    cuts["diagram"] = s0("close") - 0.1
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: wd(k, i) - cuts[sh]
    Le = lambda k, i, sh: we(k, i) - cuts[sh]
    M1, M2, M3 = MK["r1"], MK["r2"], MK["r3"]
    shots, ev = [], []
    report = {}
    add_ev = lambda sh, t, name, vol=1.0: ev.append({"t": r3(cuts[sh] + t), "name": name, "vol": vol})

    # 01 HOOK: read 3 in motion -> X5 jumps out to O1, O5 dives -> FREEZE just before the pass reaches O5 --------------------
    d = dur["hook"]
    tfz = Le("hook1", 5, "hook")                                    # end of "inbound?"
    fzp = M3["catch"] - 0.14
    rm = [[0, OW(3.1)], [tfz, fzp], [d, fzp]]
    shots.append({"id": "hook", "name": "01 HOOK: Think you've stopped this baseline inbound? Watch the third read.", "at": 0.0, "play": "r3", "remap": rm,
                  "camera": [key(0, CAM_R3), key(tfz, orb([1.4, 4.6, 0.0], 13.0, 50, 0, 50), "inOut"), key(d, orb([1.5, 4.4, 0.0], 12.2, 50, 0, 50))],
                  "ov3": [ring("X5", 0.2, d + 0.1, RED, 0.95), ring("O5", tfz, d + 0.1, GOLD, 1.05, True)],
                  "screen": [{"type": "freeze", "from": r3(tfz), "to": r3(d)}, {"type": "flash", "color": GOLD, "strength": 0.35, "from": r3(tfz), "to": r3(tfz + 0.18)},
                             {"type": "punch", "amount": 0.04, "from": r3(tfz), "to": r3(tfz + 0.35)},
                             ttl(["3 WAYS TO SCORE"], [0], 0.05, d, 200, 112), ttl(["ONE INBOUND"], [], tfz - 0.2, d, 330, 58),
                             pin("O5", "OPEN", tfz + 0.1, d, "gold", 46)]})
    add_ev("hook", tfz, "impact", 0.8)
    report["hook_speed"] = speeds(rm)

    # 02 SETUP: rewind + pull back to the formation; inbounder, cutter -------------------------------------------------------
    d = dur["setup"]
    rm = [[0, OW(0.0)], [d, OW(0.0)]]
    shots.append({"id": "setup", "name": "02 SETUP: Here's how it works.", "at": cuts["setup"], "play": "r1", "remap": rm,
                  "camera": [key(0, orb([-0.2, 5.6, 0.0], 18.0, 48, 0, 50)), key(min(0.8, d), CAM_ALL, "inOut"), key(d, CAM_ALL)],
                  "ov3": [ring("O3", 0.2, d + 0.1, WHITE, 0.9), ring("O2", 0.45, d + 0.1, GOLD, 1.0, True)],
                  "screen": [{"type": "rewind", "from": 0.0, "to": 0.35}, {"type": "freeze", "from": 0.35, "to": r3(d)},
                             pin("O3", "INBOUNDER", 0.25, d, "white", 38), pin("O2", "CUTTER", 0.5, d, "gold", 40)]})
    add_ev("setup", 0.0, "whoosh", 0.5)

    # 03 READ 1: O2 cuts to the rim off O5's screen; X2 caught; pass; layup ----------------------------------------------------
    d = dur["read1"]
    ttwo, tlay = L("read1", 2, "read1"), Le("read1", 17, "read1")
    rm = [[0, OW(0.0)], [ttwo, OW(0.02)], [tlay, M1["make"]], [tlay + 0.5, M1["make"] + 0.45], [d, M1["make"] + 0.45]]
    rel, cat, mak = inv(rm, M1["pass"]), inv(rm, M1["catch"]), inv(rm, M1["make"])
    c0, c1 = gate("r1", "x2_caught", rm, 0.0, cat)
    o0, o1 = gate("r1", "o2_open", rm, 0.0, cat + 0.2)
    shots.append({"id": "read1", "name": "03 READ 1: First, the two cuts to the rim... quick pass and an easy layup.", "at": cuts["read1"], "play": "r1", "remap": rm,
                  "camera": [key(0, CAM_ALL), key(1.1, CAM_R1, "inOut"), key(cat - 0.1, CAM_R1), key(cat + 0.45, CAM_FIN1, "inOut"), key(d, CAM_FIN1)],
                  "ov3": [ring("O2", 0.0, mak, GOLD, 1.0), ring("X2", c0, cat + 0.2, RED, 0.9),
                          route("O2", OW(0.0), M1["catch"], ttwo, cat + 0.1, GOLD, 0.6, 0.12, consume=True),
                          {"type": "ballPath", "src": "O3", "dst": "O2", "color": GOLD, "draw": 0.2, "from": r3(rel), "to": r3(cat + 0.2)},
                          {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(mak), "to": r3(d)}],
                  "screen": [chip("READ 1", 0.05, 1.6, "gold", 300, 56), chip("BASKET CUT", 0.45, cat, "gold", 380, 46),
                             pin("X2", "CAUGHT", c0, min(c1, cat), "red", 38), pin("O2", "OPEN", max(o0, rel - 0.1), min(o1, cat + 0.2), "gold", 44),
                             chip("LAYUP", mak, d, "gold", 300, 60), {"type": "freeze", "from": r3(tlay + 0.5), "to": r3(d)}]})
    add_ev("read1", mak, "swish", 0.55)
    report["read1_speeds"] = speeds(rm)

    # 04 READ 2: rewind to decision 1; X5 takes the cut away; stagger O4 then O5; O1 open three ----------------------------
    d = dur["read2"]
    rw = 0.4
    tfour, tfive = L("read2", 5, "read2"), L("read2", 7, "read2")
    topen = L("open2", 6, "read2")
    rm = [[0, M1["make"] + 0.45], [rw, OW(1.10)], [topen, M2["catch"]], [d - 0.3, M2["make"]], [d, M2["make"] + 0.25]]
    rel2, cat2, sh2, mak2 = inv(rm, M2["pass"]), inv(rm, M2["catch"]), inv(rm, M2["shot"]), inv(rm, M2["make"])
    h0, h1 = gate("r2", "x5_help_cut", rm, rw, 3.0)
    q40, q41 = gate("r2", "o4_set", rm, rw, cat2)
    q50, q51 = gate("r2", "o5_set2", rm, rw, cat2)
    op0, op1 = gate("r2", "o1_open", rm, rw, sh2)
    shots.append({"id": "read2", "name": "04 READ 2: Take that away... staggered screens. The one comes off for an open three.", "at": cuts["read2"], "play": "r2", "remap": rm,
                  "camera": [key(0, CAM_FIN1), key(rw, CAM_ALL), key(rw + 0.9, CAM_R2, "inOut"), key(rel2 - 0.45, CAM_R2), key(rel2, CAM_R2P, "inOut"), key(cat2 - 0.05, CAM_R2P), key(cat2 + 0.4, CAM_WING, "inOut"), key(sh2 + 0.05, CAM_WING), key(sh2 + 0.75, CAM_SHOT, "inOut"), key(d, CAM_SHOT)],
                  "ov3": [ring("X5", h0, h1 + 0.3, RED, 0.95), ring("O1", max(rw, tfour - 0.6), sh2 + 0.25, GOLD, 1.0),
                          ring("O4", max(q40, tfour - 0.1), min(q41, cat2), GOLD, 0.8), ring("O5", max(q50, tfive - 0.1), min(q51, cat2), GOLD, 0.8),
                          STAG("O4", "X1", 1, OW(1.78), max(q40, tfour - 0.1), min(q41, cat2) + 0.1, -8),
                          STAG("O5", "X1", 2, OW(3.08), max(q50, tfive - 0.1), min(q51, cat2) + 0.1, -12),
                          route("O1", OW(1.55), M2["catch"], max(rw, tfour - 0.6), cat2 + 0.1, GOLD, 0.6, 0.12, consume=True),
                          {"type": "ballPath", "src": "O3", "dst": "O1", "color": GOLD, "draw": 0.2, "from": r3(rel2), "to": r3(cat2 + 0.2)},
                          {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(mak2), "to": r3(d)}],
                  "screen": [{"type": "rewind", "from": 0.0, "to": rw}, chip("READ 2", rw, tfour, "gold", 300, 56),
                             pin("X5", "TAKES THE CUT", max(h0, rw + 0.05), h1 + 0.2, "red", 36),
                             chip("STAGGERED SCREENS", tfour, cat2 - 0.1, "gold", 300, 48),
                             pin("O1", "OPEN", max(op0, cat2 - 0.4), min(op1, sh2 + 0.1), "gold", 44),
                             chip("OPEN THREE", sh2 + 0.1, d, "gold", 300, 60)]})
    add_ev("read2", 0.0, "rewind", 0.5)
    add_ev("read2", max(q40, tfour - 0.1), "tick", 0.45)
    add_ev("read2", mak2, "swish", 0.55)
    report["read2_speeds"] = speeds(rm)

    # 05 READ 3: rewind into the stagger; X5 SWITCHES (freeze, red arrow, open lane); O5 dives; pass; finish ---------------
    d = dur["read3"]
    tsw = Le("read3", 5, "read3")                                     # end of "switches"
    tgo = L("open3", 0, "read3") - 0.05
    tstr, trim = L("open3", 3, "read3"), Le("open3", 6, "read3")
    pfz = OW(3.92)
    rm = [[0, M2["make"] + 0.25], [rw, OW(2.6)], [tsw, pfz], [tgo, pfz], [tstr, M3["catch"]], [trim + 0.35, M3["make"]], [trim + 0.85, M3["make"] + 0.45], [d, M3["make"] + 0.45]]
    rel3, cat3, mak3 = inv(rm, M3["pass"]), inv(rm, M3["catch"]), inv(rm, M3["make"])
    w0, w1 = gate("r3", "x5_switch", rm, rw, cat3)
    v0, v1 = gate("r3", "o5_dive", rm, rw, cat3)
    n0, n1 = gate("r3", "o5_open", rm, rw, cat3 + 0.2)
    shots.append({"id": "read3", "name": "05 READ 3: But if the five's defender switches out... the five dives straight to the rim.", "at": cuts["read3"], "play": "r3", "remap": rm,
                  "camera": [key(0, CAM_WING), key(rw, CAM_R3), key(tsw, CAM_R3, "inOut"), key(tgo, CAM_SW, "inOut"), key(cat3, CAM_SW), key(cat3 + 0.45, CAM_FIN3, "inOut"), key(d, CAM_FIN3)],
                  "ov3": [ring("X5", max(rw, w0 - 0.3), cat3, RED, 0.95, True), ring("O5", rw, mak3, GOLD, 1.0), ring("O1", rw, tsw, WHITE, 0.85),
                          route("X5", OW(3.15), OW(4.45), max(rw, w0 - 0.3), cat3, RED, 0.5, 0.10, dashed=True),
                          route("O5", OW(3.72), M3["catch"], tsw + 0.2, cat3 + 0.1, GOLD, 0.6, 0.13, consume=True),
                          {"type": "passLane", "src": "O3", "dst": E((-0.75, 3.7)), "color": GREEN, "w": 1.4, "from": r3(tsw + 0.3), "to": r3(cat3 + 0.1)},
                          {"type": "ballPath", "src": "O3", "dst": "O5", "color": GOLD, "draw": 0.2, "from": r3(rel3), "to": r3(cat3 + 0.2)},
                          {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.6, "from": r3(mak3), "to": r3(d)}],
                  "screen": [{"type": "rewind", "from": 0.0, "to": rw}, {"type": "freeze", "from": r3(tsw), "to": r3(tgo)},
                             {"type": "flash", "color": RED, "strength": 0.22, "from": r3(tsw), "to": r3(tsw + 0.16)},
                             chip("READ 3", rw, tsw, "gold", 300, 56),
                             pin("X5", "SWITCH", max(w0, tsw - 0.25), min(w1, tgo + 0.3), "red", 40),
                             chip("DEFENSE SWITCHES", tsw, tgo, "red", 300, 50),
                             chip("BIG DIVES", tgo, cat3, "gold", 300, 52),
                             pin("O5", "OPEN", max(n0, tgo), min(n1, cat3 + 0.15), "gold", 44),
                             chip("OPEN FINISH", mak3, d, "gold", 300, 60), {"type": "freeze", "from": r3(trim + 0.85), "to": r3(d)}]})
    add_ev("read3", 0.0, "rewind", 0.5)
    add_ev("read3", tsw, "impact", 0.75)
    add_ev("read3", tgo, "whoosh", 0.55)
    add_ev("read3", mak3, "swish", 0.6)
    report["read3_speeds"] = speeds(rm)
    report["read3_freeze"] = r3(tgo - tsw)

    # 06 RECAP: three frozen panels + the diagram -------------------------------------------------------------------------
    panels = [("recap1", "r1", M1["catch"] + 0.05, CAM_R1, "CUT → LAYUP", [route("O2", OW(0.0), M1["catch"], 0.0, 1.0, GOLD, 0.01, 0.12)], "O2"),
              ("recap2", "r2", M2["shot"] + 0.1, orb([5.2, 5.4, 0.0], 12.0, 50, 0, 50), "STAGGER → THREE", [route("O1", OW(1.55), M2["catch"], 0.0, 1.0, GOLD, 0.01, 0.12)], "O1"),
              ("recap3", "r3", M3["catch"] - 0.05, CAM_SW, "SWITCH → BIG DIVE", [route("X5", OW(3.15), OW(4.45), 0.0, 1.0, RED, 0.01, 0.10, dashed=True),
                                                                                route("O5", OW(3.72), M3["catch"], 0.0, 1.0, GOLD, 0.01, 0.12)], "O5")]
    for n, (sid, pl, pt, cam, txt, routes, who) in enumerate(panels):
        d = dur[sid]
        for o in routes:
            o["to"] = r3(d + 0.1)
        shots.append({"id": sid, "name": f"06 RECAP {n + 1}: {txt}", "at": r3(cuts[sid]), "play": pl, "remap": [[0, pt], [d, pt]],
                      "camera": [key(0, cam), key(d, cam)], "ov3": routes + [ring(who, 0.0, d + 0.1, GOLD, 1.0)],
                      "screen": [{"type": "freeze", "from": 0.0, "to": r3(d)}, {"type": "flash", "color": WHITE, "strength": 0.18, "from": 0.0, "to": 0.12},
                                 chip(f"{n + 1}", 0.0, d, "gold", 250, 60), chip(txt, 0.0, d, "gold", 340, 54)]})
        add_ev(sid, 0.0, "tick", 0.5)
    d = dur["diagram"]
    shots.append({"id": "diagram", "name": "07 DIAGRAM: Which one is your defense giving up?", "at": cuts["diagram"], "play": "r1", "remap": [[0, OW(0.0)], [d, OW(0.0)]],
                  "camera": [key(0, CAM_DIAG), key(d, orb([-0.4, 6.0, 0.0], 23.0, 40, 0, 50))],
                  "ov3": [{**route("O2", OW(0.0), M1["catch"], 0.1, d + 0.1, GOLD, 0.5, 0.2), "fromPlay": "r1"},
                          {**route("O1", OW(1.55), M2["catch"], 0.35, d + 0.1, GOLD, 0.5, 0.2), "fromPlay": "r2"},
                          {**route("O5", OW(3.15), M3["catch"], 0.6, d + 0.1, GOLD, 0.5, 0.2), "fromPlay": "r3"}],
                  "screen": [{"type": "freeze", "from": 0.0, "to": r3(d)}, pin("O2", "1", 0.15, d, "gold", 44), pin("O1", "2", 0.4, d, "gold", 44),
                             pin("O5", "3", 0.65, d, "gold", 44), ttl(["ONE INBOUND", "THREE READS"], [1], 0.05, d, 230, 104),
                             {"type": "logo", "big": False, "y": 1660, "width": 220, "from": r3(max(0.2, d - 2.0)), "to": r3(d)}]})
    add_ev("diagram", 0.0, "whoosh", 0.4)

    kw = ["third", "read.", "two", "rim.", "open,", "layup.", "staggered", "screens.", "open", "three.", "switches", "five", "dives", "rim.",
          "Nobody's", "Three", "options.", "inbound.", "defense"]
    ep = {"id": "e2a-bi3r", "title": "ONE BASELINE INBOUND. THREE WAYS TO SCORE.", "fps": 30, "voice": voice,
          "tail": r3(t_end - words[-1]["end"]), "autoSfx": False, "pinV2": True, "env": env, "athleteRenderer": "v33", "words": words,
          "subtitleGroups": [len(t.split()) for _, t in LINES], "subtitleBlock": True, "subtitleCommas": True, "subtitleY": 1440,
          "keywords": kw, "gradeBottom": 0.3, "shots": shots, "plays": PL}
    if music:
        ep["music"] = {"src": music, "volume": 1}
    return {"episode": ep}, {"duration": t_end, "cuts": {k: r3(v) for k, v in cuts.items()}, "dur": dur, "sfx": ev, **report}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--words", required=True)
    ap.add_argument("--voice", required=True)
    ap.add_argument("--music")
    ap.add_argument("--env", default="arena")
    ap.add_argument("--meta")
    a = ap.parse_args()
    words = [{k: v for k, v in w.items()} for w in json.load(open(a.words))]
    props, meta = build(words, a.voice, a.music, a.env)
    json.dump(props, open(a.out, "w"))
    if a.meta:
        json.dump(meta, open(a.meta, "w"), indent=1)
    print(json.dumps({k: v for k, v in meta.items() if k != "sfx"}))
