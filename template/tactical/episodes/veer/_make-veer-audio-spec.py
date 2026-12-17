#!/usr/bin/env python3
"""THE VEER ACTION: audio spec (voice placement + MUSIC AUTOMATION) for tools/cinematic/music_director.py.

Voice first. ONE Nathaniel take (flow aLoLCjoxktvmT83Dr2ar, generation rEzQZDyCqXW1zSJYYAzJ, 28.03 s, 305 cr) in 5 chunks cut only
at RMS minima inside the take's own pauses (veer_edit.CHUNKS); nothing stretched. Music = ElevenLabs Music v2.5 original
instrumental generated for this video (same flow, generation I1klprde3QXqJjITKind, 36.0 s, -18.9 LUFS, Scribe check: no vocals),
edit 0 = source 0; its 2-bar accents (~4.5 / 9.5 / 14 / 19 / 24 / 28.5 s) already sit on the edit's beats (veer reveal, dilemma, the
three, the layup, the recap). Small automation moves only at: hook, veer reveal, finish 1, finish 2, close (owner brief).
No ball-bounce / sneaker SFX, no hits, no whooshes.
  python3 tactical/episodes/veer/_make-veer-audio-spec.py  -> E2A_Veer_Audio_Spec.json + E2A_Veer_Music_Automation.json
"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
from veer_edit import CHUNKS, DUR  # noqa: E402

P = [  # (edit t, gain dB vs reference, event, voice priority, reason)
    (0.00, -6.0, 'HOOK: "One of the deadliest actions in basketball?" over the close 3D action', 'high', 'quiet intro of the track: voice on top, music present'),
    (2.55, -6.0, 'end of the question', 'high', 'hold'),
    (2.85, -9.0, 'TITLE: "The Veer Action."', 'high', 'title under the voice'),
    (4.45, -12.5, 'BALL SCREEN: "It starts like a pick and roll..."', 'high', 'explanation: music 12-13 dB under the voice'),
    (9.90, -12.5, 'before "he changes direction"', 'high', 'hold'),
    (10.20, -10.5, 'VEER REVEAL: the expected roll is erased, the real path draws', 'high', 'small lift (+2 dB) on the reveal'),
    (11.40, -12.5, '"and sets another screen for the shooter"', 'high', 'back under'),
    (13.55, -11.0, 'DECISION POINT: "Now the defense has a problem."', 'high', '+1.5 dB tension on the held frame (music accent ~14 s)'),
    (15.70, -12.5, '01 HELP: "Help on the drive..."', 'high', 'scenario explanation'),
    (19.30, -12.5, 'end "open three"', 'high', 'hold to the last syllable'),
    (19.60, -7.5, 'FINISH 1: the three goes in (music only)', 'none', 'breath swell in the 1.8 s gap (accent ~19 s)'),
    (20.85, -12.5, '02 STAY HOME (match cut): "Stay with the shooter..."', 'high', 'back under before the phrase'),
    (24.10, -12.5, 'end "attack the basket"', 'high', 'hold'),
    (24.35, -8.0, 'FINISH 2: the layup (music only)', 'none', 'breath swell in the 1.2 s gap (accent ~24 s)'),
    (25.25, -11.0, 'RECAP: "Two screens. Two threats. One intelligent action."', 'high', 'payoff, slightly fuller than the explanation'),
    (28.70, -11.0, 'end "intelligent action"', 'high', 'hold'),
    (28.85, -12.0, 'CLOSE: "That\'s the beauty of European basketball."', 'high', 'voice first on the closing line'),
    (31.15, -12.0, 'end of the narration', 'high', 'hold to the last syllable'),
    (31.45, -5.0, 'END CARD: type + visual CTA (not spoken)', 'none', 'final resolution swell into the track\'s own ring-out'),
    (DUR, -5.0, 'end (fade 0.8 s)', 'none', 'natural end'),
]
SCENE = lambda t: ('HOOK' if t < 2.65 else 'TITLE' if t < 4.5 else 'BALL SCREEN' if t < 8.3 else 'THE VEER' if t < 13.5 else 'DECISION POINT' if t < 15.6
                   else '01 HELP' if t < 20.95 else '02 STAY HOME' if t < 25.3 else 'RECAP' if t < 28.9 else 'CLOSE' if t < 31.35 else 'END CARD')
auto = [{'t': t, 'source_t': t, 'gainDb': g, 'interp': 'cosine', 'event': ev, 'musical': '', 'voicePriority': vp, 'duckingEnabled': vp in ('high', 'medium'),
         'reason': why, 'scene': SCENE(t)} for t, g, ev, vp, why in P]
assert all(a['t'] < b['t'] for a, b in zip(auto, auto[1:]))
spec = {
    'id': 'e2a-veer-action-fable-v1',
    'note': 'Voice first. Gains relative to the reference level (0 dB ~ narration loudness: music -18.9 LUFS, raw voice -23.9 LUFS, refGainDb 0.0 after the first measured mix: voice 19 dB over music in the phone band was too dry). '
            'Audio is MEASURED (loudness, true peak, voice/music separation), not listened by a human.',
    'duration': DUR,
    'music': {'src': 'template/public/veer/music-b.mp3', 'edit_offset': 0.0, 'refGainDb': 0.0, 'fadeOut': 0.8,
              'licence': 'ElevenLabs Music (paid plan, commercial use), generated 15 Dec 2026 for this video, flow aLoLCjoxktvmT83Dr2ar gen I1klprde3QXqJjITKind'},
    'voice': {'raw': 'template/public/veer/nathaniel-veer-raw.mp3',
              'take': 'ElevenLabs flow aLoLCjoxktvmT83Dr2ar, TTS node z2lBAV4MtNfbO1uOoi8r, generation rEzQZDyCqXW1zSJYYAzJ (28.03 s, 305 cr, sha256 f903916a...). NEVER regenerate.',
              'words': 'REAL Scribe STT of the take uploaded as an asset (154 cr): 87 words = script; "Veer" transcribed as veer',
              'chunks_note': '[take_start, take_end, offset]: edges at RMS minima (<= -90 dBFS) in the take\'s pauses; each chunk moved whole',
              'chunks': [list(c) for c in CHUNKS]},
    'automation': auto,
    'duck': {'depthDb': 2.0, 'attackMs': 90, 'releaseMs': 700, 'lookaheadMs': 150, 'thresholdDb': -42, 'maxTotalCutDb': 24},
    'eq': {'midHz': 2600, 'midQ': 1.0, 'midCutDb': -4.0, 'lowMidHz': 900, 'lowMidCutDb': -1.5},
    'master': {'lufs': -14.0, 'limiterDb': -1.6},
    'mixes': {'A': {'label': 'VOICE PRIORITY', 'musicOffsetDb': -2.5, 'duckDepthDb': 2.5, 'gapLiftDb': 0.0},
              'B': {'label': 'PREMIUM', 'musicOffsetDb': 0.0, 'duckDepthDb': 2.0, 'gapLiftDb': 0.0},
              'C': {'label': 'CONTROLLED CINEMATIC', 'musicOffsetDb': 1.0, 'duckDepthDb': 2.0, 'gapLiftDb': 1.0}},
}
json.dump(spec, open(os.path.join(H, 'E2A_Veer_Audio_Spec.json'), 'w'), indent=1)
json.dump({'note': 'E2A Veer Music Automation. timestamp = edit seconds = music source seconds; gain_dB relative to the reference level; cosine interpolation; '
                   'soft voice ducking (2 dB, 90/700 ms) where voice priority is high.',
           'points': [{'timestamp': a['t'], 'gain_dB': a['gainDb'], 'interpolation': a['interp'], 'narrative_event': a['event'], 'voice_priority': a['voicePriority'],
                       'reason': a['reason'], 'scene': a['scene']} for a in auto]},
          open(os.path.join(H, 'E2A_Veer_Music_Automation.json'), 'w'), indent=1)
print(len(auto), 'points')
