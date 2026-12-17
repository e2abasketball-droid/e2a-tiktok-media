#!/usr/bin/env python3
"""FBCV x E2A Spain Pick & Roll **V4** roller catch-and-finish (owner brief 3 Dec 21:18Z "V4 animation rebuild").
Private demo, never publish.

Root cause of the V3 finish (dump at 60 Hz, docs: internal/v4/fbcv_v3_motion_failure_analysis.md): the V4 running
layup primitive schedules its legal 1-2 gather steps from the RELEASE time (step 1 lands tk-0.40, step 2 = take-off
foot lands tk-0.17, take-off tk = release + 0.035 - sqrt(2H/g)), while the catch comes from the PASS event. The V3 play
put the release only 0.42 s after the catch, so both gather steps landed BEFORE the catch (2.83 R, 3.05 L), the catch
(3.08) fell on the take-off foot and the player left the floor 0.19 s later: the 1-2 rhythm was danced without the ball,
then a catch-and-fly. Body and ball were timed independently. Same defect in the Baseline Backscreen Dive (13.5 -> 13.8);
the 2-1-2 V2 "dump" layup is the only library layup whose catch lands on the gather step (catch 2.90 = step 1 plant,
step 2 3.13, take-off 3.33, release 3.57).

This generator ties the finish to the catch (CATCH -> take-off = TK_GAP) and rebuilds O5's roll so the catch happens
2.8-3 m from the rim at a running speed, then two steps, a left-foot take-off and a right-hand finish off the glass.

  python3 tactical/specs/_gen-fbcv-spain-v4.py           -> plays fbcv-v4-a-roll (method A, chosen) + fbcv-v4-b-pop
  python3 tactical/specs/_gen-fbcv-spain-v4.py --tests   -> also test plays fbcv-v4t-a / fbcv-v4t-c (isolated tests)
Method A = timing of the 2-1-2 V2 dump layup (catch ON the step-1 plant, catch -> take-off 0.41 s).
Method C = rebuilt from running-layup reference timing (ball caught in the air phase of the stride, step 1 lands
0.09 s later, catch -> take-off 0.50 s).
"""
import copy, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PLAYS = os.path.join(HERE, '..', 'plays')
G = 9.81
H = 0.42                       # layup jump height (same as every library layup)
AIR_UP = math.sqrt(2 * H / G)  # 0.293 s take-off -> apex
RIM = (0.0, 1.58)


