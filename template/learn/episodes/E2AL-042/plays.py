#!/usr/bin/env python3
"""E2A LEARN 042 - HOW TO ATTACK A TRIANGLE-AND-TWO DEFENSE: every play of the lesson (game speed; the edit remaps time).

Offense view of E2AL-040. The defence is the shared triangle-and-two kit learn/lib/tri2.py (TriPlay on boxone.py: ONE
triangle rotation table + two chasers via stagger.chase(); bump / stunt = logged temporary help; the chasers switch only
with each other) - not re-invented here, so every defender follows the E2AL-040 rules and is beaten by the offence, not
made passive. Coach frame (shared with E2AL-040): sx metres right of the basket line seen from half court, y from the
baseline.
  TARGETS: O1 (point guard) and O2 (scorer) . X1 chaser on O1 . X2 chaser on O2
  TRIANGLE: X5 top . X3 low left . X4 low right (one high, two low; TriInvPlay = two high, one low)
  SECONDARY CREATORS: O3 (wing), O4 (corner / wing), O5 (big)

  python3 learn/episodes/E2AL-042/plays.py   -> template/tactical/plays/e2al42-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, SPOTS  # noqa: E402
from tri2 import TriPlay, TriInvPlay, dist  # noqa: E402
from spacing import front, man_spot  # noqa: E402

ALL = {}
S = dict(SPOTS, HIGH_POST=(0.0, 6.05))   # V2 SYS-1 (13 Dec): high post ABOVE the lane (FT line), 3-second rule; playkit.SPOTS untouched
HP_Y = 6.05
ALIGN = {'O1': (0.0, 8.9), 'O2': (5.0, 7.0), 'O3': (-5.0, 7.0), 'O4': (-6.95, 1.3), 'O5': (3.1, 1.15)}
ROLES = {'O1': 'Target 1 (point guard)', 'O2': 'Target 2 (scorer)', 'O3': 'Secondary creator (wing)',
         'O4': 'Secondary creator (corner)', 'O5': 'Secondary creator (big)'}
AV = {x: [q for q in ('X1', 'X2', 'X3', 'X4', 'X5') if q != x] for x in ('X1', 'X2')}


def reg(p, chapter=None, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'chapter': chapter, **meta}
    p.write()
    return p


def new(pid, title, off=None, ball='O1', key='TOP', d0=None, cls=TriPlay):
    a = dict(ALIGN)
    a.update(off or {})
    c0 = {x: front(a[o], 1.0) for x, o in (('X1', 'O1'), ('X2', 'O2')) if o == ball}
    for x, o in (('X1', 'O1'), ('X2', 'O2')):      # two passes away at the start: already in his help spot (no jump)
        if o != ball and dist(a[o], a[ball]) >= 7.4:
            c0[x] = man_spot(a[o], a[ball], sag=0.3)
    return cls(pid, title, a, ball=ball, key=key, roles=ROLES, d0=d0, c0=c0)


def pass_tri(p, a, b, t, key, onball=None, style='chest', over=None, react=None, mark=None, kinds=None, **kw):
    """pass + the triangle reacts while the ball is in the air"""
    past = kw.pop('past', None)
    c = p.pass_(a, b, t, style=style, mark=mark, **kw)
    if past:
        p.ball[-1]['overTrap'] = list(past)
    if key:
        p.box(p.ball[-1]['t0'], key, catch=c, onball=onball, over=over, react=react, kinds=kinds)
    return c


def holders(p):
    out = [(0.0, p.align['ball'])]
    for e in p.ball:
        if e['type'] == 'pass':
            out.append((e['t0'], ('air', e['to'])))
            out.append((e['t1'], e['to']))
        elif e['type'] in ('shot', 'layup'):
            out.append((e['t0'], None))
    return out


def stances(p, o, t_end, near=7.4):
    """E2AL-040 chaser schedule: on the ball / deny one pass away / short sag two passes away, changed on the flight"""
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
        elif h.startswith('X'):
            st = 'sag'
        else:
            bp, op = p.m[h].at(t + 0.6), p.m[o].at(t + 0.6)
            st = 'deny' if dist(bp, op) < near else ('help', man_spot(op, bp, sag=0.3))
        if not sch or sch[-1][1] != st:
            sch.append((r3(t), st))
    return sch or [(0.0, 'deny')]


def chasers(p, t1, extra=None, only=('X1', 'X2'), **kw):
    for x, o in (('X1', 'O1'), ('X2', 'O2')):
        if x not in only:
            continue
        sch = (extra or {}).get(x) or stances(p, o, t1)
        kk = {'avoid': AV[x]}
        kk.update(kw.get(x, {}))
        p.chase(x, o, 0.0, t1, sch, **kk)


def triple(p, pid, c, dur=1.2):
    p.act(pid, {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(c + dur)})


def shoot(p, pid, c, wait=0.55, make=True, claim=1.2, says='', three=None, mark='shot', late=True):
    """catch-and-shoot. late=True: a closeout is arriving (no defender is passive: the shot beats a LATE closeout)"""
    triple(p, pid, c)
    t = p.shot(pid, r3(c + wait), make=make, three=three, mark=mark)
    if late:
        p.ball[-1]['contested'] = True
    if claim:
        p.claim(type='open', player=pid, at=mark, min=claim, says=says)
    return t


# =================================================================================================== CH1 RECOGNISE
def recog(pid, title):
    """the identification test: O1 passes to O3 and cuts through the lane to the right corner; O2 cuts through the lane
    from the right wing to the left slot. ONLY X1 and X2 follow them all the way; X5, X3, X4 hold the triangle."""
    p = new(pid, title)
    c = pass_tri(p, 'O1', 'O3', 1.0, 'L_WING', onball='X5', mark='p_wing')
    e1 = p.cut('O1', c - 0.2, [(0.9, 6.4), (1.1, 3.6), (3.4, 2.6), (5.6, 1.9), (6.95, 1.3)], 'jog', name='through1', tag='cuts through the lane')
    p.mark('cut1', c - 0.2)
    e2 = p.cut('O2', c + 0.8, [(3.6, 5.4), (1.4, 3.6), (-0.9, 3.9), (-2.4, 6.0), (-2.4, 8.3)], 'jog', name='through2', tag='cuts through the lane')
    p.mark('cut2', c + 0.8)
    end = max(e1, e2)
    p.mark('through', end)
    p.hold_to(end + 1.2)
    chasers(p, end + 1.2, extra={'X1': [(0.0, 'onball'), (c - 0.1, 'trail'), (e1 - 0.6, 'deny')],
                                 'X2': [(0.0, 'deny'), (c + 0.85, 'trail'), (e2 - 0.6, 'deny')]})
    return reg(p, chapter=1)


MF = {'O1': (0.0, 8.9), 'O2': (5.2, 7.2), 'O3': (-5.0, 7.0), 'O4': (-6.95, 1.3), 'O5': (3.1, 1.15)}


def force(pid, title):
    """MISTAKE: forcing the pass to a target. O1 throws to O2, denied on the right wing: X2 jumps the lane, steal."""
    p = new(pid, title, off=MF)
    p.dribble('O1', 0.3, 1.2, [(0.9, 8.8)], 'walk', mark='dribble')
    p.chase('X2', 'O2', 0.0, 1.3, [(0.0, 'deny')], avoid=AV['X2'])
    rel = 1.5
    p.hold_to(rel)
    ip = (3.6, 7.75)
    p.lmove('X2', 1.35, [ip], 'run', tag='jumps the lane')
    c = p.pass_('O1', 'X2', rel, style='chest', fl=0.5, mark='p_force')
    p.ball[-1]['intercept'] = True
    p.mark('steal', c)
    p.hold_to(c + 0.5)
    p.dribble('X2', c + 0.5, c + 1.4, [(3.3, 9.7)], 'jog', mark='break')
    p.lmove('O2', c - 0.1, [(4.5, 8.0)], 'adjust', tag='too late')
    chasers(p, c + 1.6, only=('X1',), X1={})
    return reg(p, chapter=9, end=c + 1.6)


# =================================================================================================== CH2 ATTACK THE ZONE
GAPS = {'O1': (0.0, 8.9), 'O2': S['R_WING'], 'O3': S['L_WING'], 'O4': S['L_CORNER'], 'O5': (3.6, 1.0)}


def gaps(pid, title):
    """three on three against the triangle: O1 swings to O3; O4 fills the corner; O5 starts in the right short corner
    behind X4 and FLASHES to the high post; reversal O3 -> O4 -> O3 -> high post; O5 faces up (the triangle stretched)."""
    p = new(pid, title, off=GAPS)
    c = pass_tri(p, 'O1', 'O3', 1.0, 'L_WING', onball='X5', mark='p_wing')
    p.lmove('O1', c - 0.1, [(1.8, 8.6)], 'jog', tag='spaces to the slot')
    c = pass_tri(p, 'O3', 'O4', c + 1.1, 'L_CORNER', onball='X3', mark='p_corner')
    c = pass_tri(p, 'O4', 'O3', c + 1.1, 'L_WING', onball='X5', mark='p_back', past=['X3'])
    fl = p.lmove('O5', c - 0.7, [(2.6, 3.2), (0.6, 4.9), (0.0, HP_Y)], 'cut', tag='flashes to the high post')
    p.mark('flash', c - 0.7)
    c = pass_tri(p, 'O3', 'O5', fl - 0.3, 'HIGH_POST', onball='X5', mark='p_hp', past=['X5'])
    triple(p, 'O5', c, 1.6)
    p.hold_to(c + 1.7)
    chasers(p, c + 1.7)
    return reg(p, chapter=2)


def inv(pid, title):
    """two high, one low (point down): ball to the corner, the ONLY low defender closes out - the baseline cut behind him
    is open (attack the baseline and the short corners)"""
    p = new(pid, title, cls=TriInvPlay)
    c = pass_tri(p, 'O1', 'O3', 1.2, 'L_WING', onball='X3', mark='p_wing')
    c = pass_tri(p, 'O3', 'O4', c + 1.2, 'L_CORNER', onball='X5', mark='p_corner')
    p.breaks(c - 0.6, c + 4.0, 'two high one low: the only low defender closes out to the corner')
    p.lmove('O5', c + 0.15, [(1.6, 1.0), (-0.6, 0.85)], 'cut', tag='baseline cut behind the closeout')
    fin = (-0.55, 1.35)
    tc = p.catch_on_run('O5', c + 0.4, fin, 2.0)
    c2 = p.lead_pass('O4', 'O5', tc, style='bounce', mark='p_dive')
    p.layup('O5', c2, finish=fin)
    p.claim(type='open', player='O5', at='p_dive_c', min=1.0, says='two high one low: the baseline is open')
    p.lmove('X4', c2 - 0.3, [(-1.0, 3.3)], 'run', tag='too late')
    chasers(p, c2 + 1.6)
    return reg(p, chapter=2)


# =================================================================================================== CH3 DECOYS
DC = {'O1': (0.0, 8.9), 'O2': (4.8, 6.6), 'O3': S['L_WING'], 'O4': S['L_CORNER'], 'O5': (-4.2, 1.0)}


def decoy(pid, title):
    """O1 hits O3 and clears to the far (right) corner, X1 has to go; O2 sinks to the weak-side wing, X2 sags with him.
    Left side: O3, O4, O5 against X5, X3, X4 - three on three. O5 flashes to the left elbow, O3 hits him, shot."""
    p = new(pid, title, off=DC)
    c = pass_tri(p, 'O1', 'O3', 1.0, 'L_WING', onball='X5', mark='p_wing')
    e1 = p.cut('O1', c - 0.15, [(1.2, 6.8), (2.4, 4.0), (4.6, 2.3), (6.95, 1.3)], 'jog', name='clear', tag='clears to the far corner')
    p.mark('clear', c - 0.15)
    p.lmove('O2', c + 0.3, [(5.4, 7.6)], 'walk', tag='stays wide, weak side')
    p.mark('three', e1 - 0.3)
    fl = p.lmove('O5', e1 - 0.9, [(-3.6, 3.2), (-1.75, 5.1)], 'cut', tag='flashes to the elbow')
    p.mark('flash', e1 - 0.9)
    rel = r3(fl - 0.35)
    p.hold_to(rel)
    c2 = pass_tri(p, 'O3', 'O5', rel, {'X5': (-3.3, 6.6), 'X3': (-1.75, 2.45), 'X4': (0.6, 2.3)}, mark='p_elbow', past=['X5'])
    p.lmove('X5', c2 - 0.05, [(-2.75, 6.3)], 'closeout', tag='closes out late')
    shoot(p, 'O5', c2, wait=0.6, claim=0.95, says='three on three: the elbow is open')
    chasers(p, c2 + 1.6)
    return reg(p, chapter=3)


# =================================================================================================== CH4 SCREENS
SCH = {'O1': (-5.0, 7.0), 'O2': (5.05, 1.9), 'O3': (0.0, 8.9), 'O4': S['L_CORNER'], 'O5': (3.55, 4.4)}


def scr_chaser(pid, title):
    """O5 sets a pin-down ON X2 (the chaser). X2 is hit; X5 has to show on the target for a moment (temporary help) -
    O5 opens into the gap X5 left: wing -> elbow, shot; X4 steps up late."""
    p = new(pid, title, off=SCH, ball='O3', key='TOP_ON', d0={'X2': (4.25, 2.3)})
    p.set_at('O5', 1.0, 30.0, (4.3, 3.2), 'walk', target='X2', label='screens the chaser')
    go = 1.25
    p.mark('set', 1.0)
    p.mark('go', go)
    end = p.cut('O2', go, [(5.45, 3.2), (5.5, 5.0), (5.1, 6.85)], 'cut', name='pin-down', tag='comes off the pin-down')
    rel = r3(end - 0.6)
    p.hold_to(rel)
    c = p.pass_('O3', 'O2', rel, style='chest', mark='p_wing', fl=0.55)
    p.bump('X5', c - 0.55, (2.2, 7.0), 'TOP_ON', hold=0.15, kind='run', back_kind='run', what='shows on the target', vmax=4.5, back_vmax=4.5)
    p.box(rel, {'X3': (-0.35, 2.35), 'X4': (2.5, 2.45)}, only=['X3', 'X4'])
    p.chase('X2', 'O2', 0.0, c + 2.4, [(0.0, 'deny'), (go, 'hip'), (c, ('help', front((5.1, 6.85), 1.0)))], screens=['O5'], side='over',
            avoid=['X4', 'X5'], lag=0.18, bump=0.2, amax=8.0)
    pop = p.lmove('O5', c - 0.2, [(3.4, 4.6), (2.0, 4.9)], 'cut', tag='opens into the gap')
    c2 = pass_tri(p, 'O2', 'O5', c + 0.95, None, mark='p_elbow', past=['X5'])
    shoot(p, 'O5', c2, wait=0.5, claim=1.1, says='the zone helped on the target: the screener is open')
    p.lmove('X4', c2 - 0.1, [(2.15, 3.4)], 'run', tag='steps up late')
    chasers(p, c2 + 1.6, only=('X1',))
    return reg(p, chapter=4)


BS = {'O1': (-5.0, 7.0), 'O2': (4.6, 6.6), 'O3': (0.0, 8.9), 'O4': S['L_CORNER'], 'O5': (3.15, 1.15)}


def bscreen(pid, title):
    """a TARGET sets the ball screen: O2 screens X5 for O3 at the top. X2 must stay with O2 (he pops), so X5 is alone:
    O3 turns the corner into the triangle, X4 steps up, bounce pass to O5 at the rim, layup; X3 helps late."""
    p = new(pid, title, off=BS, ball='O3', key='TOP_ON')
    t_set = 1.3
    p.set_at('O2', t_set, t_set + 1.0, (1.0, 7.75), 'jog', target='X5', label='ball screen')
    p.mark('set', t_set)
    d0 = t_set + 0.45
    p.mark('turn', d0)
    p.lmove('X5', d0 + 0.55, [(0.7, 8.5), (2.6, 7.5)], 'jog', tag='over the screen: chases the ball')
    e = p.dribble('O3', d0, d0 + 2.3, [(1.6, 8.5), (3.0, 6.8), (2.6, 4.6)], 'run', mark='drive')
    p.lmove('O2', t_set + 1.3, [(0.9, 6.8), (-0.6, 5.9)], 'jog', tag='rolls to the elbow: his chaser stays with him')
    p.lmove('X4', d0 + 0.9, [(2.0, 3.8)], 'run', tag='steps up on the drive')
    rel = r3(e + 0.1)
    p.hold_to(rel)
    p.lmove('O5', rel - 0.6, [(2.3, 1.1)], 'adjust', tag='slides into the space')
    c = p.pass_('O3', 'O5', rel, style='bounce', fl=0.45, mark='p_dump')
    p.layup('O5', c, finish=(1.0, 1.25))
    p.lmove('X3', c - 0.45, [(0.3, 2.1)], 'run', tag='helps late')
    p.claim(type='open', player='O5', at='p_dump_c', min=0.9, says='the chaser stayed with the screener: the handler turns the corner')
    chasers(p, c + 1.6, extra={'X2': [(0.0, 'deny'), (t_set - 0.3, ('lock', (0.0, 1.6)))]})
    return reg(p, chapter=4)


SW = {'O3': (-0.2, 8.7), 'O1': (2.1, HP_Y), 'O2': (3.55, 1.9), 'O4': (-5.0, 7.0), 'O5': (-2.9, 1.2)}   # V2: O1 above the lane, O5 off the lane line


def tslip(pid, title, game=False):
    """target screens target: O1 down-screens for O2. The chasers start the switch, but the call is LATE: before it is
    complete O1 slips to the rim - bounce pass from O3, layup; X4 (home on the block) helps late."""
    if game:     # V2: O1 waits above the lane (3-second rule: he stands there through the swing)
        p = new(pid, title, off=SW, ball='O3', key='TOP_ON', d0={'X1': (1.5, 6.75), 'X2': (2.75, 2.5)})
    else:        # V2: the drill version keeps the V1 start (O1 leaves the lane after 1.6 s; same timing as the voice)
        p = new(pid, title, off={**SW, 'O1': (2.1, 5.3)}, ball='O3', key='TOP_ON', d0={'X1': (1.55, 5.95), 'X2': (2.75, 2.5)})
    if game:
        c0 = pass_tri(p, 'O3', 'O4', 0.8, 'L_WING', onball='X5', mark='p_swing')
        c0 = pass_tri(p, 'O4', 'O3', c0 + 1.0, 'TOP_ON', onball='X5', mark='p_back')
        T = c0 + 0.3
    else:
        T = 0.0
    spot = (3.75, 4.35)
    p.set_at('O1', T + 1.6, T + 2.2, spot, 'walk', target='X2', label='screen', hit=False)
    p.mark('set', T + 1.6)
    go = p.plant('O2', T + 1.7, 0.12)
    p.cut('O2', go, [(4.5, 3.4), (4.8, 5.0), (5.0, 6.85)], 'cut', name='offscreen', tag='comes off the screen')
    p.mark('go', go)
    ts = r3(go + 0.6)                # the switch is called late: both chasers went with the cutter
    sl = r3(T + 2.2)
    p.mark('slip', sl)
    fin = (1.0, 1.2)
    p.lmove('O1', sl, [(3.1, 3.4), (2.6, 2.0)], 'cut', tag='slips to the rim')
    tc = p.catch_on_run('O1', p.m['O1'].t, fin, 1.6)
    c = p.lead_pass('O3', 'O1', tc, style='bounce', mark='p_slip')
    p.layup('O1', c, finish=fin)
    p.lmove('X4', c - 0.45, [(1.2, 2.4)], 'shuffle', tag='helps late')
    p.breaks(go, c + 1.0, 'late switch: both chasers go with the cutter, the screener slips')
    p.chase('X1', 'O1', 0.0, go + 0.1, [(0.0, 'deny')], avoid=AV['X1'])
    p.lmove('X1', go + 0.15, [(3.8, 5.3)], 'shuffle', tag='jumps at the cutter too')
    p.chase('X2', 'O2', 0.0, ts, [(0.0, 'hip')], screens=['O1'], side='over', avoid=AV['X2'], lag=0.2)
    p.switch(ts, why='off-ball screen between the targets: switch called late')
    p.mark('switch', ts)
    p.chase('X1', 'O2', p.m['X1'].t, c + 1.6, [(0.0, 'deny')], avoid=AV['X1'], lag=0.2)
    p.lmove('X2', ts + 0.05, [(3.5, 2.9)], 'run', tag='chases the slip: late')
    p.lmove('X2', max(p.m['X2'].t + 0.05, c - 0.1), [(2.2, 2.0)], 'jog', tag='follows to the rim')
    p.m['X2'].hold(c + 1.6)
    p.claim(type='open', player='O1', at='p_slip_c', min=0.65, says='slip before the switch is complete')
    return reg(p, chapter=10 if game else 4)


def swclean(pid, title):
    """MISTAKE: the same screen every time - O1 down-screens O2 again; the chasers call it early and switch cleanly: O2
    catches with X1 on him, nothing there, the ball goes back out (E2AL-040 offswitch, seen from the offence)"""
    p = new(pid, title, off=SW, ball='O3', key='TOP_ON', d0={'X1': (1.5, 6.75), 'X2': (2.75, 2.5)})
    spot = (3.75, 4.35)
    p.set_at('O1', 2.2, 30.0, spot, 'walk', target='X2', label='screen', hit=False)
    p.mark('set', 2.2)
    go = p.plant('O2', 2.25, 0.12)
    end = p.cut('O2', go, [(4.5, 3.4), (4.8, 5.0), (5.0, 6.85)], 'cut', name='offscreen', tag='comes off the screen')
    p.mark('go', go)
    p.m['O1'].hold(end - 0.1)
    p._screen_body('O1')['t_off'] = r3(end - 0.15)
    p.lmove('O1', end - 0.05, [(5.2, 3.2), (6.95, 1.4)], 'jog', tag='fades to the corner')
    rel = r3(end + 0.15)
    p.hold_to(rel)
    c = p.pass_('O3', 'O2', rel, style='chest', mark='p_wing')
    p.box(rel, 'R_WING_T', catch=c, only=['X5', 'X3', 'X4'])
    p.hold_to(c + 1.4)
    c2 = pass_tri(p, 'O2', 'O3', c + 1.4, 'TOP_ON', onball='X5', mark='p_back')
    p.hold_to(c2 + 1.2)
    ts = r3(go - 0.2)
    p.chase('X1', 'O1', 0.0, go + 0.7, [(0.0, 'deny'), (ts - 0.1, ('help', (4.15, 5.45)))], avoid=AV['X1'])
    p.chase('X2', 'O2', 0.0, go + 0.2, [(0.0, 'hip')], avoid=AV['X2'])
    p.switch(ts, why='same screen again: switch called early')
    p.mark('switch', ts)
    p.chase('X1', 'O2', go + 0.7, c2 + 1.2, [(0.0, 'deny'), (rel + 0.05, 'onball'), (c2 - 0.5, 'deny')], avoid=AV['X1'], lag=0.15)
    p.chase('X2', 'O1', go + 0.2, c2 + 1.2, [(0.0, 'deny')], avoid=AV['X2'], lag=0.2)
    return reg(p, chapter=9)


BD = {'O1': (-5.0, 7.0), 'O2': (5.0, 7.0), 'O3': (0.0, 8.9), 'O4': S['L_CORNER'], 'O5': (3.6, 0.9)}


def backdoor(pid, title, finish='dump'):
    """X2 overplays the denial of O2 (high side). O2 steps up, plants and goes backdoor; bounce pass from O3.
    finish='dump': X4 rotates over to stop him - O2 dumps it to O5, whom X4 left (ch4).
    finish='layup': X4 is pinned by O5's seal, late - O2 finishes (ch8)."""
    p = new(pid, title, off=BD, ball='O3', key='TOP_ON', d0=None if finish == 'dump' else {'X4': (2.9, 1.7)})
    up = p.walk('O2', 0.5, [(5.1, 7.9)], tag='steps up')
    tp = p.plant('O2', up, 0.12)
    p.mark('plant', tp)
    end = p.cut('O2', tp, [(3.8, 5.4), (2.6, 3.7)], 'cut', name='backdoor', tag='backdoor')
    if finish == 'dump':
        tc = r3(end - 0.1)
        c = p.lead_pass('O3', 'O2', tc, style='bounce', mark='p_bd')
        p.lmove('X4', c - 0.4, [(1.9, 2.9)], 'run', tag='rotates over')
        p.hold_to(c + 0.35)
        p.m['O2'].hold(c + 0.55)
        c2 = p.pass_('O2', 'O5', c + 0.4, style='bounce', fl=0.38, mark='p_dump')
        p.lmove('O5', c2 - 0.65, [(3.3, 1.2)], 'adjust', tag='seals')
        p.layup('O5', c2, finish=(1.0, 1.25))
        p.lmove('X3', c2 - 0.3, [(-0.1, 1.85)], 'run', tag='helps late')
        p.claim(type='open', player='O5', at='p_dump_c', min=0.9, says='the low defender helped: dump-off')
        tend = c + 0.2
    else:
        p.lmove('O5', tp - 0.3, [(3.45, 1.15)], 'adjust', tag='seals X4 low')
        fin = (1.0, 1.55)
        tc = p.catch_on_run('O2', end - 0.3, fin, 2.2)
        c = p.lead_pass('O3', 'O2', tc, style='bounce', mark='p_bd')
        p.layup('O2', c, finish=fin)
        p.lmove('X4', c - 0.35, [(2.3, 1.1)], 'shuffle', tag='sealed: helps late')
        p.claim(type='open', player='O2', at='p_bd_c', min=0.9, says='the chaser turned his head: backdoor')
        tend = c + 0.6
    p.chase('X2', 'O2', 0.0, tend, [(0.0, ('lock', (2.8, 8.6))), (tp + 0.15, 'trail')], avoid=['X4', 'X5'], lag=0.26)
    if finish == 'dump':
        p.lmove('X2', tend + 0.05, [(3.2, 4.2)], 'shuffle', tag='trails the cut')
    chasers(p, tend, only=('X1',))
    return reg(p, chapter=4 if finish == 'dump' else 8)


