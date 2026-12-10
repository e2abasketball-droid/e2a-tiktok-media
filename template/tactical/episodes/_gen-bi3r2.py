#!/usr/bin/env python3
"""E2A_BASELINE_INBOUND_THREE_READS V02 (owner brief 2026-12-06 01:05Z, premium rebuild). Isolated: plays bi3r2-r1/r2/r3
(specs/_gen-bi3r2.py, validator tools/bi3r2_validate.py); V01 (_gen-bi3r.py, plays bi3r-*) is untouched.
 01 HOOK     read 2 timing: the cut is covered (X5 helps) -> red lane O3 -> O2, red X, push-in, FREEZE before the pass:
             STOP FORCING THIS PASS
 02 HOOK 2   pull back on the same frozen frame: 1 INBOUND / 3 READS
 03 READ 1   orientation (inbounder, cutter) -> X2 caught on O5's screen -> O2 cuts -> pass -> layup
 04 READ 2   rewind, orientation -> X5 covers the cut -> stagger: SCREEN 1 / SCREEN 2 on one stable camera (slow) ->
             O1 open -> close-up only after the catch -> three
 05 READ 3   rewind, orientation (X5 red outline) -> X5 switches: FREEZE, DEFENSIVE SWITCH, red arrow, gold opening ->
             O5 dives, O3 passes, O5 finishes (switch and dive in one frame)
 06 RECAP    BASKET CUT / STAGGERED THREE / SWITCH AND DIVE -> ONE INBOUND / THREE READS -> READ THE DEFENSE. + logo
  python3 tactical/episodes/_gen-bi3r2.py --words W.json --voice V --out props.json [--music M] [--meta meta.json]"""
import argparse, json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PL = {k: json.load(open(os.path.join(T, "tactical", "plays", f"bi3r2-{k}.json"))) for k in ("r1", "r2", "r3")}
VAL = json.load(open(os.path.join(D, "bi3r", "v02", "validation", "bi3r2-validation.json")))
PRE = 0.6
OW = lambda t: round(t + PRE, 4)
MK = {k: v["marks"] for k, v in PL.items()}                       # engine seconds
TRUTH = {f"r{r}": {k: [[a + PRE, b + PRE] for a, b in w] for k, w in v.items()} for r, v in VAL["truth_windows_owner_s"].items()}
GOLD, WHITE, RED = "#C9A24D", "#FFFFFF", "#E5483A"
r3 = lambda x: round(x, 3)
KEYS = ["hook1", "hook2", "r1a", "r1b", "r2a", "r2s", "r2b", "r3a", "r3b", "close1", "close2"]
SUB_GROUPS = [5, 6, 9, 10, 11, 4, 10, 11, 8, 5, 6]


def line_words(words):
    res = {k: [w for w in words if w.get("line") == k] for k in KEYS}
    for k in KEYS:
        assert res[k], k
    return res


