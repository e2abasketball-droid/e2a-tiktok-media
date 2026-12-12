#!/usr/bin/env python3
"""E2A - TWO SCREENS: three NEW independent reels of the same corrected play (owner brief 2026-12-12 15:52Z).
  V01 OFFENSIVE ADVANTAGE  (main IG Reel)   order CUT -> THREE -> INSIDE. Triple flash-forward hook, aggressive cutting,
                                           both screens at once, controlled zooms on the space, red trigger rings, ends on
                                           the rim-camera finish. Tabs 1-2-3 (gold), cinema env.
  V02 MAKE THE RIGHT READ  (IG Trial 1)     order THREE -> INSIDE -> CUT. Point-guard POV (camera behind O1), each read is a
                                           question + freeze (gold corners, 'YOUR READ?') + reveal; READ 1/2/3 counter
                                           instead of tabs, game lighting.
  V03 DEFENSIVE DILEMMA    (IG Trial 2)     order INSIDE -> CUT -> THREE. Defence view (camera behind the basket, yaw 180),
                                           zone-responsibility areas, 'PINNED' tags, consequence stamps, short slow replays.
Plays = the corrected V00 plays tactical/plays/tsfw3-{cut,three,inside}.json (validator 3/3 PASS, shared decision point).
  python3 tactical/episodes/_gen-tsfw4.py --v 01|02|03 --out props.json [--words w.json] [--voice v] [--music m]
"""
import argparse, importlib.util, json, os

D = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("g00", os.path.join(D, "_gen-tsfw-v00.py"))
G = importlib.util.module_from_spec(_s)
_s.loader.exec_module(G)
V1 = G.V1
VD4 = os.path.join(D, "tsfw", "v4")
PLAYS, PEND, M, EV, DP, SPOT = G.PLAYS, G.PEND, G.M, G.EV, G.DP, G.SPOT
o, r3, inv, ttl, chip, mk, route, cov, space, glow, lock, stag, orb, key = (G.o, G.r3, G.inv, G.ttl, G.chip, G.mk, G.route, G.cov,
                                                                           G.space, G.glow, G.lock, G.stag, G.orb, G.key)
ripple, focus, punch, flash, reads, area, relax, gate, line_words = G.ripple, G.focus, G.punch, G.flash, G.reads, G.area, G.relax, G.gate, G.line_words
SpaceReveal = G.SpaceReveal
GOLD, WHITE, RED, GREEN = G.GOLD, G.WHITE, G.RED, G.GREEN
APPROACH = G.APPROACH
Mc, Ms, Mi, C0 = M["C"], M["S"], M["I"], M["C"]
Ec, Es, Ei = EV["C"], EV["S"], EV["I"]
follow = G.follow
pin = lambda p, text, fr, to, tone="gold", size=40: {"type": "pin", "player": p, "text": text, "tone": tone, "from": r3(fr), "to": r3(to), "size": size}
freeze = lambda fr, to, label="": {"type": "freeze", "label": label, "from": r3(fr), "to": r3(to)}
stamp = lambda text, fr, to, y=600, tone="gold": {"type": "stamp", "text": text, "tone": tone, "y": y, "from": r3(fr), "to": r3(to)}
counter = lambda steps, fr, to, y=230: {"type": "counter", "steps": [r3(x) for x in steps], "total": 3, "y": y, "from": r3(fr), "to": r3(to)}
scrim = lambda fr, to, op=0.45: {"type": "scrim", "opacity": op, "from": r3(fr), "to": r3(to)}

LINES = {
    "01": [("hook", "Two screens. Three scoring options. One IMPOSSIBLE choice."),
           ("setup", "Both screeners come up and take out the top of the zone."),
           ("turn", "Now the ball-handler turns the corner... and the defense has to pick its poison."),
           ("r1", "Low defender jumps out? The corner cuts BEHIND him. Layup."),
           ("r2", "Nobody moves? WIDE-open three."),
           ("r3a", "Middle defender steps up? The screener dives into the hole..."),
           ("r3b", "and finishes at the rim."),
           ("cta", "Three options. Which one are you taking?")],
    "02": [("hook", "You're the point guard. Can you make the right read?"),
           ("setup", "Two screens free you at the top. Now read the defense."),
           ("q1", "The defense stays home. Now what?"),
           ("a1", "Shoot it. That's a wide-open three."),
           ("q2", "The middle opens up. Where's the advantage?"),
           ("a2", "Hit the screener diving into the gap."),
           ("q3", "The low man steps up. What's your read?"),
           ("a3", "The corner cuts behind him. Easy layup."),
           ("cta", "Be honest. How many reads did you get right?")],
    "03": [("hook", "How are you supposed to defend this?"),
           ("pin", "Two screens hit both top defenders at the same time. They can't help."),
           ("choose", "Now the back of the zone has to choose."),
           ("c1", "Leave the middle... and the screener dives into the gap."),
           ("c2", "Step up... and you give up the cut behind you."),
           ("c3", "Stay home... and you give up the three."),
           ("cost", "Every answer costs you something."),
           ("cta", "So how would you defend this without giving up an easy bucket?")],
}
ENV = {"01": "cinema", "02": "game", "03": "cinema"}


