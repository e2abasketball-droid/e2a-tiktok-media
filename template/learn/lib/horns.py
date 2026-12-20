#!/usr/bin/env python3
"""E2A LEARN - HORNS KIT (reusable, additive, 2026-12-10, pilot E2AL-050 The Horns Offense).

Horns = a STARTING STRUCTURE, not one play: ball handler at the top, one player at each elbow, both corners filled. From
the same picture the offense goes right (ball screen with the right elbow), left (mirror), enters at an elbow (handoff,
backdoor, split, high-low, flare) or flows into Spain. Built on learn/lib/dho.py (pocket offer, hand-to-hand exchange,
giver = set screen) -> stagger.py (chase: a defender physically blocked by a set body) -> offball -> spacing -> mankit ->
playkit, so the ball rules, validate_man.py / validate_dho.py and every Learn audit apply unchanged. No engine change, no
change to any other kit.

Coach frame: sx metres RIGHT of the basket line seen from half court, y metres from the baseline, rim (0, 1.575).

Alignment HORNS (symmetrical):
    O1 top . O4 left elbow . O5 right elbow . O3 left corner . O2 right corner
    X1 on the ball . X4 / X5 between their elbow and the rim . X2 / X3 sagged off the corners (help, one step in)
Every action is AUTHORED ON THE RIGHT (O5 = the screener / first big, O4 = the second big) and HPlay(flip=True) writes
the mirror image (the same action with the left elbow: "use either elbow").

    p = HPlay('e2al50-pnr', 'Horns pick and roll', lead=0.0)
    G = ball_screen(p, cov='show')          # O5 screens X1's right hip, O1 turns the corner; returns the 'go' time
    ...                                     # roll / pop / reads written by the lesson
    p.finish(); p.write()

Helpers: lead_in (game-speed entry into Horns), ball_screen (drop / show / hedge / blitz / switch / level, legal or
moving, good or bad angle), other_big (top / pop / dive / spain back screen), elbow_entry, corner_help.
Validator: learn/lib/validate_horns.py (alignment, corner depth, elbow width, two bigs in the paint, screens, + man/dho).
"""
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playkit import R4, r3, PLAYS_DIR, ball_rules, SECURE_CATCH  # noqa: E402
from dho import DHOPlay, dist  # noqa: E402

TOP = (0.0, 9.45)
EL_L, EL_R = (-2.45, 5.95), (2.45, 5.95)
CO_L, CO_R = (-6.7, 1.35), (6.7, 1.35)
HORNS_OFF = {'O1': TOP, 'O2': CO_R, 'O3': CO_L, 'O4': EL_L, 'O5': EL_R}
HORNS_DEF = {'X1': (0.05, 8.5), 'X2': (5.2, 2.4), 'X3': (-5.2, 2.4), 'X4': (-2.05, 5.15), 'X5': (2.05, 5.15)}
SCREEN = (0.8, 8.68)          # the right elbow's ball screen: on X1's right hip
T_SET, T_GO = 2.05, 2.2
ROLES = {'O1': 'Ball handler', 'O2': 'Corner (right)', 'O3': 'Corner (left)', 'O4': 'Elbow (left)', 'O5': 'Elbow (right)',
         'X1': "Ball handler's defender", 'X2': 'Right corner defender', 'X3': 'Left corner defender', 'X4': 'Left elbow defender',
         'X5': 'Right elbow defender'}
# game-speed lead-in: the ball handler brings it up, the bigs run up from the blocks, the defence picks up
LEAD_OFF = {'O1': (-1.4, 12.9), 'O4': (-2.25, 2.4), 'O5': (2.25, 2.4)}
LEAD_DEF = {'X1': (-1.2, 11.85), 'X4': (-1.6, 2.05), 'X5': (1.6, 2.05)}


