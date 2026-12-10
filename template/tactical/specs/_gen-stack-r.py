#!/usr/bin/env python3
"""E2A BASKETBALL - STACK PICK-AND-ROLL REMASTERED ("Protect the rim or guard the three?") - owner brief 2026-12-09 15:17Z.
Canonical play generator: ONE common action up to STACK_PNR_DECISION_STATE (marks.decide) and TWO reads from it.

Source of truth = the ORIGINAL E2A project (16 Nov 2026, branch claude/project-thread-akohki, tactical/specs/_gen-stack.py,
plays stack-a-three / stack-b-roll, master media/manual/stack-pick-and-roll-2026-11-16.mp4) + the WhatsApp copy of that
master (576x1024, 35.97 s) the owner attached. Differences from the original files, documented in
episodes/stkr/docs/RECONSTRUCTION.md:
  * the original play file is 5 v 5 (O3/O4/X3/X4 parked in the corners, never inside the camera frame and never involved).
    Owner brief sec. 7: exactly three attackers and three defenders -> the corner pairs are REMOVED (the visible action
    is unchanged: they never appeared in the original frame).
  * jersey numbers = the original file: O1 ball handler, O5 screener / roller (the brief guessed "6"), O2 stacked shooter;
    X1 / X5 / X2 their defenders.
  * same geometry and direction as the original: basket at the TOP, O1 turns the corner to the picture LEFT, O2 lifts out
    of the stack to the picture RIGHT above the arc, X5 shows high on the ball, X2 (the shooter's defender) decides.
  * NEW (owner sec. 12, 17): a short natural pre-action (the stack forms while O1 sizes up X1) and a common decision state
    shared exactly by both reads; NEW realism: screener approach/decelerate/plant (turnSteps), X1 bump + over-the-top
    chase, X5 show + recovery, X2 late closeout (A) / stay home (B), physical bounce pass (ballistic, touches the floor).
No screen on the shooter's defender is added (owner sec. 3).

Diagram coordinates: x lateral, NEGATIVE = picture LEFT (basket at the top), y = m from the baseline, rim (0, 1.575).
The engine (orbit yaw 0) draws +x on the LEFT, so x is flipped ONCE at the end (as in _gen-tsz.py).

  python3 tactical/specs/_gen-stack-r.py -> tactical/plays/stkr-three.json, stkr-roll.json (+ episodes/stkr/STACK_PNR_DECISION_STATE.json)
"""
import copy, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import screen_recovery as SR  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
PLAYS = os.environ.get('STKR_OUT') or os.path.join(HERE, '..', 'plays')
G, H = 9.81, 0.42
AIR_UP = math.sqrt(2 * H / G)
r3 = lambda x: round(x, 3)
RIM = (0.0, 1.575)
IDS = ['O1', 'O2', 'O5', 'X1', 'X2', 'X5']


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def run(pts, t0, v=4.5, acc=6.0, dec=7.0, step=0.1, v0=0.0, v1=0.0):
    """time a polyline by arc length with a trapezoid speed profile; keyframes every ~step s"""
    seg = [dist(a, b) for a, b in zip(pts, pts[1:])]
    L = sum(seg)
    da = max(0.0, (v * v - v0 * v0) / (2 * acc)); dd = max(0.0, (v * v - v1 * v1) / (2 * dec))
    if da + dd > L:
        vp = math.sqrt(max(0.01, (2 * acc * dec * L + dec * v0 * v0 + acc * v1 * v1) / (acc + dec)))
        v = vp; da = (v * v - v0 * v0) / (2 * acc); dd = (v * v - v1 * v1) / (2 * dec)
    ta, td = (v - v0) / acc, (v - v1) / dec
    tc = max(0.0, (L - da - dd) / v)
    T = ta + tc + td

    def s_at(t):
        if t <= ta:
            return v0 * t + 0.5 * acc * t * t
        if t <= ta + tc:
            return da + v * (t - ta)
        x = t - ta - tc
        return da + v * tc + v * x - 0.5 * dec * x * x

    def p_at(s):
        for (a, b), l in zip(zip(pts, pts[1:]), seg):
            if s <= l + 1e-9:
                f = s / max(l, 1e-9)
                return (a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1]))
            s -= l
        return pts[-1]
    n = max(2, int(math.ceil(T / step)))
    out = [[r3(t0 + T * i / n), *[r3(c) for c in p_at(min(L, s_at(T * i / n)))]] for i in range(n + 1)]
    return out, r3(t0 + T)


