#!/usr/bin/env python3
"""E2A COACHING LAB 001 V003 - GAME TO TRAINING. The same drill as V002 (exact rules: cl001v2/plays.py), now run by a COACH on a practice court.

  cl3-game   THE GAME PROBLEM, a real fast break: #1 drives into both defenders and picks the ball up, two team-mates are alone. FREEZE = mark 'FREEZE'. After it the same bodies are in the
             practice court: #1 gives the ball to the coach, everybody jogs to his place of the drill
  cl3-early  the coach starts the rep with a pass; THE ERROR: the pass leaves before anybody guards the ball. The coach stops the rep
  cl3-rep    the rep done well: drive until #4 commits, pass, extra pass, lay-up
  cl3-2v1    THE PROGRESSION: the two defenders attack the other basket, only #1 sprints back; three new players step on
PEOPLE keep the digit of their id: #1 = O1 / X1, #2 = O2 / X2, #3 = O3 / X3, #4 = X2 / O2, #5 = X5 / O5, #6 = X3 / O3, #7 = O5 / X5, #8 = X1 / O1, COACH = O4 always, X4 is never drawn.
  `signs` of a play = gestures of the coach, written into the finished bodies by tools/gev2/pieces/coach_signs.py
  python3 template/tactical/episodes/coachinglab/cl001v3/plays.py
"""
import copy, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', 'cl001v2')]
import importlib.util  # noqa: E402
spec = importlib.util.spec_from_file_location('cl2plays', os.path.join(HERE, '..', 'cl001v2', 'plays.py'))
V2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V2)
from cl_play import CLPlay, flow, r3, mirror_pt  # noqa: E402
from helpkit import toward  # noqa: E402

COACH, RIM, T0 = 'O4', V2.RIM, V2.T0
CAST_A = {'O1': 1, 'O2': 2, 'O3': 3, 'X2': 4, 'X5': 5, 'X3': 6, 'O5': 7, 'X1': 8, 'O4': 9}
CAST_B = {'X1': 1, 'X2': 2, 'X3': 3, 'O2': 4, 'O5': 5, 'O3': 6, 'X5': 7, 'O1': 8, 'O4': 9}
QUEUE = {'X3': (8.6, 15.7), 'O5': (8.65, 17.0), 'X1': (8.6, 18.3)}
C0, WATCH = (1.75, 16.0), (8.3, 9.7)            # where he starts the rep, where he watches it
SIGNS = {}


# play files keep x to the left of the coach positive (engine x = - sx)
def sign(p, kind, t0, t1, at=None, hand='R'):
    SIGNS.setdefault(p.pid, []).append({'player': COACH, 'sign': kind, 'from': r3(t0), 'to': r3(t1), 'hand': hand, **({'at': [-at[0], *at[1:]]} if at else {})})


def base(pid, title):
    """everybody in his place; the coach starts the rep with a short pass to #1, then walks to the side line"""
    p = CLPlay(pid.replace('cl2-', 'cl3-'), title)
    p.secure_catch = 0.3
    o = {**{k: V2.START_O[k] for k in ('O1', 'O2', 'O3')}, 'O4': C0, 'O5': QUEUE['O5']}
    p.start(o, {'X2': V2.START_X['X2'], 'X5': V2.START_X['X5'], 'X1': QUEUE['X1'], 'X3': QUEUE['X3'], 'X4': (-9.6, 26.0)}, ball=COACH)
    p.retreat_face = True
    p.act('O1', {'from': 0.0, 'to': 2.7, 'type': 'face', 'face': COACH})
    p.act(COACH, {'from': 0.0, 'to': 2.7, 'type': 'face', 'face': 'O1'})
    c = p.pass_(COACH, 'O1', 1.9, style='chest', fl=0.42, mark='feed')
    p.mark('FEED_CATCH', c)
    p.hold_to(c + 0.55, 'O1')
    p.dribble_to(T0, 'O1')
    p.mark('start', T0)
    flow(p, COACH, r3(c + 0.3), [(4.6, 15.6), (7.7, 13.2), WATCH], v0=0.0, vmax=3.4, v_end=0.0, acc=2.8, dec=2.4, hold_ball=False)
    return p


