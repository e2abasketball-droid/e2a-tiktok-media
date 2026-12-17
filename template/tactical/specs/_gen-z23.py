#!/usr/bin/env python3
"""E2A BASKETBALL - HOW THE 2-3 ZONE REALLY WORKS (owner brief 2026-12-07 00:08Z). Play generator.

Recreates the CHOREOGRAPHY (not the look) of the owner's 11.8 s reference "WhatsApp Video 2026-12-07 at 00.55.51.mp4"
(third-party overhead diagram "DEFENSE 2-3 ZONE", analysed only, never reused). Every defender spot below comes from the
frame-by-frame tracking of that file (tools/reference/diagram_tracker.py + ball detector, 703 frames at 60 fps; table in
tactical/z23/E2A_Z23_ReferenceTable.json): eleven passes, five static attackers, no dribble, no cut, no screen, no shot.

Transform (one, fixed). Tracker frame u = m from the baseline, v = m lateral (+ = UPPER side of the reference picture), at
31 px/m. The diagram is not to scale (its arc, lane and FT line disagree): one scale about the rim brings the arc to FIBA:
    x = 0.90 * v           (reference UPPER side -> engine +x -> LEFT of the final 9:16 frame: O3/O5 on the left)
    y = 1.575 + 0.87 * (u - 1.575)
Corner attackers are clamped inside the court (|x| <= 6.85).

Offence (reference green): O1 top, O3 upper wing (-> LEFT), O2 lower wing (-> RIGHT), O5 upper corner (LEFT), O4 lower corner
(RIGHT). Defence (reference red): X1 top left, X2 top right, X3 back left, X4 back right, X5 back middle.

Ball (reference, verified): O1>O3>O5>O3>O1>O2>O4>O3>O2>O5>O4>O1. Production timing is human (voice fitted, --timing).

  python3 tactical/specs/_gen-z23.py [--timing T.json]     -> tactical/plays/z23-main.json + z23-wrong.json + z23/*.json
"""
import argparse, json, math, os, sys
from importlib import import_module

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
sys.path.insert(0, D)
H = import_module("_gen-horns-roll-pop")
R4 = lambda v: round(v, 4)
r3 = lambda v: round(v, 3)
RIM = (0.0, 1.575)
DEF = ["X1", "X2", "X3", "X4", "X5"]
OFF = ["O1", "O2", "O3", "O4", "O5"]
SRC = ("Choreography recreated from the owner's reference (third-party overhead diagram 'DEFENSE 2-3 ZONE', 11.8 s, analysed "
       "frame by frame); no frame, graphic, logo, font, audio or styling of it is used.")


def tf(v, u):
    return (r3(0.90 * v), r3(1.575 + 0.87 * (u - 1.575)))


# ------------------------------------------------------------------ reference table (tracker, at the end of each hold)
# holder: (v, u) of X1..X5 just before the next release (tracking 'phases.json', 2026-12-07)
REF = {
    "BASE":  {"X1": (2.3, 7.2), "X2": (-1.8, 7.2), "X3": (4.6, 2.8), "X4": (-4.3, 2.8), "X5": (0.1, 3.5)},
    "O3":    {"X1": (4.1, 6.3), "X2": (0.0, 6.5), "X3": (5.0, 2.4), "X4": (-2.7, 2.6), "X5": (1.6, 2.9)},
    "O5":    {"X1": (4.2, 6.3), "X2": (0.1, 6.5), "X3": (5.7, 1.8), "X4": (-2.2, 2.3), "X5": (2.0, 2.1)},
    "O3b":   {"X1": (4.7, 6.5), "X2": (0.0, 6.5), "X3": (5.2, 1.8), "X4": (-2.4, 2.3), "X5": (1.6, 2.5)},
    "O1b":   {"X1": (1.9, 7.2), "X2": (-2.1, 7.1), "X3": (4.3, 2.6), "X4": (-4.8, 2.5), "X5": (-0.1, 3.2)},
    "O2":    {"X1": (0.1, 6.6), "X2": (-4.0, 6.7), "X3": (2.3, 2.1), "X4": (-5.4, 2.1), "X5": (-1.7, 2.4)},
    "O4":    {"X1": (0.2, 6.4), "X2": (-3.3, 6.3), "X3": (1.5, 1.8), "X4": (-5.9, 1.7), "X5": (-2.5, 1.9)},
    "O3c":   {"X1": (4.7, 6.4), "X2": (0.0, 6.7), "X3": (5.3, 2.0), "X4": (-2.9, 2.0), "X5": (1.2, 3.1)},
    "O2b":   {"X1": (0.3, 6.5), "X2": (-4.0, 6.4), "X3": (3.1, 1.9), "X4": (-4.5, 1.9), "X5": (-1.0, 2.8)},
    "O5b":   {"X1": (4.0, 6.5), "X2": (0.0, 6.5), "X3": (6.5, 1.6), "X4": (-2.5, 1.8), "X5": (2.4, 2.7)},
    "O4b":   {"X1": (0.1, 6.6), "X2": (-4.2, 6.5), "X3": (2.6, 1.3), "X4": (-6.2, 1.4), "X5": (-2.1, 2.4)},
}
REF["BASE2"] = REF["BASE"]
OREF = {"O1": (0.01, 11.13), "O2": (-4.61, 8.53), "O3": (5.21, 7.85), "O4": (-7.85, 2.2), "O5": (7.84, 1.78)}
OS = {}
for k, (v, u) in OREF.items():
    x, y = tf(v, u)
    OS[k] = (max(-6.85, min(6.85, x)), y)