def smooth(pts, k=2):
    for _ in range(k):
        out = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            out += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        out.append(pts[-1]); pts = out
    return pts


def at(w, t):
    if t <= w[0][0]:
        return tuple(w[0][1:3])
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return (a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2]))
    return tuple(w[-1][1:3])


def hold(w, t, p=None):
    p = p or w[-1][1:3]
    return w + [[r3(t), r3(p[0]), r3(p[1])]]


def cut_after(w, t):
    return [x for x in w if x[0] <= t + 1e-6]


def closest(w, p, t0=0.0, t1=99.0):
    best = min([k for k in w if t0 <= k[0] <= t1], key=lambda k: dist(k[1:3], p))
    return best[0], dist(best[1:3], p)


# ------------------------------------------------------------------ spots (diagram coords; original file mirrored once)
# original (engine x): O1 (0, 9.1) X1 (0, 8.25) O5 (0.9, 6.85) X5 (1.65, 6.35) O2 (0.55, 5.75) X2 (0.05, 4.95)
S0 = {'O1': (0.35, 9.35), 'X1': (0.3, 8.5), 'O5': (-0.55, 5.95), 'X5': (-1.3, 5.6), 'O2': (-0.3, 4.75), 'X2': (0.55, 3.95)}
STACK = {'O1': (0.0, 9.12), 'X1': (0.0, 8.28), 'O5': (-0.88, 6.85), 'X5': (-1.62, 6.38), 'O2': (-0.58, 5.75), 'X2': (0.42, 5.0)}
SCR_GAP = 0.78                       # screener centre -> screened defender centre (legal contact distance)
SCR = (-SCR_GAP, 8.3)                # O5 on X1's LEFT side (the side O1 attacks), same depth: original SCR mirrored
POP = (2.15, 8.55)                   # O2's lift spot above the arc, picture RIGHT (original POP mirrored, 7.25 m from the rim)
X5_SHOW = (-1.85, 7.58)
X5_SLIDE = (-2.12, 7.5)             # contain shuffle with the ball after the show              # X5 shows (contains) in front of the ball, between O1 and the rim

T, tr = {}, {}
# ---- PHASE 0: the stack forms while O1 sizes up X1 (small natural moves, live dribble) -------------------------------------
for k, (t0, v) in {'O5': (0.35, 1.9), 'O2': (0.55, 1.9), 'X5': (0.5, 1.6), 'X2': (0.7, 1.7), 'O1': (0.15, 1.3), 'X1': (0.3, 1.2)}.items():
    w, t1 = run([S0[k], STACK[k]], t0, v=v, acc=3.0, dec=3.0)
    tr[k] = [[0.0, *S0[k]]] + w
    T[k + 'set'] = t1
T['stack'] = max(T['O5set'], T['O2set'])
# ---- PHASE A: the ball screen (approach, decelerate, plant; the pivot is handled by play.turnSteps) ---------------------------
T['o5go'] = 2.35
o5a, T['scrSet'] = run(smooth([STACK['O5'], (-0.86, 7.45), SCR], 1), T['o5go'], v=3.1, acc=4.5, dec=3.6)
tr['O5'] = hold(tr['O5'], T['o5go']) + o5a[1:]
# X5 goes up with his man and sits at the screen's level on the ball side (ready to show)
x5a, _ = run([STACK['X5'], (-1.5, 7.55)], r3(T['o5go'] + 0.15), v=2.6, acc=4.0, dec=4.0)
tr['X5'] = hold(tr['X5'], r3(T['o5go'] + 0.15)) + x5a[1:]
# O1 waits for the SET screen (no moving screen), then turns the corner shoulder to shoulder with O5, to the picture LEFT
T['o1go'] = r3(T['scrSet'] + 0.32)
O1_PATH = smooth([STACK['O1'], (-0.7, 9.2), (-1.33, 8.82), (-2.2, 8.42), (-2.9, 7.95), (-3.15, 7.55)], 2)
o1a, T['o1end'] = run(O1_PATH, T['o1go'], v=4.1, acc=5.5, dec=4.0)
tr['O1'] = hold(tr['O1'], T['o1go']) + o1a[1:]
T['use'], d_use = closest(o1a, SCR)
# X1 slides with the ball, hits the screener (bump on his left side), goes OVER the top and chases (trails, never frozen)
X1_BUMP = (r3(SCR[0] + 0.6), r3(SCR[1] + 0.12))
T['bump'] = r3(T['use'] - 0.05)
x1b, _ = run([STACK['X1'], X1_BUMP], r3(T['bump'] - 0.38), v=1.8, acc=6.0, dec=9.0)
x1c, T['x1rec'] = run(smooth([X1_BUMP, (-0.3, 9.02), (-1.0, 9.3), (-1.85, 9.05), (-2.55, 8.62), (-2.95, 8.4)], 2),
                      r3(T['bump'] + 0.28), v=4.3, acc=6.0, dec=5.0)
