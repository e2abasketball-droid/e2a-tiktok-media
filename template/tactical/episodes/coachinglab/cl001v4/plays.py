#!/usr/bin/env python3
"""E2A COACHING LAB 001 V004 - the drill of V002 / V003 (exact rules: cl001v2/plays.py), written again so that the FILM can run in real time.

What changed against cl001v3/plays.py, and why:
  coach       feeds from behind half court and behind the right wing (0.6 m inside the side line), steps OUTSIDE the lines as soon as #1 has the ball, walks up the side line, stops the rep from there. He never runs with the players
  set-up      3.5 s of live waiting before the feed: the film no longer needs slow motion there
  cl4-rep     #2 attacks #5 at once after the catch (0.5 s shorter): drive, pass, catch, extra pass and lay-up fit into ONE uncut shot
  cl4-early   after the stop the ball really goes back to #1 and everybody returns to the line: the reset is seen, not said
  cl4-2v1     starts from the places where the rep ended and lasts as long as the voice needs: 36.2 s to the end is one piece of time
  waiting     the next three stand at the LEFT side line, the coach at the right one
PEOPLE keep the digit of their id: #1 = O1 / X1, #2 = O2 / X2, #3 = O3 / X3, #4 = X2 / O2, #5 = X5 / O5, #6 = X3 / O3, #7 = O5 / X5, #8 = X1 / O1, COACH = O4 always, X4 is never drawn.
  python3 template/tactical/episodes/coachinglab/cl001v4/plays.py
"""
import copy, json, math, os, sys
import importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', 'cl001v2')]
spec = importlib.util.spec_from_file_location('cl2plays', os.path.join(HERE, '..', 'cl001v2', 'plays.py'))
V2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V2)
from cl_play import CLPlay, flow, r3, mirror_pt  # noqa: E402
from helpkit import toward  # noqa: E402

COACH, RIM, PLAYS = 'O4', V2.RIM, V2.PLAYS
CAST_A = {'O1': 1, 'O2': 2, 'O3': 3, 'X2': 4, 'X5': 5, 'X3': 6, 'O5': 7, 'X1': 8, 'O4': 9}
CAST_B = {'X1': 1, 'X2': 2, 'X3': 3, 'O2': 4, 'O5': 5, 'O3': 6, 'X5': 7, 'O1': 8, 'O4': 9}
QUEUE = {'X3': (-8.6, 15.6), 'O5': (-8.65, 17.0), 'X1': (-8.6, 18.4)}
FEED, WATCH = (6.9, 16.9), (8.35, 13.9)        # behind the right wing; outside the side line (7.5)
FEED_AT = 3.95
START = {'O1': (0.0, 14.55), 'O2': (5.7, 14.45), 'O3': (-5.7, 14.45), 'X2': (0.0, 7.6), 'X5': (0.0, 2.75)}
SIGNS, stance = {}, V2.stance


def sign(p, kind, t0, t1, at=None, hand='R', who=COACH, **q):
    """play files keep x to the left of the coach positive (engine x = - sx)"""
    SIGNS.setdefault(p.pid, []).append({'player': who, 'sign': kind, 'from': r3(t0), 'to': r3(t1), 'hand': hand, **({'at': [-at[0], *at[1:]]} if at else {}), **q})


def go(p, k, t, pts, v, acc=4.4, dec=3.4, v_end=0.0, **q):
    return flow(p, k, r3(t), pts, v0=0.0, vmax=v, v_end=v_end, acc=acc, dec=dec, hold_ball=False, **q)


def reg(p, cast, end, mirrored=False, **k):
    d = V2.reg(p, cast, ('X4',), end, mirrored=mirrored, **k)
    d['signs'] = SIGNS.get(p.pid, [])
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    return d


