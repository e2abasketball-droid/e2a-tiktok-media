#!/usr/bin/env python3
"""FBCV x E2A Spain Pick & Roll Reel ES **V2** (2026-12-03 owner brief "V2 professional animation, character realism and
visual quality upgrade"). Private demo, never publish. Built FROM the v1 episode (fbcv-spain-pnr-reel-es.json, untouched)
with the V2 changes:
  * plays fbcv-v2-a-roll / fbcv-v2-b-pop (tactical/specs/_gen-fbcv-spain-v2.py): real pass to the roller + running layup,
    pop behind the arc with the catch in front of the shooting shoulder, legal screens, possession timing;
  * renderer v33 (Realism V3.3) + garment 'fbcv' (continuous straps, V collar, numbers with white outline);
  * new take (same Jaime voice): "Pase a la continuacion y dos puntos faciles bajo el aro", "Dos bloqueos. Tres amenazas a
    la vez." -- no "picado" anywhere;
  * labels: PASE A LA CONTINUACION, REPETICION (not REWIND), DOS BLOQUEOS. / TRES AMENAZAS.; +2 / +3 only after the make;
  * thinner arrows (route width), same closing question.
  python3 tactical/episodes/_gen-fbcv-reel-v2.py   (then scripts/tactical-voice.py on the output)
"""
import copy, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
v1 = json.load(open(os.path.join(HERE, 'fbcv-spain-pnr-reel-es.json')))
ep = copy.deepcopy(v1)
ep.update({
    'id': 'fbcv-spain-pnr-reel-es-v2',
    'title': 'FBCV x E2A pilot: Spain Pick & Roll Reel ES v2 (private demo, not for publication)',
    'voiceRaw': 'tactical/fbcv-spain-v2/voice-raw.mp3',
    'wordsRaw': 'fbcv-spain-pnr-reel-es-v2.words-raw.json',
    'voice': 'tactical/fbcv-spain-v2/voice.wav',
    'voiceMix': 'tactical/fbcv-spain-v2/voice.mix.wav',
    'music': {'src': 'tactical/fbcv-spain-v2/music.mp3', 'volume': 1},
    'plays': {'A': 'fbcv-v2-a-roll', 'B': 'fbcv-v2-b-pop'},
    'athleteRenderer': 'v33',
    'musicPayoff': 'Tres amenazas',
    'tail': 2.0,
    'keywords': ['spain pick and roll', 'dos bloqueos', 'bloqueo directo', 'bloqueo ciego', 'pase a la continuación', 'dos puntos',
                 'salta', 'se abre', 'tiro liberado', 'tres amenazas'],
    'gaps': [
        {'after': 'Dos bloqueos.', 'sec': 0.7, 'why': 'hook titles land'},
        {'after': 'frenar la continuación.', 'sec': 1.0, 'why': 'both screens drawn before Case A'},
        {'after': 'nadie recoge al que continúa.', 'sec': 0.6, 'why': 'freeze: the roller is alone'},
        {'after': 'bajo el aro.', 'sec': 1.3, 'why': 'layup lands, then +2'},
        {'after': 'Tiro liberado.', 'sec': 1.7, 'why': 'ball flight to the swish, then +3'},
        {'after': 'conceder algo.', 'sec': 0.9, 'why': 'title holds before the closing question'},
    ],
    'subtitleHide': [[0, 'El Spain-0.2'], ['algo.>+0.85', 'defenderías?>+2']],
})
ep['narrator_override'] = v1.get('narrator_override')
S = {s['id']: s for s in ep['shots']}

# --- setup: same shot, re-timed to the V2 play (ball screen 0.94, back screen 1.55, contact 1.82)
s = S['setup']
s['remap'] = [[0, 0.0], ['directo arriba', 0.9], ['bloqueo ciego', 1.55, 'inOut'], ['la continuación.>', 1.95, 'out'], ['@end', 1.98]]
for o in s['ov3']:
    if o['type'] == 'route':
        o.update({'t0': 0.2, 't1': 1.55, 'width': 0.09})
    if o['type'] == 'screen' and 'at' in o:
        o['at'] = [-0.98, 5.30]

for o in S['setup']['screen']:
    if o.get('type') == 'pin':
        o['dy'] = -150   # v1 QC: the pin label sat over X5 / X2 behind the screener
        if o.get('text') == 'BLOQUEO DIRECTO':
            o['to'] = 'bloqueo ciego+0.4'   # one label at a time: the ball-screen tag hands over to the blind-screen tag
# --- case A: pass to the roller, catch on the move, running layup; +2 only after the make (3.92)
s = S['caseA']
s['remap'] = [[0, 1.4], ['se queda con', 1.75], ['nadie', 2.05], ['al que continúa.>', 2.2, 'out'], ['Pase a la', 2.25],
              ['continuación#2', 2.55], ['dos puntos', 3.08], ['aro.>', 3.93], ['@end', 4.45]]
for o in s['ov3']:
    if o['type'] == 'route':
        o.update({'t0': 1.4, 't1': 3.05, 'width': 0.09})
    if o['type'] == 'passLane':
        o.update({'from': 'continuación#2', 'to': 'dos puntos'})
