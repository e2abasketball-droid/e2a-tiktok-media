#!/usr/bin/env python3
"""Sound of the master: the ONE take up to the end of "practice." (the trial hook that follows is cut in the pause), licensed cine-10, sounds from the E2A library
on what the picture does. No ball, no shoes, no crowd (owner rule).
    GEV2_ANIM=DIR python3 .../audio.py --out /tmp/ns/audio        # -> mix.wav, voice.wav, bed.wav, sfx/, sound.report.json"""
import argparse, json, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools'), HERE]
from gev2.pieces import reads_audio as A  # noqa: E402
import film as F  # noqa: E402

SR, TRACK, START, UNDER = A.SR, 'music/cinematic/cine-10.mp3', 3.1, 13.5
TAKE = f'{ROOT}/template/public/nonstop/take-nathaniel.mp3'
CURVE = [["This transition drill never stops. Three on two, then straight into two on one.", 1.0, 'A'],
         ["Three attackers: ball in the middle, lanes wide. Two defenders: one up top, one at the rim.", 0.5, 'B'],
         ["One shot, no offensive rebounds. Attack until a defender commits, then pass.", 0.5, 'C'],
         ["Now the twist. Whoever shoots, sprints back. Alone. No admiring the shot.", 1.0, 'D'],
         ["The two defenders grab the ball and attack the other way. Two on one.", 0.5, 'E'],
         ["The other two attackers stay and defend. The next three step on. Three on two, again.", 0.5, 'F'],
         ["Everyone attacks, defends and sprints. No lines. No rest. Save this for your next practice.", 1.0, 'G']]


def cut_take(out, cut):
    """the take up to `cut` (a pause: checked under -55 dB), 6 ms fade: the continuous voice is not moved, only its tail is removed"""
    v = A.load(TAKE)
    i, f = int(cut * SR), int(0.006 * SR)
    q = 20 * np.log10(float(np.sqrt(np.mean(v[i - int(0.03 * SR):i + int(0.05 * SR)] ** 2))) + 1e-9)
    assert q < -50, f'the cut is not in a pause: {q:.1f} dB'
    a = v[:i].copy()
    a[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]
    A.save(a, f'{out}/take.master.wav')
    return round(q, 1)


def splice_trial(out, D):
    """trial voice: the alternative hook (end of the same take, from the pause after "practice.") + GAP of silence + the master voice"""
    import trial as TR
    v, m = A.load(TAKE), A.load(f'{out}/take.master.wav')
    i, f = int(TR.ALT0 * SR), int(0.006 * SR)
    alt = v[i:].copy()
    alt[:f] *= np.linspace(0, 1, f, dtype=np.float32)[:, None]
    gap = np.zeros((int(round(D * SR)) - len(alt), 1), np.float32)
    A.save(np.concatenate([alt, gap, m]), f'{out}/take.trial.wav')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', required=True), p.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/ns/anim')), p.add_argument('--trial', action='store_true')
    a = p.parse_args()
    out = a.out
    os.makedirs(out, exist_ok=True)
    quiet = cut_take(out, F.CUT)
    if a.trial:
        import trial as TR
        global TRACK, CURVE
        D, TRACK = TR.D, 'music/cinematic/cine-09.mp3'
        CURVE = [["You shoot it? Then you sprint back. Alone.", 1.0, 'T']] + CURVE
        words, end, card = TR.words(), F.END + D, F.CARD + D
        splice_trial(out, D)
        L = TR.build(a.anim)
        L.edit(end, card, {'lines': ['x']})
        src = f'{out}/take.trial.wav'
    else:
        D, words, end, card = 0.0, F.words(), F.END, F.CARD
        L = F.build(a.anim)
        L.edit(F.END, F.CARD, F.CTA)
        src = f'{out}/take.master.wav'
    told = f'{out}/words.json'
    json.dump(words, open(told, 'w'))
    A.voice(src, out, told, {'curve': CURVE}, end)
    A.save(A.load(f'{ROOT}/{TRACK}', 2), f'{out}/track.wav')
    fs = L.film_second
    hits = [D + t for t in (2.3, 4.92, 10.22, 15.28, 18.86, 20.22, 25.98)] + [card]
    A.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', f'{out}/track.wav', '--voice', f'{out}/voice.wav', '--duration', end, '--events', ','.join(map(str, hits)), '--end-card', card, '--match', f'{out}/track.wav',
          '--out', f'{out}/bed.wav', '--report', f'{out}/music.report.json', '--offset', START)
    V, B = A.load(f'{out}/voice.wav', 2), A.load(f'{out}/bed.wav', 2)
    n = min(len(V), len(B))
    s = A.speech(words, n)
    trim = (A.loud(V[:n][s]) - UNDER) - A.loud(B[:n][s])
    R, C = L.plays['cl2-rep'], L.plays['ns-2v1']
    ev = lambda id, type, t, db, visual, **k: dict(id=id, type=type, t=round(t, 3), rel_db=db, visual=visual, **k)
    E = [ev('net1', 'NET', fs('t_lay' if a.trial else 'hook', R.make), -10, 'the lay-up of the opening falls through the ring', sound='net_swish_b'),
         ev('turn', 'TACTICAL_TRANSITION', D + 2.3, -14, 'cut: the attack changes direction'),
         ev('court', 'TACTICAL_TRANSITION', D + 4.92, -14, 'cut to the whole floor'),
         ev('commit', 'DECISION_FREEZE', fs('commit', R.M['X4_SET'] + 0.1), -13, 'the picture stops: the defender has committed'),
         ev('twist', 'HOOK_IMPACT', D + 15.28, -10, '"Now the twist": the lay-up whose shooter must run', sound='impact_hook_sub_b'),
         ev('admire', 'DECISION_FREEZE', D + 18.95, -13, 'the red ring on the shooter who stands still', sound='shutter_a'),
         ev('flip', 'TACTICAL_TRANSITION', D + 20.22, -15, 'the floor from above: the attack goes the other way'),
         ev('net2', 'NET', fs('basket', C.make), -10, 'the lay-up of the two on one'),
         ev('card', 'FINAL_REVEAL', card, -9, 'the last card rises with the logo', sound='resolve_sting_final')]
    json.dump({'version': L.id, 'fps': 30, 'voice': f'{out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 11, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E}, open(f'{out}/events.json', 'w'), indent=1)
    tool = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(A.run('python3', tool, 'render', f'{out}/events.json', '--out', f'{out}/sfx').stdout[-900:])
    print(A.run('python3', tool, 'mix', '--voice', f'{out}/voice.wav', '--music', f'{out}/bed.wav', '--sfx', f'{out}/sfx/sfx_sum.wav', '--out', f'{out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', f'{trim:.2f}').stdout[-700:])
    json.dump({'track': TRACK, 'start': START, 'cut_db': quiet, 'music_trim_db': round(trim, 2), 'music_under_voice_db': UNDER, 'events': E}, open(f'{out}/sound.report.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
