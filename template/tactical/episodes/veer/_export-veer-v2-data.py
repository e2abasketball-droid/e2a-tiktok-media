#!/usr/bin/env python3
"""THE VEER ACTION V2 - data deliverables (no rendering):
  E2A_Veer_V2_Event_Map.json              the brief's event list per branch (SWITCH / STAY): timestamp, player, position (FIBA coach frame),
                                          orientation, velocity, ball state, defensive assignment + state, animation state, edit time(s)
  E2A_Veer_V2_Defensive_Assignment_Log.json + .csv   Defensive Assignment Controller output (who guards whom, state, partner) at 10 Hz
  E2A_Veer_V2_Trajectories.csv            the 10 players of both branches at 10 Hz
  E2A_Veer_Real_Game_Event_Map.json       the real possession: verified events (source + clip + edit time), confidence, what is NOT claimed
  E2A_Veer_Real_Motion_Reference.json     E2A Real Motion Reference Library entry: per-role observations -> corresponding 3D animation / opt-in
  python3 tactical/episodes/veer/_export-veer-v2-data.py OUT_DIR [--meta /tmp/veer2/plates-meta.json]
"""
import argparse, csv, json, math, os, sys

os.environ.setdefault('VEER_SET', 'v2')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from veer_lib import PL, FORK  # noqa: E402
import importlib.util  # noqa: E402
spec = importlib.util.spec_from_file_location('v1x', os.path.join(HERE, '_export-veer-data.py'))
v1x = importlib.util.module_from_spec(spec); spec.loader.exec_module(v1x)
pos, coach, vel, ball_state, action, edit_times = v1x.pos, v1x.coach, v1x.vel, v1x.ball_state, v1x.action, v1x.edit_times
ALL = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']
EV = {'A': [('BALL_SCREEN_APPROACH', 'ball_screen_approach', 'O5'), ('BALL_SCREEN_FEET_PLANTED', 'ball_screen_feet_planted', 'O5'),
            ('BALL_SCREEN_CONTACT', 'ball_screen_contact', 'O5'), ('BALL_SCREEN_EXIT_FRAME', 'ball_screen_exit_frame', 'O1'),
            ('DEFENSIVE_DECISION', 'defensive_decision', 'X5'), ('X5_SWITCH_COMMIT', 'x5_switch_commit', 'X5'), ('X1_ASSIGNMENT_CHANGE', 'x1_assignment_change', 'X1'),
            ('FIRST_SCREEN_RELEASE', 'first_screen_release', 'O5'), ('VEER_DIRECTION_CHANGE', 'veer_direction_change', 'O5'),
            ('SECOND_SCREEN_FEET_PLANTED', 'second_screen_feet_planted', 'O5'), ('SHOOTER_CUT', 'shooter_cut', 'O2'), ('PASS_RELEASE', 'pass_release', 'O1'),
            ('PASS_CATCH', 'pass_catch', 'O2'), ('SHOT_RELEASE', 'shot_release', 'O2'), ('SHOT_FINISH', 'shot_finish', 'O2')],
      'B': [('BALL_SCREEN_APPROACH', 'ball_screen_approach', 'O5'), ('BALL_SCREEN_FEET_PLANTED', 'ball_screen_feet_planted', 'O5'),
            ('BALL_SCREEN_CONTACT', 'ball_screen_contact', 'O5'), ('BALL_SCREEN_EXIT_FRAME', 'ball_screen_exit_frame', 'O1'),
            ('DEFENSIVE_DECISION', 'defensive_decision', 'X5'), ('X5_STAY_COMMIT', 'x5_stay_commit', 'X5'), ('DRIVE_ACCELERATION', 'drive_acceleration', 'O1'),
            ('FIRST_SCREEN_RELEASE', 'first_screen_release', 'O5'), ('VEER_DIRECTION_CHANGE', 'veer_direction_change', 'O5'),
            ('DRIVE_GATHER', 'drive_gather', 'O1'), ('LAYUP_RELEASE', 'layup_release', 'O1'), ('SHOT_FINISH', 'shot_finish', 'O1')]}
