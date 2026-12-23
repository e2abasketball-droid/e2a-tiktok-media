#!/usr/bin/env python3
"""E2A LEARN 023 - HOW TO ATTACK A MATCHUP ZONE: every play of the lesson (game speed; the edit remaps time).

Defence: ONE variant, learn/lib/matchup.py (2-3 match-up that mirrors the set; on the ball pressure, off the ball sink;
cutters followed to the lane line, handed to the back line; the perimeter defender returns to his area). Defenders are
simulated by rule from the scripted offence (assignments + handoffs), so every handoff, late return and closeout comes
from the same rules. Offence: 1-2-2 (SET122: O1 point, O2 right wing, O3 left wing, O4 left corner, O5 right block).

  id-man / id-zone / id-mu   the identification test: O3 cuts through the lane; X3 follows all the way (man), never
                             follows (zone), follows to the lane line then lets go (match-up)
  trad / shape               a traditional 2-3 zone vs the 1-2-2 (shape kept, wing gaps) / the match-up mirrors the set
  base                       spacing: ball around the 1-2-2, every area filled, one defender per attacker
  cut                        pass to the wing, the point cuts through to the weak-side corner, three exchanges; quick
                             reversal top -> wing while X3 is still in the lane -> catch-and-shoot
  cut-drive                  same, X3 recovers in time -> drive the closeout, X4 helps, kick to O1 in the corner
  screen                     O4 runs the baseline, X4 follows, O5 screens X4 (the follower), X5 stays home -> corner three
  overload                   4 on the right, X3 alone on the weak side in the lane -> corner, wing, skip -> long closeout
  hipost                     O5 flashes to the FT line, X5 steps up, X4 slides in -> short corner O4 open, finish
  mistakes: m-static, m-stand, m-purpose, m-spacing, m-ignore

  python3 learn/episodes/E2AL-023/plays.py   (from template/) -> tactical/plays/e2al23-*.json + plays-index.json
"""
import json, math, os, sys

dist2 = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, ball_rules, RIM  # noqa: E402
from helpkit import smooth_tracks  # noqa: E402
from matchup import MUPlay, SET122, AREA  # noqa: E402

ALL = {}
PLAYS = os.path.join(HERE, '..', '..', '..', 'tactical', 'plays')


def _shot_ready(d):
    ev = d['ball']
    for i, e in enumerate(ev):
        if e['type'] != 'pass':
            continue
        j = i + 1
        while j < len(ev) and ev[j]['type'] == 'hold' and ev[j]['player'] == e['to'] and not ev[j].get('dribble'):
            j += 1
        if j > i + 1 and j < len(ev) and ev[j]['type'] == 'shot' and ev[j]['player'] == e['to']:
            d['actions'].setdefault(e['to'], []).append({'type': 'shotready', 'face': 'rim', 'from': r3(e['t1'] - 0.3), 'to': r3(ev[j]['t0'])})
            d['shotReady'] = True


def reg(p, end=None):
    p.finish(end=end)
    p.simulate()
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks}
    d = p.to_dict()
    keep = [e['player'] for e in d['ball'] if e['type'] == 'layup']
    smooth_tracks(d, keep=keep)
    ball_rules(d)
    _shot_ready(d)
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    return p


def new(pid, title, defence='matchup', off=None, ball='O1'):
    p = MUPlay('e2al23-' + pid, 'E2AL-023 ' + title, defence)
    off = dict(off or SET122)
    # defenders start on their rule spots (simulate() rewrites them; the start only needs 5 bodies)
    p.start(off, {f'X{i}': (off[f'O{i}'][0] * 0.8, off[f'O{i}'][1] - 0.8) for i in range(1, 6)}, ball=ball)
    p.secure_catch = 0.3
    return p


# ============================================================================================ the cut (identification + ch6)
CORNER_L = (-6.85, 1.3)
WING_L = (-5.1, 6.6)
SLOT_L = (-1.6, 8.7)


