#!/usr/bin/env python3
"""E2A BASKETBALL - MIAMI ACTION (owner brief 17 Dec 2026 11:47Z). Dribble handoff chained into a ball screen, three reads.

Coach frame (learn/lib/playkit.py): sx = metres to the RIGHT of the basket line seen from half court, y = metres from the
baseline, rim (0, 1.575). Man-to-man, Xn guards On.
  O1 top with the ball . O2 right 45 . O3 right corner . O4 left corner . O5 right elbow (the big)
MIAMI_SHARED (identical in the three reads, game speed):
  O1 dribbles at O2. O2 lifts from the 45 and takes the HANDOFF on the run, shoulder to shoulder with O1 (X2 has to go
  over O1's body). Without a pause O5, who stepped up from the elbow, is ALREADY SET (legal, stationary) one step further:
  O2 turns the corner off O5's shoulder toward the middle and X2 runs into the second screen. O1 opens to the opposite side
  (right wing) for spacing, X1 goes with him (no switch). O3 / O4 hold the corners.
Reads (different, coherent defensive behaviour):
  rim     X5 sits in a deep drop with the roller; O2 turns the corner downhill at full speed, X5 slides over too late;
          X4 stays home on the corner shooter -> layup (ATTACK THE RIM)
  roller  X5 steps up to the level of the screen to contain O2; X2 still trailing; X4 stays home (corner shooter) ->
          O5 rolls into the space behind X5, pocket bounce pass, catch, two steps, layup (HIT THE ROLLER)
  corner  X5 steps up again; this time X4 leaves the left corner to tag the roller in the lane; O2 sees the help and skips
          the ball to O4 in the corner, X4's closeout is late -> corner three (PUNISH THE HELP)
  python3 tactical/episodes/miami/plays_miami.py -> tactical/plays/miami-*.json + miami/plays-index.json
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'learn', 'lib'))
from playkit import r3, flight  # noqa: E402
from helpkit import HelpPlay, chase, smooth_tracks, toward  # noqa: E402
sys.path.insert(0, os.path.join(HERE, '..', 'veer'))
from plays_veer_v2 import flow  # noqa: E402

PLAYS = os.path.join(HERE, '..', '..', 'plays')
ALL = {}
OFF = {'O1': (0.0, 8.9), 'O2': (5.25, 6.55), 'O3': (6.85, 1.3), 'O4': (-6.85, 1.3), 'O5': (2.45, 5.9)}
DEFS = {'X1': (0.1, 7.95), 'X2': (4.5, 6.05), 'X3': (5.95, 2.05), 'X4': (-4.25, 2.45), 'X5': (1.85, 4.95)}
HO = (3.4, 7.35)        # O1's handoff spot (right slot)
RECV = (3.65, 8.3)       # O2 takes the ball here, on the run, brushing O1's top shoulder
S = (2.1, 8.5)           # O5's ball screen: one step further, on X2's chase line
WING = (5.35, 6.35)      # O1 opens to the right wing (opposite side of the attack)
ROLES = {'O1': 'Handoff (top)', 'O2': 'Ball handler (from the 45)', 'O3': 'Right corner', 'O4': 'Left corner', 'O5': 'Screener (big)',
         'X1': 'Guards O1', 'X2': 'Guards O2 (two screens)', 'X3': 'Guards O3', 'X4': 'Guards O4 (weak-side corner)', 'X5': 'Guards O5 (the big)'}


class MiamiPlay(HelpPlay):
    """HelpPlay + mankit-style screen records (validated by validate_man: legal, contact)"""

    def __init__(self, pid, title):
        super().__init__(pid, title, 'TOP')
        self.screens = []
        self.secure_catch = 0.3

    def screen(self, screener, target, t_set, t_off, contact=None, kind='ball', hit=True, label=None, face=None):
        ev = {'screener': screener, 'target': target, 't_set': r3(t_set), 't_off': r3(t_off), 'contact': r3(contact) if contact else None,
              'kind': kind, 'legal': True, 'hit': hit}
        self.screens.append(ev)
        self.act(screener, {'type': 'screen', 'face': face or target, 'from': r3(t_set - 0.06), 'to': r3(t_off)})
        if contact and hit:
            self.act(target, {'type': 'bump', 'from': r3(contact - 0.04), 'to': r3(contact + 0.36)})
        key = label or (kind + 'screen')
        self.marks.setdefault(key, r3(t_set))
        if contact:
            self.marks.setdefault(key + '_hit', r3(contact))
        return ev

    def lead_pass(self, a, b, tc, style='bounce', mark=None, gather=0.3, **kw):
        """pass from a that MEETS b at tc (offball.py logic): a dribbling passer picks the ball up first"""
        pb = self.pos(b, tc)
        rel = tc - 0.7
        fl = 0.5
        for _ in range(3):
            pa = self.pos(a, rel)
            fl = flight(style, math.hypot(pa[0] - pb[0], pa[1] - pb[1]))
            rel = tc - fl
        last = self.ball[-1] if self.ball else None
        floor = self.tb + (gather if last and last.get('dribble') else 0.0)
        rel = r3(max(rel, floor))
        self.hold_to(rel)
        return self.pass_(a, b, rel, style=style, fl=r3(fl), lead=True, mark=mark, **kw)

    def to_dict(self):
        d = super().to_dict()
        d['learnMeta']['screens'] = self.screens
        for p in d['players']:
            p['role'] = ROLES[p['id']]
        d['source'] = 'E2A original teaching play (tactical/episodes/miami/plays_miami.py on learn/lib helpkit/playkit); Miami action, FIBA half court.'
        return d


def reg(p, end=None, taught=(), branch=None, keep=('O2', 'X2', 'O5', 'X5', 'X4')):
    p.finish(end=end)
    d = p.to_dict()
    d['learnMeta']['taught'] = list(taught)
    smooth_tracks(d, keep=keep)
    d['v33pivotRate'] = True
    d['v33faceUp'] = True            # ball handler keeps his chest to the rim on slow steps (003/004 fix)
    d['v33legs'] = True              # E2AL-006 V4 locomotion fix: no falls / sinks / spins
    d['miamiRoles'] = ROLES
    if branch:
        d['branch'] = branch
    ALL[p.pid] = {'title': p.title, 'duration': d.get('duration', p.END), 'marks': p.marks, 'calls': p.calls, 'screens': p.screens}
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    return p


def shared(pid, title):
    """MIAMI_SHARED up to O2 coming off the ball screen. Returns (play, t_off_screen)."""
    p = MiamiPlay(pid, title)
    p.start(dict(OFF), dict(DEFS), ball='O1')
    # O2 lifts from the 45 toward the ball (velocity continuous), reaches the handoff on the run
    t0 = 1.1
    t_ho, v_ho = flow(p, 'O2', t0, [(5.05, 7.2), (4.55, 8.05), RECV], v0=0.0, vmax=4.2, v_end=3.0, acc=5.5, dec=5.0, hold_ball=False)
    # O1 dribbles at him and stops on the handoff spot just before (picks the ball up, hands it off)
    p.dribble('O1', 0.0, r3(t_ho - 0.38), [(1.4, 8.45), (2.6, 8.0), HO], 'jog')
    p.mark('dribble_at', 0.0)
    rel = r3(t_ho - 0.14)
    c = p.pass_('O1', 'O2', rel, style='handoff', fl=0.12, mark='dho')
    p.mark('HANDOFF', rel)
    # X1 follows the dribble on O1's inside hip (between him and the rim), then goes with him to the wing
    p.move('X1', 0.0, [(1.5, 7.7), (2.7, 6.75)], 'shuffle', dur=1.4, tag='follows the dribble, inside (between O1 and the rim)')
    p.move('O1', r3(c + 0.1), [(4.4, 7.0), WING], 'jog', tag='opens to the opposite side (spacing)')
    p.move('X1', r3(c + 0.2), [(4.55, 5.9)], 'run', tag='stays with O1: no switch')
    p.guard('X1', 'O1', r3(c + 0.2))
    # O5 steps up from the elbow and is SET before O2 arrives (legal, stationary)
    e5, _ = flow(p, 'O5', 0.45, [(1.6, 6.75), (1.75, 7.85), S], v0=0.0, vmax=3.4, v_end=0.0, acc=5.0, dec=4.5, hold_ball=False)
    t_set = r3(e5 + 0.05)
    assert t_set < t_ho + 0.1, ('screen must be set before the ball handler arrives', t_set, t_ho)
    # X2 chases O2 up the floor and has to go OVER the handoff (O1's body)
    # O2 continues without a pause: off O5's top shoulder, turns the corner toward the middle
    return p, c, t_ho, v_ho, t_set


def x2_over_screen(p, t_ho, T0=1.12, vmax=3.4):
    """X2 chases O2 up the floor, goes OVER the handoff (above O1 and O2), runs into the second screen (bump on O5) and has to
    go over the top of it too: trailing by the time O2 turns the corner"""
    e1, v = flow(p, 'X2', T0, [(4.95, 7.0), (4.5, 7.95), (3.95, 8.95)], v0=0.0, vmax=vmax, v_end=2.4, acc=3.6, dec=5.0, hold_ball=False)
    p.mark('X2_OVER_HANDOFF', e1)
    e, _ = flow(p, 'X2', e1, [(2.85, 9.1)], v0=v, vmax=v, v_end=0.0, acc=3.0, dec=6.0, hold_ball=False)
    p.mark('X2_HITS_SCREEN', e)
    e2, _ = flow(p, 'X2', r3(e + 0.3), [(2.35, 9.6), (1.4, 9.4)], v0=0.0, vmax=4.6, v_end=3.0, acc=6.0, dec=5.0, hold_ball=False)
    return e, e2


def rim():
    p, c, t_ho, v_ho, t_set = shared('miami-rim', 'Miami action, read 1: defense trailing, X5 in a deep drop -> attack the rim')
    # X5 deep drop with the big (stays near the roll line)
    p.move('X5', 0.75, [(1.0, 5.55)], 'shuffle', tag='deep drop')
    # O2 comes off the screen and turns the corner downhill at full speed
    t_corner, v1 = flow(p, 'O2', t_ho, [(2.55, 9.27), (1.65, 9.27), (0.85, 8.55)], v0=v_ho, vmax=4.4, v_end=4.2, acc=5.5, dec=5.0)
    p.mark('TURN_CORNER', t_corner)
    t_hit, _ = x2_over_screen(p, t_ho)
    p.screen('O5', 'X2', t_set, r3(t_hit + 0.3), contact=t_hit, label='ballscreen')
    p.mark('BALL_SCREEN', t_set)
    # O5 rolls (keeps X5 occupied), O2 attacks the rim: X5 slides over too late
    t_roll = r3(t_hit + 0.35)
    p.move('O5', t_roll, [(1.75, 6.6), (1.6, 3.9)], 'run', tag='rolls: holds the big')
    p.roll('O5', t_roll, r3(t_roll + 1.6)) if hasattr(p, 'roll') else None
    fin = (-0.55, 1.5)
    e_drive, _ = flow(p, 'O2', t_corner, [(0.15, 7.1), (-0.35, 5.2), (-0.55, 3.75)], v0=v1, vmax=5.4, v_end=4.6, acc=6.0, dec=4.0, over=0.25)
    p.mark('drive', t_corner)
    p.layup('O2', e_drive, finish=fin)
    p.move('X5', r3(t_corner + 0.35), [(0.75, 4.6), (-0.05, 3.0)], 'run', tag='slides over: too late')
    p.act('X5', {'from': r3(p.marks['layup'] - 0.35), 'to': r3(p.marks['layup_in'] + 0.2), 'type': 'contest', 'face': 'O2'})
    flow(p, 'X2', r3(p.m['X2'].t), [(0.55, 8.2), (-0.1, 6.4), (-0.45, 4.6)], v0=3.0, vmax=5.4, v_end=0.0, acc=6.0, dec=5.0, hold_ball=False)
    p.move('X4', r3(t_corner + 0.5), [(-3.6, 2.35)], 'adjust', tag='stays home on the corner shooter')
    p.move('X3', r3(t_corner + 0.5), [(5.75, 2.2)], 'adjust', tag='stays home')
    p.claim(type='open', player='O2', at='layup', min=1.0, says='trailing defender, deep drop: open lane to the rim')
    return reg(p, branch='ATTACK_THE_RIM',
               taught=[{'x': 'X2', 't0': 0.5, 't1': 30.0, 'why': 'trails over two screens'},
                       {'x': 'X5', 't0': 0.5, 't1': 30.0, 'why': 'deep drop, too late to contain'}])


def step_up(pid, title, roll_stop=False):
    """shared + X5 steps up to the level of the screen to contain O2; O5 rolls behind him. Returns play and times."""
    p, c, t_ho, v_ho, t_set = shared(pid, title)
    p.move('X5', 0.75, [(1.0, 5.9)], 'shuffle', tag='drop with the big')
    t_corner, v1 = flow(p, 'O2', t_ho, [(2.55, 9.27), (1.65, 9.27), (0.85, 8.6)], v0=v_ho, vmax=4.2, v_end=2.4, acc=5.5, dec=5.0)
    p.mark('TURN_CORNER', t_corner)
    t_hit, _ = x2_over_screen(p, t_ho)
    p.screen('O5', 'X2', t_set, r3(t_hit + 0.3), contact=t_hit, label='ballscreen')
    p.mark('BALL_SCREEN', t_set)
    # X5 steps up and meets O2 as he turns the corner (contain), O2 slows, keeps his dribble alive
    t_up = r3(max(t_ho - 0.15, p.m['X5'].t + 0.02))
    e_up, _ = flow(p, 'X5', t_up, [(1.15, 7.2), (0.55, 7.6)], v0=0.0, vmax=3.6, v_end=0.0, acc=6.5, dec=6.5, hold_ball=False)
    p.mark('BIG_STEPS_UP', t_up)
    p.act('X5', {'from': r3(e_up - 0.05), 'to': r3(e_up + 1.0), 'type': 'stance', 'face': 'O2', 'width': 1.1, 'dip': 0.1})
    p.guard('X5', 'O2', r3(e_up))
    e_slow, _ = flow(p, 'O2', t_corner, [(0.1, 8.75), (-0.65, 8.35)], v0=v1, vmax=2.4, v_end=0.0, acc=4.0, dec=4.5)
    # O5 rolls into the space behind X5
    t_roll = r3(t_hit + 0.3)
    if roll_stop:   # the helper is in his lane: the roller sits down short of him (no charge)
        e_roll, _ = flow(p, 'O5', t_roll, [(1.9, 7.2), (1.45, 5.4), (1.05, 4.35)], v0=0.0, vmax=4.6, v_end=0.0, acc=6.0, dec=4.5, hold_ball=False)
    else:
        e_roll, _ = flow(p, 'O5', t_roll, [(1.9, 7.2), (1.45, 5.4), (0.95, 3.5), (0.65, 2.3)], v0=0.0, vmax=4.0, v_end=2.6, acc=6.0, dec=4.0, hold_ball=False, over=0.3)
    p.mark('ROLL', t_roll)
    # X2 over the top, back to O2
    e_x2, _ = flow(p, 'X2', r3(p.m['X2'].t), [(0.85, 9.2), (0.55, 8.95)], v0=3.0, vmax=3.4, v_end=0.0, acc=5.0, dec=5.0, hold_ball=False)
    p.act('X2', {'from': r3(e_x2), 'to': r3(e_x2 + 1.2), 'type': 'stance', 'face': 'O2', 'width': 1.0})
    return p, e_slow, t_roll, e_up


def roller():
    p, e_slow, t_roll, e_up = step_up('miami-roller', 'Miami action, read 2: the big steps up -> pocket pass to the roller')
    fin = (0.45, 1.45)
    tc = next(w[0] for w in p.m['O5'].wp if w[0] > t_roll and math.hypot(w[1] - fin[0], w[2] - fin[1]) <= 2.55)
    c = p.lead_pass('O2', 'O5', tc, style='bounce', mark='pocket')
    p.mark('POCKET_PASS', p.marks['pocket'])
    p.secure_catch = 0
    p.layup('O5', c, finish=fin, v_gather=2.6)
    p.act('O5', {'type': 'face', 'face': 'rim', 'from': r3(c + 0.05), 'to': r3(p.marks['layup'])})
    p.move('X4', r3(t_roll + 0.4), [(-3.75, 2.3)], 'adjust', tag='stays home on the corner shooter')
    p.move('X3', r3(t_roll + 0.4), [(5.7, 2.25)], 'adjust', tag='stays home')
    p.move('X5', r3(p.marks['pocket'] + 0.15), [(0.9, 5.6)], 'run', tag='turns and chases the roller: too late')
    p.claim(type='open', player='O5', at='pocket_c', min=1.5, says='the big stepped up: the roller is open behind him')
    return reg(p, branch='HIT_THE_ROLLER',
               taught=[{'x': 'X5', 't0': 0.5, 't1': 30.0, 'why': 'steps up to contain the ball: leaves the roller'},
                       {'x': 'X2', 't0': 0.5, 't1': 30.0, 'why': 'trails over two screens'}])


def corner():
    p, e_slow, t_roll, e_up = step_up('miami-corner', 'Miami action, read 3: help from the corner -> find the open shooter', roll_stop=True)
    # X4 leaves the left corner to tag the roller in the lane
    t_tag = r3(t_roll + 0.25)
    e_tag, _ = flow(p, 'X4', t_tag, [(-2.6, 2.9), (-0.55, 3.35)], v0=0.0, vmax=5.0, v_end=0.0, acc=7.0, dec=7.0, hold_ball=False)
    p.mark('HELP_FROM_CORNER', t_tag)
    p.call(r3(t_tag + 0.1), 'X4', 'BALL!')
    p.guard('X4', 'O5', r3(t_tag + 0.4))
    p.act('X4', {'from': r3(e_tag - 0.05), 'to': r3(e_tag + 0.6), 'type': 'stance', 'face': 'O5', 'width': 1.1})
    # O5 stops his roll short of X4 (no charge into the helper)
    rel = r3(max(e_tag + 0.05, e_slow + 0.3))
    c = p.pass_('O2', 'O4', rel, style='overhead', arc=3.3, mark='skip')
    p.mark('SKIP_PASS', rel)
    p.mark('CORNER_CATCH', c)
    p.move('X4', r3(rel + 0.22), [toward((-0.55, 3.35), OFF['O4'], 3.9)], 'sprint', vmax=5.4, tag='closeout: too late')
    p.guard('X4', 'O4', r3(rel + 0.22))
    p.act('O4', {'from': r3(c - 0.3), 'to': r3(c + 0.5), 'type': 'catchReady', 'face': 'O2'})
    p.shot('O4', r3(c + 0.45), three=True, make=True)
    p.move('X3', r3(t_roll + 0.4), [(5.7, 2.25)], 'adjust', tag='stays home')
    p.move('X5', r3(rel + 0.2), [(0.75, 6.2)], 'run', tag='recovers toward the paint')
    p.claim(type='open', player='O4', at='shot', min=2.5, says='the corner defender helped on the roller: open corner three')
    return reg(p, branch='PUNISH_THE_HELP',
               taught=[{'x': 'X4', 't0': r3(t_tag), 't1': 30.0, 'why': 'helps on the roller from the weak-side corner'},
                       {'x': 'X5', 't0': 0.5, 't1': 30.0, 'why': 'steps up to contain the ball'},
                       {'x': 'X2', 't0': 0.5, 't1': 30.0, 'why': 'trails over two screens'}])


if __name__ == '__main__':
    rim()
    roller()
    corner()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    for k, v in ALL.items():
        print(k, round(v['duration'], 2), {m: round(t, 2) for m, t in v['marks'].items()})
