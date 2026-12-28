#!/usr/bin/env python3
"""E2A Basketball IQ: 2-1-2 ZONE ROTATIONS (owner master brief 2026-12-05 00:07Z). V1.

Recreates the CHOREOGRAPHY (not the look) of the owner's 11.13 s reference "WhatsApp Video 2026-12-05 at 00.54.43.mp4"
(third-party overhead diagram "DEFENSE 2-1-2 ZONE"). Every defender spot below comes from the frame-by-frame tracking of
that file (episodes/zone212rot/analysis/reference-tracks.json, 669 frames): ten ball movements, five defenders, no
offensive movement, no dribble, no shot, no cut, no screen.

Coordinate transform (one, fixed): source pixels (basket on the right) -> repo axes
    x = (412.5 - py) / 30      (source UPPER side -> x > 0)
    y = (386.3 - px) / 30      (source basket at px 339 -> y = 1.575)
30 px = 1 m was measured on the source lane width (4.9 m) and three-point radius (6.75 m).
The source diagram puts the five attackers ~1.5-2 m beyond the arc (O4/O5 even outside the sideline); they are pulled in
to real spots just outside the arc, on the same angle from the rim. Closeout spots are set 1.0-1.2 m in front of the
receiver (source distance kept on the same line). Everything else is the source position.

Offence (source green, verified in frame 0, O5 partly behind the app's save icon): O1 top, O2 upper wing, O3 lower wing,
O4 upper corner, O5 lower corner. Defence (source orange): X1 / X2 top, X3 middle, X5 upper block, X4 lower block.

Ball sequence (source): O1>O2>O4>O2>O1>O3>O5 >>O2 (skip) >O4 >>O3 (skip) >O1. Ten passes.

  python3 tactical/specs/_gen-zone212rot.py [--timing tactical/episodes/zone212rot/timing.json]
      -> tactical/plays/zone212rot.json + tactical/zone212rot/E2A_212_RotationEvents.json
"""
import argparse, json, math, os, sys
from importlib import import_module

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
sys.path.insert(0, D)
H = import_module("_gen-horns-roll-pop")
Mover = H.Mover
import _e2a_locomotion as LOC  # noqa: E402

R4 = lambda v: round(v, 4)
r3 = lambda v: round(v, 3)
RIM = (0.0, 1.575)
DEF = ["X1", "X2", "X3", "X4", "X5"]
OFF = ["O1", "O2", "O3", "O4", "O5"]

SRC = ("Choreography recreated from the owner's reference (third-party overhead diagram, 11.13 s, 669 frames) by frame "
       "tracking; no frame, graphic, logo, font, audio or styling of it is used.")

# ------------------------------------------------------------------ offence: real spots on the source angles
OS = {"O1": (0.3, 8.9), "O2": (5.7, 6.9), "O3": (-5.6, 7.0), "O4": (6.85, 1.3), "O5": (-6.85, 1.3)}


def front(o, d):
    """spot d metres in front of attacker o, on the line to the rim"""
    x, y = OS[o]
    dx, dy = RIM[0] - x, RIM[1] - y
    n = math.hypot(dx, dy)
    return (r3(x + dx / n * d), r3(y + dy / n * d))


