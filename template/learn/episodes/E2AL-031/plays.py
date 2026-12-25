#!/usr/bin/env python3
"""E2A LEARN 031 - ATTACKING A SWITCHING DEFENSE: every play of the lesson (game speed; the edit remaps time).

Built with the reusable switch kit learn/lib/switchkit.py (ball screens, switches with a guard log, seals, mirrored game
possessions) on stagger / offball / spacing / mankit / playkit, so the ball rules, validate_man.py and the audits are the
same as every Learn lesson. Coach frame: sx metres to the right of the basket line seen from half court, y from the
baseline, rim (0, 1.575).

Base alignment HIGH (learn/lib/pnr.py): O1 ball handler top, O5 screener, O2 right corner, O3 left corner, O4 left wing.
After a switch X5 (the big) guards O1 and X1 (the small guard) guards O5: the two mismatches of the lesson.

  python3 learn/episodes/E2AL-031/plays.py        -> template/tactical/plays/e2al31-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3  # noqa: E402
from playkit import PLAYS_DIR  # noqa: E402
from spacing import front  # noqa: E402
from switchkit import SWPlay, HIGH_OFF, HIGH_DEF, SCREEN, T_SET, G, dist  # noqa: E402
import switchkit as _sk  # noqa: E402

# V3 (25 Dec 2026, remake on the new graphics engine): corner spacers and corner shooters stand at |x| = 6.95 so both feet
# are clearly behind the FIBA corner line (6.6 m; 017 found a shooter on the line with 6.75). V2 had 6.70 (base), 6.55,
# 6.5 and 6.1 (fronted post: inside the arc). Only this episode uses these spots (set here, not in the shared kit).
CORNER = 6.95
HIGH_OFF.update({'O2': (CORNER, 1.35), 'O3': (-CORNER, 1.35)})
_sk.POST.update({'o2': (CORNER, 1.35), 'o3': (-CORNER, 1.35)})

ALL = {}


def reg(p, **meta):
    p.finish(**{k: meta.pop(k) for k in ('end', 'tail') if k in meta})
    sq = meta.pop('squareUp', None)
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'mirror': p.mirror, **meta}
    p.write()
    if sq is False:   # mirrored post catch: the catch-facing blend wraps across +-pi (17 m/s ball snap)
        fn = os.path.join(PLAYS_DIR, p.pid + '.json')
        d = json.load(open(fn))
        d['squareUp'] = False
        json.dump(d, open(fn, 'w'), indent=1)
    return p


def triple(p, pid, c, dur=1.2):
    p.act(pid, {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(c + dur)})


def catch_shoot(p, a, b, t, style='chest', make=True, claim=1.2, says='', mark='p_shot', arc=None, contest=None):
    """pass a -> b released at t, b catches facing the rim and shoots 0.55 s later (contest: (defender, spot) closeout)"""
    p.hold_to(t)
    kw = {'arc': arc} if arc else {}
    c = p.pass_(a, b, t, style=style, mark=mark, **kw)
    triple(p, b, c)
    if contest:
        x, spot, t0 = contest
        p.lmove(x, t0, [spot], 'closeout', tag='closes out')
    p.shot(b, r3(c + 0.55), three=True, make=make)
    if claim:
        p.claim(type='open', player=b, at='shot', min=claim, says=says)
    return c


# ============================================================================================ 1. THE SWITCH (contained)
def switch(pid, title):
    """clean switch: X5 calls it, steps up flat and takes the ball; X1 stays attached to the roller. O1 is contained and
    resets the ball to O4. Result: X5 (big) on O1, X1 (guard) on O5 = the two mismatches."""
    p = SWPlay(pid, title)
    p.pnr_switch()
    # V2 (SYS-1 margin): after the roll O5 steps out to the outside block, X1 stays attached (lane time 2.70 s -> < 2 s)
    tr = r3(p.m['O5'].t + 0.1)
    p.lmove('O5', tr, [(1.6, 2.9), (2.75, 2.4)], 'jog', tag='steps out to the block')
    p.lmove('X1', r3(max(p.m['X1'].t, tr) + 0.1), [(1.4, 3.6), (2.3, 3.15)], 'shuffle', tag='stays attached')
    t = r3(p.m['O1'].t + 0.25)
    p.lmove('O4', t - 0.9, [(-4.6, 8.0)], 'jog', tag='lifts: the outlet')
    p.lmove('X4', t - 0.75, [(-3.85, 7.15)], 'shuffle', tag='follows')
    c = p.pass_('O1', 'O4', t, style='chest', mark='p_reset')
    p.lmove('X4', c - 0.05, [front((-4.6, 8.0), 1.0)], 'adjust', tag='on the ball')
    p.mark('reset', c)
    return reg(p, end=c + 1.4)


# ============================================================================================ 2. ISOLATION (the mistake)
def iso(pid, title):
    """after the switch the other four stand. The help is loaded (X2 and X3 sag into the lane), O1 drives at X5, meets two
    defenders and forces a contested pull-up: miss, X1 rebounds"""
    p = SWPlay(pid, title)
    p.post_switch(o5=(-2.8, 2.3), x1=(-2.25, 3.0))   # V2 (C-031-1): O5 outside the lane (was (0.35, 3.3))
    t0 = 0.4
    p.dribble('O1', 0.0, 1.0, [(2.35, 9.85)], 'walk')
    p.mark('iso', 0.2)
    # the helpers load up: the paint is full before the drive starts
    p.lmove('X2', t0, [(3.6, 3.55)], 'shuffle', tag='sags: help loaded')
    p.lmove('X3', t0 + 0.1, [(-3.25, 1.4), (-1.4, 2.05)], 'shuffle', tag='sags: help loaded (under the post)')
    p.lmove('X4', t0 + 0.2, [(-2.45, 6.1)], 'shuffle', tag='sags')
    p.mark('loaded', 1.0)
    end = p.drive('O1', 1.05, [(2.95, 8.7), (2.85, 7.2), (2.45, 6.25)], 2.6)
    p.follow('X5', 'O1', 1.05, end + 0.2, stance='onball', lag=0.2, vmax=5.0)
    p.lmove('X2', 1.7, [(2.95, 5.15)], 'run', tag='steps in: two defenders')
    p.mark('wall', 2.3)
    rim = p.miss('O1', r3(end + 0.45), hit=0.2)
    p.ball[-1]['contested'] = True
    p.act('X5', {'type': 'contest', 'from': r3(end + 0.3), 'to': r3(end + 1.1), 'face': 'O1'})
    p.mark('contested', end + 0.45)
    p.lmove('X1', end + 0.2, [(-2.3, 2.45), (-2.15, 1.95)], 'shuffle', tag='boxes out')
    p.mark('rim', rim)
    return reg(p, tail=0.35)


# ============================================================================================ 3. SPACED: the big alone in space
def drive(pid, title):
    """after the switch the four others space and stay alive: O5 clears to the weak-side short corner (X1 goes with him),
    O2 stays in the strong corner so X2 must stay home. O1 attacks X5 in space: by him, layup; the low man is late."""
    p = SWPlay(pid, title)
    p.post_switch(o5=(-2.9, 1.45), x1=(-2.2, 2.05), o4=(-5.2, 7.4), x4=(-3.9, 6.75), x3=(-4.7, 2.55))
    p.dribble('O1', 0.0, 0.9, [(2.4, 9.95)], 'walk')
    p.mark('space', 0.2)
    end = p.drive('O1', 0.95, [(3.25, 8.75), (3.1, 6.4), (2.1, 4.1)], 2.55)
    p.follow('X5', 'O1', 0.95, end + 0.9, stance='trail', lag=0.38, vmax=4.3, amax=6.5)
    p.mark('beat', 1.6)
    # X2 shows help (one step) and has to go back to the corner shooter
    p.lmove('X2', 1.55, [(4.6, 3.1)], 'shuffle', tag='shows help')
    p.lmove('X2', 2.15, [(5.4, 2.25)], 'shuffle', tag='has to stay home')
    p.mark('home', 2.0)
    p.layup('O1', end, finish=(0.75, 1.45))
    p.lmove('X1', end - 0.2, [(-0.55, 2.0)], 'run', tag='low man: late')
    p.claim(type='open', player='O1', at='gather', min=1.0, says='the big alone in space')
    return reg(p)


# ============================================================================================ 4. SLIP (early switch)
def slip(pid, title, bad=False, mirror=False):
    """X5 jumps out early to switch onto the ball before the screen. O5 never sets it: he slips to the rim behind X5,
    the pass goes over the top early, layup. The weak side stays wide (X3 too far to help).
    bad=True: X5 is NOT switching (drop, waiting at the rim): O5 slips into him, no advantage, O1 resets to O4."""
    p = SWPlay(pid, title, mirror=mirror)
    p.dribble('O1', 0.0, 1.3 if not bad else 2.2, [(-0.45, 9.62)], 'walk')
    if not bad:
        p.lmove('O5', 0.25, [(2.15, 6.7), (1.6, 7.55)], 'jog', tag='goes to screen')
        p.lmove('X5', 0.35, [(1.05, 6.4), (0.5, 8.0)], 'run', tag='jumps out early: pre-switch')
        p.act('X5', {'type': 'call', 'from': 0.6, 'to': 1.3, 'face': 'X1'})
        p.mark('jump', 0.6)
        p.lmove('X5', 1.55, [(0.5, 8.6)], 'shuffle', tag='takes the ball')
        p.guard('X5', 'O1', 1.5)
        p.guard('X1', 'O5', 1.5)
        t_s = 1.42
        p.plant('O5', t_s, 0.1)
        p.mark('slip', t_s)
        p.lmove('O5', t_s + 0.1, [(1.75, 6.3), (1.2, 4.6), (0.75, 3.35)], 'cut', tag='slips to the rim')
        p.lmove('X1', 1.55, [(-1.0, 7.45), (-0.2, 5.6)], 'run', tag='switch: late to the roller')
        fin = (0.35, 1.45)
        tc = p.catch_on_run('O5', t_s + 0.6, fin, 2.4)
        # V2 (SYS-2): the lead pass is solved with the CAPPED flight (apex <= 3.2 m), so the catch stays where the runner
        # can gather and finish in two steps (the cap alone moved the catch 0.13 s earlier = 2.7 m to the take-off)
        import playkit as _pk
        from playkit import pass_tmax
        _f0 = _pk.flight
        _pk.flight = lambda st, d: min(_f0(st, d), pass_tmax(st, 3.2))
        c = p.lead_pass('O1', 'O5', tc, style='overhead', arc=3.2, mark='p_slip')
        _pk.flight = _f0
        p.layup('O5', c, finish=fin)
        p.lmove('X1', p.m['X1'].t + 0.02, [(0.8, 3.2)], 'run', tag='trails')
        p.lmove('X3', c - 0.35, [(-2.2, 2.55), (-1.3, 2.2)], 'run', tag='low man: too far')
        p.lmove('X2', c - 0.2, [(4.7, 2.7)], 'shuffle', tag='stays home')
        p.lmove('X4', c - 0.3, [(-3.2, 6.1)], 'shuffle', tag='help line')
        p.claim(type='open', player='O5', at='p_slip_c', min=1.2, says='early switch: the slip is open')
        return reg(p)
    # bad: drop coverage (X5 deep at the rim, no switch); O5 slips anyway into X5
    p.lmove('O5', 0.25, [(1.95, 6.75), (1.5, 7.6)], 'jog', tag='goes to screen')
    p.lmove('X5', 0.5, [(1.1, 5.45)], 'shuffle', tag='drop: stays home, no switch')
    p.plant('O5', 1.42, 0.1)
    p.mark('slip', 1.42)
    p.lmove('O5', 1.55, [(1.75, 6.3), (1.3, 4.95), (1.05, 4.1)], 'jog', tag='slips without reading')
    p.lmove('X5', 1.8, [(0.85, 3.4)], 'shuffle', tag='right in front of him')
    p.mark('nothing', 2.7)
    p.lmove('O4', 1.6, [(-4.6, 8.0)], 'jog', tag='lifts: the outlet')
    p.lmove('X4', 1.75, [(-3.75, 7.45)], 'shuffle', tag='follows')
    c = p.pass_('O1', 'O4', 2.75, style='chest', mark='p_reset')
    p.lmove('X4', 2.9, [front((-4.6, 8.0), 1.0)], 'closeout', tag='on the ball')
    p.lmove('X1', 1.2, [(-0.55, 8.75)], 'adjust', tag='stays with his man')
    p.mark('reset', c)
    return reg(p, end=c + 1.3)


# ============================================================================================ 5. GHOST SCREEN
def ghost(pid, title, read='both'):
    """guard-to-guard ghost screen: O2 (right wing) runs in toward X1's right hip and pops back out before contact.
    read 'both': X2 jumps to the ball, X1 stays too -> two on the ball, O2 open on the pop: catch and shoot.
    read 'stay': X2 stays with O2, X1 cheats to the screen side -> O1 attacks the space left, X4 helps, kick to O4."""
    off = {'O1': (-0.35, 9.55), 'O2': (4.95, 7.15), 'O3': (-CORNER, 1.35), 'O4': (-5.05, 7.05), 'O5': (2.95, 1.25)}
    de = {'X1': (-0.3, 8.6), 'X2': (4.15, 6.55), 'X3': (-4.75, 2.45), 'X4': (-3.75, 6.55), 'X5': (2.3, 1.95)}
    p = SWPlay(pid, title, off=off, de=de, roles={'O2': 'Ghost screener', 'O5': 'Interior player'})
    p.dribble('O1', 0.0, 1.55, [(-0.5, 9.6)], 'walk')
    p.lmove('O2', 0.3, [(2.7, 8.65), (1.6, 9.05)], 'jog', tag='runs in to screen')
    p.mark('runin', 0.3)
    p.plant('O2', p.m['O2'].t, 0.08)
    t_pop = r3(p.m['O2'].t + 0.02)
    p.mark('pop', t_pop)
    p.lmove('O2', t_pop, [(2.9, 8.85), (5.3, 7.75)], 'cut', tag='pops out before contact')
    if read == 'both':
        p.lmove('X2', 0.45, [(2.2, 8.0), (0.75, 8.55)], 'run', tag='jumps to the ball (switch)')
        p.act('X2', {'type': 'call', 'from': 0.8, 'to': 1.5, 'face': 'X1'})
        p.mark('hesitate', t_pop + 0.1)
        p.lmove('X2', t_pop + 0.45, [(0.2, 8.5)], 'adjust', tag='two on the ball')
        p.lmove('X1', 0.8, [(-0.8, 8.7)], 'adjust', tag='stays with the ball too')
        t = r3(p.m['O2'].t - 0.4)
        p.dribble_to(t - 0.3)
        c = catch_shoot(p, 'O1', 'O2', t, style='overhead', arc=3.0, says='both went to the ball: the ghost is open', mark='p_ghost')
        p.lmove('X2', c - 0.15, [(4.45, 7.35)], 'closeout', tag='late')
        p.lmove('X5', c - 0.1, [(2.55, 1.8)], 'adjust')
        return reg(p)
    # stay home: X2 runs with O2 in and out; X1 cheats to the screen side; O1 attacks left
    p.follow('X2', 'O2', 0.3, p.m['O2'].t + 0.3, stance='straight', lag=0.22)
    p.lmove('X1', 0.9, [(0.25, 8.75)], 'shuffle', tag='cheats to the screen side')
    p.mark('cheat', 1.2)
    end = p.drive('O1', 1.6, [(-1.35, 8.95), (-2.0, 7.2), (-1.75, 5.55)], 3.1)
    p.lmove('X4', 2.35, [(-2.5, 4.95)], 'run', tag='helps on the drive')
    p.chase('X1', 'O1', 1.6, end + 0.6, [(1.6, 'hip')], avoid=['X4'], lag=0.25, vmax=5.4)
    p.mark('help', 2.35)
    p.lmove('O4', 2.2, [(-5.35, 7.6)], 'adjust', tag='relocates')
    t = r3(end + 0.35)
    c = catch_shoot(p, 'O1', 'O4', t, says='stay home: drive, help, kick out', mark='p_kick',
                    contest=('X4', front((-5.35, 7.6), 1.3), r3(t + 0.45)))
    return reg(p)


# ============================================================================================ 6. SEAL (+ angle)
def seal(pid, title, bad=False, mirror=False):
    """the switch, then O5 rolls to the right block and seals X1 early (wide base, low hips, arms in: legal), deep.
    The corner O2 lifts to the wing (better angle), O1 swings to him, entry from the side, drop step, layup.
    bad=True (mistake): nobody lifts; O1 forces the entry from the top straight into X1's hands (interception)."""
    p = SWPlay(pid, title, mirror=mirror)
    # V2 (C-031-1): the roll goes down the lane line to the OUTSIDE block (2.75, 2.3): no three seconds while he seals
    p.pnr_switch(roll=[(1.3, 7.0), (2.75, 5.0), (2.9, 3.2), (2.75, 2.3)], x1=[(0.4, 7.45), (1.6, 5.75), (2.2, 4.5), (2.5, 3.45)], x1_t=G + 0.6)
    t_seal = r3(p.m['O5'].t + 0.02)
    p.mark('seal', t_seal)
    p.act('O5', {'type': 'seal', 'from': t_seal, 'to': r3(t_seal + 2.2), 'face': 'X1'})   # V2: 3.2 -> 2.2 s
    p.lmove('X1', t_seal + 0.05, [(2.15, 3.25)], 'adjust', tag='three-quarter, top side')
    p.lmove('X3', t_seal - 0.6, [(-1.9, 2.75)], 'shuffle', tag='low man')
    p.lmove('X4', t_seal - 0.5, [(-2.85, 6.1)], 'shuffle', tag='help line')
    if bad:
        t = r3(t_seal + 0.9)
        p.dribble_to(t)
        p.mark('force', t)
        p.lmove('X5', t - 0.9, [(3.0, 8.75)], 'adjust', tag='gives him room')
        p.lmove('X1', t - 0.1, [(2.3, 3.55)], 'adjust', tag='reads the lane')
        c = p.steal('O1', 'X1', t, style='overhead', arc=2.9)
        p.mark('stolen', c)
        return reg(p, end=c + 1.4)
    # the corner lifts to the wing: X2 follows (denies a step), O1 swings to him
    p.lmove('O2', t_seal - 0.9, [(6.2, 3.8), (5.65, 6.05)], 'jog', tag='lifts: a better angle')
    p.lmove('X2', t_seal - 0.75, [(5.05, 3.95), (4.75, 5.5)], 'shuffle', tag='follows')
    p.mark('lift', t_seal - 0.9)
    t = r3(t_seal + 0.5)
    p.dribble_to(t - 0.3)
    p.lmove('X5', t - 0.75, [(1.75, 8.7)], 'adjust', tag='sags')
    c = p.pass_('O1', 'O2', t, style='chest', mark='p_wing')
    p.lmove('X2', t + 0.1, [(5.0, 6.6)], 'closeout', tag='on the ball, top side')
    p.lmove('X5', c, [(2.2, 8.2)], 'shuffle', tag='jumps to the ball')
    t2 = r3(c + 1.0)
    p.hold_to(t2)
    c2 = p.pass_('O2', 'O5', t2, style='bounce', mark='p_post')
    p.mark('entry', t2)
    p.layup('O5', c2, finish=(0.85, 1.15))
    p.lmove('X1', c2 + 0.1, [(1.9, 2.75)], 'shuffle', tag='on the wrong side')
    p.lmove('X3', c2 + 0.1, [(-0.6, 2.2)], 'run', tag='late help')
    p.claim(type='open', player='O5', at='p_post_c', min=0.8, says='legal seal, deep catch')
    return reg(p)