def cutbase(p, kind='mu', t_pass=0.8):
    """O1 passes to O2 (right wing) and cuts through the lane to the weak-side corner; O4 lifts from the corner to the
    left wing, O3 fills the left slot. Match-up: X1 follows O1 to the lane line and hands him to X4 (back line), returns
    and picks up O3 in the slot; X3 stays in his area and picks up O4; X4 takes the cutter. Returns the timing dict."""
    if kind == 'zone':
        p.zone_all(0.0)
    else:
        p.match(0.0)
    p.hold_to(t_pass)
    c = p.pass_('O1', 'O2', t_pass, mark='entry', **({'style': 'overhead', 'arc': 3.0, 'fl': 0.82} if kind == 'zone' else {}))
    T = r3(t_pass + 0.04)
    end = p.move('O1', T, [(-0.55, 7.5), (-0.4, 4.9), (-1.0, 2.3), (-3.4, 1.05), CORNER_L], 'cut', tag='pass and cut through')
    p.mark('cut', T)
    e4 = p.move('O4', T + 1.0, [(-6.3, 3.6), WING_L], 'run', tag='lifts to the wing (fills)')
    e3 = p.move('O3', T + 0.7, [(-3.4, 8.1), SLOT_L], 'jog', tag='fills the slot')
    th = r3(T + 1.5)                                    # O1 is well inside the paint: the lane-line handoff
    tm = {'pass': t_pass, 'catch': c, 'cut': T, 'cut_end': end, 'handoff': th, 'fill3': e3, 'fill4': e4}
    if kind == 'mu':
        p.assign(r3(T + 0.75), 'X4', (-3.6, 2.5))       # back line: leaves the lifting corner, waits for the cutter
        p.tune['X4'] = {'shift': 0.3, 'b1': 0.5, 'b2': 0.5, 't0': th, 'lead': 0.7}  # takes the cutter: chases him to the corner
        p.vmax['X4'] = 6.0
        p.tune['X3'] = {'shift': 1.0, 'b1': 0.8, 'b2': 0.9, 't0': T}   # stays high in his area while O4 lifts into it
        p.handoff(th, 'O1', 'X1', 'X4', back_to=(-0.5, 6.6), call='YOURS!')
        p.call(th + 0.2, 'X4', 'GOT HIM!')
        p.assign(r3(th + 0.6), 'X1', 'O3')              # back in his area: picks up whoever filled it (O3)
        p.tune['X1'] = {'shift': 0.6, 'b1': 1.3, 't0': th}  # under the reversal pass, not in its lane
        p.assign(r3(T + 1.2), 'X3', 'O4')               # stays in his area: lets O3 go, takes O4 lifting into it
        p.call(T + 1.2, 'X3', 'SWITCH!')
        p.mark('release', th)
        p.mark('exchange', th)
        p.x1_pick = lambda t: None
    elif kind == 'man':
        p.mark('release', end)
    else:
        p.mark('release', th)
    return tm


def ident(kind):
    p = new('id-' + kind, f'identification: the cutter test ({kind})', 'matchup' if kind == 'mu' else kind)
    tm = cutbase(p, kind)
    if kind == 'mu':
        p.x1_pick(tm['fill3'])
    p.hold_to(tm['cut_end'] + 1.2)
    return reg(p, end=tm['cut_end'] + 1.8)


# ============================================================================================ spacing / shape
def around(p, slow=1.0):
    """ball around the 1-2-2: O1 -> O2 -> O1 -> O3 (every catch guarded by the matched defender)"""
    p.hold_to(0.7)
    c1 = p.pass_('O1', 'O2', 0.7, mark='p1')
    c2 = p.pass_('O2', 'O1', c1 + 1.0 * slow, mark='p2')
    c3 = p.pass_('O1', 'O3', c2 + 1.0 * slow, mark='p3')
    return c3


def base():
    p = new('base', 'spacing: one attacker in each area, ball around the 1-2-2')
    p.match(0.0)
    c = around(p)
    p.hold_to(c + 1.2)
    return reg(p, end=c + 1.6)


def trad():
    p = new('trad', 'a traditional 2-3 zone vs the 1-2-2: same shape, wing gaps', 'zone')
    p.zone_all(0.0)
    c = around(p)
    p.hold_to(c + 1.2)
    return reg(p, end=c + 1.6)


