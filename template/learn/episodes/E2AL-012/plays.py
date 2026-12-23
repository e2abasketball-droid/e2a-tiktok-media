#!/usr/bin/env python3
"""E2A LEARN 012 - THE 3-2 ZONE DEFENSE: every play of the lesson (game speed; the edit remaps time to the voice).

Coach frame (learn/lib/playkit.py): sx = metres right of the basket line as seen from half court, y = metres from the
baseline. 3-2 numbering (repo convention, shared with E2AL-008, learn/lib/zone32.py): X1 top middle, X2 LEFT wing,
X3 RIGHT wing, X4 LEFT low, X5 RIGHT low.

THE E2A LEARN 3-2 ROTATION RULES (one system, identical in E2AL-008 and E2AL-012; table = zone32.ZONE32_R; rules.py):
  ball top      X1 pressures; the wings sit wide of the elbows; the lows guard the blocks.
  ball wing     ball-side wing closes out; X1 drops to the ball-side elbow (high post); weak wing sinks to the
                free-throw line; ball-side low takes the block / post; weak-side low = rim.
  ball corner   ball-side LOW closes out (the low defender takes the corner); the other low crosses to the ball-side
                post; ball-side wing sinks into the wing / short-corner gap and cuts off the pass back; X1 high post;
                weak wing drops to the rim.
  short corner  ball-side low plays the ball; the other low fronts the post; weak wing = rim; X1 elbow.
  reversal/skip everybody moves while the ball is in the air; on a skip the weak-side wing closes out short.
  high post     X1 drops onto it (digs from behind), the wings pinch, the lows stay home. Variation (shown, named):
                a low defender steps up and the weak wing drops to the rim.
  shot          everybody finds a body and boxes out; the top three take the long rebounds; with a low in the corner
                the weak-side wing crashes the glass.

  python3 learn/episodes/E2AL-012/plays.py        -> template/tactical/plays/e2al12-*.json  (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import Play, SPOTS, zone_spots, r3  # noqa: E402
from zone32 import Play32, zone32_spots as Z  # noqa: E402

ALL = {}
C = 'e2a-learn-defense'


class Play32(Play32):
    """episode-local: a move asked to start before the player's previous move ended starts right after it"""
    def move(self, pid, t0, pts, kind='run', dur=None, vmax=None, tag=None):
        return Play32.__base__.move(self, pid, max(t0, self.m[pid].t + 0.01), pts, kind, dur, vmax, tag)


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    return p


def catch_x(p, x, frm, t0, t1):
    p.act(x, {'type': 'catchReady', 'face': frm, 'from': r3(t0 - 0.3), 'to': r3(t1 + 0.04)})


def outlet(p, reb, to, catch, lane=-1):
    """secure -> outlet -> run (the defensive possession ends with the ball)"""
    side = lane
    p.move(to, r3(catch + 0.1), [(4.4 * side, 7.7)], 'run', tag='outlet')
    t_out = r3(max(catch + 1.0, p.m[to].t - 0.2))
    c = p.pass_(reb, to, t_out, mark='p_outlet')
    catch_x(p, to, reb, t_out, c)
    p.dribble(to, r3(c + 0.15), r3(c + 2.0), [(3.6 * side, 10.2), (2.6 * side, 12.9)], kind='jog', mark='run')
    return c


# (13 Dec 2026, audit E2AL-012-S-HIGHPASS / SYS-2) half-court skip / kick-out passes: flight capped at 0.95 s (V3.3 apex = chord 2.25 + g*T^2/8 = 3.36 m <= 3.4, SYS-2) and drawn as
# a real gravity parabola (ballistic): apex = chord + g*T^2/8 ~ 2.9 m, not the 3.4-4.2 m 'moon ball' of a 1.2-1.5 s flight.
SKIP_FL = 0.95
# with the faster pass the zone still arrives as narrated: the defenders read the passer's overhead load (0.35 s before
# the release, visible on screen) instead of waiting for the release -> negative reaction = they leave on the load
SKIP_REACT = {'X3': -0.20, 'X1': -0.15, 'X2': -0.15, 'X4': -0.10, 'X5': -0.10}


def skip_pass(p, a, b, t, mark, fl=SKIP_FL):
    c = p.pass_(a, b, t, style='overhead', fl=fl, mark=mark)
    p.ball[-1]['ballistic'] = True
    p.ball[-1].pop('arc', None)        # ignored by the engine for a ballistic pass: do not leave a misleading number
    return c


LINE5 = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': 'L_CORNER'}
WING = Z('R_WING')
CORNER = Z('R_CORNER')


# ------------------------------------------------------------------------------------- CH3: one system, ball movement
def rot():
    """top -> right wing -> corner -> right wing -> top -> left wing -> skip to the right wing (weak-side wing closes
    out short). All five move on every pass."""
    p = Play32('e2al12-rot', 'E2AL-012 ch3: 3-2 rotations (top, wing, corner, reversal, left wing, skip)', concept=C)
    p.start(LINE5, Z('TOP'))
    p.mark('top', 0.0)
    c = p.pass_('O1', 'O2', 2.0, mark='p_wing'); p.zone(2.0, 'R_WING', catch=c, onball='X3')
    c = p.pass_('O2', 'O4', r3(c + 2.4), mark='p_corner')
    p.zone(p.marks['p_corner'], {**CORNER, 'X5': (6.0, 1.55)}, catch=c, onball='X5')
    c = p.pass_('O4', 'O2', r3(c + 2.2), mark='p_back'); p.zone(p.marks['p_back'], 'R_WING', catch=c, onball='X3')
    c = p.pass_('O2', 'O1', r3(c + 1.4), mark='p_rev1'); p.zone(p.marks['p_rev1'], 'TOP', catch=c, onball='X1')
    c = p.pass_('O1', 'O3', r3(c + 1.2), mark='p_rev2'); p.zone(p.marks['p_rev2'], 'L_WING', catch=c, onball='X2')
    t = r3(c + 2.2)
    c2 = skip_pass(p, 'O3', 'O2', t, mark='p_skip')
    p.zone(t, {**WING, 'X3': (4.25, 6.3)}, catch=c2, onball='X3', react=SKIP_REACT)
    return reg(p, end=c2 + 2.2)