GRAPHIC = {'BALL_SCREEN_FEET_PLANTED': 'screenTag 1 BALL SCREEN + assignment lines X1-O1 / X5-O5 (white)', 'BALL_SCREEN_CONTACT': "X5 red ring + SCREENER'S DEFENDER",
           'BALL_SCREEN_EXIT_FRAME': 'SCREEN EXIT tag, O1 short trail; push in to the decision camera', 'DEFENSIVE_DECISION': 'shared frame held: SWITCH OR STAY? + two red dashed options',
           'X5_SWITCH_COMMIT': 'assignment lines re-pair X5-O1 / X1-O5 (red), SWITCH / TAKES O5 tags', 'X1_ASSIGNMENT_CHANGE': 'X1 red recovery trail to O5',
           'VEER_DIRECTION_CHANGE': 'O5 white trail + CHANGES DIRECTION tag', 'SECOND_SCREEN_FEET_PLANTED': 'gold pin-down spot, screenTag 2 PIN-DOWN',
           'SHOOTER_CUT': 'O2 white trail, X2 red trail', 'PASS_RELEASE': 'gold ball path', 'PASS_CATCH': 'gold open space + OPEN THREE', 'SHOT_RELEASE': 'gold shot arc',
           'X5_STAY_COMMIT': 'X5-O5 red assignment line + STAYS', 'DRIVE_ACCELERATION': 'X1 red recovery trail + RECOVERING', 'DRIVE_GATHER': 'gold driving lane + TURNS THE CORNER',
           'LAYUP_RELEASE': 'camera under the rim, gold rim glow'}


