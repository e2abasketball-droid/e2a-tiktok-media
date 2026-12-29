#!/usr/bin/env python3
"""E2A LEARN 009 - HELP DEFENSE & DEFENSIVE ROTATIONS: every play of the lesson (game speed; the edit remaps time).

Rotation system: learn/lib/helpkit.py (FIVE_OUT alignment, gap / help-side spots, middle vs baseline drive rules, rotate up,
X-out, closeouts). Pick and roll pieces: learn/lib/pnr.py (HIGH alignment, drop). Coach frame (sx right, y up from the
baseline, rim (0, 1.575)).

  python3 learn/episodes/E2AL-009/plays.py   -> template/tactical/plays/e2al9-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, ball_rules, flight  # noqa: E402
from helpkit import (OFF5, spots, setup, drive_baseline, drive_middle, trap_box, sink_fill, closeout, toward, chase, step_back, smooth_tracks)  # noqa: E402
import pnr  # noqa: E402

ALL = {}

# C-009-2 (audit 13 Dec, E2AL-009-S-HIGHPASS): a half-court kick-out does not fly to 4 m. Apex 3.2 m (half-court cap 3.4 m)
# and a flight time consistent with that apex (release 2.2 m, catch 1.6 m): ~1.02 s instead of ~1.3 s. The defense that
# reacts to the pass keeps the same margin at the catch: its reactions move earlier by the same amount (they read the
# passer's eyes), see kick().
G, APEX_HALF, APEX_CAP = 9.81, 3.2, 3.4


CHEST_FL = 0.90                                        # SYS-2: 0.90 s: rendered chest apex <= 2.4 m (0.93 gave 2.44 m)


def ballistic_fl(apex, rel=2.2, catch=1.6):
    return r3(math.sqrt(2 * (apex - rel) / G) + math.sqrt(2 * (apex - catch) / G))


def kick_saving(p, a, b, t, apex=APEX_HALF):
    pa, pb = p.pos(a, t), p.pos(b, t + 0.6)
    old = flight('overhead', math.hypot(pa[0] - pb[0], pa[1] - pb[1]))
    return r3(old - min(old, ballistic_fl(min(apex, APEX_CAP))))


def kick(p, a, b, t, apex=APEX_HALF, mark='kick', **kw):
    """overhead kick-out with a half-court apex. Returns (catch time, td): td = the time the defense reacts from, i.e. the
    release minus the flight time saved, so every defender arrives with the same margin as with the old 4.2 m lob."""
    apex = min(apex, APEX_CAP)
    pa, pb = p.pos(a, t), p.pos(b, t + 0.6)
    old = flight('overhead', math.hypot(pa[0] - pb[0], pa[1] - pb[1]))
    fl = min(old, ballistic_fl(apex))
    c = p.pass_(a, b, t, style='overhead', arc=apex, fl=fl, mark=mark, **kw)
    return c, r3(t - (old - fl))
PLAYS = os.path.join(HERE, '..', '..', '..', 'tactical', 'plays')


def reg(p, end=None, **meta):
    p.finish(end=end)
    if not hasattr(p, 'guard_log'):          # pnr.PnRPlay: man-to-man metadata for the validators
        _td = p.to_dict
        def to_dict():
            d = _td()
            for q in d['players']:
                if q['team'] == 'X':
                    q['guards'] = q['id'].replace('X', 'O')
            d['learnMeta'].update({'man': {f'X{i}': f'O{i}' for i in range(1, 6)}, 'guardLog': [], 'screens': []})
            return d
        p.to_dict = to_dict
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'calls': getattr(p, 'calls', []), **meta}
    d = p.to_dict()
    d['learnMeta'].setdefault('taught', []).extend(getattr(p, 'taught', []))
    keep = [e['player'] for e in d['ball'] if e['type'] == 'layup']
    raw = {k: list(v) for k, v in d['tracks'].items()}
    smooth_tracks(d, keep=keep)
    # V6: a layup shooter's DRIVE is smoothed too (no dribble-start jerk); his gather / take-off / finish stay untouched
    for pid, tc in getattr(p, 'presmooth', {}).items():
        sm = {'tracks': {pid: raw[pid]}}
        smooth_tracks(sm)
        S, Rw = sm['tracks'][pid], raw[pid]
        def _at(tr, t):
            for u, v in zip(tr, tr[1:]):
                if u[0] <= t <= v[0]:
                    f = (t - u[0]) / max(1e-9, v[0] - u[0])
                    return u[1] + (v[1] - u[1]) * f, u[2] + (v[2] - u[2]) * f
            return tr[-1][1], tr[-1][2]
        out = []
        for q in S:
            if q[0] >= tc - 1e-6:
                break
            w = min(1.0, max(0.0, (q[0] - (tc - 0.5)) / 0.5))
            w = w * w * (3 - 2 * w)                       # smoothstep crossfade smoothed -> raw over the last 0.5 s
            rx, ry = _at(Rw, q[0])
            out.append([q[0], round(q[1] * (1 - w) + rx * w, 4), round(q[2] * (1 - w) + ry * w, 4)])
        d['tracks'][pid] = out + [q for q in Rw if q[0] >= tc - 1e-6]
    ball_rules(d)                            # 2026-12-09 owner review: shared ball-handling rules (playkit)
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    return p


# ================================================================================================ chapter 2-3: the shell
def shell():
    """ball moves top -> right wing -> right corner -> right wing -> top -> left wing; all five jump while the ball is in the air"""
    p = setup('e2al9-shell', 'E2AL-009 shell: positions change with every pass', ball='O1', key='TOP')
    p.hold_to(1.0)
    seq = [('O1', 'O2', 'R_WING', 'X2'), ('O2', 'O5', 'R_CORNER', 'X5'), ('O5', 'O2', 'R_WING', 'X2'),
           ('O2', 'O1', 'TOP', 'X1'), ('O1', 'O3', 'L_WING', 'X3')]
    t = 1.0
    for i, (a, b, key, ob) in enumerate(seq):
        c = p.pass_(a, b, t, mark=f'p{i + 1}', min_hold=1.6)
        p.shift(p.marks[f'p{i + 1}'], key, onball=ob)
        p.mark('at_' + key + str(i + 1), c)
        t = c + 1.9
    return reg(p, end=t + 0.4)


def deny():
    """ball at the top: the two one-pass-away defenders deny (hand in the lane); O1 cannot swing, holds"""
    p = setup('e2al9-deny', 'E2AL-009 denial: one pass away, hand in the passing lane', ball='O1', key='TOP', deny=True)
    p.dribble('O1', 0.3, 2.2, [(0.35, 9.0)], 'walk')
    p.move('O2', 0.4, [(5.6, 6.9)], 'walk')
    p.move('X2', 0.5, [(4.7, 7.35)], 'adjust')
    return reg(p, end=3.4)


# ================================================================================================ chapter 1 / mistakes
def iso():
    """five isolated defenders: everyone glued to his man, nobody helps the baseline drive -> layup"""
    sp = {'X1': (0.0, 7.95), 'X2': (4.55, 5.95), 'X3': (-4.45, 6.05), 'X4': (-5.85, 1.75), 'X5': (5.75, 1.85)}
    p = setup('e2al9-iso', 'E2AL-009 isolated defenders: nobody helps, layup', key='R_WING')
    for k, v in sp.items():
        p.m[k].wp = [[0.0, v[0], v[1]]]
        p.m[k].pos = v
    p.hold_to(0.8)
    end = drive_baseline(p, path=((5.6, 5.3), (5.0, 3.6), (3.6, 2.4), (2.1, 1.85)), gap=1.0, lag=0.3)
    p.layup('O2', end, finish=(0.75, 1.4))
    p.claim(type='open', player='O2', at='gather', min=0.95, says='nobody helps: only the beaten defender, behind')
    return reg(p)


# ================================================================================================ chapter 6 + 1: baseline rotation
def baseline_rot(pid='e2al9-base-rot', title='E2AL-009 baseline drive: low man, sink and fill, kick-out, rotate up'):
    p = setup(pid, title)
    p.hold_to(0.8)
    end = p.dribble('O2', 0.8, 2.35, [(5.6, 5.3), (5.15, 3.55), (3.95, 2.5), (2.95, 2.15)], 'run', mark='drive')
    # V9: beaten, a drop step behind the drive and, as the low man commits, straight on to the top (no chase, no stop)
    e2 = p.move('X2', 0.95, [(4.5, 5.55), (3.8, 5.75), (2.7, 6.55), (1.25, 7.55)], 'sprint', vmax=5.4,
                tag='beaten defender: leaves the driver to the low man, heads for the top')
    p.move('X2', e2, [(0.1, 7.95)], 'adjust', tag='closeout: chop steps')
    p.mark('release', 0.95)
    taught(p, 'X2', 0.95, 6.0, 'rotation in transit: the beaten defender leaves the driver to the low man, heads for the top')
    trap_box(p, 1.05)
    p.guard('X4', 'O2', 2.0)
    sink_fill(p, 1.2)
    p.move('X5', 1.3, [(5.95, 2.0)], 'adjust', tag='stays home')
    t = r3(end + 0.2)
    c, td = kick(p, 'O2', 'O4', t)
    p.call(td, 'X3', 'GOT CORNER!')
    closeout(p, 'X3', td + 0.05, (-5.85, 1.75), chop=1.3)
    p.move('X1', td + 0.2, [(-4.35, 6.2)], 'run', tag='rotate up: takes the wing')
    p.call(td + 0.25, 'X1', 'GOT WING!')
    p.move('O2', t + 0.7, [(3.9, 2.9), (4.75, 4.35)], 'jog', tag='kicks and lifts out of the lane')
    p.move('X4', t + 0.75, [(2.5, 2.85), (3.3, 3.3), (3.8, 3.8)], 'shuffle', tag='helper stays with the driver, goal side')
    G = {'X2': 'O1', 'X1': 'O3', 'X4': 'O2', 'X5': 'O5'}
    new_low_man(p, td + 0.25, 'L_CORNER', G, via=BASE_VIA)
    for x, o in (('X3', 'O4'), ('X1', 'O3'), ('X2', 'O1')):
        p.guard(x, o, t + 0.3)
    t2 = r3(c + 1.1)
    c2 = p.pass_('O4', 'O3', t2, mark='swing')
    p.move('X3', t2 + 0.15, [(-4.6, 3.1)], 'shuffle', tag='jump to the ball')
    p.move('X1', max(t2 + 0.1, p.m['X1'].t + 0.02), [(-4.55, 5.85)], 'adjust', tag='on the ball')
    realign(p, t2 + 0.15, 'L_WING', G, ['X5'])
    realign(p, c2 + 0.3, 'L_WING', G, ['X4'])
    p.mark('rotated', c2)
    return reg(p, end=c2 + 1.3, help={'driver': 'O2', 'helper': 'X4', 'high': 'X3', 'beaten': 'X2', 'beaten_to': 'O1', 'kick_to': 'O4', 'baseline': True, 'variant': 'rotate up (X1 to the wing, beaten defender to the top)'})


# ================================================================================================ chapter 8: X-out
def closeouts(pid, title, ctrl):
    """after a drive: O2 holds at the right block (X4 on him), X3 low, O4 in the corner; kick-out and closeout"""
    s = spots('R_WING')
    s.update({'X4': (2.0, 2.85), 'X2': (3.6, 2.85), 'X3': (-1.75, 2.9), 'X1': (0.35, 5.5)})
    off = dict(OFF5)
    off['O2'] = (2.95, 2.15)
    p = setup(pid, title, off=off)
    for k, v in s.items():
        p.m[k].wp = [[0.0, v[0], v[1]]]
        p.m[k].pos = v
    p.man = {'X1': 'O1', 'X2': 'O2', 'X3': 'O3', 'X4': 'O2', 'X5': 'O5'}
    p.guard('X3', 'O4', 0.7); p.guard('X1', 'O3', 0.7); p.guard('X2', 'O1', 1.9)
    t = r3(0.6 + kick_saving(p, 'O2', 'O4', 0.6))   # C-009-2: shorter flight -> release later, same catch, same defense
    p.hold_to(t)
    c, td = kick(p, 'O2', 'O4', t)
    p.move('X1', 0.8, [(-4.35, 6.2)], 'run')
    p.move('X2', 0.8, [(0.1, 7.95)], 'sprint', vmax=5.6)
    G = {'X5': 'O5'}
    if ctrl:
        new_low_man(p, td + 0.25, 'L_CORNER', G, via=BASE_VIA)
        closeout(p, 'X3', 0.65, (-5.85, 1.75), chop=1.4)
        p.act('X3', {'type': 'closeout', 'face': 'O4', 'from': r3(c - 0.2), 'to': r3(c + 1.2)})
        t2 = r3(c + 1.25)
        p.mark('fake', c + 0.35)
        c2 = p.pass_('O4', 'O3', t2, mark='swing')
        p.move('X3', t2 + 0.12, [(-4.6, 3.1)], 'shuffle', tag='jump to the ball')
        p.move('X1', max(t2, p.m['X1'].t + 0.02), [(-4.55, 5.85)], 'adjust')
        realign(p, t2 + 0.15, 'L_WING', G, ['X5'])
        return reg(p, end=c2 + 1.3)
    # V9 (owner 28 Dec): the consequence must be obvious: out of control -> beaten -> the 45-degree defender (X1, on the left
    # wing) does NOT help -> free lane -> layup, made. No late recovery to stop it.
    closeout(p, 'X3', 0.65, (-6.15, 2.35), ctrl=False)
    p.mark('fake', c + 0.2)
    end = p.dribble('O4', c + 0.35, c + 1.55, [(-6.2, 1.05), (-4.9, 1.1), (-3.4, 1.6), (-2.2, 1.95)], 'run', mark='drive')
    p.move('X3', max(c + 0.7, p.m['X3'].t + 0.02), [(-5.6, 1.85), (-4.4, 1.95)], 'run', tag='beaten, turns and chases')
    p.move('X1', max(c + 0.5, p.m['X1'].t + 0.02), [(-4.5, 6.0)], 'adjust', tag='45-degree defender stays on his shooter: no help')
    taught(p, 'X1', c + 0.5, 99.0, 'taught mistake: nobody helps after the uncontrolled closeout')
    taught(p, 'X3', 0.65, 99.0, 'taught mistake: uncontrolled closeout, beaten')
    p.move('X5', c + 0.6, [(3.9, 1.05), (2.4, 1.35)], 'run', tag='far corner defender: late to the help spot')
    taught(p, 'X5', c + 0.6, 99.0, 'late: the drive is already at the rim')
    p.layup('O4', end, finish=(-0.75, 1.4))
    p.claim(type='open', player='O4', at='gather', min=1.2, says='uncontrolled closeout, no help: free lane, layup')
    return reg(p, help_wrong='closeout')


# ================================================================================================ chapter 10 mistakes
def corner_help():
    """baseline drive; the ball-side corner defender helps off the shooter -> kick to the corner"""
    p = setup('e2al9-m-cornerhelp', 'E2AL-009 mistake: helping off a dangerous shooter')
    p.hold_to(0.8)
    end = drive_baseline(p)
    p.move('X5', 1.05, [(3.6, 1.0)], 'run', tag='helps off the corner')
    p.move('X4', 1.2, [(-0.7, 2.3)], 'shuffle')
    t = r3(end + 0.15)
    c = p.pass_('O2', 'O5', t, mark='kick')
    p.move('X5', t + 0.45, [(5.6, 1.05)], 'run', tag='late')
    p.shot('O5', r3(c + 0.4), three=True)
    p.claim(type='open', player='O5', at='shot', min=1.4, says='helped off the corner shooter')
    return reg(p)


def static():
    """ball reversal O2 -> O1 -> O3; the right side stays where it was, nobody jumps; O3 drives baseline for a layup"""
    p = setup('e2al9-m-static', 'E2AL-009 mistake: static weak side, empty help')
    p.hold_to(0.7)
    c = p.pass_('O2', 'O1', 0.7, mark='p1')
    p.move('X1', 0.85, [(0.0, 7.95)], 'shuffle')
    c2 = p.pass_('O1', 'O3', c + 1.0, mark='p2')
    closeout(p, 'X3', c + 1.1, (-4.6, 5.95), chop=1.0)
    p.move('X1', c + 1.15, [(-0.5, 8.1)], 'adjust')
    p.move('X4', c + 1.2, [(-5.6, 1.85)], 'adjust', tag='stays in the corner')
    T3 = r3(p.m['X3'].t + 0.15)
    p.hold_to(T3)
    end = p.dribble('O3', T3, T3 + 1.5, [(-5.6, 5.3), (-4.9, 3.4), (-3.4, 2.3), (-2.2, 1.85)], 'run', mark='drive')
    chase(p, 'X3', 'O3', T3 + 0.12, end + 0.2, gap=0.5, lag=0.3, side=0.95, blend=1.6)
    p.layup('O3', end, finish=(-0.75, 1.4))
    p.claim(type='open', player='O3', at='gather', min=1.0, says='static weak side: nobody in help')
    return reg(p)


# ================================================================================================ chapter 5 / 11: pick and roll
def pnr_tag(pid='e2al9-pnr-tag', title='E2AL-009 pick and roll: drop, the low man tags the roller, weak side sinks', extra=False):
    G = pnr.T_GO
    p = pnr.setup(pid, title, pnr.HIGH, 'drop', 'tag')
    p.move('X5', 0.45, [(0.85, 6.5)], 'shuffle', dur=r3(pnr.T_SET + 0.1 - 0.45), tag='drop')
    p.screen('O5', pnr.T_SET, G + 0.55, 'X1')
    p.act('X1', {'type': 'bump', 'from': r3(G - 0.05), 'to': r3(G + 0.3), 'face': 'O5'})
    p.dribble('O1', G, G + 1.85, [(0.6, 9.7), (1.6, 9.05), (2.45, 7.75), (2.85, 6.85)], 'run', mark='drive')
    p.move('X1', G + 0.3, [(-0.15, 9.35), (0.85, 9.55), (1.75, 8.6), (2.2, 7.95)], 'run', tag='over the top')
    p.move('O5', G + 0.5, [(0.3, 7.5), (0.2, 5.5), (0.1, 3.35)], 'run', tag='roll')
    p.move('X5', G + 0.45, [(1.35, 5.65)], 'shuffle', tag='contain')
    p.move('X3', G + 0.35, [(-0.9, 3.25)], 'run', tag='low man tags the roller')
    p.mark('tag', G + 0.35)
    p.move('X4', G + 0.4, [(-3.75, 4.6)], 'shuffle', tag='sinks: splits wing and corner')
    p.move('X2', G + 0.45, [(4.75, 2.6)], 'adjust')
    p.move('O4', G + 0.9, [(-3.3, 8.75)], 'jog', tag='lift')
    t = r3(p.m['O1'].t + 0.25)
    c = p.pass_('O1', 'O4', t, mark='p_out')
    closeout(p, 'X4', t + 0.1, (-3.05, 7.85), chop=1.1)
    p.move('X5', max(t + 0.2, p.m['X5'].t + 0.02), [(0.75, 4.05)], 'run', tag='back to the roller')
    # C-009-1 (audit 13 Dec, 3 seconds): the roller does not park in the lane: after the kick-out he flashes to the high
    # post (y >= 5.95) before 2.8 s in the lane; his defender goes with him. The passes do not move.
    p.move('O5', max(t + 0.3, p.m['O5'].t + 0.05), [(-0.55, 4.6), (-0.3, 6.35)], 'jog', tag='roller flashes high: out of the lane')
    p.move('X5', p.m['X5'].t + 0.25, [(0.3, 5.35)], 'shuffle', tag='goes with the roller')
    p.move('X3', max(t + 0.3, p.m['X3'].t + 0.02), [(-3.6, 2.7)], 'run', tag='back toward his man')
    p.move('X1', max(t + 0.1, p.m['X1'].t + 0.02), [(2.45, 7.55)], 'adjust')
    if not extra:
        return reg(p, end=c + 1.6)
    # V10 (owner 29 Dec, possession 3): ball to the left wing -> the far (right) corner's defender becomes the LOW MAN; the
    # right-side 45 defender sinks a little. Ball to the left corner -> low man drops to the rim line, the far 45 defender
    # is in help position too, but higher / less deep than the low man.
    p.move('X2', t + 0.15, [(3.6, 2.45), (1.0, 2.5)], 'run', tag='new low man: far corner leaves the corner, help spot (ball on the wing)')
    p.mark('newlow', t + 0.15)
    taught(p, 'X2', t + 0.15, p.m['X2'].t + 0.3, 'new low man: the far corner defender takes the help spot')
    p.move('X1', max(t + 0.45, p.m['X1'].t + 0.02), [(2.05, 6.7)], 'shuffle', tag='far 45: sinks toward help (ball on the wing)')
    t2 = r3(c + 1.15)
    c2 = p.pass_('O4', 'O3', t2, mark='extra', fl=CHEST_FL)  # SYS-2: chest pass apex <= 2.4 m in V3.3 (was 2.57 m)
    closeout(p, 'X3', t2 + 0.05, (-5.85, 2.0), chop=1.1)
    p.move('X4', t2 + 0.15, [(-2.9, 6.5)], 'shuffle', tag='jump to the ball')
    p.move('X2', max(t2 + 0.1, p.m['X2'].t + 0.02), [(0.6, 2.25)], 'adjust', tag='low man: rim line (ball in the corner)')
    p.move('X1', max(t2 + 0.15, p.m['X1'].t + 0.02), [(1.35, 5.05)], 'shuffle', tag='far 45: help position, higher than the low man')
    p.mark('contest', c2 + 0.75)
    return reg(p, end=c2 + 1.8)


# ================================================================================================ chapter 11 possessions

# ================================================================================================ V6 (owner tactical review 20 Dec)
# ONE help system for the whole lesson (owner 20 Dec 2026):
#   - the MAIN help that stops a penetration is the LOW MAN's; he reads the drive early and meets it BEFORE the restricted area
#   - the defender nearest the ball (the gap defender) only STUNTS: one step in, then straight back. He never leaves the
#     closest pass, the quickest one to punish
#   - after the low man's help the others rotate: the high (weak-side) defender drops to the low man's man / the corner,
#     the BEATEN defender recovers to the open wing (attacker 3), the helper STAYS with the driver he stopped (no second
#     effort). Variant (three players, with X1): rotate up, X1 takes the wing and the beaten defender sprints to the top
#     (baseline_rot, the 4:21 reference scene).
MID_PATH = ((4.7, 6.95), (3.8, 6.25), (2.95, 5.05), (2.3, 4.3))      # right wing -> middle, picked up at the edge of the paint
LOW_MEET_MID = (1.35, 3.4)                                         # low man: between the driver and the rim, 3.6 m from the rim
WING_O3 = (-4.55, 5.95)                                            # closeout spot on the left wing (O3)
CORNER_O4 = (-5.85, 1.75)
BEATEN_BASE = [(4.8, 5.2), (4.35, 4.6), (3.4, 4.4), (2.2, 4.6), (1.0, 4.95)]   # V9 baseline drive: drop step behind the drive, then around the helper
WING_B_O3, WING_B_X3 = (-4.8, 7.3), (-4.6, 6.35)                    # V9 case B: lifted wing and its closeout spot


# ------------------------------------------------------------------------------------------------ V9 (owner review 28 Dec)
# 1. the beaten defender (#10 = X2) chases the driver ONLY until the help is committed, then leaves him to the helper and runs
#    straight toward the weak side, reading the passer; on the release he takes the outside threat his teammate does not take:
#    pass to the CORNER -> the high/outside helper takes the corner, X2 the wing (case A); pass to the WING -> the helper takes
#    the wing, X2 sprints to the corner (case B).
# 2. NEW LOW MAN: when the ball goes to the far side, the far corner's defender leaves the corner and becomes the low man
#    (help spot, one foot in the paint); the others re-set their help spots by ball location (five-out table, helpkit.spots).
READ_SPOT = (-0.35, 5.25)          # weak-side read spot: on the way to both the wing and the corner


def realign(p, t, key, guard, only, tag=None, via=()):
    """help spots for the ball at `key`, by the attacker each defender guards NOW (guard: defender -> attacker)"""
    sp, ends = spots(key), {}
    for x in only:
        tgt = sp['X' + guard[x][1]]
        cur = p.pos(x, max(t, p.m[x].t))
        L = math.hypot(tgt[0] - cur[0], tgt[1] - cur[1])
        if L < 0.15:
            continue
        k = 'adjust' if L < 0.8 else ('shuffle' if L < 2.4 else 'run')
        ends[x] = p.move(x, max(t, p.m[x].t + 0.02), list(via) + [tgt], 'run' if via else k, tag=tag or f'help spot, ball {key}')
    return ends


BASE_VIA = [(3.9, 1.05), (2.0, 1.25)]     # from the right corner under a driver who stands at the right block


def new_low_man(p, t, key, guard, x='X5', via=()):
    """the far corner's defender becomes the low man as the ball swings to the other side"""
    e = realign(p, t, key, guard, [x], tag='new low man: leaves the far corner, help spot', via=via)
    p.mark('newlow', t)
    p.call(t + 0.15, x, 'LOW MAN!')
    taught(p, x, t, e.get(x, t) + 0.3, 'new low man: the far corner defender takes the help spot')
    return e


