#!/usr/bin/env python3
"""E2A LEARN 054 - THE FULL-COURT MAN-TO-MAN PRESS: every play of the lesson (game speed; the edit remaps time).

Defence view of controlled full-court man-to-man pressure. Built with learn/lib/manpress.py (E2AL-019): the offence is
scripted, the DEFENCE IS COMPUTED from the man-press rules (on-ball containment on the middle shoulder / deny one pass
away / help two passes away / D5 safety deeper than the deepest attacker; pursuit with reaction lag, speed and
acceleration limits, no body contact). Lesson choices are rule events: a lag window (beaten), a screen, a switch, a
selective trap (second defender + rotations), a spot (show / steal lane / stop the ball).

Difference with E2AL-018 (Run and Jump): nobody leaves his man on purpose; the only trap is SELECTIVE (dribbler turns
his back or picks up the ball near the sideline). Difference with the zone presses (005, 010, 025, 045): every defender
guards a man, not an area.

Numbering: O4 thrower-in, O1 point guard (right), O2 (left), O3 middle, O5 deep. Xn guards On (D1-D5). Coach frame:
offence attacks y = 0, centre line y = 14, throw-in from behind y = 28, sx > 0 = right.

  python3 learn/episodes/E2AL-054/plays.py        -> template/tactical/plays/e2al54-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, catmull, arclen  # noqa: E402
from manpress import setup_mp as _setup_mp, ALIGN_MP, RIM, _u  # noqa: E402
from pressbreak import S  # noqa: E402
import contain  # noqa: E402  (reusable defensive-roles timeline, E2AL-054)

ALL = {}
GAP3 = dict(lat=0.4, latmax=1.8, goal=1.1, goal_far=0.6)   # V3: D3 help in the gap, goal-side
ONLY = sys.argv[1:]


def setup_mp(pid, title, align='deny', off=None, deff=None, ball='O4'):
    """V3: as manpress.setup_mp, but D3 STARTS on his gap spot (goal-side of O3, shaded to the ball), the same rule
    gap_help keeps during the play (no first-second correction from a spot in front of his man)"""
    deff = dict(deff or {})
    if 'X3' not in deff:
        o = dict(ALIGN_MP[align])
        o.update({k: S(v) if isinstance(v, str) else v for k, v in (off or {}).items()})
        o3, b = o['O3'], o[ball]
        lat = max(-GAP3['latmax'], min(GAP3['latmax'], GAP3['lat'] * (b[0] - o3[0])))
        g = GAP3['goal'] if ((b[0] - o3[0]) ** 2 + (b[1] - o3[1]) ** 2) ** 0.5 < 9.5 else GAP3['goal_far']
        rx, ry = _u(RIM[0] - o3[0], RIM[1] - o3[1])
        deff['X3'] = (round(o3[0] + lat + rx * g, 3), round(o3[1] + ry * g, 3))
    return _setup_mp(pid, title, align=align, off=off, deff=deff, ball=ball)


def reg(p, end=None, smooth=4, **meta):
    p.smooth_passes = smooth                 # manpress opt-in: softer hip-chase switches (accel <= 9 m/s2 over 0.2 s)
    # V3 (owner 20 Dec): D3 protects the middle WITHOUT over-playing in front of O3 (a pass over the top beat him):
    # whenever D3 is in help, he sits in the gap shaded to the ball but a step goal-side of his man (manpress gap_help)
    p.gap_help = {'X3': GAP3}
    p.finish(end=end)
    p.defend()
    contain.attach_roles(p)
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    return p


def drib(p, pid, t0, t1, pts, kind='run', mark=None, vavg=2.5):
    """live dribble that starts when the player's previous move has ended; controlled speed with the ball"""
    s0 = max(t0, p.m[pid].t + 0.02)
    L = arclen(catmull([p.m[pid].pos] + [tuple(q) for q in pts]))[-1]
    dur = max(t1 - t0, L / vavg)
    return p.dribble(pid, r3(s0), r3(s0 + dur), pts, kind, mark=mark)


def ib(p, rec, t, style='chest', step=(2.3, 25.6), **kw):
    return p.inbound('O4', rec, t, style=style, step_in=step, **kw)


def face(p, pid, who, t0, t1):
    p.act(pid, {'type': 'face', 'face': who, 'from': r3(t0), 'to': r3(t1)})


def vcut_catch(p, t0=0.3, sell=(3.0, 19.9), catch=(5.05, 22.5), rel_lead=0.62):
    """O1 beats the denial with a V-cut (D1 a step late at the plant), catches, chins, faces the court"""
    t1 = p.move('O1', t0, [sell], 'jog', tag='vcut-walk')
    p.mark('plant', t1)
    t2 = p.move('O1', t1 + 0.06, [catch], 'cut', tag='vcut-explode')
    p.lag('X1', t1 - 0.05, t2 + 0.2, 0.5)
    rel = r3(t2 - rel_lead)
    c = ib(p, 'O1', rel)
    p.chin('O1', c + 0.02, c + 0.55)
    face(p, 'O1', 'rim', c + 0.3, c + 0.9)
    p.mark('catch', c)
    return rel, c


