#!/usr/bin/env python3
"""E2A SPORTS - THE HIDDEN LAYUP (owner brief 2026-11-28 22:47Z): BLOB box, screen the screener.
Play: tactical/plays/hidden-layup.json (tactical/specs/_gen-hidden-layup.py, validated by tools/hidden_layup_validate.py).
Narration: one Nathaniel take (eleven_v4, 585 cr), edited only by inserting silences (_voice-hidden-layup.py).
Storyboard (brief sec. 28, adapted to the reference and the take; ~28 s):
 01 HOOK       low camera at the second screen: O4 curls over O5; freeze before the finish ("not even the real play")
 02 FORMATION  tactical overhead of the box: five attackers, then five defenders, O3 the inbounder
 03 SCREEN 1   O4 screens for O1, O1 curls to the corner, X1 trails, X4 shows: TWO DEFENDERS
 04 SCREENER   push in on O4 as he releases the first screen ("But watch the screener...")
 05 SCREEN 2   O5 steps across and sets SCREEN THE SCREENER
 06 THE CUT    O4 curls over the top of O5 (slow motion), X4 runs into the screen
 07 FINISH     O3's throw-in under the basket, catch, left-hand layup off the glass
 08 REPLAY     quick overhead replay SCREEN 1 / SCREEN 2 / LAYUP + takeaway, ends on the hook frame (loop)
Graphics are gated by the validator truth windows. Cameras keep the basket at the top.
  python3 tactical/episodes/_gen-hidden-layup.py --out props.json [--fit ep.json] [--music p]"""
import argparse, json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PLAY = json.load(open(os.path.join(T, "tactical", "plays", "hidden-layup.json")))
VAL = json.load(open(os.path.join(D, "hidden-layup", "validation", "hidden-layup-tactical-validation.json")))
CAN = json.load(open(os.path.join(T, "tactical", "hidden-layup", "e2a_hidden_layup.json")))
OFF = CAN["coordinates"]["engine_offset_s"]
PL = {"A": PLAY}
M = PLAY["marks"]
GOLD, NAVY, WHITE, RED, GREEN = "#C9A24D", "#0B1C3D", "#FFFFFF", "#E5483A", "#3BC46B"
TRUTH = {k: [[a + OFF, b + OFF] for a, b in v] for k, v in VAL["truth_windows_owner_s"].items()}
E = lambda p: [round(-p[0], 3), p[1]]
CATCH = E(CAN["designed_spots"]["O4_catch"])
HOOK_PT = M["brush2"] + 0.06

LINES = [("hook", "The first screen? That's not even the real play."), ("name", "This is a screen-the-screener inbound."),
         ("first", "Four sets the first screen, and the corner cut pulls two defenders."), ("watch", "But watch the screener..."),
         ("five", "Five steps across..."), ("cutter", "and now FOUR is the cutter!"),
         ("into", "His defender runs straight into the second screen..."), ("rim", "and the inbounder finds him at the rim!"),
         ("thats", "That's screen-the-screener."), ("sets", "The first screen sets up the second.")]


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

# camera system (engine coordinates: the right side of the overhead diagram is NEGATIVE engine x)
CAM_HOOK0 = orb(fol(["O4", "O5", "X4"], 1.0, 0.1), 7.2, 60, -24, 48)
CAM_HOOK1 = orb(fol(["O4", "O5", "X4"], 1.0), 6.4, 63, -32, 46)
CAM_TOP = orb([-1.0, 3.9, 0.0], 15.6, 18, 0, 70)                      # tactical overhead of the box (thrower included)
CAM_S1 = orb([-2.6, 4.4, 0.4], 11.0, 56, -10, 56)                     # first screen, O4 / O1 / X1 / X4
CAM_S1B = orb([-4.4, 3.9, 0.4], 11.6, 56, -22, 58)                    # follows O1 to the corner
CAM_O4 = orb(fol(["O4"], 1.0), 6.2, 66, -14, 48)                      # push in on the screener
CAM_S2 = orb(fol(["O5", "O4", "X4"], 1.0), 8.4, 64, -12, 52)          # O5 steps across
CAM_CUT = orb(fol(["O4", "O5", "X4"], 1.0, 0.12), 6.6, 64, -22, 50)   # cutter follow
CAM_CUT2 = orb(fol(["O4", "X4"], 1.0, 0.2), 7.0, 62, -34, 52)
CAM_PASS = orb([-0.4, 1.9, 0.8], 10.0, 60, -36, 56)                   # thrower, lane under the basket, catch
CAM_FIN = orb([0.7, 2.1, 1.4], 6.4, 76, -50, 46)                      # finish off the glass
CAM_REP = orb([-2.0, 4.1, 0.0], 17.2, 12, 0, 70)                      # overhead replay
CAM_LOOP = orb(fol(["O4", "O5"], 1.0), 6.0, 40, -10, 56)              # pushes into the hook frame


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
stamp = lambda text, fr, to, y=110: {"type": "stamp", "text": text, "tone": "gold", "y": y, "instant": True, "from": r3(fr), "to": r3(to)}
dof = lambda p, fr, to, amount=3.0, band=470: {"type": "dof", "player": p, "amount": amount, "band": band, "from": r3(fr), "to": r3(to)}
STAG = lambda who, vs, n, plant, fr, to, label="", yaw=-20, off=(0.9, 0.9), size=0.4: {
    "type": "screenTag", "player": who, "vs": vs, "n": n, "label": label, "plantAt": plant, "yaw": yaw, "labelOffset": list(off), "size": size,
    "from": r3(fr), "to": r3(to)}
