#!/usr/bin/env python3
"""EP04 V3 - CLEAN ANIMATION TESTS (owner V3 brief §64-67, §98): no graphics, no subtitles, no music.

Controlled benchmark, SAME actions and SAME cameras for the V2 plays (tri2-*) and the rebuilt V3 plays (tri3-*):
  TEST A  post establishment + entry + catch          camera A (premium hook, not an extreme close-up)
  TEST B  help + pass (X2 doubles, O2 open)          camera D (common decision camera)
  TEST C  backdoor (O2 behind X2, lead bounce pass)  camera D
  TEST S  stay home (shoulder fake, pivot, jumper)   camera D
plus the three V3 variants clean (camera D, same court orientation) and a three-camera QC of the critical moves
(internal only). Animations at 1x (never sped up).

  python3 tactical/episodes/triangle/_gen-triangle-tests-v3.py --out PROPS.json --meta-out META.json [--set bench|v3|qc]
"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
load = lambda n: json.load(open(os.path.join(T, 'tactical', 'plays', n + '.json')))
PL = {'S': load('tri3-stay'), 'H': load('tri3-help'), 'B': load('tri3-back'),
      'S2': load('tri2-stay'), 'H2': load('tri2-help'), 'B2': load('tri2-back')}
F3, F2 = PL['S']['branch']['fork'], PL['S2']['branch']['fork']
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit, body_pts  # noqa: E402

r3 = lambda x: round(x, 3)
ASPECT = 1080 / 1920
SAFE = (0.06, 0.06, 0.14, 0.18)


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


def cam(sets, yaw, pitch, fov=40, safe=SAFE, dmin=4.0):
    """sets = [(play key, ids, times)]: one camera that holds every listed body in every listed play"""
    P = []
    for pk, ids, ts in sets:
        for t in ts:
            for i in ids:
                P += body_pts(pos(pk, i, t))
    return {'type': 'orbit', **fit_orbit(P, yaw, pitch, fov, ASPECT, safe=safe, dmin=dmin)}


def span(pk, a, b, n=6):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


# ---------------------------------------------------------------- the cameras of V3
CORE = ['O5', 'X5', 'O2', 'X2', 'O1', 'X1']
CAM_A = cam([('S', ['O5', 'X5', 'O2'], span('S', F3 - 3.3, F3 + 0.6))], 58, 58, dmin=3.4, safe=(0.1, 0.1, 0.18, 0.22))
CAM_B = cam([('S', ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5'], span('S', 0.0, F3, 8))], 90, 44)
CAM_D = cam([(k, CORE, span(k, F3, PL[k]['marks']['end'] - 0.6)) for k in ('S', 'H', 'B')], 84, 62, safe=(0.05, 0.05, 0.12, 0.14))
QC_CAMS = {'side': lambda ids, k, ts: cam([(k, ids, ts)], 90, 30, dmin=3.0), 'base': lambda ids, k, ts: cam([(k, ids, ts)], 180, 28, dmin=3.0),
           'top': lambda ids, k, ts: cam([(k, ids, ts)], 90, 80, dmin=3.0)}


def episode(shots, dur, eid, title):
    return {'id': eid, 'title': title, 'fps': 30, 'voice': 'triangle/silence.wav', 'tail': 0.0, 'autoSfx': False, 'pinV2': True, 'env': 'cinema',
            'athleteRenderer': 'v33', 'subtitleStyle': 'white', 'noSubtitles': True, 'words': [{'text': '', 'start': 0.0, 'end': dur}],
            'subtitleGroups': [1], 'subtitleHide': [[0.0, dur]], 'keywords': [], 'gradeBottom': 0.06, 'shots': shots, 'plays': PL}


def build(which):
    shots, MAP, cur = [], [], [0.0]

    def add(sid, name, pk, t0, t1, c):
        d = r3(t1 - t0)
        shots.append({'id': sid, 'name': name, 'at': r3(cur[0]), 'play': pk, 'remap': [[0, r3(t0)], [d, r3(t1)]],
                      'camera': [{'at': 0, 'rig': c}, {'at': d, 'rig': c}], 'ov3': [], 'screen': [], 'sfx': []})
        MAP.append({'id': sid, 'name': name, 'play': pk, 'plate': r3(cur[0]), 'dur': d, 'src': [r3(t0), r3(t1)]})
        cur[0] += d

    if which == 'bench':
        add('A2', 'TEST A V2: post entry + catch (camera A)', 'S2', max(0.0, F2 - 3.3), F2 + 0.6, CAM_A)
        add('A3', 'TEST A V3: post establishment + entry + catch (camera A)', 'S', F3 - 3.3, F3 + 0.6, CAM_A)
        add('B2', 'TEST B V2: help + pass (camera D)', 'H2', F2 - 0.3, PL['H2']['marks']['end'] - 0.4, CAM_D)
        add('B3', 'TEST B V3: help + pass (camera D)', 'H', F3 - 0.3, PL['H']['marks']['end'] - 0.4, CAM_D)
        add('C2', 'TEST C V2: backdoor (camera D)', 'B2', F2 - 0.3, PL['B2']['marks']['end'] - 0.4, CAM_D)
        add('C3', 'TEST C V3: backdoor (camera D)', 'B', F3 - 0.3, PL['B']['marks']['end'] - 0.4, CAM_D)
    elif which == 'v3':
        add('P3', 'V3 POSSESSION clean: organise + post entry + catch (camera B, tactical master)', 'S', 0.0, F3 + 0.4, CAM_B)
        add('S3', 'V3 STAY HOME clean (camera D)', 'S', F3 - 0.3, PL['S']['marks']['end'] - 0.3, CAM_D)
        add('H3', 'V3 SEND HELP clean (camera D)', 'H', F3 - 0.3, PL['H']['marks']['end'] - 0.3, CAM_D)
        add('B3', 'V3 BACKDOOR clean (camera D)', 'B', F3 - 0.3, PL['B']['marks']['end'] - 0.3, CAM_D)
    elif which == 'qc':
        M = {k: PL[k]['marks'] for k in ('S', 'H', 'B')}
        moves = [('catch', 'S', ['O5', 'X5'], F3 - 0.8, F3 + 0.5), ('pivot', 'S', ['O5', 'X5'], M['S']['fake'] - 0.2, M['S']['shot'] + 0.4),
                 ('double', 'H', ['O5', 'X2', 'X5'], F3, M['H']['kick'] + 0.2), ('cut', 'B', ['O2', 'X2', 'O5'], M['B']['plant'] - 0.5, M['B']['backdoor_c'] + 0.3)]
        for name, k, ids, a, b in moves:
            for cn, f in QC_CAMS.items():
                add(f'{name}_{cn}', f'3-CAM QC {name} ({cn})', k, a, b, f(ids, k, [a, (a + b) / 2, b]))
    dur = r3(cur[0])
    return {'episode': episode(shots, dur, f'e2a-ep04-v3-tests-{which}', f'EP04 V3 clean tests ({which})')}, {'duration': dur, 'map': MAP, 'forkV2': F2, 'forkV3': F3}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta-out')
    ap.add_argument('--set', default='bench', choices=['bench', 'v3', 'qc'])
    a = ap.parse_args()
    props, meta = build(a.set)
    json.dump(props, open(a.out, 'w'))
    if a.meta_out:
        json.dump(meta, open(a.meta_out, 'w'), indent=1)
    print(meta['duration'], [(m['id'], m['plate'], m['dur']) for m in meta['map']])