def recover_front(p, c, front=(4.35, 21.6)):
    """after the V-cut catch D1 recovers IN FRONT on the MIDDLE side (never circles behind him: no side flip for the
    dribble hand) while the receiver chins and faces the court"""
    p.spot('X1', c - 0.2, front, vmax=5.0)
    p.mode('X1', 'onball', c + 0.75, man='O1', front=1.1, trail=False)
    p.mode('X1', 'man', c + 1.4, deny=0.95, front=1.3)               # an arm's length (body centres ~1.3 m)


def caught(pid, title, off=None, **kw):
    """deny alignment, O1 catches off a V-cut; D1 picks him up on the ball (middle shoulder)"""
    p = setup_mp(pid, title, off=off)
    rel, c = vcut_catch(p, **kw)
    recover_front(p, c)
    return p, rel, c


# ============================================================================================================ chapter 2
def c2_align():
    """all ten before the throw-in: D4 on the inbounder (middle side, inside the line), D1/D2 deny, D3 middle, D5 deep"""
    p = setup_mp('e2al54-c2-align', 'E2AL-054 initial assignments: inbound pressure, denial, the middle, deep protection')
    p.move('O1', 0.3, [(3.2, 21.6)], 'jog')
    p.move('O1', 1.5, [(3.9, 22.9)], 'jog')
    p.move('O1', 2.8, [(3.5, 22.2)], 'adjust')
    p.move('O2', 0.6, [(-3.1, 21.7)], 'jog')
    p.move('O2', 1.9, [(-3.8, 22.8)], 'jog')
    p.move('O2', 3.2, [(-3.5, 22.3)], 'adjust')
    p.move('O3', 0.4, [(0.9, 18.8)], 'jog')
    p.move('O3', 1.8, [(-0.6, 18.2)], 'jog')
    p.move('O3', 3.1, [(0.3, 18.6)], 'adjust')
    p.move('O5', 0.8, [(-0.8, 12.6)], 'jog')
    p.move('O5', 2.4, [(-1.6, 11.8)], 'jog')
    p.move('O4', 1.0, [(1.0, 28.75)], 'adjust')
    p.move('O4', 2.6, [(1.5, 28.75)], 'adjust')
    p.pb.update({'inbound': False})
    return reg(p, end=5.4)


# ============================================================================================================ chapter 3
def c3_contain():
    """on-ball containment: zig-zag dribble with a change of speed; D1 stays in front, an arm's length, middle shoulder"""
    p, rel, c = caught('e2al54-c3-contain', 'E2AL-054 on-ball containment: stance, distance, middle shoulder, slide')
    a = drib(p, 'O1', c + 0.95, c + 2.2, [(4.2, 20.6), (3.3, 19.7)], 'jog', mark='zig1')
    b = drib(p, 'O1', a + 0.02, a + 1.4, [(4.6, 18.5)], 'jog', mark='zig2')          # same live dribble (merged)
    e = drib(p, 'O1', b + 0.02, b + 0.9, [(4.85, 17.9)], 'walk', mark='slow')
    f = drib(p, 'O1', e + 0.02, e + 1.2, [(3.4, 15.4)], 'run', mark='burst')
    g = drib(p, 'O1', f + 0.02, f + 1.3, [(3.9, 13.6)], 'jog', mark='cross')
    p.move('O2', c + 0.5, [(-3.6, 18.0)], 'run')
    p.move('O2', c + 3.0, [(-4.2, 12.5)], 'run')
    p.move('O3', c + 0.6, [(0.9, 16.8)], 'jog')
    p.move('O3', c + 3.4, [(0.6, 11.2)], 'jog')
    p.move('O5', c + 1.6, [(-1.4, 7.4)], 'jog')
    p.move('O4', c + 0.6, [(-0.8, 24.0)], 'jog')
    return reg(p, end=r3(g + 0.6))


# ============================================================================================================ chapter 4
def c4_turn():
    """turning the ball handler: he tries the middle, D1 beats him to the spot (turn 1), sideline, beaten to the spot
    again (turn 2), back up the sideline: three turns in the backcourt; D3 sits in the gap"""
    p, rel, c = caught('e2al54-c4-turn', 'E2AL-054 turning the ball handler: beat him to the spot, every turn costs time')
    p.mode('X3', 'man', c, deny=0, helpmax=3.0)                         # the gap: one step off his man, ready to stop a drive
    a = drib(p, 'O1', c + 0.95, c + 2.0, [(3.6, 21.2), (2.6, 20.4)], 'jog', mark='try_mid')
    p.mode('X1', 'onball', a - 0.9, man='O1', front=1.0, shade=-0.85)   # beats him to the middle spot
    p.mark('turn1', a)
    b = drib(p, 'O1', a + 0.02, a + 1.7, [(4.0, 19.9), (5.6, 18.6)], 'jog', mark='to_side')
    p.mode('X1', 'onball', a + 0.6, man='O1', front=1.0, shade=0.55)    # sideline: beat him to the spot
    p.mark('turn2', b)
    d = drib(p, 'O1', b + 0.02, b + 1.4, [(4.7, 18.0), (3.6, 17.2)], 'jog', mark='back_mid')
    p.mode('X1', 'onball', b + 0.4, man='O1', front=1.0, shade=-0.8)
    p.mark('turn3', d)
    e = drib(p, 'O1', d + 0.02, d + 1.6, [(4.6, 15.6), (5.2, 12.8)], 'jog')
    p.mode('X1', 'onball', d + 0.3, man='O1', front=1.05, shade=-0.6)
    p.mark('cross', e)
    p.move('O2', c + 0.5, [(-3.6, 18.6)], 'run')
    p.move('O2', c + 4.0, [(-4.4, 13.0)], 'run')
    p.move('O3', c + 0.6, [(0.4, 18.4)], 'jog')
    p.move('O3', c + 3.6, [(0.2, 14.4)], 'jog')
    p.move('O5', c + 1.6, [(-1.6, 7.6)], 'jog')
    p.move('O4', c + 0.6, [(-0.8, 24.0)], 'jog')
    return reg(p, end=r3(e + 0.6))


