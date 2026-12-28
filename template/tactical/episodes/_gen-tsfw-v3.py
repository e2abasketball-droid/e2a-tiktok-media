#!/usr/bin/env python3
"""E2A - TWO SCREENS. THREE WAYS TO SCORE. V3 (owner brief 2026-12-03 13:58Z: tactical clarity, natural movement, retention).

Plays: tactical/plays/tsfw3-{cut,three,inside}.json (tactical/specs/_gen-tsfw3.py; validator PASS incl. the V3 checks,
shared decision point D = owner 4.00). V3 change: O2 / O5 start DEEPER and move up to the top defenders; the edit shows
the whole construction once, on ONE stable elevated camera, then each read starts from the common decision point.
Information is sequential (identify -> defensive reaction -> space -> offensive decision -> pass/shot -> payoff), one
primary focal point at a time, intensity in waves (hook fast / explanation controlled / payoffs cinematic).
  cold/cold_zone/tease  V2 hook (O1 close, zone reveal with two screen pulses, read-3 rim teaser)
  promise   clean cut to the INITIAL ALIGNMENT (screeners deep, no screens yet): 2 SCREENS -> 3 WAYS TO SCORE
  watch     "Watch the two screeners": same camera, O2 / O5 identified in their deep spots
  setup     same camera: both screeners move up (trails), decelerate, plant (pulses, SCREEN tags), X1 / X2 held,
            O1 attacks only after the screens; camera eases to the decision-point master; X3 / X5 spotlight
  r1        X3 identified + his area -> X3 steps up -> space behind him -> O3 cuts (CUT BEHIND) -> lane -> pass -> finish
  q2/r2     0.35 s rewind -> X3 / X5 stay home -> shot window + space (OPEN THREE) -> release close-up -> swish
  q3/r3     0.35 s rewind -> X5 identified -> X5 steps out -> the paint opens -> O5 dives (trail, ATTACK THE PAINT) ->
            lane -> slow lob -> rim camera finish (strongest payoff)
  close     same play (the alignment) / three finishes, tabs 1-2-3
  cta       follow line + logo, short moving outro (content CTA burnt in after render)
  python3 tactical/episodes/_gen-tsfw-v3.py --out props.json --mode A|B [--words w] [--voice v] [--music m] [--part setup]
"""
import argparse, importlib.util, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
_spec = importlib.util.spec_from_file_location("gen_tsfw_v1", os.path.join(D, "_gen-tsfw.py"))
V1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V1)
from _e2a_space_reveal import SpaceReveal  # noqa: E402

BD = os.path.join(D, "tsfw")
VD = os.path.join(BD, "v3")
READS = {"C": "cut", "S": "three", "I": "inside"}
# --- V3 data: rebind the V1 module's globals to the tsfw3 plays so its gate()/helpers use them
V1.PLAYS = PLAYS = {k: json.load(open(os.path.join(T, "tactical", "plays", f"tsfw3-{r}.json"))) for k, r in READS.items()}
V1.VAL = VAL = {k: json.load(open(os.path.join(VD, "validation", f"tsfw3-{r}-validation.json"))) for k, r in READS.items()}
for _k, _v in VAL.items():
    assert _v["verdict"] == "PASS", (_k, _v["verdict"])
assert json.load(open(os.path.join(VD, "validation", "decision-point-state.json")))["verdict"] == "PASS"
CAN = {k: json.load(open(os.path.join(T, "tactical", "tsfw3", f"e2a_tsfw3-{r}.json"))) for k, r in READS.items()}
OFF = CAN["C"]["coordinates"]["engine_offset_s"]
assert OFF == V1.OFF
M = {k: c["timeline_owner_s"] for k, c in CAN.items()}
EV = {k: v["event_timeline_owner_s"] for k, v in VAL.items()}
DP = CAN["C"]["decision_point_owner_s"]
V1.TRUTH = TRUTH = {k: {n: [[a + OFF, b + OFF] for a, b in w] for n, w in v["truth_windows_owner_s"].items()} for k, v in VAL.items()}
V1.PEND = PEND = {k: p["duration"] for k, p in PLAYS.items()}
SPOT = [round(-CAN["C"]["spots"]["SPOT"][0], 3), CAN["C"]["spots"]["SPOT"][1]]
START = CAN["C"]["start"]
APPROACH = M["C"]["approach"]

