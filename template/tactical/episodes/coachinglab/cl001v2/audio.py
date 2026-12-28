#!/usr/bin/env python3
"""Sound of the film: the ONE take, the licensed cine-10 made longer by whole bars, nine sounds on what the picture does. No ball, no shoes, no crowd (rule of the owner).
    GEV2_ANIM=DIR python3 .../audio.py --out /tmp/g/audio        # -> mix.wav, voice.wav, bed.wav, sfx/, sound.report.json"""
import argparse, json, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools'), HERE]
from gev2.pieces import reads_audio as A  # noqa: E402
import film as F  # noqa: E402

SR, BAR, TRACK, START, UNDER = A.SR, 4 * 60 / 126, 'music/cinematic/cine-10.mp3', 3.1, 13.5
CURVE = [["Coaches, your team keeps wasting three-on-two advantages? Run this drill.", 1.0, 'A'], ["Start at half court. Three attackers spread wide across three lanes.", 0.5, 'B'], ["Two defenders, one up top, one at the rim.", 0.5, 'B'],
         ["Let them attack live, but don't just watch the shot; watch how they create it.", 0.5, 'C'], ["First, check the spacing. If a wing drifts toward the ball, stop and reset the rep.", 0.5, 'D'], ["Next, watch the pass. Too early?", 1.0, 'E'],
         ["You've just given the defense time to recover.", 0.5, 'E'], ["Make your ball handler attack until a defender commits, then pass. Find the open man and finish.", 1.0, 'F'], ["Now make it continuous.", 1.0, 'G'],
         ["The two defenders grab the ball and attack the other basket. Your passer sprints back alone.", 0.5, 'G'], ["Two on one. Same rule: commit the defender, then pass.", 0.5, 'G'], ["Your wings stay and defend the next three.", 0.5, 'G'],
         ["Don't just count baskets; reward the right decisions. Save this drill for your next practice.", 1.0, 'H']]


def longer(x, need):
    """the track jumps back by whole bars at the place where both sides sound most alike"""
    n = int(np.ceil((need - len(x) / SR + 0.05) / BAR)) if need > len(x) / SR else 0
    if n <= 0:
        return x, None
    k, w, m = int(round(n * BAR * SR)), int(BAR * SR), x.mean(1)
    spec = lambda i: np.log1p(np.abs(np.fft.rfft(m[i:i + w].reshape(-1)[:w // 2048 * 2048].reshape(-1, 2048) * np.hanning(2048), axis=1)))
    best = min(((float(np.mean((spec(i) - spec(i - k)) ** 2)), i) for i in range(max(k, int(24 * SR)), len(x) - w - int(3 * SR), int(BAR / 4 * SR))))
    i, f = best[1], int(0.03 * SR)
    r = np.linspace(0, 1, f, dtype=np.float32)[:, None]
    return np.concatenate([x[:i], x[i:i + f] * (1 - r) + x[i - k:i - k + f] * r, x[i - k + f:]]), {'bars': n, 'at': round(i / SR, 3), 'back_to': round((i - k) / SR, 3)}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', required=True), p.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    a = p.parse_args()
    out, end = a.out, F.END
    os.makedirs(out, exist_ok=True)
    words = json.load(open(f'{HERE}/voice/words-stt.json'))
    told = f'{out}/words.json'
    json.dump(words, open(told, 'w'))
    L = F.build(a.anim)
    L.edit(F.END, F.CARD, F.CTA)
    A.voice(f'{ROOT}/template/public/cl2/nathaniel-cl001v2-take-raw.mp3', out, told, {'curve': CURVE}, end)
    x, jump = longer(A.load(f'{ROOT}/{TRACK}', 2), START + end + 0.5)
    A.save(x, f'{out}/track.wav')
    fs = L.film_second
    hits = [2.1, 4.42, 10.95, 18.78, 22.4, 27.9, 31.4, 32.85, F.CARD]
    A.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', f'{out}/track.wav', '--voice', f'{out}/voice.wav', '--duration', end, '--events', ','.join(map(str, hits)), '--end-card', F.CARD, '--match', f'{out}/track.wav',
          '--out', f'{out}/bed.wav', '--report', f'{out}/music.report.json', '--offset', START)
    V, B = A.load(f'{out}/voice.wav', 2), A.load(f'{out}/bed.wav', 2)
    n = min(len(V), len(B))
    s = A.speech(words, n)
    trim = (A.loud(V[:n][s]) - UNDER) - A.loud(B[:n][s])
    R, C = L.plays['cl2-rep'], L.plays['cl2-2v1']
    ev = lambda id, type, t, db, visual, **k: dict(id=id, type=type, t=round(t, 3), rel_db=db, visual=visual, **k)
    E = [ev('stop', 'HOOK_IMPACT', 2.05, -9, 'the picture stops: the open man', sound='impact_hook_sub_b'),
         ev('court', 'TACTICAL_TRANSITION', 4.42, -13, 'cut to the whole floor'),
         ev('net1', 'NET', fs('live3', R.make), -10, 'the lay-up of the live rep falls through the ring'),
         ev('space', 'DECISION_FREEZE', 18.8, -13, 'the rep is stopped: too close'),
         ev('early', 'DECISION_FREEZE', 22.56, -13, 'the picture stops on the early pass', sound='shutter_a'),
         ev('net2', 'NET', fs('finish', R.make), -9, 'the lay-up after the right decision', sound='net_swish_b'),
         ev('flip', 'TACTICAL_TRANSITION', 32.7, -15, 'the floor from above: the attack changes sides'),
         ev('net3', 'NET', fs('basket', C.make), -10, 'the lay-up of the two on one'),
         ev('card', 'FINAL_REVEAL', F.CARD, -9, 'the last card rises with the logo', sound='resolve_sting_final')]
    json.dump({'version': L.id, 'fps': 30, 'voice': f'{out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 11, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E}, open(f'{out}/events.json', 'w'), indent=1)
    tool = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(A.run('python3', tool, 'render', f'{out}/events.json', '--out', f'{out}/sfx').stdout[-900:])
    print(A.run('python3', tool, 'mix', '--voice', f'{out}/voice.wav', '--music', f'{out}/bed.wav', '--sfx', f'{out}/sfx/sfx_sum.wav', '--out', f'{out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', f'{trim:.2f}').stdout[-700:])
    json.dump({'track': TRACK, 'start': START, 'extension': jump, 'music_trim_db': round(trim, 2), 'music_under_voice_db': UNDER, 'events': E}, open(f'{out}/sound.report.json', 'w'), indent=1)
    print('extension', jump)


if __name__ == '__main__':
    main()