# symmetric, real wing spots just outside the arc on the reference angles
OS["O1"] = (0.0, 9.45)


def spot(ph, x):
    p = tf(*REF[ph][x])
    # never closer than 1.5 m to an attacker (no contact, no overlap of the two bodies)
    for o in OFF:
        q = OS[o]
        d = math.hypot(p[0] - q[0], p[1] - q[1])
        lim = 1.8 if o in ('O4', 'O5') else 1.5
        if d < lim:
            k = lim / max(d, 1e-6)
            p = (r3(q[0] + (p[0] - q[0]) * k), r3(q[1] + (p[1] - q[1]) * k))
    # X5 never leaves the lane area (inside protection, never to the arc)
    if x == "X5":
        p = (max(-2.4, min(2.4, p[0])), max(1.6, min(3.6, p[1])))
    return p


SP = {ph: {x: spot(ph, x) for x in DEF} for ph in REF}

# (passer, receiver, phase after the catch, active defender (ring), style, flight s)
PASSES = [
    ("O1", "O3", "O3", "X1", "chest", 0.62),
    ("O3", "O5", "O5", "X3", "chest", 0.58),
    ("O5", "O3", "O3b", "X1", "chest", 0.58),
    ("O3", "O1", "O1b", None, "chest", 0.62),
    ("O1", "O2", "O2", "X2", "chest", 0.62),
    ("O2", "O4", "O4", "X4", "chest", 0.58),
    ("O4", "O3", "O3c", "X1", "overhead", 0.95),   # skip across the zone (lob over, not through the paint)
    ("O3", "O2", "O2b", "X2", "overhead", 0.9),    # long reversal over the top
    ("O2", "O5", "O5b", "X3", "overhead", 1.0),    # cross-court skip
    ("O5", "O4", "O4b", "X4", "overhead", 1.15),   # corner to corner
    ("O4", "O1", "BASE2", None, "overhead", 0.95),
]
# default release times (play s): replaced by the voice fit (--timing)
REL = [3.0, 9.6, 14.9, 16.3, 17.9, 19.4, 22.0, 23.35, 24.7, 26.15, 27.75]
TAIL = 4.2
BURST = {"closeout": (5.6, 0.62, 0.55), "run": (5.4, 0.6, 0.55)}   # vmax m/s, ramp-up s, braking s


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
    return Tm, s, vmax


def mj_dur(kind, L):
    # minimum-jerk adjust / shuffle: peak speed = 1.875 L / T, capped ~2.9 m/s for a defensive slide
    return max(0.5, 0.45 + 0.28 * L) if kind == "adjust" else max(0.75, 1.875 * L / 2.9)


MOVES, LATE = [], {}


class MJ(H.Mover):
    def go(self, t0, pts, kind):
        assert t0 >= self.t - 1e-9
        if t0 > self.t + 1e-9:
            self.wp.append([R4(t0), R4(self.pos[0]), R4(self.pos[1])])
        path = H.catmull([self.pos] + list(pts))
        Sx = H.arclen(path)
        L = Sx[-1]
        if kind in BURST:
            Tm, sf, vpk = burst_curve(kind, L)
        else:
            Tm = mj_dur(kind, L)
            sf = lambda t, Tm=Tm: L * (lambda u: 10 * u ** 3 - 15 * u ** 4 + 6 * u ** 5)(min(1.0, t / Tm))
            vpk = 1.875 * L / Tm
        n = max(2, int(round(Tm / 0.04)))
        for i in range(1, n + 1):
            p = H.at_s(path, Sx, min(L, sf(Tm * i / n)))
            self.wp.append([R4(t0 + Tm * i / n), R4(p[0]), R4(p[1])])
        self.pos, self.t = tuple(pts[-1]), t0 + Tm
        MOVES.append({"pid": self.name, "kind": kind, "t0": r3(t0), "t1": r3(t0 + Tm), "L": r3(L), "peak": round(vpk, 2)})
        return self.t