def release_early(p, x, t, via=(), step=True):
    """the beaten defender leaves the driver as soon as the help is committed: around the helper to the weak-side read spot"""
    a = p.pos(x, t)
    e = p.move(x, max(t, p.m[x].t + 0.02), ([(a[0] - 0.45, a[1] + 0.55)] if step else []) + list(via) + [READ_SPOT], 'sprint', vmax=5.4,
               tag='beaten defender: help is committed, leaves the driver, reads the pass')
    p.mark('release', t)
    taught(p, x, t, e, 'rotation in transit: the beaten defender reads the pass')
    return e


def beaten_rotation(p, x, t, via, target, call, t_call):
    """V9: ONE continuous run, no stop: the beaten defender leaves the driver at t (help committed), runs around the helper
    toward the weak side and bends to the open threat the helper does not take; chop steps for the last 1.3 m"""
    a = p.pos(x, max(t, p.m[x].t))
    last = via[-1] if via else a
    e = p.move(x, max(t, p.m[x].t + 0.02), list(via) + [toward(target, last, 1.3)], 'sprint', vmax=5.5,
               tag='beaten defender: leaves the driver to the helper, reads the pass, takes the open threat')
    p.mark('release', t)
    e2 = p.move(x, e, [target], 'adjust', tag='closeout: chop steps')
    p.call(t_call, x, call)
    taught(p, x, t, e, 'rotation in transit: the beaten defender leaves the driver and takes the open threat')
    return e2