# ============================================================================================ 7. FRONTED POST -> SWING, HIGH-LOW
def front_post(pid, title):
    """after the switch X1 fronts O5 on the right block; X3 (low man) sits behind: the lob is gone. O2 swings to O1 at
    the top; O5 steps into X1 and pins him on the wing side: high-low pass, layup. X3 recovers late."""
    p = SWPlay(pid, title, post_switch=dict(o1=(1.6, 9.2), x5=(1.45, 8.2), o5=(2.8, 2.3), x1=(3.3, 2.95),   # V2: O5 outside block
                                             o2=(5.6, 6.1), x2=(4.85, 5.6), x3=(-1.0, 2.05), o3=(-CORNER, 1.4), x4=(-2.6, 6.2), ball='O2'))
    p.hold_to(0.9)
    p.mark('front', 0.1)
    p.mark('lobgone', 0.5)
    p.act('X1', {'type': 'face', 'face': 'O2', 'from': 0.0, 'to': 1.4})
    c = p.pass_('O2', 'O1', 0.95, style='chest', mark='p_swing')
    p.lmove('X2', 1.05, [(4.8, 6.6)], 'shuffle', tag='jumps to the ball')
    p.lmove('X5', 1.0, [(0.75, 8.6)], 'adjust', tag='on the ball')
    # O5 steps into X1 and pins him on the wing side (ball now at the top)
    p.lmove('O5', 1.0, [(2.72, 2.7)], 'adjust', tag='pins him: wrong side')
    p.act('O5', {'type': 'seal', 'from': 1.25, 'to': 2.9, 'face': 'X1'})
    p.lmove('X1', 1.1, [(3.6, 3.5)], 'adjust', tag='caught on the wrong side')
    p.lmove('X3', 1.1, [(-1.4, 2.35)], 'shuffle', tag='back toward his man')
    p.mark('pin', 1.3)
    t = r3(c + 1.0)
    p.hold_to(t)
    c2 = p.pass_('O1', 'O5', t, style='overhead', arc=3.0, mark='p_hilo')
    p.layup('O5', c2, finish=(0.75, 1.45))
    p.lmove('X3', c2 - 0.1, [(-1.0, 2.15)], 'run', tag='late')   # V3: stays within 6 m of the corner (O3 now at 6.95)
    p.lmove('X1', c2 + 0.15, [(1.6, 2.55)], 'shuffle', tag='beaten')
    p.claim(type='open', player='O5', at='p_hilo_c', min=0.75, says='high-low: the fronter is on the wrong side')
    return reg(p)