tr['X1'] = hold(tr['X1'], r3(T['bump'] - 0.38)) + x1b[1:] + hold([], r3(T['bump'] + 0.28), X1_BUMP) + x1c[1:]
# X5 shows on the ball as O1 comes off (contain), then turns to recover to the roller
# one continuous contain path (show + shuffle with the ball, no hard stop: a planted stop here twisted the hips, qc-body-twist33)
x5b, T['x5show'] = run(smooth([(-1.5, 7.55), X5_SHOW, X5_SLIDE], 1), r3(T['use'] - 0.15), v=1.25, acc=5.0, dec=2.2)
tr['X5'] = hold(tr['X5'], r3(T['use'] - 0.15)) + x5b[1:]
# ---- PHASE B: roll and lift at the SAME time (two threats appear together) ------------------------------------------------
T['roll'] = r3(T['use'] + 0.12)
T['lift'] = r3(T['roll'] - 0.05)
ROLL_A = smooth([SCR, (-0.76, 7.45), (-0.58, 6.3), (-0.48, 5.45)], 1)
o5r, T['o5mid'] = run(ROLL_A, T['roll'], v=4.4, acc=6.0, dec=0.8, v1=3.9)
LIFT = smooth([STACK['O2'], (0.35, 6.2), (1.25, 6.95), (1.95, 7.95), POP], 2)
o2l, T['pop'] = run(LIFT, T['lift'], v=4.5, acc=6.0, dec=5.0)
tr['O2'] = hold(tr['O2'], T['lift']) + o2l[1:]
T['decide'] = r3(T['roll'] + 0.8)                  # STACK_PNR_DECISION_STATE: X2 between the roller and the shooter
tr['O5'] = hold(tr['O5'], T['roll'], SCR) + cut_after(o5r[1:], T['decide'])
tr['O5'].append([T['decide'], *[r3(c) for c in at(o5r, T['decide'])]])
# X2: sits between both threats (no commitment yet), opens his stance to see ball, roller and shooter
x2a, _ = run([STACK['X2'], (0.62, 5.18)], r3(T['roll'] - 0.2), v=1.4, acc=4.0, dec=4.0)
tr['X2'] = hold(tr['X2'], r3(T['roll'] - 0.2)) + x2a[1:]
tr['X2'] = hold(tr['X2'], T['decide'])
# X5 starts back to the roller after the show (late: he had to stop the ball first)
T['x5back'] = r3(max(T['x5show'], T['decide']))     # holds the show until X2 decides (both reads share it)
X5_FROM = tuple(tr['X5'][-1][1:3])
# ---- X1 = E2A COMPACT SCREEN RECOVERY (V2, owner brief 9 Dec 17:12Z). RECOVERY=A keeps the V1 hand-made path (comparison only).
RECOVERY = os.environ.get('STKR_RECOVERY', 'C')
REC_PARAMS = {'B': dict(react=0.25, trail=1.35, side=-0.3, delay=0.55, v_fight=1.0, vmax=4.4, acc=5.5),
              'C': dict(react=0.18, trail=0.9, side=-0.4, delay=0.4, v_fight=1.2, vmax=4.8, acc=6.5)}
