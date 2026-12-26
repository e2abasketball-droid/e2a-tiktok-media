#!/usr/bin/env python3
"""Sound of the off-ball reel (offball.py): ONE continuous Nathaniel take (processed with voice-dynamics --preserve: never cut, padded, moved or turned down),
a licensed track under it, a few sounds from the E2A library on frames the film knows. No ball bounce, no shoes, no crowd (owner rule 18 Nov 2026; the library has none).

    python3 tools/gev2/pieces/offball_audio.py tools/gev2/pieces/stories/off-ball-curl.json --voice take_raw.wav --anim DIR --out DIR      # -> DIR/mix.wav, DIR/sound.report.json
    then: python3 tools/audio/e2a_audio_gate.py --events DIR/events.resolved.json --music DIR/bed.wav --mix DIR/mix.wav
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools')]
from gev2.pieces import offball as O  # noqa: E402
from gev2.pieces import reads_audio as RA  # noqa: E402
from gev2.pieces.tactical21 import clip_at  # noqa: E402

TRACK = 'music/cinematic/cine-09.mp3'          # licensed library track (music/cinematic)


def moments(r):
    sh = lambda k: r.shots[r.at[k]]
    at = lambda k, p: round(r.t(k) + clip_at(sh(k)['time'], p), 3)
    M, b = r.M, r.b
    hook = sh('hook')['time']
    freeze = next(x for x, (u, v) in enumerate(zip(hook, hook[1:])) if abs(v[1] - u[1]) < 0.01)   # the hook stops time here
    last = [w for w in r.words if w['word'].strip('.').lower() == 'level'][-1]
    return {'hook_freeze': round(r.t('hook') + hook[freeze][0], 3), 'rewind': r.t('rewind'), 'entry': at('setup', M['entry.release']),
            'screen': at('screen', M['contact.scr']), 'key': r.t('key'), 'feed': at('window', M['feed.release']),
            'net': at('finish', b.make), 'recap': r.t('recap'), 'end': round(last['end'] + 0.35, 3)}


def curve(S):
    """voice-dynamics lines: the hook and the key at full presence, the explanation a little under, the call to action calm"""
    L = [line for _, line in json.load(open(os.path.join(ROOT, S['script'])))['lines']]
    out = []
    for i, block in enumerate(L):
        for s in [x.strip() + '.' for x in block.replace('?', '.').split('.') if x.strip()]:
            out.append([s, 1.0 if i in (0, 2) else 0.5, 'ABCD'[i]])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True, help='the raw take (wav), from 0 s of the film')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--under', type=float, default=17.0, help='dB of the music under the voice while somebody speaks (brief: 14-20)')
    ap.add_argument('--offset', type=float)
    ap.add_argument('--plays')
    ap.add_argument('--track', default=None)
    a = ap.parse_args()
    O.RD.FIRST = a.plays
    os.makedirs(a.out, exist_ok=True)
    S, words = O.load(a.story)
    r = O.Reel(S, a.anim, words)
    r.edit()
    end = S['cut']['last'] / O.FPS
    m = moments(r)
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    RA.voice(a.voice, a.out, told, {'curve': curve(S)}, end)                     # continuous: no cut, no gap
    track = os.path.join(ROOT, a.track or S.get('sound', {}).get('track', TRACK))
    hits = [m['hook_freeze'], m['key'], m['net'], m['end']]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits), '--end-card', round(end - 1.2, 2),
           '--match', track, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json', *(['--offset', a.offset] if a.offset is not None else []))
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    k = min(len(V), len(B))
    s = RA.speech(words, k)
    trim = (RA.loud(V[:k][s]) - a.under) - RA.loud(B[:k][s])
    E = [dict(id='hook_freeze', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['hook_freeze'], rel_db=-15, visual='the cutter frozen as he comes round the screen'),
         dict(id='rewind', type='SECOND_READ', t=m['rewind'], rel_db=-19, visual='time runs back to the start of the play'),
         dict(id='entry', type='PASS_REVEAL', sound='whoosh_quick_air', t=m['entry'], rel_db=-18, visual='the entry pass to the power forward'),
         dict(id='screen', type='SCREEN_IMPACT', t=m['screen'], rel_db=-15, visual='the screen meets the defender on the block'),
         dict(id='key', type='DECISION_FREEZE', t=m['key'], rel_db=-13, visual='"And here is the key": the picture stops on the curl'),
         dict(id='feed', type='SPACE_REVEAL', t=m['feed'], rel_db=-16, visual='the passing window opens and the ball goes'),
         dict(id='net', type='NET', t=m['net'], rel_db=-10, visual='the lay-up falls through the ring'),
         dict(id='end', type='FINAL_REVEAL', sound='resolve_sting_final', t=m['end'], rel_db=-11, visual='after the last word: the logo')]
    json.dump({'version': S['id'], 'fps': O.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 10, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1200:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', f'{trim:.2f}').stdout[-800:])
    json.dump({'moments': m, 'music_trim_db': round(trim, 2), 'music_under_voice_db': a.under, 'voice': 'one continuous Nathaniel take, processed with voice-dynamics --preserve', 'track': json.load(open(f'{a.out}/music.report.json'))},
              open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