class HPlay(DHOPlay):
    """DHOPlay in the HORNS alignment. lead > 0: a game-speed lead-in into Horns (everything of the action starts at
    p.T = lead). flip=True: the play is written mirrored (left elbow), every engine x negated before the ball rules."""

    def __init__(self, pid, title, lead=0.0, flip=False, off=None, d0=None, roles=None):
        o = dict(HORNS_OFF)
        o.update(LEAD_OFF if lead else {})
        o.update(off or {})
        de = dict(HORNS_DEF)
        de.update(LEAD_DEF if lead else {})
        de.update(d0 or {})
        r = dict(ROLES)
        r.update(roles or {})
        super().__init__(pid, title, mirror=False, off=o, d0=de, roles=r,
                         align={'name': 'horns', 'ball': 'O1', 'off': o})
        self.concept = 'e2a-learn-horns'
        self.flip = flip
        self.T = lead
        self.horns = {'lead': lead, 'flip': flip, 'actions': [], 'taught': []}
        self.shot_ready = True
        if lead:
            self.lead_in(lead)

    def lead_in(self, T):
        """0 -> T: O1 brings the ball to the top, the bigs sprint up to the elbows, the defence picks up into Horns"""
        self.dribble('O1', 0.0, T, [(-0.8, 11.2), TOP], 'jog', mark='bring')
        self.lmove('X1', 0.2, [(-0.5, 10.2), HORNS_DEF['X1']], 'shuffle', dur=T - 0.25, tag='picks up')
        self.lmove('O4', 0.35, [EL_L], 'run', dur=T - 0.55, tag='up to the elbow')
        self.lmove('O5', 0.25, [EL_R], 'run', dur=T - 0.5, tag='up to the elbow')
        self.lmove('X4', 0.5, [HORNS_DEF['X4']], 'run', dur=T - 0.65, tag='with his man')
        self.lmove('X5', 0.4, [HORNS_DEF['X5']], 'run', dur=T - 0.6, tag='with his man')
        self.mark('horns', T)

    def action(self, name, t, **kw):
        self.horns['actions'].append({'name': name, 't': r3(t), **kw})
        self.mark(name, t)

    def taught(self, kind, t0, t1, **kw):
        """a TAUGHT mistake window (validate_horns reports it as taught, not as a failure)"""
        self.horns['taught'].append({'kind': kind, 't0': r3(t0), 't1': r3(t1), **kw})

    def to_dict(self):
        d = super().to_dict()
        d['learnMeta']['horns'] = self.horns
        d['concept'] = 'e2a-learn-horns'
        d['source'] = 'E2A Learn original teaching play (learn/lib/horns.py on dho/stagger/offball/spacing/mankit/playkit); man-to-man, FIBA half court.'
        d['notes'] = ['Generated by learn/lib/horns.py (Horns alignment and its actions).'] + d.get('notes', [])[1:]
        return d

    def write(self, out_dir=None):
        """stagger.write (smoothing, exact layup track) + the mirror (switchkit convention) BEFORE the ball rules"""
        from helpkit import smooth_tracks
        d = self.to_dict()
        raw = {k: [list(w) for w in v] for k, v in d['tracks'].items()}
        smooth_tracks(d)
        for e in d['ball']:
            if e['type'] == 'layup':
                pid, tb = e['player'], e['t0'] - 0.55
                d['tracks'][pid] = [w for w in d['tracks'][pid] if w[0] < tb - 0.06] + [w for w in raw[pid] if w[0] >= tb]
        if self.flip:
            for k, tr in d['tracks'].items():
                d['tracks'][k] = [[w[0], R4(-w[1]) + 0.0, w[2]] + list(w[3:]) for w in tr]
            for e in d['ball']:
                if 'hitLat' in e:
                    e['hitLat'] = -e['hitLat']
                if 'hand' in e:
                    e['hand'] = -e['hand']
            d['coords']['mirrored'] = True
        ball_rules(d, getattr(self, 'secure_catch', SECURE_CATCH))
        json.dump(d, open(os.path.join(out_dir or PLAYS_DIR, self.pid + '.json'), 'w'), indent=1)
        return d


