#!/usr/bin/env python3
"""SPAIN PnR FILM BREAKDOWN: audio spec for tools/cinematic/music_director.py + tools/audio/e2a_voice_first_mixer.py.
Voice = ONE Nathaniel take (gen ds7vR531rU0597rfVdLd), chunks from spainhybrid_edit.CHUNKS (cut only in its own pauses).
Music = ElevenLabs Music 40 s instrumental 100 BPM (gen u3VKUeZvMKcjlcOpuYuy), clearly secondary.
Same timeline for Version A (hybrid) and B (original): both edits share the act timings.
  python3 tactical/episodes/spainhybrid/_make-spainhybrid-audio-spec.py OUT.json"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import spainhybrid_edit as E  # noqa: E402
W = E.wt
P = [(0.0, -12.5, 'HOOK line over real footage', 'high'),
     (W('watch') - 0.2, -12.5, 'freeze + spotlight', 'high'),
     (W('this', 2, end=True) + 0.05, -9.5, 'reality -> 3D transition (music only)', 'none'),
     (W('the', 4) - 0.15, -12.5, 'screen 01 / screen 02 explanation', 'high'),
     (W('now') - 0.15, -12.5, 'dilemma + options', 'high'),
     (W('inside', 1, end=True) + 0.05, -10.0, 'option A finish (short beat)', 'none'),
     (W('here') - 0.15, -12.5, 'real payoff + recap + question', 'high'),
     (W('it', 2, end=True) + 0.05, -10.0, 'end hold: SWITCH? DROP? BLITZ?', 'none')]


def spec():
    pts = [{'t': round(t, 3), 'gainDb': g, 'interp': 'cosine', 'event': ev, 'voicePriority': vp, 'duckingEnabled': vp == 'high', 'reason': ''}
           for t, g, ev, vp in P]
    pts.append({'t': E.DUR, 'gainDb': -12.0, 'interp': 'cosine', 'event': 'end (fade 0.8 s)', 'voicePriority': 'none', 'duckingEnabled': False, 'reason': ''})
    return {'id': 'e2a-spain-pnr-film-breakdown', 'note': 'Voice first. Measured + simulated; a human listening pass is still required.',
            'duration': E.DUR,
            'music': {'src': 'template/public/spainhybrid/music-spainhybrid.mp3', 'edit_offset': 0.0, 'refGainDb': 0.0, 'fadeOut': 0.8,
                      'licence': 'ElevenLabs Music (paid plan), generated 17 Dec 2026 for SPAIN PnR FILM BREAKDOWN, gen u3VKUeZvMKcjlcOpuYuy'},
            'voice': {'raw': 'template/public/spainhybrid/nathaniel-spainhybrid-raw.mp3',
                      'take': 'ElevenLabs flow lUZfMG9RDrzyMMdBuRWA, TTS node PX5utcGU8LiTkdWlLCCA, gen ds7vR531rU0597rfVdLd (31.68 s, 290 cr). NEVER regenerate.',
                      'chunks': [[a, b, off] for a, b, off in E.CHUNKS]},
            'automation': pts,
            'duck': {'depthDb': 3.0, 'attackMs': 90, 'releaseMs': 650, 'lookaheadMs': 150, 'thresholdDb': -42, 'maxTotalCutDb': 26},
            'eq': {'midHz': 2700, 'midQ': 0.9, 'midCutDb': -6.0, 'lowMidHz': 900, 'lowMidCutDb': -2.0},
            'master': {'lufs': -14.0, 'limiterDb': -2.3},
            'mixes': {}}


out = [a for a in sys.argv[1:] if not a.startswith('--')][0]
json.dump(spec(), open(out, 'w'), indent=1)
print(out)