# ------------------------------------------------------------------ defence: one spot table per ball position (source)
# key = phase name; value = spots of the five defenders once the ball is caught there. Source values in the comments
# (repo axes, from analysis/reference-phases.json).
SP = {
    # ball O1 (start / end)        src X1(0.73,7.41) X2(-3.25,6.37) X3(0.12,4.32) X4(-2.45,1.44) X5(2.68,1.42)
    "BASE": {"X1": front("O1", 1.25), "X2": (-3.0, 6.4), "X3": (0.1, 4.35), "X4": (-2.4, 1.5), "X5": (2.6, 1.5)},
    # ball O2 (upper wing)         src X1(5.07,5.76) X2(0.30,6.91) X3(0.41,3.92) X4(-2.45,1.43) X5(3.14,1.35)
    "W_UP": {"X1": front("O2", 1.1), "X2": (0.3, 6.8), "X3": (0.45, 4.0), "X4": (-2.4, 1.5), "X5": (3.1, 1.45)},
    # ball O4 (upper corner)       src X1(5.07,5.76) X2(0.15,4.86) X3(2.40,1.14) X4(-2.45,1.43) X5(6.25,0.92)
    "C_UP": {"X1": (4.75, 5.75), "X2": (0.15, 4.85), "X3": (2.35, 1.3), "X4": (-2.35, 1.5), "X5": front("O4", 1.05)},
    # ball back to O2              src X1(5.07,5.76) X2(0.21,5.80) X3(2.18,1.57) X5(5.81,0.96) -> X3/X5 recover late
    "W_UP2": {"X1": front("O2", 1.1), "X2": (0.25, 6.2), "X3": (0.4, 4.0), "X4": (-2.4, 1.5), "X5": (3.0, 1.45)},
    # ball O1 after the reversal   src X1(4.22,5.93) X2(-0.56,7.28) X3(0.23,4.57) X4(-2.50,1.48) X5(2.61,1.33)
    "TOP2": {"X1": (3.4, 6.3), "X2": front("O1", 1.25), "X3": (0.2, 4.5), "X4": (-2.45, 1.5), "X5": (2.6, 1.45)},
    # ball O3 (lower wing)         src X1(-0.03,6.42) X2(-4.28,5.91) X3(-0.21,3.46) X4(-3.02,1.41) X5(2.60,1.34)
    "W_LOW": {"X1": (0.0, 6.4), "X2": front("O3", 1.1), "X3": (-0.3, 3.7), "X4": (-2.9, 1.5), "X5": (2.55, 1.45)},
    # ball O5 (lower corner)       src X1(0.43,4.87) X2(-3.80,5.62) X3(-2.42,1.65) X4(-6.14,1.07) X5(2.61,1.33)
    "C_LOW": {"X1": (0.4, 4.9), "X2": (-3.9, 5.75), "X3": (-2.4, 1.4), "X4": front("O5", 1.05), "X5": (2.55, 1.45)},
    # skip to O2                   src X1(5.32,6.11) X2(0.17,6.54) X3(0.14,3.51) X4(-2.41,1.57) X5(3.00,1.28)
    "W_UP3": {"X1": front("O2", 1.1), "X2": (0.2, 6.5), "X3": (0.15, 3.7), "X4": (-2.4, 1.55), "X5": (3.0, 1.4)},
    # ball O4 again                src X1(5.08,6.16) X2(-0.06,4.65) X3(2.32,1.49) X4(-2.36,1.52) X5(6.13,0.88)
    "C_UP2": {"X1": (4.8, 5.85), "X2": (0.0, 4.75), "X3": (2.3, 1.35), "X4": (-2.35, 1.5), "X5": front("O4", 1.05)},
    # skip to O3                   src X1(0.24,7.20) X2(-4.26,6.27) X3(-0.71,3.96) X4(-2.82,1.39) X5(2.17,1.30)
    "W_LOW2": {"X1": (0.25, 7.1), "X2": front("O3", 1.1), "X3": (-0.7, 4.0), "X4": (-2.8, 1.5), "X5": (2.2, 1.45)},
}
SP["BASE2"] = dict(SP["BASE"])

# (passer, receiver, phase after the catch, on-ball defender, style, flight s, source release/catch s, narration hint)
PASSES = [
    ("O1", "O2", "W_UP", "X1", "chest", 0.55, 0.62, 1.10, "wing: nearest guard steps out, the other protects the middle"),
    ("O2", "O4", "C_UP", "X5", "chest", 0.55, 1.52, 1.93, "corner: the low defender closes out, the back line shifts"),
    ("O4", "O2", "W_UP2", "X1", "chest", 0.55, 2.43, 2.82, "back out: X1 stays on the wing, X3 / X5 recover"),
    ("O2", "O1", "TOP2", "X2", "chest", 0.55, 3.33, 3.75, "reversal to the top: X2 steps up, X1 recovers"),
    ("O1", "O3", "W_LOW", "X2", "chest", 0.55, 4.27, 4.65, "other wing: X2 steps out, X1 protects the middle"),
    ("O3", "O5", "C_LOW", "X4", "chest", 0.55, 5.17, 5.52, "other corner: X4 closes out, X3 to the block"),
    ("O5", "O2", "W_UP3", "X1", "overhead", 0.85, 6.00, 6.55, "skip: all five shift across"),
    ("O2", "O4", "C_UP2", "X5", "chest", 0.55, 6.93, 7.35, "corner again: X5 closes out"),
    ("O4", "O3", "W_LOW2", "X2", "overhead", 0.9, 7.77, 8.35, "skip back: X2 closes out, all five shift"),
    ("O3", "O1", "BASE2", "X1", "chest", 0.55, 8.73, 9.15, "back to the top: the 2-1-2 is set again"),
]
# default release times (engine s); a voice fit can override them with --timing
REL = [0.5, 1.75, 2.95, 4.05, 5.15, 7.3, 9.95, 11.6, 13.0, 14.9]
TAIL = 1.35
# defenders whose recovery the source shows LATE (they start after the catch, not on the release)
LATE_START = {2: {"X3": 0.25, "X5": 0.3}}


