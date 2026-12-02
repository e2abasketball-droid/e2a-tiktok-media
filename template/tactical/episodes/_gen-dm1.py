#!/usr/bin/env python3
"""E2A DEFENSIVE MASTERCLASS - PART 1: 5 SMALL FIXES THAT WILL MAKE YOU A NIGHTMARE TO PLAY AGAINST (owner brief 2026-12-01 22:12Z).

ONE master composition (DefensiveMasterclassPart1 = Tactical3DV2 with these props) orchestrating seven reusable scenes on one
30 fps global timeline, one global narration take, one global music bed:
  HOOK      beaten defender (low tracking, misplaced foot, freeze on the loss of balance) -> 5 teasers (one per fix, 0.22 s)
            -> 5 SMALL FIXES / BECOME A DEFENSIVE NIGHTMARE
  TIP01     FIX 01 - DISTANCE            too close (0.5x on the beat) / too far (free jumper) / reaction space
  TIP02     FIX 02 - FOOTWORK            reaching (red arm) / feet first (E2A Footwork Analyzer, slow at the repositioning)
  TIP03     FIX 03 - ACTIVE HANDS        hands hang (open lane) / lane pressured + vertical contest (minimal slow motion)
  TIP04     FIX 04 - CONTROL THE ANGLE   square stance (red danger lane) / stance change 0.5x (Hip Direction Guide) -> help
  TIP05     FIX 05 - CONTROL YOUR STEPS  long lunge / sprint, brake with short steps (premium 0.4x), push-off (music returns)
  CLOSING   final 1v1 combining the five, freeze just before the steal: CAN YOU STEAL IT? / FOLLOW E2A / PART 2 + logo
Plays: tactical/plays/dm1-*.json (tactical/specs/_gen-dm1.py, numeric QC in episodes/dm1/plays-qc.json).
Voice: ONE Nathaniel take (episodes/dm1/_voice-dm1.py -> public/dm1/voice.wav + episodes/dm1/words.json).
  python3 tactical/episodes/_gen-dm1.py --out props.json [--voice dm1/mix.wav] [--music dm1/music.wav]
Writes episodes/dm1/scene-manifest.json and episodes/dm1/episode-config.json and validates every scene boundary."""
import argparse, importlib.util, json, math, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
DM = os.path.join(D, "dm1")
FPS = 30
_s = importlib.util.spec_from_file_location("dm1lib", os.path.join(T, "tactical", "specs", "_dm1_lib.py"))
LIB = importlib.util.module_from_spec(_s)
_s.loader.exec_module(LIB)
NAMES = ["hook", "t1-close", "t1-far", "contain", "t2-reach", "t3-passive", "t3-active", "t4-square", "t4-angle", "t5-lunge", "t5-chop", "close"]
V2 = "--v2" in sys.argv
PLAYS = {n: json.load(open(os.path.join(T, "tactical", "plays", f"dm1-{n}.json"))) for n in NAMES}
TH4 = PLAYS["t4-angle"]["stage"]["rotation"]
r3 = lambda x: round(x, 3)
norm = lambda s: "".join(c for c in s.lower() if c.isalnum())

LINES = [("hook", "Five small fixes that will make you a nightmare to play against."),
         ("t1", "Number one: control your distance."),
         ("t1w", "Too close, and one sharp step beats you. Too far, and you're giving up a jumper."),
         ("t1r", "Find the space where you can contest and still react."),
         ("t2", "Two: feet before hands."),
         ("t2w", "If you're reaching to stop the drive, you're probably already late."),
         ("t2r", "Move your feet, beat the angle, and stay balanced."),
         ("t3", "Three: active hands. Don't let them hang."),
         ("t3r", "Pressure passing lanes, contest the shot, and stay balanced. Active doesn't mean reckless."),
         ("t4", "Four: control the direction."),
         ("t4w", "Your stance tells the attacker where to go. Take away the dangerous lane and guide them toward your help."),
         ("t4r", "Don't just react. Influence the drive."),
         ("t5", "Five: control your steps."),
         ("t5w", "Long lunges make you easy to beat."),
         ("t5r", "Sprint when you need to recover, brake with short steps, and stay ready to explode again."),
         ("c1", "Now you know how to stay in front."),
         ("c2", "But can you actually take the ball?"),
         ("c3", "Follow E2A for Part Two.")]

SCENES = [("HOOK", "Hook"), ("TIP01", "Tip01Distance"), ("TIP02", "Tip02Footwork"), ("TIP03", "Tip03ActiveHands"),
          ("TIP04", "Tip04ControlTheAngle"), ("TIP05", "Tip05ControlYourSteps"), ("CLOSING", "Closing")]


def sub_groups(lines, mx=5):
    """subtitle sense units: split on punctuation, never more than mx words (= 2 lines at the house size)"""
    out = []
    for _, t in lines:
        chunk = []
        for w in t.split():
            chunk.append(w)
            if w[-1] in ".?!:," or len(chunk) >= mx:
                out.append(chunk)
                chunk = []
        if chunk:
            out.append(chunk)
    # merge one-word tails into the previous unit when it stays within mx
    merged = []
    for c in out:
        if merged and len(c) == 1 and len(merged[-1]) + 1 <= mx and merged[-1][-1][-1] not in ".?!:":
            merged[-1] = merged[-1] + c
        else:
            merged.append(c)
    return [len(c) for c in merged]


