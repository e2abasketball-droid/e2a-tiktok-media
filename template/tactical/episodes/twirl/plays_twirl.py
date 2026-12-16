#!/usr/bin/env python3
"""E2A BASKETBALL - THE TWIRL ACTION (owner master brief 15 Dec 2026 14:34Z): "EXPECTATION VS. REALITY".

A diagonal stagger on the right side. The defence expects O2 (the shooter) to run off BOTH screens to the right slot.
He curls around the FIRST screen (O4) toward the basket instead; O4, the first screener, then TWIRLS: releases, turns,
runs off the SECOND screen (O5) and becomes the perimeter threat. The protagonist is O4; the defender on trial is X4.

  TWIRL_CURL_DECISION_FRAME (detected on the tracks, not typed: the first instant after O2 passes O4's body at which his
  velocity points at the rim (> 0.55 of his speed toward the basket) = the curl becomes a real interior threat) = the FORK
  = TWIRL_SHARED_DECISION_STATE. Before it X4 stands on the HIGH side of O4 (he expects the cutter to come up to the second
  screen and is ready to bump him: a real stagger coverage), with his head on O2. At the fork he commits:
    help  (TWIRL_HELP_BRANCH)  X4 steps down into the lane and walls the curl (the pass to O2 is taken away). O4 reads it,
          releases the screen, turns his head to O5, plants, rotates hips/torso and runs off O5's screen to the right wing.
          X4's recovery path runs into O5 (contact) and he goes around; X5 shows a half step on O4's exit, then has to go
          back to O5 who steps into the lane. O1 delivers on time; O4 squares up, catch-and-shoot three, X4's closeout
          arrives late (contested, not free).
    stay  (TWIRL_STAY_BRANCH)  X4 stays attached to O4 (rides him to the second screen). Nobody walls the curl: O1 hits O2
          on the move (pass to his anticipated catch point), two-step finish at the rim. X2 trails one step behind after
          the first screen, the weak-side low man X3 rotates and contests late, X5 sinks one step. Contested layup.
Coach frame: x metres right of the basket line seen from half court, y from the baseline, rim (0, 1.575).
Real reference: owner screen recording 15 Dec (Cleveland vs Miami, src 17.0-23.0: the curl around the first screener at
18.2-18.8, the first screener runs off the second screen 19.2-19.6, catch on the wing 20.0, hard closeout + shot fake
20.6-21.4, jumper 22.0). See E2A_Twirl_Real_Motion_Reference.json.
  python3 tactical/episodes/twirl/plays_twirl.py -> tactical/plays/twirl-{help,stay}.json + plays-index.json
                                                     + twirl-shared-state.json (TWIRL_SHARED_DECISION_STATE)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'learn', 'lib'))
from playkit import r3, catmull, arclen, at_s, R4, RIM  # noqa: E402
from helpkit import chase, smooth_tracks  # noqa: E402
from hammerkit import HammerPlay  # noqa: E402
from decisionkit import Decision  # noqa: E402
from defassign import Assign, shared_state  # noqa: E402
sys.path.insert(0, os.path.join(HERE, '..', 'veer'))
from plays_veer_v2 import flow  # noqa: E402  (velocity-continuous run, Veer V2)

PLAYS = os.path.join(HERE, '..', '..', 'plays')
S1 = (2.55, 3.45)            # FIRST screen (O4): right lane line, diagonal stagger, low
S2 = (4.05, 6.0)             # SECOND screen (O5): above the right elbow extended, high (2.9 m along the diagonal)
OFF = {'O1': (-1.45, 8.75), 'O2': (4.75, 1.15), 'O3': (-6.7, 1.5), 'O4': (1.75, 2.85), 'O5': (3.35, 6.55)}
DEF = {'X1': (-1.25, 7.85), 'X2': (3.95, 1.7), 'X3': (-5.25, 2.65), 'X4': (1.55, 3.55), 'X5': (3.15, 5.6)}
NUMS = {'O1': '1', 'O2': '2', 'O3': '3', 'O4': '4', 'O5': '5', 'X1': '11', 'X2': '12', 'X3': '13', 'X4': '14', 'X5': '15'}
BODIES = {'O1': [1.88, 0.9], 'O2': [1.96, 0.9], 'O3': [1.98, 0.93], 'O4': [2.05, 1.0], 'O5': [2.09, 1.08],
          'X1': [1.86, 0.91], 'X2': [1.97, 0.92], 'X3': [1.95, 0.94], 'X4': [2.06, 1.02], 'X5': [2.10, 1.1]}
ROLES = {'O1': 'Ball handler and passer (reads X4)', 'O2': 'Original shooter / cutter (curls inside)', 'O3': 'Weak-side spacer (left corner)',
         'O4': 'FIRST screener -> second scoring threat (THE PROTAGONIST)', 'O5': 'Second screener (high)',
         'X1': 'Guards O1 (on the ball)', 'X2': 'Guards O2 (chases the cutter)', 'X3': 'Guards O3 (weak-side low man)',
         'X4': "Guards O4 (THE DECISION: help on the curl or stay home)", 'X5': 'Guards O5 (second screener)'}
EXPECTED = [(3.35, 3.55), (3.6, 5.15), (3.45, 6.55), (2.75, 7.85)]   # the route the defence EXPECTS for O2 (both screens -> right slot)
CURL = [(4.5, 1.85), (3.55, 2.85), (3.35, 3.75), (3.0, 4.55), (2.0, 4.8), (0.95, 4.15)]
O4_TWIRL = [(3.1, 4.15), (4.0, 4.85), (4.95, 5.5), (5.35, 6.45), (5.05, 7.35)]  # O4: off O5's low (baseline) shoulder, lifts to the right wing
WING = (5.05, 7.35)          # O4 catch: 7.6 m from the rim (FIBA arc 6.75 m)
O1_SPOT = (0.25, 8.45)       # O1 dribbles to the middle of the floor (both passing lanes open)
INDEX, STATE = {}, {}


def ev(p, name, t, player, **kw):
    p.events.append({'type': name, 't': r3(t), 'player': player, **kw})
    p.mark(name.lower(), t)


def make(pid, title):
    p = HammerPlay(pid, title)
    p.secure_catch = 0.3
    p.concept = 'e2a-twirl-action'
    p.start(dict(OFF), dict(DEF), ball='O1')
    for k, v in ROLES.items():
        p.role(k, v)
    p.A = Assign(p)
    return p


def curl_frame(p, t0, t1, dt=0.02):
    """TWIRL_CURL_DECISION_FRAME from the tracks: after O2's closest approach to O4, the first t where O2's velocity has a
    component toward the rim > 0.55 of his speed (his run has turned to the basket)"""
    mv, m4 = p.m['O2'], p.m['O4']
    ts = [t0 + i * dt for i in range(int((t1 - t0) / dt))]
    dmin, tmin = 9, t0
    for t in ts:
        a, b = mv.at(t), m4.at(t)
        d = math.hypot(a[0] - b[0], a[1] - b[1])
        if d < dmin:
            dmin, tmin = d, t
    for t in ts:
        if t < tmin:
            continue
        a, b = mv.at(t - 0.04), mv.at(t + 0.04)
        vx, vy = (b[0] - a[0]) / 0.08, (b[1] - a[1]) / 0.08
        sp = math.hypot(vx, vy)
        q = mv.at(t)
        rx, ry = RIM[0] - q[0], RIM[1] - q[1]
        L = math.hypot(rx, ry)
        if sp > 1.5 and (vx * rx + vy * ry) / (sp * L) > 0.55:
            return r3(t), {'o2_o4_closest_m': r3(dmin), 'closest_t': r3(tmin), 'o2_speed': r3(sp), 'o2_pos': [r3(q[0]), r3(q[1])]}
    return None, {}


def stem(p):
    A = p.A
    # ---- SETUP 0.00-0.60: O1 controlled dribble to the middle (chest to the rim), the two screeners set the diagonal stagger
    p.dribble('O1', 0.0, 1.25, [(-0.6, 8.6), O1_SPOT], kind='adjust')
    e4 = p.move('O4', 0.0, [(2.2, 3.15), S1], 'jog', dur=0.85, tag='steps up to the lane line: FIRST screen, chest to the baseline corner')
    t_set1 = r3(e4 + 0.02)
    ev(p, 'FIRST_SCREEN_FEET_PLANTED', t_set1, 'O4', pos=list(S1))
    e5 = p.move('O5', 0.0, [(3.7, 6.3), S2], 'adjust', dur=0.6, tag='walks down to the SECOND screen spot (high), chest to the lane')
    t_set2 = r3(e5 + 0.02)
    ev(p, 'SECOND_SCREEN_FEET_PLANTED', t_set2, 'O5', pos=list(S2))
    p.move('X4', 0.1, [(1.7, 3.6)], 'adjust', tag='high side of O4: expects the cutter to come up to the second screen, head on O2')
    A.set(0.1, 'X4', 'O4', 'OFF_BALL', cover='high-side', note='between O4 and the second screen, ready to bump the cutter going up')
    p.move('X5', 0.2, [(3.4, 5.25)], 'adjust', tag='inside O5, sees ball and screener')
    p.move('X1', 0.15, [(-0.85, 7.8), (-0.6, 7.7)], 'shuffle', tag='on the ball, mirrors the dribble (shades the middle-left)')
    p.move('X3', 0.3, [(-4.5, 2.85)], 'adjust', tag='weak-side low man: one step toward the lane')
    p.move('O3', 0.4, [(-6.72, 1.45)], 'adjust', tag='holds the corner')
    # ---- THE CUT: O2 sets up his man (short jab toward the baseline), then sprints up the outside of the first screen
    ev(p, 'CUTTER_SETUP', 0.15, 'O2')
    p.move('O2', 0.15, [(4.95, 0.95)], 'adjust', dur=0.3, tag='jab step toward the baseline (sells the corner)')
    p.move('X2', 0.15, [(4.15, 1.05)], 'adjust', dur=0.55, tag='reacts to the jab, stays attached')
    t_go = r3(p.m['O2'].t + 0.02)
    ev(p, 'CUTTER_ACCELERATION', t_go, 'O2')
    e2, p.v_curl = flow(p, 'O2', t_go, CURL, v0=0.6, vmax=5.2, v_end=3.8, acc=6.0, hold_ball=False)
    p.m['O2'].moves[-1]['tag'] = 'up the outside of O4 (shoulder to shoulder), CURLS round the top toward the rim (keeps his speed)'
    T, info = curl_frame(p, t_go, e2)
    assert T is not None, 'no curl frame found'
    p.curl_info = info
    p.t_cut_end = e2
    # X2 chases the cutter: trails, his line runs into the first screen (contact), he goes UNDER (the short way) after it
    x2a = p.move('X2', r3(t_go + 0.3), [(4.2, 1.7), (3.5, 2.7)], 'run', dur=0.95, tag='chases O2 up the outside: runs into O4')
    t_hit = r3(x2a)
    p.screen('O4', 'X2', t_set1, r3(T + 0.32), contact=t_hit, kind='stagger', label='screen1')
    A.set(t_hit, 'X2', 'O2', 'SCREEN_NAVIGATION', cover='chase', note='hits the first screen')
    ev(p, 'FIRST_SCREEN_CONTACT', t_hit, 'X2', screener='O4')
    p.x2_end, p.x2_v = flow(p, 'X2', r3(t_hit + 0.3), [(3.0, 2.5), (2.2, 2.55), (1.35, 2.95)], v0=0.3, vmax=4.4, v_end=3.2, acc=5.0, hold_ball=False)
    p.m['X2'].moves[-1]['tag'] = 'bounced: goes under the screener to find the curl, one step behind'
    ev(p, 'CURL_COMMIT', T, 'O2', **info)
    ev(p, 'TWIRL_CURL_DECISION_FRAME', T, 'O2', **info)
    p.mark('decision', T)
    ev(p, 'DEFENSIVE_DECISION', T, 'X4', question='help on the curl or stay home with the first screener')
    return {'stem': 'Diagonal stagger: O4 low (first), O5 high (second). O2 runs up the outside of O4 and CURLS to the rim -> FORK at the '
                    'data-detected curl frame: X4 helps inside or stays home with O4'}


def o4_twirl(p, T, delay, help_read=True):
    """O4: holds the first screen until O2 is past, reads X4, releases, head to O5, plants, rotates, runs off the second screen"""
    t_rel = r3(T + delay)
    ev(p, 'FIRST_SCREEN_RELEASE', t_rel, 'O4')
    p.act('O4', {'type': 'face', 'face': 'O5', 'from': r3(t_rel - 0.12), 'to': r3(t_rel + 0.35)})   # head turns to the second screen first
    ev(p, 'O4_HEAD_TURN', r3(t_rel - 0.12), 'O4')
    ev(p, 'O4_PLANT_AND_TURN', r3(t_rel + 0.12), 'O4')
    e = p.move('O4', t_rel, O4_TWIRL, 'cut', vmax=5.4, tag='TWIRL: releases, plants, rotates hips and torso, runs off O5 to the right wing')
    ev(p, 'SECOND_SCREEN_USED', r3(t_rel + 0.55), 'O4', screener='O5')
    return t_rel, e


def b_help(p, T, _):
    """A - X4 HELPS INSIDE on the curl: the first screener becomes the shooter"""
    A = p.A
    ev(p, 'X4_HELP_COMMIT', T, 'X4')
    A.set(T, 'X4', 'O4', 'HELP', cover='help', partner='O2', note='steps down into the lane and walls the curl')
    p.call(r3(T + 0.05), 'X4', 'HELP!')
    flow(p, 'X4', r3(T + 0.02), [(1.45, 3.75), (1.25, 3.72)], v0=0.2, vmax=2.8, v_end=0.0, acc=6.0, dec=6.0, hold_ball=False)   # (owner 16 Dec) bigger help step
    p.m['X4'].moves[-1]['tag'] = 'HELP: steps into the lane, chest to the curl, hands wide'
    # (owner 16 Dec) OVER-HELP: once the curl has gone by, X4 keeps sinking with the ball-side traffic (eyes on O2), a bigger move
    flow(p, 'X4', r3(p.m['X4'].t + 0.08), [(0.95, 3.85), (0.6, 3.95)], v0=0.0, vmax=2.4, v_end=0.0, acc=5.0, dec=5.0, hold_ball=False)
    p.m['X4'].moves[-1]['tag'] = 'OVER-HELPS: keeps sinking into the lane, eyes on the cutter'
    # O2 meets the wall: continues through the lane and clears to the weak side (still a threat, no pass)
    e2, _v = flow(p, 'O2', p.t_cut_end, [(0.2, 2.75), (-1.6, 1.8), (-2.9, 1.6)], v0=p.v_curl, vmax=4.6, v_end=0.0, dec=4.0, hold_ball=False, lead=0.4)
    p.m['O2'].moves[-1]['tag'] = 'walled by X4: keeps running through the lane, clears to the weak-side short corner'
    flow(p, 'X2', p.x2_end, [(0.35, 2.3), (-1.2, 1.85), (-2.3, 1.9)], v0=p.x2_v, vmax=4.4, v_end=0.0, dec=4.0, hold_ball=False, lead=0.3)
    p.m['X2'].moves[-1]['tag'] = 'trails the curl through the lane'
    A.set(r3(T + 0.4), 'X2', 'O2', 'RECOVER', cover='chase', note='trails the curl through the lane')
    # O4 reads the help: releases and twirls
    t_rel, e4 = o4_twirl(p, T, 0.3)
    p.screen('O5', 'X4', p.marks['second_screen_feet_planted'], r3(e4 + 0.2), contact=None, kind='stagger', label='screen2')
    scr2 = p.screens[-1]
    # X4: sees O4 leave, recovers: his line runs into O5 (contact), goes around the bottom, late closeout
    t_rec = r3(max(p.m['X4'].t + 0.12, t_rel + 0.5))   # (owner 16 Dec) X4 reacts later to O4's release
    x4a, x4v = flow(p, 'X4', t_rec, [(1.6, 4.1), (2.6, 4.75), (3.35, 5.15)], v0=0.25, vmax=4.8, v_end=1.0, acc=6.0, dec=6.5, hold_ball=False)
    p.m['X4'].moves[-1]['tag'] = 'recovers to O4: his line runs into the second screen'
    t_hit = r3(x4a)
    p.screens[-1]['contact'] = t_hit
    p.act('X4', {'type': 'bump', 'from': r3(t_hit - 0.04), 'to': r3(t_hit + 0.32)})
    A.set(t_rec, 'X4', 'O4', 'RECOVER', cover='help')
    A.set(t_hit, 'X4', 'O4', 'SCREEN_NAVIGATION', cover='help', note='hits the second screen')
    ev(p, 'SECOND_SCREEN_CONTACT', t_hit, 'X4', screener='O5')
    # X5: stays with the screener (no switch): a half step up as O4 comes off (sees him), then he must stay on O5's dive
    t_tag = r3(t_rel + 0.3)
    p.move('X5', t_tag, [(2.85, 5.95)], 'adjust', dur=0.5, tag='sees O4 come off, half step up, stays between O5 and the rim')
    A.set(t_tag, 'X5', 'O5', 'OFF_BALL', cover='stay-home', note='no switch: O5 is a dive threat as soon as he releases')
    # the pass: O1 sees the empty wing, delivers so the ball meets O4's hands at the catch spot
    rel = r3(max(e4 - 0.6, p.tb + 0.05))
    c = p.pass_('O1', 'O4', rel, style='chest', fl=0.72, mark='pass')
    ev(p, 'PASS_RELEASE', rel, 'O1', to='O4')
    ev(p, 'PASS_CATCH', c, 'O4')
    p.act('O4', {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.35), 'to': r3(c + 0.5)})   # hands ready + squares up before the ball
    ev(p, 'O4_HANDS_READY', r3(c - 0.35), 'O4')
    flow(p, 'X4', r3(t_hit + 0.25), [(4.45, 5.25), (4.75, 6.7)], v0=0.6, vmax=4.6, v_end=0.3, acc=6.0, dec=6.5, hold_ball=False)
    p.m['X4'].moves[-1]['tag'] = 'around O5: late closeout, high hand'
    A.set(r3(max(c - 0.1, t_hit + 0.05)), 'X4', 'O4', 'CONTEST', cover='help')
    p.act('X4', {'type': 'contest', 'face': 'O4', 'from': r3(max(c + 0.15, t_hit + 0.75)), 'to': r3(max(c + 1.0, t_hit + 1.5))})   # (owner 16 Dec) hand goes up late
    s_rel = r3(c + 0.45)
    s_in = p.shot('O4', s_rel, three=True)
    ev(p, 'SHOT_RELEASE', s_rel, 'O4')
    ev(p, 'SHOT_FINISH', s_in, 'O4')
    p.move('O5', r3(max(scr2['t_off'] + 0.02, t_hit + 0.35)), [(3.2, 4.7)], 'adjust', tag='releases the screen, dives into the lane (rebound / seal)')
    p.move('X5', r3(max(p.m['X5'].t + 0.02, scr2['t_off'])), [(2.6, 4.2)], 'adjust', tag='goes with the dive')
    p.move('X1', r3(rel + 0.1), [(-0.2, 7.35)], 'adjust', tag='drops after the pass')
    p.move('X3', r3(T + 0.3), [(-3.4, 2.4)], 'adjust', tag='low man: sinks to the lane as the curl comes')
    p.move('X3', r3(p.m['X3'].t + 0.3), [(-4.4, 2.6)], 'adjust', tag='back toward O3 after the pass')
    p.move('O1', r3(c + 0.3), [(0.6, 9.2)], 'adjust', tag='safety')
    p.claim(type='open', player='O4', at='pass_c', min=1.3, says='Help: the first screener is free off the second screen at the catch')
    return {'defence_t': T, 'reaction_t': r3(t_rel), 'advantage_t': r3(T + 0.5), 'opportunity_t': rel, 'end': r3(s_in + 1.0),
            'lanes': [{'src': 'O1', 'dst': 'O4', 't': rel, 'clear': 0.9, 'ignore': ['X1']}], 'corridors': [], 'offence_shared_until': r3(T)}


def b_stay(p, T, _):
    """B - X4 STAYS HOME with the first screener: the curl attacks the rim"""
    A = p.A
    ev(p, 'X4_STAY_COMMIT', T, 'X4')
    A.set(T, 'X4', 'O4', 'STAY_ATTACHED', cover='stay', note='stays attached to O4 (top side), gives up the curl')
    p.call(r3(T + 0.05), 'X4', 'STAY!')
    p.move('X4', r3(T + 0.02), [(2.15, 4.0)], 'shuffle', tag='STAY: hips to O4, top side, ready for the twirl')
    # the pass to the curl: aimed at O2's anticipated catch point, in front of him
    rel = r3(max(T + 0.42, p.tb + 0.05))
    ev(p, 'O1_READS_STAY', r3(rel - 0.1), 'O1')
    flow(p, 'O2', p.t_cut_end, [(0.75, 3.15), (0.5, 2.45)], v0=p.v_curl, vmax=3.4, v_end=2.6, hold_ball=False, over=0.25, lead=0.4)
    p.m['O2'].moves[-1]['tag'] = 'nobody walls the curl: keeps attacking the rim, hands ready'
    c = p.pass_('O1', 'O2', rel, style='bounce', fl=0.62, mark='pass')
    ev(p, 'PASS_RELEASE', rel, 'O1', to='O2')
    ev(p, 'PASS_CATCH', c, 'O2')
    A.set(r3(rel + 0.1), 'X2', 'O2', 'RECOVER', cover='chase', note='one step behind after the first screen')
    lay_in = p.layup('O2', c, finish=(0.6, 1.05), v_gather=2.9)
    ev(p, 'LAYUP_RELEASE', p.marks['layup'], 'O2')
    ev(p, 'SHOT_FINISH', lay_in, 'O2')
    flow(p, 'X2', p.x2_end, [(0.95, 2.7), (0.8, 1.95)], v0=p.x2_v, vmax=4.6, v_end=1.0, hold_ball=False, lead=0.3)
    p.m['X2'].moves[-1]['tag'] = 'one step behind the curl, chases to the rim'
    # weak-side low man rotates and contests late; X5 sinks one step and stays with O5
    t_help = r3(T + 0.25)
    A.set(t_help, 'X3', 'O3', 'HELP', note='low man: rotates to the rim on the curl')
    p.move('X3', t_help, [(-2.6, 2.1), (-0.85, 1.85)], 'run', vmax=4.8, tag='rotates from the weak side to the rim')
    A.set(r3(p.marks['layup'] - 0.25), 'X3', 'O3', 'CONTEST')
    p.act('X3', {'type': 'contest', 'face': 'O2', 'from': r3(p.marks['layup'] - 0.25), 'to': r3(lay_in + 0.2)})
    p.move('X5', r3(T + 0.3), [(2.35, 5.35)], 'adjust', tag='sinks one step toward the curl, stays with O5')
    A.set(r3(T + 0.3), 'X5', 'O5', 'OFF_BALL', note='sinks one step, responsibility stays O5')
    # O4 still runs the twirl (a real second threat): X4 rides him over the top of the second screen
    t_rel, e4 = o4_twirl(p, T, 0.4)
    p.screen('O5', 'X4', p.marks['second_screen_feet_planted'], r3(e4 + 0.1), contact=None, kind='stagger', label='screen2', hit=False)
    p.move('X4', r3(max(p.m['X4'].t + 0.02, t_rel + 0.08)), [(3.3, 4.3), (4.3, 4.95), (5.15, 5.75), (5.45, 6.6)], 'run', vmax=5.2,
           tag='rides O4 over the top of the second screen (attached, no help)')
    p.move('O3', r3(lay_in - 0.5), [(-6.6, 1.7)], 'adjust', tag='spaced in the corner')
    p.move('O1', r3(rel + 0.4), [(0.3, 8.9)], 'adjust', tag='safety after the pass')
    p.move('X1', r3(rel + 0.1), [(0.5, 7.25)], 'adjust', tag='drops after the pass')
    p.claim(type='near', a='O2', b='X3', at='layup', max=1.9, says='Stay: the curl reaches the rim, the low man contests late')
    return {'defence_t': T, 'reaction_t': r3(T + 0.1), 'advantage_t': r3(T + 0.15), 'opportunity_t': rel, 'end': r3(lay_in + 1.0),
            'lanes': [{'src': 'O1', 'dst': 'O2', 't': rel, 'clear': 0.9, 'ignore': ['X1']}], 'corridors': [], 'offence_shared_until': r3(T)}


def post(d):
    smooth_tracks(d, keep=('O1', 'O2', 'O4', 'X2', 'X4', 'O5'))
    for pl in d['players']:
        pl['num'] = NUMS[pl['id']]
    d['kitSet'] = 'veer'
    d['bodies'] = BODIES
    d['v33pivotRate'] = True
    d['v33faceUp'] = True            # 003/004 engine fix (f84af62f + 0ce72935): the ball handler keeps his chest to the rim
    d['v33autoClip'] = False         # every player drawn by his compiled V3.3 body (no legacy screen-roll take)
    d['expectedRoute'] = {'player': 'O2', 'pts': [list(OFF['O2'])] + [list(q) for q in EXPECTED],
                          'note': 'HYPOTHETICAL route the defence expects (both screens). Drawn dashed; never animated (no duplicate O2).'}
    d['twirlSource'] = 'Owner screen recording 15 Dec 2026 (Italian title card definition + NBA possessions); didactic reconstruction'


class D2(Decision):
    def build(self, post=None):
        out = {}
        for i, b in enumerate(self.branches):
            pid = f'{self.group}-{b["key"]}'
            p = self.make(pid, f'{self.title} | {b["label"]}')
            info = self.stem(p) or {}
            fork = p.marks[self.fork_mark]
            STATE[b['key']] = shared_state(p, fork, p.A, {'name': 'TWIRL_SHARED_DECISION_STATE', 'curl': p.curl_info})
            ev_ = b['fn'](p, fork, info) or {}
            p.finish(end=ev_.get('end'))
            d = p.to_dict()
            if post:
                post(d)
            from playkit import ball_rules
            ball_rules(d)
            p.A.write(d)
            d['branch'] = {'group': self.group, 'read': b['key'], 'index': i, 'label': b['label'], 'result': b['result'], 'fork': r3(fork),
                           'offenceSharedUntil': r3(ev_.get('offence_shared_until', fork)), 'defence': b['defence'], 'answer': b['answer']}
            d['decision'] = {'engine': 'E2A Tactical Branching System (decisionkit) + Defensive Assignment Controller (defassign.py)',
                             'group': self.group, 'fork': r3(fork), 'forkEvent': 'TWIRL_CURL_DECISION_FRAME', 'stem': info.get('stem', ''),
                             'events': {k: v for k, v in ev_.items() if k.endswith('_t')},
                             'lanes': ev_.get('lanes', []), 'corridors': ev_.get('corridors', []), 'frozenOk': ev_.get('frozen_ok', []),
                             'advantage': b['advantage'], 'opportunity': b['opportunity'], 'branches': [x['key'] for x in self.branches],
                             'decisionMaker': 'X4'}
            out[pid] = d
        return out


def build():
    D = D2('twirl', stem, 'decision', make, title='E2A The Twirl Action')
    D.branch('help', 'HELP', b_help, result='three_point_shot', defence='X4 helps inside on the curl',
             answer='O4 releases, twirls off the second screen (O5) and catches for a three',
             advantage='X4 is in the lane and his recovery runs into the second screen', opportunity='catch-and-shoot three on the right wing (late contest)')
    D.branch('stay', 'STAY HOME', b_stay, result='drive_finish', defence='X4 stays attached to O4',
             answer='O1 hits the curl on the move, O2 attacks the rim', advantage='nobody walls the curl: X2 one step behind after the first screen',
             opportunity='layup, contested late by the weak-side low man')
    plays = D.write(PLAYS, post=post)
    for pid, d in plays.items():
        INDEX[pid] = {'title': d['title'], 'duration': d['duration'], 'marks': d['marks'], 'decision': d['decision'], 'branch': d['branch'],
                      'events': d['learnMeta'].get('events', []), 'screens': d['learnMeta'].get('screens', [])}
    json.dump(INDEX, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    json.dump(STATE, open(os.path.join(HERE, 'twirl-shared-state.json'), 'w'), indent=1)
    return INDEX


if __name__ == '__main__':
    for k, v in build().items():
        print(k, v['duration'], 'fork', v['branch']['fork'], {m: t for m, t in v['marks'].items()})
