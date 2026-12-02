#!/usr/bin/env python3
"""E2A SPORTS - BASKETBALL IQ - DOUBLE PIN vs the 2-3 zone (owner brief 2026-12-02).

THREE validated possessions (tactical/specs/_gen-dpin.py -> tactical/plays/dpin-{shooter,over,seal}.json, validator
tools/dpin_validate.py PASS for all three) told in 12 shots anchored to the words of ONE Nathaniel take:
  01 OPEN    frame 0 = the two pins already set (frozen crawl) + DOUBLE PIN title; "TWO screens" tags both pins.
  02 ZONE    rewind to the set 2-3 (coverage), "breaks the 2-3 zone".
  03 BOOM    boomerang: out to the wing and straight back; X1's out-and-back trail ("jumps, then recovers").
  04 SWING   swing again: the zone shifts left; the right side is empty (validator right_empty).
  05 EXCH    3 and 4 exchange (routes cross; validator EXCHANGE check).
  06 PINS    4 pins the top defender (X2), 3 pins the back line (X4): screen tags planted on "pins".
  07 SKIP    rewind: O1 relocates behind the pins, skip pass on "skip".
  08 SHOOT   READ 1 (pins hold): X2 / X4 pinned, nobody closes out, catch-and-shoot three.
  09 BUT     rewind: same catch, "read the defense".
  10 OVER    READ 2 (play dpin-over): X2 goes over the pin -> O1 drives -> X5 HAS to help -> O4 free -> layup.
  11 SEAL    READ 3 (play dpin-seal): X4 fights over -> O3 seals X5 -> bounce pass -> drop step -> layup.
  12 CLOSE   same action, three reads: wide replay + message; 13 IQ = logo (CTA burnt in later).
Every claim is gated by the validator's truth windows (owner s -> engine s = +OFF).
  python3 tactical/episodes/_gen-dpin.py --out props.json [--mode A|B|C] [--music p] [--cover]"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
BD = os.path.join(D, "dpin")
READS = {"S": "shooter", "O": "over", "L": "seal"}
PLAYS = {k: json.load(open(os.path.join(T, "tactical", "plays", f"dpin-{r}.json"))) for k, r in READS.items()}
VAL = {k: json.load(open(os.path.join(BD, "validation", f"dpin-{r}-validation.json"))) for k, r in READS.items()}
for k, v in VAL.items():
    assert v["verdict"] == "PASS", (k, v["verdict"])
CAN = {k: json.load(open(os.path.join(T, "tactical", "dpin", f"e2a_dpin-{r}.json"))) for k, r in READS.items()}
OFF = CAN["S"]["coordinates"]["engine_offset_s"]
M = {k: c["timeline_owner_s"] for k, c in CAN.items()}
GOLD, WHITE, RED = "#C9A24D", "#FFFFFF", "#E5483A"
o = lambda t: round(t + OFF, 3)
E = lambda p: [round(-p[0], 3), round(p[1], 3)]
r3 = lambda x: round(x, 3)
TRUTH = {k: {n: [[a + OFF, b + OFF] for a, b in w] for n, w in v["truth_windows_owner_s"].items()} for k, v in VAL.items()}
PEND = {k: p["duration"] for k, p in PLAYS.items()}
WING = E((5.20, 6.50))

LINES_HOOK = {"A": [("hook", "TWO screens. THREE reads. One action that breaks the two-three zone.")],
              "B": [("altB", "The two-three zone looks safe... until these TWO screens hit.")],
              "C": [("altC", "Watch ONE action create THREE different scoring options.")]}
BODY = [("boom", "First, the boomerang. Out... and straight back. The top of the zone jumps, then recovers."),
        ("swing", "Swing it again. Now the zone shifts left... and the right side is empty."),
        ("exch", "Three and Four exchange."),
        ("pins", "Four pins the top defender. Three pins the back line."),
        ("skip", "One relocates behind the pins... skip pass!"),
        ("shoot", "Both pins hold, nobody can close out. Shooter. Wide open three."),
        ("but", "But read the defense."),
        ("over", "If the top defender goes OVER the pin... attack the closeout. The middle HAS to help... and the screener is free. Layup."),
        ("seal", "If the back defender fights over his pin... Three seals the next man on his back. Bounce pass. Drop step. Layup."),
        ("close", "Same action. Three reads. Don't just run the play. Read the defense."),
        ("iq", "That's Basketball IQ.")]

BODY_T = ("pins", "skip", "shoot", "but", "over", "seal", "iq")   # short trial (owner 2 Dec 21:02Z)


def sub_groups(lines):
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
CAM_PINS0 = orb([-2.67, 4.85], 12.2, 60, 14)          # frame 0: the two pins, X2 / X4, O1 (a touch wider, eases in)
CAM_PINS = orb([-2.67, 4.63], 11.0, 62, 10)           # fit O3,O4,X2,X4,X5,O1 (engine 8.95-9.1)
CAM_WIDE = orb([0.4, 8.1], 22.0, 57, 0, 52)           # fit: all ten over the base action
CAM_WIDE2 = orb([-0.4, 8.0], 22.8, 57, 0, 52)       # pans toward the empty right wing
CAM_BOOM = orb([1.5, 7.6], 15.0, 57, 10)              # fit O1,O2,X1,X2,X3,O5 (engine 4.7-7.0)
CAM_EXCH = orb([-2.2, 5.3], 12.2, 60, 0)               # fit O3,O4,X2,X4,X5,O1 (engine 7.9-8.6)
CAM_SKIP = orb([0.44, 8.4], 22.0, 57, 0)              # fit incl. the skip arc
CAM_SHOOT = orb([-3.08, 3.92], 15.25, 54, -10)         # fit O1,O3,O4,X2,X4 + ball (engine 9.9-11.5)
CAM_SHOOT2 = orb([-3.2, 3.92], 14.8, 54, -14)
CAM_OVER = orb([-2.24, 5.62], 14.25, 57, -16)          # fit O1,O4,X2,X5,X4 + ball (engine 9.9-12.6)
CAM_OVER2 = orb([-2.1, 5.5], 13.9, 57, -14)
CAM_SEAL = orb([-3.55, 3.88], 13.9, 57, 6)             # fit O1,O3,X4,X5 + ball (engine 9.9-12.6)
CAM_SEAL2 = orb([-3.45, 3.85], 13.6, 57, 2)
CAM_CLOSE = orb([0.07, 5.87], 23.5, 57, 10, 52)       # fit: all ten
CAM_CLOSE2 = orb([0.07, 5.8], 22.6, 57, 6, 52)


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
    """engine -> shot time on the forward (last monotonic) part of a remap"""
    def f(et):
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            if pb > pa and pa <= et <= pb:
                return a + (b - a) * (et - pa) / (pb - pa)
        return rm[-1][0] if et > rm[-1][1] else rm[1][0]
    return f


def gate(play, name, remap, fr, to):
    """the part of [fr, to] (shot s) where the validator says claim `name` is TRUE for that play; fails if never"""
    win = TRUTH[play][name]
    ok = [x / 30 for x in range(int(fr * 30), int(to * 30) + 1) if any(a <= ptime(remap, x / 30) <= b for a, b in win)]
    assert ok, f"claim {play}:{name} is never true in [{fr}, {to}]"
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
stag = lambda scr, vs, n, label, plant, fr, to, off=(-1.3, 0.6): {"type": "screenTag", "player": scr, "vs": vs, "n": n, "label": label, "plantAt": r3(plant), "yaw": 0,
                                                                     "labelOffset": list(off), "size": 0.7, "from": r3(fr), "to": r3(to)}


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
    hook = lines[0][0]
    s0 = lambda k: W[k][0]["start"]
    t_end = r3(W["iq"][-1]["end"] + 2.45)          # room for the CTA after the last word
    fr30 = lambda x: round(round(x * 30) / 30, 4)  # cuts on frame boundaries (trial = hook render + body frames)
    hw = W[hook]
    # second hook shot starts on the word that names the zone ("One action" A, "until" B, "create" C)
    i_z = {"hook": 4, "altB": 5, "altC": 6}[hook]   # T uses altB
    cuts = {"open": 0.0, "zone": fr30(hw[i_z]["start"] - 0.12)}
    order = ["open", "zone"] + [k for k, _ in lines[1:]]
    for k in order[2:]:
        cuts[k] = fr30(s0(k) - 0.12)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda line, i: W[line][i]["start"] - cuts[line]
    shots, rep = [], {}

    def add(sid, name, rm, cam, ov3, screen, play="S"):
        check_speed(rm, sid)
        dd = dur[sid]
        clamp = lambda xs: [{**x, "to": min(x["to"], dd)} for x in xs if min(x["to"], dd) > x["from"]]
        ov3, screen = clamp(ov3), clamp(screen)
        rm = [[r3(a), r3(b)] for a, b in rm]
        assert all(0 <= b <= PEND[play] for _, b in rm), (sid, rm)
        shots.append({"id": sid, "name": name, "at": cuts[sid], "play": play, "remap": rm, "camera": cam, "ov3": ov3, "screen": screen})
        return rm

    if mode != "T":
        # 01 OPEN: the two pins already set (frozen crawl) + title on frame 0 -------------------------------------------------
        d = dur["open"]
        i_two = next((i for i, x in enumerate(hw) if x["text"].strip(".,!").upper() in ("TWO", "ONE")), 0)
        i_three = next((i for i, x in enumerate(hw) if x["text"].strip(".,!").upper() == "THREE"), None)
        t_two = min(hw[i_two]["start"], d - 1.0)
        t_three = hw[i_three]["start"] if i_three is not None else d * 0.6
        rm = add("open", "01 OPEN: the double pin already set (crawl 3.97->4.06 owner) + DOUBLE PIN title; TWO screens = both tags",
                 [[0, o(3.97)], [d, o(4.06)]],
                 [key(0, CAM_PINS0), key(d, CAM_PINS, "inOut")],
                 [stag("O4", "X2", 1, "PIN", o(M["S"]["pins"]), max(0.15, t_two - 0.05), d + 0.2, (-1.3, 0.6)),
                  stag("O3", "X4", 2, "PIN", o(3.6), max(0.45, t_two + 0.3), d + 0.2, (-1.4, -0.9))],
                 [{**ttl(["DOUBLE", "PIN"], [1], 0.0, d, 260, 120), "reveal": "block", "hold": 2},
                  chip("2 SCREENS · 3 READS", max(0.6, t_three - 0.05), d, "gold", 520)])
        gate("S", "x2_pinned", rm, 0.0, d)
        gate("S", "x4_pinned", rm, 0.0, d)

        # 02 ZONE: rewind to the set 2-3, coverage, "breaks the 2-3 zone" -----------------------------------------------------
        d = dur["zone"]
        e_zone = o(-0.25)
        i_zw = next((i for i, x in enumerate(hw) if x["text"].lower().startswith(("2-3", "two-three"))), None)
        t_z = (hw[i_zw]["start"] - cuts["zone"]) if i_zw is not None and i_zw >= i_z else 0.35
        rm = add("zone", "02 ZONE (rewind): the set 2-3 zone, coverage on the five defenders, VS THE 2-3 ZONE",
                 [[0, o(4.06)], [0.28, max(0.0, e_zone - (d - 0.28))], [d, e_zone]],
                 [key(0, CAM_WIDE), key(d, CAM_WIDE2, "inOut")],
                 after_rewind([cov(0.3, d + 0.2, mode="active", active=["X1", "X2", "X3", "X4", "X5"], dim=0.35,
                                   activeKeys=[[0.3, ["X1", "X2"]], [0.7, ["X3", "X4", "X5"]], [1.1, ["X1", "X2", "X3", "X4", "X5"]]])]),
                 [rewind(), chip("VS THE 2-3 ZONE", max(0.35, t_z - 0.05), d, "gold")])
        assert gate("S", "shape_23", rm, 0.3, d)[1] >= d - 0.04, "the set 2-3 must be on screen for the whole zone shot"

    else:
        # T (short trial) 01 OPEN: the set 2-3 on frame 0, real clock: "The 2-3 zone looks safe..."
        d = dur["open"]
        rm = add("open", "T01 OPEN: the set 2-3 (coverage while the validator says shape_23) + DOUBLE PIN title, real clock",
                 [[0, o(-0.3)], [d, o(1.7)]],
                 [key(0, CAM_WIDE), key(d, CAM_WIDE2, "inOut")],
                 [cov(0.0, d, mode="active", active=["X1", "X2", "X3", "X4", "X5"], dim=0.35)],
                 [{**ttl(["DOUBLE", "PIN"], [1], 0.0, d, 260, 120), "reveal": "block", "hold": 2}])
        c0, c1 = gate("S", "shape_23", rm, 0.0, d)
        shots[-1]["ov3"][0]["to"] = c1
        # T02 HIT: "until these TWO screens hit." = the exchange arriving, O3's pin lands on "hit"
        d = dur["zone"]
        t_two = max(0.1, hw[7]["start"] - cuts["zone"])
        rm = add("zone", "T02 HIT: 3 and 4 exchange (crossing routes); O3 plants on X4",
                 [[0, o(1.7)], [d, o(3.62)]],
                 [key(0, CAM_WIDE2), key(d, CAM_EXCH, "inOut")],
                 [route("O3", o(M["S"]["exch"]), o(3.6), 0.05, d + 0.2), route("O4", o(2.4), o(4.0), 0.05, d + 0.2),
                  stag("O3", "X4", 2, "PIN", o(3.6), max(0.1, inv([[0, o(1.7)], [d, o(3.62)]], o(3.6)) - 0.05), d + 0.2, (-1.4, -0.9))],
                 [chip("2 SCREENS", t_two - 0.05, d, "gold")])
    e_zone, e_boom, e_swing, e_exch = o(-0.25), o(2.0), o(3.05), o(3.62)
    if "boom" in dur:
        # 03 BOOM: out to the wing and straight back; X1's out-and-back trail -------------------------------------------------
        d = dur["boom"]
        t_out, t_str, t_back, t_top, t_rec = L("boom", 3), L("boom", 5), L("boom", 6), L("boom", 7), L("boom", 13)
        e_boom = o(2.0)
        rm = add("boom", "03 BOOM: O1->O2 on 'Out', O2->O1 on 'straight back'; X1 jumps out and recovers (trail)",
                 [[0, e_zone], [t_out, o(M["S"]["p1"])], [t_str, o(M["S"]["p2"])], [t_back + 0.2, o(M["S"]["p2c"])], [d, e_boom]],
                 [key(0, CAM_WIDE2), key(1.3, CAM_BOOM, "inOut"), key(d, CAM_BOOM)],
                 [lane("O1", "O2", GOLD, t_out - 0.15, t_str - 0.1, 1.4, dstAt=o(M["S"]["p1c"])),
                  lane("O2", "O1", GOLD, t_str - 0.1, t_top, 1.4, dstAt=o(M["S"]["p2c"])),
                  lock("X1", t_top - 0.05, d + 0.2, WHITE), route("X1", o(0.25), o(2.0), t_top - 0.05, d + 0.2, WHITE, 0.11)],
                 [chip("BOOMERANG", 0.15, t_top - 0.1, "gold"), pin("X1", "TOP OF THE ZONE", t_top, t_rec - 0.05, "white"),
                  chip("JUMPS · RECOVERS", t_rec - 0.05, d, "gold")])
        gate("S", "x1_out", rm, t_out, t_top)

        # 04 SWING: swing again, the zone shifts left, the right side is empty -------------------------------------------------
        d = dur["swing"]
        t_now, t_right = L("swing", 3), L("swing", 10)
        e_swing = o(3.05)
        rm = add("swing", "04 SWING: O1->O2 again on 'Swing'; the zone shifts left on 'shifts'; the right side is empty (validator right_empty)",
                 [[0, e_boom], [0.3, o(M["S"]["p3"] + 0.02)], [t_now, o(M["S"]["p3c"])], [t_right, o(2.95)], [d, e_swing]],
                 [key(0, CAM_BOOM), key(0.9, CAM_WIDE, "inOut"), key(d, CAM_WIDE2, "inOut")],
                 [lane("O1", "O2", GOLD, 0.1, t_now, 1.4, dstAt=o(M["S"]["p3c"])),
                  cov(t_now - 0.05, t_right, mode="active", active=["X1", "X2", "X3", "X4", "X5"], dim=0.35)],
                 [chip("SWING IT AGAIN", 0.15, t_now - 0.1, "gold"), chip("THE ZONE SHIFTS LEFT", t_now - 0.05, t_right - 0.1, "gold")])
        q0, _ = gate("S", "right_empty", rm, t_right, d)
        shots[-1]["ov3"].append({**space(WING, q0, d + 0.2, 1.3)})
        shots[-1]["screen"].append(chip("RIGHT SIDE: EMPTY", t_right - 0.05, d, "gold"))

        # 05 EXCH: 3 and 4 exchange (routes cross) ------------------------------------------------------------------------------
        d = dur["exch"]
        e_exch = o(3.62)
        rm = add("exch", "05 EXCH: O3 and O4 exchange (crossing routes), O3 arrives at its pin",
                 [[0, e_swing], [d, e_exch]],
                 [key(0, CAM_WIDE2), key(d, CAM_EXCH, "inOut")],
                 [mk("O3", 0.0, d + 0.2), mk("O4", 0.0, d + 0.2),
                  route("O3", o(M["S"]["exch"]), o(3.6), 0.05, d + 0.2), route("O4", o(2.4), o(4.0), 0.05, d + 0.2)],
                 [chip("3 ⇄ 4 EXCHANGE", 0.1, d, "gold")])

    # 06 PINS: 4 pins the top defender, 3 pins the back line --------------------------------------------------------------
    d = dur["pins"]
    t_p4, t_3 = L("pins", 1), L("pins", 5)
    e_pins = o(4.08)
    rm = add("pins", "06 PINS: O4 plants on X2 on 'pins' (top), O3 already planted on X4 (back line)",
             [[0, e_exch], [t_p4 + 0.1, o(M["S"]["pins"])], [d, e_pins]],
             [key(0, CAM_EXCH), key(0.6, CAM_PINS, "inOut"), key(d, CAM_PINS)],
             [stag("O4", "X2", 1, "PIN", o(M["S"]["pins"]), t_p4, d + 0.2, (-1.3, 0.6)),
              stag("O3", "X4", 2, "PIN", o(3.6), t_3 - 0.05, d + 0.2, (-1.4, -0.9))],
             [chip("4 PINS THE TOP", 0.15, t_3 - 0.1, "gold"), chip("3 PINS THE BACK LINE", t_3 - 0.05, d, "gold")])
    assert inv(rm, o(M["S"]["pins"])) <= t_p4 + 0.15, "the pin is planted on 'pins'"
    gate("S", "x4_pinned", rm, t_3, d)

    # 07 SKIP: rewind; O1 relocates behind the pins, skip pass on "skip" --------------------------------------------------
    d = dur["skip"]
    t_sk, t_ps = L("skip", 5), L("skip", 6)
    rm = add("skip", "07 SKIP (rewind, same moment): O1 relocates behind the pins to the empty wing; overhead skip released on 'skip'",
             [[0, e_pins], [0.28, o(2.9)], [t_sk, o(M["S"]["skip"])], [d, o(M["S"]["skip"] + 0.45)]],
             [key(0, CAM_SKIP), key(d, CAM_SKIP)],
             after_rewind([mk("O1", 0.3, d + 0.2), route("O1", o(M["S"]["reloc"]), o(4.4), 0.3, d + 0.2),
                           lane("O2", "O1", GOLD, t_sk - 0.15, d + 0.2, 1.7, dstAt=o(M["S"]["catch"]))]),
             [rewind(), stamp("SAME MOMENT", 0.0, 0.6, 262), chip("1 RELOCATES BEHIND THE PINS", 0.65, t_sk - 0.1, "gold"),
              chip("SKIP PASS!", t_sk - 0.05, d, "gold")])
    gate("S", "o1_open", rm, 0.3, d)

    # 08 SHOOT (READ 1): pins hold, nobody closes out, catch-and-shoot ----------------------------------------------------
    d = dur["shoot"]
    t_hold, t_nob, t_sh, t_wide = L("shoot", 1), L("shoot", 3), L("shoot", 7), L("shoot", 8)
    rm = add("shoot", "08 READ 1 SHOOTER: X2 and X4 pinned (red), nobody can close out, release on 'Shooter', make on 'three'",
             [[0, o(M["S"]["skip"] + 0.45)], [L("shoot", 2), o(M["S"]["catch"])], [t_sh, o(M["S"]["shot"])], [L("shoot", 10) + 0.25, o(M["S"]["make"])],
              [d, min(PEND["S"], o(M["S"]["make"] + 0.6))]],
             [key(0, CAM_SHOOT), key(d, CAM_SHOOT2, "inOut")],
             [lock("X2", t_hold - 0.05, d + 0.2), lock("X4", t_hold - 0.05, d + 0.2), mk("O1", 0.0, d + 0.2)],
             [stamp("READ 1", 0.0, 0.7, 262), chip("PINS HOLD", t_hold - 0.05, t_nob - 0.1, "gold"),
              chip("NOBODY CAN CLOSE OUT", t_nob - 0.05, t_sh - 0.1, "gold"), chip("SHOOTER · WIDE OPEN 3", t_sh - 0.05, d, "gold")])
    a2, b2 = gate("S", "x2_pinned", rm, t_hold, t_sh)
    a4, b4 = gate("S", "x4_pinned", rm, t_hold, t_sh)
    gate("S", "o1_open", rm, t_hold, t_sh)
    for it in shots[-1]["ov3"]:          # red rings only while the validator says each pin holds
        if it["type"] == "lockRing":
            it["from"], it["to"] = (a2, max(b2, d)) if it["player"] == "X2" else (a4, max(b4, d))
    mk_make = inv(rm, o(M["S"]["make"]))
    shots[-1]["ov3"].append(glow(mk_make, d + 0.2))

    # 09 BUT: rewind to the same catch, "read the defense" (play OVER from here) ------------------------------------------
    d = dur["but"]
    rm = add("but", "09 BUT (rewind): same action, the defense chooses: READ THE DEFENSE",
             [[0, o(3.6)], [d, o(4.0)]],
             [key(0, CAM_OVER), key(d, CAM_OVER)],
             [], [rewind(), {**ttl(["READ THE", "DEFENSE"], [1], 0.25, d, 280, 104), "noOut": False}], play="O")

    # 10 OVER (READ 2): X2 goes over the pin -> drive -> X5 helps -> O4 free -> layup -----------------------------------
    d = dur["over"]
    Mo = M["O"]
    t_ov, t_att, t_mid, t_help, t_free, t_lay = L("over", 5), L("over", 8), L("over", 12), L("over", 15), L("over", 18), L("over", 21)
    rm = add("over", "10 READ 2 SCREENER: X2 goes OVER the pin on 'OVER', O1 drives on 'attack', X5 HAS to help, O4 dives free, layup on 'Layup'",
             [[0, o(4.0)], [t_ov, o(4.55)], [t_att, o(Mo["drive"])], [t_help, o(Mo["pickup"] - 0.1)], [t_free + 0.3, o(Mo["rel"])],
              [t_lay, o(Mo["catch2"])], [d, min(PEND["O"], o(Mo["make"] + 0.25))]],
             [key(0, CAM_OVER), key(d, CAM_OVER2, "inOut")],
             [route("X2", o(3.5), o(Mo["catch"]), t_ov - 0.1, t_att + 0.3, RED, 0.11),
              mk("O1", t_att - 0.05, t_help), route("O1", o(Mo["drive"]), o(Mo["pickup"]), t_att, t_help, GOLD),
              lock("X5", t_mid - 0.05, t_free, RED),
              mk("O4", t_free - 0.4, d + 0.2), route("O4", o(Mo["dive"]), o(Mo["lay"]), t_help, d + 0.2, GOLD)],
             [stamp("READ 2", 0.0, 0.7, 262), chip("TOP DEFENDER GOES OVER", 0.1, t_att - 0.1, "red"),
              chip("ATTACK THE CLOSEOUT", t_att - 0.05, t_mid - 0.1, "gold"), chip("THE MIDDLE HAS TO HELP", t_mid, t_free - 0.1, "red"),
              chip("SCREENER FREE · LAYUP", t_free - 0.05, d, "gold")], play="O")
    g0, _ = gate("O", "x2_over", rm, t_ov - 0.1, t_att + 0.3)
    h0, h1 = gate("O", "x5_help", rm, t_mid - 0.6, t_free + 0.4)
    f0, _ = gate("O", "o4_open", rm, t_help - 0.3, t_lay)
    x5_go = r3(inv(rm, o(Mo["x5help"])))   # X5 starts to help (declared cause: the drive); the chip/ring follow his move
    for it in shots[-1]["ov3"]:
        if it["type"] == "lockRing" and it["player"] == "X5":
            it["from"], it["to"] = max(t_mid - 0.05, x5_go), max(h1, t_free)
    shots[-1]["screen"][3]["from"] = r3(max(t_mid, x5_go))
    shots[-1]["ov3"].append(lane("O1", "O4", GOLD, inv(rm, o(Mo["rel"])) - 0.15, t_lay + 0.1, 1.6, dstAt=o(Mo["catch2"])))
    shots[-1]["ov3"].append(glow(inv(rm, o(Mo["make"])), d + 0.2))
    rep["over_gates"] = {"x2_over_from": g0, "x5_help": [h0, h1], "o4_open_from": f0}

    # 11 SEAL (READ 3): X4 fights over -> O3 seals X5 -> bounce pass -> drop step -> layup -----------------------------
    d = dur["seal"]
    Ml = M["L"]
    t_fi, t_seals, t_bk, t_bo, t_dr, t_ly = L("seal", 4), L("seal", 9), L("seal", 15), L("seal", 16), L("seal", 18), L("seal", 20)
    rm = add("seal", "11 READ 3 SEAL: X4 fights over O3's pin on 'fights over', O3 seals X5 on 'seals', bounce pass, drop step, layup",
             [[0, min(PEND["O"], o(Mo["make"] + 0.25))], [0.28, o(4.05)], [t_fi, o(4.72)], [t_seals, o(Ml["seal"])],
              [t_bo, o(Ml["rel"])], [t_dr, o(Ml["catch2"] + 0.05)], [t_ly + 0.05, o(Ml["lay"])], [d, min(PEND["L"], o(Ml["make"] + 0.3))]],
             [key(0, CAM_SEAL), key(d, CAM_SEAL2, "inOut")],
             after_rewind([route("X4", o(Ml["skip"]), o(5.55), t_fi - 0.1, t_seals + 0.3, RED, 0.11),
                           mk("O3", t_seals - 0.1, d + 0.2),
                           lock("X5", t_seals - 0.05, t_dr, RED)]),
             [rewind(), stamp("READ 3", 0.0, 0.7, 262), chip("BACK DEFENDER FIGHTS OVER", 0.4, t_seals - 0.1, "red"),
              pin("X5", "SEALED", t_seals, t_bo - 0.1, "red"), chip("BOUNCE PASS", t_bo - 0.05, t_dr - 0.1, "gold"),
              chip("DROP STEP · LAYUP", t_dr - 0.05, d, "gold")], play="L")
    x0, _ = gate("L", "x4_over", rm, t_fi - 0.2, t_seals)
    s0_, s1_ = gate("L", "seal", rm, t_seals - 0.2, t_dr)
    for it in shots[-1]["ov3"]:
        if it["type"] == "lockRing" and it["player"] == "X5":
            it["from"], it["to"] = s0_, max(s1_, t_dr)
    shots[-1]["screen"][3]["from"] = r3(s0_)
    shots[-1]["ov3"].append(lane("O1", "O3", GOLD, inv(rm, o(Ml["rel"])) - 0.15, t_dr, 1.6, dstAt=o(Ml["catch2"])))
    shots[-1]["ov3"].append(glow(inv(rm, o(Ml["make"])), d + 0.2))
    rep["seal_gates"] = {"x4_over_from": x0, "seal": [s0_, s1_]}

    if "close" in dur:
        # 12 CLOSE: same action, three reads: wide replay of the base action -------------------------------------------------
        d = dur["close"]
        t_3r, t_dont = L("close", 2), L("close", 4)
        rm = add("close", "12 CLOSE (rewind): wide replay of the double pin; THREE READS; DON'T JUST RUN THE PLAY",
                 [[0, min(PEND["S"], o(Ml["make"] + 0.3))], [0.28, o(2.6)], [d, o(4.95)]],
                 [key(0, CAM_CLOSE), key(d, CAM_CLOSE2, "inOut")],
                 after_rewind([stag("O4", "X2", 1, "PIN", o(M["S"]["pins"]), 0.3, d + 0.2, (-1.3, 0.6)),
                               stag("O3", "X4", 2, "PIN", o(3.6), 0.3, d + 0.2, (-1.4, -0.9))]),
                 [rewind(), chip("SAME ACTION", 0.3, t_3r - 0.1, "gold"), chip("SHOOTER · SCREENER · SEAL", t_3r - 0.05, t_dont - 0.1, "gold"),
                  {**ttl(["DON'T JUST RUN", "THE PLAY."], [], t_dont - 0.05, d, 250, 86), "noOut": False}])

    # 13 IQ: READ THE DEFENSE + logo; CTA added after render (apply_content_cta.py) ---------------------------------------
    d = dur["iq"]
    add("iq", "13 IQ: READ THE DEFENSE. + E2A logo (CTA burnt in after render)",
        [[0, o(4.95)], [d, min(PEND["S"], o(4.95) + d * 0.35)]],
        [key(0, CAM_CLOSE2), key(d, orb([0.07, 5.8], 22.0, 57, 4, 52), "inOut")],
        [],
        [{"type": "scrim", "opacity": 0.36, "from": 0.0, "to": r3(d + 0.2)},
         {**ttl(["READ THE", "DEFENSE."], [1], 0.0, d, 250, 104), "noOut": False},
         {"type": "logo", "from": 0.2, "to": r3(d), "y": 1000, "width": 270}])

    for sh in shots:                     # every anchor inside its shot (qc-tactical3d)
        dd = dur[sh["id"]]
        for k in ("ov3", "screen"):
            sh[k] = [{**x, "from": r3(x["from"]), "to": r3(min(x["to"], dd))} for x in sh[k] if min(x["to"], dd) > x["from"]]
    kw = ["TWO", "THREE", "boomerang.", "back.", "jumps,", "recovers.", "left...", "empty.", "exchange.", "pins", "skip", "pass!", "hold,",
          "Shooter.", "open", "OVER", "HAS", "help...", "free.", "Layup.", "fights", "seals", "Bounce", "Drop", "Read", "IQ.", "ONE", "safe..."]
    ep = {"id": f"e2a-double-pin-v1-{mode}", "title": "DOUBLE PIN", "fps": 30, "voice": voice,
          "tail": r3(t_end - words[-1]["end"]), "autoSfx": False, "pinV2": True, "env": env, "athleteRenderer": "v33", "words": words,
          "subtitleGroups": sub_groups(lines), "subtitleBlock": True, "subtitleCommas": True, "subtitleY": 1360,
          "keywords": kw, "gradeBottom": 0.3, "shots": shots, "plays": PLAYS}
    if music:
        ep["music"] = {"src": music, "volume": 1}
    return {"episode": ep}, {"duration": t_end, "cuts": cuts, "dur": dur, "report": rep}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", default="A", choices=["A", "B", "C", "T"])
    ap.add_argument("--voice")
    ap.add_argument("--music")
    ap.add_argument("--env", default="cinema")
    ap.add_argument("--cover", action="store_true", help="Reel cover: one frozen frame of the double pin")
    a = ap.parse_args()
    if a.cover:
        et_ = o(4.3)
        ws = [{"text": "DOUBLE", "start": 0.0, "end": 0.4}]
        ep = {"id": "e2a-double-pin-v1-cover", "title": "DOUBLE PIN", "fps": 30, "voice": "dpin/take-raw.mp3", "tail": 2.6, "autoSfx": False,
              "pinV2": True, "env": a.env, "athleteRenderer": "v33", "words": ws, "subtitleGroups": [], "noSubtitles": True, "subtitleY": 2400,
              "gradeBottom": 0.3, "plays": {"S": PLAYS["S"]},
              "shots": [{"id": "cover", "name": "COVER: the double pin frozen, skip in the air", "at": 0.0, "play": "S", "remap": [[0, et_], [3.0, et_ + 0.001]],
                         "camera": [{"at": 0, "rig": orb([-2.4, 5.6], 11.6, 56, 16, 52)}],
                         "ov3": [stag("O4", "X2", 1, "PIN", o(M["S"]["pins"]), 0.0, 3.0, (-1.3, 0.6)), stag("O3", "X4", 2, "PIN", o(3.6), 0.0, 3.0, (-1.4, -0.9)),
                                 mk("O1", 0.0, 3.0)],
                         "screen": [{**ttl(["DOUBLE", "PIN"], [1], 0.0, 3.0, 300, 160), "noOut": False},
                                    chip("2 SCREENS · 3 READS", 0.0, 3.0, "gold", 640),
                                    {"type": "logo", "from": 0.0, "to": 3.0, "y": 1560, "width": 230}]}]}
        json.dump({"episode": ep}, open(a.out, "w"))
        print("cover props", a.out)
        sys.exit(0)
    lines = LINES_HOOK["B"] + [x for x in BODY if x[0] in BODY_T] if a.mode == "T" else LINES_HOOK[a.mode] + BODY
    words = json.load(open(os.path.join(BD, f"dpin-{a.mode}.words.json")))
    words = [{**x, "text": "2-3" + x["text"][len("two-three"):] if x["text"].lower().startswith("two-three") else x["text"]} for x in words]
    props, meta = build(words, a.voice or f"dpin/voice-{a.mode}.wav", a.music, a.env, lines, a.mode)
    json.dump(props, open(a.out, "w"))
    print(json.dumps(meta, indent=0))