def build(method):
    a = json.load(open(os.path.join(PLAYS, 'fbcv-v3-a-roll.json')))
    p = copy.deepcopy(a)
    PASS = 2.55
    if method == 'A':
        CATCH, TK_GAP = 3.05, 0.41
    else:
        CATCH, TK_GAP = 3.00, 0.50
    TK = CATCH + TK_GAP
    REL = round(TK + AIR_UP - 0.035, 3)       # the primitive's take-off formula, inverted
    MAKE = round(REL + 0.40, 3)
    LAND = TK + 2 * AIR_UP
    # O5: roll (unchanged up to 2.10) -> straight run to the take-off point at a steady ~2.5 m/s
    A0, A1 = (2.10, 0.30, 6.62), (0.50, 3.25)
    tr = [k for k in p['tracks']['O5'] if k[0] <= 2.10]
    s0 = (A0[1], A0[2])
    n = 5
    for i in range(1, n + 1):
        u = i / n
        t = A0[0] + u * (TK - A0[0])
        tr.append([round(t, 3), round(s0[0] + u * (A1[0] - s0[0]), 3), round(s0[1] + u * (A1[1] - s0[1]), 3)])
    # air: carried forward ~0.9 m (release ~1.2 m from the rim), landing, two decelerating steps, stand
    tr += [[round(TK + AIR_UP, 3), 0.44, 2.80], [round(LAND, 3), 0.40, 2.38], [round(LAND + 0.3, 3), 0.48, 2.08],
           [round(LAND + 0.7, 3), 0.62, 1.95], [p['duration'], 0.64, 1.94]]
    p['tracks']['O5'] = tr
    rel_pos = (0.44, 2.80)
    # ball: O1 dribbles until the pass; lead bounce pass (as the reused 2-1-2 dump), no 'pocket' hold, layup off the glass
    ball = []
    for e in a['ball']:
        if e['type'] == 'hold' and e['player'] == 'O1':
            ball.append({**e, 'to': PASS})
        elif e['type'] == 'pass':
            ball.append({**e, 't0': PASS, 't1': CATCH, 'style': 'bounce', 'lead': True})
        elif e['type'] == 'layup':
            # possession between catch and release (as the 2-1-2 dump: a plain hold, no 'pocket' pose)
            ball.append({'type': 'hold', 'player': 'O5', 'from': CATCH, 'to': REL})
            ball.append({'type': 'layup', 'player': 'O5', 't0': REL, 't1': MAKE, 'make': True, 'hand': 1, 'H': H,
                         'glass': [0.27, 3.42]})
    p['ball'] = ball
    m = p['marks']
    m.update({'pass': PASS, 'catch': CATCH, 'gather': CATCH, 'release': REL, 'make': MAKE})
    shift = MAKE - 3.92
    p['actions']['O5'] = [x for x in p['actions']['O5'] if x['type'] not in ('catchReady', 'celebrate')] + [
        {'type': 'catchReady', 'from': 2.45, 'to': round(CATCH + 0.02, 3), 'face': 'O1'},
        {'type': 'face', 'from': round(CATCH + 0.03, 3), 'to': round(MAKE + 0.4, 3), 'face': 'rim'},
        {'type': 'celebrate', 'from': round(4.45 + shift, 3), 'to': round(5.2 + shift, 3)}]
    for x in p['actions']['X5']:
        if x['type'] == 'contest':
            x['from'], x['to'] = round(3.32 + shift, 3), round(3.95 + shift, 3)
        if x['type'] == 'stance' and x['to'] == 3.3:
            x['to'] = round(3.3 + shift, 3)
    p['tracks']['X5'] = [[k[0] + shift if k[0] > 3.1 and k[0] < p['duration'] else k[0]] + k[1:] for k in p['tracks']['X5']]
    p['id'] = 'fbcv-v4-a-roll' if method == 'A' else 'fbcv-v4t-c'
    p['title'] = f'FBCV V4 case A: roller catch-and-finish, method {method} (private demo)'
    p.setdefault('notes', [])
    p['notes'] = list(p['notes']) + [
        f'V4 method {method}: pass {PASS} bounce lead, catch {CATCH} at '
        f'{math.dist(tr_at(tr, CATCH), RIM):.2f} m from the rim, take-off {TK:.3f} (catch + {TK_GAP}), release {REL} '
        f'{math.dist(rel_pos, RIM):.2f} m from the rim, make {MAKE}. Steps after the catch: gather step + take-off foot.']
    return p


def tr_at(tr, t):
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            return (a[1] + u * (b[1] - a[1]), a[2] + u * (b[2] - a[2]))
    return (tr[-1][1], tr[-1][2])


def main():
    out = build('A')
    json.dump(out, open(os.path.join(PLAYS, 'fbcv-v4-a-roll.json'), 'w'), indent=1, ensure_ascii=False)
    print(out['notes'][-1])
    b = json.load(open(os.path.join(PLAYS, 'fbcv-v3-b-pop.json')))
    b['id'] = 'fbcv-v4-b-pop'
    b['title'] = 'FBCV V4 case B: pop catch-and-shoot (V3 motion, unchanged)'
    json.dump(b, open(os.path.join(PLAYS, 'fbcv-v4-b-pop.json'), 'w'), indent=1, ensure_ascii=False)
    if '--tests' in sys.argv:
        for meth, name in (('A', 'fbcv-v4t-a'), ('C', 'fbcv-v4t-c')):
            t = build(meth)
            t['id'] = name
            json.dump(t, open(os.path.join(PLAYS, f'{name}.json'), 'w'), indent=1, ensure_ascii=False)
            print(name, t['notes'][-1])


main()
