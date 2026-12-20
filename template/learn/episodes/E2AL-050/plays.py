#!/usr/bin/env python3
"""E2A LEARN 050 - THE HORNS OFFENSE: every play of the lesson (game speed; the edit remaps time).

Kit: learn/lib/horns.py (HPlay on dho / stagger / offball / spacing / mankit / playkit). Every action is authored on the
RIGHT (O5 = right elbow = the first screener, O4 = left elbow = the second big); flip=True writes the left-elbow version.
  O1 ball handler (top) . O4 left elbow . O5 right elbow . O3 left corner . O2 right corner

  python3 learn/episodes/E2AL-050/plays.py        -> template/tactical/plays/e2al50-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3  # noqa: E402
from horns import (HPlay, ball_screen, roll, other_big_top, corners_hold, elbow_entry, TOP, EL_L, EL_R,  # noqa: E402
                   CO_L, CO_R, HORNS_DEF, SCREEN, T_GO)

ALL = {}
LEAD = 2.6


def reg(p, **meta):
    for fn in getattr(p, 'post', []):
        fn()
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    return p


def x5_late(p, t0, t1=None, off=(-0.3, 0.4)):
    """the screener's defender recovers LATE: he chases the roller from behind (top / inside side, out of the passing
    lane from the ball side). Deferred: written once the roller's track is final (reg)."""
    p.post = getattr(p, 'post', []) + [lambda: trail(p, 'X5', 'O5', t0, t1 or p.m['O5'].t + 0.6, lag=0.5, off=off, mind=1.0, ramp=0.7)]


def face_rim(p, pid, c, dur=0.8):
    p.act(pid, {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(c + dur)})


def steal(p, a, x, t, style='chest', mark='p_forced', fl=None):
    c = p.pass_(a, x, t, style=style, fl=fl, mark=mark)
    p.ball[-1]['intercept'] = True
    p.mark('steal', c)
    p.flags['turnover'] = True
    return c


def trail(p, x, o, t0, t1, lag=0.6, off=(0.35, 0.25), mind=1.15, step=0.3, ramp=0.0):
    """defender x chases offensive player o from behind: o's spot `lag` s ago (+off), never closer than mind
    (ramp: blend from x's own spot at t0 into the chase over `ramp` s)"""
    t0 = max(t0, p.m[x].t + 0.05)
    pts, t = [], t0
    s0 = p.pos(x, t0)
    while t < t1:
        a, n = p.pos(o, t - lag), p.pos(o, t)
        q = (a[0] + off[0], a[1] + off[1])
        w = min(1.0, (t - t0) / ramp) if ramp else 1.0
        w = w * w * (3 - 2 * w)
        q = (s0[0] + (q[0] - s0[0]) * w, s0[1] + (q[1] - s0[1]) * w)
        d = math.hypot(q[0] - n[0], q[1] - n[1])
        if d < mind:
            q = (n[0] + (q[0] - n[0]) * mind / max(d, 1e-3), n[1] + (q[1] - n[1]) * mind / max(d, 1e-3))
        pts.append((r3(t), (round(q[0], 3), round(q[1], 3))))
        t += step
    p.timed(x, pts)


# ------------------------------------------------------------------------------------------- chapter 1-2: the alignment
def align(pid='e2al50-align', lead=LEAD, hold=5.0):
    """game-speed entry into Horns, then the picture holds (O1 dribbling at the top)"""
    p = HPlay(pid, 'E2AL-050 the Horns alignment', lead=lead)
    p.dribble_to(lead + hold, hand='engine')
    return reg(p)


def bad_spacing():
    """poor spacing: corners drift up to the short wings, the elbows sit too close (next to the lane) -> one defender
    guards two (X3 between O3 and O4, X2 between O2 and O5)"""
    p = HPlay('e2al50-badspace', 'E2AL-050 poor Horns spacing', lead=LEAD,
              d0={'X2': (4.3, 3.4), 'X3': (-4.3, 3.4)})
    T = LEAD
    p.lmove('O2', 0.4, [(5.35, 4.6)], 'jog', dur=1.8, tag='drifts up')
    p.lmove('O3', 0.4, [(-5.35, 4.6)], 'jog', dur=1.8, tag='drifts up')
    p.lmove('X2', 0.6, [(3.45, 4.35)], 'adjust', dur=1.8, tag='guards two')
    p.lmove('X3', 0.6, [(-3.45, 4.35)], 'adjust', dur=1.8, tag='guards two')
    p.lmove('O4', T + 0.1, [(-1.35, 6.35)], 'walk', tag='too close')
    p.lmove('O5', T + 0.1, [(1.35, 6.35)], 'walk', tag='too close')
    p.lmove('X4', T + 0.2, [(-1.1, 5.55)], 'adjust')
    p.lmove('X5', T + 0.2, [(1.1, 5.55)], 'adjust')
    p.dribble_to(T + 5.0, hand='engine')
    p.taught('spacing', 0.4, T + 5.0)
    return reg(p)


# ------------------------------------------------------------------------------------------- chapter 3: Horns pick and roll
def pnr(pid='e2al50-pnr', lead=0.0, flip=False, title='E2AL-050 Horns pick and roll: the helper stays home, hit the roller'):
    """show coverage: X5 shows and recovers late, X3 (weak corner) stays home on his shooter, X2 home -> roll pass, layup"""
    p = HPlay(pid, title, lead=lead, flip=flip)
    G = ball_screen(p, 'show')
    other_big_top(p, G + 0.3)
    roll(p, G + 0.45)
    x5_late(p, G + 0.8, off=(-0.45, 0.45))
    p.guard('X5', 'O5', G + 1.2)
    p.guard('X1', 'O1', G + 1.05)
    corners_hold(p, G + 0.6, x3=(-4.6, 2.55))
    p.mark('home', G + 0.9)
    t = r3(G + 1.5)
    c = p.pass_('O1', 'O5', t, style='bounce', lead=True, mark='p_roll')
    p.lmove('X3', c - 0.35, [(-2.9, 2.2)], 'run', tag='too late')
    p.layup('O5', c, finish=(0.05, 1.45))
    p.claim(type='open', player='O5', at='p_roll_c', min=1.0, says='the helper stayed home: the roller is open')
    return reg(p, side='left' if flip else 'right')


def tag():
    """the weak-side corner defender X3 tags the roller -> skip pass to O3 in the corner, long closeout, three"""
    p = HPlay('e2al50-tag', 'E2AL-050 Horns pick and roll: the weak corner tags, skip pass')
    G = ball_screen(p, 'show')
    other_big_top(p, G + 0.3)
    roll(p, G + 0.45)
    p.lmove('X5', G + 1.05, [(1.35, 6.9), (1.0, 4.9)], 'run', tag='recovers, late')
    p.guard('X1', 'O1', G + 1.05)
    p.lmove('X3', G + 0.75, [(-1.45, 2.85)], 'run', tag='tags the roller')
    p.guard('X3', 'O5', G + 1.25)
    p.mark('tag', G + 0.75)
    p.lmove('X2', G + 0.6, [(5.05, 2.5)], 'adjust')
    t = r3(G + 1.45)
    c = p.pass_('O1', 'O3', t, style='overhead', arc=3.4, mark='p_skip')   # V2 (C-050-1): SYS-2 cap 3.4 m; V1 arc 3.2 flew 1.71 s (apex 5.17 m)
    p.lmove('X3', c - 0.45, [(-5.55, 2.25)], 'closeout', tag='long closeout')
    p.guard('X3', 'O3', c - 0.45)
    face_rim(p, 'O3', c, 0.6)
    p.shot('O3', r3(c + 0.5), three=True)
    p.claim(type='open', player='O3', at='shot', min=1.4, says='the tag leaves the weak corner open')
    return reg(p)