# =================================================================================================== CH5 HIGH POST
HP = {'O1': (5.0, 7.0), 'O2': (6.95, 1.3), 'O3': S['L_WING'], 'O4': S['L_CORNER'], 'O5': (2.8, 1.6)}


def hp_base(p, pre=0.0, spots=None):
    """O3 holds it on the left wing (X5 closed out on him); O5 flashes from the right block to the free-throw line: X5 is
    above the play, the triangle's middle is empty - catch, face up"""
    fl = p.lmove('O5', pre + 0.5, [(1.6, 3.8), (0.0, HP_Y)], 'cut', tag='flashes to the high post')
    p.mark('flash', pre + 0.5)
    c = pass_tri(p, 'O3', 'O5', fl - 0.3, {'X5': (-1.6, 5.8), 'X3': (-1.6, 2.45), 'X4': (1.4, 2.4), **(spots or {})}, mark='p_hp', past=['X5'],
                 react={'X5': 0.3})
    triple(p, 'O5', c, 0.9)
    return c


def hp_new(pid, title, game=False):
    p = new(pid, title, off=HP if not game else {**HP, 'O1': (0.0, 8.9)}, ball='O3' if not game else 'O1', key='L_WING' if not game else 'TOP',
            d0=None if game else {'X5': (-4.1, 6.3)})
    pre = 0.0
    if game:
        c = pass_tri(p, 'O1', 'O3', 0.8, 'L_WING', onball='X5', mark='p_wing')
        p.lmove('O1', c - 0.1, [(2.6, 8.5), (5.0, 7.0)], 'jog', tag='spaces out')
        c = pass_tri(p, 'O3', 'O4', c + 1.1, 'L_CORNER', onball='X3', mark='p_corner')
        c = pass_tri(p, 'O4', 'O3', c + 1.1, 'L_WING', onball='X5', mark='p_back', past=['X3'])
        pre = c - 0.3
    return p, pre