# ============================================================================================ 8. RE-SCREEN
def rescreen(pid, title):
    """after the switch O5 comes back and re-screens X5 from the other side. The defenders have to talk again: X1 jumps
    out to switch back but late, X5 hesitates on the ball -> the roller is open, the low man X3 tags him, the left
    corner O3 is free: skip, catch and shoot"""
    p = SWPlay(pid, title, post_switch=dict(o1=(2.35, 9.85), x5=(2.75, 8.95), o5=(0.75, 5.6), x1=(0.2, 4.95)))
    p.dribble('O1', 0.0, 1.35, [(2.36, 9.86)], 'walk')
    p.ball[-1].update(hand=-1, handSet=True)
    sp = (1.35, 9.05)
    p.lmove('O5', 0.2, [(1.15, 7.4), sp], 'jog', tag='re-screens: new angle')
    t_set = r3(p.m['O5'].t + 0.05)
    p.hold_until('O5', t_set + 0.9) if False else p.m['O5'].hold(t_set + 0.75)
    p.mark('rescreen', t_set)
    p.lmove('X1', 0.35, [(0.4, 7.0)], 'shuffle', tag='follows')
    end = p.drive('O1', t_set + 0.05, [(1.85, 10.1), (0.55, 9.75), (-0.75, 8.55)], t_set + 1.45)
    hit = p.lmove('X5', t_set + 0.05, [(1.85, 9.65)], 'shuffle', tag='hits the re-screen')
    p.screen('O5', 'X5', t_set, t_set + 0.75, contact=r3(hit - 0.05), kind='ball', label='rescreen')
    p.lmove('X5', hit + 0.2, [(1.6, 9.3), (1.2, 7.4), (0.9, 4.3)], 'run', tag='hesitates on the ball, then chases the roller')
    p.lmove('X1', t_set + 0.45, [(-0.55, 7.45)], 'run', tag='switches back: late')
    p.mark('late', t_set + 0.45)
    p.guard('X1', 'O1', t_set + 0.45)
    p.guard('X5', 'O5', t_set + 0.45)
    p.lmove('O5', t_set + 0.8, [(1.0, 7.2), (0.55, 4.6), (0.35, 3.3)], 'run', tag='rolls: open')
    p.roll('O5', t_set + 0.8, t_set + 2.4)
    p.mark('roll', t_set + 0.8)
    p.lmove('X3', t_set + 1.15, [(-2.0, 2.75), (-0.75, 3.1)], 'run', tag='low man tags the roller')
    p.mark('tag', t_set + 1.4)
    t = r3(end + 0.05)
    c = catch_shoot(p, 'O1', 'O3', t, style='overhead', arc=3.4, says='the low man tagged: corner open', mark='p_skip',
                    contest=('X3', front((-CORNER, 1.35), 1.6), r3(t + 0.35)))
    return reg(p)


