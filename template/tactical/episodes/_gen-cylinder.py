#!/usr/bin/env python3
"""E2A BASKETBALL IQ - RULES EXPLAINED: THE CYLINDER PRINCIPLE (owner brief 2026-12-01 15:56Z).
Story: CONTACT -> DOUBT -> FREEZE -> REVEAL -> EXPLAIN -> COMPARE -> UNDERSTAND.
  01 HOOK     the drive, the bump, he hits the floor, no whistle (NO FOUL?!)             legal play, camera A (3/4)
  02 REPLAY   rewind to the contact, near-freeze, orbit to the side, X1's cylinder builds   camera A -> B
  03 BOUNDS   clean stance: FRONT palms / BACK backside / SIDES arms+legs / ABOVE          stance play, camera C
  04 SET      the defender retreats and sets: FACING + BOTH FEET DOWN                      legal play, 3/4
  05 VERTICAL straight up, gold cylinder, contact marker on the real chest-to-chest touch  legal play, side D
  06 CAUSE    replay: the attacker's take-off cylinder (left behind) -> NO DEFENSIVE FOUL   legal play, closer E
  07 ILLEGAL  same drive, same camera: he leans out, the hand on the shooting forearm (red) illegal play, side F = D
  08 FOUL     the referee's fist: ILLEGAL CONTACT / DEFENSIVE FOUL                         illegal play, wide (ref)
  09 FINAL    the opening incident again, cylinders visible: CONTACT != AUTOMATIC FOUL     legal play, camera A
  10 END      That's Basketball IQ + E2A logo (the B2B CTA C_clubShort is burned on after) legal play, slow orbit
Plays tactical/plays/cyl-{legal,illegal,stance}.json (tactical/specs/_gen-cylinder.py), contacts measured by
scripts/qc-cylinder.mts (contacts-*.json). Narration: ONE Nathaniel take (tactical/episodes/cylinder/_voice-cylinder.py).
  python3 tactical/episodes/_gen-cylinder.py --mode A|B|C --out props.json"""
import argparse, json, math, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
CY = os.path.join(D, "cylinder")
PL = {k: json.load(open(os.path.join(T, "tactical", "plays", f"cyl-{k}.json"))) for k in ("legal", "illegal", "stance")}
PLAYS = {"L": PL["legal"], "I": PL["illegal"], "S": PL["stance"]}
CT = {k: json.load(open(os.path.join(CY, f"contacts-{k}.json"))) for k in ("legal", "illegal")}
assert CT["legal"]["pass"] and CT["illegal"]["pass"], "rules / contact audit must PASS before an edit is built"
MK = PL["legal"]["marks"]
GOLD, RED, WHITE = "#D9B45A", "#E5483A", "#F4F1EA"
r3 = lambda x: round(x, 3)
PI = math.pi

HOOK = {"A": [("hook1", "He hit the floor. No whistle."), ("hook2", "Here's what the ref saw.")],
        "B": [("altB", "HOW was that not a foul? Watch this.")],
        "C": [("altC", "Think every collision is a foul? This rule changes everything.")]}
BODY = [("cyl", "Every player owns an invisible space: the CYLINDER."),
        ("bounds", "In front, the palms. Behind, his backside. On the sides, the arms and legs."),
        ("up", "And it goes straight up."),
        ("set", "This defender is set: facing the attacker, both feet on the floor."),
        ("jump", "Then he jumps STRAIGHT UP, inside his cylinder."),
        ("cause", "The attacker leaves his space and creates the contact. No foul on the defender."),
        ("now", "Now, same drive. But this time, the defender leans out and swipes the shooter's arm."),
        ("foul", "He left his cylinder and caused the contact. FOUL."),
        ("close", "So next time there's contact, don't just watch the fall. Watch the position, and who caused it."),
        ("iq", "That's Basketball IQ.")]
norm = lambda s: "".join(c for c in s.lower() if c.isalnum())


