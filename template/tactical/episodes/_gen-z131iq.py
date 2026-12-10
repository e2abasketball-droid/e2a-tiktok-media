#!/usr/bin/env python3
"""E2A SPORTS - BASKETBALL IQ - HOW TO BEAT A 1-3-1 ZONE ("One defender. Two threats. Make him choose.", owner brief
2026-11-29). Original E2A edit (no graphics, colours, captions, voice, layout or edit order of any other creator).
Plays (tactical/specs/_gen-z131iq.py, validator tools/z131iq_validate.py PASS 72/2/0):
  C z131iq-corner   common state -> READ A: X5 STAYS inside  -> skip to O2, corner three (made)
  I z131iq-inside   common state -> READ B: X5 FLIES OUT     -> pass to O5 behind him, layup (made)
Both reads branch from ONE identical decision frame (DEC, engine t 3.20): every read B shot opens with a rewind to the
same frame ("SAME ACTION. DIFFERENT READ."), never as a sequel of read A.
Two editorial structures from the same Nathaniel take (never regenerated):
  M master (35-36 s): HOOK decision preview / FORMATION 1-3-1 + WATCH X5 / REVERSE + runner / CHOOSE freeze /
                      READ A / READ B / RECAP / CLOSE + end card
  S short  (25-27 s): HOOK = formation + WATCH X5 (alt hook) / REVERSE + silent decision freeze / READ A / READ B /
                      CLOSE = silent recap chips + end card
Every on-screen claim is gated by the validator truth windows. Basket at the top in every shot.
  python3 tactical/episodes/_gen-z131iq.py --mode M|S --out props.json [--voice p] [--music p] [--fit ep.json]"""
import argparse, json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
ZD = os.path.join(D, "z131iq")
PLAYS = {k: json.load(open(os.path.join(T, "tactical", "plays", f"z131iq-{n}.json"))) for k, n in {"C": "corner", "I": "inside"}.items()}
VAL = json.load(open(os.path.join(ZD, "validation", "z131iq-tactical-validation.json")))
CAN = json.load(open(os.path.join(T, "tactical", "z131iq", "e2a_z131iq.json")))
OFF = CAN["coordinates"]["engine_offset_s"]
GOLD, NAVY, WHITE, RED, BLUE = "#C9A24D", "#0B1C3D", "#FFFFFF", "#E5483A", "#8EC5F0"
TRUTH = {b: {k: [[a + OFF, c + OFF] for a, c in v] for k, v in w.items()} for b, w in VAL["truth_windows_owner_s"].items()}
BRANCH = {"C": "corner", "I": "inside"}
E = lambda p: [round(-p[0], 3), p[1]]
MC, MI = PLAYS["C"]["marks"], PLAYS["I"]["marks"]
DEC = MC["decision"]                                     # identical decision frame in C and I (validator: common <= 0.015 m)
assert abs(DEC - MI["decision"]) < 1e-6
HOOP = [0.0, 1.575]
CORNER = E((6.88, 1.32))
O5_CATCH = E((1.12, 1.88))

LINES = {"hook": "One defender can't cover both of these.",
         "bottom": "Against a one-three-one, watch the bottom defender.",
         "reverse": "Reverse the ball... and send a runner behind the zone.",
         "choose": "Now he has to choose.",
         "stays": "If he stays inside... the corner opens up.",
         "three": "That's your three!",
         "flies": "But if he flies out to the corner...",
         "attack": "attack the space he leaves at the rim!",
         "recap": "Stays inside? Corner. Flies out? Inside.",
         "close": "One defender. Two threats. Make him choose.",
         "alt1": "Watch the bottom defender. He has a problem."}
ORDER = {"M": ["hook", "bottom", "reverse", "choose", "stays", "three", "flies", "attack", "recap", "close"],
         "S": ["alt1", "reverse", "stays", "three", "flies", "attack", "close"]}
END_CARD = 2.6                                           # end card after the last word (s)


def line_words(words, mode):
    res, i = {}, 0
    norm = lambda s: "".join(c for c in s.lower() if c.isalnum())
    for k in ORDER[mode]:
        n = len(LINES[k].split())
        seg = words[i:i + n]
        assert [norm(w["text"]) for w in seg] == [norm(x) for x in LINES[k].split()], (k, [w["text"] for w in seg])
        res[k] = seg
        i += n
    assert i == len(words), (i, len(words))
    return res