DROP_LOW = ((1.4, 6.1), [(1.3, 5.3), (1.0, 4.6)])     # V3: X5 at the free-throw line, then between the ball and the roller


def drop(pid='e2al50-drop'):
    """drop: X5 stays back, O1 turns the corner and pulls up at the free-throw line extended"""
    p = HPlay(pid, 'E2AL-050 drop: pull up')
    # V3 (owner 20 Dec, 3:52): X5 drops LOWER and stays between the ball and the roller (V1/V2 stepped up to O1 at the
    # arc and left O5 alone in the lane): the roll and the rim are covered, the pull-up is the window
    G = ball_screen(p, 'drop', drive=[(0.95, 9.75), (1.95, 9.0), (2.45, 8.05)], x1_path=[(0.0, 9.3), (0.65, 9.85), (1.3, 9.95), (1.5, 9.8)],
                    drop_low=DROP_LOW)
    other_big_top(p, G + 0.3)
    roll(p, G + 0.45)
    corners_hold(p, G + 0.6)
    e = p.m['O1'].t
    face_rim(p, 'O1', e, 0.6)
    p.shot('O1', r3(e + 0.45), three=False)
    p.claim(type='open', player='O1', at='shot', min=1.3, says='the big stays back: the pull-up is open')
    return reg(p)



# ------------------------------------------------------------------------------------------- chapter 4: roll and pop
def rollpop(pid='e2al50-rollpop', helps=True):
    """O5 screens and rolls, O4 pops from the left elbow to the three-point line. helps=True: X4 (the pop defender) helps
    on the roll -> the shooter is open; False: X4 stays home -> the roller is open"""
    p = HPlay(pid, 'E2AL-050 roll and pop: ' + ('the pop defender helps, the shooter is open' if helps else 'he stays home, the roller is open'))
    G = ball_screen(p, 'show')
    roll(p, G + 0.45)
    p.lmove('O4', G + 0.35, [(-3.6, 6.9), (-4.55, 7.3)], 'jog', tag='pops to the three-point line')
    p.mark('pop', G + 0.35)
    x5_late(p, G + 0.8, off=(0.45, 0.35) if helps else (-0.45, 0.45))
    p.guard('X5', 'O5', G + 1.2)
    p.guard('X1', 'O1', G + 1.05)
    corners_hold(p, G + 0.6)
    if helps:
        p.lmove('X4', G + 0.55, [(-0.75, 4.15)], 'run', tag='helps on the roll')
        p.guard('X4', 'O5', G + 0.55)
        p.mark('help', G + 0.55)
        t = r3(G + 1.45)
        c = p.pass_('O1', 'O4', t, style='overhead', arc=2.8, mark='p_pop')
        p.lmove('X4', c - 0.4, [(-3.6, 6.55)], 'closeout', tag='late closeout')
        p.guard('X4', 'O4', c - 0.4)
        face_rim(p, 'O4', c, 0.6)
        p.shot('O4', r3(c + 0.5), three=True)
        p.claim(type='open', player='O4', at='shot', min=1.4, says='the pop defender helped: the shooter is open')
    else:
        p.lmove('X4', G + 0.55, [(-3.75, 6.65)], 'shuffle', tag='stays home with the shooter')
        p.lmove('X3', G + 0.9, [(-4.6, 2.55)], 'adjust', tag='stays home')
        t = r3(G + 1.5)
        c = p.pass_('O1', 'O5', t, style='bounce', lead=True, mark='p_roll')
        p.layup('O5', c, finish=(0.05, 1.45))
        p.claim(type='open', player='O5', at='p_roll_c', min=1.0, says='he stays home: the roller is open')
    return reg(p)


# ------------------------------------------------------------------------------------------- chapter 5: elbow entry
def backdoor():
    """entry to the left elbow; O3 lifts to the wing, X3 denies the wing pass -> backdoor cut, bounce pass, layup"""
    p = HPlay('e2al50-bd', 'E2AL-050 elbow entry: the wing is denied, backdoor')
    p.dribble_to(0.9, hand='engine')
    p.lmove('O3', 0.3, [(-6.2, 4.0), (-5.55, 6.1)], 'jog', tag='lifts to the wing')
    p.lmove('X3', 0.45, [(-5.3, 4.3), (-4.75, 6.4)], 'shuffle', tag='denies the wing')
    c = elbow_entry(p, 1.5, step=(-3.0, 6.6), x_to=(-2.35, 5.95))
    t0 = p.walk('O3', p.m['O3'].t + 0.05, [(-5.75, 6.5)], tag='sells')
    p.plant('O3', t0)
    fin = (-0.75, 1.35)
    tc0 = p.m['O3'].t
    p.cut('O3', tc0, [(-4.95, 4.3), (-3.35, 2.45), (-1.7, 1.55)], tag='backdoor')
    p.mark('cut', tc0)
    p.lmove('X3', tc0 + 0.25, [(-4.6, 4.8), (-3.2, 3.5), (-2.3, 2.7)], 'run', tag='beaten, chases')
    p.lmove('X2', c, [(4.8, 2.5)], 'adjust')
    tc = p.catch_on_run('O3', tc0, fin, 2.6)
    c2 = p.lead_pass('O4', 'O3', tc, style='bounce', mark='p_bd')
    p.layup('O3', c2, finish=fin)
    p.claim(type='open', player='O3', at='p_bd_c', min=0.9, says='denied on the wing: backdoor')
    return reg(p)


def dho_base(pid, title, lead=0.0):
    """entry to the left elbow, O4 dribbles toward the left wing (left slot), O3 comes up from the corner for the handoff.
    Returns (play, exchange time). After: O3 has the ball turning the corner downhill (the lesson writes the rest)."""
    p = HPlay(pid, title, lead=lead)
    T = lead
    p.dribble_to(T + 0.9, hand='engine')
    c = elbow_entry(p, T + 1.4, step=(-2.75, 6.45), x_to=(-2.3, 5.85))
    # O1 after the entry: away to the right wing (spacing for the kick-out)
    p.lmove('O1', c + 0.2, [(2.6, 8.9), (4.85, 7.25)], 'jog', tag='spaces to the right wing')
    p.lmove('X1', c + 0.35, [(2.25, 8.2), (3.65, 6.7)], 'shuffle', tag='follows, sagged')
    # O4: two dribbles to the left slot, planted
    spot = (-2.85, 8.15)
    ta, th = c + 1.6, c + 2.0
    p.bring('O4', c + 0.4, ta, spot)
    p.lmove('X4', c + 0.5, [(-2.4, 7.25)], 'shuffle', tag='with the ball')
    # O3: up from the corner to the wing, sell, then shoulder to shoulder at the exchange (high side), downhill
    tp = p.take_point(spot, (-3.4, 9.1), 0.88)
    keys = [(T + 0.9, (-6.62, 1.85)), (c + 0.1, (-6.0, 4.4)), (c + 0.68, (-5.75, 5.35)), (c + 0.85, (-5.75, 5.35)),
            (c + 1.5, (-5.0, 6.95)), (th - 0.15, (-4.2, 8.0)), (th + 0.11, tp),
            (th + 0.5, (-2.05, 9.05)), (th + 0.85, (-1.15, 8.2)), (th + 1.3, (-0.6, 6.2)), (th + 1.75, (-0.35, 4.95)), (th + 2.15, (-0.3, 4.65))]
    p.route('O3', keys)
    c2 = p.handoff('O4', 'O3', th, screen_on='X3')
    p.ball_side_hip('X3', 'O3', T + 0.3, th + 2.2, screens=['O4'], side='over', stances=[(0.0, 'straight'), (c + 0.8, 'ihip')])
    p.lmove('O5', c + 0.6, [(2.7, 3.2), (2.75, 1.7)], 'jog', tag='dives to the dunker spot')
    p.lmove('X5', c + 0.75, [(1.75, 2.5)], 'shuffle', tag='with his man')
    p.mark('dho', th)
    return p, th, c2