def take_open(p, x, target, t, call):
    """from the read spot straight to the open threat, chop steps for the last 1.3 m"""
    a = p.pos(x, max(t, p.m[x].t))
    e = p.move(x, max(t, p.m[x].t + 0.02), [toward(target, a, 1.3)], 'sprint', vmax=5.6, tag='recovers to the open threat')
    p.move(x, e, [target], 'adjust', tag='closeout: chop steps')
    p.call(t + 0.2, x, call)
    taught(p, x, t, e, 'rotation in transit: the beaten defender takes the open threat')
    return e


def taught(p, x, t0, t1, why):
    if not hasattr(p, 'taught'):
        p.taught = []
    p.taught.append({'x': x, 't0': r3(t0), 't1': r3(t1), 'why': why})


def stunt(p, x, t, step=(1.9, 6.75), back=(0.9, 7.85), dt=0.5):
    """the nearest defender shows help (one step toward the driver) and is straight back on his man"""
    p.move(x, t, [step], 'shuffle', tag='stunt: one step in')
    p.mark('stunt', t)
    e = p.move(x, t + dt, [back], 'shuffle', tag='stunt: back to his man')
    p.mark('stunt_back', t + dt)
    return e


def mid_low(p, T, swing=True):
    """middle drive at T: X1 stunts and recovers, the LOW MAN X4 steps up and stops the ball at the edge of the paint, the high
    defender X3 drops to the low man's man; the beaten X2 leaves the driver AS SOON AS the help is committed (V9) and reads the
    pass from the weak side; kick-out to the corner: X3 closes out, X2 takes the open wing, X4 stays with the driver; the far
    corner's defender X5 becomes the new low man. Returns the end time."""
    end = p.dribble('O2', T, T + 1.35, list(MID_PATH), 'run', mark='drive')
    tc = T + 0.65                                                      # the low man has stepped up and called it: help committed
    stunt(p, 'X1', T + 0.2)
    p.move('X4', T + 0.1, [LOW_MEET_MID], 'run', tag='low man: steps up early, stops the ball before the restricted area')
    p.mark('lowman', T + 0.1)
    p.call(T + 0.15, 'X4', 'BALL!')
    p.guard('X4', 'O2', T + 1.2)
    p.move('X3', T + 0.4, [(-3.3, 3.6)], 'run', tag="high defender drops to the low man's man")
    p.mark('drop', T + 0.4)
    p.call(T + 0.5, 'X3', 'GOT BOTTOM!')
    p.move('X5', T + 0.5, [(5.95, 2.0)], 'adjust', tag='ball-side corner stays home')
    chase(p, 'X2', 'O2', T + 0.25, tc, gap=1.0, lag=0.3, side=0.85)    # V9: trails only until the low man has committed
    t = r3(end + 0.2)
    c, td = kick(p, 'O2', 'O4', t, apex=APEX_CAP)
    p.mark('rotate', td)
    closeout(p, 'X3', td + 0.05, CORNER_O4, chop=1.3)
    p.guard('X3', 'O4', td)
    a2 = p.pos('X2', tc)
    beaten_rotation(p, 'X2', tc + 0.02, [(a2[0] - 0.45, a2[1] + 0.55), (1.5, 5.95), (-0.6, 5.55)], WING_O3, 'GOT WING!', td + 0.25)
    p.guard('X2', 'O3', td + 1.0)
    # the driver kicks and gets out of the lane (3 s); the low man stays with him
    p.move('O2', t + 0.75, [(3.35, 4.85), (4.35, 5.8)], 'jog', tag='kicks and lifts out of the lane')
    p.move('X4', t + 0.95, [(2.5, 3.95), (3.45, 4.95)], 'shuffle', tag='helper stays with the driver he stopped')
    p.mark('stays', t + 0.95)
    G = {'X1': 'O1', 'X4': 'O2', 'X5': 'O5'}
    new_low_man(p, td + 0.2, 'L_CORNER', G)
    realign(p, td + 0.35, 'L_CORNER', G, ['X1'])
    if not swing:
        return r3(c + 1.5)
    t2 = r3(c + 1.15)
    c2 = p.pass_('O4', 'O3', t2, mark='swing')
    p.move('X3', t2 + 0.15, [(-4.6, 3.1)], 'shuffle', tag='jump to the ball')
    realign(p, t2 + 0.15, 'L_WING', G, ['X1', 'X5', 'X4'])
    p.mark('covered', c2)
    return r3(c2 + 1.3)