def base(pid, title, watch=WATCH):
    p = CLPlay(pid, title)
    p.secure_catch = 0.3
    p.start({**{k: START[k] for k in ('O1', 'O2', 'O3')}, 'O4': FEED, 'O5': QUEUE['O5']}, {'X2': START['X2'], 'X5': START['X5'], 'X1': QUEUE['X1'], 'X3': QUEUE['X3'], 'X4': (-9.6, 26.0)}, ball=COACH)
    p.retreat_face = True
    p.act('O1', {'from': 0.0, 'to': r3(FEED_AT + 0.9), 'type': 'face', 'face': COACH})
    p.act(COACH, {'from': 0.0, 'to': r3(FEED_AT + 0.7), 'type': 'face', 'face': 'O1'})
    c = p.pass_(COACH, 'O1', FEED_AT, style='chest', fl=0.62, mark='feed')
    p.mark('FEED_CATCH', c)
    p.hold_to(r3(c + 0.45), 'O1')
    T0 = r3(c + 1.05)
    p.dribble_to(T0, 'O1')
    p.mark('start', T0)
    # he walks, he never runs: the play passes him
    go(p, COACH, c + 0.35, [(8.2, 15.4), watch], 1.7, acc=1.8, dec=1.8)
    V2.idle(p, ('O5', 'X1', 'X3', 'X4', COACH))
    return p, T0


def lanes(p, T0, **k):
    p2, _ = go(p, 'O2', T0 - 0.1, k.get('right', [(5.95, 12.0), (5.9, 9.4), (5.55, 7.3)]), k.get('v', 5.6), v_end=k.get('v_end', 0.0))
    go(p, 'O3', T0 - 0.1, [(-5.95, 12.0), (-5.9, 9.4), (-5.7, 7.4)], 5.6)
    return p2


def rep():
    p, T0 = base('cl4-rep', 'The rep: attack until #4 commits, pass; #5 leaves the rim, extra pass, lay-up')
    STOP, MEET, C2, PICK, C3 = (0.12, 8.55), (-0.12, 7.42), (4.7, 5.9), (3.45, 4.35), (-1.25, 2.35)
    tb, _ = flow(p, 'O1', T0, [*V2.BALL_IN, STOP], v0=0.0, vmax=4.8, v_end=0.0, acc=4.2, dec=4.0)
    p.mark('BALL_STOP', tb)
    tu = r3(tb - 0.8)
    p.move('X2', r3(tu - 0.75), [(0.0, 6.85)], 'adjust', tag='gives a step')
    e1, _ = go(p, 'X2', tu, [MEET], 2.4, acc=5.0, dec=4.0)
    p.mark('X4_COMMIT', tu)
    p.mark('X4_SET', e1)
    stance(p, 'X2', 'O1', tu, tb + 0.45, width=1.15, dip=0.14)
    p.guard('X2', 'O1', tu)
    p.move('X5', r3(tb - 1.1), [(0.4, 2.85)], 'adjust', tag='protects the rim')
    rel1 = r3(max(tb, e1) + 0.18)
    e2 = lanes(p, T0, right=[(5.95, 12.0), (5.9, 9.6), (5.6, 7.6), C2], v_end=2.4, v=5.2)
    p.act('O1', {'from': r3(tb - 0.35), 'to': r3(rel1 + 0.2), 'type': 'face', 'face': 'O2'})
    c1 = p.pass_('O1', 'O2', rel1, style='chest', fl=r3(max(0.5, e2 - rel1)), mark='pass1')
    p.mark('CATCH1', c1)
    t5 = r3(rel1 + 0.16)
    e5, _ = go(p, 'X5', t5, [(1.3, 3.1), toward(PICK, RIM, 1.1)], 4.9, acc=6.6, dec=4.6)
    p.mark('X5_LEAVES', t5)
    p.mark('X5_SET', e5)
    stance(p, 'X5', 'O2', t5 + 0.35, e5 + 1.4)
    p.guard('X5', 'O2', t5)
    td = r3(c1 + 0.24)
    end2 = p.dribble('O2', td, r3(max(e5 - 0.05, td + 0.6)), [PICK], 'run')
    p.mark('O2_PICK', end2)
    rel2 = r3(end2 + 0.36)                                    # time to gather the ball and bring it over the head (0.12 s in V003: the ball jumped 0.9 m in two frames)
    PATH, fl2 = [(-4.1, 5.0), (-2.4, 3.2), C3], 0.5
    tc = r3(p.m['O3'].t + 0.02)
    for k in range(80):
        t0 = r3(max(c1 - 0.6, p.m['O3'].t + 0.02) + k * 0.03)
        q = copy.deepcopy(p)
        e, _ = go(q, 'O3', t0, PATH, 5.4, acc=6.0, dec=4.0, v_end=2.2, over=0.3)
        tc = t0
        if e >= rel2 + fl2 - 0.01:
            break
    e3, _ = go(p, 'O3', tc, PATH, 5.4, acc=6.0, dec=4.0, v_end=2.2, over=0.3)
    p.mark('O3_CUT', tc)
    p.act('O2', {'from': r3(rel2 - 0.3), 'to': r3(rel2 + 0.2), 'type': 'face', 'face': 'O3'})
    c2 = p.pass_('O2', 'O3', rel2, style='overhead', arc=2.9, fl=r3(e3 - rel2), mark='pass2', min_hold=0.5)
    p.ball[-1]['overTrap'] = ['X5']
    p.mark('CATCH2', c2)
    go(p, 'X2', rel1 + 0.4, [(-0.4, 6.2), (-0.95, 4.2)], 5.0, acc=5.0, dec=4.6)
    mk = p.layup('O3', c2, finish=(-0.72, 1.98))
    p.mark('MAKE', mk)
    p.act('X2', {'from': r3(c2 - 0.1), 'to': r3(mk + 0.2), 'type': 'contest', 'face': 'O3'})
    p.move('O1', r3(rel1 + 0.5), [(0.6, 7.6), (0.7, 6.3)], 'jog', tag='follows his pass')
    # he shows the open wing and claps for the decision
    sign(p, 'show', rel1 - 0.35, c1 + 0.75, at=[4.9, 6.2, 1.2], hand='L')
    sign(p, 'clap', mk - 0.1, mk + 0.9)
    p.claim(type='open', player='O2', at='pass1_c', min=2.0, says='#4 is on the ball: #2 catches alone')
    p.claim(type='open', player='O3', at='pass2_c', min=1.5, says='#5 has left the rim: #3 catches alone')
    return reg(p, CAST_A, r3(mk + 0.9), keep=('O3',), smooth_until={'O3': r3(tc - 0.1)})


