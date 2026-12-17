#!/usr/bin/env python3
"""THE TWIRL ACTION: audio spec (voice placement + MUSIC AUTOMATION) for tools/cinematic/music_director.py.

Voice first. ONE Nathaniel take (ElevenLabs flow GwIcEyhgOOWxk3y1aShc, generation B9FXIw5GbOq5T263jWdw, 34.96 s, 328.5 cr,
real Scribe STT = script exact) cut into chunks only at RMS minima (<= -85 dBFS) inside the take's own pauses (twirl_edit.CHUNKS_*);
nothing stretched, nothing re-spoken. Music = ElevenLabs Music variation A (gen aMBr9vSkf83tC4EUMQvX, 46 s, instrumental:
real STT found no words), chosen over B for its open 1-4 kHz band under the narrator. No ball-bounce / sneaker SFX, no hits.
  python3 tactical/episodes/twirl/_make-twirl-audio-spec.py   -> E2A_Twirl_Audio_Spec_{master,public}.json + E2A_Twirl_Action_Music_Automation.json
"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import twirl_edit as TE  # noqa: E402

P = [  # (edit t master, gain dB vs reference, event, voice priority, reason)
    (0.00, -7.0, 'HOOK: "Everyone watches the shooter." low camera, the dashed expected route', 'high', 'voice on top, music present'),
    (2.30, -6.0, 'THE CURL (gap before "That\'s the mistake.")', 'medium', 'small lift on the reveal'),
    (2.60, -8.0, '"That\'s the mistake."', 'high', 'back under'),
    (3.65, -9.5, 'TITLE: "This is the Twirl Action."', 'high', 'title under the voice'),
    (5.90, -12.5, 'STAGGER: "It starts like a regular stagger screen..."', 'high', 'explanation: music ~12 dB under the voice'),
    (10.40, -11.0, '"the shooter curls toward the basket" (expected route dissolves)', 'high', 'accent +1.5 dB'),
    (11.95, -9.5, 'DECISION FRAME (0.55 s without voice)', 'medium', 'tension on the held frame'),
    (12.45, -12.5, '"Watch the first screener\'s defender."', 'high', 'back under'),
    (16.00, -11.5, 'THE TWIRL ("the screener turns")', 'high', 'small accent'),
    (17.20, -12.5, '"uses the second screen"', 'high', 'back under'),
    (20.05, -7.5, 'THE THREE (music only, 1.5 s)', 'none', 'swell on the shot'),
    (21.45, -12.5, 'B STAY (match cut): "If he stays home..."', 'high', 'back under'),
    (23.95, -10.0, 'finish at the rim', 'high', 'accent'),
    (24.70, -9.5, 'PLAYBOOK TO REALITY: "Now watch it happen in a real NBA game."', 'high', 'small recovery, voice on top'),
    (26.10, -12.5, 'REAL GAME telestration', 'high', 'music under the analysis, NOT louder for the real footage'),
    (31.70, -10.0, 'REAL SHOT (no claim on the result)', 'medium', 'let the shot breathe'),
    (32.30, -11.0, 'PAYOFF: "Two screens. Two threats."', 'high', 'payoff'),
    (34.30, -10.5, '"The real weapon is deception."', 'high', 'slightly fuller'),
    (36.55, -11.0, '"Watch it one more time from above."', 'high', 'voice first'),
    (38.45, -6.0, 'TOP-VIEW REPLAY + end composition (music only)', 'none', 'the track carries the replay to its natural end'),
]


def spec(mode):
    dur = TE.DUR[mode]
    sh = 0.0 if mode == 'master' else -2.0
    pts = []
    for t, g, ev, vp, why in P:
        if mode == 'public' and 24.6 <= t < 26.0:
            continue                       # no real-game line in the 3D-only version
        te = round(t if t < 24.6 else t + sh, 3)
        if mode == 'public' and abs(t - 26.10) < 1e-6:
            ev, why = '3D REPLAY: "One player cuts inside. The other uses the second screen..."', 'music under the analysis'
        pts.append({'t': te, 'gainDb': g, 'interp': 'cosine', 'event': ev, 'voicePriority': vp, 'duckingEnabled': vp in ('high', 'medium'), 'reason': why})
    pts.append({'t': dur, 'gainDb': -6.0, 'interp': 'cosine', 'event': 'end (fade 0.8 s)', 'voicePriority': 'none', 'duckingEnabled': False, 'reason': 'natural end'})
    assert all(a['t'] < b['t'] for a, b in zip(pts, pts[1:]))
    off = 0.0 if mode == 'master' else 2.0
    for p in pts:
        p['source_t'] = round(p['t'] + off, 3)
    return {
        'id': f'e2a-twirl-action-{mode}',
        'note': 'Voice first. Audio is MEASURED (loudness, true peak, voice/music separation); a human listening pass is still required. '
                'Broadcast audio of the real footage is NOT used (the fragment is muted).',
        'duration': dur,
        'music': {'src': 'template/public/twirl/music-a.wav', 'edit_offset': off, 'refGainDb': 0.0, 'fadeOut': 0.8,
                  'licence': 'ElevenLabs Music (paid plan, commercial use), generated 15 Dec 2026 for this video, flow GwIcEyhgOOWxk3y1aShc gen aMBr9vSkf83tC4EUMQvX'},
        'voice': {'raw': 'template/public/twirl/nathaniel-twirl-raw.mp3',
                  'take': 'ElevenLabs flow GwIcEyhgOOWxk3y1aShc, TTS node BNEsqsLY195V6LlISeqq, generation B9FXIw5GbOq5T263jWdw (34.96 s, 328.5 cr). NEVER regenerate.',
                  'words': 'REAL Scribe STT of the take uploaded as an asset (192 cr): 100 words = script',
                  'chunks_note': '[take_start, take_end, offset]: edges at RMS minima in the take\'s pauses; each chunk moved whole',
                  'chunks': [list(c) for c in TE.chunks(mode)]},
        'automation': pts,
        'duck': {'depthDb': 2.0, 'attackMs': 90, 'releaseMs': 700, 'lookaheadMs': 150, 'thresholdDb': -42, 'maxTotalCutDb': 24},
        'eq': {'midHz': 2600, 'midQ': 1.0, 'midCutDb': -4.0, 'lowMidHz': 900, 'lowMidCutDb': -1.5},
        'master': {'lufs': -14.0, 'limiterDb': -1.6},
        'mixes': {'A': {'label': 'VOICE PRIORITY', 'musicOffsetDb': -2.5, 'duckDepthDb': 2.5, 'gapLiftDb': 0.0},
                  'B': {'label': 'PREMIUM', 'musicOffsetDb': 0.0, 'duckDepthDb': 2.0, 'gapLiftDb': 0.0}},
    }


for m in ('master', 'public'):
    json.dump(spec(m), open(os.path.join(H, f'E2A_Twirl_Audio_Spec_{m}.json'), 'w'), indent=1)
a = spec('master')['automation']
json.dump({'note': 'E2A Twirl Action Music Automation (master edit). timestamp = edit seconds; gain_dB relative to the reference level; cosine interpolation; '
                   'soft voice ducking (2 dB, 90/700 ms) where voice priority is high/medium. The 3D-only version uses the same points, -2.0 s after 24.6 s.',
           'points': [{'timestamp': p['t'], 'source_t': p['source_t'], 'gain_dB': p['gainDb'], 'interpolation': p['interp'], 'narrative_event': p['event'],
                       'voice_priority': p['voicePriority'], 'reason': p['reason']} for p in a]},
          open(os.path.join(H, 'E2A_Twirl_Action_Music_Automation.json'), 'w'), indent=1)
print('ok', len(a))