# ============================================================================================================ chapter 5
def c5_shift():
    """every pass moves all four: O1 reverses to O4 (pass back conceded), D1 drops to deny, D4 picks up the ball,
    D2 / D3 move from help to deny, D5 stays deepest"""
    p, rel, c = caught('e2al54-c5-shift', 'E2AL-054 off-ball: one pass away deny, two passes away help; every pass moves everyone')
    p.move('O4', rel + 0.35, [(0.6, 25.4)], 'jog', tag='steps in (outlet)')
    p.spot('X4', rel + 0.4, (-0.7, 24.3), vmax=4.0)                      # concedes the pass back (off the lane, middle side)
    p.spot('X4', c + 0.3, (-0.2, 23.9), vmax=2.0)
    p.spot('X4', c + 1.3, (-0.7, 24.4), vmax=2.0)
    a = drib(p, 'O1', c + 0.95, c + 1.9, [(4.6, 21.2)], 'jog')
    c2 = p.pass_('O1', 'O4', a + 0.05, style='chest', mark='reverse')
    p.mode('X4', 'man', c2 - 0.5, man='O4', deny=0.95)
    p.chin('O4', c2 + 0.02, c2 + 0.5)
    face(p, 'O4', 'rim', c2 + 0.2, c2 + 0.8)
    p.move('O2', c + 0.5, [(-4.2, 21.2)], 'jog')
    p.move('O3', c + 0.6, [(1.6, 18.6)], 'jog')
    p.move('O3', c2 + 0.3, [(-0.8, 19.0)], 'jog')
    p.move('O2', c2 + 0.3, [(-4.8, 18.4)], 'jog')
    d = drib(p, 'O4', c2 + 0.9, c2 + 2.4, [(-0.6, 23.4), (-1.2, 21.6)], 'jog', vavg=2.2)
    p.move('O1', c2 + 0.3, [(3.6, 19.2)], 'jog')
    return reg(p, end=r3(d + 0.5))


def c5_backdoor():
    """the backdoor cut is covered: D2 denies O2, O2 cuts behind him; D2 turns his head with him and runs his cut, D5
    stays behind the ball: no pass"""
    p, rel, c = caught('e2al54-c5-backdoor', 'E2AL-054 backdoor covered: turn your head with him and run his cut; D5 deep')
    p.move('O2', c + 0.4, [(-3.6, 21.0)], 'jog')
    a = drib(p, 'O1', c + 0.95, c + 1.8, [(5.25, 21.4), (5.0, 20.2)], 'jog')       # sideline side: away from D1
    t1 = p.move('O2', a - 0.6, [(-2.8, 19.6)], 'jog', tag='sells high')
    p.mark('plant', t1)
    t2 = p.move('O2', t1 + 0.05, [(-3.4, 17.0), (-3.0, 12.0)], 'run', tag='backdoor')
    p.mark('backdoor', t1)
    p.mode('X2', 'man', t1 + 0.1, man='O2', deny=0.95)                  # runs his cut (no lag): stays between man and ball
    b = drib(p, 'O1', a + 0.02, a + 1.6, [(4.6, 18.6), (4.9, 17.0)], 'jog')
    face(p, 'O1', 'O2', t1 + 0.3, t1 + 1.1)                              # he looks: nothing there
    p.move('O3', c + 0.6, [(0.6, 17.8)], 'jog')
    p.move('O5', c + 1.0, [(-0.6, 9.8)], 'jog')
    return reg(p, end=r3(max(b, t2) + 0.6))


# ============================================================================================================ chapter 6
SC_SPOT = (3.4, 19.75)
# V3 (owner 20 Dec): the ball uses the screen to the middle (towards -sx, the left of the picture), so the screener
# opens to the OPPOSITE side (the right, the space the ball has just left), never into the ball's lane
POP = [(4.6, 20.9), (5.6, 21.4)]
POP_OPEN = [(4.8, 21.0), (5.7, 21.2)]