class Edit:
    """shot list builder shared by the three versions (same contract as the V3/V00 generators)"""

    def __init__(self, words, lines, tail):
        self.W = line_words(words, lines)
        self.lines = lines
        self.t_end = r3(self.W[lines[-1][0]][-1]["end"] + tail)
        order = [k for k, _ in lines]
        f30 = lambda x: round(round(x * 30) / 30, 4)
        self.cuts = {order[0]: 0.0}
        for k in order[1:]:
            self.cuts[k] = f30(self.W[k][0]["start"] - 0.1)
        self.dur = {k: r3((self.cuts[order[i + 1]] if i + 1 < len(order) else self.t_end) - self.cuts[k]) for i, k in enumerate(order)}
        self.shots, self.sfx = [], []

    def w(self, line, i, end=False):
        """absolute time of word i of a line (start, or end)"""
        return self.W[line][i]["end" if end else "start"]

    def wi(self, line, text, k=0, end=False):
        n = [i for i, x in enumerate(self.W[line]) if x["text"].strip(".,!?").lower().startswith(text.lower())]
        return self.w(line, n[k], end)

    def put(self, sid, name, at, dd, play, rm, cam, ov3=(), screen=(), tabs=None, tabs_y=228):
        rm = relax([[r3(a), r3(b)] for a, b in rm], dd)
        G.check_speed(rm, sid)
        assert all(0 <= b <= PEND[play] for _, b in rm), (sid, rm)
        screen = list(screen)
        if tabs is not None:
            screen.append(reads(tabs, 0.0, dd + 0.05, y=tabs_y))
        self.shots.append({"id": sid, "name": name, "at": r3(at), "play": play, "remap": rm, "camera": cam, "ov3": list(ov3),
                           "screen": screen, "_dur": r3(dd)})
        return rm

    def last(self):
        return self.shots[-1]

    def to_shot(self, rm):
        return lambda et_: inv(rm, min(max(et_, min(b for _, b in rm)), max(b for _, b in rm)))

    def finish(self, ep_id, title, voice, music, env, words, tabs_mode=True):
        TABS = ["CUT", "THREE", "INSIDE"]
        if tabs_mode:
            revealed, allr = 0, []
            for sh in self.shots:
                new = []
                for it in sh["screen"]:
                    if it.get("type") != "reads":
                        new.append(it)
                        continue
                    labels_order = it.get("_order", TABS)
                    cuts_ = [it["from"]] + [a for a, n in it["keys"] if it["from"] < a < it["to"] and (3 if n == 99 else n + 1) > revealed] + [it["to"]]
                    for a, b in zip(cuts_, cuts_[1:]):
                        for k, n in it["keys"]:
                            if k <= a + 1e-6 and n >= 0:
                                revealed = max(revealed, 3 if n == 99 else n + 1)
                        sg = {**{x: y for x, y in it.items() if x != "_order"}, "from": r3(a), "to": r3(b),
                              "labels": labels_order[:revealed] + ["?"] * (3 - revealed)}
                        new.append(sg)
                        allr.append(sg)
                sh["screen"] = new
            if allr:
                allr[0]["fadeIn"] = True
                allr[-1]["fadeOut"] = True
        for sh in self.shots:
            dd = sh.pop("_dur")
            for k in ("ov3", "screen"):
                sh[k] = [{**x, "from": r3(max(0.0, x["from"])), "to": r3(min(x["to"], dd))} for x in sh[k] if min(x["to"], dd) > max(0.0, x["from"])]
        for a, b in zip(self.shots, self.shots[1:]):
            assert b["at"] >= a["at"], (a["id"], b["id"])
        ep = {"id": ep_id, "title": title, "fps": 30, "voice": voice, "tail": r3(self.t_end - words[-1]["end"]), "autoSfx": False, "pinV2": True,
              "env": env, "athleteRenderer": "v33", "words": words, "subtitleGroups": G.sub_groups(self.lines), "subtitleBlock": True,
              "subtitleCommas": True, "subtitleY": 1420, "subtitleStyle": "white", "keywords": [], "gradeBottom": 0.3, "shots": self.shots, "plays": PLAYS}
        if music:
            ep["music"] = {"src": music, "volume": 1}
        return {"episode": ep}, {"duration": self.t_end, "cuts": self.cuts, "dur": self.dur, "shots": [[s["id"], s["at"]] for s in self.shots],
                                 "sfx": [[k, r3(t)] for k, t in sorted(self.sfx, key=lambda x: x[1])]}

    def rewind(self, sid, at, frm_play, frm_t, to_t, cam, d=0.3, tabs=None):
        self.sfx.append(("rewind", at))
        return self.put(sid, "REWIND to the common decision point", at, d, frm_play, [[0, min(PEND[frm_play], frm_t)], [d, to_t]], [key(0, cam)], [],
                        [{"type": "rewind", "from": 0.0, "to": r3(d + 0.02)}], tabs=tabs)


T1Y = 340   # V01 titles sit under the reads tabs (y 228)
# ------------------------------------------------------------------------------------------------------------- cameras
CAM_HOT_CUT = follow("O3", 6.2, 64, -28, 46, 1.0, 0.5)        # V01 flash 1: the cutter's finish, low and close
CAM_HOT_SHOT = follow("O1", 5.6, 70, 40, 46, 1.6, 0.6)        # V01 flash 2: behind the shooter
CAM_HOT_RIM = follow("O5", 6.4, 70, 18, 46, 2.1, 0.6)         # V01 flash 3: rim camera
CAM_SCREENS = orb([0.2, 5.4], 10.6, 52, 0, 50)                 # V01 both screens, tight
CAM_SCREENS2 = orb([-0.4, 5.8], 12.4, 54, -4, 50)
CAM_CORNER = orb([-1.6, 5.8], 15.2, 57, -6, 50)                # V01 the corner is turned
CAM_POISON = orb([-2.0, 4.6], 12.6, 55, -8, 50)                # V01 controlled zoom on the two deciders
CAM_Z1 = orb([-3.6, 3.3], 10.8, 54, -12, 50)                   # V01 zoom on the space behind X3
CAM_Z1F = orb([-2.2, 2.8], 10.2, 52, -18, 50)
CAM_Z2 = orb([-3.6, 6.4], 11.6, 55, -16, 50)                   # V01 zoom on the shooting window
CAM_Z3 = orb([-1.2, 4.4], 11.8, 56, -4, 50)                    # V01 zoom on the paint
CAM_CTA = follow("O5", 8.6, 62, -45, 48, 1.9, 0.6)             # V01 final: the dive finish from the other side

