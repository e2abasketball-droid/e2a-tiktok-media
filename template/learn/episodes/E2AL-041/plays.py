#!/usr/bin/env python3
"""E2A LEARN 041 - THE IVERSON CUT: every play of the lesson (game speed; the edit remaps time).

Built with the reusable Iverson kit learn/lib/iverson.py (two stationary elbow screens, the cutter across the top,
time-and-distance and shoulder-to-shoulder records) on stagger.chase / offball / spacing / mankit / playkit.
  O1 ball handler (top) . O2 cutter (right wing -> left wing) . O3 right corner . O4 first screener (right elbow)
  O5 second screener (left elbow)
  python3 learn/episodes/E2AL-041/plays.py [pid ...]   -> template/tactical/plays/e2al41-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, R4  # noqa: E402
from spacing import front  # noqa: E402
from iverson import IVPlay, TOP, WING_R, CORNER_R, ELBOW_R, ELBOW_L, CATCH, SELL, LANE, dist  # noqa: E402

ALL = {}


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    return p


def triple(p, pid, c, dur=1.3, face='rim'):
    p.act(pid, {'type': 'shotready', 'face': face, 'from': r3(c - 0.3), 'to': r3(c + dur)})


def entry(p, t_up=0.3):
    """game situations: O1 brings the ball up from half court to the top; returns the time he arrives"""
    p.place('O1', (0.9, 12.6))
    p.place('X1', (0.8, 10.7))
    end = p.dribble('O1', t_up, t_up + 2.2, [(0.75, 11.0), TOP], kind='jog')
    p.lmove('X1', t_up + 0.1, [(0.65, 9.9), (0.6, 8.95)], 'shuffle', tag='picks up the ball')
    p.mark('entry', t_up)
    return end


def wing_pass(p, end, passer='O1', style='chest', spot=CATCH, mark='p_wing', lead=0.0):
    """the entry pass to the cutter as he arrives on the wing (released so it meets him at `end`)"""
    fl = 0.25 + dist(p.pos(passer, end), spot) / 11.0
    rel = r3(end - fl + 0.1 - lead)
    p.hold_to(rel)
    d_ = dist(p.pos(passer, rel), spot)
    c = p.pass_(passer, 'O2', rel, style=style, fl=r3(min(fl, d_ / 7.2)), mark=mark)
    return rel, c


def base(p, t0=0.5, trail=True, t1x=None, **kw):
    p.screens_on(0.3)
    go, end = p.sell_and_go(t0, **kw)
    if trail:
        p.chase_trail(0.0, t1x or end + 0.6)
    return go, end


# =================================================================================================== TRAIL -> PENETRATION
def trail(pid, title, t_in=0.5, ent=False):
    """X2 trails on the rim-side hip: both screeners stand on his line (two contacts); O2 catches with X2 behind and
    still running -> immediate penetration (rip, one hard dribble middle-down), X5 helps late from the second screener,
    layup"""
    p = IVPlay(pid, title)
    if ent:
        t_in = entry(p) - 1.0
    go, end = base(p, t_in, trail=False)
    p.trail_bumps(out=(-4.05, 7.35))
    rel, c = wing_pass(p, end)
    # X2 arrives from behind, still running (attacking his momentum)
    p.lmove('X2', p.m['X2'].t, [(-4.7, 7.5)], 'adjust', tag='flies at the catch from behind')
    triple(p, 'O2', c, 0.45)
    t_d = r3(c + 0.42)
    DR = [(-4.6, 6.2), (-3.3, 4.6), (-2.15, 3.35)]
    p.drive('O2', t_d, DR, t_d + 1.25)
    p.mark('drive', t_d)
    p.lmove('X2', r3(t_d + 0.15), [(-4.2, 6.4), (-3.1, 5.0)], 'run', tag='beaten: chases from behind')
    p.teach('X2', t_d, 30.0, 'flew at the catch: beaten by the drive')
    p.lmove('X5', r3(t_d + 0.35), [(-1.45, 3.6)], 'run', tag='helps late')
    p.lmove('X4', r3(t_d + 0.5), [(0.9, 3.4)], 'shuffle', tag='sinks')
    fin = (-0.75, 1.55)
    p.layup('O2', p.m['O2'].t, finish=fin)
    p.claim(type='open', player='O2', at='layup', min=0.8, says='he trails: attack his momentum')
    return reg(p)


# =================================================================================================== UNDER -> CATCH AND SHOOT
UNDER_X2 = [(3.9, 5.1), (2.35, 5.05), (0.0, 5.05), (-2.35, 5.0), (-3.75, 5.35)]


def under(pid, title, ent=False):
    """X2 goes UNDER both screeners (between them and the basket; X4 / X5 give him room): no contact, he arrives low ->
    the space is above him: catch and shoot"""
    p = IVPlay(pid, title)
    t_in = entry(p) - 1.0 if ent else 0.5
    p.screens_on(0.3, hit=(False, False))
    go, end = p.sell_and_go(t_in)
    p.follow('X2', 'O2', 0.0, go + 0.1, stance='straight', lag=0.25)
    p.stop('X2', p.m['X2'].t, 0.2)
    tx = r3(go + 0.18)
    ux = p.lmove('X2', tx, UNDER_X2, 'run', tag='goes under both screens')
    p.mark('under', tx)
    p.lmove('X4', r3(go - 0.3), [(1.4, 4.1)], 'adjust', tag='gives him room under the screen')
    p.lmove('X5', r3(go - 0.1), [(-1.45, 4.15)], 'adjust', tag='gives him room under the screen')
    rel, c = wing_pass(p, end)
    triple(p, 'O2', c)
    p.lmove('X2', max(r3(ux + 0.02), r3(c - 0.1)), [front(CATCH, 1.95)], 'closeout', tag='closes out from below: late')
    p.teach('X2', go, 30.0, 'went under both screens: the space is above him')
    p.shot('O2', r3(c + 0.45), three=True)
    p.claim(type='open', player='O2', at='shot', min=1.4, says='under the screens: catch and shoot')
    return reg(p)


def lob(p, a, b, tc, mark):
    """a lead lob from the top over the ball handler's defender to a cutter at the rim (flight ~ d / 6.6 + 0.05 s: a
    firm lob, not a floater)"""
    pb = p.pos(b, tc)
    fl = 0.9
    for _ in range(3):
        fl = dist(p.pos(a, tc - fl), pb) / 6.6 + 0.05
    rel = r3(max(tc - fl, p.tb + 0.05))
    p.hold_to(rel)
    return p.pass_(a, b, rel, style='overhead', fl=r3(tc - rel), lead=True, mark=mark, arc=3.0)


def reset(p, c, who='O2', to='O1', dt=1.1):
    p.hold_to(r3(c + dt))
    d = dist(p.pos(who, c + dt), p.pos(to, c + dt))
    return p.pass_(who, to, r3(c + dt), style='chest', fl=r3(min(0.25 + d / 11.0, d / 7.0)), mark='p_reset')


# =================================================================================================== ANTICIPATION -> BACKDOOR
X2_HIGH0 = (4.05, 7.1)            # he refuses the sell and sits on the high side
X2_OVER = [(2.6, 7.95), (0.0, 8.05), (-2.6, 7.9), (-4.45, 7.55)]
PLANT = (-0.95, 7.17)
BD = [(-0.75, 5.6), (-0.5, 3.9)]
BD_FIN = (-0.35, 1.85)


def anticip(pid, title, force=False, ent=False, help_=False):
    """X2 reads the Iverson cut: he refuses the sell, sits on the high side and runs over the top EARLY to the receiving
    spot (top lock). O2 reads it between the screens: plant, backdoor down the middle of the empty paint: lob, layup.
    force=True: the mistake - O2 runs to the wing anyway and forces a contested three over X2 (miss).
    help_=True (game 3): X5 leaves O5 to stop the backdoor; O2 drops it off to O5 diving: the screener finishes."""
    p = IVPlay(pid, title)
    t_in = entry(p) - 1.0 if ent else 0.5
    p.screens_on(0.3, hit=(False, False), used=(True, force))
    p.lmove('X2', t_in + 0.1, [(4.2, 5.6), X2_HIGH0], 'shuffle', tag='refuses the sell: high side')
    p.walk('O2', t_in, [SELL], tag='prepares his defender')
    p.mark('sell', t_in)
    go = p.plant('O2', p.m['O2'].t, 0.14)
    p.mark('go', go)
    p.mark('cut', go)
    tx = p.lmove('X2', r3(max(go + 0.1, p.m['X2'].t + 0.02)), X2_OVER, 'sprint', tag='anticipates: over the top to the receiving spot')
    p.mark('jump', r3(go + 0.1))
    p.act('X2', {'type': 'face', 'face': 'O2', 'from': r3(tx - 0.1), 'to': r3(tx + 3.0)})
    if force:
        end = p.cut('O2', go, LANE, 'sprint', name='iverson', tag='runs to the wing anyway')
        p.lmove('X2', tx + 0.05, [front(CATCH, 1.35)], 'adjust', tag='waits at the catch')
        rel, c = wing_pass(p, end + 0.55)
        triple(p, 'O2', c)
        rim = p.miss('O2', r3(c + 0.55), hit=0.15)
        p.ball[-1]['contested'] = True
        p.mark('contest', c)
        p.lmove('X5', c, [(-0.55, 2.55)], 'run', tag='boxes the paint')
        p.act('X5', {'type': 'face', 'face': 'rim', 'from': r3(rim - 0.8), 'to': r3(rim + 0.55)})
        p.rebound('X5', r3(rim + 0.55))
        p.ball[-1]['to'] = [0.55, 2.23, 2.55]   # engine frame: into the chin pocket (the fallback catch point sat 0.4 m behind it)
        p.extra_act['X5'][-1]['face'] = 'rim'
        return reg(p)
    up = p.cut('O2', go, LANE[:3] + [PLANT], 'sprint', name='up', tag='across the top: reads the defender')
    p.mark('read', r3(up - 0.45))
    tp = p.plant('O2', up, 0.12)
    p.mark('plant', tp - 0.12)
    p.cut('O2', tp, BD, 'jog' if help_ else 'cut', name='backdoor', tag='backdoor behind him')
    p.mark('bd', tp)
    p.teach('X2', tp - 0.3, 30.0, 'anticipated the receiving spot: beaten by the backdoor')
    p.lmove('X2', tx + 0.1, [(-4.1, 6.4), (-3.35, 4.9)], 'run', tag='too late: the backdoor is gone')
    if not help_:
        tc = p.catch_on_run('O2', tp + 0.15, BD_FIN, 2.35)
        c = lob(p, 'O1', 'O2', tc, 'p_bd')
        p.layup('O2', c, finish=BD_FIN)
        p.lmove('X5', r3(c - 0.3), [(-1.35, 3.7)], 'shuffle', tag='helps late')
        p.claim(type='open', player='O2', at='p_bd_c', min=1.0, says='anticipation: backdoor into the empty paint')
        return reg(p)
    # game 3: the help rotates, the screener finishes
    tc = p.catch_on_run('O2', tp + 0.15, BD_FIN, 2.2)
    c = lob(p, 'O1', 'O2', tc, 'p_bd')
    th = r3(tp + 0.35)
    p.lmove('X5', th, [(-0.55, 3.6), (-0.3, 2.35)], 'run', tag='leaves the screener: stops the backdoor')
    p.teach('X5', th, 30.0, 'rotates to stop the backdoor: his screener is free')
    p.mark('help', th)
    p.lmove('O5', r3(th + 0.25), [(-2.4, 4.7), (-2.35, 3.0)], 'cut', tag='dives behind the help')
    p.mark('dive', r3(th + 0.25))
    fin = (-1.15, 1.6)
    t2 = r3(c + 0.55)
    p.hold_to(t2)
    c2 = p.pass_('O2', 'O5', t2, style='bounce', fl=r3(dist(p.pos('O2', t2), p.pos('O5', t2 + 0.3)) / 7.5), mark='p_dump')
    p.layup('O5', c2, finish=fin)
    p.lmove('X4', r3(c2 - 0.4), [(0.6, 2.9)], 'run', tag='rotates late')
    p.claim(type='open', player='O5', at='p_dump_c', min=0.9, says='anticipation, the help rotates: the screener finishes')
    return reg(p)


# =================================================================================================== SWITCH -> SEAL / KEEP MOVING
def switch(pid, title, front_=False):
    """X4 switches onto the cutter at the first screen (steps up over the top); X2 runs into O4 and takes him on the HIGH
    side. front_=False: O4 keeps him on his back and steps down: lob over the top from O1, finish (interior mismatch).
    front_=True: X2 fronts the seal -> keep moving: O2 clears to the left corner, O1 attacks the middle, X5 steps up, O5
    dives: bounce pass, layup."""
    p = IVPlay(pid, title, d0={'X1': (0.0, 9.0)})
    p.screens_on(0.3, hit=(True, False))
    go, end = p.sell_and_go(0.5)
    p1 = p.marks['past1']
    t_sw = r3(p1 - 0.75)
    p.lmove('X4', t_sw, [(1.3, 6.3)], 'run', tag='switches: steps up to meet the cutter')
    p.guard('X4', 'O2', t_sw)
    p.mark('switch', t_sw)
    p.follow('X2', 'O2', 0.0, go + 0.22, stance='straight', lag=0.2)
    p.m['X2'].followed = False
    o4 = p.pos('O4', p1)
    c1 = (o4[0] + 0.6, o4[1] + 0.42)
    t1 = p.lmove('X2', p.m['X2'].t, [c1], 'run', tag='trails into the first screen')
    p.contact('O4', 'X2', t1 - 0.04)
    p.guard('X2', 'O4', t1)
    p.follow('X4', 'O2', p.m['X4'].t, end + 0.3, stance='trail', lag=0.22, vmax=5.4)
    p.stop('X4', p.m['X4'].t)
    s1 = p._screen_body('O4')
    if not front_:
        hi = p.lmove('X2', r3(t1 + 0.15), [(o4[0] + 0.15, o4[1] + 0.82)], 'adjust', tag='switches onto the screener: high side')
        s1['t_off'] = r3(hi - 0.1)
        t_seal = r3(hi)
        p.act('O4', {'type': 'face', 'face': 'O1', 'from': r3(t_seal - 0.3), 'to': r3(t_seal + 0.6)})
        p.mark('seal', t_seal)
        p.lmove('O4', t_seal, [(1.85, 4.6), (1.05, 3.2)], 'jog', tag='seals him on his back, steps down to the rim')
        p.lmove('X2', r3(t_seal + 0.2), [(2.2, 5.4), (1.6, 4.1)], 'jog', tag='sealed: on his back')
        p.teach('X2', t_seal, 30.0, 'smaller defender sealed on the screener')
        fin = (0.65, 1.7)
        tc = p.catch_on_run('O4', t_seal + 0.2, fin, 1.9)
        c = lob(p, 'O1', 'O4', tc, 'p_post')
        p.layup('O4', c, finish=fin)
        p.lmove('X3', r3(c - 0.6), [(2.6, 2.4)], 'run', tag='helps late from the corner')
        p.claim(type='open', player='O4', at='p_post_c', min=0.8, says='switch: seal the smaller defender, play inside')
        return reg(p)
    # front the seal -> keep moving
    lo = p.lmove('X2', r3(t1 + 0.15), [(o4[0] + 0.55, o4[1] - 0.3), (o4[0] - 0.1, o4[1] - 0.78)], 'adjust', tag='fronts the seal: low side')
    s1['t_off'] = r3(t1 + 0.4)
    p.mark('front', r3(t1 + 0.15))
    p.lmove('O2', r3(end + 0.05), [(-6.2, 4.4), (-6.65, 1.6)], 'jog', tag='keeps moving: clears to the corner')
    p.mark('clear', r3(end + 0.05))
    p.lmove('X4', r3(end + 0.3), [(-5.6, 2.6)], 'jog', tag='goes with him')
    t_d = r3(end + 0.35)
    p.drive('O1', t_d, [(-0.9, 9.0), (-1.6, 7.6), (-1.4, 6.15)], t_d + 1.75)
    p.mark('attack', t_d)
    p.lmove('X1', r3(t_d + 0.1), [(-0.4, 8.4), (-0.75, 7.1), (-0.55, 6.0)], 'run', tag='chases the drive')
    ts = r3(t_d + 0.6)
    p.lmove('X5', ts, [(-1.45, 5.1)], 'shuffle', tag='steps up to the ball')
    p.mark('stepup', ts)
    p.teach('X5', ts, 30.0, 'steps up to the ball: his screener dives')
    p.lmove('O5', r3(ts + 0.25), [(-2.6, 4.7), (-1.9, 3.1)], 'cut', tag='dives')
    p.mark('dive', r3(ts + 0.25))
    fin = (-0.85, 1.6)
    tc = p.catch_on_run('O5', ts + 0.4, fin, 2.0)
    c = p.lead_pass('O1', 'O5', tc, style='bounce', mark='p_dive')
    p.layup('O5', c, finish=fin)
    p.claim(type='open', player='O5', at='p_dive_c', min=0.9, says='keep moving: the cutter clears, the ball attacks, the screener dives')
    return reg(p)


# =================================================================================================== INTO PICK AND ROLL
BS = (-4.0, 7.75)                   # the side ball screen: on X2's middle side


def pnr(pid, title, cov='drop', ent=False):
    """the Iverson cut, X5 helps on the cutter at the second screen (steps up), then O5 steps out and sets a ball
    screen for the receiver; X5 is late. drop: X5 drops, O2 pulls up from the middle. show: X5 shows high, O5 rolls
    into the open paint, bounce pass, layup."""
    p = IVPlay(pid, title)
    t_in = entry(p) - 1.0 if ent else 0.5
    p.screens_on(0.3)
    go, end = p.sell_and_go(t_in)
    p.trail_bumps(out=(-4.35, 7.05))
    p2 = p.marks['past2']
    th = r3(p2 - 0.5)
    p.lmove('X5', th, [(-2.6, 5.2), (-3.0, 5.95)], 'run', tag='helps on the cutter at the exit of the second screen')
    p.mark('x5help', th)
    p.teach('X5', th, 30.0, 'helps on the cut: late to the ball screen')
    rel, c = wing_pass(p, end)
    triple(p, 'O2', c, 0.9)
    p.lmove('X2', p.m['X2'].t, [(-4.8, 6.6)], 'adjust', tag='recovers: in front of the receiver')
    s2 = p._screen_body('O5')
    t_out = r3(c + 0.4)
    s2['t_off'] = r3(t_out - 0.05)
    t_bs = r3(c + 1.35)
    p.lmove('O5', t_out + 0.05, [(-2.6, 7.3), (-3.4, 7.8), BS], 'jog', tag='steps out to the ball screen')
    p.set_at('O5', t_bs, t_bs + 1.0, None, 'jog', target='X2', label='ballscreen')
    p.mark('bs', t_bs)
    p.lmove('O4', r3(c + 0.2), [(3.6, 7.6)], 'jog', tag='lifts: empties the paint')
    p.lmove('X4', r3(c + 0.35), [(2.6, 6.7)], 'shuffle', tag='follows')
    t_d = r3(t_bs + 0.25)
    p.mark('drive', t_d)
    hit = p.lmove('X2', r3(t_d - 0.05), [(-4.55, 7.0)], 'shuffle', tag='hits the ball screen')
    ev = p._screen_body('O5', t_bs + 0.1)
    ev['contact'], ev['target'] = r3(hit - 0.05), 'X2'
    p.stagger['contacts'].append({'screener': 'O5', 'defender': 'X2', 't': r3(hit - 0.05), 'v': 1.4})
    if cov == 'drop':
        p.lmove('X5', r3(t_bs - 0.5), [(-2.6, 5.6)], 'shuffle', tag='drop: late, stays back')
        p.drive('O2', t_d, [(-4.95, 8.25), (-3.75, 8.4), (-2.5, 7.75), (-1.55, 7.05)], t_d + 2.1)
        p.lmove('X2', r3(hit + 0.15), [(-4.5, 8.0), (-3.5, 8.6), (-2.75, 8.4)], 'run', tag='over the screen: chases behind')
        p.lmove('X5', r3(t_d + 0.9), [(-1.95, 5.25)], 'shuffle', tag='contains, too deep')
        p.lmove('O5', r3(t_bs + 0.6), [(-3.75, 6.6), (-3.1, 4.9)], 'jog', tag='rolls')
        p.roll('O5', r3(t_bs + 0.6), r3(t_bs + 2.0))
        pu = p.m['O2'].t
        triple(p, 'O2', pu, 0.5)
        p.shot('O2', r3(pu + 0.35), three=False)
        p.claim(type='open', player='O2', at='shot', min=1.4, says='the big drops: pull up from the middle')
        return reg(p, coverage='drop')
    # show: X5 jumps high in front of the ball
    p.lmove('X5', r3(t_bs - 0.2), [(-3.25, 8.6)], 'run', tag='late, then shows high on the ball')
    p.mark('show', r3(t_bs - 0.25))
    p.drive('O2', t_d, [(-5.0, 8.4), (-4.2, 9.25), (-2.9, 9.35)], t_d + 1.45)
    p.lmove('X2', r3(hit + 0.15), [(-4.6, 8.0), (-3.7, 8.75)], 'run', tag='over the screen')
    t_roll = r3(t_bs + 0.75)
    p.lmove('O5', t_roll, [(-3.2, 6.3), (-2.2, 4.5), (-1.35, 3.1)], 'run', tag='rolls into the open paint')
    p.roll('O5', t_roll, r3(t_roll + 1.6))
    p.mark('roll', t_roll)
    p.lmove('X5', r3(t_roll + 0.35), [(-3.0, 7.5), (-3.3, 5.7)], 'run', tag='recovers: behind the roller')
    p.lmove('X4', r3(t_roll + 0.5), [(1.0, 4.2)], 'run', tag='low help: too far')
    fin = (-0.6, 1.6)
    tc = p.catch_on_run('O5', t_roll + 0.5, fin, 2.4)
    c2 = p.lead_pass('O2', 'O5', tc, style='bounce', mark='p_roll')
    p.layup('O5', c2, finish=fin)
    p.claim(type='open', player='O5', at='p_roll_c', min=1.0, says='the big shows: the screener rolls into an open paint')
    return reg(p, coverage='show')


# =================================================================================================== INTO HANDOFF
HO = (-3.05, 8.45)


def dho(pid, title):
    """O1 dribbles toward the cutter; O2 comes off both screens and takes the handoff from O1 (X2 behind twice); O5
    clears to the left short corner, O4 lifts to the right wing; O2 turns the corner downhill, X3 leaves the corner to
    help, kick-out: corner three"""
    p = IVPlay(pid, title)
    p.screens_on(0.3)
    go, end = p.sell_and_go(0.5, lane=LANE[:5] + [(-3.0, 7.55)])
    p.trail_bumps(out=(-2.35, 7.15))
    p.dribble('O1', r3(go + 0.2), r3(p.marks['past2'] - 0.1), [(-0.9, 9.6), HO], kind='jog')
    p.lmove('X1', r3(go + 0.3), [(-0.8, 9.0), (-2.2, 9.15)], 'shuffle', tag='follows the ball, high side')
    t_ho = r3(end - 0.02)
    p.mark('handoff', t_ho)
    c = p.pass_('O1', 'O2', t_ho, style='handoff', fl=0.2, mark='p_dho')
    p.lmove('O1', r3(c + 0.2), [(-4.4, 9.6)], 'jog', tag='replaces: wide')
    p.lmove('X1', r3(c + 0.3), [(-3.9, 8.9)], 'shuffle', tag='stays with him')
    s2 = p._screen_body('O5')
    s2['t_off'] = r3(p.marks['past2'] + 0.4)
    p.lmove('O5', r3(p.marks['past2'] + 0.45), [(-3.0, 4.6), (-4.6, 2.7), (-5.8, 2.0)], 'jog', tag='clears to the short corner: empties the paint')
    p.lmove('X5', r3(p.marks['past2'] + 0.5), [(-3.05, 3.35), (-4.55, 1.9)], 'run', tag='goes with him')
    s1 = p._screen_body('O4')
    s1['t_off'] = r3(p.marks['past1'] + 0.9)
    p.lmove('O4', r3(p.marks['past1'] + 0.95), [(4.0, 7.1), (5.3, 6.4)], 'jog', tag='lifts to the right wing')
    p.lmove('X4', r3(p.marks['past1'] + 1.1), [(4.2, 5.6)], 'jog', tag='goes with him')
    t_d = r3(c + 0.3)
    p.drive('O2', t_d, [(-3.6, 6.4), (-2.7, 4.7), (-1.6, 3.45)], t_d + 1.75)
    p.mark('drive', t_d)
    p.lmove('X2', r3(t_d + 0.1), [(-2.7, 6.6), (-2.0, 5.0)], 'run', vmax=5.6, tag='behind again: chases')
    p.teach('X2', t_d, 30.0, 'behind after the handoff')
    th = r3(t_d + 0.6)
    p.lmove('X3', th, [(2.2, 2.6), (-0.4, 2.85)], 'run', tag='weak-side help: leaves the corner')
    p.mark('help', th)
    p.teach('X3', th, 30.0, 'weak-side help on the drive')
    t_k = r3(p.m['O2'].t + 0.05)
    p.hold_to(t_k)
    c2 = p.pass_('O2', 'O3', t_k, style='chest', mark='p_kick')
    p.lmove('X3', r3(t_k + 0.15), [front(CORNER_R, 1.6)], 'closeout', tag='long closeout')
    triple(p, 'O3', c2)
    p.shot('O3', r3(c2 + 0.55), three=True)
    p.claim(type='open', player='O3', at='shot', min=1.4, says='handoff, help from the corner: kick-out three')
    return reg(p)


# =================================================================================================== DECOY
def decoy(pid, title, who='O4'):
    """everyone watches the cutter. who='O4': X4 steps out to help on the cutter at the first screen, O4 slips to the
    rim. who='O5': X5 jumps the cut at the second screen, O5 dives inside. Lob from O1, layup: the cutter never touches
    the ball."""
    p = IVPlay(pid, title, d0={'X1': (0.0, 9.0)} if who == 'O4' else None)
    p.screens_on(0.3)
    go, end = p.sell_and_go(0.5)
    p.trail_bumps(out=(-4.0, 7.3), hits=(True, who == 'O4'))
    x, k = ('X4', 'past1') if who == 'O4' else ('X5', 'past2')
    tp = p.marks[k]
    th = r3(tp - 0.75)
    sp = p.pos(who, tp)
    p.lmove(x, th, [(1.25, 5.9)] if who == 'O4' else [(-2.6, 5.2), (-3.25, 6.25)], 'run', tag='steps out to help on the cutter')
    p.mark('help', th)
    p.teach(x, th, 30.0, 'helps on the cutter: his screener slips')
    ev = p._screen_body(who)
    t_go = r3(tp + 0.12)
    ev['t_off'] = r3(t_go - 0.05)
    path = [(1.75, 4.6), (0.9, 3.1)] if who == 'O4' else [(-1.85, 4.6), (-1.0, 3.1)]
    p.lmove(who, t_go, path, 'cut', tag='slips to the rim' if who == 'O4' else 'dives inside')
    p.mark('slip', t_go)
    fin = (0.55, 1.65) if who == 'O4' else (-0.55, 1.65)
    tc = p.catch_on_run(who, t_go + 0.3, fin, 2.0)
    c = lob(p, 'O1', who, tc, 'p_slip')
    p.layup(who, c, finish=fin)
    p.lmove(x, r3(c - 0.55), [(sp[0] * 0.35, 3.4)], 'run', tag='recovers late')
    other = 'X5' if who == 'O4' else 'X4'
    p.lmove(other, r3(c - 0.4), [(-0.9 if who == 'O4' else 0.9, 3.0)], 'shuffle', tag='helps late')
    p.claim(type='open', player=who, at='p_slip_c', min=0.9, says='the cutter as a decoy: the screener is free')
    return reg(p)


# =================================================================================================== MISTAKES
def contested(p, end, reset_=True):
    rel, c = wing_pass(p, end)
    p.mark('contested', c)
    if reset_:
        reset(p, c)
    return c


def m_angle(pid, title):
    """poor screening angle: both screeners set LOW (below the elbows) and flat - nobody stands on the defender's line:
    X2 slides straight through on the cutter's hip, contested catch, reset"""
    p = IVPlay(pid, title)
    p.place('O4', (2.6, 4.95))
    p.place('O5', (-2.6, 4.95))
    p.place('X4', (1.85, 4.2))
    p.place('X5', (-1.85, 4.2))
    p.screens_on(0.3, hit=(False, False), wide=True)
    go, end = p.sell_and_go(0.5)
    p.chase('X2', 'O2', 0.0, end + 0.9, [(0.0, 'straight'), (go + 0.3, 'hip'), (end - 0.2, ('help', front(CATCH, 1.0)))],
            screens=['O4', 'O5'], see=2.6, lag=0.08, vmax=6.7, amax=10.5, avoid=['X4', 'X5'])
    p.mark('through', p.marks['past1'])
    contested(p, end)
    return reg(p)


