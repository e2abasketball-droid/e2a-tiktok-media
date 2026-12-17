#!/usr/bin/env python3
"""THE X-OUT: audio spec (voice placement + music automation) for tools/cinematic/music_director.py.

Voice first. ONE Nathaniel take (ElevenLabs flow Qw5ELbx2H7HrK9KwIBdX, gen f83FY2h5EyAEHq5bdaoH, 48.1 s, 452.5 cr) cut into
chunks only inside its own pauses (xout_edit.CHUNKS); nothing stretched, nothing re-spoken. Music = ElevenLabs Music
(gen v1zXtnO1Mvyzsuj6OD8p, 60 s, instrumental, 450 cr), generated for this video. No ball-bounce / sneaker SFX.
  python3 tactical/episodes/xout/_make-xout-audio-spec.py -> E2A_XOut_Audio_Spec.json
"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import xout_edit as XE  # noqa: E402

P = [(0.00, -8.0, 'HOOK: "I stopped the layup!"', 'high'),
     (2.00, -6.5, 'THE SKIP + CORNER THREE (music only)', 'none'),
     (4.30, -10.0, '"So how is that corner three on me?" WHOSE FAULT?', 'high'),
     (6.85, -12.0, 'DIALOGUE: look at the wing defender / leave his man?', 'high'),
     (12.95, -9.0, 'TITLE: THE X-OUT', 'high'),
     (15.0, -7.5, 'title beat (music only, 1.2 s)', 'none'),
     (16.2, -12.5, 'REWIND: teaching', 'high'),
     (27.2, -11.0, 'decision beat "Right in the middle of them?"', 'high'),
     (29.2, -12.5, 'sink / pass / corner / wing', 'high'),
     (42.8, -10.0, 'SEE THE X?', 'high'),
     (43.8, -7.0, 'GAME SPEED (lift)', 'medium'),
     (50.2, -11.5, 'QUIZ: "Now flip it..."', 'high'),
     (56.4, -7.5, 'COMMENT A, B OR C + logo (music only)', 'none')]


def spec():
    pts = [{'t': t, 'gainDb': g, 'interp': 'cosine', 'event': ev, 'voicePriority': vp, 'duckingEnabled': vp in ('high', 'medium'), 'reason': ''}
           for t, g, ev, vp in P]
    pts.append({'t': XE.DUR, 'gainDb': -9.0, 'interp': 'cosine', 'event': 'end (fade 0.8 s)', 'voicePriority': 'none', 'duckingEnabled': False, 'reason': 'natural end'})
    for p in pts:
        p['source_t'] = p['t']
    return {
        'id': 'e2a-xout',
        'note': 'Voice first. Audio is MEASURED (loudness, true peak, voice/music separation); a human listening pass is still required.',
        'duration': XE.DUR,
        'music': {'src': 'template/public/xout/music-xout.mp3', 'edit_offset': 0.0, 'refGainDb': 0.0, 'fadeOut': 0.8,
                  'licence': 'ElevenLabs Music (paid plan, commercial use), generated 16 Dec 2026 for this video, flow Qw5ELbx2H7HrK9KwIBdX gen v1zXtnO1Mvyzsuj6OD8p'},
        'voice': {'raw': 'template/public/xout/nathaniel-xout-raw.mp3',
                  'take': 'ElevenLabs flow Qw5ELbx2H7HrK9KwIBdX, TTS node 8PdV8NOqRzxfJY3gXulG, generation f83FY2h5EyAEHq5bdaoH (48.1 s, 452.5 cr). NEVER regenerate.',
                  'words': 'Scribe on the TTS node (0 cr): script exact',
                  'chunks': [list(c) for c in XE.CHUNKS]},
        'automation': pts,
        'duck': {'depthDb': 2.0, 'attackMs': 90, 'releaseMs': 700, 'lookaheadMs': 150, 'thresholdDb': -42, 'maxTotalCutDb': 24},
        'eq': {'midHz': 2600, 'midQ': 1.0, 'midCutDb': -4.0, 'lowMidHz': 900, 'lowMidCutDb': -1.5},
        'master': {'lufs': -14.0, 'limiterDb': -1.6},
        'mixes': {'A': {'label': 'VOICE PRIORITY', 'musicOffsetDb': -2.5, 'duckDepthDb': 2.5, 'gapLiftDb': 0.0},
                  'B': {'label': 'PREMIUM', 'musicOffsetDb': 0.0, 'duckDepthDb': 2.0, 'gapLiftDb': 0.0}},
    }


json.dump(spec(), open(os.path.join(H, 'E2A_XOut_Audio_Spec.json'), 'w'), indent=1)
print('ok')
