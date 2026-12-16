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
from athletics import aflow, help_target, recover, PROFILES  # noqa: E402  (Twirl V2: athletic acceleration + help/recovery controllers)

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
CURL_STEM = [(4.45, 1.9), (3.6, 3.0), (3.3, 3.95), (2.85, 4.62), (2.0, 4.86), (1.3, 4.5)]   # V2: the stem stops just after the commitment
O2_WALLED = [(0.55, 4.32), (-0.45, 4.02), (-1.7, 2.7), (-2.75, 1.85)]   # HELP: walled, bends over the top of X4, clears weak side
O2_STAY = [(0.75, 3.75), (0.6, 2.9), (0.45, 2.35)]                       # STAY: straight to the rim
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
    """SHARED STEM (identical in both branches up to TWIRL_CURL_COMMITMENT_FRAME). V2: event-driven - every player reacts to
    the cut (O1 reads, O4 prepares, O5 sets, X2 chases, X4 prepares his help stance), the curl is an athletic aflow."""
    A = p.A
    # ---- SETUP: O1 live dribble to the middle (chest to the rim, varied cadence = v33dribbleVar), reads the cut
    p.dribble('O1', 0.0, 1.25, [(-0.6, 8.6), O1_SPOT], kind='adjust')
    look(p, 'O1', 0.55, 'O2', 0.3)                 # reads the cutter coming off the first screen
    e4 = p.move('O4', 0.0, [(2.2, 3.15), S1], 'jog', dur=0.85, tag='steps up to the lane line: FIRST screen, chest to the baseline corner')
    t_set1 = r3(e4 + 0.02)
    ev(p, 'FIRST_SCREEN_FEET_PLANTED', t_set1, 'O4', pos=list(S1))
    p.act('O4', {'type': 'screen', 'from': t_set1, 'to': 1.95})
    look(p, 'O4', 0.6, 'O2', 0.3)                  # the screener watches his cutter come
    e5 = p.move('O5', 0.0, [(3.7, 6.3), S2], 'adjust', dur=0.6, tag='walks down to the SECOND screen spot (high), chest to the lane')
    t_set2 = r3(e5 + 0.02)
    ev(p, 'SECOND_SCREEN_FEET_PLANTED', t_set2, 'O5', pos=list(S2))
    look(p, 'O5', 0.7, 'O4', 0.4)
    p.move('X4', 0.1, [(1.7, 3.6)], 'adjust', tag='high side of O4: expects the cutter to come up to the second screen')
    A.set(0.1, 'X4', 'O4', 'OFF_BALL', cover='high-side', note='between O4 and the second screen, sees man, cutter and ball')
    look(p, 'X4', 0.35, 'O2', 0.3)
    look(p, 'X4', 1.0, 'O4', 0.25)
    p.move('X5', 0.2, [(3.45, 5.45)], 'adjust', tag='inside O5 (lateral slide), sees ball and screener')
    look(p, 'X5', 0.5, 'O1', 0.3)
    p.move('X1', 0.15, [(-0.85, 7.8), (-0.6, 7.7)], 'shuffle', tag='on the ball, mirrors the dribble (shades the middle-left)')
    p.move('X3', 0.3, [(-4.5, 2.85)], 'adjust', tag='weak-side low man: one step toward the lane')
    look(p, 'X3', 0.6, 'O2', 0.4)
    p.move('O3', 0.4, [(-6.72, 1.45)], 'adjust', tag='holds the corner')
    look(p, 'O3', 0.5, 'O1', 0.4)
    # ---- THE CUT: jab toward the baseline, then an ATHLETIC curl (aflow 'curl': accelerates, short strides into the screen,
    # curvature-limited turn round O4's top shoulder, explodes toward the rim) - head finds the passer as he turns
    ev(p, 'CUTTER_SETUP', 0.15, 'O2')
    p.move('O2', 0.15, [(4.95, 0.95)], 'adjust', dur=0.3, tag='jab step toward the baseline (sells the corner)')
    # V2: the jab is a real step toward the baseline (chest with the step); head stays on O1 (look act), no back-run
    look(p, 'O2', 0.1, 'O1', 0.35)
    p.move('X2', 0.15, [(4.15, 1.05)], 'adjust', dur=0.55, tag='reacts to the jab, stays attached')
    t_go = r3(p.m['O2'].t + 0.02)
    ev(p, 'CUTTER_ACCELERATION', t_go, 'O2')
    e2, p.v_curl, _ = aflow(p, 'O2', t_go, CURL_STEM, 'curl', v0=0.6, v_end=4.6, tag='CURL: accelerates up the outside of O4, short strides at the screen, turns tight round the top, explodes to the rim')
    T, info = curl_frame(p, t_go, e2)
    assert T is not None, 'no curl frame found'
    assert T < e2 - 0.05, ('curl commitment must happen inside the stem piece', T, e2)
    p.curl_info = info
    p.dribble('O1', 1.25, T, [(O1_SPOT[0] + 0.12, O1_SPOT[1] - 0.06)], kind='adjust')   # small settle step to the fork: protects the ball, keeps the angle
    p.t_cut_end = e2
    look(p, 'O2', r3(T - 0.05), 'O1', 0.25)          # runs to the rim, eyes on the passer
    # X2 chases the cutter: trails, runs into the first screen (contact), goes UNDER after it
    x2a = p.move('X2', r3(t_go + 0.3), [(4.2, 1.7), (3.5, 2.7)], 'run', dur=0.95, tag='chases O2 up the outside: runs into O4')
    t_hit = r3(x2a)
    p.screen('O4', 'X2', t_set1, r3(T + 0.32), contact=t_hit, kind='stagger', label='screen1')
    A.set(t_hit, 'X2', 'O2', 'SCREEN_NAVIGATION', cover='chase', note='hits the first screen')
    ev(p, 'FIRST_SCREEN_CONTACT', t_hit, 'X2', screener='O4')
    p.x2_end, p.x2_v = flow(p, 'X2', r3(t_hit + 0.3), [(3.0, 2.5), (2.2, 2.5), (1.55, 2.75)], v0=0.3, vmax=4.4, v_end=3.2, acc=5.0, hold_ball=False)
    p.m['X2'].moves[-1]['tag'] = 'bounced: goes under the screener to find the curl, one step behind'
    # X4 HELP_PREPARATION (T - 0.30): weight to the inside foot, stance lowers, head on the cutter (both branches)
    A.set(r3(T - 0.3), 'X4', 'O4', 'HELP_PREPARATION', cover='high-side', note='reads the curl: weight to the paint-side foot')
    p.move('X4', r3(T - 0.3), [(1.6, 3.57)], 'adjust', dur=0.28, tag='HELP PREPARATION: weight shift toward the paint, lower stance')
    look(p, 'X4', r3(T - 0.32), 'O2', 0.2)
    look(p, 'O1', r3(T - 0.25), 'X4', 0.25)         # the read: the passer watches the decision defender
    ev(p, 'CURL_COMMIT', T, 'O2', **info)
    ev(p, 'TWIRL_CURL_COMMITMENT_FRAME', T, 'O2', **info)
    ev(p, 'TWIRL_CURL_DECISION_FRAME', T, 'O2', **info)
    p.mark('decision', T)
    ev(p, 'DEFENSIVE_DECISION', T, 'X4', question='help on the curl or stay home with the first screener')
    return {'stem': 'Diagonal stagger: O4 low (first), O5 high (second). O2 curls round O4 (athletic aflow) -> FORK at '
                    'TWIRL_CURL_COMMITMENT_FRAME (data-detected): X4 commits to the cutter (help) or stays attached to O4'}


