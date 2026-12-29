#!/usr/bin/env python3
"""E2A LEARN 017 - THE READ AND REACT OFFENSE: every play of the lesson (game speed; the edit remaps time).

Built on the reusable spacing kit learn/lib/spacing.py (five-out alignment + rule-based man-to-man defense) on
mankit / playkit; every play goes through playkit.ball_rules() on write (secure catches, dribble hands and crossovers,
no carry, clear lanes). Coach frame: sx meters to the RIGHT of the basket line seen from half court, y from the baseline.

Five-out start: O1 top (ball), O2 right wing, O3 left wing, O4 right corner, O5 left corner. Xn guards On.
Reads taught (each one is an answer to what the defense does, never a fixed move):
  bd      the wing is denied        -> one step up, backdoor cut, bounce pass, layup
  gng     the passer's defender relaxes after the pass -> cut in front (give and go), return pass, layup
  fill    the passer's defender jumps to the ball      -> cut through, fill the empty spots, reverse the ball
  drv-*   dribble penetration: ball-side wing slides down, weak-side wing to the top, corners deep;
          none (nobody helps -> finish), kick (wing's defender helps -> kick-out shot),
          extra (kick-out, the corner defender closes out -> extra pass to the corner)
  game    one possession: pass, cut through + fill, reversal, drive, kick, extra pass
  m-*     the five common mistakes (moving without purpose, occupied space, poor timing, forced shot, ignoring denial)

  python3 learn/episodes/E2AL-017/plays.py        -> template/tactical/plays/e2al17-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, RIM  # noqa: E402
from spacing import SPlay, FIVE_OUT, man_spot, front, unit  # noqa: E402
from screenkit import OSPlay  # noqa: E402
from helpkit import smooth_tracks  # noqa: E402
from playkit import ball_rules  # noqa: E402

ALL = {}
ROLES = {'O1': 'Point guard', 'O2': 'Right wing', 'O3': 'Left wing', 'O4': 'Right corner', 'O5': 'Left corner'}
TOP, RW, LW, RC, LC = (0.0, 9.05), (4.95, 6.9), (-4.95, 6.9), (6.7, 1.3), (-6.7, 1.3)
CORNER_SAG = 0.36     # a corner defender stays closer than the pure help line (the corner is a shooter)


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    return p


def M(pt, s):
    """mirror a coach point for side s (+1 = right, -1 = left)"""
    return (r3(pt[0] * s), r3(pt[1]))


def new(pid, title, off=None, ball='O1', dset=None, roles=None):
    """five-out (or a moved copy) with the rule defense; corner defenders a step closer; dset overrides defenders"""
    al = {'name': 'five-out', 'ball': ball, 'off': dict(FIVE_OUT['off'], **(off or {}))}
    p = SPlay(pid, title, al, roles=dict(ROLES, **(roles or {})))
    o = al['off']
    d = {f'X{i}': man_spot(o[f'O{i}'], o[ball], on_ball=(f'O{i}' == ball)) for i in range(1, 6)}
    for c in ('O4', 'O5'):
        if c != ball:
            d['X' + c[1]] = man_spot(o[c], o[ball], sag=CORNER_SAG)
    if ball == 'O1' and o['O1'] == TOP:
        d['X1'] = (-0.3, 8.1)   # on the ball, shading his left: the entry pass to the right wing passes by his hands
    d.update(dset or {})
    p.start(o, d, ball=ball)
    p.secure_catch = 0.3
    p.shot_ready = True
    return p


def deny_spot(man, ball, k=1.0, low=0.35):
    """denial: in the passing lane, k m from the attacker toward the ball, a little below the line (toward the rim)"""
    u = unit(man, ball)
    r = unit(man, RIM)
    return (r3(man[0] + u[0] * k + r[0] * low), r3(man[1] + u[1] * k + r[1] * low))


# =================================================================================================== BACKDOOR (ch 2, 6)
def backdoor(pid, title, variant='good'):
    """the wing is denied. good: one step up, plant, backdoor cut, bounce pass from the top-right, layup.
    early (MISTAKE poor timing): the ball is still being reversed to O1 when O2 cuts; X2 sinks with him, no pass.
    ignore (MISTAKE ignoring the denial): O2 stays, asks for the ball, O1 forces it, X2 steals it."""
    if variant == 'early':
        p = new(pid, title, ball='O3', off={'O1': (0.35, 8.95)})
    else:
        p = new(pid, title, dset={'X2': deny_spot(RW, TOP), 'X1': (-0.2, 8.1)})
    if variant == 'early':
        # the reversal O3 -> O1; O2 leaves before O1 has the ball, X2 simply runs with him
        p.lmove('O2', 0.25, [(4.0, 5.2), (2.0, 3.9), (0.8, 2.6)], 'cut', tag='backdoor too early')
        p.mark('cut', 0.25)
        p.lmove('X2', 0.4, [(0.3, 3.4)], 'run', tag='sinks with him')
        c = p.pass_('O3', 'O1', 0.85, mark='p_rev')
        p.settle(0.85, (0.35, 8.95), only=['X1', 'X3', 'X4', 'X5'])
        p.lmove('O2', p.m['O2'].t + 0.3, [(3.0, 1.2)], 'jog', tag='nowhere to go: clears to the short corner (SYS-1)')
        p.hold_to(c + 2.0)
        p.mark('late', c + 0.3)
        p.lmove('X2', p.m['X2'].t + 0.2, [(1.7, 3.1)], 'adjust', tag='between ball and cutter')
        return reg(p, end=c + 2.4)
    # O1 keeps a live dribble a step to his right (the passing angle), the wing takes his defender one step up
    p.dribble_to(0.35)
    p.drive('O1', 0.35, [(0.75, 8.95)], 1.25, 'jog', mark='angle')
    p.lmove('X1', 0.5, [(0.1, 8.05)], 'shuffle', tag='on the ball')
    p.lmove('O2', 0.3, [(4.6, 7.75)], 'jog', tag='one step up')
    p.mark('up', 0.3)
    p.lmove('X2', 0.42, [deny_spot((4.6, 7.75), (0.75, 8.95), 0.95, 0.3)], 'shuffle', tag='denies the lane')
    if variant == 'ignore':
        # O2 stays in the denied spot and asks for the ball; O1 forces the pass into the lane -> stolen
        p.hold_until('O2', 2.6)
        p.dribble_to(1.9)
        c = p.pass_('O1', 'X2', 1.9, style='chest', fl=0.4, mark='p_forced')
        p.ball[-1]['intercept'] = True
        p.mark('steal', c)
        p.act('X2', {'type': 'catch', 'from': r3(c - 0.25), 'to': r3(c + 0.4)})
        p.lmove('X2', c + 0.1, [(2.7, 10.3)], 'run', tag='steal, goes')
        p.lmove('O2', c + 0.15, [(4.1, 8.7)], 'jog', tag='too late')
        return reg(p, end=c + 1.6)
    tc = 1.2
    p.lmove('O2', tc, [(4.25, 6.1), (2.95, 3.95), (1.65, 2.75)], 'cut', tag='backdoor')
    p.mark('cut', tc)
    p.lmove('X2', tc + 0.22, [(3.35, 6.0), (2.05, 4.1)], 'run', tag='turned, chases')
    # the corner stays deep; his defender has one look and stays home
    p.lmove('O4', tc + 0.2, [(6.85, 1.05)], 'adjust', tag='stays deep')
    p.lmove('X4', tc + 0.45, [(4.0, 2.65)], 'adjust', tag='a look, stays home')
    p.lmove('X5', tc + 0.5, [(-1.6, 2.9)], 'shuffle', tag='helps too late')
    p.lmove('X3', tc + 0.5, [(-2.6, 5.9)], 'adjust', tag='sinks')
    c = p.pass_('O1', 'O2', r3(tc + 0.7), style='bounce', lead=True, mark='p_bd')
    p.claim(type='open', player='O2', at='p_bd_c', min=1.0, says='backdoor: the denial leaves the basket open')
    p.layup('O2', c, finish=(0.6, 1.45))
    p.lmove('X2', c + 0.05, [(1.55, 2.65)], 'run', tag='too late')
    return reg(p)


# =================================================================================================== PASS AND CUT (ch 2, 4)
def give_go(pid, title):
    """O1 passes to O2; X1 relaxes and turns his head to the ball -> O1 cuts in front of him, return pass, layup"""
    p = new(pid, title)
    c = p.pass_('O1', 'O2', 0.7, mark='p1')
    p.settle(0.7, (4.95, 6.9), only=['X2', 'X3', 'X4', 'X5'], onball='O2')
    # X1 relaxes: a small step down, facing the ball (the head turn)
    p.lmove('X1', 0.85, [(0.35, 7.75)], 'adjust', tag='relaxes, watches the ball')
    p.act('X1', {'type': 'face', 'face': 'O2', 'from': r3(0.85), 'to': r3(c + 1.6)})
    p.mark('head', 0.85)
    tc = r3(c + 0.05)           # the cut starts as the pass is caught: pass, then go
    p.lmove('O1', tc, [(0.95, 8.6), (2.3, 6.8), (2.2, 4.6), (1.85, 3.7)], 'cut', tag='cut in front (give and go)')
    p.mark('cut', tc)
    p.lmove('X1', tc + 0.45, [(0.85, 6.95), (1.3, 5.5), (1.1, 4.75)], 'run', tag='beaten, behind the cutter')
    p.lmove('O3', tc + 0.4, [(-3.2, 8.25)], 'jog', tag='lifts toward the empty top')
    p.lmove('X3', tc + 0.55, [(-2.3, 6.6)], 'adjust')
    p.lmove('X5', tc + 0.55, [(-1.75, 2.95)], 'shuffle', tag='helps late')
    c2 = p.pass_('O2', 'O1', r3(p.m['O1'].t - 0.75), style='bounce', lead=True, mark='p_ret', min_hold=0.8)
    p.claim(type='open', player='O1', at='p_ret_c', min=1.0, says='give and go: the cutter is ahead of his defender')
    p.layup('O1', c2, finish=(0.6, 1.45))
    p.lmove('X1', c2 + 0.1, [(1.75, 3.25)], 'run', tag='too late')
    return reg(p)


# =================================================================================================== FILL (ch 2, 5)
def fill(p, t_pass, occupied=False):
    """O1 -> O2, X1 jumps to the ball -> O1 cuts through and exits to the weak-side corner; O5 lifts to the wing,
    O3 fills the top; O2 reverses the ball to O3. occupied (MISTAKE): O1 exits to the RIGHT corner beside O4."""
    c = p.pass_('O1', 'O2', t_pass, mark='p1')
    p.settle(t_pass, (4.95, 6.9), only=['X2', 'X3', 'X4', 'X5'], onball='O2', sag={'X4': 0.3, 'X5': 0.36})
    # X1 jumps to the ball (toward the ball side, in the line O2 -> O1's cut)
    p.lmove('X1', t_pass + 0.12, [(1.55, 7.75)], 'shuffle', tag='jumps to the ball')
    p.mark('jump', t_pass + 0.12)
    tc = r3(c + 0.05)
    p.mark('cut', tc)
    if occupied:
        p.lmove('O1', tc, [(0.5, 7.6), (1.9, 4.4), (3.1, 2.0), (5.6, 1.2)], 'cut', tag='cuts into the occupied corner')
        p.lmove('X1', tc + 0.3, [(1.55, 6.4), (2.1, 4.4), (2.95, 3.1)], 'run', tag='follows, then helps')
        p.lmove('X4', tc + 1.3, [(5.15, 2.6)], 'adjust', tag='guards both')
        p.lmove('X3', tc + 0.6, [(-1.9, 6.4)], 'adjust', tag='sags: nobody fills the top')
        p.hold_to(c + 2.9)
        p.mark('stuck', p.m['O1'].t)
        return c
    p.lmove('O1', tc, [(-0.25, 7.6), (0.35, 4.6), (-0.8, 2.3), (-3.6, 1.0), (-6.6, 1.2)], 'cut', tag='cut through, clears to the weak corner')
    p.lmove('X1', tc + 0.3, [(1.0, 6.0), (0.7, 3.9), (-1.1, 2.4), (-3.4, 2.0), (-4.7, 2.25)], 'run', tag='follows the cutter')
    # the wing fills the top as soon as the cutter leaves it; the corner lifts when the cutter arrives
    p.lmove('O3', tc + 0.55, [(-3.4, 8.35), (-0.55, 9.05)], 'jog', tag='fills the top')
    p.mark('fill', tc + 0.55)
    p.lmove('X3', tc + 0.75, [(-0.5, 7.9)], 'run', tag='follows')
    p.lmove('O5', tc + 0.9, [(-6.55, 3.4), (-4.95, 6.9)], 'jog', tag='lifts to the wing')
    p.mark('lift', tc + 0.9)
    p.lmove('X5', tc + 1.1, [(-3.7, 5.75)], 'shuffle', tag='follows')
    return c


def fill_play(pid, title, occupied=False):
    p = new(pid, title)
    c = fill(p, 0.7, occupied)
    if occupied:
        return reg(p, end=c + 3.3)
    t = r3(max(p.m['O3'].t, c + 1.9) + 0.1)
    c2 = p.pass_('O2', 'O3', t, mark='p_rev')
    p.settle(t, (-0.55, 9.05), skip=['X3'], sag={'X1': CORNER_SAG, 'X4': CORNER_SAG})
    p.lmove('X3', c2 - 0.05, [(-0.8, 8.0)], 'adjust', tag='on the ball')
    p.hold_to(c2 + 1.6)
    return reg(p, end=c2 + 2.0)


# =================================================================================================== DRIVES (ch 7, 8, 9)
def drive_reads(p, t_go, s, D, W, S, C, L, variant):
    """dribble penetration from the top into the gap on side s. D driver, W ball-side wing, S weak-side wing (safety),
    C ball-side corner, L weak-side corner. variant: none, kick, extra, purpose (MISTAKE), force (MISTAKE).
    Returns the end of the drive."""
    X = lambda o: 'X' + o[1]
    d0 = p.pos(D, t_go)
    # V5 (owner 29 Dec 2026): when a defender helps he gets IN FRONT of the driver (between him and the rim, ~1 m), so the
    # drive is stopped short of the rim; without help (none / purpose) the drive goes all the way.
    helped = variant not in ('none', 'purpose')
    if helped:
        path = [(r3(d0[0] + 0.7 * s), 8.1), M((1.4, 5.9), s), M((1.3, 5.05), s)]
        end = p.drive(D, t_go, path, t_go + 1.45, 'run')
    else:
        path = [(r3(d0[0] + 0.7 * s), 8.1), M((1.4, 5.9), s), M((1.0, 4.15), s)]
        end = p.drive(D, t_go, path, t_go + 1.6, 'run')
    stop = p.pos(D, end)

    def ahead(d, deg=0.0):
        """point d m from the stopped driver toward the rim, turned deg degrees toward the ball side"""
        u = unit(stop, RIM)
        a = math.radians(deg) * s
        v = (u[0] * math.cos(a) - u[1] * math.sin(a), u[0] * math.sin(a) + u[1] * math.cos(a))
        return (r3(stop[0] + v[0] * d), r3(stop[1] + v[1] * d))
    p.mark('drive', t_go)
    chase = [(r3(d0[0]), 7.55), M((0.55, 6.2), s), M((0.6, 5.75), s) if helped else M((0.35, 5.0), s)]
    p.lmove(X(D), t_go + 0.14, chase, 'run', tag='beaten, chases')
    # reactions: the ball-side wing slides down (blind spot), the weak-side wing to the top (safety), corners deep
    p.lmove(W, t_go + 0.35, [M((6.3, 4.5), s)], 'jog', tag='slides down into the blind spot')
    p.mark('slide', t_go + 0.35)
    if variant != 'purpose':
        p.lmove(S, t_go + 0.45, [M((-2.15, 8.75), s)], 'jog', tag='to the top behind the drive (safety)')
        p.lmove(X(S), t_go + 0.6, [M((-1.55, 7.0), s)], 'shuffle', tag='sinks')
    p.mark('safety', t_go + 0.45)
    p.lmove(C, t_go + 0.4, [M((6.85, 1.1), s)], 'adjust', tag='stays deep')
    p.lmove(L, t_go + 0.4, [M((-6.85, 1.1), s)], 'adjust', tag='stays deep')
    if variant == 'none':
        p.lmove(X(W), t_go + 0.5, [M((5.45, 4.65), s)], 'shuffle', tag='stays home')
        p.lmove(X(L), t_go + 0.6, [M((-4.8, 2.1), s)], 'adjust', tag='stays home')
        p.lmove(X(C), t_go + 0.6, [M((5.1, 2.0), s)], 'adjust', tag='stays home')
        mk = p.layup(D, end, finish=M((0.55, 1.45), s))
        p.lmove(X(D), end + 0.25, [M((-0.25, 3.6), s)], 'run', tag='too late')
        p.claim(type='open', player=D, at='layup', min=0.9, says='nobody helps: finish')
        return end
    if variant == 'purpose':
        # MISTAKE: the weak-side wing drifts into the lane and brings his defender: one more body in the gap
        p.lmove(S, t_go + 0.3, [M((-2.6, 6.5), s), M((-1.65, 5.55), s)], 'jog', tag='drifts into the lane')
        p.lmove(X(S), t_go + 0.42, [M((-1.6, 6.1), s), M((-0.6, 5.15), s)], 'run', tag='comes with him: closes the gap')
        p.lmove(X(W), t_go + 0.5, [M((5.6, 4.65), s)], 'shuffle', tag='stays home (no need to help)')
        p.lmove(X(L), t_go + 0.6, [M((-2.6, 2.6), s)], 'adjust')
        p.hold_to(end + 1.3)
        p.mark('stuck', end)
        return end
    if variant in ('corner', 'corner-extra'):
        # V5 (owner 29 Dec 2026): the help comes from the ball-side CORNER: he steps up in front of the driver ->
        # kick to the corner, catch and shoot; or the wing's defender drops to the corner -> extra pass to the wing
        p.help(X(C), t_go + 0.1, ahead(1.0, -10), 'run', tag='steps up in front of the driver')
        p.lmove(X(L), t_go + 0.7, [M((-2.4, 2.55), s)], 'adjust', tag='low man at the rim')
        p.lmove(X(W), t_go + 0.5, [M((5.45, 4.85), s)], 'shuffle', tag='stays home on the wing')
        c = p.pass_(D, C, r3(end + 0.05), style='chest', mark='p_kick')
        rel = p.marks['p_kick']
        q = p.pos(C, c)
        p.lmove(D, r3(rel + 0.25), [M((-0.4, 4.0), s), M((-3.0, 4.4), s)], 'run', tag='clears the lane after the kick')
        if variant == 'corner':
            p.lmove(X(C), rel + 0.3, [front(q, 2.4)], 'run', tag='recovers, too late')
            p.shot(C, r3(c + 0.45), three=True)
            p.claim(type='open', player=C, at='shot', min=2.0, says='help from the corner: the corner is open')
            return end
        p.lmove(X(W), c - 0.35, [front(q, 1.0)], 'closeout', tag='drops to cover the corner')
        p.guard(X(W), C, c - 0.35)
        p.lmove(X(C), rel + 0.3, [M((4.4, 4.0), s)], 'run', tag='recovers to the wing')
        p.guard(X(C), W, c + 0.1)
        c2 = p.pass_(C, W, r3(c + 0.6), style='chest', mark='p_extra', min_hold=0.55)
        p.lmove(X(C), c2 - 0.3, [front(p.pos(W, c2), 2.0)], 'closeout', tag='late closeout')
        p.shot(W, r3(c2 + 0.45), three=True)
        p.claim(type='open', player=W, at='shot', min=1.5, says='extra pass: the wing is open')
        return end
    # kick / extra / force: the wing's defender helps in the gap, IN FRONT of the driver (V5)
    # he comes down under the driver's path (no body contact on the way) and stops ~1 m in front of him
    p.ev('help', t_go + 0.4, who=X(W))
    p.lmove(X(W), t_go + 0.2, [ahead(1.0, 25)], 'run', tag='steps up in front of the driver: stops the drive')
    if variant != 'force':
        p.lmove(X(L), t_go + 0.7, [M((-2.4, 2.55), s)], 'adjust', tag='low man at the rim')
    p.lmove(X(C), t_go + 0.7, [M((4.95, 2.15), s)], 'adjust', tag='stays home')
    if variant == 'force':
        # MISTAKE: two defenders on the drive and he shoots anyway -> contested, missed, defensive rebound.
        # V5 (owner 29 Dec 2026): the corner helper arrives close to the shooter (~0.9 m), not 2 m away
        p.lmove(X(L), t_go + 0.55, [ahead(0.9, -45)], 'run', tag='second helper, on the shooter')
        r = p.miss(D, r3(end + 0.6), hit=0.14, three=False, mark='force')
        for e in reversed(p.ball):          # contested on purpose (the mistake): the engine test does not ask for an open shooter
            if e.get('type') == 'shot':
                e['contested'] = True
                break
        p.mark('contest', end + 0.3)
        p.act(X(W), {'type': 'contest', 'from': r3(end + 0.35), 'to': r3(end + 1.1)})
        p.act(X(L), {'type': 'contest', 'from': r3(end + 0.4), 'to': r3(end + 1.1)})
        p.lmove(L, end + 0.75, [M((-3.2, 1.35), s)], 'run', tag='crashes')
        p.rebound(X(L), r3(r + 0.55))
        return end
    c = p.pass_(D, W, r3(end + 0.05), style='chest', mark='p_kick')
    q = p.pos(W, c)
    if variant == 'kick':
        p.closeout(X(W), c - 0.55, front(q, 1.55))
        p.shot(W, r3(c + 0.45), three=True)
        p.claim(type='open', player=W, at='shot', min=1.4, says='kick-out: the helper is late')
        return end
    # extra: the corner defender closes out to the wing, the helper is caught inside -> extra pass to the corner
    # V2 (C-017-1): the driver clears the lane right after the kick (no 3-second violation while the ball swings)
    p.lmove(D, r3(c + 0.1), [M((-0.4, 4.0), s), M((-3.0, 4.4), s)], 'run', tag='clears the lane after the kick')
    p.lmove(X(C), c - 0.6, [front(q, 1.0)], 'closeout', tag='rotates up to the wing')
    p.guard(X(C), W, c - 0.6)
    p.lmove(X(W), c + 0.05, [M((3.6, 3.6), s)], 'run', tag='caught inside, rotates to the corner')
    p.guard(X(W), C, c + 0.05)
    c2 = p.pass_(W, C, r3(c + 0.6), style='chest', mark='p_extra', min_hold=0.55)
    p.lmove(X(W), c2 - 0.45, [front(p.pos(C, c2), 2.1)], 'closeout', tag='late closeout')
    p.shot(C, r3(c2 + 0.45), three=True)
    p.claim(type='open', player=C, at='shot', min=1.5, says='extra pass: the corner is open')
    return end


def drive_play(pid, title, variant):
    p = new(pid, title, roles={'O2': 'Ball-side wing', 'O3': 'Weak-side wing', 'O4': 'Ball-side corner', 'O5': 'Weak-side corner'})
    p.dribble_to(0.6)
    drive_reads(p, 0.6, +1, 'O1', 'O2', 'O3', 'O4', 'O5', variant)
    end = None
    if variant == 'purpose':
        end = p.m['O1'].t + 1.6
    return reg(p, **({'end': end} if end else {}))

# =================================================================================================== EXCHANGE (ch 7 option, V3)
EX_S = (5.3, 3.85)        # where the corner sets the indirect screen (stationary, facing up the floor at X2)


def exchange(pid, title):
    """V3 (owner 20 Dec 2026): an OPTION for the ball-side wing on dribble penetration. Instead of the simple slide, the
    wing (O2) and the corner (O4) exchange with an indirect screen:
      O2 starts to slide down; O4 comes up and sets a legal (stationary) screen on X2, who trails O2 on the high/inside
      side; O2 runs off the outside shoulder of the screen to the corner; O4 opens (pops) to the wing after the screen.
      Final spots: O2 right corner, O4 right wing (corner and wing both filled, five-out kept).
    O1 drives the right gap as the exchange finishes; X5 (low man) helps at the rim, X2 is still behind the screen, so
    the kick-out to the corner is caught with separation (catch and shoot). X4 stays with the screener as he opens.
    Defenders are physical bodies (screenkit.route): they go AROUND the screener and their own man, never through."""
    al = {'name': 'five-out', 'ball': 'O1', 'off': dict(FIVE_OUT['off'])}
    roles = dict(ROLES, O2='Ball-side wing (cutter)', O4='Ball-side corner (screener)', O3='Weak-side wing', O5='Weak-side corner')
    p = OSPlay(pid, title, al, roles=roles)
    o = al['off']
    d = {f'X{i}': man_spot(o[f'O{i}'], o['O1'], on_ball=(i == 1)) for i in range(1, 6)}
    for c in ('O4', 'O5'):
        d['X' + c[1]] = man_spot(o[c], o['O1'], sag=CORNER_SAG)
    d['X1'] = (-0.3, 8.1)
    p.start(o, d, ball='O1')
    p.secure_catch = 0.3
    p.shot_ready = True
    # 1. the wing starts to slide down (same first steps as the simple slide), plants above the screen
    t_dn = 0.2
    p.lmove('O2', t_dn, [(5.75, 5.75)], 'jog', tag='starts to slide down')
    p.mark('slide', t_dn)
    # 2. the corner comes up and sets the indirect screen on X2 (legal: stationary from t_set to t_off)
    t_off = 3.5
    ts = p.set_screen('O4', EX_S, 0.0, 'X2', t_off, kind='exchange', cutter='O2', face='X2', run='run', label='exscreen')
    p.mark('up', 0.0)
    # 3. the wing uses the screen: past the OUTSIDE shoulder (>= 0.95 m from the screener), down to the corner
    t_cut = r3(max(p.m['O2'].t + 0.05, ts - 0.3))
    p.mark('cut', t_cut)
    arr = p.cut('O2', t_cut, [(6.45, 4.6), (6.6, 3.45), (6.95, 2.2), (6.95, 1.35)], 'cut', name='exchange cut', tag='off the screen to the corner')
    p.mark('corner', arr)
    # X2 trails on the high / inside hip: the screen stops him for a step (slowed, goes around it, never through it)
    p.route('X2', 0.0, arr + 0.1, [(0.0, ('man', 'O2', 'straight', 0.2)), (t_cut + 0.05, ('hip', 'O2', 0.2, 0.55))],
            avoid=['O4', 'O2', 'X4'], slow=[('O4', 1.4, 1.2, ts, t_off)], name='trails, caught on the screen', k=48.0, amax=9.0, vmax=6.2,
            brake='O2', stop_at=1.4)
    # 4. the drive (right gap) starts while the cutter is still coming off the screen
    t_go = r3(max(0.6, arr - 2.5))
    p.dribble_to(t_go)
    end = p.drive('O1', t_go, [(0.7, 8.1), (1.4, 5.9), (1.0, 4.15)], t_go + 1.6, 'run')
    p.mark('drive', t_go)
    # X4 goes up with the screener, on his rim side (close to the screen), then stunts at the driver
    p.route('X4', 0.0, t_go + 1.0, [(0.0, ('man', 'O4', 'sag', 0.25)), (ts - 0.3, ('pt', (4.45, 3.3)))], avoid=['O4', 'O2', 'X2'],
            name='with the screener (rim side)')
    # 5. after the screen the screener opens to the wing
    t_pop = r3(t_off + 0.05)
    pop = p.lmove('O4', t_pop, [(5.25, 5.4), (4.95, 6.75)], 'jog', tag='opens to the wing')
    p.mark('pop', t_pop)
    p.mark('wing', pop)
    p.lmove('X1', t_go + 0.14, [(0.0, 7.55), (0.55, 6.2), (0.35, 5.0)], 'run', tag='beaten, chases')
    p.lmove('O3', t_go + 0.45, [(-2.15, 8.75)], 'jog', tag='to the top behind the drive (safety)')
    p.lmove('X3', t_go + 0.6, [(-1.55, 7.0)], 'shuffle', tag='sinks')
    p.lmove('O5', t_go + 0.4, [(-6.85, 1.1)], 'adjust', tag='stays deep')
    p.lmove('X5', t_go + 0.7, [(-2.4, 2.55)], 'adjust', tag='low man at the rim')
    # 6. kick-out to the corner: X2 is still recovering from the screen -> separation, catch and shoot
    c = p.pass_('O1', 'O2', r3(end + 0.05), style='chest', mark='p_kick')
    p.route('X4', t_go + 1.0, c + 1.6, [(t_go + 1.0, ('pt', (2.6, 4.3))), (end - 0.1, ('man', 'O4', 'straight', 0.25))], avoid=['O4', 'X2', 'O2', 'O1', 'X1'],
            name='stunts at the drive, back to the screener')
    p.route('X2', arr + 0.1, c + 1.4, [(arr + 0.1, ('toward', 'O2', 1.5))], avoid=['O2', 'O4'], name='late closeout', vmax=4.4,
            brake='O2', stop_at=1.95)
    p.lmove('O1', r3(c + 0.1), [(0.4, 4.2), (-2.6, 4.6)], 'run', tag='clears the lane after the kick')
    p.shot('O2', r3(c + 0.45), three=True)
    p.claim(type='open', player='O2', at='p_kick_c', min=2.3, says='exchange: the screen leaves the cutter separation at the catch')
    p.claim(type='open', player='O2', at='shot', min=1.8, says='exchange: the closeout is late, catch and shoot')
    # defenders who play around the screen: smooth the route tracks (no acceleration spike where the body slides around
    # the screener), attackers untouched; then the usual ball rules (same as learn/episodes/E2AL-022 reg)
    p.finish()
    d = p.to_dict()
    smooth_tracks(d, win=0.16, keep=['O1', 'O2', 'O3', 'O4', 'O5'])
    ball_rules(d, p.secure_catch)
    json.dump(d, open(os.path.join(HERE, '..', '..', '..', 'tactical', 'plays', p.pid + '.json'), 'w'), indent=1)
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks}
    return p


# =================================================================================================== GAME (ch 10, intro)
def game(pid, title):
    """one possession: O1 -> O2, X1 jumps -> cut through + fill (O3 top, O5 wing, O1 left corner), reversal O2 -> O3,
    O3 drives the left gap: X5 helps from the wing -> kick to O5 -> X1 (left corner) closes out -> extra pass to O1"""
    p = new(pid, title, roles={'O1': 'Point guard (cutter)', 'O3': 'Left wing (fills the top)', 'O5': 'Left corner (lifts)'})
    c = fill(p, 0.7)
    t = r3(max(p.m['O3'].t, c + 1.9) + 0.05)
    c2 = p.pass_('O2', 'O3', t, mark='p_rev')
    p.settle(t, (-0.55, 9.05), skip=['X3'], sag={'X1': CORNER_SAG, 'X4': CORNER_SAG})
    p.lmove('X3', c2 - 0.05, [(-0.8, 8.0)], 'adjust', tag='on the ball')
    t_go = r3(c2 + 0.9)          # secured catch, one stationary bounce while he reads the floor, then the drive
    p.dribble_to(t_go)
    p.mark('drive2', t_go)
    # left side now: O5 left wing, O1 left corner, O2 right wing = weak-side wing (safety), O4 right corner
    drive_reads(p, t_go, -1, 'O3', 'O5', 'O2', 'O1', 'O4', 'extra')
    return reg(p)


def build():
    backdoor('e2al17-bd', 'E2AL-017 denied wing: backdoor cut')
    give_go('e2al17-gng', 'E2AL-017 pass and cut: give and go')
    fill_play('e2al17-fill', 'E2AL-017 defender jumps to the ball: cut through and fill')
    p = new('e2al17-al5', 'E2AL-017 five-out spacing: the ball moves, the spacing moves')
    c = p.pass_('O1', 'O2', 0.8, mark='p1')
    p.settle(0.8, (4.95, 6.9), onball='O2', sag={'X4': 0.3, 'X5': CORNER_SAG})
    c = p.pass_('O2', 'O1', r3(c + 1.1), mark='p2')
    p.settle(c - 0.4, (0.0, 9.05), onball='O1', sag={'X4': CORNER_SAG, 'X5': CORNER_SAG})
    p.hold_to(c + 1.6)
    reg(p, end=c + 2.0)
    for v, t in [('none', 'nobody helps: finish'), ('kick', 'the wing defender helps: kick-out'), ('extra', 'the corner defender closes out: extra pass'),
                 ('purpose', 'mistake: the weak-side wing drifts into the lane'), ('force', 'mistake: forcing the first shot'),
                 ('corner', 'the corner defender helps: kick to the corner (V5)'), ('corner-extra', 'the corner defender helps, the wing defender drops: extra pass to the wing (V5)')]:
        drive_play(f'e2al17-drv-{v}', f'E2AL-017 drive, {t}', v)
    fill_play('e2al17-m-occupied', 'E2AL-017 mistake: cutting into an occupied space', occupied=True)
    backdoor('e2al17-m-early', 'E2AL-017 mistake: backdoor cut too early', 'early')
    backdoor('e2al17-m-ignore', 'E2AL-017 mistake: ignoring the denial', 'ignore')
    exchange('e2al17-exch', 'E2AL-017 option: wing-corner exchange with an indirect screen')
    game('e2al17-game', 'E2AL-017 one possession: cut through, fill, reverse, drive, kick, extra pass')
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    return ALL


if __name__ == '__main__':
    b = build()
    print(len(b), 'plays:', ', '.join(f"{k} {v['duration']:.1f}s" for k, v in b.items()))
