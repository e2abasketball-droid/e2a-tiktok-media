#!/usr/bin/env python3
"""Iverson Cut V3 audio (owner 14 Dec 16:54Z): VOICE-FIRST, music 3-4 dB under V2 (mix B), FEW swells (hero/title, real game, the end),
smooth manual ramps (pre-roll 150 ms before a phrase, 700 ms recoveries, 1.2 s for emotional transitions), moderate ducking.
Writes E2A_Iverson_V3_Audio_Spec.json from the V2 spec (same music, same voice take + placement). Edit LEVELS / SWELLS here.
  python3 tactical/episodes/ivcut/_make-ivcut-v3-audio-spec.py
"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(H, 'E2A_Iverson_V2_Audio_Spec.json')))
VOICE = [[0.25, 3.27], [3.52, 7.025], [8.275, 11.185], [12.135, 14.23], [15.13, 22.31], [22.46, 29.73], [30.28, 32.05], [34.65, 37.07], [37.67, 41.23],
         [41.33, 46.21], [48.21, 51.025], [51.325, 53.575], [54.575, 56.92], [58.32, 59.947]]
# voiced level by section (dB vs the music reference; V2 mix B was ~3-4 dB higher)
def level(t):
    return -17.5 if t < 20.6 else -18.5 if 51.1 <= t < 54.6 else -19.0 if t >= 54.6 else -20.5
SCENE = lambda t: ('HISTORY' if t < 20.6 else 'THE CLASSIC (3D)' if t < 32.0 else 'REAL GAME NBA' if t < 34.75 else 'THE VARIATION (3D)' if t < 51.1
                   else 'REAL GAME EUROLEAGUE' if t < 55.04 else 'LEGACY CLOSE')
# the only real swells (owner: hero reveal, real-game transition, the end) + two brief controlled lifts on visual reveals
SWELL = {(7.025, 8.275): (-5.0, 'TITLE: THE IVERSON CUT (hero -> playbook)', 1.0),
         (32.05, 34.65): (-4.0, 'REAL GAME PROOF (theory -> reality)', 1.0),
         (46.21, 48.21): (-9.0, 'THE FINISH (brief controlled lift, graphics off)', 0.8),
         (59.947, 64.0): (-4.0, 'RESOLUTION after the last line', 1.4)}
pts = []
def add(t, g, ev, why, vp):
    pts.append({'t': round(t, 3), 'gainDb': round(g, 2), 'event': ev, 'reason': why, 'voicePriority': vp, 'duckingEnabled': vp == 'high', 'scene': SCENE(t)})
add(0.0, level(0.25), 'HOOK_VOICE', 'music already under the voice when the hook starts', 'high')
for i, (a, b) in enumerate(VOICE):
    nxt = VOICE[i + 1][0] if i + 1 < len(VOICE) else 64.0
    pre = 0.2 if any(abs(k[1] - a) < 0.05 or abs(k[0] - a) < 0.05 for k in SWELL) else 0.15
    add(a - pre, level(a), 'PHRASE', 'level reached 150-200 ms before the phrase', 'high')
    add(b + 0.1, level(a), 'PHRASE_END', 'hold: no instant lift after a phrase', 'high')
    gap = nxt - b
    sw = next((v for k, v in SWELL.items() if abs(k[0] - b) < 0.05), None)
    if sw:
        g, why, ramp = sw
        gp = nxt - b
        add(b + 0.1 + min(ramp, 0.45 * gp), g, 'SWELL', why, 'none')
        if nxt < 64:
            add(max(b + 0.11 + min(ramp, 0.45 * gp), nxt - 0.2 - min(0.8, 0.3 * gp)), g, 'SWELL_HOLD', 'hold, then a smooth ramp down before the next phrase', 'none')
    elif gap > 0.9:
        g = level(a) + 3.0
        add(min(b + 0.8, nxt - 0.45), g, 'BREATH', 'music-only breath: modest +3 dB, no epic lift', 'none')
        add(nxt - 0.45, g, 'BREATH_HOLD', 'hold', 'none')
add(62.6, -3.0, 'END', 'gentle final rise, natural tail + 1.6 s fade', 'none')
pts.sort(key=lambda p: p['t'])
S['automation'] = pts
S['music']['refGainDb'] = 3.0
S['duck'] = {'depthDb': 2.0, 'attackMs': 90, 'releaseMs': 650, 'lookaheadMs': 150, 'thresholdDb': -42, 'maxTotalCutDb': 26}
S['eq'] = {'midHz': 2600, 'midQ': 1.0, 'midCutDb': -5.0, 'lowMidHz': 900, 'lowMidCutDb': -1.5}
S['mixes'] = {'A': {'label': 'VOICE PRIORITY (~5.5 dB under V2)', 'musicOffsetDb': -2.0, 'duckDepthDb': 2.5, 'gapLiftDb': 0.0},
              'B': {'label': 'PREMIUM DOCUMENTARY (~3.5 dB under V2)', 'musicOffsetDb': 0.0, 'duckDepthDb': 2.0, 'gapLiftDb': 0.0},
              'C': {'label': 'CONTROLLED CINEMATIC (~2.5 dB under V2, lifts on the main events)', 'musicOffsetDb': 1.0, 'duckDepthDb': 2.0, 'gapLiftDb': 1.0}}
json.dump(S, open(os.path.join(H, 'E2A_Iverson_V3_Audio_Spec.json'), 'w'), indent=1)
print(len(pts), 'points')
