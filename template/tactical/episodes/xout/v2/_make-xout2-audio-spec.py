#!/usr/bin/env python3
"""THE X-OUT V2: audio spec for tools/cinematic/music_director.py + tools/audio/e2a_voice_first_mixer.py.
Voice = ONE V2 Nathaniel take (gen hBKWYnUNwmBob4TojugT), chunks from xout2_edit.CHUNKS (cut only in its own pauses).
Music = the V1 ElevenLabs Music track (gen v1zXtnO1Mvyzsuj6OD8p), REUSED (0 cr), re-mixed from its own stem.
Owner V2: the music must be clearly secondary. Automation: speech -12.5 dB (V1 -12), music-only beats only a controlled lift
(-8 dB), dynamic EQ on the music while the voice speaks -7 dB @ 2.7 kHz (V1 -4 dB @ 2.6 kHz: +3 dB extra presence cut).
Variants A / B / C = music -6 / -8 / -10 dB relative to the V1 master mix (V1 mix A musicOffsetDb -2.5).
  python3 tactical/episodes/xout/v2/_make-xout2-audio-spec.py -> v2/E2A_XOut_V2_Audio_Spec.json"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import xout2_edit as XE  # noqa: E402
W = XE.wt
P = [(0.0, -12.5, 'HOOK dialogue', 'high'),
     (W('three', end=True) + 0.05, -9.5, 'the three goes in (short beat)', 'none'),
     (W('because') - 0.15, -12.5, 'coach: rotation not finished / THE X-OUT', 'high'),
     (W('x-out', end=True) + 0.05, -8.5, 'title beat THE X-OUT (music only, 0.4 s)', 'none'),
     (W('watch') - 0.15, -12.5, 'teaching: low man, two shooters, sink, rotations', 'high'),
     (W('speed', end=True) + 0.05, -8.5, 'GAME SPEED: drive before "Corner" (music only, 1.6 s)', 'none'),
     (W('corner', 3) - 0.15, -12.5, 'Corner. Wing. Already there. + quiz', 'high'),
     (W('wing', 4, end=True) + 0.05, -9.0, 'final question hold (music only)', 'none')]


def spec():
    pts = [{'t': round(t, 3), 'gainDb': g, 'interp': 'cosine', 'event': ev, 'voicePriority': vp, 'duckingEnabled': vp == 'high', 'reason': ''}
           for t, g, ev, vp in P]
    pts.append({'t': XE.DUR, 'gainDb': -10.0, 'interp': 'cosine', 'event': 'end (fade 0.8 s)', 'voicePriority': 'none', 'duckingEnabled': False, 'reason': ''})
    return {'id': 'e2a-xout-v2', 'note': 'Voice first. Measured + simulated; a human listening pass is still required.', 'duration': XE.DUR,
            'music': {'src': 'template/public/xout/music-xout.mp3', 'edit_offset': 0.0, 'refGainDb': 0.0, 'fadeOut': 0.8,
                      'licence': 'ElevenLabs Music (paid plan), generated 16 Dec 2026 for THE X-OUT, gen v1zXtnO1Mvyzsuj6OD8p (reused in V2)'},
            'voice': {'raw': 'template/public/xout/nathaniel-xout-v2-raw.mp3',
                      'take': 'ElevenLabs flow Fc8R6ifbiOiGtJ2JYq4r, TTS node tf2FCa3nuCHSCo8AuRYm, gen hBKWYnUNwmBob4TojugT (43.96 s, 422 cr). NEVER regenerate.',
                      'chunks': [list(c) for c in XE.CHUNKS]},
            'automation': pts,
            'duck': {'depthDb': 3.0, 'attackMs': 90, 'releaseMs': 650, 'lookaheadMs': 150, 'thresholdDb': -42, 'maxTotalCutDb': 26},
            'eq': {'midHz': 2700, 'midQ': 0.9, 'midCutDb': -7.0, 'lowMidHz': 900, 'lowMidCutDb': -2.0},
            'master': {'lufs': -14.0, 'limiterDb': -2.3},
            'mixes': {}}


json.dump(spec(), open(os.path.join(H, 'E2A_XOut_V2_Audio_Spec.json'), 'w'), indent=1)
print('ok')