# ============================================================================================ 9. SCREEN THE MISMATCH
def screen_mm(pid, title):
    """X5 (big) is on O1 at the left slot after a switch. The shooter O4 sets a ball screen on X5; X4 switches onto the
    ball, X5 has to switch out onto O4 popping to the left wing: slow closeout, open three"""
    off = {'O1': (-2.35, 9.7), 'O2': (CORNER, 1.35), 'O3': (-CORNER, 1.35), 'O4': (2.6, 8.7), 'O5': (2.75, 2.3)}   # V2: O5 outside block
    de = {'X1': (2.4, 3.1), 'X2': (5.15, 2.35), 'X3': (-4.75, 2.45), 'X4': (1.95, 7.85), 'X5': (-2.05, 8.7)}
    p = SWPlay(pid, title, off=off, de=de, roles={'O4': 'Shooter (screener)', 'O5': 'Post (mismatch)'})
    p.guard('X5', 'O1', 0.0)
    p.guard('X1', 'O5', 0.0)
    p.dribble('O1', 0.0, 1.6, [(-2.45, 9.8)], 'walk')
    sp = (-1.35, 9.15)
    p.lmove('O4', 0.2, [(0.6, 9.2), sp], 'jog', tag='screens the slow big')
    t_set = r3(p.m['O4'].t + 0.05)
    p.m['O4'].hold(t_set + 0.55)
    p.lmove('X4', 0.35, [(0.3, 8.55), (-1.1, 8.3)], 'shuffle', tag='with the screener')
    p.mark('bs', t_set)
    end = p.drive('O1', t_set + 0.05, [(-1.95, 10.15), (-0.75, 10.15), (0.6, 9.4)], t_set + 1.3)
    p.screen('O4', 'X5', t_set, t_set + 0.55, contact=r3(t_set + 0.25), kind='ball', label='bs')
    p.lmove('X4', t_set + 0.15, [(-0.6, 8.75), (0.75, 8.45)], 'shuffle', tag='switches onto the ball')
    p.guard('X4', 'O1', t_set + 0.2)
    p.guard('X5', 'O4', t_set + 0.2)
    p.mark('switch', t_set + 0.2)
    p.lmove('O4', t_set + 0.6, [(-3.0, 8.95), (-4.75, 7.75)], 'cut', tag='pops to the wing')
    p.lmove('X5', t_set + 0.65, [(-2.0, 7.7)], 'shuffle', tag='slow to switch out')
    t = r3(max(end - 0.25, p.m['O4'].t - 0.35))
    p.dribble_to(t - 0.3) if t - 0.3 > p.tb else None
    c = catch_shoot(p, 'O1', 'O4', t, style='chest', says='the big switches onto a shooter: late closeout', mark='p_pop',
                    contest=('X5', front((-4.75, 7.75), 1.6), r3(t + 0.7)))
    return reg(p)