def hp_shot(pid, title):
    """read 1: nobody steps up (X5 trails from behind, the lows stay home): face up, jumper over a late contest"""
    p, pre = hp_new(pid, title)
    c = hp_base(p, pre)
    p.lmove('X5', c + 0.1, [(-0.5, 5.35)], 'run', tag='recovers from behind: late')
    shoot(p, 'O5', c, wait=0.7, claim=1.0, says='nobody steps up: high-post jumper')
    chasers(p, c + 2.0)
    return reg(p, chapter=5)


def hp_baseline(pid, title, game=False):
    """read 2: the low defender on the ball side (X3) steps up to the high post - O4 cuts along the baseline behind him,
    bounce pass, layup; X4 (rim) helps late"""
    p, pre = hp_new(pid, title, game)
    c = hp_base(p, pre, {'X3': (-1.55, 5.2), 'X5': (-2.15, 5.95)})     # X3 reads the entry pass and steps up to the high post
    p.lmove('O4', c - 0.1, [(-5.2, 0.9), (-3.4, 0.85)], 'cut', tag='baseline cut')
    p.mark('step', c + 0.3)
    fin = (-0.6, 1.3)
    tc = p.catch_on_run('O4', p.m['O4'].t, fin, 2.0)
    c2 = p.lead_pass('O5', 'O4', tc, style='bounce', mark='p_base')
    p.layup('O4', c2, finish=fin)
    p.lmove('X4', c2 - 0.35, [(0.4, 2.0)], 'shuffle', tag='helps late')
    p.claim(type='open', player='O4', at='p_base_c', min=0.9, says='the low defender stepped up: baseline cutter')
    chasers(p, c2 + 1.6)
    return reg(p, chapter=10 if game else 5)


