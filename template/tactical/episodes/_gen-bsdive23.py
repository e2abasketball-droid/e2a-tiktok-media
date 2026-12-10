#!/usr/bin/env python3
"""E2A SPORTS - BASKETBALL IQ - DESTROY THE 2-3 ZONE: BASELINE BACKSCREEN DIVE (owner brief 2026-12-01 20:07Z).

ONE validated possession (tactical/specs/_gen-bsdive23.py -> tactical/plays/bsdive23.json, validator
tools/bsdive23_validate.py PASS) told in 12 shots anchored to the words of ONE Nathaniel take:
  01 OPEN    frame 0 = the set 2-3 (title on frame 0), red "passing around" lanes, the middle defender named. No space
             is drawn here (the space does not exist yet: hard-failure rule).
  02 SETUP   real possession from k0: O1 to the top, O3 sinks deep.          (one continuous clock with 01 and 03)
  03 LOOP    O4 loops along the free-throw line and PINS X2.
  04 BASE    short rewind: O2 runs the baseline and backscreens X4 (same moment, back line).
  05 GAP     O1 turns the corner of the pin into the gap. Slow motion, push toward X5.
  06 STEP    X5 HAS to step up: red lock ring, ghost at his spot, trail (CauseEffect, measured).
  07 TRIGGER freeze at the first frame the space is measured open: gold space (SpaceReveal, measured).
  08 DIVE    replay angle from the dive start: O5 dives into the space behind X5.
  09 PASS    bounce pass on "pass", catch on "Catch", layup on "Finish".
  10 TIMING  rewind: TEACHING GHOST (translucent O5 from tactical/plays/bsdive23-early.json) dives too early while X5 is
             still home -> "TOO EARLY". The ghost is never presented as a real player.
  11 WAIT    the real timing: X5 steps up, the space opens, the dive, the catch.
  12 CLOSE   final message over a wide replay; 13 IQ = logo. CTA burnt in later by tools/apply_content_cta.py.
Every claim is gated by the validator's truth windows (owner s -> engine s = +OFF).
  python3 tactical/episodes/_gen-bsdive23.py --out props.json [--mode A|B|C] [--music p] [--only-open]"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from _e2a_cause_effect import CauseEffect  # noqa: E402

T = os.path.dirname(os.path.dirname(D))
BD = os.path.join(D, "bsdive23")
PLAY = json.load(open(os.path.join(T, "tactical", "plays", "bsdive23.json")))
EARLY = json.load(open(os.path.join(T, "tactical", "plays", "bsdive23-early.json")))
VAL = json.load(open(os.path.join(BD, "validation", "bsdive23-validation.json")))
assert VAL["verdict"] == "PASS", VAL["verdict"]
CAN = json.load(open(os.path.join(T, "tactical", "bsdive23", "e2a_bsdive23.json")))
OFF = CAN["coordinates"]["engine_offset_s"]
assert abs(PLAY["marks"]["k0"] - OFF) < 1e-6
M = CAN["timeline_owner_s"]
EV = {k.split()[0]: v for k, v in VAL["event_timeline_owner_s"].items() if k[0] == "T"}
FRAMES = os.path.join(BD, "bsdive23.frames.json")
GOLD, WHITE, RED = "#C9A24D", "#FFFFFF", "#E5483A"
o = lambda t: round(t + OFF, 3)
E = lambda p: [round(-p[0], 3), round(p[1], 3)]
r3 = lambda x: round(x, 3)
TRUTH = {k: [[a + OFF, b + OFF] for a, b in v] for k, v in VAL["truth_windows_owner_s"].items()}
SPACE = E(VAL["space_point"])                  # owner (0.95, 2.35): where O5 catches, measured open
PEND = PLAY["duration"]

LINES_HOOK = {
    "A": [("hook1", "STOP passing around the two-three zone."),
          ("hook2", "Drag the middle defender OUT of the paint... then punish the space BEHIND him.")],
    "B": [("altB", "STOP letting the two-three zone sit comfortably in the paint. Make the middle step up... then attack behind it.")],
    "C": [("altC", "Want a layup against a two-three zone? Move ONE defender... and attack the space he leaves.")]}
BODY = [("setup", "One goes to the top. Three sinks to keep the floor spaced."),
        ("loop", "Four loops across... and pins the top defender."),
        ("base", "Two runs the baseline, and screens the back line."),
        ("gap", "Now One attacks the gap. Watch the middle of the zone..."),
        ("step", "The middle defender HAS to step up."),
        ("trig", "THAT is the trigger."),
        ("dive", "Five dives into the space behind him."),
        ("pass", "One hard diagonal pass. Catch. Finish."),
        ("timing", "But the timing is everything. Don't dive early."),
        ("wait", "Wait for him to step up... then attack the space he just left."),
        ("close", "Stop playing around the zone. Make it choose."),
        ("iq", "That's Basketball IQ.")]


def sub_groups(lines):
    """subtitles one sentence at a time"""
    out = []
    for _, t in lines:
        n = 0
        for w in t.split():
            n += 1
            if w[-1] in ".?!":
                out.append(n)
                n = 0
        if n:
            out.append(n)
    return out


orb = lambda tg, dist, pitch, yaw=0, fov=52: {"type": "orbit", "target": [tg[0], tg[1], 0.6], "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
key = lambda at, rig, ease=None: {"at": round(at, 3), "rig": rig, **({"ease": ease} if ease else {})}
# cameras: scripts/fit-search.mts over each shot's ENGINE window, safe frame y 430-1380 (chips above, subtitles below)
CAM_OPEN0 = orb([0.02, 6.0], 21.4, 50, 8, 56)        # frame 0: all ten, a touch wider + yaw, eases in
CAM_OPEN = orb([0.02, 5.7], 20.3, 50, 0, 56)       # fit: all ten over the set (engine 0-7.3)
CAM_X5 = orb([0.02, 5.6], 19.7, 51, 0, 56)           # hook2: push toward the middle of the zone (X5)
CAM_SETUP = orb([0.02, 5.6], 19.6, 52, 0, 56)
CAM_LOOP = orb([-1.72, 7.51], 11.25, 56, 0, 52)      # fit: O4 loop, X2, O1, X1, X5
CAM_BASE = orb([-0.97, 6.61], 15.75, 52, 0, 52)      # fit: O2 baseline, X4, X5, O5, X3
CAM_GAP = orb([-2.9, 5.07], 10.25, 56, 0, 52)      # fit: O1 in the gap, X5, X2, O4, O5, X4
CAM_STEP = orb([-2.35, 4.65], 10.0, 56, -20, 52)     # fit: O1, X5 stepping up, O5, X4, O2
CAM_TRIG = orb([-2.35, 4.6], 10.0, 57, -14, 52)        # slow push during the freeze
CAM_DIVE = orb([-2.2, 4.3], 9.6, 56, -6, 52)         # replay angle (other side) for the dive
CAM_PASS = orb([-1.57, 3.66], 14.0, 56, 0, 52)       # fit: O1, O5, X5, X3, X4 + ball, pass -> layup
CAM_PASS2 = orb([-1.4, 3.5], 13.4, 56, -4, 52)
CAM_WAIT = orb([-1.04, 4.56], 13.0, 56, 0, 52)    # fit: O1, X5, O5, X4, O2, X3 over step-up -> catch
CAM_TIME = orb([-1.86, 5.36], 11.25, 52, 10, 52)        # timing lesson: O1, X5 home, real O5, ghost O5
CAM_CLOSE = orb([-0.9, 4.4], 14.5, 56, 0, 54)     # fit: all ten, the finish replay
CAM_CLOSE2 = orb([-0.9, 4.3], 13.8, 56, 0, 54)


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


def fwd(rm):
    """engine -> shot time on the forward part of a remap (after a rewind)"""
    def f(et):
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            if pb > pa and pa <= et <= pb:
                return a + (b - a) * (et - pa) / (pb - pa)
        return rm[-1][0] if et > rm[-1][1] else rm[1][0]
    return f


def gate(name, remap, fr, to):
    """the part of [fr, to] (shot s) where the validator says claim `name` is TRUE; fails if never"""
    win = TRUTH[name]
    ok = [x / 30 for x in range(int(fr * 30), int(to * 30) + 1) if any(a <= ptime(remap, x / 30) <= b for a, b in win)]
    assert ok, f"claim {name} is never true in [{fr}, {to}]"
    return r3(max(fr, ok[0])), r3(min(to, ok[-1]))


def check_speed(rm, sid, cap=1.2):
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if b > a and pb > pa and (pb - pa) / (b - a) > cap:
            raise AssertionError(f"{sid}: remap segment {a}->{b} runs at {(pb - pa) / (b - a):.2f}x")


ttl = lambda lines, gold, fr, to, y=250, size=100, **kw: {"type": "title", "lines": lines, "gold": gold, "reveal": "mask", "from": r3(fr), "to": r3(to), "y": y, "size": size, **kw}
chip = lambda text, fr, to, tone="gold", y=330, size=66: {"type": "chip", "text": text, "tone": tone, "align": "center", "size": size, "from": r3(fr), "to": r3(to), "y": y}
pin = lambda p, text, fr, to, tone="red", size=42: {"type": "pin", "player": p, "text": text, "tone": tone, "from": r3(fr), "to": r3(to), "size": size}
mk = lambda p, fr, to: {"type": "marker", "player": p, "team": "attack" if p[0] == "O" else "defense", "from": r3(fr), "to": r3(to)}
lane = lambda src, dst, col, fr, to, w=1.6, **kw: {"type": "passLane", "src": src, "dst": dst, "color": col, "w": w, "from": r3(fr), "to": r3(to), **kw}
route = lambda p, t0, t1, fr, to, col=GOLD, w=0.14, **kw: {"type": "route", "player": p, "t0": r3(t0), "t1": r3(t1), "color": col, "draw": 0.9, "width": w, "consume": False, "from": r3(fr), "to": r3(to), **kw}
stamp = lambda text, fr, to, y=110: {"type": "stamp", "text": text, "tone": "gold", "y": y, "instant": True, "from": r3(fr), "to": r3(to)}
cov = lambda fr, to, **kw: {"type": "coverage", "scheme": "2-3", "stable": True, "labelYaw": 90, "from": r3(fr), "to": r3(to), **kw}
space = lambda at, fr, to, r=1.0: {"type": "openSpace", "at": at, "r": r, "color": GOLD, "from": r3(fr), "to": r3(to)}
glow = lambda fr, to: {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(fr), "to": r3(to)}
rewind = lambda: {"type": "rewind", "from": 0.0, "to": 0.28}
lock = lambda p, fr, to, col=RED: {"type": "lockRing", "player": p, "color": col, "size": 0.85, "from": r3(fr), "to": r3(to)}


def after_rewind(items, t=0.3):
    return [{**x, "from": max(t, x["from"])} for x in items if x["to"] > t]


def line_words(words, lines):
    res, i = {}, 0
    norm = lambda s: "".join(c for c in s.lower() if c.isalnum()).replace("23", "twothree")
    for k, text in lines:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w["text"]) for w in seg] == [norm(x) for x in text.split()], (k, [w["text"] for w in seg])
        res[k] = seg
        i += n
    assert i == len(words), (i, len(words))
    return res


def build(words, voice, music, env, lines, mode):
    W = line_words(words, lines)
    s0 = lambda k: W[k][0]["start"]
    w = lambda line, i: W[line][i]["start"]
    t_end = r3(W["iq"][-1]["end"] + 2.45)          # room for the CTA after the last word
    order = ["open"] + [k for k, _ in BODY]
    fr30 = lambda x: round(round(x * 30) / 30, 4)  # cuts on frame boundaries (trial = hook render + body frames)
    cuts = {"open": 0.0, **{k: fr30(s0(k) - 0.12) for k in order[1:]}}
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda line, i: W[line][i]["start"] - cuts[line]
    shots, rep = [], {}

    def add(sid, name, rm, cam, ov3, screen, play="P"):
        check_speed(rm, sid)
        dd = dur[sid]
        clamp = lambda xs: [{**x, "to": min(x["to"], dd)} for x in xs if min(x["to"], dd) > x["from"]]
        ov3, screen = clamp(ov3), clamp(screen)
        rm = [[r3(a), r3(b)] for a, b in rm]
        assert all(0 <= b <= PEND for _, b in rm), (sid, rm)
        shots.append({"id": sid, "name": name, "at": cuts[sid], "play": play, "remap": rm, "camera": cam, "ov3": ov3, "screen": screen})
        return rm

    # 01 OPEN: frame 0 = the set 2-3 + title. Real clock (1x) into SETUP. ------------------------------------------------
    d = dur["open"]
    hook_lines = [k for k, _ in lines[:len(lines) - len(BODY)]]
    first_end = W[hook_lines[0]][-1]["end"] if mode == "A" else None
    hw = [x for k in hook_lines for x in W[k]]
    # the beat that names the middle defender: A "middle defender" (hook2), B "middle", C "ONE defender"
    i_mid = next(i for i, x in enumerate(hw) if x["text"].lower().strip(".,") in ("middle", "one") and i > 2)
    t_mid = hw[i_mid]["start"]
    i_sp = next((i for i, x in enumerate(hw) if x["text"].lower().strip(".,") in ("space", "behind")), len(hw) - 1)
    t_sp = hw[i_sp]["start"]
    t_title_end = first_end + 0.15 if first_end else t_mid - 0.1
    e_open = OFF - 0.17                            # last engine time of the set; SETUP continues from here
    rm = add("open", "01 OPEN: set 2-3 on frame 0 + DESTROY THE 2-3 ZONE; red 'passing around' lanes; the middle defender named; no space drawn",
             [[0, max(0.0, e_open - d)], [d, e_open]],
             [key(0, CAM_OPEN0), key(min(2.6, d * 0.35), CAM_OPEN, "inOut"), key(max(t_mid - 0.3, 2.7), CAM_OPEN, "inOut"), key(d, CAM_X5, "inOut")],
             [cov(0.35, t_mid - 0.1, mode="active", active=["X1", "X2", "X3", "X4", "X5"], dim=0.35,
                  activeKeys=[[0.35, ["X1", "X2"]], [0.9, ["X3", "X4", "X5"]], [1.5, ["X1", "X2", "X3", "X4", "X5"]]]),
              lane("O1", "O3", RED, 0.55, t_title_end, 1.2), lane("O3", "O4", RED, 0.95, t_title_end, 1.2),
              lock("X5", t_mid - 0.05, d + 0.2), mk("O5", t_sp - 0.05, d + 0.2)],
             [{**ttl(["DESTROY", "THE 2-3 ZONE"], [1], 0.0, t_title_end, 270, 108), "reveal": "block", "hold": 2},
              pin("X5", "MIDDLE DEFENDER", t_mid - 0.05, t_sp - 0.1, "red"),
              chip("THE SPACE BEHIND HIM", t_sp - 0.05, d, "gold")])
    rep["open_engine"] = rm
    assert gate("shape_23", rm, 0.0, d)[0] == 0.0, "frame 0 must show the set 2-3"
    assert gate("x5_home", rm, 0.0, d)[1] >= d - 0.04, "X5 must be home for the whole open (no space before it exists)"

    # 02 SETUP: O1 to the top, O3 sinks (one clock with 01) -------------------------------------------------------------
    d = dur["setup"]
    t_three = L("setup", 5)
    e_setup = o(2.0)
    rm = add("setup", "02 SETUP: O1 to the top, O3 sinks deep (continuous with the open)",
             [[0, e_open], [d, e_setup]],
             [key(0, CAM_X5), key(0.8, CAM_SETUP, "inOut"), key(d, CAM_SETUP)],
             [mk("O1", 0.0, t_three), route("O1", o(0), o(M["o1top"]), 0.1, t_three + 0.3),
              mk("O3", t_three - 0.05, d + 0.2), route("O3", o(0), o(2.8), t_three - 0.05, d + 0.2)],
             [chip("1 TO THE TOP", 0.15, t_three - 0.1, "gold"), chip("3 SINKS · SPACING", t_three - 0.05, d, "gold")])

    # 03 LOOP: O4 loops across and PINS X2 ------------------------------------------------------------------------------
    d = dur["loop"]
    t_pins = L("loop", 4)
    e_loop = o(M["screen"] + 0.15)
    rm = add("loop", "03 LOOP: O4 loops along the free-throw line and pins X2 (screen planted on 'pins')",
             [[0, e_setup], [t_pins + 0.1, o(M["screen"])], [d, e_loop]],
             [key(0, CAM_SETUP), key(0.7, CAM_LOOP, "inOut"), key(d, CAM_LOOP)],
             [mk("O4", 0.0, d + 0.2), route("O4", o(M["o4go"]), o(M["screen"]), 0.0, t_pins + 0.4),
              {"type": "screenTag", "player": "O4", "vs": "X2", "n": 1, "label": "PIN", "plantAt": o(M["screen"]), "yaw": 0,
               "labelOffset": [-1.3, 0.6], "size": 0.7, "from": r3(t_pins), "to": r3(d + 0.2)}],
             [chip("4 LOOPS", 0.15, t_pins - 0.1, "gold"), chip("4 PINS THE TOP", t_pins - 0.05, d, "gold")])
    assert inv(rm, o(EV["T3"])) <= t_pins + 0.15, "the pin is planted on 'pins'"

    # 04 BASE: short rewind to O2's start, baseline run, backscreen on X4 ---------------------------------------------------
    d = dur["base"]
    t_scr = L("base", 5)
    e_base = o(M["pin"] + 0.05)
    rm = add("base", "04 BASE (rewind, same moment): O2 runs the baseline and backscreens X4 on 'screens'",
             [[0, e_loop], [0.28, o(3.25)], [t_scr + 0.12, o(M["pin"])], [d, e_base]],
             [key(0, CAM_LOOP), key(0.3, CAM_BASE, "inOut"), key(d, CAM_BASE)],
             after_rewind([mk("O2", 0.3, d + 0.2), route("O2", o(M["o2go"]), o(M["pin"]), 0.3, t_scr + 0.5),
                           {"type": "screenTag", "player": "O2", "vs": "X4", "n": 2, "label": "BACKSCREEN", "plantAt": o(M["pin"]), "yaw": 0,
                            "labelOffset": [-1.6, -0.9], "size": 0.7, "from": r3(t_scr), "to": r3(d + 0.2)}]),
             [rewind(), stamp("SAME MOMENT · BACK LINE", 0.0, 0.6, 262), chip("2 RUNS THE BASELINE", 0.65, t_scr - 0.1, "gold"),
              chip("2 SCREENS THE BACK LINE", t_scr - 0.05, d, "gold")])
    q0, _ = gate("x4_screened", rm, t_scr, d)
    rep["backscreen_shown_from"] = q0

    # 05 GAP: O1 turns the corner into the gap; slow motion, push toward X5 -------------------------------------------------
    d = dur["gap"]
    t_watch = L("gap", 5)
    e_gap = o(EV["T5"] - 0.02)
    rm = add("gap", "05 GAP: O1 attacks the gap (slow motion), 'Watch the middle' = push toward X5 still home",
             [[0, e_base], [t_watch - 0.05, o(4.92)], [d, e_gap]],
             [key(0, CAM_BASE), key(0.6, CAM_GAP, "inOut"), key(t_watch, CAM_GAP, "inOut"), key(d, CAM_STEP, "inOut")],
             [mk("O1", 0.0, d + 0.2), route("O1", o(4.35), o(M["pickup"]), 0.1, d + 0.2),
              lock("X5", t_watch - 0.05, d + 0.2, WHITE)],
             [chip("ATTACK THE GAP", 0.15, t_watch - 0.1, "gold"), pin("X5", "WATCH HIM", t_watch, d, "white")])
    h0, h1 = gate("x5_home", rm, 0.0, d)
    assert h1 >= t_watch, "X5 must still be home when the narrator says 'Watch the middle'"

    # 06 STEP: X5 HAS to step up (CauseEffect, measured) --------------------------------------------------------------------
    d = dur["step"]
    t_has = L("step", 3)
    e_step = o(VAL["truth_windows_owner_s"]["space_open"][0][0] - 0.05)
    rm = add("step", "06 STEP: X5 steps up to stop O1 (red lock ring, ghost at his spot, trail; all measured)",
             [[0, e_gap], [d, e_step]],
             [key(0, CAM_STEP), key(d, CAM_TRIG, "inOut")],
             [], [])
    f = fwd(rm)
    ce = CauseEffect(FRAMES, "X5", "O5", "O1", search_from=o(4.85), release=o(M["rel"]), catch=o(M["catch"]), space=SPACE,
                     min_clear=1.5, r=1.0, labels=("HE STEPS UP", "SPACE BEHIND", "DIVE"))
    rep["cause_effect"] = ce.report
    shots[-1]["ov3"] = [x for x in ce.items(f) if x["type"] in ("lockRing", "ghost", "route")] + [mk("O1", 0.0, d + 0.2)]
    shots[-1]["screen"] = [pin("X5", "STEPS UP", max(0.1, f(ce.t_move)), d, "red")]
    u0, _ = gate("x5_up", rm, 0.0, d + 0.01)
    rep["x5_up_from_step_shot"] = u0

    # 07 TRIGGER: freeze on the first frame the space is OPEN (validator space_open) ----------------------------------------
    d = dur["trig"]
    e_trig = o(VAL["truth_windows_owner_s"]["space_open"][0][0] + 0.02)
    rm = add("trig", "07 TRIGGER: freeze where the space behind X5 is measured open; gold space; THAT'S THE TRIGGER",
             [[0, e_step], [0.25, e_trig], [d, e_trig + 0.001]],
             [key(0, CAM_TRIG), key(d, orb([-2.35, 4.6], 10.0, 57, -8, 52), "inOut")],
             [lock("X5", 0.0, d + 0.2), mk("O5", 0.25, d + 0.2), space(SPACE, 0.25, d + 0.2, 1.15)],
             [{"type": "freeze", "from": 0.25, "to": r3(d)},
              {**ttl(["THAT'S THE", "TRIGGER"], [1], 0.2, d, 300, 104), "noOut": False}])
    gate("space_open", rm, 0.25, d)

    # 08 DIVE: replay angle from the dive start, O5 dives into the space ----------------------------------------------------
    d = dur["dive"]
    t_dv = L("dive", 1)
    e_dive = o(M["rel"] - 0.03)
    rm = add("dive", "08 DIVE (replay angle): O5 dives behind X5 into the space",
             [[0, e_trig], [0.25, o(EV["T7"] - 0.08)], [d, e_dive]],
             [key(0, CAM_DIVE), key(d, orb([-2.2, 4.2], 9.3, 56, -12, 52), "inOut")],
             after_rewind([mk("O5", 0.3, d + 0.2), route("O5", o(EV["T7"]), o(M["catch"]), t_dv - 0.1, d + 0.2),
                           space(SPACE, 0.3, d + 0.2, 1.05), lock("X5", 0.3, d + 0.2)]),
             [rewind(), chip("5 DIVES BEHIND HIM", t_dv - 0.05, d, "gold")])
    s_a, _ = gate("space_open", rm, 0.3, d)
    for it in shots[-1]["ov3"]:          # the space is drawn only where the validator says it is open
        if it["type"] == "openSpace":
            it["from"] = max(it["from"], s_a)

    # 09 PASS: release on "pass", catch on "Catch", layup on "Finish" -------------------------------------------------------
    d = dur["pass"]
    t_ps, t_ct, t_fn = L("pass", 3) + 0.05, L("pass", 4), L("pass", 5)
    rm = add("pass", "09 PASS: bounce pass on 'pass', catch on 'Catch', layup on 'Finish'",
             [[0, e_dive], [t_ps, o(M["rel"])], [t_ct, o(M["catch"])], [t_fn, o(M["lay"])], [d, min(PEND, o(M["make"] + 0.45))]],
             [key(0, CAM_DIVE), key(0.5, CAM_PASS, "inOut"), key(t_ct, CAM_PASS, "inOut"), key(d, CAM_PASS2, "inOut")],
             [lane("O1", "O5", GOLD, t_ps - 0.2, t_ct + 0.1, 1.7, dstAt=o(M["catch"])), space(SPACE, 0.0, t_ct, 1.05),
              mk("O5", 0.0, d + 0.2), glow(inv([[0, e_dive], [t_ps, o(M["rel"])], [t_ct, o(M["catch"])], [t_fn, o(M["lay"])], [d, min(PEND, o(M["make"] + 0.45))]], o(M["make"])), d + 0.2)],
             [chip("DIAGONAL BOUNCE PASS", 0.1, t_ct - 0.05, "gold"), chip("CATCH", t_ct, t_fn - 0.05, "gold"), chip("FINISH", t_fn, d, "gold")])
    gate("o5_open", rm, t_ps - 0.1, t_ct)

    # 10 TIMING: rewind; teaching ghost O5 dives TOO EARLY while X5 is still home -------------------------------------------
    d = dur["timing"]
    t_dont = L("timing", 5)
    e_t0, e_t1 = o(4.15), o(4.95)
    rm = add("timing", "10 TIMING (rewind): translucent teaching ghost of O5 dives too early while X5 is still home -> TOO EARLY",
             [[0, min(PEND, o(M["make"] + 0.45))], [0.28, e_t0], [d, e_t1]],
             [key(0, CAM_PASS2), key(0.35, CAM_TIME, "inOut"), key(d, CAM_TIME)],
             [{"type": "ghostBody", "player": "O5", "fromPlay": "EARLY", "color": "#E98A80", "opacity": 0.55, "from": 0.35, "to": r3(d + 0.25), "fin": 0.25},
              lock("X5", 0.35, d + 0.2), mk("O1", 0.35, d + 0.2),
              {"type": "blocked", "at": E((1.75, 1.95)), "from": r3(t_dont), "to": r3(d + 0.2)}],
             [rewind(), stamp("TIMING", 0.0, 0.6, 262), pin("X5", "STILL HOME", 0.7, t_dont - 0.1, "red"),
              chip("TOO EARLY", t_dont - 0.05, d, "red")])
    hh0, hh1 = gate("x5_home", rm, 0.3, d)
    assert hh1 >= d - 0.05, "the early ghost is shown only while X5 is really home"

    # 11 WAIT: the real timing (continuous from 10): X5 steps up, space opens, dive, catch ----------------------------------
    d = dur["wait"]
    t_up, t_att, t_left = L("wait", 4), L("wait", 7), L("wait", 12)
    rm = add("wait", "11 WAIT: X5 steps up on 'step up', the space opens on 'attack the space', catch on 'left'",
             [[0, e_t1], [t_up, o(5.1)], [t_att, o(VAL["truth_windows_owner_s"]["space_open"][0][0] + 0.02)], [t_left, o(M["catch"])], [d, o(M["lay"])]],
             [key(0, CAM_TIME), key(1.2, CAM_WAIT, "inOut"), key(d, CAM_WAIT)],
             [], [])
    f = fwd(rm)
    items = ce.items(f)
    shots[-1]["ov3"] = [x for x in items if x["type"] != "openSpace"] + [space(SPACE, gate("space_open", rm, t_att - 0.3, d)[0], t_left, 1.05),
                                                                         route("O5", o(EV["T7"]), o(M["catch"]), t_att, t_left + 0.2)]
    shots[-1]["screen"] = [chip("WAIT FOR THE STEP UP", 0.1, t_att - 0.1, "gold"), chip("THEN DIVE", t_att - 0.05, d, "gold")]

    # 12 CLOSE: final message over a wide replay of the finish --------------------------------------------------------------
    d = dur["close"]
    rm = add("close", "12 CLOSE: DON'T ATTACK WHERE THE ZONE IS. ATTACK THE SPACE IT LEAVES. over a wide replay",
             [[0, o(M["lay"])], [0.28, o(5.3)], [d, min(PEND, o(7.3))]],
             [key(0, CAM_CLOSE), key(d, CAM_CLOSE2, "inOut")],
             after_rewind([lane("O1", "O5", GOLD, inv([[0.28, o(5.3)], [d, o(7.3)]], o(M["rel"])) - 0.1, d + 0.2, 1.5, dstAt=o(M["catch"])),
                           glow(inv([[0.28, o(5.3)], [d, o(7.3)]], o(M["make"])), d + 0.2)]),
             [rewind(), {**ttl(["DON'T ATTACK WHERE", "THE ZONE IS."], [], 0.3, d, 250, 86), "noOut": False}])

    # 13 IQ: second half of the final message + logo; CTA added after render (apply_content_cta.py) ---------------------------
    d = dur["iq"]
    rm = add("iq", "13 IQ: ATTACK THE SPACE IT LEAVES. + E2A logo (CTA burnt in after render)",
             [[0, min(PEND, o(7.3))], [d, PEND]],
             [key(0, CAM_CLOSE2), key(d, orb([-0.9, 4.3], 13.2, 56, 0, 54), "inOut")],
             [],
             [{"type": "scrim", "opacity": 0.36, "from": 0.0, "to": r3(d + 0.2)},
              {**ttl(["ATTACK THE SPACE", "IT LEAVES."], [0, 1], 0.0, d, 250, 92), "noOut": False},
              {"type": "logo", "from": 0.2, "to": r3(d), "y": 1000, "width": 270}])

    for sh in shots:                     # every anchor inside its shot (qc-tactical3d)
        dd = dur[sh["id"]]
        for k in ("ov3", "screen"):
            sh[k] = [{**x, "from": r3(x["from"]), "to": r3(min(x["to"], dd))} for x in sh[k] if min(x["to"], dd) > x["from"]]
    kw = ["STOP", "OUT", "BEHIND", "top.", "spaced.", "pins", "baseline,", "screens", "gap.", "HAS", "step", "up.", "THAT", "trigger.",
          "dives", "space", "pass.", "Catch.", "Finish.", "timing", "early.", "Wait", "choose.", "IQ.", "layup", "ONE", "comfortably"]
    ep = {"id": f"e2a-23-baseline-backscreen-dive-v1-{mode}", "title": "DESTROY THE 2-3 ZONE", "fps": 30, "voice": voice,
          "tail": r3(t_end - words[-1]["end"]), "autoSfx": False, "pinV2": True, "env": env, "athleteRenderer": "v33", "words": words,
          "subtitleGroups": sub_groups(lines), "subtitleBlock": True, "subtitleCommas": True, "subtitleY": 1500,
          "keywords": kw, "gradeBottom": 0.3, "shots": shots, "plays": {"P": PLAY, "EARLY": EARLY}}
    if music:
        ep["music"] = {"src": music, "volume": 1}
    return {"episode": ep}, {"duration": t_end, "cuts": cuts, "dur": dur, "report": rep}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", default="A", choices=["A", "B", "C"])
    ap.add_argument("--voice")
    ap.add_argument("--music")
    ap.add_argument("--env", default="cinema")
    ap.add_argument("--cover", action="store_true", help="Reel cover: one frozen frame of the trigger (rendered with remotion still)")
    a = ap.parse_args()
    if a.cover:
        # the measured trigger: X5 up, the gold space open behind him, O5 starting the dive, O1 in the gap
        et_ = o(VAL["truth_windows_owner_s"]["space_open"][0][0] + 0.02)
        ws = [{"text": "DESTROY", "start": 0.0, "end": 0.4}]
        ep = {"id": "e2a-23-baseline-backscreen-dive-v1-cover", "title": "DESTROY THE 2-3 ZONE", "fps": 30, "voice": "bsdive23/music-A.mp3", "tail": 2.6, "autoSfx": False,
              "pinV2": True, "env": a.env, "athleteRenderer": "v33", "words": ws, "subtitleGroups": [], "noSubtitles": True, "subtitleY": 2400,
              "gradeBottom": 0.3, "plays": {"P": PLAY},
              "shots": [{"id": "cover", "name": "COVER: the trigger frozen", "at": 0.0, "play": "P", "remap": [[0, et_], [3.0, et_ + 0.001]],
                         "camera": [{"at": 0, "rig": orb([-2.1, 4.9], 10.6, 56, -14, 52)}],
                         "ov3": [lock("X5", 0.0, 3.0), mk("O5", 0.0, 3.0), mk("O1", 0.0, 3.0), space(SPACE, 0.0, 3.0, 1.15),
                                 route("O5", o(EV["T7"]), o(M["catch"]), 0.0, 3.0)],
                         "screen": [{**ttl(["DESTROY", "THE 2-3 ZONE"], [1], 0.0, 3.0, 300, 150), "noOut": False},
                                    {"type": "logo", "from": 0.0, "to": 3.0, "y": 1560, "width": 230}]}]}
        json.dump({"episode": ep}, open(a.out, "w"))
        print("cover props", a.out)
        sys.exit(0)
    lines = LINES_HOOK[a.mode] + BODY
    words = json.load(open(os.path.join(BD, f"bsdive23-{a.mode}.words.json")))
    words = [{**x, "text": "2-3" + x["text"][len("two-three"):] if x["text"].lower().startswith("two-three") else x["text"]} for x in words]
    props, meta = build(words, a.voice or f"bsdive23/mix-{a.mode}.wav", a.music, a.env, lines, a.mode)
    json.dump(props, open(a.out, "w"))
    print(json.dumps(meta, indent=0))
