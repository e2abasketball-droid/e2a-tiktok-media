#!/usr/bin/env python3
"""E2A LEARN 006 - BREAKING A 1-2-1-1 DIAMOND PRESS: every play of the lesson (game speed; the edit remaps time).

Built with learn/lib/pressbreak.py (offense kit) on the E2AL-005 full-court system: learn/lib/fullcourt.py (FIBA full
court, throw-in from out of bounds) and learn/lib/press.py (1-2-1-1 diamond, ONE rule set: SET / CORNER trap / BACK /
SIDE / MIDDLE / SKIP / LONG / BROKEN). The defenders always run those rules; where a lesson needs a defensive choice
("the middle defender jumps the flash", "the weak wing is late", "the safety steps up") it is a timing or target
override of the same rule, logged in learnMeta.press.

Numbering (every play): O4 thrower-in, O1 right receiver, O2 left receiver, O3 middle, O5 deep. X1-X5 = D1-D5 (E2AL-005).
Coach frame: offense attacks y = 0, center line y = 14, throw-in from behind y = 28, sx > 0 = right.

  python3 learn/episodes/E2AL-006/plays.py        -> template/tactical/plays/e2al6-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, PLAYS_DIR  # noqa: E402
from flightcap import cap_flights  # noqa: E402
from pressbreak import setup_pb, S, vcut, flash, step_in, ALIGN  # noqa: E402

ALL = {}
CATCH = (4.9, 21.1)          # good first catch (right): high, off the sideline, facing the court
TRAPC = (5.6, 23.3)          # sideline catch that gets trapped (not in the corner box)


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    d = p.write()
    # V3 (2026-12-13, owner audit S-HIGHPASS / SYS-2): no pass peaks above its authorised height in the v33 render
    if cap_flights(d, chest_cap=2.35, extra_marks=p.marks):   # SYS-2: chest/bounce <= 2.4 m
        json.dump(d, open(os.path.join(PLAYS_DIR, p.pid + '.json'), 'w'), indent=1)
    return p


def drib(p, pid, t0, t1, pts, kind='run', mark=None):
    """live dribble that starts when the player's previous move has ended (no overlap)"""
    from playkit import catmull, arclen
    s0 = max(t0, p.m[pid].t + 0.02)
    L = arclen(catmull([p.m[pid].pos] + [tuple(q) for q in pts]))[-1]
    dur = max(t1 - t0, 1.875 * L / 6.2)          # min-jerk peak speed = 1.875 L / T  <= 6.2 m/s with the ball
    return p.dribble(pid, r3(s0), r3(s0 + dur), pts, kind, mark=mark)


def mv(p, pid, t, pts, kind='run', tag=None):
    """V6: a move that starts at t or as soon as the player's previous move has ended"""
    return p.move(pid, r3(max(t, p.m[pid].t + 0.02)), pts, kind, tag=tag)


def ib(p, rec, t, style='overhead', step=None, **kw):
    """throw-in by O4 (after a made basket); optional step-in spot for the thrower-in"""
    return p.inbound('O4', rec, t, style=style, step_in=step, **kw)


# ===================================================================================== V6 rotation rule (owner 28 Dec)
BASKET = (0.0, 1.575)


def _lerp(a, b, f):
    return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)


def _toward(a, b, d):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = (dx * dx + dy * dy) ** 0.5 or 1.0
    return (a[0] + dx / L * d, a[1] + dy / L * d)


def _lane_deny(att, ball, frac=0.38, dmax=2.2, sag=0.5):
    """identical to press.lane_deny of E2AL-005 V7 (uqi4by 8e98a912): a spot ON the passing lane ball -> attacker"""
    L = math.hypot(ball[0] - att[0], ball[1] - att[1])
    q = _toward(att, ball, min(dmax, frac * L))
    return _toward(q, BASKET, sag)


def back_spots(ball, offense):
    """SHARED owner rule, the formula of press.back_spots in E2AL-005 V8 (uqi4by f9ea36c0, owner 29 Dec: the defenders who
    are not the point stay more OPEN and LOWER, D4 covers the pass up the line), copied here:
       D1  1.5 m off the ball, basket side
       D2 / D3  half-way between a low gap spot (+-4.0, ball - 6.5) and the lane to the attacker of his side (lane_deny 30 %,
                max 1.6 m, 0.6 m sag); never higher than 5 m below the ball, |sx| 2.5-5.6
       D4  denies UP THE LINE: the attacker >= 4 m below the ball nearest a sideline (the deepest excepted), lane_deny 28 %,
           max 1.6 m, 0.4 m sag; else the middle 6 m below the ball
       D5  2 m deeper than the deepest attacker, half-way to his side (never deeper than y 4)"""
    out = {'X1': _toward(ball, BASKET, 1.5)}
    deep = min(offense.values(), key=lambda a: a[1])
    line = [a for a in offense.values() if a is not deep and a[1] < ball[1] - 4.0]
    d4 = max(line, key=lambda a: abs(a[0])) if line else None
    for x, sgn in (('X2', 1), ('X3', -1)):
        base = (4.0 * sgn, ball[1] - 6.5)
        # E2AL-006 geometry (re-spacing O1 is both 'his side' and 'up the line'): D4 has him, the wing keeps the gap
        mine = [a for a in offense.values() if a[0] * sgn > 1.0 and ball[1] - 9.0 < a[1] and a is not d4]
        if mine:
            a = min(mine, key=lambda a: math.hypot(a[0] - ball[0], a[1] - ball[1]))
            q = _lane_deny(a, ball, 0.30, 1.6, 0.6)
            q = ((q[0] + base[0]) / 2, (q[1] + base[1]) / 2)
        elif d4 is not None and d4[0] * sgn > 1.0:
            q = (2.5 * sgn, base[1])       # D4 is on his side's man: the wing closes the gap inside him
        else:
            q = base
        q = (math.copysign(min(5.6, max(2.5, abs(q[0]))), sgn), min(q[1], ball[1] - 5.0))
        out[x] = q
    out['X4'] = _lane_deny(d4, ball, 0.28, 1.6, 0.4) if d4 else (0.0, ball[1] - 6.0)
    out['X5'] = (deep[0] * 0.5, max(4.0, deep[1] - 2.0))
    return {k: (round(v[0], 3), round(v[1], 3)) for k, v in out.items()}



def _truncate(mvr, t):
    """cut a Mover at time t (the rest of its planned move is dropped): the defender re-reads the play mid-run"""
    if t >= mvr.t - 1e-6:
        mvr.hold(t)
        return
    x, y = mvr.at(t)
    mvr.wp = [w for w in mvr.wp if w[0] < t - 1e-6] + [[round(t, 4), round(x, 4), round(y, 4)]]
    mvr.pos, mvr.t = (x, y), t
    for m_ in mvr.moves:
        if m_['t1'] > t:
            m_['t1'] = r3(max(m_['t0'], t))


