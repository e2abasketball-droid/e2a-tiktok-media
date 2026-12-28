#!/usr/bin/env python3
"""THE POINT GUARD (EP01): audio spec for tools/cinematic/music_director.py + tools/audio/e2a_voice_first_mixer.py.
Voice = ONE Nathaniel take (gen p6ZbNZCevEg3MMHrL3pO), chunks from pg_edit.CH (cut only in its own pauses).
Music = ElevenLabs Music 68 s instrumental 96 BPM (gen NWf1fvFMUQMVVOypvF3E), clearly secondary: speech -12.5 dB, music-only
action beats only a controlled lift. --trial = same 64.0 s timeline, the alternative hook line replaces the hook chunk.
  python3 tactical/episodes/pointguard/_make-pg-audio-spec.py OUT.json [--trial]"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import pg_edit as ME  # noqa: E402
W = ME.wt
TRIAL = '--trial' in sys.argv   # trial: the alternative hook line (raw 46.2-50.48) replaces the hook chunk
SH = 0.0                      # the trial keeps the master timeline (only the hook line changes)
P = [(0.0, -12.5, 'HOOK line over the action', 'high'),
     ((None if TRIAL else W('ahead', end=True) + 0.05), -10.0, 'freeze + crane to overhead (music only)', 'none'),
     (W('before') - 0.3, -12.5, 'scan', 'high'),
     (W('clock', end=True) + 0.08, -10.0, 'scan ends', 'none'),
     (W('control') - 0.2, -12.5, 'tempo', 'high'),
     (W('numbers', end=True) + 0.05, -9.0, '3 on 2 kick + layup (music only)', 'none'),
     (W('when', 2) - 0.2, -12.5, 'organize', 'high'),
     (W('organize', end=True) + 0.05, -10.0, 'ball screen arrives', 'none'),
     (W('in') - 0.2, -12.5, 'pick and roll question', 'high'),
     (W('space', end=True) + 0.05, -9.0, 'read A finish (music only)', 'none'),
     (W('if', 2) - 0.2, -12.5, 'read B question', 'high'),
     (W('roller', end=True) + 0.05, -9.0, 'read B pocket pass + layup (music only)', 'none'),
     (W('if', 3) - 0.2, -12.5, 'read C question', 'high'),
     (W('shooter', end=True) + 0.05, -9.0, 'read C skip + corner three (music only)', 'none'),
     (W('but') - 0.2, -12.5, 'scoring threat', 'high'),
     (W('yourself', end=True) + 0.05, -10.0, 'two on the ball', 'none'),
     (W('master') - 0.2, -12.5, 'skills montage', 'high'),
     (W('ball', 1, end=True) + 0.05, -10.0, 'cut to defense', 'none'),
     (W('on', 2) - 0.2, -12.5, 'defense', 'high'),
     (W('transition', end=True) + 0.05, -10.0, 'cut to leadership', 'none'),
     (W('a', 2) - 0.2, -12.5, 'leadership', 'high'),
     (W('else', end=True) + 0.05, -9.5, 'end card (music only)', 'none')]
ALT = (46.2, 50.48, -46.1)


def spec():
    pts = []
    pts += [{'t': round(t + SH, 3), 'gainDb': g, 'interp': 'cosine', 'event': ev, 'voicePriority': vp, 'duckingEnabled': vp == 'high', 'reason': ''}
            for t, g, ev, vp in P if t is not None]
    dur = round(ME.DUR + SH, 3)
    pts.append({'t': dur, 'gainDb': -12.0, 'interp': 'cosine', 'event': 'end (fade 0.8 s)', 'voicePriority': 'none', 'duckingEnabled': False, 'reason': ''})
    chunks = [[c['raw'][0], c['raw'][1], c['off']] for c in ME.CH]
    if TRIAL:
        chunks = [list(ALT)] + chunks[1:]
    return {'id': 'e2a-point-guard-ep01' + ('-trial' if TRIAL else ''), 'note': 'Voice first. Measured + simulated; a human listening pass is still required.',
            'duration': dur,
            'music': {'src': 'template/public/pg/music-pg.mp3', 'edit_offset': 0.0, 'refGainDb': 0.0, 'fadeOut': 0.8,
                      'licence': 'ElevenLabs Music (paid plan), eleven_music_v2_5 68 s instrumental, generated 18 Dec 2026 for THE POINT GUARD EP01, flow oV485RhTuz45J3sctrxS gen NWf1fvFMUQMVVOypvF3E (510 cr)'},
            'voice': {'raw': 'template/public/pg/nathaniel-pg-raw.mp3',
                      'take': 'ElevenLabs flow oV485RhTuz45J3sctrxS, TTS node N9UCrcc8FzOYUCKemHkK, gen p6ZbNZCevEg3MMHrL3pO (51.23 s, 451 cr). NEVER regenerate.',
                      'chunks': chunks},
            'automation': pts,
            'duck': {'depthDb': 3.0, 'attackMs': 90, 'releaseMs': 650, 'lookaheadMs': 150, 'thresholdDb': -42, 'maxTotalCutDb': 26},
            'eq': {'midHz': 2700, 'midQ': 0.9, 'midCutDb': -6.0, 'lowMidHz': 900, 'lowMidCutDb': -2.0},
            'master': {'lufs': -14.0, 'limiterDb': -2.3},
            'mixes': {}}


out = [a for a in sys.argv[1:] if not a.startswith('--')][0]
json.dump(spec(), open(out, 'w'), indent=1)
print(out)