def screen_play(pid, title, kind='over'):
    """backcourt ball screen: O3 sets it on D1 (middle side); O1 waits, then uses it to the middle.
    over   : D3 calls it, D1 goes OVER the top and stays attached, D3 shows in the path, then recovers to O3
    switch : both call it, D3 takes the ball, D1 takes the screener (deny)
    silent : nobody calls it, D1 and D3 both go with the ball, the screener pops open (mistake)"""
    p, rel, c = caught(pid, title)
    a = drib(p, 'O1', c + 0.95, c + 1.8, [(4.9, 21.0), (4.8, 20.4)], 'jog')
    ts = p.move('O3', c + 0.2, [(1.8, 19.6), SC_SPOT], 'run', tag='ball screen')
    p.mark('screen_call', r3(ts - 0.7))
    go = r3(max(a, ts) + 0.4)
    drib(p, 'O1', a + 0.02, go - 0.02, [(4.72, 20.22)], 'walk')          # waits for the screen: dribble alive
    b = drib(p, 'O1', go, go + 1.6, [(3.9, 18.8), (2.6, 17.2)], 'jog', mark='use')
    p.screen('O3', 'X1', ts, go + 0.7, contact=None)
    if kind == 'switch':
        p.ball[-1]['handSet'] = True                                     # one hand through the switch (no flicker crossover)
    if kind == 'over':
        p.spot('X1', go - 0.1, (4.3, 18.95), vmax=5.2)                   # over the top (between the screener and the ball's path)
        p.mode('X1', 'onball', go + 0.55, man='O1', front=1.0)
        p.spot('X3', go - 0.15, (3.1, 18.1), vmax=4.5)                   # show: one step into the path
        p.mode('X3', 'man', go + 0.75, man='O3', deny=0.95)              # recover
        p.mark('show', go)
        p.mark('recover', go + 0.75)
        p.move('O3', go + 0.9, POP, 'jog', tag='pops')
    elif kind == 'switch':
        p.switch('X3', 'O1', go - 0.1, mode='onball', front=1.05)
        p.switch('X1', 'O3', go - 0.1, deny=0.95)
        p.mode('X3', 'man', go + 0.8, man='O1', deny=0.95)
        p.mark('switch', go)
        p.move('O3', go + 0.9, POP, 'jog', tag='pops')
    else:   # silent: both defenders follow the ball, the screener is open
        p.spot('X1', go - 0.1, (4.3, 18.95), vmax=5.2)
        p.mode('X1', 'onball', go + 0.55, man='O1', front=1.0)
        p.mode('X3', 'onball', go + 0.1, man='O1', front=1.5, shade=-1.0)
        p.mark('both', go + 0.4)
        t3 = p.move('O3', go + 0.75, POP_OPEN, 'jog', tag='pops: open')
        c2 = p.pass_('O1', 'O3', r3(b + 0.05), style='chest', mark='open')
        p.chin('O3', c2 + 0.02, c2 + 0.5)
        p.move('O1', c2 + 0.2, [(0.9, 15.8)], 'jog')                       # V3: keeps going middle (spacing with O3's drive)
        p.mode('X1', 'help', c2 + 0.3, man='O1', helpmax=3.0)            # late: sags to the drive (never static)
        d = drib(p, 'O3', c2 + 0.6, c2 + 2.4, [(5.4, 16.6), (4.8, 13.0)], 'run')   # V3: attacks down his own (right) side
        p.mode('X3', 'man', c2 + 0.1, man='O3', deny=0)
        p.lag('X3', c2, c2 + 1.6, 0.6)
        p.move('O2', c + 0.5, [(-3.8, 19.0)], 'jog')
        p.move('O5', c + 1.0, [(-1.2, 9.6)], 'jog')
        p.pb.update({'mistake': 'silent screen'})
        return reg(p, end=r3(d + 0.5))
    e = drib(p, 'O1', b + 0.02, b + 1.5, [(3.0, 15.6), (3.6, 14.0)], 'jog')
    p.move('O2', c + 0.5, [(-3.8, 19.0)], 'jog')
    p.move('O5', c + 1.0, [(-1.2, 9.6)], 'jog')
    return reg(p, end=r3(e + 0.5))


def c6_over():
    return screen_play('e2al54-c6-over', 'E2AL-054 backcourt ball screen: call it, over the top, show and recover')


def c6_switch():
    return screen_play('e2al54-c6-switch', 'E2AL-054 backcourt ball screen: too tight, switch, new matchups at once', 'switch')


