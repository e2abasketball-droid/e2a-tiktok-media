#!/usr/bin/env python3
"""E2A SPORTS - BASKETBALL IQ - TWO SCREENS. FOUR WAYS TO SCORE. vs the 2-1-2 zone (owner brief 2026-12-02 23:49Z).

FOUR validated possessions (tactical/specs/_gen-tsfw.py -> tactical/plays/tsfw-{cut,three,inside,extra}.json, validator
tools/tsfw_validate.py PASS for all four, shared decision point D = owner 4.00 s) told in 12 shots anchored to the words
of ONE Nathaniel take:
  01 HOOK    frame 0 = the 2-1-2 set with the coverage on, STOP PASSING title; "Two screens" plants both screen tags;
             "FOUR ways" flashes the four read tabs one by one (teaser, no answer shown).
  02 SETUP   O1 attacks over both screens; X1 / X2 held (white rings while the validator says held); freeze-ish at D:
             DEFENSIVE DECISION spotlight on X3 + X5 ("who stops the ball?").
  03 READ 1  BASELINE CUT (the reference play): X3 steps up -> Space Reveal behind him -> O3 cut -> pass -> layup.
  04 Q2      tactical rewind to D (play three): spotlight X3, "STAYS HOME?".
  05 READ 2  OPEN THREE: nobody closes out, shooting window on the floor, three.
  06 Q3      rewind to D (play inside): spotlight X5, "MIDDLE DEFENDER?".
  07 READ 3  INSIDE PASS: X5 steps out -> the middle opens -> O5 dives -> lob over X5 -> layup.
  08 R4 A    rewind to D (play extra): read 1 again, "WATCH THE LAST DEFENDER".
  09 R4 B    X5 rotates to the cutter (slow motion), red route, "NOW WHAT?".
  10 R4 C    extra pass: Space Reveal behind X5, bounce pass O3 -> O5, layup, 4/4.
  11 CLOSE   rewind: wide replay of the common action, all four tabs lit, READ THE DEFENSE.
  12 OUTRO   "Follow for more European basketball": logo, the picture returns to the frame-0 composition (loop).
Every claim on screen is gated by the validator's truth windows (owner s -> engine s = +OFF).
  python3 tactical/episodes/_gen-tsfw.py --out props.json [--mode A|B] [--music p] [--voice p] [--cover]"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
sys.path.insert(0, D)
from _e2a_space_reveal import SpaceReveal  # noqa: E402

BD = os.path.join(D, "tsfw")
READS = {"C": "cut", "S": "three", "I": "inside", "E": "extra"}
PLAYS = {k: json.load(open(os.path.join(T, "tactical", "plays", f"tsfw-{r}.json"))) for k, r in READS.items()}
VAL = {k: json.load(open(os.path.join(BD, "validation", f"tsfw-{r}-validation.json"))) for k, r in READS.items()}
for k, v in VAL.items():
    assert v["verdict"] == "PASS", (k, v["verdict"])
assert json.load(open(os.path.join(BD, "validation", "decision-point-state.json")))["verdict"] == "PASS"
CAN = {k: json.load(open(os.path.join(T, "tactical", "tsfw", f"e2a_tsfw-{r}.json"))) for k, r in READS.items()}
OFF = CAN["C"]["coordinates"]["engine_offset_s"]
M = {k: c["timeline_owner_s"] for k, c in CAN.items()}
EV = {k: v["event_timeline_owner_s"] for k, v in VAL.items()}
DP = CAN["C"]["decision_point_owner_s"]
GOLD, WHITE, RED, GREEN = "#C9A24D", "#FFFFFF", "#E5483A", "#3FB27F"
o = lambda t: round(t + OFF, 3)
E = lambda p: [round(-p[0], 3), round(p[1], 3)]
r3 = lambda x: round(x, 3)
TRUTH = {k: {n: [[a + OFF, b + OFF] for a, b in w] for n, w in v["truth_windows_owner_s"].items()} for k, v in VAL.items()}
PEND = {k: p["duration"] for k, p in PLAYS.items()}
SPOT = E(tuple(CAN["C"]["spots"]["SPOT"]))
TABS = ["CUT", "THREE", "INSIDE", "EXTRA"]

LINES_HOOK = {"A": [("hook", "STOP passing around the zone. Two screens. FOUR ways to score.")],
              "B": [("altB", "The two-one-two zone looks solid... until two screens hit it.")]}
BODY = [("setup", "Screen both top defenders... and attack the gap."),
        ("r1", "If the low defender steps up... your corner player cuts behind him. Easy finish."),
        ("q2", "But what if he stays home?"),
        ("r2", "If nobody closes out... you've got the three."),
        ("q3", "What if the MIDDLE defender steps out?"),
        ("r3", "Your screener dives into the space he leaves behind."),
        ("r4a", "Now watch the last defender."),
        ("r4b", "He rotates to stop the cut."),
        ("r4c", "Don't force the finish. Make the EXTRA pass."),
        ("close", "Same action. Four different answers. Read the defense."),
        ("cta", "Follow for more European basketball.")]


def sub_groups(lines, cap=6):
    """one cue per sentence; a sentence longer than `cap` words is split in two halves (2-line block stays in the safe area)"""
    out = []
    for _, t in lines:
        n = 0
        for w in t.split():
            n += 1
            if w[-1] in ".?!" or w.endswith("..."):
                out += [n] if n <= cap else [n - n // 2, n // 2]
                n = 0
        if n:
            out += [n] if n <= cap else [n - n // 2, n // 2]
    return out


orb = lambda tg, dist, pitch, yaw=0, fov=52: {"type": "orbit", "target": [tg[0], tg[1], 0.6], "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
key = lambda at, rig, ease=None: {"at": round(at, 3), "rig": rig, **({"ease": ease} if ease else {})}
# cameras (engine coords: the action is on the owner's right = engine x < 0). Basket at the top in every shot.
CAM_OPEN0 = orb([0.6, 7.1], 18.5, 55, 6)            # frame 0: top line + screeners + O1, medium-close
CAM_OPEN = orb([0.1, 6.3], 20.5, 56, 3)             # all ten
CAM_SETUP = orb([-1.0, 6.6], 18.0, 56, -4)           # tracks O1 over both screens
CAM_DP = orb([-2.0, 5.2], 18.2, 57, -6)              # STABLE TACTICAL MASTER at the decision point (reads 1-4 start here)
CAM_R1 = orb([-3.0, 4.6], 15.0, 56, -12)             # X3 step-up, baseline lane, O3, O1
CAM_R1B = orb([-2.4, 3.6], 13.6, 54, -16)            # tighter on the finish
CAM_R2 = orb([-2.9, 6.0], 14.8, 53, -18)             # shooting window: O1 and the nearest defenders
CAM_R2B = orb([-2.4, 5.0], 15.5, 54, -12)            # ball to the rim
CAM_R3 = orb([-2.0, 5.0], 16.2, 57, -8)              # X5, the middle and O5
CAM_R3B = orb([-1.3, 3.9], 14.6, 55, -6)
CAM_R4B = orb([-1.6, 3.6], 13.4, 55, -10)            # second rotation, O3 / X5 / O5
CAM_R4C = orb([-0.6, 3.2], 12.6, 53, 2)              # extra pass + finish, shifts toward O5
CAM_CLOSE = orb([0.2, 6.4], 21.5, 56, 3, 52)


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
    """the part of [fr, to] (shot s) where the validator says claim `name` is TRUE for that play; fails if never"""
    win = TRUTH[play][name]
    ok = [x / 30 for x in range(int(fr * 30), int(to * 30) + 1) if any(a <= ptime(remap, x / 30) <= b for a, b in win)]
    assert ok, f"claim {play}:{name} is never true in [{fr}, {to}]"
    return r3(max(fr, ok[0])), r3(min(to, ok[-1]))


def check_speed(rm, sid, cap=1.25):
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if b > a and pb > pa and (pb - pa) / (b - a) > cap:
            raise AssertionError(f"{sid}: remap segment {a}->{b} runs at {(pb - pa) / (b - a):.2f}x")


ttl = lambda lines, gold, fr, to, y=250, size=100, **kw: {"type": "title", "lines": lines, "gold": gold, "reveal": "mask", "from": r3(fr), "to": r3(to), "y": y, "size": size, **kw}
chip = lambda text, fr, to, tone="gold", y=330, size=66: {"type": "chip", "text": text, "tone": tone, "align": "center", "size": size, "from": r3(fr), "to": r3(to), "y": y}
pin = lambda p, text, fr, to, tone="red", size=42: {"type": "pin", "player": p, "text": text, "tone": tone, "from": r3(fr), "to": r3(to), "size": size}
mk = lambda p, fr, to: {"type": "marker", "player": p, "team": "attack" if p[0] == "O" else "defense", "from": r3(fr), "to": r3(to)}
lane = lambda src, dst, col, fr, to, w=1.6, **kw: {"type": "passLane", "src": src, "dst": dst, "color": col, "w": w, "from": r3(fr), "to": r3(to), **kw}
route = lambda p, t0, t1, fr, to, col=GOLD, w=0.14, **kw: {"type": "route", "player": p, "t0": r3(t0), "t1": r3(t1), "color": col, "draw": 0.9, "width": w, "consume": False, "from": r3(fr), "to": r3(to), **kw}
stamp = lambda text, fr, to, y=395: {"type": "stamp", "text": text, "tone": "gold", "y": y, "instant": True, "from": r3(fr), "to": r3(to)}
cov = lambda fr, to, **kw: {"type": "coverage", "scheme": "2-1-2", "stable": True, "labelYaw": 90, "from": r3(fr), "to": r3(to), **kw}
space = lambda at, fr, to, r=1.0, col=GOLD: {"type": "openSpace", "at": at, "r": r, "color": col, "from": r3(fr), "to": r3(to)}
glow = lambda fr, to: {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(fr), "to": r3(to)}
rewind = lambda: {"type": "rewind", "from": 0.0, "to": 0.32}
lock = lambda p, fr, to, col=RED, size=0.85: {"type": "lockRing", "player": p, "color": col, "size": size, "from": r3(fr), "to": r3(to)}
stag = lambda scr, vs, n, label, plant, fr, to, off=(-1.3, 0.6): {"type": "screenTag", "player": scr, "vs": vs, "n": n, "label": label, "plantAt": r3(plant), "yaw": 0,
                                                                     "labelOffset": list(off), "size": 0.7, "from": r3(fr), "to": r3(to)}
reads = lambda keys, fr, to, y=228, size=46, labels=None: {"type": "reads", "labels": labels or TABS, "keys": [[r3(a), n] for a, n in keys], "y": y, "size": size,
                                                           "from": r3(fr), "to": r3(to), "fadeIn": False, "fadeOut": False}


def after_rewind(items, t=0.34):
    return [{**x, "from": max(t, x["from"])} for x in items if x["to"] > t]


def line_words(words, lines):
    res, i = {}, 0
    norm = lambda s: "".join(c for c in s.lower() if c.isalnum()).replace("212", "twoonetwo")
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
    hook = lines[0][0]
    s0 = lambda k: W[k][0]["start"]
    t_end = r3(W["cta"][-1]["end"] + 2.6)           # room for the content CTA after the last word (>= 2.5 s moving outro)
    fr30 = lambda x: round(round(x * 30) / 30, 4)
    order = [k for k, _ in lines]
    cuts = {order[0]: 0.0}
    for k in order[1:]:
        cuts[k] = fr30(s0(k) - 0.12)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda line, i: W[line][i]["start"] - cuts[line]
    shots, rep = [], {}

    def add(sid, name, rm, cam, ov3, screen, play="C", tabs=None, rw=None, tabs_from=0.0):
        """rw = the play just shown: the first RW s are a separate shot that rewinds THAT play (no jump at the cut) back to
        rm[1][1] (<= the decision point, where every read is identical within 5 cm), then `play` continues from there."""
        dd = dur[sid]
        rm = [[r3(a), r3(b)] for a, b in rm]
        if rw is None:
            check_speed(rm, sid)
            assert all(0 <= b <= PEND[play] for _, b in rm), (sid, rm)
            if tabs is not None:
                screen = screen + [reads(tabs, tabs_from, dd + 0.05)]
            shots.append({"id": sid, "name": name, "at": cuts[sid], "play": play, "remap": rm, "camera": cam, "ov3": ov3, "screen": screen, "_dur": dd})
            return rm
        RW = 0.3
        assert rm[1][0] == RW and rm[1][1] <= o(DP) + 1e-6, (sid, rm)
        pre_rm = [[0, r3(min(PEND[rw], rm[0][1]))], [RW, rm[1][1]]]
        assert all(0 <= b <= PEND[rw] for _, b in pre_rm), (sid, pre_rm)
        clip = lambda xs, a, b, sh: [{**x, "from": r3(max(a, x["from"]) - sh), "to": r3(min(b, x["to"]) - sh)} for x in xs if x["to"] > a and x["from"] < b]
        pre_screen = clip(screen, 0.0, RW, 0.0)
        main_rm = [[r3(a - RW), b] for a, b in rm if a >= RW]
        check_speed(main_rm, sid)
        assert all(0 <= b <= PEND[play] for _, b in main_rm), (sid, main_rm)
        # the camera HOLDS during the rewind and cuts to the new framing under the end of the rewind flash
        main_cam = [{**k, "at": r3(max(0.0, k["at"] - RW))} for k in cam if k["at"] >= RW]
        main_cam[0].pop("ease", None)
        assert main_cam[0]["at"] == 0.0, (sid, main_cam)
        main_screen = clip(screen, RW, 99, RW)
        if tabs is not None:
            pre_screen.append(reads([k for k in tabs if k[0] < RW] or [[0.0, tabs[0][1]]], 0.0, RW + 0.05))
            mt = [[0.0, n] for a, n in tabs if a < RW][-1:] + [[r3(a - RW), n] for a, n in tabs if a >= RW]
            main_screen.append(reads(mt, 0.0, dd - RW + 0.05))
        shots.append({"id": sid + "_rw", "name": name.split(":")[0] + ": REWIND of the play just shown", "at": cuts[sid], "play": rw,
                      "remap": pre_rm, "camera": [cam[0]], "ov3": [], "screen": pre_screen, "_dur": RW})
        shots.append({"id": sid, "name": name, "at": r3(cuts[sid] + RW), "play": play, "remap": main_rm, "camera": main_cam,
                      "ov3": clip(ov3, RW, 99, RW), "screen": main_screen, "_dur": r3(dd - RW)})
        return rm

    def sr_items(play, rm, helper, cutter, passer, ev, **kw):
        """Space Reveal on the shot clock (engine events -> shot time through the remap)"""
        sr = SpaceReveal(os.path.join(BD, f"tsfw-{READS[play]}.frames.json"), ev, helper=helper, cutter=cutter, passer=passer, **kw)
        to_shot = lambda et_: inv(rm, min(max(et_, rm[0][1]), rm[-1][1]))
        return sr, sr.items(to_shot)

    # ------------------------------------------------------------------------------------------------- 01 HOOK
    d = dur[hook]
    hw = W[hook]
    find = lambda pred: next((i for i, x in enumerate(hw) if pred(x["text"].strip(".,!?").upper())), None)
    if mode == "A":
        i_two, i_four = find(lambda s: s == "TWO"), find(lambda s: s == "FOUR")
        t_two, t_four = hw[i_two]["start"], hw[i_four]["start"]
        # real clock from the set: the screeners arrive under "Two screens"
        e0 = o(1.95) - (t_two + 0.25)
        e0 = max(o(-0.3), e0)
        rm = add("hook", "01 HOOK: the 2-1-2 set (coverage), STOP PASSING title on frame 0; both screens planted on 'Two screens'; four read tabs flash on 'FOUR ways'",
                 [[0, e0], [d, min(o(2.9), e0 + d)]],
                 [key(0, CAM_OPEN0), key(d, CAM_OPEN, "inOut")],
                 [cov(0.0, t_two - 0.1, mode="active", active=["X1", "X2", "X3", "X4", "X5"], dim=0.35,
                      activeKeys=[[0.0, ["X1", "X2"]], [max(0.5, t_two - 0.9), ["X1", "X2", "X3", "X4", "X5"]]]),
                  stag("O2", "X1", 1, "SCREEN", o(1.95), t_two - 0.05, d + 0.2, (1.3, 0.6)),
                  stag("O5", "X2", 2, "SCREEN", o(1.95), t_two + 0.25, d + 0.2, (-1.4, 0.7))],
                 [{**ttl(["STOP PASSING", "AROUND THE ZONE"], [1], 0.0, t_two - 0.1, 250, 92), "reveal": "block", "noOut": False},
                  chip("2 SCREENS", t_two - 0.05, t_four - 0.1, "gold", 340, 84),
                  chip("4 WAYS TO SCORE", t_four - 0.05, d, "gold", 340, 84)],
                 tabs=[[0.0, -1], [t_four, 0], [t_four + 0.16, 1], [t_four + 0.32, 2], [t_four + 0.48, 3], [t_four + 0.66, -1]], tabs_from=t_four - 0.1)
        rm_hook = rm
        gate("C", "shape_212", rm, 0.0, t_two)
    else:
        i_two = find(lambda s: s == "TWO" and True)
        idx = [i for i, x in enumerate(hw) if x["text"].strip(".,!?").upper() == "TWO"]
        t_two = hw[idx[-1]]["start"] if idx else d * 0.6
        e0 = max(o(-0.3), o(1.95) - (t_two + 0.25))
        rm = add("altB", "01 HOOK B: the 2-1-2 set (coverage) 'looks solid'; both screens hit on 'two screens hit it'",
                 [[0, e0], [d, min(o(2.9), e0 + d)]],
                 [key(0, CAM_OPEN0), key(d, CAM_OPEN, "inOut")],
                 [cov(0.0, t_two - 0.1, mode="active", active=["X1", "X2", "X3", "X4", "X5"], dim=0.35),
                  stag("O2", "X1", 1, "SCREEN", o(1.95), t_two - 0.05, d + 0.2, (1.3, 0.6)),
                  stag("O5", "X2", 2, "SCREEN", o(1.95), t_two + 0.2, d + 0.2, (-1.4, 0.7))],
                 [{**ttl(["THE 2-1-2", "LOOKS SOLID"], [1], 0.0, t_two - 0.1, 250, 96), "reveal": "block", "noOut": False},
                  chip("2 SCREENS · 4 WAYS TO SCORE", t_two - 0.05, d, "gold", 340, 70)],
                 tabs=[[0.0, -1]], tabs_from=t_two - 0.05)
        rm_hook = rm
        gate("C", "shape_212", rm, 0.0, t_two)
    e_hook = rm_hook[-1][1]

    # ------------------------------------------------------------------------------------------------- 02 SETUP
    d = dur["setup"]
    t_gap = L("setup", 6)
    rm = add("setup", "02 SETUP: O1 attacks over both screens; X1 / X2 held (white rings gated x1_held / x2_held); spotlight X3 + X5 at the decision point",
             [[0, e_hook], [t_gap, o(3.55)], [d, o(DP)]],
             [key(0, CAM_OPEN), key(1.0, CAM_SETUP, "inOut"), key(d, CAM_DP, "inOut")],
             [stag("O2", "X1", 1, "SCREEN", o(1.95), 0.0, d * 0.55, (1.3, 0.6)), stag("O5", "X2", 2, "SCREEN", o(1.95), 0.0, d * 0.7, (-1.4, 0.7)),
              mk("O1", 0.0, d + 0.2), route("O1", o(2.1), o(4.9), 0.1, d + 0.2, GOLD, 0.13),
              lock("X1", 0.2, d * 0.6, WHITE, 0.8), lock("X2", 0.2, d * 0.75, WHITE, 0.8)],
             [chip("SCREEN THE TOP LINE", 0.1, t_gap - 0.1, "gold"), chip("ATTACK THE GAP", t_gap - 0.05, d - 0.6, "gold")],
             tabs=[[0.0, -1]])
    a1, b1 = gate("C", "x1_held", rm, 0.2, d)
    a2, b2 = gate("C", "x2_held", rm, 0.2, d)
    for it in shots[-1]["ov3"]:
        if it["type"] == "lockRing" and it["player"] == "X1":
            it["from"], it["to"] = a1, b1
        if it["type"] == "lockRing" and it["player"] == "X2":
            it["from"], it["to"] = a2, b2
    # DEFENSIVE DECISION spotlight in the last 0.6 s: X3 + X5 (who stops the ball?)
    shots[-1]["ov3"] += [lock("X3", d - 0.6, d + 0.2, GOLD, 0.95), lock("X5", d - 0.6, d + 0.2, GOLD, 0.95)]
    shots[-1]["screen"].append(chip("WHO STOPS THE BALL?", d - 0.55, d, "gold"))

    # ------------------------------------------------------------------------------------------------- 03 READ 1
    d = dur["r1"]
    Mc, Ec = M["C"], EV["C"]
    t_up, t_cuts, t_easy = L("r1", 5), L("r1", 8), L("r1", 12)
    rm = add("r1", "03 READ 1 BASELINE CUT (reference play): X3 steps up on 'steps up', Space Reveal behind him, O3 cuts on 'cuts', pass, layup on 'Easy finish'",
             [[0, o(DP)], [t_up, o(Ec["X3 steps up"] + 0.1)], [t_cuts, o(Ec["O3 cuts"] + 0.15)], [t_easy, o(Mc["catch2"] + 0.15)],
              [d, min(PEND["C"], o(Mc["make"] + 0.5))]],
             [key(0, CAM_DP), key(t_up, CAM_R1, "inOut"), key(d, CAM_R1B, "inOut")],
             [], [stamp("1/4 · BASELINE CUT", t_easy - 0.05, d), chip("LOW DEFENDER STEPS UP", 0.2, t_cuts - 0.1, "red"),
                  chip("CUT BEHIND HIM", t_cuts - 0.05, t_easy - 0.1, "gold")],
             tabs=[[0.0, -1], [t_easy, 0]])
    ev = {"DEFENDER_HELP_COMMIT": o(Ec["X3 steps up"]), "BASELINE_CUT_START": o(Ec["O3 cuts"]), "PASSING_LANE_OPEN": o(Mc["rel"] - 0.15),
          "HIGH_LOW_PASS_RELEASE": o(Mc["rel"]), "CUTTER_CATCH": o(Mc["catch2"])}
    sr, items = sr_items("C", rm, "X3", "O3", "O1", ev)
    shots[-1]["ov3"] += items + [glow(inv(rm, o(Mc["make"])), d + 0.2)]
    rep["r1_space"] = sr.report
    gate("C", "x3_out", rm, t_up, t_easy)
    gate("C", "baseline_open", rm, t_up, t_easy)

    # ------------------------------------------------------------------------------------------------- 04 Q2 (rewind)
    d = dur["q2"]
    rm = add("q2", "04 Q2 (tactical rewind to the decision point, play THREE): spotlight X3, STAYS HOME?",
             [[0, o(Mc["make"] + 0.5)], [0.3, o(DP - 0.9)], [d, o(DP - 0.9) + (d - 0.3) * 0.95]],
             [key(0, CAM_R1B), key(0.3, CAM_DP), key(d, CAM_DP)],
             after_rewind([lock("X3", 0.35, d + 0.2, GOLD, 0.95)]),
             [rewind(), stamp("SAME PLAY", 0.0, 0.7), chip("STAYS HOME?", L("q2", 4) - 0.1, d, "gold")],
             play="S", tabs=[[0.0, 0], [0.4, -1]], rw="C")
    e_q2 = rm[-1][1]

    # ------------------------------------------------------------------------------------------------- 05 READ 2
    d = dur["r2"]
    Ms = M["S"]
    t_nob, t_three = L("r2", 1), L("r2", 7)
    rm = add("r2", "05 READ 2 OPEN THREE: X3 / X5 stay home, nobody closes out, shooting window on the floor, release before 'the three', make",
             [[0, e_q2], [t_three - 0.25, o(Ms["shot"])], [d, min(PEND["S"], o(Ms["make"] + 0.35))]],
             [key(0, CAM_DP), key(0.8, CAM_R2, "inOut"), key(d, CAM_R2B, "inOut")],
             [lock("X3", 0.0, t_three, WHITE, 0.85), lock("X5", 0.0, t_three, WHITE, 0.85)],
             [chip("NOBODY CLOSES OUT", t_nob - 0.05, t_three - 0.1, "gold"), stamp("2/4 · OPEN THREE", t_three - 0.05, d)],
             play="S", tabs=[[0.0, -1], [t_three, 1]])
    w0, w1 = gate("S", "o1_open", rm, 0.0, t_three)
    shots[-1]["ov3"].append(space(SPOT, w0, inv(rm, o(Ms["shot"])) + 0.2, 1.25, GREEN))
    gate("S", "x3_home", rm, 0.0, inv(rm, o(EV["S"]["O1 at his spot"])))
    shots[-1]["ov3"].append(glow(inv(rm, o(Ms["make"])), d + 0.2))

    # ------------------------------------------------------------------------------------------------- 06 Q3 (rewind)
    d = dur["q3"]
    rm = add("q3", "06 Q3 (rewind to the decision point, play INSIDE): spotlight X5, the middle defender",
             [[0, o(Ms["make"] + 0.35)], [0.3, o(DP - 0.6)], [d, min(o(DP + 0.25), o(DP - 0.6) + (d - 0.3))]],
             [key(0, CAM_R2B), key(0.3, CAM_DP), key(d, CAM_R3, "inOut")],
             after_rewind([lock("X5", 0.35, d + 0.2, GOLD, 0.95)]),
             [rewind(), stamp("SAME PLAY", 0.0, min(0.7, L("q3", 3) - 0.2)), chip("THE MIDDLE DEFENDER", L("q3", 3) - 0.1, d, "gold")],
             play="I", tabs=[[0.0, 1], [0.4, -1]], rw="S")
    e_q3 = rm[-1][1]

    # ------------------------------------------------------------------------------------------------- 07 READ 3
    d = dur["r3"]
    Mi, Ei = M["I"], EV["I"]
    t_dives, t_space = L("r3", 2), L("r3", 5)
    rm = add("r3", "07 READ 3 INSIDE PASS: X5 out, the middle opens (Space Reveal), O5 dives on 'dives', lob over X5, layup",
             [[0, e_q3], [t_dives, o(Ei["O5 dives"] + 0.15)], [t_space + 0.65, o(Mi["catch2"])], [d, min(PEND["I"], o(Mi["make"] + 0.3))]],
             [key(0, CAM_R3), key(d, CAM_R3B, "inOut")],
             [], [chip("MIDDLE STEPS OUT", 0.05, t_dives - 0.1, "red"), stamp("3/4 · INSIDE PASS", t_space - 0.05, d)],
             play="I", tabs=[[0.0, -1], [t_space, 2]])
    ev = {"DEFENDER_HELP_COMMIT": o(Ei["X5 steps out"]), "BASELINE_CUT_START": o(Ei["O5 dives"]), "PASSING_LANE_OPEN": o(Mi["rel"] - 0.15),
          "HIGH_LOW_PASS_RELEASE": o(Mi["rel"]), "CUTTER_CATCH": o(Mi["catch2"])}
    sr, items = sr_items("I", rm, "X5", "O5", "O1", ev, min_clear=1.2)
    shots[-1]["ov3"] += items + [glow(inv(rm, o(Mi["make"])), d + 0.2)]
    rep["r3_space"] = sr.report
    gate("I", "middle_open", rm, t_dives, d)

    # ------------------------------------------------------------------------------------------------- 08 R4A (rewind, read 1 again)
    d = dur["r4a"]
    Me, Ee = M["E"], EV["E"]
    rm = add("r4a", "08 READ 4 begins (rewind, play EXTRA): read 1 again, X3 steps up, O3 cuts; WATCH THE LAST DEFENDER (X5 ring)",
             [[0, o(Mi["make"] + 0.3)], [0.3, o(DP)], [d, o(Me["rel"] - 0.05)]],
             [key(0, CAM_R3B), key(0.3, CAM_DP), key(d, CAM_R1, "inOut")],
             after_rewind([route("O3", o(Ee["O3 cuts"]), o(Me["catch2"]), 0.4, d + 0.2, GOLD, 0.12), lock("X5", L("r4a", 1), d + 0.2, GOLD, 1.0)]),
             [rewind(), chip("WATCH THE LAST DEFENDER", L("r4a", 1) - 0.05, d, "gold")],
             play="E", tabs=[[0.0, 2], [0.4, -1]], rw="I")
    e_a = rm[-1][1]

    # ------------------------------------------------------------------------------------------------- 09 R4B (second rotation, slow)
    d = dur["r4b"]
    t_rot, t_cut = L("r4b", 1), L("r4b", 5)
    e_b = o(Me["catch2"] + 0.35)
    rm = add("r4b", "09 READ 4: X5 ROTATES to the cutter (slow motion ~0.5x), red route; the easy finish is gone; NOW WHAT?",
             [[0, e_a], [d, e_b]],
             [key(0, CAM_R1), key(d, CAM_R4B, "inOut")],
             [lock("X5", 0.0, d + 0.2, RED, 1.0), route("X5", o(Ee["X5 rotates"]), o(Me["catch2"] + 0.4), 0.05, d + 0.2, RED, 0.12),
              lane("O1", "O3", GOLD, 0.0, inv([[0, e_a], [d, e_b]], o(Me["catch2"])), 1.4, dstAt=o(Me["catch2"]))],
             [chip("HE ROTATES TO THE CUT", t_rot - 0.05, d - 0.5, "red"), chip("NOW WHAT?", d - 0.45, d, "gold", 330, 80)],
             play="E", tabs=[[0.0, -1]])
    rep["r4b_speed"] = r3((e_b - e_a) / d)
    gate("E", "x5_help", rm, 0.0, d)

    # ------------------------------------------------------------------------------------------------- 10 R4C (extra pass)
    d = dur["r4c"]
    t_dont, t_make, t_extra = L("r4c", 0), L("r4c", 4), L("r4c", 6)
    rm = add("r4c", "10 READ 4 EXTRA PASS: O3 does not force it; space behind X5 (O5); bounce pass on 'EXTRA', layup",
             [[0, e_b], [t_extra, o(Me["rel2"])], [t_extra + 0.45, o(Me["catch3"])], [d, min(PEND["E"], o(Me["make"] + 0.45))]],
             [key(0, CAM_R4B), key(t_extra, CAM_R4C, "inOut"), key(d, CAM_R4C)],
             [lock("X5", 0.0, t_extra, RED, 1.0),
              lane("O3", "O5", GOLD, max(0.1, t_extra - 0.6), t_extra + 0.5, 1.7, dstAt=o(Me["catch3"])),
              mk("O5", 0.0, d + 0.2)],
             [chip("DON'T FORCE IT", t_dont - 0.05, t_make - 0.1, "gold"), stamp("4/4 · THE EXTRA PASS", t_extra - 0.05, d)],
             play="E", tabs=[[0.0, -1], [t_extra, 3]])
    f0, _ = gate("E", "o5_open", rm, 0.0, t_extra + 0.5)
    shots[-1]["ov3"].append(space(E((-0.35, 2.75)), f0, t_extra + 0.45, 1.0))
    shots[-1]["ov3"].append(glow(inv(rm, o(Me["make"])), d + 0.2))

    # ------------------------------------------------------------------------------------------------- 11 CLOSE
    d = dur["close"]
    t_four, t_read = L("close", 2), L("close", 5)
    rm = add("close", "11 CLOSE (rewind): wide replay of the common action; all four tabs lit; READ THE DEFENSE",
             [[0, o(Me["make"] + 0.45)], [0.3, o(1.6)], [d, min(o(DP), o(1.6) + (d - 0.3) * 1.0)]],
             [key(0, CAM_R4C), key(0.3, CAM_CLOSE), key(d, CAM_CLOSE)],
             after_rewind([stag("O2", "X1", 1, "SCREEN", o(1.95), 0.4, d + 0.2, (1.3, 0.6)), stag("O5", "X2", 2, "SCREEN", o(1.95), 0.4, d + 0.2, (-1.4, 0.7))]),
             [rewind(), chip("SAME ACTION", 0.35, t_four - 0.1, "gold"), chip("4 DIFFERENT ANSWERS", t_four - 0.05, t_read - 0.1, "gold"),
              {**ttl(["READ THE", "DEFENSE."], [1], t_read - 0.05, d, 250, 104), "noOut": False}],
             tabs=[[0.0, -1], [t_four, 99]], rw="E")

    # ------------------------------------------------------------------------------------------------- 12 OUTRO (loop)
    d = dur["cta"]
    rm = add("cta", "12 OUTRO: FOLLOW line + logo; the picture eases back to the frame-0 composition (loop); content CTA burnt in later",
             [[0, rm[-1][1]], [0.3, rm[-1][1] + 0.05], [d, rm[-1][1] + 0.05 + (d - 0.3) * 0.2]],
             [key(0, CAM_CLOSE), key(d, CAM_OPEN0, "inOut")],
             [], [{"type": "scrim", "opacity": 0.3, "from": 0.0, "to": r3(d + 0.2)},
                  {"type": "logo", "from": 0.1, "to": r3(d), "y": 330, "width": 250}],
             tabs=[[0.0, 99]])

    # four-read tabs: an unrevealed read shows "?" (the viewer sees how many answers are still hidden); one continuous strip
    revealed, allr = 0, []
    for sh in shots:
        new = []
        for it in sh["screen"]:
            if it.get("type") != "reads":
                new.append(it)
                continue
            if sh["id"] in ("hook", "altB"):      # the hook only flashes the numbers: no read is named yet
                new.append({**it, "labels": ["?"] * 4})
                allr.append(new[-1])
                continue
            cuts_ = [it["from"]] + [a for a, n in it["keys"] if it["from"] < a < it["to"] and (4 if n == 99 else n + 1) > revealed] + [it["to"]]
            for a, b in zip(cuts_, cuts_[1:]):
                for k, n in it["keys"]:
                    if k <= a + 1e-6 and n >= 0:
                        revealed = max(revealed, 4 if n == 99 else n + 1)
                seg = {**it, "from": r3(a), "to": r3(b), "labels": TABS[:revealed] + ["?"] * (4 - revealed)}
                new.append(seg)
                allr.append(seg)
        sh["screen"] = new
    if allr:
        allr[0]["fadeIn"] = True
        allr[-1]["fadeOut"] = True
    for sh in shots:                     # every anchor inside its shot (qc-tactical3d)
        dd = sh.pop("_dur")
        for k in ("ov3", "screen"):
            sh[k] = [{**x, "from": r3(max(0.0, x["from"])), "to": r3(min(x["to"], dd))} for x in sh[k] if min(x["to"], dd) > max(0.0, x["from"])]
    kw = ["STOP", "Two", "FOUR", "gap.", "steps", "behind", "him.", "home?", "nobody", "three.", "MIDDLE", "dives", "space", "watch",
          "last", "rotates", "force", "EXTRA", "Four", "Read", "solid...", "two"]
    ep = {"id": f"e2a-two-screens-four-ways-v1-{mode}", "title": "TWO SCREENS. FOUR WAYS TO SCORE.", "fps": 30, "voice": voice,
          "tail": r3(t_end - words[-1]["end"]), "autoSfx": False, "pinV2": True, "env": env, "athleteRenderer": "v33", "words": words,
          "subtitleGroups": sub_groups(lines), "subtitleBlock": True, "subtitleCommas": True, "subtitleY": 1340,
          "keywords": kw, "gradeBottom": 0.3, "shots": shots, "plays": PLAYS}
    if music:
        ep["music"] = {"src": music, "volume": 1}
    return {"episode": ep}, {"duration": t_end, "cuts": cuts, "dur": dur, "report": rep}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", default="A", choices=["A", "B"])
    ap.add_argument("--words")
    ap.add_argument("--voice")
    ap.add_argument("--music")
    ap.add_argument("--env", default="cinema")
    ap.add_argument("--cover", action="store_true")
    a = ap.parse_args()
    if a.cover:
        et_ = o(3.75)
        ws = [{"text": "TWO", "start": 0.0, "end": 0.4}]
        ep = {"id": "e2a-two-screens-four-ways-cover", "title": "TWO SCREENS", "fps": 30, "voice": "tsfw/silence.wav", "tail": 2.6, "autoSfx": False,
              "pinV2": True, "env": a.env, "athleteRenderer": "v33", "words": ws, "subtitleGroups": [], "noSubtitles": True, "subtitleY": 2400,
              "gradeBottom": 0.3, "plays": {"C": PLAYS["C"]},
              "shots": [{"id": "cover", "name": "COVER: O1 coming off both screens, X1 / X2 held, the baseline behind X3", "at": 0.0, "play": "C",
                         "remap": [[0, et_], [3.0, et_ + 0.001]], "camera": [{"at": 0, "rig": orb([-0.4, 6.0], 17.6, 56, -6, 52)}],
                         "ov3": [stag("O2", "X1", 1, "SCREEN", o(1.95), 0.0, 3.0, (1.3, 0.6)), stag("O5", "X2", 2, "SCREEN", o(1.95), 0.0, 3.0, (-1.4, 0.7)),
                                 mk("O1", 0.0, 3.0), space(E((3.1, 2.1)), 0.0, 3.0, 1.1)],
                         "screen": [{**ttl(["TWO SCREENS.", "FOUR ANSWERS."], [1], 0.0, 3.0, 250, 118), "noOut": False},
                                    {"type": "logo", "from": 0.0, "to": 3.0, "y": 1560, "width": 230}]}]}
        json.dump({"episode": ep}, open(a.out, "w"))
        print("cover props", a.out)
        sys.exit(0)
    lines = LINES_HOOK[a.mode] + BODY
    words = json.load(open(a.words or os.path.join(BD, f"tsfw-{a.mode}.words.json")))
    props, meta = build(words, a.voice or f"tsfw/voice-{a.mode}.wav", a.music, a.env, lines, a.mode)
    json.dump(props, open(a.out, "w"))
    print(json.dumps(meta, indent=0))