def sub_groups(lines):
    """subtitles one sentence / clause at a time (lower density; ':' also breaks)"""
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
    """orbit yaw that puts the camera on the (dx, dy) side of its target (camera3d: back(yaw) = (-sin, cos))"""
    return round(math.degrees(math.atan2(-dx, dy)), 2)


orb = lambda tg, dist, pitch, yaw, fov=40: {"type": "orbit", "target": [r3(v) for v in tg], "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
key = lambda at, rig, ease=None: {"at": r3(at), "rig": rig, **({"ease": ease} if ease else {})}
# cameras (one visual idea each; the court never flips between the two matched examples)
C_X = (0.27, 4.45, 1.05)                                   # the action centre (between the two players at the contact)
CAM_A = orb(C_X, 8.6, 72, yaw_from(1.0, 0.85), 40)        # 01/09 incident: 3/4 from the attacker's back-right
CAM_A2 = orb(C_X, 7.6, 74, yaw_from(1.0, 0.75), 40)       # slow dolly-in on the hook
CAM_B = orb((0.26, 4.25, 1.35), 6.2, 82, yaw_from(1, 0), 40)        # 02 freeze: side, eye level
CAM_C0 = orb((0.25, 3.95, 1.05), 5.4, 70, yaw_from(1.0, 1.25), 40)  # 03 stance: elevated 3/4 front, slow orbit
CAM_C1 = orb((0.25, 3.95, 1.1), 5.2, 72, yaw_from(1.0, 0.55), 40)
CAM_C2 = orb((0.25, 3.95, 1.4), 5.9, 76, yaw_from(1.0, 0.35), 42)   # pulls back as the arms go up (space above)
CAM_SET = orb((0.27, 4.75, 0.9), 8.2, 66, yaw_from(1.0, 0.6), 40)   # 04 set: the retreat and the stance
CAM_D = orb((0.25, 4.4, 1.2), 6.8, 83, yaw_from(1, 0), 40)          # 05/07 side profile (diagnostic angle)
CAM_D2 = orb((0.25, 4.3, 1.3), 6.0, 83, yaw_from(1, 0), 40)
CAM_E = orb((0.25, 4.55, 1.25), 6.4, 78, yaw_from(1.0, 0.35), 40)   # 06 replay: closer, a little in front
CAM_REF = orb((1.25, 2.2, 1.1), 10.0, 70, yaw_from(-0.2, 1.0), 42)   # 08 wide down the lane: players + referee
CAM_END0 = orb((0.3, 4.4, 1.0), 8.0, 70, yaw_from(1.0, 0.6), 42)
CAM_END1 = orb((0.3, 4.3, 1.1), 9.0, 66, yaw_from(1.0, -0.1), 42)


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
    we = lambda k, t: next(w for w in W[k] if norm(w["text"]) == norm(t))["end"]
    hk = [k for k, _ in HOOK[mode]]
    t_end = r3(e0("iq") + 3.2)
    cuts = {"hook": 0.0,
            "replay": (s0("hook2") - 0.1) if mode == "A" else (e0(hk[-1]) + 0.12),
            "bounds": s0("bounds") - 0.15, "set": s0("set") - 0.2, "vert": s0("jump") - 0.35, "cause": s0("cause") - 0.12,
            "illegal": s0("now") - 0.25, "foul": s0("foul") - 0.12, "final": s0("close") - 0.2, "end": s0("iq") - 0.25}
    order = list(cuts)
    dur = {k: r3((cuts[order[j + 1]] if j + 1 < len(order) else t_end) - cuts[k]) for j, k in enumerate(order)}
    L = lambda t, sh: r3(t - cuts[sh])
    shots = []

    def add(sid, name, play, remap, camera, ov3, screen):
        shots.append({"id": sid, "name": name, "at": r3(cuts[sid]), "play": play, "remap": [[r3(a), r3(b)] for a, b in remap],
                      "camera": camera, "ov3": ov3, "screen": screen})

    cyl = lambda pl, fr, to, role="defender", **k: {"type": "cylinder", "player": pl, "role": role, "from": r3(fr), "to": r3(to), **k}
    contact = lambda at, tone, fr, to: {"type": "contact", "at": at, "tone": tone, "from": r3(fr), "to": r3(to), "fin": 0.0}
    chip = lambda text, tone, fr, to, y=330, size=64: {"type": "chip", "text": text, "tone": tone, "align": "center", "size": size, "y": y, "from": r3(fr), "to": r3(to)}
    title = lambda lines_, gold, fr, to, y=300, size=96: {"type": "title", "lines": lines_, "gold": gold, "reveal": "mask", "from": r3(fr), "to": r3(to), "y": y, "size": size}
    cL, cI = CT["legal"], CT["illegal"]
    P_TOUCH = cL["body"]["t"]          # chest meets chest (the decisive legal contact)
    P_HIT = cI["contact"]["t"]         # the hand on the shooting forearm
    O1_TAKE = {"at": [0.36, 5.13], "heading": -PI / 2}   # the attacker's vertical space when he left the floor (spec)

    # 01 HOOK: the bump at full speed, a short slow-down on the contact, the fall at full speed; NO FOUL?! ------------
    d = dur["hook"]
    if mode == "A":
        t_c = 0.75                                   # contact during "He hit"
    else:
        t_c = 0.85
    p0 = P_TOUCH - t_c                               # 1x until 0.1 s before the touch
    rm = [[0, p0], [t_c - 0.1, P_TOUCH - 0.1], [t_c + 0.75, P_TOUCH + 0.2], [t_c + 1.45, 2.95], [d, min(3.6, 2.95 + (d - t_c - 1.45) * 0.6)]]
    nf = (ws("hook1", "No") - 0.05) if mode == "A" else (ws(hk[0], "not") - 0.1)
    add("hook", "01 HOOK: drive, airborne bump into the vertical defender, he hits the floor, no whistle -> NO FOUL?!", "L", rm,
        [key(0, CAM_A), key(d, CAM_A2, "inOut")], [],
        [chip("NO FOUL?!", "red", nf, d + 0.1, 330, 84)])

    # 02 REPLAY: rewind, near-freeze on the instant the chests meet, orbit to the side, the cylinder builds -------------
    d = dur["replay"]
    t_inv = L(ws("cyl", "invisible"), "replay") if True else 0
    t_cyl = L(ws("cyl", "CYLINDER."), "replay")
    rm = [[0, 2.9], [0.3, P_TOUCH - 0.06], [d, P_TOUCH - 0.01]]
    add("replay", "02 REPLAY: rewind to the contact, near-freeze, orbit to the side profile, X1's cylinder reveals (floor contour -> lines -> side + top)", "L", rm,
        [key(0, CAM_A2), key(0.35, CAM_A2), key(min(d, 2.6), CAM_B, "inOut"), key(d, orb((0.26, 4.25, 1.35), 5.8, 82, yaw_from(1, -0.08), 40), "inOut")],
        [cyl("X1", max(0.4, t_inv - 0.25), d + 0.3, statesAge=[[0, "REVEALING"], [max(0.4, t_cyl - t_inv + 0.3), "LEGAL_VERTICALITY"]], reveal=max(1.0, t_cyl - t_inv + 0.2), fin=0.0)],
        [{"type": "rewind", "from": 0.0, "to": 0.3}, {"type": "freeze", "label": "REPLAY", "from": 0.3, "to": r3(min(d, t_inv))},
         title(["THE CYLINDER"], [0], t_cyl - 0.1, d, 300, 100)])

    # 03 BOUNDS: clean stance, one label at a time; the arms go up on "straight up" -----------------------------------
    d = dur["bounds"]
    t_pa, t_ba, t_si, t_up = (L(ws("bounds", "palms."), "bounds"), L(ws("bounds", "backside."), "bounds"),
                              L(ws("bounds", "sides,"), "bounds"), L(ws("up", "straight"), "bounds"))
    sm = PL["stance"]["marks"]
    rm = [[0, 0.3], [t_up - 0.55, 0.3 + (t_up - 0.55) * 0.62], [t_up + 0.15, sm["armsUp"]], [d, sm["armsUp"] + (d - t_up - 0.15) * 0.8]]
    add("bounds", "03 BOUNDS: legal guarding stance; FRONT palms / BACK backside / SIDES arms+legs / ABOVE: arms straight up inside the cylinder", "S", rm,
        [key(0, CAM_C0), key(t_up - 0.3, CAM_C1, "inOut"), key(d, CAM_C2, "inOut")],
        [cyl("X1", 0.0, d + 0.2, statesAge=[[0, "NEUTRAL"], [t_up, "CONTACT_ANALYSIS"]], fin=0.0)],
        [chip("FRONT · PALMS", "gold", t_pa - 0.25, t_ba - 0.3), chip("BACK · BACKSIDE", "gold", t_ba - 0.25, t_si - 0.3),
         chip("SIDES · ARMS & LEGS", "gold", t_si - 0.25, t_up - 0.6), chip("ABOVE · STRAIGHT UP", "gold", t_up - 0.2, d + 0.1)])

    # 04 SET: the retreat (real speed) and the set stance: FACING + BOTH FEET DOWN --------------------------------------
    d = dur["set"]
    t_set, t_fa, t_bo = L(ws("set", "set:"), "set"), L(ws("set", "facing"), "set"), L(ws("set", "both"), "set")
    xs = MK["xSet"]
    rm = [[0, max(0.0, xs - t_set - 0.1)], [t_set + 0.1, xs], [d, MK["choice"] - 0.06]]
    add("set", "04 SET: X1 retreats in four shuffle steps and is set (both feet down, facing the driver) well before the contact", "L", rm,
        [key(0, CAM_SET), key(d, orb((0.27, 4.6, 0.95), 7.6, 70, yaw_from(1.0, 0.45), 40), "inOut")],
        [cyl("X1", t_set - 0.1, d + 0.3, statesAge=[[0, "REVEALING"], [0.7, "NEUTRAL"]], reveal=0.6, fin=0.0)],
        [chip("FACING ✓", "gold", t_fa - 0.1, t_bo - 0.15, 330), chip("BOTH FEET DOWN ✓", "gold", t_bo - 0.1, d + 0.1, 330),
         {"type": "micro", "text": "LEGAL GUARDING POSITION · FIBA ART. 33.3", "y": 420, "from": r3(t_fa - 0.1), "to": r3(d + 0.1)}])

    # 05 VERTICAL: side profile; load, straight up (on "STRAIGHT UP"), the chests meet, gold marker --------------------
    d = dur["vert"]
    t_su = L(ws("jump", "STRAIGHT"), "vert")
    t_in = L(ws("jump", "inside"), "vert")
    take = MK["xTake"]
    # take-off lands on "STRAIGHT", the touch on "inside"
    rm = [[0, MK["choice"] - 0.06], [t_su - 0.05, take], [t_in, P_TOUCH], [d, P_TOUCH + 0.12 + 0.25 * max(0, d - t_in) / 1.0 * 0.5]]
    add("vert", "05 VERTICAL: side profile, load + vertical take-off on 'STRAIGHT UP', arms vertical, the airborne attacker's chest meets X1's chest on 'inside'", "L", rm,
        [key(0, CAM_D), key(d, CAM_D2, "inOut")],
        [cyl("X1", 0.0, d + 0.3, states=[[0, "NEUTRAL"], [take, "LEGAL_VERTICALITY"]], fin=0.0),
         contact(cL["body"]["at"], "gold", t_in - 0.02, d + 0.3)],
        [chip("STRAIGHT UP", "gold", t_su - 0.1, t_in - 0.1, 330, 76), chip("LEGAL VERTICALITY", "gold", t_in, d + 0.1, 330, 70)])

    # 06 CAUSE: replay, closer; the attacker's take-off cylinder stays where he left the floor -> NO DEFENSIVE FOUL -----
    d = dur["cause"]
    t_le, t_cr, t_no = L(ws("cause", "leaves"), "cause"), L(ws("cause", "creates"), "cause"), L(ws("cause", "No"), "cause")
    rm = [[0, MK["takeoff"] - 0.12], [t_cr + 0.2, P_TOUCH + 0.02], [t_no, P_TOUCH + 0.3], [d, 3.0]]
    add("cause", "06 CAUSE: replay closer; O1's own cylinder left at his take-off spot (he flew out of it into X1's), contact marker -> NO DEFENSIVE FOUL", "L", rm,
        [key(0, CAM_E), key(d, orb((0.25, 4.6, 1.0), 7.0, 76, yaw_from(1.0, 0.45), 40), "inOut")],
        [cyl("X1", 0.0, d + 0.3, state="LEGAL_VERTICALITY", fin=0.0),
         cyl("O1", t_le - 0.3, d + 0.3, role="withBall", fixed=O1_TAKE, statesAge=[[0, "REVEALING"], [0.7, "NEUTRAL"]], reveal=0.6, fin=0.0),
         contact(cL["body"]["at"], "gold", t_cr + 0.15, d + 0.3)],
        [chip("ATTACKER LEFT HIS SPACE", "white", t_le - 0.1, t_no - 0.2, 330, 62),
         chip("NO DEFENSIVE FOUL", "gold", t_no - 0.05, d + 0.1, 330, 76)])

    # 07 ILLEGAL: same drive, same side camera; the lean, the hand on the shooting forearm on "swipes" -----------------
    d = dur["illegal"]
    t_sa, t_le2, t_sw = L(ws("now", "same"), "illegal"), L(ws("now", "leans"), "illegal"), L(ws("now", "swipes"), "illegal")
    t_hit = t_sw + 0.12
    rm = [[0, 2.9], [0.3, 1.0], [t_hit - 0.45, P_HIT - 0.3], [t_hit, P_HIT], [d, P_HIT + 0.12 + (d - t_hit) * 0.3]]
    rm = [p for p in rm if True]
    assert t_hit - 0.45 > 0.35, ("illegal: not enough lead-in", t_hit)
    # 1x from 1.0 to the slow window needs (P_HIT - 0.3 - 1.0) play s over (t_hit - 0.45 - 0.3) video s
    add("illegal", "07 ILLEGAL: rewind, same drive, same side camera; X1 leans out of his cylinder and his left hand hits O1's shooting forearm before the release", "I", rm,
        [key(0, CAM_D), key(d, CAM_D2, "inOut")],
        [cyl("X1", 0.25, d + 0.3, states=[[0, "NEUTRAL"], [P_HIT - 0.02, "ILLEGAL_CONTACT"]], fin=0.0),
         contact(cI["contact"]["at"], "red", t_hit - 0.02, d + 0.3)],
        [{"type": "rewind", "from": 0.0, "to": 0.3}, {"type": "stamp", "text": "SAME DRIVE", "tone": "white", "y": 262, "from": 0.3, "to": r3(t_le2 - 0.3)},
         chip("REACHING IN", "red", t_le2 - 0.1, d + 0.1, 330, 76)])

    # 08 FOUL: wide down the lane, the referee's fist goes up: ILLEGAL CONTACT / DEFENSIVE FOUL -------------------------
    d = dur["foul"]
    t_ca, t_fo = L(ws("foul", "caused"), "foul"), L(ws("foul", "FOUL."), "foul")
    rm = [[0, P_HIT + 0.12 + (dur["illegal"] - t_hit) * 0.3], [d, 3.55]]
    add("foul", "08 FOUL: wide shot with the lead referee on the baseline; red cylinder and marker stay; fist up -> ILLEGAL CONTACT, DEFENSIVE FOUL", "I", rm,
        [key(0, CAM_REF), key(d, orb((1.2, 2.3, 1.1), 9.2, 70, yaw_from(-0.25, 1.0), 42), "inOut")],
        [cyl("X1", 0.0, d + 0.2, state="ILLEGAL_CONTACT", fin=0.0)],
        [chip("ILLEGAL CONTACT", "red", t_ca - 0.1, t_fo - 0.15, 330, 70), {"type": "verdict", "text": "DEFENSIVE FOUL", "tone": "red", "y": 330, "from": r3(t_fo - 0.1), "to": r3(d + 0.1)}])

    # 09 FINAL: the opening incident again, opening camera, everything visible: CONTACT != AUTOMATIC FOUL ---------------
    d = dur["final"]
    t_fa2, t_po = L(ws("close", "fall."), "final"), L(ws("close", "position,"), "final")
    t_c9 = 1.4
    rm = [[0, P_TOUCH - 0.75], [t_c9, P_TOUCH], [t_c9 + 1.2, P_TOUCH + 0.3], [d, 3.2]]
    add("final", "09 FINAL: the opening incident from the opening camera with both cylinders + contact marker: CONTACT != AUTOMATIC FOUL", "L", rm,
        [key(0, CAM_A), key(d, CAM_A2, "inOut")],
        [cyl("X1", 0.0, d + 0.3, state="LEGAL_VERTICALITY", fin=0.0),
         cyl("O1", 0.0, d + 0.3, role="withBall", fixed=O1_TAKE, state="NEUTRAL", fin=0.0),
         contact(cL["body"]["at"], "gold", t_c9 - 0.02, d + 0.3)],
        [title(["CONTACT ≠", "AUTOMATIC FOUL"], [1], t_fa2 - 0.15, d, 290, 84)])

    # 10 END: That's Basketball IQ, slow orbit, logo; last ~2.8 s left clean (top) for the B2B CTA --------------------
    d = dur["end"]
    t_iq = L(ws("iq", "That's"), "end")
    rm = [[0, 3.2], [d, 4.2]]
    add("end", "10 END: That's Basketball IQ + E2A BASKETBALL IQ + logo; the B2B CTA (C_clubShort) is burned on by tools/apply_content_cta.py", "L", rm,
        [key(0, CAM_END0), key(d, CAM_END1, "inOut")],
        [cyl("X1", 0.0, 1.2, state="LEGAL_VERTICALITY", fin=0.0, fout=0.6)],
        [{"type": "scrim", "opacity": 0.58, "from": 0.0, "to": r3(d + 0.2)},
         title(["E2A", "BASKETBALL IQ"], [1], t_iq, d + 0.2, 760, 104),
         {"type": "logo", "from": r3(t_iq + 0.3), "to": r3(d + 0.2), "y": 1120, "width": 240}])

    kw = ["floor.", "whistle.", "ref", "foul?", "CYLINDER.", "palms.", "backside.", "sides,", "straight", "up.", "set:", "facing", "both",
          "STRAIGHT", "UP,", "leaves", "contact.", "No", "foul", "same", "leans", "swipes", "FOUL.", "position,", "caused", "IQ.", "collision"]
    ep = {"id": f"e2a-cylinder-principle-v1-{mode}", "title": "THE CYLINDER PRINCIPLE", "fps": 30, "voice": voice,
          "tail": r3(t_end - words[-1]["end"]), "autoSfx": False, "pinV2": True, "env": "cinema", "athleteRenderer": "v33",
          "words": words, "subtitleGroups": sub_groups(lines), "subtitleBlock": True, "subtitleCommas": True, "subtitleY": 1500,
          "keywords": kw, "gradeBottom": 0.3, "shots": shots, "plays": PLAYS}
    if music:
        ep["music"] = {"src": music, "volume": 1}
    return {"episode": ep}, {"duration": t_end, "cuts": {k: r3(v) for k, v in cuts.items()}, "dur": dur}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", default="A", choices=["A", "B", "C"])
    ap.add_argument("--voice")
    ap.add_argument("--music")
    a = ap.parse_args()
    words = json.load(open(os.path.join(CY, f"cylinder-{a.mode}.words.json")))
    props, meta = build(words, a.voice or f"cylinder/mix-{a.mode}.wav", a.music, a.mode)
    json.dump(props, open(a.out, "w"))
    print(json.dumps(meta, indent=0))