def hp_kick(pid, title):
    """read 3: the weak side helps - X5 sinks back onto the high post from the wing: O5 kicks it back out to O3, three
    over a late closeout"""
    p, pre = hp_new(pid, title)
    c = hp_base(p, pre, {'X5': (-0.95, 5.2)})     # X5 sinks back onto the high post from the wing
    rel = r3(c + 0.95)
    p.hold_to(rel)
    c2 = p.pass_('O5', 'O3', rel, style='chest', mark='p_kick')
    p.lmove('X5', c2 - 0.35, [(-3.95, 6.4)], 'closeout', tag='closes out late')
    shoot(p, 'O3', c2, wait=0.55, claim=1.4, says='the help sank: kick-out', three=True)
    chasers(p, c2 + 0.6)
    # V3 (25 Dec): O2 now stands behind the corner line (6.95): on the shot X2 boxes him out instead of sagging 5 m away
    p.lmove('X2', c2 + 0.6, [front(HP['O2'], 1.1)], 'run', tag='boxes out the target')
    return reg(p, chapter=5)


def hp_drive(pid, title):
    """read 4: X3 steps up hard; O5 puts it on the floor and attacks the gap on his right shoulder; X4 has to come from
    the rim side - O5 finishes off one foot over the late contest"""
    p, pre = hp_new(pid, title)
    c = hp_base(p, pre)
    p.lmove('X3', c + 0.05, [(-0.5, 5.0)], 'run', tag='steps up hard')
    d0 = r3(c + 0.6)
    p.hold_to(d0)
    e = p.dribble('O5', d0, d0 + 1.25, [(0.55, 4.6), (0.55, 2.7)], 'run', mark='drive')
    p.lmove('X4', d0 + 0.35, [(1.8, 2.9)], 'run', tag='steps across')
    p.layup('O5', e, finish=(0.35, 1.95))
    p.claim(type='open', player='O5', at='drive', min=0.8, says='attack the gap the step-up left')
    p.lmove('X3', d0 + 0.2, [(-0.9, 3.0)], 'run', tag='recovers')
    chasers(p, e + 1.6)
    return reg(p, chapter=5)


