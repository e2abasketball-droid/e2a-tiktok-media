#!/usr/bin/env python3
"""E2A Basketball IQ: HOW TO DEFEND A 2-1-2 ZONE. V2 = complete biomechanical reconstruction (owner brief 2026-11-30
21:26Z). Same possession, same ball timeline and the same rotation rules as V1 (_gen-zone212def.py, untouched), rebuilt on
E2A_ATHLETIC_LOCOMOTION: movement-specific easing and staggered reactions (_e2a_locomotion.py), engine opt-in
`loco5` (displacement-matched footsteps, shuffle / run / closeout-chop selection, box-out and denial stances, rebound
jump, off-ball foot adjustments). V1 text follows.

ONE continuous 5v5 possession, one authoritative simulation for every camera. The DEFENCE is the subject.
Not the offence reel "How to beat a 2-1-2 zone" (_gen-zone212*.py): those plays are untouched.

Repo axes: x = -owner x (the offence's RIGHT is x < 0), basket (0, 1.575), FIBA 6.75 m arc, corner straights
|x| = 6.6 m, free-throw line y = 5.8, lane |x| <= 2.45. Owner time = engine time (no pre-roll offset: the set IS the
first 4 s of the possession, O1 dribbles at the top and the five defenders hold their spots).

Defence (owner names): X1 top LEFT, X2 top RIGHT, X3 middle (high post), X4 low LEFT, X5 low RIGHT.
Offence: O1 top, O2 right wing, O3 left wing (flashes to the high post), O4 right corner, O5 weak-side (left) baseline.

Rotation rules (one system, every phase below; see docs/DEFENSIVE-LOGIC.md of the episode):
  SET          two up (X1/X2 at the elbows-extended), one middle (X3 at the high post), two low (X4/X5 on the blocks).
  BALL WING    the top defender on that side contains the ball (X2 right); the other top defender drops to the
               middle lane / high post (X1); the middle shades to the ball side (X3); the low defender on the ball
               side gets ready for the corner (X5); the weak-side low defender protects the rim (X4).
               "One defender contains. Four defenders cover."
  BALL CORNER  the ball-side LOW defender closes out under control (X5); the middle drops in front of the ball-side
               low post (X3); the weak-side low stays at the rim (X4); the ball-side top defender sinks to the elbow and
               takes away the pass back out / the return lane (X2); the other top defender covers the high post (X1).
  HIGH POST    the middle defender (X3) owns it: a flash is denied with the body on the ball side and an arm in the
               lane; no steal is faked, the pass is simply never thrown.
  BALL TOP     one top defender steps out to the ball (X2, ball slightly right), the other recovers to his side (X1);
               the middle back to the high post, the lows back to the blocks.
  SHOT         the closest defender contests (hand up, no foul); on the release all five find a body in their area:
               back to the man, face the rim; the free defender (no crasher in his area) goes to the ball.

Everything is event-driven (tactical/specs/_e2a_states.py): every defensive state starts from a ball event plus a
reaction time >= 0.15 s, and X2 HOLDS his spot until O1_PASS_RELEASE (the V1 offence error must never come back).

  python3 tactical/specs/_gen-zone212def.py -> tactical/plays/zone212def.json + tactical/zone212def/e2a_zone212def.json
"""
import json, math, os, sys
from importlib import import_module

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
sys.path.insert(0, D)
Mover = import_module("_gen-horns-roll-pop").Mover
import _e2a_states as S  # noqa: E402
import _e2a_locomotion as LOC  # noqa: E402

SRC = ("Original E2A 5v5 possession (owner brief 'How to defend a 2-1-2 zone', 2026-11-30 19:23Z). The owner's reference "
       "video (Spanish overhead diagram, 62.7 s) was analysed for its teaching order only; no frame, graphic, narration, "
       "logo, music or animation from it is used. Rotation rules: conventional 2-1-2 ('middle defender owns the high post', "
       "'bottom defender takes the corner, middle drops to the ball-side block').")

ZONE = {"type": "2-1-2", "side": "defence",
        "areas": {"X1": "top LEFT: left elbow-extended; contains the ball on the left wing; middle lane / high post when the ball is right",
                  "X2": "top RIGHT: right elbow-extended; contains the ball on the right wing; elbow / return lane when the ball is in the right corner",
                  "X3": "MIDDLE: the high post (owner of the free-throw line); shades to the ball; front of the ball-side low post when the ball is in a corner",
                  "X4": "low LEFT: left block; rim when the ball is on the right; left corner closeout",
                  "X5": "low RIGHT: right block; right corner closeout; rim help when the ball is on the left"},
        "rules": "tactical/episodes/zone212def/docs/DEFENSIVE-LOGIC.md"}