def press_chase(p, stages, stop=None, vmax=5.6, amax=7.0, tau=0.32, settle=1.6):
    """V6 (owner 28 Dec: the defense adapts to where the attackers are and never freezes): CONTINUOUS pursuit, the same
    critically damped model as press.follow of E2AL-005 V7 (uqi4by 8e98a912), but through several reads in a row.
    stages = [(t_release, state, {X: spot}, {X: react})]: from t_release + react the defender X runs at the new spot,
    interrupting whatever he was doing (no 'finish the old rotation, then start the new one'). stop = {X: t} ends the
    pursuit early (a later scripted move takes over). Records press events like PressPlay.press."""
    dt = 0.04
    for x in ('X1', 'X2', 'X3', 'X4', 'X5'):
        tg = [(r3(t + (rc or {}).get(x, 0.15)), sp[x]) for t, _, sp, rc in stages if x in sp]
        if not tg:
            continue
        mvr = p.m[x]
        t0 = tg[0][0]
        prev = mvr.at(t0 - dt)
        _truncate(mvr, t0)
        px_, py_ = mvr.pos
        vx, vy = (px_ - prev[0]) / dt, (py_ - prev[1]) / dt
        vm = vmax.get(x, 5.6) if isinstance(vmax, dict) else vmax
        t, keys, tl = t0, [], tg[-1][0]
        end = min(tl + settle + 2.0, (stop or {}).get(x, 99))
        while t < end - 1e-9:
            t += dt
            tx, ty = [sp for ts, sp in tg if ts <= t + 1e-9][-1]
            dvx, dvy = (tx - px_) / tau, (ty - py_) / tau
            v = math.hypot(dvx, dvy)
            vcap = min(vm, math.sqrt(2 * 0.7 * amax * math.hypot(tx - px_, ty - py_)))   # brakes in time: no overshoot
            if v > vcap:
                dvx, dvy = dvx * vcap / v, dvy * vcap / v
            ax, ay = (dvx - vx) / 0.22, (dvy - vy) / 0.22
            a = math.hypot(ax, ay)
            if a > amax:
                ax, ay = ax * amax / a, ay * amax / a
            vx, vy = vx + ax * dt, vy + ay * dt
            px_, py_ = px_ + vx * dt, py_ + vy * dt
            keys.append((r3(t), round(px_, 4), round(py_, 4)))
            if t >= tl and math.hypot(vx, vy) < 0.08 and math.hypot(tx - px_, ty - py_) < 0.06:
                break
        mvr.raw(keys)
        mvr.moves.append({'kind': 'follow', 't0': r3(t0), 't1': r3(t), 'L': 0.0, 'peak': vm, 'tag': 'press:chase'})
    for t, state, sp, rc in stages:
        p.press_events.append({'t': r3(t), 'state': state, 'side': 1, 'over': {k: list(v) for k, v in sp.items()}, 'ends': {}})


def back_rot(p, t, rec, wings=('O1', 'O2'), mid='O3', deep='O5', future=None):
    """V6 (owner 28 Dec): the ball goes BACK to the top receiver `rec`: the SAME rotation as E2AL-005 V7 (back_spots),
    computed from the attackers' positions at time t (the catch of the back pass), not from fixed coordinates."""
    off = {o: p.pos(o, t) for o in ('O1', 'O2', 'O3', 'O4', 'O5') if o != rec}
    off.update(future or {})        # an attacker already re-spacing: the defender reads where he is going
    return back_spots(p.pos(rec, t), off)


def skip_rot(p, t, rec, top, mid='O3', deep='O5', late=0.0):
    """V6: the ball is reversed ACROSS to the weak-side receiver `rec`: the near wing closes him (between him and the
    basket), D1 leaves the top man to deny the return pass and the middle, D4 takes the up-the-line lane in front of the
    receiver, the far wing sinks to the middle, D5 shades to the ball side, deep."""
    P = lambda o: p.pos(o, t)
    r, tp, m, d = P(rec), P(top), P(mid), P(deep)
    s = 1 if r[0] > 0 else -1
    near, far = ('X2', 'X3') if s > 0 else ('X3', 'X2')
    over = {near: _toward(r, BASKET, 1.3 + late), 'X1': _lerp(tp, m, 0.45), 'X4': (r[0] * 0.7, r[1] - 4.4),
            far: _toward(m, BASKET, 1.6), 'X5': (lambda q: (round(q[0] + 0.4 * s, 2), round(min(q[1], 9.0), 2)))(_toward(d, BASKET, 2.2))}
    return {k: (round(v[0], 2), round(v[1], 2)) for k, v in over.items()}


def good_catch(p, t0=0.15, react=None, extra=None):
    """O1 V-cut (sell low, explode high) -> throw-in -> catch at CATCH facing the court. Returns (release, catch)."""
    t_go = vcut(p, 'O1', t0, CATCH, sell=1.2) - 0.55
    rel = r3(max(0.9, t_go))
    c = ib(p, 'O1', rel, step=S('SAFE_R'))
    p.trap_at(rel, CATCH, 1, react=react, extra=extra)
    p.act('O1', {'type': 'face', 'face': 'rim', 'from': r3(c + 0.05), 'to': r3(c + 0.55)})
    p.mark('catch', c)
    return rel, c


# ============================================================================================================ chapter 1
def c1_wants():
    p = setup_pb('e2al6-c1-wants', 'E2AL-006 what the diamond wants: catch on the sideline / corner, trap')
    p.move('O1', 0.2, [(5.5, 25.0)], 'jog')
    c = ib(p, 'O1', 1.0, step=S('SAFE_R'), fl=0.8)
    p.trap_at(1.0, (5.5, 25.0), 1, tight=True)
    p.move('O3', 1.2, [(1.4, 19.2)], 'jog')
    p.move('O2', 1.3, [(-3.2, 21.4)], 'jog')
    p.trap(r3(c + 0.7), 'O1', 'X1', 'X2', until=c + 3.0)
    p.mark('catch', c)
    p.pb.update({'cornerCatch': True, 'endsInBackcourt': True})
    return reg(p, end=r3(c + 3.0))


# ============================================================================================================ chapter 2
def c2_balanced():
    p = setup_pb('e2al6-c2-balanced', 'E2AL-006 balanced alignment vs the diamond (before the throw-in)')
    p.move('O1', 0.3, [(3.9, 22.1)], 'adjust')
    p.move('O1', 1.6, [(3.6, 22.6)], 'adjust')
    p.move('O2', 0.5, [(-3.9, 22.1)], 'adjust')
    p.move('O2', 1.8, [(-3.6, 22.6)], 'adjust')
    p.move('O5', 0.6, [(-1.4, 9.6)], 'jog')
    p.move('X5', 0.85, [(0.0, 7.6)], 'shuffle')
    p.move('O3', 0.9, [(0.0, 17.2)], 'adjust')
    p.pb.update({'inbound': False})
    return reg(p, end=4.6)


def c2_bunched():
    p = setup_pb('e2al6-c2-bunched', 'E2AL-006 mistake: everyone runs to the ball, empty middle')
    p.move('O1', 0.3, [(4.4, 24.0)], 'jog')
    p.move('O1', p.m['O1'].t + 0.02, [(3.4, 24.9)], 'jog')
    p.move('O2', 0.35, [(-4.3, 23.8)], 'run')
    p.move('O2', p.m['O2'].t + 0.02, [(-1.8, 24.8), (1.6, 24.4)], 'run')
    p.move('O3', 0.3, [(5.4, 21.6)], 'run')
    p.move('O5', 0.25, [(-0.9, 20.6)], 'sprint')
    p.press(0.45, 'SET', 1, over={'X2': (4.4, 22.7), 'X3': (0.6, 22.8), 'X4': (0.3, 20.0), 'X5': (0.0, 14.2), 'X1': (1.0, 27.3)})
    p.pb.update({'inbound': False})
    return reg(p, end=4.6)


# ============================================================================================================ chapter 3
def c3_vcut():
    p = setup_pb('e2al6-c3-vcut', 'E2AL-006 V-cut: catch high, open to the court')
    rel, c = good_catch(p)
    p.move('O3', rel + 0.7, [(1.3, 19.9)], 'cut')
    p.move('O5', rel + 0.2, [(5.6, 15.6)], 'run')
    p.move('O2', rel + 0.3, [(-3.4, 15.0)], 'run')
    p.pb.update({'endsInBackcourt': True})
    return reg(p, end=r3(c + 1.7))


