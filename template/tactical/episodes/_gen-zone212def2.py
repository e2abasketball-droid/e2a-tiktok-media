#!/usr/bin/env python3
"""E2A SPORTS - BASKETBALL IQ - HOW TO DEFEND A 2-1-2 ZONE V2 (owner brief 2026-11-30 21:26Z: complete biomechanical
reconstruction). Same narration take, same words placement, same shot order and graphics language as V1
(tactical/episodes/_gen-zone212def.py, untouched); the picture is the V2 possession (tactical/plays/zone212def2.json,
E2A_ATHLETIC_LOCOMOTION), whose two real-time holds replace V1's 0.52x opening and ~0.13x wing freeze. Every V1 engine
time below goes through S1() (V1 engine time -> V2 engine time). V1 header follows.

ONE validated 5v5 possession (tactical/plays/zone212def.json, spec tactical/specs/_gen-zone212def.py, audit
tools/zone212def_validate.py PASS) seen by every shot: no shot has its own choreography, so every camera shows the
same simulation. Narration = one Nathaniel take (1,244 cr), placed by _voice-zone212def.py.

Shots (video time from the placed words):
  01 OPEN    frame 0 = the set 2-1-2 + HOW TO DEFEND A 2-1-2 ZONE; TWO UP / ONE IN THE MIDDLE / TWO DOWN LOW lit with the words
  02 RULE 1  the wing pass in slow motion: five defender routes drawn WHILE the ball flies (MOVE ON THE PASS), ARRIVE ON THE CATCH
  03 WING    X2 contains (red ring), the rotation chain links the four who cover (ONE CONTAINS. FOUR COVER.)
  04 CORNER  X5 controlled closeout, X3 in front of the post (O5's baseline cut), X4 at the rim
  05 HIGH POST  ball back out, O3 flashes, X3 denies (body + arm in the lane, the pass is never thrown)
  06 DANGER  reversal + skip: the wings and corners lit, X1 closes out UNDER CONTROL
  07 CLOSEOUT TECHNIQUE  replay of X5's corner closeout, low camera: SHORT STEPS / HAND UP / PROTECT THE BASELINE
  08 TALK    three real calls, each replayed at the moment it is true: BALL! (X2), HELP! (X5), CUTTER! (X4)
  09 REBOUND contest (SHOT!), all five find a body (box-out links), X4 secures the rebound with two hands
  10 RECAP   the four rules, each on its own replay
  11 CLOSE   FIVE DEFENDERS. ONE CONNECTED UNIT. (the zone hull moving as one) + logo
  python3 tactical/episodes/_gen-zone212def.py --out props.json [--fit fit.json]"""
import argparse, json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
ZD = os.path.join(D, "zone212def")
PLAY = json.load(open(os.path.join(T, "tactical", "plays", "zone212def2.json")))
ZD2 = os.path.join(D, "zone212def2")
VAL = json.load(open(os.path.join(ZD2, "validation", "zone212def2-tactical.json")))
assert VAL["pass"], "the defensive audit must PASS before any edit"
CAN = json.load(open(os.path.join(T, "tactical", "zone212def", "e2a_zone212def2.json")))
PRE, HOLDS = PLAY["v2shift"]["pre"], PLAY["v2shift"]["holds"]
S1 = lambda t: round(t + sum(x for a, x in HOLDS if t >= a), 3)   # V1 engine time -> V2 engine time (spec twin)
MOVES = CAN["moves"]


def arr(pid, after):
    """V2 arrival (end of the first move of pid that starts at or after `after`, engine s)"""
    return next(m["t1"] for m in MOVES if m["pid"] == pid and m["t0"] >= after - 0.01)
EV, MK = CAN["events"], PLAY["marks"]
GOLD, WHITE, RED = "#C9A24D", "#FFFFFF", "#E5483A"
r3 = lambda x: round(x, 3)
HOOP = [0.0, 1.575]
DEF = ["X1", "X2", "X3", "X4", "X5"]