def look(p, pid, t, at, b=0.25):
    """E2A Body Orientation Controller: a timed gaze target (head/eyes lead; hips/feet keep the movement direction)"""
    p.act(pid, {'type': 'look', 'at': at, 'from': r3(max(0.0, t)), 'to': r3(max(0.0, t) + b), 'b': b})


def o4_twirl(p, T, delay, help_read=True):
    """O4: screens until O2 is past, reads X4 (head), legal release, head to O5 BEFORE the hips, plant, rotate, accelerates
    progressively (aflow 'release', curvature-limited round O5's low shoulder), eyes back to the ball for the catch"""
    look(p, 'O4', r3(T - 0.02), 'X4', 0.18)          # anticipatory read of the decision defender
    t_rel = r3(T + delay)
    ev(p, 'FIRST_SCREEN_RELEASE', t_rel, 'O4')
    look(p, 'O4', r3(t_rel - 0.14), 'O5', 0.2)       # head turns to the second screen first, hips follow
    ev(p, 'O4_HEAD_TURN', r3(t_rel - 0.14), 'O4')
    ev(p, 'O4_PLANT_AND_TURN', r3(t_rel + 0.1), 'O4')
    e, v, _ = aflow(p, 'O4', t_rel, O4_TWIRL, 'release', v0=0.0, v_end=0.6,
                    tag='TWIRL: legal release, plant, hips and torso rotate, accelerates round O5 to the right wing')
    ev(p, 'SECOND_SCREEN_USED', r3(t_rel + 0.6), 'O4', screener='O5')
    look(p, 'O4', r3(t_rel + 0.75), 'O1', 0.3)       # finds the passer coming off the screen
    return t_rel, e


