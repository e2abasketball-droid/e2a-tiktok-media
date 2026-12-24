#!/usr/bin/env python3
"""Lab rebclip (S2 wave 7): frame-by-frame V3.3 motion check of a chained rebound around the catch and the landing.

  cd template && npx tsx scripts/lab-qc-motion-dump.mts tactical/plays/<play>.json /tmp/md120.json 120
  python3 -I tools/lab/shotarc/rebclip_motion.py --play <play id|json> --mdump /tmp/md120.json [--opp X5] [--json out.json]

Reads the skeleton dump (joints + palms + feet + V3.3 ball) and reports, for the rebounder of the play's `reb` event:
  HANDS     palm-to-ball-centre distance of both palms from the catch to the next ball event (ball r = 0.12 m;
            PALM_GAP when the nearest palm is > 0.19 m from the centre = > 7 cm of air while he owns the ball)
  TELEPORT  max per-frame joint step of the rebounder and his box-out opponent in [t0 - 0.3, end] (> 0.20 m at 120 Hz =
            24 m/s, impossible for any joint; ball step > 0.15 m/frame while held)
  JUMP      take-off / apex / landing from the ankles (both above standing + 4 cm), air time vs ballistic air time of the
            measured rise (2 sqrt(2 h / g)), apex vs catch, ankle and pelvis rise
  LANDING   who owns the ball at touch-down and the palm distance then
  CONTACT   min distance between body capsules of the rebounder and each opponent within 1.5 m (torso r 0.15, pelvis 0.16,
            head 0.11, limbs 0.055) over the window: < 0 = INTERPENETRATION, < 0.04 = contact, else the gap
Exit 1 on any ERROR (PALM_GAP while owner, TELEPORT, INTERPENETRATION, landing without the ball).
"""
import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
PLAYS = os.path.join(ROOT, 'template', 'tactical', 'plays')
G = 9.81
BALL_R = 0.12
PALM_GAP = 0.19
TELE_J = 0.20
# capsules: (joint a, joint b, radius)
CAPS = [('pelvis', 'chest', 0.16), ('chest', 'neck', 0.15), ('head', 'head', 0.11),
        ('shL', 'elL', 0.055), ('elL', 'wrL', 0.05), ('shR', 'elR', 0.055), ('elR', 'wrR', 0.05),
        ('hipL', 'knL', 0.07), ('knL', 'anL', 0.055), ('hipR', 'knR', 0.07), ('knR', 'anR', 0.055)]


