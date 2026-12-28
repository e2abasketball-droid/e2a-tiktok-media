#!/usr/bin/env python3
"""E2A SPORTS - BASKETBALL IQ - HOW TO BEAT A 2-1-2 ZONE V4 (owner brief 2026-11-30 22:47Z: curiosity hook, more energy per
read, simpler recap, educational close + secondary B2B CTA). SAME plays, players and validator as V3 (zone212v3-*,
PASS); only narration, timing, cameras and graphics change. V3 edit (_gen-zone212v3.py) is kept untouched.
  python3 tactical/episodes/_gen-zone212v4.py --out props.json [--mode A|B|C]

V3 notes: E2A SPORTS - BASKETBALL IQ - HOW TO BEAT A 2-1-2 ZONE V3 (owner brief 2026-11-30 18:32Z: stronger hook, clearer
formation, better storytelling). Built on the V2 edit (_gen-zone212v2.py, kept untouched); "an evolution of V2, not a
complete remake".

Plays: tactical/specs/_gen-zone212v3.py = the V2 plays with a 5.0 s longer SET pre-roll (validator
tools/zone212v3_validate.py PASS: OPENING gate + FORMATION gate). What changes from V2:
  * 01 OPEN is ONE continuous real-time shot from frame 0: the set 2-1-2 (title HOW TO BEAT A 2-1-2 ZONE), the zone lit
    on "two-one-two", TWO UP / ONE IN THE MIDDLE / TWO DOWN LOW lit with the words, the camera eases toward O1, O1 takes
    his dribbles, releases the wing pass on "wing" (X2 still in his spot), the defense reacts, straight into READ 1.
    No rewind, no reset, no pass in progress at the start.
  * the READ 1-4 shots are V2's (same cause -> effect, cameras, gates); the RESET / READ 4 stamps now end before the
    first cause chip (V2 known flaw: 0.25 s overlap).
  * RECAP: one wing catch replayed, the four lanes in ONE style, the four tabs lit in turn then ALL lit with
    "ONE WING CATCH. FOUR READS." (never a single selected read at the end).
  * CLOSE: shorter, on a moving replay.
  python3 tactical/episodes/_gen-zone212v3.py --out props.json [--fit ep.json] [--music p]"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from _e2a_cause_effect import CauseEffect  # noqa: E402

T = os.path.dirname(os.path.dirname(D))
ZD = os.path.join(D, "zone212v3")   # plays, validation, frames: V3 (unchanged)
Z4 = os.path.join(D, "zone212v4")
BR = {"S": "shoot", "D": "dump", "M": "middle", "K": "kick"}
PLAYS = {k: json.load(open(os.path.join(T, "tactical", "plays", f"zone212v3-{n}.json"))) for k, n in BR.items()}
VAL = json.load(open(os.path.join(ZD, "validation", "zone212v3-validation.json")))
assert VAL["verdict"] == "PASS"
OFF = PLAYS["S"]["marks"]["k0"]   # engine offset of the V3 plays (5.6 s: the longer set pre-roll)
assert OFF == 5.6
GOLD, WHITE, RED = "#C9A24D", "#FFFFFF", "#E5483A"
TRUTH = {b: {k: [[a + OFF, c + OFF] for a, c in v] for k, v in w.items()} for b, w in VAL["truth_windows_owner_s"].items()}
o = lambda t: round(t + OFF, 3)
E = lambda p: [round(-p[0], 3), p[1]]
r3 = lambda x: round(x, 3)
MS, MD, MM, MK = (PLAYS[k]["marks"] for k in "SDMK")
HOOP = [0.0, 1.575]
WING = E((5.60, 5.70))
FR = lambda b: os.path.join(ZD, f"zone212v3-{b}.frames.json")

LINES_A = [("intro", "Want to BREAK a two-one-two zone?"), ("promise", "One wing pass. FOUR ways to punish it.")]
LINES_HOOK = {"A": LINES_A, "B": [("intro", "A two-one-two zone looks solid. Until you attack THIS gap.")],
              "C": [("intro", "Struggling against a two-one-two zone? Watch what happens when the ball hits the wing.")]}
BODY = [("form", "Two up, one in the middle, two down low."),
        ("wing", "Get the ball to the wing, and make the defense choose."),
        ("shoot", "If the low defender stays, and the top can't recover... SHOOT."),
        ("dump", "But if the low defender flies out, punish the space behind him."),
        ("middle", "If the middle defender drops... the HIGH POST opens."),
        ("kick", "And if the top defender helps? Kick it out. Make them pay."),
        ("recap", "Shoot. Dump. Middle. Kick."), ("lesson", "One wing catch. Four reads."),
        ("close", "That's how you attack a two-one-two zone.")]
LINES = LINES_A + BODY
READS = ["SHOOT", "DUMP", "MIDDLE", "KICK"]
# subtitles one SENTENCE at a time (owner P7: lower density; V1 showed the whole line, up to 4 rows)
def sub_groups(lines):
    """subtitles one SENTENCE at a time (owner P7: lower density)"""
    out = []
    for _, _t in lines:
        _n = 0
        for _w in _t.split():
            _n += 1
            if _w[-1] in ".?!":
                out.append(_n)
                _n = 0
        if _n:
            out.append(_n)
    return out


orb = lambda tg, dist, pitch, yaw=0, fov=52: {"type": "orbit", "target": [tg[0], tg[1], 0.6], "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
key = lambda at, rig, ease=None: {"at": round(at, 3), "rig": rig, **({"ease": ease} if ease else {})}
# cameras: scripts/fit-search.mts over each shot's ENGINE window, safe frame y 430-1380 (chips above, subtitles below)
CAM_HOOK = orb([-2.13, 7.5], 9.25, 62, -24)          # O1 / X2 / O2 / X5: the wing pass and catch
CAM_HOOK2 = orb([-2.13, 7.4], 8.9, 62, -24)
CAM_FORM = orb([0.1, 10.27], 20.75, 56, 0, 56)       # elevated 3/4, all ten (fit-search: the court width sets 20.75 m); fills the frame better than the V1 overhead
CAM_FORM2 = orb([-0.8, 9.6], 18.5, 56, -6, 56)       # push-in toward the ball side for the wing entry
CAM_SWING = orb([-2.87, 7.09], 10.75, 62, -12)       # O1, X2 holding, O2, X5, O5
CAM_SHOOT = orb([-2.99, 6.31], 10.25, 62, -12)       # O2, X2 late, X5 home, O5 (decision)
CAM_SHOOT_W = orb([-3.25, 3.64], 16.0, 62, 0)        # + the ball to the rim
CAM_DUMP = orb([-4.0, 4.3], 9.6, 62, 12)             # O2, X5 closing, O5 on the baseline
CAM_DUMP_W = orb([-2.37, 3.26], 13.25, 62, 24)       # + X4, the finish
CAM_MID = orb([-1.59, 6.32], 13.25, 56, -24)         # X3 AND O4 together, O2, O5
CAM_MID_W = orb([-2.14, 4.71], 16.5, 56, -12)        # + the jumper to the rim
CAM_KICK = orb([1.98, 6.86], 10.25, 56, 24)          # O4, X1 helping, O3 alone
CAM_KICK_W = orb([3.03, 3.85], 16.5, 56, 12)         # + the skip pass, the three
CAM_OPEN = orb([-0.92, 7.22], 10.75, 62, 0)          # V3 open: the five defenders + O1 + O4/O5 (fit-search over the set, engine 0-5 s)
CAM_OPEN2 = orb([-1.25, 7.2], 10.5, 62, -5)          # slow drift toward the ball side while the lines are explained
CAM_RECAP = orb([0.1, 10.27], 20.75, 56, 0, 56)
CAM_CLOSE = orb([3.11, 2.51], 15.25, 56, -12)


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
    """engine -> shot time on the forward part of a remap (after the rewind)"""
    def f(et):
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            if pb > pa and pa <= et <= pb:
                return a + (b - a) * (et - pa) / (pb - pa)
        return rm[-1][0] if et > rm[-1][1] else rm[1][0]
    return f


def gate(play, name, remap, fr, to):
    win = TRUTH[BR[play]][name]
    ok = [x / 30 for x in range(int(fr * 30), int(to * 30) + 1) if any(a <= ptime(remap, x / 30) <= b for a, b in win)]
    assert ok, f"claim {name} ({play}) is never true in [{fr}, {to}]"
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
stamp = lambda text, fr, to, y=110: {"type": "stamp", "text": text, "tone": "gold", "y": y, "instant": True, "from": r3(fr), "to": r3(to)}
cov = lambda fr, to, **kw: {"type": "coverage", "scheme": "2-1-2", "stable": True, "labelYaw": 90, "from": r3(fr), "to": r3(to), **kw}
space = lambda at, fr, to, r=1.0: {"type": "openSpace", "at": at, "r": r, "color": GOLD, "from": r3(fr), "to": r3(to)}
glow = lambda fr, to: {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(fr), "to": r3(to)}
reads = lambda keys, fr, to, y=175, size=56: {"type": "reads", "labels": READS, "keys": [[r3(a), n] for a, n in keys], "y": y, "size": size, "from": r3(fr), "to": r3(to)}
rewind = lambda: {"type": "rewind", "from": 0.0, "to": 0.28}


def after_rewind(items, t=0.3):
    """graphics measured before the reset point start once the rewind is over"""
    return [{**x, "from": max(t, x["from"])} for x in items]


def after_stamp(chips, t):
    """V3: the first cause chip waits until the RESET / READ 4 stamp is gone (V2 known flaw: 0.25 s overlap)"""
    out = [{**c, "from": max(c["from"], r3(t + 0.05))} for c in chips]
    assert all(c["to"] - c["from"] >= 0.3 for c in out), out
    return out


def line_words(words, lines):
    res, i = {}, 0
    norm = lambda s: "".join(c for c in s.lower() if c.isalnum()).replace("twoonetwo", "212")
    for k, text in lines:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w["text"]) for w in seg] == [norm(x) for x in text.split()], (k, [w["text"] for w in seg])
        res[k] = seg
        i += n
    assert i == len(words)
    return res


CAM_OPEN0 = orb([-0.92, 7.22], 11.6, 60, 6)          # V4: first frame slightly wider + yaw, eases into CAM_OPEN (subtle active move)
CAM_SHOOT_PUSH = orb([-3.70, 6.00], 9.3, 62, -14)    # V4: controlled push toward the shooter before the release
CAM_DUMP_PUSH = orb([-4.0, 4.4], 9.0, 62, 14)        # V4: anticipation on X5's closeout
CAM_MID_PUSH = orb([-1.59, 6.32], 12.75, 56, -24)     # V4: X3 and O4 a bit closer while X3 drops
CAM_KICK_PUSH = orb([1.90, 6.80], 9.4, 56, 26)       # V4: on O4's catch, X1 helping
CAM_OPEN_W = orb([-2.90, 6.80], 12.8, 62, -6)       # V4: 2.5-4.6 s, eases toward the wing receiving area (gold)
CAM_RECAP2 = orb([0.1, 10.0], 19.9, 56, 0, 56)       # V4: slow push during the recap (not a static wide)


def build(words, voice, music, env, lines):
    W = line_words(words, lines)
    s0 = lambda k: W[k][0]["start"]
    t_end = r3(W["close"][-1]["end"] + 1.0)
    order = ["open", "shoot", "dump", "middle", "kick", "recap", "close"]
    cuts = {"open": 0.0, **{k: r3(s0(k) - 0.12) for k in order[1:]}}
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda line, i: W[line][i]["start"] - cuts[{"lesson": "recap"}.get(line, line)]
    w = lambda line, i: W[line][i]["start"]
    shots, ce_report = [], {}

    def add(sid, name, play, rm, cam, ov3, screen):
        check_speed(rm, sid)
        shots.append({"id": sid, "name": name, "at": cuts[sid], "play": play, "remap": rm, "camera": cam, "ov3": ov3, "screen": screen})

    # ONE continuous clock for OPEN + READ 1 (no rewind): video time -> engine time
    t_rel1 = r3(w("wing", 5) + 0.05)                 # the wing pass leaves O1 on "wing"
    t_c1 = r3(w("shoot", 0))                         # O2 catches as the READ 1 line starts
    t_sh = r3(w("shoot", 10) - 0.05)                 # O2 releases on "SHOOT"
    t_mk = r3(t_sh + (MS["make"] - MS["rel"]))
    t_e1 = cuts["dump"]
    CLOCK = [[0.0, 0.0], [t_rel1, MS["rel1"]], [t_c1, MS["catch1"]], [t_sh, MS["rel"]], [t_mk, MS["make"]],
             [t_e1, min(PLAYS["S"]["duration"], MS["make"] + 0.35)]]

    def sl(c0, c1):
        return [[0.0, r3(ptime(CLOCK, c0))]] + [[r3(t - c0), p] for t, p in CLOCK if c0 < t < c1] + [[r3(c1 - c0), r3(ptime(CLOCK, c1))]]

    # 01 OPEN (frame 0 = the SET 2-1-2, title HOW TO BREAK A 2-1-2 ZONE, camera already moving) ----------------------
    # 0.0-0.8 shape + title | 0.8-2.5 three layers swept fast with the hook | 2.5-~4.9 the wing receiving area (gold)
    # | the formation line lights the layers with the words | GET IT TO THE WING, pass on "wing" (X2 held his spot)
    d = dur["open"]
    hook_end = W[lines[-len(BODY) - 1][0]][-1]["end"]  # end of the last hook line
    tup, tmid, tlow, tget, tch = w("form", 0), w("form", 2), w("form", 6), w("wing", 0), w("wing", 10)
    rm = sl(0.0, d)
    s0f, _ = gate("S", "shape_212", rm, 0.0, t_rel1)
    assert s0f == 0.0, "the first frame must show the set 2-1-2"
    _, x1 = gate("S", "x2_hold", rm, 0.0, t_rel1)
    assert x1 >= t_rel1 - 0.04, ("X2 must hold until the pass leaves O1", x1, t_rel1)
    ALL = ["X1", "X2", "X3", "X4", "X5"]
    sweep = [[0.8, ["X1", "X2"]], [1.35, ["X3"]], [1.9, ["X4", "X5"]], [2.45, ALL]]
    rings = [mk(p, a_, b_) for a_, b_, ps in ((tup - 0.05, tmid - 0.05, ["X1", "X2"]), (tmid - 0.05, tlow - 0.05, ["X3"]), (tlow - 0.05, tget - 0.1, ["X4", "X5"])) for p in ps]
    add("open", "01 OPEN V4: set 2-1-2 + HOW TO BREAK title on frame 0, camera easing in; layers swept with the hook; gold wing area; layers named; wing pass on 'wing'", "S", rm,
        [key(0, CAM_OPEN0), key(2.3, CAM_OPEN, "inOut"), key(3.4, CAM_OPEN_W, "inOut"), key(4.8, CAM_OPEN_W, "inOut"), key(tup + 0.1, CAM_OPEN, "inOut"), key(tlow + 0.6, CAM_OPEN2, "inOut"), key(t_rel1 - 0.2, CAM_SWING, "inOut"), key(d, CAM_SHOOT, "inOut")],
        [cov(0.75, 2.5, mode="active", active=ALL, dim=0.35, activeKeys=sweep),   # V4: layers swept with the hook, then OFF so the wing area is the only gold
         cov(tup - 0.15, tget + 0.2, mode="active", active=ALL, dim=0.35,
             activeKeys=[[r3(tup - 0.15), ["X1", "X2"]], [r3(tmid - 0.05), ["X3"]], [r3(tlow - 0.05), ["X4", "X5"]], [r3(w("form", 8) + 0.35), ALL]]),
         space(WING, 2.5, r3(max(4.6, hook_end + 0.1)), 1.0)]
        + rings + [lane("O1", "O2", GOLD, t_rel1 - 0.15, d + 0.4, 1.8, dstAt=MS["catch1"]), mk("O2", t_rel1 - 0.15, d + 0.4)],
        [{**ttl(["HOW TO BREAK", "A 2-1-2 ZONE"], [1], 0.0, tup - 0.1, 270, 104), "reveal": "block", "hold": 2},
         ttl(["TWO UP"], [0], tup - 0.05, tmid - 0.08, 300, 104), ttl(["ONE IN THE MIDDLE"], [0], tmid - 0.05, tlow - 0.08, 300, 96),
         {**ttl(["TWO DOWN LOW"], [0], tlow - 0.05, tget - 0.12, 300, 104), "noOut": False},
         chip("GET IT TO THE WING", tget - 0.05, tch - 0.1, "gold"), reads([(0.0, -1)], tch - 0.1, d + 0.3)])

    # 02 READ 1 SHOOT: X5 stays home, X2 can't recover; push toward the shooter before the release, wide for the make ----
    d = dur["shoot"]
    c0 = cuts["shoot"]
    tst, ttop, tsh = L("shoot", 4), L("shoot", 7), L("shoot", 10)
    rm = sl(c0, c0 + d)
    t_rel, t_make = inv(rm, MS["rel"]), inv(rm, MS["make"])
    h0, h1 = gate("S", "x5_inside", rm, 0.0, t_rel)
    w0, w1 = gate("S", "o2_open", rm, 0.0, t_rel)
    add("shoot", "02 READ 1 SHOOT: X5 stays, X2 can't recover -> push-in on the shooter, release on SHOOT, wide for the make", "S", rm,
        [key(0, CAM_SHOOT), key(max(0.3, ttop - 0.3), CAM_SHOOT, "inOut"), key(t_rel - 0.05, CAM_SHOOT_PUSH, "inOut"), key(t_rel + 0.85, CAM_SHOOT_W, "inOut")],
        [mk("O2", 0.0, t_rel + 0.3), space(WING, max(w0, ttop - 0.1), w1, 1.0),
         {"type": "closeout", "id": "X2", "t0": MS["rel1"], "t1": MS["rel"], "late": MS["rel"], "label": True, "from": r3(ttop - 0.1), "to": r3(t_rel + 0.4)},
         glow(t_make, d + 0.3)],
        [pin("X5", "HE STAYS", max(h0, tst - 0.1), min(h1, ttop - 0.1)), chip("SHOOT", tsh - 0.05, d, "gold"),
         reads([(0.0, 0)], 0.0, d + 0.3)])

    # 03 READ 2 DUMP (reset to the same pass): X5 FLIES OUT -> the space behind him -> bounce pass on "punish", layup ------
    d = dur["dump"]
    tout, tdump = L("dump", 5), L("dump", 7)
    R0 = o(1.10)
    rm = [[0, MS["make"] + 0.35], [0.28, R0], [tdump + 0.05, MD["rel"]], [d, min(PLAYS["D"]["duration"], MD["make"] + 0.3)]]
    t_rel, t_make = inv(rm, MD["rel"]), inv(rm, MD["make"])
    u0, _ = gate("D", "x5_out", rm, 0.3, t_rel + 0.5)
    ce = CauseEffect(FR("dump"), "X5", "O5", "O2", search_from=o(1.05), release=MD["rel"], catch=MD["catch"], min_clear=1.3, r=0.95,
                     labels=("FLIES OUT", "SPACE BEHIND", "DUMP"))
    ce_report["dump"] = ce.report
    f = fwd(rm)
    add("dump", "03 READ 2 DUMP (reset): X5 flies out, the space behind him opens, bounce pass on 'punish', layup", "D", rm,
        [key(0, CAM_SHOOT_W), key(0.4, CAM_DUMP, "inOut"), key(t_rel - 0.1, CAM_DUMP_PUSH, "inOut"), key(t_rel + 0.75, CAM_DUMP_W, "inOut")],
        after_rewind(ce.items(f)) + [glow(t_make, d + 0.3)],
        [rewind(), stamp("READ 2 · SAME PASS", 0.0, 0.55, 262)] + after_stamp(ce.chips(f, 330, 66, end=MD["make"] + 0.3), 0.55) + [reads([(0.0, 1)], 0.0, d + 0.3)])
    assert f(ce.t_move) <= tout + 0.3 and u0 <= t_rel, ("X5 must be moving out at 'flies out' and out before the pass", f(ce.t_move), u0, tout)

    # 04 READ 3 MIDDLE (reset): X3 drops -> the HIGH POST opens -> O4 flashes, catches, jumper -----------------------------
    d = dur["middle"]
    tdrop, topen = L("middle", 4), L("middle", 8)
    rm = [[0, MD["make"] + 0.3], [0.28, R0], [topen + 0.15, MM["rel"]], [d, min(PLAYS["M"]["duration"], MM["make"] + 0.1)]]
    t_rel, t_c, t_make = inv(rm, MM["rel"]), inv(rm, MM["catch"]), inv(rm, MM["make"])
    q0, _ = gate("M", "x3_dropped", rm, 0.3, t_c)
    ce = CauseEffect(FR("middle"), "X3", "O4", "O2", search_from=o(1.05), release=MM["rel"], catch=MM["catch"], min_clear=1.8, r=1.0,
                     labels=("MIDDLE DROPS", "HIGH POST", "MIDDLE"))
    ce_report["middle"] = ce.report
    f = fwd(rm)
    add("middle", "04 READ 3 MIDDLE (reset): X3 drops, the high post opens (same camera), O4 catches and rises", "M", rm,
        [key(0, CAM_DUMP_W), key(0.4, CAM_MID, "inOut"), key(max(0.8, tdrop), CAM_MID_PUSH, "inOut"), key(t_c, CAM_MID_PUSH, "inOut"), key(t_c + 0.9, CAM_MID_W, "inOut")],
        after_rewind(ce.items(f)) + [glow(t_make, d + 0.3)],
        [rewind(), stamp("READ 3 · SAME PASS", 0.0, 0.55, 262)] + after_stamp(ce.chips(f, 330, 66, end=MM["make"] + 0.1), 0.55) + [reads([(0.0, 2)], 0.0, d + 0.3)])
    assert f(ce.t_move) <= tdrop + 0.3 and q0 <= t_rel, ("X3 must be dropping at 'drops' and dropped before the pass", f(ce.t_move), q0, tdrop)

    # 05 READ 4 KICK (branch of READ 3): ONLY X1 helps on O4 -> O3 alone -> kick on "Kick", three on "Make them pay" -----
    d = dur["kick"]
    thelp, tkick = L("kick", 5), L("kick", 6)
    R4 = MK["catch"] - 0.05
    rm = [[0, MM["make"] + 0.1], [0.28, R4], [tkick + 0.05, MK["rel2"]], [d, min(PLAYS["K"]["duration"], MK["make"] + 0.2)]]
    t_k, t_kc, t_make = inv(rm, MK["rel2"]), inv(rm, MK["catch2"]), inv(rm, MK["make"])
    c0, _ = gate("K", "x1_help", rm, 0.3, t_k + 0.2)
    ce = CauseEffect(FR("kick"), "X1", "O3", "O4", search_from=MK["catch"] + 0.1, release=MK["rel2"], catch=MK["catch2"], min_clear=3.0, r=1.1,
                     labels=("TOP HELPS", "SHOOTER ALONE", "KICK OUT"))
    ce_report["kick"] = ce.report
    f = fwd(rm)
    add("kick", "05 READ 4 KICK (branch of READ 3): X1 helps on O4, O3 alone, kick-out on 'Kick', three on 'Make them pay'", "K", rm,
        [key(0, CAM_MID_W), key(0.4, CAM_KICK_PUSH, "inOut"), key(t_k - 0.1, CAM_KICK, "inOut"), key(t_k + 0.75, CAM_KICK_W, "inOut")],
        ce.items(f) + [{"type": "closeout", "id": "X1", "t0": MK["rel2"], "t1": MK["shot"], "late": MK["shot"], "label": True, "from": r3(t_kc - 0.2), "to": r3(d + 0.3)},
                       glow(t_make, d + 0.3)],
        [rewind(), stamp("READ 4 · SAME CATCH", 0.0, 0.55, 262)] + after_stamp(ce.chips(f, 330, 66, end=MK["make"] + 0.2), 0.55) + [reads([(0.0, 3)], 0.0, d + 0.3)])
    assert f(ce.t_move) <= thelp + 0.3 and c0 <= t_k, ("X1 must be helping at 'helps' and on O4 before the kick", f(ce.t_move), c0, thelp)
    assert t_make <= d - 0.15, ("the three must go in before the cut", t_make, d)

    # 06 RECAP: the wing catch replayed, four lanes one by one with SHOOT / DUMP / MIDDLE / KICK, then all four:
    # ONE WING CATCH. FOUR READS. Slow camera push (no static wide) ----------------------------------------------------
    d = dur["recap"]
    ts, tdp, tmi, tki = (L("recap", i) for i in range(4))
    tone = L("lesson", 0)
    rm = [[0, MK["make"] + 0.2], [0.28, MS["catch1"] - 0.55], [d, MS["catch1"] + 0.35]]
    add("recap", "06 RECAP: wing catch replay; shoot / dump / middle / kick lanes in turn, then all four: ONE WING CATCH. FOUR READS.", "S", rm,
        [key(0, CAM_KICK_W), key(0.4, CAM_RECAP, "inOut"), key(d, CAM_RECAP2, "inOut")],
        [mk("O2", 0.3, d + 0.3), lane("O2", HOOP, GOLD, ts - 0.05, d + 0.3, 1.5), lane("O2", "O5", GOLD, tdp - 0.05, d + 0.3, 1.5),
         lane("O2", "O4", GOLD, tmi - 0.05, d + 0.3, 1.5), lane("O4", "O3", GOLD, tki - 0.05, d + 0.3, 1.5)],
        [rewind(), reads([(0.0, -1), (ts - 0.05, 0), (tdp - 0.05, 1), (tmi - 0.05, 2), (tki - 0.05, 3), (tone - 0.1, 99)], 0.2, d + 0.3, 175, 64),
         {**ttl(["ONE WING CATCH.", "FOUR READS."], [1], tone - 0.05, d, 300, 92), "noOut": False}])

    # 07 CLOSE: the educational line over a slow replay of the kick-out three + E2A logo. No follow headline (V4: the
    # B2B CTA is added as a small secondary overlay by tools/apply_content_cta.py, top safe area) --------------------
    d = dur["close"]
    rm = [[0, MK["shot"] - 0.25], [d, min(PLAYS["K"]["duration"], MK["make"] + 0.3)]]
    add("close", "07 CLOSE: THAT'S HOW YOU ATTACK A 2-1-2 ZONE (voice + subtitle) over a slow replay of the three + E2A logo", "K", rm,
        [key(0, CAM_RECAP2), key(0.5, CAM_CLOSE, "inOut"), key(d, CAM_CLOSE)], [glow(inv(rm, MK["make"]), d + 0.3)],
        [{"type": "scrim", "opacity": 0.32, "from": 0.0, "to": r3(d + 0.2)},
         {"type": "logo", "from": 0.2, "to": r3(d), "y": 1080, "width": 250}])

    kw = ["BREAK", "2-1-2", "FOUR", "up,", "middle,", "low.", "wing,", "choose.", "stays,", "recover...", "SHOOT.", "out,",
          "space", "drops...", "HIGH", "POST", "helps?", "Kick", "pay.", "Shoot.", "Dump.", "Middle.", "Kick.", "reads.", "attack", "gap.", "solid."]
    ep = {"id": "e2a-how-to-beat-212-zone-v4-master", "title": "HOW TO BREAK A 2-1-2 ZONE", "fps": 30, "voice": voice, "tail": r3(t_end - words[-1]["end"]),
          "autoSfx": False, "pinV2": True, "env": env, "athleteRenderer": "v33", "words": words,
          "subtitleGroups": sub_groups(lines), "subtitleBlock": True, "subtitleCommas": True, "subtitleY": 1500,
          "keywords": kw, "gradeBottom": 0.3, "shots": shots, "plays": PLAYS}
    if music:
        ep["music"] = {"src": music, "volume": 1}
    return {"episode": ep}, {"duration": t_end, "cuts": cuts, "dur": dur, "cause_effect": ce_report}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", default="A", choices=["A", "B", "C"])
    ap.add_argument("--voice")
    ap.add_argument("--music")
    ap.add_argument("--env", default="cinema")
    a = ap.parse_args()
    lines = LINES_HOOK[a.mode] + BODY
    words = json.load(open(os.path.join(Z4, f"zone212v4-{a.mode}.words.json")))
    words = [{**x, "text": "2-1-2" + x["text"][len("two-one-two"):] if x["text"].lower().startswith("two-one-two") else x["text"]} for x in words]
    props, meta = build(words, a.voice or f"zone212v4/mix-{a.mode}.wav", a.music, a.env, lines)
    json.dump(props, open(a.out, "w"))
    print(json.dumps(meta, indent=0))
