#!/usr/bin/env python3
"""E2A LEARN 027 - THE FLOPPY ACTION: every play of the lesson (game speed; the edit remaps time).

Built with the reusable Floppy kit learn/lib/floppy.py (off-ball screens + defenders that fight around bodies: chase())
on offball / spacing / mankit / playkit. Coach frame: sx metres to the RIGHT of the basket line seen from half court,
y metres from the baseline.

FLOPPY: O1 point guard top (ball), O2 shooter under the basket, O3 single screener left block,
        O4 (block) + O5 (just above) double screen on the right. X1-X5 guard O1-O5.

  python3 learn/episodes/E2AL-027/plays.py        -> template/tactical/plays/e2al27-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, R4  # noqa: E402
from spacing import man_spot, front  # noqa: E402
from floppy import (FLPlay, FLOPPY, S3, S4, S5, WING_L, WING_R, CORNER_L, CORNER_R,  # noqa: E402
                    BELOW_L, OUT_L, UP_L, BELOW_R, OUT4_R, OUT5_R, UP_R)

ALL = {}
TOP = (0.0, 9.05)
ROLES = {'O1': 'Point guard', 'O2': 'Shooter', 'O3': 'Single screener', 'O4': 'Double screener (block)',
         'O5': 'Double screener (high)'}


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    return p


def P(pid, title, roles=None, deff=None, align=FLOPPY):
    r = dict(ROLES)
    r.update(roles or {})
    p = FLPlay(pid, title, align, roles=r, deff=deff)
    p.shot_ready = True
    return p


def sell(p, toward, t0=0.4):
    """the shooter walks his man toward the other side (sets him up), then plants"""
    p.walk('O2', t0, [toward], tag='walks him the other way')
    p.mark('sell', t0)
    tp = p.plant('O2', p.m['O2'].t, 0.12)
    p.mark('plant', tp - 0.12)
    return tp


def capped(style, d, arc=None):
    """V2 (13 Dec 2026, QA C-027-1 / SYS-2): natural flight, shortened so the V3.3 ballistic apex stays under the authorised
    arc (overhead default 3.4 m over 9 m, else 3.0 m). The caller keeps the CATCH time and releases later instead (the
    shared Play.pass_ cap would move the catch earlier and break the shooter's feet-set timing / voice anchors)."""
    from playkit import flight, pass_tmax
    if style == 'overhead' and not arc:
        arc = 3.4 if d > 9 else 3.0
    return min(flight(style, d), pass_tmax(style, arc))


def pass_to_spot(p, spot, arrive, style='chest', passer='O1', lead_s=0.08):
    """pass that arrives when the shooter has just set his feet on `spot` (catch ready, chest to the rim)"""
    a = p.pos(passer, arrive)
    d = math.dist(a, spot)
    fl = r3(capped(style, d))
    rel = r3(arrive + lead_s - fl)
    p.hold_to(rel)
    return p.pass_(passer, 'O2', rel, style=style, fl=fl, mark='p_catch')


# =================================================================================================== SINGLE SIDE (ch 4, 7)
def single(pid, title):
    """O2 walks X2 toward the double, plants, comes back hard off O3's single screen: under the screener's chest
    (shoulder to shoulder), up the outside, out to the left wing. X2 chases and hits O3. Catch with feet set, shot."""
    p = P(pid, title)
    tp = sell(p, (0.95, 1.15))
    route = [(0.0, 1.0), (-1.4, 1.0), (-2.25, 1.15), BELOW_L, OUT_L, UP_L, (-4.95, 5.0), WING_L]
    end = p.paced('O2', tp, route, at=S3, a_dn=7.5, name='straight cut (single)', tag='slow into the screen, fast out')
    p.mark('cut', tp)
    ct = p.chase('X2', 'O2', 0.0, end + 1.2, stances=[(0.0, 'deny'), (tp + 0.1, 'chase')], lag=0.2, screens={'O3': 0.55}, vmax=5.8)
    p.offscreen('O3', 'X2', ct.get('O3'), t_set=tp - 0.4, label='single')
    c = pass_to_spot(p, WING_L, end, lead_s=0.0)
    p.settle(c - 0.5, WING_L, only=['X1'])
    p.lmove('X3', ct.get('O3', tp + 1.0) + 0.2, [man_spot(S3, WING_L)], 'shuffle', tag='stays with the screener')
    p.shot('O2', r3(c + 0.4), three=True)
    p.claim(type='open', player='O2', at='shot', min=1.4, says='straight cut off the single: defender stuck behind the screen')
    return reg(p)


# =================================================================================================== DOUBLE SIDE (ch 5, 7)
def double(pid, title, early=False):
    """the double screeners walk down into their spots and set (side by side, wide base) BEFORE the shooter goes. O2 walks
    X2 toward the single, plants and runs tight under O4 and up the outside of the wall, pops to the right wing.
    early=True (MISTAKE leaving too early): he goes while the screeners are still walking in: nobody is hit, X2 stays
    attached, no pass."""
    p = P(pid, title)
    # screeners arrive from the high post area
    for o, x, a, b in (('O4', 'X4', (2.15, 4.6), S4), ('O5', 'X5', (2.45, 5.5), S5)):
        mv = p.m[o]
        mv.wp = [[0.0, R4(a[0]), R4(a[1])]]
        mv.pos = a
    p.m['X4'].wp = [[0.0, 1.25, 4.65]]; p.m['X4'].pos = (1.25, 4.65)
    p.m['X5'].wp = [[0.0, 1.55, 5.65]]; p.m['X5'].pos = (1.55, 5.65)
    p.lmove('O4', 0.3, [S4], 'jog', tag='walks in to screen')
    p.lmove('O5', 0.3, [S5], 'jog', tag='walks in to screen')
    p.mark('screeners', 0.3)
    p.lmove('X4', 0.42, [(1.85, 2.45)], 'jog', tag='goes with his man')
    p.lmove('X5', 0.42, [(2.15, 3.5)], 'jog', tag='goes with his man')
    t_set = max(p.m['O4'].t, p.m['O5'].t)
    p.mark('set', t_set)
    route = [(1.3, 1.0), (2.2, 1.12), BELOW_R, OUT4_R, OUT5_R, UP_R, (4.95, 5.25), WING_R]
    if early:
        end = p.paced('O2', 0.45, [(1.0, 1.0), (2.3, 1.15), (3.55, 1.65), (4.15, 3.0), (4.6, 4.6), (4.95, 5.25), WING_R],
                      v_in=5.0, v_out=5.0, name='leaves too early', tag='goes before the screen is set')
        p.mark('cut', 0.45)
        ct = p.chase('X2', 'O2', 0.0, end + 1.6, stances=[(0.0, 'deny'), (0.7, 'trail'), (end - 0.4, 'deny')], lag=0.24)
        p.offscreen('O4', 'X2', None, t_set=t_set + 0.05, t_off=t_set + 1.0, label='double')
        p.mark('covered', end)
        p.hold_to(end + 1.6)
        return reg(p, end=end + 1.9)
    # V2 (C-027-2, 3 s): O2 starts under the rim and must be out of the lane in < 2.8 s: a shorter sell (to x -0.25, was
    # -0.4; still 0.55 m away from his start) and he goes as the wall is set (+0.05 s, was +0.35 s). Screens unchanged.
    tp = sell(p, (-0.25, 1.15), t0=0.6)
    tp = max(tp, t_set + 0.05)
    end = p.paced('O2', tp, route, at=S5, a_dn=7.5, name='straight cut (double)', tag='slow into the wall, fast out to the wing')
    p.mark('cut', tp)
    ct = p.chase('X2', 'O2', 0.0, end + 1.2, stances=[(0.0, 'deny'), (tp + 0.1, 'chase')], lag=0.2, screens={'O4': 0.9, 'O5': 0.65}, vmax=5.6)
    first = min(ct.items(), key=lambda kv: kv[1]) if ct else ('O4', None)
    p.offscreen(first[0], 'X2', first[1], t_set=t_set + 0.05, label='double')
    c = pass_to_spot(p, WING_R, end, lead_s=0.0)
    p.settle(c - 0.5, WING_R, only=['X1', 'X3'])
    p.shot('O2', r3(c + 0.4), three=True)
    p.claim(type='open', player='O2', at='shot', min=1.4, says='double screen: the defender goes all the way around')
    return reg(p)


# =================================================================================================== CURL (ch 8)
CURL_R = [(1.3, 1.0), (2.2, 1.12), BELOW_R, OUT4_R, OUT5_R, (3.95, 4.25), (3.1, 4.62), (2.2, 4.48), (1.45, 3.8),
          (0.95, 2.85), (0.62, 1.95)]
FIN_R = (0.55, 1.75)


def curl(pid, title, help5=False):
    """X2 chases on the shooter's hip (no cheating). A pop to the wing would find him still there: O2 curls tight around
    the top of O5 toward the basket; X2 is held by the wall behind two bodies; catch on the move, two steps, layup.
    help5=True (secondary option): X5 leaves O5 and steps into the curl lane -> O2 continues through to the left block,
    O5 pops out to the elbow extended -> one pass, open shot."""
    p = P(pid, title)
    tp = sell(p, (-0.3, 1.12), t0=0.45)
    if not help5:
        end = p.paced('O2', tp, CURL_R, at=S5, v_in=3.6, v_out=4.4, a_dn=7.0, name='curl', tag='curls tight around the screen')
        p.mark('cut', tp)
        tcur = [w[0] for w in p.m['O2'].wp if w[0] > tp and w[2] > 4.1][0]
        p.mark('curl', tcur)
        tc = p.catch_on_run('O2', tcur, FIN_R, 2.4)
        c = p.lead_pass('O1', 'O2', tc, style='chest', mark='p_curl')
        p.layup('O2', c, finish=FIN_R, v_gather=3.4)
        # the screeners' defenders: X5 stays attached to O5 (sealed), X4 helps late at the rim
        p.lmove('X5', tcur - 0.3, [(2.35, 3.2)], 'adjust', tag='sealed by his screener')
        p.lmove('X4', c + 0.15, [(1.4, 2.25)], 'shuffle', tag='late help')
        ct = p.chase('X2', 'O2', 0.0, c + 2.4, stances=[(0.0, 'deny'), (tp + 0.05, 'chase'), (tcur + 0.35, 'trail')], lag=0.16, crumb=0.18,
                     screens={'O4': 0.5, 'O5': 0.65}, vmax=6.3)
        first = min(ct.items(), key=lambda kv: kv[1]) if ct else ('O5', None)
        p.offscreen(first[0], 'X2', first[1], t_set=tp - 0.3, label='double')
        p.claim(type='open', player='O2', at='p_curl_c', min=1.0, says='curl: the chaser is stuck behind two bodies')
        return reg(p)
    # secondary: X5 steps in to stop the curl
    route = CURL_R[:7] + [(2.45, 4.1), (1.5, 3.3), (0.45, 2.55), (-0.55, 2.2)]
    end = p.paced('O2', tp, route, at=S5, v_in=3.6, v_out=5.0, a_dn=6.0, name='curl, stopped', tag='curl is taken away, keeps going')
    p.mark('cut', tp)
    tcur = [w[0] for w in p.m['O2'].wp if w[0] > tp and w[2] > 4.1][0]
    p.mark('curl', tcur)
    p.lmove('X5', tcur - 0.95, [(2.4, 5.25)], 'shuffle', tag='steps in to stop the curl')
    p.mark('help', tcur - 0.95)
    pop = (3.7, 6.0)
    p.lmove('O5', tcur + 0.7, [(3.85, 4.6), pop], 'jog', tag='screener pops out')
    p.mark('pop', tcur + 0.7)
    tc = p.m['O5'].t
    c = pass_to(p, 'O5', pop, tc, 'O1')
    p.lmove('X5', c - 0.2, [toward(pop, p.m['X5'].pos, 1.6)], 'closeout', tag='late recovery')
    p.shot('O5', r3(c + 0.45), three=False)
    ct = p.chase('X2', 'O2', 0.0, end + 1.0, stances=[(0.0, 'deny'), (tp + 0.05, 'chase'), (tcur + 0.6, ('help', (0.9, 3.5)))],
                 lag=0.16, crumb=0.18, screens={'O4': 0.45, 'O5': 0.4}, vmax=6.3)
    first = min(ct.items(), key=lambda kv: kv[1]) if ct else ('O5', None)
    p.offscreen(first[0], 'X2', first[1], t_set=tp - 0.3, t_off=min(first[1] + 0.5, tcur + 0.4) if first[1] else None, label='double')
    p.claim(type='open', player='O5', at='shot', min=1.4, says='his defender helped on the curl: the screener is open')
    return reg(p)


def toward(a, b, d):
    """the point d metres from a toward b"""
    L = math.dist(a, b) or 1.0
    return (r3(a[0] + (b[0] - a[0]) / L * d), r3(a[1] + (b[1] - a[1]) / L * d))


def pass_to(p, who, spot, arrive, passer, style='chest'):
    from playkit import flight
    a = p.pos(passer, arrive)
    fl = flight(style, math.dist(a, spot))
    rel = r3(arrive - fl)
    p.hold_to(rel)
    return p.pass_(passer, who, rel, style=style, fl=fl, mark='p_' + who.lower())


# =================================================================================================== FADE (ch 9)
FADE_D = {'X3': (-2.35, 3.75)}


def fade(pid, title, predetermined=False):
    """single side. X2 anticipates the curl: he takes the shortcut inside the screen (lane side) to sit in the curl lane.
    O2 reads it, fades away to the corner behind the screen; O3 turns and walls X2 off; long overhead pass, feet set, three.
    predetermined=True (MISTAKE): same cheat, but O2 curls anyway, straight into X2: nothing, O1 holds."""
    p = P(pid, title, deff=FADE_D)
    tp = sell(p, (0.85, 1.15))
    cheat = (-1.6, 3.0)
    p.mark('cheat', tp + 0.35)
    if not predetermined:
        route = [(0.0, 1.0), (-1.4, 1.0), (-2.25, 1.15), BELOW_L, (-4.1, 1.3), (-5.5, 1.25), CORNER_L]
        end = p.paced('O2', tp, route, at=S3, v_in=3.4, v_out=5.6, a_dn=7.5, name='fade', tag='fades to the corner')
        p.mark('cut', tp)
        tb = [w[0] for w in p.m['O2'].wp if w[0] > tp and w[1] < BELOW_L[0]][0]
        p.mark('fade', tb)
        # O3 turns and walls X2 off: one step toward the lane once the shooter is past him
        c = pass_to_spot(p, CORNER_L, end, style='overhead', lead_s=0.0)
        ct = p.chase('X2', 'O2', 0.0, c + 0.6, stances=[(0.0, 'deny'), (tp + 0.1, ('help', cheat)), (tb + 0.3, 'chase'),
                                                     (c - 0.35, 'onball')], lag=0.22, vmax=5.8, screens={'O3': 0.45})
        p.offscreen('O3', 'X2', ct.get('O3'), t_set=tp, t_off=c, label='single')
        # the screener turns to wall him off (pivot, feet stay: still a legal screen)
        p.act('O3', {'type': 'face', 'face': 'X2', 'from': r3(tb + 0.1), 'to': r3(c + 0.6)})
        p.shot('O2', r3(c + 0.4), three=True)
        p.claim(type='open', player='O2', at='shot', min=1.4, says='fade: the space is behind the screen')
        return reg(p)
    route = [(0.0, 1.0), (-1.4, 1.0), (-2.25, 1.15), BELOW_L, OUT_L, (-3.85, 3.25), (-3.05, 3.55)]
    end = p.paced('O2', tp, route, at=S3, v_in=3.4, v_out=5.0, a_dn=7.5, name='predetermined curl', tag='curls anyway')
    p.mark('cut', tp)
    p.chase('X2', 'O2', 0.0, end + 1.2, stances=[(0.0, 'deny'), (tp + 0.1, ('help', cheat)), (end - 0.6, 'onball')],
            lag=0.22, vmax=5.8, r_opp=0.8)
    p.screen('O3', 'X2', tp, end, None, kind='offball', hit=False, label='single')
    p.mark('stuck', end)
    p.hold_to(end + 1.4)
    return reg(p, end=end + 1.7)


# =================================================================================================== BACKDOOR (ch 10)
def backdoor(pid, title):
    """single side. X2 locks the top: he goes over the screen early, between the shooter and the ball, taking away the
    wing. O2 comes around the outside of the screen, plants his outside foot and cuts back to the rim under the screener;
    O1 throws it over the top; catch, two steps, layup. X3 is sealed by O3 and helps late."""
    p = P(pid, title, deff={'X3': (-2.05, 2.95)})
    tp = sell(p, (0.8, 1.15))
    lock = (-3.45, 3.45)
    route = [(0.0, 1.0), (-1.4, 1.0), (-2.25, 1.15), (-3.0, 1.42), (-3.85, 2.3)]
    t_out = p.paced('O2', tp, route, at=S3, v_in=3.4, v_out=3.8, a_dn=6.5, name='toward the screen', tag='reads the top-lock')
    p.mark('cut', tp)
    tpl = p.plant('O2', t_out, 0.18)
    p.mark('plant', tpl - 0.1)
    back = [(-3.6, 1.45), (-2.55, 0.95), (-1.35, 1.05), (-0.5, 1.4)]
    p.paced('O2', tpl, back, at=None, v_in=5.4, v_out=5.4, a_up=6.0, name='backdoor', tag='back to the rim')
    p.mark('back', tpl)
    fin = (-0.5, 1.4)
    tc = p.catch_on_run('O2', tpl, fin, 2.3)
    # V2 (C-027-1): over the top of the lock, not a lob: arc 3.4 m (was 3.9 -> rendered 4.26 m; 3.0-3.2 m drop through X3's hands at 2.07 m, audited INTERCEPT); same catch time, later release
    fl = r3(capped('overhead', math.dist(p.pos('O1', tc - 0.8), fin), arc=3.4))
    rel = r3(tc - fl)
    p.hold_to(rel)
    c = p.pass_('O1', 'O2', rel, style='overhead', fl=fl, lead=True, mark='p_bd', arc=3.4)
    p.chase('X2', 'O2', 0.0, c + 0.8, stances=[(0.0, 'deny'), (tp + 0.2, ('help', lock)), (tpl + 0.45, 'chase')],
            lag=0.5, vmax=4.8, r_opp=0.8)
    p.screen('O3', 'X2', tp, tpl, None, kind='offball', hit=False, label='single')
    p.layup('O2', c, finish=fin)
    p.lmove('X3', c + 0.1, [(-1.6, 2.6)], 'shuffle', tag='late help')
    p.claim(type='open', player='O2', at='p_bd_c', min=1.2, says='top-lock: he gave up the basket')
    return reg(p)


# =================================================================================================== SWITCH -> MISMATCH (ch 11)
def switch(pid, title):
    """double side. X2 is caught on the wall; X5 (the big) switches onto the shooter as he pops; X2 takes O5, who clears
    to the right corner. O2 catches against the slower big: rip, drive past his top shoulder to the middle, layup; X4
    helps late."""
    p = P(pid, title, roles={'X5': 'Big: switches onto the shooter'})
    tp = sell(p, (-0.3, 1.12), t0=0.45)
    route = [(1.3, 1.0), (2.2, 1.12), BELOW_R, OUT4_R, OUT5_R, UP_R, (4.95, 5.25), WING_R]
    end = p.paced('O2', tp, route, at=S5, a_dn=7.5, name='straight cut (double)', tag='pops to the wing')
    p.mark('cut', tp)
    t5 = [w[0] for w in p.m['O2'].wp if w[0] > tp and w[2] > 3.0][0]
    ts = r3(t5 - 0.2)
    p.guard('X5', 'O2', ts)
    p.guard('X2', 'O5', ts)
    p.mark('switch', ts)
    # O5 clears to the right corner (X2 goes with him); X5 jumps out to the shooter over the top of O5
    p.lmove('O5', t5 + 0.45, [(3.8, 2.75), (4.45, 1.95), (5.6, 1.45), CORNER_R], 'jog', tag='clears to the corner')
    X5_FRONT = (4.45, 5.75)
    p.lmove('X5', ts, [(2.7, 4.45), (3.7, 5.2), X5_FRONT], 'run', tag='switches onto the shooter')
    c = pass_to_spot(p, WING_R, end, lead_s=0.0)
    p.mark('mismatch', c)
    T = r3(c + 0.6)
    p.hold_to(T)
    dend = p.dribble('O2', T, T + 2.3, [(3.7, 5.9), (2.3, 4.55), (1.15, 3.35), (0.7, 2.8)], 'run', mark='drive')
    p.layup('O2', dend, finish=(0.3, 2.0))
    p.lmove('X4', dend + 0.1, [(1.35, 2.3)], 'shuffle', tag='late help')
    p.chase('X5', 'O2', T + 0.2, dend + 1.4, stances=[(T + 0.2, 'trail')], lag=0.46, vmax=5.2, amax=7.5)
    ct = p.chase('X2', 'O2', 0.0, ts + 0.3, stances=[(0.0, 'deny'), (tp + 0.1, 'chase')], lag=0.2, screens={'O4': 0.8}, vmax=5.6)
    p.offscreen('O4', 'X2', ct.get('O4'), t_set=tp - 0.3, t_off=min(t5 + 0.4, (ct.get('O4') or t5) + 0.5), label='double')
    p.chase('X2', 'O5', ts + 0.3, p.m['O5'].t + 0.6, stances=[(ts + 0.3, 'straight')], lag=0.25, vmax=5.0)
    p.claim(type='open', player='O2', at='gather', min=0.9, says='mismatch: the big cannot stay in front')
    return reg(p)


# =================================================================================================== EXTRA PASS / FORCE (ch 12 #6)
def two_on_shooter(pid, title, force):
    """double side. X2 fights over the screens and X5 shows out on the pop: two defenders on the catch.
    force=True (MISTAKE): O2 shoots over both: contested, miss. force=False (THE RIGHT WAY): O5's defender left him:
    O5 short-rolls into the space, one extra pass over the top, open shot."""
    p = P(pid, title)
    tp = sell(p, (-0.3, 1.12), t0=0.45)
    route = [(1.3, 1.0), (2.2, 1.12), BELOW_R, OUT4_R, OUT5_R, UP_R, (4.95, 5.25), WING_R]
    end = p.paced('O2', tp, route, at=S5, a_dn=7.5, name='straight cut (double)', tag='pops to the wing')
    p.mark('cut', tp)
    t5 = [w[0] for w in p.m['O2'].wp if w[0] > tp and w[2] > 3.0][0]
    p.lmove('X5', t5 - 0.1, [(2.65, 4.6), (3.55, 5.4), (4.2, 5.75)], 'run', tag='shows out on the shooter')
    p.mark('show', t5 - 0.1)
    p.guard('X5', 'O2', r3(t5 - 0.1))      # two on the shooter (show / double)
    c = pass_to_spot(p, WING_R, end, lead_s=0.0)
    if force:
        p.miss('O2', r3(c + 0.45), three=True)
        p.mark('forced', c + 0.45)
    else:
        roll = (1.85, 4.95)
        p.lmove('O5', t5 + 0.45, [(2.6, 4.05), roll], 'jog', tag='short roll into the space')
        p.mark('roll', t5 + 0.45)
        rel = r3(max(c + 0.7, p.m['O5'].t - 0.05))
        p.hold_to(rel)
        c2 = p.pass_('O2', 'O5', rel, style='overhead', fl=0.52, arc=2.9, mark='p_extra', min_hold=0.6)
        p.guard('X5', 'O5', r3(c2 - 0.25))
        p.lmove('X5', c2 - 0.25, [toward(roll, p.m['X5'].pos, 1.7)], 'closeout', tag='too late')
        p.shot('O5', r3(c2 + 0.45), three=False)
        p.claim(type='open', player='O5', at='shot', min=1.4, says='the extra pass: his defender left him')
    ct = p.chase('X2', 'O2', 0.0, end + 1.4, stances=[(0.0, 'deny'), (tp + 0.1, 'chase'), (end - 0.2, 'onball')],
                 lag=0.18, crumb=0.18, screens={'O4': 0.3}, vmax=6.0)
    p.offscreen('O4', 'X2', ct.get('O4'), t_set=tp - 0.3, label='double')
    return reg(p)


# =================================================================================================== MISTAKES (ch 12)
def angle(pid, title):
    """MISTAKE poor screen angle: O3 stands flat, facing the ball, a step too high: his body is not in X2's path. X2 slides
    through underneath without contact and stays attached; no catch."""
    S3B = (-3.2, 2.95)
    al = dict(FLOPPY, off=dict(FLOPPY['off'], O3=S3B))
    p = P(pid, title, align=al, deff={'X3': (-2.3, 3.55)})
    tp = sell(p, (0.85, 1.15))
    route = [(0.0, 1.0), (-1.4, 1.0), (-2.4, 1.2), (-3.4, 1.75), (-4.25, 2.7), UP_L, (-4.95, 5.0), WING_L]
    end = p.paced('O2', tp, route, at=S3B, name='cut off a flat screen', tag='the screen hits nobody')
    p.mark('cut', tp)
    p.act('O3', {'type': 'face', 'face': 'O1', 'from': 0.0, 'to': r3(end)})
    p.chase('X2', 'O2', 0.0, end + 1.4, stances=[(0.0, 'deny'), (tp + 0.1, 'chase'), (end - 0.5, 'deny')], lag=0.18, crumb=0.2,
            vmax=6.0, screens={})
    p.screen('O3', 'X2', tp, end, None, kind='offball', hit=False, label='single')
    p.mark('covered', end)
    p.hold_to(end + 1.4)
    return reg(p, end=end + 1.7)


def far(pid, title):
    """MISTAKE cutting too far from the screener: O2 swings 2 m wide of O3; X2 goes through the gap between them, no
    contact, and is on him at the wing; no catch."""
    p = P(pid, title)
    tp = sell(p, (0.85, 1.15))
    route = [(0.0, 0.95), (-1.6, 0.8), (-3.1, 0.6), (-4.6, 0.95), (-5.6, 2.4), (-5.6, 4.4), WING_L]
    end = p.paced('O2', tp, route, at=(-3.1, 0.6), name='wide cut', tag='too far from the screener')
    p.mark('cut', tp)
    gap = (-3.55, 1.95)
    p.chase('X2', 'O2', 0.0, end + 1.4, stances=[(0.0, 'deny'), (tp + 0.1, 'trail'), (tp + 0.9, ('help', gap)),
                                                 (tp + 1.3, 'trail'), (end - 0.5, 'deny')], lag=0.2, vmax=6.0, screens={})
    p.screen('O3', 'X2', tp, end, None, kind='offball', hit=False, label='single')
    p.mark('gap', tp + 0.9)
    p.mark('covered', end)
    p.hold_to(end + 1.4)
    return reg(p, end=end + 1.7)


def orient(pid, title):
    """MISTAKE poor body orientation: O2 pops off the double but keeps drifting toward the sideline and catches with his
    shoulders to the sideline; he needs a step and a turn, and X2 arrives: no shot."""
    p = P(pid, title)
    p.shot_ready = False
    tp = sell(p, (-0.3, 1.12), t0=0.45)
    route = [(1.3, 1.0), (2.2, 1.12), BELOW_R, OUT4_R, OUT5_R, UP_R, (5.3, 5.35), (6.15, 5.6)]
    end = p.paced('O2', tp, route, at=S5, a_dn=5.0, name='drifting catch', tag='catches drifting to the sideline')
    p.mark('cut', tp)
    ct = p.chase('X2', 'O2', 0.0, end + 1.8, stances=[(0.0, 'deny'), (tp + 0.1, 'chase'), (end - 0.4, 'onball')],
                 lag=0.2, screens={'O4': 0.8, 'O5': 0.6}, vmax=5.6)
    first = min(ct.items(), key=lambda kv: kv[1]) if ct else ('O4', None)
    p.offscreen(first[0], 'X2', first[1], t_set=tp - 0.3, label='double')
    tcatch = [w[0] for w in p.m['O2'].wp if w[0] > tp and w[2] > 5.2][0]
    c = pass_to(p, 'O2', p.pos('O2', tcatch), tcatch, 'O1')
    p.act('O2', {'type': 'face', 'face': 'O1', 'from': r3(c - 0.3), 'to': r3(end + 0.35)})
    p.mark('drift', c)
    p.act('O2', {'type': 'face', 'face': 'rim', 'from': r3(end + 0.35), 'to': r3(end + 1.8)})
    p.mark('closed', end + 0.6)
    p.hold_to(end + 1.8)
    return reg(p, end=end + 2.0)


def build():
    single('e2al27-single', 'E2AL-027 single-screen side: straight cut, catch and shoot')
    double('e2al27-double', 'E2AL-027 double-screen side: screeners set, straight cut, catch and shoot')
    curl('e2al27-curl', 'E2AL-027 curl: the defender chases, curl tight to the rim')
    fade('e2al27-fade', 'E2AL-027 fade: the defender cheats the curl, fade to the corner')
    backdoor('e2al27-bd', 'E2AL-027 backdoor: the defender locks the top, back to the rim')
    switch('e2al27-switch', 'E2AL-027 secondary: the defense switches, attack the big off the dribble')
    curl('e2al27-pop', 'E2AL-027 secondary: the screener\'s defender stops the curl, the screener pops', help5=True)
    double('e2al27-m-early', 'E2AL-027 mistake: leaving before the screen is set', early=True)
    angle('e2al27-m-angle', 'E2AL-027 mistake: poor screen angle, the defender slides through')
    far('e2al27-m-far', 'E2AL-027 mistake: cutting too far from the screener')
    fade('e2al27-m-predet', 'E2AL-027 mistake: predetermined curl into a cheating defender', predetermined=True)
    orient('e2al27-m-orient', 'E2AL-027 mistake: catching with poor body orientation')
    two_on_shooter('e2al27-m-force', 'E2AL-027 mistake: forcing a contested shot', force=True)
    two_on_shooter('e2al27-extra', 'E2AL-027 the right way: the extra pass to the open screener', force=False)
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    return ALL


if __name__ == '__main__':
    b = build()
    print(len(b), 'plays:', ', '.join(f"{k} {v['duration']:.1f}s" for k, v in b.items()))