PLAYERS = [
    {"id": "O1", "team": "O", "role": "Point guard at the top: wing entry, then the reversal, then the skip to the left wing"},
    {"id": "O2", "team": "O", "role": "Right wing: catches, swings to the corner, gets it back, reverses"},
    {"id": "O3", "team": "O", "role": "Left wing: flashes to the high post (denied), pops back out, shoots the three"},
    {"id": "O4", "team": "O", "role": "Right corner: catches, looks inside (denied), passes back out"},
    {"id": "O5", "team": "O", "role": "Big: baseline cut from the weak side to the ball-side block, then crashes the glass"},
    {"id": "X1", "team": "X", "role": "TOP LEFT: middle lane on the right side, recovery, controlled closeout + contest on the left wing"},
    {"id": "X2", "team": "X", "role": "TOP RIGHT: holds until the pass, contains the wing, elbow on the corner, steps out to the top"},
    {"id": "X3", "team": "X", "role": "MIDDLE: high post, shades the ball, fronts the ball-side low post, denies the flash"},
    {"id": "X4", "team": "X", "role": "LOW LEFT: rim on the right side, CUTTER call, ball-side block on the left, secures the rebound"},
    {"id": "X5", "team": "X", "role": "LOW RIGHT: corner closeout under control, ball-side block, HELP call at the rim, boxes out O5"},
]

R4 = lambda v: round(v, 4)
r3 = lambda v: round(v, 3)
RIM = (0.0, 1.575)

# ------------------------------------------------------------------ spots (repo axes)
O1S, O2S, O3S, O4S, O5S = (0.0, 9.35), (-5.55, 6.75), (5.55, 6.75), (-6.75, 1.35), (4.9, 0.95)
X1S, X2S, X3S, X4S, X5S = (1.65, 7.05), (-1.65, 7.05), (0.0, 5.35), (1.95, 2.45), (-1.95, 2.45)
# ball on the RIGHT wing (O2)
W = {"X2": (-4.35, 6.45), "X1": (0.45, 6.25), "X3": (-1.35, 4.85), "X5": (-2.9, 2.35), "X4": (0.55, 2.35)}
# ball in the RIGHT corner (O4)
C = {"X5": (-5.75, 1.75), "X3": (-3.05, 1.75), "X4": (-0.35, 2.25), "X2": (-3.1, 5.45), "X1": (-0.55, 5.55)}
# ball back on the RIGHT wing with O5 on the right block
W2 = {"X2": (-4.2, 6.6), "X1": (0.45, 6.3), "X3": (-1.2, 4.75), "X5": (-3.2, 1.85), "X4": (0.55, 2.35)}
# ball at the top-right slot (O1)
TOP = {"X2": (-1.15, 7.95), "X1": (1.75, 7.0), "X3": (0.0, 5.3), "X5": (-1.95, 2.45), "X4": (1.95, 2.45)}
# ball on the LEFT wing (O3)
L = {"X1": (4.05, 6.6), "X2": (-0.4, 6.3), "X3": (1.3, 4.8), "X4": (2.85, 2.35), "X5": (-0.5, 2.3)}

# ------------------------------------------------------------------ ball timeline (engine s)
# V2 timeline = the V1 timeline + two REAL-TIME holds (so the edit no longer needs V1's 0.52x opening and ~0.13x wing
# freeze): PRE s more of the set (O1 probes at the top), WHOLD s more of the ball on the right wing (O2 reads, jabs)
# + WHOLD2 s of the ball in the right corner (O4 reads the post, jabs; X5 contains, X3 fronts O5) and WHOLD3 s of the
# high-post denial (O3 sealed off at the high post before he pops out)
PRE, WHOLD, WHOLD2, WHOLD3 = 4.07, 5.67, 2.5, 1.6
HOLDS = [[0.0, PRE], [6.0, WHOLD], [8.97, WHOLD2], [11.5, WHOLD3]]   # [V1 engine time, real-time seconds inserted]
S1 = lambda t: round(t + sum(x for a, x in HOLDS if t >= a), 3)   # V1 engine time -> V2 engine time
GATHER = S1(3.72)           # O1's last dribble picked up
P1, C1 = S1(4.0), S1(4.65)  # O1 -> O2 (right wing)          O1_PASS_RELEASE / O2_CATCH
P2, C2 = S1(6.4), S1(7.0)   # O2 -> O4 (right corner)
P3, C3 = S1(9.0), S1(9.6)   # O4 -> O2 (back out)
P4, C4 = S1(12.3), S1(12.85)  # O2 -> O1 (reversal to the top)
P5, C5 = S1(14.1), S1(14.8)   # O1 -> O3 (left wing: the skip side)
SH0, SH1 = S1(15.75), S1(16.85)  # O3 three, contested, miss
SIDE = 0.3                  # the miss kicks out toward the LEFT block (seen from the shooter)
REB = S1(17.42)                # V2: X4 catches the rebound at the APEX of a two-foot jump (ball ~2.9 m), then chins it
REB_H = 0.48                # rebound jump height (m)
END = S1(19.15)
FL0, FL1_DENY = S1(9.4), S1(11.36) # O3's flash from the left wing to the high post (arrival = FL1_DENY)
CUT0 = S1(6.3)                 # O5's baseline cut starts
AMAX_X, AMAX_O = 9.0, 8.0   # peak |accel| of the minimum-jerk moves (m/s^2): hard first steps / chop-step stops


H = import_module("_gen-horns-roll-pop")