def reg(p, cast, hide, end, **k):
    d = V2_reg(p, CAST_B if k.get('mirrored') else CAST_A, ('X4',), end, **k)
    d['signs'] = SIGNS.get(p.pid, [])
    json.dump(d, open(os.path.join(V2.PLAYS, p.pid + '.json'), 'w'), indent=1)
    return d


V2_reg = V2.reg
V2.base, V2.WAIT_A = base, ('O5', 'X1', 'X3', 'X4', COACH)


def early():
    V2.reg = lambda p, c, h, e, **k: stop(p, e, k)

    def stop(p, end, k):
        rel, c = p.marks['pass1'] if 'pass1' in p.marks else p.marks['CATCH1'] - 0.6, p.marks['CATCH1']
        s = r3(c + 0.35)
        p.mark('STOP', s)
        flow(p, COACH, r3(s - 0.45), [(7.3, 9.15), (6.7, 8.95)], v0=0.0, vmax=1.7, v_end=0.0, acc=2.4, dec=2.4, hold_ball=False)
        end = r3(max(end, s + 4.6))
        sign(p, 'stop', s - 0.1, s + 1.75)
        sign(p, 'point', s + 2.1, s + 4.3, at=[0.1, 8.2, 1.2])
        p.hold_to(end, 'O2')
        return reg(p, None, None, end, **k)
    return V2.early()


def rep():
    def done(p, c, h, end, **k):
        mk = p.marks['MAKE']
        sign(p, 'point', mk + 0.15, mk + 1.7, at=[2.0, 20.0, 1.7])
        return reg(p, c, h, r3(mk + 1.8), **k)
    V2.reg = done
    d = V2.rep()
    V2.reg = reg
    return d


def game():
    p = CLPlay('cl3-game', 'The game problem: #1 drives into two defenders, two team-mates are alone')
    p.secure_catch = 0.3
    p.start({'O1': (1.2, 21.5), 'O2': (5.4, 20.2), 'O3': (-5.2, 20.6), 'O5': (-2.4, 25.6), 'O4': (2.9, 10.4)},
            {'X2': (0.5, 12.4), 'X5': (-0.2, 8.0), 'X1': (3.0, 25.4), 'X3': (-0.4, 26.6), 'X4': (-9.6, 26.0)}, ball='O1')
    p.retreat_face = True
    s, STOP = 0.4, (-0.35, 5.75)
    p.dribble_to(s, 'O1')
    tb, _ = flow(p, 'O1', s, [(1.0, 18.0), (0.5, 13.0), (0.1, 9.0), STOP], v0=0.0, vmax=6.0, v_end=0.0, acc=5.0, dec=4.4)
    p.mark('PICK_UP', tb)
    flow(p, 'O2', r3(s - 0.1), [(5.9, 16.5), (6.0, 11.5), (5.7, 8.2), (5.2, 6.4)], v0=0.0, vmax=6.0, v_end=0.0, acc=5.0, dec=3.8, hold_ball=False)
    flow(p, 'O3', r3(s - 0.1), [(-5.9, 16.5), (-6.0, 11.5), (-5.8, 8.4), (-5.3, 6.9)], v0=0.0, vmax=6.0, v_end=0.0, acc=5.0, dec=3.8, hold_ball=False)
    flow(p, 'O5', s, [(-2.6, 22.6), (-2.6, 18.4)], v0=0.0, vmax=3.6, v_end=0.0, acc=4.4, dec=3.4, hold_ball=False)
    flow(p, 'X1', s, [(3.0, 22.4), (2.6, 19.2)], v0=0.0, vmax=3.4, v_end=0.0, acc=4.6, dec=3.4, hold_ball=False)
    flow(p, 'X3', s, [(-0.4, 23.6), (-0.2, 20.6)], v0=0.0, vmax=3.2, v_end=0.0, acc=4.6, dec=3.4, hold_ball=False)
    flow(p, 'X2', s, [(0.4, 9.2), (0.45, 6.6), (0.42, 5.05)], v0=0.0, vmax=3.7, v_end=0.0, acc=4.2, dec=3.6, hold_ball=False)
    V2.stance(p, 'X2', 'O1', tb - 1.5, tb + 1.4)
    p.guard('X2', 'O1', r3(tb - 1.5))
    flow(p, 'X5', r3(s + 0.2), [(-0.15, 4.6)], v0=0.0, vmax=3.0, v_end=0.0, acc=4.0, dec=3.4, hold_ball=False)
    flow(p, 'X5', r3(tb - 0.75), [(-1.15, 4.95)], v0=0.0, vmax=3.0, v_end=0.0, acc=5.0, dec=4.0, hold_ball=False)
    V2.stance(p, 'X5', 'O1', tb - 1.2, tb + 1.4)
    f = r3(tb + 0.3)
    p.mark('FREEZE', f)
    # from here on it is practice: the ball goes to the coach, everybody to his place
    p.act(COACH, {'from': 0.0, 'to': 60.0, 'type': 'face', 'face': 'O1'})
    g = r3(f + 1.0)
    sign(p, 'stop', f - 0.8, f + 0.55)
    p.act('O1', {'from': r3(f + 0.3), 'to': r3(g + 0.3), 'type': 'face', 'face': COACH})
    c = p.pass_('O1', COACH, g, style='chest', fl=0.6, mark='to_coach')
    flow(p, COACH, r3(c + 0.35), [(2.5, 13.0), C0], v0=0.0, vmax=2.7, v_end=0.0, acc=2.4, dec=2.4)
    out = lambda k, w, pts, v=2.9: flow(p, k, r3(f + w), pts, v0=0.0, vmax=v, v_end=0.0, acc=2.8, dec=2.6, hold_ball=False)  # noqa: E731
    out('O2', 0.75, [(5.8, 9.4), (5.7, 14.45)])
    out('O3', 0.85, [(-5.9, 9.8), (-5.7, 14.45)])
    out('O1', 1.35, [(-0.2, 8.4), (0.0, 14.55)])
    out('X2', 1.0, [(0.7, 6.3), (0.0, 7.6)], 2.2)
    out('X5', 1.05, [(-0.7, 3.9), (0.0, 2.75)], 2.2)
    out('O5', 0.7, [(2.6, 17.4), (8.65, 17.0)])
    out('X1', 0.6, [(5.6, 18.9), (8.6, 18.3)])
    out('X3', 0.65, [(4.4, 17.6), (8.6, 15.7)])
    p.claim(type='open', player='O2', at='FREEZE', min=3.0, says='#2 is alone when #1 stops between two')
    return reg(p, CAST_A, None, r3(c + 3.4))


