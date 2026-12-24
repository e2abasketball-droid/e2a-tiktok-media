#!/usr/bin/env python3
"""LAB COPY (Innovation Lab S2 wave 4, lmpair, 2026-12-21) of template/tactical/episodes/lastman/v2/plays_lm2.py
(origin/claude/project-thread-b40wnr; the published file is NOT touched). New ids lab-lm-wrong-v4 / lab-lm-right-v4, written to
$LMPAIR_OUT (default /tmp/lab/lmpair/plays; tools/lab/lmpair/build_pair.py --install copies them after the gates). Fixes:
t_go 0.62 + playkit.merge_dribbles (one live dribble, was a 0.04 s pick-up), drive starts from rest (v0 0, test-play 35.9 m/s2),
X2 trails 0.95 m (kick-out lane 0.51 m -> open), clean(): micro keys dropped + lint runs re-timed with feasible.retime_run.
Original header:
E2A BASKETBALL - THE LAST MAN · ONE DEFENDER. TWO SHOOTERS. V001 (owner Master Prompt V001, 20 Dec 2026).

Concept (from a third-party 3D reference, concept only; original E2A play): a baseline drive forces the weak-side LOW MAN to
help at the rim; the next weak-side defender is temporarily responsible for TWO shooters (corner + wing). He must not guess:
he SPLITS the two (biased toward the more dangerous direct corner pass), reads the pass, closes out under control on the wing
while the low man recovers to the corner. NO X-out (the assignments do not cross) and NO ball screen.

Roster map (owner brief §5 numbering -> E2A 1-5 numbering used in the engine):
  O7 driver (right wing)      = O2      D7  on-ball defender = X2
  O3 weak-side corner shooter = O4      D3  LOW MAN          = X4
  O11 weak-side wing shooter  = O3      D11 SPLIT TWO        = X3
  O5 top (safety)             = O1      D5                   = X1
  O2 strong-side spacer       = O5      D2                   = X5

States (owner §5): A before the drive | B low man help + X3 between two (DILEMMA, identical in both branches) |
C the decision and the pass to the wing | D recoveries complete.
  lm-wrong  X3 GUESSES: he runs toward the corner before the pass; O2 reads it and finds O3 on the wing: open catch and shoot.
  lm-right  X3 holds the split (stance, sees ball + both), the pass goes to the wing: X3 leaves on the release (ball in the
            air) and closes out with chop steps and a high hand; X4 releases the help and recovers to the corner; X2 takes
            the driver back. Both shooters covered, no two defenders on the same man.
Built on learn/lib/helpkit.py (E2A Learn 009 help system) like THE X-OUT V2; same coach frame: sx metres right of the basket
line seen from half court, y from the baseline, rim (0, 1.575).
  (lab) cd template && python3 ../tools/lab/lmpair/gen_lm_pair.py -> $LMPAIR_OUT/lab-lm-*-v4.json + lmpair-index.json
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
TEMPLATE = os.path.join(REPO, 'template')
sys.path.insert(0, os.path.join(TEMPLATE, 'learn', 'lib'))
from playkit import r3, merge_dribbles  # noqa: E402
from helpkit import HelpPlay, chase, smooth_tracks, toward  # noqa: E402
sys.path.insert(0, os.path.join(TEMPLATE, 'tactical', 'episodes', 'veer'))
from plays_veer_v2 import flow  # noqa: E402
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'motion'))
import feasible as F  # noqa: E402
import lint_play as LP  # noqa: E402

PLAYS = os.path.join(TEMPLATE, 'tactical', 'plays')
OUT = os.environ.get('LMPAIR_OUT', '/tmp/lab/lmpair/plays')
ALL = {}
OFF = {'O1': (0.0, 8.9), 'O2': (5.25, 6.55), 'O3': (-5.25, 6.55), 'O4': (-6.85, 1.3), 'O5': (6.85, 1.3)}
X3_START = (-3.75, 5.95)       # help side, one step off his man on the wing
X4_START = (-2.55, 2.35)       # low man: lane line, related to O4 in the corner
HELP = (1.3, 2.6)              # X4 help spot: between ball and rim, outside the restricted area
SPLIT = (-3.75, 3.35)          # X3 between corner and wing, biased DOWN toward the direct corner pass (1.4 m off that line)
EARLY = (-5.55, 2.45)          # the guess: X3 commits toward the corner before the pass
WING_CO = (-4.6, 5.85)         # X3 closeout spot on O3 (high hand, ~0.95 m short of the shooter)
CORNER_CO = (-6.0, 1.85)       # X4 recovery spot on O4
# LAB FIX (lane): X2 trails further behind (was gap 0.75 / side 0.35: 0.51 m from the kick-out, test-play needs >= 0.6 m)
GAP_X2, SIDE_X2 = 0.95, 0.2
ROLES = {'O2': 'Driver (O7)', 'O4': 'Weak-side corner shooter (O3)', 'O3': 'Weak-side wing shooter (O11)', 'O1': 'Top (O5)',
         'O5': 'Strong-side spacer (O2)', 'X2': 'On the ball (D7)', 'X4': 'LOW MAN (D3)', 'X3': 'SPLIT TWO (D11)', 'X1': 'D5',
         'X5': 'D2'}
MAP_BRIEF = {'O2': 'O7', 'O4': 'O3', 'O3': 'O11', 'O1': 'O5', 'O5': 'O2', 'X2': 'D7', 'X4': 'D3', 'X3': 'D11', 'X1': 'D5', 'X5': 'D2'}


def clean(d):
    """LAB FIX (skates / spikes): drop micro key intervals (< feasible.MICRO_KNOT, the engine spline spikes on them), then
    re-time on their own path every run that lint_play still flags (feasible.retime_run, design limits then qc-safe).
    Deterministic per track: identical prefix tracks stay identical."""
    log = d.setdefault('lmpairLog', [])
    for pid, tr in d['tracks'].items():
        keep = [tr[0]]
        for w in tr[1:]:
            if w[0] - keep[-1][0] < F.MICRO_KNOT and len(keep) > 1:
                log.append(f'{pid}: dropped key at {keep[-1][0]} ({(w[0] - keep[-1][0]) * 1000:.1f} ms before {w[0]})')
                keep[-1] = w
            else:
                keep.append(w)
        d['tracks'][pid] = keep
    for _ in range(3):
        hot = [f for f in LP.lint_dict(d)['findings'] if f['cls'] == 'ERROR']
        if not hot:
            break
        done = set()
        for f in hot:
            k = (f['player'], tuple(f['run'] or ()))
            if f['run'] and k not in done:
                done.add(k)
                tin = (f['run'][0] + f['run'][1]) / 2
                for L, name in ((F.LIMITS, 'design'), (F.QC_SAFE, 'qc_safe')):
                    new, pl = F.retime_run(d['tracks'][f['player']], tin, L=L, who=f['player'])
                    if pl.feasible:
                        d['tracks'][f['player']] = new
                        log.append(f'{f["player"]} run@{tin:.2f}: {name}: {pl.explain()}')
                        break
                else:
                    log.append(f'{f["player"]} run@{tin:.2f}: INFEASIBLE {pl.explain()}')


def reg(p, end=None, taught=(), branch=None):
    p.finish(end=end)
    d = p.to_dict()
    d['learnMeta']['taught'] = list(taught)
    smooth_tracks(d, keep=('O2', 'X2', 'X3', 'X4'))
    d['v33pivotRate'] = True
    d['v33faceUp'] = True
    d['v33legs'] = True
    d['lmRoles'] = ROLES
    d['lmBriefMap'] = MAP_BRIEF
    if branch:
        d['branch'] = branch
    ALL[p.pid] = {'title': p.title, 'duration': d.get('duration', p.END), 'marks': p.marks, 'calls': p.calls}
    merge_dribbles(d)
    clean(d)
    json.dump(d, open(os.path.join(OUT, p.pid + '.json'), 'w'), indent=1)
    return p


def shared(pid, title):
    """states A -> B, identical in both branches up to the pick-up (FORK). Returns (play, pick-up time)."""
    defs = {'X1': (1.15, 7.55), 'X2': (4.6, 6.0), 'X3': X3_START, 'X4': X4_START, 'X5': (5.85, 2.05)}
    p = HelpPlay(pid, title, 'R_WING')
    p.start(dict(OFF), defs, ball='O2')
    p.dribble('O2', 0.0, 0.62, [(5.05, 6.6)], 'adjust')                        # live dribble + jab
    p.move('X2', 0.12, [(4.5, 6.15)], 'adjust', tag='contains the jab')
    t_go = 0.62                  # LAB FIX: was 0.66 (0.04 s pick-up between two dribbles = double dribble)
    t_pick, _v = flow(p, 'O2', t_go, [(5.55, 5.5), (5.35, 4.05), (4.45, 2.85), (3.15, 2.2)], v0=0.0, vmax=5.6, v_end=0.0, acc=6.6, dec=6.2)
    p.mark('DRIVE', t_go)
    chase(p, 'X2', 'O2', r3(t_go + 0.12), r3(t_pick + 0.45), gap=GAP_X2, side=SIDE_X2, lag=0.3)   # beaten by half a step, trails the hip
    t_h = r3(t_go + 0.26)
    e_h, _ = flow(p, 'X4', t_h, [toward(X4_START, HELP, 1.6), HELP], v0=0.0, vmax=5.2, v_end=0.0, acc=7.5, dec=7.5, hold_ball=False)
    p.mark('LOWMAN_HELP', t_h)
    p.mark('LOWMAN_SET', e_h)
    assert e_h < t_pick - 0.05, ('help before the pick-up', e_h, t_pick)
    p.act('X4', {'from': r3(e_h - 0.05), 'to': r3(t_pick + 0.45), 'type': 'stance', 'face': 'O2', 'width': 1.15, 'dip': 0.1})
    p.call(r3(t_h + 0.1), 'X4', 'BALL!')
    p.guard('X4', 'O2', r3(t_h + 0.75))
    # X3 reads the low man leaving and drops to the split: now he is the only defender for two shooters
    t_s = r3(t_h + 0.06)
    e_s, _ = flow(p, 'X3', t_s, [toward(X3_START, SPLIT, 1.1), SPLIT], v0=0.0, vmax=4.3, v_end=0.0, acc=6.2, dec=5.6, hold_ball=False)
    assert e_s < t_pick - 0.1, ('split before the pick-up', e_s, t_pick)
    p.mark('SPLIT_START', t_s)
    p.mark('SPLIT_SET', e_s)
    flow(p, 'X1', r3(t_go + 0.3), [(0.85, 7.1), (0.55, 6.6)], v0=0.0, vmax=2.2, v_end=0.0, acc=3.0, dec=3.0, hold_ball=False)  # V002: nail sag as one smooth run (no skate)
    p.move('X5', r3(t_go + 0.5), [(5.95, 1.95)], 'adjust', tag='stays home on the strong-side corner')
    p.move('O1', r3(t_go + 0.4), [(-0.6, 8.75)], 'adjust', tag='lifts: safety')
    # the ball handler gathers legally (jump stop) in front of the help and pivots away from it: state B
    p.move('O2', r3(t_pick + 0.02), [(3.25, 2.4)], 'adjust', tag='pivot away from the low man')
    p.mark('FORK', t_pick)
    return p, t_pick


def pass_wing(p, rel):
    c = p.pass_('O2', 'O3', rel, style='overhead', arc=3.3, mark='kick')
    p.act('O3', {'from': r3(c - 0.35), 'to': r3(c + 0.2), 'type': 'catchReady', 'face': 'O2'})
    p.guard('X2', 'O2', r3(rel + 0.2))
    p.move('X2', r3(rel + 0.25), [(2.6, 2.95)], 'shuffle', tag='takes the driver back')
    p.move('O2', r3(rel + 0.45), [(3.6, 2.2)], 'adjust', tag='steps out after the pass')
    return c


def wrong():
    p, t_pick = shared('lab-lm-wrong-v4', 'Too early: the split defender guesses the corner, the wing is open')
    t_g = r3(t_pick + 0.0)
    e_g = p.move('X3', t_g, [EARLY], 'run', tag='GUESSES: commits to the corner before the pass')
    p.mark('GUESS', t_g)
    p.act('X3', {'from': r3(t_g), 'to': r3(e_g + 0.2), 'type': 'face', 'face': 'O4'})
    rel = r3(t_pick + 0.55)          # O2 reads the guess
    c = pass_wing(p, rel)
    p.mark('PASS_WING', rel)
    p.mark('WING_CATCH', c)
    # X3 tries to get back to the wing from the corner side: too far
    p.move('X3', r3(c - 0.1), [toward(EARLY, (-5.25, 6.55), 2.3)], 'sprint', vmax=5.4, tag='tries to recover: too late')
    p.guard('X3', 'O3', r3(c - 0.1))
    p.act('O3', {'from': r3(c + 0.2), 'to': r3(c + 0.45), 'type': 'face', 'face': 'rim'})
    p.shot('O3', r3(c + 0.5), three=True, make=True)
    p.move('X4', r3(rel + 0.35), [(-0.4, 2.55)], 'adjust', tag='still on the driver side')
    p.move('X1', r3(rel + 0.2), [(-0.3, 7.9)], 'adjust', tag='back to his man')
    p.claim(type='open', player='O3', at='shot', min=2.2, says='the split defender guessed the corner: open wing three')
    return reg(p, branch='LM_TOO_EARLY',
               taught=[{'x': 'X3', 't0': r3(t_g), 't1': 30.0, 'why': 'the mistake the reel teaches: guesses the corner too early'},
                       {'x': 'X4', 't0': 0.0, 't1': 30.0, 'why': 'low man: correct help at the rim'}])


def right(pid='lab-lm-right-v4', title='Split two: stay between, read the pass, close out; the low man recovers', hold=None):
    p, t_pick = shared(pid, title)
    p.act('X3', {'from': r3(p.marks['SPLIT_SET']), 'to': r3(t_pick + 0.55), 'type': 'stance', 'face': 'O2', 'width': 1.0, 'dip': 0.08})
    if hold:
        return reg(p, end=r3(t_pick + hold), branch='LM_DILEMMA')
    rel = r3(t_pick + 0.55)
    c = pass_wing(p, rel)
    p.mark('PASS_WING', rel)
    p.mark('WING_CATCH', c)
    # X3 leaves on the release (ball in the air): sprint, then chop steps, high hand
    t3 = r3(rel + 0.12)
    e3, v3 = flow(p, 'X3', t3, [toward(WING_CO, SPLIT, 0.85)], v0=0.2, vmax=5.2, v_end=1.6, acc=7.0, dec=6.0,
                  hold_ball=False)
    e3b, _ = flow(p, 'X3', r3(e3), [WING_CO], v0=v3, vmax=v3, v_end=0.0, acc=3.0, dec=4.2, hold_ball=False)
    p.mark('CLOSEOUT', t3)
    p.mark('CLOSEOUT_SET', e3b)
    p.act('X3', {'from': r3(e3 - 0.1), 'to': r3(e3b + 1.0), 'type': 'contest', 'face': 'O3'})
    p.guard('X3', 'O3', t3)
    # X4 releases the help once the ball has left the paint and recovers to the corner
    t4 = r3(rel + 0.22)
    e4, v4 = flow(p, 'X4', t4, [(-0.6, 2.35), (-3.4, 2.05), toward(CORNER_CO, (-3.4, 2.05), 0.8)], v0=0.0, vmax=5.4, v_end=1.4, acc=6.8,
                  dec=6.0, hold_ball=False)
    e4b, _ = flow(p, 'X4', r3(e4), [CORNER_CO], v0=v4, vmax=v4, v_end=0.0, acc=3.0, dec=4.6, hold_ball=False)
    p.mark('LOWMAN_RECOVER', t4)
    p.mark('LOWMAN_HOME', e4b)
    p.act('X4', {'from': r3(e4b - 0.1), 'to': r3(e4b + 0.9), 'type': 'stance', 'face': 'O3', 'width': 1.05})
    p.guard('X4', 'O4', t4)
    p.move('X1', r3(rel + 0.2), [(-0.5, 7.95)], 'adjust', tag='back to his man, sees the ball')
    p.move('X5', r3(rel + 0.3), [(4.6, 2.5)], 'adjust', tag='ball reversed: sinks toward the help')
    # O3 is contested: holds the ball (jab), no clean three
    p.act('O3', {'from': r3(c + 0.2), 'to': r3(c + 1.2), 'type': 'catchReady', 'face': 'rim'})
    p.mark('COVERED', r3(max(e3b, e4b)))
    return reg(p, end=r3(max(e4b, e3b) + 0.9), branch='LM_SPLIT_TWO',
               taught=[{'x': 'X3', 't0': r3(p.marks['SPLIT_START']), 't1': 30.0, 'why': 'split two: between corner and wing'},
                       {'x': 'X4', 't0': 0.0, 't1': 30.0, 'why': 'low man: help, then recover to the corner'}])


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    wrong()
    right()
    json.dump(ALL, open(os.path.join(OUT, 'lmpair-index.json'), 'w'), indent=1)
    for k, v in ALL.items():
        print(k, round(v['duration'], 2), {m: round(t, 2) for m, t in v['marks'].items()})