ROUTE = lambda p, t0, t1, fr, to, draw=0.55: {"type": "route", "player": p, "t0": t0, "t1": t1, "color": GOLD, "draw": draw, "width": 0.16,
                                             "consume": True, "from": r3(fr), "to": r3(to)}
O1_STOP = PLAY["tracks"]["O1"][-2][0]       # engine time O1 arrives in the corner


def build(words, voice, music, env):
    W = line_words(words)
    s0 = lambda k: W[k][0]["start"]
    e0 = lambda k: W[k][-1]["end"]
    wd = lambda k, i: W[k][i]["start"]
    t_end = r3(e0("sets") + 1.15)
    cuts = {"hook": 0.0, "form": s0("name") - 0.1, "s1": s0("first") - 0.12, "o4": s0("watch") - 0.12, "s2": s0("five") - 0.1,
            "cut": s0("cutter") - 0.08, "fin": s0("rim") - 0.12, "rep": s0("thats") - 1.1}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    Lw = lambda k, i, sh: wd(k, i) - cuts[sh]
    Ew = lambda k, i, sh: W[k][i]["end"] - cuts[sh]
    shots = []

    # 01 HOOK: the curl over the second screen, freeze before the finish ---------------------------------------------------------
    d = dur["hook"]
    treal = Lw("hook", 7, "hook")                                         # "real"
    rm = [[0, M["o4_plant"] + 0.12], [treal, HOOK_PT], [d, HOOK_PT]]
    tfz = treal
    shots.append({"id": "hook", "name": "01 HOOK: The first screen? That's not even the real play. (curl over the second screen, freeze)", "at": 0.0,
                  "play": "A", "remap": rm, "camera": [key(0, CAM_HOOK0), key(d, CAM_HOOK1, "inOut")],
                  "ov3": [{"type": "spot", "player": "O4", "r": 0.75, "from": r3(tfz), "to": r3(d + 0.1)}, trail("O4", 0.0, tfz)],
                  "screen": [dof("O4", 0.0, d + 0.1, 3.0, 520), {"type": "freeze", "from": r3(tfz), "to": r3(d)},
                             {"type": "punch", "amount": 0.03, "from": r3(tfz), "to": r3(tfz + 0.28)}, stamp("E2A SPORTS", 0.0, d),
                             {**ttl(["THE FIRST", "SCREEN?"], [1], Lw("hook", 0, "hook") - 0.05, Lw("hook", 3, "hook") - 0.05, 250, 112), "noOut": False},
                             {**ttl(["NOT THE", "REAL PLAY"], [1], Lw("hook", 3, "hook"), d, 250, 108), "noOut": False}]})

    # 02 FORMATION: the box, attackers then defenders, the inbounder ---------------------------------------------------------------
    d = dur["form"]
    rm = [[0, 0.0], [d, M["k0"] - 0.02]]                                   # pre-roll: players alive, the ball handed to O3
    tsts = Lw("name", 3, "form")                                           # "screen-the-screener"
    att = [mk(p, 0.35 + 0.18 * i, d + 0.3) for i, p in enumerate(["O1", "O2", "O3", "O4", "O5"])]
    dfn = [mk(p, 1.45 + 0.12 * i, d + 0.3) for i, p in enumerate(["X1", "X2", "X3", "X4", "X5"])]
    shots.append({"id": "form", "name": "02 FORMATION: This is a screen-the-screener inbound. (box set, the inbounder)", "at": cuts["form"], "play": "A",
                  "remap": rm, "camera": [key(0, CAM_HOOK1), key(0.55, CAM_TOP, "inOut"), key(d, CAM_TOP)],
                  "ov3": att + dfn,
                  "screen": [{"type": "rewind", "from": 0.0, "to": 0.3}, {**ttl(["SCREEN THE", "SCREENER"], [1], tsts - 0.05, d - 0.05, 250, 104), "noOut": False},
                             pin("O3", "INBOUNDER", 0.9, d, "gold", 40), {"type": "legend", "from": 1.4, "to": d - 0.1, "y": 150},
                             chip("BASELINE OUT OF BOUNDS: BOX", 2.4, d, "gold", 1250, 44)]})

    # 03 SCREEN 1: O4 screens for O1, the corner cut pulls two defenders -------------------------------------------------------------
    d = dur["s1"]
    tfour, tscr = Lw("first", 0, "s1"), Lw("first", 4, "s1")               # "Four", "screen,"
    tcor, ttwo = Lw("first", 7, "s1"), Lw("first", 10, "s1")              # "corner", "two"
    rm = [[0, M["k0"]], [tfour, M["k0"] + 0.25], [tscr, M["screen1_set"] + 0.05], [tcor, M["o1_plant"] + 0.25], [ttwo, M["o1_brush"] + 0.25],
          [d, min(O1_STOP, M["o1_brush"] + 1.0)]]
    x4a = inv(rm, M["x4_show"] + 0.3)
    shots.append({"id": "s1", "name": "03 SCREEN 1: Four sets the first screen, and the corner cut pulls two defenders.", "at": cuts["s1"], "play": "A",
                  "remap": rm, "camera": [key(0, CAM_TOP), key(tfour + 0.3, CAM_S1, "inOut"), key(ttwo - 0.4, CAM_S1, "inOut"), key(d, CAM_S1B, "inOut")],
                  "ov3": [mk("O4", 0.0, d + 0.2), STAG("O4", "X1", 1, M["screen1_set"], tscr - 0.25, d + 0.2, "", -10),
                          mk("O1", tscr, d + 0.2), ROUTE("O1", M["o1_plant"], O1_STOP, tcor - 0.35, d + 0.2),
                          mk("X1", ttwo - 0.35, d + 0.2), mk("X4", ttwo - 0.35, d + 0.2)],
                  "screen": [pin("O4", "SCREEN 1", tscr - 0.2, tcor - 0.1, "gold", 42),
                             pin("X1", "1", max(ttwo - 0.3, x4a - 0.2), d, "red", 40), pin("X4", "2", max(ttwo - 0.3, x4a - 0.2), d, "red", 40),
                             chip("TWO DEFENDERS", ttwo, d, "red", 330, 54)]})

    # 04 THE SCREENER: push in on O4 as he releases ------------------------------------------------------------------------------------
    d = dur["o4"]
    rw = 0.25
    tsc = Lw("watch", 3, "o4")                                             # "screener..."
    rm = [[0, min(O1_STOP, M["o1_brush"] + 1.0)], [rw, M["screen1_release"] - 0.35], [tsc, M["screen1_release"] + 0.15], [d, M["o4_plant"] - 0.12]]
    shots.append({"id": "o4", "name": "04 THE SCREENER: But watch the screener...", "at": cuts["o4"], "play": "A", "remap": rm,
                  "camera": [key(0, CAM_S1B), key(rw + 0.2, CAM_O4, "inOut"), key(d, CAM_O4)],
                  "ov3": [mk("O4", 0.0, d + 0.2), {"type": "spot", "player": "O4", "r": 0.8, "from": r3(rw), "to": r3(d + 0.2)}],
                  "screen": [{"type": "rewind", "from": 0.0, "to": rw}, dof("O4", rw, d + 0.1, 3.4, 480), pin("O4", "THE SCREENER", tsc - 0.3, d, "gold", 44)]})

    # 05 SCREEN 2: O5 steps across ----------------------------------------------------------------------------------------------------
    d = dur["s2"]
    rw = 0.2
    rm = [[0, M["o4_plant"] - 0.12], [rw, M["screen2_set"] - 0.7], [d, M["screen2_set"] + 0.05]]
    s0_, s1_ = gate("screen2_set", rm, inv(rm, M["screen2_set"]) - 0.02, d)
    shots.append({"id": "s2", "name": "05 SCREEN 2: Five steps across...", "at": cuts["s2"], "play": "A", "remap": rm,
                  "camera": [key(0, CAM_O4), key(rw + 0.15, CAM_S2, "inOut"), key(d, CAM_S2)],
                  "ov3": [mk("O5", rw, d + 0.2), trail("O5", rw, s0_, 0.7), STAG("O5", "X4", 2, M["screen2_set"], s0_ - 0.1, d + 0.2, "", -12),
                          mk("O4", rw, d + 0.2), mk("X4", rw + 0.3, d + 0.2)],
                  "screen": [{"type": "rewind", "from": 0.0, "to": rw}, pin("O5", "SCREEN 2", rw + 0.15, d, "gold", 42)]})

    # 06 THE CUT: O4 curls over the top of O5, X4 runs into the screen (slow motion) ------------------------------------------------------
    d = dur["cut"]
    tnow, tcutter = Lw("cutter", 1, "cut"), Lw("cutter", 5, "cut")         # "now", "cutter!"
    tdef, tinto, tscr2 = Lw("into", 1, "cut"), Lw("into", 4, "cut"), Ew("into", 7, "cut")
    rm = [[0, M["screen2_set"] + 0.05], [tnow, M["o4_plant"] + 0.25], [tcutter, M["brush2"] - 0.05], [tinto, M["x4_contact"] + 0.02],
          [tscr2, M["x4_contact"] + 0.3], [d, M["x4_contact"] + 0.42]]
    x0, x1 = gate("x4_delayed", rm, tinto - 0.1, d)
    shots.append({"id": "cut", "name": "06 THE CUT: and now FOUR is the cutter! His defender runs straight into the second screen...", "at": cuts["cut"],
                  "play": "A", "remap": rm, "camera": [key(0, CAM_S2), key(0.4, CAM_CUT, "inOut"), key(tinto - 0.2, CAM_CUT, "inOut"), key(d, CAM_CUT2, "inOut")],
                  "ov3": [mk("O4", 0.0, d + 0.2), mk("O5", 0.0, d + 0.2), STAG("O5", "X4", 2, M["screen2_set"], 0.0, d + 0.2, "", -12),
                          trail("O4", tnow - 0.1, d + 0.2, 0.9), ROUTE("O4", M["o4_plant"], M["catch"], tnow - 0.1, d + 0.2, 0.5),
                          mk("X4", tdef - 0.2, d + 0.2),
                          {"type": "ghostTrail", "player": "X4", "len": 0.5, "n": 5, "color": RED, "from": r3(tdef), "to": r3(d + 0.2)},
                          {"type": "separation", "a": "X4", "b": "O4", "color": RED, "from": x0, "to": x1}],
                  "screen": [dof("O4", 0.0, tdef, 2.6, 520), stamp("SLOW MOTION", 0.1, d),
                             {**ttl(["CUTTER"], [0], Lw("cutter", 2, "cut") - 0.05, tdef - 0.1, 250, 124), "noOut": False},
                             {"type": "punch", "amount": 0.025, "from": r3(Lw("cutter", 2, "cut")), "to": r3(Lw("cutter", 2, "cut") + 0.28)},
                             pin("X4", "STUCK", max(x0, tinto), d, "red", 44),
                             chip("SCREEN THE SCREENER", tinto + 0.1, d, "gold", 330, 50)]})

    # 07 FINISH: the throw-in under the basket, catch, layup -----------------------------------------------------------------------------
    d = dur["fin"]
    tinb, trim = Lw("rim", 2, "fin"), Lw("rim", 7, "fin")                  # "inbounder", "rim!"
    rm = [[0, M["rel"] - 0.25], [tinb + 0.1, M["rel"]], [trim, M["catch"] + 0.05], [trim + 0.75, M["make"]], [d, min(PLAY["duration"], M["make"] + 0.55)]]
    t_catch, t_make = inv(rm, M["catch"]), inv(rm, M["make"])
    o0, o1 = gate("o4_open", rm, t_catch - 0.25, t_catch + 0.3)
    shots.append({"id": "fin", "name": "07 FINISH: and the inbounder finds him at the rim!", "at": cuts["fin"], "play": "A", "remap": rm,
                  "camera": [key(0, CAM_PASS), key(t_catch - 0.1, CAM_PASS, "inOut"), key(t_catch + 0.5, CAM_FIN, "inOut"), key(d, CAM_FIN)],
                  "ov3": [{"type": "ballPath", "src": "O3", "dst": "O4", "color": GOLD, "draw": 0.25, "from": 0.0, "to": r3(t_catch + 0.25)},
                          mk("O4", 0.0, t_make), mk("O3", 0.0, t_catch),
                          {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(t_make), "to": r3(d)}],
                  "screen": [pin("O3", "INBOUNDER", 0.0, tinb + 0.4, "gold", 40), pin("O4", "OPEN", o0, o1, "gold", 42),
                             dof("O4", t_catch - 0.2, t_make, 2.4, 560), chip("LAYUP.", t_make + 0.05, d, "gold", 330, 80),
                             {"type": "micro", "text": "VS. THIS COVERAGE: X4 HELPS ON THE FIRST CUT, NO SWITCH", "y": 430, "from": r3(t_make + 0.1), "to": r3(d)}]})

    # 08 REPLAY: quick overhead replay + takeaway, loops to the hook frame ------------------------------------------------------------------
    d = dur["rep"]
    rw = 0.25
    tth = Lw("thats", 0, "rep")
    tsets = Lw("sets", 0, "rep")
    tlast = Ew("sets", 6, "rep")
    rm = [[0, min(PLAY["duration"], M["make"] + 0.55)], [rw, M["k0"] + 0.4], [tth - 0.1, M["x4_contact"]], [tsets + 0.2, M["make"]],
          [tlast, M["make"] + 0.2], [tlast + 0.35, HOOK_PT], [d, HOOK_PT]]
    tS1, tS2, tL = inv(rm, M["screen1_set"]), inv(rm, M["screen2_set"]), inv(rm, M["lay"])
    shots.append({"id": "rep", "name": "08 REPLAY: That's screen-the-screener. The first screen sets up the second.", "at": cuts["rep"], "play": "A", "remap": rm,
                  "camera": [key(0, CAM_FIN), key(rw + 0.15, CAM_REP, "inOut"), key(tlast, CAM_REP, "inOut"), key(tlast + 0.4, CAM_LOOP, "inOut"), key(d, CAM_LOOP)],
                  "ov3": [STAG("O4", "X1", 1, M["screen1_set"], tS1 - 0.05, tlast, "", 0, (1.2, 0.6), 0.5),
                          STAG("O5", "X4", 2, M["screen2_set"], tS2 - 0.05, tlast, "", 0, (1.2, 0.6), 0.5),
                          {"type": "arrow3d", "player": "O1", "t0": M["o1_plant"], "t1": O1_STOP, "color": WHITE, "width": 0.12, "draw": 0.5,
                           "from": r3(tS1), "to": r3(tlast)},
                          {"type": "arrow3d", "player": "O4", "t0": M["o4_plant"], "t1": M["lay"], "color": GOLD, "width": 0.17, "draw": 0.5,
                           "from": r3(tS2 + 0.1), "to": r3(tlast)},
                          {"type": "passLane", "src": "O3", "dst": CATCH, "color": GREEN, "w": 1.6, "from": r3(inv(rm, M["rel"]) - 0.1), "to": r3(tlast)},
                          {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(tL + 0.3), "to": r3(tlast)},
                          {"type": "spot", "player": "O4", "r": 0.75, "from": r3(tlast + 0.35), "to": r3(d)}],
                  "screen": [{"type": "rewind", "from": 0.0, "to": rw}, stamp("REPLAY", rw, tlast),
                             ttl(["SCREEN 1"], [0], tS1 - 0.04, tS2 - 0.06, 250, 112), ttl(["SCREEN 2"], [0], tS2 - 0.04, tL - 0.06, 250, 112),
                             ttl(["LAYUP"], [0], tL - 0.04, tlast, 250, 112),
                             {"type": "rewind", "from": r3(tlast), "to": r3(tlast + 0.35)},
                             {"type": "freeze", "from": r3(tlast + 0.35), "to": r3(d)},
                             {**ttl(["THE HIDDEN", "LAYUP"], [1], tlast + 0.3, d, 250, 116), "noOut": False},
                             stamp("E2A SPORTS", tlast + 0.4, d)]})

    kw = ["first", "screen?", "real", "screen-the-screener", "Four", "corner", "two", "screener...", "Five", "across...", "FOUR", "cutter!",
          "straight", "second", "inbounder", "rim!", "screen-the-screener.", "sets", "second."]
    ep = {"id": "e2a-hidden-layup-blob-v2", "title": "THE HIDDEN LAYUP", "fps": 30, "voice": voice, "tail": r3(t_end - words[-1]["end"]),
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
    ap.add_argument("--env", default="arena")
    a = ap.parse_args()
    words = json.load(open(os.path.join(D, "hidden-layup", "hidden-layup.words.json")))
    props, meta = build(words, a.voice or "hidden-layup/voice.mix.wav", a.music, a.env)
    json.dump(props, open(a.out, "w"))
    if a.fit:
        ep = dict(props["episode"]); ep["plays"] = {k: v["id"] for k, v in PL.items()}
        json.dump(ep, open(a.fit, "w")); json.dump(words, open(a.fit.replace(".json", ".words.json"), "w"))
    print(json.dumps(meta))