# ============================================================================================================ chapter 7
def trap_play(pid, title, out='steal'):
    """SELECTIVE trap: D1 turns him on the sideline, he turns his back (retreat) -> D2 commits from down-court (front
    side), D1 closes the back; rotations: D3 to O2's lane up the line, D5 deepest, D4 the middle; the farthest man (O3,
    weak side) is left open. out='steal': the forced pass up the line is intercepted; 'escape': the ball escapes back to
    O4 and everyone sprints back to a man."""
    p = setup_mp(pid, title, align='deny', off={'O2': (5.4, 15.6), 'O3': (-3.6, 20.0), 'O5': (-1.6, 9.8)})
    rel, c = vcut_catch(p)
    recover_front(p, c)
    p.mode('X2', 'man', 0.0, man='O2', deny=0.95)
    a = drib(p, 'O1', c + 0.95, c + 2.1, [(5.6, 20.6), (6.3, 18.8)], 'jog')
    p.mode('X1', 'onball', c + 1.1, man='O1', front=1.0, shade=-0.9)    # turned to the sideline
    t2 = drib(p, 'O1', a + 0.02, a + 0.9, [(6.1, 19.5)], 'adjust', mark='back')   # turns his back (retreat)
    face(p, 'O1', 'O4', a, t2 + 0.3)
    p.chin('O1', t2 + 0.05, t2 + 2.2)
    tc = r3(a - 0.35)                                                    # D2 commits: he arrives before any pass
    p.trap2('X2', 'O1', tc, front=True)
    p.trap2('X1', 'O1', t2 - 0.1)
    p.trap(r3(t2 + 0.35), 'O1', 'X1', 'X2', until=t2 + 2.3)
    p.mark('commit', tc)
    p.spot('X3', tc + 0.15, (5.0, 16.4), vmax=6.0)                       # rotates to O2's lane (most dangerous receiver)
    p.spot('X4', tc + 0.2, (2.0, 20.4), vmax=5.0)                        # the middle
    p.mode('X4', 'man', tc + 1.0, man='O4', deny=0, helpmax=4.6)        # then stays in the middle, between O4 and the ball
    p.mode('X5', 'man', tc, man='O5', deny=0)                            # the deepest
    p.mark('rotate', tc + 0.2)
    p.move('O2', tc + 0.3, [(5.0, 14.6)], 'jog')
    p.move('O4', rel + 0.4, [(2.6, 25.6)], 'jog')
    if out == 'steal':
        st = r3(t2 + 1.7)
        p.steal('O1', 'X3', st, style='overhead', fl=0.45, arc=3.0, over_trap=['X1', 'X2'])
        p.pb.update({'endsInBackcourt': True})
        return reg(p, end=r3(st + 1.6))
    # escape: pivot, pass back over the trap to O4, everyone sprints back to a man
    p.move('O4', t2 + 0.6, [(3.4, 24.8)], 'jog', tag='outlet')
    rel2 = r3(t2 + 1.5)
    c2 = p.pass_('O1', 'O4', rel2, style='overhead', arc=3.3, fl=0.6, mark='escape')
    p.ball[-1]['overTrap'] = ['X1', 'X2']
    p.mode('X1', 'man', rel2 + 0.15, man='O1', deny=0.95)
    p.mode('X2', 'man', rel2 + 0.15, man='O2', deny=0.95)
    p.mode('X3', 'man', rel2 + 0.2, man='O3', deny=0.95)
    p.mode('X4', 'man', rel2 + 0.1, man='O4', deny=0.95)
    p.mark('sprint', rel2 + 0.15)
    p.chin('O4', c2 + 0.02, c2 + 0.5)
    face(p, 'O4', 'rim', c2 + 0.3, c2 + 0.9)
    p.move('O1', rel2 + 0.4, [(4.6, 17.6)], 'jog')
    return reg(p, end=r3(c2 + 1.3))


def c7_trap():
    return trap_play('e2al54-c7-trap', 'E2AL-054 selective trap: he turns his back on the sideline, the second defender commits')


def c7_escape():
    return trap_play('e2al54-c7-escape', 'E2AL-054 the ball escapes the trap: everyone sprints back and finds a man', 'escape')


# ============================================================================================================ chapter 8
def c8_half():
    """transition into the half court: an earlier switch is KEPT (D3 on O1, D1 on O3); the ball crosses, pressure
    becomes the half-court man-to-man: ball pressure, deny one pass away, help in the paint"""
    p = setup_mp('e2al54-c8-half', 'E2AL-054 into the half court: same matchups, the switch is called and kept',
                 off={'O1': (3.8, 18.4), 'O2': (-4.4, 17.6), 'O3': (1.4, 20.6), 'O4': (-0.6, 22.6), 'O5': (-1.6, 9.2)},
                 deff={'X1': (2.4, 19.6), 'X3': (3.4, 17.4), 'X2': (-3.6, 16.8), 'X4': (-0.4, 21.4), 'X5': (-1.2, 8.0)}, ball='O1')
    p.pb.update({'inbound': False})
    p.switch('X3', 'O1', 0.0, mode='man', deny=0.95)                     # switched on the screen: KEEP it
    p.switch('X1', 'O3', 0.0, deny=0.95)
    p.mark('call', 0.4)
    a = drib(p, 'O1', 0.4, 2.4, [(3.6, 15.6), (3.0, 12.4)], 'jog', mark='cross')
    b = drib(p, 'O1', a + 0.02, a + 1.4, [(2.4, 9.6)], 'jog')
    p.move('O2', 0.3, [(-4.8, 13.0), (-5.4, 7.2)], 'run')
    p.move('O3', 0.4, [(0.8, 15.0), (1.6, 10.0), (5.2, 6.6)], 'run')
    p.move('O4', 0.5, [(-0.8, 16.2), (-2.2, 9.8)], 'run')
    p.move('O5', 0.8, [(-2.8, 3.6)], 'jog')                              # V2 SYS-1: post outside the lane (V1 x 2.4: 4.6 s in it)
    c2 = p.pass_('O1', 'O3', b + 0.05, style='chest', mark='wing')
    p.chin('O3', c2 + 0.02, c2 + 0.6)
    face(p, 'O3', 'rim', c2 + 0.3, c2 + 0.9)
    p.move('O1', c2 + 0.3, [(1.0, 9.0)], 'jog')
    p.mark('settle', c2 + 0.4)
    p.pb.update({'halfcourt': True})
    return reg(p, end=r3(c2 + 2.2))


# ============================================================================================================ chapter 9 (common mistakes)
def m1_close():
    """too close (no cushion): the crossover blows by, D1 trails"""
    p, rel, c = caught('e2al54-m1-close', 'E2AL-054 mistake: pressure without containment (too close)')
    p.mode('X1', 'onball', c + 0.6, man='O1', front=0.62)
    a = drib(p, 'O1', c + 0.95, c + 1.7, [(4.7, 21.6)], 'walk')
    b = drib(p, 'O1', a + 0.02, a + 1.6, [(3.4, 19.4), (2.8, 16.4)], 'run', mark='blowby')
    p.lag('X1', a - 0.05, b + 1.0, 0.9)
    p.mode('X1', 'man', a, man='O1', deny=0, hip=(0.9, -1.2))
    d = drib(p, 'O1', b + 0.02, b + 1.2, [(2.4, 12.6)], 'run')
    p.move('O2', c + 0.5, [(-3.6, 18.0)], 'run')
    p.move('O3', c + 0.6, [(-0.6, 16.2)], 'jog')
    return reg(p, end=r3(d + 0.5))


