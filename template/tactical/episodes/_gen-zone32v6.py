#!/usr/bin/env python3
"""E2A SPORTS - HOW TO BEAT A 3-2 ZONE V6 ("WATCH THE DEFENDER. ATTACK THE SPACE.", owner brief 2026-11-30 14:54Z).
Rebuild of the V5 edit (_gen-zone32iq.py stays untouched) from the SAME source possession, upgraded
(tactical/specs/_gen-zone32v6.py: O5 pivot + jab, O4 plant, head look chain), validated by tools/zone32iq_validate.py.
Cause -> effect story, every claim gated by the measured events:
  HOOK      0-2.4   A: defender-first (freeze on X5 before he commits, red ring, WATCH THIS DEFENDER.)
                    B: scoring tease (cutter accelerating, pass leaves, cut away before the catch)
  FORM      2.4-3.7 overhead 3-2 reveal: top three, then bottom two
  CIRC+FLASH        ball moves (slightly accelerated), O5 flashes, HIGH POST, catch at natural-ish speed
  DECISION          ONE stable camera (E): catch, pivot + jab, X5 commits (HE HELPS), E2A SPACE REVEAL
                    (ring -> ghost -> space -> cutter path -> pass lane), controlled slow motion
  ATTACK + SCORE    camera F follows the cutter, pass, camera G on the finish, ball through the rim, graphics off
  INSTANT BREAKDOWN 2.6 s overhead rewind: HE HELPS / SPACE OPENS / CUT BEHIND
  TAKEAWAY          moving finish, PUNISH THE ROTATION., logo (about 1.4 s)
  python3 tactical/episodes/_gen-zone32v6.py --mode A|B --out props.json [--fit ep.json]"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from _e2a_space_reveal import SpaceReveal  # noqa: E402

T = os.path.dirname(os.path.dirname(D))
ZD = os.path.join(D, "zone32v6")
PLAY = json.load(open(os.path.join(T, "tactical", "plays", "zone32v6.json")))
PLAYS = {"P": PLAY}
VAL = json.load(open(os.path.join(ZD, "validation", "zone32v6-validation.json")))
OFF = 0.6
GOLD, NAVY, WHITE, RED = "#C9A24D", "#0B1C3D", "#FFFFFF", "#E5483A"
TRUTH = {k: [[a + OFF, c + OFF] for a, c in v] for k, v in VAL["truth_windows_owner_s"].items()}
EV = {k: (v + OFF if v is not None else None) for k, v in VAL["events_owner_s"].items()}   # measured events, engine s
MK = PLAY["marks"]
SR = SpaceReveal(os.path.join(ZD, "validation", "zone32v6.frames.json"), EV, helper="X5", cutter="O4", passer="O5")
o = lambda t: round(t + OFF, 3)                 # owner -> engine time

LINES = {"watch": "Watch this defender.",
         "setup": "Against a three-two zone, get the ball into the high post.",
         "help": "Now watch what happens when the help steps up.",
         "space": "He leaves space behind him.",
         "score": "Time the cut. Make the pass. Easy finish.",
         "close": "That's how you punish the rotation.",
         "hookb": "How to beat a three-two zone."}
ORDER = {"A": ["watch", "setup", "help", "space", "score", "close"], "B": ["hookb", "setup", "help", "space", "score", "close"]}
TOTAL = 21.0
CUTS = {"hook": 0.0, "form": 2.4, "circ": 3.7, "flash": 5.0, "dec": 6.4, "att": 11.05, "score": 12.85, "bd": 14.45, "close": 17.1}

orb = lambda tg, dist, pitch, yaw=0, fov=52: {"type": "orbit", "target": tg, "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
key = lambda at, rig, ease=None: {"at": round(at, 3), "rig": rig, **({"ease": ease} if ease else {})}
r3 = lambda x: round(x, 3)

# cameras (engine coordinates, pitch from vertical, basket at the top: yaw in [-40, 0]); checked with scripts/frame-fit.mts
CAM_HA0 = orb([-0.25, 4.1, 0.6], 11.0, 50, -24, 52)       # hook A: elevated 3/4 on O5 + X5 + the gap
CAM_HA1 = orb([-0.15, 3.9, 0.6], 9.4, 50, -24, 52)        # push-in
CAM_HB0 = orb([-1.1, 3.6, 0.6], 12.2, 50, -22, 52)        # hook B: on the cutter + passer
CAM_HB1 = orb([-0.9, 3.7, 0.6], 11.3, 50, -18, 52)
CAM_B = orb([-0.05, 6.6, 0.6], 18.6, 18, 0, 62)           # B formation: clean overhead
CAM_B2 = orb([-0.05, 6.4, 0.6], 18.0, 18, 0, 62)
CAM_C = orb([2.4, 6.6, 0.6], 12.6, 54, -18, 52)           # C ball movement (follows O1 -> O2)
CAM_C2 = orb([2.0, 6.2, 0.6], 12.0, 54, -16, 52)
CAM_D = orb([2.96, 6.46, 0.6], 11.2, 52, -14, 52)           # D high-post catch: O2, O5, X1, X5 in frame
CAM_E = orb([-1.21, 3.93, 0.6], 11.9, 48, -20, 52)          # E decision: O5, X5, O4, rim, lane (STABLE)
CAM_E2 = orb([-1.25, 3.85, 0.6], 11.6, 48, -20, 52)
CAM_F0 = orb([-2.2, 2.9, 0.6], 10.2, 54, -22, 52)         # F follows the cutter
CAM_F1 = orb([-1.6, 2.6, 0.6], 9.6, 56, -20, 52)
CAM_G0 = orb([-0.9, 2.2, 0.9], 8.6, 60, -26, 54)          # G scoring angle: catch, gather, jump, release, rim
CAM_G1 = orb([-0.5, 2.0, 1.0], 8.0, 62, -26, 54)
CAM_H = orb([-1.2, 3.5, 0.6], 13.0, 16, 0, 60)            # H overhead breakdown
CAM_H2 = orb([-1.2, 3.4, 0.6], 12.6, 16, 0, 60)
CAM_CL0 = orb([-0.8, 1.9, 2.3], 8.8, 62, -30, 54)         # takeaway: moving finish, low cinematic
CAM_CL1 = orb([-0.6, 1.75, 2.7], 8.4, 60, -24, 54)


def line_words(words, mode):
    res, i = {}, 0
    norm = lambda s: "".join(c for c in s.lower() if c.isalnum())
    for k in ORDER[mode]:
        n = len(LINES[k].split())
        seg = words[i:i + n]
        assert [norm(w["text"]) for w in seg] == [norm(x) for x in LINES[k].split()], (k, [w["text"] for w in seg])
        res[k] = seg
        i += n
    assert i == len(words)
    return res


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


def gate(name, remap, fr, to):
    win = TRUTH[name]
    ok = [x / 30 for x in range(int(fr * 30), int(to * 30) + 1) if any(a <= ptime(remap, x / 30) <= b for a, b in win)]
    assert ok, f"claim {name} is never true in [{fr}, {to}]"
    return r3(max(fr, ok[0])), r3(min(to, ok[-1]))


def check_speed(rm, sid, cap=1.25):
    """circulation may run slightly fast (brief part 8), never more than 1.25x; slow motion allowed"""
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if b > a and (pb - pa) / (b - a) > cap:
            raise AssertionError(f"{sid}: remap segment {a}->{b} runs at {(pb - pa) / (b - a):.2f}x")


ttl = lambda lines, gold, fr, to, y=250, size=110, **kw: {"type": "title", "lines": lines, "gold": gold, "reveal": "block", "from": r3(fr), "to": r3(to), "y": y, "size": size, **kw}
chip = lambda text, fr, to, tone="gold", y=300, size=62: {"type": "chip", "text": text, "tone": tone, "align": "center", "size": size, "from": r3(fr), "to": r3(to), "y": y}
pin = lambda p, text, fr, to, tone="gold", size=44: {"type": "pin", "player": p, "text": text, "tone": tone, "from": r3(fr), "to": r3(to), "size": size}
mk = lambda p, fr, to: {"type": "marker", "player": p, "team": "attack" if p[0] == "O" else "defense", "from": r3(fr), "to": r3(to)}
cov = lambda fr, to, **kw: {"type": "coverage", "scheme": "3-2", "stable": True, "labelYaw": 90, "from": r3(fr), "to": r3(to), **kw}
route = lambda p, t0, t1, col, fr, to, draw=1.0, width=0.15: {"type": "route", "player": p, "t0": r3(t0), "t1": r3(t1), "color": col, "draw": draw, "width": width, "consume": False, "from": r3(fr), "to": r3(to)}
tether = lambda a, b, fr, to: {"type": "tether", "a": a, "b": b, "rest": 12.0, "snap": 20.0, "from": r3(fr), "to": r3(to)}
glow = lambda fr, to: {"type": "glow", "hoop": True, "r": 1.0, "color": GOLD, "strength": 0.45, "from": r3(fr), "to": r3(to)}


def build(words, voice, music, env, mode):
    W = line_words(words, mode)
    w0 = lambda k, i=0: W[k][i]["start"]
    order = list(CUTS)
    dur = {k: r3((CUTS[order[i + 1]] if i + 1 < len(order) else TOTAL) - CUTS[k]) for i, k in enumerate(order)}
    rel = lambda t, sid: r3(t - CUTS[sid])
    shots, remaps = [], {}

    def add(sid, name, rm, camera, ov3, screen, cap=1.25):
        check_speed(rm, sid, cap)
        remaps[sid] = rm
        shots.append({"id": sid, "name": name, "at": r3(CUTS[sid]), "play": "P", "remap": [[r3(a), r3(b)] for a, b in rm],
                      "camera": camera, "ov3": ov3, "screen": screen})

    c1, c2, rel2, rel3, c3 = MK["c1"], MK["c2"], MK["rel2"], MK["rel3"], MK["c3"]
    help_on, cut_on, lane_on = EV["DEFENDER_HELP_COMMIT"], EV["BASELINE_CUT_START"], EV["PASSING_LANE_OPEN"]
    make = EV["BALL_THROUGH_RIM"]
    t_space = SR.t_space

    # HOOK ---------------------------------------------------------------------------------------------------------------
    sid, d = "hook", dur["hook"]
    if mode == "A":
        rm = [[0, o(2.40)], [0.85, o(2.70)], [1.55, o(2.70)], [d, o(2.86)]]
        add(sid, "HOOK A (defender-first): O5 catches, freeze on X5 just BEFORE he commits, red ring, push-in; X5 starts his step", rm,
            [key(0, CAM_HA0), key(d, CAM_HA1, "inOut")],
            [{"type": "lockRing", "player": "X5", "color": RED, "size": 0.9, "from": 0.85, "to": d + 0.2}, mk("O5", 0.0, d + 0.2)],
            [{**ttl(["WATCH THIS", "DEFENDER."], [1], 0.0, d, 250, 108, sub="HOW TO BEAT A 3-2 ZONE"), "hold": 2, "noOut": False}])
    else:
        rm = [[0, o(2.95)], [d, o(3.66)]]
        add(sid, "HOOK B (scoring tease): the cutter accelerates behind X5, the bounce pass leaves, cut away before the catch", rm,
            [key(0, CAM_HB0), key(d, CAM_HB1, "inOut")],
            [route("O4", cut_on, c3, GOLD, 0.2, d + 0.2, 1.4, 0.16), mk("O4", 0.0, d + 0.2)],
            [{**ttl(["HOW TO BEAT", "A 3-2 ZONE"], [1], 0.0, d, 250, 108), "hold": 2, "noOut": False}])

    # FORM: one clean overhead, top three then bottom two ---------------------------------------------------------------
    sid, d = "form", dur["form"]
    rm = [[0, o(-0.35)], [d, o(0.0)]]
    t3, t2 = 0.15, 0.7
    h0, _ = gate("shape_32", rm, 0.0, d)
    add(sid, "B FORMATION: 3-2 reveal (top three tethered, then bottom two)", rm,
        [key(0, CAM_B), key(d, CAM_B2, "inOut")],
        [cov(h0, d + 0.2, mode="active", labels="none", active=["X1", "X2", "X3"], dim=0.35,
             activeKeys=[[t3, ["X1", "X2", "X3"]], [t2, ["X1", "X2", "X3", "X4", "X5"]]]),
         tether("X2", "X1", t3, d + 0.2), tether("X1", "X3", t3 + 0.06, d + 0.2), tether("X4", "X5", t2, d + 0.2)],
        [{**ttl(["3-2 ZONE"], [0], 0.05, d, 250, 120), "noOut": False}])

    # CIRC: ball movement, slightly accelerated -------------------------------------------------------------------------------
    sid, d = "circ", dur["circ"]
    rm = [[0, o(0.0)], [d, c1]]
    add(sid, "C BALL MOVEMENT: O1 -> O2, the zone shifts, X1 tracks O1's cut", rm,
        [key(0, CAM_B2), key(0.45, CAM_C, "inOut"), key(d, CAM_C2, "inOut")],
        [{"type": "ballPath", "src": "O1", "dst": "O2", "color": WHITE, "draw": 0.3, "from": r3(inv(rm, MK["rel1"]) - 0.15), "to": r3(inv(rm, c1) + 0.3)}],
        [])

    # FLASH: O5 flashes, HIGH POST, catch ---------------------------------------------------------------------------------
    sid, d = "flash", dur["flash"]
    rm = [[0, c1], [d, c2]]
    tf0, _ = gate("o5_flash", rm, 0.0, d)
    add(sid, "D HIGH POST: O5 flashes from the block (gold path), O2 hits him, the catch beats X1", rm,
        [key(0, CAM_C2), key(0.6, CAM_D, "inOut"), key(d, CAM_D)],
        [mk("O5", 0.0, d + 0.3), route("O5", c1 - 0.2, c2, GOLD, tf0, d + 0.3, 0.8, 0.16)],
        [pin("O5", "HIGH POST", rel(w0("setup", 9), sid) - 0.05, d + 0.2, "gold", 48)])

    # DECISION: one stable camera; catch -> pivot + jab -> X5 commits -> E2A SPACE REVEAL ----------------------------------------
    sid, d = "dec", dur["dec"]
    a_help = rel(w0("help", 6), sid)          # "help"
    a_space = rel(w0("space", 2), sid)                        # "space"
    rm = [[0, c2], [a_help, help_on], [a_space, t_space], [d, o(3.05)]]
    to_shot = lambda t: inv(rm, t) if t <= rm[-1][1] else d + 0.3
    hc0, _ = gate("help_commit", rm, 0.0, d)
    t_cutter = inv(rm, t_space) + 0.55
    reveal = SR.items(to_shot, cutter_from=ptime(rm, t_cutter))
    add(sid, "E DECISION (stable): O5 pivots to the rim + jab, X5 commits (HE HELPS), SPACE REVEAL ring -> ghost -> gold space -> cutter path -> lane", rm,
        [key(0, CAM_D), key(0.7, CAM_E, "inOut"), key(d, CAM_E2, "inOut")],
        [mk("O5", 0.0, a_help + 0.4)] + reveal,
        [pin("X5", "HE HELPS", max(hc0, a_help - 0.05), a_space - 0.1, "red", 46),
         chip("SPACE OPENS", a_space - 0.05, t_cutter - 0.05, "gold"),
         chip("CUT BEHIND", t_cutter - 0.05, d + 0.1, "gold")], cap=1.25)

    # ATTACK: camera F follows the cutter, the pass ------------------------------------------------------------------------
    sid, d = "att", dur["att"]
    rm = [[0, o(3.05)], [0.6, o(3.20)], [d, c3]]
    to_shot = lambda t: inv(rm, t) if rm[0][1] <= t <= rm[-1][1] else (d + 0.3 if t > rm[-1][1] else 0.0)
    reveal = [x for x in SR.items(to_shot, show_ring=True, show_ghost=False) if x["type"] in ("route", "passLane", "openSpace", "lockRing")]
    for x in reveal:
        x["from"] = max(0.0, x["from"])
    add(sid, "F ATTACK: the cutter accelerates (camera follows), bounce pass along the measured lane", rm,
        [key(0, CAM_E2), key(0.5, CAM_F0, "inOut"), key(d, CAM_F1, "inOut")],
        [mk("O4", 0.0, d + 0.2)] + reveal, [])

    # SCORE: catch, gather, jump, release, rim; graphics off ----------------------------------------------------------------
    sid, d = "score", dur["score"]
    rm = [[0, c3], [inv([[0, c3], [1.1, make]], make), make], [d, o(5.40)]]
    t_make = inv(rm, make)
    add(sid, "G SCORING: catch on the move, gather, legal layup, ball through the rim, landing; clean frame", rm,
        [key(0, CAM_F1), key(0.45, CAM_G0, "inOut"), key(d, CAM_G1, "inOut")],
        [glow(t_make, d + 0.2)], [])

    # INSTANT BREAKDOWN ---------------------------------------------------------------------------------------------------
    sid, d = "bd", dur["bd"]
    rm = [[0, o(3.6)], [0.3, o(2.70)], [d, o(3.32)]]
    to_shot = lambda t: inv(rm[1:], t) if rm[1][1] <= t <= rm[-1][1] else (d + 0.3 if t > rm[-1][1] else 0.3)
    b1, b2 = 0.35, 1.2
    b3 = 1.95
    add(sid, "H INSTANT BREAKDOWN: rewind to the commit, overhead: HE HELPS / SPACE OPENS / CUT BEHIND", rm,
        [key(0, CAM_G1), key(0.3, CAM_H, "inOut"), key(d, CAM_H2, "inOut")],
        [{"type": "lockRing", "player": "X5", "color": RED, "size": 0.9, "from": b1, "to": d + 0.2},
         {"type": "ghost", "at": SR.report["ghost_at"], "player": "X5", "link": True, "color": RED, "from": b1 + 0.2, "to": b2 + 0.6},
         {"type": "openSpace", "at": SR.space, "r": SR.r, "color": GOLD, "from": b2, "to": d + 0.2},
         route("O4", cut_on, c3, GOLD, b3, d + 0.2, 0.6, 0.16)],
        [{"type": "rewind", "from": 0.0, "to": 0.3},
         chip("HE HELPS", b1, b2, "red", 175), chip("SPACE OPENS", b2, b3, "gold", 175), chip("CUT BEHIND", b3, d, "gold", 175)], cap=4.0)

    # TAKEAWAY: moving finish + PUNISH THE ROTATION. + logo (about 1.4 s) ---------------------------------------------------
    sid, d = "close", dur["close"]
    rm = [[0, o(4.05)], [d, o(5.60)]]
    ta = rel(w0("close"), sid)
    tl = r3(d - 1.4)
    add(sid, "TAKEAWAY: the finish in motion (low cinematic push), PUNISH THE ROTATION., E2A logo", rm,
        [key(0, CAM_CL0), key(d, CAM_CL1, "inOut")],
        [],
        [{**ttl(["PUNISH", "THE ROTATION."], [1], ta - 0.05, tl, 250, 112), "noOut": False},
         {**ttl(["E2A", "BASKETBALL IQ"], [1], tl, d, 250, 104, sub="FOLLOW FOR MORE EUROPEAN BASKETBALL."), "noOut": True},
         {"type": "logo", "from": r3(tl + 0.1), "to": r3(d)}])

    kw = ["defender.", "three-two", "high", "post.", "help", "steps", "space", "cut.", "pass.", "finish.", "punish", "rotation.", "beat"]
    ep = {"id": f"e2a-beat-32-zone-v6-{'master' if mode == 'A' else 'hookB'}", "title": "HOW TO BEAT A 3-2 ZONE", "fps": 30,
          "voice": voice, "tail": r3(TOTAL - words[-1]["end"]), "autoSfx": False, "pinV2": True, "env": env, "athleteRenderer": "v33",
          "words": words, "subtitleGroups": [len(LINES[k].split()) for k in ORDER[mode]], "subtitleBlock": True, "subtitleCommas": True,
          "subtitleY": 1430, "keywords": kw, "gradeBottom": 0.3, "shots": shots, "plays": PLAYS}
    if music:
        ep["music"] = {"src": music, "volume": 1}
    return {"episode": ep}, {"duration": TOTAL, "cuts": CUTS, "dur": dur, "space_reveal": SR.report}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", default="A", choices=["A", "B"])
    ap.add_argument("--voice")
    ap.add_argument("--music")
    ap.add_argument("--fit")
    ap.add_argument("--env", default="cinema")
    a = ap.parse_args()
    words = json.load(open(os.path.join(ZD, f"zone32v6-{a.mode}.words.json")))
    props, meta = build(words, a.voice or f"zone32v6/mix-{a.mode}.wav", a.music, a.env, a.mode)
    json.dump(props, open(a.out, "w"))
    if a.fit:
        ep = dict(props["episode"]); ep["plays"] = {k: v["id"] for k, v in PLAYS.items()}
        json.dump(ep, open(a.fit, "w")); json.dump(words, open(a.fit.replace(".json", ".words.json"), "w"))
    print(json.dumps(meta))