def c3_backdoor():
    p = setup_pb('e2al6-c3-backdoor', 'E2AL-006 backdoor: the wing overplays, long throw-in up the sideline',
                 deff={'X2': (3.7, 23.9)})          # D2 overplays the catch (between the ball and O1)
    p.move('O1', 0.15, [(3.4, 23.7)], 'jog')       # jab towards the ball: D2 jumps it
    p.move('X2', 0.3, [(3.6, 24.6)], 'shuffle')
    p.move('O1', 0.95, [(5.0, 20.0), (5.9, 16.6)], 'sprint', tag='backdoor')
    rel = 2.1
    c = ib(p, 'O1', rel, step=S('SAFE_R'))
    p.press(rel, 'SIDE', 1, over={'X2': (5.4, 18.0), 'X4': (5.0, 15.3), 'X1': (1.2, 21.5), 'X3': (-1.0, 17.5), 'X5': (1.6, 4.6)},
            kinds={'X2': 'sprint', 'X1': 'sprint'})
    drib(p, 'O1', c + 0.35, c + 1.3, [(6.0, 13.2)], 'run')
    p.move('O5', rel, [(2.4, 6.5)], 'run')
    p.move('O3', rel + 0.2, [(0.8, 17.0)], 'jog')
    p.mark('catch', c)
    return reg(p, end=r3(c + 2.4))


def c3_screen():
    """O4 reads D2 denying O1 -> runs the baseline (legal after a made basket), O3 screens D3 for O2"""
    p = setup_pb('e2al6-c3-screen', 'E2AL-006 run the baseline + legal screen for the left receiver',
                 deff={'X2': (3.2, 23.5)})           # D2 denies O1 hard
    p.move('O4', 0.2, [(-1.4, 28.8)], 'run', tag='runs the baseline')
    p.move('O3', 0.1, [(-2.65, 22.0)], 'run', tag='screen')
    p.act('O3', {'type': 'screen', 'face': 'X3', 'from': 1.9, 'to': 2.8})
    p.move('X3', 1.9, [(-2.9, 23.4)], 'shuffle')
    p.move('O2', 1.75, [(-4.4, 23.4)], 'cut', tag='sets up the screen')
    p.move('O2', p.m['O2'].t + 0.05, [(-5.0, 21.4)], 'cut', tag='off the screen')
    p.move('X1', 0.3, [(-0.8, 27.3)], 'shuffle')
    rel = 2.9
    c = ib(p, 'O2', rel, step=(-2.2, 25.5))
    p.trap_at(rel, (-5.0, 21.4), -1, react={'X3': 0.9}, extra={'X1': (-4.6, 22.6)})
    p.move('O1', rel + 0.2, [(4.6, 20.2)], 'jog', tag='up-court, away from D2')
    p.move('O3', c + 0.1, [(-1.2, 19.4)], 'cut')
    p.mark('catch', c)
    p.pb.update({'endsInBackcourt': True})
    return reg(p, end=r3(c + 1.6))


# ============================================================================================================ chapters 4-5
def middle_play(pid, title, read):
    """O1 catches high; O3 flashes to the middle; the ball moves before the trap closes; then read 1 / 2 / 3"""
    p = setup_pb(pid, title)
    rel, c = good_catch(p, react={'X3': 0.2} if read != 'r2' else {'X3': 0.2, 'X4': 0.05})
    mid = (1.3, 19.9)
    p.move('O3', rel + 0.7, [mid], 'cut', tag='flash middle (space D4 left)')
    p.move('O5', rel + 0.15, [(5.9, 15.4)], 'run', tag='up the sideline')
    if read == 'r3':
        p.move('O2', rel + 0.4, [(-5.3, 19.6)], 'run', tag='stay wide')
    else:
        p.move('O2', rel + 0.4, [(-4.4, 13.6)], 'run', tag='weak side ahead')
    t2 = r3(c + 0.6)
    c2 = p.pass_('O1', 'O3', t2, 'chest', mark='to_middle')
    p.mark('triangle1', c - 0.05)
    p.mark('triangle2', c2 + 0.3)
    p.move('O1', t2 + 0.3, [(3.4, 22.4)], 'jog', tag='back outlet')
    if read == 'r1':
        # V6 (owner 28 Dec, READ 1): the teammate open ahead is on the RIGHT sideline (O5, nobody on his side: D2 is
        # beaten behind the ball, D3 went left with O2) -> the middle advances it to the right, O5 attacks ahead
        p.press(t2, 'MIDDLE', 1, over={'X4': (1.0, 18.3), 'X3': (-3.0, 15.6), 'X1': (-1.0, 20.4), 'X2': (2.9, 19.5), 'X5': (-0.2, 7.8)},
                kinds={'X3': 'sprint'})
        mv(p, 'O2', c2 - 0.2, [(-4.9, 12.2)], 'run')
        mv(p, 'O5', r3(c2 - 0.35), [(5.6, 12.6)], 'run', tag='open ahead, right sideline')
        t3 = r3(c2 + 0.6)
        c3 = p.pass_('O3', 'O5', t3, 'chest', mark='ahead', min_hold=0.5)
        drib(p, 'O5', c3 + 0.2, c3 + 1.6, [(4.2, 8.4)], 'run')
        mv(p, 'X5', t3 + 0.15, [(2.2, 5.0)], 'run', tag='picks up the ball')
        mv(p, 'X4', t3 + 0.2, [(1.0, 10.6)], 'sprint', tag='recovers')
        mv(p, 'X2', t3 + 0.25, [(3.6, 13.6)], 'sprint', tag='chases')
        mv(p, 'X3', t3 + 0.3, [(-2.6, 8.4)], 'run')
        mv(p, 'O2', t3 + 0.2, [(-4.8, 7.6)], 'run', tag='fills the left lane')
        mv(p, 'O3', t3 + 0.25, [(0.4, 12.6)], 'run', tag='trails')
        end = c3 + 2.1
    elif read == 'r2':
        # D4 was in the up-the-line lane (CORNER rule) and comes back late: space in front of the middle man
        # V7 (owner 29 Dec: the right trapper may jump the middle SOMETIMES, not always): here D2 stays with his side
        # (runs back with O5, the right lane is covered) -> the space is in front of the middle man: attack with the dribble
        p.press(t2, 'MIDDLE', 1, over={'X4': (2.3, 13.6), 'X3': (-3.0, 14.6), 'X1': (-1.0, 20.4), 'X2': (5.0, 14.2), 'X5': (0.0, 6.5)},
                react={'X4': 0.55}, kinds={'X3': 'sprint', 'X4': 'sprint', 'X2': 'sprint'})
        d0 = r3(c2 + 0.35)
        drib(p, 'O3', d0, d0 + 1.7, [(0.9, 16.2), (0.6, 12.6)], 'run', mark='attack')
        p.move('O2', c2, [(-5.0, 10.6)], 'run')
        p.move('O5', c2, [(5.3, 9.6)], 'run')
        end = d0 + 2.6
    else:   # r3: the defense collapses on the middle -> reverse to the far side
        # V7: D1, D3 and D4 collapse on the middle; D2 stays home on his side (4.4, 18.4), between O5 and the ball
        p.press(t2, 'MIDDLE', 1, over={'X4': (1.0, 18.4), 'X1': (0.0, 20.6), 'X3': (-0.4, 18.9), 'X2': (4.4, 18.4), 'X5': (0.0, 9.0)},
                kinds={'X1': 'run'})
        t3 = r3(c2 + 0.9)
        c3 = p.pass_('O3', 'O2', t3, 'chest', mark='reverse')
        p.press(t3, 'SKIP', 1, over={'X3': (-3.6, 18.4), 'X1': (-2.4, 20.6), 'X4': (-2.8, 15.6), 'X2': (1.8, 18.0), 'X5': (-2.0, 9.4)})
        drib(p, 'O2', c3 + 0.25, c3 + 1.5, [(-5.6, 15.4), (-5.4, 12.6)], 'run')
        p.move('O5', t3, [(3.4, 9.8)], 'run')
        p.move('O3', t3 + 0.2, [(0.2, 15.8)], 'run')
        end = c3 + 2.0
    return reg(p, end=r3(end))