orb = lambda tg, dist, pitch, yaw=0, fov=52: {"type": "orbit", "target": [tg[0], tg[1], 0.6], "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
key = lambda at, rig, ease=None: {"at": round(at, 3), "rig": rig, **({"ease": ease} if ease else {})}
CAM_OPEN = orb([0.0, 5.6], 13.0, 58, 0)
CAM_OPEN2 = orb([-0.6, 6.0], 12.5, 58, -6)
CAM_RULE = orb([-2.0, 6.0], 14.0, 56, -14)
CAM_WING = orb([-1.6, 4.9], 15.0, 56, -16)
CAM_WING2 = orb([-1.3, 4.7], 14.0, 58, -26)
CAM_CORNER = orb([-3.1, 3.1], 13.5, 56, -36)
CAM_CORNER2 = orb([-3.3, 2.6], 12.0, 58, -48)
CAM_HP = orb([-1.6, 5.4], 13.0, 56, -18)
CAM_HP2 = orb([-0.6, 5.5], 10.5, 60, -26)
CAM_DANGER = orb([0.0, 5.2], 20.0, 56, 0, 56)
CAM_DANGER2 = orb([2.6, 6.2], 13.0, 58, 22)
CAM_SHORT = orb([-5.6, 2.0], 8.8, 68, -62)
CAM_TALK_B = orb([-3.0, 6.2], 12.0, 58, -14)
CAM_TALK_H = orb([0.9, 3.9], 12.0, 58, 6)
CAM_TALK_C = orb([0.2, 1.9], 11.0, 60, 0)
CAM_REB = orb([0.8, 4.2], 15.0, 58, 8)
CAM_REB2 = orb([0.9, 2.6], 9.0, 66, 18)
CAM_RECAP = orb([0.0, 5.0], 19.0, 56, 0, 56)
CAM_CLOSE = orb([0.0, 5.4], 14.5, 56, 0, 56)
CAM_CLOSE2 = orb([0.0, 5.2], 16.0, 54, 8, 56)

ttl = lambda lines, gold, fr, to, y=280, size=96, **kw: {"type": "title", "lines": lines, "gold": gold, "reveal": "mask", "from": r3(fr), "to": r3(to), "y": y, "size": size, **kw}
chip = lambda text, fr, to, tone="gold", y=330, size=62: {"type": "chip", "text": text, "tone": tone, "align": "center", "size": size, "from": r3(fr), "to": r3(to), "y": y}
pin = lambda p, text, fr, to, tone="red", size=42: {"type": "pin", "player": p, "text": text, "tone": tone, "from": r3(fr), "to": r3(to), "size": size}
mk = lambda p, fr, to: {"type": "marker", "player": p, "team": "attack" if p[0] == "O" else "defense", "from": r3(fr), "to": r3(to)}
lane = lambda src, dst, col, fr, to, w=1.6, **kw: {"type": "passLane", "src": src, "dst": dst, "color": col, "w": w, "from": r3(fr), "to": r3(to), **kw}
stamp = lambda text, fr, to, y=110: {"type": "stamp", "text": text, "tone": "gold", "y": y, "instant": True, "from": r3(fr), "to": r3(to)}
cov = lambda fr, to, **kw: {"type": "coverage", "scheme": "2-1-2", "stable": True, "labelYaw": 90, "from": r3(fr), "to": r3(to), **kw}
route = lambda p, t0, t1, fr, to, col=RED, **kw: {"type": "route", "player": p, "t0": r3(t0), "t1": r3(t1), "color": col, "width": 0.13, "trail": True, "from": r3(fr), "to": r3(to), **kw}
link = lambda a, b, fr, to, col=GOLD: {"type": "covLink", "a": a, "b": b, "color": col, "from": r3(fr), "to": r3(to)}
zone = lambda at, fr, to, r=1.15, col=RED: {"type": "openSpace", "at": at, "r": r, "color": col, "from": r3(fr), "to": r3(to)}
glow = lambda fr, to, **kw: {"type": "glow", "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(fr), "to": r3(to), **({"hoop": True} if not kw else kw)}
tether = lambda a, b, fr, to: {"type": "tether", "a": a, "b": b, "rest": 1.2, "snap": 2.6, "from": r3(fr), "to": r3(to)}
rewind = lambda: {"type": "rewind", "from": 0.0, "to": 0.28}

LINES = [("intro", "Here's how to defend a two-one-two zone."), ("form", "Two up top, one in the middle, two down low."),
         ("rule", "Rule number one: move while the pass is in the air."),
         ("wing", "Ball on the wing? One defender contains the ball. The other four cover the gaps behind him."),
         ("corner", "Ball in the corner? The low defender closes out. The middle drops in front of the post. The far side protects the rim."),
         ("hp", "And watch the high post. Your middle defender has to deny that flash."),
         ("danger", "The danger zones? The wings and corners. Recover quickly, but close out under control."),
         ("short", "Short steps. Hand up. Don't give up the baseline."),
         ("talk", "And talk. Call the ball. Call the help. Call the cutter."),
         ("reb", "When the shot goes up, find a body, box out, and secure the rebound."),
         ("recap", "Move on the pass. Protect the high post. Recover to the wings. Finish with the rebound."),
         ("close", "Five defenders. One connected unit. That's how you run a two-one-two zone.")]
SUB_GROUPS = []
for _, _t in LINES:
    _n = 0
    for _w in _t.split():
        _n += 1
        if _w[-1] in ".?!":
            SUB_GROUPS.append(_n)
            _n = 0
    if _n:
        SUB_GROUPS.append(_n)


def inv(remap, pt):
    """engine time -> shot time (first forward segment that contains it)"""
    for (a, pa), (b, pb) in zip(remap, remap[1:]):
        if pb > pa and pa <= pt <= pb:
            return r3(a + (b - a) * (pt - pa) / (pb - pa))
    raise ValueError(pt)


def check_speed(rm, sid, cap=1.2):
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if b > a and pb > pa and (pb - pa) / (b - a) > cap:
            raise AssertionError(f"{sid}: remap segment {a}->{b} runs at {(pb - pa) / (b - a):.2f}x")


RECAP_CAM = {"rec1": CAM_RULE, "rec2": CAM_HP2, "rec3": CAM_DANGER2, "rec4": orb([0.9, 3.0], 11.0, 62, 12)}


def build(words, voice, music, env):
    w = lambda i: words[i]["start"]
    we = lambda i: words[i]["end"]
    t_end = r3(words[-1]["end"] + 0.7)
    cut_at = {"open": 0.0, "rule": w(17) - 0.12, "wing": w(28) - 0.12, "corner": w(45) - 0.12, "hp": w(68) - 0.12, "danger": w(81) - 0.12,
              "short": w(95) - 0.12, "talkB": w(104) - 0.12, "talkH": w(109) - 0.08, "talkC": w(112) - 0.08, "reb": w(115) - 0.12,
              "rec1": w(129) - 0.12, "rec2": w(133) - 0.08, "rec3": w(137) - 0.08, "rec4": w(141) - 0.08, "close": w(145) - 0.12}
    order = list(cut_at)
    cuts = {k: r3(v) for k, v in cut_at.items()}
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    shots = []

    def add(sid, name, rm, cam, ov3, screen):
        check_speed(rm, sid)
        shots.append({"id": sid, "name": name, "at": cuts[sid], "play": "P", "remap": [[r3(a), r3(b)] for a, b in rm], "camera": cam, "ov3": ov3, "screen": screen})

    L = lambda sid, i: r3(w(i) - cuts[sid])
    P1, C1, P2, C2 = EV["O1_PASS_RELEASE"], EV["O2_CATCH"], EV["O2_PASS_RELEASE"], EV["O4_CATCH"]
    P3, C3, P4, C4 = EV["O4_PASS_RELEASE"], EV["O2_CATCH_2"], EV["O2_PASS_RELEASE_2"], EV["O1_CATCH"]
    P5, C5, SH, MISS, REB = EV["O1_PASS_RELEASE_2"], EV["O3_CATCH"], EV["O3_SHOT_RELEASE"], EV["O3_MISS"], EV["X4_REBOUND_SECURED"]
    FLASH = EV["O3_AT_HIGH_POST"]

    # 01 OPEN: frame 0 = the set 2-1-2 + title; the lines lit with the words; O1 dribbles at the top ---------------------
    d = dur["open"]
    # V2: the opening plays in REAL TIME up to the rule shot (PRE was chosen so that E_OPEN = d)
    E_OPEN = r3(EV["O1_PASS_RELEASE"] - (w(20) - cut_at["rule"]))
    rm = [[0, 0.0], [d, E_OPEN]]
    t212, tup, tmid, tlow = w(5), w(7), w(10), w(14)
    rings = [mk(p, a_, b_) for a_, b_, ps in ((tup - 0.05, tmid - 0.05, ["X1", "X2"]), (tmid - 0.05, tlow - 0.05, ["X3"]), (tlow - 0.05, d + 0.2, ["X4", "X5"])) for p in ps]
    add("open", "01 OPEN: the set 2-1-2 from frame 0, title, two up / one in the middle / two down low", rm,
        [key(0, CAM_OPEN), key(tlow, CAM_OPEN2, "inOut"), key(d, CAM_RULE, "inOut")],
        [cov(t212 - 0.1, d + 0.3, mode="active", active=DEF, dim=0.35,
             activeKeys=[[r3(t212 - 0.1), DEF], [r3(tup - 0.05), ["X1", "X2"]], [r3(tmid - 0.05), ["X3"]], [r3(tlow - 0.05), ["X4", "X5"]], [r3(we(16) + 0.3), DEF]])] + rings,
        [{**ttl(["HOW TO DEFEND", "A 2-1-2 ZONE"], [1], 0.0, tup - 0.1, 270, 104), "reveal": "block", "hold": 2},
         ttl(["TWO UP"], [0], tup - 0.05, tmid - 0.08, 300, 104), ttl(["ONE IN THE MIDDLE"], [0], tmid - 0.05, tlow - 0.08, 300, 96),
         {**ttl(["TWO DOWN LOW"], [0], tlow - 0.05, d, 300, 104), "noOut": False}])

    # 02 RULE 1: the ball leaves O1 on "move", is caught on "air"; the five routes draw while the ball flies ------------
    d = dur["rule"]
    tmove, tair = L("rule", 20), L("rule", 27)
    rm = [[0, E_OPEN], [tmove, P1], [tair + 0.15, C1], [d, S1(5.55)]]
    tp, tc = inv(rm, P1), inv(rm, C1)
    add("rule", "02 RULE 1 MOVE ON THE PASS: X2 held until the release; all five move while the ball is in the air", rm,
        [key(0, CAM_RULE), key(d, CAM_WING, "inOut")],
        [lane("O1", "O2", GOLD, tp - 0.1, tc + 0.4, 1.6, dstAt=C1)] + [route(p, P1, arr(p, P1), tp + 0.05, d + 0.3) for p in DEF]
        + [mk("X2", 0.0, tp + 0.05)],
        [pin("X2", "HOLDS", 0.2, tp, "white"), {**ttl(["MOVE ON", "THE PASS"], [1], tmove - 0.05, tc + 0.1, 280, 100), "noOut": False},
         chip("ARRIVE ON THE CATCH", tc + 0.12, d, "gold")])

    # 03 WING: X2 contains; the other four linked behind him ------------------------------------------------------------
    d = dur["wing"]
    tcor0 = L("corner", 48) if False else words[48]["start"] - cut_at["corner"]
    W_END = r3(S1(6.42) - tcor0)   # the corner shot continues in real time from here
    rm = [[0, S1(5.55)], [d, W_END]]   # V2: ~real time (O2 reads and jabs, X2 gives ground and comes back)
    tone, tfour = L("wing", 32), L("wing", 37)
    add("wing", "03 BALL ON THE WING: X2 contains; X1 middle lane, X3 shades, X5 ready for the corner, X4 rim", rm,
        [key(0, CAM_WING), key(d, CAM_WING2, "inOut")],
        [mk("X2", tone - 0.1, d + 0.3),
         link("X2", "X3", tfour, d + 0.3), link("X2", "X1", tfour + 0.15, d + 0.3), link("X3", "X5", tfour + 0.3, d + 0.3), link("X3", "X4", tfour + 0.45, d + 0.3),
         glow(tfour + 0.6, d + 0.3, player="X4", r=1.0)],
        [chip("BALL ON THE WING", 0.05, tone - 0.1, "gold"), pin("X2", "CONTAINS", tone - 0.05, d, "red"),
         {**ttl(["ONE DEFENDER CONTAINS."], [0], tone - 0.05, tfour - 0.1, 280, 80), "noOut": False},
         ttl(["ONE CONTAINS.", "FOUR COVER."], [1], tfour - 0.05, d, 280, 92)])

    # 04 CORNER: X5 controlled closeout, X3 fronts the post (O5's baseline cut), X4 rim, X2 elbow, X1 high post ---------
    d = dur["corner"]
    tcor, tlow_, tout, tmid_, tpost, tfar, trim = (L("corner", i) for i in (48, 50, 53, 55, 61, 62, 67))
    # V2: real time into the pass, ~0.5x while the four rotate, then the corner hold in ~real time (no freeze)
    rm = [[0, W_END], [tcor, S1(6.42)], [r3(we(53) - cuts["corner"]), S1(7.95)], [d, r3(S1(8.97) - 0.03)]]
    t2 = inv(rm, P2)
    add("corner", "04 BALL IN THE CORNER: X5 closes out under control, X3 in front of the post, X4 at the rim", rm,
        [key(0, CAM_WING2), key(0.6, CAM_CORNER, "inOut"), key(d, CAM_CORNER2, "inOut")],
        [lane("O2", "O4", GOLD, t2 - 0.1, inv(rm, C2) + 0.4, 1.6, dstAt=C2), mk("O4", t2, d + 0.3),
         route("X5", P2, arr("X5", P2), tlow_ - 0.1, d + 0.3), route("X3", P2, arr("X3", P2), tmid_ - 0.1, d + 0.3), route("O5", S1(6.3), arr("O5", S1(6.3)), tmid_ - 0.1, d + 0.3, GOLD),
         {"type": "deny", "player": "X3", "toward": [-2.45, 1.0], "from": r3(tpost - 0.1), "to": r3(d + 0.3)},
         glow(tfar - 0.05, d + 0.3)],
        [chip("BALL IN THE CORNER", 0.05, tlow_ - 0.1, "gold"), pin("X5", "CLOSES OUT", tlow_, d, "red"), pin("X3", "FRONTS THE POST", tpost - 0.1, d, "red"),
         pin("X4", "RIM", tfar, d, "red")])

    # 05 HIGH POST: ball back out, O3 flashes, X3 denies (the pass is never thrown) --------------------------------------
    d = dur["hp"]
    thp, tden = L("hp", 71), L("hp", 78)
    rm = [[0, r3(S1(8.97) - 0.03)], [tden, FLASH - 0.02], [d, S1(12.1)]]
    add("hp", "05 PROTECT THE HIGH POST: O3 flashes from the weak side, X3 denies with body and arm, no pass", rm,
        [key(0, CAM_CORNER2), key(0.8, CAM_HP, "inOut"), key(tden, CAM_HP2, "inOut"), key(d, CAM_HP2)],
        [route("O3", S1(9.4), FLASH, 0.3, d + 0.3, GOLD), zone([0.0, 5.6], thp - 0.1, d + 0.3, 0.95, GOLD),
         {"type": "deny", "player": "X3", "toward": [0.45, 5.45], "from": r3(tden - 0.5), "to": r3(d + 0.3)},
         lane("O2", "O3", RED, tden - 0.3, d + 0.3, 1.2), {"type": "blocked", "at": [-1.4, 5.85], "from": r3(tden), "to": r3(d + 0.3)}],
        [{**ttl(["PROTECT THE", "HIGH POST"], [1], thp - 0.1, tden - 0.15, 280, 96), "noOut": False}, pin("X3", "DENIES", tden - 0.1, d, "red"),
         chip("NO PASS", tden + 0.6, d, "white")])

    # 06 DANGER: reversal + skip; the wings and corners lit; X1 closes out under control --------------------------------
    d = dur["danger"]
    tdz, twc, tclose = L("danger", 82), L("danger", 85), L("danger", 91)
    rm = [[0, S1(12.1)], [tclose, S1(14.6)], [d, S1(15.55)]]
    spots = [[-5.45, 6.85], [5.45, 6.85], [-6.55, 1.4], [6.55, 1.4]]
    add("danger", "06 DANGER ZONES: wings and corners lit; reversal, skip, X1's controlled closeout", rm,
        [key(0, CAM_DANGER), key(tclose - 0.3, CAM_DANGER, "inOut"), key(d, CAM_DANGER2, "inOut")],
        [zone(s, twc - 0.1 + 0.15 * i, tclose + 0.2) for i, s in enumerate(spots)]
        + [{"type": "closeout", "id": "X1", "t0": P5 + 0.15, "t1": arr("X1", P5), "label": False, "from": r3(inv(rm, P5)), "to": r3(d + 0.3)}],
        [{**ttl(["DANGER ZONES"], [0], tdz - 0.1, twc - 0.1, 280, 100), "noOut": False}, chip("WINGS & CORNERS", twc - 0.05, tclose - 0.15, "white"),
         pin("X1", "UNDER CONTROL", tclose, d, "red")])

    # 07 CLOSEOUT TECHNIQUE: rewind to X5's corner closeout, low camera --------------------------------------------------
    d = dur["short"]
    ts, th, tb = L("short", 95), L("short", 97), L("short", 99)
    rm = [[0, S1(15.55)], [0.28, P2 + 0.05], [d, S1(8.0)]]
    add("short", "07 CONTROLLED CLOSEOUT: X5's corner closeout replayed low: short steps, hand up, baseline side", rm,
        [key(0, CAM_SHORT), key(d, CAM_SHORT)],
        [route("X5", P2, arr("X5", P2), 0.3, d + 0.3), {"type": "deny", "player": "X5", "toward": [-6.9, 0.2], "from": r3(tb - 0.1), "to": r3(d + 0.3)}],
        [rewind(), stamp("CONTROLLED CLOSEOUT", 0.0, 0.9, 262), chip("SHORT STEPS.", max(1.0, ts), th - 0.05, "gold"), chip("HAND UP.", th, tb - 0.05, "gold"),
         chip("PROTECT THE BASELINE.", tb, d, "red")])

    # 08 TALK: three real calls, each at the moment it is true ----------------------------------------------------------
    CL = {c["word"]: c for c in CAN["calls"]}
    d = dur["talkB"]
    rm = [[0, S1(8.0)], [0.28, S1(4.65)], [d, S1(5.45)]]   # V2: BALL! is called as X2 arrives (C1 + 0.5)
    tB = inv(rm, CL["BALL!"]["t"])
    add("talkB", "08a TALK: BALL! (X2 on the catch)", rm, [key(0, CAM_TALK_B)],
        [mk("X2", tB - 0.1, d + 0.2)], [rewind(), chip("TALK", 0.3, d, "gold", 200), pin("X2", "BALL!", tB, d, "white", 52)])
    d = dur["talkH"]
    rm = [[0, S1(14.55)], [d, S1(15.05)]]
    tH = inv(rm, CL["HELP!"]["t"])
    add("talkH", "08b TALK: HELP! (X5 at the rim, ball on the left wing)", rm, [key(0, CAM_TALK_H)],
        [mk("X5", 0.0, d + 0.2)], [chip("TALK", 0.0, d, "gold", 200), pin("X5", "HELP!", min(tH, 0.1), d, "white", 52)])
    d = dur["talkC"]
    rm = [[0, S1(7.3)], [d, S1(8.15)]]
    tC = inv(rm, CL["CUTTER!"]["t"])
    add("talkC", "08c TALK: CUTTER! (X4, O5's baseline cut)", rm, [key(0, CAM_TALK_C)],
        [mk("X4", 0.0, d + 0.2), route("O5", S1(6.3), arr("O5", S1(6.3)), 0.0, d + 0.2, GOLD)], [chip("TALK", 0.0, d, "gold", 200), pin("X4", "CUTTER!", min(tC, 0.2), d, "white", 52)])

    # 09 REBOUND: contest (SHOT!), all five find a body, X4 secures it -------------------------------------------------
    d = dur["reb"]
    tshot, tbody, tsec = L("reb", 117), L("reb", 120), L("reb", 126)
    rm = [[0, S1(15.45)], [tshot + 0.05, SH], [L("reb", 123) + 0.1, S1(17.0)], [tsec + 0.25, REB], [d, S1(18.6)]]
    tsh, tr = inv(rm, SH), inv(rm, REB)
    add("reb", "09 SHOT, BOX OUT, REBOUND: X1 contests, the five find a body, X4 secures the rebound", rm,
        [key(0, CAM_REB), key(tbody + 0.3, CAM_REB, "inOut"), key(tr, CAM_REB2, "inOut"), key(d, CAM_REB2)],
        [tether("X5", "O5", tbody, d + 0.3), tether("X2", "O2", tbody + 0.1, d + 0.3), tether("X3", "O1", tbody + 0.2, d + 0.3), tether("X1", "O3", tbody + 0.3, d + 0.3),
         mk("X4", tr - 0.6, d + 0.3), glow(tr - 0.1, d + 0.3, player="X4", r=1.0)],
        [pin("X1", "SHOT!", tsh, tbody - 0.1, "white", 52), {**ttl(["FIND A BODY.", "BOX OUT."], [1], tbody - 0.05, tsec - 0.1, 280, 92), "noOut": False},
         pin("X4", "REBOUND", tr, d, "gold"), chip("SECURE IT", tr + 0.2, d, "gold")])

    # 10 RECAP: the four rules, each on its own replay --------------------------------------------------------------------
    for sid, n, (lines, gold_i), rm_e, extra in (
            ("rec1", 1, (["1 · MOVE ON THE PASS"], 0), (S1(3.9), P1, C1 + 0.6), lambda dd, rr: [route(p, P1, arr(p, P1), inv(rr, P1), dd + 0.2) for p in DEF]),
            ("rec2", 2, (["2 · PROTECT THE HIGH POST"], 0), (S1(10.4), S1(10.9), S1(11.6)), lambda dd, rr: [{"type": "deny", "player": "X3", "toward": [0.45, 5.45], "from": 0.0, "to": r3(dd + 0.2)}]),
            ("rec3", 3, (["3 · RECOVER TO THE WINGS"], 0), (S1(14.35), S1(14.8), S1(15.55)), lambda dd, rr: [route("X1", P5 + 0.15, arr("X1", P5), 0.0, dd + 0.2)]),
            ("rec4", 4, (["4 · FINISH WITH THE REBOUND"], 0), (S1(16.95), REB, S1(18.3)), lambda dd, rr: [mk("X4", 0.0, dd + 0.2)])):
        d = dur[sid]
        a, m_, b = rm_e
        rm = [[0, a], [d * 0.45, m_], [d, b]] if (m_ - a) / (d * 0.45) <= 1.2 and (b - m_) / (d * 0.55) <= 1.2 else [[0, a], [d, min(b, a + 1.15 * d)]]
        add(sid, f"10 RECAP rule {n}", rm, [key(0, RECAP_CAM[sid])], extra(d, rm),
            [{**ttl(*lines_gold(lines, gold_i), 0.0, d, 280, 64), "reveal": "block", "hold": 2, "noOut": n != 4}])

    # 11 CLOSE: the zone moving as one (hull), title, logo ----------------------------------------------------------------
    d = dur["close"]
    rm = [[0, S1(12.2)], [d, min(PLAY["duration"] - 0.05, S1(12.2) + d)]]   # V2: real time, the unit through the end
    tunit = L("close", 147)
    add("close", "11 CLOSE: FIVE DEFENDERS. ONE CONNECTED UNIT. + logo", rm, [key(0, CAM_CLOSE), key(d, CAM_CLOSE2, "inOut")],
        [{"type": "covHull", "ids": DEF, "base": S1(12.2), "color": GOLD, "from": 0.1, "to": r3(d + 0.2)},
         link("X1", "X2", tunit, d + 0.2), link("X2", "X3", tunit + 0.1, d + 0.2), link("X1", "X3", tunit + 0.2, d + 0.2),
         link("X3", "X4", tunit + 0.3, d + 0.2), link("X3", "X5", tunit + 0.4, d + 0.2)],
        [{**ttl(["FIVE DEFENDERS."], [0], 0.05, tunit - 0.1, 280, 96), "noOut": False}, ttl(["ONE CONNECTED", "UNIT."], [1], tunit - 0.05, d, 280, 96),
         {"type": "scrim", "opacity": 0.28, "from": r3(L("close", 150) - 0.2), "to": r3(d + 0.2)},
         {"type": "logo", "from": r3(L("close", 150)), "to": r3(d), "y": 1080, "width": 250}])

    kw = ["2-1-2", "top,", "middle,", "low.", "move", "air.", "contains", "four", "corner?", "closes", "post.", "rim.", "high", "flash.", "danger",
          "corners.", "control.", "Short", "Hand", "baseline.", "talk.", "ball.", "help.", "cutter.", "body,", "box", "rebound.", "pass.", "wings.",
          "Five", "connected"]
    ep = {"id": "e2a-how-to-defend-212-zone-v2-master", "title": "HOW TO DEFEND A 2-1-2 ZONE", "fps": 30, "voice": voice, "tail": r3(t_end - words[-1]["end"]),
          "autoSfx": False, "pinV2": True, "env": env, "athleteRenderer": "v33", "words": words,
          "subtitleGroups": SUB_GROUPS, "subtitleBlock": True, "subtitleCommas": True, "subtitleY": 1500,
          "keywords": kw, "gradeBottom": 0.3, "shots": shots, "plays": {"P": PLAY}}
    if music:
        ep["music"] = {"src": music, "volume": 1}
    return {"episode": ep}, {"duration": t_end, "cuts": cuts, "dur": dur}


def lines_gold(lines, gi):
    return lines, [gi]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--voice", default="zone212def/mix-A.wav")
    ap.add_argument("--music")
    ap.add_argument("--fit")
    ap.add_argument("--env", default="cinema")
    a = ap.parse_args()
    words = json.load(open(os.path.join(ZD, "zone212def-A.words.json")))
    words = [{**x, "text": ("2-1-2" + x["text"][11:]) if x["text"].lower().startswith("two-one-two") else x["text"]} for x in words]
    props, meta = build(words, a.voice, a.music, a.env)
    json.dump(props, open(a.out, "w"))
    if a.fit:
        ep = dict(props["episode"]); ep["plays"] = {"P": PLAY["id"]}
        json.dump(ep, open(a.fit, "w")); json.dump(words, open(a.fit.replace(".json", ".words.json"), "w"))
    print(json.dumps(meta, indent=0))