# ------------------------------------------------------------------------------------- CH4: the corners
CSET = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (1.0, 4.4)}


def corner(mode):
    """wing -> corner. good: X5 closes out under control (baseline side), X4 takes the post, X3 sinks into the gap,
    X2 to the rim; the corner has nothing and swings it back. wild: X5 flies by high, the corner drives baseline, X4
    has to leave the post, dump-off layup. late: X5 waits, the corner shoots an open three."""
    p = Play32(f'e2al12-c4-{mode}', f'E2AL-012 ch4: corner closeout ({mode})', concept=C)
    p.start(CSET, WING, ball='O2')
    t = 0.8
    c = p.pass_('O2', 'O4', t, mark='p_corner')
    # the weak-side big ducks in to the ball-side post on the pass
    p.move('O5', r3(t + 0.1), [(2.95, 3.05)], 'jog', tag='duck in')
    if mode == 'good':
        p.zone(t, {**CORNER, 'X5': (6.05, 1.5), 'X4': (2.4, 2.0)}, catch=c, onball='X5')
        p.mark('closeout', c)
        p.act('X5', {'type': 'closeout', 'face': 'O4', 'from': r3(c - 0.1), 'to': r3(c + 1.6)})
        tb = r3(c + 1.9)
        c2 = p.pass_('O4', 'O2', tb, mark='p_back')
        p.zone(tb, 'R_WING', catch=c2, onball='X3')
        p.move('O5', r3(tb + 0.2), [(1.4, 4.2)], 'adjust')
        return reg(p, end=c2 + 1.8)
    if mode == 'late':
        # X5 waits for the catch (ball-watching), then runs: the shooter rises before the closeout arrives
        p.zone(t, {**CORNER, 'X4': (2.4, 2.0)}, catch=c, only={'X1', 'X2', 'X3', 'X4'})
        p.zone(t, {'X5': (5.6, 1.75)}, only={'X5'}, react={'X5': 1.0}, kinds={'X5': 'run'})
        p.mark('late', c)
        p.claim(type='open', player='O4', at='p_corner_c', min=2.4, says='the late rotation: open corner three')
        rel = r3(c + 0.6)
        p.shot('O4', rel, three=True)
        return reg(p)
    # wild: X5 sprints at the shooter's top shoulder and flies past toward the wing; baseline drive
    p.zone(t, {**CORNER, 'X4': (2.4, 2.0)}, catch=c, only={'X1', 'X2', 'X3', 'X4'})
    p.move('X5', r3(t + 0.1), [(5.4, 1.95), (6.45, 2.35), (6.95, 3.0)], 'run', tag='flyby')
    p.mark('flyby', r3(c + 0.2))
    d0 = r3(c + 0.35)
    d1 = p.dribble('O4', d0, r3(d0 + 1.05), [(6.2, 0.8), (4.4, 0.75)], kind='jog', mark='drive')
    # X4 has to leave the post to stop the drive; the post is open
    p.move('X4', r3(d0 + 0.35), [(3.3, 0.55)], 'run', tag='help')
    p.move('O5', r3(max(d0 + 0.5, p.m['O5'].t + 0.01)), [(1.75, 2.35)], 'cut', tag='dive')
    tp = r3(d1 + 0.05)
    c2 = p.pass_('O4', 'O5', tp, style='bounce', fl=0.45, mark='p_dump')
    p.claim(type='open', player='O5', at='p_dump_c', min=1.2, says='X4 left the post: dump-off layup')
    p.layup('O5', c2, finish=(0.6, 1.4), v_gather=1.6)
    return reg(p)


