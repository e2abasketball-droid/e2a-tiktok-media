#!/usr/bin/env python3
"""THE POINT GUARD V002: audio spec for tools/cinematic/music_director.py + tools/audio/e2a_voice_first_mixer.py.
Voice = ONE Nathaniel take (gen hhzBX7E5zWzqrkup7YZH), chunks from pg2_edit.CH (cut only in its own pauses).
Music = the V001 track (ElevenLabs Music 68 s, 96 BPM, gen NWf1fvFMUQMVVOypvF3E, ours; 0 new credits): source 10.0-47.5 s =
exactly 15 bars of the body of the track (2.5 s per bar), so the end of the video meets its first frame on a bar line with
the same groove (visual + musical loop, no fade at the seam, owner rule single cycle). Voice first: music 12-18 dB under the
voice in the phone band, controlled lifts only in the voice-free gaps of the reads.
  python3 tactical/episodes/pointguard/v2/_make-pg2-audio-spec.py OUT.json"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import pg2_edit as ED  # noqa: E402
W = ED.wt
MUSIC_OFF = 10.0
P = [(0.0, -12.5, 'hook + scan', 'high'),
     (W('clock', end=True) + 0.08, -10.5, 'scan ends -> push (music bridge)', 'none'),
     (W('numbers') - 0.2, -12.5, 'push', 'high'),
     (W('push', end=True) + 0.08, -10.5, 'kick (music only)', 'none'),
     (W('no') - 0.2, -12.5, 'organize', 'high'),
     (W('organize', end=True) + 0.08, -11.0, 'screen arrives', 'none'),
     (W('off') - 0.2, -12.5, 'read 1', 'high'),
     (W('space', end=True) + 0.08, -10.0, 'read 1 pull-up (music only)', 'none'),
     (W('big', 2) - 0.2, -12.5, 'read 2', 'high'),
     (W('roller', end=True) + 0.08, -10.0, 'read 2 pocket pass + layup (music only)', 'none'),
     (W('help', 2) - 0.2, -12.5, 'read 3', 'high'),
     (W('shooter', end=True) + 0.08, -10.0, 'read 3 skip + corner three (music only)', 'none'),
     (W('be') - 0.2, -12.5, 'skills', 'high'),
     (W('up', 2, end=True) + 0.08, -11.0, 'pull-up -> defense', 'none'),
     (W('on') - 0.2, -12.5, 'defense', 'high'),
     (W('communicate', end=True) + 0.08, -11.0, 'cut to payoff', 'none'),
     (W('your') - 0.2, -12.5, 'payoff', 'high'),
     (W('better', end=True) + 0.08, -11.0, 'CTA + loop shot (music only, no fade)', 'none')]


def spec():
    # a music-only lift only where the voice gap is long enough for a smooth ramp (>= 0.9 s to the next phrase)
    Q = []
    for i, x in enumerate(P):
        if x[3] == 'none' and i + 1 < len(P) and P[i + 1][0] - x[0] < 0.9:
            continue
        Q.append(x)
    pts = [{'t': round(t, 3), 'gainDb': g, 'interp': 'cosine', 'event': ev, 'voicePriority': vp, 'duckingEnabled': vp == 'high', 'reason': ''}
           for t, g, ev, vp in Q]
    dur = ED.DUR
    pts.append({'t': dur, 'gainDb': -11.0, 'interp': 'cosine', 'event': 'end (loop seam, no fade)', 'voicePriority': 'none', 'duckingEnabled': False, 'reason': ''})
    chunks = [[a, b, round(at - a, 3)] for a, b, at, _ in ED.CH]
    return {'id': 'e2a-point-guard-v002', 'note': 'Voice first. Measured + simulated; a human listening pass is still required.',
            'duration': dur,
            'music': {'src': 'template/public/pg/music-pg.mp3', 'edit_offset': MUSIC_OFF, 'refGainDb': 0.0, 'fadeOut': 0.05,
                      'licence': 'ElevenLabs Music (paid plan), eleven_music_v2_5 68 s instrumental, generated 18 Dec 2026 for THE POINT GUARD EP01 (V001), flow oV485RhTuz45J3sctrxS gen NWf1fvFMUQMVVOypvF3E (510 cr); reused for V002 (0 cr)'},
            'voice': {'raw': 'template/public/pg2/nathaniel-pg2-raw.mp3',
                      'take': 'ElevenLabs flow fASEstEZcPmutvaVOPdp, TTS node BQUOgYyPGgQYE7FW4PL0, gen hhzBX7E5zWzqrkup7YZH (32.32 s, 243 cr). NEVER regenerate.',
                      'chunks': chunks},
            'automation': pts,
            'duck': {'depthDb': 3.0, 'attackMs': 90, 'releaseMs': 650, 'lookaheadMs': 150, 'thresholdDb': -42, 'maxTotalCutDb': 26},
            'eq': {'midHz': 2700, 'midQ': 0.9, 'midCutDb': -6.0, 'lowMidHz': 900, 'lowMidCutDb': -2.0},
            'master': {'lufs': -14.0, 'limiterDb': -2.3},
            'mixes': {}}


out = [a for a in sys.argv[1:] if not a.startswith('--')][0]
json.dump(spec(), open(out, 'w'), indent=1)
print(out)