if os.environ.get('STKR_REC_JSON'):
    REC_PARAMS[RECOVERY] = dict(REC_PARAMS[RECOVERY], **json.loads(os.environ['STKR_REC_JSON']))
if RECOVERY in REC_PARAMS:
    x1s, REC = SR.simulate(tr['O1'], tr['O5'], STACK['X1'], T['X1set'], 10.0, T['o1go'], T['scrSet'],
                           others=[(tr['X5'], 0.55)], **REC_PARAMS[RECOVERY])
    tr['X1'] = [k for k in tr['X1'] if k[0] < T['X1set'] - 1e-6] + x1s
    if REC['contact']:
        T['bump'] = REC['contact']
    T['x1rec'] = REC['free'] or T['bump']
    # arrival on the rear hip = first instant after the sprint where his speed drops under 1.3 m/s
    _sprint = False
    for a_, b_ in zip(x1s, x1s[1:]):
        _v = dist(a_[1:3], b_[1:3]) / max(1e-6, b_[0] - a_[0])
        if a_[0] > T['x1rec'] and _v > 2.5:
            _sprint = True
        if _sprint and _v < 1.3:
            T['x1trail'] = r3(a_[0]); break
    print('X1 recovery', RECOVERY, REC)
COMMON = copy.deepcopy(tr)
CT = dict(T)


def common_actions():
    return {
        'O1': [{'type': 'face', 'from': r3(T['o1go'] + 0.1), 'to': 40.0, 'face': 'rim'}],
        'O5': [{'type': 'face', 'from': 0.0, 'to': r3(T['o5go']), 'face': 'ball'},
               {'type': 'screen', 'from': T['scrSet'], 'to': r3(T['use'] + 0.1), 'face': 'X1'},
               {'type': 'face', 'from': r3(T['roll'] + 0.05), 'to': 40.0, 'face': 'rim'}],
        'O2': [{'type': 'face', 'from': 0.0, 'to': 40.0, 'face': 'ball'}],
        'X1': ([{'type': 'stance', 'from': 0.0, 'to': T['bump'], 'face': 'O1'},
                {'type': 'bump', 'from': T['bump'], 'to': r3(T['x1rec']), 'face': 'O5'},
                # STATE 5: hips open and he RUNS (no stance / no side shuffle while sprinting); stance again on arrival
                {'type': 'stance', 'from': r3(T['x1trail']), 'to': 40.0, 'face': 'O1'}] if 'x1trail' in T else
               [{'type': 'stance', 'from': 0.0, 'to': T['bump'], 'face': 'O1'},
                {'type': 'bump', 'from': T['bump'], 'to': r3(T['bump'] + 0.25), 'face': 'O5'},
                {'type': 'stance', 'from': r3(T['bump'] + 0.3), 'to': 40.0, 'face': 'O1'}]),
        'X5': [{'type': 'stance', 'from': 0.0, 'to': 40.0, 'face': 'ball'}],
        'X2': [{'type': 'stance', 'from': 0.0, 'to': 40.0, 'face': 'ball'}],
    }


V33X = {'O1': [{'k': 'look', 't': r3(T['o1go'] - 0.6), 'at': 'X1', 'b': 0.2}, {'k': 'burst', 't': T['o1go'], 'side': -1, 'wide': 0.3},
               {'k': 'look', 't': r3(T['decide'] - 0.15), 'at': 'X2', 'b': 0.25}],
        'X1': [{'k': 'look', 't': 0.4, 'at': 'O1', 'b': 0.15}] + ([{'k': 'look', 't': r3(T['bump'] - 0.2), 'at': 'O5', 'b': 0.12},
                                                              {'k': 'look', 't': r3(T['x1rec']), 'at': 'O1', 'b': 0.15}] if 'x1trail' in T else []),
        'X5': [{'k': 'look', 't': r3(T['use'] - 0.2), 'at': 'O1', 'b': 0.15}],
        'X2': [{'k': 'look', 't': r3(T['roll']), 'at': 'O5', 'b': 0.2}, {'k': 'look', 't': r3(T['decide'] - 0.2), 'at': 'O2', 'b': 0.2}],
        'O2': [{'k': 'look', 't': r3(T['lift'] + 0.3), 'at': 'ball', 'b': 0.2}],
        'O5': [{'k': 'look', 't': r3(T['roll'] + 0.2), 'at': 'ball', 'b': 0.2}]}

