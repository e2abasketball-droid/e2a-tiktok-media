#!/usr/bin/env python3
"""E2A LEARN 028 - POST DEFENSE AND DOUBLE TEAMS: every play of the lesson (game speed; the edit remaps time).

Alignment 4-out 1-in (coach frame: sx meters right of the basket line seen from half court, y from the baseline, rim
(0, 1.575)): O1 top, O2 right wing (the entry passer), O3 left wing, O4 left corner, O5 the post on the right block.
Xn guards On. Ball on the right wing: X2 on the ball, X1 in the gap (one pass away), X3 help side, X4 the LOW MAN in the
lane (his man is in the far corner, two passes away), X5 on the post.

Post contact: bodies 0.62-0.72 m apart (chest to back, legal: no push), the post seals with his back to the defender
('boxout' stance, arms wide, facing the ball). Passes never cross a body below 2.4 m (lobs and skips are overhead).

  deep       ch2  O5 runs for the deep spot, X5 meets him early and moves him higher; catch outside the block
  m-deep     m1   X5 late and passive: deep seal, catch on the block, drop step, layup
  behind     ex1  post high (outside the block), X5 behind, hand up; catch; turn taken away; ball back out
  threeq     ex2  ball top -> wing: X5 high-side 3/4; ball dribbled toward the corner: X5 steps OVER THE TOP to the low side
  m-contact  m2   X5 watches the ball swing and loses contact: O5 seals him, catch low, layup
  front      ex3  deep post, X5 fronts, X4 in the paint takes the lob (interception)
  m-front    m3   X5 fronts, X4 stays in the corner: lob, layup
  steal      ch6  X2 pressures, slow entry: X5 (high-side 3/4) beats the post to the ball
  bmove      ch7  catch, drop step baseline with one dribble: X5 slides, chest in front; contested shot (vertical), miss, X5 rebound
  dig        ex4  catch, middle dribble: X1 digs from the top (one pass away), O1 relocates, kick-out, X1 back under control
  m-open3    m6   same dig, X1 stays too long: open three for O1
  dbl-base   ex5/ex8  catch, first dribble to the baseline = trigger: X4 doubles from the blind side, X3 sinks to the rim,
                  X1 splits; skip to the corner: X3 closes out under control, everyone rotates
  dbl-perim  ex6/ex7  X2 doubles from the high side on the catch; O2 relocates; kick-out: X1 closes out, X3 to O1,
                  the trapper X2 sprints to the open man (O3)
  m-early    m4   X2 leaves on the pass release: one look, ball straight back out, open three
  m-rot      m5   baseline double, X3 stays home: O4 cuts to the empty rim, layup

  python3 learn/episodes/E2AL-028/plays.py   -> template/tactical/plays/e2al28-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, ball_rules, RIM, flight  # noqa: E402
from helpkit import HelpPlay, closeout, toward, smooth_tracks  # noqa: E402

ALL = {}
PLAYS = os.path.join(HERE, '..', '..', '..', 'tactical', 'plays')

OFF4 = {'O1': (0.8, 8.75), 'O2': (5.3, 6.3), 'O3': (-5.25, 6.55), 'O4': (-6.85, 1.3), 'O5': (2.95, 2.7)}
LP, HP, DEEP = (2.95, 2.7), (3.2, 3.95), (2.35, 2.0)
D_WING = {'X1': (1.55, 7.25), 'X2': (4.6, 5.7), 'X3': (-1.6, 5.0), 'X4': (-1.1, 2.45)}


def behind_of(p, d=0.66):
    """the spot d meters from the post toward the rim (defending behind)"""
    return toward(p, RIM, d)


def at_angle(p, deg, d=0.66):
    a = math.radians(deg)
    return (r3(p[0] + d * math.cos(a)), r3(p[1] + d * math.sin(a)))


def _tp(tr, t):
    if t <= tr[0][0]:
        return tr[0][1], tr[0][2]
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f
    return tr[-1][1], tr[-1][2]


def keep_gaps(d, opp=0.66, mate=0.84, passes=3):
    """post contact without interpenetration: wherever a defender comes closer than `opp` to an attacker (or a teammate
    closer than `mate`), the defender is pushed radially out to that distance (continuous: the push is the projection
    onto the circle). Bodies in contact keep 0.66 m centre to centre: chest to back, never inside each other."""
    tr = d['tracks']
    for _ in range(passes):
        for x in ['X1', 'X2', 'X3', 'X4', 'X5']:
            others = [(o, opp) for o in ['O1', 'O2', 'O3', 'O4', 'O5']] + [(y, mate) for y in ['X1', 'X2', 'X3', 'X4', 'X5'] if y > x]
            for i, (t, px, py) in enumerate(tr[x]):
                for o, dm in others:
                    ox, oy = _tp(tr[o], t)
                    dx, dy = px - ox, py - oy
                    L = math.hypot(dx, dy)
                    if 1e-6 < L < dm:
                        px, py = ox + dx / L * dm, oy + dy / L * dm
                tr[x][i] = [t, round(px, 4), round(py, 4)]
    return d


class PostPlay(HelpPlay):
    def to_dict(self):
        d = super().to_dict()
        names = {'O1': 'Top', 'O2': 'Right wing (passer)', 'O3': 'Left wing', 'O4': 'Left corner', 'O5': 'Post'}
        roles = {'X1': 'One pass away', 'X2': 'On the passer', 'X3': 'Help side', 'X4': 'Low man', 'X5': 'Post defender'}
        for pl in d['players']:
            pl['role'] = names[pl['id']] if pl['team'] == 'O' else roles[pl['id']]
        d['source'] = 'E2A Learn original teaching play (learn/episodes/E2AL-028/plays.py on helpkit/playkit); man-to-man post defense, FIBA half court.'
        d['learnMeta']['help'] = {'alignment': '4-out 1-in', 'ball': 'R_WING'}
        return d


def setup(pid, title, post=LP, x5=None, ball='O2', off=None, deff=None):
    p = PostPlay(pid, title, 'R_WING')
    o = dict(OFF4)
    o['O5'] = post
    o.update(off or {})
    dd = dict(D_WING)
    dd['X5'] = x5 or behind_of(post)
    dd.update(deff or {})
    p.start(o, dd, ball=ball)
    return p


def seal(p, t0, t1, face='ball'):
    """the post seals: back to his defender, arms wide (target), eyes on the ball"""
    p.act('O5', {'type': 'boxout', 'face': face, 'from': r3(t0), 'to': r3(t1)})


def reg(p, end=None):
    p.finish(end=end)
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'calls': getattr(p, 'calls', [])}
    d = p.to_dict()
    keep = [e['player'] for e in d['ball'] if e['type'] == 'layup']
    smooth_tracks(d, keep=keep)
    offk = keep + ['O1', 'O2', 'O3', 'O4', 'O5']
    for _ in range(3):
        keep_gaps(d, opp=0.67, mate=0.85)
        smooth_tracks(d, win=0.2, keep=offk)
    keep_gaps(d, opp=0.63, mate=0.81)
    ball_rules(d)
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    return p


def entry(p, t, to='O5', style='chest', sag=True, **kw):
    """wing entry pass into the post; X2 had pressured the passer and jumps to the ball (sags toward the middle, off
    the passing line back out) after the release"""
    if 'fl' not in kw and style != 'overhead':
        kw['fl'] = pfl(p, 'O2', to, t)
    c = p.pass_('O2', to, t, style=style, mark='entry', **kw)
    p.mark('catch', c)
    if sag:
        p.move('X2', t + 0.15, [(3.85, 6.15)], 'shuffle', tag='jumps to the ball')
    return c


def pfl(p, a, b, t, v=7.5):
    """flight time of a crisp short pass (>= 6 m/s: engine pass-speed check)"""
    pa, pb = p.pos(a, t), p.pos(b, t)
    return r3(max(0.36, math.hypot(pa[0] - pb[0], pa[1] - pb[1]) / v))


def pressure(p, t0, t1):
    p.act('X2', {'type': 'trap', 'face': 'O2', 'from': r3(t0), 'to': r3(t1)})      # active hands on the passer


# ================================================================================================ ch2: deep position
def deep(pid='e2al28-deep', title='E2AL-028 preventing deep position: meet him early, move him higher', passive=False):
    if passive:
        # V2 (QA C-028-1, FIBA art. 26): O5 starts OUTSIDE the lane (high side of the right block) and runs to the block
        # later, so that he enters, seals, catches and scores in < 2.8 s in the restricted area (V1 started at (-0.2, 3.35),
        # inside the lane from t = 0: 3.50 s). Entry, catch and layup keep their V1 times.
        p = setup(pid, title, post=(3.25, 4.3))
    else:
        p = setup(pid, title, post=(-0.2, 3.35), x5=(-0.12, 2.65))
    pressure(p, 0.0, 2.6)
    if not passive:
        p.move('O5', 0.3, [(1.55, 2.78)], 'jog', tag='runs for the deep spot')
        p.move('X5', 0.32, [(2.05, 2.2)], 'run', tag='meets him early, beats him to the spot')
        p.mark('meet', 1.0)
        p.move('O5', p.m['O5'].t + 0.05, [(3.0, 3.3)], 'adjust', dur=1.3, tag='pushed higher')
        p.move('X5', p.m['X5'].t + 0.05, [(2.55, 2.85)], 'adjust', dur=1.3, tag='holds ground, body to body')
        p.mark('fight', p.m['O5'].t - 1.3)
        seal(p, 1.0, 3.05)
        p.act('X5', {'type': 'face', 'face': 'O5', 'from': 1.0, 'to': 3.2})
        p.hold_to(3.0)
        p.mark('higher', 2.5)
        c = entry(p, 3.0)
        p.act('X5', {'type': 'contest', 'face': 'O5', 'from': r3(c - 0.4), 'to': r3(c + 0.3)})
        p.hold_to(c + 1.1)
        c2 = p.pass_('O5', 'O2', c + 1.1, fl=pfl(p, 'O5', 'O2', c + 1.1), mark='out')
        return reg(p, end=c2 + 0.9)
    # m-deep: X5 late and passive, O5 seals on the block, catch, drop step, layup
    p.move('O5', 0.55, [(3.2, 2.95), (2.72, 1.95)], 'jog', tag='runs to the block, seals deep (feet on the block)')
    p.move('X5', 1.15, [(1.75, 2.62)], 'walk', tag='late, passive (watches)')
    seal(p, max(1.6, p.m['O5'].t), 2.85)
    p.hold_to(2.4)
    c = entry(p, 2.4, style='bounce')
    p.mark('deepcatch', c)
    p.layup('O5', c + 0.35, finish=(0.6, 1.35), mark='layup')
    p.move('X5', c + 0.35, [(1.35, 2.2)], 'adjust', tag='too late')
    return reg(p)


# ================================================================================================ ex1: behind
def behind():
    p = setup('e2al28-behind', 'E2AL-028 example 1: defending behind (post high, outside the block)', post=HP)
    pressure(p, 0.0, 1.1)
    seal(p, 0.0, 0.75)
    p.act('X5', {'type': 'contest', 'face': 'O5', 'from': 0.3, 'to': 1.9})       # one hand up to bother the catch
    p.hold_to(1.1)
    c = entry(p, 1.1)
    p.hold_to(c + 0.9)
    # tries to turn baseline: one pivot step; X5 slides, chest on him, keeps his back to the rim
    p.move('O5', c + 0.9, [(3.5, 3.62)], 'adjust', dur=0.5, tag='pivot: tries to turn baseline')
    p.act('O5', {'type': 'face', 'face': 'rim', 'from': r3(c + 0.95), 'to': r3(c + 1.7)})
    p.move('X5', c + 0.98, [(2.98, 3.13)], 'adjust', dur=0.5, tag='slides: takes away the turn')
    p.mark('turn', c + 0.9)
    p.hold_to(c + 2.0)
    c2 = p.pass_('O5', 'O2', c + 2.0, fl=pfl(p, 'O5', 'O2', c + 2.0), mark='out')
    p.move('O5', c2 + 0.1, [(3.2, 3.95)], 'adjust', tag='back to the post')
    return reg(p, end=c2 + 1.0)


# ================================================================================================ ex2: three-quarter
def threeq(pid='e2al28-threeq', title='E2AL-028 example 2: three-quarter denial, step over the top', lose=False):
    HI = at_angle(LP, 88)                       # high side (ball on the wing)
    p = setup(pid, title, post=LP, ball='O1', x5=at_angle(LP, 135, 0.64),
              deff={'X1': (0.45, 7.9), 'X2': (4.25, 6.35)})
    seal(p, 0.0, 6.2)
    c = p.pass_('O1', 'O2', 0.6, mark='swing')
    p.move('X1', 0.72, [(1.55, 7.25)], 'shuffle', tag='jump to the gap')
    p.move('X2', 0.7, [D_WING['X2']], 'closeout', tag='on the ball')
    if lose:
        # watches the ball swing: stands up on the top side, loses contact -> O5 seals him, ball to the low hand
        p.move('X5', 0.8, [(2.55, 3.6)], 'walk', tag='watches the ball, loses contact')
        p.act('X5', {'type': 'relax', 'face': 'ball', 'from': 1.0, 'to': 2.1})
        p.move('O5', 1.5, [(3.05, 2.85)], 'adjust', tag='seals him on the top side')
        p.mark('lose', 0.8)
        pressure(p, c, c + 0.8)
        p.hold_to(c + 0.85)
        c2 = p.pass_('O2', 'O5', c + 0.85, style='bounce', mark='entry')
        p.mark('catch', c2)
        p.layup('O5', c2 + 0.35, finish=(0.75, 1.3))
        p.move('X5', c2 + 0.7, [(1.7, 2.6)], 'run', tag='chases, too late')
        return reg(p)
    p.move('X5', 0.72, [HI], 'adjust', tag='three-quarter, high side')
    p.mark('hi', 0.72)
    pressure(p, c, c + 0.7)
    p.hold_to(c + 0.7)
    # ball toward the corner: two dribbles; X5 steps OVER THE TOP (in front of the post) to the low side
    corner = (6.35, 3.15)
    e = p.dribble('O2', c + 0.7, c + 1.9, [corner], 'jog', mark='down')
    p.move('X2', c + 0.8, [toward(corner, RIM, 0.92)], 'shuffle', tag='stays on the ball')
    LO = at_angle(LP, -45)
    FR = at_angle(LP, 18, 0.82)
    p.move('X5', c + 1.0, [FR, LO], 'adjust', dur=1.0, tag='steps over the top, in front')
    p.mark('over', c + 1.0)
    # back up to the wing: X5 steps back over the top to the high side
    e2 = p.dribble('O2', e, e + 1.3, [(5.45, 6.0)], 'jog', mark='up')
    p.move('X2', e + 0.1, [(4.7, 5.45)], 'shuffle', tag='stays on the ball')
    p.move('X5', e + 0.35, [FR, HI], 'adjust', dur=0.95, tag='back over the top')
    p.hold_to(e2 + 0.3)
    c3 = p.pass_('O2', 'O1', e2 + 0.3, mark='reverse')
    p.move('X2', c3, [(4.25, 6.35)], 'shuffle', tag='jump to the ball')
    p.move('X1', c3 - 0.2, [(0.45, 7.9)], 'closeout', tag='to the ball')
    return reg(p, end=c3 + 1.0)


# ================================================================================================ ex3: full front
def front(pid='e2al28-front', title='E2AL-028 example 3: full-front denial, weak-side help takes the lob', help_=True):
    O2 = (5.75, 4.3)
    post = (2.75, 2.2)          # V2 (C-028-1): centre just outside the lane line (V1 2.5: inside the lane from t = 0)
    x5 = toward(post, O2, 0.66)
    deff = {'X2': (4.95, 4.85), 'X1': (1.9, 6.55), 'X3': (-1.6, 4.4), 'X4': (-0.6, 2.3) if help_ else (-5.95, 1.55)}
    p = setup(pid, title, post=post, x5=x5, off={'O2': O2}, deff=deff)
    seal(p, 0.0, 1.45)
    pressure(p, 0.0, 1.4)
    p.mark('front', 0.3)
    p.hold_to(1.4)
    if help_:
        c = p.pass_('O2', 'X4', 1.4, style='overhead', arc=3.2, fl=0.78, mark='lob')
        p.act('O5', {'type': 'face', 'face': 'X4', 'from': 1.6, 'to': 3.0})
        p.move('X4', 1.2, [(1.0, 1.25), (2.25, 1.02)], 'run', tag='weak-side help: takes the lob')
        p.call(1.45, 'X4', 'LOB!')
        p.guard('X4', 'O5', 1.45)
        p.mark('steal', c)
        return reg(p, end=c + 1.4)
    c = p.pass_('O2', 'O5', 1.4, style='overhead', arc=3.2, fl=0.72, mark='lob')
    p.move('O5', 1.5, [(2.35, 1.35)], 'adjust', tag='turns, catches the lob (baseline side)')
    p.mark('catch', c)
    p.layup('O5', c + 0.3, finish=(0.55, 1.4))
    p.move('X5', 2.0, [(2.85, 2.25)], 'adjust', tag='beaten over the top')
    return reg(p)


# ================================================================================================ ch6: the entry pass
def steal():
    HI = at_angle(LP, 88)
    p = setup('e2al28-steal', 'E2AL-028 entry pass: pressure on the passer, X5 beats the post to the ball', x5=HI)
    seal(p, 0.0, 1.6)
    pressure(p, 0.0, 1.55)
    p.hold_to(1.5)
    tgt = (3.52, 3.62)                          # on the line O2 -> O5, in front of the post
    c = p.pass_('O2', 'X5', 1.5, fl=0.52, mark='entry')
    p.move('X5', 1.56, [tgt], 'adjust', dur=0.6, tag='reads the pass, beats him to the ball')
    p.mark('steal', c)
    p.call(c, 'X5', 'BALL!')
    p.move('O5', c, [(3.1, 2.9)], 'adjust', tag='turns, too late')
    return reg(p, end=c + 1.4)


# ================================================================================================ ch7: baseline move
def bmove():
    p = setup('e2al28-bmove', 'E2AL-028 baseline move: slide, chest in front, vertical contest')
    seal(p, 0.0, 0.75)
    pressure(p, 0.0, 0.8)
    p.hold_to(0.8)
    c = entry(p, 0.8)
    p.hold_to(c + 0.55)
    e = p.dribble('O5', c + 0.55, c + 1.15, [(2.75, 1.62)], 'jog', mark='drop')
    p.move('X5', c + 0.5, [toward((2.75, 1.62), RIM, 0.74)], 'shuffle', tag='slides, chest in front, cuts him off')
    p.act('O5', {'type': 'face', 'face': 'rim', 'from': r3(e), 'to': r3(e + 1.2)})
    p.hold_to(e + 0.55)
    p.mark('cut', e)
    rim = p.miss('O5', r3(e + 0.55), hit=0.15, mark='shot')
    p.act('X5', {'type': 'contest', 'face': 'O5', 'from': r3(e + 0.45), 'to': r3(rim)})    # arms straight up
    p.mark('vertical', e + 0.55)
    p.rebound('X5', r3(rim + 0.55))
    xp = p.pos('X5', rim + 0.55)
    q = toward(xp, RIM, 0.26)
    p.ball[-1]['to'] = [r3(-q[0]), r3(q[1]), 2.6]    # catch in front of his chest (engine frame), no snap into the chin (E2AL-016)
    return reg(p, end=rim + 1.6)


# ================================================================================================ ex4: the dig
def dig(pid='e2al28-dig', title='E2AL-028 example 4: middle move, X1 digs from the top and recovers', stay=False):
    p = setup(pid, title)
    seal(p, 0.0, 0.75)
    pressure(p, 0.0, 0.8)
    p.hold_to(0.8)
    c = entry(p, 0.8)
    p.hold_to(c + 0.5)
    mid = (1.78, 3.35)
    e = p.dribble('O5', c + 0.5, c + 1.25, [mid], 'jog', mark='middle')
    p.move('X5', c + 0.45, [toward(mid, RIM, 0.74)], 'shuffle', tag='stays between him and the rim')
    dspot = (1.8, 4.55)
    p.move('X1', c + 0.6, [dspot], 'run', tag='digs: hand at the ball')
    p.act('X1', {'type': 'help', 'face': 'O5', 'from': r3(c + 1.15), 'to': r3(e + 0.5)})
    p.call(c + 0.7, 'X1', 'DIG!')
    p.mark('dig', c + 0.6)
    O1n = (-1.55, 8.2)
    p.move('O1', c + 0.8, [O1n], 'jog', tag='relocates into the open space')
    p.act('O5', {'type': 'face', 'face': 'O1', 'from': r3(e), 'to': r3(e + 0.4)})
    p.hold_to(e + 0.4)
    k = r3(e + 0.4)
    if not stay:
        # V2 (QA C-028-1): after the kick-out the post steps back out of the lane (V1 stayed at the middle spot: 3.68 s)
        p.move('O5', k + 0.15, [(3.05, 3.0)], 'adjust', tag='steps out of the lane')
        cs = toward(O1n, RIM, 1.0)
        p.move('X1', e + 0.02, [toward(cs, dspot, 1.1)], 'run', tag='recovers')
        p.move('X1', p.m['X1'].t, [cs], 'adjust', tag='closeout: chop steps')
        p.call(e + 0.1, 'X1', 'BACK!')
    c2 = p.pass_('O5', 'O1', k, mark='kick')
    p.mark('kick_c', c2)
    if stay:
        p.shot('O1', r3(c2 + 0.45), three=True)
        p.claim(type='open', player='O1', at='shot', min=2.5, says='the digger stayed: open three')
        return reg(p)
    p.hold_to(c2 + 1.3)
    return reg(p, end=c2 + 1.6)


# ================================================================================================ ex5 / ex8: baseline double
def dbl_base(pid='e2al28-dbl-base', title='E2AL-028 example 5 + 8: baseline double after the first dribble, skip, closeout', rotate=True):
    p = setup(pid, title)
    seal(p, 0.0, 0.75)
    pressure(p, 0.0, 0.8)
    p.hold_to(0.8)
    c = entry(p, 0.8)
    p.hold_to(c + 0.55)
    tr = c + 0.55
    e = p.dribble('O5', tr, tr + 0.6, [(3.35, 1.82)], 'jog', mark='trigger')
    p.move('X5', tr - 0.05, [(2.78, 2.34)], 'shuffle', tag='slides, takes away the middle')
    p.move('X4', tr + 0.05, [(1.2, 1.3), (2.78, 1.22)], 'run', tag='low man: double from the baseline (blind side)')
    p.call(tr + 0.1, 'X4', 'TRAP!')
    p.guard('X4', 'O5', tr + 0.05)
    p.act('X4', {'type': 'trap', 'face': 'O5', 'from': r3(tr + 1.25), 'to': r3(tr + 2.6)})
    p.act('X5', {'type': 'trap', 'face': 'O5', 'from': r3(e), 'to': r3(tr + 2.6)})
    p.mark('trap', tr + 1.2)
    if rotate:
        p.move('X3', tr + 0.15, [(-0.95, 2.55)], 'run', tag='sinks: protects the rim')
        p.call(tr + 0.25, 'X3', 'I GOT THE RIM!')
        p.move('X1', tr + 0.2, [(-1.45, 6.25)], 'run', tag='splits O1 and O3')
        p.mark('sink', tr + 0.15)
    else:
        p.move('X3', tr + 0.2, [(-4.45, 6.0)], 'shuffle', tag='stays home: nobody on the rim')
        p.move('X1', tr + 0.2, [(0.95, 7.55)], 'shuffle', tag='stays home')
    p.move('X2', tr + 0.2, [(4.4, 5.25)], 'shuffle', tag='sags to the ball')
    # picks up, pivots away from the trap (<= 0.45 m) to open the angle
    p.hold_to(e + 0.5)
    p.move('O5', e + 0.1, [(3.62, 2.12)], 'adjust', dur=0.55, tag='pivots away from the trap')
    p.move('X5', e + 0.25, [(3.08, 2.6)], 'adjust', tag='trap')
    p.move('X4', p.m['X4'].t + 0.05, [(3.1, 1.42)], 'adjust', tag='trap')
    if not rotate:
        # mistake: nobody rotates; O4 cuts baseline into the empty paint, lob over the trap, layup
        p.move('O4', tr + 0.3, [(-3.6, 1.0), (-1.0, 2.1)], 'cut', tag='cuts to the empty rim')
        p.hold_to(e + 1.2)
        c2 = p.pass_('O5', 'O4', e + 1.2, style='overhead', arc=3.0, fl=0.72, mark='skip')
        p.mark('cut_c', c2)
        p.layup('O4', c2 + 0.35, finish=(-0.55, 1.4))
        return reg(p)
    p.hold_to(e + 1.4)
    k = r3(e + 1.4)
    # V2 (QA C-028-2, SYS-2): the skip is capped at a 3.4 m apex (V1 flew 1.5 s, apex 4.42 m), so it lands ~0.5 s sooner.
    # The rotation keeps (most of) its V1 margin at the catch: every reaction starts earlier by the flight time saved, at
    # most 0.4 s (the defence reads the passer's pivot and look). The catch is still met by a controlled closeout.
    pa, pb = p.pos('O5', k), p.pos('O4', k + 0.6)
    fl_v1 = flight('overhead', math.hypot(pa[0] - pb[0], pa[1] - pb[1]))
    c2 = p.pass_('O5', 'O4', k, style='overhead', arc=3.4, mark='skip')
    q = r3(k - min(0.4, max(0.0, fl_v1 - (c2 - k))))
    closeout(p, 'X3', q + 0.12, (-5.9, 2.1), chop=1.3)
    p.act('X3', {'type': 'contest', 'face': 'O4', 'from': r3(c2 - 0.1), 'to': r3(c2 + 1.0)})    # high hand
    p.call(k + 0.15, 'X3', 'BALL!')
    p.move('X1', q + 0.2, [toward((-5.25, 6.55), RIM, 1.0)], 'run', tag='rotates to the wing')
    p.move('X2', q + 0.25, [(1.9, 6.6)], 'run', tag='rotates to the middle (top and wing)')
    p.move('X4', q + 0.15, [(1.6, 1.55), (0.75, 2.6)], 'run', tag='the trapper sprints back: rim and the open man')
    p.move('X5', q + 0.75, [behind_of((3.62, 2.12))], 'adjust', tag='back on his man')
    p.guard('X4', 'O2', q + 0.5)
    p.guard('X1', 'O3', q + 1.4)
    p.guard('X3', 'O4', q + 0.5)
    p.mark('closeout', q + 0.12)
    p.hold_to(c2 + 1.6)
    return reg(p, end=c2 + 1.9)


# ================================================================================================ ex6 / ex7: perimeter double
def dbl_perim(pid='e2al28-dbl-perim', title='E2AL-028 example 6 + 7: double from the perimeter on the catch, kick-out, rotation', early=False):
    p = setup(pid, title, x5=at_angle(LP, -138))
    seal(p, 0.0, 0.75)
    pressure(p, 0.0, 0.8)
    p.hold_to(0.8)
    c = entry(p, 0.8, sag=False)
    go = 0.82 if early else c - 0.05
    p.move('X2', go, [(2.45, 3.48)], 'run', tag='drops to double from the high side')
    p.call(go + 0.05, 'X2', 'DOUBLE!')
    p.mark('double', go)
    O2n = (6.2, 4.6)
    p.move('O2', 0.95, [O2n], 'jog', tag='relocates: opens the passing lane')
    p.act('X2', {'type': 'trap', 'face': 'O5', 'from': r3(go + 0.7), 'to': r3(c + 1.5)})
    p.act('X5', {'type': 'trap', 'face': 'O5', 'from': r3(c + 0.2), 'to': r3(c + 1.5)})
    if early:
        p.act('O5', {'type': 'face', 'face': 'O2', 'from': r3(c + 0.05), 'to': r3(c + 0.7)})
        p.hold_to(c + 0.7)
        c2 = p.pass_('O5', 'O2', c + 0.7, mark='kick', min_hold=0.6)
        p.mark('kick_c', c2)
        p.shot('O2', r3(c2 + 0.45), three=True)
        p.claim(type='open', player='O2', at='shot', min=2.5, says='early double: the passer is open')
        return reg(p)
    p.move('X1', c + 0.1, [(3.25, 6.85)], 'shuffle', tag='splits O1 and O2')
    p.move('X3', c + 0.15, [(-0.6, 6.4)], 'shuffle', tag='splits O1 and O3')
    p.mark('rotate0', c + 0.1)
    p.hold_to(c + 0.9)
    p.move('O5', c + 0.6, [(3.22, 2.95)], 'adjust', dur=0.5, tag='pivots toward the passer')
    p.act('O5', {'type': 'face', 'face': 'O2', 'from': r3(c + 0.9), 'to': r3(c + 1.4)})
    p.hold_to(c + 1.4)
    k = r3(c + 1.4)
    c2 = p.pass_('O5', 'O2', k, mark='kick')
    p.mark('kick_c', c2)
    closeout(p, 'X1', k + 0.08, toward(O2n, RIM, 1.0), chop=1.2)
    p.call(k + 0.1, 'X1', 'BALL!')
    p.move('X3', k + 0.15, [toward((0.8, 8.75), RIM, 1.0)], 'run', tag='rotates up to the top')
    p.move('X2', k + 0.12, [(-1.3, 5.6), toward((-5.25, 6.55), RIM, 1.2)], 'sprint', tag='the trapper sprints to the open man')
    p.move('X5', k + 0.1, [behind_of((3.22, 2.95))], 'adjust', tag='back on his man')
    p.guard('X1', 'O2', k)
    p.guard('X3', 'O1', k + 0.6)
    p.guard('X2', 'O3', k + 0.8)
    p.mark('sprint', k + 0.12)
    p.hold_to(c2 + 2.4)
    return reg(p, end=c2 + 2.6)


def main():
    deep()
    deep('e2al28-m-deep', 'E2AL-028 mistake 1: allowing the deep catch', passive=True)
    behind()
    threeq()
    threeq('e2al28-m-contact', 'E2AL-028 mistake 2: losing contact before the entry pass', lose=True)
    front()
    front('e2al28-m-front', 'E2AL-028 mistake 3: fronting without weak-side help', help_=False)
    steal()
    bmove()
    dig()
    dig('e2al28-m-open3', 'E2AL-028 mistake 6: the helper stays too long, open three', stay=True)
    dbl_base()
    dbl_base('e2al28-m-rot', 'E2AL-028 mistake 5: poor rotation behind the trap', rotate=False)
    dbl_perim()
    dbl_perim('e2al28-m-early', 'E2AL-028 mistake 4: double-teaming too early', early=True)
    json.dump({k: v for k, v in ALL.items()}, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    for k, v in ALL.items():
        print(k, v['duration'], {m: t for m, t in v['marks'].items() if m not in ('start', 'end')})


if __name__ == '__main__':
    main()