VARIANT = os.environ.get('TWIRL_HELP', 'B')
HELP_VARIANTS = {   # Twirl V2 §6: A natural / B strong / C maximum educational clarity (same stem, same camera in the previews)
    'A': {'react': 0.22, 'dmin': 0.85, 'dmax': 1.05, 'vmax': 3.6, 'acc': 6.5, 'recog': 0.62},
    'B': {'react': 0.15, 'dmin': 1.2, 'dmax': 1.4, 'vmax': 4.3, 'acc': 8.0, 'recog': 0.62},
    'C': {'react': 0.12, 'dmin': 1.55, 'dmax': 1.75, 'vmax': 4.8, 'acc': 9.0, 'recog': 0.66},
}


def b_help(p, T, _):
    """A - X4 COMMITS TO THE CUTTER (E2A Defensive Help Controller): push off the outside foot T+react, 2-3 strong steps to an
    interception spot between the cutter's projected route and the rim, chest and hips to the curl, arms active ('help' =
    wall arms). He loses O4. O4 releases WHILE X4 is still moving (overlap). O2 is walled and clears to the weak side.
    Recovery (E2A Defensive Recovery Controller): recognition, braking already done, plant, reversal, sprint, contact with
    the second screen (O5 legal, set), around O5's baseline side, late closeout with chop steps."""
    A = p.A
    V = HELP_VARIANTS[VARIANT]
    ev(p, 'X4_HELP_COMMIT', T, 'X4', variant=VARIANT)
    t_go = r3(T + V['react'])
    tgt, hinfo = help_target(p, 'X4', 'O2', T, look=0.55, frac=0.4, dmin=V['dmin'], dmax=V['dmax'], avoid=('X2',), clear=0.9)
    p.help_info = dict(hinfo, variant=VARIANT, react_s=V['react'])
    A.set(T, 'X4', 'O4', 'COMMITTED_HELP', cover='help', partner='O2', note=f'commits to the curl: {hinfo["displacement_m"]} m into the paint')
    p.call(r3(T + 0.05), 'X4', 'HELP!')
    prof = dict(PROFILES['help'], vmax=V['vmax'], acc=V['acc'])
    t_est, _v, peak = aflow(p, 'X4', t_go, [tgt], prof, v0=0.0, v_end=0.0, tag=f'COMMITTED HELP ({VARIANT}): push off the outside foot, strong help steps to the curl')
    p.help_info.update({'start_t': t_go, 'established_t': t_est, 'peak_mps': r3(peak)})
    ev(p, 'X4_HELP_START', t_go, 'X4', **hinfo)
    ev(p, 'X4_HELP_ESTABLISHED', t_est, 'X4')
    p.act('X4', {'type': 'help', 'from': r3(t_go + 0.1), 'to': r3(t_est + 0.45)})          # wall arms, chest to the cutter
    p.act('X4', {'type': 'face', 'face': 'O2', 'from': r3(t_go), 'to': r3(t_est + 0.4)})
    look(p, 'X4', r3(t_go - 0.05), 'O2', 0.15)
    # O2 meets the wall: rounds X4 on the high side and clears to the weak-side short corner (still a threat, no pass)
    aflow(p, 'O2', p.t_cut_end, O2_WALLED, 'cut', v0=p.v_curl, v_end=0.0, lead=0.3,
          tag='walled by X4: no window to the rim, bends away and clears to the weak-side short corner')
    flow(p, 'X2', p.x2_end, [(0.6, 2.35), (-1.2, 1.95), (-2.0, 2.45)], v0=p.x2_v, vmax=4.4, v_end=0.0, dec=4.0, hold_ball=False, lead=0.3)
    p.m['X2'].moves[-1]['tag'] = 'trails the curl through the lane'
    A.set(r3(T + 0.4), 'X2', 'O2', 'TRACK_CUTTER', cover='chase', note='trails the curl through the lane')
    # O4 reads the help and releases while X4 is still moving
    t_rel, e4 = o4_twirl(p, T, V['react'] + 0.08)
    p.screen('O5', 'X4', p.marks['second_screen_feet_planted'], r3(e4 + 0.25), contact=None, kind='stagger', label='screen2')
    scr2 = p.screens[-1]
    # X4 RECOVERY: recognises O4 at the wing route, reverses, sprints into O5's body line, goes around the baseline side
    t_recog = r3(t_est + 0.05)
    look(p, 'X4', r3(t_recog - 0.1), 'O4', 0.18)
    A.set(t_recog, 'X4', 'O4', 'RECOVERY', cover='help', note='sees O4 gone: reverses his momentum')
    q5 = p.m['O5'].at(t_recog)
    around = [(q5[0] - 0.35, q5[1] - 0.76), (q5[0] + 0.55, q5[1] - 0.66)]
    wing = WING
    close_to = (wing[0] - 0.2, wing[1] - 0.8)
    rr = recover(p, 'X4', t_recog, 'O5', around, close_to, brake=0.04, plant=0.12, v_close=0.4)
    t_hit = r3(rr['go'] + 0.0)
    # contact = when X4 reaches the first navigation point (his line meets the screener's body)
    for k in p.m['X4'].keys if hasattr(p.m['X4'], 'keys') else []:
        pass
    t_hit = contact_time(p, 'X4', 'O5', rr['go'], rr['around'])
    scr2['contact'] = t_hit
    p.act('X4', {'type': 'bump', 'from': r3(t_hit - 0.04), 'to': r3(t_hit + 0.28)})
    A.set(t_hit, 'X4', 'O4', 'SCREEN_NAVIGATION', cover='help', note='meets the second screen, goes around the baseline side')
    ev(p, 'X4_RECOGNISES_O4', t_recog, 'X4')
    ev(p, 'X4_PLANT_REVERSE', rr['plant'], 'X4')
    ev(p, 'SECOND_SCREEN_CONTACT', t_hit, 'X4', screener='O5')
    ev(p, 'X4_CLOSEOUT', rr['around'], 'X4')
    A.set(rr['around'], 'X4', 'O4', 'CLOSEOUT', cover='help')
    # X5: stays with the screener (no switch): shows a half step as O4 comes off, then must take O5's dive to the rim
    t_tag = r3(t_rel + 0.3)
    p.move('X5', t_tag, [(3.0, 5.5), (2.55, 5.65)], 'adjust', dur=0.7, tag='shows on the top side of O4\'s exit, stays connected to O5 (no switch)')
    A.set(t_tag, 'X5', 'O5', 'OFF_BALL', cover='stay-home', note='no switch: O5 dives as soon as X4 is on him')
    look(p, 'X5', r3(t_tag - 0.1), 'O4', 0.2)
    # the pass: O1 keeps a live dribble, slides a step to open the angle, delivers on time to O4's catch spot
    rel = r3(max(e4 - 0.62, p.tb + 0.05))
    p.dribble('O1', p.tb, r3(rel - 0.12), [(0.62, 8.3)], kind='adjust')
    look(p, 'O1', r3(rel - 0.7), 'O4', 0.25)
    c = p.pass_('O1', 'O4', rel, style='chest', fl=0.72, mark='pass')
    ev(p, 'PASS_RELEASE', rel, 'O1', to='O4')
    ev(p, 'PASS_CATCH', c, 'O4')
    p.act('O4', {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.38), 'to': r3(c + 0.5)})
    ev(p, 'O4_HANDS_READY', r3(c - 0.38), 'O4')
    A.set(r3(max(c - 0.05, rr['around'] + 0.05)), 'X4', 'O4', 'CONTEST', cover='help')
    s_rel = r3(c + 0.45)
    p.act('X4', {'type': 'contest', 'face': 'O4', 'from': r3(max(s_rel - 0.1, rr['around'])), 'to': r3(max(s_rel + 0.9, rr['closeout_end'] + 0.4))})
    s_in = p.shot('O4', s_rel, three=True)
    ev(p, 'SHOT_RELEASE', s_rel, 'O4')
    ev(p, 'SHOT_FINISH', s_in, 'O4')
    t_dive = r3(max(scr2['t_off'] + 0.02, t_hit + 0.4))
    p.move('O5', t_dive, [(3.3, 4.7)], 'adjust', tag='releases the screen, dives into the lane (rebound / seal)')
    p.move('X5', r3(max(p.m['X5'].t + 0.02, t_dive + 0.05)), [(2.7, 4.25)], 'adjust', tag='goes with the dive, boxes out')
    A.set(r3(t_dive + 0.05), 'X5', 'O5', 'BOX_OUT', note='with the dive, seals for the rebound')
    p.move('X1', r3(rel + 0.1), [(-0.2, 7.35)], 'adjust', tag='drops after the pass')
    p.move('X3', r3(T + 0.3), [(-3.4, 2.4)], 'adjust', tag='low man: sinks to the lane as the curl comes')
    p.move('X3', r3(p.m['X3'].t + 0.3), [(-4.4, 2.6)], 'adjust', tag='back toward O3 after the pass')
    look(p, 'X3', r3(rel), 'ball', 0.3)
    p.move('O1', r3(c + 0.3), [(0.7, 9.2)], 'adjust', tag='safety')
    look(p, 'O3', r3(rel), 'ball', 0.3)
    p.claim(type='open', player='O4', at='pass_c', min=1.3, says='Help: the first screener is free off the second screen at the catch')
    return {'defence_t': T, 'reaction_t': r3(t_go), 'advantage_t': r3(t_est), 'opportunity_t': rel, 'end': r3(s_in + 1.0),
            'lanes': [{'src': 'O1', 'dst': 'O4', 't': rel, 'clear': 0.9, 'ignore': ['X1']}], 'corridors': [], 'offence_shared_until': r3(T)}