# Long moves (closeouts and rotations >= 2.2 m): BURST profile instead of the symmetric minimum-jerk of
# _e2a_locomotion (which needs ~1.9 s for a 4.9 m closeout: too slow for this reel). Velocity = raised-cosine ramp up
# (first steps), cruise, raised-cosine braking (chop steps). Peak accel = vmax*pi/(2*Tup).
BURST = {"closeout": (5.8, 0.72, 0.55), "run": (5.4, 0.7, 0.6)}   # vmax m/s, ramp-up s, braking s


def burst_curve(kind, L):
    vmax, tu, td = BURST[kind]
    if L < vmax * (tu + td) / 2:
        k = math.sqrt(2 * L / (vmax * (tu + td)))
        vmax, tu, td = vmax * k, tu * k, td * k
    tc = max(0.0, (L - vmax * (tu + td) / 2) / vmax)
    Tm = tu + tc + td

    def s(t):
        if t <= tu:
            return vmax / 2 * (t - tu / math.pi * math.sin(math.pi * t / tu))
        s1 = vmax * tu / 2
        if t <= tu + tc:
            return s1 + vmax * (t - tu)
        x = t - tu - tc
        return s1 + vmax * tc + vmax / 2 * (x + td / math.pi * math.sin(math.pi * x / td))
    return Tm, s, vmax, vmax * math.pi / 2 / tu


class MJ(Mover):
    def mj(self, t0, pts, kind, T=None):
        if kind in BURST and kind != "adjust":
            return self.burst(t0, pts, kind)
        return self.mj0(t0, pts, kind, T)

    def burst(self, t0, pts, kind):
        assert t0 >= self.t - 1e-9
        if t0 > self.t + 1e-9:
            self.wp.append([R4(t0), R4(self.pos[0]), R4(self.pos[1])])
        path = H.catmull([self.pos] + list(pts))
        Sx = H.arclen(path)
        L = Sx[-1]
        Tm, sf, vpk, apk = burst_curve(kind, L)
        n = max(2, int(round(Tm / 0.04)))
        for i in range(1, n + 1):
            p = H.at_s(path, Sx, min(L, sf(Tm * i / n)))
            self.wp.append([R4(t0 + Tm * i / n), R4(p[0]), R4(p[1])])
        self.pos, self.t = tuple(pts[-1]), t0 + Tm
        MOVES.append({"pid": self.name, "kind": kind, "profile": "burst", "t0": r3(t0), "t1": r3(t0 + Tm), "L": r3(L), "peak": round(vpk, 2), "peak_acc": round(apk, 1)})
        return self.t

    def mj0(self, t0, pts, kind, T=None):
        assert t0 >= self.t - 1e-9 and self.v == 0, (t0, self.t)
        if t0 > self.t + 1e-9:
            self.wp.append([R4(t0), R4(self.pos[0]), R4(self.pos[1])])
        path = H.catmull([self.pos] + list(pts))
        Sx = H.arclen(path)
        L = Sx[-1]
        Tm = LOC.duration(kind, L, T)
        n = max(2, int(round(Tm / 0.04)))
        for i in range(1, n + 1):
            u = i / n
            p = H.at_s(path, Sx, L * LOC.ease(kind, u))
            self.wp.append([R4(t0 + Tm * u), R4(p[0]), R4(p[1])])
        self.pos, self.t = tuple(pts[-1]), t0 + Tm
        MOVES.append({"pid": self.name, "kind": kind, "t0": r3(t0), "t1": r3(t0 + Tm), "L": r3(L), "peak": round(LOC.peak_speed(kind, L, Tm), 2)})
        return self.t