# ============================================================================================ 10. HELP -> KICK -> EXTRA PASS
def kick(pid, title, mirror=False):
    """O5 seals X1 (switch) on the right block, O2 enters from the wing. X5 digs from the top on the catch: O5 passes
    out early to O1 who relocated into the lane; X5 closes out hard; X3 had sunk to the lane on the post -> one more pass,
    skip to O3 in the left corner: open three"""
    p = SWPlay(pid, title, mirror=mirror, post_switch=dict(o1=(1.2, 9.3), x5=(1.15, 8.3), o5=(2.75, 2.3),   # V2: outside block
                                                           o2=(5.65, 6.05), x2=(5.1, 6.95), ball='O2', x3=(-3.0, 2.6), x4=(-2.9, 6.2), x1=(2.15, 3.3)))
    p.hold_to(0.9)
    p.act('O5', {'type': 'seal', 'from': 0.0, 'to': 1.0, 'face': 'X1'})
    c = p.pass_('O2', 'O5', 0.9, style='bounce', mark='p_post')
    # the dig: X5 drops from the top onto the post on the catch; X3 sinks into the lane
    p.lmove('X5', c - 0.25, [(1.55, 4.0)], 'run', tag='digs on the post')
    p.mark('dig', c - 0.25)
    p.lmove('X3', c - 0.1, [(-1.4, 2.45)], 'shuffle', tag='sinks: help')
    p.lmove('X4', c - 0.05, [(-1.85, 5.6)], 'shuffle', tag='sinks')
    p.lmove('O2', c + 0.1, [(6.6, 3.6), (CORNER, 1.45)], 'jog', tag='cuts to the corner')
    p.lmove('X2', c + 0.25, [(5.4, 3.7), (5.4, 2.4)], 'shuffle', tag='follows')
    p.lmove('O1', c - 0.15, [(3.4, 8.6), (4.9, 7.2)], 'jog', tag='relocates into the passing lane')
    p.mark('relocate', c - 0.15)
    t = r3(c + 0.75 + (0.1 if mirror else 0))
    c2 = p.pass_('O5', 'O1', t, style='chest', mark='p_out', min_hold=0.6)
    triple(p, 'O1', c2, 0.9)
    p.lmove('X5', t + 0.05, [front((4.9, 7.2), 1.25)], 'closeout', tag='closes out hard')
    p.mark('closeout', t + 0.05)
    t2 = r3(c2 + (0.6 if mirror else 0.75))
    c3 = catch_shoot(p, 'O1', 'O3', t2, style='overhead', arc=3.4, says='one more pass: open corner three', mark='p_extra',
                     contest=('X3', front((-CORNER, 1.35), 1.6), r3(t2 + 1.35)))
    p.lmove('X1', c + 0.3, [(2.05, 2.95)], 'adjust')
    return reg(p, squareUp=False if mirror else None)


