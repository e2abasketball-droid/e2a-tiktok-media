#!/usr/bin/env python3
"""E2A - TWO SCREENS. THREE WAYS TO SCORE. V2 (owner brief 2026-12-03 10:52Z: retention + visual impact upgrade).

Same validated possessions as V1 (tactical/plays/tsfw-{cut,three,inside}.json, validator PASS, shared decision point
D = owner 4.00 s). The fourth read (extra pass) is GONE everywhere. ~28 s, one Nathaniel take (hooks A / B / C at the
end of the same take). Shots (anchored to the words):
  cold    COLD OPEN: follow-cam on O1 already dribbling, rapid rise to the zone, two screen pulses (X1 / X2 red rings)
  tease   scoring teaser: the read-3 finish at the rim (same cinematic rim camera as the payoff), no build-up shown
  promise rewind to the set, tactical master: "2 SCREENS" -> "3 WAYS TO SCORE" (number 3 big), screens plant w/ pulses
  setup   O1 attacks over both screens, X1 / X2 held, slow into the decision point (X3 + X5 spotlight)
  r1      BASELINE CUT: X3's coverage area collapses as he steps up, space behind him, cut, lane + focus on O3, finish
  q2/r2   rewind -> OPEN THREE: X3 / X5 stay home, shot window + space, cut to a behind-the-shooter release cam, swish
  q3/r3   rewind -> INSIDE PASS (climax): X5's area collapses, the paint opens, O5 dives, lane + focus, speed ramp on the
          lob, cut to the rim camera for the finish (the teaser shot, now explained)
  close   "Same play" (the set) / "Three different answers": three 0.4 s flashes of the three finishes, tabs light 1-2-3
  cta     follow line + logo; the picture returns to the cold-open composition (loop); content CTA burnt in later
Every claim on screen is gated by the validator truth windows.
  python3 tactical/episodes/_gen-tsfw-v2.py --out props.json --mode A|B|C [--words w] [--voice v] [--music m] [--cover]
"""
import argparse, importlib.util, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("gen_tsfw_v1", os.path.join(D, "_gen-tsfw.py"))
V1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V1)
from _e2a_space_reveal import SpaceReveal  # noqa: E402

(o, E, r3, inv, ptime, check_speed, ttl, chip, mk, lane, route, cov, space, glow, rewind, lock, stag, line_words, orb, key) = (
    V1.o, V1.E, V1.r3, V1.inv, V1.ptime, V1.check_speed, V1.ttl, V1.chip, V1.mk, V1.lane, V1.route, V1.cov, V1.space, V1.glow,
    V1.rewind, V1.lock, V1.stag, V1.line_words, V1.orb, V1.key)
GOLD, WHITE, RED, GREEN = V1.GOLD, V1.WHITE, V1.RED, V1.GREEN
BD = os.path.join(D, "tsfw")
VD = os.path.join(BD, "v2")
READS = {"C": "cut", "S": "three", "I": "inside"}
PLAYS = {k: V1.PLAYS[k] for k in READS}
PEND = {k: V1.PEND[k] for k in READS}
M, EV, DP, TRUTH = V1.M, V1.EV, V1.DP, V1.TRUTH
TABS = ["CUT", "THREE", "INSIDE"]

LINES_HOOK = {"A": [("hook", "This play makes zone defenses look USELESS."), ("promise", "Two screens. THREE ways to score.")],
              "B": [("hook", "Two screens can destroy an entire zone defense."), ("promise", "Three ways to score.")],
              "C": [("hook", "How do you stop this... without giving up an open shot?"), ("promise", "Two screens. THREE ways to score.")]}
BODY = [("setup", "Screen both top defenders... and attack the gap."),
        ("r1", "If the low defender steps up... cut BEHIND him. Easy finish."),
        ("q2", "But what if he stays home?"),
        ("r2", "That's a WIDE-OPEN three."),
        ("q3", "And if the MIDDLE defender steps out?"),
        ("r3", "Your screener dives STRAIGHT to the rim."),
        ("close", "Same play. Three different answers."),
        ("cta", "Follow for more European basketball.")]

