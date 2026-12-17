#!/usr/bin/env python3
"""E2A ORIGINALS EP04 V2 THE TRIANGLE OFFENSE: audio spec (voice placement + CONTROLLED MUSIC DIRECTOR automation).

Owner V2 brief (15 Dec 2026): keep the owner song (E2A_Triangle_Offense_Music.wav, source offset 2.749 s); the piano was too
prominent in V1: work on the MUSIC STEM only (never the overall level), relative reductions vs the V1 automation per section
(0-4 -2 dB; 4-8 -5; 8-19 -2/-3; 19-29 -2; 29-44 -3; 44-48 -4/-5; 48-54 -3; 54-56 -6; 56-62 -4), a dynamic EQ on the piano band
(1.5-4 kHz, ~3 dB, only while the voice speaks), voice dominant, no pumping, no swell after each phrase.
V1 levels (E2A_Triangle_Music_Automation.json) were mapped to the V2 timeline by narrative section, then the owner reductions applied.
Mix tests on the piano-heavy section (edit 10-20 s; measured 1.5-4 kHz share peaks at edit 12 and 16-18):
  A = -3 dB (owner table with -3 where it says -5: overall +2 dB vs B), no dynamic EQ
  B = -5 dB (owner table), no dynamic EQ
  C = -5 dB + dynamic piano EQ (2.4 kHz, Q 0.7, -3.5 dB, crossfaded by voice activity)
Voice: ONE Nathaniel take V2 (flow ZGfIvsqRQ9JYsHmHLEME, TTS node 4AB5rUHbdunBOEfTOqBy, generation iMquMZfAezA2y4IelRON, 52.43 s,
523 cr; real Scribe STT = script exact, "offensive" transcribed correctly). 11 chunks cut at RMS minima (<= -89 dBFS) in pauses.
  python3 tactical/episodes/triangle/_make-triangle-v2-audio-spec.py -> E2A_Triangle_V2_Audio_Spec.json + E2A_Triangle_V2_Music_Automation.json
"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
SRC_OFF = 2.749
DUR = 64.3
CHUNKS = [[0.0, 8.01, 0.25], [8.01, 14.13, 0.45], [14.13, 23.13, 0.6], [23.13, 26.89, 1.0], [26.89, 30.17, 1.25], [30.17, 32.89, 3.55],
          [32.89, 36.23, 6.5], [36.23, 38.89, 8.75], [38.89, 40.89, 9.0], [40.89, 44.94, 10.6], [44.94, 52.43, 11.4]]

# (edit t, V1 level, owner reduction, interp, narrative, musical, voice priority, reason)
P = [
    (0.00, -10.0, -2.0, 'HOOK 3D action: "One of the deadliest offensive systems in basketball history?"', 'quiet intro, onset src 2.81', 'high', 'V1 hook -10, owner 0-4 s -2'),
    (3.55, -10.0, -2.0, 'end of the question', 'energy rises', 'high', 'hold'),
    (4.00, -7.0, -5.0, 'TITLE / JORDAN: "The triangle offense that helped Michael Jordan win six championships."', 'piano accents (1.5-4 kHz share high edit 2-6)', 'high', 'V1 swell -7 was too loud: owner 4-8 s -5'),
    (8.15, -7.0, -5.0, 'end "championships"', '', 'high', 'hold'),
    (8.50, -12.0, -2.5, 'ARCHITECTS: "Phil Jackson and Tex Winter understood one thing."', 'piano heavy edit 12-13', 'high', 'V1 -12, owner 8-19 s -2/-3'),
    (14.30, -12.0, -2.5, '"Every player on the floor had to be a threat." ends', '', 'high', 'hold'),
    (14.70, -14.0, -2.0, 'FORMATION 3D: "Watch closely. Three players form a triangle..."', 'piano heavy edit 16-18', 'high', 'V1 -14, owner 19-29 -2'),
    (23.75, -14.0, -2.0, 'end "opposite side"', '', 'high', 'hold'),
    (23.95, -13.0, -3.0, 'DILEMMA: "Once the ball enters the post, the defense has a decision to make."', 'energy change', 'high', 'second hook: +1 dB tension vs explanation (V1 -13), owner -3'),
    (27.85, -13.0, -3.0, 'end "decision to make"', '', 'high', 'hold'),
    (28.15, -14.0, -3.0, '01 STAY HOME', '', 'high', 'scenario, V1 -14, owner 29-44 -3'),
    (31.25, -14.0, -3.0, 'end "one-on-one"', '', 'high', 'hold'),
    (31.75, -12.0, -3.0, 'Jordan attacks, music only (breath)', 'piano heavy edit 32-34', 'none', 'small breath, no big swell'),
    (33.45, -14.0, -3.0, '02 SEND HELP', '', 'high', 'scenario'),
    (36.50, -14.0, -3.0, 'end "left open"', '', 'high', 'hold'),
    (36.95, -12.0, -3.0, 'skip pass + shot, music only', '', 'none', 'breath'),
    (39.10, -14.0, -3.0, '03 BACKDOOR', '', 'high', 'scenario'),
    (42.80, -14.0, -3.0, 'end "opens up"', '', 'high', 'hold'),
    (43.25, -11.0, -4.5, 'backdoor finish, music only', '', 'none', 'V1 44-48 swell region, owner -4/-5'),
    (44.80, -9.0, -4.5, '"Same formation. Different answers."', '', 'medium', 'reveal kept but 4.5 dB lower than V1'),
    (47.65, -9.0, -4.5, 'end "different answers"', '', 'medium', 'hold'),
    (47.85, -13.0, -3.0, 'THEORY -> REALITY: "Now watch the Bulls bring it to life."', '', 'high', 'V1 -13, owner 48-54 -3'),
    (49.75, -13.0, -3.0, 'end "life"', '', 'high', 'hold'),
    (50.20, -5.0, -6.0, 'real Bulls possession, music only', 'sustained energy', 'none', 'V1 -5 swell, owner 54-56 -6: moderate lift only'),
    (51.15, -5.0, -6.0, 'freeze on the observed shape', '', 'none', 'hold'),
    (51.45, -13.0, -3.0, '"It wasn\'t about memorizing a play. It was about reading the game."', 'piano heavy edit 52-54', 'high', 'back under'),
    (55.55, -13.0, -3.0, 'end "reading the game"', '', 'high', 'hold'),
    (56.30, -11.0, -4.0, 'DYNASTY: "Jordan brought the greatness. The triangle brought it all together."', '', 'high', 'V1 -11, owner 56-62 -4'),
    (60.10, -11.0, -4.0, 'end "together"', '', 'high', 'hold'),
    (60.40, -9.5, -4.0, '"Six championships. One legendary offense."', 'the track gets quieter src 62-66', 'high', 'V1 -9.5, owner -4'),
    (63.70, -9.5, -4.0, 'end of the narration', '', 'high', 'hold to the last syllable'),
    (64.00, -5.0, -3.0, 'logo + CTA, music only', 'natural fade', 'none', 'modest final resolution (V1 -4)'),
    (64.30, -5.0, -3.0, 'end (fade 0.9 s; source out 67.05 < transient 67.06)', '', 'none', 'end'),
]
SCENE = lambda t: ('HOOK' if t < 8.4 else 'ARCHITECTS' if t < 11.9 else 'EVERY PLAYER' if t < 14.6 else 'FORMATION 3D' if t < 24.0 else
                   'DILEMMA' if t < 28.0 else '01 STAY HOME' if t < 33.6 else '02 SEND HELP' if t < 39.3 else '03 BACKDOOR' if t < 45.0 else
                   'SAME FORMATION' if t < 47.8 else 'REAL GAME' if t < 56.4 else 'DYNASTY + CTA')
auto = [{'t': t, 'source_t': round(t + SRC_OFF, 3), 'gainDb': round(v1 + red, 2), 'v1GainDb': v1, 'ownerReductionDb': red, 'interp': 'cosine',
         'event': ev, 'musical': mu, 'voicePriority': vp, 'duckingEnabled': vp in ('high', 'medium'), 'reason': why, 'scene': SCENE(t)}
        for t, v1, red, ev, mu, vp, why in P]
assert all(a['t'] < b['t'] for a, b in zip(auto, auto[1:]))
spec = {
    'id': 'e2a-originals-ep04-triangle-offense-v2',
    'note': 'Voice first. Music = owner WAV (sha256 69b9ed6d...91ab21f, 67.174 s), edit 0 = source 2.749. Gains relative to the reference level. '
            'Audio is MEASURED, not listened (no human listening in this session).',
    'duration': DUR,
    'music': {'src': 'template/public/triangle/E2A_Triangle_Offense_Music.wav', 'edit_offset': SRC_OFF, 'refGainDb': -10.6, 'fadeOut': 0.9,
              'sha256_owner_wav': '69b9ed6de650023b1edae0f9914e9e3ee977ecfe4704a7c02627d4ebf91ab21f'},
    'voice': {'raw': 'template/public/triangle/v2/nathaniel-v2-raw.mp3',
              'take': 'ElevenLabs flow ZGfIvsqRQ9JYsHmHLEME, TTS node 4AB5rUHbdunBOEfTOqBy, generation iMquMZfAezA2y4IelRON (52.43 s, 523 cr). NEVER regenerate.',
              'stt': 'REAL Scribe STT on the uploaded take (asset node i6vSli1LXkrfUnwPShDP -> STT lvvtLGc6ljhTVB8mQ3g0, 288 cr): text = script',
              'chunks_note': '[take_start, take_end, offset]: edges at RMS minima in pauses; each chunk moved whole', 'chunks': CHUNKS},
    'automation': auto,
    'duck': {'depthDb': 2.0, 'attackMs': 90, 'releaseMs': 700, 'lookaheadMs': 150, 'thresholdDb': -42, 'maxTotalCutDb': 26},
    'eq': {'midHz': 2400, 'midQ': 0.7, 'midCutDb': -3.5, 'lowMidHz': 900, 'lowMidCutDb': -1.0},
    'master': {'lufs': -14.0, 'limiterDb': -1.5},
    'mixes': {'A': {'label': 'TEST A: piano section -3 dB', 'musicOffsetDb': 2.0, 'duckDepthDb': 2.0, 'gapLiftDb': 0.0, 'dynEq': False},
              'B': {'label': 'TEST B: -5 dB', 'musicOffsetDb': 0.0, 'duckDepthDb': 2.0, 'gapLiftDb': 0.0, 'dynEq': False},
              'C': {'label': 'TEST C: -5 dB + dynamic piano EQ', 'musicOffsetDb': 0.0, 'duckDepthDb': 2.0, 'gapLiftDb': 0.0, 'dynEq': True}},
}
json.dump(spec, open(os.path.join(H, 'E2A_Triangle_V2_Audio_Spec.json'), 'w'), indent=1)
json.dump({'note': 'E2A Triangle V2 Music Automation. timestamp = edit s; source_timestamp = owner WAV s; gain_dB = V1 level + owner reduction; '
                   'cosine interpolation; soft voice ducking 2 dB (90/700 ms) where voice priority high/medium.',
           'points': [{'timestamp': a['t'], 'source_timestamp': a['source_t'], 'gain_dB': a['gainDb'], 'v1_gain_dB': a['v1GainDb'],
                       'owner_reduction_dB': a['ownerReductionDb'], 'interpolation': a['interp'], 'narrative_event': a['event'],
                       'musical_event': a['musical'], 'voice_priority': a['voicePriority'], 'reason': a['reason']} for a in auto]},
          open(os.path.join(H, 'E2A_Triangle_V2_Music_Automation.json'), 'w'), indent=1)
print(len(auto), 'points')