# ============================================================================================ 11. DRIVE -> LOW MAN HELPS -> BASELINE CUT
def baseline(pid, title):
    """the big X5 is on O1 at the right slot; O5 popped to the left slot (X1 with him). O1 attacks X5 downhill, the low man
    X3 steps up to the rim from the left corner: O3 cuts baseline behind him, dump pass, layup"""
    p = SWPlay(pid, title, post_switch=dict(o1=(2.4, 9.6), x5=(2.75, 8.7), o5=(-2.75, 8.6), x1=(-2.25, 7.8), o4=(-5.6, 5.2),
                                             x4=(-4.35, 4.9), x3=(-4.5, 2.4)))
    p.dribble('O1', 0.0, 0.8, [(2.45, 9.7)], 'walk')
    end = p.drive('O1', 0.85, [(2.85, 8.4), (2.45, 6.2), (1.45, 4.0)], 2.55)
    p.follow('X5', 'O1', 0.85, end + 0.6, stance='trail', lag=0.3, vmax=4.8, amax=7.5)
    p.mark('attack', 0.85)
    p.lmove('X3', 1.75, [(-1.2, 2.6), (0.15, 3.05)], 'run', tag='low man helps at the rim')
    p.mark('help', 1.75)
    p.lmove('O3', 1.95, [(-4.6, 0.95), (-2.2, 0.85), (-1.05, 1.0)], 'cut', tag='baseline cut behind him')
    p.mark('cut', 1.95)
    p.lmove('X4', 2.3, [(-3.6, 3.0)], 'run', tag='rotates: late')
    # V3 (owner off-ball rule 20 Dec: middle drive -> weak corner cuts behind the helper, the wing FILLS the vacated corner)
    p.lmove('O4', 2.25, [(-6.35, 3.4), (-CORNER, 1.45)], 'jog', tag='fills the corner')
    tc = r3(p.m['O3'].t - 0.15)
    c = p.lead_pass('O1', 'O3', tc, style='bounce', mark='p_dump')
    p.layup('O3', c, finish=(-0.55, 1.4))
    p.lmove('X3', c, [(-0.25, 2.35)], 'shuffle', tag='turns: too late')
    p.claim(type='open', player='O3', at='p_dump_c', min=0.85, says='baseline cut behind the help')
    return reg(p)