MOVES, LATE = [], {}


def kind_for(pid, L, onball):
    if L < 0.08:
        return None
    if onball and L >= 1.5:
        return "closeout"
    if L < 0.7:
        return "adjust"
    if L < 2.2:
        return "shuffle"
    return "run"


def build(rel, end_min=0.0):
    m = {}
    for k in OFF:
        m[k] = MJ(OS[k]); m[k].name = k
    for k in DEF:
        m[k] = MJ(SP["BASE"][k]); m[k].name = k
    ball, events, cur = [], [], "O1"
    t_prev = 0.0
    for i, (a, b, ph, onb, style, fl, s0, s1, hint) in enumerate(PASSES):
        t0 = rel[i]
        t1 = r3(t0 + fl)
        ball.append({"type": "hold", "player": a, "from": r3(t_prev), "to": r3(t0)})
        ev = {"type": "pass", "from": a, "to": b, "t0": r3(t0), "t1": t1, "style": style, "eyes": 0.3}
        if style == "overhead":
            ev["arc"] = 2.9
        ball.append(ev)
        moves = {}
        for pid in DEF:
            tgt = SP[ph][pid]
            L = math.hypot(tgt[0] - m[pid].pos[0], tgt[1] - m[pid].pos[1])
            kd = kind_for(pid, L, pid == onb)
            if not kd:
                continue
            start = t0 + LOC.reaction(pid, i + 1)
            if pid in LATE_START.get(i, {}):
                start = t1 + LATE_START[i][pid]
            if start < m[pid].t + 0.04:
                LATE[f"{i + 1}:{pid}"] = r3(m[pid].t + 0.04 - start)
                start = m[pid].t + 0.04
            t_end = m[pid].mj(start, [tgt], kd)
            moves[pid] = {"kind": kd, "start": r3(start), "end": r3(t_end), "from": None, "to": list(tgt), "L": r3(L)}
        support = [p for p in DEF if p != onb and p in moves and moves[p]["L"] >= 0.5]
        events.append({"event_id": f"E{i + 1:02d}", "source_release_s": s0, "source_catch_s": s1,
                       "production_release_s": r3(t0), "production_catch_s": t1,
                       "ball_origin": a, "ball_destination": b, "pass_style": style, "ball_owner_before": a, "ball_owner_after": b,
                       "phase_after_catch": ph, "active_defender": onb, "supporting_defenders": support,
                       "defender_moves": moves, "note": hint})
        t_prev = t1
        cur = b
    END = r3(max(t_prev + TAIL, end_min))
    ball.append({"type": "hold", "player": cur, "from": r3(t_prev), "to": END})
    for p in m.values():
        p.hold(END)
    return m, ball, events, END