# ------------------------------------------------------------------------------------- CH5: baseline + short corner
def base_sc():
    """the weak-side big cuts along the baseline to the ball-side short corner: X4 (near low) takes it first, calls it
    and hands it to X5, who meets the short-corner catch; X4 back inside (fronts the post side), X2 to the rim."""
    p = Play32('e2al12-c5-base', 'E2AL-012 ch5: baseline cut, then the short-corner catch', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'L_CORNER', 'O5': 'L_SHORT'}, {**WING, 'X3': (4.15, 6.4)}, ball='O2')
    p.move('O5', 0.4, [(-2.4, 0.75), (0.0, 0.62), (2.4, 0.7), (4.25, 0.95)], 'run', tag='baseline')
    p.mark('cut', 0.4)
    p.move('X4', 0.55, [(-1.25, 1.45)], 'shuffle', tag='takes the cutter')
    p.mark('take', min((i * 0.02 for i in range(20, 150)), key=lambda t: (lambda a, b: (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2)(p.m['X4'].at(t), p.m['O5'].at(t))))
    p.move('X5', 1.35, [(3.4, 1.75)], 'shuffle', tag='picks up')
    p.mark('handoff', 1.6)
    p.move('X4', r3(max(p.m['X4'].t + 0.05, 1.9)), [(0.6, 2.0)], 'shuffle', tag='back inside')
    t = r3(p.m['O5'].t + 0.15)
    c = p.pass_('O2', 'O5', t, style='bounce', mark='p_sc')
    p.zone(t, 'R_SHORT', catch=c, onball='X5', over={'X3': (3.8, 4.7)})
    p.act('X5', {'type': 'closeout', 'face': 'O5', 'from': r3(c - 0.1), 'to': r3(c + 1.4)})
    tb = r3(c + 1.6)
    c2 = p.pass_('O5', 'O2', tb, mark='p_out')
    p.zone(tb, 'R_WING', catch=c2, onball='X3')
    return reg(p, end=c2 + 1.6)


def collapse():
    """mistake: on a drive from the wing all five sink into the paint; the kick-out finds an open shooter"""
    p = Play32('e2al12-c5-collapse', 'E2AL-012 ch5 mistake: everybody collapses, the shooter is open', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': 'L_CORNER'}, WING, ball='O2')
    d0 = 0.6
    d1 = p.dribble('O2', d0, r3(d0 + 1.0), [(3.5, 6.7), (2.4, 5.6)], kind='jog', mark='drive')
    p.zone(d0, {'X3': (3.3, 5.1), 'X1': (1.4, 4.7), 'X5': (2.2, 3.1), 'X4': (0.4, 2.4), 'X2': (-1.0, 3.9)},
           react={'X3': 0.05, 'X1': 0.1, 'X5': 0.1, 'X4': 0.15, 'X2': 0.15}, kinds={'X2': 'run'})
    p.mark('sink', d0 + 0.6)
    t = r3(d1 + 0.05)
    c = skip_pass(p, 'O2', 'O3', t, mark='p_kick', fl=0.95)
    # (mistake clip) X2 still arrives ~0.5 s after the catch, as in V2: the shooter is open because all five sank
    p.zone(t, {'X2': (-3.7, 5.6)}, catch=c, only={'X2'}, react={'X2': 0.05}, kinds={'X2': 'run'})
    p.claim(type='open', player='O3', at='p_kick_c', min=2.4, says='all five sank: open shooter')
    p.shot('O3', r3(c + 0.6), three=True)
    return reg(p)


# ------------------------------------------------------------------------------------- CH6: high post
HPSET = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (-2.75, 3.9)}   # SYS-1: outside the lane
HPZ = {'X1': (0.75, 5.95), 'X3': (3.9, 6.05), 'X2': (-1.6, 5.7), 'X5': (2.05, 2.5), 'X4': (-0.55, 2.2)}   # pinched


def hp_deny():
    """ball on the wing, the big flashes to the high post: X1 drops into the lane, the weak wing pinches, the lows stay
    home -> no entry, the ball goes back to the top"""
    p = Play32('e2al12-c6-deny', 'E2AL-012 ch6: discourage the high-post entry', concept=C)
    # (13 Dec 2026, audit E2AL-012-S-3SEC / SYS-1) O5 waits outside the lane line (|x| >= 2.6) and leaves the high post
    # 0.5 s earlier, back out of the lane: no 3-second violation (was 3.2 s in the paint)
    p.start({**HPSET, 'O5': (-2.75, 3.9)}, WING, ball='O2')
    p.move('O5', 0.5, [(-0.9, 5.0), (0.3, 5.15)], 'cut', tag='flash')
    p.mark('flash', 0.5)
    p.zone(0.55, {'X1': (0.95, 5.55), 'X2': (-1.35, 5.55)}, only={'X1', 'X2'}, react={'X1': 0.05, 'X2': 0.1})
    p.mark('drop', 1.2)
    t = 2.3
    c = p.pass_('O2', 'O1', t, mark='p_back')
    p.zone(t, 'TOP', catch=c, onball='X1')
    p.move('O5', r3(t - 0.2), [(-1.6, 4.75), (-2.75, 4.5)], 'jog', tag='out of the lane')
    return reg(p, end=c + 1.6)


def hp_entry(p):
    """common start: top -> wing, X1's drop to the elbow is a beat late, the big flashes to the middle of the high post"""
    # (13 Dec 2026, SYS-1) the big waits OUTSIDE the lane line and flashes to the free-throw line (catch at y 6.1, just
    # above the lane): no 3-second count while he reads (was 5-7.6 s in the paint in V2)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (-2.8, 4.6)}, Z('TOP'), ball='O1')
    c0 = p.pass_('O1', 'O2', 0.4, mark='p_wing')
    p.zone(0.4, 'R_WING', catch=c0, onball='X3', over={'X3': (4.75, 6.1), 'X1': (1.6, 6.8)})
    p.move('O5', 0.6, [(-1.0, 5.1), (-0.3, 5.7), (-0.15, 6.1)], 'cut', tag='flash')
    p.move('O3', 0.9, [(-6.2, 4.2)], 'jog', tag='drift')
    return c0


# (20 Dec 2026, owner review V4, "minuto 3:10") the high-post catch, the three top defenders:
#   - while the pass is in the air X1 closes the line between the ball and the receiver (arrives on the rim side of the
#     passing lane, hand in the lane), it does NOT wait on the top side of the high post;
#   - on the catch X1 pressures from a coherent defensive position: between the receiver and the rim, ~0.9 m, facing him
#     (protects the way to the basket);
#   - the two wings pinch to the elbows in a ready stance, facing the ball: ready to jump to help (X-out if needed);
#   - the lows stay home.
HP_X1_LANE = (0.65, 5.8)      # on the rim side of the O2 -> O5 passing lane, next to the receiver
HP_X1_PRESS = (-0.05, 5.2)    # between O5 (-0.15, 6.1) and the rim, 0.9 m
HP_READY = {'X1': HP_X1_PRESS, 'X3': (2.45, 5.65), 'X2': (-2.45, 5.65), 'X5': (1.45, 2.6), 'X4': (-1.45, 2.6)}


def hp_catch(p, t, c):
    p.move('X1', r3(t + 0.04), [HP_X1_LANE], 'run', tag='closes the passing line')
    p.zone(t, {k: v for k, v in HP_READY.items() if k != 'X1'}, catch=c, only={'X2', 'X3', 'X4', 'X5'})
    p.move('X1', r3(max(c + 0.02, p.m['X1'].t + 0.01)), [HP_X1_PRESS], 'shuffle', tag='pressure, rim side')
    p.mark('catch', c)
    p.act('O5', {'type': 'face', 'face': 'rim', 'from': r3(c + 0.05), 'to': r3(c + 0.7)})
    for x in ('X1', 'X2', 'X3'):
        p.act(x, {'type': 'face', 'face': 'O5', 'from': r3(c + 0.1), 'to': r3(c + 1.15)})


def hp(kind):
    """the ball gets into the high post (entry from the top): X1 turns and pressures, the wings sink, the lows stay
    home. Then the read: shot (contest), baseline pass (the low closes out), drive (wall up), reversal (close out)"""
    p = Play32(f'e2al12-c6-{kind}', f'E2AL-012 ch6: high post catch -> {kind}', concept=C)
    c0 = hp_entry(p)
    t = r3(max(c0 + 0.5, p.m['O5'].t - 0.25))
    c = p.pass_('O2', 'O5', t, mark='p_hp')
    hp_catch(p, t, c)
    t2 = r3(c + 1.2)
    if kind == 'shot':
        # the turn and the jumper: X1 contests from the rim side (between the shooter and the basket), no foul; the
        # lows box out; X4 rebounds
        p.move('X1', r3(c + 0.4), [(-0.05, 5.4)], 'adjust')
        rel = r3(c + 1.0)
        rim = p.miss('O5', rel, hit=0.12, hitLat=-0.2, three=False)
        p.move('O4', r3(rel + 0.05), [(5.3, 1.6)], 'jog', tag='crash')
        p.boxout('X5', 'O4', r3(rel + 0.25), r3(rim + 0.3))
        p.move('X4', r3(rel + 0.2), [(-0.9, 2.1)], 'adjust', tag='box')
        catch = r3(rim + 0.75)
        p.move('X4', r3(max(p.m['X4'].t + 0.01, rim + 0.2)), [(-0.45, 1.85)], 'adjust')
        p.rebound('X4', catch)
        return reg(p, end=catch + 1.6)
    if kind == 'base':
        p.move('O4', r3(c - 0.2), [(5.6, 0.9)], 'adjust')
        c2 = p.pass_('O5', 'O4', t2, mark='p_base')
        p.zone(t2, {'X5': (4.85, 1.35), 'X3': (3.9, 4.6), 'X1': (1.15, 5.6), 'X4': (1.0, 2.1), 'X2': (-1.3, 3.2)}, catch=c2, onball='X5')
        return reg(p, end=c2 + 1.8)
    if kind == 'drive':
        # (20 Dec 2026, owner V4) ADVANTAGE: O5 beats X1 to the right; the ball-side wing X3 JUMPS into the gap and stops
        # the ball, the lows stay home (wall at the rim); O5 kicks to X3's man (O2): X-OUT, X1 sprints out to O2 while X3
        # drops in (their paths cross), X2 sinks to the middle
        d1 = p.dribble('O5', t2 - 0.6, r3(t2 + 0.3), [(0.85, 5.75), (1.5, 4.6)], kind='jog', mark='drive')
        p.move('X1', r3(t2 - 0.5), [(0.25, 5.25)], 'adjust', tag='beaten')
        p.move('X3', r3(t2 - 0.5), [(1.25, 3.85)], 'run', tag='jumps to help')
        p.move('X2', r3(t2 - 0.4), [(-0.9, 5.0)], 'shuffle', tag='sinks')
        p.move('X5', r3(t2 - 0.4), [(1.3, 2.75)], 'shuffle', tag='wall')
        p.move('X4', r3(t2 - 0.4), [(-0.75, 2.8)], 'shuffle', tag='wall')
        p.mark('wall', d1)
        p.act('X3', {'type': 'face', 'face': 'O5', 'from': r3(d1 - 0.3), 'to': r3(d1 + 0.8)})
        t3 = r3(d1 + 0.45)
        c3 = p.pass_('O5', 'O2', t3, mark='p_out')
        p.move('X1', r3(t3 + 0.05), [(3.3, 6.0), (4.45, 6.55)], 'closeout', tag='X-out')
        p.mark('xout', r3(t3 + 0.05))
        p.move('X3', r3(t3 + 0.1), [(0.6, 3.5)], 'shuffle', tag='X-out: drops in')
        p.move('O5', r3(t3 + 0.35), [(0.35, 5.2), (-0.4, 6.25)], 'jog', tag='replace')   # SYS-1: out of the lane after the kick (behind X1's X-out path)
        p.act('X1', {'type': 'contest', 'face': 'O2', 'from': r3(c3 + 0.15), 'to': r3(c3 + 1.0)})
        return reg(p, end=c3 + 1.6)
    # reversal to the weak-side wing: X2 closes out, everybody slides
    c2 = p.pass_('O5', 'O3', t2, mark='p_rev')
    p.zone(t2, 'L_WING', catch=c2, onball='X2', over={'X2': (-5.45, 4.75)})
    return reg(p, end=c2 + 1.8)


def hp_step():
    """variation: the low defender steps up to the high post; X1 recovers to the top side, the weak wing drops to the
    rim behind it"""
    p = Play32('e2al12-c6-step', 'E2AL-012 ch6 variation: a low defender steps up to the high post', concept=C)
    c0 = hp_entry(p)
    t = r3(max(c0 + 0.5, p.m['O5'].t - 0.25))
    c = p.pass_('O2', 'O5', t, mark='p_hp')
    p.zone(t, {'X4': (-0.15, 4.85), 'X1': (0.65, 7.5), 'X2': (-1.3, 2.3), 'X3': (3.2, 6.05), 'X5': (1.2, 2.2)},
           catch=c, onball='X4', kinds={'X4': 'closeout'}, react={'X4': 0.05, 'X2': 0.4})
    p.mark('step', c)
    # SYS-1: the catch is on the free-throw line (y 6.1), so the stepping low defender meets it at 4.85 m (validate.py opt-in)
    _td = p.to_dict
    p.to_dict = lambda: {**_td(), 'lowStepUp': 4.9}
    return reg(p, end=c + 2.2)


# ------------------------------------------------------------------------------------- CH7: overload
OVSET = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': 'R_SHORT'}
OV_WING = {**WING, 'X5': (3.35, 1.85), 'X4': (0.6, 2.1)}         # the post defender already shades the short corner


def overload(good):
    """wing, corner and short corner on one side. good: on the corner pass X5 closes out, X4 crosses and fronts the short
    corner, X3 sinks between wing and short corner, X1 elbow, X2 rim -> back out, contested. bad: X4 stays on the weak
    side; one pass to the short corner and it is a layup"""
    p = Play32('e2al12-c7-' + ('good' if good else 'bad'), 'E2AL-012 ch7: defending the overload (' + ('good' if good else 'wrong') + ')', concept=C)
    p.start(OVSET, OV_WING, ball='O2')
    t = 0.9
    c = p.pass_('O2', 'O4', t, mark='p_corner')
    if good:
        p.zone(t, {**CORNER, 'X5': (6.05, 1.55), 'X4': (3.55, 1.45), 'X3': (4.15, 4.35), 'X1': (1.6, 5.3)}, catch=c, onball='X5')
        p.mark('front', c + 0.3)
        tb = r3(c + 1.7)
        c2 = p.pass_('O4', 'O2', tb, mark='p_back')
        p.zone(tb, {**OV_WING, 'X3': (4.3, 6.3)}, catch=c2, onball='X3')
        p.claim(type='open', player='O3', at='p_back_c', min=3.0, says='the price: the weak side stays thin')
        return reg(p, end=c2 + 1.8)
    p.zone(t, {**CORNER, 'X5': (6.05, 2.0), 'X4': (0.2, 2.1), 'X3': (4.3, 4.85)}, catch=c, onball='X5')
    p.mark('stays', c + 0.3)
    t2 = r3(c + 0.7)
    p.move('O5', r3(t2 - 0.3), [(3.8, 1.1)], 'adjust')
    c2 = p.pass_('O4', 'O5', t2, style='bounce', fl=0.42, mark='p_sc')
    p.move('X4', r3(t2 + 0.5), [(0.2, 2.6)], 'run', tag='late')
    p.claim(type='open', player='O5', at='p_sc_c', min=1.6, says='X4 stayed home: short-corner layup')
    p.layup('O5', c2, finish=(0.75, 1.3), v_gather=1.8)
    return reg(p)


# ------------------------------------------------------------------------------------- CH8: reversal speed
def reversal(fast):
    """wing -> top -> other wing. slow: the defenders wait for each catch (react 0.6 s after it) -> open shooter.
    fast: they leave on the pass and arrive with the catch -> the ball has to move on"""
    p = Play32('e2al12-c8-' + ('fast' if fast else 'slow'), 'E2AL-012 ch8: reversal, ' + ('anticipating' if fast else 'reactive'), concept=C)
    p.start(LINE5, WING, ball='O2')
    c = p.pass_('O2', 'O1', 0.6, mark='p_rev1')
    if fast:
        p.zone(0.6, 'TOP', catch=c, onball='X1')
        c = p.pass_('O1', 'O3', r3(c + 0.4), min_hold=0.85, mark='p_rev2')
        p.zone(p.marks['p_rev2'], 'L_WING', catch=c, onball='X2', react={'X2': 0.0, 'X1': 0.05, 'X4': 0.08, 'X5': 0.1, 'X3': 0.08})
        p.mark('arrive', c)
        t = r3(c + 1.4)
        c2 = p.pass_('O3', 'O1', t, mark='p_back')
        p.zone(t, 'TOP', catch=c2, onball='X1')
        return reg(p, end=c2 + 1.4)
    late = {x: r3(c - 0.6 + 0.6) for x in ('X1', 'X2', 'X3', 'X4', 'X5')}
    p.zone(0.6, 'TOP', catch=c, react={x: (c - 0.6) + 0.55 for x in late}, only={'X1', 'X3', 'X4', 'X5'})
    t = r3(c + 0.4)
    c = p.pass_('O1', 'O3', t, min_hold=0.85, mark='p_rev2')
    p.zone(t, 'L_WING', catch=c, onball='X2', react={x: (c - t) + 0.95 for x in late})
    p.claim(type='open', player='O3', at='p_rev2_c', min=2.4, says='the rotation waited for the catch')
    p.shot('O3', r3(c + 0.85), three=True)
    return reg(p)


# ------------------------------------------------------------------------------------- CH9: rebounding
def rebound(good):
    """corner three with X5 in the corner. good: X5 contests and boxes the shooter, X4 (ball-side post) boxes the big,
    X2 (weak wing, at the rim) takes the weak-side crasher and rebounds, X1/X3 long rebounds; outlet and run.
    bad: everybody watches the ball, the weak-side wing crashes and rebounds"""
    p = Play32('e2al12-c9-' + ('reb' if good else 'nobox'), 'E2AL-012 ch9: ' + ('box out, rebound, outlet' if good else 'mistake: no box-out'), concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (2.95, 3.1)}, {**CORNER, 'X5': (6.0, 1.6)}, ball='O4')
    rel = 0.9
    rim = p.miss('O4', rel, hit=0.1, hitLat=-0.35, three=True)
    p.move('O3', r3(rel + 0.05), [(-3.6, 4.6), (-3.2, 4.1)], 'cut', tag='crash')
    p.move('O5', r3(rel + 0.1), [(1.9, 2.75)], 'run', tag='crash')
    p.move('O2', r3(rel + 0.2), [(4.4, 5.6)], 'jog', tag='crash')
    for o in ('O3', 'O5', 'O2'):
        p.act(o, {'type': 'crash', 'face': 'rim', 'from': r3(rel + 0.2), 'to': r3(rim + 0.5)})
    if good:
        t0 = r3(rel + 0.12)
        p.boxout('X2', 'O3', r3(rel + 0.05), r3(rim + 0.35), kind='run')
        p.boxout('X4', 'O5', t0, r3(rim + 0.35))
        p.boxout('X3', 'O2', r3(t0 + 0.1), r3(rim + 0.35))
        p.move('X1', r3(rel + 0.2), [(0.6, 5.3)], 'shuffle', tag='long')
        p.act('X5', {'type': 'face', 'face': 'O4', 'from': r3(rim - 0.5), 'to': r3(rim + 0.4)})
        p.mark('find', t0)
        # (9 Dec review) the rebounder must ARRIVE before the catch: caught mid-run he carried the ball 1.7 m (travel)
        arr = p.move('X2', r3(max(p.m['X2'].t + 0.01, rim + 0.1)), [(-1.35, 1.95)], 'run')
        catch = r3(max(rim + 0.8, arr - 0.1))
        p.rebound('X2', catch, H=0.42)
        p.mark('secured', catch)
        c = outlet(p, 'X2', 'X1', catch, lane=-1)
        for o, q in (('O3', (-3.1, 6.6)), ('O5', (1.0, 6.8)), ('O4', (6.0, 4.6)), ('O1', (0.0, 11.4)), ('O2', (3.8, 9.4))):
            p.move(o, r3(max(p.m[o].t, catch + 0.3)), [q], 'jog', tag='back')
        for x, q in (('X2', (-2.2, 6.2)), ('X4', (0.2, 6.3)), ('X3', (3.0, 9.6)), ('X5', (3.4, 6.8))):
            p.move(x, r3(max(p.m[x].t, c + 0.2)), [q], 'jog', tag='run')
        return reg(p)
    for x in ('X1', 'X2', 'X3', 'X4', 'X5'):
        p.act(x, {'type': 'face', 'face': 'ball', 'from': r3(rel), 'to': r3(rim + 0.5)})
    arr = p.move('O3', r3(p.m['O3'].t + 0.002), [(-2.4, 3.2)], 'cut', tag='crash past')
    catch = r3(max(rim + 0.6, arr - 0.1))   # (9 Dec review) catch on arrival, not mid-run (travel)
    p.rebound('O3', catch, H=0.45)
    p.claim(type='open', player='O3', at='reb', min=0.75, says='nobody boxed out the weak side')
    return reg(p, end=catch + 1.8)


