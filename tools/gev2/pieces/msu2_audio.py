#!/usr/bin/env python3
"""Sound of E2A ZONE BUSTERS 05 · Michigan State Special 2 (msu2.py): ONE continuous Nathaniel take from 0 s of the film, a licensed library track at least 18 dB under the
voice while he speaks, a few sounds of the E2A library on frames the film knows. The take is the story's `voice.take`: the one take of ZB-05 (never regenerated)
time-stretched once to the brief's 165-180 wpm (story `voice`: ffmpeg atempo 0.82 = WSOLA, level, pitch and consonant onsets kept; the first 17 ms of silence
trimmed), then processed with voice-dynamics --preserve; nothing is padded, moved or cut inside the speech. Music: story `sound.under` dB under the voice while he
speaks (measure it per sentence too), sidechain `duck`, and an opt-in `outro_lift_db` after the last word (the replay and the silent question card must not read
as dead air on a phone); the trim and the lift are folded into DIR/bed_mix.wav (= the bed at its level in the mix: give THAT file to the audio gate). No ball bounce, no shoes (owner rule 18 Nov 2026); the library has no crowd; the rim is
the net of the made three.

    ffmpeg -i template/public/zb05/take-179a.flac -c:a pcm_s24le take.wav
    python3 tools/gev2/pieces/msu2_audio.py tools/gev2/pieces/stories/zb05-michigan-state-special-2.json --voice take.wav --anim DIR --out DIR      # -> DIR/mix.wav, DIR/sound.report.json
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
from gev2.pieces import msu2 as MS  # noqa: E402
from gev2.pieces import reads_audio as RA  # noqa: E402
from gev2.pieces import shortroll as SR  # noqa: E402


def moments(r):
    sh = lambda k: r.shots[r.at[k]]
    frz = lambda k, n=0: round(r.t(k) + [u[0] for u, v in zip(sh(k)['time'], sh(k)['time'][1:]) if abs(v[1] - u[1]) < 0.01 and v[0] - u[0] > 0.3][n], 3)
    M, b = r.M, r.b
    return {'back_to_start': r.t('setup'), 'screen': round(r.film('screen', M['contact.pin']), 3), 'freeze': frz('screen'), 'skip': round(r.film('finish', M['skip.release']), 3),
            'net': round(r.film('finish', b.make), 3), 'replay': r.t('replay'), 'decision': frz('replay', 1), 'close': r.t('close'), 'end': round(r.words[-1]['end'] + 0.3, 3)}


def curve(S):
    """voice-dynamics lines: the hook, the screen line and the payoff at full presence, the explanation a little under"""
    A = [line for _, line in json.load(open(os.path.join(ROOT, S['script'])))['lines']]
    out = []
    for i, block in enumerate(A):
        for s in [x.strip() + '.' for x in block.replace('?', '.').split('.') if x.strip()]:
            out.append([s, 1.0 if i in S.get('sound', {}).get('presence', (0,)) else 0.5, 'ABCDEFGH'[i]])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True, help='the raw take (wav), from 0 s of the film')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--under', type=float, default=None, help='dB of the music under the voice while he speaks (brief: at least 18)')
    ap.add_argument('--track', default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S, words = SR.load(a.story)
    r = MS.Reel(S, a.anim, words)
    r.edit()
    end = S['cut']['last'] / SR.FPS
    m = moments(r)
    under = a.under if a.under is not None else S.get('sound', {}).get('under', 18.5)
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    RA.voice(a.voice, a.out, told, {'curve': curve(S)}, end)                       # the whole take, continuous: nothing cut, moved or padded
    track = os.path.join(ROOT, a.track or S.get('sound', {}).get('track', 'music/cinematic/cine-03.mp3'))
    hits = [m['freeze'], m['net'], m['replay'], m['close']]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits), '--end-card', round(end - 1.4, 2),
           '--match', track, '--duck-db', S.get('sound', {}).get('duck', 9.0), '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json')   # deeper duck: the replay and the question (no voice) keep a present bed
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    k = min(len(V), len(B))
    s = RA.speech(words, k)
    trim = (RA.loud(V[:k][s]) - under) - RA.loud(B[:k][s])
    # bed.wav from tactical-music-bed.py is a float stream with overs (peaks > 1.0): fold the trim in FIRST, then the opt-in lift after the last word
    # (smoothstep over `outro_ramp` s from the last word + `outro_at` s), so the 24-bit PCM file never clips; the mixer then takes it at --music-db 0
    lift = float(S.get('sound', {}).get('outro_lift_db', 0.0))
    t = np.arange(len(B)) / RA.SR
    x = np.clip((t - (words[-1]['end'] + S.get('sound', {}).get('outro_at', 0.15))) / S.get('sound', {}).get('outro_ramp', 0.5), 0, 1)
    Bm = B * (10 ** ((trim + lift * x * x * (3 - 2 * x)) / 20))[:, None]
    assert np.abs(Bm).max() < 0.99, f'bed peak {np.abs(Bm).max():.3f} after the trim and the lift'
    RA.save(Bm, f'{a.out}/bed_mix.wav')
    E = [dict(id='back_to_start', type='SECOND_READ', sound='transition_air_pass', t=m['back_to_start'], rel_db=-21, visual='cut from the teaser back to the first second of the play'),
         dict(id='screen', type='SCREEN_IMPACT', t=m['screen'], rel_db=-15, visual='the blind screen of five hits X3'),
         dict(id='freeze', type='DECISION_FREEZE', sound='shutter_soft_b', t=round(m['freeze'] + 0.15, 3), rel_db=-16, visual='the picture pauses on X3 behind the screen, the corner lit'),
         dict(id='skip', type='SPACE_REVEAL', t=m['skip'], rel_db=-18, visual='the diagonal skip leaves the hands of four'),
         dict(id='net', type='NET', t=m['net'], rel_db=-10, visual='the corner three falls through the ring'),
         dict(id='replay', type='SECOND_READ', t=m['replay'], rel_db=-18, visual='cut to the REPLAY from higher'),
         dict(id='decision', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['decision'], rel_db=-18, visual='the replay pauses on the decision frame: the other read dashed'),
         dict(id='end', type='FINAL_REVEAL', sound='resolve_sting_final', t=round(m['close'] + 0.2, 3), rel_db=-12, visual='the final question')]
    E = [e for e in E if e['id'] not in S.get('sound', {}).get('drop', [])]             # the story can leave effects out (density: ~5-10 per 37.5 s)
    for e in E:                                                                         # opt-in story `sound.rel` {id: rel_db}: after the voice the bed is no longer ducked,
        e['rel_db'] = S.get('sound', {}).get('rel', {}).get(e['id'], e['rel_db'])       # so the tail effects need more level to be heard (not more than the gate's G5b allows)
    json.dump({'version': S['id'], 'fps': SR.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 10, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1400:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed_mix.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', '0').stdout[-800:])
    json.dump({'moments': m, 'music_trim_db': round(trim, 2), 'music_under_voice_db': under, 'outro_lift_db': lift, 'music_in_mix': f'{a.out}/bed_mix.wav', 'voice': f"one continuous Nathaniel take from 0 s ({S.get('voice', {}).get('take', 'template/public/zb05/take-nathaniel.mp3')}: time-stretched once, tempo {S.get('voice', {}).get('tempo', 1.0)}, pitch kept), processed with voice-dynamics --preserve (nothing cut, moved or padded)",
               'no_sounds': 'no ball bounce, no shoes (owner rule 18 Nov 2026); no crowd in the E2A library', 'track': json.load(open(f'{a.out}/music.report.json'))},
              open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