def assign_at(pk, pid, t):
    cur = None
    for e in PL[pk]['defAssign'].get(pid, []):
        if e['t'] <= t + 1e-6:
            cur = e
    return cur


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--meta', default='/tmp/veer2/plates-meta.json')
    a = ap.parse_args()
    meta = json.load(open(a.meta)) if os.path.exists(a.meta) else None
    os.makedirs(a.out, exist_ok=True)
    ev_out = {'note': 'FIBA coach frame: origin = centre of the offensive baseline, x negative to the left (seen from half court), y from the baseline, rim (0, 1.575). '
                      'Orientation = direction of travel (deg, 0 = +x, 90 = toward half court). BALL_SCREEN_EXIT_FRAME is DETECTED from the play data '
                      '(learn/lib/defassign.screen_exit: handler >= 0.35 m past the screener along his travel, screener ahead of the on-ball defender), not typed. '
                      f'Both branches share the stem up to t = {FORK} s (decision_validate: identical).', 'fork': FORK, 'branches': {}}
    for pk, name in (('A', 'BRANCH_A_SWITCH'), ('B', 'BRANCH_B_STAY')):
        rows = []
        for ev, mk, pid in EV[pk]:
            t = PL[pk]['marks'][mk]
            sp, hd = vel(pk, pid, t)
            asg = assign_at(pk, pid, t) if pid.startswith('X') else None
            rows.append({'event': ev, 't': t, 'player': pid, 'position': coach(pos(pk, pid, t)), 'orientation_deg': round(hd, 1) if sp > 0.3 else None,
                         'velocity_ms': round(sp, 2), 'ball': ball_state(pk, t), 'assignment': asg and asg['guards'], 'defensive_state': asg and asg['state'],
                         'animation': action(pk, pid, t), 'graphic': GRAPHIC.get(ev, '-'), 'shown_in_edit': edit_times(meta, pk, t)})
        ev_out['branches'][name] = {'play': PL[pk]['id'], 'duration': PL[pk]['duration'], 'events': rows}
    json.dump(ev_out, open(os.path.join(a.out, 'E2A_Veer_V2_Event_Map.json'), 'w'), indent=1)
    json.dump({'note': 'E2A Defensive Assignment Controller (template/learn/lib/defassign.py). States: ON_BALL, OFF_BALL, SCREEN_NAVIGATION, SWITCH_COMMIT, '
                       'SWITCH_RECOVERY, STAY_ATTACHED, HELP, RECOVER, CONTEST, REBOUND. Validated by tools/switch_validate.py (14/14 both branches).',
               'branches': {n: PL[k]['defAssign'] for k, n in (('A', 'SWITCH'), ('B', 'STAY'))}}, open(os.path.join(a.out, 'E2A_Veer_V2_Defensive_Assignment_Log.json'), 'w'), indent=1)
    with open(os.path.join(a.out, 'E2A_Veer_V2_Defensive_Assignment_Log.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['branch', 't', 'defender', 'guards', 'state', 'cover', 'partner', 'distance_to_man_m'])
        for pk, name in (('A', 'SWITCH'), ('B', 'STAY')):
            for i in range(int(PL[pk]['duration'] * 10) + 1):
                t = round(i / 10, 2)
                for x in ['X1', 'X2', 'X3', 'X4', 'X5']:
                    e = assign_at(pk, x, t)
                    p, q = pos(pk, x, t), pos(pk, e['guards'], t)
                    w.writerow([name, t, x, e['guards'], e['state'], e.get('cover') or '', e.get('partner') or '', round(math.hypot(p[0] - q[0], p[1] - q[1]), 2)])
    with open(os.path.join(a.out, 'E2A_Veer_V2_Trajectories.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['branch', 't', 'player', 'x', 'y', 'speed_ms', 'heading_deg', 'action', 'ball'])
        for pk, name in (('A', 'SWITCH'), ('B', 'STAY')):
            for i in range(int(PL[pk]['duration'] * 10) + 1):
                t = round(i / 10, 2)
                bs = ball_state(pk, t)
                for pid in ALL:
                    sp, hd = vel(pk, pid, t)
                    x, y = coach(pos(pk, pid, t))
                    w.writerow([name, t, pid, x, y, round(sp, 2), round(hd, 1) if sp > 0.3 else '', action(pk, pid, t), bs])
    # ---------------------------------------------------------------- real game
    sys.path.insert(0, HERE)
    import importlib
    cg = importlib.util.spec_from_file_location('cg', os.path.join(HERE, '_gen-veer-cinematic-v2.py'))
    cgm = importlib.util.module_from_spec(cg); cg.loader.exec_module(cgm)
    E = lambda ct: cgm.e_of(ct)
    real = [  # (clip t0, t1, event, roles, observation, confidence)
        (0.0, 0.55, 'BALL_SCREEN_APPROACH', 'S, B', 'the dark-kit big walks up from the right of the lane to the ball handler at the left slot; the handler waits with a hesitation dribble', 'high'),
        (0.55, 0.95, 'BALL_SCREEN_CONTACT', 'S, B, on-ball defender', 'screen set at the top-left of the arc (circle logo area); the handler goes over it toward the middle / right elbow', 'high'),
        (0.95, 1.5, 'BALL_SCREEN_EXIT', 'B', 'the handler turns the corner to his right and keeps dribbling toward the right elbow; the screener\'s defender sits back near the free-throw line: coverage NOT verifiable as a switch (looks like a drop / soft show) -> not labelled', 'medium'),
        (1.0, 2.1, 'VEER_DIRECTION_CHANGE', 'S', 'the SAME big releases the first screen and turns back to his left (away from the ball), jogging to the left elbow-extended / circle logo', 'high'),
        (2.0, 2.6, 'SECOND_SCREEN', 'S, SH, SD', 'off-ball screen on the shooter\'s defender at the left of the arc; the shooter comes from the left wing toward the ball, his defender collides with the screen / trails', 'medium (bodies overlap, contact not fully visible)'),
        (2.5, 2.9, 'PASS', 'B -> SH', 'skip / kick-out pass from the right elbow area back to the left; ball visible the whole flight', 'high'),
        (2.9, 3.45, 'CATCH', 'SH', 'catch near the circle logo, INSIDE the three-point line (mid-range), squared to the rim', 'high'),
        (3.4, 3.85, 'SHOT_RELEASE + CONTEST', 'SH, SD', 'jump shot released ~3.7; the shooter\'s defender recovers and contests with a raised arm: CONTESTED, not open', 'high'),
        (3.85, 5.6, 'SHOT_RESOLUTION', 'ball', 'ball reaches the rim ~4.9 and the net moves at 5.0-5.1, ball drops below the rim at 5.3: probable make, NOT confirmed (no score change visible in the fragment) -> the edit does not claim a basket', 'medium'),
    ]
    json.dump({'source': {'file': 'owner fragment E2A_Veer_Action_Real_Game_Reference.mp4 (sha256 d772db3e...), 1822x824, 30 fps, 5.97 s, muted',
                          'original': 'owner screen recording "Grabación de pantalla 2026-12-15 134714.mp4", fragment = source 7.20-13.15 (original time = clip t + 7.20)',
                          'content': 'college tournament broadcast (NCAA branding visible). Teams, players, numbers and result NOT identified (not verifiable from the fragment).',
                          'rights': 'UNLICENSED broadcast footage: internal preview only, rights pending'},
               'events': [{'clip_t': [a, b], 'source_t': [round(a + 7.2, 2), round(b + 7.2, 2)], 'edit_t': [E(a), E(min(b, 5.6))], 'event': ev, 'roles': r,
                           'observation': o, 'confidence': c} for a, b, ev, r, o, c in real],
               'not_claimed': ['a full defensive switch on the ball screen', 'an open (uncontested) shot', 'a three-pointer (the catch is inside the arc)', 'a made basket',
                               'player names, numbers, teams, score'],
               'tracks': 'real/veer-real-tracks.json (manual + CSRT-assisted feet points in source px, per frame of the panning camera)'},
              open(os.path.join(a.out, 'E2A_Veer_Real_Game_Event_Map.json'), 'w'), indent=1)
    lib = [
        ('O5 / screener', 'ball screen set', 'walks into the screen, wide base, settles ~0.3 s before the handler arrives; hips square to the on-ball defender', 'plays_veer_v2: O5 jog + plant 0.79 s before use (0.07 s planted-before-use)', 'raise planted-before-use to ~0.3 s in the next pass'),
        ('O5 / screener', 'release + veer', 'no instant pivot: decelerates in 2 steps, opens the hips to the new side, then pushes off and jogs (not sprint) to the second screen', 'release T+0.32, sprint vmax 5.6 m/s', 'real veer speed looks like a jog-run (~3.5-4.5 m/s): a slower vmax is more faithful; kept 5.6 for the edit timing (documented)'),
        ('O5 / screener', 'second screen', 'arrives slightly before the shooter, chest to the defender\'s path, small angle toward the ball', 'pin-down planted 3.76 s, screen angle from screenTag', 'OK'),
        ('O1 / handler', 'using the screen', 'shoulder-to-hip over the screen, low dribble, turns the corner and keeps 2-3 dribbles toward the elbow before the pass', 'O1 flow run vmax 4.2, control dribble after the exit', 'OK; add the 2-3 dribble continuation before the pass (done in SWITCH)'),
        ('X5 / screener\'s defender', 'coverage', 'sits back near the free-throw line (drop-like); NOT a switch', 'V2 didactic branches: SWITCH_COMMIT or STAY_ATTACHED at the exit', 'real coverage differs: shown honestly, the 3D keeps the two didactic options (owner brief)'),
        ('SD / shooter\'s defender', 'fighting the off-ball screen', 'gets caught on the screen, then recovers with a long closeout and contests with one raised arm', 'X2 goes around the outside shoulder, closeout spot (-5.05, 5.15)', 'add a raised-arm contest pose to X2 on the switch three'),
        ('SH / shooter', 'catch and shoot', 'moves toward the ball, catches with feet already squared (1-2 rhythm), quick release', 'O2 cut + catchV2 + shot', 'OK'),
    ]
    json.dump({'note': 'E2A Real Motion Reference Library, entry VEER-REAL-001. Observations from the broadcast at 30 fps (single camera, panning): positions are '
                       'image-space feet points (real/veer-real-tracks.json); a court homography per frame is NOT computed (the camera pans and zooms '
                       'continuously and only partial court lines are visible), so no metric 3D positions or joint angles are claimed. '
                       'Confidence: high = clearly visible, medium = partially occluded.',
               'entries': [{'role': r, 'phase': p, 'observed': o, 'e2a_3d_now': n, 'action': x} for r, p, o, n, x in lib]},
              open(os.path.join(a.out, 'E2A_Veer_Real_Motion_Reference.json'), 'w'), indent=1)
    print('ok', a.out)


if __name__ == '__main__':
    main()