orb = lambda tg, dist, pitch, yaw=0, fov=52: {"type": "orbit", "target": tg, "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
key = lambda at, rig, ease=None: {"at": round(at, 3), "rig": rig, **({"ease": ease} if ease else {})}
r3 = lambda x: round(x, 3)

# cameras: pitch measured FROM VERTICAL (10-22 = tactical overhead, 56-58 = elevated three-quarter); basket at the top
# (yaw in [-40, 0]). Targets/distances from scripts/fit-search.mts over each shot window, checked with frame-fit.mts.
CAM_HOOK = orb([-2.22, 4.73, 0.6], 13.0, 58, -30, 50)      # X5 between O2 (baseline) and O5 (post), O3 with the ball
CAM_HOOK2 = orb([-2.22, 4.73, 0.6], 12.7, 58, -30, 50)
CAM_TOP = orb([1.22, 7.05, 0.6], 20.5, 22, 0, 60)          # overhead, all ten: the 1-3-1 shape
CAM_TOP2 = orb([1.22, 7.05, 0.6], 20.2, 22, 0, 60)
CAM_REV = orb([0.66, 6.97, 0.6], 22.75, 32, 0, 56)         # reversal + baseline run, all ten
CAM_DEC = orb([-2.93, 5.93, 0.6], 13.5, 56, -30, 52)       # the decision frame: X5, O2, O5, O3, X4, X1
CAM_DEC2 = orb([-2.93, 5.93, 0.6], 13.2, 56, -30, 52)
CAM_PASSC = orb([-3.33, 4.47, 0.6], 14.25, 56, -40, 52)    # READ A: skip pass to the corner, X5 still inside
CAM_CORNER = orb([-3.67, 2.01, 0.6], 18.0, 50, -30, 52)    # READ A: catch + shot, late closeout, ball to the rim
CAM_INSIDE = orb([-1.37, 4.68, 0.6], 16.25, 56, -30, 52)   # READ B: X5 flies out, pass to O5, X2 help, X3 on O4
CAM_INSIDE2 = orb([-0.64, 3.51, 0.6], 14.75, 56, -30, 52)  # READ B: catch + finish at the rim
CAM_RECAP = orb([-0.1, 7.6, 0.6], 19.0, 10, 0, 74)       # tactical overhead at the decision frame (V6 family, centred: off-centre overheads catch the arena side lights as white blobs)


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
    """first/last frame in [fr, to] (shot time) where the validator says the claim is true"""
    win = TRUTH[BRANCH[play]][name]
    ok = [et / 30 for et in range(int(fr * 30), int(to * 30) + 1) if any(a <= ptime(remap, et / 30) <= b for a, b in win)]
    assert ok, f"claim {name} ({play}) is never true in [{fr}, {to}]"
    return r3(max(fr, ok[0])), r3(min(to, ok[-1]))


def check_speed(rm, sid):
    """no fast-forward: play time never runs faster than 1.05x real time (slow motion and freezes are allowed)"""
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if b > a and (pb - pa) / (b - a) > 1.05:
            raise AssertionError(f"{sid}: remap segment {a}->{b} runs at {(pb - pa) / (b - a):.2f}x")


ttl = lambda lines, gold, fr, to, y=250, size=110, **kw: {"type": "title", "lines": lines, "gold": gold, "reveal": "mask", "from": r3(fr), "to": r3(to), "y": y, "size": size, **kw}
chip = lambda text, fr, to, tone="gold", y=330, size=60: {"type": "chip", "text": text, "tone": tone, "align": "center", "size": size, "from": r3(fr), "to": r3(to), "y": y}
pin = lambda p, text, fr, to, tone="gold", size=44: {"type": "pin", "player": p, "text": text, "tone": tone, "from": r3(fr), "to": r3(to), "size": size}
mk = lambda p, fr, to: {"type": "marker", "player": p, "team": "attack" if p[0] == "O" else "defense", "from": r3(fr), "to": r3(to)}
lane = lambda src, dst, col, fr, to, w=1.6, **kw: {"type": "passLane", "src": src, "dst": dst, "color": col, "w": w, "from": r3(fr), "to": r3(to), **kw}
stamp = lambda text, fr, to, y=110: {"type": "stamp", "text": text, "tone": "gold", "y": y, "instant": True, "from": r3(fr), "to": r3(to)}
section = lambda n, text, fr, to, y=250: {"type": "section", "n": n, "text": text, "y": y, "from": r3(fr), "to": r3(to)}
cov = lambda fr, to, **kw: {"type": "coverage", "scheme": "1-3-1b", "stable": True, "labelYaw": 90, "from": r3(fr), "to": r3(to), **kw}
space = lambda at, fr, to, r=1.0, col=GOLD: {"type": "openSpace", "at": at, "r": r, "color": col, "from": r3(fr), "to": r3(to)}
spot = lambda p, fr, to, r=0.8: {"type": "spot", "player": p, "r": r, "from": r3(fr), "to": r3(to)}
route = lambda p, t0, t1, col, fr, to, draw=1.2, width=0.15, consume=False: {"type": "route", "player": p, "t0": t0, "t1": t1, "color": col, "draw": draw, "width": width, "consume": consume, "from": r3(fr), "to": r3(to)}
# formation lines: the three-man middle line X2 - X3 - X4 (white floor tethers; rest/snap far above any distance in the play)
tether = lambda a, b, fr, to: {"type": "tether", "a": a, "b": b, "rest": 12.0, "snap": 20.0, "from": r3(fr), "to": r3(to)}
REWIND = lambda: [{"type": "rewind", "from": 0.0, "to": 0.3}, stamp("SAME ACTION. DIFFERENT READ.", 0.0, 1.3, 110)]


def end_card(fr, to):
    return [{"type": "scrim", "opacity": 0.9, "from": r3(fr), "to": r3(to)},
            {**ttl(["E2A", "BASKETBALL IQ"], [1], fr + 0.1, to, 560, 120, sub="FOLLOW FOR MORE EUROPEAN BASKETBALL"), "noOut": True},
            {"type": "logo", "big": True, "from": r3(fr + 0.25), "to": r3(to), "y": 1060, "width": 360}]


def build(words, voice, music, env, mode):
    W = line_words(words, mode)
    s0 = lambda k: W[k][0]["start"]
    e0 = lambda k: W[k][-1]["end"]
    t_end = r3(e0("close") + END_CARD)
    if mode == "M":
        cuts = {"hook": 0.0, "bottom": s0("bottom") - 0.12, "reverse": s0("reverse") - 0.12, "choose": s0("choose") - 0.12,
                "readA": s0("stays") - 0.12, "readB": s0("flies") - 0.12, "recap": s0("recap") - 0.12, "close": s0("close") - 0.12}
    else:
        cuts = {"hook": 0.0, "reverse": s0("reverse") - 0.12, "readA": s0("stays") - 0.12, "readB": s0("flies") - 0.12,
                "close": s0("close") - 0.12}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: W[k][i]["start"] - cuts[sh]     # word start, shot time
    Le = lambda k, i, sh: W[k][i]["end"] - cuts[sh]      # word end, shot time
    shots = []

    def add(sid, name, play, rm, camera, ov3, screen):
        check_speed(rm, sid)
        shots.append({"id": sid, "name": name, "at": r3(cuts[sid]), "play": play, "remap": [[r3(a), r3(b)] for a, b in rm],
                      "camera": camera, "ov3": ov3, "screen": screen})

    # HOOK (M): the decision preview. Slow approach into the decision frame, then hold it -------------------------------
    if mode == "M":
        d = dur["hook"]
        tboth, tthese = L("hook", 4, "hook"), L("hook", 6, "hook")
        rm = [[0, 2.75], [tboth, DEC], [d, DEC + 0.01]]
        x0, x1 = gate("C", "x5_between", rm, 0.0, d)
        add("hook", "01 HOOK: one defender (X5) between two threats (O2 baseline runner, O5 post); decision frame preview", "C", rm,
            [key(0, CAM_HOOK), key(d, CAM_HOOK2, "inOut")],
            [mk("X5", 0.0, d + 0.3), spot("X5", x0, d + 0.3, 0.75), mk("O2", tboth - 0.1, d + 0.3), mk("O5", tboth - 0.1, d + 0.3),
             lane("O3", "O2", GOLD, tthese - 0.1, d + 0.3, 1.5), lane("O3", "O5", BLUE, tthese + 0.05, d + 0.3, 1.5)],
            [stamp("E2A BASKETBALL IQ", 0.0, d), {**ttl(["BEAT THE", "1-3-1 ZONE"], [1], 0.0, d, 250, 108), "noOut": False},
             pin("X5", "ONE DEFENDER", x0, x1 if x1 < d else d, "red", 42),
             {"type": "freeze", "from": r3(tboth + 0.02), "to": r3(d)}])

    # FORMATION (M "bottom" line / S alt hook): overhead, the 1-3-1 shape, then WATCH X5 -------------------------------
    sid, lk = ("bottom", "bottom") if mode == "M" else ("hook", "alt1")
    d = dur[sid]
    if mode == "M":
        t131, twatch = L(lk, 2, sid), L(lk, 3, sid)
        rm = [[0, DEC], [0.3, 0.35], [twatch, 0.55], [d, 1.25]]
        title = [ttl(["1—3—1"], [0], t131 - 0.05, twatch - 0.05, 250, 130)]
        cam = [key(0, CAM_HOOK2), key(0.65, CAM_TOP, "inOut"), key(d, CAM_TOP2, "inOut")]
        scr0 = [{"type": "rewind", "from": 0.0, "to": 0.3}]
    else:
        t131, twatch = 0.0, L(lk, 0, sid)
        rm = [[0, 0.35], [L(lk, 4, sid), 0.55], [d, 1.25]]
        title = [{**ttl(["BEAT THE", "1-3-1 ZONE"], [1], 0.0, L(lk, 4, sid), 250, 108), "noOut": False}]
        cam = [key(0, CAM_TOP), key(d, CAM_TOP2, "inOut")]
        scr0 = [stamp("E2A BASKETBALL IQ", 0.0, L(lk, 4, sid))]
    h0, h1 = gate("C", "shape_131", rm, 0.3 if mode == "M" else 0.0, d)
    wa = twatch - 0.05
    tprob = L(lk, 4, sid) if mode == "S" else None
    ov = [cov(h0, d + 0.3, mode="active", labels="active", active=["X1", "X2", "X3", "X4", "X5"], dim=0.3, reveal=0.12,
              activeKeys=[[r3(wa), ["X5"]]]),
          tether("X2", "X3", t131 + 0.1, wa + 0.2), tether("X3", "X4", t131 + 0.18, wa + 0.2),
          mk("X5", wa, d + 0.3), spot("X5", wa, d + 0.3, 0.8)]
    scr = scr0 + title + [pin("X5", "WATCH X5", wa, d, "red", 46)]
    if mode == "S":
        scr.append(chip("HE HAS TO GUARD TWO.", tprob, d, "red", 380, 62))
    add(sid, f"{'02' if mode == 'M' else '01'} FORMATION: overhead 1-3-1 (top, three across, baseline), WATCH X5", "C", rm, cam, ov, scr)

    # REVERSE: reversal O1 -> O3, O2 runs the baseline behind the zone, X5 tracks him; arrive at the decision frame ------
    sid = "reverse"
    d = dur[sid]
    trev, tball_e, trun, tzone_e = L("reverse", 0, sid), Le("reverse", 2, sid), L("reverse", 6, sid), Le("reverse", 9, sid)
    t_dec = tzone_e + 0.05
    rm = [[0, 1.25], [trev + 0.15, MC["rel1"]], [tball_e, MC["c1"]], [t_dec, DEC], [d, DEC + 0.01]]
    t_rel1, t_c1 = inv(rm, MC["rel1"]), inv(rm, MC["c1"])
    ov = [cov(0.0, t_c1 + 0.4, mode="active", active=["X5"], dim=0.45),
          {"type": "ballPath", "src": "O1", "dst": "O3", "color": WHITE, "draw": 0.3, "from": r3(t_rel1 - 0.2), "to": r3(t_c1 + 0.4)},
          route("O2", MC["run"], DEC, GOLD, trun - 0.6, d + 0.3, 1.4, 0.17),
          route("X5", MC["run"], DEC, RED, trun - 0.4, d + 0.3, 1.4, 0.12),
          mk("O2", trun - 0.6, d + 0.3), mk("X5", 0.0, d + 0.3)]
    scr = [chip("REVERSE THE BALL", trev, t_c1 + 0.5, "gold", 330, 60), pin("O2", "RUNNER", trun - 0.05, t_dec, "gold", 42),
           {"type": "freeze", "from": r3(t_dec + 0.02), "to": r3(d)}]
    cam = [key(0, CAM_TOP2 if mode == "M" else CAM_TOP2), key(0.5, CAM_REV, "inOut"), key(t_c1 + 0.2, CAM_REV, "inOut"),
           key(t_dec, CAM_DEC, "inOut"), key(d, CAM_DEC2, "inOut")]
    if mode == "S":                                       # the silent decision freeze replaces the "choose" line
        x0, x1 = gate("C", "x5_between", rm, t_dec - 0.3, d)
        ov += [spot("X5", x0, d + 0.3, 0.75), mk("O5", t_dec, d + 0.3),
               lane("O3", "O2", GOLD, t_dec + 0.25, d + 0.3, 1.5), lane("O3", "O5", BLUE, t_dec + 0.4, d + 0.3, 1.5)]
        scr += [{**ttl(["ONE DEFENDER.", "TWO THREATS."], [1], t_dec + 0.1, d, 250, 104), "noOut": False}]
    add(sid, "REVERSE: ball reversed O1 -> O3, O2 runs the baseline behind the zone (gold trail), X5 tracks him (red path)", "C", rm, cam, ov, scr)

    # CHOOSE (M): freeze on the decision frame; one defender, two threats ----------------------------------------------
    if mode == "M":
        sid = "choose"
        d = dur[sid]
        tch = L("choose", 4, sid)
        rm = [[0, DEC], [d, DEC + 0.01]]
        x0, x1 = gate("C", "x5_between", rm, 0.0, d)
        add(sid, "04 CHOOSE: freeze on the decision frame - X5 between the corner runner and the post", "C", rm,
            [key(0, CAM_DEC2), key(d, CAM_HOOK2, "inOut")],
            [mk("X5", 0.0, d + 0.3), spot("X5", x0, d + 0.3, 0.75), mk("O2", 0.0, d + 0.3), mk("O5", 0.0, d + 0.3),
             lane("O3", "O2", GOLD, 0.15, d + 0.3, 1.5), lane("O3", "O5", BLUE, 0.3, d + 0.3, 1.5)],
            [{"type": "freeze", "from": 0.0, "to": r3(d)}, pin("X5", "X5", x0, d, "red", 44),
             {**ttl(["ONE DEFENDER.", "TWO THREATS."], [1], 0.05, tch - 0.1, 250, 104), "noOut": False},
             {**ttl(["MAKE HIM", "CHOOSE."], [1], tch - 0.05, d, 250, 112), "noOut": False}])

    # READ A: X5 stays inside -> skip to the corner, catch-and-shoot three ------------------------------------------------
    sid = "readA"
    d = dur[sid]
    tst, tin, tcor, tup_e, tthat, tthree_e = (L("stays", 2, sid), L("stays", 3, sid), L("stays", 5, sid), Le("stays", 7, sid),
                                             L("three", 0, sid), Le("three", 2, sid))
    rm = [[0, DEC], [tin + 0.25, DEC + 0.07], [tcor, MC["rel"]], [tup_e - 0.36, MC["catch"]], [tthat, MC["shot"]], [tthree_e + 0.05, MC["make"]],
          [d, min(PLAYS["C"]["duration"], MC["make"] + 0.5)]]
    t_rel, t_cat, t_shot, t_make = inv(rm, MC["rel"]), inv(rm, MC["catch"]), inv(rm, MC["shot"]), inv(rm, MC["make"])
    i0, i1 = gate("C", "x5_inside", rm, 0.0, t_cat)
    o0, o1 = gate("C", "o2_open", rm, 0.0, t_shot)
    add(sid, "READ A: If he stays inside... the corner opens up. That's your three! (skip pass, catch-and-shoot, late closeout)", "C", rm,
        [key(0, CAM_DEC2 if mode == "M" else CAM_DEC2), key(t_rel, CAM_PASSC, "inOut"), key(t_cat, CAM_CORNER, "inOut"), key(d, CAM_CORNER)],
        [mk("X5", 0.0, d + 0.3), mk("O2", 0.0, d + 0.3), spot("X5", i0, min(i1, t_rel + 0.2), 0.75),
         space(CORNER, o0, o1, 1.1, GOLD), lane("O3", "O2", GOLD, t_rel - 0.3, t_cat + 0.1, 1.8, dstAt=MC["catch"]),
         {"type": "closeout", "id": "X5", "t0": MC["rel"], "t1": MC["shot"], "late": MC["shot"], "label": True, "from": r3(t_rel + 0.1), "to": r3(d + 0.3)},
         {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(t_make), "to": r3(d + 0.3)}],
        [section("A", "X5 STAYS", 0.05, d, 250), pin("X5", "STAYS", max(i0, tst - 0.05), min(i1, t_rel + 0.2), "red", 44),
         pin("O2", "OPEN", o0 if o0 > t_rel - 0.3 else t_rel - 0.3, min(o1, t_shot), "gold", 44),
         chip("CORNER THREE.", t_shot, d, "gold", 380, 72)])

    # READ B: rewind to the same frame; X5 flies out -> pass to O5 behind him, finish at the rim --------------------------
    sid = "readB"
    d = dur[sid]
    tfl, tcorn, tatt, tlv, trim_e = L("flies", 3, sid), L("flies", 7, sid), L("attack", 0, sid), L("attack", 5, sid), Le("attack", 7, sid)
    rm = [[0, DEC + 0.25], [0.3, DEC], [tfl, DEC + 0.02], [tcorn, MI["rel"]], [tatt + 0.05, MI["catch"]], [tlv, MI["lay"]],
          [trim_e, MI["make"]], [d, min(PLAYS["I"]["duration"], MI["make"] + 0.5)]]
    t_rel, t_cat, t_lay, t_make = inv(rm, MI["rel"]), inv(rm, MI["catch"]), inv(rm, MI["lay"]), inv(rm, MI["make"])
    u0, u1 = gate("I", "x5_out", rm, 0.3, t_cat)
    f0, f1 = gate("I", "o5_open", rm, 0.3, t_lay)
    add(sid, "READ B (rewind to the same decision frame): But if he flies out to the corner... attack the space he leaves at the rim!", "I", rm,
        [key(0, CAM_DEC2), key(0.3, CAM_DEC2), key(t_rel, CAM_INSIDE, "inOut"), key(t_cat, CAM_INSIDE2, "inOut"), key(d, CAM_INSIDE2)],
        [mk("X5", 0.3, d + 0.3), mk("O5", 0.3, d + 0.3), route("X5", DEC, MI["catch"], RED, max(0.3, tfl - 0.2), d + 0.3, 1.0, 0.12),
         {"type": "covGhost", "id": "X5", "at": DEC, "from": r3(u0), "to": r3(t_cat)},
         space(O5_CATCH, f0, f1, 0.95, BLUE), lane("O3", "O5", BLUE, t_rel - 0.3, t_cat + 0.1, 1.8, dstAt=MI["catch"]),
         {"type": "glow", "hoop": True, "r": 1.2, "color": GOLD, "strength": 0.55, "from": r3(t_make), "to": r3(d + 0.3)}],
        REWIND() + [section("B", "X5 CLOSES", 0.35, d, 250), pin("X5", "CLOSES OUT", u0, min(u1, t_cat), "red", 42),
                    pin("O5", "OPEN", max(f0, t_rel - 0.3), min(f1, t_lay), "gold", 44),
                    chip("ATTACK INSIDE.", t_lay, d, "blue", 380, 72)])

    # RECAP (M): overhead on the decision frame, the two rules ------------------------------------------------------------
    rules = lambda a1, a2, to: [chip("STAY INSIDE → CORNER", a1, to, "gold", 250, 66), chip("CLOSE OUT → INSIDE", a2, to, "blue", 345, 66)]
    if mode == "M":
        sid = "recap"
        d = dur[sid]
        a1, a2 = L("recap", 0, sid), L("recap", 3, sid)
        rm = [[0, DEC + 0.3], [0.3, DEC], [d, DEC + 0.01]]
        add(sid, "RECAP (overhead, decision frame): STAY INSIDE -> CORNER / CLOSE OUT -> INSIDE", "C", rm,
            [key(0, CAM_INSIDE2), key(0.5, CAM_RECAP, "inOut"), key(d, CAM_RECAP)],
            [mk("X5", 0.2, d + 0.3), mk("O2", a1, d + 0.3), mk("O5", a2, d + 0.3),
             lane("O3", "O2", GOLD, a1, d + 0.3, 1.6), lane("O3", "O5", BLUE, a2, d + 0.3, 1.6)],
            [{"type": "rewind", "from": 0.0, "to": 0.3}, {"type": "freeze", "from": 0.3, "to": r3(d)}] + rules(a1, a2, d))

    # CLOSE: the decision frame + statement (S: silent recap chips), then the end card -------------------------------------
    sid = "close"
    d = dur[sid]
    tone, ttwo, tmake, tlast = L("close", 0, sid), L("close", 2, sid), L("close", 4, sid), Le("close", 6, sid)
    t_card = tlast + 0.35
    rm = [[0, DEC + (0.3 if mode == "S" else 0.0)], [0.3 if mode == "S" else 0.01, DEC], [d, DEC + 0.01]]
    ov = [mk("X5", 0.0, t_card), spot("X5", 0.1, t_card, 0.75), mk("O2", 0.0, t_card), mk("O5", 0.0, t_card),
          lane("O3", "O2", GOLD, 0.1, t_card, 1.5), lane("O3", "O5", BLUE, 0.2, t_card, 1.5)]
    scr = [{"type": "freeze", "from": 0.3 if mode == "S" else 0.0, "to": r3(d)}]
    if mode == "S":
        scr = [{"type": "rewind", "from": 0.0, "to": 0.3}] + scr + rules(tone, ttwo, tmake - 0.05)
    else:
        scr += [{**ttl(["ONE DEFENDER.", "TWO THREATS."], [1], tone - 0.05, tmake - 0.08, 250, 104), "noOut": False}]
    scr += [{**ttl(["MAKE HIM", "CHOOSE."], [1], tmake - 0.05, t_card, 250, 112), "noOut": False}] + end_card(t_card, d)
    add(sid, "CLOSE: One defender. Two threats. Make him choose. + end card (E2A BASKETBALL IQ, logo)", "C", rm,
        [key(0, CAM_DEC if mode == "M" else CAM_DEC), key(d, CAM_DEC2, "inOut")], ov, scr)

    kw = ["One", "defender", "both", "one-three-one,", "bottom", "Reverse", "runner", "choose.", "stays", "inside...", "corner",
          "three!", "flies", "attack", "rim!", "Corner.", "Inside.", "threats.", "Make", "problem."]
    ep = {"id": f"e2a-how-to-beat-131-zone-v1-{'master' if mode == 'M' else 'short'}", "title": "HOW TO BEAT A 1-3-1 ZONE", "fps": 30,
          "voice": voice, "tail": r3(t_end - words[-1]["end"]), "autoSfx": False, "pinV2": True, "env": env, "athleteRenderer": "v33",
          "words": words, "subtitleGroups": [len(LINES[k].split()) for k in ORDER[mode]], "subtitleBlock": True, "subtitleCommas": True,
          "subtitleY": 1400, "keywords": kw, "gradeBottom": 0.3, "shots": shots, "plays": PLAYS}
    if music:
        ep["music"] = {"src": music, "volume": 1}
    return {"episode": ep}, {"duration": t_end, "cuts": {k: r3(v) for k, v in cuts.items()}, "dur": dur}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", default="M", choices=["M", "S"])
    ap.add_argument("--voice")
    ap.add_argument("--music")
    ap.add_argument("--fit")
    ap.add_argument("--env", default="cinema")
    a = ap.parse_args()
    words = json.load(open(os.path.join(ZD, f"z131iq-{a.mode}.words.json")))
    props, meta = build(words, a.voice or f"z131iq/mix-{a.mode}.wav", a.music, a.env, a.mode)
    json.dump(props, open(a.out, "w"))
    if a.fit:
        ep = dict(props["episode"]); ep["plays"] = {k: v["id"] for k, v in PLAYS.items()}
        json.dump(ep, open(a.fit, "w")); json.dump(words, open(a.fit.replace(".json", ".words.json"), "w"))
    print(json.dumps(meta))