def m_moving(pid, title):
    """first screen legal (contact, over the top); at the second screen X2 is running over the top, clear of O5 - O5
    steps INTO his path at the last moment, still moving at the contact: offensive foul (the whistle stops the play)"""
    p = IVPlay(pid, title)
    p.screens_on(0.3)
    go, end = p.sell_and_go(0.5)
    p1, p2 = p.marks['past1'], p.marks['past2']
    p.follow('X2', 'O2', 0.0, go + 0.22, stance='straight', lag=0.2)
    p.m['X2'].followed = False
    o4, o5 = p.pos('O4', p1), p.pos('O5', p2)
    from iverson import profile_keys
    mv = p.m['X2']
    a, b = mv.wp[-2], mv.wp[-1]
    v0 = math.hypot(b[1] - a[1], b[2] - a[2]) / max(1e-6, b[0] - a[0])
    mv.raw(profile_keys(mv.pos, [(o4[0] + 0.6, o4[1] + 0.42)], mv.t, v0, 1.1))
    p.contact('O4', 'X2', mv.t)
    # over the top, on the HIGH line (clear of O5's legal spot by 1.1 m)
    keys = profile_keys(mv.pos, [(o4[0] - 0.15, o4[1] + 0.9), (o4[0] - 1.3, o4[1] + 1.0), (o5[0] + 1.3, o5[1] + 1.05), (o5[0] - 1.6, o5[1] + 1.1)], mv.t, 1.1, 4.5)
    # cut the run where he reaches x = o5 + 0.75 (the contact): he is knocked to a stop (<= 10.5 m/s2)
    k = next(i for i, w in enumerate(keys) if w[1] <= o5[0] + 0.75)
    mv.raw(keys[:k + 1])
    w0, w1 = keys[k - 1], keys[k]
    dt = w1[0] - w0[0]
    vx, vy = (w1[1] - w0[1]) / dt, (w1[2] - w0[2]) / dt
    px, py, t = w1[1], w1[2], w1[0]
    t_c = r3(t)
    V = math.hypot(vx, vy)
    while V > 0.05:
        nv = max(0.0, V - 10.5 * 0.04)
        f_ = nv / V
        vx, vy, V = vx * f_, vy * f_, nv
        px, py, t = px + vx * 0.04, py + vy * 0.04, t + 0.04
        mv.wp.append([R4(t), R4(px), R4(py)])
    mv.pos, mv.t = (px, py), t
    # O5 steps up into him: the step peaks at the contact
    s2 = p._screen_body('O5')
    t_step = r3(t_c - 0.4)
    s2['t_off'], s2['hit'] = r3(t_step - 0.05), False
    xc = (w1[1], w1[2])
    p.lmove('O5', t_step, [(xc[0] - 0.1, xc[1] - 0.8)], 'adjust', dur=0.66, tag='steps INTO his path: moving screen')
    p.screen('O5', 'X2', t_step, r3(t_c + 0.9), contact=t_c, kind='off-ball', legal=False, label='moving')
    p.mark('foul', t_c)
    mv.hold(t_c + 2.0)
    p.hold_to(t_c + 2.1)
    return reg(p, end=t_c + 2.3)