(o, E, r3, inv, ptime, check_speed, ttl, chip, mk, route, cov, space, glow, rewind_, lock, stag, line_words, orb, key) = (
    V1.o, V1.E, V1.r3, V1.inv, V1.ptime, V1.check_speed, V1.ttl, V1.chip, V1.mk, V1.route, V1.cov, V1.space, V1.glow,
    V1.rewind, V1.lock, V1.stag, V1.line_words, V1.orb, V1.key)
GOLD, WHITE, RED, GREEN = V1.GOLD, V1.WHITE, V1.RED, V1.GREEN
TABS = ["CUT", "THREE", "INSIDE"]

LINES_HOOK = {"A": [("hook", "This play makes zone defenses look USELESS."), ("promise", "Two screens. THREE ways to score.")],
              "B": [("hook", "Two screens can destroy an entire zone defense."), ("promise", "Three ways to score.")]}
BODY = [("watch", "Watch the two screeners."),
        ("setup", "They move up to screen both top defenders... opening a gap for the ball-handler."),
        ("r1a", "If the low defender steps up..."),
        ("r1b", "the corner player cuts BEHIND him."),
        ("r1c", "That's an easy finish."),
        ("q2", "But what if the defense stays home?"),
        ("r2", "The ball-handler has a WIDE-OPEN three."),
        ("q3", "And if the MIDDLE defender steps out?"),
        ("r3", "The screener dives into the space he leaves behind."),
        ("close", "Same play. Three different answers."),
        ("cta", "Follow for more European basketball.")]