def dho_extra(pid='e2al50-dho', lead=0.0, title='E2AL-050 elbow entry into the handoff, drive, kick, extra pass'):
    p, th, c2 = dho_base(pid, title, lead)
    # the drive: O3 dribbles downhill from the take; X1 helps (stunts) off O1, O3 kicks to O1, X2 rotates up, extra pass
    e = th + 2.15
    p.dribble_to(e, 'O3')
    p.mark('drive', c2 + 0.3)
    p.lmove('X1', th + 0.95, [(0.85, 6.55)], 'run', tag='helps on the drive')
    p.guard('X1', 'O3', th + 1.6)
    p.mark('help', th + 0.95)
    p.lmove('X4', th + 0.4, [(-1.8, 6.4)], 'run', tag='recovers')
    p.lmove('X5', th + 0.6, [(1.2, 2.6)], 'adjust', tag='holds the rim')
    t = r3(e + 0.35)
    c3 = p.pass_('O3', 'O1', t, style='chest', mark='p_kick')
    # V2 (C-050-2, three seconds): after the kick the driver clears the lane to the weak-side short corner (V1 stood at
    # (0.3, 4.65) until the shot: 3.4 s in the restricted area)
    p.lmove('O3', r3(t + 0.1), [(-1.6, 4.3), (-3.25, 3.6)], 'jog', tag='clears the lane')
    p.lmove('X2', t - 0.1, [(4.1, 6.45)], 'closeout', tag='rotates up')
    p.guard('X2', 'O1', t - 0.1)
    p.lmove('X1', c3, [(3.1, 6.3)], 'run', tag='recovers')
    p.guard('X1', 'O2', c3 + 0.95)
    face_rim(p, 'O1', c3, 0.3)
    t2 = r3(c3 + 0.45)
    c4 = p.pass_('O1', 'O2', t2, style='chest', fl=0.62, mark='p_extra', min_hold=0.4)
    p.lmove('X1', c4 - 0.2, [(5.1, 2.7)], 'closeout', tag='too far')
    face_rim(p, 'O2', c4, 0.6)
    p.shot('O2', r3(c4 + 0.5), three=True)
    p.claim(type='open', player='O2', at='shot', min=1.6, says='the extra pass: the corner is open')
    return reg(p)


def split():
    """entry to the right elbow; the passer splits: he screens away for the left elbow (who pops up to the top, his
    defender caught on the screen) and then cuts to the rim. O5 hits the open shooter at the top."""
    p = HPlay('e2al50-split', 'E2AL-050 elbow entry: split, screen away and cut', d0={'X1': (-0.55, 8.6)})
    p.dribble_to(0.9, hand='engine')
    c = elbow_entry(p, 1.4, to='O5', step=(2.75, 6.45), x_to=(2.3, 5.85))
    p.lmove('X1', c - 0.1, [(0.45, 8.05)], 'adjust', tag='jumps to the ball')
    p.lmove('O1', c + 0.1, [(-1.1, 8.6), (-2.4, 6.75)], 'jog', tag='screens away')
    ts = r3(p.m['O1'].t + 0.1)
    p.hold_until('O1', ts + 1.4)
    tc = ts + 0.15
    p.screen('O1', 'X4', ts, ts + 1.4, contact=tc + 0.4, kind='off-ball', label='screen away')
    p.lmove('X1', c + 0.35, [(-0.6, 7.2)], 'shuffle', tag='follows, sagged')
    p.timed('O4', [(tc - 0.7, EL_L), (tc - 0.15, (-3.1, 5.55)), (tc, (-3.1, 5.55)), (tc + 0.45, (-3.45, 6.5)), (tc + 0.85, (-3.4, 7.45)),
                   (tc + 1.35, (-2.55, 8.5)), (tc + 1.75, (-2.2, 8.85))])
    p.timed('X4', [(tc - 0.6, HORNS_DEF['X4']), (tc - 0.1, (-2.3, 5.1)), (tc + 0.4, (-2.35, 5.9)), (tc + 0.7, (-2.45, 5.97)),
                   (tc + 1.15, (-3.1, 6.4)), (tc + 1.6, (-2.85, 7.15)), (tc + 2.0, (-2.0, 7.4))])
    p.mark('pop', tc)
    corners_hold(p, c)
    t = r3(tc + 1.35)
    c2 = p.pass_('O5', 'O4', t, style='chest', mark='p_top')
    p.mark('cut', ts + 1.45)
    p.lmove('O1', ts + 1.45, [(-1.0, 4.6), (-0.65, 3.0)], 'cut', tag='cuts to the rim')
    p.lmove('X1', ts + 1.55, [(-0.5, 5.2)], 'run', tag='with the cutter')
    face_rim(p, 'O4', c2, 0.6)
    p.shot('O4', r3(c2 + 0.5), three=True)
    p.claim(type='open', player='O4', at='shot', min=1.4, says='the split: screened, open at the top')
    return reg(p)


def hilo():
    """entry to the left elbow; the right elbow seals his defender and dives; high-low lob over the top"""
    p = HPlay('e2al50-hilo', 'E2AL-050 elbow entry: high to low', d0={'X5': (1.75, 5.35)})
    p.dribble_to(0.9, hand='engine')
    c = elbow_entry(p, 1.4, step=(-2.75, 6.45), x_to=(-2.3, 5.85))
    p.lmove('O5', c + 0.1, [(3.3, 4.7), (1.75, 3.05)], 'jog', tag='seals and dives')
    p.lmove('X5', c + 0.75, [(2.25, 4.15)], 'shuffle', tag='sealed on the high side')
    p.mark('seal', c + 0.6)
    p.lmove('X1', c, [(0.0, 7.9)], 'adjust')
    corners_hold(p, c)
    t = r3(c + 1.2)
    c2 = p.pass_('O4', 'O5', t, style='overhead', arc=2.9, fl=0.88, mark='p_hilo')
    p.lmove('X5', c2 + 0.1, [(1.35, 2.75)], 'run', tag='too late')
    p.layup('O5', c2, finish=(0.45, 1.45))
    p.claim(type='open', player='O5', at='p_hilo_c', min=0.7, says='sealed: high to low')
    return reg(p)



