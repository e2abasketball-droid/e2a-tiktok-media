#!/usr/bin/env python3
"""Sound of ZONE BUSTERS 15 · BASELINE OVERLOAD (baselineoverload.py): ONE continuous Nathaniel take (voice-dynamics --preserve: never padded inside, moved,
cut or turned down), the licensed E2A library track under it (at least 18 dB below the voice while he speaks: owner brief), a few sounds from the E2A
Sound Design Library on frames the film knows. No ball bounce, no shoes (owner rules 18 Nov / 10 Dec 2026); the library has no crowd sound, so none.

    python3 tools/gev2/pieces/baselineoverload_audio.py tools/gev2/pieces/stories/zb15-baseline-overload.json --voice template/public/zb15/take-nathaniel.mp3 --anim DIR --out DIR
    -> DIR/mix.wav, DIR/sound.report.json; then: python3 tools/audio/e2a_audio_gate.py --events DIR/sfx/events.resolved.json --music DIR/bed.wav --mix DIR/mix.wav
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools')]
from gev2.pieces import baselineoverload as BO  # noqa: E402
from gev2.pieces import reads_audio as RA  # noqa: E402
from gev2.pieces import shortroll as V1  # noqa: E402
from gev2.pieces.tactical21 import clip_at  # noqa: E402

TRACK = 'music/cinematic/cine-09.mp3'          # E2A licensed library track (ElevenLabs Music, paid plan: docs/e2a-video-memory/07-music-audio.md)


def moments(r):
    sh = lambda k: r.shots[r.at[k]]['time']
    at = lambda k, p: round(r.t(k) + clip_at(sh(k), p), 3)
    M, b = r.M, r.b
    K = r.replay_K
    return {'formation': r.t('formation'), 'collapse': round(r.say('collapse'), 3), 'freeze': round(r.stop_at, 3), 'kick': at('finish', M['kick.release']),
            'catch': at('finish', M['kick.catch']), 'shot': at('finish', M['three.release']), 'net': at('finish', b.make), 'replay': r.t('replay'),
            'other_read': round(r.t('replay') + K[1][0] + 0.02, 3), 'ask': r.t('ask'), 'mark': round(r.t('ask') + r.S['end'].get('mark_after', 0.35), 3),
            'speech_end': round(r.words[-1]['end'], 3)}


def curve(S):
    """voice-dynamics lines: the hook and the payoff at full presence, the build a little under (same take, same tone: nothing is cut or moved)"""
    A = [line for _, line in json.load(open(os.path.join(ROOT, S['script'])))['lines']]
    out = []
    for i, block in enumerate(A):
        for s in [x.strip() + '.' for x in block.replace('?', '.').replace(',', '.').split('.') if x.strip()]:
            out.append([s, 1.0 if i in S.get('sound', {}).get('presence', (0, 1, 4, 5)) else 0.7, 'ABCDEFGH'[i]])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True, help='the one take (mp3 or wav), from 0 s of the film')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--under', type=float, default=None, help='dB of the music under the voice while he speaks (brief: at least 18)')
    ap.add_argument('--track', default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S, words = V1.load(a.story)
    r = BO.Reel(S, a.anim, words)
    r.edit()
    end = S['cut']['last'] / V1.FPS
    m = moments(r)
    under = a.under if a.under is not None else S.get('sound', {}).get('under', 18.5)
    assert under >= 18, 'the brief wants the music at least 18 dB under the voice'
    v = RA.load(a.voice)
    tail = v[int((m['speech_end'] + 0.08) * RA.SR):]
    quiet = 20 * np.log10(float(np.sqrt(np.mean(tail ** 2))) + 1e-9) if len(tail) else -120.0
    assert quiet < -45, f'the take does not end in silence after the last word: {quiet:.1f} dB'
    RA.save(v, f'{a.out}/take.wav')                                                   # the whole take, untouched (no cut: nothing after the last word)
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    RA.voice(f'{a.out}/take.wav', a.out, told, {'curve': curve(S)}, end)
    track = os.path.join(ROOT, a.track or S.get('sound', {}).get('track', TRACK))
    hits = [m['formation'], m['freeze'], m['net'], m['replay']]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits),
           '--end-card', round(m['ask'], 2), '--match', track, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json')
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    k = min(len(V), len(B))
    s = RA.speech(words, k)
    trim = (RA.loud(V[:k][s]) - under) - RA.loud(B[:k][s])
    # six sounds in 22.7 s (guide: 5-10 per 35-40 s); the collapse and the cut to the replay have none: the voice and the music hit carry them
    E = [dict(id='formation', type='FORMATION_REVEAL', t=m['formation'], rel_db=-19, visual='cut from the hook to the formation from above: the 1-3-1 drawn on the zone'),
         dict(id='freeze', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['freeze'], rel_db=-17, visual='the picture stops on the decision of X4, the empty corner lights up'),
         dict(id='kick', type='SPACE_REVEAL', t=m['kick'], rel_db=-18, visual='"fires": the kick leaves the hands toward the corner'),
         dict(id='net', type='NET', t=m['net'], rel_db=-10, visual='the corner three falls through the ring'),
         dict(id='other_read', type='OPTION_ACCENT', t=m['other_read'], rel_db=-20, visual='decision frame of the replay: one short dashed line to 3 at the elbow (the other read)'),
         dict(id='ask', type='FINAL_REVEAL', sound='resolve_sting_final', t=m['mark'], rel_db=-12, visual='the question and the E2A mark')]
    json.dump({'version': S['id'], 'fps': V1.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 10, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1200:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2',
                 '--music-db', f'{trim:.2f}').stdout[-800:])
    json.dump({'moments': m, 'music_trim_db': round(trim, 2), 'music_under_voice_db': under, 'take_tail_level_db': round(quiet, 1), 'track': os.path.relpath(track, ROOT),
               'voice': 'one continuous Nathaniel take (no cut, nothing after the last word), processed with voice-dynamics --preserve', 'music': json.load(open(f'{a.out}/music.report.json'))},
              open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