# ------------------------------------------------------------------------------------- CH10: 3-2 vs 2-3, same offense
TOP23 = {**zone_spots('TOP'), 'X1': (-1.15, 7.5), 'X2': (1.15, 7.5)}


def compare(z32):
    """the same offense (5 out: top -> wing -> corner -> back) against both zones"""
    if z32:
        p = Play32('e2al12-c10-32', 'E2AL-012 ch10: same offense vs the 3-2', concept=C)
        p.start(LINE5, Z('TOP'))
        sp = (Z('TOP'), Z('R_WING'), {**CORNER, 'X5': (6.0, 1.55)})
        ob = ('X1', 'X3', 'X5')
    else:
        p = Play('e2al12-c10-23', 'E2AL-012 ch10: same offense vs the 2-3 (E2AL-002 rules)', concept=C)
        p.start(LINE5, TOP23)
        sp = (TOP23, zone_spots('R_WING'), zone_spots('R_CORNER'))
        ob = (None, 'X2', 'X4')
    p.mark('top', 0.0)
    c = p.pass_('O1', 'O2', 1.4, mark='p_wing'); p.zone(1.4, sp[1], catch=c, onball=ob[1])
    c = p.pass_('O2', 'O4', r3(c + 2.0), mark='p_corner'); p.zone(p.marks['p_corner'], sp[2], catch=c, onball=ob[2])
    return reg(p, end=c + 2.2)