# =================================================================================================== CH6 OVERLOAD
OV = {'O1': (0.0, 8.9), 'O2': S['L_WING'], 'O3': S['R_WING'], 'O4': S['R_CORNER'], 'O5': (3.5, 0.95)}


def overload(pid, title, rev=False):
    """overload: wing O3, corner O4, short corner O5 on the right; the targets work on the other side (O1 clears to the
    left slot, O2 cuts to the left corner: their chasers go with them). Ball to the corner: X4 closes out, X3's slide
    from the far side is long - bounce pass to the short corner, layup. rev=True: the triangle shifts in time (X3 is
    already there): no force - the ball goes back out, O1 at the top."""
    p = new(pid, title, off=OV)
    p.dribble('O1', 0.2, 1.0, [(1.5, 8.7)], 'walk', mark='dribble')
    c = pass_tri(p, 'O1', 'O3', 1.15, 'R_WING', onball='X5', mark='p_wing')
    p.lmove('O1', c - 0.1, [(-2.3, 8.6)], 'jog', tag='moves away')
    p.lmove('O2', c + 0.1, [(-5.8, 4.0), (-6.95, 1.3)], 'jog', tag='moves away: corner')
    rx = {'X3': 0.15} if rev else {'X3': 0.45}
    c = pass_tri(p, 'O3', 'O4', c + 1.1, 'R_CORNER', onball='X4', mark='p_corner', react=rx)
    if not rev:
        p.breaks(c - 0.5, c + 3.5, 'overload: two attackers against one low defender')
        fin = (0.6, 1.3)
        p.lmove('O5', c - 0.3, [(2.4, 0.9)], 'cut', tag='seals')
        tc = p.catch_on_run('O5', c + 0.15, fin, 1.6)
        c2 = p.lead_pass('O4', 'O5', tc, style='bounce', mark='p_post')
        p.layup('O5', c2, finish=fin)
        p.claim(type='open', player='O5', at='p_post_c', min=0.8, says='one low defender, two attackers')
        chasers(p, c2 + 1.6)
        return reg(p, chapter=6)
    p.mark('taken', c + 0.4)
    c = pass_tri(p, 'O4', 'O3', c + 1.2, 'R_WING', onball='X5', mark='p_out', past=['X4'])
    p.lmove('O1', c - 0.9, [(0.2, 8.9)], 'jog', tag='back to the top')
    c = pass_tri(p, 'O3', 'O1', c + 1.0, 'TOP', mark='p_rev')
    p.hold_to(c + 1.4)
    chasers(p, c + 1.4, extra={'X1': [s_ for s_ in stances(p, 'O1', p.marks['p_out']) if s_[0] < p.marks['p_out']] + [(p.marks['p_out'], 'sag'), (c, 'onball')]})
    return reg(p, chapter=6)