# V02 point-guard POV (camera behind O1 looking at the rim). yaw = direction rim -> O1 (engine coords)
POV0 = follow("O1", 4.6, 66, -28, 52, 1.55, 0.35)
POV1 = follow("O1", 4.8, 66, 12, 52, 1.55, 0.35)
POV_SPOT = follow("O1", 4.9, 65, 34, 52, 1.55, 0.4)            # O1 on his spot: the whole right side of the zone ahead
POV_HIGH = orb([-0.6, 5.0], 13.6, 46, -6, 50)                  # the 'map' view (high, steep): screens + all deciders
POV_A2 = orb([-1.4, 4.2], 13.2, 50, -24, 50)                   # lob answer
POV_A3 = orb([-2.8, 3.4], 12.4, 50, -26, 50)                   # cut answer
POV_CTA = orb([0.6, 6.4], 19.5, 40, 0, 50)

# V03 defence view: from BEHIND THE BASELINE on the diagonal (yaw ~145 / ~215) so the backboard and the stanchion stay at the side
# of the frame (yaw 180 put the glass and the pad in front of the action: rejected in the stills QC)
DEF0 = orb([0.8, 5.6], 15.0, 50, 144, 50)                       # hook: wide, X4 / X5 backs in the foreground
DEF0B = orb([0.6, 5.2], 12.6, 50, 146, 50)
DEF1 = orb([-0.6, 5.4], 13.0, 52, 214, 50)                      # both screens hit the top defenders
DEF_BACK = orb([-0.6, 4.8], 12.6, 50, 216, 50)                  # the back of the zone (X3 / X5 / X4)
DEF_IN = orb([-0.4, 3.8], 10.6, 48, 212, 50)                    # the middle / the dive
DEF_CUT = orb([-1.6, 3.0], 10.8, 28, 196, 50)                   # the baseline behind X3: steep, over the glass
DEF_SHOT = follow("O1", 7.0, 70, 210, 44, 1.6, 0.6)            # the shooter facing the camera
DEF_REPLAY = orb([-2.2, 3.0], 8.4, 48, 146, 46)                 # slow replay angle
DEF_CTA = orb([0.0, 5.6], 14.5, 34, 180, 50)                    # steep map from behind: the whole zone and its holes


