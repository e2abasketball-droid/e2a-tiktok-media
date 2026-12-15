#!/usr/bin/env python3
"""E2A ORIGINALS EP04 V3 - THE TRIANGLE OFFENSE rebuilt "basketball first" (owner V3 brief 15 Dec 2026, parts 26-38).

DIDACTIC RECONSTRUCTION, not a historical possession. Guided by the real-footage study (Motion Reference Library EP04:
help-side defenders sag 1.5-2.5 m toward the lane, the post defender plays the side / behind and contests vertically,
the wing defender stays about 1-1.5 m inside his man, offensive spacing >= 4 m except at a catch).

Owner coordinate frame (= coach frame of playkit): origin baseline centre, X lateral, Y toward half court, STRONG SIDE +X,
rim (0, 1.575) (owner: 1.60). Engine x = -coach x.

START = the triangle already ESTABLISHED (no fake initial pass): O1 corner, O2 wing with the ball, O5 Jordan (#23) works to
the low post, O3 weak-side slot, O4 weak-side wing. X5 three-quarters on the HIGH side (he does not deny the low-side bounce
pass), X2 pressures the ball inside, X1 inside on the corner, X3 / X4 sag toward the lane (ball-you-man).
  0.0-1.6  O5 establishes the post: backs down from the high post area to the block WATCHING THE BALL (v33offFace = back /
           side steps, not a run with his back to the passer); X5 rides him on the high side, never through his body
  1.6-2.4  O2 bounce pass, low side (the hand away from X5) -> O5 catches ON ARRIVAL (feet set) = SHARED STATE (fork)
  catch    O5 chins the ball; X5 gives up the high side and gets BEHIND (route on the lane side, >= 0.9 m from O5's pelvis)
Branches (from the shared state):
  stay  nobody leaves his man (small adjustments, not frozen). Jordan reads, SHOULDER FAKE baseline (X5 shifts), legal
        pivot TURNAROUND to the middle on the inside foot, jumper over X5's contest. Teammates hold their spots.
  help  X2 LEAVES O2 and doubles Jordan from the top side; O2 slides down the arc into the space (watching the ball) ->
        Jordan's pass through a lane that crosses no defender -> catch-and-shoot three, X2 closes out late.
  back  O2 threatens the return pass high; X2 DENIES (jumps into the lane, top side); O2 plants, turns and cuts BEHIND X2
        through the high side of the paint; Jordan turns to the cutter and leads him (pass to the intercept point) ->
        catch on the move, layup. X2 recovers late, X4 helps late.
  python3 tactical/episodes/triangle/plays_triangle_v3.py -> tactical/plays/tri3-{stay,help,back}.json + plays-index-v3.json
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'learn', 'lib'))
from playkit import r3  # noqa: E402
from helpkit import chase, smooth_tracks  # noqa: E402
from hammerkit import HammerPlay  # noqa: E402
from decisionkit import Decision  # noqa: E402

PLAYS = os.path.join(HERE, '..', '..', 'plays')
POST = (2.8, 3.5)
# t = 0: the half court is being ORGANISED (owner phase 1; real footage 4.75-7.5: the ball comes up, players fill spots)
OFF = {'O1': (4.7, 7.7), 'O2': (1.6, 12.4), 'O3': (-1.3, 9.4), 'O4': (-5.2, 6.6), 'O5': (1.1, 6.6)}
DEF = {'X1': (4.1, 6.9), 'X2': (1.5, 11.3), 'X3': (-1.0, 8.4), 'X4': (-4.45, 4.6), 'X5': (0.85, 5.75)}
NUMS = {'O1': '9', 'O2': '33', 'O3': '25', 'O4': '91', 'O5': '23', 'X1': '12', 'X2': '3', 'X3': '20', 'X4': '33', 'X5': '7'}
ROLES = {'O1': 'Corner', 'O2': 'Wing (ball)', 'O3': 'Weak-side slot', 'O4': 'Weak-side wing', 'O5': 'Low post (Jordan role, #23)',
         'X1': 'Guards the corner (inside)', 'X2': 'Guards the wing (on the ball)', 'X3': 'Guards the slot (sags)',
         'X4': 'Guards the weak-side wing (help line)', 'X5': 'Guards the post (three-quarters high side)'}
BODIES = {'O1': [1.98, 0.95], 'O2': [2.03, 0.95], 'O3': [1.90, 0.88], 'O4': [2.01, 1.06], 'O5': [1.98, 1.0],
          'X1': [1.88, 0.92], 'X2': [2.03, 0.97], 'X3': [1.85, 0.9], 'X4': [2.08, 1.12], 'X5': [2.01, 1.03]}
X5_HIGH = (2.3, 4.25)       # three-quarters, high side: 0.90 m from O5, 1.12 m off the low-side entry lane
X5_BEHIND = (2.05, 2.8)     # behind, toward the rim: 1.02 m from O5
OFFWIN = {}                 # v33offFace windows (player -> [[a, b]])
PIECES = {}                 # v33pieces overrides (player -> [{a, b, mode}])
EXTRA = {}                  # v33extra explicit primitives (player -> [Seg])
STILL = {}                  # v33still intervals (player -> [[a, b]])
PIVOT_DYAW = float(os.environ.get('TRI3_PIVOT_DYAW', '-3.08'))   # rad, measured: heading at the pivot start -> facing the rim
INDEX = {}


def win(pid, a, b):
    OFFWIN.setdefault(pid, []).append([r3(a), r3(b)])


def make(pid, title):
    p = HammerPlay(pid, title)
    p.secure_catch = 0.3
    p.concept = 'e2a-originals-triangle-v3'
    p.start(dict(OFF), dict(DEF), ball='O2')
    for k, v in ROLES.items():
        p.role(k, v)
    OFFWIN.clear()
    PIECES.clear()
    EXTRA.clear()
    STILL.clear()
    return p


def stem(p):
    # 0) ORGANISE: O2 brings the ball up to the wing with a live dribble, O1 fills the corner, O3 / O4 the weak side,
    #    O5 comes from the high post toward the strong-side block; the defence matches up (nobody frozen)
    e_dr = p.dribble('O2', 0.0, 3.6, [(2.9, 10.3), (4.9, 7.6), (6.0, 6.4)], 'jog')
    p.move('X2', 0.15, [(2.6, 9.6), (4.3, 7.1), (5.05, 5.75)], 'shuffle', dur=3.5, tag='pressures the ball up to the wing, inside')
    p.act('X2', {'type': 'stance', 'face': 'O2', 'from': 0.0, 'to': 8.1})
    p.move('O1', 0.05, [(6.4, 5.4), (6.95, 3.3), (7.0, 2.0)], 'jog', tag='fills the strong-side corner')
    p.move('X1', 0.2, [(6.05, 2.3)], 'jog', dur=2.6, tag='goes with the corner man, stays inside')
    PIECES['X1'] = [{'a': 0.0, 'b': 3.0, 'mode': 'run'}]   # a 5 m retreat is RUN facing the path (no backpedal-run-backpedal flips), he squares up at the end
    p.move('O3', 0.0, [(-2.4, 9.0), (-3.1, 8.4)], 'jog', dur=1.9, tag='weak-side slot')
    p.move('X3', 0.1, [(-1.85, 6.85)], 'adjust', dur=1.8, tag='sags to the help line')
    p.move('O4', 0.0, [(-6.6, 4.8)], 'adjust', dur=2.0, tag='weak-side wing')
    p.move('X4', 0.3, [(-4.6, 4.05)], 'adjust', dur=1.2, tag='help side: sees man and ball')
    p.act('O5', {'type': 'face', 'face': 'O2', 'from': 0.0, 'to': 9.0})
    e5a = p.move('O5', 0.0, [(2.6, 5.9), (3.75, 4.95)], 'jog', dur=2.2, tag='from the high post toward the strong side')
    p.move('X5', 0.15, [(2.4, 5.4), (3.25, 5.75)], 'adjust', dur=2.2, tag='follows on the high side')
    # 1) the wing keeps his dribble alive while the post works (no fake pass), then picks up: triple threat, eyes inside
    e_dr2 = p.dribble('O2', e_dr, 5.6, [(6.15, 6.25), (6.0, 6.4)], 'adjust')
    p.act('O2', {'type': 'face', 'face': 'O5', 'from': r3(e_dr2), 'to': 8.0})
    # 2) Jordan establishes the low post: backs down toward the block WATCHING THE BALL (back steps, not a run)
    e5 = p.move('O5', 3.7, [(3.3, 4.2), POST], 'adjust', dur=1.7, tag='works to the low post, eyes on the ball (back steps)')
    win('O5', 3.65, e5 + 0.05)
    p.move('X5', 3.85, [(2.85, 5.05), X5_HIGH], 'adjust', dur=1.7, tag='rides him on the HIGH side (three-quarters), no contact through the body')
    p.act('X5', {'type': 'stance', 'face': 'O5', 'from': 0.0, 'to': 9.0})
    p.mark('triangle', r3(e5))
    # weak side two-man game: O4 v-cuts toward the elbow and back (keeps X4 honest), O3 adjusts
    e4 = p.move('O4', 5.4, [(-5.4, 5.6)], 'adjust', dur=1.3, tag='v-cut toward the weak elbow')
    e4b = p.move('O4', e4 + 0.2, [(-6.6, 4.8)], 'adjust', dur=1.3, tag='back to the wing')
    win('O4', 5.35, e4b + 0.05)
    p.move('X4', 5.6, [(-4.15, 4.45)], 'adjust', dur=1.3, tag='steps with the v-cut')
    p.move('X4', 7.1, [(-4.6, 4.05)], 'adjust', dur=1.3, tag='back to the help line')
    p.move('O3', 6.0, [(-2.9, 8.7)], 'adjust', dur=0.9, tag='keeps the slot spacing')
    p.move('X1', 5.0, [(6.05, 2.3)], 'adjust', tag='inside the corner man')
    # 3) the post entry: bounce pass to the low side, caught on arrival (feet already set)
    t_entry = r3(max(8.0, e5 + 0.25))
    cp = p.pass_('O2', 'O5', t_entry, style='bounce', mark='post')
    # 4) shared state: Jordan secures the ball (chin), X5 reads the low-side pass and slides BEHIND
    p.act('O5', {'type': 'chin', 'from': cp, 'to': r3(cp + 0.6), 'face': 'O2'})
    p.move('X5', r3(t_entry + 0.1), [(1.85, 3.6), X5_BEHIND], 'shuffle', dur=1.7, tag='reads the low-side bounce pass, slides BEHIND (lane side, eyes on the post, no body overlap)')
    for o in ('O1', 'O2', 'O3', 'O4', 'O5'):
        p.m[o].hold(cp)
    for x in ('X1', 'X2', 'X3', 'X4'):
        p.m[x].hold(cp)
    return {'stem': 'organised half court (O2 dribbles to the wing, O1 corner, O3 / O4 weak side), O5 works from the high post to the '
                    'low post watching the ball, X5 three-quarters high side, bounce entry low side, fork = the legal post catch'}


def b_stay(p, f, _):
    """STAY HOME: Jordan 1v1, shoulder fake baseline, pivot turnaround to the middle, jumper over X5"""
    # teammates hold their spots (they never cross Jordan); defenders make small, live adjustments
    p.move('X2', f + 0.2, [(5.15, 5.35)], 'adjust', tag='stays home on the wing, sinks a step')
    p.move('X1', f + 0.3, [(5.95, 2.2)], 'adjust', tag='stays home on the corner')
    p.move('X3', f + 0.25, [(-1.55, 6.6)], 'adjust', tag='stays on the slot')
    p.move('X4', f + 0.35, [(-4.3, 3.95)], 'adjust', tag='stays on the weak wing')
    e_sp = p.move('O2', f + 0.5, [(6.2, 6.6)], 'adjust', dur=0.8, tag='spaces (keeps the side clear), eyes on the post')
    win('O2', f + 0.45, e_sp + 0.05)
    # Jordan: read (0.6 s), shoulder fake to the baseline, X5 reacts, turnaround to the middle on the inside pivot foot
    t_fake = r3(f + 1.1)
    p.act('O5', {'type': 'chin', 'face': 'O2', 'from': r3(f + 0.6), 'to': t_fake})
    p.act('O5', {'type': 'face', 'face': 'X1', 'from': t_fake, 'to': r3(t_fake + 0.2)})        # shoulder fake: shoulders to the baseline
    p.act('O5', {'type': 'chin', 'face': 'O2', 'from': r3(t_fake + 0.2), 'to': r3(t_fake + 0.5)})   # back: ball protected, reads X5
    p.mark('fake', t_fake)
    p.move('X5', t_fake + 0.12, [(2.42, 2.72)], 'adjust', tag='bites on the fake: shifts to the baseline')
    t_turn = r3(t_fake + 0.45)
    p.mark('pivot', t_turn)
    end = p.move('O5', t_turn, [(2.72, 3.62)], 'adjust', dur=0.8, tag='TURNAROUND to the middle on the inside pivot foot (ball protected), squares to the rim')
    p.act('O5', {'type': 'face', 'face': 'rim', 'from': r3(t_turn + 0.7), 'to': r3(end + 0.2)})
    # LEGAL PIVOT: the body turns on the ball of the inside foot (explicit primitive); the centre glides over the feet
    EXTRA['O5'] = [{'k': 'pivot', 'side': 0, 't0': t_turn, 't1': r3(t_turn + 0.8), 'dyaw': PIVOT_DYAW},
                   # the free foot swings round with the turn (two short re-placing steps), the pivot foot never leaves the floor
                   {'k': 'step', 'side': 1, 'lift': r3(t_turn + 0.12), 'land': r3(t_turn + 0.4), 'f': 0.0, 'l': 0.3, 'h': 0.05},
                   {'k': 'step', 'side': 1, 'lift': r3(t_turn + 0.48), 'land': r3(t_turn + 0.78), 'f': 0.0, 'l': 0.3, 'h': 0.05}]
    STILL['O5'] = [[r3(t_turn - 0.05), r3(end + 0.05)]]
    p.move('X5', max(p.m['X5'].t + 0.05, t_turn + 0.25), [(2.3, 2.9)], 'adjust', tag='recovers, contests')
    rel = r3(end + 0.4)
    p.act('O5', {'type': 'shotready', 'face': 'rim', 'from': r3(end), 'to': rel})
    s_in = p.shot('O5', rel, three=False)
    p.ball[-1]['contested'] = True
    p.claim(type='near', a='O5', b='X5', at='shot', max=1.6, says='Stay home, and Jordan attacks one-on-one (one defender contests)')
    return {'defence_t': r3(f + 0.2), 'reaction_t': r3(t_fake + 0.12), 'advantage_t': t_turn, 'opportunity_t': rel, 'end': r3(s_in + 1.0),
            'lanes': [], 'corridors': [], 'offence_shared_until': r3(f + 0.45)}


def b_help(p, f, _):
    """SEND HELP: X2 leaves O2 to double the post from the top side; O2 slides into the space; pass out, catch-and-shoot three"""
    t_dig = r3(f + 0.2)
    p.act('X2', {'type': 'face', 'face': 'O5', 'from': r3(t_dig - 0.2), 'to': r3(t_dig + 0.75)})   # turns to the post before he runs
    p.move('X2', t_dig, [(4.4, 5.2), (3.85, 4.95), (3.05, 4.5)], 'run', tag='LEAVES O2: open step, then doubles Jordan from the top side')
    p.act('X2', {'type': 'trap', 'face': 'O5', 'from': r3(t_dig + 0.75), 'to': r3(t_dig + 1.6)})
    p.call(t_dig + 0.1, 'X2', 'DOUBLE!')
    # footwork: he keeps shuffling (open step) until his hips point to the post, THEN runs (no 90 deg run turn in place)
    PIECES['X2'] = [{'a': r3(t_dig - 0.4), 'b': r3(t_dig - 0.1), 'mode': 'shuffle'}, {'a': r3(t_dig - 0.1), 'b': r3(t_dig + 0.55), 'mode': 'shuffle'}]
    p.act('O2', {'type': 'face', 'face': 'O5', 'from': f, 'to': r3(f + 1.6)})
    e2 = p.move('O2', r3(t_dig + 0.35), [(6.6, 5.6), (6.9, 5.0)], 'adjust', dur=1.9, tag='slides down the arc into the space X2 left, eyes on the ball')
    win('O2', t_dig + 0.3, e2 + 0.05)
    p.move('X1', f + 0.35, [(6.05, 2.4)], 'adjust', tag='stays home on the corner (no rotation)')
    p.move('X1', f + 1.7, [(5.85, 2.6)], 'adjust', tag='half a step toward the ball, still home')
    p.move('X3', f + 0.3, [(-1.2, 6.3)], 'adjust', tag='sinks toward the ball')
    p.move('X4', f + 0.4, [(-3.9, 3.8)], 'adjust', tag='protects the paint behind the double')
    p.act('O5', {'type': 'chin', 'face': 'X2', 'from': r3(f + 0.6), 'to': r3(t_dig + 0.95)})   # sees the double come
    rel = r3(max(e2 - 0.1, t_dig + 1.05))
    p.act('O5', {'type': 'face', 'face': 'O2', 'from': r3(rel - 0.6), 'to': r3(rel + 0.2)})   # turns to the open man before the pass
    c = p.pass_('O5', 'O2', rel, style='chest', mark='kick')
    p.move('X2', r3(rel + 0.12), [(4.6, 4.75), (5.95, 4.85)], 'closeout', tag='late closeout')
    p.act('X2', {'type': 'face', 'face': 'O2', 'from': r3(rel + 0.05), 'to': r3(rel + 0.5)})   # drop step: hips open to O2 before the sprint
    PIECES['X2'].append({'a': r3(rel + 0.1), 'b': r3(rel + 0.45), 'mode': 'shuffle'})
    p.act('O2', {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(c + 0.45)})
    s_in = p.shot('O2', r3(c + 0.45), three=True)
    p.claim(type='open', player='O2', at='shot', min=1.4, says='Send help, and Jordan finds the open man')
    return {'defence_t': t_dig, 'reaction_t': r3(t_dig + 0.35), 'advantage_t': r3(t_dig + 0.8), 'opportunity_t': rel, 'end': r3(s_in + 1.0),
            'lanes': [{'src': 'O5', 'dst': 'O2', 't': rel, 'clear': 0.8}], 'corridors': [], 'offence_shared_until': r3(f + 0.45)}


def b_back(p, f, _):
    """DENY THE RETURN PASS: X2 jumps the lane high; O2 plants and cuts behind him through the high side of the paint"""
    t_lift = r3(f + 0.2)
    p.act('O2', {'type': 'face', 'face': 'O5', 'from': f, 'to': r3(f + 1.25)})
    e_lift = p.move('O2', t_lift, [(5.55, 7.05), (5.4, 7.3)], 'adjust', dur=1.3, tag='lifts high: threatens the return pass outside')
    win('O2', t_lift - 0.05, e_lift + 0.05)
    p.move('X2', r3(t_lift + 0.1), [(4.85, 6.55), (4.6, 7.0)], 'adjust', dur=1.3, tag='DENIES: jumps into the passing lane, top side')
    p.act('X2', {'type': 'deny', 'face': 'O2', 'from': r3(t_lift + 0.1), 'to': r3(e_lift + 0.45)})
    p.call(t_lift + 0.3, 'X2', 'DENY!')
    PIECES['X2'] = [{'a': r3(t_lift), 'b': r3(e_lift + 0.6), 'mode': 'shuffle'}]   # deny = slides in the lane; the chase after the plant = run
    t_plant = r3(e_lift + 0.05)
    p.mark('plant', t_plant)
    # PREPARE - PLANT - TURN - PUSH OFF - ACCELERATE - CUT behind X2, high side of the paint
    e2 = p.move('O2', t_plant, [(5.0, 6.1), (3.4, 5.35), (1.6, 4.75), (0.55, 3.45)], 'cut', tag='plants, turns and cuts BEHIND X2 through the high side of the paint (>= 1.6 m from Jordan: no congestion)')
    p.move('X2', r3(t_plant + 0.3), [(4.5, 6.95), (4.1, 6.65), (3.25, 6.2), (2.4, 5.8)], 'run', tag='turns late, chases behind the cutter')
    p.move('X5', f + 0.3, [(2.0, 2.85)], 'adjust', tag='stays behind Jordan')
    p.move('X1', f + 0.4, [(6.0, 2.3)], 'adjust', tag='stays home on the corner')
    p.move('X3', f + 0.3, [(-1.6, 6.6)], 'adjust', tag='on the slot')
    p.move('X3', f + 1.5, [(-1.25, 6.1)], 'adjust', tag='sinks toward the ball')
    p.move('X1', f + 1.6, [(5.8, 2.55)], 'adjust', tag='a step toward the ball, still home')
    p.move('X4', f + 1.0, [(-4.2, 3.9)], 'adjust', tag='sinks to the help line')
    p.act('O5', {'type': 'chin', 'face': 'O2', 'from': r3(f + 0.6), 'to': t_plant})
    p.act('O5', {'type': 'face', 'face': 'O2', 'from': t_plant, 'to': r3(t_plant + 0.9)})
    # Jordan leads the cutter: the pass goes to the point where the cutter will be (intercept), not to where he is
    fl = 0.36
    t_tgt = next(w[0] for w in p.m['O2'].wp if w[0] > t_plant and w[2] <= 4.3)
    rel = r3(t_tgt - fl)
    c = p.pass_('O5', 'O2', rel, style='bounce', fl=fl, lead=True, mark='backdoor')
    p.move('X4', r3(rel + 0.1), [(-2.6, 3.4), (-1.2, 2.6)], 'run', tag='helps late from the weak side')
    lay_in = p.layup('O2', c, finish=(0.35, 2.0))
    p.claim(type='open', player='O2', at='layup', min=0.9, says='Deny the return pass, and the backdoor opens behind the defender')
    return {'defence_t': r3(t_lift + 0.1), 'reaction_t': t_plant, 'advantage_t': r3(t_plant + 0.35), 'opportunity_t': rel, 'end': r3(lay_in + 1.0),
            'lanes': [{'src': 'O5', 'dst': 'O2', 't': rel, 'clear': 0.8}],
            'corridors': [{'player': 'O2', 't0': t_plant, 't1': c, 'clear': 0.75, 'ignore': ['X2']}],
            'offence_shared_until': r3(f + 0.1)}


def post(d):
    smooth_tracks(d)
    for pl in d['players']:
        pl['num'] = NUMS[pl['id']]
    d['kitSet'] = 'chi'
    d['bodies'] = BODIES
    d['v33pivotRate'] = True
    d['v33offFace'] = {k: v for k, v in OFFWIN.items()}
    if EXTRA:
        d['v33extra'] = {k: v for k, v in EXTRA.items()}
    if STILL:
        d['v33still'] = {k: v for k, v in STILL.items()}
    if PIECES:
        d['v33pieces'] = {k: v for k, v in PIECES.items()}
    d['triangleSource'] = ('didactic reconstruction (V3, owner coordinates; spacing and defensive positioning informed by the '
                           'EP04 Motion Reference Library of the owner recording); not a historical possession')


def build():
    D = Decision('tri3', stem, 'post_c', make, title='E2A Originals EP04 The Triangle Offense V3')
    D.branch('stay', '01 STAY HOME', b_stay, result='jumper', defence='nobody leaves his man; X5 alone on the post', answer='Jordan 1v1',
             advantage='one-on-one on the block, teammates keep their defenders busy', opportunity='turnaround jumper over one defender')
    D.branch('help', '02 SEND HELP', b_help, result='three_point_shot', defence='X2 leaves O2 to double the post', answer='pass out to O2',
             advantage='X2 left O2: O2 is open on the arc', opportunity='catch-and-shoot three, late closeout')
    D.branch('back', '03 BACKDOOR', b_back, result='drive_finish', defence='X2 denies the return pass high', answer='backdoor cut + lead bounce pass',
             advantage='X2 is above O2: the space behind him is empty', opportunity='layup')
    plays = D.write(PLAYS, post=post)
    for pid, d in plays.items():
        INDEX[pid] = {'title': d['title'], 'duration': d['duration'], 'marks': d['marks'], 'calls': d['learnMeta'].get('calls', []),
                      'decision': d['decision'], 'branch': d['branch']}
    json.dump(INDEX, open(os.path.join(HERE, 'plays-index-v3.json'), 'w'), indent=1)
    return INDEX


if __name__ == '__main__':
    for k, v in build().items():
        print(k, v['duration'], v['marks'], v['decision']['events'])