# ------------------------------------------------------------------------------------------------ the ball screen
def ball_screen(p, cov='drop', screener='O5', legal=True, angle='good', drive=None, x1_path=None, drop_low=None):
    """the right elbow (screener) sets a ball screen on X1's right hip, O1 comes off it. Coverage of the screener's
    defender (X + screener number):
      drop   stays back below the screen (contains the drive at the free-throw line)
      show   jumps out level with the screen for a moment, then recovers to the roller (late)
      hedge  jumps out hard and stays too long (two on the ball for a moment)
      blitz  traps with X1 high above the screen
      switch calls it, steps up flat and takes the ball (X1 stays on the screener)
      level  plays at the level of the screen (high coverage)
    legal=False: the moving screen (taught mistake): the screener is still sliding into X1 at contact.
    angle='bad': the screen is set square to the sideline, too high (X1 goes straight over the top: no advantage).
    drop_low (opt-in, E2AL-050 V3, cov='drop' only): (spot, path) = the screener's defender drops LOWER (spot, at the
      free-throw line) and after the screen stays BETWEEN the ball and the roller along `path` (he guards the roller and
      the rim, the ball handler's pull-up is the window). Default None = the original drop (steps up to contain the ball).
    Returns G (O1 comes off the screen). Positions after G are written by the lesson (roll / pop / reads)."""
    T = p.T
    G = T + T_GO
    xs = 'X' + screener[1]
    spot = SCREEN if angle == 'good' else (1.25, 8.75)   # too wide and square: not on X1's hip, nobody is hit
    if legal:
        p.lmove(screener, T + 0.25, [spot], 'jog', dur=T_SET - 0.25, tag='to the screen')
    else:
        # arrives late, still sliding when X1 meets him (the moving screen)
        p.lmove(screener, T + 0.6, [(spot[0] - 0.05, spot[1] - 0.2), (spot[0] - 0.75, spot[1] + 0.25)], 'jog', dur=T_SET - 0.2, tag='moving screen')
    p.dribble('O1', p.tb if p.tb > T else T, G - 0.05, [(-0.12, 9.55)], 'walk')
    p.mark('set', T + T_SET)
    p.mark('go', G)
    if legal and angle == 'good':
        p.screen(screener, 'X1', T + T_SET, G + 0.5, contact=G + 0.02, kind='ball', label='screen')
    elif legal:
        p.screen(screener, 'X1', T + T_SET, G + 0.5, contact=None, kind='ball', hit=False, label='screen')
    else:
        p.screen(screener, 'X1', T + T_SET - 0.1, G + 0.45, contact=G + 0.15, kind='ball', legal=False, label='screen')
    p.action('ballscreen', T + T_SET, screener=screener, cov=cov, legal=legal, angle=angle)
    if angle == 'bad':
        # X1 goes straight over the top (the screen is not on his hip): O1 never turns the corner
        p.dribble('O1', G, G + 1.2, drive or [(0.75, 9.95), (1.7, 10.05)], 'jog', mark='drive')
        p.lmove('X1', G + 0.1, x1_path or [(0.55, 9.15), (1.45, 9.4)], 'shuffle', tag='over the top, untouched')
        p.lmove(xs, G - 0.2, [(1.55, 7.65)], 'shuffle', tag='stays home')
        return G
    if cov == 'drop' and drop_low:
        spot, path = drop_low
        p.lmove(xs, T + 0.45, [spot], 'shuffle', dur=T_SET - 0.35, tag='drop (low)')
        p.dribble('O1', G, G + 1.55, drive or [(0.95, 9.75), (1.95, 9.0), (2.6, 7.9)], 'run', mark='drive')
        p.lmove('X1', G + 0.35, x1_path or [(0.0, 9.3), (0.65, 9.85), (1.55, 9.65), (2.1, 8.8)], 'jog', dur=1.75, tag='over the top, chases')
        p.lmove(xs, G + 0.45, path, 'shuffle', dur=1.35, tag='stays between the ball and the roller')
        p.guard(xs, screener, G + 0.45)
    elif cov == 'drop':
        p.lmove(xs, T + 0.45, [(1.35, 6.75)], 'shuffle', dur=T_SET - 0.35, tag='drop')
        p.dribble('O1', G, G + 1.55, drive or [(0.95, 9.75), (1.95, 9.0), (2.6, 7.9)], 'run', mark='drive')
        p.lmove('X1', G + 0.35, x1_path or [(0.0, 9.3), (0.65, 9.85), (1.55, 9.65), (2.1, 8.8)], 'jog', dur=1.75, tag='over the top, chases')
        p.lmove(xs, G + 0.45, [(1.8, 6.5)], 'shuffle', tag='contains the ball')
        p.guard(xs, 'O1', G + 0.45)
    elif cov == 'show':
        p.lmove(xs, T + 0.35, [(1.55, 8.0)], 'run', dur=T_SET + 0.1 - 0.35, tag='up to the screen')
        p.lmove(xs, G - 0.05, [(2.15, 9.15)], 'closeout', tag='show')
        p.guard(xs, 'O1', G - 0.05)
        p.dribble('O1', G, G + 1.25, drive or [(0.95, 9.95), (1.75, 10.05), (2.75, 9.7)], 'jog', mark='drive')
        p.lmove('X1', G + 0.3, x1_path or [(0.05, 9.4), (0.8, 10.0), (1.95, 10.3)], 'jog', dur=1.35, tag='over the top, recovers')
        p.mark('show', G - 0.05)
    elif cov == 'hedge':
        p.lmove(xs, T + 0.35, [(1.45, 7.95)], 'run', dur=T_SET + 0.1 - 0.35, tag='up to the screen')
        p.lmove(xs, G - 0.25, [(1.95, 9.8)], 'closeout', tag='hedge (stays too long)')
        p.guard(xs, 'O1', G - 0.25)
        p.dribble('O1', G, G + 1.15, drive or [(0.9, 10.1), (1.1, 10.7)], 'jog', mark='drive')
        p.lmove('X1', G + 0.6, x1_path or [(-0.2, 9.3), (0.0, 9.95)], 'jog', tag='slow over the screen')
        p.act(xs, {'type': 'blitz', 'from': r3(G + 0.3), 'to': r3(G + 1.6), 'face': 'O1'})
        p.mark('hedge', G - 0.25)
    elif cov == 'blitz':
        p.lmove(xs, T + 0.35, [(1.55, 8.05)], 'run', dur=T_SET + 0.1 - 0.35, tag='up to the screen')
        p.lmove(xs, G - 0.1, [(2.3, 9.55)], 'closeout', tag='trap')
        p.guard(xs, 'O1', G - 0.1)
        p.dribble('O1', G, G + 0.6, [(0.9, 9.85), (1.4, 10.15)], 'jog', mark='drive')
        p.lmove('X1', G + 0.2, [(0.25, 9.8), (0.35, 10.95)], 'run', tag='trap')
        p.mark('trap', G + 0.6)
        for x in ('X1', xs):
            p.act(x, {'type': 'blitz', 'from': r3(G + 0.6), 'to': r3(G + 1.9), 'face': 'O1'})
        p.dribble('O1', p.m['O1'].t, G + 1.15, [(1.55, 10.9)], 'walk', mark='retreat')
    elif cov == 'switch':
        p.lmove(xs, T + 0.35, [(1.6, 8.05)], 'run', dur=T_SET + 0.1 - 0.35, tag='switch position')
        p.act(xs, {'type': 'call', 'from': r3(T + 1.2), 'to': r3(T + 1.9), 'face': 'X1'})
        p.lmove(xs, G - 0.05, [(2.0, 9.05)], 'shuffle', tag='switch: takes the ball')
        p.guard(xs, 'O1', G)
        p.guard('X1', screener, G)
        p.mark('switch', G)
        p.dribble('O1', G, G + 1.5, drive or [(0.9, 9.85), (1.8, 10.15), (2.75, 10.0)], 'jog', mark='drive')
        p.lmove(xs, p.m[xs].t + 0.05, [(2.7, 9.1)], 'shuffle', tag='stays in front')
    elif cov == 'level':
        p.lmove(xs, T + 0.35, [(1.6, 8.2)], 'run', dur=T_SET + 0.1 - 0.35, tag='at the level')
        p.guard(xs, 'O1', G + 0.1)
        p.dribble('O1', G, G + 1.05, drive or [(0.95, 9.8), (1.7, 9.7)], 'jog', mark='drive')
        p.lmove(xs, G + 0.1, [(2.3, 9.0)], 'shuffle', tag='at the level, contains')
        p.lmove('X1', G + 0.35, x1_path or [(-0.1, 9.6), (0.55, 10.5), (1.9, 10.7)], 'jog', dur=1.6, tag='over the top')
    return G