# ================================================================================================================ V01
def build01(E):
    W, cuts, dur = E.W, E.cuts, E.dur
    sfx = E.sfx
    # 1 HOOK: three flash-forwards = 'three scoring options', the third is held on 'IMPOSSIBLE choice'
    t_three = E.wi("hook", "three") - 0.06
    t_one = E.wi("hook", "one") - 0.06
    d1 = r3(round(t_three * 30) / 30)
    d2 = r3(round((t_one - t_three) * 30) / 30)
    d3 = r3(dur["hook"] - d1 - d2)
    e1 = o(Mc["catch2"]) - 0.35
    rm = E.put("hook_cut", "HOOK flash 1: the baseline cut finish, frame 0 already in motion", 0.0, d1, "C",
               [[0, e1], [d1, min(PEND["C"], e1 + d1)]], [key(0, CAM_HOT_CUT)], [mk("O3", 0, d1)], [chip("OPTION 1", 0.0, d1, "gold", 300, 66)])
    tm = E.to_shot(rm)(o(Mc["make"]))
    if tm < d1:
        E.last()["ov3"].append(glow(tm, d1 + 0.1))
    sfx.append(("hook", 0.0))
    e2 = o(Ms["shot"]) - 0.2
    rm = E.put("hook_three", "HOOK flash 2: the open three from behind the shooter", d1, d2, "S",
               [[0, e2], [d2, min(PEND["S"], e2 + d2 * 1.15)]], [key(0, CAM_HOT_SHOT)], [], [chip("OPTION 2", 0.0, d2, "gold", 300, 66)])
    sfx.append(("whoosh", d1))
    e3 = o(Mi["catch2"]) - 0.25
    rm = E.put("hook_rim", "HOOK flash 3: the dive finish at the rim (slow-motion on 'IMPOSSIBLE')", d1 + d2, d3, "I",
               [[0, e3], [d3, min(PEND["I"], e3 + d3 * 0.55)]], [key(0, CAM_HOT_RIM)], [], [chip("OPTION 3", 0.0, d3, "gold", 300, 66)])
    tm = E.to_shot(rm)(min(o(Mi["make"]), rm[-1][1]))
    E.last()["ov3"].append(glow(min(tm, d3 - 0.2), d3 + 0.1))
    E.last()["screen"] += [flash(max(0.0, min(tm, d3 - 0.25) - 0.05), 0.24), punch(max(0.0, min(tm, d3 - 0.25) - 0.05), 0.04)]
    sfx += [("whoosh", d1 + d2), ("hit", d1 + d2 + min(tm, d3 - 0.25))]

    # 2 SETUP: both screens at once (tight), routes, pulses on the same beat, X1 / X2 pinned
    d = dur["setup"]
    t_top = E.wi("setup", "top") - cuts["setup"]
    rm = E.put("setup", "BOTH SCREENS at once: the screeners come up together and pin the top of the zone", cuts["setup"], d, "C",
               [[0, o(APPROACH) + 0.35], [t_top, o(C0["screens"])], [d, o(C0["screens"]) + 0.25]],
               [key(0, CAM_SCREENS2), key(t_top, CAM_SCREENS, "inOut")], [], [], tabs=[[0.0, -1]])
    sh = E.to_shot(rm)
    tp = sh(o(C0["screens"]))
    E.last()["ov3"] += [route("O2", o(APPROACH), o(1.85), 0.0, tp + 0.4, GOLD, 0.15), route("O5", o(APPROACH), o(1.85), 0.0, tp + 0.4, GOLD, 0.15),
                        ripple("O2", tp - 0.05, tp + 0.6), ripple("O5", tp - 0.05, tp + 0.6),
                        lock("X1", tp, d + 0.1, RED, 0.85), lock("X2", tp, d + 0.1, RED, 0.85)]
    E.last()["screen"] += [punch(tp - 0.03, 0.035), chip("2 SCREENS", tp - 0.05, d, "gold", T1Y, 62)]
    sfx.append(("screen", cuts["setup"] + tp - 0.03))

    # 3 TURN THE CORNER + PICK YOUR POISON: real speed to the decision point, then a 0.6 s hold with the two deciders
    d = dur["turn"]
    t_corner = E.wi("turn", "corner", end=True) - cuts["turn"]
    t_poison = E.wi("turn", "poison") - cuts["turn"]
    t_dp = min(t_corner + 0.6, t_poison - 0.4)
    rm = E.put("turn", "O1 turns the corner over both screens; the defense must choose (X3 / X5 lit), controlled zoom", cuts["turn"], d, "C",
               [[0, o(C0["screens"]) + 0.25], [t_dp, o(DP)], [d, o(DP) + 0.04]],
               [key(0, CAM_CORNER), key(t_dp, CAM_POISON, "inOut")],
               [mk("O1", 0.0, t_dp), route("O1", o(C0["drive"]), o(C0["arrive"]), 0.0, t_dp, GOLD, 0.14),
                lock("X3", t_dp - 0.15, d + 0.1, GOLD, 0.95), lock("X5", t_dp - 0.05, d + 0.1, GOLD, 0.95),
                pin("X3", "?", t_dp, d + 0.05), pin("X5", "?", t_dp + 0.1, d + 0.05)],
               [freeze(t_dp + 0.05, d + 0.05, "")], tabs=[[0.0, -1]])
    sfx += [("tick", cuts["turn"] + t_dp - 0.15), ("tick", cuts["turn"] + t_dp - 0.05)]

    # 4 READ 1: low defender jumps out (red trigger) -> zoom on the space -> cut -> layup
    at = cuts["r1"]
    d = dur["r1"]
    t_out = E.wi("r1", "out") - at
    t_cuts = E.wi("r1", "cuts") - at
    t_lay = E.wi("r1", "layup") - at
    rm = E.put("r1", "READ 1: X3 jumps out (red) -> the space behind him -> O3 cuts -> layup", at, d, "C",
               [[0, o(DP)], [t_out, o(Ec["X3 steps up"] + 0.2)], [t_cuts, o(Ec["O3 cuts"] + 0.15)], [t_lay, o(Mc["catch2"]) + 0.25],
                [d, min(PEND["C"], o(Mc["make"]) + 0.3)]],
               [key(0, CAM_POISON), key(t_out + 0.2, CAM_Z1, "inOut"), key(t_lay - 0.1, CAM_Z1F, "inOut")], [], [], tabs=[[0.0, -1]])
    sh = E.to_shot(rm)
    ev = {"DEFENDER_HELP_COMMIT": o(Ec["X3 steps up"]), "BASELINE_CUT_START": o(Ec["O3 cuts"]), "PASSING_LANE_OPEN": o(Mc["rel"] - 0.15),
          "HIGH_LOW_PASS_RELEASE": o(Mc["rel"]), "CUTTER_CATCH": o(Mc["catch2"])}
    sr = SpaceReveal(os.path.join(G.VD, "tsfw3-cut.frames.json"), ev, helper="X3", cutter="O3", passer="O1")
    tmk = sh(o(Mc["make"]))
    E.last()["ov3"] += [lock("X3", 0.0, max(0.3, sh(sr.t_on)), RED, 0.95)] + sr.items(sh) + [glow(tmk, d + 0.1)]
    E.last()["screen"] += [chip("CUT BEHIND", max(0.1, t_cuts - 0.1), sh(o(Mc["catch2"])) + 0.3, "gold", T1Y, 58), punch(tmk - 0.03, 0.03)]
    E.last()["screen"][[i for i, x in enumerate(E.last()["screen"]) if x["type"] == "reads"][0]]["keys"] = [[0.0, -1], [r3(tmk + 0.1), 0]]
    gate("C", "x3_out", rm, t_out, d)
    sfx += [("threat", at + t_out), ("reveal", at + sh(sr.t_space)), ("hit", at + tmk)]

    # 5 READ 2: nobody moves -> fast rewind -> both deciders white -> zoom on the window -> shot from behind -> swish
    at = cuts["r2"]
    d = dur["r2"]
    E.rewind("r2_rw", at, "C", min(PEND["C"], o(Mc["make"]) + 0.3), o(DP) - 0.25, CAM_Z1F, tabs=[[0.0, -1]])
    t_moves = E.wi("r2", "moves") - at - 0.3
    t_wide = E.wi("r2", "wide") - at - 0.3
    d_a = max(t_wide + 0.45, 1.0)
    rm = E.put("r2", "READ 2: X3 / X5 stay home (white) -> the shooting window", at + 0.3, d_a, "S",
               [[0, o(DP) - 0.25], [d_a, o(Ms["shot"])]], [key(0, CAM_POISON), key(d_a, CAM_Z2, "inOut")],
               [lock("X3", max(0.05, t_moves - 0.3), d_a + 0.1, WHITE, 0.9), lock("X5", max(0.1, t_moves - 0.2), d_a + 0.1, WHITE, 0.9),
                {"type": "shotWindow", "shooter": "O1", "t0": r3(o(Ms["shot"] - 1.0)), "t1": r3(o(Ms["shot"])), "defender": "X2",
                 "from": r3(max(0.0, t_wide - 0.6)), "to": r3(d_a + 0.1)}, space(SPOT, max(0.0, t_wide - 0.5), d_a + 0.1, 1.35, GREEN)],
               [chip("OPEN THREE", max(0.05, t_wide - 0.2), d_a + 0.2, "gold", T1Y, 58)], tabs=[[0.0, -1]])
    gate("S", "o1_open", rm, 0.0, d_a)
    d_b = d - 0.3 - d_a
    rm = E.put("r2_shot", "READ 2: release from behind the shooter, swish", at + 0.3 + d_a, d_b, "S",
               [[0, o(Ms["shot"])], [d_b, min(PEND["S"], max(o(Ms["make"]) + 0.25, o(Ms["shot"]) + d_b))]], [key(0, CAM_HOT_SHOT)], [], [], tabs=[[0.0, -1]])
    tm2 = E.to_shot(rm)(min(o(Ms["make"]), rm[-1][1]))
    E.last()["ov3"].append(glow(tm2, d_b + 0.1))
    E.last()["screen"] += [flash(max(0.0, tm2 - 0.05), 0.16)]
    E.last()["screen"][[i for i, x in enumerate(E.last()["screen"]) if x["type"] == "reads"][0]]["keys"] = [[0.0, -1], [r3(min(d_b - 0.05, tm2 + 0.1)), 1]]
    sfx += [("reveal", at + 0.3 + max(0.0, t_wide - 0.5)), ("hit", at + 0.3 + d_a + tm2)]

    # 6 READ 3: middle defender steps up (red) -> paint zoom -> dive -> slow lob -> rim camera (strongest payoff)
    at = cuts["r3a"]
    d = dur["r3a"]
    E.rewind("r3_rw", at, "S", min(PEND["S"], o(Ms["make"]) + 0.25), o(DP) - 0.25, CAM_HOT_SHOT, tabs=[[0.0, -1]])
    t_up = E.wi("r3a", "up") - at - 0.3
    t_dives = E.wi("r3a", "dives") - at - 0.3
    dd = d - 0.3
    rm = E.put("r3", "READ 3: X5 steps up (red) -> the paint opens -> O5 dives -> lob", at + 0.3, dd, "I",
               [[0, o(DP) - 0.25], [t_up, o(Ei["X5 steps out"]) + 0.1], [t_dives, max(o(Ei["X5 steps out"]) + 0.2, o(Ei["O5 dives"]) + 0.25)],
                [dd, o(Mi["rel"]) + 0.1]],
               [key(0, CAM_POISON), key(t_up + 0.1, CAM_Z3, "inOut")], [], [], tabs=[[0.0, -1]])
    sh = E.to_shot(rm)
    ev = {"DEFENDER_HELP_COMMIT": o(Ei["X5 steps out"]), "BASELINE_CUT_START": o(Ei["O5 dives"]), "PASSING_LANE_OPEN": o(Mi["rel"] - 0.15),
          "HIGH_LOW_PASS_RELEASE": o(Mi["rel"]), "CUTTER_CATCH": o(Mi["catch2"])}
    sr = SpaceReveal(os.path.join(G.VD, "tsfw3-inside.frames.json"), ev, helper="X5", cutter="O5", passer="O1", min_clear=1.2)
    E.last()["ov3"] += [lock("X5", 0.0, max(0.3, sh(sr.t_on)) + 0.3, RED, 0.95), area("X5", max(0.0, t_up - 0.2), dd + 0.1)] + \
        [x for x in sr.items(sh, show_ring=False) if x["to"] > x["from"]]
    E.last()["screen"] += [chip("DIVE", max(0.05, t_dives - 0.05), dd + 0.4, "gold", T1Y, 58)]
    sfx += [("threat", at + 0.3 + t_up), ("reveal", at + 0.3 + sh(sr.t_space))]
    gate("I", "middle_open", rm, t_dives, dd)
    at = cuts["r3b"]
    d = dur["r3b"]
    e0 = o(Mi["rel"]) + 0.1
    rm = E.put("r3_fin", "READ 3 FINISH: slow lob into the rim camera, catch, finish (flash + punch)", at, d, "I",
               [[0, e0], [d, min(PEND["I"], max(o(Mi["make"]) + 0.3, e0 + d * 0.62))]], [key(0, CAM_HOT_RIM)], [], [])
    tm3 = E.to_shot(rm)(min(o(Mi["make"]), rm[-1][1]))
    E.last()["ov3"].append(glow(tm3, d + 0.1))
    E.last()["screen"] += [flash(max(0.0, tm3 - 0.05), 0.3), punch(max(0.0, tm3 - 0.05), 0.045)]
    sfx.append(("final", at + tm3))

    # 7 CTA over the most satisfying finish again, other side, slow; tabs complete
    d = dur["cta"]
    e0 = o(Mi["catch2"]) - 0.2
    E.put("cta", "CTA: 'Which one are you taking?' over the dive finish from the other side (slow)", cuts["cta"], d, "I",
          [[0, e0], [d, min(PEND["I"], e0 + d * 0.45)]], [key(0, CAM_CTA)], [glow(0.0, d)], [scrim(0.0, d + 0.1, 0.22), {**G.big(["WHICH ONE", "ARE YOU TAKING?"], [1], 0.9, d, 600, 96), "noOut": False}], tabs=[[0.0, 99]])
    return E