def m_speed(pid, title):
    """one constant speed: no preparation, a jog all the way; X2 sees both screens coming and steps round them on the
    cutter's hip (no contact): attached, contested catch, reset"""
    p = IVPlay(pid, title)
    p.screens_on(0.3, hit=(False, False))
    go = 0.6
    p.mark('go', go)
    end = p.cut('O2', go, LANE, 'jog', name='iverson', tag='one constant speed')
    p.mark('cut', go)
    for s, k in (('O4', 'past1'), ('O5', 'past2')):
        sp = p.pos(s, go)
        p.mark(k, min((w[0] for w in p.m['O2'].wp if w[0] >= go), key=lambda tt: dist(p.m['O2'].at(tt), sp)))
    p.chase('X2', 'O2', 0.0, end + 0.9, [(0.0, 'hip'), (end - 0.2, ('help', front(CATCH, 1.0)))], screens=['O4', 'O5'], see=2.6,
            lag=0.12, vmax=5.0, avoid=['X4', 'X5'])
    p.mark('attached', p.marks['past2'])
    contested(p, end)
    return reg(p)


HIGH_LANE = [(4.45, 6.2), (3.4, 7.55), (2.35, 7.95), (0.0, 7.98), (-2.35, 7.95), (-3.95, 7.5), CATCH]