def c5_closed():
    p = setup_pb('e2al6-c5-closed', 'E2AL-006 mistake: forced pass into a closed middle lane (steal)')
    rel, c = good_catch(p, react={'X3': 0.0}, extra={'X3': (2.0, 20.3)})      # D3 sits in the middle lane
    p.move('O3', rel + 0.7, [(0.6, 20.6)], 'cut')
    t2 = r3(c + 0.7)
    p.steal('O1', 'X3', t2, 'chest', fl=0.42)
    p.event('turnover', t2 + 0.45)
    p.pb.update({'endsInBackcourt': True})
    return reg(p, end=r3(t2 + 2.0))


# ============================================================================================================ chapter 6
def trap_base(pid, title, sol):
    p = setup_pb(pid, title)
    p.move('O1', 0.2, [(4.4, 24.0)], 'jog')
    p.move('O1', 0.95, [TRAPC], 'cut')
    rel = 1.05
    c = ib(p, 'O1', rel, step=(2.8, 26.4))
    late = {'X3': 0.95} if sol == 's2' else None
    p.trap_at(rel, TRAPC, 1, react=late, tight=True)
    p.trap(r3(c + 0.75), 'O1', 'X1', 'X2', until=c + 3.2)
    p.mark('catch', c)
    p.mark('trap_set', c + 0.75)
    # four teammates help
    p.move('O3', c + 0.7, [(3.2, 21.0)], 'cut', tag='middle flash')
    p.move('O4', p.m['O4'].t + 0.02, [(5.0, 26.4) if sol == 's1' else (3.3, 26.0)], 'jog', tag='outlet behind')
    p.move('O5', c + 0.1, [(6.3, 17.4)], 'run', tag='up the sideline')
    p.move('O2', c + 0.1, [(-2.0, 11.6)], 'run', tag='deep')
    p.act('O1', {'type': 'face', 'face': 'O4', 'from': r3(c + 0.9), 'to': r3(c + 1.5)})       # pivot: look back
    p.act('O1', {'type': 'face', 'face': 'O3', 'from': r3(c + 1.5), 'to': r3(c + 2.1)})       # pivot: look middle
    tp = r3(c + 2.2)
    if sol == 's1':
        # the middle defender (D3) jumps the flash -> outlet behind is open
        p.move('X3', c + 1.6, [(3.1, 20.0)], 'shuffle', tag='jumps the flash')
        # (9 Dec review) pivot away from D1 first (0.43 m, legal pivot): the bounce lane no longer runs through his legs
        p.move('O1', r3(tp - 0.55), [(5.95, 23.55)], 'adjust', tag='pivot away')
        c2 = p.pass_('O1', 'O4', tp, 'bounce', mark='outlet')
        p.ball[-1]['overTrap'] = ['X1', 'X2']    # bounce pass under the trappers' hands
        p.move('O3', tp + 0.1, [(1.2, 19.2)], 'jog', tag='clears the lane')
        p.press(tp, 'BACK', 1, over={'X3': (2.6, 25.0), 'X1': (0.6, 23.0), 'X2': (4.9, 22.2), 'X4': (2.8, 18.6), 'X5': (1.0, 9.5)},
                react={'X3': 1.1, 'X1': 0.45})
        p.move('O2', c2, [(-4.8, 21.0)], 'run', tag='reversal')
        p.pb.update({'endsInBackcourt': True})
        end = c2 + 1.8
    elif sol == 's2':
        # the weak wing (D3) rotates late -> gap in the middle; then 4 v 3 -> 3 v 2 -> 2 v 1
        c2 = p.pass_('O1', 'O3', tp, 'overhead', fl=0.5, arc=2.7, mark='gap')
        p.ball[-1]['overTrap'] = ['X1', 'X2']
        p.press(tp, 'MIDDLE', 1, over={'X4': (1.2, 13.0), 'X3': (-1.0, 16.0), 'X1': (3.6, 17.8), 'X2': (5.0, 14.0), 'X5': (0.0, 7.0)},
                kinds={'X3': 'sprint'}, react={'X2': 0.3, 'X1': 0.6})
        p.move('O1', tp + 0.05, [(6.6, 21.6), (6.0, 12.0)], 'sprint', tag='fills the lane')
        p.move('O5', c2 - 0.3, [(5.9, 9.0)], 'run')
        p.move('O2', c2 - 0.4, [(-4.6, 9.6)], 'run')
        d0 = r3(c2 + 0.3)
        e = drib(p, 'O3', d0, d0 + 2.2, [(1.4, 15.0), (0.4, 10.2)], 'run', mark='attack')
        p.move('X4', d0 + 0.6, [(0.6, 8.4)], 'sprint', tag='stops the ball')
        p.move('X3', d0 + 0.3, [(-1.4, 11.2)], 'run', tag='trails')
        p.move('X5', d0 + 0.2, [(1.4, 4.0)], 'shuffle')
        p.claim(type='advantage', t=r3(d0 + 2.25), off=4, says='Beat the trap: four on three.', **{'def': 3})
        p.claim(type='advantage', t=r3(e), off=3, says='Three on two becomes two on one.', **{'def': 2})
        c3 = p.pass_('O3', 'O2', r3(e + 0.15), 'chest', mark='three_two')
        p.move('O2', c3 - 0.3, [(-4.2, 7.2)], 'run')
        d1 = r3(c3 + 0.25)
        e2 = drib(p, 'O2', d1, d1 + 0.9, [(-2.6, 4.6)], 'run', mark='commit')
        p.move('X5', d1 + 0.1, [(-2.6, 3.3)], 'run', tag='commits')
        p.move('O5', c3 + 0.8, [(3.0, 3.0), (1.2, 2.2)], 'cut')
        p.claim(type='advantage', t=r3(e2 - 0.1), off=2, says='Three on two becomes two on one.', **{'def': 1})
        c4 = p.pass_('O2', 'O5', r3(e2 + 0.05), 'bounce', mark='two_one')
        p.layup('O5', c4, finish=(0.45, 1.45))
        end = None
    else:   # s3: the safety steps up -> throw over the first line to the deep man
        p.move('X5', c + 0.6, [(4.6, 15.0)], 'run', tag='steps up')
        p.mark('broken', c + 0.6)                  # the safety leaves the basket: the long pass is on
        c2 = p.pass_('O1', 'O2', tp, 'overhead', arc=3.6, mark='over')
        p.ball[-1]['overTrap'] = ['X1', 'X2']
        p.flags['mistake'] = 'safety-steps-up'      # the press error this solution punishes (validate_press: expected)
        p.press(tp, 'LONG', 1, over={'X5': (1.2, 3.6), 'X4': (0.8, 9.6), 'X3': (-0.4, 13.6), 'X1': (4.2, 17.0), 'X2': (4.6, 15.0)},
                kinds={'X5': 'sprint', 'X4': 'sprint', 'X3': 'sprint'})
        p.move('O2', tp, [(-1.6, 10.6)], 'jog')
        lay = p.layup('O2', c2, finish=(-0.45, 1.45))
        end = None
    return reg(p, **({'end': r3(end)} if end else {}))