# ================================================================================================================ V02
def build02(E):
    W, cuts, dur, sfx = E.W, E.cuts, E.dur, E.sfx
    CNT = []          # absolute times the READ counter ticks

    # 1 HOOK: POV behind O1, already dribbling while the screeners come up; 'YOU' tag on O1
    d = dur["hook"]
    E.put("hook", "HOOK: point-guard POV, frame 0 in motion (O1 dribbling, screeners coming up)", 0.0, d, "C",
          [[0, o(APPROACH) - 0.4], [d, o(APPROACH) - 0.4 + d * 0.85]], [key(0, POV0), key(d, POV1, "inOut")],
          [mk("O1", 0, d + 0.1)], [chip("YOU = #1", 0.0, d + 0.05, "gold", 340, 66)])  # a fixed chip: a pin beside O1 flipped sides in the POV camera
    sfx.append(("hook", 0.0))
    p_h = o(APPROACH) - 0.4 + d * 0.85

    # 2 SETUP: the 'map' (high, steep): both screens free you, then the defense to read (X3 / X5 / X4 rings)
    d = dur["setup"]
    t_free = E.wi("setup", "free") - cuts["setup"]
    t_read = E.wi("setup", "read") - cuts["setup"]
    rm = E.put("setup", "SETUP: high map view: the two screens free O1, the defense to read is lit", cuts["setup"], d, "C",
               [[0, p_h], [t_read, o(C0["arrive"]) - 0.6], [d, o(DP) - 0.25]], [key(0, POV_HIGH), key(d, POV_SPOT, "inOut")], [], [])
    sh = E.to_shot(rm)
    tp = sh(max(o(C0["screens"]), p_h + 0.01))
    E.last()["ov3"] += [ripple("O2", tp, tp + 0.6, WHITE), ripple("O5", tp + 0.1, tp + 0.7, WHITE), mk("O1", 0, d + 0.1),
                        lock("X3", t_read, d + 0.1, WHITE, 0.9), lock("X5", t_read + 0.12, d + 0.1, WHITE, 0.9)]
    E.last()["screen"] += [counter([], max(0.0, t_read - 0.1), d + 0.1)]
    sfx += [("screen", cuts["setup"] + tp), ("tick", cuts["setup"] + t_read)]

    def question(sid, line, play, e0, e_trig, trig_word, who, label, tone=WHITE, cam0=POV_SPOT, cam1=POV_SPOT, extra=()):
        """the question beat: play to the defensive reaction, freeze on the last word, YOUR READ? corners"""
        at = cuts[line]
        d = dur[line]
        t_trig = E.wi(line, trig_word) - at
        t_q = E.W[line][-1]["end"] - at
        rm = E.put(sid, f"QUESTION {line}: the defense reacts, freeze before the answer", at, d, play,
                   [[0, e0], [max(t_trig, 0.3), e_trig], [min(t_q, d - 0.05), e_trig + 0.12], [d, e_trig + 0.12]],
                   [key(0, cam0), key(min(t_q, d - 0.05), cam1, "inOut")],
                   [lock(p, max(0.05, t_trig - 0.35), d + 0.1, tone, 0.95) for p in who] + list(extra),
                   [freeze(min(t_q - 0.25, d - 0.5), d + 0.05, "YOUR READ?"), counter(CNT, 0.0, d + 0.1),
                    {**G.big([label], [0], max(0.1, t_trig - 0.1), d, 340, 84), "noOut": False}])
        sfx.append(("freeze", at + min(t_q - 0.25, d - 0.5)))
        return rm

    def answer_cnt(t):
        CNT.append(t)

    # 3 Q1 the defense stays home (THREE first)
    rm = question("q1", "q1", "S", o(DP) - 0.25, o(DP) + 0.35, "home", ["X3", "X5"], "STAYS HOME")
    # 4 A1: shoot it -> POV over the shoulder = the shooter's own view
    at, d = cuts["a1"], dur["a1"]
    t_shoot = E.wi("a1", "shoot") - at
    rm = E.put("a1", "ANSWER 1: shoot it, from the shooter's own view; swish", at, d, "S",
               [[0, o(DP) + 0.47], [max(0.35, t_shoot + 0.25), o(Ms["shot"])], [d, min(PEND["S"], max(o(Ms["make"]) + 0.25, o(Ms["shot"]) + d - t_shoot))]],
               [key(0, POV_SPOT), key(d, follow("O1", 4.4, 70, 34, 50, 1.9, 0.4), "inOut")],
               [space(SPOT, 0.0, max(0.4, t_shoot + 0.25), 1.35, GREEN)], [counter(CNT, 0.0, d + 0.1)])
    tm = E.to_shot(rm)(min(o(Ms["make"]), rm[-1][1]))
    E.last()["ov3"].append(glow(tm, d + 0.1))
    E.last()["screen"] += [flash(max(0.0, tm - 0.05), 0.18), chip("OPEN THREE  ✓", max(0.0, tm - 0.1), d, "gold", 340, 64)]
    answer_cnt(at + tm)
    sfx += [("answer", at + tm), ("hit", at + tm)]

    # 5 Q2 the middle opens up (INSIDE second): rewind (deep whoosh) is the cut itself
    rm = question("q2", "q2", "I", o(DP) - 0.25, o(Ei["X5 steps out"]) + 0.45, "middle", ["X5"], "THE MIDDLE OPENS", RED,
                  extra=[area("X5", 0.3, 9)])
    E.last()["screen"].insert(0, {"type": "rewind", "from": 0.0, "to": 0.32})
    sfx.append(("rewind", cuts["q2"]))
    # 6 A2: hit the screener diving into the gap
    at, d = cuts["a2"], dur["a2"]
    t_dive = E.wi("a2", "diving") - at
    e0 = o(Ei["X5 steps out"]) + 0.57
    rm = E.put("a2", "ANSWER 2: O5 dives into the gap (route), lob, finish", at, d, "I",
               [[0, e0], [max(0.4, t_dive), max(e0 + 0.3, o(Ei["O5 dives"]) + 0.5)], [d, min(PEND["I"], o(Mi["make"]) + 0.25)]],
               [key(0, POV_SPOT), key(max(0.4, t_dive), POV_A2, "inOut")],
               [route("O5", o(Ei["O5 dives"]), o(Mi["catch2"]), 0.0, d, GOLD, 0.15), lock("X5", 0.0, 0.6, RED, 0.9)], [counter(CNT, 0.0, d + 0.1)])
    tm = E.to_shot(rm)(min(o(Mi["make"]), rm[-1][1]))
    E.last()["ov3"].append(glow(tm, d + 0.1))
    E.last()["screen"] += [flash(max(0.0, tm - 0.05), 0.2), chip("THE DIVE  ✓", max(0.0, tm - 0.1), d, "gold", 340, 64)]
    answer_cnt(at + tm)
    sfx += [("answer", at + tm), ("hit", at + tm)]

    # 7 Q3 the low man steps up (CUT last)
    rm = question("q3", "q3", "C", o(DP) - 0.25, o(Ec["X3 steps up"]) + 0.5, "steps", ["X3"], "THE LOW MAN STEPS UP", RED)
    E.last()["screen"].insert(0, {"type": "rewind", "from": 0.0, "to": 0.32})
    sfx.append(("rewind", cuts["q3"]))
    # 8 A3: corner cuts behind him
    at, d = cuts["a3"], dur["a3"]
    t_cut = E.wi("a3", "cuts") - at
    e0 = o(Ec["X3 steps up"]) + 0.62
    rm = E.put("a3", "ANSWER 3: O3 cuts behind X3, bounce pass, layup", at, d, "C",
               [[0, e0], [max(0.35, t_cut), max(e0 + 0.2, o(Ec["O3 cuts"]) + 0.4)], [d, min(PEND["C"], o(Mc["make"]) + 0.25)]],
               [key(0, POV_SPOT), key(max(0.35, t_cut), POV_A3, "inOut")],
               [route("O3", o(Ec["O3 cuts"]), o(Mc["catch2"]), 0.0, d, GOLD, 0.15), lock("X3", 0.0, 0.6, RED, 0.9)], [counter(CNT, 0.0, d + 0.1)])
    tm = E.to_shot(rm)(min(o(Mc["make"]), rm[-1][1]))
    E.last()["ov3"].append(glow(tm, d + 0.1))
    E.last()["screen"] += [flash(max(0.0, tm - 0.05), 0.2), chip("THE CUT  ✓", max(0.0, tm - 0.1), d, "gold", 340, 64)]
    answer_cnt(at + tm)
    sfx += [("answer", at + tm), ("hit", at + tm)]

    # 9 CTA: be honest -> big '?/3' over the map replay
    d = dur["cta"]
    E.put("cta", "CTA: 'How many reads did you get right?' over the high map replay", cuts["cta"], d, "C",
          [[0, o(1.4)], [d, o(1.4) + d * 0.6]], [key(0, POV_CTA)], [],
          [scrim(0.0, d + 0.1, 0.4), counter(CNT, 0.0, d + 0.1), {**G.big(["?/3"], [0], 0.3, d, 640, 220), "noOut": False}])
    # the counter steps are shared by reference: fill the absolute times into every counter as shot-local times
    for sh_ in E.shots:
        for it in sh_["screen"]:
            if it.get("type") == "counter":
                it["steps"] = [r3(t - sh_["at"]) for t in CNT]
    return E