def m_far(pid, title):
    """too far from the screens: the cutter runs 1.9 m above them; X2 cuts between the cutter and the screeners, no
    contact: attached, contested catch, reset"""
    p = IVPlay(pid, title)
    p.screens_on(0.3, hit=(False, False), wide=True)
    go, end = p.sell_and_go(0.5, lane=HIGH_LANE)
    p.chase('X2', 'O2', 0.0, end + 0.9, [(0.0, 'straight'), (go + 0.3, 'rimhip'), (end - 0.2, ('help', front(CATCH, 1.0)))],
            screens=['O4', 'O5'], see=2.6, lag=0.12, vmax=6.6, amax=10.5, avoid=['X4', 'X5'])
    p.rimhip_off = 0.55
    p.mark('between', p.marks['past1'])
    contested(p, end)
    return reg(p)


def m_late(pid, title):
    """late pass: X2 went under, the cutter is open as he comes off the second screen - the ball handler holds it: X2
    closes out, the advantage is gone, reset"""
    p = IVPlay(pid, title)
    p.screens_on(0.3, hit=(False, False))
    go, end = p.sell_and_go(0.5)
    p.follow('X2', 'O2', 0.0, go + 0.1, stance='straight', lag=0.25)
    p.stop('X2', p.m['X2'].t, 0.2)
    ux = p.lmove('X2', r3(go + 0.18), UNDER_X2, 'run', tag='goes under both screens')
    p.lmove('X4', r3(go - 0.3), [(1.4, 4.1)], 'adjust', tag='gives him room')
    p.lmove('X5', r3(go - 0.1), [(-1.45, 4.15)], 'adjust', tag='gives him room')
    triple(p, 'O2', end, 1.6)
    p.mark('open', end)
    late = r3(end + 1.0)
    p.lmove('X2', r3(ux + 0.02), [front(CATCH, 0.95)], 'closeout', tag='closes out: the advantage is gone')
    p.hold_to(late)
    c = p.pass_('O1', 'O2', late, style='chest', mark='p_wing')
    p.mark('late', late)
    reset(p, c)
    return reg(p)