# ------------------------------------------------------------------------------------- CH11: mistakes
def m_static():
    """standing still: the zone keeps the top picture while the ball goes wing -> corner; open corner three"""
    p = Play32('e2al12-m-static', 'E2AL-012 ch11 mistake: standing still when the ball moves', concept=C)
    p.start(LINE5, Z('TOP'))
    c = p.pass_('O1', 'O2', 0.7, mark='p_wing')
    p.zone(0.7, {'X3': (4.1, 6.55)}, catch=c, only={'X3'}, react={'X3': 0.4})
    t = r3(c + 1.0)
    c2 = p.pass_('O2', 'O4', t, mark='p_corner')
    p.claim(type='open', player='O4', at='p_corner_c', min=3.0, says='nobody moved on the pass')
    p.shot('O4', r3(c2 + 0.85), three=True)
    return reg(p)


def m_double():
    """both lows on one player: the baseline cutter pulls X4 AND X5; the high-post player dives into the empty paint.
    Also the 'silent defense' example (nobody called the cutter)."""
    p = Play32('e2al12-m-double', 'E2AL-012 ch11 mistake: both low defenders on the same player', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': (0.3, 6.3), 'O5': 'L_SHORT'}, {**WING, 'X3': (3.85, 7.05)}, ball='O2')
    p.move('O5', 0.4, [(-2.4, 0.75), (0.0, 0.62), (2.4, 0.7), (4.25, 0.95)], 'run', tag='baseline')
    p.move('X4', 0.55, [(-1.0, 1.55)], 'shuffle', tag='meets')
    p.move('X4', 1.15, [(3.1, 1.3)], 'run', tag='chases')
    p.move('X5', 1.2, [(3.9, 2.0)], 'shuffle', tag='also')
    p.mark('double', r3(p.m['X4'].t))
    p.move('O4', 1.6, [(0.05, 4.4), (0.2, 2.6)], 'cut', tag='dive')
    t = r3(p.m['O4'].t - 0.35)
    c = p.pass_('O2', 'O4', t, style='bounce', mark='p_dive')
    p.claim(type='open', player='O4', at='p_dive_c', min=1.2, says='nobody home: layup')
    p.layup('O4', c, finish=(-0.2, 1.4), v_gather=1.6)
    return reg(p)


def m_post():
    """losing the post: X5 ball-watches on the wing -> corner swing, the post seals behind and catches at the rim"""
    p = Play32('e2al12-m-post', 'E2AL-012 ch11 mistake: losing the post', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (3.1, 3.4)}, {**WING, 'X4': (-0.9, 2.2), 'X3': (3.95, 6.95)}, ball='O2')
    p.act('X5', {'type': 'face', 'face': 'ball', 'from': 0.0, 'to': 3.0})
    p.move('X5', 0.5, [(3.4, 2.75)], 'adjust', tag='ball-watching')
    p.move('O5', 0.7, [(2.4, 2.6), (1.5, 2.05)], 'cut', tag='seal')
    p.mark('seal', 1.1)
    t = r3(p.m['O5'].t - 0.3)
    c = p.pass_('O2', 'O5', t, style='bounce', mark='p_post')
    p.move('X4', r3(t + 0.8), [(-0.9, 2.3)], 'run', tag='late')
    p.claim(type='open', player='O5', at='p_post_c', min=1.1, says='the post sealed behind X5')
    p.layup('O5', c, finish=(0.45, 1.35), v_gather=1.4)
    return reg(p)