def kind_for(L, onball):
    if L < 0.1:
        return None
    # zone: a real closeout only for long recoveries (owner sec. 31: not every zone step is a closeout)
    if onball and L >= 2.6:
        return "closeout"
    if L < 0.75:
        return "adjust"
    if L < 2.3:
        return "shuffle"
    return "run"


# reaction after the release: the on-ball defender reads the pass first, X5 a beat later; deterministic, not robotic
REACT = {"X1": 0.1, "X2": 0.14, "X3": 0.12, "X4": 0.17, "X5": 0.2}


def build(rel, only=None, n_pass=None, end_min=0.0):
    """only = set of defenders allowed to move (the hook's WRONG version: {'X1'}); n_pass = number of passes."""
    global MOVES, LATE
    MOVES, LATE = [], {}
    m = {}
    for k in OFF:
        m[k] = MJ(OS[k]); m[k].name = k
    for k in DEF:
        m[k] = MJ(SP["BASE"][k]); m[k].name = k
    ball, events = [], []
    t_prev, cur = 0.0, "O1"
    P = PASSES[:n_pass] if n_pass else PASSES
    for i, (a, b, ph, onb, style, fl) in enumerate(P):
        t0 = rel[i]
        t1 = r3(t0 + fl)
        ball.append({"type": "hold", "player": a, "from": r3(t_prev), "to": r3(t0)})
        ev = {"type": "pass", "from": a, "to": b, "t0": r3(t0), "t1": t1, "style": style, "eyes": 0.3}
        if style == "overhead":
            ev["arc"] = 3.4 if fl < 0.97 else 3.8
        ball.append(ev)
        moves = {}
        for pid in DEF:
            if only is not None and pid not in only:
                continue
            tgt = SP[ph][pid]
            L = math.hypot(tgt[0] - m[pid].pos[0], tgt[1] - m[pid].pos[1])
            kd = kind_for(L, pid == onb)
            if not kd:
                continue
            start = t0 + REACT[pid] - (0.05 if pid == onb else 0) + (0.2 if pid == onb and style == "overhead" else 0)
            if start < m[pid].t + 0.04:
                LATE[f"{i + 1}:{pid}"] = r3(m[pid].t + 0.04 - start)
                start = m[pid].t + 0.04
            t_end = m[pid].go(start, [tgt], kd)
            moves[pid] = {"kind": kd, "start": r3(start), "end": r3(t_end), "to": list(tgt), "L": r3(L)}
        events.append({"event_id": f"E{i + 1:02d}", "release": r3(t0), "catch": t1, "from": a, "to": b, "style": style,
                       "phase_after_catch": ph, "active_defender": onb,
                       "supporting_defenders": [p for p in DEF if p != onb and p in moves], "defender_moves": moves})
        t_prev, cur = t1, b
    END = r3(max(t_prev + TAIL, end_min, max(p.t for p in m.values()) + 0.6))
    ball.append({"type": "hold", "player": cur, "from": r3(t_prev), "to": END})
    for p in m.values():
        p.hold(END)
    return m, ball, events, END


def actions(ball, events, END):
    acts = {k: [] for k in OFF + DEF}
    passes = [e for e in ball if e["type"] == "pass"]
    for o in OFF:
        segs = []
        for p in passes:
            if p["to"] == o:
                segs.append((p["t0"] - 0.35, p["t1"] + 0.05, {"type": "catchReady", "face": p["from"]}))
            if p["from"] == o:
                segs.append((p["t0"] - 0.3, p["t0"] + 0.3, {"type": "face", "face": p["to"]}))
        segs.sort(key=lambda s: s[0])
        out, t = [], 0.0
        for a, b, d in segs:
            a = max(a, t)
            if b <= a + 0.05:
                continue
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
                segs.append((mv["start"] + 0.3, mv["end"], e["to"]))
        out, t = [], 0.0
        for a, b, tgt in segs:
            if b <= a + 0.05:
                continue
            if a > t + 0.02:
                out.append({"type": "stance", "from": r3(t), "to": r3(a - 0.02), "face": "ball"})
            out.append({"type": "closeout", "from": r3(a), "to": r3(b), "face": tgt})
            t = b + 0.02
        out.append({"type": "stance", "from": r3(t), "to": END, "face": "ball"})
        acts[x] = out
    return acts