def mid_low_play(pid='e2al9-mid-low', title='E2AL-009 middle drive: stunt and recover, the low man stops the ball, drop, X-out rotation'):
    p = setup(pid, title)
    p.hold_to(0.8)
    end = mid_low(p, 0.8)
    return reg(p, end=end, help={'driver': 'O2', 'helper': 'X4', 'stunter': 'X1', 'stunter_man': 'O1', 'high': 'X3', 'beaten': 'X2',
                                 'kick_to': 'O4', 'wing': 'O3'})


def mid_late():
    """incorrect: X1 stunts correctly, but the low man waits under the basket; the driver reaches the restricted area"""
    p = setup('e2al9-mid-late', 'E2AL-009 help too late: the low man waits under the basket, layup')
    p.hold_to(0.8)
    end = p.dribble('O2', 0.8, 2.4, [(4.85, 6.95), (3.85, 6.35), (2.85, 5.1), (2.05, 3.95), (1.6, 3.3)], 'run', mark='drive')
    chase(p, 'X2', 'O2', 1.05, end + 0.4, gap=1.4, lag=0.3, side=0.85)
    stunt(p, 'X1', 1.0)
    p.move('X4', 1.0, [(-0.8, 2.0)], 'adjust', tag='low man waits under the basket')
    p.move('X4', 2.1, [(-0.1, 2.3)], 'run', tag='reacts too late')
    p.mark('late', 2.1)
    taught(p, 'X4', 1.0, 9.0, 'taught mistake: the low man waits under the basket, late help')
    taught(p, 'X2', 1.0, 9.0, 'beaten defender, behind the drive')
    p.layup('O2', end, finish=(0.6, 1.5))
    p.presmooth = {'O2': r3(end - 0.2)}
    p.claim(type='open', player='O2', at='gather', min=1.0, says='the low man reacts too late: the driver is at the rim')
    return reg(p, help_wrong='late')


