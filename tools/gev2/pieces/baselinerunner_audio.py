#!/usr/bin/env python3
"""Sound of the Zone Busters 08 reel "Baseline Runner vs 3-2" (baselinerunner.py): ONE continuous Nathaniel take from the first frame (processed with
voice-dynamics --preserve: never cut, padded inside, moved or turned down), a licensed track at least 18 dB under the voice while he speaks, a few sounds
from the E2A library on frames the film knows. No ball bounce (owner rule 18 Nov 2026); the library has no shoes, no rim and no crowd, so the only court
sound is the net.

    python3 tools/gev2/pieces/baselinerunner_audio.py tools/gev2/pieces/stories/zb08-baseline-runner.json --anim DIR --out DIR      # -> DIR/mix.wav, DIR/sound.report.json
    then: python3 tools/audio/e2a_audio_gate.py --events DIR/sfx/events.resolved.json --music DIR/bed_mix.wav --mix DIR/mix.wav
          (bed_mix.wav = the music at the level it has in the mix, so the gate's pile-up check G5b measures the real bed; without the
           opt-in keys below the old bed.wav + --music-db trim path is used)

Opt-in story keys (sound), learned from the other Zone Busters threads (LEEME_HILOS.md, ZB-06/09/10/13):
  ride {min: 19.3, target: 19.6, music_win: 1.5, smooth: 0.4, pad: 0.15, max: 8, passes: 3}: the 18.5 dB average hid a sentence at 16.2 dB (the track
      builds under "As the ball changes sides, he sprints behind both posts"): during each sentence the music's 1.5 s loudness may not pass that
      sentence's voice loudness minus `target`; the excess is cut (box-smoothed, never raised), a sentence still under `min` gets more, and again.
  outro_lift_db 8 (+ outro_after 0.12, outro_ramp 0.7): the replay and the silent question read as dead air at the speech level, so the bed rises
      (smoothstep) from the last word + 0.12 s; no word is under the lift (asserted).
  loop_fade_db -6 (+ loop_fade_s 1.0): the lifted bed comes down over the last second, into the voiced first frame of the loop.
  rel_db {event id: dB}: the effects after the lift need more level (they were set for the quiet bed).
The trim is multiplied into the bed BEFORE any of this and the bed is saved with a peak < 0.99 and mixed with --music-db 0 (RA.save writes 24-bit PCM:
a lifted bed over 1.0 would be hard-clipped in the file, ZB-06).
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


def kpow(x):
    """BS.1770 K-weighted power per sample (channels summed), 48 kHz"""
    from scipy.signal import lfilter
    assert RA.SR == 48000
    y = lfilter([1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621],
                lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585], x.astype(np.float64), axis=0), axis=0)
    return (y ** 2).sum(axis=1)


def runsum(x, w):
    """centred running sum over w samples (cumulative sums: O(n), the same length as x)"""
    c = np.concatenate([[0.0], np.cumsum(x, dtype=np.float64)])
    i = np.arange(len(x)) - w // 2
    return c[np.clip(i + w, 0, len(x))] - c[np.clip(i, 0, len(x))]


def sentences(words):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if w['word'].rstrip()[-1:] in '.?!':
            out.append(cur)
            cur = []
    return out + ([cur] if cur else [])


def gaps(V, B, words, windows=True):
    """voice minus music (integrated LUFS, ffmpeg ebur128) per sentence and the worst 3 s speech window"""
    n = min(len(V), len(B))
    per = []
    for s in sentences(words):
        m = RA.speech(s, n)
        per.append({'text': ' '.join(w['word'] for w in s), 'start': s[0]['start'], 'end': s[-1]['end'], 'gap_db': round(RA.loud(V[:n][m]) - RA.loud(B[:n][m]), 2)})
    sp, worst = RA.speech(words, n), None
    for t0 in (np.arange(0.0, words[-1]['end'], 0.5) if windows else []):
        m = np.zeros(n, bool)
        i0, i1 = int(t0 * RA.SR), int((t0 + 3.0) * RA.SR)
        m[i0:i1] = sp[i0:i1]
        if m.sum() >= RA.SR:
            g = RA.loud(V[:n][m]) - RA.loud(B[:n][m])
            if worst is None or g < worst[1]:
                worst = (float(t0), g)
    return per, ({'t0': worst[0], 'gap_db': round(worst[1], 2)} if worst else None)


def shape_bed(B, V, words, end, snd):
    """the bed at its mix level (trim already in) -> ride under the voice, lift after it, fade into the loop; returns (bed, report)"""
    n, SR = len(B), RA.SR
    gdb = np.zeros(n)
    rep = {}
    R = snd.get('ride')
    if R:
        # ride to a LEVEL: during each sentence the music's short-term loudness (running mean, music_win s) may not pass the sentence's own voice
        # loudness minus `target`; what passes is cut, box-smoothed (smooth s), never raised. Follows the track's build, not the syllables.
        k = min(n, len(V))
        Pv = kpow(V[:k])
        lo, target, top, pad = R.get('min', 19.3), R.get('target', R.get('min', 19.3) + 0.3), R.get('max', 8.0), R.get('pad', 0.15)
        run = max(1, int(R.get('music_win', 1.5) * SR))
        box = max(1, int(R.get('smooth', 0.4) * SR))
        S = sentences(words)
        extra = np.zeros(len(S))
        Pb = kpow(B[:k])
        for _ in range(R.get('passes', 3)):
            need = np.zeros(k)
            for j, s in enumerate(S):
                m = RA.speech(s, k)
                allow = 10 * np.log10(Pv[m].mean() + 1e-20) - target - extra[j]
                i0, i1 = int(max(0.0, s[0]['start'] - pad) * SR), int(min(k / SR, s[-1]['end'] + pad) * SR)
                span = np.zeros(k)
                span[i0:i1] = 1.0
                # running mean of the music INSIDE this sentence only (the bed's own rise after the last word must not count)
                Lm = 10 * np.log10(runsum(Pb * span, run)[i0:i1] / np.maximum(runsum(span, run)[i0:i1], 1.0) + 1e-20)
                need[i0:i1] = np.maximum(need[i0:i1], np.maximum(0.0, Lm - allow))
            need = np.minimum(runsum(need, box) / box, top)
            gtry = gdb.copy()
            gtry[:k] = -need
            Bt = B * (10 ** (gtry / 20))[:, None]
            per, _ = gaps(V, Bt, words, windows=False)
            short = [j for j, g in enumerate(per) if g['gap_db'] < lo]
            if not short:
                break
            for j in short:
                extra[j] += lo - per[j]['gap_db'] + 0.1
        gdb = gtry
        rep['ride'] = {'max_cut_db': round(float(-gdb.min()), 2), 'min_db': lo, 'target_db': target, 'music_win_s': R.get('music_win', 1.5), 'smooth_s': R.get('smooth', 0.4)}
    lift = snd.get('outro_lift_db')
    if lift:
        t = np.arange(n) / SR
        t0 = words[-1]['end'] + snd.get('outro_after', 0.12)
        assert all(w['end'] <= t0 for w in words), 'a word is under the outro lift'
        u = np.clip((t - t0) / snd.get('outro_ramp', 0.7), 0, 1)
        gdb += lift * u * u * (3 - 2 * u)
        rep['outro_lift'] = {'db': lift, 'from_s': round(t0, 3), 'ramp_s': snd.get('outro_ramp', 0.7)}
        fade = snd.get('loop_fade_db')
        if fade:
            f0 = end - snd.get('loop_fade_s', 1.0)
            u = np.clip((t - f0) / snd.get('loop_fade_s', 1.0), 0, 1)
            gdb += fade * u * u * (3 - 2 * u)
            rep['loop_fade'] = {'db': fade, 'from_s': round(f0, 3)}
    out = (B * (10 ** (gdb / 20))[:, None]).astype(np.float32)
    peak = float(np.abs(out).max())
    assert peak < 0.99, f'the shaped bed peaks at {peak:.3f}: it would clip in the 24-bit file'
    rep['bed_peak'] = round(peak, 3)
    return out, rep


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
    music, music_db, shape = f'{a.out}/bed.wav', trim, None
    if any(key in snd for key in ('ride', 'outro_lift_db')):          # opt-in: the bed shaped at its mix level, mixed with --music-db 0
        bed, shape = shape_bed(B * np.float32(10 ** (trim / 20)), V, words, end, snd)
        music, music_db = f'{a.out}/bed_mix.wav', 0.0
        RA.save(bed, music)
        shape['gaps'], shape['worst_3s'] = gaps(V, bed, words)
        low = [g for g in shape['gaps'] if g['gap_db'] < snd.get('ride', {}).get('min', under)]
        assert not low, f'sentences with the music less than the minimum under the voice: {low}'
    rel = snd.get('rel_db', {})
    # six sounds in 23 s (guide 5-10 per 37.5 s): nothing under the hook, the 3-2 appears in silence under the voice
    E = [dict(id='watch', type='PLAYER_HIGHLIGHT', t=m['watch'], rel_db=rel.get('watch', -20), visual='"Watch Three": the ring under the shooter in the left corner'),
         dict(id='freeze', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['freeze'], rel_db=rel.get('freeze', -16), visual='the picture stops on X5\'s decision, the right corner empty'),
         dict(id='net', type='NET', t=m['net'], rel_db=rel.get('net', -10), visual='the corner three falls through the net'),
         dict(id='replay', type='SECOND_READ', t=m['replay'], rel_db=rel.get('replay', -18), visual='cut to the REPLAY from above'),
         dict(id='alt', type='OPTION_ACCENT', t=m['alt'], rel_db=rel.get('alt', -19), visual='frozen on the decision: the other read, one dashed line to 5'),
         dict(id='question', type='FINAL_REVEAL', t=m['question'], rel_db=rel.get('question', -13), visual='the question on screen, not voiced')]
    json.dump({'version': S['id'], 'fps': V1.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 10, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1200:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', music, '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2',
                 '--music-db', f'{music_db:.2f}').stdout[-800:])
    X = RA.load(f'{a.out}/mix.wav', 2)
    cut = lambda a0, a1: RA.loud(X[int(a0 * RA.SR):int(a1 * RA.SR)])  # noqa: E731
    parts = {'voiced': round(cut(0.0, words[-1]['end'] + 0.05), 1), 'replay': round(cut(r.t('replay'), r.t('end')), 1), 'question': round(cut(r.t('end'), end), 1)}
    print('SECTIONS LUFS', json.dumps(parts), 'BED', json.dumps({k2: v2 for k2, v2 in (shape or {}).items() if k2 != 'gaps'}))
    json.dump({'moments': m, 'music_trim_db': round(trim, 2), 'music_under_voice_db': under, 'music_in_mix': os.path.basename(music), 'bed': shape, 'sections_lufs': parts,
               'take': os.path.relpath(take, ROOT),
               'voice': 'one continuous Nathaniel take from 0 s, processed with voice-dynamics --preserve', 'no_sfx': 'no ball bounce (owner rule); the E2A library has no shoes, rim or crowd sounds',
               'track': json.load(open(f'{a.out}/music.report.json'))}, open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