def m_hp():
    """an open high post: X1 stays with the passer instead of dropping; the flash catches and hits the jumper"""
    p = Play32('e2al12-m-hp', 'E2AL-012 ch11 mistake: X1 does not drop, the high post is open', concept=C)
    p.start(HPSET, {**WING, 'X1': (4.1, 7.85), 'X2': (-2.3, 6.1)}, ball='O2')
    p.move('O5', 0.5, [(-1.3, 5.2), (0.2, 6.1)], 'cut', tag='flash')   # SYS-1: catch on the free-throw line
    t = r3(p.m['O5'].t - 0.25)
    c = p.pass_('O2', 'O5', t, mark='p_hp')
    p.zone(t, {'X1': (2.2, 6.45)}, catch=c, only={'X1'}, react={'X1': 0.4})
    p.claim(type='open', player='O5', at='p_hp_c', min=1.6, says='nobody in the high post')
    p.shot('O5', r3(c + 1.2), three=False)
    return reg(p)


def m_over():
    """overplaying the perimeter: X5 leaves the post to jump the wing with X3; the post dives behind them"""
    p = Play32('e2al12-m-over', 'E2AL-012 ch11 mistake: overplaying the perimeter', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'L_CORNER', 'O5': (3.9, 1.55)}, {**WING, 'X5': (3.05, 2.25)}, ball='O2')
    p.move('X5', 0.4, [(5.6, 5.6)], 'run', tag='jumps out')
    p.move('X3', 0.4, [(4.25, 7.3)], 'adjust', tag='overplay')
    p.mark('over', 0.9)
    p.move('O5', 1.0, [(2.4, 1.9), (1.4, 1.6)], 'cut', tag='dive')
    t = r3(p.m['O5'].t - 0.45)
    c = p.pass_('O2', 'O5', t, style='bounce', mark='p_dive')
    p.move('X4', r3(t + 0.8), [(-0.6, 2.3)], 'run', tag='late')
    p.claim(type='open', player='O5', at='p_dive_c', min=1.1, says='nobody left at the rim')
    p.layup('O5', c, finish=(0.5, 1.35), v_gather=1.4)
    return reg(p)