def mid_stunt():
    """the stunt alone: X1 one step in and back, the driver hesitates, X2 recovers in front, reset"""
    p = setup('e2al9-mid-stunt', 'E2AL-009 middle drive: stunt and recover')
    p.hold_to(0.8)
    p.dribble('O2', 0.8, 1.75, [(4.3, 6.9), (3.65, 6.05)], 'run', mark='drive')
    p.move('X2', 1.05, [(4.1, 5.45), (3.05, 5.35)], 'run', tag='recovers in front')
    stunt(p, 'X1', 1.0, step=(2.35, 6.25), back=(1.25, 7.45), dt=0.75)
    p.move('X4', 1.05, [(-0.75, 2.7)], 'shuffle', tag='low man reads the drive, ready')
    p.dribble('O2', 2.0, 2.9, [(4.75, 6.6)], 'jog', mark='retreat')
    p.move('X2', 2.15, [(4.15, 5.85)], 'shuffle')
    p.move('X4', 2.3, [(-0.95, 2.55)], 'shuffle')
    t = r3(p.m['O2'].t + 0.3)
    c = p.pass_('O2', 'O1', t, mark='back')
    p.shift(t, 'TOP', onball='X1', skip=('X2',))
    p.move('X2', t + 0.15, [(3.75, 6.05)], 'shuffle')
    return reg(p, end=c + 1.4)


