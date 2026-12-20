#!/usr/bin/env python3
"""E2A LEARN 020 - ATTACKING DEFENSIVE CLOSEOUTS: every play of the lesson (game speed; the edit remaps time).

ONE starting situation for every example (owner brief): five-out, O1 drives the left gap from the top, the left-wing
defender X3 helps, O1 kicks out to O3 on the left wing, O1 relocates to the left slot and X1 recovers to him. Only the
DEFENSE changes after the kick-out (how deep X3 helped, how he closes out, who helps next) and every offensive decision
is the answer to that defensive reaction (no predetermined moves):

  ex1   X3 helped deep and closes out late             -> catch-and-shoot three
  ex2   X3 flies out (uncontrolled, high side)          -> catch, drive past his shoulder, late help, layup
  fake  X3 arrives a little early, hard                 -> shot fake (opt-in v33 'fake' arms), drive, pull-up
  ex3   X3 closes out under control, takes the middle;  -> V3: drive the baseline anyway, X4 commits to the ball,
        X4 (strong side) is ready to help                    kick-out to O4 in the corner, open three
  ex4   X3 takes the baseline away, O3 beats him middle; X1 (top) helps -> kick-out to O1 (drifted into vision), three
  ex5   as ex4, X1 deeper; X2 rotates up to close out O1 -> extra pass to O2, three
  base  the kick-out and the catch only (chapters 2-3), O3 holds
  mistakes: m-predet (shoots over a controlled closeout), m-hold (holds, the advantage disappears), m-into (drives
  into a set defender), m-nohelp (drives into the helper, forced shot), m-noextra (contested shot, O2 open).

Help system: learn/lib/helpkit.py (FIVE_OUT, spots, chase, closeout). Coach frame (sx right, y up from the baseline,
rim (0, 1.575)). Shared ball rules (playkit.ball_rules) + shot-ready catches + catch facing the rim on every closeout catch.

  python3 learn/episodes/E2AL-020/plays.py   -> template/tactical/plays/e2al20-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, ball_rules, auto_cross, RIM  # noqa: E402
from helpkit import setup, closeout, toward, chase, smooth_tracks  # noqa: E402

ALL = {}
PLAYS = os.path.join(HERE, '..', '..', '..', 'tactical', 'plays')
O3 = (-5.25, 6.55)
CO = toward(O3, RIM, 1.0)                 # controlled closeout spot: one arm's length in front, between O3 and the rim
SLOT_L = (-2.1, 8.05)                     # O1 relocates here after the kick-out
SLOT_R = (0.75, 8.6)                      # ...and drifts here into the driver's vision (ex4 / ex5)


def _shot_ready(d):
    """catch-and-shoot receivers face the rim from 0.3 s before the catch to the release (mankit rule, E2AL-003)"""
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


def reg(p, end=None, **meta):
    p.finish(end=end)
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'calls': getattr(p, 'calls', [])}
    d = p.to_dict()
    keep = [e['player'] for e in d['ball'] if e['type'] == 'layup']
    smooth_tracks(d, keep=keep)
    ball_rules(d)                            # shared ball-handling rules (playkit, 2026-12-09)
    for e in d['ball']:                      # V3 opt-in: protecting hand fixed by the play (ex3 baseline drive: the
        if e['type'] == 'hold' and e.get('dribble') and e['player'] in meta.get('hand', {}):   # helper is ahead
            h, cr = meta['hand'][e['player']]                                                  # on the inside)
            e.update(hand=h, handSet=True)
            if cr:
                e['cross'] = cr
            else:
                e.pop('cross', None)
    if meta.get('late_help_cross'):
        auto_cross(d, min_run=0.3)           # the helper shows in the last bounces: cross to the hand away from him
    _shot_ready(d)
    if any(a['type'] == 'fake' for a in d['actions'].get('O3', [])):
        d['shotFake'] = True                 # v33 opt-in (2026-12-09, E2AL-020): 'fake' action = ball up to the set point
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    return p


# ================================================================================================ the common start
HELP = {'deep': (-1.25, 4.85), 'mid': (-1.95, 5.0)}


def start(pid, title, depth='mid'):
    """top drive in the left gap, X3 helps, kick-out to the left wing. Returns (play, kick release, catch)."""
    p = setup(pid, title, ball='O1', key='TOP')
    p.m['X1'].wp, p.m['X1'].pos = [[0.0, 0.2, 7.95]], (0.2, 7.95)      # shades the right: O1 goes left
    p.hold_to(0.7)
    end = p.dribble('O1', 0.7, 1.9, [(-0.85, 8.45), (-1.35, 7.0), (-1.55, 5.75)], 'run', mark='drive')
    chase(p, 'X1', 'O1', 0.85, end + 0.15, gap=0.8, side=0.6)
    p.move('X3', 0.95, [HELP[depth]], 'run', tag='helps in the gap')
    p.call(1.0, 'X3', 'HELP!')
    p.move('X4', 1.05, [(-2.1, 2.75)], 'shuffle', tag='low man')
    p.move('X2', 1.05, [(1.55, 5.3)], 'shuffle', tag='help side')
    p.move('X5', 1.15, [(1.0, 2.6)], 'shuffle', tag='low man, right')
    t = r3(end + 0.15)
    c = p.pass_('O1', 'O3', t, mark='kick')
    p.move('O1', t + 0.02, [(-1.75, 6.9), SLOT_L], 'jog', tag='pass, then relocate')
    p.move('X1', max(t + 0.2, p.m['X1'].t + 0.02), [(-1.45, 6.45), (-1.6, 7.15)], 'run', tag='recovers to his man')
    p.move('X4', t + 0.25, [(-4.9, 2.4)], 'run', tag='back to the corner')
    p.mark('catch', c)
    return p, t, c


def face_rim(p, c, to):
    p.act('O3', {'type': 'face', 'face': 'rim', 'from': r3(c - 0.25), 'to': r3(to)})


def rebound(p, x, at, delay=0.55):
    """defensive rebound after a miss: x is already standing at `at` (rule 12: the rebounder arrives before the ball)"""
    if p.m[x].t > p.tb - 0.3:
        pass
    e = p.move(x, min(p.tb - 0.45, max(p.m[x].t + 0.02, p.tb - 1.2)), [at], 'shuffle', tag='rebound position')
    return p.rebound(x, r3(max(p.tb + delay, e + 0.1)))


# ================================================================================================ chapters 2-3: the advantage
def base():
    p, t, c = start('e2al20-base', 'E2AL-020 the start: gap drive, help, kick-out to the wing')
    closeout(p, 'X3', t + 0.08, CO, chop=1.2)
    face_rim(p, c, c + 1.6)
    p.hold_to(c + 1.8)
    return reg(p, end=c + 2.2)


# ================================================================================================ example 1: late -> shoot
def ex1(pid='e2al20-ex1', title='E2AL-020 example 1: late closeout, catch-and-shoot', hold=False):
    p, t, c = start(pid, title, 'deep')
    closeout(p, 'X3', t + 0.32, CO, chop=1.2)
    if not hold:
        p.shot('O3', r3(c + 0.42), three=True)
        p.claim(type='open', player='O3', at='shot', min=1.7, says='late closeout: catch and shoot')
        return reg(p)
    # mistake: holds the ball, the defense recovers, the ball goes back out
    face_rim(p, c, c + 1.9)
    p.mark('hold', c + 0.4)
    p.hold_to(c + 2.0)
    c2 = p.pass_('O3', 'O1', c + 2.0, style='overhead', arc=3.0, fl=0.55, mark='reset')
    p.move('X3', c2 - 0.1, [(-4.25, 6.55)], 'adjust', tag='jump to the ball')
    return reg(p, end=c2 + 1.0)


# ================================================================================================ example 2: flies out -> drive
def ex2():
    p, t, c = start('e2al20-ex2', 'E2AL-020 example 2: aggressive closeout, drive past his shoulder, layup', 'mid')
    fly = (-4.6, 7.5)
    p.move('X3', t + 0.05, [(-3.6, 6.35), fly], 'sprint', vmax=5.0, tag='closeout: flies out, high side')
    p.act('X3', {'type': 'contest', 'face': 'O3', 'from': r3(c - 0.05), 'to': r3(c + 0.55)})
    p.mark('fly', c)
    face_rim(p, c, c + 0.45)
    T = r3(c + 0.32)
    end = p.dribble('O3', T, T + 1.25, [(-4.95, 5.45), (-3.85, 4.1), (-2.75, 3.15)], 'run', mark='drive')
    p.move('X5', T + 0.75, [(0.55, 2.35)], 'shuffle', tag='low man helps late')
    p.move('X4', T + 0.4, [(-5.3, 2.2)], 'adjust', tag='stays home on the corner')
    p.layup('O3', end, finish=(-0.75, 1.4))
    p.move('X3', p.m['X3'].t + 0.18, [(-4.2, 5.9), (-2.75, 3.85)], 'run', tag='plants, turns, chases')
    chase(p, 'X3', 'O3', p.m['X3'].t + 0.02, end + 1.3, gap=1.0, side=0.6, lag=0.35, blend=1.0)
    p.claim(type='open', player='O3', at='gather', min=0.9, says='beaten closeout, late help: layup')
    return reg(p)


# ================================================================================================ shot fake and drive
def fake():
    p, t, c = start('e2al20-fake', 'E2AL-020 shot fake: a hard closeout bites, drive, pull-up', 'mid')
    arr = (-4.6, 5.95)
    p.move('X3', t + 0.05, [arr], 'closeout', tag='closeout: hard, arrives early')
    f0, f1 = r3(c + 0.4), r3(c + 0.8)
    face_rim(p, c, f0)
    p.act('O3', {'type': 'fake', 'face': 'rim', 'from': f0, 'to': f1})
    p.hold_to(f1 + 0.08)
    p.mark('fake', f0)
    p.move('X3', f0 + 0.1, [(-4.72, 6.12)], 'adjust', tag='bites: reaches for the ball')
    p.act('X3', {'type': 'contest', 'face': 'O3', 'from': r3(f0 + 0.08), 'to': r3(f1 + 0.35)})
    T = r3(f1 + 0.08)
    end = p.dribble('O3', T, T + 1.15, [(-5.8, 5.65), (-5.15, 4.45), (-3.75, 3.55)], 'run', mark='drive')
    chase(p, 'X3', 'O3', T + 0.35, end + 0.55, gap=1.6, side=0.5, lag=0.45)
    p.move('X5', T + 0.65, [(0.6, 2.5)], 'shuffle', tag='low man holds the rim')
    p.shot('O3', r3(end + 0.55), three=False, mark='shot')
    p.claim(type='open', player='O3', at='shot', min=1.1, says='the fake moved him: pull-up')
    return reg(p)


# ================================================================================================ example 3: strong-side help
def ex3():
    """V3 (owner 20 Dec): NO side step. X3 closes out under control and takes the middle; X4 (strong-side corner defender)
    is ready to help on the baseline. O3 reads it and drives anyway: the drive forces X4 to commit to the ball, O4 stays
    in the corner, O3 jump-stops and passes to the corner, O4 shoots an open catch-and-shoot three. The advantage comes
    from the penetration and the defensive reaction, not from an individual move."""
    p, t, c = start('e2al20-ex3', 'E2AL-020 example 3: strong-side help, drive, commit, kick to the corner three', 'mid')
    mid = (-4.6, 6.45)                       # on O3's middle side: shows the baseline
    ce = closeout(p, 'X3', t + 0.05, mid, chop=1.2)               # under control, in balance, takes the middle
    p.move('X4', p.m['X4'].t + 0.02, [(-4.25, 3.05)], 'shuffle', tag='strong-side help: ready on the baseline')
    p.mark('ready', p.m['X4'].t)
    T = r3(max(c + 0.42, ce + 0.05, p.m['X4'].t - 0.25))           # O3 reads it (triple threat) before he goes
    face_rim(p, c, T)
    p.hold_to(T)
    end = p.dribble('O3', T, T + 1.0, [(-5.05, 5.15), (-4.75, 4.0)], 'run', mark='drive')
    p.move('X3', T + 0.3, [(-4.45, 5.9), (-4.25, 5.15)], 'run', tag='beaten by the first dribble: trails on the high side')
    p.move('X4', T + 0.45, [(-4.2, 3.3)], 'shuffle', tag='commits to the ball: leaves O4')
    p.mark('commit', T + 0.45)
    p.call(T + 0.5, 'X4', 'BALL!')
    p.move('X5', T + 0.6, [(0.5, 2.45)], 'shuffle', tag='low man holds the rim')
    t2 = r3(end + 0.2)
    c2 = p.pass_('O3', 'O4', t2, mark='kick2')
    p.move('X4', t2 + 0.35, [(-5.35, 2.3)], 'run', tag='recovers to the corner: too late')
    p.move('O3', t2 + 0.15, [(-5.1, 3.7)], 'adjust', tag='passes, steps away from the trailing defender')
    p.shot('O4', r3(c2 + 0.42), three=True, mark='shot')
    p.claim(type='open', player='O4', at='shot', min=1.6, says='the drive pulled the strong-side help: open corner three')
    return reg(p, hand={'O3': (-1, None)})   # protecting hand: away from the trailing X3 (inside)


# ================================================================================================ examples 4 and 5
def middle_drive(pid, title, depth_x1, extra=False, wrong=None):
    """X3 closes out on the baseline side; O3 beats him to the middle; X1 (top) leaves O1 to stop the ball"""
    p, t, c = start(pid, title, 'mid')
    base_spot = (-4.75, 5.5)                 # baseline side: takes the baseline away, shows the middle
    ce = closeout(p, 'X3', t + 0.05, base_spot, chop=1.2)
    face_rim(p, c, c + 0.5)
    T = r3(max(c + 0.4, ce - 0.15))
    p.mark('close_end', ce)
    stop = (-2.35, 5.05) if wrong != 'nohelp' else (-1.8, 4.25)
    path = [(-4.45, 6.55), (-3.2, 5.75), stop] if wrong != 'nohelp' else [(-4.45, 6.55), (-3.15, 5.65), (-2.2, 4.75), stop]
    end = p.dribble('O3', T, T + (1.15 if wrong != 'nohelp' else 1.75), path, 'run', mark='drive')
    chase(p, 'X3', 'O3', T + 0.3, end + 0.45, gap=0.95, side=0.6, lag=0.35)
    hx = (-1.75, 4.3) if depth_x1 == 'mid' else (-1.6, 4.1)
    if wrong == 'nohelp':
        hx = (-0.95, 3.25)
    p.move('X1', T + 0.4, [hx], 'run', tag='top defender helps: stops the ball')
    p.mark('help', T + 0.4)
    p.call(T + 0.45, 'X1', 'BALL!')
    p.move('O1', T + 0.35, [(-0.7, 8.4), SLOT_R], 'jog', tag='drifts into the driver\'s vision')
    p.move('X5', T + 0.6, [(0.55, 2.55)], 'adjust', tag='low man holds the rim')
    if extra:
        p.move('X2', T + 0.9, [(1.25, 5.85)], 'shuffle', tag='sinks: ready to rotate up')
    if wrong == 'nohelp':
        p.move('X5', p.m['X5'].t + 0.02, [(0.5, 2.4)], 'shuffle', tag='low man meets him')
        p.miss('O3', r3(end + 0.5), three=False, hit=0.16)
        p.claim(type='open', player='O1', at='shot', min=3.0, says='the helper left O1: he was open')
        rebound(p, 'X5', (0.45, 2.15), delay=0.5)
        return reg(p, late_help_cross=True)
    t2 = r3(end + 0.25)
    c2 = p.pass_('O3', 'O1', t2, mark='kick2')
    p.mark('help_c', c2)
    # V2 (audit C-020-1, 3 seconds): after the kick-out the driver steps out of the lane to the short corner
    # (it stood on (-2.35, 5.05) until the end of the play: 3.9-5.6 s in the restricted area)
    p.move('O3', t2 + 0.12, [(-2.7, 4.3), (-3.0, 3.6)], 'jog', tag='passes and steps out of the lane (short corner, under X3)')
    if not extra:
        p.move('X1', t2 + 0.15, [(0.45, 7.5)], 'run', tag='recovers: late')
        p.shot('O1', r3(c2 + 0.42), three=True, mark='shot')
        p.claim(type='open', player='O1', at='shot', min=1.8, says='drive and kick: the helper\'s man is open')
        return reg(p, late_help_cross=True)
    # example 5: X2 rotates up to O1 (second rotation), X1 recovers toward O2's space too late
    p.move('X2', t2 + 0.1, [(0.6, 7.45)], 'closeout', tag='rotates up: closes out on O1')
    p.call(t2 + 0.1, 'X2', 'GOT HIM!')
    p.move('X1', t2 + 0.25, [(-0.4, 5.6)], 'run', tag='recovers')
    if wrong == 'noextra':
        p.miss('O1', r3(c2 + 0.75), three=True, hit=0.18)
        p.claim(type='open', player='O2', at='shot', min=3.0, says='O2 was open: one more pass')
        rebound(p, 'X5', (0.6, 2.3), delay=0.55)
        return reg(p, late_help_cross=True)
    t3 = r3(c2 + 0.55)
    c3 = p.pass_('O1', 'O2', t3, mark='extra')
    p.move('X2', max(t3 + 0.25, p.m['X2'].t + 0.02), [(3.35, 6.75)], 'shuffle', tag='too late')
    p.shot('O2', r3(c3 + 0.42), three=True, mark='shot')
    p.claim(type='open', player='O2', at='shot', min=1.8, says='extra pass: open three')
    return reg(p, late_help_cross=True)


# ================================================================================================ mistakes
def m_predet():
    p, t, c = start('e2al20-m-predet', 'E2AL-020 mistake 1: predetermined shot over a controlled closeout', 'mid')
    closeout(p, 'X3', t + 0.02, CO, chop=1.15)
    p.miss('O3', r3(c + 0.45), three=True, hit=0.2)
    rebound(p, 'X4', (-1.35, 2.2), delay=0.6)
    return reg(p)


def m_into():
    p, t, c = start('e2al20-m-into', 'E2AL-020 mistake 3: drives straight into a set defender', 'mid')
    ce = closeout(p, 'X3', t + 0.02, CO, chop=1.15)
    T = r3(max(c + 0.4, ce + 0.1))
    face_rim(p, c, T + 0.1)
    end = p.dribble('O3', T, T + 0.95, [(-4.85, 6.1)], 'run', mark='drive')
    p.move('X3', T + 0.05, [(-3.9, 5.2)], 'shuffle', tag='feet set: slides, stays in front')
    p.hold_to(end + 0.7)
    p.mark('stuck', end)
    p.act('O3', {'type': 'chin', 'from': r3(end + 0.05), 'to': r3(end + 0.7)})
    c2 = p.pass_('O3', 'O1', r3(end + 0.7), style='overhead', arc=3.2, fl=0.55, mark='reset')
    return reg(p, end=c2 + 1.0)


if __name__ == '__main__':
    base(); ex1(); ex2(); fake(); ex3()
    middle_drive('e2al20-ex4', 'E2AL-020 example 4: beat him middle, the top defender helps, kick-out three', 'mid')
    middle_drive('e2al20-ex5', 'E2AL-020 example 5: second rotation, extra pass, open three', 'deep', extra=True)
    m_predet()
    ex1('e2al20-m-hold', 'E2AL-020 mistake 2: holding the ball too long', hold=True)
    m_into()
    middle_drive('e2al20-m-nohelp', 'E2AL-020 mistake 4: drives into the helper, forced shot', 'mid', wrong='nohelp')
    middle_drive('e2al20-m-noextra', 'E2AL-020 mistake 5: contested shot, the extra pass is open', 'deep', extra=True, wrong='noextra')
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    print(len(ALL), 'plays')
