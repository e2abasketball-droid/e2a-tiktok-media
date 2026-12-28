#!/usr/bin/env python3
"""Sound of the master: the ONE Nathaniel take up to the end of "IQ." (the two alternative hooks that follow are cut in the pause), original E2A music
(ElevenLabs Music cine-09, extended by repeating its own 10-bar section twice at the cl001 seams 17.66 / 38.0 s: music/cinematic/cine-09-fcp-ext.mp3) 13.5 dB under the voice, sounds from the E2A Sound Design Library on what the picture does.
No ball, no shoes, no crowd (owner rule; the library has no bounce or sneaker sound).
    GEV2_ANIM=DIR python3 .../audio.py --out /tmp/fcp/audio        # -> mix.wav, voice.wav, bed.wav, sfx/, sound.report.json"""
import argparse, json, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools'), HERE]
from gev2.pieces import reads_audio as A  # noqa: E402
import film as F  # noqa: E402

SR, TRACK, START, UNDER = A.SR, 'music/cinematic/cine-09-fcp-ext.mp3', None, 13.5
TAKE = f'{ROOT}/template/public/fcpress/take-nathaniel.mp3'
LINES = [x[1] for x in json.load(open(f'{HERE}/voice/script.json'))['lines']][:10]
CURVE = [[t, e, k] for t, e, k in zip(LINES, [1.0, 0.5, 0.6, 0.6, 0.6, 0.7, 1.0, 0.6, 0.8, 1.0], 'ABCDEFGHIJ')]


def cut_take(out, cut):
    """the take up to `cut` (a pause: checked under -50 dB), 6 ms fade: the continuous voice is not moved, only its tail is removed"""
    v = A.load(TAKE)
    i, f = int(cut * SR), int(0.006 * SR)
    q = 20 * np.log10(float(np.sqrt(np.mean(v[i - int(0.03 * SR):i + int(0.05 * SR)] ** 2))) + 1e-9)
    assert q < -50, f'the cut is not in a pause: {q:.1f} dB'
    a = v[:i].copy()
    a[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]
    A.save(a, f'{out}/take.master.wav')
    return round(q, 1)


def main():
    global UNDER
    p = argparse.ArgumentParser()
    p.add_argument('--out', required=True), p.add_argument('--under', type=float, default=UNDER, help='music dB under the voice (V001 13.5, V002 16.5 = owner: music a bit lower)'), p.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/fcp/anim'))
    a = p.parse_args()
    out, UNDER = a.out, a.under
    os.makedirs(out, exist_ok=True)
    quiet = cut_take(out, F.CUT)
    words, end, card = F.words(), F.END, F.CARD
    L = F.build(a.anim)
    L.edit(F.END, F.CARD, F.CTA)
    told = f'{out}/words.json'
    json.dump(words, open(told, 'w'))
    A.voice(f'{out}/take.master.wav', out, told, {'curve': CURVE}, end)
    A.save(A.load(f'{ROOT}/{TRACK}', 2), f'{out}/track.wav')
    fs, S = L.film_second, {s['name']: s['t'] for s in L.shots}
    hits = [S[k] for k in ('miss', 'corner', 'flash', 'loaded', 'trapped', 'attack', 'rule', 'recap')] + [card]
    A.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', f'{out}/track.wav', '--voice', f'{out}/voice.wav', '--duration', end, '--events', ','.join(f'{h:.3f}' for h in hits), '--end-card', card, '--match', f'{out}/track.wav',
          '--out', f'{out}/bed.wav', '--report', f'{out}/music.report.json', *(['--offset', START] if START is not None else []))
    V, B = A.load(f'{out}/voice.wav', 2), A.load(f'{out}/bed.wav', 2)
    n = min(len(V), len(B))
    s = A.speech(words, n)
    trim = (A.loud(V[:n][s]) - UNDER) - A.loud(B[:n][s])
    E, Q = L.plays['fcp-escape'], L.plays['fcp-rule']
    ev = lambda id, type, t, db, visual, **k: dict(id=id, type=type, t=round(t, 3), rel_db=db, visual=visual, **k)
    EV = [ev('trapped', 'HOOK_IMPACT', S['miss'], -11, '"Trapped.": the trap closes, the picture rises above it', sound='impact_hook_sub_b'),
          ev('title', 'TACTICAL_TRANSITION', S['title'], -15, 'the title over the whole back court'),
          ev('one', 'TACTICAL_TRANSITION', S['corner'], -14, 'chapter 1'),
          ev('two', 'TACTICAL_TRANSITION', S['flash'], -14, 'chapter 2'),
          ev('three', 'TACTICAL_TRANSITION', S['loaded'], -19, 'chapter 3'),
          ev('four', 'TACTICAL_TRANSITION', S['trapped'], -14, 'chapter 4'),
          ev('pivot', 'DECISION_FREEZE', fs('pivot', E.M['pivot']), -14, 'slow motion: the pivot foot stays down'),
          ev('replay', 'DECISION_FREEZE', S['replay'], -13, 'the first play again: the open man in the middle', sound='shutter_a'),
          ev('five', 'TACTICAL_TRANSITION', S['attack'], -16, 'chapter 5: the press is broken'),
          ev('net', 'NET', fs('rim', E.make), -10, 'the lay-up falls through the ring', sound='net_swish_b'),
          ev('rule', 'TACTICAL_TRANSITION', S['rule'], -14, 'the rule'),
          ev('intime', 'DECISION_FREEZE', fs('rule', Q.M['front']), -14, 'the clock stops: ball and both feet over the line'),
          ev('violation', 'DECISION_FREEZE', fs('back', Q.M['violation']), -12, 'the pass back over the line: violation', sound='shutter_a'),
          ev('recap', 'TACTICAL_TRANSITION', S['recap'], -15, 'the recap'),
          ev('card', 'FINAL_REVEAL', card, -9, 'the last card rises with the logo', sound='resolve_sting_final')]
    json.dump({'version': L.id, 'fps': 30, 'voice': f'{out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 16, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': EV}, open(f'{out}/events.json', 'w'), indent=1)
    tool = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(A.run('python3', tool, 'render', f'{out}/events.json', '--out', f'{out}/sfx').stdout[-900:])
    print(A.run('python3', tool, 'mix', '--voice', f'{out}/voice.wav', '--music', f'{out}/bed.wav', '--sfx', f'{out}/sfx/sfx_sum.wav', '--out', f'{out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', f'{trim:.2f}').stdout[-700:])
    json.dump({'track': TRACK, 'start': START, 'cut_db': quiet, 'music_trim_db': round(trim, 2), 'music_under_voice_db': UNDER, 'events': EV}, open(f'{out}/sound.report.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