def actions(ball, events, END):
    """offence: face the ball, catch-ready before each catch, face the next target before each pass.
    defence: low stance facing the ball; closeout action while closing out; stance facing his man after it."""
    acts = {k: [] for k in OFF + DEF}
    passes = [e for e in ball if e["type"] == "pass"]
    for o in OFF:
        segs, t = [], 0.0
        for p in passes:
            if p["to"] == o:
                segs.append((max(t, p["t0"] - 0.35), p["t1"] + 0.05, {"type": "catchReady", "face": p["from"]}))
            if p["from"] == o:
                segs.append((max(t, p["t0"] - 0.3), p["t0"] + 0.35, {"type": "face", "face": p["to"]}))
        segs.sort(key=lambda s: s[0])
        out, t = [], 0.0
        for a, b, d in segs:
            a = max(a, t)
            if a > t + 0.02:
                out.append({"type": "face", "from": r3(t), "to": r3(a - 0.02), "face": "ball"})
            out.append({**d, "from": r3(a), "to": r3(b)})
            t = b + 0.02
        if t < END:
            out.append({"type": "face", "from": r3(t), "to": END, "face": "ball"})
        acts[o] = out
    for x in DEF:
        segs = []
        for e in events:
            mv = e["defender_moves"].get(x)
            if mv and mv["kind"] == "closeout":
                segs.append((mv["start"] + 0.3, mv["end"], e["ball_destination"]))
        out, t = [], 0.0
        for a, b, tgt in segs:
            if a > t + 0.02:
                out.append({"type": "stance", "from": r3(t), "to": r3(a - 0.02), "face": "ball"})
            out.append({"type": "closeout", "from": r3(a), "to": r3(b), "face": tgt})
            t = b + 0.02
        out.append({"type": "stance", "from": r3(t), "to": END, "face": "ball"})
        acts[x] = out
    return acts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--timing", help="JSON {release: [10 engine seconds]} from the voice fit")
    ap.add_argument("--id", default="zone212rot", help="play id / output name (V2: zone212rot2; V1 files untouched)")
    a = ap.parse_args()
    rel, end_min = list(REL), 0.0
    if a.timing:
        tj = json.load(open(a.timing))
        rel, end_min = tj["release"], tj.get("end_min", 0.0)
    assert len(rel) == len(PASSES)
    for i in range(1, len(rel)):
        assert rel[i] > rel[i - 1] + PASSES[i - 1][5] + 0.45, ("hold too short before pass", i + 1)
    m, ball, events, END = build(rel, end_min)
    acts = actions(ball, events, END)
    for mv in MOVES:
        print("  %(pid)-3s %(kind)-9s %(t0)6.2f -> %(t1)6.2f  L %(L).2f m  peak %(peak).2f m/s" % mv)
    print("late starts:", LATE)
    marks = {"start": 0.0, "end": END}
    for e in events:
        marks[f"p{e['event_id'][1:]}"] = e["production_release_s"]
        marks[f"c{e['event_id'][1:]}"] = e["production_catch_s"]
    players = [{"id": o, "team": "O", "role": r} for o, r in zip(OFF, ["Top", "Upper wing", "Lower wing", "Upper corner", "Lower corner"])] + \
              [{"id": x, "team": "X", "role": r} for x, r in zip(DEF, ["Top guard (upper side)", "Top guard (lower side)", "Middle", "Low (lower side)", "Low (upper side)"])]
    playd = {"id": a.id, "title": "E2A 2-1-2 zone rotations %s (reference choreography)" % ("V1" if a.id == "zone212rot" else a.id), "duration": END,
             "concept": "zone-defense-212", "kitSet": "iq", "source": SRC,
             "squareUp": True, "catchV2": 2, "handBallClear": True, "v33": "compile", "realism": 3, "v4": True, "loco5": True, "calmArms": True,
             "motionTune": {"capLeg": 0.93}, "lookChain": True,
             "zone": {"type": "2-1-2", "side": "defence"}, "canonical": f"tactical/{a.id}/E2A_212_RotationEvents.json",
             "players": players, "tracks": {pid: p.wp for pid, p in m.items()}, "ball": ball, "actions": acts,
             "claims": [], "screens": [], "marks": marks,
             "coords": {"system": "repo (engine)", "source_to_engine": "x=(412.5-py)/30, y=(386.3-px)/30", "basket": [0, 1.575]},
             "notes": ["Generated by tactical/specs/_gen-zone212rot.py."]}
    json.dump(playd, open(os.path.join(T, "tactical", "plays", a.id + ".json"), "w"), indent=1)
    os.makedirs(os.path.join(T, "tactical", a.id), exist_ok=True)
    can = {"id": "E2A_212_RotationEvents", "version": "V1" if a.id == "zone212rot" else "V2", "brief": "owner master brief 2026-12-05 00:07Z",
           "reference": {"file": "WhatsApp Video 2026-12-05 at 00.54.43.mp4", "duration_s": 11.133, "fps": 60, "frames": 669,
                         "size": [384, 848]},
           "transform": playd["coords"], "offence_spots": OS, "defence_spots": SP, "duration": END,
           "events": events, "moves": MOVES, "late_starts": LATE}
    json.dump(can, open(os.path.join(T, "tactical", a.id, "E2A_212_RotationEvents.json"), "w"), indent=1)
    print("built", a.id, END, "s")


if __name__ == "__main__":
    main()