def mid_early():
    """incorrect: the nearest defender leaves the closest pass too early -> open three"""
    p = setup('e2al9-mid-early', 'E2AL-009 the nearest defender leaves the closest pass too early: open three')
    p.hold_to(0.95)
    p.move('X1', 0.35, [(2.45, 5.95)], 'run', tag='leaves the closest pass too early')
    p.move('O2', 0.4, [(5.35, 6.4)], 'adjust', tag='jab')
    c = p.pass_('O2', 'O1', 0.95, mark='kick')
    closeout(p, 'X1', 1.15, (0.35, 8.0), ctrl=False)
    p.shot('O1', r3(c + 0.45), three=True)
    p.claim(type='open', player='O1', at='shot', min=1.6, says='help too early: the pass beats it')
    return reg(p)


def no_stunt():
    """incorrect (MISTAKE: STUNT): the nearest defender helps all the way and stays in the paint -> the closest pass is open"""
    p = setup('e2al9-m-norecover', 'E2AL-009 mistake: full help by the nearest defender, he stays instead of stunting')
    p.hold_to(0.8)
    end = drive_middle(p)
    p.move('X1', 1.0, [(1.8, 4.6)], 'run', tag='full help instead of a stunt')
    p.mark('help', 1.0)
    p.move('X4', 1.2, [(-0.6, 2.45)], 'shuffle', tag='low man')
    p.move('X3', 1.25, [(-0.95, 4.65)], 'shuffle', tag='weak side sinks')
    p.move('X5', 1.3, [(5.25, 2.55)], 'adjust', tag='stays home')
    t = r3(end + 0.2)
    c = p.pass_('O2', 'O1', t, mark='kick')
    p.move('X2', t - 0.05, [(3.6, 4.3), (2.35, 3.8)], 'shuffle', tag='recovers to his man')
    p.move('X1', t + 0.6, [(1.55, 4.9)], 'adjust', tag='stays in the paint')
    p.shot('O1', r3(c + 0.5), three=True)
    p.claim(type='open', player='O1', at='shot', min=3.0, says='the nearest defender stayed: the closest pass is open')
    return reg(p)


# ------------------------------------------------------------------------------------------------ X-out (owner rule)
def xout_core(p, T, mode='ok', case='A'):
    """baseline drive at T. The low man X4 meets it and STAYS with the driver; the high defender X3 drops to the corner;
    the beaten X2 recovers to the open wing (O3); X1 stays home on his shooter.
    mode 'double': incorrect - X4 helps, then runs out to the wing too while X2 stands and watches -> open wing
    mode 'both'  : incorrect - X3 and X4 both take the corner -> open wing"""
    end = p.dribble('O2', T, T + 1.55, [(5.6, 5.3), (5.15, 3.55), (3.95, 2.5), (2.95, 2.15)], 'run', mark='drive')
    # the beaten defender trails on the hip only until the low man has stopped the ball, then he is free to rotate
    # V9: in the correct rotation he trails only until the low man has committed (trap the box at T + 0.25), then he goes
    if mode != 'ok':
        chase(p, 'X2', 'O2', T + 0.2, end + 0.5, gap=0.7, lag=0.3, side=0.0)
    trap_box(p, T + 0.25)
    p.guard('X4', 'O2', T + 1.2)
    p.move('X3', T + 0.4, [(-3.05, 4.9)], 'shuffle', tag='high defender drops: between wing and corner')
    p.move('X1', T + 0.45, [(0.9, 7.05)], 'adjust', tag='stays home on his shooter')
    p.move('X5', T + 0.5, [(5.95, 2.0)], 'adjust', tag='stays home')
    t = r3(end + 0.2)
    G = {'X1': 'O1', 'X4': 'O2', 'X5': 'O5'}
    if mode == 'ok':
        tgt = 'O4' if case == 'A' else 'O3'
        if case == 'B':     # the wing lifts as the drive goes baseline; the driver pivots away from the helper: kick-out lane open
            p.move('O3', T + 0.6, [WING_B_O3], 'jog', tag='lifts: opens the kick-out lane')
            step_back(p, 'O2', end + 0.02, to=(3.55, 2.95))
            t = r3(end + 0.45)
        c, td = kick(p, 'O2', tgt, t)
        p.mark('rotate', td)
        if case == 'A':     # pass to the corner: the helper takes the corner, the beaten defender the wing
            p.call(td - 0.3, 'X3', 'GOT CORNER!')
            closeout(p, 'X3', td + 0.05, CORNER_O4, chop=1.3)
            beaten_rotation(p, 'X2', T + 0.15, BEATEN_BASE + [(-0.9, 5.3)], WING_O3, 'GOT WING!', td + 0.25)
            p.guard('X3', 'O4', td + 0.3)
            p.guard('X2', 'O3', td + 1.2)
        else:               # pass to the wing: the helper takes the wing, the beaten defender sprints to the corner
            p.call(td - 0.3, 'X3', 'GOT WING!')
            closeout(p, 'X3', td + 0.05, WING_B_X3, chop=1.3)
            beaten_rotation(p, 'X2', T + 0.15, BEATEN_BASE[:-1] + [(0.9, 4.5), (-1.6, 3.9)], CORNER_O4, 'GOT CORNER!', td + 0.25)
            p.guard('X3', 'O3', td + 0.3)
            p.guard('X2', 'O4', td + 1.2)
        # the driver kicks and lifts out of the lane; the helper stays with him
        p.move('O2', t + 0.7, [(3.9, 2.9), (4.75, 4.35)], 'jog', tag='kicks and lifts out of the lane')
        p.move('X4', t + 0.75, [(2.5, 2.85), (3.3, 3.3), (3.8, 3.8)], 'shuffle', tag='helper stays with the driver, goal side')
        p.mark('stays', td + 0.4)
        new_low_man(p, td + 0.2, 'L_CORNER' if case == 'A' else 'L_WING', G, via=BASE_VIA)
        realign(p, td + 0.35, 'L_CORNER' if case == 'A' else 'L_WING', G, ['X1'])
        if case == 'B':
            return r3(c + 2.2)
        t2 = r3(c + 1.35)
        c2 = p.pass_('O4', 'O3', t2, mark='swing')
        p.move('X3', t2 + 0.15, [(-4.6, 3.1)], 'shuffle', tag='jump to the ball')
        realign(p, t2 + 0.15, 'L_WING', G, ['X1', 'X5'])
        realign(p, c2 + 0.3, 'L_WING', G, ['X4'])
        p.mark('covered', c2)
        return r3(c2 + 1.4)
    c, td = kick(p, 'O2', 'O4', t)
    if mode == 'double':
        closeout(p, 'X3', td + 0.05, CORNER_O4, chop=1.3)
        p.move('X4', c + 0.45, [(1.2, 3.9), (-2.0, 5.3), (-4.3, 5.85)], 'run', tag='second effort: also runs out to the wing')
        p.move('X2', td + 0.3, [(3.8, 2.95)], 'adjust', tag='beaten defender stands and watches')
        taught(p, 'X4', c + 0.4, 99.0, 'taught mistake: second effort, the helper leaves the driver')
        taught(p, 'X2', td, 99.0, 'taught mistake: the beaten defender stands and watches')
        p.mark('double', c + 0.45)
        new_low_man(p, td + 0.2, 'L_CORNER', G, via=BASE_VIA)
        p.guard('X3', 'O4', td + 0.3)
        t2 = r3(c + 1.0)
        c2 = p.pass_('O4', 'O3', t2, mark='swing')
        p.shot('O3', r3(c2 + 0.3), three=True)
        p.claim(type='open', player='O3', at='shot', min=1.8, says='two efforts from the low man, none from the beaten defender: open wing')
        return None
    # both
    closeout(p, 'X3', td + 0.05, CORNER_O4, chop=1.3)
    p.move('X4', td + 0.3, [(-4.4, 2.75)], 'sprint', vmax=5.6, tag='also runs to the corner')
    new_low_man(p, td + 0.2, 'L_CORNER', G, via=BASE_VIA)
    p.move('X2', td + 0.55, [(2.45, 3.25), (2.0, 2.6)], 'shuffle')
    p.guard('X4', 'O4', td + 1.5)
    p.guard('X3', 'O4', td + 0.3)
    t2 = r3(c + 0.9)
    c2 = p.pass_('O4', 'O3', t2, mark='swing')
    p.shot('O3', r3(c2 + 0.5), three=True)
    p.claim(type='open', player='O3', at='shot', min=3.0, says='both took the corner: the wing is open')
    return None