PLAYERS = [('O1', 'O', 'BALL HANDLER: top with the ball, uses the ball screen to the picture left, reads X2'),
           ('O2', 'O', 'SHOOTER: stacked behind the screener, lifts to the arc on the picture right'),
           ('O5', 'O', 'SCREENER / ROLLER: ball screen on X1, rolls to the rim'),
           ('X1', 'X', 'ON-BALL DEFENDER: over the screen, chases and recovers to O1'),
           ('X2', 'X', "SHOOTER'S DEFENDER: the dilemma - help on the roll or stay home"),
           ('X5', 'X', "SCREENER'S DEFENDER: shows high on the ball, recovers to the roller")]

BASE = {'turnSteps': True, 'turnStepsThr': 0.3, 'turnStepsAccel': 1.2, 'courtLook': {'matte': 1.0}, 'squareUp': True, 'catchV2': 2,
        'handBallClear': True, 'v33': 'compile', 'realism': 3, 'v4': True, 'motionTune': {'capLeg': 0.93}, 'kitSet': 'iqfull',
        'garment': 'straps', 'v33look': 2, 'v33shotRecover': 'relaxed', 'v33arms2': True, 'calmArms': True, 'screens': [],
        'noCeiling': True, 'concept': 'stack-pick-and-roll',
        'defence': 'man-to-man 3 v 3: X5 shows high on the ball screen, X1 goes over, X2 decides (help the roll / stay home)',
        'source': 'Original E2A play (16 Nov 2026, _gen-stack.py), remastered 3 v 3; generic coaching knowledge, FIBA court.'}