# =================================================================================================== CH7 SECONDARY PLAYMAKING
PR = {'O1': S['L_WING'], 'O2': S['R_CORNER'], 'O3': (0.0, 8.9), 'O4': S['L_CORNER'], 'O5': (1.0, HP_Y)}


def pnr(pid, title):
    """pick and roll between two non-targets: O5 screens X5 for O3 at the top; X5 alone against two - he goes with the
    ball, O5 rolls into the middle of the triangle: X4 steps up to the ball, pocket pass to the roll, layup (X3 late)"""
    p = new(pid, title, off=PR, ball='O3', key='TOP_ON')
    t_set = 1.0
    p.set_at('O5', 0.3, t_set + 0.9, (0.9, 7.95), 'jog', target='X5', label='ball screen')
    p.mark('set', t_set)
    d0 = t_set + 0.3
    e = p.dribble('O3', d0, d0 + 2.6, [(1.7, 8.9), (2.9, 7.0), (3.1, 5.0)], 'run', mark='drive')
    p.lmove('X5', d0 + 0.25, [(0.8, 7.3), (1.7, 6.5), (2.0, 5.4)], 'run', tag='over the screen, with the ball')
    p.lmove('X4', d0 + 0.8, [(2.35, 3.8)], 'run', tag='steps up to the ball')
    p.m['O5'].hold(e - 1.1)
    p._screen_body('O5')['t_off'] = r3(e - 1.15)
    rl = p.lmove('O5', e - 1.05, [(0.6, 6.4), (0.4, 3.6)], 'cut', tag='rolls')
    p.mark('roll', e - 1.05)
    fin = (0.25, 1.85)
    rel = r3(e + 0.1)
    p.hold_to(rel)
    c = p.pass_('O3', 'O5', rel, style='bounce', fl=0.38, lead=True, mark='p_roll')
    p.layup('O5', c, finish=fin)
    p.lmove('X3', c - 0.5, [(-0.9, 2.3)], 'run', tag='helps late')
    p.claim(type='open', player='O5', at='p_roll_c', min=0.9, says='the top defender alone against two')
    chasers(p, c + 1.6)
    return reg(p, chapter=7)


def creator(pid, title):
    """a wing drives the gap: O3 beats X5's closeout, X3 has to help, X4 holds the rim: kick to the left corner, three
    over a late closeout (E2AL-040 'creator', seen from the offence)"""
    p = new(pid, title)
    c = pass_tri(p, 'O1', 'O3', 1.2, 'L_WING', onball='X5', mark='p_wing')
    d0 = c + 0.7
    p.hold_to(d0)
    p.breaks(d0, d0 + 4.0, 'a third creator: three on three')
    e = p.dribble('O3', d0, d0 + 1.9, [(-4.0, 7.3), (-2.9, 6.0), (-2.4, 4.2)], 'run', mark='drive')
    p.lmove('X5', d0 + 0.5, [(-3.75, 6.0), (-3.3, 5.05)], 'run', tag='beaten')
    p.lmove('X3', d0 + 0.45, [(-2.05, 3.0)], 'shuffle', tag='has to help')
    p.lmove('X4', d0 + 0.5, [(-0.9, 2.0)], 'shuffle', tag='holds the rim')
    rel = r3(e + 0.1)
    p.hold_to(rel)
    c2 = p.pass_('O3', 'O4', rel, style='chest', mark='p_kick')
    p.lmove('X3', c2 - 0.1, [(-5.0, 2.0)], 'run', tag='closes out late')
    shoot(p, 'O4', c2, wait=0.55, claim=1.6, says='drew the low defender: corner open', three=True)
    chasers(p, c2 + 1.6, extra={'X2': [(0.0, 'deny'), (c - 0.3, ('help', (3.55, 5.85)))]})
    return reg(p, chapter=7)


# =================================================================================================== CH8 BRING THE TARGETS BACK
RL = {'O1': S['L_WING'], 'O2': S['R_WING'], 'O3': (0.0, 8.9), 'O4': S['L_CORNER'], 'O5': (-2.9, 1.6)}


def reloc(pid, title):
    """O3 drives the right gap from the top; the triangle collapses (X5 stunts, X4 steps up) and X2 sinks a step to help.
    O2 relocates from the wing to the corner behind the help: kick-out, three; X2 recovers late."""
    p = new(pid, title, off=RL, ball='O3', key='TOP_ON')
    d = p.drive('O3', 0.8, [(0.9, 7.9), (1.4, 6.6), (1.3, 5.3)], kind='run', mark='drive')
    p.breaks(1.0, 30.0, 'the triangle collapses on the drive, the chaser helps')
    p.stunt('X5', 0.95, (0.45, 6.95), 'TOP_ON', hold=0.2)
    p.lmove('X4', 1.4, [(1.55, 3.95)], 'run', tag='steps up on the drive')
    rl = p.lmove('O2', 1.3, [(6.0, 4.3), (7.0, 1.45)], 'cut', tag='relocates behind the help')
    p.mark('reloc', 1.3)
    p.hold_to(d + 0.45)
    c = p.pass_('O3', 'O2', d + 0.45, style='chest', mark='p_kick')
    p.lmove('X2', c - 0.2, [(5.95, 2.4)], 'closeout', tag='closes out late')
    shoot(p, 'O2', c, wait=0.5, claim=1.0, says='relocation: the chaser helped, the target moved', three=True)
    p.lmove('X4', c + 0.1, [(2.4, 2.5)], 'shuffle', tag='back to his spot')
    p.chase('X2', 'O2', 0.0, c - 0.25, [(0.0, 'deny'), (0.9, ('help', (3.5, 5.6))), (2.0, 'trail')], avoid=['X5', 'X4'], lag=0.5)
    chasers(p, c + 1.6, only=('X1',))
    return reg(p, chapter=8)