# ------------------------------------------------------------------------------------------- chapter 6: Horns into Spain
def spain(pid='e2al50-spain', lead=0.0, pop=False, title=None):
    """O5 ball screen (drop), O4 drops behind it and back screens X5 on his way to the roller, then pops to the top.
    pop=False: X4 stays with O4 -> the roller is free. pop=True: X4 helps on the roll -> the pop is open."""
    p = HPlay(pid, title or ('E2AL-050 Horns into Spain: ' + ('the helper tags the roll, the pop is open' if pop else 'the big is caught, the roller is free')), lead=lead)
    T = p.T
    G = ball_screen(p, 'drop')
    B = (1.05, 5.55)                      # the back screen, on X5's way from the drop to the roller
    p.lmove('O4', T + 1.0, [(-1.2, 6.15), B], 'jog', tag='drops behind the ball screen')
    p.lmove('X4', T + 1.5, [(-1.3, 5.3), (-1.0, 6.9)], 'shuffle', tag='follows, sagged')
    tb = r3(max(p.m['O4'].t + 0.05, G + 0.6, p.m['X5'].t + 0.2))
    p.hold_until('O4', tb + 0.8)
    p.lmove('O5', G + 0.45, [(0.6, 7.6), (-0.05, 5.4), (-0.15, 3.4)], 'run', tag='rolls past the back screen')
    p.roll('O5', G + 0.45, G + 2.0)
    p.mark('roll', G + 0.45)
    hit = r3(tb + 0.35)
    if pop:      # the helper took the roll: X5 stays caught behind the back screen a beat longer
        p.timed('X5', [(hit - 0.5, (1.8, 6.5)), (hit, (1.62, 6.25)), (hit + 0.35, (1.68, 6.3)), (hit + 0.9, (1.65, 5.6)), (hit + 1.6, (1.4, 4.65))])
    else:
        p.timed('X5', [(hit - 0.5, (1.8, 6.5)), (hit, (1.62, 6.25)), (hit + 0.35, (1.68, 6.3)), (hit + 0.9, (2.1, 5.5)), (hit + 1.5, (1.4, 3.95))])
    p.screen('O4', 'X5', tb, tb + 0.8, contact=hit, kind='back', label='spain')
    p.action('spain', tb)
    p.guard('X5', 'O5', hit + 0.9)
    p.guard('X1', 'O1', G + 1.2)
    corners_hold(p, G + 0.6)
    p.lmove('O4', tb + 0.85, [(0.9, 7.3), (0.2, 8.6)], 'jog', tag='pops to the top')
    p.mark('pop', tb + 0.85)
    t = r3(max(p.m['O1'].t + 0.05, hit + 0.45))
    if not pop:
        p.lmove('X4', tb + 0.95, [(-0.1, 7.7)], 'shuffle', tag='stays with the popper')
        c = p.pass_('O1', 'O5', t, style='bounce', lead=True, mark='p_roll')
        p.layup('O5', c, finish=(0.0, 1.45))
        p.claim(type='open', player='O5', at='p_roll_c', min=1.0, says='the big is caught: the roller is free')
    else:
        p.lmove('X4', hit - 0.1, [(-0.75, 5.2), (0.3, 4.2)], 'run', tag='helps on the roll')
        p.guard('X4', 'O5', hit - 0.1)
        p.mark('help', hit - 0.1)
        t = r3(max(t, p.m['O4'].t - 0.4))
        c = p.pass_('O1', 'O4', t, style='chest', fl=0.38, mark='p_pop')
        p.lmove('X4', c - 0.35, [(0.25, 7.2)], 'closeout', tag='late closeout')
        p.guard('X4', 'O4', c - 0.35)
        face_rim(p, 'O4', c, 0.6)
        p.shot('O4', r3(c + 0.5), three=True)
        p.claim(type='open', player='O4', at='shot', min=1.3, says='the helper tagged the roll: the pop is open')
    return reg(p)


# ------------------------------------------------------------------------------------------- chapter 7: DHO counters
def dho_setup(pid, title, lead=0.0, o5dive=True, x4=(-2.4, 7.25)):
    """entry to the left elbow and O4's two dribbles to the left slot (planted at ta). Returns (p, c, ta, th, tp)."""
    p = HPlay(pid, title, lead=lead)
    T = lead
    p.dribble_to(T + 0.9, hand='engine')
    c = elbow_entry(p, T + 1.4, step=(-2.75, 6.45), x_to=(-2.3, 5.85))
    p.lmove('O1', c + 0.2, [(2.6, 8.9), (4.85, 7.25)], 'jog', tag='spaces to the right wing')
    p.lmove('X1', c + 0.35, [(2.25, 8.2), (3.65, 6.7)], 'shuffle', tag='follows, sagged')
    spot = (-2.85, 8.15)
    ta, th = c + 1.6, c + 2.0
    p.bring('O4', c + 0.4, ta, spot)
    p.lmove('X4', c + 0.5, [x4], 'shuffle', tag='with the ball')
    if o5dive:
        p.lmove('O5', c + 0.6, [(2.7, 3.2), (2.75, 1.7)], 'jog', tag='dives to the dunker spot')
        p.lmove('X5', c + 0.75, [(1.75, 2.5)], 'shuffle', tag='with his man')
    tp = p.take_point(spot, (-3.4, 9.1), 0.88)
    p.route('O3', [(T + 0.9, (-6.62, 1.85)), (c + 0.1, (-6.0, 4.4)), (c + 0.68, (-5.75, 5.35)), (c + 0.85, (-5.75, 5.35)), (c + 1.5, (-5.0, 6.95))])
    return p, c, ta, th, tp


def dho_keep():
    """fake handoff: X3 and X4 both jump toward the receiver -> O4 keeps it and drives the gap to the rim"""
    p, c, ta, th, tp = dho_setup('e2al50-keep', 'E2AL-050 handoff counter: fake it, keep it, drive the gap', x4=(-1.95, 8.05))
    p.route('O3', [(th - 0.15, (-4.2, 8.0)), (th + 0.11, tp), (th + 0.5, (-2.4, 9.2)), (th + 0.85, (-1.85, 9.6))])
    p.lmove('X3', c + 0.3, [(-5.3, 4.6), (-4.45, 6.4), (-3.9, 7.5)], 'run', tag='jumps the handoff')
    p.mark('jump', th - 0.45)
    p.fake('O4', 'O3', th)
    fin = (-0.55, 1.4)
    p.dribble('O4', th + 0.32, th + 1.85, [(-2.5, 6.9), (-1.6, 4.6), (-1.05, 3.25)], 'run', mark='drive')
    p.lmove('X4', th + 0.6, [(-1.95, 7.0), (-1.95, 5.2), (-1.85, 3.9)], 'run', tag='beaten, chases')
    p.lmove('X5', th + 0.8, [(0.85, 3.0)], 'run', tag='late help')
    p.layup('O4', p.m['O4'].t, finish=fin)
    p.claim(type='open', player='O4', at='gather', min=1.0, says='fake handoff: the gap is open')
    return reg(p)


def dho_bd():
    """X3 overplays the handoff (jumps the take point) -> O3 plants and cuts backdoor, bounce pass from the pocket"""
    p, c, ta, th, tp = dho_setup('e2al50-dhobd', 'E2AL-050 handoff counter: the defender overplays, backdoor')
    tpl = th - 0.35
    p.route('O3', [(tpl, (-5.0, 7.1))])
    p.plant('O3', tpl)
    p.lmove('X3', c + 0.3, [(-5.2, 4.7), (-4.0, 6.4), (-4.05, 7.9)], 'run', tag='overplays, jumps the handoff')
    p.mark('overplay', c + 0.9)
    fin = (-0.85, 1.35)
    t0 = p.m['O3'].t + 0.05
    p.cut('O3', t0, [(-4.75, 5.4), (-3.4, 3.0), (-1.75, 1.6)], tag='backdoor')
    p.mark('cut', t0)
    p.lmove('X3', t0 + 0.3, [(-4.1, 6.2), (-3.2, 3.9), (-2.2, 2.6)], 'run', tag='beaten')
    tc = p.catch_on_run('O3', t0, fin, 2.6)
    p.hold_to(r3(tc - 0.75), 'O4')
    c2 = p.lead_pass('O4', 'O3', tc, style='bounce', mark='p_bd')
    p.layup('O3', c2, finish=fin)
    p.claim(type='open', player='O3', at='p_bd_c', min=0.9, says='overplayed: backdoor')
    return reg(p)


