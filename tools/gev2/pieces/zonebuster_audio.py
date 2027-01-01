#!/usr/bin/env python3
"""Sound of the zone buster reel (zonebuster.py): ONE continuous Nathaniel take from 0 s of the film (processed with voice-dynamics --preserve: never cut, padded, moved or
turned down), a licensed track at least 18 dB under the voice (brief), a few sounds from the E2A library on frames the film knows. No ball bounce (owner rule 18 Nov 2026);
the E2A library has no shoe squeaks and no crowd, so there are none.

    python3 tools/gev2/pieces/zonebuster_audio.py tools/gev2/pieces/stories/zb04-msu-special.json --voice take.wav --anim DIR --out DIR      # -> DIR/mix.wav, DIR/sound.report.json
    then: python3 tools/audio/e2a_audio_gate.py --events DIR/sfx/events.resolved.json --music DIR/bed.wav --mix DIR/mix.wav
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools')]
from gev2.pieces import shortroll as SR  # noqa: E402
from gev2.pieces import zonebuster as ZB  # noqa: E402
from gev2.pieces import reads_audio as RA  # noqa: E402

TRACK = 'music/cinematic/cine-03.mp3'          # licensed library track (music/cinematic/library.json: tension, 130 bpm)


def moments(r):
    s = r.say
    return {'freeze': r.t('decide'), 'last_defender': round(s('last') - 0.05, 3), 'room': round(s('on', a=s('defender')), 3),
            'net': round(r.film('decide', r.b.make), 3), 'replay': r.t('replay'),
            'option': round(r.film('replay', r.F) + 0.05, 3), 'question': round(r.t('question') + 0.05, 3)}


def curve(S):
    """voice-dynamics lines: the hook, the read and the finish at full presence (brief: energetic start, emphasis on the read), the rest a little under"""
    A = [line for _, line in json.load(open(os.path.join(ROOT, S['script'])))['lines']]
    out = []
    for i, block in enumerate(A):
        for x in [x.strip() + '.' for x in block.replace('?', '.').split('.') if x.strip()]:
            out.append([x, 1.0 if i in S.get('sound', {}).get('presence', (0, 4, 5)) else 0.5, 'ABCDEFGH'[i]])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True, help='the take (wav) that the words file describes, from 0 s of the film')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--under', type=float, default=None, help='dB of the music under the voice while he speaks (brief: at least 18)')
    ap.add_argument('--track', default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S, words = SR.load(a.story)
    r = ZB.Reel(S, a.anim, words)
    r.edit()
    end = S['cut']['last'] / SR.FPS
    m = moments(r)
    under = a.under if a.under is not None else S.get('sound', {}).get('under', 19.0)
    assert under >= 18.0, 'brief: the music stays at least 18 dB under the voice'
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    RA.voice(a.voice, a.out, told, {'curve': curve(S)}, end)                           # continuous: no cut inside the take, no gap
    track = os.path.join(ROOT, a.track or S.get('sound', {}).get('track', TRACK))
    hits = [m['freeze'], m['net'], m['replay'], m['question']]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits),
           '--end-card', round(m['question'], 2), '--match', track, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json')
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    k = min(len(V), len(B))
    sp = RA.speech(words, k)
    trim = (RA.loud(V[:k][sp]) - under) - RA.loud(B[:k][sp])
    # five events (gate G6: 5-10 per 37.5 s; 22 s with seven read 11.9): the ring of the last defender and the free floor come on the voice, they need no sound of their own
    E = [dict(id='freeze', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['freeze'], rel_db=-15, visual='the picture stops on the decision of the last defender'),
         dict(id='net', type='NET', t=m['net'], rel_db=-10, visual='the short-corner jumper falls through the ring'),
         dict(id='replay', type='SECOND_READ', t=m['replay'], rel_db=-18, visual='cut to the REPLAY from above'),
         dict(id='option', type='OPTION_ACCENT', sound='accent_option_2', t=m['option'], rel_db=-18, visual='frozen on the decision frame: the other read, one dashed line 3 to 5'),
         dict(id='question', type='FINAL_REVEAL', sound='resolve_sting_final', t=m['question'], rel_db=-11, visual='the question on screen and the logo')]
    json.dump({'version': S['id'], 'fps': SR.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 10, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1200:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', f'{trim:.2f}').stdout[-800:])
    json.dump({'moments': m, 'music_trim_db': round(trim, 2), 'music_under_voice_db': under, 'track': os.path.relpath(track, ROOT),
               'voice': 'one continuous Nathaniel take (rubberband R3 stretch x1/0.88 of the raw take, see the words file), processed with voice-dynamics --preserve',
               'music_report': json.load(open(f'{a.out}/music.report.json'))}, open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