def m_crowd(pid, title):
    """overcrowded: the screeners stand 2.2 m apart in the middle, the corner player drifts up to the right slot; X3 is
    free to sag into the paint: O2 catches with X2 behind and drives - X3 is waiting, the drive dies, kick back out"""
    p = IVPlay(pid, title, d0={'X4': (0.8, 5.15), 'X5': (-0.8, 5.15)})
    p.place('O4', (1.1, 6.05))
    p.place('O5', (-1.1, 6.05))
    p.screens_on(0.3)
    p.lmove('O3', 0.3, [(6.5, 3.4), (6.3, 6.0), (4.9, 7.9)], 'jog', tag='drifts up: leaves the corner')
    p.lmove('X3', 0.6, [(2.6, 5.0), (1.4, 4.3)], 'jog', tag='free to sag into the paint')
    p.mark('crowd', 0.3)
    go, end = p.sell_and_go(0.5, lane=[(4.45, 5.65), (3.0, 6.9), (1.1, 7.0), (0.0, 7.08), (-1.1, 7.0), (-3.95, 7.0), CATCH])
    p.trail_bumps(out=(-3.9, 7.35))
    rel, c = wing_pass(p, end)
    p.lmove('X2', p.m['X2'].t, [(-4.7, 7.5)], 'adjust', tag='flies at the catch')
    triple(p, 'O2', c, 0.45)
    t_d = r3(c + 0.42)
    p.drive('O2', t_d, [(-4.6, 6.2), (-3.55, 4.95)], t_d + 1.0)
    p.mark('drive', t_d)
    p.lmove('X3', r3(t_d - 0.2), [(-1.6, 3.9), (-2.75, 4.3)], 'run', tag='helps for free: meets the drive')
    p.mark('help', r3(t_d - 0.2))
    p.teach('X3', t_d - 0.2, 30.0, 'his man left the corner: he helps for free')
    p.lmove('X2', r3(t_d + 0.15), [(-4.4, 6.3), (-4.35, 5.85)], 'run', tag='chases')
    p.teach('X2', t_d, 30.0, 'beaten by the drive')
    stop = p.m['O2'].t
    p.mark('dead', stop)
    p.hold_to(r3(stop + 0.5))
    c2 = p.pass_('O2', 'O1', r3(stop + 0.5), style='chest', mark='p_out')
    return reg(p)


