#!/usr/bin/env python3
"""Sound of the high-post reel (highpost.py): the ORIGINAL processed voice of the published film (never generated, never re-timed), a licensed track under it, a few sounds from the E2A
library on frames the film knows. No ball bounce, no shoes, no crowd (owner rule 18 Nov 2026; the library has none of them anyway).

    python3 tools/gev2/pieces/highpost_audio.py tools/gev2/pieces/stories/zone-23-high-post.json --voice voice-A.wav --anim DIR --out DIR      # -> DIR/mix.wav, DIR/sound.report.json
    then: python3 tools/audio/e2a_audio_gate.py --events DIR/sfx/events.resolved.json --music DIR/bed.wav --mix DIR/mix.wav
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools')]
from gev2.pieces import highpost as H  # noqa: E402
from gev2.pieces import reads_audio as RA  # noqa: E402
from gev2.pieces.tactical21 import clip_at  # noqa: E402

TRACK = 'music/cinematic/cine-09.mp3'          # the track of the published V6.0 (licensed library)


def moments(r):
    sh = lambda k: r.shots[r.at[k]]
    at = lambda k, p: round(r.t(k) + clip_at(sh(k)['time'], p), 3)
    B = r.B
    return {'zone': r.t('zone'), 'entry': at('post', r.M['entry.release']), 'freeze': r.t('read'),
            'net1': at('shoot', B['shoot'].make), 'back2': r.t('back2'), 'dump': at('dump', B['dump'].feed['t0']), 'net2': at('dump', B['dump'].make),
            'back3': r.t('back3'), 'kick': at('kick', B['kick'].feed['t0']), 'net3': at('kick', B['kick'].make), 'recap': r.S['recap_at'][0], 'end': r.say('choose.', a=26) + 0.68}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True)
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--under', type=float, default=15.0, help='dB of the music under the voice while somebody speaks')
    ap.add_argument('--offset', type=float)
    ap.add_argument('--plays', help='folder whose plays win over the ones of template/tactical/plays (mirrored plays of a trial version)')
    ap.add_argument('--track', default=TRACK, help='licensed music of music/cinematic (another one for a trial version)')
    a = ap.parse_args()
    H.RD.FIRST = a.plays
    os.makedirs(a.out, exist_ok=True)
    S, words = H.load(a.story)
    r = H.Reel(S, a.anim, words)
    r.edit()
    end = S['cut']['last'] / H.FPS
    m = moments(r)
    v = RA.load(a.voice)
    n = int(round(end * RA.SR))
    v = RA.np.concatenate([v, RA.np.zeros((max(0, n - len(v)), 1), RA.np.float32)])[:n]
    RA.save(RA.np.repeat(v, 2, axis=1), f'{a.out}/voice.wav')
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    track = os.path.join(ROOT, a.track)
    hits = [m['zone'], m['freeze'], m['net1'], m['net2'], m['net3'], m['end']]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits), '--end-card', round(end - 1.2, 2),
           '--match', track, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json', *(['--offset', a.offset] if a.offset is not None else []))
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    k = min(len(V), len(B))
    s = RA.speech(words, k)
    trim = (RA.loud(V[:k][s]) - a.under) - RA.loud(B[:k][s])
    E = [dict(id='entry', type='PASS_REVEAL', sound='whoosh_quick_air', t=m['entry'], rel_db=-16, visual='the entry pass into the high post'),
         dict(id='freeze', type='DECISION_FREEZE', t=m['freeze'], rel_db=-13, visual='the catch stands still: the middle man has to choose'),
         dict(id='net1', type='NET', t=m['net1'], rel_db=-9, visual='the free-throw-line shot falls through the ring'),
         dict(id='back2', type='SECOND_READ', t=m['back2'], rel_db=-13, visual='time runs back to the catch'),
         dict(id='net2', type='NET', sound='net_swish_b', t=m['net2'], rel_db=-10, visual='the dump-off lay-up falls through the ring'),
         dict(id='back3', type='SECOND_READ', t=m['back3'], rel_db=-13, visual='time runs back to the catch'),
         dict(id='kick', type='PASS_REVEAL', sound='whoosh_quick_air', t=m['kick'], rel_db=-16, visual='the kick-out to the corner'),
         dict(id='net3', type='NET', t=m['net3'], rel_db=-9, visual='the corner three falls through the ring'),
         dict(id='end', type='FINAL_REVEAL', sound='resolve_sting_final', t=m['end'], rel_db=-11, visual='after the last word: the logo')]
    json.dump({'version': S['id'], 'fps': H.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 11, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1200:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', f'{trim:.2f}').stdout[-800:])
    json.dump({'moments': m, 'music_trim_db': round(trim, 2), 'music_under_voice_db': a.under, 'voice': 'original processed take of zone23v6 (hook A), unchanged', 'track': json.load(open(f'{a.out}/music.report.json'))},
              open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
