#!/usr/bin/env python3
"""E2A FILM BREAKDOWN - SPAIN PICK & ROLL (owner brief 17 Dec 2026 15:07Z). 3D reconstruction of a REAL possession.

Source: owner screen recording of an NBA broadcast (Houston Rockets, red, attack vs Phoenix Suns, white; copy 1 of the clip,
src 0.0-4.6 s). Positions were read on the frames and projected to the court with a calibrated homography (see
E2A_SpainPnR_TacticalAnalysis.md: annot_court.json, +-0.3 m mid-clip, up to ~1.5 m on the first frames near half court).
The play time t of these JSONs == the source clip time (t = 1.85 is the frozen hook frame, the pass leaves at ~2.95,
the roller catches at ~3.25), so the 3D and the real footage can be cut on the same instant.

Coach frame (learn/lib/playkit.py): sx = metres to the RIGHT of the basket line seen from half court (= the broadcast camera
side), y = metres from the baseline, rim (0, 1.575). NBA lines (courtRules 'nba'). Roles (jersey numbers of the clip):
  O1 #13 ball handler . O5 #42 ball screener / roller . O2 #10 back-screener (the "third player") . O4 far corner . O3 near wing
  X1 #17 on the ball . X5 #21 the screener's defender (drop) . X2 #11 guards #10 . X4 #12 far side . X3 #1 near side
spr-real  (= OPTION A, ROLLER, what really happened): #17 is screened, #13 turns the corner to his left and attacks downhill,
          #10 comes up from the lane and BACK-SCREENS #21 at the free-throw line, #42 rolls down the near side of the lane
          behind it, #11 stays with #10 (who releases up toward the top), #13 one-hand pass to #42, catch, finish at the rim
          (the real finish is a dunk attempt with contact: the outcome is NOT verifiable in the clip, the 3D ends on the
          release at the rim and claims nothing about make/miss).
spr-shooter (= OPTION B, SHOOTER, theoretical read from the same start): #11 sinks to protect the rim against the roll,
          #10 pops behind the arc, #13 kicks it back to him, late closeout -> open three. Not in the clip.
  python3 tactical/episodes/spainhybrid/plays_spainhybrid.py -> tactical/plays/spr-*.json + spainhybrid/plays-index.json
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'learn', 'lib'))
from playkit import r3  # noqa: E402
from helpkit import HelpPlay, smooth_tracks  # noqa: E402
sys.path.insert(0, os.path.join(HERE, '..', 'veer'))
from plays_veer_v2 import flow  # noqa: E402

PLAYS = os.path.join(HERE, '..', '..', 'plays')
ALL = {}
# t = 0.0 (first frame of the clip; the half-court positions are the least accurate of the read, +-1 m)
OFF = {'O1': (-1.85, 12.3), 'O5': (-2.4, 6.75), 'O2': (-0.45, 3.4), 'O4': (-6.3, 2.45), 'O3': (5.6, 5.2)}
DEFS = {'X1': (-0.55, 9.6), 'X5': (-1.55, 5.9), 'X2': (0.3, 3.9), 'X4': (-4.7, 3.95), 'X3': (1.8, 6.5)}
DRIVE = [(-2.15, 11.25), (-2.85, 10.2), (-3.25, 8.5)]     # #13's path off the ball screen (read on the frames)
O1ACC = 2.6
ROLES = {'O1': '#13 Ball handler', 'O5': '#42 Ball screener / roller', 'O2': '#10 Back-screener (third player)',
         'O3': 'Near-side wing', 'O4': 'Far corner',
         'X1': '#17 Guards the ball', 'X5': '#21 Guards the screener (drop)', 'X2': '#11 Guards the back-screener',
         'X3': '#1 Near-side defender', 'X4': '#12 Far-side defender'}
SRC_NOTE = ('E2A 3D reconstruction of a real NBA possession (owner screen recording, internal reference only; positions read '
            'on the frames with a court homography). Spain pick-and-roll: ball screen + back screen on the screener\'s defender.')


class SprPlay(HelpPlay):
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

    def to_dict(self):
        d = super().to_dict()
        d['learnMeta']['screens'] = self.screens
        for p in d['players']:
            p['role'] = ROLES[p['id']]
        d['source'] = SRC_NOTE
        return d


def reg(p, end=None, branch=None, keep=('O1', 'O5', 'O2', 'X5', 'X2', 'X1')):
    p.finish(end=end)
    d = p.to_dict()
    smooth_tracks(d, keep=keep)
    d['courtRules'] = 'nba'
    d['v33pivotRate'] = True
    d['v33faceUp'] = True
    d['v33legs'] = True
    d['sprRoles'] = ROLES
    if branch:
        d['branch'] = branch
    ALL[p.pid] = {'title': p.title, 'duration': d.get('duration'), 'marks': p.marks, 'screens': p.screens, 'claims': p.claims}
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    return p


def shared(pid, title):
    """the real possession up to the back screen (t = clip time). Returns the play."""
    p = SprPlay(pid, title)
    p.start(dict(OFF), dict(DEFS), ball='O1')
    # #13 walks the ball up at half court, then attacks off the ball screen to his LEFT (far side), downhill
    e, v = flow(p, 'O1', 0.0, [(-1.95, 11.9)], v0=0.3, vmax=0.55, v_end=0.5, acc=2.0, dec=3.0)
    p.o1v = v
    p.mark('ATTACK', 1.0)
    # #42 comes up from the left block area and sets the ball screen on #17 (stationary until he rolls)
    e5, _ = flow(p, 'O5', 0.0, [(-1.95, 7.85), (-1.05, 8.8)], v0=0.25, vmax=3.4, v_end=0.0, acc=4.0, dec=4.5, hold_ball=False)
    p.screen('O5', 'X1', r3(e5 + 0.04), 1.8, contact=1.6, label='ballscreen')
    p.mark('BALL_SCREEN', r3(e5 + 0.04))
    # #17 sags off the ball (2.5-3 m) and runs into the screen
    p.move('X1', 0.0, [(-0.45, 9.45)], 'adjust', dur=1.2)
    # #21 sits in a drop at the free-throw line
    p.move('X5', 0.0, [(-1.4, 6.45)], 'adjust', dur=1.6, tag='drop at the free-throw line')
    # #10 comes up from the lane toward #21 (the third player)
    flow(p, 'O2', 0.0, [(-0.8, 4.15), (-1.05, 5.05), (-1.75, 5.9)], v0=0.25, vmax=2.1, v_end=0.0, acc=2.0, dec=3.0, hold_ball=False)
    p.move('X2', 0.0, [(-0.25, 4.3)], 'adjust', dur=1.6, tag='stays with #10')
    # weak side / near side (positions on the first frames are partly out of the broadcast picture: approximate)
    p.move('X4', 0.0, [(-4.65, 3.9)], 'adjust', dur=1.8)
    p.move('O4', 0.0, [(-6.95, 2.3)], 'jog', dur=2.2, tag='spaces to the far corner')
    p.move('X3', 0.0, [(3.0, 5.0), (3.85, 4.1)], 'jog', dur=1.8, tag='near side, follows the wing')
    p.move('X3', 1.85, [(3.35, 2.75)], 'shuffle', dur=1.0, tag='sinks toward the lane')
    p.move('O3', 0.0, [(5.85, 3.0)], 'jog', dur=2.4, tag='near-side spacing')
    return p


def back_screen(p, x2_sinks=False, t_off=2.62, x1_end=(-3.5, 6.55)):
    """#10 back-screens #21 at the free-throw line (contact ~2.3), #42 rolls down the near side of the lane behind it"""
    p.screen('O2', 'X5', r3(p.m['O2'].t + 0.03), t_off, contact=2.32, kind='back', label='backscreen', face='X5')
    p.mark('BACK_SCREEN', r3(p.m['O2'].t + 0.03))
    # #21 steps up toward the ball, is caught by the back screen
    p.move('X5', 1.7, [(-1.85, 6.95)], 'shuffle', dur=0.6, tag='steps up with the ball: runs into the back screen')
    # #42 rolls: from the screen spot down the near side of the lane
    roll_end = (1.15, 3.45) if x2_sinks else (1.2, 3.0)
    e, v = flow(p, 'O5', 1.8, [(0.55, 7.2), (1.35, 4.75), roll_end], v0=0.0, vmax=6.0, v_end=0.0 if x2_sinks else 2.2, acc=7.0,
                dec=4.0 if x2_sinks else 5.0, hold_ball=False)
    p.mark('ROLL', 1.8)
    p.mark('ROLL_END', e)
    # #17 goes over the top of the ball screen and trails the ball handler
    flow(p, 'X1', 1.7, [(-1.75, 8.25), x1_end], v0=0.0, vmax=4.8, v_end=0.0, acc=5.5, dec=4.0, hold_ball=False)
    if not x2_sinks:
        # #11 stays home with the back-screener, who releases up toward the top of the key
        p.move('X2', 1.7, [(-0.6, 5.5), (-0.75, 5.85)], 'shuffle', dur=1.5, tag='STAYS HOME with #10')
    return p


