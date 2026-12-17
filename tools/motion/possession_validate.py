#!/usr/bin/env python3
"""E2A possession + finish validator (2026-12-03, FBCV V4 brief part 12). Reusable for any Tactical3D play.

Reads a 60 Hz motion dump (template/scripts/motion-dump-v4.mts) and the play JSON, and checks every frame:
  * ball state machine (PASSER_CONTROL / FREE_FLIGHT / RECEIVER_CONTROL / SHOT_FLIGHT / LOOSE): no frame both held and
    in flight, one owner at a time, states follow the play's ball events;
  * hand contact while controlled: nearest palm <= 0.18 m from the ball centre (ball r 0.12 m) except the descending
    half of a dribble;
  * ball continuity: no frame-to-frame jump faster than 13 m/s; in flight, vertical acceleration ~ -g (+-4 m/s^2)
    away from bounces / rim / glass;
  * catch -> finish coordination (the V3 failure): for every catch followed by a layup or shot by the same player,
    time from the catch to the take-off >= 0.25 s, at least one foot plant after the catch before the take-off, take-off
    foot contact >= 0.12 s, and no more than 2 plants between the catch (gather) and the take-off (FIBA: gather + 2);
  * planted feet do not slide (> 4 mm per frame horizontal while the whole foot is on the floor);
  * no joint teleports (> 0.25 m in one frame).
Thresholds are scale-aware (metres, seconds) and printed in the report. Automated checks supplement visual review.

  python3 tools/motion/possession_validate.py --play template/tactical/plays/X.json --dump md.json --out rep.json --md rep.md
  [--players O5,O1] (default: every player that ever holds the ball)
"""
import argparse, json, math

BALL_R = 0.12
PALM_MAX = 0.18
JUMP_V = 13.0
G = 9.81
SLIDE = 0.004
TELEPORT = 0.25


