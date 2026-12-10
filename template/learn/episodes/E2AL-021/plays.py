#!/usr/bin/env python3
"""E2A LEARN 021 - THE HAMMER ACTION: every play of the lesson (game speed; the edit remaps time).

ONE alignment (learn/lib/hammerkit.py): O1 drives the baseline from the right wing, O5 high post, O3 safety at the top,
O2 shooter on the weak-side wing, O4 screener at the weak-side block. Only the DEFENSE changes and every offensive
decision answers it (the Hammer is a read, not a rigid play):

  base      X5 steps in on the drive, X2 sinks into the lane; O4 back-screens X2 ON TIME (after he sinks); O2 fades to
            the deep corner; Hammer pass over the top (overhead, clear of every body) -> catch-and-shoot three
  deep      X2 sinks all the way to the rim: longer recovery, the screen buries him -> wide-open corner three
  finish    nobody helps (X5 stays home, X2 stays home) -> the driver finishes at the rim
  switch    X4 switches out to the fading shooter; O4 seals X2 on his back and dives -> drop-off pass, layup
  pnr       entry from a high pick and roll (O5 screens, pops); X5 drops and stops the drive; same weak-side Hammer
  flash     X2 anticipates the corner pass (jumps out early, no screen to set); X5 helped -> O5 flashes to the middle,
            pass over X5 to O5, jumper
  mistakes  m-early (screen before the help: X2 goes around), m-short (shooter stops short of the corner), m-nohelp
            (drive stops short, nobody helps, corner covered), m-telegraph (eyes on the corner, X2 jumps the pass),
            m-timing (shooter fades too early, X2 follows him), m-force (switch: the corner is covered, X4 steals it)

Coach frame (x right, y up from the baseline, rim (0, 1.575)). Shared ball rules (playkit.ball_rules) + shot-ready
catches.   python3 learn/episodes/E2AL-021/plays.py   -> template/tactical/plays/e2al21-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, ball_rules, auto_cross  # noqa: E402
from helpkit import chase, smooth_tracks, toward  # noqa: E402
from hammerkit import setup, screen_spot, CORNER  # noqa: E402

ALL = {}
PLAYS = os.path.join(HERE, '..', '..', '..', 'tactical', 'plays')
PICK = (2.6, 1.3)                         # the driver's jump stop: right of the front of the rim
DRIVE = [(5.75, 4.25), (5.15, 2.6), (3.85, 1.6), PICK]
X5_HELP = (1.6, 2.5)                      # the big defender steps in, above the driver (keeps the baseline pass lane clear)
X2_SINK = (-1.25, 3.85)                   # weak side sinks into the lane (protects the rim)


def _shot_ready(d):
    ev = d['ball']
    for i, e in enumerate(ev):
        if e['type'] != 'pass' or e.get('intercept'):
            continue
        j = i + 1
        while j < len(ev) and ev[j]['type'] == 'hold' and ev[j]['player'] == e['to'] and not ev[j].get('dribble'):
            j += 1
        if j > i + 1 and j < len(ev) and ev[j]['type'] == 'shot' and ev[j]['player'] == e['to']:
            d['actions'].setdefault(e['to'], []).append({'type': 'shotready', 'face': 'rim', 'from': r3(e['t1'] - 0.3), 'to': r3(ev[j]['t0'])})
            d['shotReady'] = True


def reg(p, end=None, cross=False):
    p.finish(end=end)
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'calls': p.calls}
    d = p.to_dict()
    keep = [e['player'] for e in d['ball'] if e['type'] == 'layup']
    smooth_tracks(d, keep=keep)
    ball_rules(d)
    if cross:
        auto_cross(d, min_run=0.3)
    _shot_ready(d)
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    return p


# ================================================================================================ the common drive
def drive(p, t=0.55, path=DRIVE, dur=2.5, help_=True, sink=X2_SINK, x5=X5_HELP, gap=0.75):
    """O1 beats X1 to the baseline; X5 steps in (help), X2 sinks; X3 and X4 adjust. Returns the pick-up time."""
    p.hold_to(t)
    end = p.dribble('O1', t, t + dur, list(path), 'run', mark='drive')
    chase(p, 'X1', 'O1', t + 0.15, end + 0.35, gap=gap, side=0.1, lag=0.3)
    if help_:
        p.move('X5', t + 1.05, [x5], 'run', tag='steps in: stops the ball')
        p.call(t + 1.1, 'X5', 'BALL!')
        p.mark('help', t + 1.05)
    if sink:
        p.move('X2', t + 0.95, [sink], 'shuffle' if sink == X2_SINK else 'run', tag='sinks into the lane')
        p.mark('sink', t + 0.95)
    p.move('X3', t + 1.1, [(-0.2, 6.55)], 'shuffle', tag='sags to the middle')
    return end


def hammer_screen(p, t, target='X2', at=None, contact=None, off=1.1, hit=True, legal=True, x4=None, via=None):
    """O4 steps up and sets the back screen on `target` (between him and the corner); X4 stays inside O4"""
    spot = at or screen_spot(p.m[target].pos)
    e = p.move('O4', t, ([via] if via else []) + [spot], 'run', tag='back screen on the helper')
    p.move('X4', t + 0.12, [x4 or toward(spot, (-0.4, 1.2), 0.85)], 'shuffle', tag='stays inside his man')
    ts = r3(e + 0.06)
    p.screen('O4', target, ts, ts + off, contact=contact, hit=hit, legal=legal, label='hscreen')
    return ts


def fade(p, t, to=CORNER, kind='sprint', mark='fade'):
    """O2 fades behind the screen to the deep corner"""
    e = p.move('O2', t, [(-6.5, 3.35), to], kind, tag='fades to the corner')
    p.mark(mark, t)
    p.mark(mark + '_end', e)
    return e


def x2_recover(p, t, contact, over=((-2.05, 4.55), (-3.9, 3.95), (-5.6, 2.05)), close=(-6.05, 1.45)):
    """X2 tries to recover to the corner: runs into the screen (bump at `contact`), then goes over the top, closes out"""
    bump = toward(p.m['X2'].pos, p.m['O4'].pos, 0.05)
    p.move('X2', t, [bump], 'adjust', tag='turns to recover')
    e = p.move('X2', contact + 0.3, list(over), 'run', tag='over the top of the screen: late')
    p.move('X2', e + 0.02, [close], 'closeout', tag='closeout: late')


def rebound(p, x, at, delay=0.6):
    """defensive rebound after a miss: x is already standing at `at` before the ball comes off the ring (rule 12)"""
    e = p.move(x, max(p.m[x].t + 0.02, p.tb - 1.1), [at], 'shuffle', tag='rebound position')
    return p.rebound(x, r3(max(p.tb + delay, e + 0.1)))


def hammer_pass(p, t, arc=2.7, fl=0.95):
    c = p.pass_('O1', 'O2', t, style='overhead', arc=arc, fl=fl, mark='hammer')
    return c


# ================================================================================================ base: Hammer from a baseline drive
def base(pid='e2al21-base', title='E2AL-021 the Hammer: baseline drive, back screen, fade, Hammer pass'):
    p = setup(pid, title)
    end = drive(p)                                   # pick-up ~2.95
    ts = hammer_screen(p, 1.6, contact=3.05)
    fade(p, 2.7)
    x2_recover(p, 2.85, 3.05)
    p.mark('pick', end)
    c = hammer_pass(p, r3(end + 0.5))
    p.move('O5', end + 0.1, [(1.25, 6.7)], 'adjust', tag='holds the high post: outlet')
    p.shot('O2', r3(c + 0.4), three=True)
    p.claim(type='open', player='O2', at='shot', min=1.8, says='Hammer: the screen pins X2, the corner is open')
    p.mark('screen_set', ts)
    return reg(p)


# ================================================================================================ deep help
def deep():
    p = setup('e2al21-deep', 'E2AL-021 against deep help: X2 sinks to the rim, the screen buries him')
    end = drive(p, sink=(-0.75, 2.75))
    spot = screen_spot((-0.75, 2.75), d=0.95)
    ts = hammer_screen(p, 1.6, at=spot, contact=3.1, x4=(-2.55, 1.35), via=(-2.75, 2.75))
    fade(p, 2.7)
    x2_recover(p, 2.9, 3.1, over=((-1.35, 3.55), (-3.4, 3.65), (-5.45, 2.15)), close=(-5.95, 1.5))
    c = hammer_pass(p, r3(end + 0.5))
    p.shot('O2', r3(c + 0.4), three=True)
    p.claim(type='open', player='O2', at='shot', min=2.3, says='deep help: wide open corner')
    p.mark('screen_set', ts)
    return reg(p)


# ================================================================================================ no help: finish
def finish():
    p = setup('e2al21-finish', 'E2AL-021 no help comes: the driver finishes at the rim')
    end = drive(p, path=[(5.75, 4.25), (5.15, 2.6), (3.85, 1.65)], dur=2.0, help_=False, sink=None, gap=1.05)
    p.move('X2', 1.7, [(-2.6, 4.7)], 'adjust', tag='stays home with the shooter')
    p.move('X5', 1.6, [(1.6, 5.4)], 'adjust', tag='stays home: no help')
    mk = p.layup('O1', end, finish=(0.75, 1.35))
    p.move('X1', end + 0.37, [(1.75, 2.05)], 'run', tag='trails to the rim: too late')
    p.claim(type='open', player='O1', at='gather', min=0.6, says='no help: finish')
    return reg(p)


# ================================================================================================ switch: screener seals and dives
def switch(pid='e2al21-switch', title='E2AL-021 the defense switches the back screen: O4 seals X2 and dives', force=False):
    p = setup(pid, title)
    end = drive(p)
    ts = hammer_screen(p, 1.6, contact=3.05, off=0.8)
    fade(p, 2.7)
    # X4 switches out to the shooter; X2 bumps into O4 and takes him (on O4's back, high side)
    p.move('X4', 2.95, [(-4.4, 1.95), (-5.95, 1.35)], 'run', tag='switch: jumps out to the corner')
    p.call(2.95, 'X4', 'SWITCH!')
    p.guard('X4', 'O2', 2.95)
    p.guard('X2', 'O4', 2.95)
    bump = toward(p.m['X2'].pos, p.m['O4'].pos, 0.05)
    p.move('X2', 2.85, [bump], 'adjust', tag='takes the screener')
    if force:
        c = p.steal('O1', 'X4', r3(end + 0.5), style='overhead', arc=2.7, fl=1.0, mark='hammer')
        p.move('O4', ts + 0.85, [(-1.55, 2.75)], 'jog', tag='seals')
        p.move('X2', 3.3, [(-1.2, 3.45)], 'shuffle', tag='on his back')
        return reg(p, end=c + 1.4)
    # O4 seals: reverse pivot, X2 on his back, dives to the front of the rim
    sd = p.move('O4', ts + 0.85, [(-1.5, 2.75), (-0.85, 2.25)], 'run', tag='seals and dives')
    p.move('X2', 3.3, [(-1.2, 3.5), (-0.95, 3.25)], 'shuffle', tag='on his back: trails')
    p.mark('seal', ts + 0.85)
    c = p.pass_('O1', 'O4', r3(max(end + 0.3, sd - 0.3)), style='bounce', mark='drop')
    p.layup('O4', c, finish=(-0.7, 1.4))
    p.claim(type='open', player='O4', at='gather', min=0.9, says='switch: the screener seals, layup')
    return reg(p)


# ================================================================================================ after a pick and roll
def pnr():
    off = {'O1': (1.7, 8.45), 'O2': (-5.45, 5.55), 'O3': (-2.6, 8.2), 'O4': (-3.25, 1.95), 'O5': (2.55, 6.0)}
    deff = {'X1': (1.5, 7.55), 'X2': (-2.2, 4.4), 'X3': (-1.95, 7.1), 'X4': (-2.5, 1.9), 'X5': (2.15, 5.15)}
    p = setup('e2al21-pnr', 'E2AL-021 the Hammer after a pick and roll: pop, drop, baseline drive, Hammer pass', off=off, deff=deff)
    p.role('O5', 'Ball screener (pops)')
    p.role('O3', 'Safety (top left)')
    scr = (2.5, 7.75)
    e = p.move('O5', 0.5, [scr], 'jog', tag='ball screen')
    p.screen('O5', 'X1', r3(e + 0.05), r3(e + 1.05), contact=r3(e + 0.65), kind='ball', label='bscreen')
    p.hold_to(e + 0.35)
    t = r3(e + 0.35)
    path = [(3.45, 8.55), (4.95, 6.6), (5.55, 4.4), (5.0, 2.65), (3.8, 1.6), PICK]
    end = p.dribble('O1', t, t + 4.5, path, 'run', mark='drive')
    chase(p, 'X1', 'O1', t + 0.3, end, gap=0.9, side=0.1, lag=0.3, blend=1.6)
    p.move('O5', e + 1.15, [(1.0, 8.55)], 'jog', tag='pops')
    p.move('X5', t + 0.6, [(2.75, 3.9), X5_HELP], 'run', tag='drop: retreats, stops the drive')
    p.call(t + 2.2, 'X5', 'BALL!')
    p.mark('help', t + 2.1)
    p.move('X2', t + 2.3, [X2_SINK], 'shuffle', tag='sinks into the lane')
    p.move('X3', t + 2.2, [(-1.2, 6.7)], 'shuffle', tag='sags')
    ts = hammer_screen(p, end - 1.45, contact=end + 0.1)
    fade(p, end - 0.35)
    x2_recover(p, end - 0.1, end + 0.1)
    c = hammer_pass(p, r3(end + 0.5))
    p.shot('O2', r3(c + 0.4), three=True)
    p.claim(type='open', player='O2', at='shot', min=1.8, says='same Hammer after the pick and roll')
    p.mark('screen_set', ts)
    return reg(p)


# ================================================================================================ anticipation: high-post flash
def flash():
    p = setup('e2al21-flash', 'E2AL-021 X2 anticipates the corner pass: the high post flashes to the middle')
    end = drive(p, sink=None)
    p.move('X2', 1.75, [(-3.1, 3.4)], 'shuffle', tag='reads the Hammer')
    p.move('O2', 2.4, [(-6.45, 3.7), CORNER], 'run', tag='fades to the corner')
    p.move('X2', 2.55, [(-4.95, 2.05)], 'run', tag='jumps out early: in the passing lane')
    p.call(2.6, 'X2', 'I GOT CORNER!')
    p.mark('jump', 2.55)
    p.move('X4', 2.3, [(-2.35, 2.3)], 'adjust', tag='holds the rim')
    p.move('X3', 2.3, [(-0.75, 7.3)], 'adjust', tag='back to the safety')
    fl = p.move('O5', end - 0.35, [(0.45, 4.85)], 'run', tag='flashes to the middle')
    p.mark('flash', end - 0.35)
    c = p.pass_('O1', 'O5', r3(max(end + 0.3, fl - 0.15)), style='overhead', arc=2.9, fl=0.6, mark='middle')
    p.move('X5', c + 0.05, [(1.3, 2.85)], 'run', tag='recovers: late')
    p.shot('O5', r3(c + 0.4), three=False)
    p.claim(type='open', player='O5', at='shot', min=1.6, says='his defender helped: O5 open in the middle')
    return reg(p)


# ================================================================================================ mistakes
def m_early():
    """screen set BEFORE the help: X2 sees it and goes around it, stays with O2 to the corner"""
    p = setup('e2al21-m-early', 'E2AL-021 mistake 1: screening too early')
    end = drive(p, sink=None)
    ts = hammer_screen(p, 1.0, target='X2', at=(-2.9, 3.25), contact=None, off=1.0, hit=False)
    p.move('X2', 1.75, [(-3.4, 4.85)], 'shuffle', tag='sees the screen: stays high')
    fade(p, 2.3)
    p.move('X2', 2.45, [(-5.0, 3.6), (-6.15, 2.1)], 'run', tag='goes around: with the shooter')
    p.call(2.4, 'X2', 'SCREEN LEFT!')
    c = hammer_pass(p, r3(end + 0.25))
    p.miss('O2', r3(c + 0.45), three=True, hit=0.22)
    p.mark('screen_set', ts)
    rebound(p, 'X4', (-1.05, 2.35))
    return reg(p)


def m_short():
    """the shooter stops short (inside the arc, near the screen): one defender guards two"""
    p = setup('e2al21-m-short', 'E2AL-021 mistake 2: poor corner spacing')
    end = drive(p)
    ts = hammer_screen(p, 1.6, contact=3.05)
    e = p.move('O2', 2.7, [(-5.1, 3.4), (-4.55, 1.75)], 'run', tag='stops short: inside the arc')
    p.mark('fade_end', e)
    p.move('X2', 2.85, [toward(p.m['X2'].pos, p.m['O4'].pos, 0.05)], 'adjust', tag='turns')
    p.move('X4', 3.0, [(-4.0, 2.7)], 'shuffle', tag='guards two: O4 and O2')
    c = p.pass_('O1', 'O2', r3(end + 0.5), style='overhead', arc=2.7, fl=0.85, mark='hammer')
    p.act('X4', {'type': 'contest', 'face': 'O2', 'from': r3(c + 0.1), 'to': r3(c + 1.2)})
    p.miss('O2', r3(c + 0.45), three=False, hit=0.2)
    p.mark('screen_set', ts)
    rebound(p, 'X5', (0.95, 2.45))
    return reg(p)


def m_nohelp():
    """the drive stops short of the paint: nobody helps, the corner stays covered"""
    p = setup('e2al21-m-nohelp', 'E2AL-021 mistake 3: driving without creating help')
    end = drive(p, path=[(5.75, 4.3), (5.05, 2.9)], dur=1.3, help_=False, sink=None)
    p.move('X2', 1.6, [(-2.9, 4.55)], 'adjust', tag='stays home')
    p.move('O4', 1.9, [(-2.9, 3.35)], 'jog', tag='no helper to screen')
    p.move('X4', 2.0, [(-2.35, 2.75)], 'shuffle', tag='inside his man')
    p.move('O2', 2.2, [(-6.45, 3.7), CORNER], 'run', tag='fades')
    p.move('X2', 2.3, [(-5.0, 3.5), (-6.15, 2.1)], 'run', tag='follows him: nothing stops him')
    c = p.pass_('O1', 'O2', r3(end + 0.95), style='overhead', arc=3.2, fl=1.2, mark='hammer')
    p.miss('O2', r3(c + 0.45), three=True, hit=0.25)
    rebound(p, 'X4', (-1.05, 2.35))
    return reg(p)


def m_telegraph():
    """the driver stares at the corner during the drive; X2 reads it, gets over the screen early and steals the pass"""
    p = setup('e2al21-m-telegraph', 'E2AL-021 mistake 4: telegraphing the pass')
    end = drive(p)
    p.act('O1', {'type': 'face', 'face': 'O2', 'from': 1.9, 'to': r3(end + 0.25)})
    p.mark('stare', 1.9)
    ts = hammer_screen(p, 1.6, contact=None, hit=False)
    fade(p, 2.7)
    p.move('X2', 2.3, [(-2.25, 4.45), (-4.0, 3.3), (-5.0, 1.8)], 'run', tag='reads the eyes: over the screen early, into the lane')
    p.call(2.35, 'X2', 'HE\'S LOOKING!')
    c = p.steal('O1', 'X2', r3(end + 0.25), style='overhead', arc=2.5, fl=0.8, mark='hammer')
    p.mark('screen_set', ts)
    return reg(p, end=c + 1.4)


def m_timing():
    """the shooter fades before the drive pulls any help: X2 simply follows him"""
    p = setup('e2al21-m-timing', 'E2AL-021 mistake 5: incorrect shooter timing')
    fade(p, 0.7)
    p.move('X2', 0.85, [(-4.9, 3.6), (-6.15, 2.1)], 'run', tag='simply follows him')
    end = drive(p, sink=None)
    p.move('O4', 2.2, [(-2.9, 3.35)], 'jog', tag='nobody to screen')
    p.move('X4', 2.3, [(-2.35, 2.75)], 'shuffle', tag='inside his man')
    c = hammer_pass(p, r3(end + 0.25))
    p.miss('O2', r3(c + 0.45), three=True, hit=0.25)
    rebound(p, 'X5', (0.95, 2.45))
    return reg(p)


if __name__ == '__main__':
    base(); deep(); finish(); switch(); pnr(); flash()
    m_early(); m_short(); m_nohelp(); m_telegraph(); m_timing()
    switch('e2al21-m-force', 'E2AL-021 mistake 6: forcing the Hammer pass into a switch', force=True)
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    print(len(ALL), 'plays')