def dho_slip():
    """the handoff happens, X4 jumps out hard at the receiver -> O4 slips to the rim, O3 hits him"""
    p, c, ta, th, tp = dho_setup('e2al50-slip', 'E2AL-050 handoff counter: the big defender jumps out, slip')
    p.route('O3', [(th - 0.15, (-4.2, 8.0)), (th + 0.11, tp), (th + 0.55, (-2.7, 9.4)), (th + 1.0, (-2.45, 9.5))])
    c2 = p.handoff('O4', 'O3', th, screen_on='X3', screen_off=th + 0.4)
    p.ball_side_hip('X3', 'O3', 0.3, th + 1.0, screens=['O4'], side='over', stances=[(0.0, 'straight'), (c + 0.8, 'ihip')])
    p.lmove('X4', th - 0.1, [(-1.75, 8.6)], 'closeout', tag='jumps out at the receiver')
    p.guard('X4', 'O3', th)
    p.mark('jump', th - 0.1)
    fin = (-0.4, 1.4)
    t0 = th + 0.45
    p.cut('O4', t0, [(-2.4, 6.7), (-1.5, 4.5)], tag='slips to the rim')
    p.mark('slip', t0)
    p.lmove('X5', th + 0.9, [(1.0, 2.9)], 'run', tag='late help')
    p.dribble_to(r3(th + 0.85), 'O3')
    tc = p.catch_on_run('O4', t0, fin, 2.6)
    c3 = p.lead_pass('O3', 'O4', max(tc, th + 1.5), style='bounce', mark='p_slip')
    p.layup('O4', c3, finish=fin)
    p.claim(type='open', player='O4', at='p_slip_c', min=0.9, says='the big defender jumped out: slip')
    return reg(p)


def dho_pnr():
    """the handoff is contained (X3 recovers in front) -> the second big comes up and sets a ball screen: pick and roll"""
    p, c, ta, th, tp = dho_setup('e2al50-dhopnr', 'E2AL-050 handoff into a second pick and roll', o5dive=False)
    p.route('O3', [(th - 0.15, (-4.2, 8.0)), (th + 0.11, tp), (th + 0.55, (-2.7, 9.4)), (th + 1.0, (-2.45, 9.5))])
    c2 = p.handoff('O4', 'O3', th, screen_on='X3', screen_off=th + 0.4)
    p.act('O3', {'type': 'face', 'face': 'rim', 'from': r3(c2 + 0.05), 'to': r3(th + 1.2)})   # no catch-facing wrap after the take
    p.ball_side_hip('X3', 'O3', 0.3, th + 0.8, screens=['O4'], side='over', stances=[(0.0, 'straight'), (c + 0.8, 'ihip')])
    p.lmove('X3', th + 0.85, [(-3.1, 9.3), (-2.95, 8.55), (-2.3, 8.3)], 'shuffle', tag='recovers in front: contained')
    p.mark('contained', th + 0.9)
    p.lmove('O4', th + 0.5, [(-3.8, 7.65), (-4.6, 7.3)], 'jog', tag='spaces out after the handoff')
    p.lmove('X4', th + 0.55, [(-3.55, 6.5)], 'shuffle', tag='follows')
    S2 = (-1.45, 8.6)
    p.lmove('O5', th - 0.9, [(1.0, 7.0), S2], 'jog', tag='comes up for the second screen')
    p.lmove('X5', th - 0.7, [(0.35, 6.4), (-0.75, 7.05)], 'shuffle', tag='drop, with his man')
    ts = r3(max(p.m['O5'].t + 0.45, p.m['X3'].t + 0.1, th + 1.0))
    p.dribble_to(ts + 0.2, 'O3', hand=-1)
    p.screen('O5', 'X3', ts, ts + 0.52, contact=ts + 0.32, kind='ball', label='second screen')
    p.act('X3', {'type': 'bump', 'from': r3(ts + 0.28), 'to': r3(ts + 0.6)})
    p.mark('screen2', ts)
    g2 = ts + 0.25
    p.dribble('O3', g2, g2 + 1.35, [(-1.05, 9.65), (0.0, 8.95), (0.75, 7.45)], 'run', mark='drive2')
    p.lmove('X5', g2 + 0.2, [(-0.05, 6.75)], 'shuffle', tag='contains')
    p.lmove('O5', g2 + 0.35, [(-1.05, 7.4), (-0.6, 5.0), (-0.3, 3.4)], 'run', tag='rolls')
    p.roll('O5', g2 + 0.35, g2 + 1.8)
    p.lmove('X5', g2 + 1.0, [(-0.6, 5.7), (-0.8, 4.8)], 'run', tag='late to the roller')
    t = r3(p.m['O3'].t + 0.05)
    c3 = p.pass_('O3', 'O5', t, style='bounce', lead=True, mark='p_roll2')
    p.layup('O5', c3, finish=(-0.2, 1.45))
    p.lmove('X5', p.m['X5'].t + 0.05, [(-0.55, 3.1)], 'jog', tag='too late')
    p.lmove('X3', g2 + 0.7, [(-2.3, 9.0), (-1.75, 9.75), (-0.7, 9.85), (0.15, 9.2)], 'run', tag='stuck on the screen, chases over the top')
    return reg(p)


# ------------------------------------------------------------------------------------------- chapter 8: flare
def flare(pid='e2al50-flare', slip=False):
    """entry to the right elbow; the left elbow sets a flare screen on X1 as the ball arrives; O1 drifts to the open left
    wing, skip pass leads him into the shot. slip=True: X4 jumps out to take the flare away -> O4 slips, O5 hits him."""
    p = HPlay(pid, 'E2AL-050 Horns flare' + (': taken away, the screener slips' if slip else ': skip pass, open three'), d0={'X1': (-0.55, 8.6)})
    p.dribble_to(0.9, hand='engine')
    F = (-0.8, 8.5)
    p.lmove('O4', 0.75, [(-1.9, 7.1), F], 'jog', tag='to the flare screen')
    p.lmove('X4', 0.95, [(-1.4, 6.6), (-0.65, 7.45)], 'shuffle', tag='with his man')
    c = elbow_entry(p, 1.4, to='O5', step=(2.75, 6.45), x_to=(2.3, 5.85))
    ts = r3(max(p.m['O4'].t + 0.05, c - 0.15))
    p.hold_until('O4', ts + 1.2)
    p.lmove('X1', c - 0.35, [(0.25, 8.55)], 'adjust', tag='jumps to the ball')
    hit = r3(ts + 0.5)
    p.timed('O1', [(hit - 0.45, TOP), (hit - 0.05, (-0.9, 9.5)), (hit + 0.45, (-2.3, 9.2)), (hit + 1.05, (-4.0, 8.25)), (hit + 1.5, (-4.85, 7.65))])
    p.mark('flare', hit - 0.45)
    p.screen('O4', 'X1', ts, ts + 1.2, contact=hit, kind='flare', label='flare')
    p.action('flare', ts)
    p.lmove('X3', c, [(-5.0, 2.5)], 'adjust', tag='stays low')
    p.lmove('X2', c, [(5.0, 2.45)], 'adjust')
    if not slip:
        p.timed('X1', [(hit - 0.3, (0.05, 8.6)), (hit, (0.0, 8.62)), (hit + 0.35, (0.05, 8.7)), (hit + 0.9, (-0.6, 9.55)), (hit + 1.6, (-2.3, 9.3)), (hit + 2.2, (-3.1, 8.65))])
        p.lmove('X4', ts + 0.3, [(-1.0, 7.35)], 'adjust', tag='stays with the screener')
        tc = hit + 1.55
        c2 = p.lead_pass('O5', 'O1', tc, style='overhead', mark='p_skip')
        face_rim(p, 'O1', c2, 0.6)
        p.shot('O1', r3(c2 + 0.5), three=True)
        p.claim(type='open', player='O1', at='shot', min=1.3, says='flare: open on the wing')
    else:
        p.timed('X1', [(hit - 0.3, (0.05, 8.6)), (hit, (0.0, 8.62)), (hit + 0.35, (0.05, 8.7)), (hit + 0.9, (-0.2, 9.0))])
        p.lmove('X4', ts + 0.25, [(-1.9, 7.6), (-3.7, 7.3)], 'run', tag='jumps out: takes the flare away')
        p.guard('X4', 'O1', ts + 0.25)
        p.guard('X1', 'O4', hit + 0.9)
        p.mark('jump', ts + 0.25)
        fin = (-0.3, 1.45)
        t0 = ts + 1.25
        p.cut('O4', t0, [(-0.9, 7.0), (-0.5, 4.4)], tag='slips to the rim')
        p.mark('slip', t0)
        p.lmove('X5', t0 + 0.4, [(1.3, 4.1)], 'run', tag='late help')
        tc = p.catch_on_run('O4', t0, fin, 2.6)
        c2 = p.lead_pass('O5', 'O4', tc, style='bounce', mark='p_slip')
        p.layup('O4', c2, finish=fin)
        trail(p, 'X1', 'O4', hit + 1.5, c2 + 2.2)   # beaten by the screen: chases the slip from behind
        p.claim(type='open', player='O4', at='p_slip_c', min=0.9, says='flare taken away: the screener slips')
    return reg(p)