# ============================================================================================ attacking the exchange
def cut(drive=False, ignore=False):
    pid = 'cut-drive' if drive else ('m-ignore' if ignore else 'cut')
    p = new(pid, {'cut': 'cut, exchange, quick reversal, catch-and-shoot', 'cut-drive': 'cut, exchange, reversal, drive the closeout, kick to the corner',
                  'm-ignore': 'mistake: ignoring the exchange (ball moves after it is over)'}[pid])
    tm = cutbase(p, 'mu')
    if drive:
        p.tune['X3'] = {'a2': 0.34, 'b2': 1.0, 't0': tm['cut'] + 1.2}   # sinks less: recovers in time
    else:
        p.tune['X3'] = {'a1': 0.5, 'b1': 2.4, 'a2': 0.5, 'b2': 2.4, 'cap': 4.4, 'shift': 2.4, 't0': tm['cut'] + 1.2}   # deep in the lane
    wait = 2.6 if ignore else 0.0
    r1 = r3(max(tm['fill3'] + 0.05, tm['catch'] + 1.0) + wait)
    if not drive and not ignore:
        p.react['X3'] = 0.7
    p.vmax['X3'] = 5.05                             # ball-watching in the lane
    c1 = p.pass_('O2', 'O3', r1, mark='rev1')
    c2 = p.pass_('O3', 'O4', c1 + 0.95, mark='rev2', min_hold=0.95)
    p.mark('reversal', r1)
    if ignore:
        p.hold_to(c2 + 1.3)
        p.mark('stuck', c2 + 0.4)
        c3 = p.pass_('O4', 'O3', c2 + 1.3, mark='reset')
        p.hold_to(c3 + 0.8)
        return reg(p, end=c3 + 1.2)
    if not drive:
        p.act('O4', {'type': 'face', 'face': 'rim', 'from': r3(c2 - 0.3), 'to': r3(c2 + 0.5)})
        sh = p.shot('O4', r3(c2 + 0.45), three=True)
        p.claim(type='open', player='O4', at='shot', min=1.8, says='X3 still coming back from the lane')
        return reg(p)
    # drive the closeout: baseline-side drive, X4 (back line, on O1 in the corner) helps, kick to the corner
    T = r3(c2 + 0.5)
    end = p.dribble('O4', T, T + 1.9, [(-4.6, 5.0), (-3.6, 3.6), (-2.7, 2.9)], 'run', mark='drive')
    p.force('X4', T + 0.55, end + 0.8, (-2.6, 2.4))
    p.call(T + 0.6, 'X4', 'HELP!')
    k = p.pass_('O4', 'O1', r3(end + 0.05), mark='kick')
    p.shot('O1', r3(k + 0.45), three=True)
    p.claim(type='open', player='O1', at='shot', min=1.8, says='the back line helped: the corner is open')
    return reg(p, end=p.tb + 1.8)


# ============================================================================================ screen the follower
def screen():
    """ball on the right wing; O4 runs the baseline from the left corner to the right corner; X4 follows him across;
    O5 screens X4 (the follower); X5 stays home on O5 (the switch is not called) -> corner three"""
    p = new('screen', 'screen the follower: baseline runner, the post screens X4, corner three')
    p.match(0.0)
    p.hold_to(0.6)
    c = p.pass_('O1', 'O2', 0.6, mark='entry')
    T = r3(c + 0.4)
    spot = (2.75, 1.3)                                          # V2 (SYS-1, 3 s): screen set outside the lane line
    t5 = p.move('O5', T, [spot], 'adjust', tag='steps down to screen')
    end = p.move('O4', T + 0.3, [(-4.6, 0.6), (-1.5, 0.45), (1.4, 0.4), (3.6, 0.55), (5.3, 0.95), (6.85, 1.3)], 'cut', tag='runs the baseline, rubs off the screen')
    def trail(t):                                               # X4 follows the runner: on his hip, high side, a step behind
        o = p.m['O4'].at(t + 0.15)
        k = min(1.0, max(0.0, (t - T - 0.3) / 1.0))
        return (o[0] + 0.6 - 1.5 * k, o[1] + 0.9 - 0.3 * k)
    p.force('X4', T + 0.3, 99.0, trail)
    p.mark('run', T + 0.3)
    sp = r3(max(end + 0.05, c + 1.0))
    k = p.pass_('O2', 'O4', sp, mark='corner')
    p.shot('O4', r3(k + 0.45), three=True)
    # contact: a dry run of the rules shows when the follower X4 reaches the screener
    p.finish()
    p.simulate()
    tc = ta = None
    for i in range(600):
        t = t5 + i * 0.02
        xp = p.m['X4'].at(t)
        if xp[0] < spot[0] - 0.3 and ta is None and dist2(xp, spot) < 3.1:
            ta = r3(t)                                          # X4 sees the runner go by: from here he runs into the screen
        if xp[0] < spot[0] - 0.3 and dist2(xp, spot) < 1.05:
            tc = r3(t)
            break
    assert tc is not None and ta is not None, 'screen: follower never reaches the screener'
    xp = p.m['X4'].at(tc)
    L = dist2(xp, spot)
    stuck = (spot[0] + (xp[0] - spot[0]) / L * 0.95, spot[1] + (xp[1] - spot[1]) / L * 0.95)
    tc = r3(tc + 0.15)
    p.screen('O5', 'X4', r3(t5 + 0.05), r3(tc + 1.4), contact=tc, kind='away', label='screen')
    p.forces['X4'][0] = (T + 0.3, ta, trail)
    p.force('X4', ta, tc + 1.6, stuck, hard=True)                          # stopped on the screener's chest
    p.assign(r3(tc + 1.6), 'X4', 'O5')                         # the screened defender stays with the screener
    p.call(tc - 0.1, 'X4', 'SWITCH?')
    p.assign(0.0, 'X5', 'O5')                                   # stays home: nobody takes the runner
    p.mark('contact', tc)
    p.claim(type='open', player='O4', at='shot', min=2.5, says='X5 stayed home, X4 is screened')
    return reg(p)