# ============================================================================================================ chapter 7
def c7_reverse(pid='e2al6-c7-reverse', title='E2AL-006 ball reversal: back to the inbounder, then across', passive=False):
    """V6 (owner 28 Dec, 3:26): D1 takes the receiver up top, D2 / D3 between their sideline and the middle (back_rot);
    quick reversal: ready catches, ~0.5 s on the ball, firm passes, everybody moving at the same time."""
    p = setup_pb(pid, title, off={'O2': (-3.6, 22.6)})
    rel, c = good_catch(p)
    mv(p, 'O4', p.m['O4'].t + 0.02, [(3.4, 25.6)], 'jog', tag='safety outlet')
    mv(p, 'O2', rel + 0.4, [(-5.0, 23.6)], 'jog', tag='reversal spot')
    mv(p, 'O3', rel + 0.3, [(-0.6, 18.4)], 'jog')
    t2 = r3(c + (0.45 if not passive else 0.55))
    c2 = p.pass_('O1', 'O4', t2, 'chest', fl=None if passive else 0.42, mark='back', min_hold=0.45)
    B = back_rot(p, c2, 'O4', future={'O1': (5.4, 19.2)})
    if passive:
        p.press(t2, 'BACK', 1, over=B, kinds={'X1': 'sprint', 'X3': 'run'}, react={'X1': 0.1})
    mv(p, 'O1', r3(c2 + 0.05), [(5.4, 19.2)], 'jog', tag='re-space up the sideline')
    if passive:   # V3: the earlier (apex-capped) catch moved the 1.5 s windows: D5 keeps shading while the ball is held
        mv(p, 'X5', r3(c2 + 0.4), [(-0.4, 6.8)], 'shuffle', tag='shade, deeper than O5')
    t3 = r3(c2 + (0.45 if not passive else 1.3))
    if not passive:
        mv(p, 'O2', r3(t3 - 0.55), [(-5.3, 22.6)], 'cut', tag='ready: meets the pass')
    c3 = p.pass_('O4', 'O2', t3, 'chest', fl=None if passive else 0.64, mark='across', min_hold=0.45)
    p.mark('eight_start', c)
    if not passive:
        d0 = r3(c3 + 0.15)
        e = drib(p, 'O2', d0, d0 + 1.8, [(-5.6, 18.6), (-5.2, 14.6)], 'run', mark='attack')
        mv(p, 'O3', t3 + 0.1, [(-2.0, 12.2)], 'cut')
        mv(p, 'O5', t3, [(-3.4, 8.4)], 'run')
        K = skip_rot(p, c3, 'O2', 'O4', late=0.9)
        press_chase(p, [(t2, 'BACK', B, {'X1': 0.1, 'X2': 0.15, 'X3': 0.2, 'X4': 0.2, 'X5': 0.25}),
                        (t3, 'SKIP', {**K, 'X3': (K['X3'][0] + 1.3, K['X3'][1] - 0.6)}, {'X1': 0.15, 'X2': 0.2, 'X3': 0.55, 'X4': 0.2, 'X5': 0.3}),
                        (r3(t3 + 0.35), 'DEEP', {'X5': (-2.3, 6.2)}, {'X5': 0.0}),
                        # V7 (owner 29 Dec: nobody parked): the beaten defenders keep running back behind the ball
                        (r3(e - 0.8), 'RETREAT', {'X1': (2.4, 12.4), 'X2': (-0.4, 12.0), 'X3': (-4.0, 13.0), 'X4': (-0.6, 14.0)},
                         {'X1': 0.0, 'X2': 0.1, 'X3': 0.35, 'X4': 0.0})],
                    vmax={'X1': 4.4, 'X2': 4.4, 'X3': 5.0, 'X4': 5.6, 'X5': 5.6})
        mv(p, 'O1', p.m['O1'].t + 0.02, [(4.4, 15.6), (4.6, 12.0)], 'run')
        mv(p, 'O4', r3(c3 + 0.1), [(0.6, 22.0), (0.2, 18.4)], 'jog', tag='trails as safety')
        c4 = p.pass_('O2', 'O3', r3(e + 0.1), 'chest', mark='ahead')
        p.mark('front', c4)
        end = c4 + 1.4
    else:
        # V7: the lower BACK spot (005 V8) puts D3 below the across lane: he closes out once the ball is in the air past him
        p.press(t3, 'SKIP', 1, over=skip_rot(p, c3, 'O2', 'O4'), react={'X3': r3(c3 - t3 - 0.15)})
        t4 = r3(c3 + 1.5)
        mv(p, 'O4', c3, [(0.4, 25.4)], 'adjust')
        c4 = p.pass_('O2', 'O4', t4, 'chest', mark='back2')
        p.press(t4, 'BACK', -1, over=back_rot(p, c4, 'O4'), kinds={'X1': 'sprint'})
        mv(p, 'X3', r3(c4 + 0.45), [(-2.4, 22.9)], 'shuffle', tag='closer')   # V3: active while the ball is held
        t5 = r3(c4 + 1.5)
        c5 = p.pass_('O4', 'O1', t5, 'chest', mark='side3')
        p.press(t5, 'CORNER', 1, over={'X2': (4.4, 20.0), 'X1': (2.6, 23.2), 'X3': (1.5, 20.0), 'X4': (3.6, 17.2), 'X5': (1.8, 9.8)})
        p.pb.update({'endsInBackcourt': True})
        end = c5 + 1.4
    return reg(p, end=r3(end))


# ============================================================================================================ chapter 8
def c8_beat():
    p = setup_pb('e2al6-c8-beat', 'E2AL-006 dribble: beat the trap before it arrives')
    rel, c = good_catch(p, react={'X2': 0.5, 'X1': 0.35}, extra={'X2': (4.9, 22.6)})   # D2 late, arrives behind the ball
    d0 = r3(c + 0.2)
    e = drib(p, 'O1', d0, d0 + 1.9, [(5.8, 17.6), (5.6, 12.6)], 'run', mark='attack')
    p.press(d0, 'SIDE', 1, over={'X4': (4.6, 13.0), 'X2': (5.0, 17.0), 'X1': (2.4, 19.6), 'X3': (-0.8, 15.6), 'X5': (1.2, 4.4)},
            react={'X4': 0.45}, kinds={'X4': 'run'})
    p.move('O3', rel + 0.3, [(0.8, 16.6)], 'run')
    p.move('O5', rel + 0.2, [(1.2, 6.2)], 'run')
    p.move('O2', rel + 0.4, [(-4.6, 12.8)], 'run')
    return reg(p, end=r3(e + 1.2))