def build(branch):
    tr = copy.deepcopy(COMMON); T = dict(CT); act = common_actions(); v33 = copy.deepcopy(V33X)
    D = T['decide']
    o5d = at(tr['O5'], D)
    v5 = r3(dist(at(o5r, D), at(o5r, D - 0.05)) / 0.05)          # roller speed at the decision (continuity)
    if branch == 'three':
        # READ A: X2 HELPS ON THE ROLL -> O2 is alone above the arc -> O1 passes back across the top -> catch-and-shoot three
        X2_HELP = (-0.3, 4.3)
        x2h, T['help'] = run([at(tr['X2'], D), (0.0, 4.75), X2_HELP], r3(D + 0.02), v=3.6, acc=7.0, dec=7.0)
        # the roller is met by the help: slows and posts up at the dotted line instead of finishing
        o5h, _ = run([o5d, (-0.46, 5.25), (-0.5, 5.05)], D, v=v5, acc=4.0, dec=6.0, v0=v5)
        tr['O5'] = tr['O5'] + o5h[1:]
        PASS = r3(max(T['pop'] - 0.3, T['help'] - 0.05)); CATCH = r3(PASS + 0.7)
        REL = r3(CATCH + 0.5); MAKE = r3(REL + 1.05); DUR = r3(MAKE + 1.3)
        tr['O2'] = hold(tr['O2'], DUR, POP)
        tr['O1'] = hold(tr['O1'], DUR)
        # X2 sees the pass and closes out LATE (arrives after the release); X5 takes the roller back; X1 recovers to the ball
        T['x2close'] = r3(PASS + 0.18)
        x2c, T['x2late'] = run(smooth([X2_HELP, (0.4, 5.6), (1.15, 6.75), (1.55, 7.45)], 1), T['x2close'], v=5.0, acc=7.5, dec=6.0)
        tr['X2'] = cut_after(tr['X2'], D) + x2h[1:] + hold([], T['x2close'], X2_HELP) + x2c[1:]
        x5r, _ = run(smooth([X5_FROM, (-1.35, 6.55), (-0.95, 5.75)], 1), T['x5back'], v=3.6, acc=6.0, dec=6.0)
        tr['X5'] = tr['X5'] + x5r[1:]
        if RECOVERY not in REC_PARAMS:
            x1r, _ = run([at(tr['X1'], T['x1rec']), (-3.05, 8.25)], r3(T['x1rec'] + 0.05), v=1.6, acc=4.0, dec=4.0)
            tr['X1'] = tr['X1'] + x1r[1:]
        ball_tail = [{'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': PASS, 't1': CATCH, 'style': 'chest', 'eyes': 0.4, 'ballistic': True},
                     {'type': 'hold', 'player': 'O2', 'from': CATCH, 'to': REL},
                     {'type': 'shot', 'player': 'O2', 't0': REL, 't1': MAKE, 'make': True, 'three': True}]
        act['O1'] = [{'type': 'face', 'from': r3(T['o1go'] + 0.1), 'to': r3(PASS - 0.3), 'face': 'rim'},
                     {'type': 'face', 'from': r3(PASS - 0.28), 'to': DUR, 'face': 'O2'}]
        act['O2'] = [{'type': 'face', 'from': 0.0, 'to': r3(CATCH - 0.5), 'face': 'ball'},
                     {'type': 'catchReady', 'from': r3(CATCH - 0.5), 'to': r3(CATCH + 0.02), 'face': 'O1'},
                     {'type': 'face', 'from': r3(CATCH + 0.05), 'to': DUR, 'face': 'rim'}]
        act['X2'] = [{'type': 'stance', 'from': 0.0, 'to': r3(D), 'face': 'ball'}, {'type': 'help', 'from': r3(D + 0.02), 'to': r3(T['x2close']), 'face': 'O5'},
                     {'type': 'closeout', 'from': r3(T['x2close'] + 0.02), 'to': r3(REL - 0.06), 'face': 'O2'},
                     {'type': 'contest', 'from': r3(REL - 0.05), 'to': MAKE, 'face': 'O2'}]
        act['O5'] = [a for a in act['O5'] if a['type'] != 'face' or a['from'] < T['roll']] + \
            [{'type': 'face', 'from': r3(T['roll'] + 0.05), 'to': DUR, 'face': 'ball'}]
        v33['O1'].append({'k': 'look', 't': r3(PASS - 0.45), 'at': 'O2', 'b': 0.2})
        marks = {'help': T['help'], 'pass': PASS, 'catch': CATCH, 'release': REL, 'make': MAKE, 'x2late': T['x2late']}
        claims = [{'type': 'near', 'a': 'X2', 'b': 'O5', 'at': 'pass', 'max': 1.6, 'says': 'If he helps on the roll'},
                  {'type': 'far', 'a': 'X2', 'b': 'O2', 'at': 'catch', 'min': 2.5, 'says': 'find the open shooter'},
                  {'type': 'behind_arc', 'player': 'O2', 'at': 'release', 'says': 'three'},
                  {'type': 'open', 'player': 'O2', 'at': 'release', 'min': 1.4, 'says': 'open shooter (late closeout)'}]
        title = "Stack pick-and-roll A: the shooter's defender helps on the roll -> pass back, three"
    else:
        # READ B: X2 STAYS HOME with the shooter -> nobody between the roller and the rim while X5 recovers -> bounce pass, layup
        x2s, T['stay'] = run(smooth([at(tr['X2'], D), (1.0, 5.95), (1.35, 6.9), (1.5, 7.35)], 1), r3(D + 0.02), v=4.6, acc=7.0, dec=6.0)
        tr['X2'] = cut_after(tr['X2'], D) + x2s[1:]
        # the roller keeps rolling, slightly slower to present a target; O1 hits him as soon as X2 shows he stays home
        PASS = r3(D + 0.33); CATCH = r3(PASS + 0.55)
        o5c, _ = run([o5d, (-0.4, 4.6), (-0.3, 3.0), (-0.22, 2.4)], D, v=v5, acc=6.0, dec=2.2, v0=v5, v1=1.5)
        c_ = at(o5c, CATCH); g_ = at(o5c, CATCH + 0.3)
        GA = r3(CATCH + 0.3); TK = r3(GA + 0.32); REL = r3(TK + AIR_UP - 0.035); MAKE = r3(REL + 0.4); LAND = r3(TK + 2 * AIR_UP)
        DUR = r3(MAKE + 1.4)
        tk = (r3(g_[0] + 0.05), r3(max(2.55, g_[1] - 0.5)))
        tr['O5'] = tr['O5'] + cut_after(o5c[1:], CATCH) + [[CATCH, r3(c_[0]), r3(c_[1])], [GA, r3(g_[0]), r3(g_[1])], [TK, *tk],
                                                           [r3(TK + AIR_UP), r3(tk[0] + 0.07), r3(tk[1] - 0.33)],
                                                           [LAND, r3(tk[0] + 0.13), r3(tk[1] - 0.52)], [DUR, r3(tk[0] + 0.13), r3(tk[1] - 0.45)]]
        tr['O1'] = hold(tr['O1'], DUR)
        tr['O2'] = hold(tr['O2'], DUR, POP)
        # X5 recovers LATE to the roller from behind (picture-right side of the pass lane), contests the finish from behind
        x5r, T['x5late'] = run(smooth([X5_FROM, (-1.2, 6.75), (-0.72, 5.55), (-0.5, 4.4), (-0.42, 3.62)], 1), T['x5back'],
                               v=4.3, acc=6.0, dec=5.0)
        tr['X5'] = tr['X5'] + x5r[1:]
        if RECOVERY not in REC_PARAMS:
            x1r, _ = run([at(tr['X1'], T['x1rec']), (-3.05, 8.25)], r3(T['x1rec'] + 0.05), v=1.6, acc=4.0, dec=4.0)
            tr['X1'] = tr['X1'] + x1r[1:]
        ball_tail = [{'type': 'pass', 'from': 'O1', 'to': 'O5', 't0': PASS, 't1': CATCH, 'style': 'bounce', 'eyes': 0.35, 'ballistic': True, 'lead': True},
                     {'type': 'hold', 'player': 'O5', 'from': CATCH, 'to': REL},
                     {'type': 'layup', 'player': 'O5', 't0': REL, 't1': MAKE, 'make': True, 'hand': 0, 'H': H}]
        act['O1'] = [{'type': 'face', 'from': r3(T['o1go'] + 0.1), 'to': r3(PASS - 0.3), 'face': 'rim'},
                     {'type': 'face', 'from': r3(PASS - 0.28), 'to': DUR, 'face': 'O5'}]
        act['O5'] = [a for a in act['O5'] if a['type'] != 'face' or a['from'] < T['roll']] + \
            [{'type': 'face', 'from': r3(T['roll'] + 0.05), 'to': r3(CATCH - 0.45), 'face': 'rim'},
             {'type': 'catchReady', 'from': r3(CATCH - 0.45), 'to': r3(CATCH + 0.02), 'face': 'O1'},
             {'type': 'face', 'from': r3(CATCH + 0.03), 'to': DUR, 'face': 'rim'}]
        act['X2'] = [{'type': 'stance', 'from': 0.0, 'to': DUR, 'face': 'O2'}]
        act['X5'] = [{'type': 'stance', 'from': 0.0, 'to': r3(REL - 0.12), 'face': 'ball'},
                     {'type': 'contest', 'from': r3(REL - 0.1), 'to': r3(MAKE + 0.2), 'face': 'O5'}]
        v33['O1'].append({'k': 'look', 't': r3(PASS - 0.45), 'at': 'O5', 'b': 0.2})
        marks = {'stay': T['stay'], 'pass': PASS, 'catch': CATCH, 'gather': GA, 'takeoff': TK, 'release': REL, 'make': MAKE,
                 'x5late': T['x5late']}
        claims = [{'type': 'near', 'a': 'X2', 'b': 'O2', 'at': 'catch', 'max': 2.0, 'says': 'If he stays home'},
                  {'type': 'far', 'a': 'X5', 'b': 'O5', 'at': 'catch', 'min': 1.4, 'says': 'hit the big before the defence recovers'},
                  {'type': 'near_rim', 'player': 'O5', 'at': 'release', 'max': 1.5, 'says': 'finish at the rim'}]
        title = "Stack pick-and-roll B: the shooter's defender stays home -> bounce pass to the roller, layup"
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': D, 'dribble': True},
            {'type': 'hold', 'player': 'O1', 'from': D, 'to': ball_tail[0]['t0'], 'dribble': True}] + ball_tail
    for k in IDS:
        tr[k] = [w for w in tr[k] if w[0] <= DUR + 1e-6]
        tr[k].sort(key=lambda w: w[0])
        ded = [tr[k][0]]
        for w in tr[k][1:]:
            if w[0] - ded[-1][0] > 1e-3:
                ded.append(w)
            else:
                ded[-1] = w
        tr[k] = [list(w) for w in ded]
        if tr[k][-1][0] < DUR:
            tr[k].append([DUR, tr[k][-1][1], tr[k][-1][2]])
    marks = {**{k: r3(v) for k, v in T.items()}, **marks, 'start': 0.0, 'end': DUR}
    common_claims = [{'type': 'near', 'a': 'O5', 'b': 'X1', 'at': 'bump', 'max': 0.95, 'says': 'ball screen on the ball handler\'s defender'},
                     {'type': 'near', 'a': 'X2', 'b': 'O5', 'at': 'decide', 'max': 3.2, 'says': 'two threats (roller)'},
                     {'type': 'near', 'a': 'X2', 'b': 'O2', 'at': 'decide', 'max': 3.2, 'says': 'two threats (shooter)'}]
    p = {'id': 'stkr-' + branch, 'title': title, 'duration': DUR, **BASE,
         'players': [{'id': x[0], 'team': x[1], 'role': x[2], **({'guards': 'O' + x[0][1]} if x[1] == 'X' else {})} for x in PLAYERS],
         'tracks': tr, 'ball': ball, 'marks': marks, 'actions': act, 'v33extra': v33, 'claims': common_claims + claims,
         'screenRef': [{'n': 1, 'screener': 'O5', 'on': 'X1', 'spot': [r3(-SCR[0]), SCR[1]], 'kind': 'ball screen', 'side': "X1's left side"}],
         'notes': [f'Generated by tactical/specs/_gen-stack-r.py (read {branch}); identical to the other read up to marks.decide (STACK_PNR_DECISION_STATE).']}
    for w in p['tracks'].values():          # ENGINE MIRROR: orbit yaw 0 draws +x on the LEFT
        for k in w:
            k[1] = round(-k[1], 3)
    return p


