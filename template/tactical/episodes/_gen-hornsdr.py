#!/usr/bin/env python3
"""E2A SPORTS - BASKETBALL IQ - HORNS: THE DEFENSIVE READS (owner brief 2026-12-01 21:41Z).

ONE validated possession with TWO branches that share the same start (tactical/specs/_gen-hornsdr.py ->
tactical/plays/hornsdr-roll.json + hornsdr-corner.json, validator tools/hornsdr_validate.py PASS) told in 15 shots
anchored to the words of ONE Nathaniel take:
  01 HOOK     frame 0 mid-action (O1 coming off the screen). Real time, then slow motion while the low man (X2) has to
              decide; two NEUTRAL passing windows (roll + corner, both white: the answer is not revealed); rewind.
  02 SETUP    the set: HORNS, two bigs at the elbows, shooters in both corners (horns_set only).
  03 LOW MAN  the formation fades; DECISION LENS locks on X2 (WATCH THE LOW MAN).
  04 ACTION   O1 takes the screen, X1 trails, O5 rolls (each label gated by its truth window).
  05 DECISION psychedelic slow motion to the last frame BEFORE the branches diverge; freeze; lens + BRANCH FORK.
  06 READ 01  BRANCH REPLAY from the decision frame: X2 stays home -> the roller's window.
  07 PAYOFF A pocket pass on "Pocket", finish on "Finish".
  08 READ 02  BRANCH REPLAY from the SAME decision frame: X2 steps in to tag -> the corner he leaves.
  09 SKIP     skip on "Skip", X2 tagging (x2_tag), the corner open (corner_open).
  10 PAYOFF B catch on "Catch", shot on "Shoot".
  11 SNAPSHOT E2A TACTICAL SNAPSHOT: same formation, different decision (gold-on-navy, 2.5 s).
  12 EYES     behind the ball handler: the screen creates pressure, your eyes create the advantage (both windows).
  13 ATTACK   quick replay of the offensive decision (the skip).
  14 STOP?    reverse to the DEFENDER'S view (behind X2), freeze before his read: CAN YOU STOP HORNS? (red)
  15 NEXT     FOLLOW E2A / THE DEFENSIVE ANSWER IS NEXT; the last frames rewind to frame 0 of the hook (loop).
Every claim is gated by the validator's truth windows (owner s -> engine s = +OFF). No CTA burn-in: the owner locked
the closing to FOLLOW E2A.
  python3 tactical/episodes/_gen-hornsdr.py --out props.json [--music hornsdr/music-A.wav] [--cover]"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
BD = os.path.join(D, "hornsdr")
R = json.load(open(os.path.join(T, "tactical", "plays", "hornsdr-roll.json")))
C = json.load(open(os.path.join(T, "tactical", "plays", "hornsdr-corner.json")))
VAL = json.load(open(os.path.join(BD, "validation", "hornsdr-validation.json")))
assert VAL["verdict"] == "PASS", VAL["verdict"]
CAN = json.load(open(os.path.join(T, "tactical", "hornsdr", "e2a_hornsdr.json")))
OFF = CAN["coordinates"]["engine_offset_s"]
M = CAN["timeline_owner_s"]
BR = CAN["branches_owner_s"]
DIV = VAL["divergence_owner_s"]
FR = {b: json.load(open(os.path.join(BD, f"hornsdr-{b}.frames.json"))) for b in ("roll", "corner")}
GOLD, WHITE, RED = "#C9A24D", "#FFFFFF", "#E5483A"
o = lambda t: round(t + OFF, 3)
E = lambda p: [round(-p[0], 3), round(p[1], 3)]
r3 = lambda x: round(x, 3)
TRUTH = {b: {k: [[a + OFF, c + OFF] for a, c in v] for k, v in VAL["branches"][b]["truth_windows_owner_s"].items()} for b in ("roll", "corner")}
PEND = R["duration"]
assert abs(PEND - C["duration"]) < 1e-6
E_DEC = o(M["decision"])                 # the branch-replay start (identical in both plays)
E_FREEZE = o(DIV - 0.03)                 # last frame before the branches diverge
assert E_FREEZE > E_DEC
ROLL_SPOT = E((0.55, 3.25))              # where O5 catches the pocket pass (owner)
CORNER = E(CAN["spots"]["corner"])


def pos(branch, et, pid):
    f = FR[branch]
    i = max(0, min(len(f["frames"]) - 1, round(et * f["fps"])))
    p = f["frames"][i]["P"][pid]
    return [round(p[0], 3), round(p[1], 3)]


LINES = [("hook1", "You think this is JUST a screen?"),
         ("hook2", "That's why you're getting COOKED."),
         ("intro1", "Welcome to HORNS. Two bigs at the elbows. Shooters in both corners."),
         ("intro2", "But forget the formation. Watch the weak-side defender."),
         ("action", "The guard takes the screen. His defender trails. The screener rolls."),
         ("decision", "Now the defense has a decision to make..."),
         ("readA1", "If the low man stays home, the roller has a window."),
         ("readA2", "Pocket pass. Finish."),
         ("readB1", "But if he steps in to tag the roll... look what he leaves behind."),
         ("readB2", "That's your read. Skip it to the corner before he recovers."),
         ("readB3", "Catch. Shoot."),
         ("lesson1", "Same formation. Different decision."),
         ("lesson2", "The screen creates pressure. Your eyes create the advantage."),
         ("close1", "Now you know how to attack it."),
         ("close2", "But do you know how to STOP it?"),
         ("close3", "Follow E2A. The defensive answer is next.")]


def sub_groups(lines):
    out = []
    for _, t in lines:
        n = 0
        for w in t.split():
            n += 1
            if w[-1] in ".?!" or w.endswith("...") or (w[-1] == "," and n >= 5):
                out.append(n)
                n = 0
        if n:
            out.append(n)
    return out


orb = lambda tg, dist, pitch, yaw=0, fov=52: {"type": "orbit", "target": [tg[0], tg[1], 0.6], "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
key = lambda at, rig, ease=None: {"at": round(at, 3), "rig": rig, **({"ease": ease} if ease else {})}
# cameras (engine coords): scripts/fit-search.mts over each shot's ENGINE window, safe frame y 430-1380
CAM_HOOK0 = orb([0.30, 7.60], 13.6, 54, 12, 52)       # frame 0: tight on the screen (O1, O5, X1, X5), mid-action
CAM_HOOK = orb([0.12, 7.30], 16.0, 54, 15, 52)        # fit: O1 O2 O4 O5 X1 X2 X4 X5 over engine 3.2-5.0
CAM_HOOK2 = orb([0.40, 7.00], 16.8, 54, 26, 52)       # slow drift toward the low man during the slow motion
CAM_SET3Q = orb([0.10, 5.90], 21.5, 54, 26, 52)       # three-quarter on the set
CAM_SETOV = orb([0.00, 5.40], 24.5, 46, 0, 52)        # overview: all ten, both corners
CAM_LOW = orb([-0.20, 4.69], 14.5, 54, 30, 52)        # fit: X2 O2 O5 O4 X4 X5 (engine 2-3)
CAM_LOW2 = orb([0.40, 4.40], 13.6, 54, 36, 52)
CAM_ACT = orb([0.39, 7.48], 15.0, 54, 15, 52)         # fit: O1 O4 O5 X1 X4 X5 X2 (engine 2.6-5.0)
CAM_ACT2 = orb([0.35, 7.00], 15.8, 54, 22, 52)
CAM_DEC = orb([0.67, 6.82], 16.0, 54, 20, 52)        # fit at the freeze; the camera orbits during it
CAM_DEC2 = orb([-0.83, 5.82], 16.6, 54, 30, 52)
CAM_RA = orb([-0.01, 6.09], 16.4, 54, 20, 52)          # fit: O1 O5 X5 X2 O2 X1 (roll, engine 4.2-7.4)
CAM_RA2 = orb([-0.20, 6.00], 16.6, 54, 24, 52)
CAM_RB = orb([-0.46, 6.34], 16.2, 54, 20, 52)         # fit: O1 O5 X5 X2 O2 X4 (corner, engine 4.75-7.2)
CAM_RB2 = orb([-0.96, 5.84], 16.8, 54, 30, 52)         # the skip: O1 to the corner
CAM_SHOT = orb([2.65, 1.37], 15.4, 54, -60, 52)         # fit: O2, X2 (catch and shot)
CAM_TOP = orb([0.00, 5.40], 23.0, 18, 0, 52)          # near-overhead under the snapshot
CAM_EYES = {"type": "pov", "behind": "O1", "look": [3.4, 2.4, 0.5], "back": 3.4, "height": 3.6, "side": 0.4, "fov": 66}        # behind the ball handler (fit O1 O5 X5 X2 O2)
CAM_EYES2 = {"type": "pov", "behind": "O1", "look": [3.0, 2.6, 0.5], "back": 3.0, "height": 3.4, "side": 0.4, "fov": 64}
CAM_X2 = orb([4.67, 1.82], 9.4, 70, -150, 52)        # REVERSE: behind X2 looking up the floor (fit)
CAM_X2b = orb([4.50, 2.10], 8.9, 70, -143, 52)


def ptime(remap, et):
    for (a, pa), (b, pb) in zip(remap, remap[1:]):
        if a <= et <= b:
            return pa + (pb - pa) * (et - a) / max(1e-9, b - a)
    return remap[-1][1] if et > remap[-1][0] else remap[0][1]


def inv(remap, pt, after=0.0):
    for (a, pa), (b, pb) in zip(remap, remap[1:]):
        if pb > pa and pa <= pt <= pb and b >= after:
            return a + (b - a) * (pt - pa) / (pb - pa)
    raise ValueError(pt)


def gate(branch, names, remap, fr, to):
    """the part of [fr, to] (shot s) where the validator says the claim is TRUE (union of names); fails if never"""
    names = [names] if isinstance(names, str) else names
    win = [w for n in names for w in TRUTH[branch][n]]
    ok = [x / 30 for x in range(int(fr * 30), int(to * 30) + 1) if any(a <= ptime(remap, x / 30) <= b for a, b in win)]
    assert ok, f"claim {names} ({branch}) is never true in [{fr}, {to}]"
    return r3(max(fr, ok[0])), r3(min(to, ok[-1]))


def check_speed(rm, sid, cap=1.2):
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if b > a and pb > pa and (pb - pa) / (b - a) > cap:
            raise AssertionError(f"{sid}: remap segment {a}->{b} runs at {(pb - pa) / (b - a):.2f}x")


ttl = lambda lines, gold, fr, to, y=250, size=100, **kw: {"type": "title", "lines": lines, "gold": gold, "reveal": "mask", "from": r3(fr), "to": r3(to), "y": y, "size": size, **kw}
chip = lambda text, fr, to, tone="gold", y=330, size=62: {"type": "chip", "text": text, "tone": tone, "align": "center", "size": size, "from": r3(fr), "to": r3(to), "y": y}
pin = lambda p, text, fr, to, tone="red", size=40: {"type": "pin", "player": p, "text": text, "tone": tone, "from": r3(fr), "to": r3(to), "size": size}
mk = lambda p, fr, to: {"type": "marker", "player": p, "team": "attack" if p[0] == "O" else "defense", "from": r3(fr), "to": r3(to)}
lane = lambda src, dst, col, fr, to, w=1.6, **kw: {"type": "passLane", "src": src, "dst": dst, "color": col, "w": w, "from": r3(fr), "to": r3(to), **kw}
# upgraded paths: offence = gold, revealed progressively with the player (trail), fades out after; defence = short red
route = lambda p, t0, t1, fr, to, col=GOLD, w=0.13, **kw: {"type": "route", "player": p, "t0": r3(t0), "t1": r3(t1), "color": col, "width": w, "trail": True, "consume": False, "from": r3(fr), "to": r3(to), "fout": 0.45, **kw}
darrow = lambda p, t0, t1, fr, to: route(p, t0, t1, fr, to, RED, 0.11)
stamp = lambda text, fr, to, y=262, badge=None: {"type": "stamp", "text": text, "tone": "gold", "y": y, "instant": True, "from": r3(fr), "to": r3(to), **({"badge": badge} if badge else {})}
space = lambda at, fr, to, r=1.1, col=GOLD: {"type": "openSpace", "at": at, "r": r, "color": col, "from": r3(fr), "to": r3(to)}
glow = lambda fr, to: {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(fr), "to": r3(to)}
rewind = lambda fr=0.0, to=0.3: {"type": "rewind", "from": r3(fr), "to": r3(to)}
lens = lambda fr, to, keys: {"type": "decisionLens", "player": "X2", "threats": ["O5", "O2"], "keys": [[r3(a), e, c] for a, e, c in keys], "from": r3(fr), "to": r3(to)}
reads = lambda n, fr, to: {"type": "reads", "labels": ["ROLL", "CORNER"], "keys": [[0, n]], "y": 232, "size": 38, "from": r3(fr), "to": r3(to)}
tint = lambda fr, to, s=0.45: {"type": "tint", "color": "rgba(122,76,214,0.95)", "strength": s, "from": r3(fr), "to": r3(to)}


def fork(fr, to, active=None):
    at = pos("roll", E_FREEZE, "X2")
    o2, rl = pos("roll", E_FREEZE, "O2"), ROLL_SPOT
    toward = lambda p, k: [r3(at[0] + (p[0] - at[0]) * k), r3(at[1] + (p[1] - at[1]) * k)]
    return {"type": "branchFork", "at": at, "options": [{"id": "stay", "to": toward(o2, 0.55), "label": "STAYS HOME"},
                                                        {"id": "tag", "to": toward(rl, 0.55), "label": "TAGS THE ROLL"}],
            "active": active, "labelYaw": 22, "from": r3(fr), "to": r3(to)}


def after_rewind(items, t=0.3):
    return [{**x, "from": max(t, x["from"])} for x in items if x["to"] > t]


def line_words(words, lines):
    res, i = {}, 0
    norm = lambda s: "".join(c for c in s.lower() if c.isalnum())
    for k, text in lines:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w["text"]) for w in seg] == [norm(x) for x in text.split()], (k, [w["text"] for w in seg])
        res[k] = seg
        i += n
    assert i == len(words), (i, len(words))
    return res


SNAP = {  # E2A TACTICAL SNAPSHOT (owner half-court metres; validated spots from e2a_hornsdr.json)
    "type": "snapshot", "y": 600, "width": 780, "title": "HORNS · TWO READS",
    "dots": [{"at": 0.05, "p": CAN["start"][p], "team": "O", "label": p[1]} for p in ("O1", "O2", "O3", "O4", "O5")]
            + [{"at": 0.2, "p": CAN["start"]["X2"], "team": "X", "label": "X2"}],
    "paths": [{"at": 0.3, "dur": 0.3, "pts": [[0.15, 8.15], [0.85, 8.55]], "kind": "screen"},
              {"at": 0.35, "dur": 0.5, "pts": [CAN["start"]["O1"], [1.8, 9.75], [3.0, 9.0], CAN["spots"]["o1_stop"]], "kind": "cut"},
              {"at": 0.55, "dur": 0.5, "pts": [CAN["start"]["O5"], CAN["spots"]["screen"], [0.9, 5.6], [0.55, 3.25]], "kind": "cut", "label": "ROLL"},
              {"at": 1.05, "dur": 0.35, "pts": [CAN["start"]["X2"], [-5.4, 1.75]], "kind": "def", "label": "STAY"},
              {"at": 1.05, "dur": 0.35, "pts": [CAN["start"]["X2"], [-1.6, 3.3]], "kind": "def", "label": "TAG"},
              {"at": 1.55, "dur": 0.4, "pts": [CAN["spots"]["o1_stop"], [0.55, 3.25]], "kind": "pass", "color": GOLD},
              {"at": 1.75, "dur": 0.45, "pts": [CAN["spots"]["o1_stop"], [-6.6, 1.3]], "kind": "pass", "color": GOLD, "label": "SKIP"}],
    "zones": []}


def build(words, voice, music, env):
    W = line_words(words, LINES)
    s0 = lambda k: W[k][0]["start"]
    fr30 = lambda x: round(round(x * 30) / 30, 4)
    import wave
    with wave.open(os.path.join(T, "public", voice)) as wf:
        t_end = fr30(wf.getnframes() / wf.getframerate())
    order = [k for k, _ in LINES]
    cuts = {"hook1": 0.0, **{k: fr30(s0(k) - 0.12) for k in order[1:]}}
    # shots: hook1+hook2 = one shot, every other line = one shot
    sids = ["hook"] + order[2:]
    at = {"hook": 0.0, **{k: cuts[k] for k in order[2:]}}
    dur = {k: r3((at[sids[i + 1]] if i + 1 < len(sids) else t_end) - at[k]) for i, k in enumerate(sids)}
    L = lambda line, i, sid=None: W[line][i]["start"] - at[sid or line]
    shots, rep = [], {"gates": {}}

    def add(sid, name, rm, cam, ov3, screen, play="R"):
        check_speed(rm, sid)
        dd = dur[sid]
        cl = lambda xs: [{**x, "to": min(x["to"], dd)} for x in xs if min(x["to"], dd) > x["from"]]
        rm = [[r3(a), r3(b)] for a, b in rm]
        assert all(0 <= b <= PEND for _, b in rm), (sid, rm)
        shots.append({"id": sid, "name": name, "at": at[sid], "play": play, "remap": rm, "camera": cam, "ov3": cl(ov3), "screen": cl(screen)})
        return rm

    def g(branch, names, rm, fr, to, label):
        x = gate(branch, names, rm, fr, to)
        rep["gates"][label] = x
        return x

    # 01 HOOK -------------------------------------------------------------------------------------------------------
    d = dur["hook"]
    e0 = o(1.2)                                   # frame 0: O1 coming off the screen
    t_slow = 1.4
    t_cook = L("hook2", 0, "hook")
    t_rw = d - 0.5
    rm = add("hook", "01 HOOK: mid-action, slow motion on the low man's decision, two neutral windows, rewind",
             [[0, e0], [t_slow, o(2.6)], [t_rw, o(3.0)], [d, 0.6]],
             [key(0, CAM_HOOK0), key(t_slow, CAM_HOOK, "inOut"), key(t_rw, CAM_HOOK2, "inOut"), key(d, CAM_SET3Q, "inOut")],
             [mk("X2", t_slow - 0.2, t_rw), lane("O1", "O5", WHITE, t_slow + 0.25, t_rw, 1.3), lane("O1", "O2", WHITE, t_slow + 0.55, t_rw, 1.3)],
             [{**ttl(["YOU THINK THIS IS", "JUST A SCREEN?"], [], 0.0, t_cook - 0.05, 250, 104), "reveal": "block", "hold": 2, "noOut": True},
              {**ttl(["THAT'S WHY YOU'RE", "GETTING COOKED."], [1], t_cook - 0.05, t_rw, 250, 104), "reveal": "block", "hold": 1},
              tint(t_slow, t_rw, 0.30), rewind(t_rw, d)])
    assert ptime(rm, t_rw) < o(DIV), "the hook never shows which read is right"
    g("roll", "x2_home", rm, t_slow, t_rw, "hook_x2_home")

    # 02 SETUP: the set ---------------------------------------------------------------------------------------------
    d = dur["intro1"]
    t_h, t_two, t_sh = L("intro1", 2), L("intro1", 3), L("intro1", 8)
    rm = add("intro1", "02 SETUP: HORNS: two bigs at the elbows, shooters in both corners",
             [[0, 0.6], [d, o(0.0)]],
             [key(0, CAM_SET3Q), key(1.4, CAM_SETOV, "inOut"), key(d, CAM_SETOV)],
             [mk("O4", t_two, d + 0.2), mk("O5", t_two, d + 0.2), mk("O2", t_sh, d + 0.2), mk("O3", t_sh, d + 0.2)],
             [{**ttl(["HORNS"], [0], t_h - 0.05, t_two - 0.05, 260, 150), "reveal": "block"},
              {"type": "legend", "from": r3(t_two), "to": r3(d), "y": 160},
              chip("2 BIGS · ELBOWS", t_two, t_sh - 0.05), chip("SHOOTERS · BOTH CORNERS", t_sh, d)])
    g("roll", "horns_set", rm, 0.0, d, "setup_horns_set")

    # 03 LOW MAN -----------------------------------------------------------------------------------------------------
    d = dur["intro2"]
    t_w = L("intro2", 4)
    rm = add("intro2", "03 LOW MAN: forget the formation, the DECISION LENS locks on the weak-side low defender",
             [[0, o(0.0)], [d, o(1.0)]],
             [key(0, CAM_SETOV), key(t_w - 0.3, CAM_LOW, "inOut"), key(d, CAM_LOW2, "inOut")],
             [lens(t_w - 0.05, d + 0.2, [(0, None, None)])],
             [chip("FORGET THE FORMATION", 0.15, t_w - 0.1, "gold"), chip("WATCH THE LOW MAN", t_w - 0.05, d), pin("X2", "LOW MAN", t_w + 0.3, d, "white")])

    # 04 ACTION -------------------------------------------------------------------------------------------------------
    d = dur["action"]
    t_tk, t_tr, t_scr, t_rl = L("action", 2), L("action", 7), L("action", 8), L("action", 10)
    rm = add("action", "04 ACTION: O1 takes the screen, X1 trails, O5 rolls",
             [[0, o(1.0)], [0.66, o(M["screen"])], [2.41, o(2.9)], [d, o(2.97)]],
             [key(0, CAM_LOW2), key(0.7, CAM_ACT, "inOut"), key(d, CAM_ACT2, "inOut")],
             [{"type": "screenTag", "player": "O5", "vs": "X1", "n": 1, "label": "SCREEN", "plantAt": o(M["screen"]), "yaw": 0,
               "labelOffset": [1.2, 0.6], "size": 0.62, "from": r3(t_tk - 0.1), "to": 2.5},
              route("O1", o(M["use"]), o(M["o1stop"]), 0.5, 2.45),
              darrow("X1", o(1.95), o(3.3), 2.41, t_scr),
              route("O5", o(M["roll"]), o(BR["roll"]["catch"]), t_scr - 0.05, d + 0.2)],
             [pin("X1", "TRAILS", 0, 0, "red"), pin("O5", "ROLLS", 0, 0, "gold")])
    tr0, _ = g("roll", "x1_trails", rm, t_tr - 0.1, d, "action_x1_trails")
    rl0, _ = g("roll", "o5_rolling", rm, t_rl - 0.1, d, "action_o5_rolling")
    shots[-1]["screen"] = [pin("X1", "TRAILS", tr0, t_scr + 0.6, "red"), pin("O5", "ROLLS", rl0, d, "gold")]
    rep["action_trails_late_by"] = r3(tr0 - t_tr)

    # 05 DECISION: slow motion to the last frame before the branches diverge, freeze, lens + fork ---------------------
    d = dur["decision"]
    t_dc = L("decision", 5)
    rm = add("decision", "05 DECISION: slow motion to the last common frame, freeze; lens + branch fork (both neutral)",
             [[0, o(2.97)], [0.55, E_FREEZE], [d, E_FREEZE + 0.001]],
             [key(0, CAM_ACT2), key(0.6, CAM_DEC, "inOut"), key(d, CAM_DEC2, "inOut")],
             [lens(0.0, d + 0.2, [(0, None, None)]), fork(t_dc - 0.1, d + 0.2)],
             [{"type": "freeze", "from": 0.55, "to": r3(d)}, tint(0.0, d, 0.42), chip("HIS DECISION", t_dc - 0.1, d, "gold", 330)])

    # 06 READ 01: branch replay from the decision frame; X2 stays home -> roll window ---------------------------------
    d = dur["readA1"]
    t_st, t_rlr, t_win = L("readA1", 4), L("readA1", 7), L("readA1", 10)
    rm = add("readA1", "06 READ 01 (BRANCH REPLAY from the decision): the low man stays home -> the roller's window",
             [[0, E_FREEZE], [0.3, E_DEC], [d, o(3.76)]],
             [key(0, CAM_DEC2), key(0.35, CAM_RA, "inOut"), key(d, CAM_RA2, "inOut")],
             [fork(0.3, 1.4, "stay"), lens(0.3, d + 0.2, [(0, None, None)]), space(ROLL_SPOT, 0, 0)],
             [rewind(), reads(0, 0.3, d), stamp("ROLL", 0.3, 1.5, 318, "READ 01")])
    s0_, _ = g("roll", ["x2_home", "x2_stays"], rm, t_st - 0.05, d, "readA_stays")
    w0, _ = g("roll", "roll_window", rm, t_win - 0.2, d, "readA_roll_window")
    st_commit, _ = g("roll", "x2_stays", rm, 0.3, d + 0.01, "readA_x2_stays_commit")
    sh = shots[-1]
    sh["ov3"] = [fork(0.3, 1.4, "stay"), lens(0.3, d + 0.2, [(0, None, None), (t_rlr, "O5", None), (st_commit, "O5", "O2")]),
                 space(ROLL_SPOT, w0, d + 0.2)]
    sh["screen"] += [pin("X2", "STAYS HOME", s0_, d, "red")]
    rep["readA_window_from"] = w0

    # 07 PAYOFF A: pocket pass, finish --------------------------------------------------------------------------------
    d = dur["readA2"]
    t_pk, t_fn = L("readA2", 0), L("readA2", 2)
    rel, cat, lay = o(BR["roll"]["rel"]), o(BR["roll"]["catch"]), o(BR["roll"]["lay"])
    rm = [[0, o(3.76)], [t_pk + 0.05, rel], [t_pk + 0.45, cat], [t_fn + 0.2, lay], [d, min(PEND, o(BR["roll"]["make"] + 0.55))]]
    rm = add("readA2", "07 PAYOFF A: pocket pass on 'Pocket', catch, finish on 'Finish'",
             rm, [key(0, CAM_RA2), key(d, orb([-0.01, 5.9], 16.0, 54, 16, 52), "inOut")],
             [lane("O1", "O5", GOLD, 0.0, t_pk + 0.6, 1.7, dstAt=cat), space(ROLL_SPOT, 0.0, t_pk + 0.5),
              glow(inv(rm, o(BR["roll"]["make"])), d + 0.2)],
             [reads(0, 0, d), chip("POCKET PASS", t_pk, t_fn - 0.05), chip("FINISH", t_fn, d)])

    # 08 READ 02: branch replay from the SAME decision frame; X2 steps in to tag -> the corner ------------------------
    d = dur["readB1"]
    t_stp, t_lk, t_lv = L("readB1", 3), L("readB1", 9), L("readB1", 12)
    rm = add("readB1", "08 READ 02 (BRANCH REPLAY, same decision frame): the low man steps in to tag -> look what he leaves",
             [[0, min(PEND, o(BR["roll"]["make"] + 0.55))], [0.3, E_DEC], [1.2, o(3.17)], [d, o(3.62)]],
             [key(0, CAM_RA2), key(0.35, CAM_RB, "inOut"), key(d, CAM_RB, "inOut")],
             [], [rewind(), reads(1, 0.3, d), stamp("CORNER", 0.3, 1.4, 318, "READ 02")], play="C")
    lf0, _ = g("corner", "x2_left_corner", rm, 0.3, d, "readB_x2_left_corner")
    co0, _ = g("corner", "corner_open", rm, max(lf0, t_lk - 0.1), d, "readB_corner_open")
    assert co0 >= lf0, "X2 must visibly leave before the corner is highlighted"
    sh = shots[-1]
    sh["ov3"] = [fork(0.3, 1.3, "tag"), lens(0.3, d + 0.2, [(0, None, None), (lf0, None, "O5"), (max(t_lk, co0) - 0.05, "O2", "O5")]),
                 space(CORNER, co0, d + 0.2, 1.2)]
    sh["screen"] += [pin("X2", "STEPS IN", lf0, d, "red")]
    rep["readB_left_corner_from"], rep["readB_corner_from"] = lf0, co0

    # 09 SKIP --------------------------------------------------------------------------------------------------------
    d = dur["readB2"]
    t_sk = L("readB2", 3)
    rel, cat = o(BR["corner"]["rel"]), o(BR["corner"]["catch"])
    rm = add("readB2", "09 SKIP: X2 tags the roll, the skip on 'Skip', the corner open until the closeout",
             [[0, o(3.62)], [t_sk + 0.05, rel], [d, o(4.95)]],
             [key(0, CAM_RB), key(t_sk, CAM_RB2, "inOut"), key(d, CAM_RB2)],
             [lens(0.0, t_sk - 0.05, [(0, "O2", "O5")]), lane("O1", "O2", GOLD, t_sk - 0.15, d + 0.2, 1.7, dstAt=cat), space(CORNER, 0, 0)],
             [reads(1, 0, d), chip("SKIP IT", t_sk, d)], play="C")
    tg0, tg1 = g("corner", "x2_tag", rm, 0.0, d, "readB_x2_tag")
    c0, c1 = g("corner", "corner_open", rm, 0.0, d + 0.01, "readB2_corner_open")
    sh = shots[-1]
    sh["ov3"] = [x for x in sh["ov3"] if x["type"] != "openSpace"] + [space(CORNER, c0, c1 + 0.01, 1.2)]
    sh["screen"] += [pin("X2", "TAGS THE ROLL", tg0, min(tg1, t_sk + 0.9), "red")]

    # 10 PAYOFF B ----------------------------------------------------------------------------------------------------
    d = dur["readB3"]
    t_ct, t_so = L("readB3", 0), L("readB3", 1)
    rm = [[0, o(4.95)], [t_ct, o(BR["corner"]["catch"])], [t_so + 0.05, o(BR["corner"]["shot"])], [t_so + 1.15, o(BR["corner"]["make"])], [d, min(PEND, o(BR["corner"]["make"] + 0.25))]]
    rm = add("readB3", "10 PAYOFF B: catch on 'Catch', shot on 'Shoot'", rm,
             [key(0, CAM_SHOT), key(d, orb([2.65, 1.37], 14.6, 54, -66, 52), "inOut")],
             [glow(inv(rm, o(BR["corner"]["make"])), d + 0.2)],
             [reads(1, 0, d), chip("CATCH", t_ct, t_so - 0.05), chip("SHOOT", t_so, d)], play="C")

    # 11 SNAPSHOT ----------------------------------------------------------------------------------------------------
    d = dur["lesson1"]
    rm = add("lesson1", "11 E2A TACTICAL SNAPSHOT: same formation, different decision",
             [[0, E_FREEZE], [d, E_FREEZE + 0.001]],
             [key(0, CAM_TOP), key(d, orb([0.0, 5.4], 22.0, 18, 0, 52), "inOut")],
             [],
             [{"type": "freeze", "from": 0.0, "to": r3(d)}, {"type": "scrim", "opacity": 0.55, "from": 0.0, "to": r3(d)},
              {**SNAP, "from": 0.1, "to": r3(d)}])

    # 12 EYES --------------------------------------------------------------------------------------------------------
    d = dur["lesson2"]
    t_pr, t_ey = L("lesson2", 3), L("lesson2", 5)
    rm = add("lesson2", "12 EYES: behind the ball handler; the screen creates pressure, your eyes find both windows",
             [[0, o(1.5)], [d, E_FREEZE]],
             [key(0, CAM_EYES), key(d, CAM_EYES2, "inOut")],
             [{"type": "screenTag", "player": "O5", "vs": "X1", "n": 1, "label": "PRESSURE", "plantAt": o(M["screen"]), "yaw": 0,
               "labelOffset": [1.2, 0.6], "size": 0.62, "from": 0.2, "to": r3(t_ey - 0.1)},
              lane("O1", "O5", GOLD, t_ey, d + 0.2, 1.4), lane("O1", "O2", GOLD, t_ey + 0.25, d + 0.2, 1.4)],
             [chip("THE SCREEN = PRESSURE", 0.2, t_ey - 0.1), chip("YOUR EYES = ADVANTAGE", t_ey, d)], play="C")
    assert ptime(rm, d) < o(DIV)

    # 13 ATTACK: quick replay of the offensive decision ---------------------------------------------------------------
    d = dur["close1"]
    rm = add("close1", "13 ATTACK: quick replay of the skip (the offensive decision)",
             [[0, o(3.45)], [d, o(3.45) + d * 0.95]],
             [key(0, CAM_RB), key(d, CAM_RB2, "inOut")],
             [lane("O1", "O2", GOLD, 0.2, d + 0.2, 1.6, dstAt=o(BR["corner"]["catch"]))],
             [], play="C")

    # 14 STOP?: reverse to the defender's view, freeze before his read ------------------------------------------------
    d = dur["close2"]
    t_stop = L("close2", 6)
    e_fz = o(2.98)
    rm = add("close2", "14 STOP?: reverse angle behind X2, freeze just before his read; CAN YOU STOP HORNS?",
             [[0, o(3.45) + dur["close1"] * 0.95], [0.3, o(2.55)], [1.35, e_fz], [d, e_fz + 0.001]],
             [key(0, CAM_X2), key(d, CAM_X2b, "inOut")],
             [lens(0.35, d + 0.2, [(0, None, None)])],
             [rewind(), {"type": "freeze", "from": 1.35, "to": r3(d)},
              {**ttl(["CAN YOU", "STOP HORNS?"], [], t_stop - 0.1, d, 250, 112), "red": [1], "reveal": "block", "noOut": True}])
    assert ptime(rm, d) < o(DIV)

    # 15 NEXT + loop ---------------------------------------------------------------------------------------------------
    d = dur["close3"]
    t_def = L("close3", 2)
    t_loop = d - 0.7
    rm = add("close3", "15 NEXT: FOLLOW E2A / THE DEFENSIVE ANSWER IS NEXT; last frames rewind to the hook's frame 0 (loop)",
             [[0, e_fz + 0.001], [t_loop, e_fz + 0.002], [d - 0.12, e0], [d, e0 + 0.001]],
             [key(0, CAM_X2b), key(t_loop, CAM_X2b), key(t_loop + 0.034, CAM_HOOK0), key(d, CAM_HOOK0)],
             [lens(0.0, t_loop, [(0, None, None)])],
             [{"type": "freeze", "from": 0.0, "to": r3(t_loop)},
              {**ttl(["CAN YOU", "STOP HORNS?"], [], 0.0, 0.35, 250, 112), "red": [1], "reveal": "block", "hold": 2},
              {**ttl(["FOLLOW E2A"], [0], 0.35, t_def - 0.05, 270, 120), "reveal": "block", "noOut": True},
              {**ttl(["FOLLOW E2A", "THE DEFENSIVE", "ANSWER IS NEXT"], [0], t_def - 0.05, t_loop - 0.05, 270, 96), "reveal": "block", "hold": 1},
              {"type": "logo", "from": 0.35, "to": r3(t_loop - 0.05), "y": 1080, "width": 210},
              rewind(t_loop, d - 0.1)])

    for sh in shots:
        dd = dur[sh["id"]]
        for k in ("ov3", "screen"):
            sh[k] = [{**x, "from": r3(x["from"]), "to": r3(min(x["to"], dd))} for x in sh[k] if min(x["to"], dd) > x["from"]]
    kw = ["JUST", "COOKED.", "HORNS.", "elbows.", "corners.", "forget", "weak-side", "screen.", "trails.", "rolls.", "decision",
          "stays", "home,", "window.", "Pocket", "Finish.", "tag", "leaves", "behind.", "read.", "Skip", "corner", "Catch.", "Shoot.",
          "Different", "pressure.", "eyes", "advantage.", "attack", "STOP", "Follow", "E2A.", "next."]
    ep = {"id": "e2a-horns-defensive-reads-v1", "title": "HORNS: THE DEFENSIVE READS", "fps": 30, "voice": voice,
          "tail": r3(t_end - words[-1]["end"]), "autoSfx": False, "pinV2": True, "env": env, "athleteRenderer": "v33", "words": words,
          "subtitleGroups": sub_groups(LINES), "subtitleHide": [[0, r3(at["intro1"] - 0.05)]], "subtitleBlock": True, "subtitleCommas": True, "subtitleY": 1340,
          "keywords": kw, "gradeBottom": 0.3, "shots": shots, "plays": {"R": R, "C": C}}
    if music:
        ep["music"] = {"src": music, "volume": 1}
    return {"episode": ep}, {"duration": t_end, "at": at, "dur": dur, "report": rep}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--voice", default="hornsdr/voice-A.wav")
    ap.add_argument("--music")
    ap.add_argument("--env", default="cinema")
    ap.add_argument("--cover", action="store_true")
    a = ap.parse_args()
    if a.cover:
        ws = [{"text": "HORNS", "start": 0.0, "end": 0.4}]
        ep = {"id": "e2a-horns-defensive-reads-v1-cover", "title": "HORNS", "fps": 30, "voice": a.voice, "tail": 2.6, "autoSfx": False,
              "pinV2": True, "env": a.env, "athleteRenderer": "v33", "words": ws, "subtitleGroups": [], "noSubtitles": True, "subtitleY": 2400,
              "gradeBottom": 0.3, "plays": {"R": R},
              "shots": [{"id": "cover", "name": "COVER: the decision frame", "at": 0.0, "play": "R", "remap": [[0, E_FREEZE], [3.0, E_FREEZE + 0.001]],
                         "camera": [{"at": 0, "rig": CAM_DEC}],
                         "ov3": [lens(0.0, 3.0, [(0, None, None)]), fork(0.0, 3.0)],
                         "screen": [{**ttl(["JUST A", "SCREEN?"], [1], 0.0, 3.0, 300, 150), "noOut": True, "reveal": "block"},
                                    {"type": "logo", "from": 0.0, "to": 3.0, "y": 1560, "width": 230}]}]}
        json.dump({"episode": ep}, open(a.out, "w"))
        print("cover props", a.out)
        sys.exit(0)
    words = json.load(open(os.path.join(BD, "hornsdr-A.words.json")))
    props, meta = build(words, a.voice, a.music, a.env)
    json.dump(props, open(a.out, "w"))
    print(json.dumps(meta, indent=0))
