#!/usr/bin/env python3
"""Sound of a hybrid reel (real half hybrid_real.py + 3D half hybrid.py) on ONE continuous Nathaniel take.

    python3 tools/gev2/pieces/hybrid_audio.py sound.json --out DIR        # -> DIR/mix.wav, DIR/sound.report.json
    then: python3 tools/audio/e2a_audio_gate.py --events DIR/events.resolved.json --music DIR/bed.wav --mix DIR/mix.wav

The take keeps its timing (rule 8: never cut inside, padded or moved). Only its TAIL may be dropped: the take ends with an alternative hook
line for the trial reel, so `cut` (s, inside the pause before that line) ends the master's voice with a 30 ms fade. The reference clip's own
sound is never used (crowd, ball bounces: owner rule 18 Nov 2026). Music = licensed library track under the voice, SFX = E2A library events.

sound.json {"id", "voice": "take.mp3", "words": "words.json", "script": "script.json", "cut": s, "end": s, "track": "music/cinematic/cine-03.mp3",
            "offset": s|null, "under": 17, "hits": [s...], "events": [{"id", "type", "t", "rel_db", "sound"?, "visual"}]}
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools')]
from gev2.pieces import reads_audio as RA  # noqa: E402


def curve(script, n_strong=(0,), drop_last=False, order=None):
    """voice-dynamics lines: the hook at full presence, the rest a little under (order: script line indexes as heard, trial edits)"""
    L = [line for _, line in json.load(open(script))['lines']]
    if order is not None:
        L = [L[i] for i in order]
    elif drop_last:
        L = L[:-1]                          # the trial hook line, dropped from the master with the tail
    out = []
    for i, block in enumerate(L):
        for s in [x.strip() + '.' for x in block.replace('?', '.').replace(':', '.').split('.') if x.strip()]:
            out.append([s, 1.0 if i in n_strong else 0.6, 'ABCDEFGH'[i]])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('spec')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    S = json.load(open(a.spec))
    rel = lambda p: p if os.path.isabs(p) else os.path.join(ROOT, p)
    os.makedirs(a.out, exist_ok=True)
    raw = f'{a.out}/take_raw.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', rel(S['voice']), '-ac', '1', '-ar', str(RA.SR), raw], check=True)
    v = RA.load(raw)
    words = json.load(open(rel(S['words'])))
    words = words['words'] if isinstance(words, dict) else words
    if S.get('splice'):
        # trial edit: pieces of the SAME take in another order (e.g. the alternative hook first); every join sits in a pause
        f = int(0.01 * RA.SR)
        parts, ws, t = [], [], 0.0
        for a0, a1 in S['splice']:
            for x in (a0, a1):
                q = 20 * np.log10(float(np.sqrt(np.mean(v[max(0, int(x * RA.SR) - 2400):int(x * RA.SR) + 2400] ** 2))) + 1e-9)
                assert q < -45 or x >= len(v) / RA.SR - 0.06, f'join at {x:.2f} s is not in a pause: {q:.1f} dB'
            p = v[int(a0 * RA.SR):int(a1 * RA.SR)].copy()
            p[:f] *= np.linspace(0, 1, f, dtype=np.float32)[:, None]
            p[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]
            parts.append(p)
            ws += [{**w, 'start': round(w['start'] - a0 + t, 3), 'end': round(min(w['end'], a1) - a0 + t, 3)} for w in words if a0 <= w['start'] < a1]
            t += len(p) / RA.SR
        v, words = np.concatenate(parts), ws
        RA.save(v, raw)
        json.dump({'words': words}, open(f'{a.out}/words.trial.json', 'w'))
        print('splice', S['splice'], f'-> {t:.2f} s of voice')
    if S.get('cut'):
        i, f = int(S['cut'] * RA.SR), int(0.03 * RA.SR)
        after = [w for w in words if w['start'] >= S['cut']]
        before = [{**w, 'end': min(w['end'], S['cut'])} for w in words if w['start'] < S['cut']]   # aligner word ends run long into pauses
        quiet = 20 * np.log10(float(np.sqrt(np.mean(v[i - int(0.05 * RA.SR):i + int(0.05 * RA.SR)] ** 2))) + 1e-9)
        assert quiet < -55, f'the cut is not in a pause: {quiet:.1f} dB'
        v = v[:i].copy()
        v[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]
        RA.save(v, raw)
        words = before
        print(f'voice tail dropped from {S["cut"]:.2f} s: "{" ".join(w["word"] for w in after)}"')
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    end = float(S['end'])
    RA.voice(raw, a.out, told, {'curve': curve(rel(S['script']), drop_last=bool(S.get('cut')), order=S.get('order'))}, end)
    track = rel(S['track'])
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end,
           '--events', ','.join(f'{x:.2f}' for x in S.get('hits', [])), '--end-card', round(end - 1.2, 2), '--match', track,
           '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json', *(['--offset', S['offset']] if S.get('offset') is not None else []))
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    k = min(len(V), len(B))
    s = RA.speech(words, k)
    under = S.get('under', 17.0)
    trim = (RA.loud(V[:k][s]) - under) - RA.loud(B[:k][s])
    json.dump({'version': S['id'], 'fps': 30, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end,
               'density': {'max_events': 10, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': S['events']}, open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1200:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav',
                 '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', f'{trim:.2f}').stdout[-800:])
    json.dump({'music_trim_db': round(trim, 2), 'music_under_voice_db': under, 'cut': S.get('cut'),
               'voice': 'one continuous Nathaniel take, processed with voice-dynamics --preserve; tail (trial hook) dropped only',
               'track': json.load(open(f'{a.out}/music.report.json'))}, open(f'{a.out}/sound.report.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