class MJ(Mover):
    """Mover with a minimum-jerk profile (s = L(10u^3 - 15u^4 + 6u^5)): zero speed AND zero acceleration at both
    ends, peak accel 5.77 L / T^2 (the Hermite ease of Mover starts with its peak accel 6 L / T^2 in the first frame)"""

    def mj(self, t0, pts, kind, T=None):
        """V2: movement-specific easing (_e2a_locomotion.KINDS): the duration is the longest of T and the kind's
        speed / acceleration limits"""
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
        KIND[len(KIND)] = (self.name, kind, round(t0, 3), round(t0 + Tm, 3), round(L, 3), round(LOC.peak_speed(kind, L, Tm), 2))
        return self.t


ARR = {}
KIND = {}
EVK = {}


LATE = {}


def go(m, pid, t0, pts, tag, kind, T=None):
    if t0 < m[pid].t + 0.04:
        # still finishing the previous move: he reacts as soon as he is set (logged, reported in the audit)
        LATE[f"{tag}:{pid}"] = round(m[pid].t + 0.04 - t0, 3)
        t0 = m[pid].t + 0.04
    t1 = m[pid].mj(t0, pts, kind, T)
    ARR[f"{tag}:{pid}"] = (round(t0, 2), round(t1, 2))
    return t1


def rx(pid, ev):
    """staggered deterministic reaction after a ball event (>= 0.15 s, different per player)"""
    EVK[ev] = EVK.get(ev, len(EVK) + 1)
    return LOC.reaction(pid, EVK[ev])


def build():
    m = {k: MJ(v) for k, v in {"O1": O1S, "O2": O2S, "O3": O3S, "O4": O4S, "O5": O5S,
                               "X1": X1S, "X2": X2S, "X3": X3S, "X4": X4S, "X5": X5S}.items()}
    for k, v in m.items():
        v.name = k
    # ---- SET: everyone holds; O2 takes a step toward the ball just before the entry
    # O1 probes at the top while the zone holds (offence realism: a live dribble, a step each way)
    go(m, "O1", 1.6, [(0.45, 9.3)], "set", "adjust")
    go(m, "O1", 4.2, [(0.0, 9.35)], "set", "adjust")
    go(m, "O2", S1(3.3), [(-5.45, 6.85)], "set", "adjust")
    # ---- 1) O1 -> O2: the zone moves while the ball is in the air (each defender on his own reaction time)
    go(m, "X2", P1 + rx("X2", "P1"), [(-3.3, 6.75), W["X2"]], "wing", "closeout")   # contains the ball: sprint, chop
    go(m, "X1", P1 + rx("X1", "P1"), [W["X1"]], "wing", "shuffle")                  # drops to the middle lane
    go(m, "X3", P1 + rx("X3", "P1"), [W["X3"]], "wing", "shuffle")                  # shades to the ball side
    go(m, "X5", P1 + rx("X5", "P1"), [W["X5"]], "wing", "shuffle")                  # ready for the corner
    go(m, "X4", P1 + rx("X4", "P1"), [W["X4"]], "wing", "shuffle")                  # weak-side rim help
    go(m, "O1", P1 + 0.5, [(-0.9, 9.2)], "wing", "jog")                              # O1 spaces to the right slot
    # ---- 2) O2 -> O4: corner rotation (on the pass)
    go(m, "X5", P2 + rx("X5", "P2"), [(-4.55, 2.0), C["X5"]], "corner", "closeout")  # controlled closeout, baseline side
    go(m, "X3", P2 + rx("X3", "P2"), [(-2.3, 3.2), C["X3"]], "corner", "run")       # drops in front of the low post
    go(m, "X4", P2 + rx("X4", "P2"), [C["X4"]], "corner", "shuffle")                 # rim (slides to the middle)
    go(m, "X2", P2 + rx("X2", "P2"), [C["X2"]], "corner", "backpedal")               # sinks to the elbow / return lane
    go(m, "X1", P2 + rx("X1", "P2"), [C["X1"]], "corner", "run")                     # covers the high post
    go(m, "O2", P2 + 0.5, [(-5.3, 7.05)], "corner", "adjust")
    go(m, "O5", CUT0, [(2.6, 0.8), (0.0, 0.7), (-2.45, 1.0)], "cut", "cut")          # baseline cut to the ball-side block
    # ---- 3) O4 -> O2: back out; the zone returns to the wing shape with O5 on the right block
    go(m, "X3", P3 + rx("X3", "P3"), [(-2.1, 3.1), W2["X3"]], "out", "run")          # back up to the middle, ball side
    go(m, "X5", P3 + rx("X5", "P3"), [(-4.6, 1.8), W2["X5"]], "out", "run")          # recovers to the ball-side block
    go(m, "X2", P3 + rx("X2", "P3"), [W2["X2"]], "out", "closeout")                   # controlled closeout to the wing
    go(m, "X1", P3 + rx("X1", "P3"), [W2["X1"]], "out", "shuffle")                    # middle lane
    go(m, "X4", P3 + rx("X4", "P3"), [W2["X4"]], "out", "shuffle")                    # weak-side rim
    # O3's high-post flash (from the left wing) and X3's denial (E2A_HIGH_POST_DENIAL_V2: he moves on the cutter's first
    # step, beats him to the ball side, body between the ball and the man, ball-side arm in the lane)
    go(m, "O3", FL0, [(3.1, 6.2), (0.45, 5.45)], "flash", "cut", T=FL1_DENY - FL0)
    go(m, "X3", max(m["X3"].t + 0.05, FL1_DENY - 0.95), [(-0.4, 5.3)], "flash", "shuffle")
    go(m, "O3", S1(11.91), [(2.8, 6.4), (5.2, 6.95)], "popout", "jog")         # denied: pops back out
    # ---- 4) O2 -> O1: reversal to the top (one up, the other recovers)
    go(m, "X2", P4 + rx("X2", "P4"), [(-2.6, 7.5), TOP["X2"]], "top", "run")   # steps out to the ball
    go(m, "X1", P4 + rx("X1", "P4"), [TOP["X1"]], "top", "run")
    go(m, "X3", P4 + rx("X3", "P4"), [TOP["X3"]], "top", "shuffle")
    go(m, "X5", P4 + rx("X5", "P4"), [TOP["X5"]], "top", "shuffle")
    go(m, "X4", P4 + rx("X4", "P4"), [TOP["X4"]], "top", "shuffle")
    # ---- 5) O1 -> O3: left wing, elite closeout, contested three
    go(m, "X1", P5 + rx("X1", "P5"), [(3.1, 6.85), L["X1"]], "left", "closeout")
    go(m, "X2", P5 + rx("X2", "P5"), [L["X2"]], "left", "run")
    go(m, "X3", P5 + rx("X3", "P5"), [L["X3"]], "left", "shuffle")
    go(m, "X4", P5 + rx("X4", "P5"), [L["X4"]], "left", "shuffle")
    go(m, "X5", P5 + rx("X5", "P5"), [L["X5"]], "left", "shuffle")
    # ---- 6) shot: locate, step into the man, turn (back to him), hold; the free defender (X4) tracks the ball
    B0 = SH0 + 0.15
    go(m, "O5", B0 + 0.1, [(-2.1, 1.3)], "box", "jog")
    go(m, "X5", B0 + 0.04, [(-1.45, 1.62)], "box", "shuffle")
    go(m, "O2", B0, [(-3.0, 4.6)], "box", "jog")
    go(m, "X2", B0 + 0.06, [(-2.55, 4.22)], "box", "run")
    go(m, "O1", B0 + 0.05, [(-0.45, 7.05)], "box", "jog")
    go(m, "X3", B0 + 0.03, [(-0.3, 6.38)], "box", "run")
    go(m, "X1", SH0 + 0.62, [(4.42, 6.12)], "box", "boxout")           # lands from the contest, turns, seals the shooter
    go(m, "O3", SH0 + 0.7, [(4.88, 6.6)], "box", "adjust")
    # X4: nobody crashes his area -> locate the miss, run under it, jump stop, two-foot jump, catch at the apex
    rb = missPos(release_of(O3_REL, RIM), SIDE, REB - SH1)
    d = (0.42, 0.5); n = math.hypot(*d)
    X4R = (round(rb[0] + 0.3 * d[0] / n, 3), round(rb[1] + 0.3 * d[1] / n, 3))   # under the ball, ball above the hands
    go(m, "X4", SH0 + 0.2, [(2.3, 2.3), X4R], "rebound", "run")      # reads the shot at the release
    for p in m.values():
        p.hold(END)
    return m, rb, X4R


