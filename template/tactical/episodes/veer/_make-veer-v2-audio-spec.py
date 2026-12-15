#!/usr/bin/env python3
"""THE VEER ACTION V2: audio spec (voice placement + MUSIC AUTOMATION) for tools/cinematic/music_director.py.

Voice first. ONE definitive Nathaniel take (flow 3AAdkRGKV5gYDcGE1P0a, generation veKto95zFIlJ3XkYOYZV, 33.23 s, 365 cr, real Scribe
STT = script) in 7 chunks cut only at RMS minima inside the take's own pauses (veer_edit_v2.CHUNKS); nothing stretched.
Music = the V1 track (ElevenLabs Music, gen I1klprde3QXqJjITKind, 100 BPM, 2 bars = 4.8025 s) extended for 39.4 s by ONE 2-bar
repeat spliced at edit 16.80 (40 ms crossfade on the bar line; best phrase match of the track, corr 0.40): edit < 16.80 = source,
edit >= 16.80 = source - 4.8025, so the track's own ring-out lands on the close (34.8 s). Owner should listen at 16.8 s.
Automation moves only at the owner's accents: hook, X5 decision, O5 direction change, three, drive, playbook-to-reality
(small musical recovery, voice stays on top), real shot, close. No ball-bounce / sneaker SFX, no hits.
  python3 tactical/episodes/veer/_make-veer-v2-audio-spec.py  -> E2A_Veer_V2_Audio_Spec.json + E2A_Veer_V2_Music_Automation.json
"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
from veer_edit_v2 import CHUNKS, DUR  # noqa: E402

P = [  # (edit t, gain dB vs reference, event, voice priority, reason)
    (0.00, -6.0, 'HOOK: "One of the deadliest actions in basketball?" over the close 3D action', 'high', 'voice on top, music present'),
    (2.55, -6.0, 'end of the question', 'high', 'hold'),
    (2.85, -9.0, 'TITLE: "The Veer Action."', 'high', 'title under the voice'),
    (4.45, -12.5, 'BALL SCREEN: "It starts like a pick and roll, but watch the screener\'s defender."', 'high', 'explanation: music ~12 dB under the voice'),
    (9.90, -12.5, 'SCREEN EXIT', 'high', 'hold'),
    (11.70, -9.5, 'X5 DECISION: the shared frame is held (0.7 s without voice before "Switch onto the ball?")', 'medium', 'accent: +3 dB tension on the decision'),
    (12.30, -12.5, 'OPTION A SWITCH', 'high', 'back under before the question'),
    (14.30, -11.5, 'O5 DIRECTION CHANGE ("changes direction")', 'high', 'small accent (+1 dB)'),
    (15.20, -12.5, '"sets another screen to free the shooter"', 'high', 'back under'),
    (16.95, -7.5, 'THE THREE (music only, 2.7 s)', 'none', 'swell on the pass, catch and three'),
    (19.40, -12.5, 'OPTION B STAY (match cut)', 'high', 'back under before "Stay with the screener?"'),
    (22.20, -11.0, 'THE DRIVE: O1 turns the corner, layup', 'high', 'accent on the drive'),
    (23.55, -9.0, 'PLAYBOOK TO REALITY: "Now watch it happen in a real game."', 'high', 'small musical recovery into the real game, voice still on top'),
    (25.40, -12.5, 'REAL GAME: telestration ("One screen for the ball handler...")', 'high', 'music under the analysis, NOT louder for the real footage'),
    (30.50, -12.5, '"Another screen."', 'high', 'hold'),
    (30.70, -10.0, 'REAL PASS + "And a shooting opportunity."', 'high', 'slight lift into the real shot'),
    (32.45, -8.0, 'REAL SHOT RESOLUTION (music only 0.6 s)', 'none', 'let the real shot breathe'),
    (33.05, -11.0, 'PAYOFF: "Two screens. Two threats."', 'high', 'payoff, slightly fuller than the explanation'),
    (34.90, -11.0, 'CLOSE: "That\'s the genius of the Veer Action."', 'high', 'voice first on the closing line'),
    (37.05, -6.0, 'END COMPOSITION: title + CTA (not spoken)', 'none', 'the track\'s own ring-out'),
    (DUR, -6.0, 'end (fade 0.8 s)', 'none', 'natural end'),
]
SCENE = lambda t: ('HOOK' if t < 2.55 else 'TITLE' if t < 4.6 else 'BALL SCREEN' if t < 8.1 else 'SCREEN EXIT' if t < 9.95 else 'DECISION' if t < 12.3
                   else 'A SWITCH' if t < 19.25 else 'B STAY' if t < 23.65 else 'PLAYBOOK TO REALITY' if t < 25.3 else 'REAL GAME' if t < 33.4
                   else 'PAYOFF' if t < 34.9 else 'CLOSE')
auto = [{'t': t, 'source_t': round(t if t < 16.8 else t - 4.8025, 3), 'gainDb': g, 'interp': 'cosine', 'event': ev, 'musical': '', 'voicePriority': vp,
         'duckingEnabled': vp in ('high', 'medium'), 'reason': why, 'scene': SCENE(t)} for t, g, ev, vp, why in P]
assert all(a['t'] < b['t'] for a, b in zip(auto, auto[1:]))
spec = {
    'id': 'e2a-veer-action-fable-v2',
    'note': 'Voice first. Gains relative to the reference level (V1 calibration). Audio is MEASURED (loudness, true peak, voice/music separation), '
            'not listened by a human. Broadcast audio of the real footage is NOT used (the owner fragment is already muted).',
    'duration': DUR,
    'music': {'src': 'template/public/veer/v2/music-b-v2.wav', 'edit_offset': 0.0, 'refGainDb': 0.0, 'fadeOut': 0.8,
              'licence': 'ElevenLabs Music (paid plan, commercial use), generated 15 Dec 2026 for the Veer video (V1), flow aLoLCjoxktvmT83Dr2ar gen I1klprde3QXqJjITKind; '
                         'V2 edit = one 2-bar repeat spliced at 16.80 s (no new generation)'},
    'voice': {'raw': 'template/public/veer/nathaniel-v2-raw.mp3',
              'take': 'ElevenLabs flow 3AAdkRGKV5gYDcGE1P0a, TTS node 1sUxI9Iujv9k4usRmozk, generation veKto95zFIlJ3XkYOYZV (33.23 s, 365 cr, sha256 06b19c2f...). NEVER regenerate.',
              'words': 'REAL Scribe STT of the take uploaded as an asset (183 cr): 103 words = script; "Veer" transcribed as veer',
              'chunks_note': '[take_start, take_end, offset]: edges at RMS minima (<= -84 dBFS) in the take\'s pauses; each chunk moved whole',
              'chunks': [list(c) for c in CHUNKS]},
    'automation': auto,
    'duck': {'depthDb': 2.0, 'attackMs': 90, 'releaseMs': 700, 'lookaheadMs': 150, 'thresholdDb': -42, 'maxTotalCutDb': 24},
    'eq': {'midHz': 2600, 'midQ': 1.0, 'midCutDb': -4.0, 'lowMidHz': 900, 'lowMidCutDb': -1.5},
    'master': {'lufs': -14.0, 'limiterDb': -1.6},
    'mixes': {'A': {'label': 'VOICE PRIORITY', 'musicOffsetDb': -2.5, 'duckDepthDb': 2.5, 'gapLiftDb': 0.0},
              'B': {'label': 'PREMIUM', 'musicOffsetDb': 0.0, 'duckDepthDb': 2.0, 'gapLiftDb': 0.0},
              'C': {'label': 'CONTROLLED CINEMATIC', 'musicOffsetDb': 1.0, 'duckDepthDb': 2.0, 'gapLiftDb': 1.0}},
}
json.dump(spec, open(os.path.join(H, 'E2A_Veer_V2_Audio_Spec.json'), 'w'), indent=1)
json.dump({'note': 'E2A Veer V2 Music Automation. timestamp = edit seconds; source_t = music source seconds (2-bar repeat at 16.80); gain_dB relative to '
                   'the reference level; cosine interpolation; soft voice ducking (2 dB, 90/700 ms) where voice priority is high/medium.',
           'points': [{'timestamp': a['t'], 'source_t': a['source_t'], 'gain_dB': a['gainDb'], 'interpolation': a['interp'], 'narrative_event': a['event'],
                       'voice_priority': a['voicePriority'], 'reason': a['reason'], 'scene': a['scene']} for a in auto]},
          open(os.path.join(H, 'E2A_Veer_V2_Music_Automation.json'), 'w'), indent=1)
print(len(auto), 'points')