# ============================================================================================ 12. SCRAM SWITCH
def scram(pid, title, late=False):
    """after a switch X1 (guard) is behind O5 on the right block, X5 on O1 at the right wing. Scram: X4 runs to front O5,
    X1 runs out to O4. Answer: O1 passes to O4 at once (before X1 gets there): catch and shoot.
    late=True (mistake): O1 dribbles, the scram is complete, the mismatch is gone, O1 resets the ball."""
    p = SWPlay(pid, title, off={'O1': (5.2, 7.3), 'O2': (CORNER, 1.35), 'O3': (-CORNER, 1.35), 'O4': (-3.4, 8.3), 'O5': (2.8, 2.3)},   # V2: outside block
               de={'X1': (2.4, 1.5), 'X2': (5.4, 2.35), 'X3': (-3.6, 2.5), 'X4': (-2.75, 7.2), 'X5': (4.5, 6.55)})
    p.guard('X5', 'O1', 0.0)
    p.guard('X1', 'O5', 0.0)
    p.act('O5', {'type': 'seal', 'from': 0.2, 'to': 1.6, 'face': 'X1'})
    p.mark('mismatch', 0.2)
    p.lmove('X4', 0.7, [(0.6, 5.4), (3.05, 3.05)], 'run', tag='scram: fronts the post')
    p.mark('scram', 0.7)
    p.lmove('X1', 1.0, [(1.3, 2.4), (-1.0, 5.2), (-2.6, 7.45)], 'run', tag='runs out to the open man')
    p.guard('X4', 'O5', 1.6)
    p.guard('X1', 'O4', 1.6)
    p.lmove('X3', 0.8, [(-2.3, 3.0)], 'shuffle')
    p.lmove('X5', 0.5, [(4.65, 6.75)], 'adjust')
    if not late:
        p.dribble('O1', 0.0, 0.75, [(5.25, 7.45)], 'walk')
        t = 1.05
        c = catch_shoot(p, 'O1', 'O4', t, style='chest', says='pass before he gets there', mark='p_beat',
                        contest=('X1', front((-3.4, 8.3), 1.25), None) if False else None)
        return reg(p)
    p.dribble('O1', 0.0, 3.4, [(5.3, 7.5), (5.0, 8.3), (4.2, 8.9)], 'walk', mark='dribbles')
    p.mark('erased', 2.9)
    c = p.pass_('O1', 'O4', 3.45, style='chest', mark='p_reset')
    return reg(p, end=c + 1.3)


