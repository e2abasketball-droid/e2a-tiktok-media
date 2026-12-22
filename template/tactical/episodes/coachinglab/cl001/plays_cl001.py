#!/usr/bin/env python3
"""E2A COACHING LAB 001 - CONTINUOUS 3v2 (3v2 -> 2v1) - the drill phases as engine plays (owner master prompt, 21 Dec 2026).

THE DRILL (exact rules: coaching-lab/episodes/E2A-CL-001/E2A_Coaching_Lab_001_DRILL_GUIDE.md)
  End A = the basket the 3v2 attacks. End B = the other basket (the 2v1 attacks it).
  Start: 3 attackers on the end-B baseline (ball in the middle: #1, wings #2 right / #3 left), 2 defenders in TANDEM at end A
  (#4 top of the key, #5 in front of the rim), the coach on the end-A sideline with a ball rack, next group behind end B.
  3v2: on the coach's call the three fill three lanes (wings wide, one stride ahead of the ball) and attack. Tandem rules:
  the top defender stops the ball, the back defender protects the rim and takes the first pass, the top defender drops to
  the weak side after it. The rep ends on a make, a defensive rebound/steal or the ball out of bounds.
  Reset (coach-controlled, always): the coach feeds a NEW ball to the back defender (#5) on the outlet wing, #4 fills the
  other lane -> 2v1 to end B against the MIDDLE attacker (#1), who sprints back as soon as the rep ends. The wings (#2, #3)
  leave the floor through the end-A baseline corners and become the next two defenders at end A. After the 2v1 the next
  group of three attacks end A from the end-B baseline; the 2v1 players join the back of that line.

PLAYS (coach frame of learn/lib/fullcourt.py: sx metres right seen from the end the attack comes from, y metres from the endline
of the basket attacked, rim (0, 1.575); y 14 = centre line, y 28 = far endline):
  cl-hook  THE MISTAKE: same start, #4 stops the ball, #1 ignores the open wing and forces a contested shot into #4 and #5.
  cl-3v2   THE DRILL REP: #4 commits to the ball -> pass to #2; #5 must leave the rim to stop #2 -> extra pass to #3 cutting
           from the weak side -> layup; #4 dropped too late (he was committed to the ball). Ends just after the make, #1 already
           turning to sprint back.
  cl-2v1   THE CONTINUATION, written in the mirrored frame (attack toward y = 0 = end B): coach feed -> #5 (ball) + #4 attack,
           #1 alone back; #1 steps up to stop the ball -> pass to #4 -> layup. #2 / #3 leave through the end-A corners.
  python3 tactical/episodes/coachinglab/cl001/plays_cl001.py  (-> tactical/plays/cl-*.json + plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from cl_play import CLPlay, flow, r3, mirror_pt, end_state, people_meta  # noqa: E402
from helpkit import smooth_tracks, toward  # noqa: E402

PLAYS = os.path.join(HERE, '..', '..', '..', 'plays')
RIM = (0.0, 1.575)
ALL = {}

PEOPLE = {
    'P1': {'skin': 0, 'kit': 'O', 'num': '1', 'role': 'Middle attacker (ball) -> lone defender in the 2v1'},
    'P2': {'skin': 1, 'kit': 'O', 'num': '2', 'role': 'Right-lane wing -> next defender at end A'},
    'P3': {'skin': 2, 'kit': 'O', 'num': '3', 'role': 'Left-lane wing -> next defender at end A'},
    'P4': {'skin': 5, 'kit': 'X', 'num': '4', 'role': 'Top defender (tandem) -> 2v1 attacker'},
    'P5': {'skin': 6, 'kit': 'X', 'num': '5', 'role': 'Back defender (tandem) -> 2v1 ball handler (coach feed)'},
    'COACH': {'skin': 7, 'kit': 'C', 'num': '', 'role': 'Coach / feeder (end-A sideline, ball rack)'},
    'Q6': {'skin': 3, 'kit': 'O', 'num': '6', 'role': 'Next group (waits behind end B)'},
    'Q7': {'skin': 4, 'kit': 'O', 'num': '7', 'role': 'Next group (waits behind end B)'},
    'Q8': {'skin': 8, 'kit': 'O', 'num': '8', 'role': 'Next group (waits behind end B)'},
    'H': {'skin': 9, 'kit': 'X', 'num': '9', 'role': 'not used (hidden)'},
}
CAST_A = {'O1': 'P1', 'O2': 'P2', 'O3': 'P3', 'O4': 'Q6', 'O5': 'Q7', 'X1': 'P4', 'X2': 'P5', 'X3': 'COACH', 'X4': 'Q8', 'X5': 'H'}
CAST_B = {'O1': 'P5', 'O2': 'P4', 'X1': 'P1', 'O4': 'P2', 'O5': 'P3', 'X3': 'COACH', 'O3': 'Q6', 'X4': 'Q7', 'X5': 'Q8', 'X2': 'H'}

# ---------------------------------------------------------------- start (end-B baseline -> end A); coach frame of end A
START_O = {'O1': (0.0, 26.4), 'O2': (5.5, 26.1), 'O3': (-5.5, 26.1),
           'O4': (-4.2, 28.95), 'O5': (-5.0, 29.0), }          # next group: out of bounds behind end B, left corner
START_X = {'X1': (0.0, 7.7), 'X2': (0.0, 2.75),                 # tandem: top of the key / in front of the rim
           'X3': (8.15, 6.2),                                   # coach: out of bounds, end-A right sideline, FT line extended
           'X4': (-5.8, 29.05), 'X5': (-7.0, 31.5)}             # X4 = next group (3rd); X5 = hidden (far out, never on screen)
LANE_R = [(6.0, 21.0), (6.05, 15.0), (5.85, 10.0)]              # right wing: wide lane, one stride ahead of the ball
LANE_L = [(-6.0, 21.0), (-6.05, 15.0), (-5.85, 10.0)]
BALL_PATH = [(0.05, 22.0), (0.1, 16.0), (0.1, 11.5)]
O1_STOP = (0.12, 9.05)          # #1 stops in front of the committed top defender (jump stop, eyes up)
X1_MEET = (0.08, 7.98)          # #4 steps UP and meets the ball 1.07 m in front of it (commits: chest to #1, stance)
O2_CATCH = (4.55, 5.55)         # #2 catches in rhythm on the wing (inside the arc), going to the rim
O2_PICK = (3.3, 3.85)           # #2 attacks one dribble downhill and picks the ball up in front of #5
O3_CATCH = (-1.25, 2.35)        # #3 catches on the weak side of the rim, on the move
IDLE = ('O4', 'O5', 'X4', 'X5', 'X3')


def idle_acts(p, ids=IDLE, until=60.0):
    for k in ids:
        p.act(k, {'from': 0.0, 'to': until, 'type': 'face', 'face': 'ball'})


def base(pid, title):
    p = CLPlay(pid, title)
    p.secure_catch = 0.3
    p.start(dict(START_O), dict(START_X), ball='O1')
    for k, who in CAST_A.items():
        p.role(k, PEOPLE[who]['role'])
    p.retreat_face = True
    return p


def reg(p, cast, keep=(), end=None, hidden=('X5',), mirrored=False, smooth_until=None):
    p.finish(end=end)
    d = p.to_dict()
    raw = {k: [list(w) for w in d['tracks'][k]] for k in (smooth_until or {})}
    smooth_tracks(d, keep=keep)
    # a layup shooter (kept raw for the take-off) still gets the smoothing on the part of his run before the finish
    for k, tu in (smooth_until or {}).items():
        sm = {'tracks': {k: raw[k]}}
        smooth_tracks(sm)
        d['tracks'][k] = [w for w in sm['tracks'][k] if w[0] < tu] + [w for w in raw[k] if w[0] >= tu]
    d['v33pivotRate'] = True
    d['v33faceUp'] = True
    d['v33legs'] = True
    d['kitSet'] = 'veer'                     # E2A identity kits: attack navy/gold, defence off-white (red stays free)
    d['courtLook'] = dict(d.get('courtLook', {}), logoFlip=not mirrored)
    people_meta(d, cast, PEOPLE, hidden)
    d['clPeople'] = PEOPLE
    if mirrored:
        d['clMirrored'] = True
        d['coords']['note'] = 'mirrored phase: render with cl_play.mirror_cam (camera turned 180 deg around the centre circle)'
    ALL[p.pid] = {'title': p.title, 'duration': d.get('duration'), 'marks': p.marks}
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    return d


def wings_to_catch(p, t_ball, t_pass):
    """both wings run their lanes; #2 times his arrival on the wing to the pass, #3 stays wide and level on the weak side"""
    e2, v2 = flow(p, 'O2', 0.15, [(6.0, 21.0), (6.05, 15.0), (5.85, 10.5), (5.45, 7.9), O2_CATCH], v0=0.0, vmax=6.4, v_end=2.6, acc=4.6, dec=3.4, hold_ball=False)
    e3, _ = flow(p, 'O3', 0.15, LANE_L + [(-5.6, 7.6)], v0=0.0, vmax=6.2, v_end=0.0, acc=4.6, dec=3.6, hold_ball=False)
    return e2, e3