def missPos(r0, side, dt):
    """python twin of src/tactical/play.ts missPos (validator + spec placement of the rebounder)"""
    dx, dy = RIM[0] - r0[0], RIM[1] - r0[1]
    n = math.hypot(dx, dy) or 1
    d = (dx / n, dy / n)
    perp = (-d[1], d[0])
    hit = (RIM[0] + d[0] * 0.2, RIM[1] + d[1] * 0.2, 3.05 + 0.13)
    vx, vy = -d[0] * 1.3 + perp[0] * side * 1.9, -d[1] * 1.3 + perp[1] * side * 1.9
    vz, z0, t, x, y, k = 2.1, hit[2], dt, hit[0], hit[1], 1.0
    for _ in range(8):
        tf = (vz + math.sqrt(vz * vz + 2 * 9.8 * (z0 - 0.121))) / 9.8
        if t <= tf:
            return (x + vx * k * t, y + vy * k * t, z0 + vz * t - 4.9 * t * t)
        x += vx * k * tf; y += vy * k * tf; t -= tf; z0 = 0.121; vz = 0.62 * abs(vz - 9.8 * tf); k *= 0.8
        if vz < 0.4:
            break
    return (x, y, 0.121)


O3_REL = (5.2, 6.95)


def release_of(pos, rim):
    """play.ts release(): 0.2 m in front of the shooter toward his facing (he faces the rim), 2.6 m high"""
    dx, dy = rim[0] - pos[0], rim[1] - pos[1]
    n = math.hypot(dx, dy)
    return (pos[0] + dx / n * 0.2, pos[1] + dy / n * 0.2, 2.6)


