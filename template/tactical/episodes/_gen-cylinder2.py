#!/usr/bin/env python3
"""E2A BASKETBALL IQ - RULES EXPLAINED: THE CYLINDER PRINCIPLE V2 (owner brief 2026-12-01 18:03Z).
SAME DRIVE. TWO DIFFERENT CALLS. ONE INVISIBLE RULE.   MYSTERY -> COMPARISON -> REVELATION -> PROOF -> UNDERSTANDING
  01 CHALLENGE  split screen, both branches of the same drive, same 3/4 camera: SAME DRIVE / TWO CALLS / SPOT THE DIFFERENCE?
  02 FIRST      the legal play full screen, slows into the contact, freeze NO WHISTLE?; orbit to the side, the V2
                cylinder builds around the defender ("Every player has an invisible cylinder")
  03 LEGAL      exact side profile (feet, set, loading, vertical take-off, contact, landing): LEGAL POSITION, STRAIGHT UP
  04 PROOF      closer 3/4 replay: the attacker's take-off cylinder left behind, gold contact marker: NO DEFENSIVE FOUL
  05 SAME       rewind, the illegal branch from the SAME side camera: SAME DRIVE, WATCH THE DEFENDER -> REACHING IN ->
                ARM CONTACT, the camera pushes in to the shooting arm, slow motion on the hand on the forearm
  06 CALL       wide with the lead referee: ILLEGAL CONTACT
  07 SCANNER    E2A_ContactScanner: replay 1.70 -> 1.967 s and freeze; red path of the defender's hand, gold path +
                faint gold silhouette of the legal branch (E2A_GhostReplay), breach arc, red marker: DEFENSIVE FOUL
  08 A/B        split screen synced on each contact, same tight camera: LEGAL (gold) / FOUL (red)
  09 TAKEAWAY   the full court again, legal then illegal from the opening camera: CONTACT != AUTOMATIC FOUL
  10 END        That's Basketball IQ + logo; the CTA (C_clubShort, "VIDEOS LIKE OURS?") is burned on after the render
Plays tactical/plays/cyl2-{legal,illegal}.json (tactical/specs/_gen-cylinder-v2.py: ONE shared base, branch at 1.76 s),
contacts measured by scripts/qc-cylinder.mts (episodes/cylinder/contacts2-*.json). Narration: ONE Nathaniel take
(episodes/cylinder2/_voice-cylinder2.py).
  python3 tactical/episodes/_gen-cylinder2.py --mode P|A|B --out props.json"""
import argparse, json, math, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
CY = os.path.join(D, "cylinder2")
PL = {k: json.load(open(os.path.join(T, "tactical", "plays", f"cyl2-{k}.json"))) for k in ("legal", "illegal")}
PLAYS = {"L": PL["legal"], "I": PL["illegal"]}
CT = {k: json.load(open(os.path.join(D, "cylinder", f"contacts2-{k}.json"))) for k in ("legal", "illegal")}
assert CT["legal"]["pass"] and CT["illegal"]["pass"], "rules / contact audit must PASS before an edit is built"
r3 = lambda x: round(x, 3)
PI = math.pi

HOOK = {"P": [("hookP", "Same drive. Two different calls. Can you spot the difference?")],
        "A": [("altA", "Big contact. No whistle. And the referee might be right.")],
        "B": [("altB", "One of these plays is a foul. The other isn't. Can you tell why?")]}
BODY = [("cyl", "Every player has an invisible cylinder: the space they're entitled to."),
        ("watch", "Watch the defender. Legal position. Straight up."),
        ("example", "In this example, that contact isn't a defensive foul."),
        ("now", "Now watch the same drive again."),
        ("hits", "This time, he leans forward and hits the shooter's arm."),
        ("foul", "That's illegal contact. Defensive foul."),
        ("see", "See the difference?"),
        ("close", "It's not about the contact. It's about legal position, movement, and who causes illegal contact."),
        ("iq", "That's Basketball IQ.")]
norm = lambda s: "".join(c for c in s.lower() if c.isalnum())


def sub_groups(lines):
    out = []
    for _, t in lines:
        n = 0
        for w in t.split():
            n += 1
            if w[-1] in ".?!:":
                out.append(n)
                n = 0
        if n:
            out.append(n)
    return out


def yaw_from(dx, dy):
    return round(math.degrees(math.atan2(-dx, dy)), 2)