def contacts(J):
    return {s: min(J['toe' + s][2], J['heel' + s][2]) < 0.03 for s in 'LR'}, {s: max(J['toe' + s][2], J['heel' + s][2]) < 0.03 for s in 'LR'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--play', required=True)
    ap.add_argument('--dump', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--md')
    ap.add_argument('--players')
    a = ap.parse_args()
    play = json.load(open(a.play))
    d = json.load(open(a.dump))
    hz, B, P = d['hz'], d['ball'], d['players']
    ev = play['ball']
    fails, notes = [], []

    def fail(kind, i, who, msg):
        fails.append({'kind': kind, 'frame': i, 't': round(B[i]['t'], 3), 'player': who, 'msg': msg})

    holders = sorted({b['holder'] for b in B if b.get('holder')})
    who = a.players.split(',') if a.players else holders
    dribbles = [e for e in ev if e['type'] == 'hold' and e.get('dribble')]
    flights = [e for e in ev if e['type'] in ('pass', 'shot', 'layup')]

    # 1. state machine
    states = []
    for i, b in enumerate(B):
        t = b['t']
        if b.get('inFlight') and b.get('holder'):
            fail('state_conflict', i, b['holder'], 'ball held and in flight in the same frame')
        fl = next((e for e in flights if e['t0'] <= t < e['t1']), None)
        if b.get('holder'):
            st = 'PASSER_CONTROL' if any(e['type'] == 'pass' and e['from'] == b['holder'] and e['t0'] > t for e in flights) else 'RECEIVER_CONTROL'
        elif b.get('inFlight'):
            st = 'SHOT_FLIGHT' if fl and fl['type'] in ('shot', 'layup') else 'FREE_FLIGHT'
        else:
            st = 'LOOSE'
        if fl and b.get('holder') and t > fl['t0'] + 0.04 and t < fl['t1'] - 0.04:
            fail('state_event', i, b['holder'], f'ball held during the {fl["type"]} {fl["t0"]}-{fl["t1"]}')
        states.append(st)
    seq = []
    for i, s in enumerate(states):
        if not seq or seq[-1][0] != s:
            seq.append([s, round(B[i]['t'], 3), round(B[i]['t'], 3)])
        seq[-1][2] = round(B[i]['t'], 3)

    # 2. hand contact while controlled
    for i, b in enumerate(B):
        h = b.get('holder')
        if not h or b.get('inFlight') or h not in P:
            continue
        J = P[h]['frames'][i]['J']
        dn = min(math.dist(J['palmL'], b['p']), math.dist(J['palmR'], b['p']))
        dr = any(e['player'] == h and e['from'] <= b['t'] <= e['to'] for e in dribbles)
        if dr:
            # dribble: hand must meet the ball at the top of each bounce
            if 0 < i < len(B) - 1 and B[i]['p'][2] >= B[i - 1]['p'][2] and B[i]['p'][2] >= B[i + 1]['p'][2] and b['p'][2] > 0.4 and dn > PALM_MAX:
                fail('dribble_contact', i, h, f'dribble top {dn:.3f} m from the hand')
            continue
        if dn > PALM_MAX:
            fail('hand_contact', i, h, f'controlled ball {dn:.3f} m from the nearest palm (max {PALM_MAX})')

    # 3. continuity + gravity in flight
    for i in range(1, len(B)):
        v = math.dist(B[i]['p'], B[i - 1]['p']) * hz
        if v > JUMP_V:
            fail('ball_jump', i, B[i].get('holder') or '-', f'ball moved at {v:.1f} m/s in one frame')
    for i in range(2, len(B)):
        if all(B[j].get('inFlight') for j in (i - 2, i - 1, i)):
            az = (B[i]['p'][2] - 2 * B[i - 1]['p'][2] + B[i - 2]['p'][2]) * hz * hz
            near_floor = min(B[j]['p'][2] for j in (i - 2, i - 1, i)) < BALL_R + 0.05
            near_hoop = any(abs(B[j]['p'][1] - 1.58) < 0.6 and B[j]['p'][2] > 2.6 for j in (i - 2, i - 1, i))
            fl = next((e for e in flights if e['t0'] <= B[i]['t'] < e['t1']), None)
            bounce = fl is not None and fl.get('style') == 'bounce'
            if not near_floor and not near_hoop and not bounce and abs(az + G) > 4:
                fail('flight_gravity', i, '-', f'vertical acceleration {az:.1f} m/s^2 in free flight (expected -9.8)')

    # 4. catch -> finish coordination, travel
    for p in [e for e in ev if e['type'] == 'pass']:
        rc, tc = p['to'], p['t1']
        fin = next((e for e in ev if e['type'] in ('layup', 'shot') and e['player'] == rc and e['t0'] > tc), None)
        nxt_pass = next((e for e in ev if e['type'] == 'pass' and e['from'] == rc and e['t0'] > tc), None)
        if not fin or (nxt_pass and nxt_pass['t0'] < fin['t0']) or rc not in P:
            continue
        H = fin.get('H', 0.42 if fin['type'] == 'layup' else 0.44)
        tk_nom = fin['t0'] + 0.035 - math.sqrt(2 * H / G)
        fr = P[rc]['frames']
        i0, i1 = round(tc * hz), min(len(fr) - 1, round(fin['t0'] * hz))
        plants, prev, last_up = [], None, {}
        down_since = {}
        for i in range(max(0, i0 - 30), i1 + 1):
            c, _ = contacts(fr[i]['J'])
            for s in 'LR':
                if prev is not None and c[s] and not prev[s]:
                    down_since[s] = fr[i]['t']
                    if fr[i]['t'] >= tc - 0.03:
                        plants.append((round(fr[i]['t'], 3), s))
                if prev is not None and not c[s] and prev[s]:
                    last_up[s] = (fr[i]['t'], fr[i]['t'] - down_since.get(s, -9))
            prev = c
        # take-off = last foot to leave the floor before the release
        ups = [(t, dur, s) for s, (t, dur) in last_up.items() if t <= fin['t0']]
        tk = max(ups)[0] if ups else tk_nom
        tk_contact = max(ups)[1] if ups else 0
        plants_before = [x for x in plants if x[0] < tk]
        gap = tk - tc
        tag = f'{rc} catch {tc} -> take-off {tk:.3f} ({fin["type"]} release {fin["t0"]})'
        notes.append(f'{tag}: plants after the catch {plants_before}, take-off contact {tk_contact:.2f} s')
        ic = round(tc * hz)
        if gap < 0.25:
            fail('catch_and_fly', ic, rc, f'{tag}: take-off only {gap:.2f} s after the catch (no gather)')
        set_feet = all(contacts(fr[ic]['J'])[0].values()) and tk_contact >= 0.3   # set shooter: feet already down at the catch
        if not plants_before and not set_feet:
            fail('no_gather_step', ic, rc, f'{tag}: no foot plant between the catch and the take-off')
        if len(plants_before) > 2:
            fail('travel', ic, rc, f'{tag}: {len(plants_before)} plants after the gather (max 2)')
        if tk_contact < 0.12:
            fail('takeoff_contact', round(tk * hz), rc, f'{tag}: take-off foot on the floor only {tk_contact:.2f} s')

    # 5. foot slide + teleports for the checked players
    for pid in who:
        if pid not in P:
            continue
        fr = P[pid]['frames']
        for i in range(1, len(fr)):
            _, full = contacts(fr[i]['J'])
            _, fullp = contacts(fr[i - 1]['J'])
            for s in 'LR':
                if full[s] and fullp[s]:
                    dx = math.dist(fr[i]['J']['toe' + s][:2], fr[i - 1]['J']['toe' + s][:2])
                    if dx > SLIDE:
                        fail('foot_slide', i, pid, f'planted {s} foot moved {dx * 1000:.1f} mm in one frame')
            for jn, q in fr[i]['J'].items():
                if math.dist(q, fr[i - 1]['J'][jn]) > TELEPORT:
                    fail('joint_teleport', i, pid, f'{jn} moved {math.dist(q, fr[i - 1]["J"][jn]):.2f} m in one frame')

    kinds = {}
    for f in fails:
        kinds[f['kind']] = kinds.get(f['kind'], 0) + 1
    rep = {'play': play.get('id'), 'hz': hz, 'pass': not fails, 'fail_count': len(fails), 'by_kind': kinds,
           'states': seq, 'coordination': notes, 'fails': fails[:400],
           'thresholds': {'palm_max_m': PALM_MAX, 'ball_jump_mps': JUMP_V, 'gravity_tol': 4, 'slide_m_per_frame': SLIDE,
                          'teleport_m': TELEPORT, 'catch_to_takeoff_min_s': 0.25, 'takeoff_contact_min_s': 0.12, 'max_plants_after_gather': 2}}
    json.dump(rep, open(a.out, 'w'), indent=1)
    if a.md:
        L = [f'# Possession validator: {play.get("id")}', '', f'Result: **{"PASS" if not fails else "FAIL"}** ({len(fails)} frame failures) {kinds}', '',
             '## Ball states', ''] + [f'- {s} {t0:.3f}-{t1:.3f} s' for s, t0, t1 in seq] + ['', '## Catch -> finish', ''] + [f'- {n}' for n in notes] + ['', '## Failures (first 60)', '']
        L += [f'- frame {f["frame"]} ({f["t"]} s) {f["player"]} {f["kind"]}: {f["msg"]}' for f in fails[:60]] or ['- none']
        L += ['', f'Thresholds: {json.dumps(rep["thresholds"])}']
        open(a.md, 'w').write('\n'.join(L) + '\n')
    print(json.dumps({'play': play.get('id'), 'pass': not fails, 'by_kind': kinds}))


main()