def ball_events():
    return [{"type": "hold", "player": "O1", "from": 0, "to": GATHER, "dribble": True, "hand": 1},
            {"type": "hold", "player": "O1", "from": GATHER, "to": P1},
            {"type": "pass", "from": "O1", "to": "O2", "t0": P1, "t1": C1, "style": "chest", "eyes": 0.3},
            {"type": "hold", "player": "O2", "from": C1, "to": P2},
            {"type": "pass", "from": "O2", "to": "O4", "t0": P2, "t1": C2, "style": "chest", "eyes": 0.3},
            {"type": "hold", "player": "O4", "from": C2, "to": P3},
            {"type": "pass", "from": "O4", "to": "O2", "t0": P3, "t1": C3, "style": "chest", "eyes": 0.3},
            {"type": "hold", "player": "O2", "from": C3, "to": P4},
            {"type": "pass", "from": "O2", "to": "O1", "t0": P4, "t1": C4, "style": "chest", "eyes": 0.3},
            {"type": "hold", "player": "O1", "from": C4, "to": P5},
            {"type": "pass", "from": "O1", "to": "O3", "t0": P5, "t1": C5, "style": "overhead", "arc": 2.9, "eyes": 0.35},
            {"type": "hold", "player": "O3", "from": C5, "to": SH0},
            {"type": "shot", "player": "O3", "t0": SH0, "t1": SH1, "make": False, "side": SIDE, "contested": True},
            {"type": "hold", "player": "X4", "from": REB, "to": END, "rebound": 0.3}]


ST = lambda face, a, b: {"type": "stance", "from": r3(a), "to": r3(b), "face": face}
FACE = lambda face, a, b: {"type": "face", "from": r3(a), "to": r3(b), "face": face}


def actions():
    BX = SH0 + 0.5        # box-out stance (wide arms, facing the rim)
    return {
        "O1": [FACE("ball", 0, END)],
        "O2": [FACE("ball", 0, S1(3.4)), {"type": "catchReady", "from": S1(3.45), "to": C1 + 0.05, "face": "O1"}, FACE("rim", C1 + 0.1, P2 - 0.3),
               FACE("O4", P2 - 0.25, P2 + 0.5), FACE("ball", P2 + 0.55, P3 - 0.35), {"type": "catchReady", "from": P3 - 0.3, "to": C3 + 0.05, "face": "O4"},
               FACE("rim", C3 + 0.1, P4 - 0.3), FACE("O1", P4 - 0.25, P4 + 0.4), FACE("ball", P4 + 0.45, END)],
        "O3": [FACE("ball", 0, P5 - 0.45), {"type": "catchReady", "from": P5 - 0.4, "to": C5 + 0.05, "face": "O1"}, FACE("rim", C5 + 0.1, END)],
        "O4": [FACE("ball", 0, P2 - 0.4), {"type": "catchReady", "from": P2 - 0.35, "to": C2 + 0.05, "face": "O2"}, FACE("rim", C2 + 0.1, P3 - 0.3),
               FACE("O2", P3 - 0.25, END)],
        "O5": [FACE("ball", 0, END)],
        "X1": [ST("ball", 0, P5 + 0.15), {"type": "closeout", "from": r3(P5 + 0.16), "to": r3(SH0 - 0.05), "face": "O3"},
               {"type": "contest", "from": r3(SH0 - 0.03), "to": r3(SH0 + 0.6), "face": "O3"}, {"type": "boxout", "from": r3(SH0 + 0.62), "to": END, "face": "rim"}],
        "X2": [ST("ball", 0, P1 + 0.14), {"type": "closeout", "from": r3(P1 + 0.15), "to": r3(C1 + 0.7), "face": "O2"}, ST("O2", C1 + 0.72, P2 + 0.1),
               ST("ball", P2 + 0.12, P3 + 0.1), {"type": "closeout", "from": r3(P3 + 0.15), "to": r3(C3 + 0.6), "face": "O2"}, ST("O2", C3 + 0.62, P4 + 0.1),
               ST("ball", P4 + 0.12, BX - 0.35), {"type": "boxout", "from": r3(BX - 0.3), "to": END, "face": "rim"}],
        "X3": [ST("ball", 0, FL1_DENY - 1.0), {"type": "deny", "from": r3(S1(8.15)), "to": r3(P3 + 0.1), "face": "ball"},   # fronts O5 on the block
               {"type": "deny", "from": r3(FL1_DENY - 0.95), "to": r3(P4 - 0.05), "face": "O3"},
               ST("ball", P4, BX - 0.35), {"type": "boxout", "from": r3(BX - 0.3), "to": END, "face": "rim"}],
        "X4": [ST("ball", 0, SH0 + 0.25), ST("ball", SH0 + 0.2, END)],
        "X5": [ST("ball", 0, P2 + 0.15), {"type": "closeout", "from": r3(P2 + 0.16), "to": r3(C2 + 0.95), "face": "O4"}, ST("O4", C2 + 0.97, P3 + 0.1),
               ST("ball", P3 + 0.12, BX - 0.35), {"type": "boxout", "from": r3(BX - 0.3), "to": END, "face": "rim"}],
    }



