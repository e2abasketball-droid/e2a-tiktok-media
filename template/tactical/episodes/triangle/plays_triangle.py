#!/usr/bin/env python3
"""E2A ORIGINALS EP04 - THE TRIANGLE OFFENSE: one possession, three answers (E2A Basketball Decision Engine v1).

DIDACTIC RECONSTRUCTION (not a historical possession). Principles from Coach's Clipboard "Triangle Offense" parts 1-2
(consulted 14 Dec 2026): sideline triangle = post on the block + one player on the wing + one in the corner, weak-side
"two-man game" = a guard at the top + a player at the weak-side elbow-extended spot, spacing about 15-18 ft (4.6-5.5 m);
entry "point guard outside cut" (pass to the wing, cut outside to the ball-side corner); the wing looks into the post
first; POST SPLIT = after the post entry the passer cuts first, then the corner player; reads: post isolated 1v1 while the
cutters occupy the defence ("Isolate the post"), skip pass when the post is double-teamed by a weak-side defender
("Skip passing from the double-team"), wing cuts baseline side of the post when his defender overplays the top seam.

Roles (owner brief part XIV §36): O1 corner (the point guard after his outside cut), O2 wing, O5 low post = JORDAN (#23),
O3 top, O4 weak-side elbow extended. Coach frame: triangle on the RIGHT (sx > 0), rim (0, 1.575), FIBA half court.

STEM (shared, identical in the three plays): O1 passes to O2 and cuts outside to the right corner, O5 seals on the right
block, O3 fills the top, O4 the weak-side elbow extended, the defence matches up (X5 three-quarters on the high side of
the post). O2 enters the ball to O5 (bounce pass). FORK = the post catch (mark post_c).
  stay  : nobody leaves his man; O2 cuts first over the top and clears to the weak side, O1 cuts second along the baseline;
          X2 / X1 follow their cutters -> Jordan alone with X5 -> face-up, one hard dribble to the middle, pull-up jumper
          over X5's contest (contested, not free: the advantage is the space, not an open shot).
  help  : X3 leaves the top and digs on Jordan (double team from the middle); O3 relocates into the right wing the
          cutter just emptied; the skip-out lane from the post to that wing is clear -> catch-and-shoot three, X3 late.
  back  : X2 overplays O2's cut over the top (jumps the hand-off route high); O2 plants and cuts BACKDOOR on the baseline
          side of Jordan, behind X2; X5 is high side, X1 stays home on the corner shooter -> the corridor is empty ->
          Jordan's short bounce pass -> layup.
  python3 tactical/episodes/triangle/plays_triangle.py   -> tactical/plays/tri-{stay,help,back}.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'learn', 'lib'))
from playkit import r3  # noqa: E402
from helpkit import chase, smooth_tracks, toward  # noqa: E402
from hammerkit import HammerPlay  # noqa: E402
from decisionkit import Decision  # noqa: E402

PLAYS = os.path.join(HERE, '..', '..', 'plays')
OFF = {'O1': (0.55, 8.7),     # point guard, top, ball  -> will be the CORNER
       'O2': (4.6, 7.4),      # right wing (high)        -> the WING
       'O3': (-3.3, 7.9),     # left slot                -> the TOP
       'O4': (-5.0, 4.4),     # left wing low            -> weak-side ELBOW EXTENDED
       'O5': (2.35, 3.75)}      # Jordan, right short post -> LOW POST
DEF = {'X1': (0.45, 7.55), 'X2': (3.9, 6.55), 'X3': (-2.6, 6.95), 'X4': (-3.75, 3.95), 'X5': (1.45, 2.65)}
NUMS = {'O1': '9', 'O2': '33', 'O3': '25', 'O4': '91', 'O5': '23', 'X1': '12', 'X2': '3', 'X3': '20', 'X4': '33', 'X5': '7'}
ROLES = {'O1': 'Corner (point guard after the outside cut)', 'O2': 'Wing', 'O3': 'Top (weak-side two-man game)',
         'O4': 'Weak-side elbow extended', 'O5': 'Low post (Jordan role)',
         'X1': 'Guards the corner', 'X2': 'Guards the wing', 'X3': 'Guards the top', 'X4': 'Guards the weak-side elbow', 'X5': 'Guards the post'}
CORNER = (6.7, 1.25)
WING = (4.95, 6.55)
BLOCK = (2.85, 2.15)
TOP = (0.4, 8.35)
ELBX = (-4.55, 5.35)
INDEX = {}
V2 = '--v2' in sys.argv
# V2 (owner brief 15 Dec §16): distinct heights / builds per player (didactic approximations, not likeness claims)
BODIES = {'O1': [1.98, 0.95], 'O2': [2.03, 0.95], 'O3': [1.90, 0.88], 'O4': [2.01, 1.06], 'O5': [1.98, 1.0],
          'X1': [1.88, 0.92], 'X2': [2.03, 0.97], 'X3': [1.85, 0.9], 'X4': [2.08, 1.12], 'X5': [2.01, 1.03]}


def make(pid, title):
    p = HammerPlay(pid, title)
    p.secure_catch = 0.3
    p.concept = 'e2a-originals-triangle'
    p.start(dict(OFF), dict(DEF), ball='O1')
    for k, v in ROLES.items():
        p.role(k, v)
    return p


def stem(p):
    # 1) entry: O1 -> O2 (wing), then the OUTSIDE cut to the ball-side corner
    c1 = p.pass_('O1', 'O2', 0.45, mark='entry')
    p.move('O2', 0.0, [WING], 'adjust', tag='steps to the wing to receive')
    p.move('O1', c1 + 0.05, [(2.7, 8.35), (5.85, 8.15), (7.0, 5.0), CORNER], 'run', tag='outside cut (behind the wing) to the ball-side corner')
    e_o1 = p.m['O1'].t
    chase(p, 'X1', 'O1', c1 + 0.2, e_o1 + 0.45, gap=1.0, side=0.35, lag=0.35)
    p.move('X1', p.m['X1'].t + 0.1, [(5.85, 1.75)], 'drift', tag='settles: between the corner and the rim')
    p.move('X2', c1 - 0.25, [(4.25, 5.85)], 'shuffle', tag='on the ball, wing (between the ball and the rim)')
    # 2) the post seals the block; X5 plays him three-quarters on the HIGH side
    p.move('O5', 0.35, [(2.8, 2.95), BLOCK], 'adjust', tag='seals on the block')
    p.move('X5', 0.95, [(2.25, 2.85)], 'adjust', tag='three-quarters, high side of the post')
    # 3) weak-side two-man game: O3 fills the top, O4 the elbow extended; their defenders sag to the help line
    p.move('O3', 0.8, [(-1.2, 8.3), TOP], 'jog', tag='fills the top')
    p.move('X3', 1.0, [(0.1, 7.05)], 'shuffle', tag='on the top, one step toward the ball')
    p.move('O4', 0.9, [ELBX], 'jog', tag='weak-side elbow extended')
    p.move('X4', 1.1, [(-2.75, 4.55)], 'shuffle', tag='help side, sees man and ball')
    p.mark('triangle', r3(c1 + 2.1))       # corner + wing + post in place
    # 4) the post entry (bounce pass from the wing), FORK at the catch
    t_entry = r3(max(c1 + 2.4, p.m['O1'].t + 0.2))
    cp = p.pass_('O2', 'O5', t_entry, style='bounce', mark='post')
    p.act('O5', {'type': 'chin', 'from': cp, 'to': r3(cp + 0.55), 'face': 'ball'})
    for x in ('X1', 'X2', 'X3', 'X4', 'X5'):
        p.m[x].hold(cp)
    for o in ('O1', 'O3', 'O4', 'O5'):
        p.m[o].hold(cp)
    return {'stem': 'O1->O2 entry, O1 outside cut to the corner, O5 seals the block, O3 top, O4 elbow extended, O2 bounce pass into the post (fork = post catch)'}


def b_stay(p, f, _):
    """STAY HOME: the cutters occupy their defenders; Jordan 1v1 against X5"""
    e2 = p.move('O2', f + 0.15, [(3.95, 6.95), (2.45, 5.95), (1.0, 5.6), (-1.4, 6.0), (-3.0, 7.6)], 'cut', tag='splits the post first (over the top), clears to the weak side')
    chase(p, 'X2', 'O2', f + 0.3, e2 + 0.45, gap=0.85, side=0.55, lag=0.3)
    e1 = p.move('O1', f + 0.55, [(5.3, 0.95), (2.6, 0.75), (-1.5, 0.9), (-4.6, 1.4)], 'run', tag='second cutter: along the baseline to the weak side (clears the side)')
    chase(p, 'X1', 'O1', f + 0.7, e1 + 0.45, gap=0.9, side=0.55, lag=0.3)
    p.move('X3', f + 0.4, [(0.35, 6.8)], 'adjust', tag='stays home on the top')
    p.move('X4', f + 0.5, [(-2.95, 4.75)], 'adjust', tag='stays home on the elbow')
    # Jordan: chin, face up (pivot on the inside foot), one hard dribble middle, pull-up jumper; X5 slides and contests
    t_d = r3(f + 1.25)
    p.act('O5', {'type': 'face', 'face': 'rim', 'from': r3(f + 0.55), 'to': t_d})
    p.mark('attack', t_d)
    end = p.move('O5', t_d, [(2.55, 2.45)], 'adjust', tag='jab step to the middle on the pivot foot (ball protected), rises')
    p.move('X5', t_d + 0.12, [(1.85, 2.55)], 'shuffle', tag='slides with the jab, contests')
    p.act('O5', {'type': 'shotready', 'face': 'rim', 'from': r3(end - 0.05), 'to': r3(end + 0.35)})
    s_in = p.shot('O5', r3(end + 0.35), three=False)
    p.ball[-1]['contested'] = True
    p.claim(type='near', a='O5', b='X5', at='shot', max=1.6, says='Stay home, and Jordan can attack one-on-one (one defender contests)')
    return {'defence_t': r3(f + 0.3), 'reaction_t': t_d, 'advantage_t': r3(f + 1.0), 'opportunity_t': r3(end + 0.35), 'end': r3(s_in + 1.0),
            'lanes': [], 'corridors': [{'player': 'O5', 't0': t_d, 't1': r3(end), 'clear': 0.9, 'ignore': ['X5']}],
            'offence_shared_until': r3(f + 0.55)}


def b_help(p, f, _):
    """SEND HELP: X3 digs from the top; O3 relocates into the emptied wing; skip-out to O3 for three"""
    e2 = p.move('O2', f + 0.15, [(3.95, 6.95), (2.45, 5.95), (1.0, 5.6), (-1.4, 6.0), (-3.0, 7.6)], 'cut', tag='splits the post first (over the top), clears to the weak side')
    chase(p, 'X2', 'O2', f + 0.3, e2 + 0.45, gap=0.85, side=0.55, lag=0.3)
    p.move('O1', f + 0.55, [(6.65, 1.3)], 'adjust', tag='holds the corner (the dig makes him wait)')
    p.move('X1', f + 0.6, [(5.95, 1.7)], 'adjust', tag='stays home on the corner')
    t_dig = r3(f + 0.35)
    p.move('X3', t_dig, [(1.6, 4.6), (2.05, 3.05)], 'run', tag='LEAVES THE TOP: digs on Jordan (double team from the middle)')
    p.call(t_dig + 0.1, 'X3', 'HELP!')
    p.move('X5', f + 0.3, [(2.3, 1.75)], 'adjust', tag='slides behind to the baseline-middle side: the double is on')
    p.act('O5', {'type': 'chin', 'from': r3(f + 0.55), 'to': r3(f + 1.45), 'face': 'X3'})
    e3 = p.move('O3', r3(t_dig + 0.25), [(2.6, 8.1), (5.15, 6.75)], 'run', tag='reads the dig: relocates into the empty right wing')
    p.move('X4', f + 0.6, [(-1.05, 3.85)], 'shuffle', tag='sinks to protect the paint behind the double')
    rel = r3(max(e3 - 0.3, f + 1.55))
    c = p.pass_('O5', 'O3', rel, style='overhead', arc=2.7, mark='skip')
    p.move('X3', max(p.m['X3'].t + 0.02, rel + 0.05), [(3.7, 5.2), (4.45, 6.0)], 'closeout', tag='late closeout')
    p.act('O3', {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(c + 0.42)})
    s_in = p.shot('O3', r3(c + 0.42), three=True)
    p.claim(type='open', player='O3', at='shot', min=1.4, says='Send help, and he can find the open man')
    return {'defence_t': t_dig, 'reaction_t': r3(t_dig + 0.25), 'advantage_t': r3(t_dig + 0.75), 'opportunity_t': rel, 'end': r3(s_in + 1.0),
            'lanes': [{'src': 'O5', 'dst': 'O3', 't': rel, 'clear': 0.9}], 'corridors': [], 'offence_shared_until': r3(f + 0.55)}


def b_back(p, f, _):
    """OVERPLAY THE CUTTER: X2 jumps the high route; O2 plants and cuts backdoor on the baseline side of the post"""
    t_go = r3(f + 0.15)
    p.move('O2', t_go, [(4.1, 5.1), (3.85, 4.75)], 'cut', tag='starts the split over the top (the route X2 expects)')
    p.move('X2', f + 0.2, [(3.55, 5.25), (3.05, 5.0)], 'run', tag='OVERPLAYS: jumps the high route, top side of the cutter')
    p.call(f + 0.35, 'X2', 'TOP!')
    t_plant = r3(p.m['O2'].t + 0.02)
    p.mark('plant', t_plant)
    e2 = p.move('O2', t_plant, [(4.45, 3.3), (4.25, 1.85), (3.8, 1.1), (3.05, 0.82), (1.9, 0.85)], 'cut', tag='plants and cuts BACKDOOR, baseline side of the post')
    p.move('X2', p.m['X2'].t + 0.1, [(3.6, 4.0), (3.6, 3.35)], 'run', tag='turns, chases behind: late')
    p.move('X5', f + 0.3, [(2.4, 2.95)], 'adjust', tag='stays high side on Jordan')
    p.move('X1', f + 0.4, [(5.95, 1.65)], 'adjust', tag='stays home on the corner shooter')
    p.move('O1', f + 0.4, [(6.75, 1.4)], 'adjust', tag='holds the corner (keeps X1 home)')
    p.move('X3', f + 0.4, [(0.45, 6.7)], 'adjust', tag='top')
    p.move('X4', f + 0.5, [(-2.85, 4.65)], 'adjust', tag='help side')
    p.act('O5', {'type': 'face', 'face': 'O2', 'from': r3(f + 0.55), 'to': r3(t_plant + 0.6)})
    p.move('X5', t_plant + 0.45, [(2.25, 2.6)], 'adjust', tag='turns his head to the cutter: too late')
    fl = 0.21
    t_deep = next(w[0] for w in p.m['O2'].wp if w[0] > t_plant and w[2] <= 1.0)   # the cutter is below the post, behind X2
    rel = r3(t_deep - fl)
    c = p.pass_('O5', 'O2', rel, style='bounce', fl=fl, lead=True, mark='backdoor')
    lay_in = p.layup('O2', c, finish=(0.95, 1.05))
    p.claim(type='open', player='O2', at='layup', min=0.9, says='Overplay the cutter, and a backdoor cut can open up the lane')
    return {'defence_t': r3(f + 0.2), 'reaction_t': t_plant, 'advantage_t': r3(t_plant + 0.35), 'opportunity_t': rel, 'end': r3(lay_in + 1.0),
            'lanes': [{'src': 'O5', 'dst': 'O2', 't': rel, 'clear': 0.9}],
            'corridors': [{'player': 'O2', 't0': t_plant, 't1': c, 'clear': 0.9, 'ignore': ['X2', 'O5']}],
            'offence_shared_until': r3(f + 0.1)}


def post(d):
    smooth_tracks(d)
    for pl in d['players']:
        pl['num'] = NUMS[pl['id']]
    d['kitSet'] = 'chi'
    if V2:
        d['bodies'] = BODIES
    d['triangleSource'] = 'didactic reconstruction (Coach\'s Clipboard Triangle Offense parts 1-2); not a historical possession'


def build():
    D = Decision('tri2' if V2 else 'tri', stem, 'post_c', make, title='E2A Originals EP04 The Triangle Offense' + (' V2' if V2 else ''))
    D.branch('stay', '01 SINGLE COVERAGE', b_stay, result='jumper', defence='nobody leaves his man; X5 alone on the post', answer='Jordan 1v1',
             advantage='space on the block side: both cutters took their defenders away', opportunity='pull-up jumper over one defender')
    D.branch('help', '02 HELP DEFENSE', b_help, result='three_point_shot', defence='X3 leaves the top to double the post', answer='skip out to the wing',
             advantage='X3 protects the post and leaves O3', opportunity='catch-and-shoot three, late closeout')
    D.branch('back', '03 BACKDOOR', b_back, result='drive_finish', defence='X2 overplays the high route of the cutter', answer='backdoor cut + bounce pass',
             advantage='empty baseline corridor behind X2 (X5 high side, X1 home on the corner)', opportunity='layup')
    plays = D.write(PLAYS, post=post)
    for pid, d in plays.items():
        INDEX[pid] = {'title': d['title'], 'duration': d['duration'], 'marks': d['marks'], 'calls': d['learnMeta'].get('calls', []),
                      'decision': d['decision'], 'branch': d['branch']}
    json.dump(INDEX, open(os.path.join(HERE, 'plays-index-v2.json' if V2 else 'plays-index.json'), 'w'), indent=1)
    return INDEX


if __name__ == '__main__':
    for k, v in build().items():
        print(k, v['duration'], {m: t for m, t in v['marks'].items()}, v['decision']['events'])
