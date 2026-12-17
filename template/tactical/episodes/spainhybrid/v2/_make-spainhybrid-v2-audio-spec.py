#!/usr/bin/env python3
"""SPAIN PnR HYBRID V002: audio spec (tools/cinematic/music_director.py via tools/audio/e2a_voice_first_mixer.py).
Voice = ONE continuous chunk of the V002 take (raw 0.03-33.40 at program 0; never cut inside, padded or moved).
Music = the V001 track (ElevenLabs Music gen u3VKUeZvMKcjlcOpuYuy, 0 new credits) cut BAR-ALIGNED for the loop: source 2.40 s
(downbeat) -> 35.94 s (14 bars of 2.396 s), atempo 1.0052 to the program length 33.367 s, NO fade out: the loop restarts on the
same downbeat (music_loop.wav is made by v2/final2.sh). Same automation level at the start and the end (loop seam).
  python3 v2/_make-spainhybrid-v2-audio-spec.py OUT.json --music /tmp/sp2/music-loop.wav --voice .../nathaniel-v2-raw.mp3"""
import argparse, json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import spainhybrid_edit_v2 as E  # noqa: E402
W = E.wt
P = [(0.0, -12.5, 'HOOK line over real footage (seam level)', 'high'),
     (W('first') - 0.35, -11.0, 'reality -> 3D transition lift', 'none'),
     (W('first') - 0.05, -12.5, 'ball screen / back screen explanation', 'high'),
     (W('now') - 0.15, -12.5, 'dilemma + three threats', 'high'),
     (W('two') - 0.2, -12.5, 'real payoff', 'high'),
     (E.DUR - 0.6, -12.5, 'END: CTA, back to the seam level', 'high')]


def spec(music, voice):
    pts = [{'t': round(t, 3), 'gainDb': g, 'interp': 'cosine', 'event': ev, 'voicePriority': vp, 'duckingEnabled': vp == 'high', 'reason': ''}
           for t, g, ev, vp in P]
    pts.append({'t': E.DUR, 'gainDb': -12.5, 'interp': 'cosine', 'event': 'loop seam (no fade)', 'voicePriority': 'high', 'duckingEnabled': True, 'reason': ''})
    return {'id': 'e2a-spain-pnr-hybrid-v002', 'note': 'Voice first. Measured + simulated; a human listening pass is still required.',
            'duration': E.DUR,
            'music': {'src': music, 'edit_offset': 0.0, 'refGainDb': 0.0, 'fadeOut': 0.0,
                      'licence': 'ElevenLabs Music (paid plan), generated 17 Dec 2026 for SPAIN PnR FILM BREAKDOWN, gen u3VKUeZvMKcjlcOpuYuy'},
            'voice': {'raw': voice,
                      'take': 'ElevenLabs flow CDPSadQbkvBLsx5XMkNQ, TTS node 9VXdd4Llcxh2Ph5zZmdS, gen lRZeRTBUC8oLSeYSMI7e (38.16 s, 329.5 cr). NEVER regenerate.',
                      'chunks': [[E.RAW_IN, E.RAW_OUT, -E.OFF]]},
            'automation': pts,
            'duck': {'depthDb': 3.0, 'attackMs': 90, 'releaseMs': 650, 'lookaheadMs': 150, 'thresholdDb': -42, 'maxTotalCutDb': 26},
            'eq': {'midHz': 2700, 'midQ': 0.9, 'midCutDb': -6.0, 'lowMidHz': 900, 'lowMidCutDb': -2.0},
            'master': {'lufs': -14.0, 'limiterDb': -2.3},
            'mixes': {}}


ap = argparse.ArgumentParser()
ap.add_argument('out'); ap.add_argument('--music', required=True); ap.add_argument('--voice', required=True)
a = ap.parse_args()
json.dump(spec(a.music, a.voice), open(a.out, 'w'), indent=1)
print(a.out)
