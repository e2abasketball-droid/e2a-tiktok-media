#!/usr/bin/env python3
"""MIAMI ACTION: audio spec for tools/cinematic/music_director.py + tools/audio/e2a_voice_first_mixer.py.
Voice = ONE Nathaniel take (gen Wtcr48iRWtiefi8wmNtK), chunks from miami_edit.CHUNKS (cut only in its own pauses).
Music = ElevenLabs Music 42 s instrumental 100 BPM (gen Pnb3vR3khdgxAXPwrF7r), clearly secondary: speech -12.5 dB, music-only
action beats only a controlled lift. --trial = the trial timeline (alt hook line first, master +3.75 s).
  python3 tactical/episodes/miami/_make-miami-audio-spec.py OUT.json [--trial]"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import miami_edit as ME  # noqa: E402
W = ME.wt
TRIAL = '--trial' in sys.argv
SH = 3.75 if TRIAL else 0.0
P = [(0.0, -12.5, 'HOOK line over the action', 'high'),
     (W('recover', end=True) + 0.05, -10.0, 'hook layup lands (short beat)', 'none'),
     (W('this') - 0.15, -12.5, 'title + explanation', 'high'),
     (W('rim', end=True) + 0.05, -9.0, 'read 1 finish (music only)', 'none'),
     (W('big') - 0.3, -12.5, 'read 2 question', 'high'),
     (W('roller', end=True) + 0.05, -9.0, 'read 2 pocket pass + layup (music only)', 'none'),
     (W('help') - 0.15, -12.5, 'read 3 question', 'high'),
     (W('shooter', end=True) + 0.05, -9.0, 'read 3 skip + corner three (music only)', 'none'),
     (W('two', 2) - 0.15, -12.5, 'recap, question, follow', 'high'),
     (W('basketball', end=True) + 0.05, -10.0, 'end hold', 'none')]


def spec():
    pts = []
    if TRIAL:
        pts.append({'t': 0.0, 'gainDb': -12.5, 'interp': 'cosine', 'event': 'TRIAL opening card: alt hook line', 'voicePriority': 'high', 'duckingEnabled': True, 'reason': ''})
    pts += [{'t': round(t + SH, 3), 'gainDb': g, 'interp': 'cosine', 'event': ev, 'voicePriority': vp, 'duckingEnabled': vp == 'high', 'reason': ''}
            for t, g, ev, vp in P]
    dur = round(ME.DUR + SH, 3)
    pts.append({'t': dur, 'gainDb': -12.0, 'interp': 'cosine', 'event': 'end (fade 0.8 s)', 'voicePriority': 'none', 'duckingEnabled': False, 'reason': ''})
    chunks = [[a, b, round(off + SH, 3)] for a, b, off in ME.CHUNKS]
    if TRIAL:
        chunks = [[ME.HOOK_ALT[0], ME.HOOK_ALT[1], round(0.12 - ME.HOOK_ALT[0], 3)]] + chunks
    return {'id': 'e2a-miami-action' + ('-trial' if TRIAL else ''), 'note': 'Voice first. Measured + simulated; a human listening pass is still required.',
            'duration': dur,
            'music': {'src': 'template/public/miami/music-miami.mp3', 'edit_offset': 0.0, 'refGainDb': 0.0, 'fadeOut': 0.8,
                      'licence': 'ElevenLabs Music (paid plan), generated 17 Dec 2026 for MIAMI ACTION, gen Pnb3vR3khdgxAXPwrF7r'},
            'voice': {'raw': 'template/public/miami/nathaniel-miami-raw.mp3',
                      'take': 'ElevenLabs flow ynBq6F9br3X1vlOdQwWu, TTS node 3bRJNGPT8MpwyUgZ7ynu, gen Wtcr48iRWtiefi8wmNtK (30.43 s, 270 cr). NEVER regenerate.',
                      'chunks': chunks},
            'automation': pts,
            'duck': {'depthDb': 3.0, 'attackMs': 90, 'releaseMs': 650, 'lookaheadMs': 150, 'thresholdDb': -42, 'maxTotalCutDb': 26},
            'eq': {'midHz': 2700, 'midQ': 0.9, 'midCutDb': -6.0, 'lowMidHz': 900, 'lowMidCutDb': -2.0},
            'master': {'lufs': -14.0, 'limiterDb': -2.3},
            'mixes': {}}


out = [a for a in sys.argv[1:] if not a.startswith('--')][0]
json.dump(spec(), open(out, 'w'), indent=1)
print(out)