def yaw_from(dx, dy):
    return round(math.degrees(math.atan2(-dx, dy)), 2)


def yaw4(dx, dy):
    """a direction given in the local (top-of-the-key) frame of the FIX 4 plays, rotated onto the left wing"""
    c, s = math.cos(TH4), math.sin(TH4)
    return yaw_from(c * dx - s * dy, s * dx + c * dy)


def p4(x, y):
    return [r3(v) for v in LIB.rot_xy(x, y, TH4)]


def fol(ids, z, window=0.45, lead=0.0, offset=None):
    t = {"follow": ids if isinstance(ids, list) else [ids], "z": z, "window": window}
    if lead:
        t["lead"] = lead
    if offset:
        t["offset"] = offset
    return t


orb = lambda tg, dist, pitch, yaw, fov=40: {"type": "orbit", "target": tg if isinstance(tg, dict) else [r3(v) for v in tg], "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
key = lambda at, rig, ease=None: {"at": r3(at), "rig": rig, **({"ease": ease} if ease else {})}
# ---- camera vocabulary (brief: 75-85 % close / medium-close) --------------------------------------------------------
# category -> (target z, dist, pitch from vertical, fov)
CAT = {"macro": (0.28, 2.7, 86, 38),      # footwork macro: shoes, ankles, knees
       "hip": (0.8, 3.0, 82, 38),         # hip tracking: pelvis, knees, feet
       "hand": (1.25, 3.0, 84, 38),       # shoulder / hand
       "low": (0.72, 4.3, 83, 40),        # low 1v1 tracking: both players head to toe
       "ctx": (0.9, 7.6, 70, 40),         # contextual 3/4
       "slow": (0.6, 3.4, 84, 38)}        # slow-motion analysis
CLOSE = {"macro", "hip", "hand", "low", "slow"}


def cam(cat, ids, yaw, dz=0.0, dd=0.0, window=0.45, lead=0.0, fov=None, pitch=None, offset=None):
    z, d, p, f = CAT[cat]
    return orb(fol(ids, z + dz, window, lead, offset), round(d + dd, 2), pitch or p, yaw, fov or f)


FRONT = yaw_from(-1.0, 0.45)      # side 3/4 from the defender's left: both players readable, the attacker never hides the defender
FRONT_R = yaw_from(1.0, 0.45)
SIDE_L = yaw_from(-1.0, 0.12)     # side profile from the defender's left
SIDE_R = yaw_from(1.0, 0.12)
BEHIND = yaw_from(0.35, -1.0)     # from behind the defender (the attacker's face)


def ov(t, fr, to, fin=0.15, **k):
    return {"type": t, "from": r3(fr), "to": r3(to), "fin": fin, **k}


def build(words, voice, music):
    W, i = {}, 0
    for k, text in LINES:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w["text"]) for w in seg] == [norm(x) for x in text.split()], (k, [w["text"] for w in seg])
        W[k] = seg
        i += n
    assert i == len(words)
    s0 = lambda k: W[k][0]["start"]
    e0 = lambda k: W[k][-1]["end"]

    def ws(k, t, nth=0):
        hits = [w for w in W[k] if norm(w["text"]) == norm(t)]
        return hits[nth]["start"]

    t_end = r3(math.ceil((e0("c3") + 1.5) * FPS) / FPS)
    shots, events, anchors, hide = [], [], [], []

    def add(sid, scene, name, play, at, remap, camera, ov3=(), screen=(), tr="cut"):
        shots.append({"id": sid, "scene": scene, "name": name, "at": r3(at), "play": play, "remap": [[r3(a), r3(b)] for a, b in remap],
                      "camera": camera, "ov3": list(ov3), "screen": list(screen), "transition": tr})

    chip = lambda text, tone, fr, to, y=300, size=58: {"type": "chip", "text": text, "tone": tone, "align": "center", "size": size, "y": y, "from": r3(fr), "to": r3(to)}
    tag = lambda wrong, fr, to: chip("THE MISTAKE" if wrong else "THE FIX", "red" if wrong else "gold", fr, to, 236, 46)
    title = lambda ln, gold, fr, to, y=300, size=96, sub=None: {"type": "title", "lines": ln, "gold": gold, "reveal": "mask", "from": r3(fr), "to": r3(to), "y": y, "size": size, **({"sub": sub} if sub else {})}
    section = lambda n, text, fr, to: {"type": "section", "n": n, "text": text, "y": 200, "from": r3(fr), "to": r3(to)}
    tint = lambda fr, to, s=0.22: {"type": "tint", "color": "rgba(229,72,58,0.85)", "strength": s, "from": r3(fr), "to": r3(to)}

    # ================================================================ HOOK =================================================
    c = {}
    c["hook"] = 0.0
    c["teaser"] = 1.5
    c["hero"] = c["teaser"] + 5 * 0.22
    c["t1"] = r3(s0("t1") - 0.2)
    # the beaten defender: low tracking on the feet, real time into the crossover, 0.5x on the beat, freeze off balance
    PH = PLAYS["hook"]["marks"]
    rm = [[0, 0.3], [0.62, 0.92], [1.12, PH["offBalance"] - 0.02], [1.5, PH["offBalance"] - 0.02]]
    add("hook-beat", "HOOK", "beaten defender: low tracking, the misplaced (left) foot lights red, freeze on the loss of balance",
        "hook", c["hook"], rm,
        [key(0, cam("low", ["X1", "O1"], FRONT, dz=-0.18, dd=-0.4)), key(1.5, cam("hip", ["X1", "O1"], yaw_from(-1.0, 0.6), dz=-0.25, dd=0.3), "inOut")],
        [ov("dmFootwork", 0.0, 1.7, player="X1", plants=True, base=True, com=True, dir=False, tone="red")],
        [title(["5 SMALL FIXES"], [], 0.12, 1.5, 300, 104), {"type": "punch", "amount": 0.05, "from": 1.12, "to": 1.32},
         {"type": "flash", "color": "#FFFFFF", "strength": 0.25, "from": 1.12, "to": 1.24}])
    events.append({"t": r3(1.12), "scene": "HOOK", "event": "freeze on the defender's loss of balance (play t=%.2f)" % PH["offBalance"]})
    # five teasers (0.22 s each), one per fix, fast cuts on the music
    TZ = [("contain", "distance", [[0, 1.3], [0.22, 1.42]], cam("low", ["X1", "O1"], FRONT, dd=-0.2), [ov("dmDistance", 0, 0.4, fin=0, a="X1", b="O1", tone="gold")]),
          ("contain", "footwork before reaching", [[0, 1.2], [0.22, 1.3]], cam("macro", "X1", SIDE_L), [ov("dmFootwork", 0, 0.4, fin=0, player="X1", plants=True, base=True)]),
          ("t3-active", "active hands", [[0, 0.62], [0.22, 0.72]], cam("hand", "X1", yaw_from(-0.9, 0.6), dz=0.1), [ov("dmLane", 0, 0.4, fin=0, receiver="O2", blocker="X1", hand=0)]),
          ("t4-angle", "angle", [[0, 1.0], [0.22, 1.1]], cam("hip", "X1", yaw4(1.0, 0.4)), [ov("dmHip", 0, 0.4, fin=0, player="X1", route=p4(-1.9, 6.1), danger=p4(1.7, 5.7))]),
          ("t5-chop", "controlled deceleration", [[0, 1.08], [0.22, 1.16]], cam("macro", "X1", SIDE_L, dz=0.04), [ov("dmFootwork", 0, 0.4, fin=0, player="X1", plants=True, base=True)])]
    for j, (pl, what, rmz, cm, o3) in enumerate(TZ):
        add(f"hook-teaser{j + 1}", "HOOK", f"teaser {j + 1}/5: {what}", pl, c["teaser"] + 0.22 * j, rmz, [key(0, cm)], o3,
            [{"type": "flash", "color": "#C9A24D", "strength": 0.18, "from": 0.0, "to": 0.08}])
    # hero: the defender cutting the drive off, slow, low from the front: BECOME A DEFENSIVE NIGHTMARE
    t_ng = ws("hook", "nightmare") - c["hero"]
    d = c["t1"] - c["hero"]
    rm = [[0, 1.0], [d, 1.0 + d * 0.32]]
    add("hook-hero", "HOOK", "hero: the defender beats the angle in slow motion; title BECOME A DEFENSIVE NIGHTMARE", "contain", c["hero"], rm,
        [key(0, cam("low", ["X1", "O1"], yaw_from(-1.0, 0.6), dz=-0.15, dd=-0.3)), key(d, cam("low", ["X1", "O1"], yaw_from(-1.0, 0.3), dz=-0.1, dd=-0.6), "inOut")],
        [], [title(["BECOME A DEFENSIVE", "NIGHTMARE"], [1], max(0.0, t_ng - 0.12), d, 300, 92)])
    anchors.append({"word": "nightmare", "t": r3(ws("hook", "nightmare")), "scene": "HOOK", "use": "NIGHTMARE title"})

    # ================================================================ TIP 01 DISTANCE ======================================
    c["t1w1"] = r3(s0("t1w") - 0.18)
    c["t1w2"] = r3(ws("t1w", "Too", 1) - 0.2)
    c["t1r"] = r3(s0("t1r") - 0.25)
    c["t2"] = r3(s0("t2") - 0.25)
    d = c["t1w1"] - c["t1"]
    add("t1-intro", "TIP01", "FIX 01 header: on-ball stance at a neutral gap, distance analyzer", "contain", c["t1"], [[0, 0.0], [d, 0.95]],
        [key(0, cam("low", ["X1", "O1"], FRONT_R, dd=0.2)), key(d, cam("low", ["X1", "O1"], FRONT_R, dd=-0.4), "inOut")],
        [ov("dmDistance", 0.4, d + 0.2, a="X1", b="O1", tone="gold")], [section("FIX 01", "DISTANCE", 0.0, d)])
    # too close: one sharp step beats you (0.5x on the beaten moment)
    P = PLAYS["t1-close"]["marks"]
    d = c["t1w2"] - c["t1w1"]
    t_step = ws("t1w", "step") - c["t1w1"]
    rm = [[0, 0.35], [t_step, P["step1"]], [t_step + 1.0, P["beaten"] + 0.06], [d, min(3.2, P["beaten"] + 0.06 + (d - t_step - 1.0) * 0.5)]]
    add("t1-close", "TIP01", "THE MISTAKE: too close; one sharp step beats him, 0.5x on the beat", "t1-close", c["t1w1"], rm,
        [key(0, cam("low", ["X1", "O1"], FRONT, dz=-0.1, dd=-0.5)), key(t_step, cam("low", ["X1", "O1"], FRONT, dz=-0.1, dd=-0.5)),
         key(d, cam("hip", ["X1", "O1"], yaw_from(-0.9, 0.5), dz=-0.15, dd=0.4), "inOut")],
        [ov("dmDistance", 0.0, t_step + 0.3, a="X1", b="O1", tone="red")],
        [tag(True, 0.0, d), chip("TOO CLOSE", "red", 0.15, d, 320, 62), tint(t_step + 0.2, d)])
    events.append({"t": r3(c["t1w1"] + t_step + 0.55), "scene": "TIP01", "event": "0.5x on the beaten moment"})
    # too far: free jumper
    P = PLAYS["t1-far"]["marks"]
    d = c["t1r"] - c["t1w2"]
    t_j = ws("t1w", "jumper.") - c["t1w2"]
    rm = [[0, 0.0], [t_j + 0.1, P["release"]], [d, min(2.8, P["release"] + (d - t_j - 0.1) * 0.8)]]
    add("t1-far", "TIP01", "THE MISTAKE: too far; the shooter rises free", "t1-far", c["t1w2"], rm,
        [key(0, cam("low", ["X1", "O1"], yaw_from(-1.0, 0.45), dz=0.25, dd=1.2)), key(d, cam("low", ["O1"], yaw_from(-1.0, 0.2), dz=0.6, dd=0.4), "inOut")],
        [ov("dmDistance", 0.0, t_j, a="X1", b="O1", tone="red")],
        [tag(True, 0.0, d), chip("TOO FAR", "red", 0.15, d, 320, 62), tint(t_j - 0.3, d)])
    # reaction space: contest and still react
    P = PLAYS["contain"]["marks"]
    d = c["t2"] - c["t1r"]
    t_re = ws("t1r", "react.") - c["t1r"]
    rm = [[0, 0.25], [t_re - 1.4, P["react"] - 0.25], [t_re + 0.6, P["cutoff"]], [d, min(3.6, P["cutoff"] + (d - t_re - 0.6) * 0.8)]]
    add("t1-right", "TIP01", "THE FIX: reaction space; he can contest and still react (cut-off with the first step)", "contain", c["t1r"], rm,
        [key(0, cam("low", ["X1", "O1"], FRONT, dd=0.1)), key(d, cam("low", ["X1", "O1"], yaw_from(-1.0, 0.3), dz=-0.08, dd=-0.3), "inOut")],
        [ov("dmDistance", 0.1, d + 0.2, a="X1", b="O1", tone="gold")],
        [tag(False, 0.0, d), chip("REACTION SPACE", "gold", 0.2, d, 320, 62)])
    anchors += [{"word": "step", "t": r3(ws("t1w", "step")), "scene": "TIP01", "use": "attacker's first step (play t=%.2f)" % PLAYS["t1-close"]["marks"]["step1"]},
                {"word": "jumper.", "t": r3(ws("t1w", "jumper.")), "scene": "TIP01", "use": "release"},
                {"word": "react.", "t": r3(ws("t1r", "react.")), "scene": "TIP01", "use": "defender's reaction step"}]

    # ================================================================ TIP 02 FOOTWORK ======================================
    c["t2w"] = r3(s0("t2w") - 0.2)
    c["t2r"] = r3(s0("t2r") - 0.3)
    c["t3"] = r3(s0("t3") - 0.25)
    d = c["t2w"] - c["t2"]
    add("t2-intro", "TIP02", "FIX 02 header: footwork macro, set stance (E2A Footwork Analyzer base)", "contain", c["t2"], [[0, 0.1], [d, 0.8]],
        [key(0, cam("macro", "X1", FRONT, dd=0.3)), key(d, cam("macro", "X1", yaw_from(-1.0, 0.25), dd=0.1), "inOut")],
        [ov("dmFootwork", 0.1, d + 0.2, player="X1", plants=True, base=True, com=True)], [section("FIX 02", "FOOTWORK", 0.0, d)])
    P = PLAYS["t2-reach"]["marks"]
    d = c["t2r"] - c["t2w"]
    t_rc = ws("t2w", "reaching") - c["t2w"]
    rm = [[0, 0.75], [t_rc + 0.2, P["step1"] + 0.06], [t_rc + 1.7, P["reach"] + 0.12], [d, min(3.1, P["reach"] + 0.12 + (d - t_rc - 1.7) * 0.45)]]
    add("t2-reach", "TIP02", "THE MISTAKE: reaching to stop the drive; the arm lights red, the feet are already late", "t2-reach", c["t2w"], rm,
        [key(0, cam("hand", ["X1", "O1"], FRONT, dz=-0.2, dd=0.5)), key(d, cam("low", ["X1", "O1"], yaw_from(-1.0, 0.5), dd=1.4), "inOut")],
        [ov("dmReach", t_rc + 0.9, d + 0.2, player="X1", side=0)],
        [tag(True, 0.0, d), chip("REACHING = LATE", "red", t_rc + 0.9, d, 320, 60), tint(t_rc + 1.0, d)])
    P = PLAYS["contain"]["marks"]
    d = c["t3"] - c["t2r"]
    t_an = ws("t2r", "angle,") - c["t2r"]
    rm = [[0, 0.75], [0.35, 0.95], [t_an + 0.7, P["cutoff"] - 0.05], [d, min(3.6, P["cutoff"] - 0.05 + (d - t_an - 0.7) * 0.7)]]
    add("t2-right", "TIP02", "THE FIX: feet before hands; slow motion at the repositioning (plant, push, recover), analyzer on the plants", "contain", c["t2r"], rm,
        [key(0, cam("macro", ["X1"], SIDE_L, dz=0.1, dd=0.4)), key(d, cam("hip", ["X1", "O1"], yaw_from(-1.0, 0.4), dz=-0.15, dd=0.3), "inOut")],
        [ov("dmFootwork", 0.0, d + 0.2, player="X1", plants=True, base=True, com=True, dir=True)],
        [tag(False, 0.0, d), chip("FEET FIRST", "gold", 0.2, d, 320, 62)])
    events.append({"t": r3(c["t2r"] + 0.35), "scene": "TIP02", "event": "slow motion (about 0.33x) through the repositioning"})

    # ================================================================ TIP 03 ACTIVE HANDS ==================================
    c["t3r"] = r3(s0("t3r") - 0.2)
    c["t4"] = r3(s0("t4") - 0.25)
    P = PLAYS["t3-passive"]["marks"]
    d = c["t3r"] - c["t3"]
    rm = [[0, 0.0], [d, min(3.2, d * 0.95)]]
    add("t3-wrong", "TIP03", "FIX 03 header + THE MISTAKE: hands hang; the passing lane is open, the shot is free", "t3-passive", c["t3"], rm,
        [key(0, cam("hand", ["X1", "O1"], yaw_from(-0.9, 0.6), dz=-0.15, dd=0.9)), key(d, cam("low", ["X1", "O1"], yaw_from(-0.9, 0.7), dz=0.2, dd=0.4), "inOut")],
        [ov("dmLane", 0.3, P["gather"] - 0.05, fin=0.15, receiver="O2")],
        [section("FIX 03", "ACTIVE HANDS", 0.0, 2.0), tag(True, 2.0, d), chip("HANDS HANGING", "red", 2.1, d, 320, 60), tint(2.0, d, 0.18)])
    P = PLAYS["t3-active"]["marks"]
    d = c["t4"] - c["t3r"]
    t_ct = ws("t3r", "contest") - c["t3r"]
    t_rk = ws("t3r", "Active") - c["t3r"]
    rm = [[0, 0.1], [t_ct + 0.2, P["release"] - 0.18], [t_ct + 0.9, P["release"] + 0.1], [d, min(3.2, P["release"] + 0.1 + (d - t_ct - 0.9) * 0.4)]]
    add("t3-right", "TIP03", "THE FIX: lead hand in the passing lane, a vertical contest on the shot, balanced", "t3-active", c["t3r"], rm,
        [key(0, cam("hand", ["X1", "O1"], yaw_from(-0.9, 0.6), dz=-0.15, dd=0.9)), key(t_ct, cam("hand", ["X1", "O1"], yaw_from(-1.0, 0.25), dz=0.05, dd=0.6), "inOut"),
         key(d, cam("low", ["X1", "O1"], yaw_from(-1.0, 0.2), dz=0.25, dd=0.4), "inOut")],
        [ov("dmLane", 0.0, t_ct + 0.1, receiver="O2", blocker="X1", hand=0)],
        [tag(False, 0.0, d), chip("PRESSURE THE LANE", "gold", 0.2, t_ct - 0.1, 320, 58), chip("CONTEST, STAY BALANCED", "gold", t_ct - 0.1, t_rk - 0.1, 320, 58),
         chip("ACTIVE, NOT RECKLESS", "gold", t_rk - 0.1, d, 320, 58)])

    # ================================================================ TIP 04 CONTROL THE ANGLE ===============================
    c["t4w"] = r3(ws("t4w", "Take") - 0.35)
    c["t4r"] = r3(s0("t4r") - 0.3)
    c["t5"] = r3(s0("t5") - 0.25)
    P = PLAYS["t4-square"]["marks"]
    d = c["t4w"] - c["t4"]
    t_go = ws("t4w", "go.") - c["t4"]
    rm = [[0, 0.0], [2.2, 0.75], [t_go - 0.3, P["step1"] - 0.02], [t_go + 0.9, P["beaten"] + 0.05], [d, min(3.6, P["beaten"] + 0.05 + (d - t_go - 0.9) * 0.9)]]
    add("t4-wrong", "TIP04", "FIX 04 header + THE MISTAKE: square stance; the dangerous middle lane is open (red), he takes it", "t4-square", c["t4"], rm,
        [key(0, cam("hip", ["X1"], yaw4(1.0, 0.45), dz=0.0, dd=0.6)), key(2.2, cam("hip", ["X1"], yaw4(1.0, 0.2), dz=0.0, dd=0.3), "inOut"),
         key(d, cam("low", ["X1", "O1"], yaw4(1.0, -0.2), dd=0.6), "inOut")],
        [ov("dmHip", 0.3, t_go + 0.6, player="X1", danger=p4(1.7, 5.7))],
        [section("FIX 04", "CONTROL THE ANGLE", 0.0, 2.2), tag(True, 2.2, d), chip("SQUARE STANCE", "red", 2.3, d, 320, 60), tint(t_go, d, 0.18)])
    P = PLAYS["t4-angle"]["marks"]
    d = c["t4r"] - c["t4w"]
    t_hl = ws("t4w", "help.") - c["t4w"]
    rm = [[0, 0.35], [0.35, P["stance"]], [1.65, P["stanceSet"]], [t_hl - 0.9, P["stanceSet"] + (t_hl - 2.55) * 0.95], [d, min(4.0, P["stanceSet"] + (t_hl - 2.55) * 0.95 + (d - t_hl + 0.9) * 0.75)]]
    add("t4-right", "TIP04", "THE FIX: stance change at 0.45x (top foot up, hips angled to the baseline), the drive goes baseline into the help", "t4-angle", c["t4w"], rm,
        [key(0, cam("hip", ["X1"], yaw4(1.0, 0.45), dz=0.0, dd=0.4)), key(1.65, cam("hip", ["X1"], yaw4(1.0, 0.15), dz=0.0, dd=0.4), "inOut"),
         key(d, cam("ctx", ["X1", "O1", "X2"], yaw4(1.0, 0.6), dz=-0.1, dd=-1.0), "inOut")],
        [ov("dmHip", 0.2, d + 0.2, player="X1", route=p4(-1.9, 6.1), danger=p4(1.7, 5.7))],
        [tag(False, 0.0, d), chip("TAKE AWAY THE MIDDLE", "gold", 0.2, t_hl - 1.3, 320, 58), chip("GUIDE TO THE HELP", "gold", t_hl - 1.3, d, 320, 58)])
    events.append({"t": r3(c["t4w"] + 0.35), "scene": "TIP04", "event": "0.46x through the stance change"})
    d = c["t5"] - c["t4r"]
    rm = [[0, 1.3], [d, min(4.0, 1.3 + d * 0.75)]]
    add("t4-replay", "TIP04", "the same possession from the defender's back: hips angled, baseline drive, the help steps up", "t4-angle", c["t4r"], rm,
        [key(0, cam("low", ["X1", "O1"], yaw4(0.3, -1.0), dz=0.05, dd=0.6)), key(d, cam("low", ["X1", "O1", "X2"], yaw4(0.5, -1.0), dz=0.1, dd=1.4), "inOut")],
        [ov("dmHip", 0.0, d + 0.2, player="X1", route=p4(-1.9, 6.1))],
        [chip("INFLUENCE THE DRIVE", "gold", ws("t4r", "Influence") - c["t4r"] - 0.1, d, 320, 60)])

    # ================================================================ TIP 05 CONTROL YOUR STEPS =============================
    c["t5r"] = r3(ws("t5r", "when") - 0.05)      # the sprint is shown at real speed: the cut lands after the word "Sprint"
    c["close"] = r3(s0("c1") - 0.3)
    P = PLAYS["t5-lunge"]["marks"]
    d = c["t5r"] - c["t5"]
    t_lu = ws("t5w", "lunges") - c["t5"]
    rm = [[0, 0.0], [t_lu - 0.4, P["lunge"] - 0.3], [t_lu + 0.9, P["lunge"] + 0.15], [t_lu + 1.9, P["beaten"] + 0.15], [d, min(3.8, P["beaten"] + 0.15 + (d - t_lu - 1.9) * 0.8)]]
    add("t5-wrong", "TIP05", "FIX 05 header + THE MISTAKE: the long lunge on the closeout; one step and he is gone", "t5-lunge", c["t5"], rm,
        [key(0, cam("hip", ["X1"], SIDE_L, dd=0.9)), key(t_lu, cam("hip", ["X1", "O1"], SIDE_L, dz=-0.1, dd=0.7), "inOut"),
         key(d, cam("low", ["X1", "O1"], yaw_from(-1.0, 0.5), dd=0.4), "inOut")],
        [ov("dmFootwork", t_lu - 0.5, t_lu + 1.8, player="X1", plants=True, base=False, com=True, tone="red")],
        [section("FIX 05", "CONTROL YOUR STEPS", 0.0, 2.3), tag(True, 2.3, d), chip("LONG LUNGE", "red", t_lu - 0.1, d, 320, 60), tint(t_lu + 0.3, d, 0.18)])
    P = PLAYS["t5-chop"]["marks"]
    d = c["close"] - c["t5r"]
    t_br = ws("t5r", "brake") - c["t5r"]
    t_ex = ws("t5r", "explode") - c["t5r"]
    rm = [[0, 0.0], [P["brake"], P["brake"]], [t_ex - 0.45, P["set"] + 0.06], [t_ex, P["pushoff"]], [d, min(3.8, P["pushoff"] + (d - t_ex) * 0.85)]]
    add("t5-right", "TIP05", "THE FIX: sprint, brake with short choppy steps (premium biomechanics slow motion), push-off on 'explode'", "t5-chop", c["t5r"], rm,
        [key(0, cam("hip", ["X1"], SIDE_L, dd=1.0)), key(P["brake"] + 0.1, cam("macro", ["X1"], SIDE_L, dz=0.08, dd=0.3), "inOut"),
         key(t_ex - 0.3, cam("slow", ["X1", "O1"], yaw_from(-1.0, 0.35), dd=0.2), "inOut"), key(d, cam("low", ["X1", "O1"], yaw_from(-0.9, 0.6), dd=0.3), "inOut")],
        [ov("dmFootwork", P["brake"] - 0.1, t_ex + 0.5, player="X1", plants=True, base=True, com=True, dir=True)],
        [tag(False, 0.0, d), chip("SPRINT", "gold", 0.0, P["brake"], 320, 60), chip("BRAKE: SHORT STEPS", "gold", P["brake"], t_ex - 0.1, 320, 58),
         chip("EXPLODE", "gold", t_ex - 0.1, d, 320, 62), {"type": "punch", "amount": 0.04, "from": r3(t_ex), "to": r3(t_ex + 0.2)}])
    events += [{"t": r3(c["t5r"] + P["brake"]), "scene": "TIP05", "event": "sprint at real speed, then premium slow motion (about 0.35x) through the braking steps; music half-time"},
               {"t": r3(c["t5r"] + t_ex), "scene": "TIP05", "event": "push-off: music returns to full groove"}]

    # ================================================================ CLOSING ================================================
    c["end"] = r3(ws("c2", "take") - 0.55)
    P = PLAYS["close"]["marks"]
    d = c["end"] - c["close"]
    rm = [[0, 0.0], [d - 0.25, P["freeze"] - 0.06], [d, P["freeze"]]]
    add("close-1v1", "CLOSING", "final 1v1 combining the five: distance, feet first, active hands, angle, controlled steps", "close", c["close"], rm,
        [key(0, cam("low", ["X1", "O1"], FRONT, dz=-0.18, dd=-0.4)), key(d, cam("low", ["X1", "O1"], yaw_from(-1.0, 0.6), dz=-0.05, dd=-0.6), "inOut")],
        [], [chip("STAY IN FRONT", "gold", ws("c1", "stay") - c["close"] - 0.15, d, 320, 60)])
    d = t_end - c["end"]
    t_fo = ws("c3", "Follow") - c["end"]
    add("close-freeze", "CLOSING", "freeze just before the potential steal (crossback in the air): CAN YOU STEAL IT? -> FOLLOW E2A / PART 2 + logo; loops to the hook", "close", c["end"],
        [[0, P["freeze"]], [d, P["freeze"]]],
        [key(0, cam("low", ["X1", "O1"], yaw_from(-1.0, 0.6), dz=-0.05, dd=-0.6)), key(d, cam("hand", ["X1", "O1"], yaw_from(-1.0, 0.55), dz=-0.35, dd=0.2), "inOut")],
        [], [{"type": "freeze", "from": 0.0, "to": r3(d)}, chip("CAN YOU STEAL IT?", "gold", 0.0, t_fo - 0.15, 320, 68),
             {"type": "scrim", "opacity": 0.45, "from": r3(t_fo - 0.25), "to": r3(d + 0.1)},
             title(["FOLLOW E2A"], [0], t_fo - 0.15, d + 0.1, 720, 110, sub="PART 2 — STEALS WITHOUT GAMBLING"),
             {"type": "logo", "from": r3(t_fo + 0.35), "to": r3(d + 0.1), "y": 1120, "width": 170}])
    events.append({"t": r3(c["end"]), "scene": "CLOSING", "event": "freeze before the steal (play t=%.2f)" % P["freeze"]})
    hide.append([r3(ws("c3", "Follow") - 0.2), t_end])   # the end card carries the words

    # ---- duration + checks ----------------------------------------------------------------------------------------------
    for a, b in zip(shots, shots[1:]):
        b_dur = b["at"] - a["at"]
        assert b_dur >= 0.2 - 1e-6, (a["id"], b_dur)
    kw = ["Five", "nightmare", "distance.", "close,", "far,", "react.", "feet", "hands.", "reaching", "late.", "balanced.", "active", "hang.",
          "lanes,", "reckless.", "direction.", "stance", "dangerous", "help.", "Influence", "steps.", "lunges", "Sprint", "brake", "explode",
          "front.", "ball?", "Part", "Two."]
    ep = {"id": "e2a-defensive-masterclass-part1-v1", "title": "E2A DEFENSIVE MASTERCLASS - PART 1", "fps": FPS, "voice": voice,
          "tail": r3(t_end - words[-1]["end"]), "autoSfx": False, "pinV2": True, "env": "cinema", "athleteRenderer": "v33",
          "words": words, "subtitleGroups": sub_groups(LINES), "subtitleBlock": True, "subtitleCommas": True, "subtitleY": 1560,
          "subtitleHide": hide, "keywords": kw, "gradeBottom": 0.28, "shots": shots, "plays": PLAYS}
    if music:
        ep["music"] = {"src": music, "volume": 1}
    if V2:  # V2 realism pass (owner brief 2026-12-02): opt-in engine fixes, brighter freeze, band scrim behind the end card
        ep["id"] = "e2a-defensive-masterclass-part1-v2"
        ep["athleteFix"] = {"hands": True, "garment": True, "feet": True, "floor": True, "overlay": True}
        ep["freezeLook"] = "bright"
        for sh in shots:
            for it in sh.get("screen", []):
                if it["type"] == "scrim":
                    it.update({"opacity": 0.62, "band": [33, 70]})
    return {"episode": ep}, c, t_end, events, anchors


