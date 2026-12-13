#!/usr/bin/env python3
"""E2A LEARN 052 - DEFENSIVE REBOUNDING AND BOX-OUT PRINCIPLES: every play of the lesson (game speed; the edit remaps time).

Kit: learn/lib/rebound.py (RPlay on helpkit / playkit; engine opt-in rebound pieces). Man-to-man, Xn guards On.
  FOUR_IN: O1 top . O2 right wing . O3 left wing . O4 left corner . O5 right low post
Every missed shot has its own ring contact (miss_toward) and its own rebound spot / timing; rebound_ok() checks each flight.

  python3 learn/episodes/E2AL-052/plays.py        -> template/tactical/plays/e2al52-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, ball_rules  # noqa: E402
from helpkit import smooth_tracks  # noqa: E402
from rebound import setup, man_spots, FOUR_IN, FIVE_OUT, rebound_ok, toward, RIM  # noqa: E402

ALL = {}
PLAYS = os.path.join(HERE, '..', '..', '..', 'tactical', 'plays')
REB_LOG = []


def reg(p, end=None, long_=(), **meta):
    if getattr(p, '_putback', None) and end is not None:
        end = min(end, p._putback[1])
    p.finish(end=end)
    for rb in p.rebs:
        ok, v = rebound_ok(rb, 'long' if rb['player'] in long_ else 'short')
        REB_LOG.append({'play': p.pid, **rb, 'v': v, 'ok': ok})
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'calls': p.calls, **meta}
    d = p.to_dict()
    keep = [e['player'] for e in d['ball'] if e['type'] == 'layup']
    smooth_tracks(d, win=0.24, keep=keep)
    ball_rules(d)
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    if getattr(p, '_putback', None):
        _continuation(p)
    return p


def contest(p, x, o, t, d=1.0):
    q = toward(p.pos(o, t + 0.5), RIM, d)
    return p.move(x, t, [q], 'adjust', tag='contest')



def top_def(off=FOUR_IN):
    """man spots, ball at the top, with X1 a half step to the left: the first swing pass to the right has a clear lane"""
    d = man_spots(off, 'O1')
    d['X1'] = (r3(d['X1'][0] - 0.5), d['X1'][1])
    return d


def shift(p, t, off, ball, catch, onball=None):
    """man-to-man defenders adjust to a new ball location while the pass is in the air (the receiver's defender closes
    out to 1.3 m on the catch, then contests: no hand in the catch window)"""
    sp = man_spots(off, ball)
    if onball:
        sp[onball] = toward(off[ball], RIM, 1.3)
    return p.zone(t, sp, catch=catch, onball=onball)


def watch(p, ids, t0, t1):
    for x in ids:
        p.act(x, {'type': 'face', 'face': 'ball', 'from': r3(t0), 'to': r3(t1)})


def putback(p, o, catch, finish=None, hold=0.7):
    """the offensive rebounder scores. The V3.3 body has ONE shot window per clip (the rebound uses it), so the putback
    is written as a CONTINUATION play '<pid>-pb' that starts exactly where this one ends (same spots, ball in o's hands);
    the edit cuts from one to the other. This play ends `hold` s after the catch (chin)."""
    T = r3(catch + hold)
    p._putback = (o, T, finish)
    return T


def _continuation(p):
    o, T, finish = p._putback
    off = {f'O{i}': p.pos(f'O{i}', T) for i in range(1, 6)}
    deff = {f'X{i}': p.pos(f'X{i}', T) for i in range(1, 6)}
    q = setup(p.pid + '-pb', p.title + ' (putback)', ball=o, off={k: (r3(v[0]), r3(v[1])) for k, v in off.items()},
              deff={k: (r3(v[0]), r3(v[1])) for k, v in deff.items()})
    q.man, q.guard_log = dict(p.man), [dict(g, t=0.0) for g in p.guard_log]
    watch(q, [f'X{i}' for i in range(1, 6)], 0.0, 1.2)
    if p.pid.endswith('leak'):
        q.move('X3', 0.05, [(-2.2, 8.4)], 'run', tag='too late: sprints back')
        # V2 (C-052-1, 3 s): the long putback run takes ~5.6 s; O5 clears the restricted area instead of standing in it
        p5 = off['O5']
        if abs(p5[0]) <= 2.6 and p5[1] <= 5.95:
            q.move('O5', 0.9, [(r3(3.05 if p5[0] >= 0 else -3.05), r3(p5[1]))], 'jog', tag='clears the paint')
    e = q.layup(o, 0.25, finish=finish, mark='putback', v_gather=1.0)
    q.ball[-1]['contested'] = True        # a putback in traffic
    q.mark('score', e)
    return reg(q, end=e + 1.0)


def swing(p, off, seq, t=0.9, gap=1.5):
    """ball movement before the shot: [(a, b), ...]; returns the last catch"""
    c = t
    for i, (a, b) in enumerate(seq):
        tt = r3(max(t, c + (0.55 if i else 0)))
        c = p.pass_(a, b, tt, mark=f'p{i + 1}', min_hold=gap)
        shift(p, p.marks[f'p{i + 1}'], off, b, c, onball=f'X{b[1]}')
        t = c + gap
    return c


# ================================================================================ ch1 / mistake 1: nobody finds a body
def second(pid='e2al52-second', title='E2AL-052 good defense, no box-out: second chance'):
    """swing O1 -> O2 -> O1 -> O3; the defense shifts and X3 contests a tough three; nobody finds a body: O5 walks in,
    rebounds short on the right and scores the putback"""
    off = dict(FOUR_IN)
    p = setup(pid, title, ball='O1', key='TOP', deff=top_def())
    c = swing(p, off, [('O1', 'O2'), ('O2', 'O1'), ('O1', 'O3')], t=0.9)
    contest(p, 'X3', 'O3', r3(c - 0.2), 0.95)
    rel = r3(c + 0.75)
    p.hold_to(rel)
    rim = p.miss_toward('O3', rel, (1.4, 2.2))
    watch(p, ['X1', 'X2', 'X3', 'X4', 'X5'], rel, rim + 1.2)
    p.move('X5', r3(rel + 0.2), [(0.1, 3.4)], 'adjust', tag='ball-watching, drifts to the ball')
    p.crash('O5', r3(rel + 0.45), [(1.25, 2.2)], 'jog', until=rim + 0.7)
    catch = r3(rim + 0.72)
    p.mark('nobox', rel + 0.3)
    p.grab('O5', catch, H=0.45, kind='off', note='nobody boxed out')
    p.claim(type='open', player='O5', at='reb', min=0.9, says='nobody found O5')
    e = putback(p, 'O5', catch, finish=(0.45, 1.75))
    return reg(p, end=e + 1.2)


# ================================================================================ ch3: box-out fundamentals (one pair, X2 vs O2)
def box_play(pid, title, how='legal'):
    """O3 shoots from the left wing; O2 crashes from the right wing; X2 (help side) locates him, steps into his path,
    legal contact, wide base, slides with him, then pursues the ball off the right side. how: legal | hold | push | turn"""
    off = dict(FOUR_IN)
    p = setup(pid, title, ball='O3', key='L_WING')
    rel = 1.6
    p.hold_to(rel)
    contest(p, 'X3', 'O3', 0.8, 1.0)
    rim = p.miss_toward('O3', rel, {'push': (3.0, 4.0), 'turn': (2.6, 2.55)}.get(how, (2.4, 3.2)))
    t = r3(rel + 0.08)
    p.crash('O5', r3(t + 0.3), [(1.75, 2.85)], 'adjust', until=rim + 0.6)
    p.box('X5', 'O5', t, rim + 0.4, kind='run')
    p.crash('O4', t, [(-4.3, 2.1)], 'run', until=rim + 0.5)
    p.box('X4', 'O4', t, rim + 0.4, kind='run')
    p.move('O1', r3(t + 0.1), [(-0.4, 7.4)], 'jog', tag='balance')
    p.box('X1', 'O1', r3(t + 0.15), rim + 0.4, kind='run')
    p.move('O3', r3(rel + 0.75), [(-4.4, 5.6)], 'jog', tag='follow the shot')
    p.box('X3', 'O3', r3(rel + 0.8), rim + 0.4, kind='adjust')
    p.mark('find', t)
    if how == 'turn':
        # X2 turns to the rim without finding O2: O2 runs around him and takes the rebound
        p.move('X2', t, [(1.95, 3.85)], 'run', tag='turns to the rim, no contact')
        watch(p, ['X2'], t, rim + 1.0)
        p.crash('O2', t, [(4.15, 4.35), (2.6, 2.55)], 'run', until=rim + 0.8)
        catch = r3(rim + 0.82)
        p.grab('O2', catch, H=0.45, kind='off', note='X2 turned without contact')
        e = putback(p, 'O2', catch, finish=(1.25, 1.2))
        p.mark('verdict', rim)
        return reg(p, end=e + 1.2)
    p.crash('O2', t, [(3.4, 4.45)], 'run', until=rim + 0.8)
    seal = p.box('X2', 'O2', t, rim + 0.25, kind='run', legal=(how == 'legal'), how=how)
    p.mark('hit', seal)
    if how == 'push':
        # arms extend: X2 shoves O2 back, out of the way (illegal displacement)
        po = p.m['O2'].pos
        p.act('X2', {'type': 'face', 'face': 'O2', 'from': r3(seal), 'to': r3(seal + 0.9)})
        p.move('O2', r3(seal - 0.05), [toward(po, (5.2, 6.4), 1.0)], 'adjust', dur=0.6, tag='displaced (pushed)')
        p.move('X2', r3(seal + 0.02), [toward(p.m['X2'].pos, (5.2, 6.4), 0.45)], 'adjust', dur=0.5, tag='PUSH (illegal)')
        p.mark('foul', seal + 0.25)
        catch = p.pursue('X2', r3(max(rim + 0.1, p.m['X2'].t + 0.05)), (3.0, 4.0), arrive=rim + 0.9)
        p.grab('X2', catch)
        return reg(p, end=catch + 1.4)
    if how == 'hold':
        p.act('X2', {'type': 'face', 'face': 'O2', 'from': r3(seal), 'to': r3(rim + 0.6)})
        p.mark('foul', seal + 0.2)
        catch = p.pursue('X2', r3(rim + 0.15), (2.4, 3.45), arrive=rim + 0.95)
        p.grab('X2', catch)
        return reg(p, end=catch + 1.4)
    f = p.fight('O2', 'X2', r3(seal + 0.02), 0.45, -0.4)
    p.mark('hold', seal + 0.1)
    p.mark('pursue', rim + 0.12)
    catch = p.pursue('X2', r3(max(rim + 0.12, f)), (2.45, 3.35), arrive=rim + 0.95)
    p.grab('X2', catch)
    return reg(p, end=catch + 1.6)


# ================================================================================ ch4: interior player
def _post_def():
    d = man_spots(FOUR_IN, 'O3')
    d['X5'] = (2.95, 1.9)           # late version: X5 sits behind, on the baseline side
    return d


def post(pid, title, early=True):
    """O3 shoots from the left wing; O5 (right low post, bigger) crashes from the weak side. early: X5 meets him before
    he gets deep, seals with the hips and slides; the ball comes off short-right and X4 digs in and secures it.
    late: O5 is already deep under the rim, X5 behind him: O5 rebounds and scores."""
    off = dict(FOUR_IN)
    p = setup(pid, title, ball='O3', key='L_WING', deff=None if early else _post_def())
    rel = 1.5
    p.hold_to(rel)
    contest(p, 'X3', 'O3', 0.7, 1.0)
    t = r3(rel + 0.05)
    p.crash('O4', r3(t + 0.1), [(-4.5, 2.2)], 'run', until=t + 1.6)
    p.move('O1', r3(t + 0.1), [(0.2, 7.5)], 'jog', tag='balance')
    p.move('O2', r3(t + 0.1), [(3.6, 7.2)], 'jog', tag='balance (back)')
    p.box('X1', 'O1', r3(t + 0.15), t + 1.4, kind='run')
    p.move('O3', r3(rel + 0.7), [(-4.6, 5.7)], 'jog', tag='follow the shot')
    p.box('X3', 'O3', r3(rel + 0.75), t + 1.4, kind='adjust')
    if early:
        rim = p.miss_toward('O3', rel, (0.2, 2.5), mag=0.12)
        p.crash('O5', r3(t + 0.35), [(1.6, 2.75)], 'adjust', until=rim + 0.8)
        seal = p.box('X5', 'O5', t, rim + 0.3, kind='run')
        p.mark('meet', t + 0.2)
        p.mark('seal', seal)
        p.box('X4', 'O4', t, rim + 0.3, kind='run')
        f = p.fight('O5', 'X5', r3(seal + 0.1), 0.55, 0.35)
        p.mark('dig', rim - 0.5)
        catch = p.pursue('X2', r3(rim - 0.55), (0.2, 2.5), 'run', tag='dig in, help finish', arrive=rim + 0.7)
        p.act('X5', {'type': 'rebjump', 'from': r3(catch), 'to': r3(catch + 0.7), 'H': 0.3})
        p.grab('X2', catch, note='X5 sealed O5, X2 dug in and secured')
        return reg(p, end=catch + 1.5)
    rim = p.miss_toward('O3', rel, (0.7, 2.0))
    p.crash('O5', r3(t), [(0.9, 2.15)], 'run', until=rim + 0.8)
    p.move('X5', r3(t + 0.6), [(1.75, 1.7)], 'adjust', tag='late, behind')
    watch(p, ['X5'], t, rim + 0.6)
    p.box('X4', 'O4', t, rim + 0.3, kind='run')
    p.mark('deep', t + 0.8)
    catch = r3(rim + 0.6)
    p.grab('O5', catch, H=0.5, kind='off', note='deep position won before the shot landed')
    e = putback(p, 'O5', catch, finish=(0.35, 1.7))
    return reg(p, end=e + 1.2)


# ================================================================================ ch5: weak side (corner / top; wing = recog)
def ws_corner(pid='e2al52-ws-corner', title='E2AL-052 shot from the corner: off the weak side'):
    off = dict(FIVE_OUT)
    p = setup(pid, title, ball='O5', key='R_CORNER', off=off)
    rel = 1.5
    p.hold_to(rel)
    contest(p, 'X5', 'O5', 0.6, 1.0)
    rim = p.miss_toward('O5', rel, (-2.6, 1.75))
    t = r3(rel + 0.06)
    p.crash('O4', t, [(-4.75, 1.65)], 'run', until=rim + 0.6)
    p.box('X4', 'O4', t, rim + 0.3, kind='run')
    p.crash('O3', t, [(-3.3, 4.6)], 'run', until=rim + 0.6)
    p.box('X3', 'O3', t, rim + 0.3, kind='run')
    p.crash('O2', r3(t + 0.1), [(3.6, 4.2)], 'run', until=rim + 0.6)
    p.box('X2', 'O2', t, rim + 0.3, kind='run')
    p.move('O1', r3(t + 0.2), [(0.0, 7.6)], 'jog', tag='balance')
    p.box('X1', 'O1', r3(t + 0.2), rim + 0.3, kind='run')
    p.move('O5', r3(rel + 0.7), [(6.0, 2.0)], 'jog', tag='follow the shot')
    p.box('X5', 'O5', r3(rel + 0.75), rim + 0.3, kind='adjust')
    catch = p.pursue('X4', r3(rim + 0.12), (-2.75, 2.0), 'run', arrive=rim + 0.9)
    p.grab('X4', catch)
    return reg(p, end=catch + 1.4)


def ws_top(pid='e2al52-ws-top', title='E2AL-052 shot from the top: short, middle'):
    off = dict(FOUR_IN)
    p = setup(pid, title, ball='O1', key='TOP', deff=top_def())
    rel = 1.5
    p.hold_to(rel)
    contest(p, 'X1', 'O1', 0.6, 1.0)
    rim = p.miss_toward('O1', rel, (0.55, 3.55), mag=0.12)
    t = r3(rel + 0.06)
    p.crash('O5', r3(t + 0.3), [(1.75, 2.9)], 'adjust', until=rim + 0.6)
    p.box('X5', 'O5', t, rim + 0.25, kind='run')
    p.crash('O3', t, [(-3.5, 4.3)], 'run', until=rim + 0.6)
    p.box('X3', 'O3', t, rim + 0.3, kind='run')
    p.crash('O2', t, [(3.7, 4.6)], 'run', until=rim + 0.6)
    p.box('X2', 'O2', t, rim + 0.3, kind='run')
    p.crash('O4', t, [(-4.6, 2.2)], 'run', until=rim + 0.6)
    p.box('X4', 'O4', t, rim + 0.3, kind='run')
    p.move('O1', r3(rel + 0.7), [(0.2, 7.9)], 'jog', tag='follow the shot')
    p.box('X1', 'O1', r3(rel + 0.75), rim + 0.3, kind='adjust')
    catch = p.pursue('X5', r3(rim + 0.1), (0.8, 3.0), 'adjust', arrive=rim + 0.75)
    p.grab('X5', catch)
    return reg(p, end=catch + 1.4)


# ================================================================================ ch6: long rebounds / leaking out
def long_(pid, title, leak=False):
    """O1 shoots a three from the right slot; the miss comes off LONG toward the left elbow. good: X1 contests and boxes
    the shooter, X3 holds the elbow area and secures. leak: X3 releases into transition at the shot, O3 takes the long
    rebound and kicks to O1 for a second-chance three"""
    off = dict(FOUR_IN, O1=(2.3, 8.55))
    p = setup(pid, title, ball='O1', key='TOP', off=off)
    rel = 1.5
    p.hold_to(rel)
    contest(p, 'X1', 'O1', 0.6, 1.0)
    rim = p.miss_toward('O1', rel, (-2.2, 5.3), mag=0.2, three=True)
    t = r3(rel + 0.06)
    p.crash('O5', r3(t + 0.3), [(1.7, 2.85)], 'adjust', until=rim + 0.6)
    p.box('X5', 'O5', t, rim + 0.3, kind='run')
    p.crash('O4', t, [(-4.5, 2.1)], 'run', until=rim + 0.6)
    p.box('X4', 'O4', t, rim + 0.3, kind='run')
    p.crash('O2', t, [(3.8, 4.8)], 'run', until=rim + 0.6)
    p.box('X2', 'O2', t, rim + 0.3, kind='run')
    p.move('O1', r3(rel + 0.7), [(1.85, 7.8)], 'jog', tag='follow the shot')
    p.box('X1', 'O1', r3(rel + 0.75), rim + 0.3, kind='adjust')
    p.mark('long', rim)
    if leak:
        p.move('X3', r3(rel + 0.1), [(-3.6, 9.4), (-2.6, 12.6)], 'run', tag='LEAKS OUT early')
        p.move('O3', r3(rel + 0.2), [(-3.6, 5.6), (-2.35, 5.25)], 'run', tag='long rebound')
        catch = r3(rim + 1.15)
        p.grab('O3', catch, H=0.3, kind='off', note='X3 leaked out')
        p.claim(type='open', player='O3', at='reb', min=1.8, says='nobody at the long rebound')
        e = putback(p, 'O3', catch, finish=(-0.5, 1.8))
        return reg(p, end=e + 1.0, long_=('O3',))
    p.crash('O3', t, [(-3.75, 5.0)], 'jog', until=rim + 0.6)
    p.box('X3', 'O3', t, rim + 0.25, kind='run')
    catch = p.pursue('X3', r3(rim + 0.15), (-2.3, 5.25), 'run', tag='hold the elbow area', arrive=rim + 1.15)
    p.grab('X3', catch, H=0.3)
    return reg(p, end=catch + 1.5, long_=('X3',))


# ================================================================================ ch7: after rotations
def rot_pnr(pid='e2al52-rot-pnr', title='E2AL-052 after a pick and roll switch: the guard boxes the roller'):
    """after the switch: X1 is inside on the roller O5, X5 out on O1. O1 swings to O2, O2 shoots; X1 meets O5 early and
    holds him, X4 comes over; the miss comes off short-left to X4"""
    off = dict(FOUR_IN, O5=(0.65, 3.7), O1=(1.4, 8.3))
    d = man_spots(off, 'O1')
    d['X1'], d['X5'] = toward(off['O5'], (0.6, 8.0), 0.85), toward(off['O1'], (-0.6, 1.575), 1.0)
    p = setup(pid, title, ball='O1', key='TOP', off=off, deff=d)
    p.guard('X1', 'O5', 0.0); p.guard('X5', 'O1', 0.0)
    c = p.pass_('O1', 'O2', 0.8, mark='p1')
    sp = man_spots(off, 'O2')
    sp['X1'] = toward(off['O5'], off['O2'], 0.85)
    sp['X5'] = toward(off['O1'], (2.6, 6.0), 1.6)
    p.zone(0.8, sp, catch=c, onball='X2')
    rel = r3(c + 0.9)
    p.hold_to(rel)
    rim = p.miss_toward('O2', rel, (-1.6, 2.45))
    t = r3(rel + 0.05)
    p.crash('O5', r3(t + 0.25), [(0.3, 3.05)], 'adjust', until=rim + 0.6)
    p.box('X1', 'O5', t, rim + 0.3, kind='run')
    p.move('O1', r3(t + 0.2), [(1.5, 7.6)], 'jog', tag='balance')
    p.box('X5', 'O1', r3(t + 0.25), rim + 0.3, kind='run')
    p.crash('O4', t, [(-4.6, 2.0)], 'run', until=rim + 0.6)
    p.box('X4', 'O4', t, rim - 0.1, kind='run')
    p.crash('O3', t, [(-3.6, 4.5)], 'run', until=rim + 0.6)
    p.box('X3', 'O3', t, rim + 0.3, kind='run')
    p.move('O2', r3(rel + 0.7), [(4.6, 5.8)], 'jog', tag='follow the shot')
    p.box('X2', 'O2', r3(rel + 0.75), rim + 0.3, kind='adjust')
    catch = p.pursue('X4', r3(rim - 0.05), (-1.75, 2.35), 'run', tag='comes over', arrive=rim + 0.8)
    p.grab('X4', catch)
    p.call(t, 'X1', 'I GOT 5')
    return reg(p, end=catch + 1.4)


def rot_help(pid='e2al52-rot-help', title='E2AL-052 after help defense: box out the nearest threat'):
    """five out. O2 drives baseline, X4 (low man) traps the box, X3 sinks, X1 fills; O2 pulls up, contested, misses.
    New assignments by proximity: X4 boxes the driver O2, X3 claims O4, X2 (beaten) finds O3, X5 boxes O5, X1 boxes O1.
    The miss comes off long to the left: X3 secures."""
    from helpkit import drive_baseline, trap_box, sink_fill
    off = dict(FIVE_OUT)
    p = setup(pid, title, ball='O2', key='R_WING', off=off)
    p.hold_to(0.8)
    e = drive_baseline(p, 0.8, holder='O2', path=((5.6, 5.3), (5.15, 3.55), (4.3, 2.75), (3.65, 2.6)))
    trap_box(p, 1.15, 'X4', at=(2.55, 2.75))
    p.guard('X4', 'O2', 1.15)
    sink_fill(p, 1.25, sink=('X3', (-1.6, 2.8)), fill=('X1', (0.4, 5.4)))
    rel = r3(e + 0.25)
    p.hold_to(rel)
    rim = p.miss_toward('O2', rel, (-2.1, 2.9))
    t = r3(rel + 0.08)
    p.call(t, 'X3', 'I GOT 4')
    p.crash('O4', t, [(-4.3, 2.0)], 'run', until=rim + 0.6)
    p.box('X3', 'O4', t, rim + 0.2, kind='run')
    p.guard('X3', 'O4', t)
    p.box('X4', 'O2', r3(t + 0.05), rim + 0.3, kind='adjust')
    p.guard('X4', 'O2', t)
    p.crash('O3', t, [(-3.0, 5.3)], 'run', until=rim + 0.6)
    p.box('X1', 'O3', r3(t + 0.1), rim + 0.3, kind='run')
    p.call(t + 0.1, 'X1', 'I GOT 3')
    p.move('X2', r3(t + 0.1), [(1.2, 3.6)], 'jog', tag='beaten: holds the middle')
    p.crash('O5', t, [(5.3, 3.3)], 'run', until=rim + 0.6)
    p.box('X5', 'O5', t, rim + 0.3, kind='run')
    p.move('O1', r3(t + 0.2), [(0.3, 7.6)], 'jog', tag='balance (back)')
    catch = p.pursue('X3', r3(rim + 0.1), (-2.25, 3.05), 'run', arrive=rim + 0.85)
    p.grab('X3', catch)
    return reg(p, end=catch + 1.4)


def rot_switch(pid='e2al52-rot-switch', title='E2AL-052 after a switch: the small defender fights early, a teammate helps'):
    off = dict(FOUR_IN)
    d = man_spots(off, 'O3')
    d['X1'], d['X5'] = d['X5'], d['X1']
    p = setup(pid, title, ball='O3', key='L_WING', off=off, deff=d)
    p.guard('X1', 'O5', 0.0); p.guard('X5', 'O1', 0.0)
    rel = 1.5
    p.hold_to(rel)
    contest(p, 'X3', 'O3', 0.7, 1.0)
    rim = p.miss_toward('O3', rel, (0.25, 2.45), mag=0.12)
    t = r3(rel + 0.02)
    p.crash('O5', r3(t + 0.4), [(1.65, 2.8)], 'adjust', until=rim + 0.8)
    seal = p.box('X1', 'O5', t, rim + 0.3, kind='run')
    p.mark('fight', t)
    f = p.fight('O5', 'X1', r3(seal + 0.1), 0.5, 0.3)
    p.move('O1', r3(t + 0.2), [(-0.3, 7.6)], 'jog', tag='balance')
    p.box('X5', 'O1', r3(t + 0.2), rim + 0.3, kind='run')
    p.crash('O4', t, [(-4.5, 2.2)], 'run', until=rim + 0.6)
    p.box('X4', 'O4', t, rim + 0.3, kind='run')
    p.move('O2', r3(t + 0.1), [(3.6, 7.2)], 'jog', tag='balance (back)')
    p.move('O3', r3(rel + 0.7), [(-4.6, 5.7)], 'jog', tag='follow the shot')
    p.box('X3', 'O3', r3(rel + 0.75), rim + 0.3, kind='adjust')
    p.mark('help', rim - 0.55)
    catch = p.pursue('X2', r3(rim - 0.6), (0.25, 2.45), 'run', tag='helps the small defender', arrive=rim + 0.72)
    p.grab('X2', catch)
    return reg(p, end=catch + 1.4)


def rot_close(pid='e2al52-rot-close', title='E2AL-052 after a closeout: contest, find the shooter, box out'):
    off = dict(FOUR_IN)
    p = setup(pid, title, ball='O1', key='TOP', deff=top_def())
    from helpkit import closeout
    c = p.pass_('O1', 'O3', 0.8, mark='p1')
    sp = man_spots(off, 'O3')
    sp.pop('X3')
    p.zone(0.8, sp, catch=c)
    closeout(p, 'X3', 0.95, toward(off['O3'], RIM, 1.0))
    rel = r3(c + 0.55)
    p.hold_to(rel)
    rim = p.miss_toward('O3', rel, (-3.65, 4.8), mag=0.2, three=True)
    t = r3(rel + 0.06)
    p.box('X3', 'O3', r3(rel + 0.45), rim + 0.15, kind='shuffle')
    p.mark('find', rel + 0.7)
    p.crash('O5', r3(t + 0.3), [(1.7, 2.85)], 'adjust', until=rim + 0.6)
    p.box('X5', 'O5', t, rim + 0.3, kind='run')
    p.crash('O2', t, [(3.6, 4.4)], 'run', until=rim + 0.6)
    p.box('X2', 'O2', t, rim + 0.3, kind='run')
    p.crash('O4', t, [(-4.6, 2.2)], 'run', until=rim + 0.6)
    p.box('X4', 'O4', t, rim + 0.3, kind='run')
    p.move('O1', r3(t + 0.2), [(-0.5, 7.4)], 'jog', tag='balance')
    p.box('X1', 'O1', r3(t + 0.2), rim + 0.3, kind='run')
    catch = p.pursue('X3', r3(rim + 0.1), (-3.65, 4.8), 'run', tag='back to the glass', arrive=rim + 1.05)
    p.grab('X3', catch, H=0.35)
    return reg(p, end=catch + 1.4, long_=('X3',))


def rot_xout(pid='e2al52-rot-xout', title='E2AL-052 after an X-out: the nearest body is your assignment'):
    """five out, right after an X-out: X3 closed out to the left corner (O4), X4 ran out to the left wing (O3). O4 shoots,
    the crossed defenders box the nearest attacker; the miss comes off far right: X5 secures"""
    off = dict(FIVE_OUT)
    d = man_spots(off, 'O4')
    d['X3'] = toward(off['O4'], RIM, 1.0)
    d['X4'] = toward(off['O3'], RIM, 1.3)
    p = setup(pid, title, ball='O4', key='L_CORNER', off=off, deff=d)
    p.guard('X3', 'O4', 0.0); p.guard('X4', 'O3', 0.0)
    rel = 1.2
    p.hold_to(rel)
    rim = p.miss_toward('O4', rel, (2.55, 2.0))
    t = r3(rel + 0.06)
    p.crash('O3', t, [(-3.5, 4.3)], 'run', until=rim + 0.6)
    p.box('X4', 'O3', t, rim + 0.3, kind='run')
    p.move('O4', r3(rel + 0.7), [(-5.9, 1.9)], 'jog', tag='follow the shot')
    p.box('X3', 'O4', r3(rel + 0.75), rim + 0.3, kind='adjust')
    p.crash('O5', t, [(4.5, 2.1)], 'run', until=rim + 0.6)
    p.box('X5', 'O5', t, rim + 0.2, kind='run')
    p.crash('O2', t, [(3.5, 4.6)], 'run', until=rim + 0.6)
    p.box('X2', 'O2', t, rim + 0.3, kind='run')
    p.move('O1', r3(t + 0.2), [(-0.3, 7.5)], 'jog', tag='balance')
    p.box('X1', 'O1', r3(t + 0.2), rim + 0.3, kind='run')
    catch = p.pursue('X5', r3(rim + 0.1), (2.75, 2.25), 'run', arrive=rim + 0.9)
    p.grab('X5', catch)
    p.call(t, 'X4', 'I GOT 3')
    return reg(p, end=catch + 1.4)


# ================================================================================ ch8: securing possession / outlet
def secure(pid='e2al52-secure', title='E2AL-052 secure, land, pivot, outlet, run', bad=False):
    """O2 shoots from the right wing, X5 boxes O5 and rebounds in traffic (short, left of the rim). good: chin, land on
    two feet, pivot to the outside, outlet to X1 on the left sideline ahead of the ball, push. bad: he throws the outlet
    before the ball is secure and O1 jumps the lane"""
    off = dict(FOUR_IN)
    p = setup(pid, title, ball='O2', key='R_WING')
    rel = 1.5
    p.hold_to(rel)
    contest(p, 'X2', 'O2', 0.7, 1.0)
    rim = p.miss_toward('O2', rel, (0.45, 2.75), mag=0.12)
    t = r3(rel + 0.05)
    p.crash('O5', r3(t + 0.45), [(2.2, 2.85)], 'adjust', until=rim + 0.6)
    p.box('X5', 'O5', t, rim + 0.2, kind='run')
    p.crash('O4', t, [(-4.6, 2.1)], 'run', until=rim + 0.6)
    p.box('X4', 'O4', t, rim + 0.3, kind='run')
    p.crash('O3', t, [(-3.6, 4.6)], 'run', until=rim + 0.6)
    p.box('X3', 'O3', t, rim + 0.3, kind='run')
    p.move('O1', r3(t + 0.2), [(0.2, 7.6)], 'jog', tag='balance')
    p.box('X1', 'O1', r3(t + 0.2), rim + 0.3, kind='run')
    p.move('O2', r3(rel + 0.7), [(4.6, 5.8)], 'jog', tag='follow the shot')
    p.box('X2', 'O2', r3(rel + 0.75), rim + 0.3, kind='adjust')
    catch = p.pursue('X5', r3(rim + 0.1), (0.75, 2.7), 'adjust', arrive=rim + 0.75)
    p.grab('X5', catch, H=0.45)
    if bad:
        p.move('X1', r3(catch - 0.35), [(-1.4, 6.9), (-4.8, 9.2)], 'run', tag='leaks for the outlet')
        p.move('O1', r3(catch + 0.1), [(-1.9, 6.1)], 'run', tag='jumps the outlet lane')
        tt = r3(catch + 0.3)
        p.ball.append({'type': 'hold', 'player': 'X5', 'from': r3(catch), 'to': tt})
        p.tb = tt
        fl = 0.62
        c = p.pass_('X5', 'O1', tt, style='chest', fl=fl, mark='p_outlet')
        p.ball[-1]['intercept'] = True
        p.mark('steal', c)
        p.flags = getattr(p, 'flags', {}); p.flags['turnover'] = True
        e = p.layup('O1', r3(max(c, p.m['O1'].t) + 0.1), finish=(-0.45, 1.75))
        p.ball[-1]['contested'] = True
        return reg(p, end=e + 1.0)
    p.mark('chin', catch + 0.1)
    p.mark('land', catch + 0.45)
    p.mark('pivot', catch + 0.9)
    p.move('X5', r3(catch + 0.75), [(0.55, 2.95)], 'adjust', dur=0.45, tag='pivot to the outside')
    c = p.outlet('X5', 'X1', r3(catch + 1.6), (-6.3, 9.2), run_to=[(-5.6, 11.0), (-4.2, 13.2)])
    for x, q in (('X3', (-1.2, 8.9)), ('X2', (2.9, 10.4)), ('X4', (-3.9, 6.2))):
        p.move(x, r3(c - 0.2), [q], 'run', tag='run')
    for o, q in (('O1', (-3.6, 9.6)), ('O2', (5.0, 8.7)), ('O3', (-3.6, 8.0))):
        p.move(o, r3(c - 0.1), [q], 'run', tag='back')
    return reg(p, end=c + 2.2)


# ================================================================================ ch9: mistakes (others reuse plays above)
def m_assume(pid='e2al52-m-assume', title='E2AL-052 mistake: assuming a teammate will get it'):
    off = dict(FOUR_IN)
    p = setup(pid, title, ball='O3', key='L_WING')
    rel = 1.5
    p.hold_to(rel)
    contest(p, 'X3', 'O3', 0.7, 1.0)
    rim = p.miss_toward('O3', rel, (0.95, 2.6))
    t = r3(rel + 0.05)
    p.move('X5', r3(t + 0.2), [(0.15, 3.15)], 'adjust', tag='"you got it"')
    p.move('X2', r3(t + 0.2), [(1.9, 4.1)], 'adjust', tag='"you got it"')
    watch(p, ['X2', 'X5'], t, rim + 1.0)
    p.crash('O5', r3(t + 0.4), [(1.25, 2.75)], 'adjust', until=rim + 0.8)
    p.crash('O4', t, [(-4.6, 2.2)], 'run', until=rim + 0.5)
    p.box('X4', 'O4', t, rim + 0.3, kind='run')
    p.move('O2', r3(t + 0.1), [(4.6, 6.9)], 'jog', tag='stays wide')
    p.move('O1', r3(t + 0.2), [(-0.3, 7.6)], 'jog', tag='balance')
    p.box('X1', 'O1', r3(t + 0.2), rim + 0.3, kind='run')
    catch = r3(rim + 0.8)
    p.grab('O5', catch, H=0.45, kind='off', note='both defenders assumed')
    e = putback(p, 'O5', catch, finish=(0.4, 1.75))
    return reg(p, end=e + 1.2)


def m_weak(pid='e2al52-m-weak', title='E2AL-052 mistake: the weak-side threat left open'):
    off = dict(FOUR_IN)
    p = setup(pid, title, ball='O2', key='R_WING')
    rel = 1.6
    p.hold_to(rel)
    contest(p, 'X2', 'O2', 0.8, 1.05)
    rim = p.miss_toward('O2', rel, (-1.85, 1.95))
    t = r3(rel + 0.08)
    p.crash('O5', r3(t + 0.45), [(2.25, 2.8)], 'adjust', until=rim + 0.6)
    p.box('X5', 'O5', t, rim + 0.3, kind='run')
    p.crash('O3', t, [(-3.6, 4.4)], 'run', until=rim + 0.6)
    p.box('X3', 'O3', t + 0.05, rim + 0.3, kind='run')
    p.move('O1', r3(t + 0.1), [(0.3, 7.6)], 'jog', tag='balance')
    p.box('X1', 'O1', r3(t + 0.15), rim + 0.3, kind='run')
    watch(p, ['X4'], t, rim + 1.0)
    p.move('X4', r3(t + 0.3), [(-1.1, 2.9)], 'adjust', tag='watches the ball')
    p.crash('O4', t, [(-4.6, 1.5), (-2.3, 1.65)], 'run', until=rim + 0.8)
    catch = r3(rim + 0.78)
    p.grab('O4', catch, H=0.45, kind='off', note='weak side left open')
    e = putback(p, 'O4', catch, finish=(-0.5, 1.7))
    return reg(p, end=e + 1.2)


# ================================================================================ ch10: game possessions
def g1(pid='e2al52-g1', title='E2AL-052 game 1: interior box-out and defensive rebound'):
    off = dict(FOUR_IN)
    p = setup(pid, title, ball='O1', key='TOP', deff=top_def())
    c = swing(p, off, [('O1', 'O2'), ('O2', 'O1'), ('O1', 'O3')], t=0.8, gap=1.3)
    contest(p, 'X3', 'O3', r3(c - 0.2), 1.0)
    rel = r3(c + 0.7)
    p.hold_to(rel)
    rim = p.miss_toward('O3', rel, (1.05, 2.6), mag=0.15)
    t = r3(rel + 0.04)
    p.crash('O5', r3(t + 0.35), [(1.7, 2.85)], 'adjust', until=rim + 0.6)
    seal = p.box('X5', 'O5', t, rim + 0.25, kind='run')
    f = p.fight('O5', 'X5', r3(seal + 0.1), 0.5, 0.3)
    p.crash('O4', t, [(-4.5, 2.2)], 'run', until=rim + 0.6)
    p.box('X4', 'O4', t, rim + 0.3, kind='run')
    p.crash('O2', t, [(4.0, 4.8)], 'jog', until=rim + 0.6)
    p.box('X2', 'O2', t, rim + 0.3, kind='run')
    p.move('O1', r3(t + 0.2), [(-0.3, 7.5)], 'jog', tag='balance')
    p.box('X1', 'O1', r3(t + 0.2), rim + 0.3, kind='run')
    p.move('O3', r3(rel + 0.7), [(-4.6, 5.7)], 'jog', tag='follow the shot')
    p.box('X3', 'O3', r3(rel + 0.75), rim + 0.3, kind='adjust')
    catch = p.pursue('X5', r3(max(f, rim + 0.1)), (1.15, 2.4), 'adjust', arrive=rim + 0.75)
    p.grab('X5', catch, H=0.45)
    c2 = p.outlet('X5', 'X1', r3(catch + 1.5), (-5.9, 8.4), run_to=[(-5.0, 10.8), (-3.6, 13.1)])
    return reg(p, end=c2 + 2.2)


def g2(pid='e2al52-g2', title='E2AL-052 game 2: weak-side rebound after a perimeter shot'):
    off = dict(FOUR_IN)
    p = setup(pid, title, ball='O1', key='TOP', deff=top_def())
    c = swing(p, off, [('O1', 'O3'), ('O3', 'O1'), ('O1', 'O2')], t=0.8, gap=1.3)
    contest(p, 'X2', 'O2', r3(c - 0.2), 1.0)
    rel = r3(c + 0.65)
    p.hold_to(rel)
    rim = p.miss_toward('O2', rel, (-3.2, 3.55), mag=0.2, three=True)
    t = r3(rel + 0.05)
    p.crash('O5', r3(t + 0.35), [(2.25, 2.8)], 'adjust', until=rim + 0.6)
    p.box('X5', 'O5', t, rim + 0.3, kind='run')
    p.crash('O4', t, [(-4.5, 2.0)], 'run', until=rim + 0.6)
    p.box('X4', 'O4', t, rim + 0.3, kind='run')
    p.crash('O3', t, [(-3.9, 5.0)], 'run', until=rim + 0.6)
    p.box('X3', 'O3', t, rim + 0.2, kind='run')
    p.move('O1', r3(t + 0.2), [(0.3, 7.5)], 'jog', tag='balance')
    p.box('X1', 'O1', r3(t + 0.2), rim + 0.3, kind='run')
    p.move('O2', r3(rel + 0.7), [(4.6, 5.8)], 'jog', tag='follow the shot')
    p.box('X2', 'O2', r3(rel + 0.75), rim + 0.3, kind='adjust')
    catch = p.pursue('X3', r3(rim + 0.1), (-3.2, 3.85), 'run', arrive=rim + 1.05)
    p.grab('X3', catch, H=0.35)
    c2 = p.outlet('X3', 'X1', r3(catch + 1.4), (-5.7, 8.9), run_to=[(-4.6, 11.2), (-3.0, 13.2)])
    return reg(p, end=c2 + 2.2, long_=('X3',))


def g3(pid='e2al52-g3', title='E2AL-052 game 3: rebounding after coordinated rotations'):
    """five out. O2 drives baseline, X4 traps the box, X3 sinks, X1 fills; kick-out to the left corner O4: X3 rotates up
    (closeout) and contests; O4 shoots. Nearest threats: X4 boxes O2 (the driver), X3 the shooter, X2 finds O3, X5 O5,
    X1 O1. The miss comes off right: X5 secures."""
    from helpkit import drive_baseline, trap_box, sink_fill, closeout
    off = dict(FIVE_OUT)
    p = setup(pid, title, ball='O2', key='R_WING', off=off)
    p.hold_to(0.8)
    e = drive_baseline(p, 0.8, holder='O2', path=((5.6, 5.3), (5.15, 3.55), (4.2, 2.7), (3.5, 2.5)))
    trap_box(p, 1.15, 'X4', at=(2.45, 2.7))
    p.guard('X4', 'O2', 1.15)
    sink_fill(p, 1.25, sink=('X3', (-1.7, 2.9)), fill=('X1', (0.4, 5.5)))
    c = p.pass_('O2', 'O4', r3(e + 0.15), style='chest', mark='p_kick')
    closeout(p, 'X3', r3(e + 0.25), toward(off['O4'], RIM, 1.0))
    p.guard('X3', 'O4', e)
    p.move('X1', r3(e + 0.35), [(-2.6, 5.3)], 'run', tag='rotate')
    p.move('X2', r3(e + 0.3), [(2.2, 4.3)], 'run', tag='recover')
    rel = r3(c + 0.55)
    p.hold_to(rel)
    rim = p.miss_toward('O4', rel, (2.55, 1.75))
    t = r3(rel + 0.05)
    p.crash('O2', t, [(2.6, 3.45)], 'adjust', until=rim + 0.6)
    p.box('X4', 'O2', t, rim + 0.3, kind='adjust')
    p.guard('X4', 'O2', t)
    p.crash('O3', t, [(-3.3, 5.0)], 'run', until=rim + 0.6)
    p.box('X1', 'O3', r3(t + 0.05), rim + 0.3, kind='run')
    p.guard('X1', 'O3', t)
    p.crash('O5', t, [(4.6, 2.5)], 'run', until=rim + 0.6)
    p.box('X5', 'O5', t, rim + 0.2, kind='run')
    p.move('O1', r3(t + 0.2), [(0.3, 7.4)], 'jog', tag='balance')
    p.box('X2', 'O1', r3(t + 0.2), rim + 0.3, kind='run')
    p.guard('X2', 'O1', t)
    p.move('O4', r3(rel + 0.7), [(-5.9, 2.0)], 'jog', tag='follow the shot')
    p.box('X3', 'O4', r3(rel + 0.75), rim + 0.3, kind='adjust')
    catch = p.pursue('X5', r3(rim + 0.1), (2.55, 1.75), 'run', arrive=rim + 0.85)
    p.grab('X5', catch)
    return reg(p, end=catch + 1.6)


def g4(pid, title, good):
    """O1 three from the top after a swing; O5 vs X5 at the post. bad: X5 ball-watches, O5 walks in, rebounds, putback.
    good: X5 finds, hits, holds; X5 secures and outlets."""
    off = dict(FOUR_IN)
    p = setup(pid, title, ball='O1', key='TOP', deff=top_def())
    c = swing(p, off, [('O1', 'O2'), ('O2', 'O1')], t=0.8, gap=1.3)
    contest(p, 'X1', 'O1', r3(c - 0.2), 1.0)
    rel = r3(c + 0.7)
    p.hold_to(rel)
    rim = p.miss_toward('O1', rel, (0.95, 2.3), mag=0.15, three=True)
    t = r3(rel + 0.05)
    p.crash('O4', t, [(-4.5, 2.1)], 'run', until=rim + 0.6)
    p.box('X4', 'O4', t, rim + 0.3, kind='run')
    p.crash('O3', t, [(-3.6, 4.5)], 'run', until=rim + 0.6)
    p.box('X3', 'O3', t, rim + 0.3, kind='run')
    p.crash('O2', t, [(3.8, 4.7)], 'run', until=rim + 0.6)
    p.box('X2', 'O2', t, rim + 0.3, kind='run')
    p.move('O1', r3(rel + 0.7), [(0.2, 7.9)], 'jog', tag='follow the shot')
    p.box('X1', 'O1', r3(rel + 0.75), rim + 0.3, kind='adjust')
    if not good:
        watch(p, ['X5'], t, rim + 1.0)
        p.move('X5', r3(t + 0.3), [(1.6, 3.4)], 'adjust', tag='ball-watching')
        p.crash('O5', r3(t + 0.25), [(1.35, 2.4)], 'run', until=rim + 0.8)
        catch = r3(rim + 0.6)
        p.grab('O5', catch, H=0.45, kind='off', note='X5 ball-watched')
        e = putback(p, 'O5', catch, finish=(0.4, 1.75))
        return reg(p, end=e + 1.2)
    p.crash('O5', r3(t + 0.35), [(1.7, 2.85)], 'adjust', until=rim + 0.6)
    seal = p.box('X5', 'O5', t, rim + 0.25, kind='run')
    p.mark('seal', seal)
    catch = p.pursue('X5', r3(rim + 0.08), (1.05, 2.45), 'adjust', arrive=rim + 0.65)
    p.grab('X5', catch, H=0.45)
    c2 = p.outlet('X5', 'X1', r3(catch + 1.5), (-5.0, 8.6), run_to=[(-4.2, 10.9), (-2.8, 13.1)])
    return reg(p, end=c2 + 2.0)


ALLF = lambda: [
    second, recog,
    lambda: box_play('e2al52-box', 'E2AL-052 box-out sequence: locate, contact, hold, pursue'),
    lambda: box_play('e2al52-box-hold', 'E2AL-052 wrong: holding (foul)', 'hold'),
    lambda: box_play('e2al52-box-push', 'E2AL-052 wrong: pushing under the rim (foul)', 'push'),
    lambda: box_play('e2al52-m-turn', 'E2AL-052 mistake: turning to the rim too early', 'turn'),
    lambda: post('e2al52-post', 'E2AL-052 interior: meet early, seal, a teammate digs in', True),
    lambda: post('e2al52-post-late', 'E2AL-052 interior: too late, he is already deep', False),
    ws_corner, ws_top,
    lambda: long_('e2al52-long', 'E2AL-052 long rebound: guards hold the elbow area'),
    lambda: long_('e2al52-leak', 'E2AL-052 mistake: releasing into transition early', True),
    rot_pnr, rot_help, rot_switch, rot_close, rot_xout,
    secure, lambda: secure('e2al52-outlet-bad', 'E2AL-052 mistake: outlet before the ball is secure', True),
    m_assume, m_weak,
    g1, g2, g3,
    lambda: g4('e2al52-g4-bad', 'E2AL-052 game 4: failed box-out, second chance', False),
    lambda: g4('e2al52-g4', 'E2AL-052 game 4 corrected: find, hit, hold, secure', True),
]


# ================================================================================ ch2: recognizing the shot (template play)
def recog(pid='e2al52-recog', title='E2AL-052 the shot goes up: find, hit, hold, pursue'):
    p = setup(pid, title, ball='O2')
    rel = 1.7
    p.hold_to(rel)
    contest(p, 'X2', 'O2', 0.9, 1.05)
    rim = p.miss_toward('O2', rel, (-1.5, 2.6))
    t = r3(rel + 0.08)
    # crashers stop where the box-out meets them
    p.crash('O5', t + 0.45, [(2.25, 2.8)], 'adjust', until=rim + 0.6)
    p.crash('O3', t, [(-3.6, 4.4)], 'run', until=rim + 0.6)
    p.crash('O4', t, [(-4.7, 1.9)], 'run', until=rim + 0.6)
    p.move('O1', t + 0.1, [(0.3, 7.6)], 'jog', tag='balance')
    p.box('X5', 'O5', t, rim + 0.3, kind='run')
    p.box('X3', 'O3', t + 0.05, rim + 0.3, kind='run')
    p.box('X4', 'O4', t + 0.05, rim + 0.3, kind='run')
    p.box('X2', 'O2', t + 0.35, rim + 0.3, kind='adjust')
    p.box('X1', 'O1', t + 0.15, rim + 0.3, kind='run')
    p.mark('find', t)
    p.mark('hit', p.boxes[0]['seal'])
    catch = p.pursue('X4', r3(rim + 0.12), (-2.3, 2.3), 'run', arrive=rim + 0.95)
    p.grab('X4', catch)
    return reg(p, end=catch + 1.6)



if __name__ == '__main__':
    only = sys.argv[1:]
    for i, f in enumerate(ALLF()):
        if not only or str(i) in only:
            f()
    idx = os.path.join(HERE, 'plays-index.json')
    old = json.load(open(idx)) if os.path.exists(idx) and only else {}
    old.update(ALL)
    json.dump(old, open(idx, 'w'), indent=1)
    for r in REB_LOG:
        print('REB', r['play'], r['player'], 'at', r['at'], 'd', r['d'], 'T', r['T'], 'v', r['v'], 'cos', r['dir_cos'], 'arr', r['arrive'], 'c', r['t1'], 'OK' if r['ok'] else 'BAD')
    json.dump(REB_LOG, open(os.path.join(HERE, 'rebounds.json'), 'w'), indent=1)
    print(len(ALL), 'plays')