orb = lambda tg, dist, pitch, yaw=0, fov=50: {"type": "orbit", "target": tg, "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
key = lambda at, rig, ease=None: {"at": r3(at), "rig": rig, **({"ease": ease} if ease else {})}
fol = lambda ids, dist, pitch, yaw, fov=50, z=1.0: {"type": "orbit", "target": {"follow": ids, "z": z, "lead": 0.15, "window": 0.5}, "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
# cameras: engine coordinates (owner LEFT = engine +x = screen left; basket at the top), yaw 0 = one court geography
CAM_ALL = orb([-0.4, 6.4, 0.0], 25.0, 47, 0, 50)          # all ten, formation
CAM_HOOK0 = orb([1.6, 4.2, 0.0], 16.5, 48, 0, 50)         # hook start: O3, O2's cut, X5, X2
CAM_HOOK1 = orb([2.7, 3.8, 0.0], 12.6, 50, 0, 50)
CAM_HOOK2 = orb([2.75, 3.85, 0.0], 12.0, 50, 0, 50)    # hook freeze: O3 under the title, O2 above the subtitles         # hook push-in on the lane O3 -> O2 and X5
CAM_R1O = orb([2.48, 5.99, 0.0], 16.75, 44, 0, 50)        # read 1 orientation: O3, O2, O5, X2, X5 (fit r1 0.6-2.0)
CAM_R1 = orb([2.9, 5.4, 0.0], 15.5, 48, 0, 50)            # O2's cut, X2, O5, X5, O3
CAM_FIN1 = fol(["O2"], 7.2, 58, -25)                       # O2's layup
CAM_R2 = orb([-1.04, 7.6, 0.0], 21.0, 48, 0, 50)          # read 2 start: cut covered + O1 + stagger
CAM_STAG = orb([1.69, 7.49, 0.0], 18.75, 48, 0, 50)  # fit-search r2 3.5-5.35 O1 X1 O4 O5 + ball         # ONE stable camera through both screens + the pass
CAM_WING = fol(["O1"], 8.5, 54, -15)                       # O1 after he is open
CAM_SHOT = orb([3.2, 3.4, 1.2], 11.5, 58, -15, 50)        # shot arc and rim
CAM_R3 = orb([-0.04, 6.0, 0.0], 17.5, 48, 0, 50)          # read 3 orientation: stagger, X5, O5
CAM_SW = orb([1.9, 4.6, 0.0], 15.5, 47, 0, 50)            # switch AND dive in one frame, O3
CAM_FIN3 = fol(["O5"], 7.5, 58, -30)                       # O5's finish
CAM_DIAG = orb([-0.4, 6.2, 0.0], 24.0, 40, 0, 50)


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
route = lambda p, t0, t1, fr, to, color, draw=0.5, w=0.13, consume=False, dashed=False: {
    "type": "route", "player": p, "t0": r3(t0), "t1": r3(t1), "color": color, "draw": draw, "width": w, "consume": consume, "dashed": dashed, "from": r3(fr), "to": r3(to)}
STAG = lambda who, vs, n, plant, fr, to, yaw=-12, size=0.4: {"type": "screenTag", "player": who, "vs": vs, "n": n, "label": "", "plantAt": plant,
                                                              "yaw": yaw, "labelOffset": [0.9, 0.9], "size": size, "from": r3(fr), "to": r3(to)}
HOOK_PT = OW(1.85)          # r2: O2 mid-cut, X5 sits in the lane between the ball and O2 (truth x5_help_cut 1.66-2.13 owner)
X_AT = [2.79, 3.2]          # engine: on the lane O3 -> O2, open floor between the ball and X5 (visible)


def build(words, voice, music, env):
    W = line_words(words)
    s0 = lambda k: W[k][0]["start"]
    wd = lambda k, i: W[k][i]["start"]
    we = lambda k, i: W[k][i]["end"]
    t_end = r3(W["close2"][-1]["end"] + 2.8)
    cuts = {"hook": 0.0, "hook2": s0("hook2") - 0.12, "read1": we("hook2", -1) + 0.25, "read2": we("r1b", -1) + 0.75,
            "read3": we("r2b", -1) + 1.15, "recap1": we("r3b", -1) + 0.75}
    rec = (s0("close2") - 0.15) - cuts["recap1"]
    cuts["recap2"] = cuts["recap1"] + rec / 3
    cuts["recap3"] = cuts["recap1"] + 2 * rec / 3
    cuts["diagram"] = s0("close2") - 0.15
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: wd(k, i) - cuts[sh]
    Le = lambda k, i, sh: we(k, i) - cuts[sh]
    M1, M2, M3 = MK["r1"], MK["r2"], MK["r3"]
    shots, ev, report = [], [], {}
    add_ev = lambda sh, t, name, vol=1.0: ev.append({"t": r3(cuts[sh] + t), "name": name, "vol": vol})

    # 01 HOOK: the covered cut, red lane + red X, push-in, freeze before the pass ----------------------------------------
    d = dur["hook"]
    tfz = L("hook1", 4, "hook")                                     # "pass!"
    rm = [[0, OW(1.0)], [tfz, HOOK_PT], [d, HOOK_PT]]
    h0, h1 = gate("r2", "x5_help_cut", rm, 0.0, d)
    shots.append({"id": "hook", "name": "01 HOOK: STOP forcing this inbound pass!", "at": 0.0, "play": "r2", "remap": rm,
                  "camera": [key(0, CAM_HOOK0), key(tfz, CAM_HOOK1, "inOut"), key(d, CAM_HOOK2)],
                  "ov3": [ring("O2", 0.0, d + 0.1, GOLD, 0.95), ring("X5", max(0.25, h0 - 0.2), d + 0.1, RED, 1.0, True),
                          {"type": "passLane", "src": "O3", "dst": "O2", "color": RED, "w": 1.25, "from": 0.35, "to": r3(d + 0.1)},
                          {"type": "blocked", "at": X_AT, "color": RED, "from": r3(tfz - 0.05), "to": r3(d + 0.1)}],
                  "screen": [{"type": "freeze", "from": r3(tfz), "to": r3(d)}, {"type": "flash", "color": RED, "strength": 0.3, "from": r3(tfz), "to": r3(tfz + 0.16)},
                             {"type": "punch", "amount": 0.04, "from": r3(tfz), "to": r3(tfz + 0.35)},
                             ttl(["STOP FORCING", "THIS PASS"], [1], 0.05, d, 210, 104),
                             pin("X5", "COVERED", tfz, d, "red", 40)]})
    add_ev("hook", 0.0, "whoosh", 0.45)
    add_ev("hook", tfz, "impact", 0.8)
    report["hook_speed"] = speeds(rm)
    report["hook_freeze_play_owner"] = round(HOOK_PT - PRE, 3)

    # 02 HOOK 2: same frozen frame, pull back to the whole floor: 1 INBOUND / 3 READS -----------------------------------
    d = dur["hook2"]
    shots.append({"id": "hook2", "name": "02 HOOK 2: This baseline play has three reads.", "at": r3(cuts["hook2"]), "play": "r2", "remap": [[0, HOOK_PT], [d, HOOK_PT]],
                  "camera": [key(0, CAM_HOOK2), key(min(1.1, d * 0.6), CAM_ALL, "inOut"), key(d, CAM_ALL)],
                  "ov3": [ring("O2", 0.0, d + 0.1, GOLD, 0.95)],
                  "screen": [{"type": "freeze", "from": 0.0, "to": r3(d)}, ttl(["1 INBOUND", "3 READS"], [1], 0.15, d, 210, 112)]})
    add_ev("hook2", 0.0, "whoosh", 0.4)

    # 03 READ 1: orientation -> X2 caught -> O2 cuts -> pass -> layup ----------------------------------------------------
    d = dur["read1"]
    ttwo = 1.9                                                      # 1.9 s orientation (inbounder, cutter), then the play runs (V02 review: 3.6 s freeze was too long)
    thit, tlay = L("r1b", 5, "read1"), Le("r1b", 9, "read1")
    tbk = Le("r1a", 8, "read1")                                     # end of "basket.": hold on the read (X2 caught, O2 open)
    tgo1 = thit - 0.75
    rm = [[0, OW(0.0)], [ttwo, OW(0.0)], [tbk, OW(1.75)], [tgo1, OW(1.75)], [thit, M1["catch"]], [tlay + 0.3, M1["make"]], [tlay + 0.75, M1["make"] + 0.4], [d, M1["make"] + 0.4]]
    rel, cat, mak = inv(rm, M1["pass"]), inv(rm, M1["catch"]), inv(rm, M1["make"])
    c0, c1 = gate("r1", "x2_caught", rm, 0.0, cat)
    o0, o1 = gate("r1", "o2_open", rm, 0.0, cat + 0.2)
    shots.append({"id": "read1", "name": "03 READ 1: First, watch the two... hit him for the layup.", "at": r3(cuts["read1"]), "play": "r1", "remap": rm,
                  "camera": [key(0, CAM_R1O), key(ttwo, CAM_R1O), key(ttwo + 0.9, CAM_R1, "inOut"), key(cat - 0.1, CAM_R1), key(cat + 0.5, CAM_FIN1, "inOut"), key(d, CAM_FIN1)],
                  "ov3": [ring("O3", 0.1, ttwo, WHITE, 0.9), ring("O2", 0.3, mak, GOLD, 1.0, True), ring("X2", c0, cat + 0.2, RED, 0.9),
                          route("O2", OW(0.0), M1["catch"], ttwo + 0.2, cat + 0.1, GOLD, 0.6, 0.12, consume=True),
                          {"type": "ballPath", "src": "O3", "dst": "O2", "color": GOLD, "draw": 0.2, "from": r3(rel), "to": r3(cat + 0.2)},
                          {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(mak), "to": r3(d)}],
                  "screen": [{"type": "freeze", "from": 0.0, "to": r3(ttwo)},
                             chip("READ 1", 0.05, ttwo + 1.2, "gold", 300, 56), chip("BASKET CUT", 0.3, cat, "gold", 380, 46),
                             pin("O3", "INBOUNDER", 0.15, ttwo, "white", 36), pin("O2", "CUTTER", 0.35, ttwo + 0.6, "gold", 40),
                             pin("X2", "LOSES HIM", c0, min(c1, cat), "red", 36), pin("O2", "OPEN", max(o0, rel - 0.1), min(o1, cat + 0.2), "gold", 44),
                             chip("LAYUP", mak, d, "gold", 300, 60), {"type": "freeze", "from": r3(tlay + 0.75), "to": r3(d)},
                             {"type": "freeze", "from": r3(tbk), "to": r3(tgo1)}]})
    add_ev("read1", tbk, "tick", 0.45)
    add_ev("read1", mak, "swish", 0.55)
    report["read1_speeds"] = speeds(rm)

    # 04 READ 2: rewind, orientation -> cut covered -> SCREEN 1 / SCREEN 2 (one camera, slow) -> O1 open -> three --------
    d = dur["read2"]
    rw = 0.4
    tcov = Le("r2a", 4, "read2")                                    # end of "covered,"
    tsc1, tsc2 = L("r2s", 0, "read2"), L("r2s", 2, "read2")         # "Screen" / "screen" (labels)
    tsc1e, tsc2e = Le("r2s", 1, "read2"), Le("r2s", 3, "read2")     # end of "one..." / "two...": the contacts land here
    tpass, topen, tthree = L("r2b", 3, "read2"), L("r2b", 8, "read2"), Le("r2b", 9, "read2")
    c1t, c2t = OW(3.12), OW(4.18)                                   # O4 then O5 meet X1 (marks x1_contact1/2 engine 3.72 / 4.78)
    tfr = tcov + 0.83                                               # freeze on the set: four and five, the screeners
    tres = tsc1e - 0.87
    assert tres > tfr + 0.6, (tfr, tres)
    rm = [[0, M1["make"] + 0.4], [rw, OW(1.0)], [rw + 0.9, OW(1.0)], [tcov, OW(2.1)], [tfr, OW(2.6)], [tres, OW(2.6)], [tsc1e, c1t], [tsc2e, c2t],
          [topen, M2["catch"]], [tthree + 0.25, M2["shot"] + 0.35], [d - 0.35, M2["make"]], [d, M2["make"] + 0.2]]
    rel2, cat2, sh2, mak2 = inv(rm, M2["pass"]), inv(rm, M2["catch"]), inv(rm, M2["shot"]), inv(rm, M2["make"])
    h0, h1 = gate("r2", "x5_help_cut", rm, rw, tsc1)
    q40, q41 = gate("r2", "o4_set", rm, rw, cat2)
    q50, q51 = gate("r2", "o5_set2", rm, rw, cat2)
    op0, op1 = gate("r2", "o1_open", rm, rw, sh2)
    shots.append({"id": "read2", "name": "04 READ 2: If that cut is covered... Screen one... screen two... open three.", "at": r3(cuts["read2"]), "play": "r2", "remap": rm,
                  "camera": [key(0, CAM_FIN1), key(rw, CAM_R2), key(tcov + 0.3, CAM_R2), key(tcov + 1.2, CAM_STAG, "inOut"), key(cat2 + 0.05, CAM_STAG),
                             key(cat2 + 0.55, CAM_WING, "inOut"), key(sh2 + 0.1, CAM_WING), key(sh2 + 0.85, CAM_SHOT, "inOut"), key(d, CAM_SHOT)],
                  "ov3": [ring("O2", rw, tcov + 0.2, GOLD, 0.85), ring("X5", h0, h1 + 0.4, RED, 0.95, True),
                          ring("O1", rw + 0.2, sh2 + 0.25, GOLD, 1.0),
                          ring("O4", tfr, min(q41, cat2), GOLD, 0.8), ring("O5", tfr, cat2, GOLD, 0.8),
                          STAG("O4", "X1", 1, OW(1.78), max(q40, tsc1 - 0.3), min(q41, cat2) + 0.1, -8),
                          STAG("O5", "X1", 2, OW(3.08), max(q50, tsc2 - 0.4), min(q51, cat2) + 0.1, -12),
                          route("O1", OW(1.55), M2["catch"], tres, cat2 + 0.1, GOLD, 0.6, 0.12, consume=True),
                          {"type": "ballPath", "src": "O3", "dst": "O1", "color": GOLD, "draw": 0.2, "from": r3(rel2), "to": r3(cat2 + 0.2)},
                          {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(mak2), "to": r3(d)}],
                  "screen": [{"type": "rewind", "from": 0.0, "to": rw}, {"type": "freeze", "from": r3(rw), "to": r3(rw + 0.9)},
                             {"type": "freeze", "from": r3(tfr), "to": r3(tres)}, pin("O4", "4", tfr + 0.1, tres, "gold", 40), pin("O5", "5", tfr + 0.25, tres, "gold", 40),
                             chip("READ 2", rw, tsc1 - 0.3, "gold", 300, 56), chip("STAGGERED THREE", rw + 0.1, tsc1 - 0.3, "gold", 380, 46),
                             pin("X5", "CUT COVERED", max(h0, rw + 0.05), min(h1 + 0.4, tsc1 - 0.2), "red", 36),
                             chip("SCREEN 1", tsc1 - 0.15, tsc2 - 0.1, "gold", 300, 60), chip("SCREEN 2", tsc2 - 0.1, cat2 - 0.1, "gold", 300, 60),
                             pin("O1", "OPEN", max(op0, cat2 - 0.45), min(op1, sh2 + 0.1), "gold", 44),
                             chip("OPEN THREE", sh2 + 0.1, d, "gold", 300, 60)]})
    add_ev("read2", 0.0, "rewind", 0.5)
    add_ev("read2", tsc1 - 0.1, "tick", 0.5)
    add_ev("read2", tsc2 - 0.1, "tick", 0.5)
    add_ev("read2", mak2, "swish", 0.55)
    report["read2_speeds"] = speeds(rm)
    report["read2_screens_speed"] = round((c2t - c1t) / (tsc2e - tsc1e), 2)
    report["read2_set_freeze"] = r3(tres - tfr)

    # 05 READ 3: rewind, X5 outlined -> SWITCH freeze (red arrow, gold opening) -> dive, pass, finish --------------------
    d = dur["read3"]
    tsw = Le("r3a", 10, "read3")                                    # end of "shooter..."
    tgo = L("r3b", 0, "read3") - 0.05
    trim, tfin = L("r3b", 4, "read3"), Le("r3b", 7, "read3")
    pfz = OW(3.92)
    rm = [[0, M2["make"] + 0.2], [rw, OW(1.95)], [rw + 0.9, OW(1.95)], [tsw, pfz], [tgo, pfz], [trim, M3["catch"]], [tfin + 0.3, M3["make"]],
          [tfin + 0.75, M3["make"] + 0.4], [d, M3["make"] + 0.4]]
    rel3, cat3, mak3 = inv(rm, M3["pass"]), inv(rm, M3["catch"]), inv(rm, M3["make"])
    w0, w1 = gate("r3", "x5_switch", rm, rw, cat3)
    v0, v1 = gate("r3", "o5_dive", rm, rw, cat3)
    n0, n1 = gate("r3", "o5_open", rm, rw, cat3 + 0.2)
    shots.append({"id": "read3", "name": "05 READ 3: Now watch the five's defender... five dives to the rim for the finish.", "at": r3(cuts["read3"]), "play": "r3", "remap": rm,
                  "camera": [key(0, CAM_SHOT), key(rw, CAM_R3), key(rw + 1.4, CAM_R3), key(tsw - 0.2, CAM_SW, "inOut"), key(cat3, CAM_SW), key(cat3 + 0.5, CAM_FIN3, "inOut"), key(d, CAM_FIN3)],
                  "ov3": [ring("X5", rw, cat3, RED, 1.0, True), ring("O5", rw + 0.4, mak3, GOLD, 1.0),
                          {"type": "arrow3d", "player": "X5", "t0": OW(3.15), "t1": OW(4.45), "color": RED, "width": 0.16, "draw": 0.45, "from": r3(tsw - 0.15), "to": r3(cat3)},
                          {"type": "openSpace", "at": [0.75, 3.0], "r": 1.1, "rx": 1.5, "angle": -0.35, "color": GOLD, "from": r3(tsw + 0.25), "to": r3(cat3 + 0.1)},
                          route("O5", OW(3.72), M3["catch"], tsw + 0.45, cat3 + 0.1, GOLD, 0.6, 0.13, consume=True),
                          {"type": "ballPath", "src": "O3", "dst": "O5", "color": GOLD, "draw": 0.2, "from": r3(rel3), "to": r3(cat3 + 0.2)},
                          {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.6, "from": r3(mak3), "to": r3(d)}],
                  "screen": [{"type": "rewind", "from": 0.0, "to": rw}, {"type": "freeze", "from": r3(rw), "to": r3(rw + 0.9)},
                             chip("READ 3", rw, tsw - 0.2, "gold", 300, 56), chip("SWITCH AND DIVE", rw + 0.1, tsw - 0.2, "gold", 380, 46),
                             pin("X5", "FIVE'S DEFENDER", rw + 0.3, min(w0, tsw - 0.3), "red", 34),
                             {"type": "freeze", "from": r3(tsw), "to": r3(tgo)},
                             {"type": "flash", "color": RED, "strength": 0.22, "from": r3(tsw), "to": r3(tsw + 0.16)},
                             chip("DEFENSIVE SWITCH", tsw, tgo + 0.3, "red", 300, 54),
                             pin("O5", "OPEN", max(n0, tgo), min(n1, cat3 + 0.15), "gold", 44),
                             chip("DIVE", tgo + 0.3, cat3, "gold", 300, 56),
                             chip("FINISH", mak3, d, "gold", 300, 60), {"type": "freeze", "from": r3(tfin + 0.75), "to": r3(d)}]})
    add_ev("read3", 0.0, "rewind", 0.5)
    add_ev("read3", tsw, "impact", 0.75)
    add_ev("read3", tgo, "whoosh", 0.55)
    add_ev("read3", mak3, "swish", 0.6)
    report["read3_speeds"] = speeds(rm)
    report["read3_freeze"] = r3(tgo - tsw)

    # 06 RECAP: three panels, then the diagram -------------------------------------------------------------------------
    panels = [("recap1", "r1", M1["catch"] + 0.05, CAM_R1, "BASKET CUT", [route("O2", OW(0.0), M1["catch"], 0.0, 1.0, GOLD, 0.01, 0.12)], "O2"),
              ("recap2", "r2", M2["shot"] + 0.1, orb([5.2, 5.4, 0.0], 12.0, 50, 0, 50), "STAGGERED THREE", [route("O1", OW(1.55), M2["catch"], 0.0, 1.0, GOLD, 0.01, 0.12)], "O1"),
              ("recap3", "r3", M3["catch"] - 0.05, CAM_SW, "SWITCH AND DIVE", [route("X5", OW(3.15), OW(4.45), 0.0, 1.0, RED, 0.01, 0.10, dashed=True),
                                                                              route("O5", OW(3.72), M3["catch"], 0.0, 1.0, GOLD, 0.01, 0.12)], "O5")]
    for n, (sid, pl, pt, cam, txt, routes, who) in enumerate(panels):
        d = dur[sid]
        for o in routes:
            o["to"] = r3(d + 0.1)
        shots.append({"id": sid, "name": f"06 RECAP {n + 1}: {txt}", "at": r3(cuts[sid]), "play": pl, "remap": [[0, pt], [d, pt]],
                      "camera": [key(0, cam), key(d, cam)], "ov3": routes + [ring(who, 0.0, d + 0.1, GOLD, 1.0)],
                      "screen": [{"type": "freeze", "from": 0.0, "to": r3(d)}, {"type": "flash", "color": WHITE, "strength": 0.18, "from": 0.0, "to": 0.12},
                                 chip(f"{n + 1}", 0.0, d, "gold", 250, 60), chip(txt, 0.0, d, "gold", 340, 56)]})
        add_ev(sid, 0.0, "tick", 0.5)
    d = dur["diagram"]
    tread = L("close2", 0, "diagram") + 0.9
    shots.append({"id": "diagram", "name": "07 DIAGRAM: Read what the defense gives you.", "at": r3(cuts["diagram"]), "play": "r1", "remap": [[0, OW(0.0)], [d, OW(0.0)]],
                  "camera": [key(0, CAM_DIAG), key(d, orb([-0.4, 6.0, 0.0], 23.0, 40, 0, 50))],
                  "ov3": [{**route("O2", OW(0.0), M1["catch"], 0.1, d + 0.1, GOLD, 0.5, 0.2), "fromPlay": "r1"},
                          {**route("O1", OW(1.55), M2["catch"], 0.35, d + 0.1, GOLD, 0.5, 0.2), "fromPlay": "r2"},
                          {**route("O5", OW(3.15), M3["catch"], 0.6, d + 0.1, GOLD, 0.5, 0.2), "fromPlay": "r3"}],
                  "screen": [{"type": "freeze", "from": 0.0, "to": r3(d)}, pin("O2", "1", 0.15, d, "gold", 44), pin("O1", "2", 0.4, d, "gold", 44),
                             pin("O5", "3", 0.65, d, "gold", 44), ttl(["ONE INBOUND", "THREE READS"], [1], 0.05, tread, 230, 100),
                             ttl(["READ THE", "DEFENSE."], [1], tread, d, 230, 112),
                             {"type": "logo", "big": False, "y": 1660, "width": 200, "from": r3(max(0.2, d - 2.2)), "to": r3(d)}]})
    add_ev("diagram", 0.0, "whoosh", 0.4)
    add_ev("diagram", tread, "impact", 0.45)

    kw = ["STOP", "pass!", "three", "reads.", "two.", "basket.", "layup.", "covered,", "staggered", "one...", "two...", "open", "three.",
          "five's", "switches", "dives", "finish.", "Don't", "force", "Read", "defense"]
    ep = {"id": "e2a-bi3r2", "title": "ONE BASELINE INBOUND. THREE READS. (V02)", "fps": 30, "voice": voice,
          "tail": r3(t_end - words[-1]["end"]), "autoSfx": False, "pinV2": True, "env": env, "athleteRenderer": "v33", "words": words,
          "subtitleGroups": SUB_GROUPS, "subtitleBlock": True, "subtitleCommas": True, "subtitleY": 1440,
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
    words = json.load(open(a.words))
    props, meta = build(words, a.voice, a.music, a.env)
    json.dump(props, open(a.out, "w"))
    if a.meta:
        json.dump(meta, open(a.meta, "w"), indent=1)
    print(json.dumps({k: v for k, v in meta.items() if k != "sfx"}))