def manifest(shots, t_end, events, anchors, words):
    """scene manifest on the 30 fps global timeline: start / end (exclusive) / duration in frames, per scene and per shot"""
    fr = lambda t: int(round(t * FPS))
    sc = []
    for sid, comp in SCENES:
        ss = [s for s in shots if s["scene"] == sid]
        nxt = [s for s in shots if shots.index(s) > shots.index(ss[-1])]
        st, en = fr(ss[0]["at"]), fr(nxt[0]["at"]) if nxt else fr(t_end)
        sc.append({"scene": sid, "component": comp, "startFrame": st, "endFrame": en, "durationFrames": en - st,
                   "startSec": r3(st / FPS), "endSec": r3(en / FPS), "transitionIn": ss[0]["transition"],
                   "shots": [{"id": s["id"], "play": s["play"], "startFrame": fr(s["at"]),
                              "endFrame": fr(shots[shots.index(s) + 1]["at"]) if shots.index(s) + 1 < len(shots) else fr(t_end),
                              "name": s["name"]} for s in ss],
                   "narration": [w["text"] for w in words if st / FPS <= w["start"] < en / FPS],
                   "events": [e for e in events if e["scene"] == sid], "anchors": [a for a in anchors if a["scene"] == sid]})
    for s in sc:
        for h in s["shots"]:
            h["durationFrames"] = h["endFrame"] - h["startFrame"]
    return {"fps": FPS, "width": 1080, "height": 1920, "durationFrames": fr(t_end), "durationSec": t_end, "scenes": sc}


