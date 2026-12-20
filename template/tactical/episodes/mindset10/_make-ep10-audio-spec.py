#!/usr/bin/env python3
"""E2A MINDSET EP10: audio spec for tools/cinematic/music_director.py + tools/audio/e2a_voice_first_mixer.py.
Voice = ONE continuous Nathaniel take (gen 72oeAejRAv3TsaxCRQA3), placed whole at +OFF (never cut, padded or moved).
Music = the E2A Mindset series bed (mindset_cinematic_d_minor_78bpm, ElevenLabs Music, generated for the series in EP02),
REUSED (0 cr). Voice first: the music sits under the speech everywhere; it only lifts after the last word (end card).
No SFX (rule 12 allows 0 when they add nothing; never any ball-bounce sound).
  python3 tactical/episodes/mindset10/_make-ep10-audio-spec.py -> mindset10/E2A_Mindset_EP10_Audio_Spec.json"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import ep10_edit as XE  # noqa: E402
W = XE.wt
P = [(0.0, -12.5, 'hook + the mistake', 'high'),
     (W('tim') - 0.3, -13.0, 'the real example (photos): music a touch lower for the facts', 'high'),
     (W('being', 2) - 0.3, -12.0, 'the closing line', 'high'),
     (W('advantage', end=True) + 0.05, -8.5, 'end card (music only)', 'none')]


def spec():
    pts = [{'t': round(t, 3), 'gainDb': g, 'interp': 'cosine', 'event': ev, 'voicePriority': vp, 'duckingEnabled': vp == 'high', 'reason': ''}
           for t, g, ev, vp in P]
    pts.append({'t': XE.DUR, 'gainDb': -9.0, 'interp': 'cosine', 'event': 'end (fade 1.0 s)', 'voicePriority': 'none', 'duckingEnabled': False, 'reason': ''})
    return {'id': 'e2a-mindset-ep10', 'note': 'Voice first. Measured + simulated; a human listening pass is still required.', 'duration': XE.DUR,
            'music': {'src': 'template/public/mindset10/music.mp3', 'edit_offset': 0.0, 'refGainDb': 0.0, 'fadeOut': 1.0,
                      'licence': 'ElevenLabs Music (paid plan), generated for the E2A Mindset series (EP02 bed), reused in EP10'},
            'voice': {'raw': 'template/public/mindset10/nathaniel-ep10-raw.mp3',
                      'take': 'ElevenLabs flow YY4NJeDLhkMWc0R2qEOw, TTS node Iwnsp2dyqymcxJ06YNds, gen 72oeAejRAv3TsaxCRQA3 (57.39 s, 443 cr). NEVER regenerate.',
                      'chunks': [[0.0, 57.39, XE.OFF]]},
            'automation': pts,
            'duck': {'depthDb': 3.0, 'attackMs': 90, 'releaseMs': 650, 'lookaheadMs': 150, 'thresholdDb': -42, 'maxTotalCutDb': 26},
            'eq': {'midHz': 2700, 'midQ': 0.9, 'midCutDb': -6.0, 'lowMidHz': 900, 'lowMidCutDb': -2.0},
            'master': {'lufs': -14.0, 'limiterDb': -2.3},
            'mixes': {}}


json.dump(spec(), open(os.path.join(H, 'E2A_Mindset_EP10_Audio_Spec.json'), 'w'), indent=1)
print('ok')