def roll(p, t, path=None, pid='O5', kind='run', tag='roll'):
    """the screener rolls hard to the rim (open to the ball)"""
    p.lmove(pid, t, path or [(0.85, 7.6), (0.35, 5.4), (0.15, 3.4)], kind, tag=tag)
    p.roll(pid, t, t + 1.6)
    p.mark('roll', t)


def other_big_top(p, t, to=(-2.35, 8.85), x_to=(-1.95, 7.95)):
    """the second elbow spaces out to the top-left slot (outlet / reversal), his defender follows at a sag"""
    p.lmove('O4', t, [to], 'jog', tag='spaces to the top')
    p.lmove('X4', t + 0.2, [x_to], 'shuffle', tag='follows, sagged')
    p.mark('o4top', t)


def corners_hold(p, t, x2=(5.0, 2.45), x3=(-4.95, 2.45)):
    """corner defenders settle: one step in, eyes on ball and man (the corners stay deep and wide)"""
    p.lmove('X2', t, [x2], 'adjust', tag='help position')
    p.lmove('X3', t + 0.05, [x3], 'adjust', tag='help position')


def elbow_entry(p, t, to='O4', step=(-2.75, 6.45), x=None, x_to=None, style='chest'):
    """the elbow player steps out a half step to receive (open to the ball), O1 passes: returns the catch time"""
    p.lmove(to, t - 0.65, [step], 'adjust', tag='steps out, shows the hands')
    if x_to:
        p.lmove(x or 'X' + to[1], t - 0.55, [x_to], 'adjust', tag='plays the entry')
    p.dribble_to(t - 0.45) if p.ball and p.ball[-1].get('dribble') else None
    c = p.pass_('O1', to, t, style=style, mark='p_entry')
    p.act(to, {'type': 'catchReady', 'face': 'O1', 'from': r3(t - 0.4), 'to': r3(c + 0.15)})
    p.action('elbow_entry', t, to=to)
    return c


def mdist(a, b):
    return dist(a, b)