orb = lambda tg, dist, pitch, yaw, fov=40: {"type": "orbit", "target": [r3(v) for v in tg], "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
key = lambda at, rig, ease=None: {"at": r3(at), "rig": rig, **({"ease": ease} if ease else {})}
# ---- camera plan (V2): the shooting-arm side (-x) for every analysis shot, so the arm contact is never hidden ----
SIDE = yaw_from(-1, 0.15)                                    # from the attacker's right / defender's left
CAM_A = orb((0.25, 4.6, 1.15), 6.6, 76, yaw_from(-0.8, 1.0), 40)        # 3/4 hook: lower and closer than V1
CAM_A2 = orb((0.25, 4.5, 1.2), 5.9, 78, yaw_from(-0.8, 0.95), 40)
CAM_P = orb((0.25, 4.5, 1.35), 6.2, 84, yaw_from(-0.8, 1.0), 40)        # split panels (1080x960): a little wider
CAM_P2 = orb((0.25, 4.45, 1.4), 5.6, 85, yaw_from(-0.8, 1.0), 40)
CAM_B = orb((0.22, 4.3, 1.25), 5.6, 84, SIDE, 40)                       # freeze -> side for the reveal
CAM_C = orb((0.22, 4.45, 1.05), 6.4, 80, SIDE, 40)                      # legal profile: feet and the jump
CAM_C2 = orb((0.22, 4.4, 1.15), 5.8, 81, SIDE, 40)
CAM_E = orb((0.25, 4.45, 1.2), 5.4, 79, yaw_from(-1.0, 0.6), 40)        # proof replay, a little in front
CAM_D0 = orb((0.2, 4.6, 1.1), 6.4, 80, SIDE, 40)                        # illegal: same side as the legal profile
CAM_D1 = orb((0.15, 4.55, 1.55), 3.6, 86, yaw_from(-1, -0.12), 40)       # push-in to the shooting arm
CAM_SCAN0 = orb((0.2, 4.4, 1.55), 4.8, 86, yaw_from(-1, 0.05), 40)
CAM_SCAN1 = orb((0.2, 4.4, 1.6), 4.3, 86, yaw_from(-1, 0.0), 40)
CAM_REF = orb((1.25, 2.4, 1.1), 9.4, 72, yaw_from(-0.3, 1.0), 42)       # wide with the lead referee
CAM_AB_L = orb((0.22, 4.2, 1.5), 4.6, 85, SIDE, 40)                     # A/B panels, each centred on its contact
CAM_AB_I = orb((0.15, 4.55, 1.5), 4.6, 85, SIDE, 40)
CAM_END0 = orb((0.3, 4.8, 1.0), 8.0, 70, yaw_from(-1.0, 0.6), 42)
CAM_END1 = orb((0.3, 4.8, 1.1), 9.0, 66, yaw_from(-1.0, 1.1), 42)


def build(words, voice, music, mode):
    lines = HOOK[mode] + BODY
    W, i = {}, 0
    for k, text in lines:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w["text"]) for w in seg] == [norm(x) for x in text.split()], (k, [w["text"] for w in seg])
        W[k] = seg
        i += n
    assert i == len(words)
    s0 = lambda k: W[k][0]["start"]
    e0 = lambda k: W[k][-1]["end"]
    ws = lambda k, t: next(w for w in W[k] if norm(w["text"]) == norm(t))["start"]
    hk = HOOK[mode][0][0]
    t_end = r3(e0("iq") + 2.6)
    cuts = {"challenge": 0.0, "first": e0(hk) + 0.15, "legal": s0("watch") - 0.25, "proof": s0("example") - 0.3,
            "same": s0("now") - 0.25, "call": s0("foul") - 0.15, "scan": ws("foul", "Defensive") - 0.35,
            "ab": s0("see") - 0.2, "takeL": s0("close") - 0.2, "takeI": ws("close", "about") + 1.35, "end": s0("iq") - 0.25}
    # takeI: halfway through the takeaway (the illegal half starts on "legal position")
    cuts["takeI"] = ws("close", "legal") - 0.3
    order = list(cuts)
    for a, b in zip(order, order[1:]):
        assert cuts[b] > cuts[a] + 0.8, (a, b, cuts[a], cuts[b])
    dur = {k: r3((cuts[order[j + 1]] if j + 1 < len(order) else t_end) - cuts[k]) for j, k in enumerate(order)}
    L = lambda t, sh: r3(t - cuts[sh])
    shots = []

    def add(sid, name, play, remap, camera, ov3, screen, **extra):
        shots.append({"id": sid, "name": name, "at": r3(cuts[sid]), "play": play, "remap": [[r3(a), r3(b)] for a, b in remap],
                      "camera": camera, "ov3": ov3, "screen": screen, **extra})

    cyl = lambda pl, fr, to, role="defender", **k: {"type": "cylinder", "style": "v2", "player": pl, "role": role, "from": r3(fr), "to": r3(to), "fin": 0.0, **k}
    contact = lambda at, tone, fr, to: {"type": "contact", "at": at, "tone": tone, "r": 0.09, "from": r3(fr), "to": r3(to), "fin": 0.0}
    chip = lambda text, tone, fr, to, y=300, size=60, align="center": {"type": "chip", "text": text, "tone": tone, "align": align, "size": size, "y": y, "from": r3(fr), "to": r3(to)}
    title = lambda lines_, gold, fr, to, y=300, size=96: {"type": "title", "lines": lines_, "gold": gold, "reveal": "mask", "from": r3(fr), "to": r3(to), "y": y, "size": size}
    cL, cI = CT["legal"], CT["illegal"]
    P_TOUCH = cL["body"]["t"]          # chest meets chest
    P_HIT = cI["contact"]["t"]         # the hand on the shooting forearm (ball still in the hands)
    O1_TAKE = {"at": [0.36, 5.13], "heading": -PI / 2}
    BREACH = {"at": 1.93, "z": round(cI["contact"]["at"][2], 2), "span": 0.1}
    hide = []                          # subtitle hide ranges (absolute s): split screens carry their own words

    # 01 CHALLENGE: both branches, same camera, synced; a slow-down through the contact ------------------------------
    d = dur["challenge"]
    hw = W[hk]
    t_two = L(hw[2]["start"], "challenge") if mode == "P" else L(hw[0]["start"], "challenge")
    t_spot = L(hw[-4]["start"], "challenge")
    rm = [[0, 0.75], [1.3, 1.8], [2.6, 2.3], [d, 2.3 + (d - 2.6) * 0.7]]
    rmI = [[0, 0.75], [1.3, 1.8], [2.6, 2.3], [d, min(3.55, 2.3 + (d - 2.6) * 0.7)]]
    if mode == "P":
        scr1 = [chip("SAME DRIVE", "gold", 0.0, d, 240, 64, "left"), chip("TWO CALLS", "gold", t_two, d, 1010, 64, "left"),
                chip("SPOT THE DIFFERENCE?", "gold", t_spot - 0.1, d, 1640, 60)]
    else:
        scr1 = [chip("PLAY 1", "gold", 0.0, d, 240, 60, "left"), chip("PLAY 2", "gold", 0.2, d, 1010, 60, "left"),
                chip("FOUL OR NOT?", "gold", t_spot - 0.1, d, 1640, 60)]
    add("challenge", "01 CHALLENGE: split screen, the legal (top) and illegal (bottom) branch of the same drive, same 3/4 camera", "L", rm,
        [key(0, CAM_P), key(d, CAM_P2, "inOut")], [], scr1,
        split={"play": "I", "remap": [[r3(a), r3(b)] for a, b in rmI], "camera": [key(0, CAM_P), key(d, CAM_P2, "inOut")], "ov3": [], "ratio": 0.5, "seam": "brand"})
    hide.append([0.0, r3(cuts["first"])])

    # 02 FIRST: the legal play full screen; freeze NO WHISTLE?; orbit to the side, the cylinder builds ----------------
    d = dur["first"]
    t_inv = L(ws("cyl", "invisible"), "first")
    t_fz = 1.35
    rm = [[0, 1.0], [0.9, 1.9], [t_fz, P_TOUCH + 0.02], [d, P_TOUCH + 0.02]]
    add("first", "02 FIRST: legal play, slow into the chest contact, freeze NO WHISTLE?; orbit to the side profile, V2 cylinder reveal on the defender", "L", rm,
        [key(0, CAM_A), key(t_fz, CAM_A2, "inOut"), key(t_inv - 0.2, CAM_A2), key(t_inv + 1.6, CAM_B, "inOut"), key(d, CAM_B)],
        [cyl("X1", t_inv - 0.1, d + 0.2, statesAge=[[0, "REVEALING"], [2.2, "NEUTRAL"]], reveal=1.6, height=2.45)],
        [{"type": "freeze", "label": "REPLAY", "from": r3(t_fz), "to": r3(d)}, chip("NO WHISTLE?", "gold", t_fz - 0.05, t_inv - 0.15, 300, 64),
         chip("THE CYLINDER", "gold", L(ws("cyl", "cylinder:"), "first") - 0.05, d, 300, 60)])

    # 03 LEGAL: side profile, real time-ish, feet visible: LEGAL POSITION -> STRAIGHT UP -------------------------------
    d = dur["legal"]
    t_lp, t_su = L(ws("watch", "legal"), "legal"), L(ws("watch", "straight"), "legal")
    rm = [[0, 0.75], [t_lp, 1.45], [t_su, 2.0], [t_su + 0.55, P_TOUCH], [d, P_TOUCH + (d - t_su - 0.55) * 0.45]]
    add("legal", "03 LEGAL: side profile; the defender is set (facing, both feet), vertical take-off, arms inside the cylinder", "L", rm,
        [key(0, CAM_C), key(d, CAM_C2, "inOut")],
        [cyl("X1", 0.0, d + 0.2, states=[[0, "NEUTRAL"], [1.2, "LEGAL_VERTICALITY"]]),
         contact(cL["body"]["at"], "gold", t_su + 0.53, d + 0.2)],
        [chip("LEGAL POSITION", "gold", t_lp - 0.1, t_su - 0.1, 300, 62), chip("STRAIGHT UP", "gold", t_su - 0.1, d, 300, 62)])

    # 04 PROOF: closer 3/4 replay through the contact; the attacker's take-off spot stays behind: NO DEFENSIVE FOUL ---
    d = dur["proof"]
    t_isn = L(ws("example", "isn't"), "proof")
    rm = [[0, 1.75], [1.1, P_TOUCH], [1.9, P_TOUCH + 0.24], [d, min(4.2, P_TOUCH + 0.24 + (d - 1.9) * 0.75)]]
    add("proof", "04 PROOF: replay from a little in front; the attacker leaves his own take-off cylinder and creates the chest contact", "L", rm,
        [key(0, CAM_E), key(d, orb((0.25, 4.55, 1.15), 6.2, 77, yaw_from(-1.0, 0.75), 40), "inOut")],
        [cyl("X1", 0.0, d + 0.2, state="LEGAL_VERTICALITY"), cyl("O1", 0.0, d + 0.2, role="withBall", fixed=O1_TAKE, state="NEUTRAL"),
         contact(cL["body"]["at"], "gold", 1.08, d + 0.2)],
        [chip("NO DEFENSIVE FOUL", "gold", t_isn - 0.1, d, 300, 62)])

    # 05 SAME: rewind, the illegal branch, the SAME side camera, push-in to the arm; slow motion on the hand -------
    d = dur["same"] + dur["call"] * 0   # one continuous shot until the call
    t_le = L(ws("hits", "leans"), "same")
    t_hi = L(ws("hits", "hits"), "same")
    t_c = t_hi + 0.3                    # the hand lands on the forearm on "hits the shooter's"
    rm = [[0, 2.6], [0.3, 0.45], [1.8, 1.35], [t_c - 0.5, P_HIT - 0.08], [t_c, P_HIT], [t_c + 0.9, P_HIT + 0.12], [d, P_HIT + 0.12 + (d - t_c - 0.9) * 0.5]]
    assert t_c - 0.5 > 1.9, ("same: not enough lead-in", t_c)
    add("same", "05 SAME DRIVE: rewind, illegal branch from the same side camera, push-in to the shooting arm; slow motion: the left hand comes down on the shooting forearm and stays", "I", rm,
        [key(0, CAM_D0), key(1.9, CAM_D0), key(t_c - 0.4, CAM_D1, "inOut"), key(d, CAM_D1)],
        [cyl("X1", 0.3, d + 0.2, states=[[0, "NEUTRAL"]], breach=BREACH),
         contact(cI["contact"]["at"], "red", t_c - 0.02, d + 0.2)],
        [{"type": "rewind", "from": 0.0, "to": 0.3}, {"type": "stamp", "text": "SAME DRIVE", "tone": "white", "y": 262, "from": 0.3, "to": 1.9},
         chip("WATCH THE DEFENDER", "gold", 1.9, t_le - 0.1, 300, 60), chip("REACHING IN", "red", t_le - 0.1, t_c - 0.05, 300, 62),
         chip("ARM CONTACT", "red", t_c - 0.05, d, 300, 62)])

    # 06 CALL: wide with the lead referee, fist up ----------------------------------------------------------------
    d = dur["call"]
    rm = [[0, 2.15], [d, min(3.6, 2.15 + d * 0.8)]]
    add("call", "06 CALL: wide with the lead official on the baseline: fist up, ILLEGAL CONTACT", "I", rm,
        [key(0, CAM_REF), key(d, orb((1.2, 2.5, 1.1), 8.8, 72, yaw_from(-0.3, 1.0), 42), "inOut")],
        [cyl("X1", 0.0, d + 0.2, state="NEUTRAL", breach={**BREACH, "at": 0.0})],
        [chip("ILLEGAL CONTACT", "red", 0.15, d, 300, 62)])

    # 07 SCANNER: replay the reach and freeze on the contact; red actual path, gold legal path + ghost --------------
    d = dur["scan"]
    rm = [[0, 1.66], [1.2, P_HIT], [d, P_HIT]]
    ghost_from = 0.35
    add("scan", "07 CONTACT SCANNER: the reach again and a freeze on the contact frame; red path of the defender's left hand, gold path and faint gold silhouette of the same defender in the legal branch, breach arc, red marker", "I", rm,
        [key(0, CAM_SCAN0), key(d, CAM_SCAN1, "inOut")],
        [cyl("X1", 0.0, d + 0.2, state="NEUTRAL", breach={**BREACH, "at": 0.0}),
         {"type": "ghostBody", "player": "X1", "fromPlay": "L", "color": "#D9B45A", "opacity": 0.2, "from": r3(ghost_from), "to": r3(d + 0.2), "fin": 0.3},
         {"type": "limbTrail", "player": "X1", "joint": "hand", "side": 0, "t0": 1.66, "fromPlay": "L", "color": "#D9B45A", "width": 0.018, "onTop": True, "from": r3(ghost_from), "to": r3(d + 0.2), "fin": 0.3},
         {"type": "limbTrail", "player": "X1", "joint": "hand", "side": 0, "t0": 1.66, "color": "#E5483A", "width": 0.024, "onTop": True, "from": 0.0, "to": r3(d + 0.2), "fin": 0.0},
         contact(cI["contact"]["at"], "red", 1.18, d + 0.2)],
        [{"type": "freeze", "label": "CONTACT SCANNER", "from": 1.2, "to": r3(d)},
         {"type": "verdict", "text": "DEFENSIVE FOUL", "tone": "red", "y": 300, "from": 0.3, "to": r3(d)},
         {"type": "micro", "text": "GOLD = LEGAL VERTICAL REFERENCE · RED = THE ACTUAL ARM", "y": 1700, "from": 1.3, "to": r3(d)}])
    hide.append([r3(cuts["scan"] + 1.2), r3(cuts["ab"])])   # the scanner micro line replaces the subtitle

    # 08 A/B: split, synced on each branch's own contact, same tight camera ---------------------------------------
    d = dur["ab"]
    tc = 1.35
    rmL = [[0, P_TOUCH - 0.4], [tc, P_TOUCH], [d, P_TOUCH + (d - tc) * 0.3]]
    rmI = [[0, P_HIT - 0.4], [tc, P_HIT], [d, P_HIT + (d - tc) * 0.3]]
    add("ab", "08 A/B: legal (top) and illegal (bottom), each synced on its own contact, same tight side camera", "L", rmL,
        [key(0, CAM_AB_L), key(d, orb((0.22, 4.2, 1.5), 4.3, 85, SIDE, 40), "inOut")],
        [cyl("X1", 0.0, d + 0.2, state="LEGAL_VERTICALITY"), contact(cL["body"]["at"], "gold", tc - 0.02, d + 0.2)],
        [chip("LEGAL", "gold", 0.15, d, 240, 66, "left"), chip("FOUL", "red", 0.15, d, 1010, 66, "left")],
        split={"play": "I", "remap": [[r3(a), r3(b)] for a, b in rmI], "camera": [key(0, CAM_AB_I), key(d, orb((0.15, 4.55, 1.5), 4.3, 85, SIDE, 40), "inOut")],
               "ov3": [cyl("X1", 0.0, d + 0.2, state="NEUTRAL", breach={**BREACH, "at": 0.0}), contact(cI["contact"]["at"], "red", tc - 0.02, d + 0.2),
                       {"type": "limbTrail", "player": "X1", "joint": "hand", "side": 0, "t0": P_HIT - 0.3, "color": "#E5483A", "width": 0.022, "onTop": True, "from": 0.0, "to": r3(d + 0.2), "fin": 0.0}],
               "ratio": 0.5, "seam": "brand"})
    hide.append([r3(cuts["ab"]), r3(cuts["takeL"])])

    # 09 TAKEAWAY: the full court again from the opening side, legal then illegal: CONTACT != AUTOMATIC FOUL --------
    t_ct = L(ws("close", "contact."), "takeL")
    d = dur["takeL"]
    rm = [[0, 1.1], [d, min(4.2, 1.1 + d * 0.85)]]
    add("takeL", "09a TAKEAWAY: legal play, opening 3/4 camera, gold cylinder", "L", rm,
        [key(0, CAM_A), key(d, CAM_A2, "inOut")],
        [cyl("X1", 0.0, d + 0.2, state="LEGAL_VERTICALITY")],
        [title(["CONTACT ≠", "AUTOMATIC FOUL"], [1], t_ct - 0.1, d + 0.05, 260, 84)])
    d = dur["takeI"]
    rm = [[0, 1.1], [d, min(3.6, 1.1 + d * 0.85)]]
    add("takeI", "09b TAKEAWAY: illegal play, same camera, breach + red marker", "I", rm,
        [key(0, CAM_A), key(d, CAM_A2, "inOut")],
        [cyl("X1", 0.0, d + 0.2, state="NEUTRAL", breach=BREACH), contact(cI["contact"]["at"], "red", (P_HIT - 1.1) / 0.85, d + 0.2)],
        [title(["CONTACT ≠", "AUTOMATIC FOUL"], [1], 0.0, d, 260, 84)])

    # 10 END ---------------------------------------------------------------------------------------------------
    d = dur["end"]
    t_iq = L(ws("iq", "That's"), "end")
    rm = [[0, 3.0], [d, 4.2]]
    add("end", "10 END: That's Basketball IQ + E2A BASKETBALL IQ + logo; CTA burned on after the render", "L", rm,
        [key(0, CAM_END0), key(d, CAM_END1, "inOut")], [],
        [{"type": "scrim", "opacity": 0.5, "from": 0.0, "to": r3(d + 0.2)},
         title(["E2A", "BASKETBALL IQ"], [1], t_iq, d + 0.2, 760, 104),
         {"type": "logo", "from": r3(t_iq + 0.3), "to": r3(d + 0.2), "y": 1120, "width": 220}])

    kw = ["drive.", "calls.", "difference?", "invisible", "cylinder:", "legal", "position.", "straight", "up.", "isn't", "same", "leans",
          "hits", "arm.", "illegal", "foul.", "difference?", "contact.", "movement,", "causes", "IQ.", "whistle.", "right.", "foul.", "why?"]
    ep = {"id": f"e2a-cylinder-principle-v2-{mode}", "title": "THE CYLINDER PRINCIPLE V2", "fps": 30, "voice": voice,
          "tail": r3(t_end - words[-1]["end"]), "autoSfx": False, "pinV2": True, "env": "cinema", "athleteRenderer": "v33",
          "words": words, "subtitleGroups": sub_groups(lines), "subtitleBlock": True, "subtitleCommas": True, "subtitleY": 1500,
          "subtitleHide": hide, "keywords": kw, "gradeBottom": 0.3, "shots": shots, "plays": PLAYS}
    if music:
        ep["music"] = {"src": music, "volume": 1}
    return {"episode": ep}, {"cuts": {k: r3(v) for k, v in cuts.items()}, "dur": dur, "t_end": t_end}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", default="P", choices=["P", "A", "B"])
    ap.add_argument("--voice")
    ap.add_argument("--music")
    a = ap.parse_args()
    words = json.load(open(os.path.join(CY, f"cylinder2-{a.mode}.words.json")))
    props, info = build(words, a.voice or f"cylinder2/mix-{a.mode}.wav", a.music, a.mode)
    json.dump(props, open(a.out, "w"))
    print(json.dumps(info, indent=0))