ST = {'O1': S['L_WING'], 'O2': (3.55, 1.9), 'O3': (-0.2, 8.7), 'O4': S['L_CORNER'], 'O5': (2.1, HP_Y)}


def scr_target(pid, title):
    """a screen for a target while his chaser is still helping: X2 sags in the lane (ball on the other side, two passes
    away). O3 swings it back to the middle; O5 down-screens X2, who is late from his help spot: O2 catches on the wing
    with space, shoots over the late contest; X4 bumps and recovers"""
    p = new(pid, title, off=ST, ball='O3', key='TOP_ON', d0={'X2': (2.55, 3.35)})
    spot = (3.75, 4.35)
    p.set_at('O5', 0.9, 30.0, spot, 'walk', target='X2', label='screen')
    p.mark('set', 0.9)
    go = p.plant('O2', 1.0, 0.12)
    end = p.cut('O2', go, [(4.5, 3.4), (4.8, 5.0), (5.05, 6.9)], 'cut', name='offscreen', tag='comes off the down screen')
    p.mark('go', go)
    p.chase('X2', 'O2', 0.0, end + 0.1, [(0.0, ('help', (2.55, 3.35))), (go + 0.35, 'hip'), (end - 0.1, 'onball')], screens=['O5'], side='over',
            avoid=['X4', 'X5'], lag=0.5, see={'O5': 1.0})
    # V3 (25 Dec): still late from his help spot at the release (~1.6 m), V2 had him at 1.0 m
    p.lmove('X2', end + 0.1, [front((5.05, 6.9), 1.6)], 'closeout', tag='late from the help')
    p.bump('X4', go + 0.6, (2.85, 2.95), 'TOP_ON', hold=0.15, vmax=1.6)
    rel = r3(end - 0.15)
    p.hold_to(rel)
    c = p.pass_('O3', 'O2', rel, style='chest', mark='p_wing')
    p.box(rel, 'R_WING_T', catch=c, only=['X5', 'X3'])
    shoot(p, 'O2', c, wait=0.45, claim=0.9, says='his chaser was still helping: late', three=True)
    chasers(p, c + 1.6, only=('X1',))
    return reg(p, chapter=8)


def cross(pid, title):
    """confusion: the targets cross - O1 down-screens O2, nobody calls it: X1 stays with the screener, X2 is caught on the
    screen. O2 catches on the wing alone, three (the defensive mistake the offence creates)"""
    p = new(pid, title, off=SW, ball='O3', key='TOP_ON', d0={'X1': (1.5, 6.75), 'X2': (2.75, 2.5)})
    spot = (3.75, 4.35)
    p.set_at('O1', 1.4, 30.0, spot, 'walk', target='X2', label='screen')
    p.mark('set', 1.4)
    go = p.plant('O2', 1.45, 0.12)
    end = p.cut('O2', go, [(4.5, 3.4), (4.8, 5.0), (5.0, 6.85)], 'cut', name='offscreen', tag='comes off the screen')
    p.mark('go', go)
    p.breaks(go, end + 2.5, 'no switch call: the chaser is caught on the screen')
    p.chase('X1', 'O1', 0.0, end + 2.0, [(0.0, 'deny'), (1.2, ('help', (3.2, 4.9)))], avoid=AV['X1'])
    p.chase('X2', 'O2', 0.0, end + 0.3, [(0.0, 'hip')], screens=['O1'], side='over', avoid=['X4', 'X5', 'X1'], lag=1.0, see={'O1': 0.2})
    # V3 (25 Dec): caught on the screen = he arrives LATE, ~1.6 m short at the release (V2 had him 0.9 m away: not open)
    p.lmove('X2', end + 0.3, [front((5.0, 6.85), 1.6)], 'closeout', tag='late: caught on the screen')
    p.mark('lost', go + 0.6)
    rel = r3(end + 0.05)
    p.hold_to(rel)
    c = p.pass_('O3', 'O2', rel, style='chest', mark='p_wing')
    p.box(rel, 'R_WING_T', catch=c, only=['X5', 'X3', 'X4'])
    shoot(p, 'O2', c, wait=0.5, claim=1.0, says='the call was late: the target is open', three=True)
    return reg(p, chapter=8)


EX = {'O1': S['L_CORNER'], 'O2': S['R_WING'], 'O3': (0.0, 8.9), 'O4': S['L_WING'], 'O5': (3.5, 0.95)}


def extra(pid, title, game=False):
    """reversal, drive, kick, extra pass: O3 -> O4 (left wing, X5 closes); O4 drives the baseline gap, X3 steps up, X1
    helps off O1 in the corner; kick back to O3 at the top; X2 has sagged into the lane (two passes away) - the extra
    pass finds O2 on the right wing in rhythm, three over X2's late closeout"""
    p = new(pid, title, off=EX, ball='O3', key='TOP_ON')
    T = 0.0
    if game:
        c = pass_tri(p, 'O3', 'O4', 0.8, 'L_WING', onball='X5', mark='p_first')
        c = pass_tri(p, 'O4', 'O3', c + 1.0, 'TOP_ON', onball='X5', mark='p_rev0', past=['X5'])
        T = c - 0.6
    c = pass_tri(p, 'O3', 'O4', T + 1.0, 'L_WING', onball='X5', mark='p_rev')
    d0 = r3(c + 0.6)
    p.hold_to(d0)
    e = p.dribble('O4', d0, d0 + 1.2, [(-5.7, 5.6), (-4.7, 3.9)], 'run', mark='drive')
    p.lmove('X3', d0 + 0.25, [(-3.7, 3.2)], 'shuffle', tag='steps up on the drive')
    p.lmove('X5', d0 + 0.2, [(-4.3, 5.1)], 'shuffle', tag='trails the drive')
    p.lmove('X4', d0 + 0.3, [(-0.3, 2.2)], 'shuffle', tag='to the rim')
    rel = r3(e + 0.05)
    p.hold_to(rel)
    c2 = pass_tri(p, 'O4', 'O3', rel, {'X5': (-0.6, 7.2), 'X3': (-1.95, 2.6), 'X4': (0.6, 2.35)}, mark='p_kick', style='chest',
                  react={'X5': 0.15})
    p.mark('extra', c2 + 0.3)
    c3 = pass_tri(p, 'O3', 'O2', c2 + 0.35, {'X5': (1.2, 6.9), 'X4': (1.9, 2.5)}, mark='p_extra', style='chest')
    shoot(p, 'O2', c3, wait=0.5, claim=1.0, says='the extra pass: the target in rhythm', three=True)
    chasers(p, c3 + 1.6, extra={'X2': [(0.0, 'deny'), (p.marks['p_rev'], ('help', (3.0, 4.6))), (p.marks['p_extra'] + 0.55, 'onball')]}, X2={'lag': 0.5})
    return reg(p, chapter=10 if game else 8)