def early():
    p, T0 = base('cl4-early', 'Too early: the pass leaves before anybody guards the ball, the defence has time. STOP, RESET', (8.3, 14.7))
    tb, _ = flow(p, 'O1', T0, [*V2.BALL_IN, (0.08, 10.2)], v0=0.0, vmax=4.6, v_end=0.0, acc=4.2, dec=4.4)
    p.mark('BALL_STOP', tb)
    rel, C = r3(tb + 0.12), (5.55, 7.3)
    e2 = lanes(p, T0)
    p.act('O1', {'from': r3(tb - 0.3), 'to': r3(rel + 0.2), 'type': 'face', 'face': 'O2'})
    c = p.pass_('O1', 'O2', rel, style='chest', fl=r3(max(0.55, e2 - rel)), mark='pass1')
    p.mark('CATCH1', c)
    e5, _ = go(p, 'X5', rel + 0.2, [(2.1, 4.1), toward(C, RIM, 1.3)], 4.9, acc=6.0, dec=4.2)
    p.mark('X5_SET', e5)
    stance(p, 'X5', 'O2', rel + 0.6, e5 + 0.9)
    p.guard('X5', 'O2', r3(rel + 0.2))
    e4, _ = go(p, 'X2', rel + 0.2, [(0.1, 6.2), (0.35, 4.3)], 4.4, acc=5.5, dec=4.2)
    p.mark('X4_DROP', e4)
    stance(p, 'X2', 'O2', e4 - 0.4, e4 + 0.9)
    s = r3(rel + 0.62)
    p.mark('STOP', s)
    go(p, COACH, s - 0.1, [(7.95, 13.2)], 1.5, acc=2.4, dec=2.2)
    p.move('O1', r3(rel + 0.6), [(0.3, 9.6)], 'jog', tag='follows')
    # RESET: the ball goes back to #1, everybody returns to his place
    b = r3(max(e5, e4) + 1.0)
    p.mark('BACK', b)
    p.hold_to(b, 'O2')
    p.act('O2', {'from': r3(b - 0.4), 'to': r3(b + 0.2), 'type': 'face', 'face': 'O1'})
    p.act('O1', {'from': r3(s + 0.4), 'to': r3(b + 0.7), 'type': 'face', 'face': 'O2'})
    k = p.pass_('O2', 'O1', b, style='chest', fl=0.55, mark='back')
    p.mark('RESET', k)
    p.hold_to(r3(k + 0.3), 'O1')
    flow(p, 'O1', r3(k + 0.35), [(0.15, 12.0), (0.0, 14.55)], v0=0.0, vmax=2.7, v_end=0.0, acc=2.6, dec=2.6)
    go(p, 'O2', b + 0.45, [(5.9, 10.0), START['O2']], 3.0, acc=2.8, dec=2.6)
    go(p, 'O3', b - 0.2, [(-5.9, 10.0), START['O3']], 3.0, acc=2.8, dec=2.6)
    go(p, 'X2', b + 0.1, [(0.1, 6.0), START['X2']], 2.3, acc=2.6, dec=2.4)
    go(p, 'X5', b + 0.15, [(2.0, 3.8), START['X5']], 2.3, acc=2.6, dec=2.4)
    sign(p, 'stop', s - 0.15, s + 1.35)
    sign(p, 'hip', s + 1.75, b - 0.7, hand='R')
    sign(p, 'point', b - 0.55, b + 1.6, at=[0.0, 8.6, 0.9], soft=0.6)
    return reg(p, CAST_A, r3(k + 3.4))