# ============================================================================================================ chapter 9
def c9_two_one():
    """V6 (owner 28 Dec, CHAPTER 9 rebuilt): the trap leaves someone open -> the ball reaches the MIDDLE player, who reads
    the advantage at once and passes to the wing ahead (left). Final phase 2 v 1: the ball attacks the rim hard, the ONLY
    defender back (D5) must commit to the ball; the far wing (right) keeps running wide and offers the lane; when the help
    arrives, pass -> simple layup. D3 / D4 sprint back but are beaten by the pass; D1 / D2 retreat."""
    p = setup_pb('e2al6-c9-two-one', 'E2AL-006 numerical advantage: trap -> middle -> wing ahead, 2 v 1, commit, pass, layup')
    mv(p, 'O1', 0.2, [(4.4, 24.0)], 'jog')
    mv(p, 'O1', 0.95, [TRAPC], 'cut')
    rel = 1.05
    c = ib(p, 'O1', rel, step=(2.8, 26.4))
    p.trap_at(rel, TRAPC, 1, react={'X3': 0.35}, tight=True)
    p.trap(r3(c + 0.75), 'O1', 'X1', 'X2', until=c + 2.6)
    p.mark('catch', c)
    p.mark('trap_set', c + 0.75)
    mv(p, 'O3', c + 0.6, [(2.6, 20.2)], 'cut', tag='middle flash')
    mv(p, 'O4', p.m['O4'].t + 0.02, [(3.3, 26.0)], 'jog', tag='outlet behind')
    mv(p, 'O2', c + 0.1, [(-4.8, 17.0)], 'run', tag='left lane')
    mv(p, 'O5', c + 0.1, [(5.2, 14.6)], 'run', tag='right lane')
    p.act('O1', {'type': 'face', 'face': 'O3', 'from': r3(c + 1.2), 'to': r3(c + 1.9)})
    tp = r3(c + 2.0)
    c2 = p.pass_('O1', 'O3', tp, 'overhead', fl=0.5, arc=2.7, mark='gap')
    p.ball[-1]['overTrap'] = ['X1', 'X2']
    p.press(tp, 'MIDDLE', 1, over={'X4': (2.2, 15.4), 'X3': (1.8, 21.4), 'X1': (3.4, 21.4), 'X2': (4.6, 20.6), 'X5': (0.4, 7.0)},
            kinds={'X3': 'sprint', 'X4': 'run'}, react={'X1': 0.3, 'X2': 0.45})
    mv(p, 'O2', tp - 0.3, [(-4.9, 11.0)], 'sprint', tag='runs ahead')
    mv(p, 'O5', tp - 0.2, [(5.4, 9.4)], 'sprint', tag='runs wide')
    # the middle reads it at once: pass to the wing ahead (two defenders behind the ball, one in front)
    t3 = r3(c2 + 0.45)
    p.act('O3', {'type': 'face', 'face': 'O2', 'from': r3(c2), 'to': r3(t3)})
    c3 = p.pass_('O3', 'O2', t3, 'chest', fl=0.85, mark='ahead', min_hold=0.45)
    mv(p, 'O3', r3(t3 + 0.1), [(0.8, 15.0), (0.4, 9.6)], 'run', tag='trails')
    mv(p, 'X4', t3 + 0.15, [(-0.6, 9.0)], 'sprint', tag='beaten, sprints back')
    mv(p, 'X3', t3 + 0.1, [(-2.4, 10.6)], 'sprint', tag='beaten, sprints back')
    mv(p, 'O1', r3(c2 + 0.2), [(5.2, 19.4), (5.0, 14.0)], 'run', tag='fills behind')
    mv(p, 'O4', r3(c2 + 0.3), [(1.6, 21.0)], 'jog', tag='safety')
    mv(p, 'X1', r3(c2 + 0.5), [(2.4, 17.4)], 'run', tag='retreats')
    mv(p, 'X2', r3(c2 + 0.6), [(4.2, 16.4)], 'run', tag='retreats')
    p.claim(type='advantage', t=r3(c3 + 0.2), off=2, says='Now it is two on one.', **{'def': 1})
    # 2 v 1: attack the rim hard; D5 splits, then must commit to the ball
    d0 = r3(c3 + 0.12)
    e = drib(p, 'O2', d0, d0 + 1.7, [(-3.6, 6.4), (-1.9, 3.9)], 'sprint', mark='attack')
    mv(p, 'X5', d0, [(0.0, 4.0)], 'jog', tag='splits the two')
    mv(p, 'X5', r3(e - 0.75), [(-1.15, 2.8)], 'run', tag='commits to the ball')
    p.mark('commit', r3(e - 0.75))
    mv(p, 'O5', r3(c3 - 0.1), [(5.2, 5.6), (3.4, 3.0), (1.9, 2.2)], 'run', tag='keeps running wide, then to the rim')
    c4 = p.pass_('O2', 'O5', r3(e + 0.05), 'bounce', mark='two_one', min_hold=0.3)
    p.layup('O5', c4, finish=(0.45, 1.45))
    return reg(p)


# ============================================================================================================ chapter 10
def c10_static():
    p = setup_pb('e2al6-c10-static', 'E2AL-006 mistake: static teammates in a trap, back to the court, forced pass')
    p.move('O1', 0.2, [(4.4, 24.0)], 'jog')
    p.move('O1', 0.95, [TRAPC], 'cut')
    rel = 1.05
    c = ib(p, 'O1', rel, step=(0.6, 26.9))
    p.trap_at(rel, TRAPC, 1, tight=True)
    p.trap(r3(c + 0.75), 'O1', 'X1', 'X2', until=c + 3.6)
    p.act('O1', {'type': 'face', 'face': 'O4', 'from': r3(c + 0.05), 'to': r3(c + 2.2)})      # back to the court
    t2 = r3(c + 3.0)
    p.steal('O1', 'X3', t2, 'chest', fl=0.5)
    p.event('turnover', t2 + 0.5)
    p.pb.update({'endsInBackcourt': True})
    p.mark('catch', c)
    return reg(p, end=r3(t2 + 1.8))


def c10_dribble():
    p = setup_pb('e2al6-c10-dribble', 'E2AL-006 mistake: too much dribbling into the half-court trap')
    rel, c = good_catch(p, react={'X2': 0.25})
    d0 = r3(c + 0.35)
    e = drib(p, 'O1', d0, d0 + 2.4, [(5.9, 19.9), (6.5, 17.8), (6.5, 16.2)], 'jog', mark='dribble')
    p.press(d0 + 0.4, 'SIDE', 1, over={'X2': (5.6, 16.9), 'X4': (5.7, 15.3), 'X1': (2.4, 18.6), 'X3': (-0.4, 15.8), 'X5': (2.3, 8.0)})
    p.trap(r3(e - 0.1), 'O1', 'X2', 'X4', until=e + 1.6)
    p.move('O3', rel + 1.4, [(0.0, 19.8)], 'jog')
    p.move('O2', rel + 0.5, [(-3.6, 17.4)], 'jog')
    p.pb.update({'endsInBackcourt': True})
    return reg(p, end=r3(e + 1.8))


def c10_rush():
    p = setup_pb('e2al6-c10-rush', 'E2AL-006 mistake: rushed shot right after breaking the press')
    rel, c = good_catch(p)
    p.move('O3', rel + 0.7, [(1.3, 19.9)], 'cut')
    t2 = r3(c + 0.6)
    c2 = p.pass_('O1', 'O3', t2, 'chest')
    p.press(t2, 'MIDDLE', 1, over={'X4': (1.0, 15.0), 'X3': (-2.2, 9.0), 'X1': (2.6, 13.6), 'X2': (4.6, 16.0), 'X5': (0.0, 5.0)},
            react={'X4': 0.4}, kinds={'X3': 'sprint', 'X1': 'sprint', 'X2': 'sprint'})
    d0 = r3(c2 + 0.3)
    e = drib(p, 'O3', d0, d0 + 1.9, [(0.9, 15.0), (0.4, 9.4)], 'run')
    p.move('X4', d0 + 0.6, [(0.5, 8.4)], 'sprint', tag='contest')
    p.move('O2', rel + 0.4, [(-4.6, 10.4)], 'run')
    p.move('O5', rel + 0.2, [(4.6, 8.2)], 'run')
    p.shot('O3', r3(e + 0.35), make=False, three=True)
    p.ball[-1]['contested'] = True          # the mistake: a contested first shot
    return reg(p)