# =================================================================================================== CH9 MISTAKES
PS = {'O1': (0.0, 8.9), 'O2': S['R_WING'], 'O3': S['L_WING'], 'O4': S['L_CORNER'], 'O5': (-3.0, 1.4)}


def passive(pid, title):
    """MISTAKE: passive secondary creators - O3 catches, holds, looks for the denied targets; nobody moves; late,
    contested three over X5, miss"""
    p = new(pid, title, off=PS)
    c = pass_tri(p, 'O1', 'O3', 0.9, 'L_WING', onball='X5', mark='p_wing')
    triple(p, 'O3', c, 2.6)
    p.mark('looks', c + 0.6)
    rel = r3(c + 2.6)
    p.hold_to(rel)
    p.miss('O3', rel, hit=0.12, three=True)
    p.ball[-1]['contested'] = True
    chasers(p, rel + 1.0)
    return reg(p, chapter=9)


CR = {'O1': (0.0, 8.9), 'O2': S['R_WING'], 'O3': S['L_WING'], 'O4': (-3.6, 1.1), 'O5': (-3.2, 2.9)}


def crowd(pid, title):
    """MISTAKE: poor spacing - O4 and O5 in the same gap on the left block: X3 guards both; O3 drives, nobody to kick to,
    tough contested floater, miss"""
    p = new(pid, title, off=CR)
    c = pass_tri(p, 'O1', 'O3', 0.9, 'L_WING', onball='X5', mark='p_wing', over={'X3': (-2.2, 1.7)})
    d0 = r3(c + 0.7)
    p.hold_to(d0)
    e = p.dribble('O3', d0, d0 + 2.1, [(-3.8, 7.0), (-2.4, 5.4), (-2.0, 4.4)], 'run', mark='drive')
    p.lmove('X5', d0 + 0.1, [(-3.1, 5.0)], 'run', tag='slides with the drive')
    p.lmove('X3', d0 + 0.4, [(-2.45, 3.5)], 'shuffle', tag='one defender, two attackers')
    p.miss('O3', r3(e + 0.4), hit=0.14)
    p.ball[-1]['contested'] = True
    chasers(p, e + 1.2)
    return reg(p, chapter=9)


ST2 = {'O1': (0.0, 8.9), 'O2': S['R_WING'], 'O3': S['L_WING'], 'O4': S['L_CORNER'], 'O5': (0.0, HP_Y)}   # V2 C-042-2: static on the FT line, no lane stay


def static(pid, title):
    """MISTAKE: a static high post - O5 stands at the free-throw line while X5 sits in front of him; the ball goes
    O1 -> O3 -> O1 around him, he never gets it"""
    p = new(pid, title, off=ST2, d0={'X5': (0.0, 5.25)})
    c = pass_tri(p, 'O1', 'O3', 0.9, {'X5': (-0.75, 5.25), 'X3': (-2.6, 2.5), 'X4': (0.6, 2.3)}, mark='p_wing')
    p.mark('static', c + 0.3)
    c = pass_tri(p, 'O3', 'O1', c + 1.4, {'X5': (0.0, 5.25), 'X3': (-1.95, 2.6), 'X4': (1.95, 2.6)}, mark='p_back')
    p.hold_to(c + 1.4)
    chasers(p, c + 1.4)
    return reg(p, chapter=9)


def rush(pid, title):
    """MISTAKE: a contested shot after one pass - O1 to O3, who fires right away over X5's closeout: miss"""
    p = new(pid, title)
    c = pass_tri(p, 'O1', 'O3', 0.9, 'L_WING', onball='X5', mark='p_wing', over={'X5': (-4.2, 6.35)})
    triple(p, 'O3', c, 0.4)
    p.miss('O3', r3(c + 0.35), hit=0.15, three=True)
    p.ball[-1]['contested'] = True
    p.mark('contest', c + 0.3)
    chasers(p, c + 1.6)
    return reg(p, chapter=9)


if __name__ == '__main__':
    only = sys.argv[1:]
    for f, pid, title in [
        (recog, 'recog', 'Recognise it: only the two chasers follow'),
        (force, 'force', 'MISTAKE: forcing the pass to a target, steal'),
        (gaps, 'gaps', 'Three on three: high post, corners, short corner, reversal'),
        (inv, 'inv', 'Two high, one low: attack the baseline'),
        (decoy, 'decoy', 'Decoys: both targets clear, three on three'),
        (scr_chaser, 'scr-chaser', 'Screen the chaser: the zone helps, the screener is open'),
        (bscreen, 'bscreen', 'A target sets the ball screen: turn the corner'),
        (tslip, 'tslip', 'Target screens target: slip before the switch'),
        (swclean, 'swclean', 'MISTAKE: the same screen every time, clean switch'),
        (backdoor, 'backdoor', 'Backdoor on the overplay: dump-off'),
        (lambda a, b: backdoor(a, b, 'layup'), 'backdoor2', 'Backdoor when the chaser turns his head'),
        (hp_shot, 'hp-shot', 'High post: nobody steps up, shot'),
        (hp_baseline, 'hp-base', 'High post: low steps up, baseline cutter'),
        (hp_kick, 'hp-kick', 'High post: the weak side helps, kick out'),
        (hp_drive, 'hp-drive', 'High post: attack the gap'),
        (overload, 'overload', 'Overload: corner and short corner'),
        (lambda a, b: overload(a, b, True), 'overload-rev', 'Overload taken away: reverse the ball'),
        (pnr, 'pnr', 'Secondary pick and roll: the top defender alone'),
        (creator, 'creator', 'Secondary creator: drive and kick'),
        (reloc, 'reloc', 'Target relocates behind the help'),
        (scr_target, 'scr-target', 'Screen for a target while his chaser helps'),
        (cross, 'cross', 'Targets cross: late call, open'),
        (extra, 'extra', 'Reversal, drive, kick, extra pass to the target'),
        (passive, 'passive', 'MISTAKE: passive secondary creators'),
        (crowd, 'crowd', 'MISTAKE: two players in the same gap'),
        (static, 'static', 'MISTAKE: static high post'),
        (rush, 'rush', 'MISTAKE: contested shot after one pass'),
        (lambda a, b: hp_baseline(a, b, True), 'g1', 'Possession 1: secondary creators, high post, baseline cut'),
        (lambda a, b: tslip(a, b, True), 'g2', 'Possession 2: targets screen, late switch, slip'),
        (lambda a, b: extra(a, b, True), 'g3', 'Possession 3: reversal, drive, kick, extra pass'),
    ]:
        if only and pid not in only:
            continue
        f('e2al42-' + pid, title)
    idx = os.path.join(HERE, 'plays-index.json')
    old = json.load(open(idx)) if (only and os.path.exists(idx)) else {}
    old.update(ALL)
    json.dump(old, open(idx, 'w'), indent=1)
    print(len(ALL), 'plays')