def write(pid, title, m, ball, events, END, extra=None):
    acts = actions(ball, events, END)
    marks = {"start": 0.0, "end": END}
    for e in events:
        marks[f"p{e['event_id'][1:]}"] = e["release"]
        marks[f"c{e['event_id'][1:]}"] = e["catch"]
    players = [{"id": o, "team": "O", "role": r} for o, r in zip(OFF, ["Top", "Right wing", "Left wing", "Right corner", "Left corner"])] + \
              [{"id": x, "team": "X", "role": r} for x, r in zip(DEF, ["Top left", "Top right", "Back left", "Back right", "Back middle"])]
    playd = {"id": pid, "title": title, "duration": END, "concept": "zone-defense-23", "source": SRC,
             "turnSteps": True, "turnStepsThr": 0.42, "noCeiling": True, "calmArms": True, "courtLook": {"matte": 1.0, "logoFlip": True},
             "squareUp": True, "catchV2": 2, "handBallClear": True, "v33": "compile", "realism": 3, "v4": True,
             "motionTune": {"capLeg": 0.93}, "kitSet": "iqfull", "garment": "straps", "v33look": 2, "v33arms2": True,
             "zone": {"type": "2-3", "side": "defence"},
             "players": players, "tracks": {k: p.wp for k, p in m.items()}, "ball": ball, "actions": acts,
             "claims": [], "screens": [], "marks": marks,
             "coords": {"source_to_engine": "x = 0.90 v, y = 1.575 + 0.87 (u - 1.575)", "basket": [0, 1.575]},
             "notes": ["Generated by tactical/specs/_gen-z23.py."], **(extra or {})}
    json.dump(playd, open(os.path.join(T, "tactical", "plays", pid + ".json"), "w"), indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--timing", help="JSON {release: [11 play s], end_min}")
    a = ap.parse_args()
    rel, end_min = list(REL), 0.0
    if a.timing:
        tj = json.load(open(a.timing))
        rel, end_min = tj["release"], tj.get("end_min", 0.0)
    assert len(rel) == len(PASSES)
    for i in range(1, len(rel)):
        assert rel[i] > rel[i - 1] + PASSES[i - 1][5] + 0.4, ("hold too short before pass", i + 1)
    m, ball, events, END = build(rel, end_min=end_min)
    for mv in MOVES:
        print("  %(pid)-3s %(kind)-9s %(t0)6.2f -> %(t1)6.2f  L %(L).2f m  peak %(peak).2f m/s" % mv)
    print("late starts:", LATE)
    moves_main, late_main = list(MOVES), dict(LATE)
    write("z23-main", "E2A How the 2-3 zone really works: reference choreography (11 passes)", m, ball, events, END)
    # HOOK 'WRONG': the same first pass, only the nearest top defender moves
    rw = [0.35]
    mw, bw, ew, Ew = build(rw, only={"X1"}, n_pass=1)
    Ew = r3(max(Ew, 3.0))
    for p in mw.values():
        p.hold(Ew)
    bw[-1]["to"] = Ew
    write("z23-wrong", "E2A 2-3 zone HOOK - WRONG: only one defender moves (E2A teaching example, not in the reference)", mw, bw, ew, Ew)
    # HOOK 'RIGHT': same first pass, all five move (same timing as WRONG)
    mr, br, er, Er = build(rw, n_pass=1)
    Er = r3(max(Er, 3.0))
    for p in mr.values():
        p.hold(Er)
    br[-1]["to"] = Er
    write("z23-right", "E2A 2-3 zone HOOK - RIGHT: all five adjust (= the reference's first pass)", mr, br, er, Er)
    os.makedirs(os.path.join(T, "tactical", "z23"), exist_ok=True)
    json.dump({"id": "E2A_Z23_ReferenceTable", "brief": "owner brief 2026-12-07 00:08Z",
               "reference": {"file": "WhatsApp Video 2026-12-07 at 00.55.51.mp4", "duration_s": 11.815, "fps": 60, "size": [384, 848],
                             "ball_catches_s": {"O3": 0.63, "O5": 1.6, "O3b": 2.43, "O1b": 3.42, "O2": 4.28, "O4": 5.32, "O3c": 6.2,
                                                "O2b": 7.07, "O5b": 7.93, "O4b": 8.83, "BASE2": 9.73}},
               "transform": "x = 0.90 v, y = 1.575 + 0.87 (u - 1.575); clamp |x| <= 6.85; >= 1.25 m from any attacker; X5 inside the lane",
               "reference_defence_vu": REF, "reference_offence_vu": OREF, "offence_spots": OS, "defence_spots": SP,
               "duration": END, "events": events, "moves": moves_main, "late_starts": late_main},
              open(os.path.join(T, "tactical", "z23", "E2A_Z23_ReferenceTable.json"), "w"), indent=1)
    print("built z23-main", END, "s; z23-wrong", Ew, "; z23-right", Er)


if __name__ == "__main__":
    main()
