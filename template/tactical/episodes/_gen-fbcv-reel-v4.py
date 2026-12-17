#!/usr/bin/env python3
"""FBCV x E2A Spain Pick & Roll Reel ES **V4** (owner brief 3 Dec 21:18Z "V4 animation rebuild"). Private demo, never
publish. Built FROM the V3 episode (fbcv-spain-pnr-reel-es-v3.json, untouched): same Jaime take and words (0 credits),
same structure, titles and case B. Only case A changes:
  * play fbcv-v4-a-roll (tactical/specs/_gen-fbcv-spain-v4.py): the validated roller finish (catch on the gather step,
    two legal steps, left-foot take-off 0.20 s, right hand off the glass, landing) -- the same motion as the isolated
    MotionProof and the educational video;
  * remap re-timed to the new events (pass 2.55, catch 3.05, release 3.718, make 4.118) at 0.93-0.95x, no burst;
  * camera for the finish framed WITH the rim (V3 filmed it below the rim, the ball left the top of the frame);
  * graphics re-anchored to the new catch / make (pass lane pass -> catch, +2 and swish on the make).
  python3 tactical/episodes/_gen-fbcv-reel-v4.py
"""
import copy, json, os, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
v3 = json.load(open(os.path.join(HERE, 'fbcv-spain-pnr-reel-es-v3.json')))
ep = copy.deepcopy(v3)
ep.update({'id': 'fbcv-spain-pnr-reel-es-v4',
           'title': 'FBCV x E2A pilot: Spain Pick & Roll Reel ES v4 (private demo, not for publication)',
           'plays': {'A': 'fbcv-v4-a-roll', 'B': 'fbcv-v4-b-pop'}})
S = {s['id']: s for s in ep['shots']}
T0 = 10.91          # case A start (same anchor as V3: "Si el defensor-0.1")


def L(t):
    return round(t - T0, 3)


s = S['caseA']
A_F1, A_F2 = (11.60, 13.50), (14.15, 15.42)
PASS_A, CATCH_A, REL_A, MAKE_A = 15.62, 16.15, 16.85, 17.28
keys = [[10.91, 1.55], [11.42, 2.01], [A_F1[0], 2.09, 'out'], [A_F1[1], 2.09], [13.66, 2.15, 'in'], [13.90, 2.37],
        [A_F2[0], 2.47, 'out'], [A_F2[1], 2.47], [PASS_A, 2.55, 'in'], [CATCH_A, 3.05], [REL_A, 3.718], [MAKE_A, 4.118],
        [18.60, 5.24], [19.43, 5.55, 'out']]
for a, b in zip(keys, keys[1:]):
    sp = (b[1] - a[1]) / (b[0] - a[0])
    assert len(b) > 2 or b[1] == a[1] or 0.8 <= sp <= 1.1, (a, b, sp)
s['remap'] = [[L(k[0]), k[1]] + k[2:] for k in keys]
for o in s['ov3']:
    if o['type'] == 'route':
        o['t1'] = 3.05
    elif o['type'] == 'passLane':
        o.update({'from': L(PASS_A), 'to': L(CATCH_A)})
    elif o['type'] == 'ring' and o.get('player') == 'O5':
        o['from'] = L(CATCH_A)
for o in s['screen']:
    if o.get('type') == 'stamp' and o.get('text') == 'PASE A LA CONTINUACIÓN':
        o.update({'from': L(PASS_A + 0.05), 'to': L(CATCH_A + 0.4)})
    if o.get('type') == 'stamp' and o.get('badge') == '+2':
        o['from'] = L(MAKE_A + 0.15)
for x in s['sfx']:
    if x['name'] == 'swish':
        x['at'] = L(MAKE_A)
# camera: same opening keys; for the finish a high 3/4 from the roller's side with the rim and the glass in frame
s['camera'] = [k for k in s['camera'] if not (isinstance(k['at'], (int, float)) and k['at'] > L(A_F2[1] - 0.3)) and k['at'] != '@end']
s['camera'] += [
    {'at': L(PASS_A + 0.15), 'rig': {'type': 'orbit', 'target': [0.1, 3.6, 1.6], 'dist': 9.6, 'pitch': 62, 'yaw': 28, 'fov': 46}, 'ease': 'inOut'},
    {'at': L(REL_A), 'rig': {'type': 'orbit', 'target': [0.1, 2.7, 2.0], 'dist': 8.6, 'pitch': 66, 'yaw': 24, 'fov': 46}, 'ease': 'inOut'},
    {'at': '@end', 'rig': {'type': 'orbit', 'target': [0.1, 2.6, 2.0], 'dist': 8.4, 'pitch': 66, 'yaw': 24, 'fov': 46}, 'ease': 'linear'}]

out = os.path.join(HERE, 'fbcv-spain-pnr-reel-es-v4.json')
json.dump(ep, open(out, 'w'), ensure_ascii=False, indent=1)
for suf in ('words.json', 'words-raw.json', 'voice-report.json'):
    shutil.copyfile(os.path.join(HERE, f'fbcv-spain-pnr-reel-es-v3.{suf}'), os.path.join(HERE, f'fbcv-spain-pnr-reel-es-v4.{suf}'))
print('wrote', out, [k['at'] for k in s['camera']])