for o in s['screen']:
    if o.get('type') == 'stamp' and o.get('text') == 'PASE PICADO':
        o.update({'text': 'PASE A LA CONTINUACIÓN', 'from': 'Pase a la', 'to': 'fáciles'})
    if o.get('type') == 'stamp' and o.get('badge') == '+2':
        o['from'] = 'aro.>+0.05'
    if o.get('type') == 'freeze':
        o['to'] = 'Pase a la-0.05'
for x in s['sfx']:
    if x['at'] == 'Pase':
        x['at'] = 'Pase a la'
    if x['name'] == 'swish':
        x['at'] = 'aro.>'
cam = s['camera']
for k in cam:
    if k['at'] == 'Pase':
        k['at'] = 'Pase a la'
    if k['at'] == 'Dos puntos':
        k['at'] = 'dos puntos'

# --- case B: X2 jumps the roller (1.95), O2 pops behind the arc, catch 3.35 squared, release 3.88, make 4.95
s = S['caseB']
s['remap'] = [[0, 1.6], ['salta', 1.95], ['por el que continúa>', 2.15], ['queda solo.>', 2.75, 'out'], ['Se abre', 2.78],
              ['de tres.>', 3.4], ['Tiro liberado', 3.6], ['Tiro liberado+1.37', 4.97], ['@end', 5.3]]
for o in s['ov3']:
    if o['type'] == 'route' and o['player'] == 'X2':
        o.update({'t0': 1.95, 't1': 3.1, 'width': 0.09})
    elif o['type'] == 'route':
        o.update({'t0': 2.05, 't1': 2.95, 'width': 0.09})
for o in s['screen']:
    if o.get('type') == 'rewind':
        o['label'] = 'REPETICIÓN'
    if o.get('type') == 'stamp' and o.get('badge') == '+3':
        o['from'] = 'Tiro liberado+1.4'
for x in s['sfx']:
    if x['name'] == 'swish':
        x['at'] = 'Tiro liberado+1.37'
for o in s['ov3']:
    if o['type'] in ('ring', 'separation') and 'O2' in (o.get('player'), o.get('a')):
        o['to'] = 'Tiro liberado+0.4'   # the camera leaves the shooter to follow the ball to the rim
for k in s['camera']:
    if k['at'] == 'Se abre':   # preview V2: O2 popped into the subtitle band; aim further out so the pop stays mid-frame
        k['rig']['target'] = [-0.2, 7.6, 0.9]
# camera: the v1 keys stayed on the shooter, so the rim was out of frame at the make (preview V2, 25.7 s). Follow the
# ball up to the rim during the flight so the +3 lands on a visible make.
s['camera'] = [k for k in s['camera'] if k['at'] != '@end'] + [
    {'at': 'Tiro liberado+0.35', 'rig': {'type': 'orbit', 'target': [0.3, 7.6, 1.6], 'dist': 7.4, 'pitch': 60, 'yaw': -5, 'fov': 46}, 'ease': 'inOut'},
    {'at': 'Tiro liberado+1.25', 'rig': {'type': 'orbit', 'target': [0.2, 3.6, 2.4], 'dist': 9.0, 'pitch': 66, 'yaw': -5, 'fov': 46}, 'ease': 'inOut'},
    {'at': '@end', 'rig': {'type': 'orbit', 'target': [0.2, 3.4, 2.4], 'dist': 8.8, 'pitch': 66, 'yaw': -5, 'fov': 46}, 'ease': 'linear'}]

for o in S['caseB']['screen']:
    if o.get('type') == 'pin' and o.get('text') == 'SOLO':
        o['from'] = 'Se abre'   # after the pop starts: O2 is clear of X2 / O5
# --- takeaway: "Dos bloqueos. Tres amenazas a la vez."
s = S['takeaway']
s['at'] = 'Dos bloqueos#2-0.15'
for o in s['ov3']:
    if o['type'] == 'route':
        o['from'] = 'Tres amenazas'
        o['width'] = 0.09
        if o.get('fromPlay') == 'B':
            o.update({'t0': 2.05, 't1': 2.95})
        else:
            o.update({'t0': 1.4, 't1': 3.05})
    if o['type'] == 'screen' and 'at' in o:
        o['at'] = [-0.98, 5.30]
for o in s['screen']:
    if o.get('lines') == ['DOS BLOQUEOS.', 'UN DEFENSOR DE MÁS.']:
        o['lines'] = ['DOS BLOQUEOS.', 'TRES AMENAZAS.']
s['name'] = 'Takeaway: two screens, three threats'
S['close']['at'] = 'algo.>+0.85'

out = os.path.join(HERE, 'fbcv-spain-pnr-reel-es-v2.json')
json.dump(ep, open(out, 'w'), ensure_ascii=False, indent=1)
txt = json.dumps(ep, ensure_ascii=False).lower()
assert 'picado' not in txt and 'rewind"' not in txt.replace('"type": "rewind"', ''), 'V2 must not say picado / REWIND'
print('wrote', out)