# ------------------------------------------------------------------------------------------- chapter 9: reading coverages
def switch_seal():
    """switch: X5 takes the ball, X1 (the small defender) is left on the screener -> O5 rolls, seals him on the high
    side at the right block, O1 throws it in over the top"""
    p = HPlay('e2al50-switch', 'E2AL-050 against the switch: seal the smaller defender')
    G = ball_screen(p, 'switch', drive=[(0.9, 9.85), (1.9, 10.1), (3.3, 9.8), (4.2, 8.95)])
    p.lmove('X5', p.m['X5'].t + 0.05, [(3.4, 8.6)], 'shuffle', tag='stays in front')
    other_big_top(p, G + 0.3)
    p.lmove('O5', G + 0.45, [(1.35, 7.4), (2.15, 5.2), (2.45, 3.75)], 'run', tag='rolls, seals the small defender')
    p.lmove('X1', G + 0.6, [(0.55, 7.55), (1.2, 5.4), (1.55, 4.45)], 'run', tag='small defender on the big')
    p.mark('seal', G + 1.7)
    corners_hold(p, G + 0.6, x2=(5.2, 2.6))
    t = r3(G + 2.25)
    c = p.pass_('O1', 'O5', t, style='overhead', arc=2.6, fl=0.85, mark='p_post')
    p.lmove('X1', c + 0.1, [(1.3, 3.6)], 'run', tag='too small, too late')
    p.layup('O5', c, finish=(0.55, 1.45))
    p.claim(type='open', player='O5', at='p_post_c', min=0.8, says='switch: the big seals the small defender')
    return reg(p)


def hedge_early():
    """hedge: X5 jumps out hard and stays -> O5 rolls early, O1 hits him behind the hedge before X5 can recover"""
    p = HPlay('e2al50-hedge', 'E2AL-050 against the hedge: hit the roller early')
    G = ball_screen(p, 'hedge')
    other_big_top(p, G + 0.3)
    p.lmove('O5', G + 0.5, [(0.6, 7.7), (0.3, 5.8), (0.15, 3.6)], 'run', tag='rolls early, behind the hedge')
    p.roll('O5', G + 0.5, G + 1.8)
    p.mark('roll', G + 0.5)
    corners_hold(p, G + 0.6)
    t = r3(max(G + 1.2, p.tb + 0.1))
    c = p.pass_('O1', 'O5', t, style='overhead', arc=3.0, mark='p_roll')   # V2 (C-050-1): capped flight; arc 3.0 so the roller catches under control
    p.lmove('X5', G + 1.6, [(1.45, 8.3), (0.9, 6.2)], 'run', tag='recovers, too late')
    p.lmove('X3', c - 0.4, [(-2.4, 2.7)], 'run', tag='late tag')
    p.layup('O5', c, finish=(0.1, 1.45))
    p.claim(type='open', player='O5', at='p_roll_c', min=1.0, says='hedge: the roller is open behind it')
    return reg(p)


def blitz_short():
    """blitz: two on the ball -> O5 short rolls to the free-throw line, catches, it is four on three; X4 steps up, O4
    (dived to the left dunker spot) gets the dump-off"""
    p = HPlay('e2al50-blitz', 'E2AL-050 against the blitz: short roll, four on three')
    G = ball_screen(p, 'blitz')
    p.overTrap = True
    p.lmove('O4', G + 0.2, [(-2.75, 3.6), (-2.6, 1.85)], 'jog', tag='to the dunker spot')
    p.lmove('X4', G + 0.35, [(-1.75, 3.9), (-1.55, 2.65)], 'shuffle', tag='low man, with his man')
    p.lmove('O5', G + 0.45, [(0.95, 7.6), (0.7, 6.15)], 'jog', tag='short roll')
    p.mark('roll', G + 0.45)
    p.act('O5', {'type': 'catchReady', 'face': 'O1', 'from': r3(G + 1.2), 'to': r3(G + 1.6)})
    corners_hold(p, G + 0.6)
    c = p.pass_('O1', 'O5', r3(max(G + 1.25, p.tb + 0.1)), style='bounce', mark='p_short')
    p.ball[-1]['overTrap'] = ['X1', 'X5']
    p.mark('4v3', c + 0.1)
    face_rim(p, 'O5', c, 0.6)
    p.lmove('X5', c - 0.3, [(1.75, 8.1)], 'run', tag='recovers')
    p.lmove('X1', c - 0.15, [(0.5, 9.6)], 'run', tag='recovers')
    p.guard('X5', 'O5', c + 0.9)
    p.lmove('X4', c - 0.35, [(0.65, 4.9)], 'run', tag='steps up')
    p.guard('X4', 'O5', c - 0.35)
    p.mark('stepup', c - 0.35)
    t = r3(c + 0.6)
    c2 = p.pass_('O5', 'O4', t, style='bounce', mark='p_dump')
    p.lmove('X3', c2 - 0.35, [(-3.6, 2.3)], 'run', tag='too late')
    p.layup('O4', c2, finish=(-0.6, 1.4))
    p.claim(type='open', player='O4', at='p_dump_c', min=0.9, says='blitz: the short roll plays four on three')
    return reg(p)


# ------------------------------------------------------------------------------------------- chapter 10: consecutive actions
def c_bs_dho(pid='e2al50-bsdho', covered=False):
    """ball screen first (drop contains), the ball is reversed to the second big at the top, who dribbles at the left
    wing: handoff, the shooter turns the corner downhill, pull-up.
    covered=True (V3, owner 20 Dec, 4:18 'BALL SCREEN -> HANDOFF'): X5 drops low and stays with the roller the whole
    roll (no window to O5), X1 recovers in front of O1 -> the ball screen is contained, O1 reverses to O4, handoff O3"""
    p = HPlay(pid, 'E2AL-050 consecutive actions: ball screen, then a handoff' + (' (the roll is covered)' if covered else ''))
    if covered:
        G = ball_screen(p, 'drop', drive=[(0.95, 9.75), (1.95, 9.2), (2.45, 8.4)], x1_path=[(0.0, 9.3), (0.65, 9.85), (1.45, 9.85), (1.9, 9.5)],
                        drop_low=DROP_LOW)
    else:
        G = ball_screen(p, 'drop', drive=[(0.95, 9.75), (1.95, 9.2), (2.45, 8.4)], x1_path=[(0.0, 9.3), (0.65, 9.85), (1.45, 9.85), (1.9, 9.5)])
    other_big_top(p, G + 0.3, to=(-1.6, 8.95), x_to=(-1.15, 7.55))
    roll(p, G + 0.45)
    corners_hold(p, G + 0.6)
    p.mark('contained', G + 1.4)
    t = r3(G + 1.75)
    c = p.pass_('O1', 'O4', t, style='chest', mark='p_rev')
    p.lmove('X4', c - 0.25, [(-1.3, 7.95)], 'closeout')
    p.guard('X4', 'O4', c - 0.25)
    p.lmove('X4', c + 0.45, [(-2.55, 7.4)], 'shuffle', tag='with the ball')
    spot = (-3.0, 8.3)
    ta, th = c + 1.35, c + 1.7
    p.bring('O4', c + 0.3, ta, spot)
    tp = p.take_point(spot, (-3.45, 9.2), 0.88)
    p.route('O3', [(c - 1.3, (-6.55, 2.3)), (c - 0.4, (-6.2, 4.5)), (c - 0.1, (-6.2, 4.5)), (th - 0.6, (-4.95, 6.9)), (th - 0.15, (-4.25, 8.0)), (th + 0.11, tp),
                   (th + 0.5, (-2.2, 9.0)), (th + 0.85, (-1.35, 8.15)), (th + 1.3, (-0.9, 6.9)), (th + 1.6, (-0.75, 6.55))])
    c2 = p.handoff('O4', 'O3', th, screen_on='X3')
    p.ball_side_hip('X3', 'O3', c - 0.6, th + 1.2, screens=['O4'], side='over', stances=[(0.0, 'straight'), (c, 'ihip')])
    p.lmove('X3', th + 1.25, [(-1.9, 8.0)], 'jog', tag='stuck behind the handoff')
    p.mark('dho', th)
    p.lmove('X5', c, [(0.95, 4.35) if covered else (0.6, 3.9)], 'shuffle', tag='with the roller')   # V3 covered: out of the roller's clear-out path
    # V2 (three seconds): once the ball is reversed the roller clears the lane to the right short corner (V1 stayed at
    # (0.15, 3.4): 4.1 s in the restricted area, about 3.0 s of it on screen in 11-7b)
    p.lmove('O5', r3(c + 0.5), [(1.9, 3.0), (3.15, 2.6)], 'jog', tag='clears the lane')
    p.dribble_to(th + 1.6, 'O3')
    face_rim(p, 'O3', th + 1.6, 0.6)
    p.shot('O3', r3(th + 2.0), three=False)
    p.claim(type='open', player='O3', at='shot', min=1.0, says='ball screen, then a handoff: pull-up')
    return reg(p)