def contact_time(p, x, s, t0, t1, r=0.95):
    """first time in [t0, t1] where x comes within r m of screener s (the screen contact)"""
    t = t0
    while t <= t1:
        a, b = p.m[x].at(t), p.m[s].at(t)
        if math.hypot(a[0] - b[0], a[1] - b[1]) <= r:
            return r3(t)
        t += 0.02
    return r3(t0 + 0.3)


def b_stay(p, T, _):
    """B - X4 STAYS ATTACHED to O4 (no help movement at all): rides him over the top of the second screen. The curl is free:
    O1 reads the empty lane, bounce pass, O2 finishes (gather, takeoff off the inside foot), the low man contests late."""
    A = p.A
    ev(p, 'X4_STAY_COMMIT', T, 'X4')
    A.set(T, 'X4', 'O4', 'STAY_ATTACHED', cover='stay', note='stays attached to O4 (top side), gives up the curl')
    p.call(r3(T + 0.05), 'X4', 'STAY!')
    look(p, 'X4', r3(T), 'O4', 0.15)
    p.move('X4', r3(T + 0.02), [(1.95, 3.75)], 'shuffle', dur=0.3, tag='STAY: hips to O4, top side, ready for the twirl')
    rel = r3(max(T + 0.36, p.tb + 0.05))
    ev(p, 'O1_READS_STAY', r3(rel - 0.12), 'O1')
    p.dribble('O1', p.tb, r3(rel - 0.1), [(O1_SPOT[0] + 0.2, O1_SPOT[1] - 0.15)], kind='adjust')
    look(p, 'O1', r3(rel - 0.5), 'O2', 0.2)
    aflow(p, 'O2', p.t_cut_end, O2_STAY, 'curl', v0=p.v_curl, v_end=3.0, lead=0.3, over=0.25,
          tag='nobody walls the curl: keeps attacking the rim, hands ready, eyes on the ball')
    c = p.pass_('O1', 'O2', rel, style='bounce', fl=0.6, mark='pass')
    ev(p, 'PASS_RELEASE', rel, 'O1', to='O2')
    ev(p, 'PASS_CATCH', c, 'O2')
    A.set(r3(rel + 0.1), 'X2', 'O2', 'RECOVERY', cover='chase', note='one step behind after the first screen')
    lay_in = p.layup('O2', c, finish=(0.55, 1.05), v_gather=2.9)
    ev(p, 'LAYUP_RELEASE', p.marks['layup'], 'O2')
    ev(p, 'SHOT_FINISH', lay_in, 'O2')
    flow(p, 'X2', p.x2_end, [(1.4, 2.6), (1.25, 2.0)], v0=p.x2_v, vmax=4.6, v_end=1.0, hold_ball=False, lead=0.3)
    p.m['X2'].moves[-1]['tag'] = 'one step behind the curl, chases to the rim'
    t_help = r3(T + 0.25)
    A.set(t_help, 'X3', 'O3', 'COMMITTED_HELP', note='low man: rotates to the rim on the curl')
    p.move('X3', t_help, [(-2.6, 2.1), (-0.85, 1.85)], 'run', vmax=4.8, tag='rotates from the weak side to the rim')
    A.set(r3(p.marks['layup'] - 0.25), 'X3', 'O3', 'CONTEST')
    p.act('X3', {'type': 'contest', 'face': 'O2', 'from': r3(p.marks['layup'] - 0.25), 'to': r3(lay_in + 0.2)})
    p.move('X5', r3(T + 0.3), [(2.35, 5.35)], 'adjust', tag='sinks one step toward the curl, stays with O5')
    A.set(r3(T + 0.3), 'X5', 'O5', 'OFF_BALL', note='sinks one step, responsibility stays O5')
    look(p, 'X5', r3(T + 0.3), 'O2', 0.25)
    # O4 still runs the twirl (a real second threat): X4 rides him, attached, over the top of the second screen
    t_rel, e4 = o4_twirl(p, T, 0.32)
    aflow(p, 'X4', r3(max(p.m['X4'].t + 0.02, t_rel + 0.1)), [(3.25, 4.35), (4.2, 5.05), (4.75, 5.8), (4.7, 6.55)], 'trail', v0=0.0, v_end=1.0,
          tag='rides O4 over the top of the second screen (attached, no help)')
    A.set(r3(t_rel + 0.1), 'X4', 'O4', 'TRACK_CUTTER', cover='stay', note='attached: trails O4 over the top')
    t_b = contact_time(p, 'X4', 'O5', r3(t_rel + 0.1), r3(e4), r=0.8)
    p.screen('O5', 'X4', p.marks['second_screen_feet_planted'], r3(e4 + 0.1), contact=t_b, kind='stagger', label='screen2')
    ev(p, 'SECOND_SCREEN_CONTACT', t_b, 'X4', screener='O5', note='brushed, stays attached')
    p.move('O3', r3(lay_in - 0.5), [(-6.6, 1.7)], 'adjust', tag='spaced in the corner')
    look(p, 'O3', r3(rel), 'ball', 0.3)
    p.move('O1', r3(rel + 0.4), [(0.45, 8.95)], 'adjust', tag='safety after the pass')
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
    d['v33dribbleVar'] = True       # Twirl V2: natural dribble cadence (compile33 opt-in)
    d['v4'] = True                  # Motion Engine V4 defender rules (help = wall arms, no fast shuffles)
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
                             'group': self.group, 'fork': r3(fork), 'forkEvent': 'TWIRL_CURL_COMMITMENT_FRAME', 'stem': info.get('stem', ''),
                             'events': {k: v for k, v in ev_.items() if k.endswith('_t')},
                             'lanes': ev_.get('lanes', []), 'corridors': ev_.get('corridors', []), 'frozenOk': ev_.get('frozen_ok', []),
                             'advantage': b['advantage'], 'opportunity': b['opportunity'], 'branches': [x['key'] for x in self.branches],
                             'decisionMaker': 'X4'}
            out[pid] = d
        return out


def build():
    D = D2('twirl2', stem, 'decision', make, title='E2A The Twirl Action')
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
    json.dump(INDEX, open(os.path.join(HERE, 'plays-index-v2.json'), 'w'), indent=1)
    json.dump(STATE, open(os.path.join(HERE, 'twirl2-shared-state.json'), 'w'), indent=1)
    return INDEX


if __name__ == '__main__':
    for k, v in build().items():
        print(k, v['duration'], 'fork', v['branch']['fork'], {m: t for m, t in v['marks'].items()})