# ================================================================================================================ V03
def build03(E):
    W, cuts, dur, sfx = E.W, E.cuts, E.dur, E.sfx
    ZONE_ALL = ["X1", "X2", "X3", "X4", "X5"]

    # 1 HOOK: defence view from the baseline corner, the zone's areas on the floor, screeners coming up toward the top
    d = dur["hook"]
    rm = E.put("hook", "HOOK: defence view (baseline corner), the 2-1-2 areas, the screeners already moving", 0.0, d, "C",
               [[0, o(APPROACH) + 0.1], [d, o(APPROACH) + 0.1 + d * 0.9]], [key(0, DEF0), key(d, DEF0B, "inOut")],
               [cov(0.0, d + 0.1, mode="active", only=ZONE_ALL, active=["X1", "X2"], base=o(DP))],
               [{**stamp("YOU'RE THE DEFENSE", 0.0, d + 0.02, 330, "white"), "instant": True}])
    sfx.append(("hook", 0.0))
    p_h = o(APPROACH) + 0.1 + d * 0.9

    # 2 PIN: both screens land on the top defenders at the same time -> PINNED
    d = dur["pin"]
    t_same = E.wi("pin", "same") - cuts["pin"]
    t_help = E.wi("pin", "help") - cuts["pin"]
    rm = E.put("pin", "PINNED: the two screens land together, X1 / X2 cannot help", cuts["pin"], d, "C",
               [[0, p_h], [t_same, o(C0["screens"])], [d, o(C0["drive"]) + 0.55]], [key(0, DEF1), key(t_same, DEF1), key(d, DEF_BACK, "inOut")], [], [])
    tp = E.to_shot(rm)(o(C0["screens"]))
    E.last()["ov3"] += [stag("O2", "X1", 1, "SCREEN", o(1.95), tp - 0.05, d + 0.1, (1.3, 0.6)), stag("O5", "X2", 2, "SCREEN", o(1.95), tp - 0.05, d + 0.1, (-1.4, 0.7)),
                        lock("X1", tp, d + 0.1, RED, 0.9), lock("X2", tp, d + 0.1, RED, 0.9),
                        pin("X1", "PINNED", tp + 0.15, d + 0.1, "red", 36), pin("X2", "PINNED", tp + 0.25, d + 0.1, "red", 36),
                        cov(0.0, d + 0.1, mode="active", only=["X1", "X2"], active=["X1", "X2"], base=o(DP))]
    E.last()["screen"] += [punch(tp - 0.03, 0.03)]
    sfx += [("screen", cuts["pin"] + tp - 0.03), ("tick", cuts["pin"] + t_help)]

    # 3 CHOOSE: the back of the zone (X3 / X5) has to decide; their areas light up; DP hold
    d = dur["choose"]
    t_choose = E.wi("choose", "choose") - cuts["choose"]
    rm = E.put("choose", "THE BACK OF THE ZONE MUST CHOOSE: X3 / X5 areas lit, decision point hold", cuts["choose"], d, "C",
               [[0, o(C0["drive"]) + 0.55], [max(0.5, t_choose), o(DP)], [d, o(DP) + 0.04]], [key(0, DEF_BACK), key(d, DEF_BACK)],
               [cov(0.0, d + 0.1, mode="active", only=["X3", "X5", "X4"], active=["X3", "X5"], base=o(DP)),
                lock("X3", 0.2, d + 0.1, GOLD, 0.95), lock("X5", 0.3, d + 0.1, GOLD, 0.95), pin("X3", "?", max(0.3, t_choose - 0.2), d + 0.1), pin("X5", "?", max(0.4, t_choose - 0.1), d + 0.1)],
               [])
    sfx.append(("tick", cuts["choose"] + max(0.3, t_choose - 0.2)))

    def choice(line, sid, play, trig, ev_trig, cam_a, cam_b, after_word, extra_ov, stamp_text, make_t, catch_t, replay_cam=None):
        at, d = cuts[line], dur[line]
        t_trig = E.wi(line, trig) - at
        t_after = E.wi(line, after_word) - at
        rw = 0.0 if line == "c1" else 0.3
        if rw:
            prev = E.shots[-1]
            E.rewind(f"{sid}_rw", at, prev["play"], prev["remap"][-1][1], o(DP) - 0.2, cam_a)
        dd = d - rw
        rm = E.put(sid, f"CHOICE {line}: {stamp_text}", at + rw, dd, play,
                   [[0, o(DP) - 0.2], [max(0.3, t_trig - rw), ev_trig], [max(0.6, t_after - rw), ev_trig + 0.45], [dd, min(PEND[play], make_t + 0.3)]],
                   [key(0, cam_a), key(max(0.6, t_after - rw), cam_b, "inOut")], list(extra_ov), [])
        sh = E.to_shot(rm)
        tm = sh(min(make_t, rm[-1][1]))
        E.last()["ov3"].append(glow(tm, dd + 0.1))
        E.last()["screen"] += [stamp(stamp_text, max(0.0, tm - 0.05), dd + 0.05, 560, "gold")]
        E.sfx.extend([("threat", at + max(0.3, t_trig)), ("hit", at + rw + tm)])
        return rm, at + rw, sh

    # 4 C1 leave the middle -> dive (no rewind: the decision point hold cuts straight into it)
    rm, a0, sh = choice("c1", "c1", "I", "leave", o(Ei["X5 steps out"]) + 0.15, DEF_BACK, DEF_IN, "screener",
                        [lock("X5", 0.0, 1.6, RED, 0.95), cov(0.0, 2.6, mode="active", only=["X5"], active=["X5"], vulnerable=["X5"], base=o(DP)),
                         route("O5", o(Ei["O5 dives"]), o(Mi["catch2"]), 0.6, 9, GOLD, 0.15)], "GIVES UP THE DIVE", o(Mi["make"]), o(Mi["catch2"]))
    # 5 C2 step up -> cut behind (+ a 0.9 s slow replay of the catch from the baseline)
    rm, a0, sh = choice("c2", "c2", "C", "step", o(Ec["X3 steps up"]) + 0.2, DEF_BACK, DEF_CUT, "cut",
                        [lock("X3", 0.0, 1.8, RED, 0.95), cov(0.0, 2.8, mode="active", only=["X3"], active=["X3"], vulnerable=["X3"], base=o(DP)),
                         route("O3", o(Ec["O3 cuts"]), o(Mc["catch2"]), 0.5, 9, GOLD, 0.15)], "GIVES UP THE CUT", o(Mc["make"]), o(Mc["catch2"]))
    # 6 C3 stay home -> three (the shooter faces the camera)
    rm, a0, sh = choice("c3", "c3", "S", "stay", o(DP) + 0.6, DEF_BACK, DEF_SHOT, "give",
                        [lock("X3", 0.0, 2.0, WHITE, 0.9), lock("X5", 0.0, 2.0, WHITE, 0.9), space(SPOT, 0.5, 2.4, 1.35, GREEN)],
                        "GIVES UP THE THREE", o(Ms["make"]), o(Ms["shot"]))

    # 7 COST: three 0.55 s slow replays (cut / dive / three) with red X stamps = every answer costs something
    d = dur["cost"]
    seg = d / 3
    for n, (pl, et_, cam, txt) in enumerate([("I", o(Mi["make"]) - 0.35, DEF_IN, "DIVE"), ("C", o(Mc["make"]) - 0.35, DEF_REPLAY, "CUT"),
                                             ("S", o(Ms["make"]) - 0.35, DEF_SHOT, "THREE")]):
        E.put(f"cost_{n}", f"COST {n + 1}/3: slow replay, {txt}", cuts["cost"] + n * seg, seg, pl, [[0, et_], [seg, min(PEND[pl], et_ + seg * 0.5)]],
              [key(0, cam)], [glow(0.0, seg)], [stamp("✕ " + txt, 0.0, seg + 0.02, 560, "white")])
        sfx.append(("tick", cuts["cost"] + n * seg))

    # 8 CTA: back to the decision point from the defence view, X3 / X5 / both screens frozen, the question
    d = dur["cta"]
    E.put("cta", "CTA: the decision point frozen from the defence view, how would you defend it?", cuts["cta"], d, "C",
          [[0, o(DP) - 0.5], [0.6, o(DP)], [d, o(DP) + 0.02]], [key(0, DEF_CTA)],
          [cov(0.0, d + 0.1, mode="active", only=ZONE_ALL, active=["X3", "X5"], base=o(DP)), lock("X3", 0.3, d, GOLD, 0.9), lock("X5", 0.3, d, GOLD, 0.9),
           lock("X1", 0.3, d, RED, 0.8), lock("X2", 0.3, d, RED, 0.8)],
          [freeze(0.6, d + 0.05, ""), scrim(0.0, d + 0.1, 0.22), {**G.big(["YOUR", "DEFENSE?"], [1], 0.7, d, 560, 112), "noOut": False}])
    return E


BUILD = {"01": build01, "02": build02, "03": build03}
TITLE = {"01": "TWO SCREENS. THREE OPTIONS. ONE IMPOSSIBLE CHOICE.", "02": "YOU'RE THE POINT GUARD. MAKE THE RIGHT READ.",
         "03": "HOW ARE YOU SUPPOSED TO DEFEND THIS?"}
TAIL = {"01": 1.3, "02": 1.6, "03": 1.4}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--v", required=True, choices=list(BUILD))
    ap.add_argument("--out", required=True)
    ap.add_argument("--words")
    ap.add_argument("--voice")
    ap.add_argument("--music")
    a = ap.parse_args()
    words = json.load(open(a.words or os.path.join(VD4, f"v{a.v}.words.json")))
    E = Edit(words, LINES[a.v], TAIL[a.v])
    BUILD[a.v](E)
    props, meta = E.finish(f"e2a-two-screens-v{a.v}", TITLE[a.v], a.voice or f"tsfw4/v{a.v}/voice.wav", a.music, ENV[a.v], words, tabs_mode=a.v == "01")
    json.dump(props, open(a.out, "w"))
    print(json.dumps(meta, indent=0))