def c_rev(pid='e2al50-rev', lead=0.0, title='E2AL-050 consecutive actions: pick and roll, then the weak-side reversal'):
    """pick and roll; X3 tags the roller from the weak corner and O3 lifts -> O1 reverses to O4 at the top, O4 swings it
    to O3 on the wing: the tagger cannot close out on time"""
    p = HPlay(pid, title, lead=lead)
    G = ball_screen(p, 'show')
    other_big_top(p, G + 0.3)
    roll(p, G + 0.45)
    p.lmove('X5', G + 1.05, [(1.35, 6.9), (1.0, 4.9)], 'run', tag='recovers, late')
    p.guard('X1', 'O1', G + 1.05)
    p.lmove('X3', G + 0.75, [(-1.45, 2.85)], 'run', tag='tags the roller')
    p.guard('X3', 'O5', G + 1.25)
    p.mark('tag', G + 0.75)
    p.lmove('O3', G + 0.9, [(-6.4, 3.4), (-5.6, 5.6)], 'jog', tag='lifts to the wing')
    p.lmove('X2', G + 0.6, [(5.05, 2.5)], 'adjust')
    t = r3(G + 1.6)
    c = p.pass_('O1', 'O4', t, style='chest', mark='p_rev')
    p.lmove('X4', c - 0.3, [(-2.0, 8.3)], 'closeout', tag='closes out')
    p.guard('X4', 'O4', c - 0.3)
    p.mark('reversal', t)
    c2 = p.pass_('O4', 'O3', r3(c + 0.45), style='chest', fl=0.62, mark='p_swing', min_hold=0.4)
    p.lmove('X3', c2 - 0.6, [(-3.2, 3.6), (-4.15, 4.4)], 'closeout', tag='long closeout, late')
    p.guard('X3', 'O3', c2 - 0.6)
    face_rim(p, 'O3', c2, 0.6)
    p.shot('O3', r3(c2 + 0.5), three=True)
    p.claim(type='open', player='O3', at='shot', min=1.4, says='reverse the ball: the tagger is late')
    return reg(p)


def deny_prefix(p, dur=1.5):
    """the first option is denied: O4 steps out for the left-elbow entry, X4 denies the passing lane (top side)"""
    T = p.T
    p.lmove('O4', T + 0.15, [(-2.9, 6.55)], 'adjust', tag='steps out for the entry')
    p.lmove('X4', T + 0.25, [(-2.2, 7.0)], 'shuffle', tag='denies the entry')
    p.act('X4', {'type': 'deny', 'face': 'O1', 'from': r3(T + 0.6), 'to': r3(T + dur)})
    p.act('O1', {'type': 'look', 'face': 'O4', 'from': r3(T + 0.45), 'to': r3(T + 1.0)})
    p.mark('denied', T + 0.65)
    p.dribble_to(T + dur, hand='engine')
    p.T = T + dur


def c_deny2(pid='e2al50-deny2', lead=0.0, title='E2AL-050 consecutive actions: the entry is denied, second screen'):
    """X4 denies the elbow entry -> the right elbow comes up for the ball screen; X4, out of position from the denial,
    helps on the roll -> O4 pops to the left wing, skip pass, three"""
    p = HPlay(pid, title, lead=lead)
    deny_prefix(p)
    G = ball_screen(p, 'show')
    roll(p, G + 0.45)
    p.lmove('O4', G + 0.3, [(-3.75, 6.95), (-4.6, 7.3)], 'jog', tag='pops to the three-point line')
    p.mark('pop', G + 0.3)
    x5_late(p, G + 0.8, off=(0.45, 0.35))
    p.guard('X5', 'O5', G + 1.2)
    p.guard('X1', 'O1', G + 1.05)
    corners_hold(p, G + 0.6)
    p.lmove('X4', G + 0.5, [(-1.4, 5.0), (-0.75, 4.15)], 'run', tag='helps on the roll')
    p.guard('X4', 'O5', G + 0.5)
    p.mark('help', G + 0.5)
    t = r3(G + 1.45)
    c = p.pass_('O1', 'O4', t, style='overhead', arc=2.8, mark='p_pop')
    p.lmove('X4', c - 0.4, [(-3.6, 6.55)], 'closeout', tag='late closeout')
    p.guard('X4', 'O4', c - 0.4)
    face_rim(p, 'O4', c, 0.6)
    p.shot('O4', r3(c + 0.5), three=True)
    p.claim(type='open', player='O4', at='shot', min=1.4, says='denied: second screen, the pop is open')
    return reg(p)


# ------------------------------------------------------------------------------------------- chapter 11: common mistakes
def m_static():
    """static elbows: O1 attacks alone, nobody screens or moves -> both elbow defenders sag in, the help is free, he
    picks up the dribble in a crowd"""
    p = HPlay('e2al50-m-static', 'E2AL-050 mistake: static elbows, the help is free')
    p.dribble('O1', 0.6, 2.2, [(0.55, 8.7), (1.0, 7.55)], 'jog', mark='drive')
    p.lmove('X1', 0.7, [(0.45, 7.95), (0.85, 6.75)], 'shuffle', tag='in front')
    p.lmove('X5', 0.9, [(1.5, 5.6), (1.85, 6.6)], 'shuffle', tag='free to help')
    p.lmove('X4', 0.9, [(-1.15, 5.9)], 'shuffle', tag='free to help')
    p.guard('X5', 'O1', 1.4)
    p.mark('help', 1.4)
    p.mark('crowd', 2.3)
    p.dribble_to(2.3)
    p.hold_to(4.0)
    p.taught('static', 0.6, 4.0)
    return reg(p, end=4.3)