# ============================================================================================ 13. POST DOUBLE TEAM
def double(pid, title, force=False):
    """O5 (mismatch on X1) catches on the right block from O1 at the wing; X2 leaves the corner to double on the catch.
    Answer: pass out on the catch, before the trap closes, to O2 in the corner: X2 late, open three.
    force=True (mistake): O5 holds, the double closes, he forces a hook over two: miss, X1 rebounds."""
    p = SWPlay(pid, title, post_switch=dict(o1=(5.55, 6.15), x5=(4.75, 6.95), o5=(2.75, 2.3), x1=(3.1, 3.1), o2=(CORNER, 1.35),
                                             x2=(5.35, 2.15), ball='O1', x3=(-2.1, 2.7), x4=(-2.8, 6.1), o4=(-4.9, 7.3)))
    p.hold_to(0.9)
    p.act('O5', {'type': 'seal', 'from': 0.0, 'to': 1.0, 'face': 'X1'})
    c = p.pass_('O1', 'O5', 0.9, style='bounce', mark='p_post')
    p.lmove('X2', c - 0.3, [(3.6, 1.95)], 'run', tag='doubles on the catch')
    p.mark('double', c - 0.3)
    p.lmove('X1', c, [(2.85, 3.1)], 'adjust', tag='traps')
    p.lmove('X3', c, [(-1.0, 2.4)], 'shuffle')
    if not force:
        t = r3(c + 0.85)
        p.lmove('O2', c - 0.2, [(6.85, 3.65)], 'jog', tag='lifts into his sight line')
        c2 = catch_shoot(p, 'O5', 'O2', t, style='chest', says='pass out before the trap closes', mark='p_out',
                         contest=('X2', front((6.85, 3.65), 1.5), r3(t + 0.45)))
        return reg(p)
    t = r3(c + 1.5)
    p.mark('trapped', c + 0.9)
    p.hold_to(t)
    rim = p.miss('O5', t, hit=0.18)
    p.ball[-1]['contested'] = True
    p.act('X2', {'type': 'contest', 'from': r3(t - 0.1), 'to': r3(t + 0.8), 'face': 'O5'})
    p.mark('forced', t)
    p.lmove('X1', t + 0.3, [(1.4, 2.6)], 'shuffle', tag='boxes out')
    return reg(p, tail=0.35)


# ============================================================================================ 14. STAND AND WATCH (mistake)
def stand(pid, title):
    """post mismatch, but the other four stand and watch: the helpers sit in the lane (X3 behind O5, X4 in the middle);
    O2 forces a lob entry from the wing: X3 steals it"""
    p = SWPlay(pid, title, post_switch=dict(o1=(1.2, 9.3), x5=(1.1, 8.2), o5=(2.75, 2.3), x1=(3.3, 2.9), o2=(5.65, 6.05),
                                             x2=(5.1, 6.95), ball='O2', o3=(-4.4, 2.9), x3=(-1.6, 2.6), x4=(-1.9, 5.5)))
    p.hold_to(0.6)
    p.lmove('X3', 0.3, [(1.25, 2.4)], 'shuffle', tag='sits behind the post')
    p.lmove('X4', 0.35, [(-0.6, 4.3)], 'shuffle', tag='sits in the lane')
    p.lmove('X5', 0.4, [(1.45, 7.0)], 'shuffle', tag='sags')
    p.mark('watch', 0.3)
    t = 1.6
    p.hold_to(t)
    p.lmove('X3', t + 0.2, [(1.45, 2.55)], 'adjust', tag='reads the lob')
    c = p.steal('O2', 'X3', t, style='overhead', arc=3.0)   # V2 (C-031-2): 4.3 -> 3.0
    p.mark('stolen', c)
    return reg(p, end=c + 1.4)


# ============================================================================================ build
def build(only=None):
    L = [(switch, 'e2al31-switch', 'E2AL-031 the switch: contained, two mismatches'),
         (iso, 'e2al31-iso', 'E2AL-031 mismatch isolation: help loaded, contested'),
         (drive, 'e2al31-drive', 'E2AL-031 spaced mismatch: the big alone in space'),
         (slip, 'e2al31-slip', 'E2AL-031 slip against an early switch'),
         (lambda a, b: slip(a, b, bad=True), 'e2al31-slip-bad', 'E2AL-031 slip without reading (no switch)'),
         (ghost, 'e2al31-ghost', 'E2AL-031 ghost screen: both go to the ball'),
         (lambda a, b: ghost(a, b, read='stay'), 'e2al31-ghost-stay', 'E2AL-031 ghost screen: they stay home'),
         (seal, 'e2al31-seal', 'E2AL-031 seal after the switch, entry from the wing'),
         (lambda a, b: seal(a, b, bad=True), 'e2al31-entry-bad', 'E2AL-031 mistake: entry from the top'),
         (front_post, 'e2al31-front', 'E2AL-031 fronted post: swing, high-low'),
         (rescreen, 'e2al31-rescreen', 'E2AL-031 re-screen: late switch back, tag, corner'),
         (screen_mm, 'e2al31-screenmm', 'E2AL-031 screen the mismatch: the big switches onto a shooter'),
         (kick, 'e2al31-kick', 'E2AL-031 help on the post: kick out, extra pass'),
         (baseline, 'e2al31-baseline', 'E2AL-031 low man helps: baseline cut'),
         (scram, 'e2al31-scram', 'E2AL-031 scram switch: pass before he gets there'),
         (lambda a, b: scram(a, b, late=True), 'e2al31-scram-late', 'E2AL-031 mistake: too many dribbles, the scram erases it'),
         (double, 'e2al31-double', 'E2AL-031 post double: pass out on the catch'),
         (lambda a, b: double(a, b, force=True), 'e2al31-force', 'E2AL-031 mistake: forced shot into the double'),
         (stand, 'e2al31-stand', 'E2AL-031 mistake: four players watch, the entry is stolen'),
         (lambda a, b: slip(a, b, mirror=True), 'e2al31-g1', 'E2AL-031 game possession 1: early switch, slip'),
         (lambda a, b: seal(a, b, mirror=True), 'e2al31-g2', 'E2AL-031 game possession 2: switch, seal, angle, deep catch'),
         (lambda a, b: kick(a, b, mirror=True), 'e2al31-g3', 'E2AL-031 game possession 3: help on the mismatch, kick, swing')]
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