def decision_state(plays):
    p = plays[0]; t = p['marks']['decide']
    st = {'id': 'STACK_PNR_DECISION_STATE', 't': t, 'engine_frame': 'x flipped (yaw 0: +x drawn on the LEFT), y = m from the baseline',
          'positions': {k: [r3(c) for c in at(p['tracks'][k], t)] for k in IDS},
          'velocities': {k: [r3((a - b) / 0.1) for a, b in zip(at(p['tracks'][k], t), at(p['tracks'][k], t - 0.1))] for k in IDS},
          'ball': 'O1 (live dribble, has turned the corner)', 'possession': 'O1',
          'animation': {'O1': 'dribble drive, reading X2', 'O5': 'roll (open to the ball)', 'O2': 'lift out of the stack',
                        'X1': 'chasing over the screen', 'X5': 'show / contain on the ball', 'X2': 'between roller and shooter, open stance'},
          'screens': p['screenRef'], 'shared_by': [q['id'] for q in plays]}
    for q in plays[1:]:
        for k in IDS:
            for a, b in zip(q['tracks'][k], p['tracks'][k]):
                if a[0] > t + 1e-6:
                    break
                assert a == b, ('reads differ before the decision', q['id'], k, a, b)
    return st


def main():
    plays = [build(b) for b in ('three', 'roll')]
    for p in plays:
        json.dump(p, open(os.path.join(PLAYS, p['id'] + '.json'), 'w'), indent=1, ensure_ascii=False)
        print(p['id'], p['duration'], {k: v for k, v in p['marks'].items() if k in ('stack', 'o5go', 'scrSet', 'o1go', 'use', 'bump', 'roll', 'decide', 'help', 'stay', 'pass', 'catch', 'release', 'make', 'pop')})
    st = decision_state(plays)
    out = os.environ.get('STKR_OUT') or os.path.join(HERE, '..', 'episodes', 'stkr')
    os.makedirs(out, exist_ok=True)
    json.dump(st, open(os.path.join(out, 'STACK_PNR_DECISION_STATE.json'), 'w'), indent=1)
    print('screen use distance O1-O5 %.2f' % d_use, 'decide', st['t'])


main()