def m_bigs():
    """both bigs roll into the same space: O4 dives with O5, the two defenders are already there, the lane is closed"""
    p = HPlay('e2al50-m-bigs', 'E2AL-050 mistake: both bigs roll into the same space')
    G = ball_screen(p, 'drop', drive=[(0.95, 9.75), (1.95, 9.0), (2.45, 8.05)], x1_path=[(0.0, 9.3), (0.65, 9.85), (1.4, 9.8), (1.85, 9.45)])
    roll(p, G + 0.45, path=[(0.85, 7.6), (0.55, 5.4), (0.5, 3.4)])
    p.lmove('O4', G + 0.6, [(-1.75, 5.0), (-1.25, 3.8)], 'run', tag='dives too: same space')
    p.lmove('X4', G + 0.25, [(-0.95, 4.45), (-0.15, 4.55)], 'run', tag='both defenders already there')
    p.lmove('X5', G + 1.0, [(1.45, 5.3)], 'run', tag='back in the lane')
    p.guard('X5', 'O5', G + 1.0)
    corners_hold(p, G + 0.6)
    p.mark('crowd', G + 1.6)
    p.taught('same_space', G + 0.4, G + 3.0)
    p.dribble_to(G + 2.2)
    p.hold_to(G + 3.0)
    return reg(p, end=G + 3.2)


def m_predet():
    """predetermined read: X3 has tagged the roller and sits in the passing lane, O1 throws it anyway -> steal"""
    p = HPlay('e2al50-m-predet', 'E2AL-050 mistake: a predetermined read, the pass goes into the help')
    G = ball_screen(p, 'show')
    other_big_top(p, G + 0.3)
    roll(p, G + 0.45, path=[(0.85, 7.6), (0.25, 5.4), (0.05, 4.45)])
    x5_late(p, G + 0.9, off=(-0.45, 0.35))
    p.guard('X1', 'O1', G + 1.05)
    p.lmove('X3', G + 0.4, [(-2.0, 3.1), (0.4, 3.3)], 'run', tag='tags, in the passing lane')
    p.guard('X3', 'O5', G + 1.2)
    p.mark('tag', G + 0.6)
    p.lmove('X2', G + 0.6, [(5.05, 2.5)], 'adjust')
    c = steal(p, 'O1', 'X3', r3(G + 1.55), style='bounce')
    p.taught('predetermined', G + 1.2, c + 0.5)
    return reg(p, end=c + 1.3)


def m_angle():
    """bad screen angle: set square and too high, X1 goes straight over the top, no advantage"""
    p = HPlay('e2al50-m-angle', 'E2AL-050 mistake: a bad screen angle')
    G = ball_screen(p, 'drop', angle='bad', drive=[(0.75, 9.95), (1.75, 10.1), (2.6, 9.85)], x1_path=[(0.55, 9.2), (1.55, 9.45), (2.3, 9.2)])
    p.mark('noadv', G + 0.9)
    p.taught('angle', G - 0.3, G + 1.4)
    p.dribble_to(G + 1.4)
    p.hold_to(G + 2.1)
    return reg(p, end=G + 2.3)


def m_moving():
    """moving screen: the screener arrives late and is still sliding into X1 at contact -> offensive foul"""
    p = HPlay('e2al50-m-moving', 'E2AL-050 mistake: a moving screen, offensive foul')
    p.timed('O5', [(0.6, EL_R), (1.4, (1.6, 7.6)), (1.95, (1.05, 8.45)), (2.25, (0.65, 8.75)), (2.55, (0.45, 8.85)), (2.8, (0.4, 8.85))])
    p.screen('O5', 'X1', 2.1, 2.8, contact=2.25, kind='ball', legal=False, label='screen')
    p.action('ballscreen', 2.1, screener='O5', cov='level', legal=False, angle='good')
    p.dribble('O1', 0.0, 2.0, [(-0.12, 9.55)], 'walk')
    p.dribble('O1', 2.0, 2.9, [(0.9, 9.9), (1.5, 9.95)], 'jog', mark='drive')
    p.timed('X1', [(2.2, HORNS_DEF['X1']), (2.6, (-0.3, 8.85)), (3.0, (-0.25, 9.3))])
    p.lmove('X5', 1.7, [(1.95, 7.35)], 'shuffle', tag='at the level')
    p.mark('foul', 2.25)
    p.taught('moving', 1.9, 2.8)
    p.dribble_to(3.0)
    p.hold_to(3.8)
    return reg(p, end=4.0)


def m_stop():
    """stopping after one action: the drop contains, O1 picks up, nobody moves into a second action -> the
    possession dies (the defence is home)"""
    p = HPlay('e2al50-m-stop', 'E2AL-050 mistake: stopping after one action')
    G = ball_screen(p, 'drop', drive=[(0.95, 9.75), (1.95, 9.2), (2.45, 8.4)], x1_path=[(0.0, 9.3), (0.65, 9.85), (1.45, 9.85), (1.9, 9.5)])
    roll(p, G + 0.45)
    p.lmove('X5', G + 1.6, [(1.0, 4.6)], 'shuffle', tag='back with the roller')
    p.guard('X5', 'O5', G + 1.6)
    p.lmove('X1', G + 1.8, [(1.55, 8.7), (1.95, 7.5)], 'shuffle', tag='back in front')
    corners_hold(p, G + 0.6)
    p.dribble_to(G + 1.9)
    p.mark('dead', G + 2.4)
    p.hold_to(G + 3.6)
    p.taught('stop', G + 1.9, G + 3.6)
    return reg(p, end=G + 3.8)


def m_force():
    """forcing the entry into a closed window: X4 denies, O1 throws it anyway -> X4 steals it"""
    p = HPlay('e2al50-m-force', 'E2AL-050 mistake: forcing a pass into a closed window')
    T = p.T
    p.lmove('O4', T + 0.15, [(-2.9, 6.55)], 'adjust', tag='steps out for the entry')
    p.lmove('X4', T + 0.25, [(-2.2, 7.0)], 'shuffle', tag='denies the entry')
    p.act('X4', {'type': 'deny', 'face': 'O1', 'from': r3(T + 0.6), 'to': r3(T + 1.6)})
    p.mark('denied', T + 0.65)
    p.dribble_to(T + 1.0, hand='engine')
    c = steal(p, 'O1', 'X4', r3(T + 1.45), fl=0.45)
    p.taught('force', T + 1.0, c + 0.5)
    return reg(p, end=c + 1.3)


# ------------------------------------------------------------------------------------------- chapter 12: game possessions
def games():
    pnr('e2al50-g1', lead=LEAD, title='E2AL-050 game 1: Horns pick and roll, the low man is late')
    dho_extra('e2al50-g2', lead=LEAD, title='E2AL-050 game 2: elbow entry, handoff, kick, extra pass')
    spain('e2al50-g3', lead=LEAD, title='E2AL-050 game 3: Horns into Spain, the roller finishes')
    c_deny2('e2al50-g4', lead=LEAD, title='E2AL-050 game 4: the entry is denied, second screen, open three')


def build():
    align()
    bad_spacing()
    pnr()
    pnr('e2al50-pnr-l', flip=True, title='E2AL-050 Horns pick and roll with the left elbow')
    tag()
    drop()
    rollpop()
    rollpop('e2al50-rollpop2', helps=False)
    backdoor()
    dho_extra()
    split()
    hilo()
    spain()
    spain('e2al50-spainpop', pop=True)
    dho_keep()
    dho_bd()
    dho_slip()
    dho_pnr()
    flare()
    flare('e2al50-flareslip', slip=True)
    switch_seal()
    hedge_early()
    blitz_short()
    c_bs_dho()
    c_bs_dho('e2al50-bsdho2', covered=True)
    c_rev()
    c_deny2()
    m_static()
    m_bigs()
    m_predet()
    m_angle()
    m_moving()
    m_stop()
    m_force()
    games()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    return ALL


if __name__ == '__main__':
    b = build()
    print(len(b), 'plays:', ', '.join(f"{k.replace('e2al50-', '')} {v['duration']:.1f}s" for k, v in b.items()))