# ============================================================================================ overload
def overload():
    """O3 cuts through to the right corner (X3 follows to the lane line, hands him to X5), O1 slides to the right slot,
    O4 lifts to the left wing; X4 slides across to O5; X3 is the only weak-side defender, sunk in the lane.
    Ball: O2 -> O3 (corner) -> O2 -> skip to O4 -> long closeout, three"""
    p = new('overload', 'overload one side, corner, wing, skip to the weak side')
    p.match(0.0)
    p.tune['X3'] = {'a1': 0.5, 'b1': 2.6, 'a2': 0.5, 'b2': 2.6, 'cap': 5.0, 'shift': 2.6, 't0': 3.0}
    p.react['X3'] = 0.7
    p.vmax['X3'] = 5.0
    p.hold_to(0.6)
    c = p.pass_('O1', 'O2', 0.6, mark='entry')
    T = r3(c + 0.2)
    e3 = p.move('O3', T, [(-3.3, 5.4), (-0.8, 3.7), (2.0, 3.85), (4.7, 3.0), (6.85, 1.3)], 'cut', tag='cuts through to the strong-side corner')
    p.move('O1', T + 0.5, [(2.6, 8.45)], 'jog', tag='slides to the ball-side slot')
    p.move('O4', T + 0.9, [(-6.3, 3.8), (-5.2, 6.7)], 'run', tag='lifts: the lone weak-side attacker')
    th = r3(T + 1.0)
    p.handoff(th, 'O3', 'X3', 'X5', back_to='O4', t_pick=r3(th + 0.6))
    p.tune['X5'] = {'lead': 0.8, 'shift': 0.6, 'b1': 0.6, 't0': th}
    p.assign(r3(T + 0.6), 'X4', (-0.5, 2.35))                 # slides across the lane, under X5's path ...
    p.assign(r3(T + 1.9), 'X4', 'O5')                          # ... and takes the post once X5 has left
    p.call(T + 1.9, 'X4', 'GOT HIM!')
    p.mark('overload', e3)
    c1 = p.pass_('O2', 'O3', r3(e3 + 0.3), mark='corner')
    c2 = p.pass_('O3', 'O2', c1 + 1.0, mark='back')
    c3 = p.pass_('O2', 'O4', c2 + 1.0, style='overhead', arc=3.2, fl=1.15, mark='skip')
    c3 = r3(p.marks['skip'] + 1.15)                             # V2 (SYS-2): the flight is capped (apex <= 3.2 m); the shot keeps V1 time
    p.shot('O4', r3(c3 + 0.4), three=True)
    p.claim(type='open', player='O4', at='shot', min=1.3, says='long closeout from the lane')
    return reg(p, end=p.tb + 2.0)