def m2_lane():
    """square stance, no influence: he goes straight down the middle"""
    p, rel, c = caught('e2al54-m2-lane', 'E2AL-054 mistake: opening the driving lane (no influence)')
    p.mode('X1', 'onball', c, man='O1', front=1.0, shade=0.55)           # shaded to the SIDELINE: the middle is open
    p.mode('X3', 'man', 0.0, man='O3', deny=0.95)
    a = drib(p, 'O1', c + 0.95, c + 2.2, [(3.6, 20.4), (1.4, 18.0)], 'run', mark='middle')
    p.lag('X1', c + 1.0, a + 0.8, 0.7)
    b = drib(p, 'O1', a + 0.02, a + 1.4, [(0.6, 13.4)], 'run')
    p.move('O3', c + 0.6, [(-2.4, 16.6)], 'jog')
    p.move('O2', c + 0.5, [(-4.4, 17.0)], 'run')
    return reg(p, end=r3(b + 0.5))


def m3_reach():
    """D1 reaches from behind instead of moving his feet: foul"""
    p, rel, c = caught('e2al54-m3-reach', 'E2AL-054 mistake: reach-in foul from behind')
    a = drib(p, 'O1', c + 0.95, c + 2.2, [(4.0, 20.4), (3.0, 18.2)], 'run')
    p.lag('X1', c + 0.9, a, 0.55)
    p.mode('X1', 'man', c + 0.9, man='O1', deny=0, hip=(0.8, -0.35))
    tf = r3(a - 0.45)
    p.act('X1', {'type': 'contest', 'face': 'O1', 'from': r3(tf - 0.35), 'to': r3(tf + 0.5)})
    p.event('foul', tf, by='X1', on='O1')
    p.mark('foul', tf)
    p.chin('O1', a + 0.05, a + 1.3)
    p.move('O2', c + 0.5, [(-3.6, 18.6)], 'jog')
    p.pb.update({'mistake': 'reach-in foul', 'endsInBackcourt': True})
    return reg(p, end=r3(a + 1.3))


def m4_lost():
    """D2 watches only the ball: O2 cuts behind him, long pass, layup; D5 too far to help"""
    p, rel, c = caught('e2al54-m4-lost', 'E2AL-054 mistake: losing your man (ball watching), backdoor behind him')
    p.move('O2', c + 0.4, [(-3.6, 21.0)], 'jog')
    a = drib(p, 'O1', c + 0.95, c + 1.8, [(5.25, 21.4), (5.0, 20.2)], 'jog')       # sideline side: away from D1
    p.mode('X2', 'help', a - 1.2, man='O2', helpmax=5.0)                # turns his head to the ball, sags off
    t1 = p.move('O2', a - 0.6, [(-3.2, 19.8)], 'jog')
    t2 = p.move('O2', t1 + 0.05, [(-3.6, 15.0), (-2.6, 8.2), (-1.4, 4.4)], 'run', tag='backdoor')
    p.mark('backdoor', t1)
    rel2 = r3(t1 + 1.75)
    c2 = p.lob('O1', 'O2', rel2, arc=3.6, speed=11.5, lead=True, mark='long')   # V2 C-054-1: arc 4.2 -> 3.6
    p.mode('X2', 'man', rel2, man='O2', deny=0, vmax=4.4)                # reacts late: never catches up
    p.lag('X2', t1 - 0.1, rel2 + 3.0, 1.5)                              # never sees the cut
    p.layup('O2', c2)
    p.move('O3', c + 0.6, [(0.6, 17.8)], 'jog')
    p.move('O5', c + 1.0, [(1.4, 6.0)], 'jog')                           # pulls D5 away from the cut
    return reg(p)


def m5_gamble():
    """D2 jumps the passing lane blind: misses, O2 catches behind him, 4 on 3"""
    p, rel, c = caught('e2al54-m5-gamble', 'E2AL-054 mistake: gambling for the interception, four on three')
    p.move('O2', c + 0.3, [(-4.0, 20.8)], 'jog')
    a = drib(p, 'O1', c + 0.95, c + 1.6, [(4.4, 21.0)], 'jog')
    t1 = p.move('O2', a - 0.3, [(-4.6, 17.6)], 'cut', tag='breaks down the floor')
    rel2 = r3(a + 0.05)
    p.spot('X2', rel2 - 0.15, (0.2, 19.6), vmax=6.0)                     # jumps the lane, too late
    p.mark('gamble', rel2 - 0.15)
    c2 = p.lob('O1', 'O2', rel2, arc=3.6, speed=10.5, lead=True, mark='miss')
    p.mode('X2', 'man', c2 + 0.1, man='O2', deny=0)
    p.lag('X2', c2, c2 + 3.0, 0.9)
    d = drib(p, 'O2', c2 + 0.6, c2 + 2.2, [(-3.8, 12.4), (-2.6, 8.6)], 'run')
    p.move('O3', c + 0.6, [(-0.4, 16.4), (1.4, 9.4)], 'run')
    p.move('O1', rel2 + 0.4, [(3.6, 16.0), (3.4, 10.0)], 'run')
    p.claim(type='advantage', t=r3(c2 + 0.6), off=4, **{'def': 3})
    p.mark('4v3', c2 + 0.6)
    return reg(p, end=r3(d + 0.5))