def d3(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def seg_seg(p1, q1, p2, q2):
    """closest distance between segments p1q1 and p2q2 (3D)."""
    def sub(a, b): return [a[i] - b[i] for i in range(3)]
    def dot(a, b): return sum(a[i] * b[i] for i in range(3))
    d1, d2, r = sub(q1, p1), sub(q2, p2), sub(p1, p2)
    a, e, f = dot(d1, d1), dot(d2, d2), dot(d2, r)
    if a < 1e-9 and e < 1e-9:
        return d3(p1, p2)
    if a < 1e-9:
        s, t = 0.0, min(1, max(0, f / e))
    else:
        c = dot(d1, r)
        if e < 1e-9:
            t, s = 0.0, min(1, max(0, -c / a))
        else:
            b = dot(d1, d2)
            den = a * e - b * b
            s = min(1, max(0, (b * f - c * e) / den)) if den > 1e-12 else 0.0
            t = (b * s + f) / e
            if t < 0:
                t, s = 0.0, min(1, max(0, -c / a))
            elif t > 1:
                t, s = 1.0, min(1, max(0, (b - c) / a))
    c1 = [p1[i] + d1[i] * s for i in range(3)]
    c2 = [p2[i] + d2[i] * t for i in range(3)]
    return d3(c1, c2)


def body_gap(J1, J2):
    best = (9.0, None)
    for a1, b1, r1 in CAPS:
        for a2, b2, r2 in CAPS:
            g = seg_seg(J1[a1], J1[b1], J2[a2], J2[b2]) - r1 - r2
            if g < best[0]:
                best = (g, f'{a1}-{b1}/{a2}-{b2}')
    return best


def analyse(play, md, opp=None):
    hz = md['hz']
    ev = play['ball']
    i = next(k for k, e in enumerate(ev) if e['type'] == 'reb')
    reb = ev[i]
    R, t0, t1 = reb['player'], reb['t0'], reb['t1']
    nxt = next((e for e in ev[i + 1:] if e['type'] != 'hold'), None)
    t_end = min(nxt['t0'] if nxt else play['duration'], play['duration'] - 2.0 / hz)
    F = md['players'][R]['frames']
    B = md['ball']
    idx = lambda t: max(0, min(len(F) - 1, int(round(t * hz))))
    out = {'play': play['id'], 'rebounder': R, 'reb_t0': t0, 'catch': t1, 'H': reb.get('H'), 'next_event_t0': nxt and nxt['t0'],
           'errors': [], 'notes': []}
    # HANDS
    rows = []
    worst = (0, None)
    for f in range(idx(t1), idx(t_end) + 1):
        J, b = F[f]['J'], B[f]
        dl, dr = d3(J['palmL'], b['p']), d3(J['palmR'], b['p'])
        rows.append((round(F[f]['t'], 4), round(dl, 3), round(dr, 3), b['owner']))
        if b['owner'] == R and min(dl, dr) > worst[0]:
            worst = (min(dl, dr), F[f]['t'])
    out['hands'] = {'max_nearest_palm_while_owner': round(worst[0], 3), 'at': worst[1],
                    'at_catch': rows[0] if rows else None, 'both_palms_max_while_owner':
                    round(max([max(r[1], r[2]) for r in rows if r[3] == R] or [0]), 3)}
    if worst[0] > PALM_GAP:
        out['errors'].append(f'PALM_GAP {R} {worst[0]:.3f} m at {worst[1]}')
    # TELEPORT
    ids = [R] + ([opp] if opp else [])
    tele = {}
    for pid in ids:
        PF = md['players'][pid]['frames']
        m = (0, None, None)
        for f in range(idx(t0 - 0.3) + 1, idx(t_end) + 1):
            for k, v in PF[f]['J'].items():
                s = d3(v, PF[f - 1]['J'][k])
                if s > m[0]:
                    m = (s, k, PF[f]['t'])
        tele[pid] = {'max_joint_step': round(m[0], 4), 'joint': m[1], 'at': m[2], 'speed_mps': round(m[0] * hz, 2)}
        if m[0] > TELE_J:
            out['errors'].append(f'TELEPORT {pid} {m[1]} {m[0]:.3f} m/frame at {m[2]}')
    bm = (0, None)
    for f in range(idx(t1) + 1, idx(t_end) + 1):
        s = d3(B[f]['p'], B[f - 1]['p'])
        if s > bm[0]:
            bm = (s, B[f]['t'])
    tele['ball_held_max_step'] = {'m': round(bm[0], 4), 'at': bm[1], 'speed_mps': round(bm[0] * hz, 2)}
    if bm[0] > 0.15:
        out['errors'].append(f'TELEPORT ball {bm[0]:.3f} m/frame at {bm[1]}')
    out['teleport'] = tele
    # JUMP
    an = [min(fr['J']['anL'][2], fr['J']['anR'][2]) for fr in F]
    base = sorted(an[idx(t0 - 0.6):idx(t0) + 1])[len(an[idx(t0 - 0.6):idx(t0) + 1]) // 2]
    air = [a > base + 0.04 for a in an]
    k1 = idx(t1)
    jump = {'ankle_stand_z': round(base, 3)}
    if air[k1]:
        a = k1
        while a > 0 and air[a - 1]:
            a -= 1
        b = k1
        while b < len(air) - 1 and air[b + 1]:
            b += 1
        pel = [fr['J']['pelvis'][2] for fr in F]
        pstand = pel[max(0, a - int(0.35 * hz))]
        apex = max(range(a, b + 1), key=lambda k: pel[k])
        rise_ank = max(an[a:b + 1]) - base
        rise_pel = pel[apex] - min(pel[max(0, a - int(0.3 * hz)):a + 1])
        T = (b - a + 1) / hz
        jump.update({'takeoff': F[a]['t'], 'landing': F[b + 1]['t'] if b + 1 < len(F) else None, 'air_time': round(T, 3),
                     'apex_pelvis_t': F[apex]['t'], 'apex_minus_catch': round(F[apex]['t'] - t1, 3),
                     'ankle_rise': round(rise_ank, 3), 'pelvis_rise_from_crouch': round(rise_pel, 3),
                     'pelvis_stand_z': round(pstand, 3), 'pelvis_apex_z': round(pel[apex], 3),
                     'ballistic_air_time_for_ankle_rise': round(2 * math.sqrt(2 * max(rise_ank, 1e-6) / G), 3)})
        jump['air_time_ratio'] = round(T / jump['ballistic_air_time_for_ankle_rise'], 2)
        if rise_ank > 0.75:
            out['notes'].append(f'JUMP_HIGH ankle rise {rise_ank:.2f} m (elite two-foot standing vertical ~0.7 m)')
        if not 0.75 <= jump['air_time_ratio'] <= 1.3:
            out['notes'].append(f'JUMP_TIMING air {T:.2f} s vs ballistic {jump["ballistic_air_time_for_ankle_rise"]:.2f} s')
        # LANDING
        if b + 1 < len(F):
            L = b + 1
            Jl, bl = F[L]['J'], B[L]
            ld = {'t': F[L]['t'], 'owner': bl['owner'], 'nearest_palm': round(min(d3(Jl['palmL'], bl['p']), d3(Jl['palmR'], bl['p'])), 3),
                  'ball_z': bl['p'][2]}
            out['landing'] = ld
            if ld['owner'] != R or ld['nearest_palm'] > PALM_GAP:
                out['errors'].append(f'LANDING_WITHOUT_BALL {ld}')
    else:
        jump['note'] = 'feet on the floor at the catch (no jump measured)'
    out['jump'] = jump
    # CONTACT with opponents near the rebounder
    team = md['players'][R]['team']
    cont = {}
    for pid, pdat in md['players'].items():
        if pdat['team'] == team:
            continue
        best = (9.0, None, None)
        for f in range(idx(t0 - 0.3), idx(t_end) + 1):
            J1, J2 = F[f]['J'], pdat['frames'][f]['J']
            if d3(J1['pelvis'][:2] + [0], J2['pelvis'][:2] + [0]) > 1.5:
                continue
            g, pair = body_gap(J1, J2)
            if g < best[0]:
                best = (g, pair, F[f]['t'])
        if best[1]:
            cont[pid] = {'min_gap': round(best[0], 3), 'pair': best[1], 'at': best[2],
                         'class': 'INTERPENETRATION' if best[0] < 0 else ('contact' if best[0] < 0.04 else 'gap')}
            if best[0] < 0:
                out['errors'].append(f'INTERPENETRATION {R}-{pid} {best[0]:.3f} m {best[1]} at {best[2]}')
    out['contact'] = cont
    if opp and opp not in cont:
        PF = md['players'][opp]['frames']
        dmin = min(d3(F[f]['J']['pelvis'][:2] + [0], PF[f]['J']['pelvis'][:2] + [0]) for f in range(idx(t0 - 0.3), idx(t_end) + 1))
        out['contact'][opp] = {'min_gap': None, 'class': 'never within 1.5 m', 'min_pelvis_dist': round(dmin, 3)}
    out['verdict'] = 'FAIL' if out['errors'] else 'PASS'
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--play', required=True)
    ap.add_argument('--mdump', required=True)
    ap.add_argument('--opp')
    ap.add_argument('--json')
    a = ap.parse_args()
    path = a.play if a.play.endswith('.json') else os.path.join(PLAYS, a.play + '.json')
    play = json.load(open(path))
    md = json.load(open(a.mdump))
    r = analyse(play, md, a.opp)
    s = json.dumps(r, indent=1)
    if a.json:
        open(a.json, 'w').write(s)
    print(s)
    sys.exit(1 if r['errors'] else 0)


if __name__ == '__main__':
    main()