def v33extra():
    return {"O1": [{"k": "look", "t": 1.0, "at": "X2", "b": 0.25}, {"k": "look", "t": P1 - 0.55, "at": "O2", "b": 0.2}],
            # V2 corner hold (real time): O4 looks inside (O5 is fronted), jabs at X5, looks back out to O2
            "O4": [{"k": "look", "t": C2 + 0.35, "at": "O5", "b": 0.18}, {"k": "look", "t": C2 + 1.0, "at": "X3", "b": 0.15},
                   {"k": "step", "side": 1, "lift": r3(C2 + 1.5), "land": r3(C2 + 1.7), "f": 0.3, "l": 0.16, "h": 0.06, "heel": -0.05},
                   {"k": "step", "side": 1, "lift": r3(C2 + 2.05), "land": r3(C2 + 2.28), "f": 0.0, "l": 0.19, "h": 0.06},
                   {"k": "look", "t": C2 + 2.5, "at": "O5", "b": 0.18}, {"k": "look", "t": C2 + 3.3, "at": "O2", "b": 0.2}],
            # V2 wing hold (real time): O2 reads the zone (corner, block, his defender) and jabs twice; X2 gives ground
            # on each jab with a short retreat step and comes back (contain, no reach)
            "O2": [{"k": "look", "t": C1 + 0.9, "at": "O4", "b": 0.2}, {"k": "look", "t": C1 + 1.7, "at": "X2", "b": 0.18},
                   {"k": "step", "side": 1, "lift": r3(C1 + 2.0), "land": r3(C1 + 2.2), "f": 0.34, "l": 0.15, "h": 0.06, "heel": -0.05},
                   {"k": "step", "side": 1, "lift": r3(C1 + 2.55), "land": r3(C1 + 2.78), "f": 0.0, "l": 0.19, "h": 0.06},
                   {"k": "look", "t": C1 + 3.0, "at": "O5", "b": 0.2}, {"k": "look", "t": C1 + 3.8, "at": "X3", "b": 0.18},
                   {"k": "step", "side": 1, "lift": r3(C1 + 4.2), "land": r3(C1 + 4.4), "f": 0.3, "l": 0.2, "h": 0.06, "heel": -0.05},
                   {"k": "step", "side": 1, "lift": r3(C1 + 4.75), "land": r3(C1 + 4.98), "f": 0.0, "l": 0.19, "h": 0.06},
                   {"k": "look", "t": C1 + 5.3, "at": "O4", "b": 0.2},
                   {"k": "look", "t": C3 + 0.3, "at": "O3", "b": 0.18}, {"k": "look", "t": FL1_DENY + 0.2, "at": "X3", "b": 0.15}],
            # split vision (orientation controller): weak-side helpers glance at the man in their area, back to the ball
            "X4": [{"k": "look", "t": C1 + 0.6, "at": "O5", "b": 0.2}, {"k": "look", "t": C1 + 1.1, "at": "ball", "b": 0.2},
                   {"k": "look", "t": CUT0 + 0.5, "at": "O5", "b": 0.2}, {"k": "look", "t": CUT0 + 1.6, "at": "ball", "b": 0.2},
                   {"k": "look", "t": SH0 + 0.05, "at": "ball", "b": 0.15},
                   {"k": "rebound", "t": REB, "H": REB_H}, {"k": "catch", "t": REB, "from": "O3", "style": "chest"}],
            "X1": [{"k": "look", "t": C1 + 0.8, "at": "O3", "b": 0.2}, {"k": "look", "t": C1 + 1.3, "at": "ball", "b": 0.2},
                   {"k": "look", "t": SH0 + 0.55, "at": "O3", "b": 0.12}],
            "X3": [{"k": "look", "t": FL0 + 0.15, "at": "O3", "b": 0.15}, {"k": "look", "t": FL0 + 0.9, "at": "ball", "b": 0.2},
                   {"k": "look", "t": SH0 + 0.3, "at": "O1", "b": 0.15}],
            "X5": [{"k": "step", "side": 1, "lift": r3(C2 + 1.62), "land": r3(C2 + 1.8), "f": -0.15, "l": 0.3, "h": 0.04},
                   {"k": "step", "side": 1, "lift": r3(C2 + 2.2), "land": r3(C2 + 2.4), "f": 0.03, "l": 0.31, "h": 0.04},
                   {"k": "look", "t": C4 + 0.5, "at": "O5", "b": 0.2}, {"k": "look", "t": C4 + 1.0, "at": "ball", "b": 0.2},
                   {"k": "look", "t": SH0 + 0.2, "at": "O5", "b": 0.15}],
            "X2": [{"k": "step", "side": 0, "lift": r3(C1 + 2.12), "land": r3(C1 + 2.3), "f": -0.16, "l": -0.3, "h": 0.04},
                   {"k": "step", "side": 0, "lift": r3(C1 + 2.7), "land": r3(C1 + 2.9), "f": 0.04, "l": -0.31, "h": 0.04},
                   {"k": "step", "side": 0, "lift": r3(C1 + 4.32), "land": r3(C1 + 4.5), "f": -0.16, "l": -0.3, "h": 0.04},
                   {"k": "step", "side": 0, "lift": r3(C1 + 4.9), "land": r3(C1 + 5.1), "f": 0.04, "l": -0.31, "h": 0.04},
                   {"k": "look", "t": SH0 + 0.25, "at": "O2", "b": 0.15}]}


