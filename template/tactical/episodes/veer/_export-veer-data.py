#!/usr/bin/env python3
"""THE VEER ACTION - data deliverables from the validated plays (no rendering):
  E2A_Veer_Event_Map.json      every play event (brief list) per branch: timestamp, player, position (FIBA coach frame), orientation,
                               ball state, animation state, graphic state (what the edit draws at that moment), edit time(s) where shown
  E2A_Veer_Trajectories.csv    the 10 players of both branches at 10 Hz: position, speed, heading, action, ball owner
  python3 tactical/episodes/veer/_export-veer-data.py OUT_DIR [--meta /tmp/veer/plates-meta.json]
"""
import argparse, csv, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from veer_lib import PL, FORK  # noqa: E402

GRAPHIC = {'BALL_SCREEN_FEET_PLANTED': 'screenTag 1 BALL SCREEN (floor stencil under O5)', 'BALL_SCREEN_USED': 'O1 route (white, solid)',
           'BALL_SCREEN_RELEASE': 'O5 gold ring', 'VEER_DIRECTION_CHANGE': 'EXPECTED ROLL (white dashed, hypothetical) erased; real veer path (white solid)',
           'PIN_DOWN_APPROACH': 'pin-down spot (gold floor light) + dashed finish of the veer', 'DEFENSIVE_DECISION_POINT': 'X2 red ring + two red dashed options (help / stay)',
           'DEFENSIVE_HELP_START': 'X2 red route (commitment) + HELPS tag', 'PIN_DOWN_FEET_PLANTED': 'screenTag 2 PIN-DOWN',
           'SHOOTER_CUT_START': 'O2 route (white, solid)', 'PIN_DOWN_USED': 'X2 recovery trail (red) ends on the screen',
           'PASS_RELEASE': 'ball path (gold)', 'PASS_CATCH': 'open space (gold) + OPEN THREE tag', 'SHOT_RELEASE': 'ball flight arc (gold)',
           'SHOT_FINISH': '-', 'DRIVE_START': 'driving lane (gold corridor) + ATTACK tag', 'DRIVE_GATHER': 'camera E (finish)', 'LAYUP_RELEASE': '-'}


def pos(pk, pid, t):
    w = PL[pk]['tracks'][pid]
    t = min(PL[pk]['duration'], max(0.0, t))
    if t <= w[0][0]:
        return w[0][1:3]
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return [a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])]
    return w[-1][1:3]


def coach(p):
    return [round(-p[0], 3), round(p[1], 3)]


def vel(pk, pid, t, h=0.05):
    a, b = pos(pk, pid, t - h), pos(pk, pid, t + h)
    vx, vy = -(b[0] - a[0]) / (2 * h), (b[1] - a[1]) / (2 * h)
    return math.hypot(vx, vy), math.degrees(math.atan2(vy, vx))


def ball_state(pk, t):
    for e in PL[pk]['ball']:
        if e['type'] == 'hold' and e['from'] <= t < e['to']:
            return f"{'dribble' if e.get('dribble') else 'held'} {e['player']}"
        if e['type'] == 'pass' and e['t0'] <= t < e['t1']:
            return f"pass {e['from']}->{e['to']}"
        if e['type'] in ('shot', 'layup') and e.get('t0', 9e9) <= t < e.get('t1', -1):
            return f"{e['type']} {e.get('player')}"
    return 'loose / dead'


def action(pk, pid, t):
    acts = [a for a in PL[pk]['actions'].get(pid, []) if a['from'] <= t <= a['to']]
    return '+'.join(sorted({a['type'] for a in acts})) or '-'


def edit_times(meta, pk, pt):
    out = []
    if not meta:
        return out
    for m in meta['map']:
        if m['play'] != pk:
            continue
        rm = m['remap']
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            if pb > pa and pa - 1e-6 <= pt <= pb + 1e-6:
                out.append([m['id'], round(m['edit'][0] + a + (b - a) * (pt - pa) / (pb - pa), 2)])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--meta', default='/tmp/veer/plates-meta.json')
    a = ap.parse_args()
    meta = json.load(open(a.meta)) if os.path.exists(a.meta) else None
    os.makedirs(a.out, exist_ok=True)
    ev_out = {'note': 'FIBA coach frame: origin = centre of the offensive baseline, x negative to the left (seen from half court), y from the baseline, '
                      'rim (0, 1.575) at 3.05 m. Orientation = direction of travel in degrees (0 = +x, 90 = toward half court). Both branches share '
                      f'the stem up to the decision point t = {FORK} s (identical within 3 mm, validated).', 'fork': FORK, 'branches': {}}
    for pk, name in (('A', '01_HELP'), ('B', '02_STAY_HOME')):
        rows = []
        evs = list(PL[pk]['learnMeta']['events'])
        evs.append({'type': 'DEFENSIVE_DECISION_POINT', 't': FORK, 'player': 'X2'})
        for e in sorted(evs, key=lambda e: e['t']):
            t, pid = e['t'], e['player']
            sp, hd = vel(pk, pid, t)
            rows.append({'event': e['type'], 't': t, 'player': pid, 'position': coach(pos(pk, pid, t)), 'orientation_deg': round(hd, 1) if sp > 0.3 else None,
                         'speed_ms': round(sp, 2), 'ball': ball_state(pk, t), 'animation': action(pk, pid, t), 'graphic': GRAPHIC.get(e['type'], '-'),
                         'shown_in_edit': edit_times(meta, pk, t)})
        ev_out['branches'][name] = {'play': PL[pk]['id'], 'duration': PL[pk]['duration'], 'result': PL[pk]['decision'].get('result') if isinstance(PL[pk].get('decision'), dict) else None,
                                    'events': rows}
    json.dump(ev_out, open(os.path.join(a.out, 'E2A_Veer_Event_Map.json'), 'w'), indent=1)
    with open(os.path.join(a.out, 'E2A_Veer_Trajectories.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['branch', 't', 'player', 'x', 'y', 'speed_ms', 'heading_deg', 'action', 'ball'])
        for pk, name in (('A', 'HELP'), ('B', 'STAY_HOME')):
            n = int(PL[pk]['duration'] * 10) + 1
            for i in range(n):
                t = round(i / 10, 2)
                bs = ball_state(pk, t)
                for pid in ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']:
                    sp, hd = vel(pk, pid, t)
                    x, y = coach(pos(pk, pid, t))
                    w.writerow([name, t, pid, x, y, round(sp, 2), round(hd, 1) if sp > 0.3 else '', action(pk, pid, t), bs])
    print('ok', a.out)


if __name__ == '__main__':
    main()