def build(only=None):
    L = [(trail, 'e2al41-trail', 'E2AL-041 trail: immediate penetration'),
         (under, 'e2al41-under', 'E2AL-041 under: catch and shoot'),
         (anticip, 'e2al41-anticip', 'E2AL-041 anticipation: backdoor'),
         (switch, 'e2al41-switch', 'E2AL-041 switch: seal the smaller defender'),
         (lambda a, b: switch(a, b, front_=True), 'e2al41-flow', 'E2AL-041 switch, seal fronted: keep moving'),
         (lambda a, b: pnr(a, b, 'drop'), 'e2al41-pnr-drop', 'E2AL-041 into pick and roll: drop, pull-up'),
         (lambda a, b: pnr(a, b, 'show'), 'e2al41-pnr-show', 'E2AL-041 into pick and roll: show, roll'),
         (dho, 'e2al41-dho', 'E2AL-041 into handoff: downhill, kick-out'),
         (decoy, 'e2al41-decoy', 'E2AL-041 decoy: the first screener slips'),
         (lambda a, b: decoy(a, b, 'O5'), 'e2al41-decoy2', 'E2AL-041 decoy: the second screener dives'),
         (m_angle, 'e2al41-m-angle', 'E2AL-041 mistake: poor screening angle'),
         (m_moving, 'e2al41-m-moving', 'E2AL-041 mistake: illegal moving screen'),
         (m_speed, 'e2al41-m-speed', 'E2AL-041 mistake: one constant speed'),
         (m_far, 'e2al41-m-far', 'E2AL-041 mistake: too far from the screens'),
         (m_late, 'e2al41-m-late', 'E2AL-041 mistake: late pass'),
         (m_crowd, 'e2al41-m-crowd', 'E2AL-041 mistake: poor weak-side spacing / overcrowded'),
         (lambda a, b: anticip(a, b, force=True), 'e2al41-m-force', 'E2AL-041 mistake: forcing the first option'),
         (lambda a, b: under(a, b, ent=True), 'e2al41-game1', 'E2AL-041 game 1: under, open three'),
         (lambda a, b: pnr(a, b, 'show', ent=True), 'e2al41-game2', 'E2AL-041 game 2: Iverson into pick and roll'),
         (lambda a, b: anticip(a, b, ent=True, help_=True), 'e2al41-game3', 'E2AL-041 game 3: anticipation, the screener finishes')]
    if os.path.exists(os.path.join(HERE, 'plays-index.json')):
        ALL.update(json.load(open(os.path.join(HERE, 'plays-index.json'))))
    for f, pid, title in L:
        if only and pid not in only:
            continue
        f(pid, title)
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    return ALL


if __name__ == '__main__':
    b = build(sys.argv[1:] or None)
    print(len(b), 'plays:', ', '.join(f"{k} {v['duration']:.1f}s" for k, v in b.items()))
