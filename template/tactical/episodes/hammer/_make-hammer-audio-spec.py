#!/usr/bin/env python3
"""E2A ORIGINALS EP03 THE HAMMER ACTION: audio spec (voice placement + MUSIC AUTOMATION) for tools/cinematic/music_director.py.

Owner rules (brief 14 Dec 18:37Z + EP02 V3 standard): voice first; the owner's WAV is the only music (two 0.1 s digital dropouts
patched, see _patch-hammer-music.py); few swells (Spurs reveal, 3D -> real game, the end); smooth ramps (level reached 150-200 ms
before a phrase, 0.7-1.2 s recoveries); moderate soft ducking, no pumping; mixes A Voice Priority / B Premium Documentary /
C Controlled Cinematic. Gains are dB relative to the REFERENCE music level: refGainDb puts 0 dB at the narration loudness
(music file -14.6 LUFS, raw voice -25.0 LUFS), so "-10" = music about 10 LU under the voice. Owner relative gain map:
hook -10..-8, Spurs reveal -7..-5, history -10..-8, tactical -14..-11, weak side -13..-10, real-game transition -6..-4,
made shot -4..-2 (no voice), Duncan replay -12..-9, final narration -12..-9, final resolution -5..-3.

Voice: ONE Nathaniel take (flow YxSwZVEkANT5WU1PnSGj, gen aG0bURf45Fdw3DbhchHd, 47.65 s, 430 cr), placed in 15 chunks
cut only inside measured pauses; chunk edges and offsets below. Word times = REAL Scribe STT (voice/hammer-main.stt.words.json).
  python3 tactical/episodes/hammer/_make-hammer-audio-spec.py   -> E2A_Hammer_Audio_Spec.json + E2A_Hammer_Music_Automation.json
"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
SRC_OFF = 1.20            # music_edit.wav = patched owner WAV from source 1.20 s: SOURCE = EDIT + 1.20
CHUNKS = [[0, 7.15, 0.30], [7.15, 13.0, 1.70], [13.0, 15.9, 2.60], [15.9, 18.4, 3.40], [18.4, 20.65, 3.60], [20.65, 24.48, 4.00],
          [24.48, 28.92, 4.60], [28.92, 31.58, 5.00], [31.58, 34.6, 8.15], [34.6, 35.9, 10.4], [35.9, 39.54, 10.7], [39.54, 42.81, 11.0],
          [42.81, 45.03, 11.6], [45.03, 46.2, 12.2], [46.2, 47.647, 12.5]]

# (edit t, gain dB, interp, narrative event, musical event, voice priority, reason)
P = [
    (0.00, -9.0, 'cosine', 'HOOK: "While the entire defense was watching the ball"', 'intro texture (music starts 0.04)', 'high', 'owner hook range -10..-8'),
    (2.90, -9.0, 'cosine', 'pre-reveal', '', 'high', 'hold under the hook line'),
    (3.30, -6.0, 'cosine', 'SPURS REVEAL: "San Antonio Spurs" + title', 'big section change edit 3.45 (novelty 0.93)', 'medium', 'owner reveal range -7..-5: the first swell, voice keeps talking'),
    (4.40, -7.0, 'cosine', '"were already creating their next three-pointer"', '', 'high', 'settle 1 dB so the payoff words stay clear'),
    (7.15, -7.0, 'cosine', 'end of the hook sentence', '', 'high', 'hold until the phrase ends'),
    (7.80, -5.5, 'cosine', 'music-only breath: 2014 champions photo', 'accents 6.1 / 6.5 tail', 'none', 'short breath, no epic lift'),
    (8.75, -9.0, 'cosine', 'HISTORY: "In 2014, Gregg Popovich\'s Spurs..."', '', 'high', 'owner history range -10..-8, level reached 250 ms before "In"'),
    (14.60, -9.0, 'cosine', 'end "collective basketball"', '', 'high', 'hold'),
    (15.20, -7.5, 'cosine', 'breath before THE HAMMER ACTION', '', 'none', 'small +1.5 dB breath'),
    (15.70, -9.5, 'cosine', '"and the hammer action was a perfect example"', '', 'high', 'title line, voice first'),
    (18.40, -9.5, 'cosine', 'end of the history block', 'section edit 18.45 (novelty 0.22)', 'high', 'hold'),
    (18.90, -8.0, 'cosine', 'formation pins, music-only', '', 'none', 'breath'),
    (19.36, -12.5, 'cosine', 'TACTICAL: "Watch Manu Ginobili attack the baseline"', '', 'high', 'owner tactical range -14..-11'),
    (24.10, -12.5, 'cosine', 'end "toward the ball"', '', 'high', 'hold'),
    (24.40, -11.0, 'cosine', 'rewind to the weak side', '', 'none', 'tiny lift on the camera change'),
    (24.66, -11.5, 'cosine', 'WEAK SIDE: "But the most important action..."', 'section edit 26.7 (novelty 0.24)', 'high', 'owner weak-side range -13..-10'),
    (28.30, -11.5, 'cosine', 'end "other side of the court"', '', 'high', 'hold'),
    (28.75, -10.0, 'cosine', 'breath before the screen', '', 'none', 'breath'),
    (29.10, -11.5, 'cosine', '"Tim Duncan sets a back screen" (screen on the 30.7 section)', 'big section change edit 30.7 (novelty 0.77)', 'high', 'the section lands under "screen": held at -11.5, no swell under speech'),
    (33.40, -11.5, 'cosine', 'end "opposite corner"', '', 'high', 'hold'),
    (33.70, -10.5, 'cosine', 'breath', '', 'none', 'breath'),
    (33.95, -12.5, 'cosine', '"Ginobili delivers the pass along the baseline"', '', 'high', 'tactical range'),
    (36.45, -12.5, 'cosine', 'end of the 3D explanation', '', 'high', 'hold'),
    (37.40, -5.0, 'cosine', 'THEORY -> REALITY: 3D release -> real broadcast', 'sparse texture (src ~31.5-44)', 'none', 'owner real-game transition -6..-4: second swell, 0.95 s ramp'),
    (39.60, -5.0, 'cosine', 'real possession: trap, the pass', '', 'none', 'hold the swell over the real pass'),
    (39.82, -9.0, 'cosine', '"One catch, one shot, three points"', '', 'high', 'voice first over the real make'),
    (42.55, -9.0, 'cosine', 'the ball goes in (src ~19.7 = edit ~42.5)', '', 'high', 'hold until "points" ends'),
    (43.20, -3.5, 'cosine', 'MADE SHOT: music only', 'section edit 43.2 (novelty 0.25)', 'none', 'owner made-shot range -4..-2 (no voice)'),
    (44.60, -3.5, 'cosine', 'freeze', '', 'none', 'hold'),
    (45.05, -12.0, 'cosine', 'SECOND HOOK: "But watch it again." (letterbox, mono)', '', 'high', 'deliberate dip: quieter, reflective'),
    (46.30, -11.0, 'cosine', 'after "again"', '', 'high', 'hold'),
    (46.65, -10.5, 'cosine', 'DUNCAN REPLAY: "The real genius isn\'t the pass..."', 'section edit 47.95', 'high', 'owner Duncan-replay range -12..-9'),
    (53.70, -10.5, 'cosine', 'end "never touches the ball"', '', 'high', 'hold'),
    (54.20, -9.0, 'cosine', 'breath', '', 'none', 'breath'),
    (54.45, -10.5, 'cosine', 'FINAL NARRATION: "That\'s what made the Spurs so special"', '', 'high', 'owner final narration -12..-9'),
    (56.50, -10.5, 'cosine', 'end', '', 'high', 'hold'),
    (57.00, -9.5, 'cosine', 'breath', '', 'none', 'breath'),
    (57.35, -10.0, 'cosine', '"Five players. Thinking as one."', '', 'high', 'payoff line, voice first'),
    (60.00, -10.0, 'cosine', 'end of the narration', '', 'high', 'hold to the last syllable'),
    (61.20, -4.0, 'cosine', 'FINAL RESOLUTION: FIVE PLAYERS / CTA / logo', 'section edit 61.2', 'none', 'owner resolution -5..-3: last swell, 1.2 s ramp'),
    (64.00, -4.0, 'cosine', 'end (music fade 1.8 s)', 'track continues; fade', 'none', 'natural fade out, no cut'),
]
SCENE = lambda t: ('HOOK' if t < 3.3 else 'SPURS REVEAL' if t < 7.6 else 'HISTORY' if t < 15.6 else 'TITLE + FORMATION' if t < 19.56 else
                   'TACTICAL 3D' if t < 24.6 else 'WEAK SIDE 3D' if t < 33.9 else 'PASS + SHOT 3D' if t < 38.0 else 'REAL GAME' if t < 44.6 else
                   'SECOND HOOK' if t < 46.6 else 'DUNCAN REPLAY' if t < 54.0 else 'CLOSE' if t < 59.95 else 'RESOLUTION + CTA')
auto = [{'t': t, 'source_t': round(t + SRC_OFF, 3), 'gainDb': g, 'interp': ip, 'event': ev, 'musical': mu, 'voicePriority': vp,
         'duckingEnabled': vp == 'high', 'reason': why, 'scene': SCENE(t)} for t, g, ip, ev, mu, vp, why in P]
assert all(a['t'] < b['t'] for a, b in zip(auto, auto[1:]))
spec = {
    'id': 'e2a-originals-ep03-hammer-action',
    'note': 'Voice first. Music = owner WAV E2A_Hammer_Action_Music.wav (sha256 9f509418...feea8b, 70.889 s), patched (2 dropouts) and '
            'trimmed from source 1.20 s (edit 0 = source 1.20). Gains relative to the reference level (0 dB ~ narration loudness).',
    'duration': 64.0,
    'music': {'src': 'public/hammer/music_edit.wav', 'edit_offset': 0.0, 'source_offset_vs_owner_wav': SRC_OFF, 'refGainDb': -10.0, 'fadeOut': 1.8,
              'sha256_owner_wav': '9f509418acfaf554829b4c9447d29dd872584318dab38280f09f36eb90feea8b'},
    'voice': {'raw': 'public/hammer/nathaniel-hammer-raw.mp3',
              'take': 'ElevenLabs flow YxSwZVEkANT5WU1PnSGj, TTS node BlcaqYI9lt6OZeEf7QEV, generation aG0bURf45Fdw3DbhchHd (47.65 s, 430 cr). NEVER regenerate.',
              'stt': 'Scribe v1 real STT on the take (generation 5VKek3OLr1wqJSSyBmSG, 262 cr): 129 words, text = script, no tag spoken',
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
json.dump(spec, open(os.path.join(H, 'E2A_Hammer_Audio_Spec.json'), 'w'), indent=1)
json.dump({'note': 'E2A Hammer Music Automation (owner format). timestamp = edit seconds; source_timestamp = owner WAV seconds; gain_dB relative '
                   'to the reference music level (0 dB ~ narration loudness); interpolation cosine between points; soft voice ducking '
                   '(2 dB, 90/700 ms) only where voice priority is high; mixes A/B/C add an overall offset (A -2.5, B 0, C +1 / +1 in voice-free gaps).',
           'points': [{'timestamp': a['t'], 'source_timestamp': a['source_t'], 'gain_dB': a['gainDb'], 'interpolation': a['interp'], 'narrative_event': a['event'],
                       'musical_event': a['musical'], 'voice_priority': a['voicePriority'], 'reason': a['reason']} for a in auto]},
          open(os.path.join(H, 'E2A_Hammer_Music_Automation.json'), 'w'), indent=1)
print(len(auto), 'points')
