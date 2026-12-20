#!/usr/bin/env python3
"""THE POINT GUARD V003: audio spec for tools/cinematic/music_director.py + tools/audio/e2a_voice_first_mixer.py.
Voice = ONE Nathaniel take (gen hhzBX7E5zWzqrkup7YZH), chunks from pg3_edit.CH (cut only in its own pauses).
Music = the V001 track (ElevenLabs Music 68 s, 96 BPM, gen NWf1fvFMUQMVVOypvF3E, ours; 0 new credits): source 10.0-47.5 s =
exactly 15 bars of the body of the track (2.5 s per bar), so the end of the video meets its first frame on a bar line with
the same groove (visual + musical loop, no fade at the seam, owner rule single cycle). Voice first: music 12-18 dB under the
voice in the phone band, controlled lifts only in the voice-free gaps of the reads.
  python3 tactical/episodes/pointguard/v3/_make-pg3-audio-spec.py OUT.json"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import pg3_edit as ED  # noqa: E402
W = ED.wt
MUSIC_OFF = 22.0 if ED.TRIAL else 10.0   # trial: another section of the same track
# V003 (owner P0 audio): voice in front, the music BREATHES per phrase: +1.5 dB lift in each voice-free gap, -1.5 dB back
# before the next phrase, every move a 250 ms cosine ramp (owner: 0.5-2 dB, 150-350 ms). No lift in gaps < 0.6 s.
VOICE, LIFT, RAMP = -12.5, -11.0, 0.25


def phrases():
    ws = ED.edit_words()
    out, cur = [], [ws[0]]
    for w in ws[1:]:
        if w['start'] - cur[-1]['end'] > 0.35:
            out.append((cur[0]['start'], cur[-1]['end']))
            cur = [w]
        else:
            cur.append(w)
    out.append((cur[0]['start'], cur[-1]['end']))
    return out


def spec():
    pts = [(0.0, VOICE, 'voice', 'high')]
    ph = phrases()
    for (a0, a1), (b0, b1) in zip(ph, ph[1:]):
        if b0 - a1 < 0.6:
            continue
        up0 = a1 + 0.06
        dn1 = b0 - 0.08
        pts += [(up0, VOICE, 'gap starts', 'high'), (up0 + RAMP, LIFT, 'music breath (voice-free)', 'none'),
                (dn1 - RAMP, LIFT, 'gap ends', 'none'), (dn1, VOICE, 'voice back', 'high')]
    last = ph[-1][1] + 0.06
    pts += [(last, VOICE, 'last word ends', 'high'), (last + RAMP, LIFT, 'CTA (music only)', 'none')]
    pts = [{'t': round(t, 3), 'gainDb': g, 'interp': 'cosine', 'event': ev, 'voicePriority': vp, 'duckingEnabled': vp == 'high', 'reason': ''}
           for t, g, ev, vp in pts]
    dur = ED.DUR
    pts.append({'t': dur, 'gainDb': LIFT, 'interp': 'cosine', 'event': 'end (loop seam, no fade)', 'voicePriority': 'none', 'duckingEnabled': False, 'reason': ''})
    chunks = [[a, b, round(at - a, 3)] for a, b, at, _ in ED.CH]
    return {'id': 'e2a-point-guard-v003', 'note': 'Voice first. Measured + simulated; a human listening pass is still required.',
            'duration': dur,
            'music': {'src': 'template/public/pg/music-pg.mp3', 'edit_offset': MUSIC_OFF, 'refGainDb': 0.0, 'fadeOut': 0.35,
                      'licence': 'ElevenLabs Music (paid plan), eleven_music_v2_5 68 s instrumental, generated 18 Dec 2026 for THE POINT GUARD EP01 (V001), flow oV485RhTuz45J3sctrxS gen NWf1fvFMUQMVVOypvF3E (510 cr); reused for V002 and V003 (0 cr)'},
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
