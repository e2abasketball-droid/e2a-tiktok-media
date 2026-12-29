#!/usr/bin/env python3
"""Sound of E2A x iSPORTCOACH prototype 001 (isportcoach.py): ONE continuous Spanish take (voice-dynamics --preserve: never padded, cut or moved), a licensed library
track under it, sounds of the E2A Sound Design Library on the moments the film knows (screen, the three world shifts, the question, the net, the replay, the card).
No ball bounce (owner rule, permanent), no shoes or crowd: the library has none, and SFX only come from the library (rule 12).

    python3 tools/gev2/pieces/isportcoach_audio.py tools/gev2/pieces/stories/isportcoach-001.json --voice take.wav --anim DIR --out DIR      # -> DIR/mix.wav
    then: python3 tools/audio/e2a_audio_gate.py --events DIR/sfx/events.resolved.json --music DIR/bed.wav --mix DIR/mix.wav
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools')]
from gev2.pieces import isportcoach as IC  # noqa: E402
from gev2.pieces import reads_audio as RA  # noqa: E402

TRACK = 'music/cinematic/cine-09-cl001-ext.mp3'          # licensed library track (ElevenLabs Music, E2A account), extended version


def curve(words):
    """voice-dynamics lines, one per sentence: the hook, the question and the three short lines at full presence"""
    out, cur, k = [], [], 0
    full = {0, 3, 6, 7}
    for w in words:
        cur.append(w['word'])
        if w['word'][-1] in '.?!':
            out.append([' '.join(cur), 1.0 if k in full else 0.6, chr(65 + k)])
            cur, k = [], k + 1
    if cur:                                                         # the STT leaves the last full stop out
        out.append([' '.join(cur), 1.0 if k in full else 0.6, chr(65 + k)])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True, help='the raw take (wav or mp3), from 0 s of the film (the story says where the voice starts: voice_offset)')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--under', type=float, default=16.5, help='dB of the music under the voice while somebody speaks')
    ap.add_argument('--track', default=TRACK)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S, words = IC.load(a.story)
    f = IC.Film(S, a.anim, words)
    f.edit()
    m, end = f.moments, f.end
    off = S.get('voice_offset', 0.0)
    v = RA.load(a.voice)
    v = np.concatenate([np.zeros((int(off * RA.SR), 1), np.float32), v])
    RA.save(v, f'{a.out}/take_film.wav')
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    RA.voice(f'{a.out}/take_film.wav', a.out, told, {'curve': curve(words)}, end)
    track = os.path.join(ROOT, a.track)
    hits = [m['shift1'], m['shift2'], m['net'], m['card']]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits),
           '--end-card', round(m['card'], 2), '--match', track, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json')
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    k = min(len(V), len(B))
    sp = RA.speech(words, k)
    trim = (RA.loud(V[:k][sp]) - a.under) - RA.loud(B[:k][sp])
    r = lambda x: round(float(x), 3)
    E = [dict(id='screen', type='SCREEN_IMPACT', t=r(m['screen']), rel_db=-16, visual='the ball screen hits the ball defender'),
         dict(id='shift1', type='TACTICAL_TRANSITION', t=r(m['shift1']), rel_db=-17, visual='world shift: the tactical court spreads out of the ball, the camera rises'),
         dict(id='question', type='DECISION_FREEZE', t=r(m['question']), rel_db=-17, visual='the question appears over the frozen play: stop the ball or protect the rim'),
         dict(id='shift2', type='TACTICAL_TRANSITION', sound='whoosh_deep_b', t=r(m['shift2']), rel_db=-17, visual='world shift: the training zone grows out of the roller, the others disappear'),
         dict(id='shift3', type='SPACE_REVEAL', t=r(m['shift3']), rel_db=-17, visual='world shift: the arena grows back out of the roller'),
         dict(id='net', type='NET', t=r(m['net']), rel_db=-10, visual='the lay-up falls through the ring'),
         dict(id='replay', type='SECOND_READ', t=r(m['replay']), rel_db=-19, visual='cut to the cinematic replay'),
         dict(id='replay_net', type='NET', sound='net_swish_b', t=r(m['replay_net']), rel_db=-14, visual='the replay lay-up through the ring'),
         dict(id='end', type='FINAL_REVEAL', sound='resolve_sting_final', t=r(m['card']), rel_db=-11, visual='the white card with the client logo')]
    json.dump({'version': S['id'], 'fps': IC.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 10, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1200:])
    sfx = f'{a.out}/sfx/sfx_sum.wav'
    if S.get('court'):                                                     # V002 opt-in: the court layer (isportcoach_social_audio.court_layer)
        from gev2.pieces import isportcoach_social_audio as SA
        spec = {'train': (m['shift2'] + 0.4, m['shift3'] + 0.25), 'dip': [(m['shift1'], m['shift2'])], 'swell': m['net'],
                'cheers': [(m['net'] - 0.12, 2), (m['replay_net'] - 0.12, -4)], 'thuds': [(m['screen'] - 0.03, 8)],
                'catches': [(m['catch'] - 0.02, 8), (m['catch_t1'] - 0.02, 10)], 'squeaks': [(m['screen'] + 0.35, 12), (m['catch'] - 0.55, 10), (m['release'] - 0.25, 12)]}
        SA.add_court(V, words, spec, end, a.out, sfx, S.get('court_db', -21.0))
        sfx = f'{a.out}/sfx_court_sum.wav'
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', sfx, '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2',
                 '--music-db', f'{trim:.2f}').stdout[-800:])
    json.dump({'moments': {k: r(x) for k, x in m.items()}, 'music_trim_db': round(trim, 2), 'music_under_voice_db': a.under, 'track': a.track,
               'voice': 'one continuous Spanish take, voice-dynamics --preserve', 'no_bounce': True}, open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps({k: r(x) for k, x in m.items()}))


if __name__ == '__main__':
    main()