def m_base():
    """a free baseline drive: X3 closes out square/high, the wing drives baseline, X5 is late to the spot"""
    p = Play32('e2al12-m-base', 'E2AL-012 ch11 mistake: an uncontested baseline drive', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'L_CORNER', 'O5': 'L_SHORT'}, Z('TOP'))
    c = p.pass_('O1', 'O2', 0.6, mark='p_wing')
    p.zone(0.6, {**WING, 'X3': (4.4, 6.5)}, catch=c, onball='X3')
    d0 = r3(c + 0.45)
    d1 = p.dribble('O2', d0, r3(d0 + 1.6), [(5.6, 5.0), (4.7, 2.6), (3.0, 1.2)], kind='jog', mark='drive')
    p.move('X5', r3(d0 + 0.6), [(2.5, 2.7)], 'adjust', tag='late')
    p.claim(type='open', player='O2', at='gather', min=1.2, says='the baseline was open')
    p.layup('O2', d1, finish=(0.7, 1.35), v_gather=1.5)
    return reg(p)


# ------------------------------------------------------------------------------------- CH12: three game possessions
def g1():
    """possession 1: quick passing and reversal; controlled closeouts; contested three; box out; secured"""
    p = Play32('e2al12-g1', 'E2AL-012 ch12 possession 1: perimeter ball movement', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (-2.8, 3.8)}, Z('TOP'))   # SYS-1: outside the lane
    c = p.pass_('O1', 'O2', 0.7, mark='p_wing'); p.zone(0.7, 'R_WING', catch=c, onball='X3')
    c = p.pass_('O2', 'O1', r3(c + 0.9), mark='p_rev1'); p.zone(p.marks['p_rev1'], 'TOP', catch=c, onball='X1')
    c = p.pass_('O1', 'O3', r3(c + 0.5), min_hold=0.85, mark='p_rev2'); p.zone(p.marks['p_rev2'], 'L_WING', catch=c, onball='X2')
    t = r3(c + 1.0)
    c = skip_pass(p, 'O3', 'O2', t, mark='p_skip')
    p.zone(t, {**WING, 'X3': (4.25, 6.3)}, catch=c, onball='X3', react={**SKIP_REACT, 'X3': -0.23})
    p.move('O5', r3(t + 0.2), [(-1.7, 3.0)], 'adjust')
    p.mark('closeout', c)
    rel = r3(c + 0.85)
    rim = p.miss('O2', rel, hit=0.1, hitLat=0.3, three=True)
    p.move('O5', r3(rel + 0.1), [(-0.9, 2.6)], 'run', tag='crash')
    p.move('O3', r3(rel + 0.05), [(-3.5, 4.5)], 'cut', tag='crash')
    p.act('O5', {'type': 'crash', 'face': 'rim', 'from': r3(rel + 0.2), 'to': r3(rim + 0.5)})
    t0 = r3(rel + 0.12)
    p.boxout('X4', 'O5', t0, r3(rim + 0.35))
    p.boxout('X2', 'O3', r3(rel + 0.02), r3(rim + 0.35), kind='run')
    p.move('X1', r3(rel + 0.2), [(0.6, 5.4)], 'shuffle', tag='long')
    p.mark('boxout', t0)
    catch = r3(rim + 0.8)
    p.move('X5', r3(max(p.m['X5'].t + 0.01, rel + 0.4)), [(1.0, 1.95)], 'shuffle', tag='finds the ball')
    p.rebound('X5', catch)
    p.mark('secured', catch)
    return reg(p, end=catch + 1.8)


