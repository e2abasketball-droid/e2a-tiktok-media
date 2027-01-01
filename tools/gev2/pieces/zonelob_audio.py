#!/usr/bin/env python3
"""Sound of the Kansas Zone Lob reel (zonelob.py, E2A Zone Busters 01): ONE continuous Nathaniel take (the whole take, processed with voice-dynamics --preserve: never cut,
padded inside, moved or turned down; silence only after the last word, under the unvoiced question), a licensed track 20 dB under the voice, six sounds of the
E2A library on frames the film knows. No ball bounce, no sneakers, no crowd (owner rules 18 Nov / 15 Dec 2026 and the Sound Design System v1 ban list), even though
the Zone Busters prompts ask for them: the rim is the net of the library on the frame the drawn ball goes through.

    python3 tools/gev2/pieces/zonelob_audio.py tools/gev2/pieces/stories/zb01-kansas-zone-lob.json --voice take_t089.wav --anim DIR --out DIR      # -> DIR/mix.wav, DIR/sound.report.json
    then: python3 tools/audio/e2a_audio_gate.py --events DIR/sfx/events.resolved.json --music DIR/bed.wav --mix DIR/mix.wav

The reel loops (the replay ends on the play second where the hook begins): the track is fitted 0.45 s longer than the reel and cut, so its own fade-out only dips
the last frames (about -4 dB at the seam) instead of sounding like an ending. With no voice over the replay and the question the bed comes up (story sound.tail_db,
default +10 dB) and goes back to its level in the last 0.3 s, so both sides of the seam sit at the same music level.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools')]
from gev2.pieces import reads_audio as RA  # noqa: E402
from gev2.pieces import shortroll as V1  # noqa: E402
from gev2.pieces import zonelob as ZL  # noqa: E402

TRACK = 'music/cinematic/cine-09.mp3'          # licensed library track (music/cinematic)
OVER = 0.45                                    # s the bed runs past the reel before it is cut (loop: no musical ending at the seam)


def moments(r):
    M, b = r.M, r.b
    f0, _, _ = next(f for f in r.freezes if f[0] < r.t('replay'))            # the pause on X5's decision
    k0, _, _ = next(f for f in r.freezes if f[0] >= r.t('replay'))           # the decision frame of the replay
    return {'skip': round(r.film('main', M['skip.release']), 3), 'middle': round(r.t('middle'), 3), 'pin': round(r.film('pin', M['contact.pin']), 3),
            'decision': round(f0 + 0.05, 3), 'lob': round(r.film('lob', M['lob.release']), 3), 'net': round(r.film('lob', b.make), 3),
            'replay': round(r.t('replay'), 3), 'alternative': round(k0 + 0.05, 3), 'question': round(r.q_from, 3), 'end': round(r.t('last'), 3)}


def curve(S):
    """voice-dynamics lines: the hook and the finish at full presence, the explanation a little under"""
    A = [line for _, line in json.load(open(os.path.join(ROOT, S['script'])))['lines']]
    keep = S.get('sound', {}).get('presence', (0, 1, 6, 7))
    return [[s.strip() + '.', 1.0 if i in keep else 0.5, 'ABCDEFGH'[i]] for i, block in enumerate(A) for s in block.replace('?', '.').split('.') if s.strip()]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True, help='the take as used in the reel (wav, first word at the film second of the words file)')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--under', type=float, default=None, help='dB of the music under the voice while somebody speaks (brief: at least 18)')
    ap.add_argument('--track', default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S, words = V1.load(a.story)
    r = ZL.Reel(S, a.anim, words)
    r.edit()
    r.layers()
    end = r.t('last')
    m = moments(r)
    under = a.under if a.under is not None else S.get('sound', {}).get('under', 20.0)
    assert under >= 18, 'brief: the bed stays at least 18 dB under the voice'
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    RA.voice(a.voice, a.out, told, {'curve': curve(S)}, end)                    # the whole take, continuous, from 0 s; nothing inserted
    track = os.path.join(ROOT, a.track or S.get('sound', {}).get('track', TRACK))
    hits = [m[k] for k in ('skip', 'pin', 'lob', 'net', 'replay')]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', round(end + OVER, 3), '--events', ','.join(f'{x:.2f}' for x in hits),
           '--match', track, '--out', f'{a.out}/bed.long.wav', '--report', f'{a.out}/music.report.json')
    B = RA.load(f'{a.out}/bed.long.wav', 2)[:int(round(end * RA.SR))]
    V = RA.load(f'{a.out}/voice.wav', 2)
    k = min(len(V), len(B))
    s = RA.speech(words, k)
    trim = (RA.loud(V[:k][s]) - under) - RA.loud(B[:k][s])                  # the bed `under` dB below the voice while somebody speaks
    up = S.get('sound', {}).get('tail_db', 10.0)                           # no voice over the replay and the question: the bed comes up, then back to its level for the seam
    t = np.arange(len(B)) / RA.SR
    w1 = words[-1]['end'] + 0.25
    g = trim + np.interp(t, [0, w1, w1 + 0.5, end - 0.3, end], [0, 0, up, up, 0])
    B *= (10 ** (g / 20)).astype(np.float32)[:, None]                      # trim first, then the tail: RA.save writes 24-bit, nothing may pass 1.0
    assert float(np.abs(B).max()) < 0.99, 'bed would clip'
    RA.save(B, f'{a.out}/bed.wav')
    E = [dict(id='middle', type='SECOND_READ', t=m['middle'], rel_db=-19, visual='cut back to the seconds of the skip, closer: 4 flashes, the middle defender follows him up'),
         dict(id='pin', type='SCREEN_IMPACT', t=m['pin'], rel_db=-15, visual='the low man runs into 5: the bar locks on the floor'),
         dict(id='decision', type='SPACE_REVEAL', t=m['decision'], rel_db=-16, visual='the picture stops on the middle defender; the open floor behind the zone lights up'),
         dict(id='net', type='NET', t=m['net'], rel_db=-10, visual='the two-hand dunk: the drawn ball goes through the ring'),
         dict(id='replay', type='SECOND_READ', t=m['replay'], rel_db=-18, visual='cut to the REPLAY from higher'),
         dict(id='alternative', type='OPTION_ACCENT', sound='accent_option_2', t=m['alternative'], rel_db=-16, visual='the decision frame holds: one dashed line to 4 free at the elbow')]
    json.dump({'version': S['id'], 'fps': ZL.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 8, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1200:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', '0').stdout[-800:])     # the bed already carries its trim
    json.dump({'moments': m, 'music_trim_db': round(trim, 2), 'music_under_voice_db': under, 'bed_over_s': OVER, 'bed_tail_db': up,
               'voice': 'the whole Nathaniel take (one generation), continuous from 0 s, processed with voice-dynamics --preserve; silence only after the last word (unvoiced question)',
               'not_used': 'ball bounce, sneakers, crowd: owner rules and the Sound Design System v1 ban list (the prompt asked for them)', 'track': json.load(open(f'{a.out}/music.report.json'))},
              open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
