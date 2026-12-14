#!/usr/bin/env python3
"""E2A ORIGINALS EP04 THE TRIANGLE OFFENSE: audio spec (voice placement + MUSIC AUTOMATION) for tools/cinematic/music_director.py.

Owner rules (EP04 brief): the owner's WhatsApp-video audio is the ONLY music (no substitution), SOURCE IN 2.75 / OUT 66.30, the
late transient at 67.06 excluded (edit ends 64.0 = source 66.75, music fades from edit 63.0); music 12-18 dB under the voice during
explanation; swells ONLY at the Jordan reveal, the "different answers" reveal, the transition to the real game and the final
resolution; smooth ramps (level reached ~150-250 ms before a phrase, 0.6-1.2 s recoveries); soft ducking, no pumping.
Gains are dB relative to the REFERENCE level: refGainDb -10.6 puts 0 dB at the narration loudness (music -14.2 LUFS, raw voice
-24.8 LUFS), so "-14" = music ~14 LU under the voice before ducking. Mixes A Voice Priority / B Premium Documentary / C Controlled Cinematic.

Voice: ONE Nathaniel take (flow RlkmOEcTFoKsnqXEUODl, generation jGDOLuMSv3oQsOJiDCTl, 58.4 s, 539.5 cr), placed in 11 chunks cut
only inside measured pauses (>= 0.25 s); every chunk moved whole, nothing stretched.
  python3 tactical/episodes/triangle/_make-triangle-audio-spec.py  -> E2A_Triangle_Audio_Spec.json + E2A_Triangle_Music_Automation.json
"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
SRC_OFF = 2.75            # SOURCE = EDIT + 2.75 (owner provisional edit)
CHUNKS = [[0.0, 8.105, 0.25], [8.105, 18.53, 0.30], [18.53, 28.11, 0.55], [28.11, 33.865, 0.70], [33.865, 36.70, 0.85], [36.70, 39.23, 1.75],
          [39.23, 42.815, 2.35], [42.815, 45.15, 3.05], [45.15, 51.425, 3.25], [51.425, 55.23, 4.35], [55.23, 58.7, 4.45]]   # edges = RMS minima (<= -88 dBFS) found within +-0.2 s of the aligned pauses

# (edit t, gain dB, interp, narrative event, musical event, voice priority, reason)
P = [
    (0.00, -10.0, 'cosine', 'HOOK: "One of the deadliest offensive systems in basketball history?"', 'music onset src 2.81 (edit 0.06), quiet intro', 'high', 'hook under the question'),
    (3.70, -10.0, 'cosine', 'end of the question', 'energy rises src 4.5-6 (edit 1.75-3.25)', 'high', 'hold'),
    (4.05, -7.0, 'cosine', 'JORDAN REVEAL: title + "...helped Michael Jordan win six championships"', 'accents edit 4.41 / 5.24 / 5.67', 'medium', 'SWELL 1 (owner: Jordan reveal), voice still clear'),
    (8.20, -7.0, 'cosine', 'end "six championships"', '', 'medium', 'hold to the last word'),
    (8.65, -12.0, 'cosine', 'ARCHITECTS: "Phil Jackson and Tex Winter understood..."', 'section edit 7.86 (novelty 0.12)', 'high', 'back under the explanation (-12)'),
    (13.20, -12.0, 'cosine', '"Even the greatest player... the entire team is a threat"', 'section edit 10.36 / 15.11', 'high', 'hold'),
    (18.70, -12.0, 'cosine', 'end "threat"', '', 'high', 'hold'),
    (19.00, -10.5, 'cosine', 'breath before "Watch closely"', '', 'none', 'small breath'),
    (19.15, -14.0, 'cosine', 'TACTICAL 3D: "Watch closely. Three players form a triangle..."', 'section edit 21.61 (novelty 0.31)', 'high', 'owner 12-18 dB under the voice: -14'),
    (28.80, -14.0, 'cosine', 'end "opposite side"', 'big section edit 28.36 (novelty 0.67) lands under speech: no swell', 'high', 'hold'),
    (28.88, -14.0, 'cosine', 'POST ENTRY: "Once the ball enters the post, the movement begins."', '', 'high', 'hold'),
    (31.90, -13.0, 'cosine', 'DECISION POINT: "But here\'s what made it so difficult to defend."', 'accent edit 30.64', 'high', '+1 dB tension under the freeze'),
    (34.70, -14.0, 'cosine', '01 STAY HOME', '', 'high', 'scenario explanation'),
    (37.75, -14.0, 'cosine', 'end "one-on-one"', '', 'high', 'hold'),
    (38.15, -11.0, 'cosine', 'the pull-up, music-only breath', '', 'none', 'breath (0.9 s gap)'),
    (38.45, -14.0, 'cosine', '02 SEND HELP', 'section edit 38.11 (novelty 0.64) sits in the breath', 'high', 'scenario explanation'),
    (41.10, -14.0, 'cosine', 'end "open man"', '', 'high', 'hold'),
    (41.35, -12.0, 'cosine', 'the three, music-only breath', '', 'none', 'short breath (0.6 s gap)'),
    (41.55, -14.0, 'cosine', '03 OVERPLAY THE CUTTER', '', 'high', 'scenario explanation'),
    (45.30, -14.0, 'cosine', 'end "open up the lane"', '', 'high', 'hold'),
    (45.70, -9.0, 'cosine', 'the layup, music-only', 'accents edit 45.25 / 45.69', 'none', 'breath into the reveal'),
    (45.95, -9.0, 'cosine', '"Same formation. Different answers." (triptych)', 'section edit 46.86', 'medium', 'SWELL 2 (owner: the different answers reveal), voice stays ahead'),
    (48.35, -9.0, 'cosine', 'end "different answers"', '', 'medium', 'hold'),
    (48.75, -13.0, 'cosine', '"It wasn\'t about memorizing a play. It was about reading the game."', '', 'high', 'reflective, back under'),
    (54.75, -13.0, 'cosine', '"Now watch the Bulls bring it to life." ends', 'accents edit 49.41 / 51.30 / 52.73', 'high', 'hold until "life"'),
    (55.25, -5.0, 'cosine', 'THEORY -> REALITY: the real Bulls possession, music only', 'accent edit 53.19 tail, sustained energy', 'none', 'SWELL 3 (owner: transition to the real game), 0.5 s ramp in the 1.1 s gap'),
    (55.70, -5.0, 'cosine', 'freeze + observed triangle on the real footage', '', 'none', 'hold'),
    (56.00, -11.0, 'cosine', '"Jordan brought the greatness. The triangle brought it all together."', 'section edit 55.11', 'high', 'voice first over the real game'),
    (59.80, -11.0, 'cosine', 'end "together"', '', 'high', 'hold'),
    (60.00, -9.5, 'cosine', '"Six championships. One legendary offense."', 'quiet ending src 62-66.3 (edit 59.25-63.55)', 'high', 'the track itself gets quieter: lift so the close keeps its weight'),
    (62.95, -9.5, 'cosine', 'end of the narration', '', 'high', 'hold to the last syllable'),
    (63.25, -4.0, 'cosine', 'FINAL RESOLUTION: logo + CTA', 'short recovery src ~63.5-66 then fade', 'none', 'SWELL 4 (owner: final resolution) into the natural fade'),
    (64.00, -4.0, 'cosine', 'end (music fade 0.9 s; source out 66.75 < transient 67.06)', '', 'none', 'natural end, transient excluded'),
]
SCENE = lambda t: ('HOOK' if t < 3.95 else 'JORDAN REVEAL' if t < 8.45 else 'ARCHITECTS' if t < 13.3 else 'THE TEAM' if t < 19.2 else
                   'FORMATION 3D' if t < 28.95 else 'POST ENTRY 3D' if t < 31.9 else 'DECISION POINT' if t < 34.75 else '01 STAY HOME' if t < 38.6 else
                   '02 SEND HELP' if t < 41.7 else '03 BACKDOOR' if t < 46.0 else 'SAME FORMATION / DIFFERENT ANSWERS' if t < 48.55 else
                   'READING THE GAME' if t < 52.6 else 'REAL GAME' if t < 59.9 else 'LEGACY + CTA')
auto = [{'t': t, 'source_t': round(t + SRC_OFF, 3), 'gainDb': g, 'interp': ip, 'event': ev, 'musical': mu, 'voicePriority': vp,
         'duckingEnabled': vp in ('high', 'medium'), 'reason': why, 'scene': SCENE(t)} for t, g, ip, ev, mu, vp, why in P]
assert all(a['t'] < b['t'] for a, b in zip(auto, auto[1:]))
spec = {
    'id': 'e2a-originals-ep04-triangle-offense',
    'note': 'Voice first. Music = owner WAV E2A_Triangle_Offense_Music.wav (audio of the owner\'s WhatsApp video, sha256 69b9ed6d...91ab21f, 67.174 s), '
            'edit 0 = source 2.75. Gains relative to the reference level (0 dB ~ narration loudness). Audio is MEASURED, not listened.',
    'duration': 64.0,
    'music': {'src': 'template/public/triangle/E2A_Triangle_Offense_Music.wav', 'edit_offset': SRC_OFF, 'refGainDb': -10.6, 'fadeOut': 0.9,
              'sha256_owner_wav': '69b9ed6de650023b1edae0f9914e9e3ee977ecfe4704a7c02627d4ebf91ab21f'},
    'voice': {'raw': 'template/public/triangle/nathaniel-triangle-raw.mp3',
              'take': 'ElevenLabs flow RlkmOEcTFoKsnqXEUODl, TTS node 2NdntiGFiCSootah9CUM, generation jGDOLuMSv3oQsOJiDCTl (58.4 s, 539.5 cr, sha256 6cb3cf73...b5c4). NEVER regenerate.',
              'words': 'Scribe node BgntJlyObRjfXG23k3U0 connected to the TTS node (0 cr): 162 words = script, tags not spoken (silencedetect)',
              'chunks_note': '[take_start, take_end, offset]: edges in measured pauses; each chunk moved whole, nothing stretched or cut inside a phrase',
              'chunks': CHUNKS},
    'automation': auto,
    'duck': {'depthDb': 2.0, 'attackMs': 90, 'releaseMs': 700, 'lookaheadMs': 150, 'thresholdDb': -42, 'maxTotalCutDb': 24},
    'eq': {'midHz': 2600, 'midQ': 1.0, 'midCutDb': -4.0, 'lowMidHz': 900, 'lowMidCutDb': -1.5},
    'master': {'lufs': -14.0, 'limiterDb': -1.6},
    'mixes': {'A': {'label': 'VOICE PRIORITY', 'musicOffsetDb': -2.5, 'duckDepthDb': 2.5, 'gapLiftDb': 0.0},
              'B': {'label': 'PREMIUM DOCUMENTARY', 'musicOffsetDb': 0.0, 'duckDepthDb': 2.0, 'gapLiftDb': 0.0},
              'C': {'label': 'CONTROLLED CINEMATIC', 'musicOffsetDb': 1.0, 'duckDepthDb': 2.0, 'gapLiftDb': 1.0}},
}
json.dump(spec, open(os.path.join(H, 'E2A_Triangle_Audio_Spec.json'), 'w'), indent=1)
json.dump({'note': 'E2A Triangle Music Automation (owner format). timestamp = edit seconds; source_timestamp = owner WAV seconds; gain_dB relative '
                   'to the reference music level (0 dB ~ narration loudness); interpolation cosine between points; soft voice ducking '
                   '(2 dB, 90/700 ms) where voice priority is high/medium; mixes A/B/C add an overall offset (A -2.5, B 0, C +1 / +1 in voice-free gaps).',
           'points': [{'timestamp': a['t'], 'source_timestamp': a['source_t'], 'gain_dB': a['gainDb'], 'interpolation': a['interp'], 'narrative_event': a['event'],
                       'musical_event': a['musical'], 'voice_priority': a['voicePriority'], 'reason': a['reason']} for a in auto]},
          open(os.path.join(H, 'E2A_Triangle_Music_Automation.json'), 'w'), indent=1)
print(len(auto), 'points')