XOUT_HELP = {'driver': 'O2', 'helper': 'X4', 'high': 'X3', 'beaten': 'X2', 'kick_to': 'O4', 'wing': 'O3', 'baseline': True}


def xout(pid='e2al9-xout', title='E2AL-009 X-out: low man stops and stays, high defender to the corner, beaten defender to the wing', mode='ok', case='A'):
    p = setup(pid, title)
    p.hold_to(0.8)
    end = xout_core(p, 0.8, mode, case)
    if mode == 'ok' and case == 'B':
        return reg(p, end=end, help=dict(XOUT_HELP, kick_to='O3', wing='O4', case='B'))
    if mode == 'ok':
        return reg(p, end=end, help=XOUT_HELP)
    return reg(p, help_wrong=mode)


# ------------------------------------------------------------------------------------------------ chapter 10 mistakes
def ballwatch(pid, title, sees):
    """ball on the right wing; the left corner makes a LONG baseline cut (jab up, then the whole baseline) behind the low man.
    V6 (owner 20 Dec, 4:53): longer cut, the pass leaves when the cutter is committed, caught in stride ahead of the rim."""
    p = setup(pid, title)
    p.m['X2'].wp, p.m['X2'].pos = [[0.0, 5.35, 5.65]], (5.35, 5.65)
    p.hold_to(0.7)
    p.move('O4', 0.3, [(-6.55, 2.75)], 'jog', tag='jab up: sets the cut')
    if sees:
        e = p.move('O4', p.m['O4'].t + 0.05, [(-5.3, 1.0), (-3.6, 0.8)], 'cut', tag='baseline cut')
        p.move('X4', 1.05, [(-2.55, 1.2)], 'shuffle', tag='sees the cut, steps in')
        p.call(1.0, 'X4', 'CUTTER!')
        p.dribble('O2', 0.7, 2.7, [(5.45, 6.75)], 'walk')
        p.move('O4', e + 0.15, [(-4.6, 1.25), (-6.4, 1.45)], 'jog', tag='back out')
        p.move('X4', e + 0.5, [(-1.0, 2.5)], 'shuffle')
        return reg(p, end=4.9)
    # V9 (owner 28 Dec, Mistake 2): the cutter COMPLETES the baseline cut to the right block (ball side, behind the ball-watching
    # low man) and only then receives: a short bounce pass down the ball side from the wing, caught facing the rim, layup.
    e = p.move('O4', p.m['O4'].t + 0.05, [(-6.05, 1.55), (-4.8, 0.85), (-2.8, 0.72), (-0.9, 0.8), (0.75, 1.2), (1.75, 1.85)], 'cut', vmax=5.0,
               tag='long baseline cut to the right block')
    p.move('X4', 1.0, [(-0.75, 2.75)], 'adjust', tag='eyes only on the ball')
    taught(p, 'X4', 1.0, 99.0, 'taught mistake: ball-watching, the cutter goes behind him')
    d = math.hypot(p.pos('O2', e)[0] - 1.75, p.pos('O2', e)[1] - 1.85)
    from playkit import flight as _fl
    fl = _fl('bounce', d)
    c = p.pass_('O2', 'O4', r3(e - fl + 0.05), style='bounce', fl=fl, mark='cutpass')
    p.layup('O4', c, finish=(0.6, 1.4))
    p.claim(type='open', player='O4', at='cutpass_c', min=1.2, says='ball-watching: the cutter is free at the right block')
    return reg(p)


def drift(pid, title, sees):
    """ball at the top drives left; the gap defender X3 stunts. Incorrect: his eyes stay on the ball, his man drifts to the
    deep wing behind him -> kick-out three. Correct: he stunts with both in view, slides with the drift, closeout under control."""
    p = setup(pid, title, ball='O1', key='TOP')
    p.hold_to(0.8)
    end = p.dribble('O1', 0.8, 2.0, [(-0.75, 8.6), (-1.75, 7.6), (-2.2, 6.85)], 'run', mark='drive')
    chase(p, 'X1', 'O1', 0.95, end + 0.3, gap=0.6, lag=0.25, side=0.7)
    p.move('X3', 1.0, [(-2.85, 6.15)], 'shuffle', tag='gap: stunt')
    p.mark('stunt', 1.0)
    p.move('O3', 1.15, [(-5.9, 5.4), (-6.45, 4.35)], 'jog', tag='drifts behind his defender')
    p.move('X4', 1.2, [(-2.0, 2.6)], 'adjust', tag='low man ready')
    t = r3(end + 0.2)
    if sees:
        p.move('X3', 1.55, [(-4.6, 5.0), (-5.35, 4.45)], 'shuffle', tag='sees the drift, slides with him')
        c = p.pass_('O1', 'O3', t, mark='kick')
        p.move('X3', c - 0.05, [(-5.75, 4.3)], 'adjust', tag='closeout under control')
        p.act('X3', {'type': 'closeout', 'face': 'O3', 'from': r3(c - 0.1), 'to': r3(c + 1.0)})
        p.dribble('O3', c + 0.7, c + 1.7, [(-5.95, 5.55)], 'walk', mark='reset')
        return reg(p, end=p.m['O3'].t + 0.6)
    p.move('X3', 1.6, [(-2.75, 6.0)], 'adjust', tag='eyes only on the ball: loses his man')
    c = p.pass_('O1', 'O3', t, mark='kick')
    closeout(p, 'X3', t + 0.4, (-5.6, 4.75), ctrl=False)
    p.shot('O3', r3(c + 0.45), three=True)
    p.claim(type='open', player='O3', at='shot', min=2.0, says='lost his man: open three')
    return reg(p)


