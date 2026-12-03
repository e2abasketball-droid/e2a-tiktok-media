#!/usr/bin/env python3
"""FBCV x E2A Spain Pick & Roll Reel ES **V3** (2026-12-03 owner "MASTER REVISION PROMPT": realism, ball physics, shot
mechanics). Private demo, never publish. Built FROM the V2 episode (fbcv-spain-pnr-reel-es-v2.json, untouched): same
Jaime take, same gaps (voice.wav / words identical: the V2 words file is copied, no TTS), same titles, branding and
structure. Changes:
  * plays fbcv-v3-a-roll / fbcv-v3-b-pop (tactical/specs/_gen-fbcv-spain-v3.py): O2's fade-curl pop so the catch is
    already open to the passer, square-up finished BEFORE the rise, smooth head look (v33look 2), relaxed arms after
    the landing (v33shotRecover);
  * pacing: V2 stretched ~2-3 s of basketball over ~8 s of narration per case (0.18x-0.46x crawl, then a 3.3x burst
    between catch and shot). V3 plays every action at 0.85x-1.0x and parks the play in labelled teaching freezes
    (PAUSA) while the voice explains, decelerating into each freeze and accelerating out of it;
  * every graphic re-anchored to the moment the action happens (pass lane from the pass, +2/+3 after the make,
    swish on the make, SOLO / ring / separation on the open catch);
  * case B camera keys follow catch -> release -> ball flight -> rim at the new timing.
  python3 tactical/episodes/_gen-fbcv-reel-v3.py
"""
import copy, json, os, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
v2 = json.load(open(os.path.join(HERE, 'fbcv-spain-pnr-reel-es-v2.json')))
W = json.load(open(os.path.join(HERE, 'fbcv-spain-pnr-reel-es-v2.words.json')))
ep = copy.deepcopy(v2)
ep.update({
    'id': 'fbcv-spain-pnr-reel-es-v3',
    'title': 'FBCV x E2A pilot: Spain Pick & Roll Reel ES v3 (private demo, not for publication)',
    'plays': {'A': 'fbcv-v3-a-roll', 'B': 'fbcv-v3-b-pop'},
    'pinV2': True,   # existing opt-in: each pin picks the placement that keeps its label off other bodies (V2 QC: 34 samples)
})
S = {s['id']: s for s in ep['shots']}


def wt(word, n=1, end=False):
    """absolute time of the n-th occurrence of a word (V2 words file, identical voice)"""
    hits = [w for w in W if w['text'] == word]
    return hits[n - 1]['end' if end else 'start']


# shot starts (same anchors as V2)
T0 = {'hook': 0.0, 'setup': wt('El') - 0.15, 'caseA': wt('Si') - 0.1, 'caseB': wt('Si', 2) - 0.15,
      'takeaway': wt('Dos', 2) - 0.15}
assert abs(T0['setup'] - 3.15) < 0.02 and abs(T0['caseA'] - 10.91) < 0.02 and abs(T0['caseB'] - 19.43) < 0.02, T0


def L(shot, t):
    return round(t - T0[shot], 3)


def remap(shot, keys):
    """keys in ABSOLUTE seconds -> local; checks speeds (no crawl: every moving segment 0.75x-1.15x unless eased)"""
    out = []
    for k in keys:
        out.append([L(shot, k[0]), k[1]] + ([k[2]] if len(k) > 2 else []))
    for a, b in zip(keys, keys[1:]):
        dt, dp = b[0] - a[0], b[1] - a[1]
        sp = dp / dt
        if dp > 1e-6 and (len(b) < 3) and not (0.75 <= sp <= 1.15):
            raise SystemExit(f'{shot}: linear segment {a}->{b} at {sp:.2f}x')
    return out


def freeze(shot, t0, t1, label='PAUSA'):
    return {'type': 'freeze', 'label': label, 'from': L(shot, t0), 'to': L(shot, t1)}


# play A (pass 2.55, catch 3.08, layup release 3.50, make 3.92) / play B (jump 1.95, pass 3.05, catch 3.55,
# release 4.05, make 5.12) -- see tactical/specs/_gen-fbcv-spain-v3.py

# --- hook: real speed through both screens, then decelerate and hold under DOS BLOQUEOS.
s = S['hook']
s['remap'] = remap('hook', [[0.0, 0.0], [1.95, 1.85], [2.35, 2.0, 'out'], [3.15, 2.0]])

# --- setup: ball screen at real speed -> freeze on contact 1 ("Bloqueo directo arriba") -> blind screen at real
#     speed on "bloqueo ciego" -> the roll -> freeze while "al pivot que se hunde para frenar la continuacion"
s = S['setup']
SET_F1 = (4.55, 6.65)
SET_F2 = 8.25
s['remap'] = remap('setup', [[3.15, 0.0], [4.30, 1.13], [SET_F1[0], 1.24, 'out'], [SET_F1[1], 1.24], [6.80, 1.30, 'in'],
                             [7.06, 1.55], [7.33, 1.82], [7.85, 2.33], [SET_F2, 2.46, 'out'], [10.91, 2.46]])
