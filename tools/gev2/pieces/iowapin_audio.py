#!/usr/bin/env python3
"""Sound of the double pin reel (iowapin.py, E2A Zone Busters 03): ONE continuous Nathaniel take (voice-dynamics --preserve: never padded, moved or turned down), a licensed
track from music/cinematic 18 dB or more under the voice (brief), a few sounds from the E2A library on frames the film knows. No ball bounce, no shoes, no crowd (owner rule 18 Nov 2026):
the two pins are soft screen impacts, the pause a soft shutter, the made three the net, the question a soft sting: five sounds in 22 s (guide 5-10 per ~37 s).
The bed is ridden SENTENCE BY SENTENCE (every sentence 18 dB or more under the voice, not only the average: cine-03 builds after the hook and left "Watch both
defenders on the right." at 15.9 dB) and lifted after the last word (story sound.outro_lift_db), so the silent replay and question do not play as dead air on a phone;
it comes back down into the loop (the reel starts again under the voice).

    python3 tools/gev2/pieces/iowapin_audio.py tools/gev2/pieces/stories/zb03-iowa-double-pin.json --voice take.mp3 --anim DIR --out DIR      # -> DIR/mix.wav, DIR/sound.report.json
    then: python3 tools/audio/e2a_audio_gate.py --events DIR/sfx/events.resolved.json --music DIR/bed_mix.wav --mix DIR/mix.wav
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools')]
from gev2.pieces import iowapin as IP  # noqa: E402
from gev2.pieces import reads_audio as RA  # noqa: E402
from gev2.pieces import shortroll as SR  # noqa: E402

TRACK = 'music/cinematic/cine-03.mp3'          # licensed library track (music/cinematic)


def sentences(words):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if w['word'].rstrip()[-1:] in '.?!':
            out, cur = out + [cur], []
    return out + ([cur] if cur else [])


def box(x, s):
    """moving average over s seconds (same length, edges held)"""
    n = max(1, int(s * RA.SR)) | 1
    c = np.cumsum(np.pad(x, (n // 2, n // 2), mode='edge'), dtype=np.float64)
    return (c[n - 1:] - np.concatenate([[0.0], c[:-n]])) / n


def ratios(V, B, words, g=None):
    """[(sentence, voice LUFS - bed LUFS)] while that sentence is spoken; g = dB curve on the bed"""
    Bg = B if g is None else B * (10 ** (g / 20))[:, None].astype(np.float32)
    out = []
    for s in sentences(words):
        m = RA.speech(s, len(V))
        out.append((' '.join(w['word'] for w in s), round(RA.loud(V[m]) - RA.loud(Bg[m]), 2)))
    return out


def ride(V, B, words, under, pad=0.2, smooth=0.3):
    """dB curve for the bed: every sentence gets the music `under` dB or more under the voice (what it lacks, over the sentence +- pad, smoothed)"""
    raw = np.zeros(len(V))
    for _ in range(10):
        g = box(raw, smooth)
        lack = [(s, under - r) for s, r in zip(sentences(words), [r for _, r in ratios(V, B, words, g)])]
        if all(x <= 0.02 for _, x in lack):
            return g
        for s, x in lack:
            if x > 0.02:
                raw[max(0, int((s[0]['start'] - pad) * RA.SR)):int((s[-1]['end'] + pad) * RA.SR)] -= x + 0.05
    raise SystemExit('the bed could not be ridden under every sentence')


def outro(n, up_at, down_at, end, lift, up=0.6):
    """+lift dB on the bed from up_at (after the last word) in `up` s, held under the replay and the question, back to 0 from down_at to the end of the reel"""
    t = np.arange(n) / RA.SR
    s = lambda u: u * u * (3 - 2 * u)
    return lift * (s(np.clip((t - up_at) / up, 0, 1)) - s(np.clip((t - down_at) / max(1e-3, end - down_at), 0, 1)))


def curve(S):
    """voice-dynamics lines: the question, the skip and the payoff at full presence, the rest a little under"""
    A = [line for _, line in json.load(open(os.path.join(ROOT, S['script'])))['lines']]
    out = []
    for i, block in enumerate(A):
        for s in [x.strip() + '.' for x in block.replace('?', '.').split('.') if x.strip()]:
            out.append([s, 1.0 if i in S.get('sound', {}).get('presence', (0, 5, 6)) else 0.5, 'ABCDEFGH'[i]])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True, help='the raw take (mp3 or wav), from 0 s of the film')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--cut', type=float, default=None, help='end of the voice (in the silence after the last word); default: last word + 0.15 s')
    ap.add_argument('--under', type=float, default=None, help='dB of the music under the voice while somebody speaks (brief: 18 at least)')
    ap.add_argument('--track', default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S, words = SR.load(a.story)
    r = IP.Reel(S, a.anim, words)
    r.edit()
    end = S['cut']['last'] / SR.FPS
    m = r.moments()
    under = a.under if a.under is not None else S.get('sound', {}).get('under', 18.5)
    assert under >= 18, 'brief: the music stays 18 dB or more under the voice'
    v = RA.load(a.voice)
    cut = a.cut or round(words[-1]['end'] + 0.15, 3)
    i, f = min(len(v), int(cut * RA.SR)), int(0.03 * RA.SR)
    quiet = 20 * np.log10(float(np.sqrt(np.mean(v[max(0, i - int(0.05 * RA.SR)):i + int(0.05 * RA.SR)] ** 2))) + 1e-9)
    assert quiet < -40, f'the end of the voice is not in a silence: {quiet:.1f} dB'
    v = v[:i].copy()
    v[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]
    RA.save(v, f'{a.out}/take_master.wav')
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    RA.voice(f'{a.out}/take_master.wav', a.out, told, {'curve': curve(S)}, end)      # continuous: no cut inside, no gap
    track = os.path.join(ROOT, a.track or S.get('sound', {}).get('track', TRACK))
    hits = [m['decision_freeze'], m['net'], m['replay'], m['question'][0]]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits),
           '--end-card', round(end - 1.2, 2), '--match', track, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json')
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    k = min(len(V), len(B))
    s = RA.speech(words, k)
    trim = (RA.loud(V[:k][s]) - under) - RA.loud(B[:k][s])
    snd = S.get('sound', {})
    Bt = B[:k] * np.float32(10 ** (trim / 20))
    g = ride(V[:k], Bt, words, snd.get('under_each', under)) if snd.get('ride', True) else np.zeros(k)
    lift = snd.get('outro_lift_db', 0.0)
    if lift:
        g = g + outro(k, words[-1]['end'] + snd.get('lift_after', 0.12), m['question'][1], end, lift)
    per = ratios(V[:k], Bt, words, g)
    assert min(r for _, r in per) >= 18, f'brief: the music 18 dB or more under the voice in every sentence: {per}'
    Bm = B * np.float32(10 ** (trim / 20))                                         # the trim goes INTO the bed before the ride and the lift: the file is 24-bit PCM, so a lifted
    Bm[:k] *= (10 ** (g / 20))[:, None].astype(np.float32)                         # full-level bed would be hard-clipped on disk and only then turned down (LEEME ZB-06)
    peak = float(np.abs(Bm).max())
    assert peak < 0.99, f'the ridden bed clips ({peak:.3f})'
    RA.save(Bm, f'{a.out}/bed_mix.wav')
    E = [dict(id='pin4', type='SCREEN_IMPACT', t=m['pin4_set'], rel_db=-17, visual='four sets the pin on the top defender (the bar appears)'),
         dict(id='pin5', type='SCREEN_IMPACT', t=m['pin5_set'], rel_db=-17, visual='five sets the pin on the bottom defender (the second bar)'),
         dict(id='decision', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['decision_freeze'], rel_db=-17, visual='the picture stops: both pinned men must choose, the free floor of 2 lights up'),
         dict(id='net', type='NET', t=m['net'], rel_db=-11, visual='the three falls through the ring'),
         dict(id='question', type='FINAL_REVEAL', sound='resolve_sting_final', t=m['question'][0], rel_db=-13, visual='the question on the frozen decision frame: which screen matters more?')]
    json.dump({'version': S['id'], 'fps': SR.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 6, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1200:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed_mix.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', '0').stdout[-800:])
    json.dump({'moments': m, 'music_trim_db': round(trim, 2), 'music_under_voice_db': under, 'music_under_voice_per_sentence_db': per,
               'bed_ride_db': [round(float(g.min()), 2), round(float(g.max()), 2)], 'outro_lift_db': lift, 'bed_mix_peak': round(peak, 3), 'voice_cut_s': cut, 'voice_cut_level_db': round(quiet, 1),
               'voice': 'one continuous Nathaniel take, processed with voice-dynamics --preserve', 'track': json.load(open(f'{a.out}/music.report.json'))},
              open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