def m6_nodeep():
    """no deep protection: D5 joins the denial, O5 goes long behind him, long throw-in, layup"""
    p = setup_mp('e2al54-m6-nodeep', 'E2AL-054 mistake: no deep protection, one long pass beats the press', off={'O5': (-1.8, 17.2), 'O3': (1.0, 19.0)})
    p.mode('X5', 'deny', 0.0, deny=0.95)
    p.move('O5', 0.3, [(-2.2, 18.0)], 'jog')
    p.move('O5', 1.05, [(-2.0, 11.0), (-1.5, 4.4)], 'run', tag='goes long')
    p.lag('X5', 1.0, 6.4, 1.35)
    c = ib(p, 'O5', 1.8, lob=dict(arc=4.0, speed=11.5, lead=True, mark='long'), step=(1.6, 25.8))   # V2 C-054-1: arc 4.6 -> 4.0 (SYS-2 full-court cap; rendered apex 3.41 m), release 2.15 -> 1.8 (shorter throw: arc 3.8 at 2.15 flew 17.6 m/s)
    p.ball[-1]['overTrap'] = ['X4']
    p.layup('O5', c)
    p.spot('X5', c + 0.9, (-0.2, 3.9), vmax=5.5)
    for k, spot in (('O1', (4.6, 17.0)), ('O2', (-4.6, 17.0)), ('O3', (0.6, 14.5))):
        p.move(k, 0.4, [spot], 'run')
    p.pb.update({'nobodyDeep': True})
    return reg(p)


def m7_silent():
    return screen_play('e2al54-m7-silent', 'E2AL-054 mistake: silence on the screen, two on the ball, the screener is open', 'silent')


# ============================================================================================================ chapter 10 (game situations)
def g1_control():
    """possession 1: denial, V-cut catch, two turns, the pass ahead is denied, he crosses late (~7 s after the catch)"""
    p, rel, c = caught('e2al54-g1-control', 'E2AL-054 possession 1: controlled pressure, two turns, crosses late')
    p.mode('X3', 'man', c, deny=0, helpmax=3.0)
    a = drib(p, 'O1', c + 0.95, c + 2.0, [(3.6, 21.0), (2.7, 20.2)], 'jog')
    p.mode('X1', 'onball', a - 0.9, man='O1', front=1.0, shade=-0.85)
    p.mark('turn1', a)
    b = drib(p, 'O1', a + 0.02, a + 1.8, [(4.1, 19.6), (5.6, 18.2)], 'jog')
    p.mode('X1', 'onball', a + 0.6, man='O1', front=1.0, shade=0.55)
    p.mark('turn2', b)
    face(p, 'O1', 'O2', b - 0.4, b + 0.4)                                 # looks ahead: O2 denied
    p.move('O2', c + 0.4, [(-3.6, 19.6)], 'jog')
    p.move('O2', b - 1.6, [(-1.8, 17.6), (0.6, 16.6)], 'cut', tag='asks for it')
    p.mark('denied', b - 0.4)
    d = drib(p, 'O1', b + 0.02, b + 1.8, [(5.0, 16.8), (4.4, 15.4)], 'jog')
    p.mode('X1', 'onball', b + 0.4, man='O1', front=1.0, shade=-0.8)
    e = drib(p, 'O1', d + 0.02, d + 1.6, [(4.6, 13.0), (4.2, 11.0)], 'jog')
    p.mark('cross', r3(d + 0.5))
    p.move('O3', c + 0.6, [(0.4, 18.6)], 'jog')
    p.move('O3', b - 2.2, [(-1.2, 15.0), (-3.8, 8.8)], 'run')
    p.move('O5', c + 1.6, [(-1.6, 6.8)], 'jog')
    p.move('O4', c + 0.6, [(-0.8, 23.6)], 'jog')
    p.move('O4', b + 0.4, [(-1.6, 16.6)], 'run')
    return reg(p, end=r3(e + 0.6))