for o in s['ov3']:
    if o['type'] == 'screen' and o.get('player') == 'O5':
        o['from'] = L('setup', 4.30)          # ball-screen marker as the screen is set (contact 1.22 at 4.4)
    if o['type'] == 'screen' and 'at' in o:
        o['from'] = L('setup', 7.33)          # blind-screen marker on contact 2 (1.82), not before
    if o['type'] == 'route':
        o.update({'from': L('setup', 7.06), 't0': 0.2, 't1': 1.55, 'draw': 0.27})   # drawn as O2 arrives (1.55)
for o in s['screen']:
    if o.get('type') == 'pin' and o.get('text') == 'BLOQUEO DIRECTO':
        o['from'] = L('setup', 4.98)           # "Bloqueo directo arriba": the screen is already in contact (frozen at 4.55)
        o['to'] = L('setup', 6.75)
    if o.get('type') == 'pin' and o.get('text') == 'BLOQUEO CIEGO':
        o['from'] = L('setup', 7.33)
s['screen'] += [freeze('setup', SET_F1[0] + 0.05, SET_F1[1] - 0.05), freeze('setup', SET_F2 + 0.05, 10.91)]

# --- case A: X2 stays (freeze 1) -> the roll (freeze 2, X5 screened) -> pass, catch, layup at ~0.9x -> +2 on the make
s = S['caseA']
A_F1, A_F2 = (11.60, 13.50), (14.15, 15.42)
PASS_A, CATCH_A, REL_A, MAKE_A = 15.62, 16.18, 16.65, 17.13
s['remap'] = remap('caseA', [[10.91, 1.55], [11.42, 2.01], [A_F1[0], 2.09, 'out'], [A_F1[1], 2.09], [13.66, 2.15, 'in'],
                             [13.90, 2.37], [A_F2[0], 2.47, 'out'], [A_F2[1], 2.47], [PASS_A, 2.55, 'in'],
                             [CATCH_A, 3.08], [REL_A, 3.50], [MAKE_A, 3.92], [18.45, 5.02], [19.43, 5.45, 'out']])
for o in s['ov3']:
    if o['type'] == 'ring' and o.get('player') == 'X2':
        o.update({'from': 'se queda con', 'to': L('caseA', A_F2[1])})
    elif o['type'] == 'ring' and o.get('player') == 'X5':
        o.update({'from': 'nadie', 'to': L('caseA', A_F2[1])})
    elif o['type'] == 'route':
        o.update({'from': L('caseA', 13.5), 't0': 1.4, 't1': 3.08})   # trail: drawn only up to the current play time
    elif o['type'] == 'passLane':
        o.update({'from': L('caseA', PASS_A), 'to': L('caseA', CATCH_A)})
    elif o['type'] == 'ring' and o.get('player') == 'O5':
        o['from'] = L('caseA', CATCH_A)
for o in s['screen']:
    if o.get('type') == 'pin' and o.get('player') == 'X2':
        o.update({'from': 'se queda con', 'to': L('caseA', A_F1[1])})
    if o.get('type') == 'pin' and o.get('player') == 'X5':
        o.update({'from': 'nadie', 'to': L('caseA', A_F2[1])})
    if o.get('type') == 'freeze':
        o.update(freeze('caseA', A_F1[0] + 0.05, A_F1[1] - 0.05))
    if o.get('type') == 'stamp' and o.get('text') == 'PASE A LA CONTINUACIÓN':
        o.update({'from': L('caseA', PASS_A + 0.05), 'to': L('caseA', CATCH_A + 0.4)})
    if o.get('type') == 'stamp' and o.get('badge') == '+2':
        o['from'] = L('caseA', MAKE_A + 0.15)
s['screen'].append(freeze('caseA', A_F2[0] + 0.05, A_F2[1] - 0.05))
for x in s['sfx']:
    if x['name'] == 'whip':
        x['at'] = L('caseA', PASS_A)
    if x['name'] == 'swish':
        x['at'] = L('caseA', MAKE_A)
for k in s['camera']:
    if k['at'] == 'Pase a la':
        k['at'] = L('caseA', A_F2[1] - 0.2)
    if k['at'] == 'dos puntos':
        k['at'] = L('caseA', CATCH_A + 0.25)   # framed on the rim for the layup, not after it