follow = lambda who, dist, pitch, yaw, fov=42, z=1.0, w=0.5: {"type": "orbit", "target": {"follow": who, "z": z, "window": w},
                                                              "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
# cameras (engine coords: the action is on the owner's right = engine x < 0; basket at the top in every tactical shot)
CAM_COLD0 = follow("O1", 6.8, 66, 28, 44, 1.0)          # hook frame 0: O1 dribbling, big on screen
CAM_COLD1W = orb([1.3, 6.0], 15.2, 58, 0, 50)
CAM_COLD1 = orb([-0.6, 5.7], 14.0, 58, -6, 50)
CAM_RIM = follow("O5", 6.6, 74, 12, 42, 1.5, 0.6)        # rim camera (teaser + read-3 finish)
CAM_ALIGN = orb([1.3, 6.6], 19.0, 60, 0, 50)            # V3 STABLE ELEVATED TACTICAL CAMERA: all ten, basket, deep screeners
CAM_ALIGN2 = orb([0.9, 6.6], 18.6, 59, -3, 50)         # the same, a slow drift while the screeners move up
CAM_DP = orb([-1.7, 5.4], 17.6, 58, -6, 50)             # tactical master at the decision point (all reads start here)
CAM_R1 = orb([-3.1, 4.4], 15.0, 57, -10, 50)            # X3 step-up, baseline, O3 (controlled)
CAM_R1B = orb([-2.3, 3.4], 11.8, 55, -14, 50)           # the finish
CAM_R2 = orb([-2.8, 6.0], 13.6, 55, -14, 50)            # shooting window (stable)
CAM_SHOT = follow("O1", 6.2, 70, 38, 46, 1.6, 0.6)      # behind the shooter (after the window is understood)
CAM_R3 = orb([-2.4, 5.0], 15.6, 57, -8, 50)             # X5, the paint, O5
CAM_R3B = orb([-1.0, 3.8], 12.6, 56, -6, 50)


def relax(rm, dd, cap=1.2):
    """word-anchored remaps can ask the play to run too fast: push an anchor later until every segment is <= cap"""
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
    """short subtitle groups: one cue per sentence / pause, split into chunks of <= cap words"""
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
rewind = lambda d=0.35: {"type": "rewind", "from": 0.0, "to": r3(d + 0.02)}


# owner V2/V3: on-screen typography only for ZONE DEFENSE, 2 SCREENS, 3 WAYS TO SCORE, CUT BEHIND, OPEN THREE, ATTACK THE PAINT
def build(words, voice, music, env, lines, mode):
    W = line_words(words, lines)
    s0 = lambda k: W[k][0]["start"]
    t_end = r3(W["cta"][-1]["end"] + 2.2)
    fr30 = lambda x: round(round(x * 30) / 30, 4)
    order = [k for k, _ in lines]
    cuts = {order[0]: 0.0}
    for k in order[1:]:
        cuts[k] = fr30(s0(k) - 0.1)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda line, i: W[line][i]["start"] - cuts[line]
    Le = lambda line, i: W[line][i]["end"] - cuts[line]
    shots, rep, sfx = [], {}, []

    def put(sid, name, at, dd, play, rm, cam, ov3, screen, tabs=None):
        rm = relax([[r3(a), r3(b)] for a, b in rm], dd)
        check_speed(rm, sid)
        assert all(0 <= b <= PEND[play] for _, b in rm), (sid, rm)
        if tabs is not None:
            screen = screen + [reads(tabs, 0.0, dd + 0.05)]
        shots.append({"id": sid, "name": name, "at": r3(at), "play": play, "remap": rm, "camera": cam, "ov3": ov3, "screen": screen, "_dur": r3(dd)})
        return rm

    RW = 0.35

    def rw_shot(sid, at, frm_play, frm_t, to_t, cam):
        """0.35 s tactical rewind of the play just shown (camera held, static rig), back to <= the decision point"""
        assert to_t <= o(DP) + 1e-6
        sfx.append(("rewind", at))
        return put(sid, "REWIND: same possession, other defensive decision", at, RW, frm_play,
                   [[0, min(PEND[frm_play], frm_t)], [RW, to_t]], [key(0, cam)], [], [rewind(RW)], tabs=[[0.0, -1]])

    # =============================================================================== 01 HOOK (fast, cinematic; V2 concept)
    d_h = dur["hook"]
    d_tease = 0.8 if d_h > 2.2 else 0.6
    d_cold = r3(d_h - d_tease)
    e0 = o(1.6)
    t_cut0 = round(min(0.65, d_cold * 0.3) * 30) / 30
    put("cold", "01a HOOK: tight follow-cam on O1 already dribbling, narration from frame 0", 0.0, t_cut0, "C",
        [[0, e0], [t_cut0, e0 + t_cut0]], [key(0, CAM_COLD0)], [mk("O1", 0.0, t_cut0 + 0.1)], [], tabs=None)
    d_c2 = r3(d_cold - t_cut0)
    rm = put("cold_zone", "01b HOOK zone reveal (hard cut): the 2-1-2 + both screens; two screen pulses (red X1 / X2)", t_cut0, d_c2, "C",
             [[0, e0 + t_cut0], [d_c2, e0 + t_cut0 + d_c2]], [key(0, CAM_COLD1W), key(d_c2, CAM_COLD1, "inOut")],
             [mk("O1", 0.0, d_c2 + 0.1)], [punch(0.0, 0.025)], tabs=None)
    p1 = inv(rm, min(max(o(2.62), rm[0][1]), rm[-1][1]))
    p2 = inv(rm, min(max(o(3.30), rm[0][1]), rm[-1][1]))
    for scr, vs, t in (("O2", "X1", p1), ("O5", "X2", p2)):
        t = max(0.1, min(t, d_c2 - 0.25))
        shots[-1]["ov3"] += [ripple(scr, t, t + 0.6), lock(vs, t, d_c2 + 0.1, RED, 0.8)]
        shots[-1]["screen"].append(punch(t, 0.03))
        sfx.append(("screen", t_cut0 + t))
    shots[-1]["screen"].append(chip("ZONE DEFENSE", 0.05, d_c2, "gold", 330, 64))
    Mi, Ei = M["I"], EV["I"]
    rm = put("tease", "01c HOOK teaser: the read-3 finish at the rim, no build-up shown", d_cold, d_tease, "I",
             [[0, o(Mi["lay"] - 0.35)], [d_tease, o(Mi["make"]) + 0.05]], [key(0, CAM_RIM)], [], [])
    tm = inv(rm, o(Mi["make"]))
    shots[-1]["ov3"].append(glow(tm, d_tease + 0.1))
    shots[-1]["screen"].append(flash(max(0.0, tm - 0.05), 0.2))
    sfx.append(("hit", d_cold + tm))

    # =============================================================================== 02 PROMISE = INITIAL ALIGNMENT (clean cut)
    # the tactical breakdown starts from the start of the possession: screeners deep, NO screens yet, one stable camera
    d = dur["promise"]
    pw = W["promise"]
    i3 = next(i for i, w in enumerate(pw) if w["text"].strip(".,!?").upper() == "THREE")
    t3 = L("promise", i3)
    has_two = pw[0]["text"].strip(".,").upper() == "TWO"
    d_w = dur["watch"]
    t_watch_end = d + d_w            # the approach starts when "Watch the two screeners" (+ its pause) is over
    st = o(APPROACH) - t_watch_end * 0.25    # the set is static before the approach: a slow advance keeps the idle motion
    put("promise", "02 INITIAL ALIGNMENT (clean cut from the hook): all ten, screeners deep; 2 SCREENS -> 3 WAYS TO SCORE",
        cuts["promise"], d, "C", [[0, st], [d, st + d * 0.25]], [key(0, CAM_ALIGN)], [],
        ([chip("2 SCREENS", 0.05, t3 - 0.1, "gold", 330, 84)] if has_two else []) + [big(["3 WAYS", "TO SCORE"], [0], t3 - 0.05, d, 345, 128)],
        tabs=[[0.0, -1], [t3 + 0.05, 0], [t3 + 0.2, 1], [t3 + 0.35, 2], [t3 + 0.55, -1]])
    sfx += [("tab", cuts["promise"] + t3 + 0.05)]

    # =============================================================================== 03 WATCH THE TWO SCREENERS (identify)
    t_scr = L("watch", 3)            # "screeners."
    put("watch", "03 'Watch the two screeners': O2 / O5 identified in their DEEP spots (same stable camera)", cuts["watch"], d_w, "C",
        [[0, st + d * 0.25], [d_w, o(APPROACH)]], [key(0, CAM_ALIGN)],
        [ripple("O2", t_scr - 0.25, t_scr + 0.75), ripple("O5", t_scr - 0.15, t_scr + 0.85),
         lock("O2", t_scr - 0.25, d_w + 0.1, GOLD, 0.95), lock("O5", t_scr - 0.15, d_w + 0.1, GOLD, 0.95)],
        [], tabs=[[0.0, -1]])
    sfx.append(("reveal", cuts["watch"] + t_scr - 0.25))

    # =============================================================================== 04 SETUP: approach -> screens -> O1 attacks
    d = dur["setup"]
    sw = W["setup"]
    i_def = next(i for i, w in enumerate(sw) if w["text"].lower().startswith("defenders"))
    i_open = next(i for i, w in enumerate(sw) if w["text"].lower().startswith("opening"))
    t_def = Le("setup", i_def)       # the screens are set when "...top defenders..." ends
    t_open = L("setup", i_open)      # O1 attacks on "opening"
    t_plant = min(t_def, t_open - 0.15)
    rm = put("setup", "04 SETUP (stable elevated camera): both screeners move up from deep, decelerate and plant; X1 / X2 held; "
             "only then O1 attacks the gap; ease to the decision-point master", cuts["setup"], d, "C",
             [[0, o(APPROACH)], [t_plant, o(M["C"]["screens"])], [t_open, o(M["C"]["drive"])], [d, o(DP)]],
             [key(0, CAM_ALIGN), key(t_open, CAM_ALIGN2, "inOut"), key(d, CAM_DP, "inOut")], [], [], tabs=[[0.0, -1]])
    sh = lambda et_: inv(rm, min(max(et_, rm[0][1]), rm[-1][1]))
    tp = sh(o(M["C"]["screens"]))
    td = sh(o(M["C"]["drive"]))
    shots[-1]["ov3"] += [
        lock("O2", 0.0, 0.5, GOLD, 0.95), lock("O5", 0.0, 0.5, GOLD, 0.95),                     # carried over, then fade
        route("O2", o(APPROACH), o(1.85), 0.0, tp + 0.5, GOLD, 0.13), route("O5", o(APPROACH), o(1.85), 0.0, tp + 0.5, GOLD, 0.13),
        stag("O2", "X1", 1, "SCREEN", o(1.95), tp - 0.05, td + 1.0, (1.3, 0.6)), stag("O5", "X2", 2, "SCREEN", o(1.95), tp + 0.12, td + 1.1, (-1.4, 0.7)),
        ripple("O2", tp - 0.05, tp + 0.55), ripple("O5", tp + 0.12, tp + 0.72),
        mk("O1", td - 0.3, d + 0.1), route("O1", o(M["C"]["drive"]), o(M["C"]["arrive"]), td, d - 0.45, GOLD, 0.13)]
    a1, b1 = gate("C", "x1_held", rm, tp, d)
    a2, b2 = gate("C", "x2_held", rm, tp, d)
    shots[-1]["ov3"] += [lock("X1", a1, min(b1, td + 1.0), WHITE, 0.8), lock("X2", a2, min(b2, td + 1.1), WHITE, 0.8),
                         lock("X3", d - 0.5, d + 0.1, GOLD, 0.95), lock("X5", d - 0.5, d + 0.1, GOLD, 0.95)]
    sfx += [("screen", cuts["setup"] + tp - 0.05), ("screen", cuts["setup"] + tp + 0.12)]
    rep["setup"] = {"screens_set_s": r3(cuts["setup"] + tp), "o1_attacks_s": r3(cuts["setup"] + td), "decision_point_s": r3(cuts["setup"] + d),
                    "approach_shot_s": r3(tp)}

    # =============================================================================== 05 READ 1 BASELINE CUT (sequential beats)
    Mc, Ec = M["C"], EV["C"]
    at1 = cuts["r1a"]
    d = r3(cuts["q2"] - at1)
    A = lambda k, i: cuts[k] + L(k, i) - at1
    t_up = A("r1a", 5)                 # "up..."
    t_corner = A("r1b", 1)             # "corner"
    t_behind = A("r1b", 4)             # "BEHIND"
    t_easy = A("r1c", 2)               # "easy"
    t_fin = A("r1c", 3)                # "finish."
    rm = put("r1", "05 READ 1 BASELINE CUT: X3 identified -> steps up -> space behind him -> O3 cuts -> lane -> pass -> finish",
             at1, d, "C",
             [[0, o(DP)], [t_up, o(Ec["X3 steps up"] + 0.15)], [t_corner, o(Ec["O3 cuts"] + 0.1)], [t_behind + 0.35, o(Mc["catch2"])],
              [t_fin, o(Mc["make"])], [d, min(PEND["C"], o(Mc["make"]) + 0.3)]],
             [key(0, CAM_DP), key(t_corner, CAM_R1, "inOut"), key(t_easy, CAM_R1B, "inOut")], [], [], tabs=[[0.0, -1], [t_easy, 0]])
    ev = {"DEFENDER_HELP_COMMIT": o(Ec["X3 steps up"]), "BASELINE_CUT_START": o(Ec["O3 cuts"]), "PASSING_LANE_OPEN": o(Mc["rel"] - 0.15),
          "HIGH_LOW_PASS_RELEASE": o(Mc["rel"]), "CUTTER_CATCH": o(Mc["catch2"])}
    sr = SpaceReveal(os.path.join(VD, "tsfw3-cut.frames.json"), ev, helper="X3", cutter="O3", passer="O1")
    to_shot = lambda et_: inv(rm, min(max(et_, rm[0][1]), rm[-1][1]))
    t_on = to_shot(sr.t_on)
    t_sp = to_shot(sr.t_space)
    shots[-1]["ov3"] += [lock("X3", 0.0, max(0.3, t_on), GOLD, 0.95), area("X3", 0.0, t_sp + 0.15)] + sr.items(to_shot) + \
        [glow(to_shot(o(Mc["make"])), d + 0.1)]
    t_cutx = to_shot(o(Ec["O3 cuts"]))
    shots[-1]["screen"] += [chip("CUT BEHIND", max(t_cutx, t_behind - 0.3), to_shot(o(Mc["catch2"])) + 0.25, "gold"),
                            focus("O3", to_shot(o(Mc["rel"] - 0.15)), to_shot(o(Mc["catch2"])) + 0.1)]
    rep["r1_space"] = sr.report
    rep["r1_beats_s"] = {"x3_identified": r3(at1), "x3_commits": r3(at1 + t_on), "space": r3(at1 + t_sp), "cut": r3(at1 + t_cutx),
                         "release": r3(at1 + to_shot(o(Mc["rel"]))), "catch": r3(at1 + to_shot(o(Mc["catch2"]))), "make": r3(at1 + to_shot(o(Mc["make"])))}
    gate("C", "x3_out", rm, t_up, t_easy)
    gate("C", "baseline_open", rm, t_up, t_easy)
    sfx += [("reveal", at1 + t_sp), ("tab", at1 + t_easy), ("hit", at1 + to_shot(o(Mc["make"])))]

    # =============================================================================== 06 Q2 (rewind) + 07 READ 2 OPEN THREE
    d = dur["q2"]
    Ms, Es = M["S"], EV["S"]
    e_rw = o(DP - 0.6)
    rw_shot("q2_rw", cuts["q2"], "C", min(PEND["C"], o(Mc["make"]) + 0.3), e_rw, CAM_R1B)
    dq = d - RW
    t_home = L("q2", 6) - RW          # "home?"
    rm = put("q2", "06 Q2: same decision point (play THREE); X3 / X5 identified, they STAY HOME", cuts["q2"] + RW, dq, "S",
             [[0, e_rw], [dq, min(o(DP + 0.5), e_rw + dq * 0.8)]], [key(0, CAM_DP), key(dq, CAM_R2, "inOut")],
             [lock("X3", max(0.1, t_home - 0.5), dq + 0.1, WHITE, 0.9), lock("X5", max(0.2, t_home - 0.4), dq + 0.1, WHITE, 0.9)], [],
             tabs=[[0.0, -1]])
    gate("S", "x3_home", rm, 0.0, dq)
    e_q2 = rm[-1][1]
    d = dur["r2"]
    t_wide = L("r2", 4)               # "WIDE-OPEN"
    t_three = L("r2", 5)              # "three."
    rel = o(Ms["shot"])
    t_rel = max(t_three, t_wide + 0.55)
    rm = put("r2", "07 READ 2 OPEN THREE: the window is shown FIRST (stable camera): nobody can close out, O1 behind the line",
             cuts["r2"], t_rel, "S", [[0, e_q2], [t_rel, rel]], [key(0, CAM_R2)],
             [{"type": "shotWindow", "shooter": "O1", "t0": r3(o(Ms["shot"] - 1.0)), "t1": r3(rel), "defender": "X2", "from": r3(max(0.0, t_wide - 0.9)), "to": r3(t_rel + 0.1)}],
             [], tabs=[[0.0, -1]])
    w0, w1 = gate("S", "o1_open", rm, 0.0, t_rel)
    shots[-1]["ov3"].append(space(SPOT, max(w0, t_wide - 0.6), t_rel + 0.1, 1.35, GREEN))
    shots[-1]["screen"].append(chip("OPEN THREE", max(w0, t_wide - 0.3), t_rel + 0.3, "gold"))
    sfx.append(("reveal", cuts["r2"] + max(w0, t_wide - 0.6)))
    d2 = d - t_rel
    e_r = rm[-1][1]
    rm = put("r2_shot", "07b READ 2: the release from behind the shooter (after the window), ball flight, swish", cuts["r2"] + t_rel, d2, "S",
             [[0, e_r], [d2, min(PEND["S"], max(o(Ms["make"]) + 0.3, e_r + d2 * 0.9))]], [key(0, CAM_SHOT)], [], [], tabs=[[0.0, -1]])
    tm2 = inv(rm, min(o(Ms["make"]), rm[-1][1]))
    shots[-1]["ov3"].append(glow(tm2, d2 + 0.1))
    shots[-1]["screen"].append(flash(max(0.0, tm2 - 0.05), 0.16))
    next(x for x in shots[-1]["screen"] if x.get("type") == "reads")["keys"] = [[0.0, -1], [r3(min(d2 - 0.05, tm2 + 0.15)), 1]]
    sfx += [("tab", cuts["r2"] + t_rel + tm2 + 0.15), ("hit", cuts["r2"] + t_rel + tm2)]

    # =============================================================================== 08 Q3 (rewind) + 09 READ 3 INSIDE PASS (climax)
    d = dur["q3"]
    rw_shot("q3_rw", cuts["q3"], "S", min(PEND["S"], o(Ms["make"]) + 0.3), e_rw, CAM_R2)
    dq = d - RW
    t_mid = L("q3", 3) - RW           # "MIDDLE"
    t_out = L("q3", 6) - RW           # "out?"
    rm = put("q3", "08 Q3: same decision point (play INSIDE); X5 identified on 'MIDDLE' with his area (the paint); he steps out on 'out?'",
             cuts["q3"] + RW, dq, "I", [[0, e_rw], [t_out, o(Ei["X5 steps out"])], [dq, min(o(DP + 0.5), o(Ei["X5 steps out"]) + (dq - t_out) * 1.0)]],
             [key(0, CAM_DP), key(dq, CAM_R3, "inOut")],
             [lock("X5", max(0.05, t_mid - 0.1), dq + 0.1, GOLD, 0.95), area("X5", max(0.05, t_mid - 0.1), dq + 0.1)], [], tabs=[[0.0, -1]])
    e_q3 = rm[-1][1]
    d = dur["r3"]
    rw3 = W["r3"]
    t_dives = L("r3", 2)              # "dives"
    t_space_w = L("r3", 5)            # "space"
    t_behind3 = L("r3", 8)            # "behind."
    t_rim = max(t_behind3 + 0.2, t_space_w + 1.2)
    t_rel = max(t_dives + 0.8, t_rim - 0.85)
    rm_a = [[0, e_q3], [t_dives, max(e_q3 + 0.1, o(Ei["O5 dives"] + 0.15))], [t_rel, o(Mi["rel"])], [t_rim, o(Mi["rel"]) + (t_rim - t_rel) * 0.55]]
    rm = put("r3", "09 READ 3 INSIDE PASS (climax): X5 out -> the paint opens -> O5 dives (trail) -> lane -> slow lob",
             cuts["r3"], t_rim, "I", rm_a, [key(0, CAM_R3), key(t_rel + 0.1, CAM_R3), key(t_rim, CAM_R3B, "inOut")], [], [], tabs=[[0.0, -1]])
    ev = {"DEFENDER_HELP_COMMIT": o(Ei["X5 steps out"]), "BASELINE_CUT_START": o(Ei["O5 dives"]), "PASSING_LANE_OPEN": o(Mi["rel"] - 0.15),
          "HIGH_LOW_PASS_RELEASE": o(Mi["rel"]), "CUTTER_CATCH": o(Mi["catch2"])}
    sr = SpaceReveal(os.path.join(VD, "tsfw3-inside.frames.json"), ev, helper="X5", cutter="O5", passer="O1", min_clear=1.2)
    to_shot = lambda et_: inv(rm, min(max(et_, rm[0][1]), rm[-1][1]))
    t_sp3 = to_shot(sr.t_space)
    shots[-1]["ov3"] += [x for x in sr.items(to_shot, show_ring=False) if x["to"] > x["from"]] + [area("X5", 0.0, min(t_sp3 + 0.15, t_rim))]
    shots[-1]["screen"] += [chip("ATTACK THE PAINT", max(0.05, t_dives - 0.05), t_rim + 0.3, "gold"),
                            focus("O5", to_shot(o(Mi["rel"] - 0.2)), t_rim + 0.05, 0.45)]
    rep["r3_space"] = sr.report
    gate("I", "middle_open", rm, t_dives, t_rim)
    sfx.append(("reveal", cuts["r3"] + t_sp3))
    d3 = d - t_rim
    e_r = rm[-1][1]
    rm = put("r3_fin", "09b READ 3 FINISH: rim camera (the teaser shot, now explained), catch -> layup -> make", cuts["r3"] + t_rim, d3, "I",
             [[0, e_r], [d3, min(PEND["I"], max(o(Mi["make"]) + 0.35, e_r + d3 * 0.85))]], [key(0, CAM_RIM)], [], [], tabs=[[0.0, -1]])
    tm3 = inv(rm, min(o(Mi["make"]), rm[-1][1]))
    shots[-1]["ov3"].append(glow(tm3, d3 + 0.1))
    shots[-1]["screen"] += [flash(max(0.0, tm3 - 0.05), 0.3), punch(max(0.0, tm3 - 0.05), 0.04)]
    next(x for x in shots[-1]["screen"] if x.get("type") == "reads")["keys"] = [[0.0, -1], [r3(min(d3 - 0.05, tm3 + 0.15)), 2]]
    sfx += [("tab", cuts["r3"] + t_rim + tm3 + 0.15), ("final", cuts["r3"] + t_rim + tm3)]

    # =============================================================================== 10 CLOSE: same play / three answers
    d = dur["close"]
    t_three_c = L("close", 2)
    rw_shot("close_rw", cuts["close"], "I", min(PEND["I"], o(Mi["make"]) + 0.35), o(1.7), CAM_R3B)
    d_same = r3(t_three_c - RW)
    put("close", "10 CLOSE: 'Same play' = the two screens", cuts["close"] + RW, d_same, "C",
        [[0, o(1.7)], [d_same, o(1.7) + d_same]], [key(0, CAM_ALIGN2)],
        [stag("O2", "X1", 1, "SCREEN", o(1.95), 0.0, d_same + 0.1, (1.3, 0.6)), stag("O5", "X2", 2, "SCREEN", o(1.95), 0.0, d_same + 0.1, (-1.4, 0.7))],
        [], tabs=[[0.0, -1]])
    flashes = [("C", o(Mc["make"]) - 0.3, CAM_R1B), ("S", o(Ms["make"]) - 0.3, CAM_R2), ("I", o(Mi["make"]) - 0.3, CAM_R3B)]
    seg = (d - t_three_c) / 3
    for n, (pl, et_, cam) in enumerate(flashes):
        at = cuts["close"] + t_three_c + n * seg
        put(f"close_{READS[pl]}", f"10 CLOSE {n + 1}/3: the {READS[pl]} finish", at, seg, pl,
            [[0, et_], [seg, min(PEND[pl], et_ + seg * 0.9)]], [key(0, cam)], [glow(0.0, seg + 0.05)],
            [chip(["CUT BEHIND", "OPEN THREE", "ATTACK THE PAINT"][n], 0.0, seg, "gold")], tabs=[[0.0, 99]])
        sfx.append(("tab", at))

    # =============================================================================== 11 OUTRO (short, moving)
    d = dur["cta"]
    put("cta", "11 OUTRO: follow line + logo over the moving play; content CTA burnt in later", cuts["cta"], d, "C",
        [[0, o(1.2)], [d, o(1.2) + d * 0.35]], [key(0, CAM_ALIGN2), key(d, CAM_COLD1, "inOut")],
        [], [{"type": "scrim", "opacity": 0.25, "from": 0.0, "to": r3(d + 0.2)}, {"type": "logo", "from": 0.1, "to": r3(d), "y": 330, "width": 250}],
        tabs=[[0.0, 99]])

    # three-read tabs: unrevealed reads show "?"; one continuous strip
    revealed, allr = 0, []
    for sh_ in shots:
        new = []
        for it in sh_["screen"]:
            if it.get("type") != "reads":
                new.append(it)
                continue
            cuts_ = [it["from"]] + [a for a, n in it["keys"] if it["from"] < a < it["to"] and (3 if n == 99 else n + 1) > revealed] + [it["to"]]
            for a, b in zip(cuts_, cuts_[1:]):
                for k, n in it["keys"]:
                    if k <= a + 1e-6 and n >= 0 and sh_["id"] != "promise":
                        revealed = max(revealed, 3 if n == 99 else n + 1)
                sg = {**it, "from": r3(a), "to": r3(b), "labels": TABS[:revealed] + ["?"] * (3 - revealed)}
                new.append(sg)
                allr.append(sg)
        sh_["screen"] = new
    if allr:
        allr[0]["fadeIn"] = True
        allr[-1]["fadeOut"] = True
    for sh_ in shots:
        dd = sh_.pop("_dur")
        for k in ("ov3", "screen"):
            sh_[k] = [{**x, "from": r3(max(0.0, x["from"])), "to": r3(min(x["to"], dd))} for x in sh_[k] if min(x["to"], dd) > max(0.0, x["from"])]
    for a, b in zip(shots, shots[1:]):
        assert b["at"] >= a["at"], (a["id"], b["id"])
    kw = ["USELESS.", "THREE", "Three", "Watch", "screeners.", "top", "defenders...", "BEHIND", "home?", "WIDE-OPEN", "three.", "MIDDLE",
          "dives", "space", "answers.", "destroy"]
    ep = {"id": f"e2a-two-screens-three-ways-v3-{mode}", "title": "TWO SCREENS. THREE WAYS TO SCORE.", "fps": 30, "voice": voice,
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
    ap.add_argument("--mode", default="A", choices=["A", "B"])
    ap.add_argument("--words")
    ap.add_argument("--voice")
    ap.add_argument("--music")
    ap.add_argument("--env", default="cinema")
    ap.add_argument("--part", choices=["setup"], help="cut the episode to one section (preview 1 = promise -> decision point)")
    a = ap.parse_args()
    lines = LINES_HOOK[a.mode] + BODY
    words = json.load(open(a.words or os.path.join(VD, f"tsfw3-{a.mode}.words.json")))
    props, meta = build(words, a.voice or f"tsfw3/voice-{a.mode}.wav", a.music, a.env, lines, a.mode)
    if a.part == "setup":     # preview 1: the complete construction (alignment -> screeners up -> screens -> O1 attacks -> DP)
        ep = props["episode"]
        t0, t1 = meta["cuts"]["promise"], meta["cuts"]["r1a"] + 0.4
        ep["shots"] = [{**s, "at": r3(s["at"] - t0)} for s in ep["shots"] if t0 <= s["at"] < t1]
        ep["words"] = [{**w, "start": r3(w["start"] - t0), "end": r3(w["end"] - t0)} for w in ep["words"] if t0 <= w["start"] and w["end"] <= t1 - 0.05]
        ep["tail"] = r3((t1 - t0) - ep["words"][-1]["end"])
        ep["id"] += "-setup"
        ep["noSubtitles"] = False
        lines_p = [x for x in lines if x[0] in ("promise", "watch", "setup")]
        ep["subtitleGroups"] = sub_groups(lines_p)
        ep["voiceStart"] = t0
        meta["duration"] = r3(t1 - t0)
    json.dump(props, open(a.out, "w"))
    print(json.dumps(meta, indent=0))