# ============================================================================================================ chapter 11
def p1_middle():
    """V6 (owner 28 Dec, POSSESSION 1): middle catch -> pass to the RIGHT sideline (O1 runs his lane after the entry pass),
    the far wing (O2) keeps running, the middle (O3) joins as trailer: a real 3 v 2 against D4 (sprinting back) and D5.
    The ball attacks the rim, D5 leaves the rim to stop it, the ball handler finds the freed teammate (O2 cutting from the
    left) -> layup. O5 (deep) took D3 to the left corner: nobody disappears, the advantage comes from the passing."""
    p = setup_pb('e2al6-p1-middle', 'E2AL-006 possession 1: through the middle, right lane, 3 v 2, layup')
    rel, c = good_catch(p)
    mv(p, 'O3', rel + 0.75, [(2.2, 19.4)], 'cut', tag='flash behind the wing')
    mv(p, 'O2', rel + 0.3, [(-4.6, 15.6), (-5.0, 12.4)], 'run', tag='left lane')
    mv(p, 'O5', rel + 0.1, [(-2.6, 6.6), (-6.3, 3.8)], 'run', tag='deep, clears to the left corner')
    t2 = r3(c + 0.55)
    c2 = p.pass_('O1', 'O3', t2, 'chest', fl=0.5, mark='to_middle')
    p.press(t2, 'MIDDLE', 1, over={'X4': (2.0, 17.8), 'X3': (-3.4, 5.8), 'X1': (1.0, 20.6), 'X2': (4.6, 19.2), 'X5': (0.0, 2.8)},
            kinds={'X3': 'sprint'})
    mv(p, 'O1', t2 + 0.25, [(5.5, 17.0), (5.6, 12.6)], 'sprint', tag='right lane')
    t3 = r3(c2 + 0.55)
    p.act('O3', {'type': 'face', 'face': 'O1', 'from': r3(c2), 'to': r3(t3)})
    c3 = p.pass_('O3', 'O1', t3, 'chest', fl=0.55, mark='ahead', min_hold=0.45)
    mv(p, 'O3', r3(t3 + 0.08), [(1.0, 15.6), (0.6, 9.4)], 'sprint', tag='joins: trailer')
    mv(p, 'O2', t3 - 0.2, [(-4.3, 8.8)], 'run', tag='keeps running')
    mv(p, 'X4', t3 + 0.15, [(1.6, 11.4), (0.9, 7.8)], 'sprint', tag='sprints back')
    mv(p, 'X3', t3 + 0.1, [(-5.2, 4.9)], 'run', tag='stays with O5 in the corner')
    mv(p, 'X1', r3(t3 + 0.4), [(1.2, 15.4)], 'run', tag='retreats')
    mv(p, 'X2', r3(t3 + 0.3), [(3.8, 15.8)], 'run', tag='retreats')
    mv(p, 'O4', r3(c2 + 0.3), [(1.4, 21.4), (1.0, 18.6)], 'jog', tag='safety')
    p.claim(type='advantage', t=r3(c3 + 0.4), off=3, says='Three on two.', **{'def': 2})
    d1 = r3(c3 + 0.12)
    e = drib(p, 'O1', d1, d1 + 1.9, [(4.6, 8.0), (2.6, 4.6)], 'sprint', mark='attack')
    mv(p, 'X5', r3(d1 + 0.2), [(-0.3, 3.6)], 'jog', tag='protects the rim')
    mv(p, 'X5', r3(e - 0.75), [(1.6, 3.6)], 'run', tag='leaves the rim to stop the ball')
    p.mark('commit', r3(e - 0.75))
    mv(p, 'O2', r3(e - 1.7), [(-2.5, 5.0), (-1.0, 2.7)], 'jog', tag='cuts to the rim: freed')
    mv(p, 'X4', r3(e - 0.5), [(1.3, 5.6)], 'jog', tag='takes the trailer')
    mv(p, 'O3', p.m['O3'].t + 0.02, [(-0.3, 8.4)], 'jog')
    c4 = p.pass_('O1', 'O2', r3(e + 0.05), 'bounce', mark='layup_pass', min_hold=0.3)
    p.layup('O2', c4, finish=(-0.45, 1.45))
    return reg(p)


def p2_reversal():
    """V6 (owner 28 Dec, POSSESSION 2): same structure, faster: D1 takes the man up top, D2 / D3 between sideline and middle
    (back_rot), ready catches, ~0.5 s on the ball, firm passes, everybody moving."""
    p = setup_pb('e2al6-p2-reversal', 'E2AL-006 possession 2: ball reversal, 3 v 2, extra pass, corner three')
    rel, c = good_catch(p)
    mv(p, 'O4', p.m['O4'].t + 0.02, [(3.4, 25.6)], 'jog')
    mv(p, 'O2', rel + 0.4, [(-5.0, 23.6)], 'jog')
    mv(p, 'O3', rel + 0.3, [(-0.2, 17.2)], 'jog')     # V7: below D3's lower BACK route (005 V8 rotation)
    mv(p, 'O5', rel, [(-1.6, 11.8)], 'jog')
    t2 = r3(c + 0.45)
    c2 = p.pass_('O1', 'O4', t2, 'chest', fl=0.42, mark='back', min_hold=0.45)
    B = back_rot(p, c2, 'O4', future={'O1': (5.4, 19.2)})
    mv(p, 'O1', r3(c2 + 0.05), [(5.4, 19.2)], 'jog', tag='re-space up the sideline')
    t3 = r3(c2 + 0.45)
    mv(p, 'O2', r3(t3 - 0.55), [(-5.3, 22.6)], 'cut', tag='ready: meets the pass')
    c3 = p.pass_('O4', 'O2', t3, 'chest', fl=0.64, mark='across', min_hold=0.45)
    d0 = r3(c3 + 0.15)
    # V7 (owner 29 Dec, POSSESSION 2): the defenders sprint back the whole time (never parked at half court) and the
    # attack uses the 3 v 2 BEFORE they arrive: shorter attack dribble, one-dribble middle, catch-and-shoot corner.
    e = drib(p, 'O2', d0, d0 + 1.5, [(-5.6, 18.8), (-5.2, 15.0)], 'run', mark='attack')
    mv(p, 'O3', t3 + 0.1, [(-1.6, 14.0), (-1.0, 11.6)], 'run', tag='fills the middle lane, keeps moving')
    mv(p, 'O5', t3, [(3.6, 6.6), (6.6, 2.5)], 'run', tag='corner')
    mv(p, 'O1', p.m['O1'].t + 0.02, [(4.8, 15.0), (4.4, 10.4)], 'run')
    mv(p, 'O4', r3(c3 + 0.1), [(1.4, 22.0), (1.2, 16.0)], 'jog', tag='trails as safety')
    K = skip_rot(p, c3, 'O2', 'O4', late=0.9)
    c4 = p.pass_('O2', 'O3', r3(e + 0.05), 'chest', mark='three_two', min_hold=0.3)
    p.claim(type='advantage', t=r3(c4 - 0.9), off=3, says='Three on two, one extra pass, open shot.', **{'def': 2})
    d1 = r3(c4 + 0.12)
    e2 = drib(p, 'O3', d1, d1 + 0.6, [(0.0, 8.8)], 'run')
    # retreat: D1 / D2 / D3 run back all the way toward the paint (spots deep, sprint), arriving after the shot
    R = {'X4': (1.0, 10.0), 'X5': (0.6, 4.4), 'X1': (3.6, 6.4), 'X2': (2.2, 8.2), 'X3': (-3.4, 6.4)}
    c5 = p.pass_('O3', 'O5', r3(e2 + 0.05), 'chest', mark='extra', min_hold=0.25)
    sh = p.shot('O5', r3(c5 + 0.35), make=True, three=True)
    # after the pass everybody keeps playing: O3 and O2 crash, O1 spaces, O4 keeps trailing; the late defenders arrive and box out
    mv(p, 'O2', c4 + 0.1, [(-4.8, 9.6), (-4.4, 6.6)], 'run', tag='keeps running')
    mv(p, 'O3', c5 + 0.15, [(-1.6, 7.6)], 'run', tag='crashes')
    mv(p, 'O1', c5 + 0.1, [(4.6, 7.8)], 'jog')
    mv(p, 'O4', p.m['O4'].t + 0.02, [(0.8, 12.6)], 'jog')
    BOX = {'X1': (2.4, 5.2), 'X2': (0.8, 4.0), 'X3': (-3.2, 5.2), 'X4': (-1.0, 2.6)}
    press_chase(p, [(t2, 'BACK', B, {'X1': 0.1, 'X2': 0.15, 'X3': 0.2, 'X4': 0.2, 'X5': 0.25}),
                    (t3, 'SKIP', {**K, 'X3': (K['X3'][0] + 1.3, K['X3'][1] - 0.6), 'X2': (-1.4, 17.8)}, {'X1': 0.15, 'X2': 0.2, 'X3': 0.55, 'X4': 0.2, 'X5': 0.3}),
                    (d0, 'RETREAT', R, {'X4': 0.2, 'X5': 0.2, 'X1': e - 0.8 - d0, 'X2': e - 0.5 - d0, 'X3': e - 0.4 - d0}),
                    (d1, 'STOP BALL', {'X5': (-0.2, 5.8), 'X4': (-1.8, 6.4)}, {'X5': 0.0, 'X4': 0.1}),
                    (p.marks['extra'], 'CLOSEOUT', {'X5': (5.0, 3.6)}, {'X5': 0.1}),
                    (c5, 'BOX OUT', {k: BOX[k] for k in ('X1', 'X2', 'X3')}, {'X1': 0.1, 'X2': 0.1, 'X3': 0.1}),
                    (sh, 'BOX OUT', {'X4': BOX['X4']}, {'X4': 0.1})], amax=6.0,
                vmax={'X1': 4.2, 'X2': 4.4, 'X3': 4.4, 'X4': 5.6, 'X5': 5.0})   # beaten D1-D3 chase BEHIND the ball, never parked
    # the basket is good: the attackers already run back on defence (nobody stands and watches)
    si = p.marks['shot_in']
    for o, q in {'O1': (3.6, 12.4), 'O4': (0.8, 16.0), 'O2': (-3.6, 11.4), 'O5': (4.6, 7.4), 'O3': (-1.0, 11.6)}.items():
        mv(p, o, si + 0.1, [q], 'jog', tag='back on defence')
    return reg(p, end=r3(sh + 2.6))