follow = lambda who, dist, pitch, yaw, fov=42, z=1.0, w=0.5: {"type": "orbit", "target": {"follow": who, "z": z, "window": w},
                                                              "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
# cameras (engine coords: the action is on the owner's right = engine x < 0; basket at the top in every tactical shot)
CAM_COLD0 = follow("O1", 6.8, 66, 28, 44, 1.0)          # frame 0: O1 dribbling, big on screen, the zone behind him
CAM_COLD1 = orb([-0.6, 5.7], 14.0, 58, -6, 50)          # rise: both screens + X1 / X2 + O1
CAM_RIM = follow("O5", 6.6, 74, 12, 42, 1.5, 0.6)        # rim camera (teaser + read-3 finish)
CAM_SET = orb([0.8, 6.4], 16.2, 56, 0, 50)              # the 2-1-2 set, tight
CAM_SETUP = orb([-0.4, 6.4], 15.4, 57, -6, 50)          # O1 over both screens
CAM_DP = orb([-2.0, 5.1], 15.6, 57, -8, 50)             # TACTICAL MASTER at the decision point (all reads start here)
CAM_R1 = orb([-2.8, 4.4], 13.4, 56, -12, 50)            # X3 step-up, baseline, O3
CAM_R1B = orb([-2.3, 3.4], 11.8, 55, -14, 50)           # the finish
CAM_R2 = orb([-2.8, 6.0], 13.2, 54, -16, 50)            # shooting window
CAM_SHOT = follow("O1", 6.2, 70, 38, 46, 1.6, 0.6)      # behind the shooter, the rim up-screen
CAM_R3 = orb([-1.7, 4.8], 14.2, 57, -8, 50)             # X5, the paint, O5
CAM_R3B = orb([-1.0, 3.8], 12.6, 56, -6, 50)


def relax(rm, dd, cap=1.2):
    """word-anchored remaps can ask the play to run too fast when the VO is quick: push an anchor later (never past the
    shot end) until every segment is <= cap; the last anchor's play time is pulled back if needed (never cut the end early)"""
    rm = [list(x) for x in rm]
    for i in range(1, len(rm)):
        a, pa = rm[i - 1]
        b, pb = rm[i]
        if pb > pa and b > a and (pb - pa) / (b - a) > cap:
            rm[i][0] = r3(min(max(b, a + (pb - pa) / cap), dd if i == len(rm) - 1 else max(b, rm[i + 1][0] - 0.05)))
            b = rm[i][0]
            if (pb - pa) / max(b - a, 1e-3) > cap:
                rm[i][1] = r3(pa + (b - a) * cap)
    return rm


def gate(play, name, remap, fr, to):
    return V1.gate(play, name, remap, fr, to)


def sub_groups(lines, cap=4):
    """short subtitle groups: one cue per sentence, split into chunks of <= cap words"""
    out = []
    for _, t in lines:
        n = 0
        for w in t.split():
            n += 1
            if w[-1] in ".?!" or w.endswith("...") or n == cap:
                out.append(n)
                n = 0
        if n:
            out.append(n)
    return out


ripple = lambda who, fr, to, col=GOLD, r=1.7: {"type": "ripple", "player": who, "color": col, "r": r, "rings": 2, "period": 0.5, "from": r3(fr), "to": r3(to)}
focus = lambda who, fr, to, s=0.42: {"type": "focus", "player": who, "r": 0.34, "strength": s, "from": r3(fr), "to": r3(to)}
punch = lambda fr, amt=0.035: {"type": "punch", "amount": amt, "from": r3(fr), "to": r3(fr + 0.3)}
flash = lambda fr, s=0.22: {"type": "flash", "color": "#FFE7A8", "strength": s, "from": r3(fr), "to": r3(fr + 0.25)}
big = lambda lines, gold, fr, to, y=300, size=120: {**ttl(lines, gold, fr, to, y, size), "noOut": False}
reads = lambda keys, fr, to, y=228, size=46: {"type": "reads", "labels": TABS, "keys": [[r3(a), n] for a, n in keys], "y": y, "size": size,
                                              "from": r3(fr), "to": r3(to), "fadeIn": False, "fadeOut": False}
area = lambda who, fr, to: cov(fr, to, mode="active", only=[who], active=[who], base=o(DP), vulnerable=[who])


# owner V2: on-screen typography only for ZONE DEFENSE, 2 SCREENS, 3 WAYS TO SCORE, CUT BEHIND, OPEN THREE, ATTACK THE PAINT (+ tabs, SCREEN tags)
def build(words, voice, music, env, lines, mode):
    W = line_words(words, lines)
    s0 = lambda k: W[k][0]["start"]
    t_end = r3(W["cta"][-1]["end"] + 2.6)
    fr30 = lambda x: round(round(x * 30) / 30, 4)
    order = [k for k, _ in lines]
    cuts = {order[0]: 0.0}
    for k in order[1:]:
        cuts[k] = fr30(s0(k) - 0.1)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda line, i: W[line][i]["start"] - cuts[line]
    shots, rep, sfx = [], {}, []

    def put(sid, name, at, dd, play, rm, cam, ov3, screen, tabs=None):
        rm = relax([[r3(a), r3(b)] for a, b in rm], dd)
        check_speed(rm, sid)
        assert all(0 <= b <= PEND[play] for _, b in rm), (sid, rm)
        if tabs is not None:
            screen = screen + [reads(tabs, 0.0, dd + 0.05)]
        shots.append({"id": sid, "name": name, "at": r3(at), "play": play, "remap": rm, "camera": cam, "ov3": ov3, "screen": screen, "_dur": r3(dd)})
        return rm

    def rw_shot(sid, at, frm_play, frm_t, to_t, cam):
        """0.3 s tactical rewind of the play just shown (camera held), back to <= the decision point"""
        RW = 0.3
        assert to_t <= o(DP) + 1e-6
        sfx.append(("rewind", at))
        return put(sid, "REWIND of the play just shown (same possession, other outcome)", at, RW, frm_play,
                   [[0, min(PEND[frm_play], frm_t)], [RW, to_t]], [key(0, cam)], [], [rewind()], tabs=[[0.0, -1]])

    # =============================================================================== 01 COLD OPEN (hook line)
    d_h = dur["hook"]
    d_tease = 0.8 if d_h > 2.2 else 0.6
    d_cold = r3(d_h - d_tease)
    e0 = o(1.6)      # O1 passes the screens at ~1.0 s / ~1.7 s (owner: zone reveal + pulses 0.65-1.5 s)
    t_cut0 = round(min(0.65, d_cold * 0.3) * 30) / 30
    put("cold", "01a COLD OPEN: tight follow-cam on O1 already dribbling, narration from frame 0", 0.0, t_cut0, "C",
        [[0, e0], [t_cut0, e0 + t_cut0]], [key(0, CAM_COLD0)], [mk("O1", 0.0, t_cut0 + 0.1)], [], tabs=None)
    d_c2 = r3(d_cold - t_cut0)
    CAM_COLD1W = orb([1.3, 6.0], 15.2, 58, 0, 50)
    rm = put("cold_zone", "01b ZONE REVEAL (hard cut): the 2-1-2 + both screens; two screen pulses with red on X1 / X2", t_cut0, d_c2, "C",
             [[0, e0 + t_cut0], [d_c2, e0 + t_cut0 + d_c2]], [key(0, CAM_COLD1W), key(d_c2, CAM_COLD1, "inOut")],
             [mk("O1", 0.0, d_c2 + 0.1)], [punch(0.0, 0.025)], tabs=None)
    # pulses where O1 actually passes each screen (closest approach) -> rhythmic double hit
    p1 = inv(rm, min(max(o(2.62), rm[0][1]), rm[-1][1]))
    p2 = inv(rm, min(max(o(3.30), rm[0][1]), rm[-1][1]))
    for n, (scr, vs, t) in enumerate([("O2", "X1", p1), ("O5", "X2", p2)]):
        t = max(0.1, min(t, d_c2 - 0.25))
        shots[-1]["ov3"] += [ripple(scr, t, t + 0.6), lock(vs, t, d_c2 + 0.1, RED, 0.8)]
        shots[-1]["screen"].append(punch(t, 0.03))
        sfx.append(("screen", t_cut0 + t))
    shots[-1]["screen"].append(chip("ZONE DEFENSE", 0.05, d_c2, "gold", 330, 64))

    # =============================================================================== 02 TEASER (read-3 finish, no build-up)
    Mi, Ei = M["I"], EV["I"]
    t_at = d_cold
    rm = put("tease", "02 TEASER: the read-3 finish at the rim (cinematic), no build-up shown", t_at, d_tease, "I",
             [[0, o(Mi["lay"] - 0.35)], [d_tease, o(Mi["make"]) + 0.05]], [key(0, CAM_RIM)], [], [])
    tm = inv(rm, o(Mi["make"]))
    shots[-1]["ov3"].append(glow(tm, d_tease + 0.1))
    shots[-1]["screen"].append(flash(max(0.0, tm - 0.05), 0.2))
    sfx.append(("hit", t_at + tm))

    # =============================================================================== 03 PROMISE (rewind to the set)
    d = dur["promise"]
    pw = W["promise"]
    i3 = next(i for i, w in enumerate(pw) if w["text"].strip(".,!?").upper() == "THREE")
    t3 = L("promise", i3)
    has_two = pw[0]["text"].strip(".,").upper() == "TWO"
    # screens plant (owner 1.95) under "screens" (A / C) or right away (B)
    t_plant = L("promise", 1) + 0.1 if has_two else 0.45
    st = o(1.95) - t_plant * 0.95
    rm = put("promise", "03 PROMISE: rewind to the set, tactical master; screens plant with pulses; 2 SCREENS -> 3 WAYS TO SCORE",
             cuts["promise"], d, "C", [[0, st], [d, st + d * 0.95]],
             [key(0, CAM_SET), key(d, CAM_SETUP, "inOut")],
             [stag("O2", "X1", 1, "SCREEN", o(1.95), t_plant - 0.05, d + 0.2, (1.3, 0.6)), stag("O5", "X2", 2, "SCREEN", o(1.95), t_plant + 0.15, d + 0.2, (-1.4, 0.7)),
              ripple("O2", t_plant - 0.05, t_plant + 0.55), ripple("O5", t_plant + 0.15, t_plant + 0.75)],
             [rewind()] + ([chip("2 SCREENS", t_plant - 0.15, t3 - 0.1, "gold", 330, 84)] if has_two else []) +
             [big(["3 WAYS", "TO SCORE"], [0], t3 - 0.05, d, 345, 128)],
             tabs=[[0.0, -1], [t3 + 0.05, 0], [t3 + 0.2, 1], [t3 + 0.35, 2], [t3 + 0.55, -1]])
    sfx += [("rewind", cuts["promise"]), ("screen", cuts["promise"] + t_plant - 0.05), ("screen", cuts["promise"] + t_plant + 0.15),
            ("tab", cuts["promise"] + t3 + 0.05)]
    e_pr = rm[-1][1]

    # =============================================================================== 04 SETUP
    d = dur["setup"]
    t_gap = L("setup", 5)
    mid = min(o(3.3), e_pr + 1.1 * (d - 0.9))
    rm = put("setup", "04 SETUP: O1 attacks over both screens; X1 / X2 held; slow into the decision point, X3 + X5 spotlight",
             cuts["setup"], d, "C", [[0, e_pr], [d - 0.9, mid], [d, o(DP)]],
             [key(0, CAM_SETUP), key(d, CAM_DP, "inOut")],
             [stag("O2", "X1", 1, "SCREEN", o(1.95), 0.0, d * 0.6, (1.3, 0.6)), stag("O5", "X2", 2, "SCREEN", o(1.95), 0.0, d * 0.7, (-1.4, 0.7)),
              mk("O1", 0.0, d + 0.1), route("O1", o(2.1), o(4.9), 0.05, d - 0.5, GOLD, 0.13)],
             [], tabs=[[0.0, -1]])
    a1, b1 = gate("C", "x1_held", rm, 0.0, d)
    a2, b2 = gate("C", "x2_held", rm, 0.0, d)
    shots[-1]["ov3"] += [lock("X1", a1, min(b1, d * 0.7), WHITE, 0.8), lock("X2", a2, min(b2, d * 0.8), WHITE, 0.8),
                         lock("X3", d - 0.55, d + 0.1, GOLD, 0.95), lock("X5", d - 0.55, d + 0.1, GOLD, 0.95)]

    # =============================================================================== 05 READ 1 BASELINE CUT
    d = dur["r1"]
    Mc, Ec = M["C"], EV["C"]
    t_up, t_cut, t_easy = L("r1", 5), L("r1", 6), L("r1", 9)
    rm = put("r1", "05 READ 1 BASELINE CUT (reference): X3's area collapses as he steps up, space behind him, cut, lane + focus, finish",
             cuts["r1"], d, "C",
             [[0, o(DP)], [t_up, o(Ec["X3 steps up"] + 0.12)], [t_cut, o(Ec["O3 cuts"] + 0.2)], [t_easy, o(Mc["catch2"] + 0.12)],
              [d, min(PEND["C"], o(Mc["make"] + 0.25))]],
             [key(0, CAM_DP), key(t_up, CAM_R1, "inOut"), key(d, CAM_R1B, "inOut")],
             [], [chip("CUT BEHIND", t_cut - 0.05, t_easy + 0.3, "gold")], tabs=[[0.0, -1], [t_easy, 0]])
    ev = {"DEFENDER_HELP_COMMIT": o(Ec["X3 steps up"]), "BASELINE_CUT_START": o(Ec["O3 cuts"]), "PASSING_LANE_OPEN": o(Mc["rel"] - 0.15),
          "HIGH_LOW_PASS_RELEASE": o(Mc["rel"]), "CUTTER_CATCH": o(Mc["catch2"])}
    sr = SpaceReveal(os.path.join(BD, "tsfw-cut.frames.json"), ev, helper="X3", cutter="O3", passer="O1")
    to_shot = lambda et_: inv(rm, min(max(et_, rm[0][1]), rm[-1][1]))
    t_sp = to_shot(sr.t_space)
    shots[-1]["ov3"] += sr.items(to_shot) + [area("X3", 0.0, t_sp + 0.3), glow(to_shot(o(Mc["make"])), d + 0.1)]
    shots[-1]["screen"] += [focus("O3", to_shot(o(Mc["rel"] - 0.15)), to_shot(o(Mc["catch2"])) + 0.1)]
    rep["r1_space"] = sr.report
    gate("C", "x3_out", rm, t_up, t_easy)
    gate("C", "baseline_open", rm, t_up, t_easy)
    sfx += [("reveal", cuts["r1"] + t_sp), ("tab", cuts["r1"] + t_easy)]

    # =============================================================================== 06 Q2 (rewind) + 07 READ 2 OPEN THREE
    d = dur["q2"]
    Ms, Es = M["S"], EV["S"]
    rw_shot("q2_rw", cuts["q2"], "C", o(Mc["make"] + 0.25), o(DP - 0.75), CAM_R1B)
    dq = d - 0.3
    rm = put("q2", "06 Q2: same decision point, play THREE; X3 spotlight, STAYS HOME?", cuts["q2"] + 0.3, dq, "S",
             [[0, o(DP - 0.75)], [dq, o(DP - 0.75) + dq * 0.6]], [key(0, CAM_DP)],
             [lock("X3", 0.05, dq + 0.1, GOLD, 0.95), area("X3", 0.05, dq + 0.1)], [],
             tabs=[[0.0, -1]])
    e_q2 = rm[-1][1]
    d = dur["r2"]
    t_wide, t_three = L("r2", 2), L("r2", 3)
    # release lands on "WIDE-OPEN", the make on "three" + a beat; the release is shown from behind the shooter
    rel = o(Ms["shot"])
    rm_a = [[0, e_q2], [t_wide, rel]]
    if (rel - e_q2) / t_wide > 1.25:
        rm_a = [[0, e_q2], [t_wide, min(rel, e_q2 + 1.2 * t_wide)]]
    rm = put("r2", "07 READ 2 OPEN THREE: X3 / X5 stay home, shot window + space around O1 (behind the line)", cuts["r2"], t_wide, "S", rm_a,
             [key(0, CAM_DP), key(t_wide, CAM_R2, "inOut")],
             [lock("X3", 0.0, t_wide + 0.1, WHITE, 0.85), lock("X5", 0.0, t_wide + 0.1, WHITE, 0.85),
              {"type": "shotWindow", "shooter": "O1", "t0": r3(o(Ms["shot"] - 1.0)), "t1": r3(rel), "defender": "X2", "from": 0.0, "to": r3(t_wide + 0.1)}],
             [chip("OPEN THREE", 0.1, t_wide + 0.2, "gold")], tabs=[[0.0, -1]])
    w0, w1 = gate("S", "o1_open", rm, 0.0, t_wide)
    shots[-1]["ov3"].append(space(V1.SPOT, w0, t_wide + 0.1, 1.35, GREEN))
    gate("S", "x3_home", rm, 0.0, t_wide)
    sfx.append(("reveal", cuts["r2"] + w0))
    d2 = d - t_wide
    e_r = rm[-1][1]
    rm = put("r2_shot", "07b READ 2: the release from behind the shooter, ball flight, swish", cuts["r2"] + t_wide, d2, "S",
             [[0, e_r], [d2, min(PEND["S"], max(o(Ms["make"]) + 0.25, e_r + d2 * 0.9))]], [key(0, CAM_SHOT)], [], [], tabs=[[0.0, -1], [max(0.05, t_three - t_wide), 1]])
    tm2 = inv(rm, min(o(Ms["make"]), rm[-1][1]))
    shots[-1]["ov3"].append(glow(tm2, d2 + 0.1))
    shots[-1]["screen"].append(flash(max(0.0, tm2 - 0.05), 0.16))
    sfx += [("tab", cuts["r2"] + max(t_wide + 0.05, t_three)), ("hit", cuts["r2"] + t_wide + tm2)]

    # =============================================================================== 08 Q3 (rewind) + 09 READ 3 INSIDE PASS (climax)
    d = dur["q3"]
    rw_shot("q3_rw", cuts["q3"], "S", min(PEND["S"], o(Ms["make"]) + 0.25), o(DP - 0.6), CAM_R2)
    dq = d - 0.3
    t_mid = L("q3", 3) - 0.3
    rm = put("q3", "08 Q3: same decision point, play INSIDE; X5's area (the paint) + spotlight; X5 starts out on 'steps out'",
             cuts["q3"] + 0.3, dq, "I", [[0, o(DP - 0.6)], [dq, min(o(DP + 0.35), o(DP - 0.6) + dq * 0.9)]],
             [key(0, CAM_DP), key(dq, CAM_R3, "inOut")],
             [lock("X5", max(0.05, t_mid), dq + 0.1, GOLD, 0.95), area("X5", 0.05, dq + 0.1)],
             [], tabs=[[0.0, -1]])
    e_q3 = rm[-1][1]
    d = dur["r3"]
    t_dives, t_rim = L("r3", 2), L("r3", 5)
    # speed ramp: normal to the release, slow (~0.55x) through the lob, then cut to the rim camera for catch -> finish
    t_rel = max(t_dives + 0.5, t_rim - 0.75)
    rm_a = [[0, e_q3], [t_dives, o(Ei["O5 dives"] + 0.2)], [t_rel, o(Mi["rel"])], [t_rim, o(Mi["rel"]) + (t_rim - t_rel) * 0.55]]
    rm = put("r3", "09 READ 3 INSIDE PASS (climax): X5 out, the paint opens (area collapses), O5 dives, lane + focus, slow lob",
             cuts["r3"], t_rim, "I", rm_a, [key(0, CAM_R3), key(t_rim, CAM_R3B, "inOut")],
             [], [chip("ATTACK THE PAINT", t_dives - 0.05, t_rim + 0.3, "gold")], tabs=[[0.0, -1]])
    ev = {"DEFENDER_HELP_COMMIT": o(Ei["X5 steps out"]), "BASELINE_CUT_START": o(Ei["O5 dives"]), "PASSING_LANE_OPEN": o(Mi["rel"] - 0.15),
          "HIGH_LOW_PASS_RELEASE": o(Mi["rel"]), "CUTTER_CATCH": o(Mi["catch2"])}
    sr = SpaceReveal(os.path.join(BD, "tsfw-inside.frames.json"), ev, helper="X5", cutter="O5", passer="O1", min_clear=1.2)
    to_shot = lambda et_: inv(rm, min(max(et_, rm[0][1]), rm[-1][1]))
    t_sp3 = to_shot(sr.t_space)
    shots[-1]["ov3"] += [x for x in sr.items(to_shot) if x["to"] > x["from"]] + [area("X5", 0.0, t_sp3 + 0.3)]
    shots[-1]["screen"] += [focus("O5", to_shot(o(Mi["rel"] - 0.2)), t_rim + 0.05, 0.45)]
    rep["r3_space"] = sr.report
    gate("I", "middle_open", rm, t_dives, t_rim)
    sfx.append(("reveal", cuts["r3"] + t_sp3))
    d3 = d - t_rim
    e_r = rm[-1][1]
    rm = put("r3_fin", "09b READ 3 FINISH: rim camera (the teaser shot), catch -> layup -> make, the strongest payoff", cuts["r3"] + t_rim, d3, "I",
             [[0, e_r], [d3, min(PEND["I"], max(o(Mi["make"]) + 0.3, e_r + d3 * 0.85))]], [key(0, CAM_RIM)], [], [],
             tabs=[[0.0, -1], [0.25, 2]])
    tm3 = inv(rm, min(o(Mi["make"]), rm[-1][1]))
    shots[-1]["ov3"].append(glow(tm3, d3 + 0.1))
    shots[-1]["screen"] += [flash(max(0.0, tm3 - 0.05), 0.3), punch(max(0.0, tm3 - 0.05), 0.04)]
    sfx += [("tab", cuts["r3"] + t_rim + 0.25), ("final", cuts["r3"] + t_rim + tm3)]

    # =============================================================================== 10 CLOSE: same play / three answers
    d = dur["close"]
    t_three_c = L("close", 2)
    rw_shot("close_rw", cuts["close"], "I", min(PEND["I"], o(Mi["make"]) + 0.3), o(1.7), CAM_R3B)
    d_same = r3(t_three_c - 0.3)
    put("close", "10 CLOSE: 'Same play' = the set with both screens", cuts["close"] + 0.3, d_same, "C",
        [[0, o(1.7)], [d_same, o(1.7) + d_same]], [key(0, CAM_SET)],
        [stag("O2", "X1", 1, "SCREEN", o(1.95), 0.0, d_same + 0.1, (1.3, 0.6)), stag("O5", "X2", 2, "SCREEN", o(1.95), 0.0, d_same + 0.1, (-1.4, 0.7))],
        [], tabs=[[0.0, -1]])
    flashes = [("C", o(Mc["make"]) - 0.25, CAM_R1B), ("S", o(Ms["make"]) - 0.25, CAM_R2), ("I", o(Mi["make"]) - 0.25, CAM_R3B)]
    seg = (d - t_three_c) / 3
    for n, (pl, et_, cam) in enumerate(flashes):
        at = cuts["close"] + t_three_c + n * seg
        put(f"close_{READS[pl]}", f"10 CLOSE flash {n + 1}/3: the {READS[pl]} finish", at, seg, pl,
            [[0, et_], [seg, min(PEND[pl], et_ + seg * 0.9)]], [key(0, cam)], [glow(0.0, seg + 0.05)],
            [chip(["CUT BEHIND", "OPEN THREE", "ATTACK THE PAINT"][n], 0.0, seg, "gold")],
            tabs=[[0.0, n if n < 2 else 2], [seg - 0.02, n if n < 2 else 2]] if n < 2 else [[0.0, 99]])
        sfx.append(("tab", at))

    # =============================================================================== 11 OUTRO (loop)
    d = dur["cta"]
    put("cta", "11 OUTRO: follow line + logo; the picture returns to the cold-open composition (loop); content CTA later",
        cuts["cta"], d, "C", [[0, o(1.2)], [d, o(1.2) + d * 0.3]], [key(0, CAM_SET), key(d, CAM_COLD0, "inOut")],
        [], [{"type": "scrim", "opacity": 0.25, "from": 0.0, "to": r3(d + 0.2)}, {"type": "logo", "from": 0.1, "to": r3(d), "y": 330, "width": 250}],
        tabs=[[0.0, 99]])

    # three-read tabs: unrevealed reads show "?"; one continuous strip (V1 logic, 3 tabs)
    revealed, allr = 0, []
    for sh in shots:
        new = []
        for it in sh["screen"]:
            if it.get("type") != "reads":
                new.append(it)
                continue
            if sh["id"] in ("promise", "q2_rw", "promise_rw") and revealed == 0:
                new.append({**it, "labels": ["?"] * 3})
                allr.append(new[-1])
                continue
            cuts_ = [it["from"]] + [a for a, n in it["keys"] if it["from"] < a < it["to"] and (3 if n == 99 else n + 1) > revealed] + [it["to"]]
            for a, b in zip(cuts_, cuts_[1:]):
                for k, n in it["keys"]:
                    if k <= a + 1e-6 and n >= 0:
                        revealed = max(revealed, 3 if n == 99 else n + 1)
                sg = {**it, "from": r3(a), "to": r3(b), "labels": TABS[:revealed] + ["?"] * (3 - revealed)}
                new.append(sg)
                allr.append(sg)
        sh["screen"] = new
    if allr:
        allr[0]["fadeIn"] = True
        allr[-1]["fadeOut"] = True
    for sh in shots:
        dd = sh.pop("_dur")
        for k in ("ov3", "screen"):
            sh[k] = [{**x, "from": r3(max(0.0, x["from"])), "to": r3(min(x["to"], dd))} for x in sh[k] if min(x["to"], dd) > max(0.0, x["from"])]
    for a, b in zip(shots, shots[1:]):
        assert b["at"] >= a["at"], (a["id"], b["id"])
    kw = ["USELESS.", "THREE", "Three", "gap.", "BEHIND", "home?", "WIDE-OPEN", "three.", "MIDDLE", "STRAIGHT", "rim.", "destroy",
          "stop", "open", "shot?", "answers."]
    ep = {"id": f"e2a-two-screens-three-ways-v2-{mode}", "title": "TWO SCREENS. THREE WAYS TO SCORE.", "fps": 30, "voice": voice,
          "tail": r3(t_end - words[-1]["end"]), "autoSfx": False, "pinV2": True, "env": env, "athleteRenderer": "v33", "words": words,
          "subtitleGroups": sub_groups(lines), "subtitleBlock": True, "subtitleCommas": True, "subtitleY": 1340,
          "keywords": kw, "gradeBottom": 0.3, "shots": shots, "plays": PLAYS}
    if music:
        ep["music"] = {"src": music, "volume": 1}
    return {"episode": ep}, {"duration": t_end, "cuts": cuts, "dur": dur, "shots": [[s["id"], s["at"]] for s in shots],
                             "sfx": [[k, r3(t)] for k, t in sorted(sfx, key=lambda x: x[1])], "report": rep}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", default="A", choices=["A", "B", "C"])
    ap.add_argument("--words")
    ap.add_argument("--voice")
    ap.add_argument("--music")
    ap.add_argument("--env", default="cinema")
    ap.add_argument("--hook-only", type=float, help="cut the episode after this many seconds (hook previews)")
    ap.add_argument("--cover", action="store_true")
    a = ap.parse_args()
    if a.cover:
        et_ = o(3.75)
        ws = [{"text": "TWO", "start": 0.0, "end": 0.4}]
        ep = {"id": "e2a-two-screens-three-ways-cover", "title": "2 SCREENS", "fps": 30, "voice": "tsfw/silence.wav", "tail": 2.6, "autoSfx": False,
              "pinV2": True, "env": a.env, "athleteRenderer": "v33", "words": ws, "subtitleGroups": [], "noSubtitles": True, "subtitleY": 2400,
              "gradeBottom": 0.3, "plays": {"C": PLAYS["C"]},
              "shots": [{"id": "cover", "name": "COVER: O1 coming off both screens, X1 / X2 held, the space behind X3", "at": 0.0, "play": "C",
                         "remap": [[0, et_], [3.0, et_ + 0.001]], "camera": [{"at": 0, "rig": orb([-0.2, 6.0], 17.6, 56, -4, 50)}],
                         "ov3": [stag("O2", "X1", 1, "SCREEN", o(1.95), 0.0, 3.0, (1.3, 0.6)), stag("O5", "X2", 2, "SCREEN", o(1.95), 0.0, 3.0, (-1.4, 0.7)),
                                 lock("X1", 0.0, 3.0, RED, 0.8), lock("X2", 0.0, 3.0, RED, 0.8), mk("O1", 0.0, 3.0), space(E((3.1, 2.1)), 0.0, 3.0, 1.1)],
                         "screen": [{**ttl(["2 SCREENS.", "3 ANSWERS."], [1], 0.0, 3.0, 250, 136), "noOut": False},
                                    {"type": "logo", "from": 0.0, "to": 3.0, "y": 1560, "width": 230}]}]}
        json.dump({"episode": ep}, open(a.out, "w"))
        print("cover props", a.out)
        sys.exit(0)
    lines = LINES_HOOK[a.mode] + BODY
    words = json.load(open(a.words or os.path.join(VD, f"tsfw2-{a.mode}.words.json")))
    props, meta = build(words, a.voice or f"tsfw2/voice-{a.mode}.wav", a.music, a.env, lines, a.mode)
    if a.hook_only is not None:
        ep = props["episode"]
        if a.hook_only <= 0:     # auto: the hook + promise, cut 0.45 s into the setup
            a.hook_only = r3(meta["cuts"]["setup"] + 0.45)
        ep["shots"] = [s for s in ep["shots"] if s["at"] < a.hook_only]
        ep["words"] = [w for w in ep["words"] if w["end"] <= a.hook_only - 0.05]
        ep["tail"] = r3(a.hook_only - ep["words"][-1]["end"])
        ep["id"] += "-hook"
        n, keep = len(ep["words"]), []
        for g in ep.get("subtitleGroups", []):
            if n <= 0:
                break
            keep.append(min(g, n)); n -= g
        ep["subtitleGroups"] = keep
        meta["duration"] = a.hook_only
    json.dump(props, open(a.out, "w"))
    print(json.dumps(meta, indent=0))