def corner_drive(pid, title, call):
    """ball in the right corner, baseline drive. Silent (incorrect): nobody calls it, the low man stays with his man, the
    driver finishes at the rim. Call (correct): the low man calls BALL and meets the drive outside the restricted area, the
    high defender drops to the low man's man, kick back out, the helper stays with the driver, the beaten defender rotates."""
    p = setup(pid, title, ball='O5', key='R_CORNER')
    p.hold_to(0.8)
    if not call:
        end = p.dribble('O5', 0.8, 2.25, [(6.35, 0.85), (4.85, 0.7), (3.2, 0.85), (1.75, 1.2)], 'run', mark='drive')
        chase(p, 'X5', 'O5', 1.0, end + 0.4, gap=1.05, lag=0.3, side=0.0)
        p.move('X4', 1.1, [(-1.05, 2.2)], 'adjust', tag='no call: stays with his man, no help')
        p.mark('nohelp', 1.1)
        p.move('X3', 1.2, [(-1.6, 4.4)], 'adjust', tag='silent')
        p.layup('O5', end, finish=(0.6, 1.4))
        p.claim(type='open', player='O5', at='gather', min=1.2, says='no call, no help: layup')
        return reg(p, help_wrong='silent')
    end = p.dribble('O5', 0.8, 2.2, [(6.35, 0.85), (4.85, 0.7), (3.15, 0.9)], 'run', mark='drive')
    chase(p, 'X5', 'O5', 1.0, end + 0.35, gap=0.95, lag=0.3, side=0.0)
    p.move('X4', 0.9, [(2.2, 1.35)], 'run', tag='low man calls it and meets the drive')
    p.call(0.95, 'X4', 'BALL!')
    p.mark('lowman', 0.9)
    p.guard('X4', 'O5', 2.0)
    p.move('X3', 1.1, [(-3.0, 2.5)], 'run', tag="high defender drops to the low man's man")
    p.call(1.2, 'X3', 'GOT BOTTOM!')
    p.move('X2', 1.2, [(3.6, 4.9)], 'shuffle', tag='sinks, stays near his man')
    t = r3(end + 0.25)
    c = p.pass_('O5', 'O2', t, mark='kick')
    p.move('O5', t + 0.2, [(4.6, 1.0)], 'jog', tag='steps out to the short corner')
    p.move('X4', t + 0.35, [(3.6, 1.45)], 'shuffle', tag='helper stays with the driver')
    p.move('X5', max(t + 0.1, p.m['X5'].t + 0.02), [(2.6, 3.4), (-1.2, 5.0), (-3.6, 5.6)], 'run', tag='beaten defender rotates to the open man')
    p.call(t + 0.3, 'X5', 'GOT IT!')
    taught(p, 'X5', t, p.m['X5'].t + 0.3, 'rotation in transit: the beaten defender rotates to the open man')
    p.guard('X5', 'O3', t + 1.4)
    p.guard('X3', 'O4', t)
    p.mark('rotate', t)
    # V9 new low man: the ball is on the right wing now; the defender of the far (left) corner IS the low man -> help spot
    new_low_man(p, max(t + 0.3, p.m['X3'].t + 0.02), 'R_WING', {'X3': 'O4'}, x='X3')
    p.move('X1', max(c - 0.2, p.m['X1'].t + 0.02), [(1.25, 7.45)], 'shuffle', tag='gap: one pass away')
    return reg(p, end=c + 2.8, help={'driver': 'O5', 'helper': 'X4', 'high': 'X3', 'beaten': 'X5', 'baseline': True})


# ================================================================================================ chapter 11 possessions
def pos1():
    """top -> right wing; middle drive: stunt, the low man stops the ball, drop, kick-out, X-out rotation, swing covered"""
    p = setup('e2al9-pos1', 'E2AL-009 possession 1: middle drive, stunt, low man help, rotation, beaten defender recovers', ball='O1', key='TOP')
    p.hold_to(0.9)
    c = p.pass_('O1', 'O2', 0.9, mark='entry')
    p.shift(0.9, 'R_WING', onball='X2')
    T = r3(c + 0.9)
    mid_low(p, T)
    cs = p.marks['swing_c']
    p.dribble('O3', cs + 0.6, cs + 1.6, [(-5.4, 6.9)], 'walk', mark='reset')
    return reg(p, end=p.m['O3'].t + 0.8,
               help={'driver': 'O2', 'helper': 'X4', 'stunter': 'X1', 'stunter_man': 'O1', 'high': 'X3', 'beaten': 'X2', 'kick_to': 'O4', 'wing': 'O3'})


def pos2():
    p = setup('e2al9-pos2', 'E2AL-009 possession 2: baseline drive, low man stops and stays, X-out', ball='O1', key='TOP')
    p.hold_to(0.9)
    c = p.pass_('O1', 'O2', 0.9, mark='entry')
    p.shift(0.9, 'R_WING', onball='X2')
    T = r3(c + 0.8)
    end = xout_core(p, T, 'ok')
    return reg(p, end=end, help=XOUT_HELP)


if __name__ == '__main__':
    shell(); deny(); iso()
    baseline_rot()
    xout(); xout('e2al9-xout-double', 'E2AL-009 X-out mistake: the helper makes a second effort, the beaten defender watches', mode='double')
    xout('e2al9-xout-both', 'E2AL-009 mistake: two defenders take the same player (corner)', mode='both')
    xout('e2al9-xout-b', 'E2AL-009 X-out, pass to the wing: the helper takes the wing, the beaten defender sprints to the corner', case='B')
    mid_low_play(); mid_late(); mid_stunt(); mid_early(); no_stunt()
    closeouts('e2al9-close-good', 'E2AL-009 controlled closeout', True)
    closeouts('e2al9-close-bad', 'E2AL-009 uncontrolled closeout: drive, next pass open', False)
    ballwatch('e2al9-m-ballwatch', 'E2AL-009 mistake: watching only the ball', False)
    ballwatch('e2al9-m-ballwatch-ok', 'E2AL-009 correct: sees ball and man, stops the cut', True)
    drift('e2al9-m-drift', 'E2AL-009 mistake: losing your man (drift)', False)
    drift('e2al9-m-drift-ok', 'E2AL-009 correct: stunt with both in view, slide with the drift', True)
    corner_drive('e2al9-m-silent', 'E2AL-009 mistake: silence, nobody calls the corner drive, no help', False)
    corner_drive('e2al9-corner-call', 'E2AL-009 correct: the low man calls it and meets the corner drive, rotation', True)
    corner_help(); static()
    pnr_tag(); pnr_tag('e2al9-pos3', 'E2AL-009 possession 3: pick and roll, tag, extra pass, controlled closeout', extra=True)
    pos1(); pos2()
    # V9: the first example (0:00-0:35) keeps the V8 plays, frozen as e2al9-v8-pos1 / e2al9-v8-base-rot (owner: keep it intact)
    ALL.update(json.load(open(os.path.join(HERE, 'plays-index.v8-frozen.json'))))
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    print(len(ALL), 'plays')