def validate(m, words):
    """programmatic boundary validation: contiguous, no gap, no overlap, every word inside one scene, no word cut by a boundary"""
    errs = []
    sc = m["scenes"]
    if sc[0]["startFrame"] != 0:
        errs.append("first scene does not start at frame 0")
    if sc[-1]["endFrame"] != m["durationFrames"]:
        errs.append("last scene does not end at the composition end")
    for a, b in zip(sc, sc[1:]):
        if a["endFrame"] != b["startFrame"]:
            errs.append(f"gap/overlap {a['scene']}->{b['scene']}: {a['endFrame']} vs {b['startFrame']}")
    for s in sc:
        if s["durationFrames"] <= 0:
            errs.append(f"{s['scene']} empty")
        sh = s["shots"]
        if sh[0]["startFrame"] != s["startFrame"] or sh[-1]["endFrame"] != s["endFrame"]:
            errs.append(f"{s['scene']} shots do not tile the scene")
        for a, b in zip(sh, sh[1:]):
            if a["endFrame"] != b["startFrame"]:
                errs.append(f"{a['id']}->{b['id']} not contiguous")
        for h in sh:
            if h["durationFrames"] < 6:
                errs.append(f"{h['id']} shorter than 6 frames")
    for a, b in zip(sc, sc[1:]):
        t = b["startFrame"] / FPS
        for w in words:
            if w["start"] < t < w["end"]:
                errs.append(f"boundary {a['scene']}->{b['scene']} at {t:.3f}s cuts the word '{w['text']}'")
    return errs


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--voice", default="dm1/voice.wav")
    ap.add_argument("--music")
    ap.add_argument("--v2", action="store_true", help="V2 realism pass: plays from _gen-dm1.py --v2, athleteFix, bright freeze")
    a = ap.parse_args()
    words = json.load(open(os.path.join(DM, "words.json")))
    props, cuts, t_end, events, anchors = build(words, a.voice, a.music)
    m = manifest(props["episode"]["shots"], t_end, events, anchors, words)
    errs = validate(m, words)
    m["validation"] = {"pass": not errs, "errors": errs}
    sfx = "-v2" if a.v2 else ""
    json.dump(m, open(os.path.join(DM, f"scene-manifest{sfx}.json"), "w"), indent=1)
    cfg = {k: v for k, v in props["episode"].items() if k not in ("shots", "plays", "words")}
    cfg.update({"composition": "DefensiveMasterclassPart1", "renders": "Tactical3DV2 engine", "scenes": [s for s, _ in SCENES],
                "plays": sorted(f"dm1-{n}" for n in NAMES), "cuts": cuts, "durationSec": t_end, "durationFrames": m["durationFrames"]})
    json.dump(cfg, open(os.path.join(DM, f"episode-config{sfx}.json"), "w"), indent=1)
    json.dump(props, open(a.out, "w"))
    close = sum(1 for s in props["episode"]["shots"] for k in s["camera"][:1] if k["rig"]["dist"] <= 4.6)
    print(json.dumps({"t_end": t_end, "frames": m["durationFrames"], "shots": len(props["episode"]["shots"]), "closeShots": close,
                      "scenes": [(s["scene"], s["startFrame"], s["endFrame"]) for s in m["scenes"]], "validation": m["validation"]}, indent=0))
    if errs:
        raise SystemExit("scene boundary validation FAILED")
