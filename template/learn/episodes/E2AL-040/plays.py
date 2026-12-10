#!/usr/bin/env python3
"""E2A LEARN 040 - THE TRIANGLE-AND-TWO DEFENSE: every play of the lesson (game speed; the edit remaps time).

Built with learn/lib/tri2.py (TriPlay on the shared hybrid kit boxone.py of E2AL-032: zone table + chasers via
stagger.chase()). Coach frame: sx metres to the right of the basket line seen from half court, y from the baseline.
  X1 chaser on target O1 . X2 chaser on target O2 . triangle: X5 top, X3 low left, X4 low right (one high, two low)
Offence: O1 point guard (target), O2 right-wing scorer (target), O3 left wing, O4 left corner, O5 big (right dunker).

  python3 learn/episodes/E2AL-040/plays.py   -> template/tactical/plays/e2al40-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, R4, SPOTS, RIM  # noqa: E402
from tri2 import TriPlay, TriInvPlay, tri_spots, deny_spot, dist  # noqa: E402
from spacing import front, unit, man_spot  # noqa: E402

ALL = {}
S = SPOTS
ALIGN = {'O1': (0.0, 8.9), 'O2': (5.0, 7.0), 'O3': (-5.0, 7.0), 'O4': (-6.7, 1.3), 'O5': (3.1, 1.15)}
ROLES = {'O1': 'Target 1 (point guard)', 'O2': 'Target 2 (scorer)', 'O3': 'Wing', 'O4': 'Corner', 'O5': 'Big'}


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    return p


def new(pid, title, off=None, ball='O1', key='TOP', d0=None, cls=TriPlay):
    a = dict(ALIGN)
    a.update(off or {})
    c0 = {x: front(a[o], 1.0) for x, o in (('X1', 'O1'), ('X2', 'O2')) if o == ball}
    return cls(pid, title, a, ball=ball, key=key, roles=ROLES, d0=d0, c0=c0)


def pass_tri(p, a, b, t, key, onball=None, style='chest', over=None, react=None, mark=None, **kw):
    """pass + the triangle reacts while the ball is in the air"""
    c = p.pass_(a, b, t, style=style, mark=mark, **kw)
    if key:
        p.box(p.ball[-1]['t0'], key, catch=c, onball=onball, over=over, react=react)
    return c


def holders(p):
    """[(t_catch, holder)] from the authored ball events"""
    out = [(0.0, p.align['ball'])]
    for e in p.ball:
        if e['type'] == 'pass':
            out.append((e['t0'], ('air', e['to'])))
            out.append((e['t1'], e['to']))
        elif e['type'] in ('shot', 'layup'):
            out.append((e['t0'], None))
    return out


def stances(p, o, t_end, near=7.4, man=None):
    """chaser stance schedule for target o: on the ball / deny (one pass away, < near m) / sag (two passes away).
    The stance changes when the ball is released (he moves on the flight of the ball)."""
    sch = []
    for t, h in holders(p):
        if t > t_end:
            break
        if isinstance(h, tuple):
            h = h[1]
            t = t + 0.05
        if h is None:
            st = 'sag'
        elif h == o:
            st = 'onball'
        else:
            bp, op = p.m[h].at(t + 0.6), p.m[o].at(t + 0.6)
            # two passes away: a SHORT sag (30 % toward the ball-rim point): helps, still one step from denying
            st = 'deny' if dist(bp, op) < near else ('help', man_spot(op, bp, sag=0.3))
        if not sch or sch[-1][1] != st:
            sch.append((r3(t), st))
    return sch or [(0.0, 'deny')]


def chasers(p, t1, extra=None, only=('X1', 'X2'), **kw):
    for x, o in (('X1', 'O1'), ('X2', 'O2')):
        if x not in only:
            continue
        sch = (extra or {}).get(x) or stances(p, o, t1)
        kk = {'avoid': [q for q in ('X1', 'X2', 'X3', 'X4', 'X5') if q != x]}
        kk.update(kw.get(x, {}))
        p.chase(x, o, 0.0, t1, sch, **kk)


# =================================================================================================== ROTATIONS
def rotations(pid, title):
    """top -> left wing -> corner -> back to the wing -> high post (O5 flashes) -> weak-side corner (O4 relocates along
    the baseline). The triangle follows its table; X1 / X2 deny one pass away, sag two passes away."""
    p = new(pid, title)
    c = pass_tri(p, 'O1', 'O3', 1.3, 'L_WING', onball='X5', mark='p_wing')
    c = pass_tri(p, 'O3', 'O4', c + 1.3, 'L_CORNER', onball='X3', mark='p_corner')
    c = pass_tri(p, 'O4', 'O3', c + 1.3, 'L_WING', onball='X5', mark='p_back')
    # O5 flashes to the high post, O4 relocates along the baseline to the weak-side corner
    p.lmove('O5', c - 0.4, [(1.6, 3.6), (0.0, 5.35)], 'cut', tag='flashes to the high post')
    p.lmove('O4', c + 0.1, [(-4.5, 0.75), (0.0, 0.7), (4.5, 0.75), (6.7, 1.3)], 'run', tag='baseline relocation')
    c = pass_tri(p, 'O3', 'O5', p.m['O5'].t - 0.25, 'HIGH_POST', onball='X5', mark='p_hp')
    c = pass_tri(p, 'O5', 'O4', max(c + 1.1, p.m['O4'].t - 0.4), 'R_CORNER', onball='X4', mark='p_weak')
    p.hold_to(c + 1.6)
    chasers(p, c + 1.6)
    return reg(p, chapter=5)


def triple(p, pid, c, dur=1.2):
    p.act(pid, {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(c + dur)})


# =================================================================================================== VARIATION: TWO HIGH, ONE LOW
def inverted(pid, title):
    """two high, one low: strong on the perimeter. Ball to the corner: the low man must close out, the rim is empty and
    the big cuts baseline behind him"""
    p = new(pid, title, cls=TriInvPlay)
    c = pass_tri(p, 'O1', 'O3', 1.2, 'L_WING', onball='X3', mark='p_wing')
    c = pass_tri(p, 'O3', 'O4', c + 1.2, 'L_CORNER', onball='X5', mark='p_corner')
    p.breaks(c - 0.6, c + 4.0, 'taught weakness: two high one low, the only low defender closes out to the corner')
    p.lmove('O5', c + 0.15, [(1.6, 1.0), (-0.6, 0.85)], 'cut', tag='baseline cut behind the closeout')
    fin = (-0.55, 1.35)
    tc = p.catch_on_run('O5', c + 0.4, fin, 2.0)
    c2 = p.lead_pass('O4', 'O5', tc, style='bounce', mark='p_dive')
    p.layup('O5', c2, finish=fin)
    p.claim(type='open', player='O5', at='p_dive_c', min=1.0, says='two high one low: the baseline is open')
    p.lmove('X4', c2 - 0.3, [(-1.0, 3.3)], 'run', tag='too late')
    chasers(p, c2 + 1.6)
    return reg(p, chapter=2)


# =================================================================================================== DENY
def deny(pid, title):
    """one pass away: X2 denies the V-cut of O2 (hand in the lane). The ball is swung to the other side: X2 sags (two
    passes away), X1 denies O1 one pass away from the new holder"""
    p = new(pid, title)
    p.dribble('O1', 0.4, 1.6, [(1.1, 8.75)], 'walk', mark='dribble')
    p.walk('O2', 0.3, [(5.7, 5.2)], tag='sells the cut')
    t = p.plant('O2', p.m['O2'].t, 0.12)
    p.cut('O2', t, [(5.15, 7.4)], 'cut', name='vcut', tag='V-cut: denied')
    p.mark('vcut', t)
    c = pass_tri(p, 'O1', 'O3', p.m['O2'].t + 0.3, 'L_WING', onball='X5', style='overhead', mark='p_swing')
    p.hold_to(c + 2.0)
    chasers(p, c + 2.0, extra={'X2': [(0.0, 'deny'), (p.marks['p_swing'] + 0.1, ('help', man_spot((5.15, 7.4), (-5.0, 7.0), sag=0.3)))]})
    return reg(p, chapter=3)


# =================================================================================================== NON-TARGET SCREEN FOR A TARGET
def offscreen(pid, title, mistake=False):
    """O5 (non-target) sets a down screen for target O2. Right way: X2 chases OVER the screen; X4 (the zone defender whose
    area it is) bumps the cutter one step and recovers to his spot; late catch on the wing, X2 contests the three (miss).
    mistake=True: X4 switches onto the target and X2 takes the screener - O5 slips to the empty rim, layup."""
    p = new(pid, title, off={'O3': (-0.2, 8.7), 'O1': (-5.0, 7.0), 'O2': (3.55, 1.9), 'O5': (2.1, 5.3)}, ball='O3', key='TOP_ON',
            d0={'X2': (2.75, 2.5)})
    spot = (3.75, 4.35)
    p.set_at('O5', 1.0, 30.0, spot, 'walk', target='X2', label='screen')
    p.mark('set', 1.0)
    go = p.plant('O2', 1.05, 0.12)
    end = p.cut('O2', go, [(4.5, 3.4), (4.8, 5.0), (5.0, 6.85)], 'cut', name='offscreen', tag='comes off the down screen')
    p.mark('go', go)
    if not mistake:
        p.chase('X2', 'O2', 0.0, end + 2.2, [(0.0, 'hip'), (end - 0.2, 'onball')], screens=['O5'], side='over', avoid=['X4', 'X5'],
                lag=0.18, see={'O5': 1.0})
        p.bump('X4', go + 0.35, (3.0, 3.05), 'TOP_ON', hold=0.25)
        rel = r3(end + 0.1)
        p.hold_to(rel)
        c = p.pass_('O3', 'O2', rel, style='chest', mark='p_wing')
        p.box(rel, 'R_WING_T', catch=c, only=['X5', 'X3'])
        triple(p, 'O2', c)
        p.miss('O2', r3(c + 0.6), hit=0.15, three=True)
        p.mark('contest', c + 0.5)
        chasers(p, c + 2.0, extra={'X1': [(0.0, 'deny')], 'X2': [(0.0, 'hip')]}, X2={})
    else:
        # the zone defender switches onto the target: X4 runs out with O2, X2 stays on the screener
        p.breaks(go, go + 4.5, 'taught mistake: zone defender switches onto a target')
        p.lmove('X4', go + 0.3, [(2.5, 3.6), (3.0, 5.3), (4.4, 6.15)], 'run', tag='switches onto the target (mistake)')
        p.guard('X4', 'O2', go + 0.3)
        p.guard('X2', 'O5', go + 0.3)
        p.mark('switch', go + 0.3)
        p.m['O5'].hold(end - 0.2)
        p._screen_body('O5')['t_off'] = r3(end - 0.25)
        p.lmove('O5', end - 0.15, [(2.6, 3.2), (1.0, 2.1)], 'cut', tag='slips to the empty rim')
        p.chase('X2', 'O2', 0.0, go + 0.3, [(0.0, 'hip')], screens=['O5'], side='over', avoid=['X4', 'X5'], lag=0.18)
        p.stop('X2', go + 0.6, 0.6)
        p.lmove('X2', end + 0.15, [(2.9, 3.75), (2.2, 3.35)], 'run', tag='chases the slip: too late')
        fin = (0.55, 1.4)
        tc = p.catch_on_run('O5', end, fin, 2.2)
        c = p.lead_pass('O3', 'O5', tc, style='bounce', mark='p_slip')
        p.layup('O5', c, finish=fin)
        p.lmove('X3', c - 0.3, [(-0.4, 2.2)], 'shuffle', tag='too late')
        p.claim(type='open', player='O5', at='p_slip_c', min=0.6, says='the zone defender left his area')
        chasers(p, c + 1.6, extra={'X1': [(0.0, 'deny')]}, only=('X1',))
    return reg(p, chapter=3)


# =================================================================================================== A TARGET CATCHES
def tcatch(pid, title, over=False):
    """O2 beats the denial and catches on the right wing. X2 closes out under control; X5 shades the gap one step. O2
    drives middle: X5 stunts, X4 at the rim; O2 kicks back out, everyone recovers (right way). over=True: X5 AND X4 double
    the drive, the big is left alone at the rim: dump-off, layup (taught mistake)."""
    p = new(pid, title)
    p.walk('O2', 0.2, [(5.6, 5.4)], tag='sells the cut')
    t = p.plant('O2', p.m['O2'].t, 0.12)
    p.cut('O2', t, [(5.05, 7.05)], 'cut', name='vcut', tag='V-cut')
    c = pass_tri(p, 'O1', 'O2', p.m['O2'].t - 0.55, 'R_WING_T', mark='p_target')
    p.hold_to(c + 0.9)
    d0 = c + 0.9
    p.mark('drive', d0)
    if not over:
        e = p.dribble('O2', d0, d0 + 1.5, [(3.9, 6.25), (3.05, 5.45)], 'run', mark='drive')
        p.stunt('X5', d0 + 0.2, (2.35, 5.0), 'R_WING_T', hold=0.3)
        p.bump('X4', d0 + 0.3, (1.55, 2.6), (2.55, 2.4), hold=0.4, what='rim')
        rel = r3(e + 0.5)
        p.hold_to(rel)
        c2 = pass_tri(p, 'O2', 'O3', rel, 'L_WING', onball='X5', style='overhead', mark='p_kick')
        p.hold_to(c2 + 1.6)
        chasers(p, c2 + 1.6, extra={'X2': [(0.0, 'deny'), (c - 0.1, 'onball'), (rel + 0.2, ('help', man_spot((3.05, 5.45), (-5.0, 7.0), sag=0.25)))]})
        p.mark('recovered', c2 + 1.0)
    else:
        e = p.dribble('O2', d0, d0 + 1.5, [(3.9, 5.9), (3.0, 4.6)], 'run', mark='drive')
        p.breaks(d0, e + 2.0, 'taught mistake: double team on the target')
        p.lmove('X5', d0 + 0.2, [(1.95, 4.9)], 'run', tag='doubles (mistake)')
        p.lmove('X4', d0 + 0.3, [(2.15, 3.75)], 'run', tag='doubles too (mistake)')
        p.lmove('O5', d0 + 0.6, [(2.0, 1.25)], 'jog', tag='steps to the open rim')
        rel = r3(e + 0.45)
        p.hold_to(rel)
        c2 = p.pass_('O2', 'O5', rel, style='bounce', mark='p_dump')
        p.layup('O5', c2, finish=(0.75, 1.35))
        p.lmove('X3', c2 - 0.2, [(0.0, 1.9)], 'shuffle', tag='too late')
        p.claim(type='open', player='O5', at='p_dump_c', min=1.0, says='the double team left the rim')
        chasers(p, c2 + 1.6, extra={'X2': [(0.0, 'deny'), (c - 0.1, 'onball'), (d0 + 0.1, 'hip'), (e - 0.35, ('help', (3.85, 5.35)))]}, X2={'avoid': ['X1', 'X3']})
    return reg(p, chapter=6)


# =================================================================================================== TWO-PLAYER ACTIONS BETWEEN THE TARGETS
def swchase(p, ts, t1, pre=None, post=None, kw1=None, kw2=None):
    """the chasers switch at ts (called early): X1 O1 -> O2, X2 O2 -> O1. pre / post: {x: stances} overrides."""
    pre, post = pre or {}, post or {}
    av = {x: [q for q in ('X1', 'X2', 'X3', 'X4', 'X5') if q != x] for x in ('X1', 'X2')}
    for x, o in (('X1', 'O1'), ('X2', 'O2')):
        p.chase(x, o, 0.0, ts, pre.get(x) or stances(p, o, ts), avoid=av[x], **((kw1 or {}).get(x, {})))
    p.switch(ts, why='screen between the targets: switch called early')
    p.mark('switch', ts)
    for x, o in (('X1', 'O2'), ('X2', 'O1')):
        p.chase(x, o, ts, t1, post.get(x) or stances(p, o, t1), avoid=av[x], lag=0.2, **((kw2 or {}).get(x, {})))


def bscreen(pid, title, mistake=False):
    """O2 comes up and sets a ball screen for O1 at the top. Right way: the chasers SWITCH, called early - X2 jumps out in
    front of the dribble, X1 takes the screener who pops; the zone stays home. mistake=True: nobody calls it, both chasers
    go with the ball, O2 pops to the top wide open: catch and three."""
    p = new(pid, title, d0={'X2': (3.9, 6.2)})
    spot = (0.85, 8.1)
    t_set = 2.1
    p.set_at('O2', t_set, t_set + 0.9, spot, 'jog', target='X1', label='ball screen', hit=False)
    p.mark('set', t_set)
    d0 = t_set + 0.25
    e = p.dribble('O1', d0, d0 + 1.6, [(1.95, 8.8), (3.0, 7.6)], 'jog', mark='dribble')
    p.box(d0 + 0.3, {'X5': (0.95, 6.5), 'X3': (-1.85, 2.55), 'X4': (2.0, 2.6)})
    p.lmove('O2', (e + 0.2) if mistake else (t_set + 0.95), [(0.65, 8.95), (-1.1, 9.15)] if mistake else [(-0.2, 9.0), (-1.1, 9.1)], 'jog',
            tag='pops to the top')
    if not mistake:
        ts = t_set - 0.2
        p.hold_to(e + 1.2)
        rel = r3(e + 1.2)
        p.dribble('O1', rel, rel + 1.3, [(2.2, 8.4)], 'walk', mark='reset')
        p.box(rel, 'TOP')
        p.mark('contained', e)
        RIMP = (0.0, 1.575)
        p.chase('X1', 'O1', 0.0, ts, [(0.0, 'onball')], avoid=['X2', 'X3', 'X4', 'X5'])
        p.lmove('X2', 0.3, [(3.1, 6.75), (2.3, 6.95)], 'jog', tag='trails the screener')
        p.switch(ts, why='ball screen between the targets: switch called early')
        p.mark('switch', ts)
        p.lmove('X2', ts - 0.25, [(2.05, 7.45)], 'shuffle', tag='jumps out: switch!')
        p.m['X2'].hold(d0 + 0.7)
        p.lmove('X2', d0 + 0.7, [(2.55, 7.15), (2.75, 6.65)], 'shuffle', tag='contains the ball')
        p.chase('X2', 'O1', p.m['X2'].t + 0.05, rel + 2.6, [(0.0, 'onball')], avoid=['X1', 'X3', 'X4', 'X5'], lag=0.15)
        p.chase('X1', 'O2', ts, rel + 2.6, [(0.0, ('lock', RIMP))], avoid=['X2', 'X3', 'X4', 'X5'], lag=0.2)
    else:
        p.breaks(t_set - 0.4, e + 3.5, 'taught mistake: no switch call, both chasers follow the ball')
        p.lmove('X2', 0.3, [(3.1, 6.75), (2.3, 6.95)], 'jog', tag='watches the ball')
        p.m['X1'].hold(d0 + 0.45)
        p.lmove('X1', d0 + 0.45, [(0.35, 7.45), (1.65, 7.3), (2.55, 6.72)], 'jog', tag='hung on the screen, chases the ball')
        p.lmove('X2', d0 - 0.1, [(2.9, 7.0), (3.95, 7.05)], 'run', tag='follows the ball (mistake)')
        rel = r3(p.m['O2'].t - 0.3)
        c = p.pass_('O1', 'O2', rel, style='chest', mark='p_pop')
        p.box(rel, 'TOP')
        triple(p, 'O2', c, 0.6)
        p.shot('O2', r3(c + 0.55), make=True, three=True)
        p.lmove('X2', c - 0.2, [(3.4, 8.45), (-0.3, 8.45)], 'run', tag='too late')
        p.claim(type='open', player='O2', at='p_pop_c', min=2.0, says='nobody called the switch')
    return reg(p, chapter=7 if not mistake else 11)


def offswitch(pid, title):
    """off-ball screen between the targets: O1 down screens for O2. The chasers switch, called early (before contact): X1
    takes the cutter O2, X2 takes the screener O1, who fades to the corner. The zone stays home (no bump needed)."""
    p = new(pid, title, off={'O3': (-0.2, 8.7), 'O1': (2.1, 5.3), 'O2': (3.55, 1.9), 'O5': (-2.6, 1.2)}, ball='O3', key='TOP_ON',
            d0={'X1': (1.55, 5.95), 'X2': (2.75, 2.5)})
    spot = (3.75, 4.35)
    p.set_at('O1', 2.2, 30.0, spot, 'walk', target='X2', label='screen', hit=False)
    p.mark('set', 2.2)
    go = p.plant('O2', 2.25, 0.12)
    end = p.cut('O2', go, [(4.5, 3.4), (4.8, 5.0), (5.0, 6.85)], 'cut', name='offscreen', tag='comes off the screen')
    p.mark('go', go)
    p.m['O1'].hold(end - 0.1)
    p._screen_body('O1')['t_off'] = r3(end - 0.15)
    p.lmove('O1', end - 0.05, [(5.2, 3.2), (6.4, 1.6)], 'jog', tag='fades to the corner')
    rel = r3(end + 0.15)
    p.hold_to(rel)
    c = p.pass_('O3', 'O2', rel, style='chest', mark='p_wing')
    p.box(rel, 'R_WING_T', catch=c, only=['X5', 'X3', 'X4'])
    p.hold_to(c + 1.4)
    c2 = pass_tri(p, 'O2', 'O3', c + 1.4, 'TOP_ON', onball='X5', mark='p_back')
    p.hold_to(c2 + 1.2)
    ts = r3(go - 0.2)
    p.chase('X1', 'O1', 0.0, go + 0.7, [(0.0, 'deny'), (ts - 0.1, ('help', (4.15, 5.45)))], avoid=['X2', 'X3', 'X4', 'X5'])
    p.chase('X2', 'O2', 0.0, go + 0.2, [(0.0, 'hip')], avoid=['X1', 'X3', 'X4', 'X5'])
    p.switch(ts, why='off-ball screen between the targets: switch called early')
    p.mark('switch', ts)
    p.chase('X1', 'O2', go + 0.7, c2 + 1.2, [(0.0, 'deny'), (rel + 0.05, 'onball'), (c2 - 0.5, 'deny')], avoid=['X2', 'X3', 'X4', 'X5'], lag=0.15)
    p.chase('X2', 'O1', go + 0.2, c2 + 1.2, [(0.0, 'deny')], avoid=['X1', 'X3', 'X4', 'X5'], lag=0.2)
    return reg(p, chapter=7)


def dho(pid, title):
    """hand-off between the targets: O1 dribbles at O2 and hands it off; O2 comes over the top toward the middle. Same
    rule: the chasers switch, called early - X1 steps into the receiver's path, X2 releases to O1, who replaces to the
    wing. The zone stays home."""
    p = new(pid, title)
    e = p.dribble('O1', 0.4, 1.9, [(1.6, 8.8), (3.3, 8.25)], 'jog', mark='dribble')
    p.box(0.7, {'X5': (0.9, 6.45), 'X3': (-1.85, 2.55), 'X4': (2.0, 2.6)})
    p.walk('O2', 0.6, [(5.2, 6.6)], tag='waits')
    p.lmove('O2', e - 0.75, [(4.6, 7.9), (3.85, 8.85)], 'jog', tag='comes over the top')
    tho = r3(p.m['O2'].t - 0.15)
    p.hold_to(tho)
    c = p.pass_('O1', 'O2', tho, style='handoff', fl=0.25, mark='handoff')
    e2 = p.dribble('O2', c + 0.05, c + 1.6, [(3.15, 9.2), (2.0, 9.0), (1.2, 8.4)], 'jog', mark='attack')
    p.lmove('O1', c + 0.35, [(4.1, 7.3), (4.9, 6.5)], 'jog', tag='replaces to the wing')
    p.box(c + 0.3, 'TOP')
    p.hold_to(e2 + 1.3)
    ts = r3(tho - 0.35)
    p.chase('X1', 'O1', 0.0, c + 0.75, [(0.0, 'onball'), (e - 0.75, ('help', (2.4, 7.95)))], avoid=['X2', 'X3', 'X4', 'X5'])
    p.chase('X2', 'O2', 0.0, e - 0.85, [(0.0, 'deny')], avoid=['X1', 'X3', 'X4', 'X5'])
    p.m['X2'].hold(e - 0.1)
    p.lmove('X2', e - 0.1, [(5.0, 7.45)], 'shuffle', tag='trails the receiver')
    p.switch(ts, why='hand-off between the targets: switch called early')
    p.mark('switch', ts)
    p.chase('X1', 'O2', c + 0.75, e2 + 1.3, [(0.0, 'onball')], avoid=['X2', 'X3', 'X4', 'X5'], lag=0.15)
    p.chase('X2', 'O1', c + 0.3, e2 + 1.3, [(0.0, 'deny')], avoid=['X1', 'X3', 'X4', 'X5'], lag=0.2)
    return reg(p, chapter=7)


if __name__ == '__main__':
    only = sys.argv[1:]
    for f, pid, title in [
        (rotations, 'e2al40-rot', 'Triangle rotations: top, wing, corner, high post, weak side'),
        (inverted, 'e2al40-inv', 'Two high, one low: the baseline is open'),
        (deny, 'e2al40-deny', 'Chaser denies one pass away, sags two passes away'),
        (offscreen, 'e2al40-offscreen', 'Non-target screen: chaser over, zone bump and recover'),
        (lambda a, b: offscreen(a, b, True), 'e2al40-m-screen', 'MISTAKE: a zone defender switches onto a target'),
        (tcatch, 'e2al40-tcatch', 'A target catches: controlled closeout, gap stunt, recover'),
        (lambda a, b: tcatch(a, b, True), 'e2al40-overhelp', 'MISTAKE: double team on the target'),
        (bscreen, 'e2al40-bscreen', 'Ball screen between the targets: the chasers switch'),
        (offswitch, 'e2al40-offswitch', 'Off-ball screen between the targets: switch, called early'),
        (dho, 'e2al40-dho', 'Hand-off between the targets: same rule, switch'),
        (lambda a, b: bscreen(a, b, True), 'e2al40-m-comm', 'MISTAKE: no switch call, both chasers follow the ball'),
    ]:
        if not only or pid.split('-', 1)[1] in only:
            f(pid, title)
    idx = os.path.join(HERE, 'plays-index.json')
    old = json.load(open(idx)) if os.path.exists(idx) and only else {}
    old.update(ALL)
    json.dump(old, open(idx, 'w'), indent=1)
    print(len(ALL), 'plays')
