#!/usr/bin/env python3
"""Sound of the film: the ONE take, the licensed cine-10 placed so that its drop falls on the world shift, made longer by whole bars, nine sounds on what the picture does. No ball, no shoes, no crowd (rule of the owner).
    GEV2_ANIM=DIR python3 .../audio.py --out /tmp/g/audio        # -> mix.wav, voice.wav, bed.wav, sfx/, sound.report.json"""
import argparse, json, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools'), HERE]
from gev2.pieces import reads_audio as A  # noqa: E402
import film as F  # noqa: E402

SR, BAR, TRACK, START, UNDER = A.SR, 4 * 60 / 126, 'music/cinematic/cine-10.mp3', 3.0, 16.5
CURVE = [["Coaches, does your team keep wasting three-on-two advantages? Here's the drill I'd use to fix it.", 1.0, 'A'], ["Three attackers start at half court, in three clear lanes. Two defenders protect the basket: one up top, one at the rim.", 0.5, 'B'],
         ["Feed your middle player, and let them play. But watch how they create the shot, not just whether it goes in.", 0.5, 'C'], ["Wide wings. A defender who commits. A pass on time.", 0.5, 'D'], ["If the pass leaves too early, stop the rep!", 1.0, 'E'],
         ["Nobody was guarding the ball, so the defense had time to recover. Reset, and run it again. Attack until a defender commits. THEN pass.", 0.5, 'F'], ["Once they get it, make the drill continuous.", 1.0, 'G'],
         ["The two defenders take the ball, and go two-on-one at the other end. Only your middle attacker sprints back. And the next three step on.", 0.5, 'G'], ["Don't just count baskets. Coach the decisions. Save this for your next practice.", 1.0, 'H']]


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
    L.film(F.END)
    A.voice(f'{ROOT}/template/public/cl3/nathaniel-cl001v3-take-raw.mp3', out, told, {'curve': CURVE}, end)
    x, jump = longer(A.load(f'{ROOT}/{TRACK}', 2), START + end + 0.5)
    A.save(x, f'{out}/track.wav')
    fs = L.film_second
    hits = [1.62, 4.5, 6.6, 12.85, 18.46, 23.55, 24.06, 33.52, 42.88, 45.9]
    A.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', f'{out}/track.wav', '--voice', f'{out}/voice.wav', '--duration', end, '--events', ','.join(map(str, hits)), '--end-card', 45.9, '--match', f'{out}/track.wav',
          '--out', f'{out}/bed.wav', '--report', f'{out}/music.report.json', '--offset', START)
    V, B = A.load(f'{out}/voice.wav', 2), A.load(f'{out}/bed.wav', 2)
    n = min(len(V), len(B))
    s = A.speech(words, n)
    trim = (A.loud(V[:n][s]) - UNDER) - A.loud(B[:n][s])
    R, C = L.plays['cl3-rep'], L.plays['cl3-2v1']
    ev = lambda id, type, t, db, visual, **k: dict(id=id, type=type, t=round(t, 3), rel_db=db, visual=visual, **k)
    E = [ev('stop', 'HOOK_IMPACT', 1.72, -10, 'the picture stops: he is alone between two defenders', sound='impact_hook_sub_b'),
         ev('shift', 'TACTICAL_TRANSITION', 4.0, -9, 'the gold front crosses the floor: the arena becomes the practice court'),
         ev('start', 'OPTION_ACCENT', 13.0, -15, 'the coach feeds the ball: the rep starts'),
         ev('early', 'DECISION_FREEZE', 23.5, -16, 'the early pass is marked as the error', sound='shutter_a'),
         ev('commit', 'OPTION_ACCENT', 31.7, -14, 'the defender commits to the ball'),
         ev('net1', 'NET', fs('finish', R.make), -10, 'the lay-up after the right decision falls through the ring'),
         ev('flip', 'TACTICAL_TRANSITION', 35.8, -15, 'the floor from above: the attack changes sides'),
         ev('net2', 'NET', fs('decide', C.make), -10, 'the lay-up of the two on one', sound='net_swish_b'),
         ev('end', 'FINAL_REVEAL', 45.95, -11, 'the last title', sound='resolve_sting_final')]
    json.dump({'version': L.id, 'fps': 30, 'voice': f'{out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 11, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E}, open(f'{out}/events.json', 'w'), indent=1)
    tool = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(A.run('python3', tool, 'render', f'{out}/events.json', '--out', f'{out}/sfx').stdout[-900:])
    print(A.run('python3', tool, 'mix', '--voice', f'{out}/voice.wav', '--music', f'{out}/bed.wav', '--sfx', f'{out}/sfx/sfx_sum.wav', '--out', f'{out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', f'{trim:.2f}').stdout[-700:])
    json.dump({'track': TRACK, 'start': START, 'extension': jump, 'music_trim_db': round(trim, 2), 'music_under_voice_db': UNDER, 'events': E}, open(f'{out}/sound.report.json', 'w'), indent=1)
    print('extension', jump)


if __name__ == '__main__':
    main()