def hook():
    p = base('cl-hook', 'THE MISTAKE: the top defender stops the ball, #1 forces a contested shot, #2 open on the wing')
    # the same break, but #1 keeps the ball: he dribbles into the lane between the two defenders
    HOOK_STOP = (-0.85, 5.3)
    t_ball, _ = flow(p, 'O1', 0.25, BALL_PATH + [(0.0, 9.3), (-0.75, 7.6), HOOK_STOP], v0=0.0, vmax=5.6, v_end=0.0, acc=4.2, dec=3.4)
    p.mark('DRIVE_END', t_ball)
    # #2 and #3 run their lanes and arrive open on the wings
    flow(p, 'O2', 0.15, LANE_R + [(5.3, 7.0), (4.85, 5.75)], v0=0.0, vmax=6.4, v_end=0.0, acc=4.6, dec=3.6, hold_ball=False)
    flow(p, 'O3', 0.15, LANE_L + [(-5.6, 7.4)], v0=0.0, vmax=6.2, v_end=0.0, acc=4.6, dec=3.6, hold_ball=False)
    # #4 stops the ball at the top, #1 dribbles past his left side: #4 slides with him on his hip (contests from the side)
    p.move('X1', 0.6, [(0.05, 7.85)], 'adjust', tag='top of the key, stance')
    t_meet = r3(t_ball - 1.45)
    flow(p, 'X1', t_meet, [(0.15, 7.0), (0.15, 5.75)], v0=0.0, vmax=3.0, v_end=0.0, acc=5.0, dec=4.0, hold_ball=False)
    p.act('X1', {'from': r3(t_meet), 'to': r3(t_ball + 1.6), 'type': 'stance', 'face': 'O1', 'width': 1.1, 'dip': 0.12})
    # #5 steps UP from the rim into the drive (two defenders on the ball: the wing is free)
    t5 = r3(t_ball - 0.9)
    flow(p, 'X2', t5, [toward(HOOK_STOP, RIM, 1.05)], v0=0.0, vmax=3.2, v_end=0.0, acc=5.5, dec=3.6, hold_ball=False)
    p.act('X2', {'from': r3(t5), 'to': r3(t_ball + 1.6), 'type': 'stance', 'face': 'O1', 'width': 1.1, 'dip': 0.1})
    rel = r3(t_ball + 0.32)
    p.mark('FORCED', rel)
    p.miss('O1', rel, hit=0.18, three=False, mark='shot')
    p.act('X1', {'from': r3(rel - 0.1), 'to': r3(rel + 0.7), 'type': 'contest', 'face': 'O1'})
    p.act('X2', {'from': r3(rel - 0.1), 'to': r3(rel + 0.7), 'type': 'contest', 'face': 'O1'})
    idle_acts(p)
    p.claim(type='open', player='O2', at='shot', min=3.0, says='MISSED ADVANTAGE: #2 is open on the wing when #1 forces the shot')
    return reg(p, CAST_A, keep=(), end=r3(rel + 1.4))