def game():
    p = CLPlay('cl4-game', 'The game problem: #1 drives into two defenders, two team-mates are alone')
    p.secure_catch = 0.3
    CO = (8.25, 10.4)
    p.start({'O1': (1.2, 21.5), 'O2': (5.4, 20.2), 'O3': (-5.2, 20.6), 'O5': (-2.4, 25.6), 'O4': CO}, {'X2': (0.5, 12.4), 'X5': (-0.2, 8.0), 'X1': (3.0, 25.4), 'X3': (-0.4, 26.6), 'X4': (-9.6, 26.0)}, ball='O1')
    p.retreat_face = True
    s, STOP = 0.4, (-0.35, 5.75)
    p.dribble_to(s, 'O1')
    tb, _ = flow(p, 'O1', s, [(1.0, 18.0), (0.5, 13.0), (0.1, 9.0), STOP], v0=0.0, vmax=6.0, v_end=0.0, acc=5.0, dec=4.4)
    p.mark('PICK_UP', tb)
    go(p, 'O2', s - 0.1, [(5.9, 16.5), (6.0, 11.5), (5.7, 8.2), (5.2, 6.4)], 6.0, acc=5.0, dec=3.8)
    go(p, 'O3', s - 0.1, [(-5.9, 16.5), (-6.0, 11.5), (-5.8, 8.4), (-5.3, 6.9)], 6.0, acc=5.0, dec=3.8)
    go(p, 'O5', s, [(-2.6, 22.6), (-2.6, 18.4)], 3.6)
    go(p, 'X1', s, [(3.0, 22.4), (2.6, 19.2)], 3.4, acc=4.6)
    go(p, 'X3', s, [(-0.4, 23.6), (-0.2, 20.6)], 3.2, acc=4.6)
    go(p, 'X2', s, [(0.4, 9.2), (0.45, 6.6), (0.42, 5.05)], 3.7, acc=4.2, dec=3.6)
    stance(p, 'X2', 'O1', tb - 1.5, tb + 1.4)
    p.guard('X2', 'O1', r3(tb - 1.5))
    go(p, 'X5', s + 0.2, [(-0.15, 4.6)], 3.0, acc=4.0)
    go(p, 'X5', tb - 0.75, [(-1.15, 4.95)], 3.0, acc=5.0, dec=4.0)
    stance(p, 'X5', 'O1', tb - 1.2, tb + 1.4)
    f = r3(tb + 0.3)
    p.mark('FREEZE', f)
    p.act('O2', {'from': r3(tb - 0.9), 'to': r3(f + 1.5), 'type': 'face', 'face': 'O1'})
    p.act('O3', {'from': r3(tb - 0.9), 'to': r3(f + 1.5), 'type': 'face', 'face': 'O1'})
    sign(p, 'call', tb - 0.75, f + 0.9, who='O2', hand='L')
    # from here on it is practice: the ball goes to the coach at the side line, everybody jogs to his place of the drill
    p.act(COACH, {'from': 0.0, 'to': 60.0, 'type': 'face', 'face': 'O1'})
    sign(p, 'stop', f - 0.9, f + 0.42)
    g = r3(f + 0.95)
    p.act('O1', {'from': r3(f + 0.25), 'to': r3(g + 0.3), 'type': 'face', 'face': COACH})
    c = p.pass_('O1', COACH, g, style='chest', fl=0.8, mark='to_coach')
    flow(p, COACH, r3(c + 0.4), [(8.2, 14.6), FEED], v0=0.0, vmax=2.4, v_end=0.0, acc=2.2, dec=2.2)
    out = lambda k, w, pts, v=3.0: go(p, k, f + w, pts, v, acc=2.8, dec=2.6)  # noqa: E731
    out('O2', 1.75, [(5.8, 9.4), START['O2']], 3.4)
    out('O3', 0.6, [(-5.9, 9.8), START['O3']])
    out('O1', 1.3, [(-0.2, 8.4), START['O1']], 3.4)
    out('X2', 1.15, [(0.7, 6.3), START['X2']], 2.2)
    out('X5', 1.2, [(-0.7, 3.9), START['X5']], 2.2)
    out('O5', 0.5, [(-5.6, 17.6), QUEUE['O5']])
    out('X1', 0.4, [(-3.2, 20.2), QUEUE['X1']], 3.4)
    out('X3', 0.45, [(-4.6, 18.6), QUEUE['X3']], 3.2)
    p.claim(type='open', player='O2', at='FREEZE', min=3.0, says='#2 is alone when #1 stops between two')
    return reg(p, CAST_A, r3(c + 4.4))


