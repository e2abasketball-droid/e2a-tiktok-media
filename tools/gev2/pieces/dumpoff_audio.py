#!/usr/bin/env python3
"""Sound of the Weakside Dump-Off reel (dumpoff.py, Zone Busters 10): ONE continuous Nathaniel take used whole (processed with voice-dynamics --preserve: never padded, moved,
cut inside or turned down), a licensed track at least 18 dB under the voice while he speaks, a few sounds from the E2A library on frames the film knows.
No ball bounce, no shoes, no crowd (owner rule 18 Nov 2026), even where a brief asks for them.

    python3 tools/gev2/pieces/dumpoff_audio.py tools/gev2/pieces/stories/zb10-weakside-dump-off.json --voice take178.wav --anim DIR --out DIR      # -> DIR/mix.wav, DIR/sound.report.json
    take178.wav = ffmpeg -i template/public/zb10/take-178.flac -c:a pcm_s24le take178.wav (the take stretched once to 178 wpm, story voice_tempo:
    ffmpeg -i take-nathaniel.mp3 -af atempo=0.865 = WSOLA, keeps pitch and level; it replaced a first rubberband stretch: consonant onsets -11 % vs -20 %, level -0.2 vs -2.1 dB,
    same time line within 10 ms)
    then: python3 tools/audio/e2a_audio_gate.py --events DIR/sfx/events.resolved.json --music DIR/music_in_mix.wav --mix DIR/mix.wav
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools')]
from gev2.pieces import dumpoff as DO  # noqa: E402
from gev2.pieces import reads_audio as RA  # noqa: E402
from gev2.pieces import shortroll as SR  # noqa: E402
from gev2.pieces.tactical21 import clip_at  # noqa: E402

TRACK = 'music/cinematic/cine-09.mp3'          # licensed library track (music/cinematic)


def moments(r):
    """film seconds of what the sounds go with"""
    sh = lambda k: r.shots[r.at[k]]
    at = lambda k, p: round(r.t(k) + clip_at(sh(k)['time'], p), 3)
    M, b = r.M, r.b
    hold = lambda k: round(r.t(k) + r.holds(r.Kd[k])[0][0], 3)
    return {'freeze': hold('read'), 'pass': at('finish', M['dump.release']), 'net': at('finish', b.make), 'replay': r.t('replay'),
            'decision': hold('replay'), 'card': r.t('card'), 'voice_end': round(r.words[-1]['end'], 3)}


def sentences(words):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if w['word'].rstrip().endswith(('.', '?', '!')):
            out.append(cur)
            cur = []
    return out + ([cur] if cur else [])


def ride(V, B, trim, words, target, stop, smooth=0.3):
    """per sentence the music comes down by what it lacks to sit `target` dB under the voice (an average 18.5 dB can hide a sentence at 16 dB: ZB-13).
    Returns the gain curve in dB (0 outside the sentences that need it; box-smoothed over `smooth` s, full depth over the whole sentence) and a report."""
    SR, k = RA.SR, min(len(V), len(B))
    S = []
    for sn in sentences(words):
        m = np.zeros(k, bool)
        for w in sn:
            m[int(w['start'] * SR):int(w['end'] * SR)] = True
        S.append((sn, m))
    under = lambda g, m: RA.loud(V[:k][m]) - (RA.loud((B[:k] * (10 ** (g[:k] / 20))[:, None])[m]) + trim)
    depth = np.zeros(len(S))
    N = int(smooth * SR)
    for _ in range(4):
        g = np.zeros(len(B))
        for (sn, m), d in zip(S, depth):
            if d > 0:
                i0, i1 = int(max(0, sn[0]['start'] - smooth) * SR), int(min(stop, sn[-1]['end'] + smooth) * SR)
                g[i0:i1] = np.minimum(g[i0:i1], -d)
        g = np.convolve(g, np.ones(N) / N, 'same')
        lack = np.array([target - under(g, m) for _, m in S])
        if (lack <= 0.05).all():
            break
        depth = np.maximum(0, depth + np.maximum(0, lack + 0.05))
    rep = [{'sentence': ' '.join(w['word'] for w in sn), 'from_s': sn[0]['start'], 'to_s': sn[-1]['end'], 'music_down_db': round(float(d), 2), 'under_db': round(float(under(g, m)), 2)} for (sn, m), d in zip(S, depth)]
    return g, rep


def curve(S):
    """voice-dynamics lines: the lines named in story sound.presence at full presence, the rest a little under"""
    A = [line for _, line in json.load(open(os.path.join(ROOT, S['script'])))['lines']]
    out = []
    for i, block in enumerate(A):
        for s in [x.strip() + '.' for x in block.replace('?', '.').split('.') if x.strip()]:
            out.append([s, 1.0 if i in S.get('sound', {}).get('presence', (0,)) else 0.5, 'ABCDEFGH'[i]])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True, help='the raw take (wav), from 0 s of the film; used whole')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--under', type=float, default=None, help='dB of the music under the voice while somebody speaks (brief: at least 18)')
    ap.add_argument('--track', default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S, words = SR.load(a.story)
    r = DO.Reel(S, a.anim, words)
    r.edit()
    end = S['cut']['last'] / SR.FPS
    m = moments(r)
    under = a.under if a.under is not None else S.get('sound', {}).get('under', 18.5)
    v = RA.load(a.voice)
    tail = 20 * np.log10(float(np.sqrt(np.mean(v[-int(0.1 * RA.SR):] ** 2))) + 1e-9)
    assert tail < -45, f'the take does not end in silence: {tail:.1f} dB'
    f = int(0.03 * RA.SR)
    v = v.copy()
    v[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]
    RA.save(v, f'{a.out}/take_master.wav')
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    RA.voice(f'{a.out}/take_master.wav', a.out, told, {'curve': curve(S)}, end)      # continuous: no cut, no gap
    track = os.path.join(ROOT, a.track or S.get('sound', {}).get('track', TRACK))
    hits = [m['freeze'], m['net'], m['replay']]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits), '--end-card', round(end - 1.2, 2),
           '--match', track, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json')
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    k = min(len(V), len(B))
    s = RA.speech(words, k)
    lift = S.get('sound', {}).get('after_voice_db', 10.0)                                # once the last word is said the replay and the question have only the music: it comes up
    t0 = round(words[-1]['end'] + 0.12, 3)                                              # (a bed still 18 dB under an absent voice reads as dead air on a phone: ZB-06, ZB-09)
    if lift:
        ramp = S.get('sound', {}).get('after_voice_ramp', 0.7)
        assert not s[int(t0 * RA.SR):].any(), 'the music would come up under a word'
        u = np.clip((np.arange(len(B)) / RA.SR - t0) / ramp, 0, 1)
        B = B * (10 ** (lift / 20 * (u * u * (3 - 2 * u) - 1)))[:, None].astype(np.float32)  # smoothstep; the whole bed is scaled so the lifted end keeps the file's level
    pk = float(np.abs(B).max())                                                          # tactical-music-bed.py writes MP3 inside the .wav: it decodes with crests over full scale
    if pk > 0.98:                                                                        # (1.17 on cine-09 here, in the lifted tail) and 24-bit PCM clipped 47 of them (ZB-14 saw the same):
        B = B * np.float32(0.98 / pk)                                                    # the whole bed comes down under 0.98 and the trim measured below gives its level back
    assert float(np.abs(B).max()) < 0.99, 'the bed would clip'
    RA.save(B, f'{a.out}/bed.wav')
    trim = (RA.loud(V[:k][s]) - under) - RA.loud(B[:k][s])                              # measured while he speaks: the music stays `under` dB below the voice
    target = S.get('sound', {}).get('ride_target_db', under)                             # ... and no sentence less than `target` dB under it (brief: at least 18)
    g, rode = ride(V, B, trim, words, target, t0)
    if (g < -0.01).any():
        B = B * (10 ** (g / 20))[:, None].astype(np.float32)
        RA.save(B, f'{a.out}/bed.wav')
    RA.save(B * np.float32(10 ** (trim / 20)), f'{a.out}/music_in_mix.wav')              # the music exactly as loud as it sits in the mix (gate: pile-up and masking on the real levels)
    for r_ in rode:
        print(f"ride {r_['from_s']:5.2f}-{r_['to_s']:5.2f}  music -{r_['music_down_db']:.1f} dB -> {r_['under_db']:.1f} dB under  | {r_['sentence']}")
    E = [dict(id='freeze', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['freeze'], rel_db=-16, visual='"Freeze it.": the picture stops on X4, his way across the lane and the man he leaves'),
         dict(id='pass', type='SPACE_REVEAL', t=m['pass'], rel_db=-17, visual='the quick pass across the rim leaves the hands of Five'),
         dict(id='net', type='NET', t=m['net'], rel_db=-10, visual='the two-hand finish through the ring'),
         dict(id='replay', type='SECOND_READ', t=m['replay'], rel_db=-10, visual='cut to the REPLAY from higher up'),
         dict(id='decision', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['decision'], rel_db=-10, visual='the decision frame stops: the alternative, One open on the left'),
         dict(id='end', type='FINAL_REVEAL', sound='resolve_sting_final', t=round(m['card'] + 0.05, 3), rel_db=-6, visual='the question WHO HAS THE NEXT ROTATION? comes up')]
    json.dump({'version': S['id'], 'fps': SR.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 10, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1200:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', f'{trim:.2f}').stdout[-800:])
    json.dump({'moments': m, 'music_trim_db': round(trim, 2), 'music_under_voice_db': under, 'music_after_voice_db': lift, 'music_lift_from_s': t0, 'ride_target_db': target, 'sentences': rode, 'voice_tail_level_db': round(tail, 1),
               'voice': f"one continuous Nathaniel take used whole{', time-stretched once (ffmpeg atempo=%s, WSOLA: pitch and level kept)' % S['voice_tempo'] if S.get('voice_tempo') else ''}, processed with voice-dynamics --preserve",
               'not_in_library_or_banned': ['ball bounce', 'sneakers', 'crowd'], 'track': json.load(open(f'{a.out}/music.report.json'))},
              open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