def g2():
    """possession 2: wing -> corner -> short corner. X5 takes the corner, X4 is on the ball-side post. On the pass to the
    short corner (20 Dec 2026, owner V4, "minuto 6:55"): X4 steps out to the short-corner receiver, X3 rotates down to
    protect the rim, X5 STAYS with the corner shooter (does not leave him); X1 fills the wing area X3 left, X2 holds the
    weak side. Turnaround jumper contested by X4, X3 rebounds."""
    p = Play32('e2al12-g2', 'E2AL-012 ch12 possession 2: corner and short corner', concept=C)
    # (13 Dec 2026, audit E2AL-012-S-3SEC / SYS-1) O5 starts on the weak-side block OUTSIDE the lane line: the baseline
    # cut is his only time in the paint (was 3.2 s in the lane)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (-2.75, 1.0)}, Z('TOP'))
    c = p.pass_('O1', 'O2', 0.6, mark='p_wing'); p.zone(0.6, 'R_WING', catch=c, onball='X3')
    t = r3(c + 0.8)
    c = p.pass_('O2', 'O4', t, mark='p_corner')
    p.zone(t, {**CORNER, 'X5': (6.0, 1.95)}, catch=c, onball='X5')
    p.move('O5', r3(t - 0.3), [(0.0, 0.62), (2.4, 0.7), (4.2, 0.8)], 'run', tag='baseline')
    p.mark('cut', t - 0.3)
    t2 = r3(max(c + 1.0, p.m['O5'].t + 0.1))
    c2 = p.pass_('O4', 'O5', t2, style='bounce', fl=0.42, mark='p_sc')
    # reaction times: X4 leaves on the pass (0.05 s), X3 drops right behind it (0.15 s), X5 only adjusts (stays home)
    p.zone(t2, {'X4': (3.5, 1.55), 'X3': (1.0, 2.35), 'X5': (5.75, 1.85), 'X1': (3.0, 5.2), 'X2': (-1.6, 3.6)},
           catch=c2, onball='X4', react={'X4': 0.05, 'X3': 0.08, 'X5': 0.25, 'X1': 0.15, 'X2': 0.2},
           kinds={'X4': 'closeout', 'X3': 'run', 'X5': 'adjust'})
    p.move('O4', r3(t2 + 0.3), [(6.6, 2.6)], 'adjust')
    rel = r3(c2 + 0.9)
    rim = p.miss('O5', rel, hit=0.1, hitLat=0.25, three=False)
    p.act('X4', {'type': 'contest', 'face': 'O5', 'from': r3(rel - 0.1), 'to': r3(rel + 0.6)})
    p.move('O2', r3(rel + 0.1), [(3.6, 4.6)], 'jog', tag='crash')
    p.boxout('X1', 'O2', r3(rel + 0.25), r3(rim + 0.3))
    p.boxout('X5', 'O4', r3(rel + 0.25), r3(rim + 0.3))
    catch = r3(rim + 0.75)
    p.move('X3', r3(max(p.m['X3'].t + 0.01, rim + 0.15)), [(0.9, 1.95)], 'adjust')
    p.rebound('X3', catch)
    p.mark('secured', catch)
    return reg(p, end=catch + 1.8)


def g3(good):
    """possession 3: the overload (wing, corner, short corner) after a reversal. bad: X4 is late -> short-corner layup.
    good: X4 crosses on the pass, the corner swings it back, contested wing three, rebound"""
    p = Play32('e2al12-g3-' + ('good' if good else 'bad'), 'E2AL-012 ch12 possession 3: the overload (' + ('corrected' if good else 'X4 late') + ')', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (-4.25, 0.95)}, Z('TOP'))
    # the big crosses the baseline to the right short corner while the guard enters to the wing
    p.move('O5', 0.3, [(-2.0, 0.65), (1.0, 0.6), (4.2, 0.95)], 'run', tag='overload')
    c = p.pass_('O1', 'O2', 0.8, mark='p_wing'); p.zone(0.8, OV_WING, catch=c, onball='X3')
    t = r3(c + 1.3)
    c = p.pass_('O2', 'O4', t, mark='p_corner')
    if not good:
        p.zone(t, {**CORNER, 'X5': (6.05, 2.0), 'X4': (0.3, 2.0)}, catch=c, onball='X5')
        t2 = r3(c + 0.65)
        c2 = p.pass_('O4', 'O5', t2, style='bounce', fl=0.42, mark='p_sc')
        p.move('X4', r3(t2 + 0.5), [(0.2, 2.6)], 'run', tag='late')
        p.claim(type='open', player='O5', at='p_sc_c', min=1.6, says='X4 late: layup')
        p.layup('O5', c2, finish=(0.75, 1.3), v_gather=1.8)
        return reg(p)
    p.zone(t, {**CORNER, 'X5': (6.05, 1.55), 'X4': (3.55, 1.45), 'X3': (4.15, 4.35), 'X1': (1.6, 5.3)}, catch=c, onball='X5')
    p.mark('front', c + 0.3)
    tb = r3(c + 1.4)
    c2 = p.pass_('O4', 'O2', tb, mark='p_back')
    p.zone(tb, {**OV_WING, 'X3': (4.3, 6.35)}, catch=c2, onball='X3', react={'X3': 0.05})
    rel = r3(c2 + 0.55)
    rim = p.miss('O2', rel, hit=0.1, hitLat=-0.3, three=True)
    p.move('O3', r3(rel + 0.05), [(-3.5, 4.5)], 'cut', tag='crash')
    p.move('O5', r3(rel + 0.05), [(2.6, 1.6)], 'adjust', tag='crash')
    p.boxout('X2', 'O3', r3(rel + 0.02), r3(rim + 0.35), kind='run')
    p.boxout('X4', 'O5', r3(rel + 0.12), r3(rim + 0.35))
    p.move('X1', r3(rel + 0.2), [(0.8, 5.3)], 'shuffle', tag='long')
    catch = r3(rim + 0.8)
    p.move('X4', r3(max(p.m['X4'].t + 0.01, rim + 0.2)), [(1.25, 1.6)], 'adjust')
    p.rebound('X4', catch)
    p.mark('secured', catch)
    return reg(p, end=catch + 1.8)


if __name__ == '__main__':
    rot()
    for m in ('good', 'wild', 'late'):
        corner(m)
    base_sc(); collapse()
    hp_deny()
    for k in ('shot', 'base', 'drive', 'rev'):
        hp(k)
    hp_step()
    overload(True); overload(False)
    reversal(False); reversal(True)
    rebound(True); rebound(False)
    compare(True); compare(False)
    m_static(); m_double(); m_post(); m_hp(); m_over(); m_base()
    g1(); g2(); g3(False); g3(True)
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    for k, v in ALL.items():
        print(f"{k:22s} {v['duration']:6.2f} s")
