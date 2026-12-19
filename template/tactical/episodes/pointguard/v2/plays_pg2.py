#!/usr/bin/env python3
"""E2A BASKETBALL - MASTER YOUR POSITION · EP01 THE POINT GUARD · V002 (owner Master Prompt V002, 19 Dec 2026).

V002 = the V001 teaching plays REBUILT for legal ball handling (owner priority 0, FIBA art. 24 dribble / 25 travelling /
33.7 screening), plus the new V002 plays. V001 files (../plays_pg.py, tactical/plays/pg-*.json) are NOT touched: this file
imports the V001 play builders and writes tactical/plays/pg2-*.json.
What changed for EVERY play (playkit.ball_rules, the shared E2A ball-handling rules of the Learn series):
  - secure_catches     nobody dribbles on the catch frame (two hands, chest pocket, then the first bounce)
  - auto_hands/cross   the dribbling hand away from the defender, crossovers (a real floor bounce) where he changes side
  - merge_dribbles     no pick-up + re-dribble (V001 pg-onball REDRIB)
  - no_catch_carry     a moving catch may only cover a legal gather, otherwise secure catch + dribble
  - pullup_gather      a shot off the dribble has a real two-hand gather before the release
  - no_carry           a picked-up dribble may only cover a legal gather (2 steps)
  - dribbleGuard       the v33 catch/pass "pocket" arm keys can no longer override a live dribble (V001 pg-break: the
                       point guard ran 11 m with the ball in the pocket, ZERO floor contacts = the owner's carry)
Plus per-play geometry fixes found by learn/tools/ball_state_audit33.mts (V001 COLLIDE O1/X1 at the pick-up of the ball).
New plays:
  pg2-hook    catch at the top -> face-up -> first dribble -> live dribble (right hand, crossover to the left) while he SCANS:
              X1 contains, X3/X4 in help, shooters spaced. The video starts at the first dribble; the last shot of the video
              is the catch / face-up / first dribble of this same play (visual loop, owner V002 §loop)
  pg2-qa      ANIMATION QA (owner V002): right-hand dribble, crossover to the left, change of pace, pass, catch, shot
  pg2-pay     MAKE EVERYONE BETTER: 1 drives the middle and draws two (X1 + X4), kick to 4 at the left 45, X3 flies out of
              the corner, extra pass 4 -> 3, corner three
  python3 tactical/episodes/pointguard/v2/plays_pg2.py
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PGDIR = os.path.dirname(HERE)
sys.path.insert(0, PGDIR)
sys.path.insert(0, os.path.join(PGDIR, '..', '..', '..', 'learn', 'lib'))
import plays_pg as V1  # noqa: E402
from plays_pg import PGPlay, FCPG, flow, ROLES, DROLES, KIT, OFF, DEFS  # noqa: E402
from playkit import r3, ball_rules, merge_dribbles  # noqa: E402
from helpkit import smooth_tracks  # noqa: E402

PLAYS = os.path.join(PGDIR, '..', '..', 'plays')
ALL = {}
HANDS = {}           # pid -> list of (hold index predicate, hand, cross) explicit dribble hands (handSet: ball_rules keeps them)


def reg2(p, end=None, taught=(), branch=None, keep=(), kit=KIT, roles=None, hands=None, rules=True):
    """V001 reg() + the V002 ball rules; writes pg2-*.json"""
    V1.ROLES_NOW = roles or ROLES
    p.pid = p.pid.replace('pg-', 'pg2-') if p.pid.startswith('pg-') else p.pid
    p.finish(end=end)
    d = p.to_dict()
    d['id'] = p.pid
    d['learnMeta']['taught'] = list(taught)
    B = []
    for e in d['ball']:
        if e['type'] == 'hold' and e['to'] - e['from'] < 0.005:
            continue
        if B and e['type'] == 'hold' and B[-1]['type'] == 'hold' and B[-1]['player'] == e['player'] and \
                bool(B[-1].get('dribble')) == bool(e.get('dribble')) and abs(B[-1]['to'] - e['from']) < 0.005:
            B[-1]['to'] = e['to']
            continue
        B.append(e)
    d['ball'] = B
    smooth_tracks(d, keep=keep)
    if hands:
        # explicit hands (skills / QA): {player: (start_hand, [crossover times])} on that player's dribbles
        for e in d['ball']:
            if e['type'] == 'hold' and e.get('dribble') and e['player'] in hands:
                h0, cross = hands[e['player']]
                e['hand'] = h0 * (-1) ** sum(1 for c in cross if c <= e['from'] + 0.2)
                cs = [c for c in cross if e['from'] + 0.2 < c < e['to'] - 0.2]
                if cs:
                    e['cross'] = cs
                e['handSet'] = True
    if rules:
        ball_rules(d)
        merge_dribbles(d, gap=0.6)     # V002: a held pause < 0.6 s between two dribbles of the same player = ONE live dribble
        no_redribble(d)
    d['v33crossFwd'] = 0.16             # crossover bounces in front of the thighs (engine opt-in, 2026-12-19)
    d['v33pivotRate'] = True
    d['v33faceUp'] = True
    d['v33legs'] = True
    d['v33dribbleVar'] = True
    d['kitSet'] = kit
    d['pgRoles'] = V1.ROLES_NOW
    if branch:
        d['branch'] = branch
    ALL[p.pid] = {'title': p.title, 'duration': d.get('duration', p.END), 'marks': p.marks, 'calls': p.calls, 'screens': p.screens,
                  'court': d.get('court', 'half')}
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    return p


V1.reg = reg2


def no_redribble(d):
    """FIBA art. 24.1.3 guard: a player who ended a dribble may not dribble again until he has lost control (pass, shot, or
    the ball touched by another player). Raises if a play still contains dribble -> held -> dribble by the same player."""
    last = {}
    for e in d['ball']:
        if e['type'] in ('pass', 'shot', 'layup'):
            last.pop(e.get('from', e.get('player')), None)
            continue
        if e['type'] != 'hold':
            continue
        pl = e['player']
        if e.get('dribble'):
            assert last.get(pl) != 'ended', ('DOUBLE DRIBBLE', d['id'], pl, e['from'])
            last[pl] = 'live'
        elif last.get(pl) == 'live':
            last[pl] = 'ended'


# ------------------------------------------------------------------------------------------ fixed shared PnR start
def pnr_shared(pid, title):
    """V001 pnr_shared with X1 picking the ball up EARLIER and deeper (V001: X1 retreated through the ball handler's path,
    feet 0.27 m apart at 0.9-1.0 s = bodies through each other). Same alignment, same screen, same timing of 5."""
    p = PGPlay(pid, title)
    dfs = dict(DEFS)
    dfs['X1'] = (0.45, 11.55)
    p.start(dict(OFF), dfs, ball='O1')
    e1, v1 = flow(p, 'O1', 0.0, [(0.1, 11.9), (-0.6, 10.4), V1.TOPP], v0=2.0, vmax=2.4, v_end=0.7, acc=3.0, dec=2.2)
    p.mark('SCAN', 0.0)
    p.mark('TOP', e1)
    e2, _ = flow(p, 'O1', e1, [(-1.35, 9.6)], v0=v1, vmax=0.9, v_end=0.0, acc=2.0, dec=2.0)
    p.mark('ORGANIZE', e1)
    p.mark('THREAT_LEFT', r3(e2 - 0.3))
    flow(p, 'X1', 0.0, [(0.15, 10.4), (-0.75, 8.45), (-1.15, 8.45)], v0=1.6, vmax=2.3, v_end=0.0, acc=3.0, dec=2.6, hold_ball=False)
    p.act('X1', {'from': r3(e1 - 0.2), 'to': r3(e2 + 0.6), 'type': 'stance', 'face': 'O1', 'width': 1.05, 'dip': 0.12})
    p.move('O4', 0.5, [(-5.35, 7.25)], 'adjust', tag='lifts to keep the 45 spacing')
    p.move('X4', 0.8, [(-3.95, 6.35)], 'adjust', tag='one pass away, half a step to the ball')
    p.move('O2', 1.2, [(6.8, 1.2)], 'adjust', tag='corner, ready')
    p.move('O3', 1.0, [(-6.85, 1.15)], 'adjust', tag='weak-side corner, ready')
    p.move('X3', 1.3, [(-4.95, 2.65)], 'adjust', tag='weak side: sinks toward the paint (help position)')
    p.move('X2', 1.3, [(5.55, 2.2)], 'adjust', tag='strong side, closer to his man')
    e5, _ = flow(p, 'O5', 1.0, [(0.55, 6.7), (0.05, 8.1), V1.S], v0=0.0, vmax=3.2, v_end=0.0, acc=4.5, dec=4.2, hold_ball=False)
    t_set = r3(e5 + 0.05)
    p.mark('SCREEN_SET', t_set)
    flow(p, 'X5', 1.15, [(0.35, 5.6), (0.15, 6.75)], v0=0.0, vmax=2.6, v_end=0.0, acc=4.0, dec=4.0, hold_ball=False)
    if t_set > e2 + 0.02:
        p.ball.append({'type': 'hold', 'player': 'O1', 'from': r3(p.tb), 'to': t_set, 'dribble': True})
        p.dribbles.append(('O1', r3(p.tb), t_set))
        p.tb = t_set
        p.m['O1'].hold(t_set)
    return p, max(e2, t_set)


V1.pnr_shared = pnr_shared


# ------------------------------------------------------------------------------------------ new plays
HOOK_OFF = {'O1': (-0.6, 12.6), 'O2': (6.85, 1.3), 'O3': (-6.85, 1.3), 'O4': (-4.3, 10.6), 'O5': (2.6, 5.9)}
HOOK_DEF = {'X1': (-0.25, 10.4), 'X2': (5.6, 2.2), 'X3': (-4.6, 3.0), 'X4': (-3.3, 8.6), 'X5': (1.6, 4.9)}


def hook():
    """catch at the top, face-up, first dribble (loop shot), then a live dribble with the head up: right hand, a crossover
    to the left, X1 containing; the defence shows its help (X3 / X4 sink), the shooters are spaced (scan)"""
    p = PGPlay('pg2-hook', 'Hook + scan: catch, face-up, first dribble; live dribble, head up, X1 contains')
    p.start(dict(HOOK_OFF), dict(HOOK_DEF), ball='O4')
    c = p.pass_('O4', 'O1', 0.25, style='chest', mark='entry', min_hold=0.2)
    p.mark('CATCH', c)
    p.act('O1', {'from': 0.0, 'to': r3(c + 0.1), 'type': 'catchReady', 'face': 'O4'})
    p.act('O1', {'from': r3(c + 0.1), 'to': r3(c + 0.6), 'type': 'face', 'face': 'rim'})      # face-up (pivot on the left foot)
    p.mark('FACE_UP', r3(c + 0.1))
    t_d = r3(c + 0.62)
    p.mark('FIRST_DRIBBLE', t_d)
    # live dribble, right hand, slow probe to the right with the head up (SCAN), crossover back to the left, probe left
    e1, v1 = flow(p, 'O1', t_d, [(0.2, 12.1), (1.2, 11.3)], v0=0.0, vmax=1.8, v_end=0.4, acc=2.5, dec=2.5)
    p.mark('PROBE_RIGHT', t_d)
    e2, v2 = flow(p, 'O1', e1, [(1.25, 11.0), (0.4, 10.85), (-0.6, 11.05)], v0=v1, vmax=1.6, v_end=0.0, acc=2.5, dec=2.2)
    p.mark('CROSSOVER', r3(e1 + 0.1))
    e3, _ = flow(p, 'O1', e2, [(-1.1, 10.7), (-0.9, 10.2)], v0=0.0, vmax=1.2, v_end=0.0, acc=2.0, dec=2.0)
    # the dribble stays ALIVE in place to the end of the play (he is scanning: never picks it up, so no re-dribble)
    t_end = r3(e3 + 2.6)
    p.ball.append({'type': 'hold', 'player': 'O1', 'from': r3(p.tb), 'to': t_end, 'dribble': True})
    p.dribbles.append(('O1', r3(p.tb), t_end))
    p.tb = t_end
    p.m['O1'].hold(t_end)
    # X1 in his stance between 1 and the rim, mirroring (about 1.2 m)
    p.act('X1', {'from': 0.0, 'to': 30.0, 'type': 'stance', 'face': 'O1', 'width': 1.08, 'dip': 0.12})
    flow(p, 'X1', r3(t_d + 0.15), [(0.4, 10.15), (1.1, 9.95)], v0=0.0, vmax=1.9, v_end=0.0, acc=3.0, dec=3.0, hold_ball=False)
    flow(p, 'X1', r3(e1 + 0.3), [(0.3, 9.7), (-0.55, 9.75)], v0=0.0, vmax=1.8, v_end=0.0, acc=3.0, dec=3.0, hold_ball=False)
    flow(p, 'X1', r3(e2 + 0.5), [(-0.75, 9.4), (-0.5, 9.1)], v0=0.0, vmax=1.2, v_end=0.0, acc=2.5, dec=2.5, hold_ball=False)
    # 4 clears to the left 45 after the entry pass, the rest fill the PnR alignment (purposeful, no statues)
    p.move('O4', r3(0.25 + 0.5), [(-4.9, 8.8), (-5.2, 7.0)], 'jog', tag='entry pass, then back to the left 45')
    p.move('X4', r3(0.9), [(-3.7, 6.8), (-3.4, 6.2)], 'adjust', tag='HELP: sinks to the gap (one pass away)')
    p.move('O5', 1.0, [(1.6, 6.6), (0.75, 6.0)], 'jog', tag='big to the high post')
    p.move('X5', 1.1, [(0.6, 4.9)], 'adjust', tag='protects the paint')
    p.move('X3', 1.6, [(-3.6, 3.3)], 'adjust', dur=1.5, tag='HELP: weak-side corner defender sinks into the lane')
    p.move('X2', 1.8, [(4.9, 2.6)], 'adjust', tag='half a step off his man')
    p.move('O2', 2.4, [(6.9, 1.15)], 'adjust', tag='corner spacing')
    p.move('O3', 2.6, [(-6.9, 1.15)], 'adjust', tag='corner spacing')
    p.mark('END_SCAN', r3(e3 + 1.0))
    return reg2(p, end=t_end, branch='SCAN', keep=('O1', 'X1'),
                hands={'O1': (1, [r3(e1 + 0.1)])},
                taught=[{'x': 'X1', 't0': 0.0, 't1': 30.0, 'why': 'contains the ball'}, {'x': 'X3', 't0': 1.6, 't1': 30.0, 'why': 'help'},
                        {'x': 'X4', 't0': 0.9, 't1': 30.0, 'why': 'help (gap)'}],
                roles={**ROLES, 'O4': 'Left 45 (entry pass)', 'O5': 'Big (high post)'})


def qa():
    """ANIMATION QA: right-hand dribble going right, crossover to the left hand, hesitation (change of pace) and burst left,
    pass to 4 on the left wing, 4 catches (two hands), sets his feet and shoots"""
    off = {'O1': (1.4, 10.2), 'O2': (6.85, 1.3), 'O3': (-6.85, 1.3), 'O4': (-5.2, 7.2), 'O5': (5.2, 6.9)}
    dfs = {'X1': (1.35, 9.05), 'X2': (5.75, 2.05), 'X3': (-5.2, 2.4), 'X4': (-3.6, 6.4), 'X5': (4.0, 5.9)}
    p = PGPlay('pg2-qa', 'ANIMATION QA: right hand, crossover left, change of pace, pass, catch, shot')
    p.start(off, dfs, ball='O1')
    e1, v1 = flow(p, 'O1', 0.0, [(2.2, 9.95), (2.9, 9.55)], v0=1.0, vmax=2.6, v_end=0.4, acc=3.5, dec=4.5)
    p.mark('RIGHT_HAND', 0.0)
    flow(p, 'X1', 0.15, [(2.1, 8.85), (2.75, 8.55)], v0=0.8, vmax=2.5, v_end=0.0, acc=4.0, dec=4.5, hold_ball=False)
    e2, v2 = flow(p, 'O1', e1, [(2.5, 9.35), (1.3, 9.3)], v0=v1, vmax=3.2, v_end=1.0, acc=5.0, dec=4.0)
    p.mark('CROSSOVER', r3(e1 + 0.05))
    flow(p, 'X1', r3(e1 + 0.2), [(2.2, 8.35), (1.35, 8.3)], v0=0.0, vmax=3.0, v_end=0.3, acc=5.0, dec=5.0, hold_ball=False)
    e3, v3 = flow(p, 'O1', e2, [(0.95, 9.2)], v0=v2, vmax=1.0, v_end=0.35, acc=3.0, dec=6.0)
    p.mark('HESITATION', e2)
    flow(p, 'X1', r3(p.m['X1'].t), [(1.05, 8.2)], v0=0.3, vmax=0.7, v_end=0.0, acc=3.0, dec=4.0, hold_ball=False)
    p.act('X1', {'from': 0.0, 'to': r3(e3 + 0.3), 'type': 'stance', 'face': 'O1', 'width': 1.0, 'dip': 0.08})
    e4, v4 = flow(p, 'O1', e3, [(0.1, 8.7), (-0.8, 7.7), (-1.2, 7.1)], v0=v3, vmax=4.6, v_end=0.0, acc=7.0, dec=6.5)
    p.mark('BURST', e3)
    flow(p, 'X1', r3(max(e3 + 0.22, p.m['X1'].t)), [(0.2, 7.75), (-0.45, 6.75)], v0=0.0, vmax=4.0, v_end=0.0, acc=6.0, dec=6.0, hold_ball=False)
    # X4 steps in to stop the drive: 4 is open on the wing
    e_x4, _ = flow(p, 'X4', r3(e3 + 0.2), [(-2.6, 6.6), (-1.95, 6.55)], v0=0.0, vmax=3.6, v_end=0.0, acc=5.5, dec=5.5, hold_ball=False)
    p.hold_to(r3(e4 + 0.15))
    c = p.pass_('O1', 'O4', r3(e4 + 0.3), style='chest', mark='kick', min_hold=0.3)
    p.mark('PASS', p.marks['kick'])
    p.mark('CATCH', c)
    p.act('O4', {'from': r3(c - 0.3), 'to': r3(c + 0.45), 'type': 'catchReady', 'face': 'O1'})
    p.move('X4', r3(p.marks['kick'] + 0.25), [(-4.4, 6.85)], 'closeout', tag='late closeout')
    sh = p.shot('O4', r3(c + 0.62), three=True, make=True)
    p.mark('SHOT', sh)
    p.move('O5', 0.6, [(5.4, 7.2)], 'adjust', tag='spacing')
    p.move('X5', 1.2, [(3.4, 5.6)], 'adjust', tag='gap')
    return reg2(p, end=r3(sh + 1.6), branch='QA', keep=('O1', 'X1'),
                hands={'O1': (1, [r3(e1 + 0.05)])},
                taught=[{'x': 'X1', 't0': 0.0, 't1': 30.0, 'why': 'on-ball'}, {'x': 'X4', 't0': 0.0, 't1': 30.0, 'why': 'steps in on the drive'}],
                roles={**ROLES, 'O4': 'Left wing (shooter)', 'O5': 'Right 45 (spacing)'})


PAY_OFF = {'O1': (0.9, 10.3), 'O2': (6.85, 1.3), 'O3': (-6.85, 1.3), 'O4': (-5.3, 6.9), 'O5': (4.9, 6.8)}
PAY_DEF = {'X1': (0.75, 9.15), 'X2': (5.75, 2.05), 'X3': (-5.3, 2.45), 'X4': (-3.9, 6.25), 'X5': (3.8, 5.6)}


def pay():
    """1 drives the middle and draws two (X1 trails on his hip, X4 steps in from the 45), kick to 4 at the left 45, X3 flies
    out of the corner to 4, extra pass to 3 in the corner, three"""
    p = PGPlay('pg2-pay', 'Make everyone better: draw two, kick to 4, extra pass to 3, corner three')
    p.start(dict(PAY_OFF), dict(PAY_DEF), ball='O1')
    p.act('X1', {'from': 0.0, 'to': 1.0, 'type': 'stance', 'face': 'O1', 'width': 1.0, 'dip': 0.1})
    e1, v1 = flow(p, 'O1', 0.1, [(0.2, 9.7), (-0.9, 8.6), (-1.0, 7.1)], v0=0.6, vmax=4.6, v_end=0.0, acc=6.0, dec=6.0)
    p.mark('DRIVE', 0.1)
    flow(p, 'X1', 0.1, [(0.45, 8.6), (0.05, 7.4), (-0.15, 6.7)], v0=0.0, vmax=4.3, v_end=0.0, acc=6.0, dec=6.5, hold_ball=False)
    e4, _ = flow(p, 'X4', 0.55, [(-2.9, 6.3), (-1.65, 6.4)], v0=0.0, vmax=4.0, v_end=0.0, acc=6.0, dec=6.0, hold_ball=False)
    p.mark('DRAWS_TWO', r3(e4))
    p.act('X4', {'from': r3(e4 - 0.05), 'to': r3(e4 + 0.9), 'type': 'stance', 'face': 'O1', 'width': 1.1})
    p.move('O4', 0.7, [(-5.6, 7.4)], 'adjust', tag='lifts: the 45 behind X4')
    p.hold_to(r3(e1 + 0.12))
    c1 = p.pass_('O1', 'O4', r3(e1 + 0.28), style='chest', mark='kick', min_hold=0.25)
    p.mark('KICK', p.marks['kick'])
    t_x3 = r3(p.marks['kick'] + 0.1)
    flow(p, 'X3', t_x3, [(-4.6, 4.4), (-4.65, 6.0)], v0=0.0, vmax=5.4, v_end=0.0, acc=7.0, dec=6.5, hold_ball=False)
    p.act('X3', {'from': r3(c1 + 0.2), 'to': r3(c1 + 1.2), 'type': 'stance', 'face': 'O4', 'width': 1.0})
    p.act('O4', {'from': r3(c1 - 0.3), 'to': r3(c1 + 0.3), 'type': 'catchReady', 'face': 'O1'})
    c2 = p.pass_('O4', 'O3', r3(c1 + 0.45), style='chest', mark='extra', min_hold=0.4)
    p.mark('EXTRA_PASS', p.marks['extra'])
    p.act('O3', {'from': r3(c2 - 0.3), 'to': r3(c2 + 0.5), 'type': 'catchReady', 'face': 'O4'})
    p.move('X3', r3(p.marks['extra'] + 0.2), [(-6.0, 2.6)], 'sprint', vmax=5.0, tag='late recovery')
    p.move('X4', r3(p.marks['kick'] + 0.3), [(-3.2, 5.7)], 'run', tag='rotates back')
    p.move('X1', r3(p.marks['kick'] + 0.25), [(-0.9, 7.6)], 'jog', tag='recovers')
    p.move('O1', r3(p.marks['kick'] + 0.35), [(-1.6, 8.3)], 'jog', tag='replaces')
    p.move('X5', 0.6, [(2.6, 5.0)], 'adjust', tag='gap')
    p.move('X2', 0.8, [(5.3, 2.3)], 'adjust', tag='stays home')
    sh = p.shot('O3', r3(c2 + 0.5), three=True, make=True)
    p.mark('SHOT', sh)
    return reg2(p, end=r3(sh + 1.8), branch='MAKE_EVERYONE_BETTER', keep=('O1',),
                taught=[{'x': 'X4', 't0': 0.0, 't1': 30.0, 'why': 'steps in on the drive (two on the ball)'},
                        {'x': 'X3', 't0': 0.0, 't1': 30.0, 'why': 'flies out to 4, late to the corner'}],
                roles={**ROLES, 'O5': 'Right 45 (spacing)'})


# (V002) gait overrides for V001 builders: an 'adjust' step that the audit caught sliding a planted foot 5 cm/frame
GAIT_FIX = {('pg-iso', 'X4'): ('adjust', {'dur': 1.2})}
_move0 = PGPlay.move


def _move_fix(self, pid, t0, pts, kind='run', *a, **k):
    fx = GAIT_FIX.get((getattr(self, 'pid', None), pid))
    if fx:
        kind, extra = fx if isinstance(fx, tuple) else (fx, {})
        k = {**k, **extra}
    return _move0(self, pid, t0, pts, kind, *a, **k)


PGPlay.move = _move_fix


def step_up2(pid, title, roll_vmax=4.0, roll_vend=2.6):
    """V001 step_up (no roll_stop) with a tunable roll speed: the V002 roller ran 4 m/s into the pocket catch."""
    roll_stop = False
    p, t0 = V1.pnr_shared(pid, title)
    t_c, v, t_hit = V1.over_the_top(p, t0)
    # X5 steps up to the level of the screen and meets 1 at the turn (contain)
    e_up, _ = flow(p, 'X5', r3(t0 + 0.05), [(0.7, 7.95), (1.3, 8.2)], v0=0.0, vmax=3.4, v_end=0.0, acc=6.0, dec=6.0, hold_ball=False)
    p.mark('BIG_STEPS_UP', r3(t0 + 0.05))
    p.act('X5', {'from': r3(e_up - 0.05), 'to': r3(e_up + 1.1), 'type': 'stance', 'face': 'O1', 'width': 1.1, 'dip': 0.1})
    p.guard('X5', 'O1', e_up)
    # 1 slows on the turn, keeps the dribble alive, eyes on the roller
    e_slow, _ = flow(p, 'O1', t_c, [(2.25, 8.95), (2.6, 8.55)], v0=v, vmax=2.6, v_end=0.0, acc=4.0, dec=4.5)
    t_roll = r3(t_hit + 0.35)
    if roll_stop:
        flow(p, 'O5', t_roll, [(0.15, 7.55), (0.45, 5.6), (0.55, 4.45)], v0=0.0, vmax=4.4, v_end=0.0, acc=6.0, dec=4.5, hold_ball=False)
    else:
        flow(p, 'O5', t_roll, [(0.15, 7.55), (0.5, 5.5), (0.6, 3.6), (0.5, 2.4)], v0=0.0, vmax=roll_vmax, v_end=roll_vend, acc=6.0, dec=4.0, hold_ball=False, over=0.3)
    p.mark('ROLL', t_roll)
    # X1 over the top and back in front of 1
    e_x1, _ = flow(p, 'X1', r3(p.m['X1'].t), [(2.15, 9.45), (2.2, 9.25)], v0=3.0, vmax=3.2, v_end=0.0, acc=5.0, dec=5.0, hold_ball=False)
    p.act('X1', {'from': r3(e_x1), 'to': r3(e_x1 + 1.2), 'type': 'stance', 'face': 'O1', 'width': 1.0})
    p.guard('X1', 'O1', e_x1)
    return p, e_slow, t_roll, e_up


def show2():
    """V001 show() with the pocket catch / gather tuned to the V002 roll timing (O5 slid 1.5 m on planted feet in the
    layup gather: the roller now arrives ~0.1 s earlier and faster). Params via env for tuning, defaults = chosen."""
    G = float(os.environ.get('PG2_VG', '2.6')); R = float(os.environ.get('PG2_R', '3.0'))
    p, e_slow, t_roll, e_up = step_up2('pg-show', 'PnR read B: the big steps up -> pocket pass to the roller',
                                       roll_vmax=float(os.environ.get('PG2_RV', '3.2')), roll_vend=float(os.environ.get('PG2_RE', '2.6')))
    fin = (0.45, 1.45)
    tc = next(w[0] for w in p.m['O5'].wp if w[0] > t_roll and math.hypot(w[1] - fin[0], w[2] - fin[1]) <= R)
    c = p.lead_pass('O1', 'O5', tc, style='bounce', mark='pocket')
    p.mark('POCKET_PASS', p.marks['pocket'])
    p.secure_catch = int(os.environ.get('PG2_SC', '1'))
    p.layup('O5', c, finish=fin, v_gather=G)
    p.act('O5', {'type': 'face', 'face': 'rim', 'from': r3(c + 0.05), 'to': r3(p.marks['layup'])})
    p.move('X3', r3(t_roll + 0.4), [(-5.2, 2.5)], 'adjust', tag='stays home on the corner shooter')
    p.move('X2', r3(t_roll + 0.4), [(5.6, 2.15)], 'adjust', tag='stays home')
    p.move('X5', r3(p.marks['pocket'] + 0.15), [(1.0, 5.4)], 'run', tag='turns and chases the roller: too late')
    p.claim(type='open', player='O5', at='pocket_c', min=1.5, says='the big stepped up: the roller is open behind him')
    return V1.reg(p, branch='BIG_STEPS_UP', keep=('O5',),
               taught=[{'x': 'X5', 't0': 0.0, 't1': 30.0, 'why': 'steps up to contain the ball: leaves the roller'},
                       {'x': 'X1', 't0': 0.0, 't1': 30.0, 'why': 'screened: trails over the top'}])


if __name__ == '__main__':
    # V001 builders (rebuilt with the V002 ball rules and the fixed PnR start) + the V002 plays
    ONLY = os.environ.get('PG2_ONLY')
    for f in (V1.drop, show2, V1.help_, V1.brk, V1.iso, V1.onball, hook, qa, pay):
        if ONLY and ONLY not in f.__name__: continue
        f()
    if not ONLY: json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    for k, v in ALL.items():
        print(k, round(v['duration'], 2), {m: round(t, 2) for m, t in v['marks'].items()})