def real():
    p = shared('spr-real', 'Spain PnR (real possession): #11 stays home -> the ball finds the roller (OPTION A)')
    back_screen(p)
    # #13 attacks downhill on the far side
    e, v = flow(p, 'O1', p.m['O1'].t, DRIVE + [(-3.1, 5.3)], v0=p.o1v, vmax=5.8, v_end=4.8, acc=O1ACC, dec=4.0)
    p.mark('DRIVE_END', e)
    # #21 leaves the back screen to stop the drive, then turns and runs back at the roller (too late)
    e5, _ = flow(p, 'X5', 2.31, [(-2.6, 6.0)], v0=0.0, vmax=5.0, v_end=0.0, acc=8.5, dec=8.5, hold_ball=False)
    flow(p, 'X5', r3(e5 + 0.04), [(-2.2, 4.7), (-1.0, 3.0), (-0.05, 2.15)], v0=0.0, vmax=6.4, v_end=0.0, acc=7.5, dec=6.0, hold_ball=False)
    # #10 releases up toward the top of the key (still INSIDE the NBA arc at 3.27 s)
    flow(p, 'O2', 2.62, [(-1.4, 6.95), (-1.5, 7.98), (-1.6, 8.55)], v0=0.0, vmax=3.6, v_end=0.0, acc=5.0, dec=4.0, hold_ball=False)
    # one-hand pass past #21's reach to the roller (release ~2.95, catch ~3.25)
    c = p.pass_('O1', 'O5', e, style='chest', fl=0.36, mark='pass')
    p.mark('PASS', e)
    p.mark('CATCH', c)
    flow(p, 'O1', e, [(-2.98, 3.1)], v0=v, vmax=v, v_end=0.0, acc=2.0, dec=6.5, hold_ball=False)
    p.layup('O5', c, finish=(0.42, 1.72), v_gather=3.4)
    p.mark('RIM', p.marks['layup'])
    # #1 rotates from the near side to the rim
    flow(p, 'X3', 3.15, [(2.5, 2.3), (1.35, 1.8)], v0=0.0, vmax=5.0, v_end=0.0, acc=6.0, dec=6.0, hold_ball=False)
    p.move('X4', 2.5, [(-4.55, 2.55), (-4.65, 2.2)], 'adjust', dur=0.8, tag='sinks with the drive')
    flow(p, 'X1', p.m['X1'].t, [(-3.65, 5.0)], v0=0.0, vmax=2.5, v_end=0.0, acc=3.0, dec=4.0, hold_ball=False)
    flow(p, 'X2', r3(p.m['X2'].t + 0.02), [(-1.25, 6.55), (-1.5, 7.3)], v0=0.0, vmax=3.0, v_end=0.0, acc=5.0, dec=3.5, hold_ball=False)
    p.claim(type='open', player='O5', at='CATCH', min=1.2, says='#21 caught by the back screen, #11 stays home: the roller catches in space')
    return reg(p, branch='OPTION_A_ROLLER', end=r3(p.marks['layup'] + 1.0))