def cont(dA):
    p = CLPlay('cl3-2v1', 'The progression: #4 and #5 attack the other basket 2v1, #1 is back alone')
    p.secure_catch = 0.3
    M = {k: mirror_pt((-w[-1][1], w[-1][2])) for k, w in dA['tracks'].items()}
    q = {k: mirror_pt(v) for k, v in QUEUE.items()}
    p.start({'O1': q['X1'], 'O2': (0.75, 25.35), 'O5': (-2.0, 22.7), 'O3': q['X3'], 'O4': mirror_pt(WATCH)},
            {'X1': M['O1'], 'X2': (-3.6, 24.3), 'X3': (2.6, 25.6), 'X4': (9.6, 2.0), 'X5': q['O5']}, ball='O2')
    p.retreat_face = True
    s = 0.55
    p.dribble_to(s, 'O2')
    p.mark('start', s)
    BH = [(1.0, 22.0), (0.9, 16.5), (1.2, 11.0), (1.75, 7.6), (1.85, 6.0)]
    STOP = BH[-1]
    eb, _ = flow(p, 'O2', s, BH, v0=0.0, vmax=5.4, v_end=0.0, acc=4.2, dec=3.4)
    p.mark('BH_STOP', eb)
    eback, _ = flow(p, 'X1', r3(s - 0.15), [(0.2, 15.0), (0.1, 9.0), (0.15, 4.4)], v0=0.0, vmax=6.5, v_end=0.0, acc=5.0, dec=3.8, hold_ball=False)
    p.mark('X1_BACK', eback)
    rel = r3(eb + 0.16)
    RUN = [(-2.7, 22.2), (-4.7, 18.6), (-5.6, 14.0), (-5.6, 10.0), (-5.0, 7.0), (-4.1, 4.7), (-3.3, 3.6)]
    lo, hi = 3.6, 6.4
    for _ in range(24):
        v = (lo + hi) / 2
        z = copy.deepcopy(p)
        e, _ = flow(z, 'O5', r3(s - 0.1), RUN, v0=0.0, vmax=v, v_end=3.0, acc=4.8, dec=3.0, hold_ball=False, over=0.3)
        lo, hi = (v, hi) if e > rel + 0.52 else (lo, v)
    ec, _ = flow(p, 'O5', r3(s - 0.1), RUN, v0=0.0, vmax=hi, v_end=3.0, acc=4.8, dec=3.0, hold_ball=False, over=0.3)
    tu = r3(max(eback + 0.1, eb - 1.15))
    eu, _ = flow(p, 'X1', tu, [toward(STOP, RIM, 1.08)], v0=0.0, vmax=3.0, v_end=0.0, acc=5.0, dec=4.4, hold_ball=False)
    p.mark('X1_COMMIT', tu)
    V2.stance(p, 'X1', 'O2', tu, eb + 1.4)
    p.guard('X1', 'O2', tu)
    p.act('O2', {'from': r3(rel - 0.3), 'to': r3(rel + 0.2), 'type': 'face', 'face': 'O5'})
    c = p.pass_('O2', 'O5', rel, style='bounce', fl=r3(max(0.5, ec - rel)), mark='pass')
    p.mark('CATCH', c)
    mk = p.layup('O5', c, finish=(-0.85, 2.15))
    p.mark('MAKE', mk)
    flow(p, 'X1', r3(rel + 0.3), [(-0.1, 3.3)], v0=0.0, vmax=4.0, v_end=0.0, acc=5.0, dec=4.5, hold_ball=False)
    p.act('X1', {'from': r3(mk - 0.6), 'to': r3(mk + 0.2), 'type': 'contest', 'face': 'O5'})
    # #2 and #3 stay at basket A: they are the next tandem
    flow(p, 'X2', 1.7, [(-1.6, 23.2), (0.0, 20.4)], v0=0.0, vmax=2.6, v_end=0.0, acc=2.5, dec=2.5, hold_ball=False)
    flow(p, 'X3', 0.9, [(1.0, 25.5), (0.0, 25.25)], v0=0.0, vmax=1.6, v_end=0.0, acc=2.5, dec=2.5, hold_ball=False)
    # the next three step on when the ball has crossed half court; the coach calls them
    t3 = r3(s + 5.0)
    for k, a, w in (('O1', (-5.7, 13.6), 0.5), ('X5', (0.0, 13.45), 0.4), ('O3', (5.7, 13.55), 1.3)):
        b = p.pos(k)
        flow(p, k, r3(t3 - w), [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.5 * w), a], v0=0.0, vmax=3.4 + 0.6 * w, v_end=0.0, acc=3, dec=3, hold_ball=False)
    flow(p, COACH, 1.2, [(-8.2, 16.4), (-7.9, 13.0)], v0=0.0, vmax=2.4, v_end=0.0, acc=2.2, dec=2.2, hold_ball=False)
    sign(p, 'point', 0.1, 1.5, at=[0.4, 8.0, 1.7])
    sign(p, 'point', t3 - 0.7, t3 + 1.2, at=[0.0, 13.4, 1.3])
    sign(p, 'point', mk + 0.5, mk + 2.2, at=[0.0, 13.4, 1.5])
    V2.idle(p, ('X2', 'X3', 'O1', 'O3', 'X5', 'O4', 'X4'))
    p.claim(type='open', player='O5', at='pass_c', min=1.4, says='#1 is on the ball: #5 catches alone')
    return reg(p, CAST_B, None, r3(mk + 4.6), keep=('O5', 'O2', 'X1'), mirrored=True)


if __name__ == '__main__':
    for d in (game(), early(), rep()):
        print(d['id'], round(d['duration'], 2), {m: round(t, 2) for m, t in d['marks'].items()}, d['signs'])
    d = cont(d)
    print(d['id'], round(d['duration'], 2), {m: round(t, 2) for m, t in d['marks'].items()}, d['signs'])