def cont(dA):
    """the other basket. It begins where the rep ended (0.35 s after the ball went in): #4 has it out of the net"""
    p = CLPlay('cl4-2v1', 'The progression: #4 and #5 attack the other basket 2v1, #1 is back alone')
    p.secure_catch = 0.3
    M = {k: mirror_pt((-w[-1][1], w[-1][2])) for k, w in dA['tracks'].items()}
    q = {k: mirror_pt(v) for k, v in QUEUE.items()}
    p.start({'O1': q['X1'], 'O2': (0.55, 25.2), 'O5': M['X5'], 'O3': q['X3'], 'O4': mirror_pt(WATCH)}, {'X1': M['O1'], 'X2': M['O2'], 'X3': M['O3'], 'X4': (9.6, 2.0), 'X5': q['O5']}, ball='O2')
    p.retreat_face = True
    s = 0.95
    p.dribble_to(s, 'O2')
    p.mark('start', s)
    BH = [(1.0, 22.0), (0.9, 16.5), (1.2, 11.0), (1.75, 7.6), (1.85, 6.0)]
    STOP, WANT = BH[-1], 6.62                                                         # when he stops: the voice wants the pass at 43 s of the film
    lo, hi = 3.4, 6.0
    for _ in range(24):
        v = (lo + hi) / 2
        z = copy.deepcopy(p)
        e, _ = flow(z, 'O2', s, BH, v0=0.0, vmax=v, v_end=0.0, acc=3.8, dec=3.4)
        lo, hi = (v, hi) if e > WANT else (lo, v)
    eb, _ = flow(p, 'O2', s, BH, v0=0.0, vmax=hi, v_end=0.0, acc=3.8, dec=3.4)
    p.mark('BH_STOP', eb)
    eback, _ = go(p, 'X1', 1.0, [(0.1, 17.0), (0.0, 9.0), (0.1, 4.3)], 6.2, acc=5.0, dec=3.8)
    p.mark('X1_BACK', eback)
    rel = r3(eb + 0.16)
    a = p.pos('O5')
    RUN = [(a[0] + 0.75, a[1] - 1.5), (a[0] + 0.1, a[1] - 3.4), (-4.4, 18.0), (-5.6, 14.0), (-5.6, 10.0), (-5.0, 7.0), (-4.1, 4.6), (-2.95, 3.25)]        # near enough for catch, two steps, lay-up: no dribble has to be squeezed in after the catch
    lo, hi = 3.0, 6.4
    for _ in range(24):
        v = (lo + hi) / 2
        z = copy.deepcopy(p)
        e, _ = go(z, 'O5', s - 0.25, RUN, v, acc=4.8, dec=3.0, v_end=3.0, over=0.3)
        lo, hi = (v, hi) if e > rel + 0.52 else (lo, v)
    ec, _ = go(p, 'O5', s - 0.25, RUN, hi, acc=4.8, dec=3.0, v_end=3.0, over=0.3)
    tu = r3(max(eback + 0.1, eb - 1.15))
    go(p, 'X1', tu, [toward(STOP, RIM, 1.08)], 3.0, acc=5.0, dec=4.4)
    p.mark('X1_COMMIT', tu)
    stance(p, 'X1', 'O2', eback - 0.2, eb + 1.4)
    p.guard('X1', 'O2', tu)
    p.act('O2', {'from': r3(rel - 0.3), 'to': r3(rel + 0.2), 'type': 'face', 'face': 'O5'})
    c = p.pass_('O2', 'O5', rel, style='bounce', fl=r3(max(0.5, ec - rel)), mark='pass')
    p.mark('CATCH', c)
    mk = p.layup('O5', c, finish=(-0.85, 2.15))
    p.mark('MAKE', mk)
    go(p, 'X1', rel + 0.3, [(-0.1, 3.3)], 4.0, acc=5.0, dec=4.5)
    p.act('X1', {'from': r3(mk - 0.6), 'to': r3(mk + 0.2), 'type': 'contest', 'face': 'O5'})
    # #2 and #3 stay at basket A: they are the next tandem
    a, b = p.pos('X2'), p.pos('X3')
    go(p, 'X2', 1.9, [((a[0]) * 0.6, (a[1] + 20.4) / 2), (0.0, 20.4)], 2.6, acc=2.5, dec=2.5)
    go(p, 'X3', 1.3, [(b[0] * 0.6, b[1] + 0.1), (0.0, 25.25)], 1.6, acc=2.5, dec=2.5)
    # the next three step on when the ball has crossed half court; the coach, at the other side line, calls them
    t3 = 5.15
    p.mark('NEXT', t3)
    for k, w, d in (('O1', (5.7, 13.5), 0.0), ('X5', (0.0, 13.45), 0.45), ('O3', (-5.7, 13.6), 0.9)):
        b = p.pos(k)
        go(p, k, t3 - d, [((w[0] + b[0]) / 2, (w[1] + b[1]) / 2 + 0.7 * d), w], 3.0 + 1.1 * d, acc=3, dec=3)
    go(p, COACH, 2.2, [(-8.3, 14.7)], 1.3, acc=1.8, dec=1.8)
    sign(p, 'point', -0.3, 1.9, at=[0.4, 8.0, 1.6], hand='L')
    sign(p, 'beckon', t3 - 0.55, t3 + 1.7, at=[0.0, 13.4, 1.3])
    for h in 'LR':
        sign(p, 'hip', mk + 0.35, mk + 5.6, hand=h)                  # hands on the hips, watching: the last picture of the film
    V2.idle(p, ('X2', 'X3', 'O1', 'O3', 'X5', 'O4', 'X4'))
    p.claim(type='open', player='O5', at='pass_c', min=1.4, says='#1 is on the ball: #5 catches alone')
    return reg(p, CAST_B, r3(mk + 4.8), keep=('O5', 'O2', 'X1'), mirrored=True)


if __name__ == '__main__':
    show = lambda d: print(d['id'], round(d['duration'], 2), {m: round(t, 2) for m, t in d['marks'].items()})  # noqa: E731
    show(game()), show(early())
    r = rep()
    show(r), show(cont(r))