def rep():
    p = base('cl-3v2', 'THE REP: fix the top defender, pass; the back defender leaves the rim, extra pass, layup')
    # ---- the break: three lanes, ball in the middle (live dribble), wings wide and a stride ahead
    t_ball, _ = flow(p, 'O1', 0.25, BALL_PATH + [O1_STOP], v0=0.0, vmax=5.6, v_end=0.0, acc=4.2, dec=4.0)
    p.mark('BALL_STOP', t_ball)
    # ---- #4 (top) commits: steps UP into the ball as #1 arrives (he must stop the ball: tandem rule)
    t_up = r3(t_ball - 0.95)
    p.move('X1', 0.6, [(0.04, 7.75)], 'adjust', tag='top of the key, stance, sees ball + both lanes')
    e1, _ = flow(p, 'X1', t_up, [X1_MEET], v0=0.0, vmax=2.4, v_end=0.0, acc=5.0, dec=4.0, hold_ball=False)
    p.mark('X1_COMMIT', t_up)
    p.mark('X1_SET', e1)
    p.act('X1', {'from': r3(t_up), 'to': r3(t_ball + 0.45), 'type': 'stance', 'face': 'O1', 'width': 1.15, 'dip': 0.14})
    p.guard('X1', 'O1', t_up)
    # #5 (back) protects the rim: small shade toward the ball side as the ball comes (never leaves the paint before the pass)
    p.move('X2', r3(t_ball - 1.4), [(0.45, 2.85)], 'adjust', tag='protects the rim, shades to the ball')
    # ---- pass 1: #1 passes BEFORE contact, to #2 arriving on the wing
    rel1 = r3(t_ball + 0.18)
    e2, e3 = wings_to_catch(p, t_ball, rel1)
    p.act('O1', {'from': r3(t_ball - 0.35), 'to': r3(rel1 + 0.2), 'type': 'face', 'face': 'O2'})
    c1 = p.pass_('O1', 'O2', rel1, style='chest', fl=r3(max(0.5, e2 - rel1)), mark='pass1')
    p.mark('CATCH1', c1)
    # ---- #5 reads the pass and steps FORWARD to stop #2 (between ball and basket, ~1 m, chest to #2)
    x2_stop = toward(O2_PICK, RIM, 1.02)
    t5 = r3(rel1 + 0.28)
    e5, _ = flow(p, 'X2', t5, [(1.2, 2.95), x2_stop], v0=0.0, vmax=4.0, v_end=0.0, acc=6.0, dec=3.6, hold_ball=False)
    p.mark('X2_LEAVES', t5)
    p.mark('X2_SET', e5)
    p.act('X2', {'from': r3(t5 + 0.35), 'to': r3(e5 + 1.4), 'type': 'stance', 'face': 'O2', 'width': 1.1, 'dip': 0.12})
    p.guard('X2', 'O2', t5)
    # #2: one attacking dribble downhill, picks up in front of #5
    t_drv = r3(c1 + 0.3)
    end2 = p.dribble('O2', t_drv, r3(max(e5, t_drv + 0.7)), [O2_PICK], 'run')
    p.mark('O2_PICK', end2)
    # ---- #3 cuts from the weak-side lane to the rim when #2 catches (the extra-pass target). #5 is between #2 and the rim,
    #      so the extra pass is a two-hand OVERHEAD pass over his hands (lane checks skip him for 0.45 s); #3's cut is timed
    #      (searched start) to arrive under the ball
    import copy
    rel2 = r3(end2 + 0.12)
    O3_PATH = [(-4.1, 5.0), (-2.4, 3.2), O3_CATCH]
    d2 = math.hypot(O2_PICK[0] - O3_CATCH[0], O2_PICK[1] - O3_CATCH[1])
    fl2 = r3(max(0.6, 0.2 + d2 / 9.0))
    t_cut = None
    for k in range(0, 80):
        t0 = r3(c1 - 0.6 + k * 0.03)
        q = copy.deepcopy(p)
        e, _ = flow(q, 'O3', t0, O3_PATH, v0=0.0, vmax=5.4, v_end=2.2, acc=6.0, dec=4.0, hold_ball=False, over=0.3)
        if e >= rel2 + fl2 - 0.01:
            t_cut = t0
            break
    e3c, _ = flow(p, 'O3', t_cut, O3_PATH, v0=0.0, vmax=5.4, v_end=2.2, acc=6.0, dec=4.0, hold_ball=False, over=0.3)
    p.mark('O3_CUT', t_cut)
    p.act('O2', {'from': r3(rel2 - 0.3), 'to': r3(rel2 + 0.2), 'type': 'face', 'face': 'O3'})
    c2 = p.pass_('O2', 'O3', rel2, style='overhead', arc=2.9, fl=r3(e3c - rel2), mark='pass2', min_hold=0.6)
    p.ball[-1]['overTrap'] = ['X2']
    p.mark('CATCH2', c2)
    # ---- #4 was committed to the ball: after pass 1 he turns and drops to the weak side ... late
    t_drop = r3(rel1 + 0.32)
    flow(p, 'X1', t_drop, [(-0.6, 6.4), (-1.15, 4.15)], v0=0.0, vmax=5.2, v_end=0.0, acc=5.0, dec=4.6, hold_ball=False)
    p.mark('X1_DROP', t_drop)
    mk = p.layup('O3', c2)
    p.mark('MAKE', mk)
    p.act('X1', {'from': r3(c2 - 0.1), 'to': r3(mk + 0.2), 'type': 'contest', 'face': 'O3'})
    # #1 follows his pass a step (safety), then sprints back the moment the rep ends (he is the 2v1 defender)
    p.move('O1', r3(rel1 + 0.5), [(0.7, 8.4)], 'jog', tag='follows the pass: safety')
    t_back = r3(mk - 0.35)
    flow(p, 'O1', t_back, [(0.6, 9.6), (0.3, 12.5), (0.1, 16.5)], v0=0.0, vmax=6.5, v_end=0.0, acc=5.5, dec=3.0, hold_ball=False)
    p.mark('O1_BACK', t_back)
    idle_acts(p)
    p.claim(type='open', player='O2', at='pass1_c', min=2.0, says='#4 committed to the ball: #2 catches with nobody within 2 m')
    p.claim(type='open', player='O3', at='pass2_c', min=1.5, says='#5 left the rim to stop #2: #3 catches at the rim, #4 too late')
    p.mark('CUT_TO_2V1', r3(mk + 0.3))
    return p, reg(p, CAST_A, keep=('O3',), end=r3(mk + 0.45), smooth_until={'O3': r3(t_cut - 0.1)})