# ============================================================================================ high post and short corner
def hipost():
    p = new('hipost', 'high post flash, X5 steps up, X4 slides in, short corner finish')
    p.match(0.0)
    p.hold_to(0.6)
    p.move('O4', 0.3, [(-4.35, 0.95)], 'jog', tag='to the short corner')
    c = p.pass_('O1', 'O3', 0.6, mark='entry')
    # V2 (SYS-1, 3 s): the flash goes up the lane line and ends ON the free-throw line (y 6.05), not inside the lane
    f = p.move('O5', c - 0.2, [(2.75, 3.7), (0.2, 6.05)], 'cut', tag='flashes to the free-throw line')
    p.mark('flash', c - 0.2)
    c2 = p.pass_('O3', 'O5', r3(max(c + 1.0, f - 0.55)), style='overhead', arc=2.9, fl=0.8, mark='hp')
    c2 = r3(p.marks['hp'] + 0.8)                                # V2 (SYS-2): flight capped; the reads keep V1 times
    p.act('O5', {'type': 'face', 'face': 'rim', 'from': r3(c2 - 0.1), 'to': r3(c2 + 1.1)})
    p.force('X4', r3(c2 + 0.15), r3(c2 + 3.0), (-1.0, 2.25))
    p.call(c2 + 0.2, 'X4', 'RIM!')
    p.mark('slide', c2 + 0.15)
    c3 = p.pass_('O5', 'O4', r3(c2 + 1.1), style='bounce', mark='low')
    p.act('O4', {'type': 'face', 'face': 'rim', 'from': r3(c3 + 0.25), 'to': r3(c3 + 3.0)})
    p.layup('O4', c3)
    p.claim(type='open', player='O4', at='gather', min=1.0, says='short corner open')
    return reg(p)


# ============================================================================================ mistakes
def m_static():
    p = new('m-static', 'mistake: treating it like a static zone (ball around, nobody moves)')
    p.match(0.0)
    c = around(p)
    c4 = p.pass_('O3', 'O1', c + 1.0, mark='p4')
    c5 = p.pass_('O1', 'O2', c4 + 1.0, mark='p5')
    p.hold_to(c5 + 1.0)
    p.mark('contested', c5 + 0.3)
    p.miss('O2', r3(c5 + 1.0), three=True)
    return reg(p, end=c5 + 2.6)


def m_stand():
    p = new('m-stand', 'mistake: standing still after passing')
    p.match(0.0)
    p.tune['X1'] = {'a1': 0.45, 'b1': 1.6}                  # relaxes: sags into the gap
    p.hold_to(0.8)
    c = p.pass_('O1', 'O2', 0.8, mark='entry')
    p.mark('stand', c + 0.2)
    p.hold_to(c + 2.2)
    c2 = p.pass_('O2', 'O1', c + 2.2, mark='back')
    p.hold_to(c2 + 0.8)
    return reg(p, end=c2 + 1.2)


def m_purpose():
    p = new('m-purpose', 'mistake: cutting without purpose (into the post area, nobody fills)')
    p.match(0.0)
    p.hold_to(0.6)
    c = p.pass_('O1', 'O2', 0.6, mark='entry')
    T = r3(c + 0.3)
    # V2 (SYS-1, 3 s): the purposeless cut ends next to the post, just outside the lane (the mistake is the crowd, not 3 s)
    e = p.move('O3', T, [(-3.2, 5.3), (-0.6, 3.6), (2.75, 2.95)], 'cut', tag='cuts into the crowd')
    p.mark('crowd', e)
    p.handoff(r3(T + 1.6), 'O3', 'X3', 'X5', back_to=AREA['X3'])
    p.hold_to(e + 1.6)
    p.mark('stuck', e + 0.4)
    return reg(p, end=e + 2.0)


def m_spacing():
    p = new('m-spacing', 'mistake: poor spacing (two attackers in one area)', off={**SET122, 'O3': (-2.3, 8.3)})
    p.match(0.0, {'X3': 'O3'})
    p.tune['X3'] = {'a1': 0.5, 'b1': 1.5}
    p.hold_to(1.0)
    c = p.pass_('O1', 'O3', 1.0, fl=0.36, mark='crowd')
    p.hold_to(c + 1.8)
    p.mark('stuck', c + 0.4)
    return reg(p, end=c + 2.2)


if __name__ == '__main__':
    os.makedirs(PLAYS, exist_ok=True)
    for k in ('mu', 'man', 'zone'):
        ident(k)
    base(); trad(); cut(); cut(drive=True); cut(ignore=True); screen(); overload(); hipost()
    m_static(); m_stand(); m_purpose(); m_spacing()
    json.dump(sorted(ALL), open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    print(len(ALL), 'plays', {k: v['duration'] for k, v in ALL.items()})