# --- case B: X2 jumps the roller at real speed -> freeze ("...se queda solo.") -> pop, pass, catch, release at ~1.0x
#     -> camera follows the ball to the rim -> +3 on the make
s = S['caseB']
B_F = (20.30, 22.66)
PASS_B, CATCH_B, REL_B, MAKE_B = 23.50, 24.01, 24.52, 25.63
s['remap'] = remap('caseB', [[19.43, 1.60], [19.82, 1.95], [20.10, 2.21], [B_F[0], 2.27, 'out'], [B_F[1], 2.27],
                             [22.86, 2.36, 'in'], [PASS_B, 3.05], [CATCH_B, 3.55], [REL_B, 4.05], [MAKE_B, 5.12],
                             [26.25, 5.70], [26.83, 6.02, 'out']])
for o in s['ov3']:
    if o['type'] == 'ring' and o.get('player') == 'X2':
        o.update({'from': 'salta', 'to': 'Se abre'})
    elif o['type'] == 'route' and o['player'] == 'X2':
        o.update({'from': 'salta', 'to': 'Se abre', 't0': 1.95, 't1': 3.1})
    elif o['type'] == 'route' and o['player'] == 'O2':
        o.update({'from': L('caseB', B_F[1]), 'to': L('caseB', CATCH_B + 0.3), 't0': 2.05, 't1': 3.55})
    elif o['type'] == 'passLane':
        o.update({'from': L('caseB', PASS_B), 'to': L('caseB', CATCH_B)})
    elif o['type'] == 'ring' and o.get('player') == 'O2':
        o.update({'from': L('caseB', CATCH_B), 'to': L('caseB', REL_B + 0.3)})
    elif o['type'] == 'separation':
        o.update({'from': L('caseB', CATCH_B), 'to': L('caseB', REL_B + 0.3)})
for o in s['screen']:
    if o.get('type') == 'pin' and o.get('player') == 'X2':
        o.update({'from': 'salta+0.2', 'to': 'Se abre'})   # once X2 has left O2 (label sat on O2 for one sample)
    if o.get('type') == 'pin' and o.get('text') == 'SOLO':
        o.update({'from': 'Se abre', 'to': L('caseB', CATCH_B)})
    if o.get('type') == 'stamp' and o.get('badge') == '+3':
        o['from'] = L('caseB', MAKE_B + 0.15)
s['screen'].append(freeze('caseB', B_F[0] + 0.05, B_F[1] - 0.05))
for x in s['sfx']:
    if x['name'] == 'swish':
        x['at'] = L('caseB', MAKE_B)
# camera: wide while X2 jumps; on the pop it moves to frame passer + shooter; tight-ish on the catch -> release with
# the rim direction in frame (target on the shooter: preview 1 had him under the subtitle band); then follows the ball and lands on the rim for the make (no flashy moves, eased keys)
s['camera'] = [
    {'at': 0, 'rig': {'type': 'orbit', 'target': [-0.4, 5.2, 0], 'dist': 12.5, 'pitch': 46, 'yaw': -10, 'fov': 42}},
    {'at': L('caseB', B_F[1]), 'rig': {'type': 'orbit', 'target': [-0.4, 5.2, 0], 'dist': 12.5, 'pitch': 46, 'yaw': -10, 'fov': 42}},
    {'at': L('caseB', CATCH_B - 0.1), 'rig': {'type': 'orbit', 'target': [0.7, 8.3, 1.0], 'dist': 8.4, 'pitch': 56, 'yaw': -8, 'fov': 44}, 'ease': 'inOut'},
    {'at': L('caseB', REL_B + 0.1), 'rig': {'type': 'orbit', 'target': [0.75, 8.35, 1.3], 'dist': 7.6, 'pitch': 58, 'yaw': -6, 'fov': 45}, 'ease': 'inOut'},
    {'at': L('caseB', MAKE_B - 0.15), 'rig': {'type': 'orbit', 'target': [0.2, 3.8, 2.4], 'dist': 9.0, 'pitch': 64, 'yaw': -5, 'fov': 46}, 'ease': 'inOut'},
    {'at': '@end', 'rig': {'type': 'orbit', 'target': [0.2, 3.5, 2.4], 'dist': 8.8, 'pitch': 65, 'yaw': -5, 'fov': 46}, 'ease': 'linear'}]

out = os.path.join(HERE, 'fbcv-spain-pnr-reel-es-v3.json')
json.dump(ep, open(out, 'w'), ensure_ascii=False, indent=1)
for suf in ('words.json', 'words-raw.json', 'voice-report.json'):
    shutil.copyfile(os.path.join(HERE, f'fbcv-spain-pnr-reel-es-v2.{suf}'), os.path.join(HERE, f'fbcv-spain-pnr-reel-es-v3.{suf}'))
txt = json.dumps(ep, ensure_ascii=False).lower()
assert 'picado' not in txt
print('wrote', out)