# ------------------------------------------------------------------ states (event-driven, owner seconds = engine seconds)
def plans(ev):
    return {
        "X2": [("ZONE_HOLD", 0.0, 0, "two up: right elbow-extended, holds his spot while O1 dribbles"),
               ("CLOSEOUT", "O1_PASS_RELEASE", 0.15, "ball to HIS wing: contains O2 (BALL!)"),
               ("BALL_TRACK", "O2_CATCH", 1.0, "on the ball, under control"),
               ("HELP_POSITION", "O2_PASS_RELEASE", 0.18, "ball to the corner: sinks to the elbow, return lane"),
               ("CLOSEOUT", "O4_PASS_RELEASE", 0.15, "ball back out: controlled closeout to the wing"),
               ("BALL_TRACK", "O2_CATCH_2", 0.75, "on the ball"),
               ("CLOSEOUT", "O2_PASS_RELEASE_2", 0.15, "ball to the top: steps out to O1"),
               ("PASS_ANTICIPATION", "O1_PASS_RELEASE_2", 0.18, "skip to the left: drops to the middle lane"),
               ("BOX_OUT", "O3_SHOT_RELEASE", 0.24, "finds O2 crashing from the right wing")],
        "X1": [("ZONE_HOLD", 0.0, 0, "two up: left elbow-extended"),
               ("HELP_POSITION", "O1_PASS_RELEASE", 0.18, "ball right: drops to the middle lane / high post"),
               ("HIGH_POST_DENIAL", "O2_PASS_RELEASE", 0.22, "ball in the corner: covers the high post"),
               ("HELP_POSITION", "O4_PASS_RELEASE", 0.2, "ball back to the wing: middle lane"),
               ("RECOVERY", "O2_PASS_RELEASE_2", 0.18, "ball to the top: recovers to his side"),
               ("CLOSEOUT", "O1_PASS_RELEASE_2", 0.15, "ball to HIS wing: controlled closeout, short steps, hand up"),
               ("SHOT_CONTEST", "O3_SHOT_RELEASE", -0.03, "hand up, no foul (SHOT!)"),
               ("BOX_OUT", "O3_SHOT_RELEASE", 0.62, "lands, turns, seals the shooter")],
        "X3": [("ZONE_HOLD", 0.0, 0, "the middle: high post"),
               ("HELP_POSITION", "O1_PASS_RELEASE", 0.18, "shades to the ball side"),
               ("LOW_POST_PROTECTION", "O2_PASS_RELEASE", 0.16, "ball in the corner: in front of the ball-side low post"),
               ("HELP_POSITION", "O4_PASS_RELEASE", 0.15, "ball back out: back up to the middle"),
               ("HIGH_POST_DENIAL", FL1_DENY - 0.5, 0, "O3 flashes: body on the ball side, arm in the lane"),
               ("HELP_POSITION", "O2_PASS_RELEASE_2", 0.2, "ball to the top: back to the middle"),
               ("HELP_POSITION", "O1_PASS_RELEASE_2", 0.18, "ball left: shades left"),
               ("BOX_OUT", "O3_SHOT_RELEASE", 0.24, "finds O1 stepping in from the top")],
        "X4": [("ZONE_HOLD", 0.0, 0, "low left: left block"),
               ("WEAK_SIDE_RIM_HELP", "O1_PASS_RELEASE", 0.22, "ball right: protects the rim"),
               ("WEAK_SIDE_RIM_HELP", "O2_PASS_RELEASE", 0.2, "ball in the corner: stays at the rim"),
               ("CUTTER_COMMUNICATION", "O5_BASELINE_CUT", 1.4, "O5 cuts along the baseline in front of him (CUTTER!)"),
               ("WEAK_SIDE_RIM_HELP", "O4_PASS_RELEASE", 0.22, "ball back out: weak-side rim"),
               ("RECOVERY", "O2_PASS_RELEASE_2", 0.25, "ball to the top: back to his block"),
               ("LOW_POST_PROTECTION", "O1_PASS_RELEASE_2", 0.2, "ball on HIS side: ball-side block"),
               ("BOX_OUT", "O3_SHOT_RELEASE", 0.32, "nobody crashes his area: goes to the ball"),
               ("REBOUND", "X4_REBOUND_SECURED", -0.45, "two hands, chin it")],
        "X5": [("ZONE_HOLD", 0.0, 0, "low right: right block"),
               ("PASS_ANTICIPATION", "O1_PASS_RELEASE", 0.2, "ball on his side: ready for the corner"),
               ("CLOSEOUT", "O2_PASS_RELEASE", 0.15, "ball in HIS corner: controlled closeout, protects the baseline (BALL!)"),
               ("BALL_TRACK", "O4_CATCH", 1.1, "on the ball, baseline foot"),
               ("RECOVERY", "O4_PASS_RELEASE", 0.2, "ball out: recovers to the ball-side block (O5)"),
               ("LOW_POST_PROTECTION", "O4_PASS_RELEASE", 0.95, "O5 on the block"),
               ("RECOVERY", "O2_PASS_RELEASE_2", 0.25, "ball to the top: back to his block"),
               ("WEAK_SIDE_RIM_HELP", "O1_PASS_RELEASE_2", 0.22, "ball left: rim help (HELP!)"),
               ("BOX_OUT", "O3_SHOT_RELEASE", 0.2, "finds O5 crashing")],
    }