def p3_trap():
    p = setup_pb('e2al6-p3-trap', 'E2AL-006 possession 3: escape the completed trap, then half-court offense', side=-1)
    tc = (-5.6, 23.3)
    p.move('O2', 0.2, [(-4.4, 24.0)], 'jog')
    p.move('O2', 0.95, [tc], 'cut')
    rel = 1.05
    c = ib(p, 'O2', rel, step=(-2.8, 26.4))
    p.trap_at(rel, tc, -1, react={'X2': 0.75}, tight=True)
    p.trap(r3(c + 0.75), 'O2', 'X1', 'X3', until=c + 2.6)
    p.act('O2', {'type': 'face', 'face': 'O4', 'from': r3(c + 0.9), 'to': r3(c + 1.4)})
    p.act('O2', {'type': 'face', 'face': 'O3', 'from': r3(c + 1.4), 'to': r3(c + 2.0)})
    p.move('O3', c + 0.7, [(-3.2, 21.0)], 'cut', tag='middle flash')
    p.move('O4', p.m['O4'].t + 0.02, [(-3.3, 26.0)], 'jog')
    p.move('O1', c + 0.1, [(4.6, 17.4)], 'run')
    p.move('O5', c + 0.1, [(1.6, 11.0)], 'jog')
    t2 = r3(c + 2.1)
    c2 = p.pass_('O2', 'O3', t2, 'overhead', fl=0.5, arc=2.7, mark='to_middle')
    p.ball[-1]['overTrap'] = ['X1', 'X3']    # over the trappers' hands
    p.press(t2, 'MIDDLE', -1, over={'X4': (-2.0, 17.6), 'X2': (1.4, 15.0), 'X1': (-4.2, 18.6), 'X3': (-6.0, 16.8), 'X5': (0.0, 5.0)},
            kinds={'X2': 'sprint'})
    p.move('O1', t2, [(5.0, 12.6)], 'run')
    t3 = r3(c2 + 0.8)
    c3 = p.pass_('O3', 'O1', t3, 'chest', mark='ahead')
    # BROKEN: the press is over, the defense has recovered -> no forced shot, set the half-court offense
    p.press(t3, 'LONG', 1, over={'X2': (3.6, 9.6), 'X4': (0.6, 7.0), 'X5': (0.0, 3.0), 'X1': (-2.6, 9.0), 'X3': (-4.2, 10.4)},
            kinds={k: 'sprint' for k in ['X1', 'X2', 'X3', 'X4']})
    d0 = r3(c3 + 0.4)
    e = drib(p, 'O1', d0, d0 + 1.8, [(3.2, 10.6), (0.6, 9.4)], 'jog', mark='slow')
    p.move('O3', t3 + 0.2, [(-5.8, 15.0), (-5.4, 7.0)], 'run', tag='left wing')
    p.move('O2', t3 + 0.6, [(-2.0, 17.0), (5.0, 7.4)], 'run', tag='right wing')
    p.move('O5', t3 + 0.3, [(2.6, 2.4)], 'jog', tag='post')
    p.move('O4', t3 + 0.4, [(-3.4, 15.4), (-2.6, 5.4)], 'run', tag='elbow')
    p.move('X2', e - 0.6, [(4.2, 6.6)], 'shuffle')
    p.move('X3', e - 0.8, [(-4.2, 6.2)], 'shuffle')
    p.move('X1', e - 0.5, [(0.4, 8.3)], 'shuffle')
    p.move('X4', e - 0.4, [(-1.8, 4.8)], 'shuffle')
    p.move('X5', e - 0.4, [(2.0, 2.0)], 'shuffle')
    p.mark('halfcourt', e)
    return reg(p, end=r3(e + 1.6))


def build():
    c1_wants()
    c2_balanced()
    c2_bunched()
    c3_vcut()
    c3_backdoor()
    c3_screen()
    middle_play('e2al6-c5-r1', 'E2AL-006 middle read 1: advance the ball ahead', 'r1')
    middle_play('e2al6-c5-r2', 'E2AL-006 middle read 2: space in front, attack with the dribble', 'r2')
    middle_play('e2al6-c5-r3', 'E2AL-006 middle read 3: the defense collapses, reverse the ball', 'r3')
    c5_closed()
    trap_base('e2al6-c6-s1', 'E2AL-006 trap escape 1: D3 jumps the flash, outlet behind', 's1')
    trap_base('e2al6-c6-s2', 'E2AL-006 trap escape 2: weak wing late, pass through the gap, 4 v 3 -> 2 v 1', 's2')
    trap_base('e2al6-c6-s3', 'E2AL-006 trap escape 3: safety steps up, over the first line', 's3')
    c7_reverse()
    c7_reverse('e2al6-c7-passive', 'E2AL-006 mistake: side-to-side passing without purpose (8 seconds)', passive=True)
    c8_beat()
    c9_two_one()
    c10_static()
    c10_dribble()
    c10_rush()
    p1_middle()
    p2_reversal()
    p3_trap()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    return ALL


if __name__ == '__main__':
    b = build()
    print(len(b), 'plays:', ', '.join(f"{k.replace('e2al6-', '')} {v['duration']:.1f}s" for k, v in b.items()))
