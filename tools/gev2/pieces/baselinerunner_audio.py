#!/usr/bin/env python3
"""Sound of the Zone Busters 08 reel "Baseline Runner vs 3-2" (baselinerunner.py): ONE continuous Nathaniel take from the first frame (processed with
voice-dynamics --preserve: never cut, padded inside, moved or turned down), a licensed track at least 18 dB under the voice while he speaks, a few sounds
from the E2A library on frames the film knows. No ball bounce (owner rule 18 Nov 2026); the library has no shoes, no rim and no crowd, so the only court
sound is the net.

    python3 tools/gev2/pieces/baselinerunner_audio.py tools/gev2/pieces/stories/zb08-baseline-runner.json --anim DIR --out DIR      # -> DIR/mix.wav, DIR/sound.report.json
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
from gev2.pieces import shortroll as V1  # noqa: E402
from gev2.pieces import baselinerunner as BR  # noqa: E402
from gev2.pieces import reads_audio as RA  # noqa: E402

TRACK = 'music/cinematic/cine-03.mp3'          # licensed library track (music/cinematic)


def moments(r):
    F = r.marks_film
    return {'zone': round(r.t('main') + 0.15, 3), 'watch': round(r.say('Watch') - 0.05, 3), 'freeze': round(F['freeze0'], 3), 'net': round(F['make'], 3),
            'replay': round(r.t('replay'), 3), 'alt': round(F['rep_freeze0'], 3), 'question': round(r.t('end') + r.S['end'].get('question_at', 0.04), 3)}


def curve(S):
    """voice-dynamics lines: the hook, the read of the low defender and the payoff at full presence, the rest a little under"""
    A = [line for _, line in json.load(open(os.path.join(ROOT, S['script'])))['lines']]
    hot = S.get('sound', {}).get('presence', (0, 4, 5))
    out = []
    for i, block in enumerate(A):
        for s in [x.strip() + '.' for x in block.replace('?', '.').split('.') if x.strip()]:
            out.append([s, 1.0 if i in hot else 0.5, 'ABCDEFGH'[i]])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--voice', default=None, help='the take (default: template/public/<story take>), from 0 s of the film')
    ap.add_argument('--under', type=float, default=None, help='dB of the music under the voice while he speaks (brief: at least 18)')
    ap.add_argument('--track', default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S, words = V1.load(a.story)
    r = BR.Reel(S, a.anim, words)
    r.edit()
    end = S['cut']['last'] / V1.FPS
    m = moments(r)
    snd = S.get('sound', {})
    under = a.under if a.under is not None else snd.get('under', 18.5)
    take = a.voice or os.path.join(ROOT, 'template', 'public', snd.get('take', 'zb08/take-nathaniel.mp3'))
    v = RA.load(take)
    assert words[0]['start'] <= 0.12, 'the first word must come in the first 0.12 s'
    assert len(v) / RA.SR <= end, 'the take is longer than the film'
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    RA.voice(take, a.out, told, {'curve': curve(S)}, end)      # continuous: the whole take from 0, nothing cut or moved
    track = os.path.join(ROOT, a.track or snd.get('track', TRACK))
    hits = [m['freeze'], m['net'], m['replay']]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits),
           '--end-card', round(end - 1.2, 2), '--match', track, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json')
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    k = min(len(V), len(B))
    s = RA.speech(words, k)
    trim = (RA.loud(V[:k][s]) - under) - RA.loud(B[:k][s])
    # six sounds in 23 s (guide 5-10 per 37.5 s): nothing under the hook, the 3-2 appears in silence under the voice
    E = [dict(id='watch', type='PLAYER_HIGHLIGHT', t=m['watch'], rel_db=-20, visual='"Watch Three": the ring under the shooter in the left corner'),
         dict(id='freeze', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['freeze'], rel_db=-16, visual='the picture stops on X5\'s decision, the right corner empty'),
         dict(id='net', type='NET', t=m['net'], rel_db=-10, visual='the corner three falls through the net'),
         dict(id='replay', type='SECOND_READ', t=m['replay'], rel_db=-18, visual='cut to the REPLAY from above'),
         dict(id='alt', type='OPTION_ACCENT', t=m['alt'], rel_db=-19, visual='frozen on the decision: the other read, one dashed line to 5'),
         dict(id='question', type='FINAL_REVEAL', t=m['question'], rel_db=-13, visual='the question on screen, not voiced')]
    json.dump({'version': S['id'], 'fps': V1.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 10, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1200:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2',
                 '--music-db', f'{trim:.2f}').stdout[-800:])
    json.dump({'moments': m, 'music_trim_db': round(trim, 2), 'music_under_voice_db': under, 'take': os.path.relpath(take, ROOT),
               'voice': 'one continuous Nathaniel take from 0 s, processed with voice-dynamics --preserve', 'no_sfx': 'no ball bounce (owner rule); the E2A library has no shoes, rim or crowd sounds',
               'track': json.load(open(f'{a.out}/music.report.json'))}, open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