def g2_screen():
    """possession 2: a backcourt ball screen, called early, over the top, show and recover; then D1 turns him to the
    sideline and the ball never gets downhill"""
    p, rel, c = caught('e2al54-g2-screen', 'E2AL-054 possession 2: backcourt screen, called, over the top, show and recover')
    a = drib(p, 'O1', c + 0.95, c + 1.8, [(4.9, 21.0), (4.8, 20.4)], 'jog')
    ts = p.move('O3', c + 0.2, [(1.8, 19.6), SC_SPOT], 'run', tag='ball screen')
    p.mark('screen_call', r3(ts - 0.7))
    go = r3(max(a, ts) + 0.4)
    drib(p, 'O1', a + 0.02, go - 0.02, [(4.72, 20.22)], 'walk')          # waits for the screen: dribble alive
    b = drib(p, 'O1', go, go + 1.6, [(3.9, 18.8), (2.8, 17.4)], 'jog', mark='use')
    p.screen('O3', 'X1', ts, go + 0.9, contact=None)
    p.spot('X1', go - 0.1, (4.3, 18.7), vmax=5.2)
    p.mode('X1', 'onball', go + 0.5, man='O1', front=1.0)
    p.mode('X1', 'onball', go + 1.7, man='O1', front=1.0, shade=-0.85)  # middle shoulder once D3 is back home
    p.spot('X3', go - 0.15, (2.9, 17.85), vmax=4.5)                 # V3: show a touch lower (D3 starts goal-side now)
    p.mode('X3', 'man', go + 0.75, man='O3', deny=0.95)
    p.mark('show', go)
    p.mark('recover', go + 0.75)
    p.move('O3', go + 0.9, POP, 'jog', tag='pops')
    e = drib(p, 'O1', b + 0.02, b + 1.6, [(4.2, 16.0), (5.2, 14.6)], 'jog', mark='side')
    f = drib(p, 'O1', e + 0.02, e + 1.4, [(5.0, 12.2)], 'jog')
    p.mark('cross', r3(e + 0.5))
    p.move('O2', c + 0.5, [(-3.8, 19.0)], 'jog')
    p.move('O2', b, [(-4.6, 12.0)], 'run')
    p.move('O5', c + 1.0, [(-1.2, 8.6)], 'jog')
    p.move('O4', c + 0.6, [(-0.8, 23.6)], 'jog')
    return reg(p, end=r3(f + 0.6), smooth=6)


def g3(pid, title, help_=True):
    """possession 3: D1 is beaten by a crossover. help_=True: D3 stops the ball, D2 rotates to O3, D1 sprints back to
    O2 (the open man); the ball is stopped. help_=False: nobody helps, nobody talks: straight drive, layup."""
    p, rel, c = caught(pid, title, off={'O2': (-1.6, 19.4), 'O3': (4.8, 16.6)})
    p.mode('X3', 'man', c, deny=0, helpmax=2.6)
    p.mode('X2', 'man', c, deny=0, helpmax=2.6)
    a = drib(p, 'O1', c + 0.95, c + 1.9, [(4.6, 21.2)], 'walk')
    b = drib(p, 'O1', a + 0.02, a + 1.5, [(3.0, 19.0), (2.0, 16.4)], 'run', mark='cross')
    p.lag('X1', a - 0.05, b + 1.6, 0.9)
    p.mode('X1', 'man', a + 0.1, man='O1', deny=0, hip=(0.9, -1.3))
    p.move('O3', a + 0.2, [(5.2, 14.2)], 'jog')
    p.move('O2', a + 0.3, [(-2.4, 16.2)], 'jog')
    p.move('O5', c + 1.0, [(-1.4, 8.6)], 'jog')                          # V4 (gev2): 8.2 stood ON the 3-pt line (6.77 m), now 7.16 m
    if help_:
        p.spot('X3', a + 0.35, (1.75, 14.9), vmax=6.0)                   # stops the ball (in his path, square)
        p.mode('X3', 'onball', b + 0.1, man='O1', front=1.0)
        p.switch('X2', 'O3', b - 0.1, deny=0.95)                         # rotates to the open man (O3)
        p.switch('X1', 'O2', b + 0.1, deny=0.95)                         # sprints back to O2
        p.mark('stop', b - 0.2)
        p.mark('rotate', b)
        d = drib(p, 'O1', b + 0.3, b + 1.7, [(2.8, 16.9)], 'jog')    # stopped: backs off, dribble alive
        p.mark('stopped', d)
        p.move('O4', c + 0.6, [(0.8, 21.4)], 'jog')
        p.move('O5', b, [(-0.6, 9.2)], 'jog')
        p.pb.update({'endsInBackcourt': True})
        return reg(p, end=r3(min(d + 0.6, c + 7.7)))
    d = drib(p, 'O1', b + 0.02, b + 1.6, [(1.5, 10.6), (1.1, 6.3)], 'run', vavg=2.7)   # V2 SYS-1: drive ends above the lane, layup approach from there (V1 3.31 s in the lane)
    p.move('O4', c + 0.6, [(0.8, 21.4)], 'jog')
    p.layup('O1', d)
    p.pb.update({'mistake': 'no help, no talk'})
    return reg(p, smooth=6)


def g3_help():
    return g3('e2al54-g3-help', 'E2AL-054 possession 3: beaten, D3 stops the ball, D2 rotates, D1 sprints back')


def g3_wrong():
    return g3('e2al54-g3-wrong', 'E2AL-054 possession 3 done wrong: nobody helps, nobody talks, layup', help_=False)


PLAYS = [c2_align, c3_contain, c4_turn, c5_shift, c5_backdoor, c6_over, c6_switch, c7_trap, c7_escape, c8_half,
         m1_close, m2_lane, m3_reach, m4_lost, m5_gamble, m6_nodeep, m7_silent, g1_control, g2_screen, g3_help, g3_wrong]

if __name__ == '__main__':
    for f in PLAYS:
        if ONLY and not any(o in f.__name__ for o in ONLY):
            continue
        f()
    idx = os.path.join(HERE, 'plays-index.json')
    old = json.load(open(idx)) if (ONLY and os.path.exists(idx)) else {}
    old.update(ALL)
    json.dump(old, open(idx, 'w'), indent=1)
    print(len(ALL), 'plays')