def _tpos(tr, t):
    if t <= tr[0][0]:
        return (-tr[0][1], tr[0][2])
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            return (-(a[1] + (b[1] - a[1]) * u), a[2] + (b[2] - a[2]) * u)
    return (-tr[-1][1], tr[-1][2])


def cont(pa, dA):
    """the 2v1 continuation in the mirrored frame (attack toward y = 0 = end B). Start = the WRITTEN (smoothed) cl-3v2 at
    the cut, mirrored (positions and speeds)"""
    END = pa.marks['CUT_TO_2V1']
    S = {}
    V = {}
    for aid, who in CAST_A.items():
        tr = dA['tracks'][aid]
        q0, q = _tpos(tr, END - 0.08), _tpos(tr, END)
        v = ((q[0] - q0[0]) / 0.08, (q[1] - q0[1]) / 0.08)
        bid = [k for k, w in CAST_B.items() if w == who][0]
        S[bid] = mirror_pt(q)
        V[bid] = (-v[0], -v[1])
    p = CLPlay('cl-2v1', 'THE CONTINUATION: coach feed, #5 + #4 attack the other basket, #1 sprints back alone; he commits -> pass -> layup')
    p.secure_catch = 0.3
    off = {k: S[k] for k in ('O1', 'O2', 'O3', 'O4', 'O5')}
    deff = {k: S[k] for k in ('X1', 'X2', 'X3', 'X4', 'X5')}
    p.start(off, deff, ball='X3')            # the coach holds the new ball
    for k, who in CAST_B.items():
        p.role(k, PEOPLE[who]['role'])
    p.retreat_face = True
    sp = lambda k: math.hypot(*V[k])
    # ---- #1 (now X1) keeps sprinting back to the paint of end B, then turns and sets in front of the rim
    e_back, _ = flow(p, 'X1', 0.0, [(-0.2, 13.0), (0.0, 7.5), (0.1, 4.6)], v0=max(0.25, sp('X1')), vmax=6.6, v_end=0.0, acc=5.0, dec=3.8,
                     hold_ball=False)
    p.mark('X1_BACK', e_back)
    # ---- the coach feeds #5 (now O1) who sprints to the outlet on the coach's side
    outlet = (-5.6, 20.9)
    e_out, v_out = flow(p, 'O1', 0.15, [(-3.05, 23.1), (-4.9, 22.0), outlet], v0=0.25, vmax=5.4, v_end=3.0, acc=5.0, dec=3.0, hold_ball=False, over=0.3)
    rel0 = r3(e_out - 0.34)
    p.act('X3', {'from': 0.0, 'to': r3(rel0 + 0.3), 'type': 'face', 'face': 'O1'})
    c0 = p.pass_('X3', 'O1', rel0, style='chest', fl=r3(e_out - rel0), mark='feed')
    p.mark('FEED_C', c0)
    # ---- #5 pushes the ball up the floor and attacks the paint at an angle (continues his run: no stop after the catch)
    BH_STOP = (-2.05, 5.75)
    e_bh, _ = flow(p, 'O1', p.m['O1'].t, [(-5.65, 17.0), (-4.5, 11.5), (-2.9, 7.6), BH_STOP], v0=3.0, vmax=6.0, v_end=0.0, acc=4.0, dec=3.6)
    p.mark('BH_STOP', e_bh)
    rel = r3(e_bh + 0.16)
    # ---- #4 (now O2) fills the other lane wide, level with the ball, and cuts to the rim when #1 commits: ONE continuous run,
    #      started so that he arrives at the rim as the pass does (searched)
    O2_PATH = [(2.6, 22.5), (5.6, 18.0), (5.95, 12.0), (5.35, 7.2), (4.45, 4.7), (3.7, 3.65)]   # catch wide of #1's line (pass lane open), finish
    import copy
    best = None
    for vmax in (6.6, 6.2, 5.8, 5.4):
        for k in range(0, 60):
            t0 = 0.1 + k * 0.05
            q = copy.deepcopy(p)
            e, _ = flow(q, 'O2', t0, O2_PATH, v0=0.25, vmax=vmax, v_end=3.2, acc=4.8, dec=3.0, hold_ball=False, over=0.3)
            if e >= rel + 0.5:
                best = (t0, vmax)
                break
        if best:
            break
    e_cut, _ = flow(p, 'O2', best[0], O2_PATH, v0=0.25, vmax=best[1], v_end=3.2, acc=4.8, dec=3.0, hold_ball=False, over=0.3)
    p.mark('O2_RUN', best[0])
    # ---- #1 alone: steps UP to stop the ball (commits) -> #4 cuts to the rim behind him
    x_meet = toward(BH_STOP, RIM, 1.05)
    t_up = r3(max(e_back + 0.25, e_bh - 1.25))
    e_up, _ = flow(p, 'X1', t_up, [x_meet], v0=0.0, vmax=3.0, v_end=0.0, acc=5.0, dec=4.4, hold_ball=False)
    p.mark('X1_COMMIT', t_up)
    p.mark('X1_SET', e_up)
    p.act('X1', {'from': r3(t_up), 'to': r3(e_bh + 1.5), 'type': 'stance', 'face': 'O1', 'width': 1.1, 'dip': 0.12})
    p.guard('X1', 'O1', t_up)
    p.act('O1', {'from': r3(rel - 0.3), 'to': r3(rel + 0.2), 'type': 'face', 'face': 'O2'})
    c = p.pass_('O1', 'O2', rel, style='bounce', fl=r3(max(0.42, e_cut - rel)), mark='pass')
    p.mark('CATCH', c)
    mk = p.layup('O2', c)
    p.mark('MAKE', mk)
    # #1 committed to the ball: he turns and tries to recover to the rim ... late (the advantage was created)
    flow(p, 'X1', r3(rel + 0.3), [(-0.2, 3.3)], v0=0.0, vmax=4.0, v_end=0.0, acc=5.0, dec=4.5, hold_ball=False)
    p.act('X1', {'from': r3(p.marks['gather'] - 0.2), 'to': r3(mk + 0.2), 'type': 'contest', 'face': 'O2'})
    # ---- #2 and #3 (now O4 / O5) leave the floor through the end-A baseline corners (mirrored frame: far end, y > 26)
    flow(p, 'O4', 0.0, [(-5.0, 25.6), (-6.8, 26.7), (-8.25, 27.2)], v0=0.25, vmax=3.0, v_end=0.0, acc=2.5, dec=2.5, hold_ball=False)
    flow(p, 'O5', 0.9, [(4.0, 27.0), (8.25, 27.35)], v0=0.25, vmax=3.0, v_end=0.0, acc=2.5, dec=2.5, hold_ball=False)
    p.act('O4', {'from': 0.3, 'to': 60.0, 'type': 'face', 'face': 'ball'})
    p.act('O5', {'from': 0.3, 'to': 60.0, 'type': 'face', 'face': 'ball'})
    idle_acts(p, ('O3', 'X4', 'X5', 'X2'))
    p.claim(type='open', player='O2', at='pass_c', min=1.4, says='#1 committed to the ball: #4 catches at the rim with nobody on him')
    return reg(p, CAST_B, keep=('O2', 'O1', 'X1'), end=r3(mk + 1.0), hidden=('X2',), mirrored=True)


if __name__ == '__main__':
    hook()
    pa, dA = rep()
    cont(pa, dA)
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    for k, v in ALL.items():
        print(k, round(v['duration'], 2), {m: round(t, 2) for m, t in v['marks'].items()})