def shooter():
    p = shared('spr-shooter', 'Spain PnR (read from the same start, NOT in the clip): #11 sinks to the roll -> pop for three (OPTION B)')
    back_screen(p, x2_sinks=True, t_off=2.5, x1_end=(-3.7, 7.85))
    # #11 leaves #10 to protect the rim against the roll
    e, _ = flow(p, 'X2', 1.62, [(-0.55, 5.3)], v0=0.0, vmax=2.6, v_end=0.0, acc=4.0, dec=5.0, hold_ball=False)
    flow(p, 'X2', r3(e + 0.06), [(0.1, 4.6), (0.6, 4.0)], v0=0.0, vmax=4.2, v_end=0.0, acc=5.5, dec=5.5, hold_ball=False)
    p.mark('X2_SINKS', r3(e + 0.06))
    # #10 pops behind the NBA arc after the screen
    e2, _ = flow(p, 'O2', 2.5, [(-1.55, 7.1), (-1.95, 9.05)], v0=0.0, vmax=5.4, v_end=0.0, acc=6.5, dec=6.5, hold_ball=False)
    p.mark('POP', 2.5)
    # #13 attacks, #21 leaves the screen to stop the ball, #13 kicks it back to the popper
    e, v = flow(p, 'O1', p.m['O1'].t, DRIVE + [(-3.15, 7.0)], v0=p.o1v, vmax=4.0, v_end=0.0, acc=O1ACC, dec=5.0)
    flow(p, 'X5', 2.32, [(-2.45, 6.35)], v0=0.0, vmax=4.5, v_end=0.0, acc=6.0, dec=6.0, hold_ball=False)
    rel = r3(max(e + 0.05, e2 - 0.45))
    c = p.pass_('O1', 'O2', rel, style='chest', fl=0.3, mark='kick')
    p.mark('KICK', rel)
    p.mark('CATCH', c)
    p.act('O2', {'from': r3(c - 0.3), 'to': r3(c + 0.4), 'type': 'catchReady', 'face': 'O1'})
    # the roller is walled off by #11 and sits down; #11 has to close out from the paint: too late
    flow(p, 'X2', r3(rel + 0.3), [(-0.6, 5.9), (-1.5, 7.55)], v0=0.0, vmax=5.6, v_end=0.0, acc=6.5, dec=5.0, hold_ball=False)
    p.shot('O2', r3(c + 0.42), three=True, make=True)
    p.mark('SHOT', p.marks['shot'])
    flow(p, 'X5', r3(p.m['X5'].t + 0.1), [(-1.2, 5.6), (0.2, 3.6)], v0=0.0, vmax=4.5, v_end=0.0, acc=5.0, dec=5.0, hold_ball=False)
    flow(p, 'X1', p.m['X1'].t, [(-3.75, 7.55)], v0=0.0, vmax=1.5, v_end=0.0, acc=3.0, dec=4.0, hold_ball=False)
    p.move('X4', 2.5, [(-4.6, 3.3)], 'adjust', dur=0.6)
    p.claim(type='open', player='O2', at='shot', min=1.5, says='#11 sinks to the roll: the back-screener pops open behind the arc')
    return reg(p, branch='OPTION_B_SHOOTER')


if __name__ == '__main__':
    real()
    shooter()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    for k, v in ALL.items():
        print(k, v['duration'], {m: round(t, 2) for m, t in v['marks'].items()})
