#!/usr/bin/env python3
"""E2A MINDSET EP09 - voice-first audio spec for tools/cinematic/music_director.py + tools/audio/e2a_voice_first_mixer.py.
ONE continuous Nathaniel take (one chunk, fixed offset OFF, never cut/padded), the E2A Mindset series score under it."""
import json, os, sys

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import m09_edit as ED  # noqa: E402
W = ED.wt
P = [(0.0, -12.5, 'hook + the possession + boss / leader scenes', 'high'),
     (W('with') - 0.25, -13.0, 'real example: Pau Gasol (facts and quotes, voice first)', 'high'),
     (W('a', 3) - 0.3, -11.5, 'close lines', 'high'),
     (ED.VOICE_END + 0.05, -8.0, 'musical close + logo', 'none')]


def spec():
    pts = [{'t': round(t, 3), 'gainDb': g, 'interp': 'cosine', 'event': ev, 'voicePriority': vp, 'duckingEnabled': vp == 'high', 'reason': ''}
           for t, g, ev, vp in P]
    pts.append({'t': ED.DUR, 'gainDb': -10.0, 'interp': 'cosine', 'event': 'end (fade 1.2 s)', 'voicePriority': 'none', 'duckingEnabled': False, 'reason': ''})
    return {'id': 'e2a-mindset-ep09', 'note': 'Voice first. Measured + simulated; a human listening pass is still required.', 'duration': ED.DUR,
            'music': {'src': 'template/public/m09/music-mindset.mp3', 'edit_offset': 0.0, 'refGainDb': 0.0, 'fadeOut': 1.2,
                      'licence': 'E2A Mindset series score (mindset_cinematic_d_minor_78bpm.mp3), generated for the series with ElevenLabs Music (EP02), reused'},
            'voice': {'raw': 'template/public/m09/nathaniel-m09-raw.mp3',
                      'take': 'ElevenLabs flow TGdRIRSDwa0CgBTHlMMn, TTS node EyIkhu9OfsUfWd86M6Q1, gen tm0iMx6i64yNxa8YVudk (67.40 s, 486 cr). NEVER regenerate.',
                      'chunks': [[0.0, 67.45, ED.OFF]]},
            'automation': pts,
            'duck': {'depthDb': 3.0, 'attackMs': 90, 'releaseMs': 650, 'lookaheadMs': 150, 'thresholdDb': -42, 'maxTotalCutDb': 26},
            'eq': {'midHz': 2700, 'midQ': 0.9, 'midCutDb': -7.0, 'lowMidHz': 900, 'lowMidCutDb': -2.0},
            'master': {'lufs': -14.0, 'limiterDb': -2.3},
            'mixes': {}}


json.dump(spec(), open(os.path.join(H, 'E2A_Mindset_EP09_Audio_Spec.json'), 'w'), indent=1)
print('ok', ED.DUR)