CUTTER_T = CUT0 + 1.4
CALLS = [  # (time, who, word, why it is real at that moment)
    (C1 + 0.5, "X2", "BALL!", "X2 is on the catch: he has the ball"),
    (CUTTER_T, "X4", "CUTTER!", "O5 cuts along the baseline in front of X4"),
    (C5 + 0.1, "X5", "HELP!", "ball on the left wing: X5 is the helper at the rim"),
    (SH0 + 0.02, "X1", "SHOT!", "the shot leaves O3's hands"),
]


def main():
    m, rb, X4R = build()
    for k, v in KIND.items():
        print("  %-3s %-9s %6.2f -> %6.2f  L %.2f m  peak %.2f m/s" % v)
    print("late starts (still finishing the previous move):", LATE)
    ball = ball_events()
    ev = S.events_from_ball(ball, 0.0)
    ev["O3_HIGH_POST_FLASH"] = FL0
    ev["O3_AT_HIGH_POST"] = FL1_DENY
    ev["O5_BASELINE_CUT"] = CUT0
    rows = {pid: S.resolve(pl, ev, END) for pid, pl in plans(ev).items()}
    marks = {"start": 0.0, "set": 0.0, "gather": GATHER, "p1": P1, "c1": C1, "wing": C1 + 0.9, "p2": P2, "c2": C2, "corner": C2 + 0.8,
             "cut": CUTTER_T, "block": S1(8.1), "p3": P3, "c3": C3, "flash": FL1_DENY, "p4": P4, "c4": C4, "top": C4 + 1.1, "p5": P5, "c5": C5,
             "closeout": C5 + 0.42, "shot": SH0, "rim": SH1, "box": SH0 + 1.65, "rebound": REB, "end": END}
    playd = {"id": "zone212def2", "title": "E2A How to defend a 2-1-2 zone V2 (biomechanical reconstruction)", "duration": END,
             "concept": "zone-defense-212", "kitSet": "iq", "source": SRC,
             "squareUp": True, "catchV2": 2, "handBallClear": True, "v33": "compile", "realism": 3, "v4": True, "loco5": True, "v2shift": {"pre": PRE, "holds": HOLDS}, "motionTune": {"capLeg": 0.93},
             "loco5calm": {x: [[0.0, P1]] for x in ("X1", "X2", "X3", "X4", "X5")},
             "lookChain": True, "zone": ZONE, "canonical": "tactical/zone212def/e2a_zone212def2.json", "players": PLAYERS,
             "tracks": {pid: p.wp for pid, p in m.items()}, "ball": ball, "actions": actions(), "claims": [], "screens": [],
             "marks": marks, "coords": {"system": "repo (engine)", "owner_to_engine": "x = -owner x, y = owner y, t = owner t", "basket": [0, 1.575]},
             "v33extra": v33extra(), "notes": ["Generated by tactical/specs/_gen-zone212def2.py (V2)."]}
    os.makedirs(os.path.join(T, "tactical", "zone212def"), exist_ok=True)
    json.dump(playd, open(os.path.join(T, "tactical", "plays", "zone212def2.json"), "w"), indent=1)
    can = {"id": "e2a_zone212def2", "version": "V2", "moves": [dict(zip(("pid", "kind", "t0", "t1", "L", "peak"), v)) for v in KIND.values()], "brief": "owner master brief 2026-11-30 19:23Z", "play": "tactical/plays/zone212def2.json",
           "events": ev, "marks": marks, "calls": [{"t": r3(t), "who": w, "word": s, "why": y} for t, w, s, y in CALLS],
           "states": S.export(rows), "causes": {pid: S.causes(r) for pid, r in rows.items()},
           "state_system": {"module": "tactical/specs/_e2a_states.py", "states": S.STATES, "hold_states": S.HOLD_STATES,
                            "hold_max_m": S.HOLD_MAX_M, "reaction_min_s": S.REACTION_MIN_S},
           "rebound": {"shooter_release_xy": O3_REL, "side": SIDE, "secured": REB, "ball_at_secure": [r3(v) for v in rb], "x4_at_secure": X4R},
           "spots": {"set": {"X1": X1S, "X2": X2S, "X3": X3S, "X4": X4S, "X5": X5S}, "wing": W, "corner": C, "wing2": W2, "top": TOP, "left": L},
           "zone": ZONE}
    json.dump(can, open(os.path.join(T, "tactical", "zone212def", "e2a_zone212def2.json"), "w"), indent=1)
    print("built zone212def2", END, "s; rebound ball", [r3(v) for v in rb], "X4 at", X4R)


if __name__ == "__main__":
    main()
