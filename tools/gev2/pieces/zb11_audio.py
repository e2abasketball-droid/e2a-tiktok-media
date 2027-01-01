#!/usr/bin/env python3
"""Sound of ZONE BUSTERS 11, Double Low Post vs the 3-2 (zb11.py): ONE continuous Nathaniel take (voice-dynamics --preserve: never padded, moved or turned
down; nothing after the last word of the master), a licensed track at least 18 dB under the voice, a few sounds of the E2A library on frames the film knows.
No ball bounce, no shoes, no crowd (owner rule 18 Nov 2026).

    python3 tools/gev2/pieces/zb11_audio.py tools/gev2/pieces/stories/zb11-double-low-post.json --voice take_raw.wav --anim DIR --out DIR --cut 15.12
    then: python3 tools/audio/e2a_audio_gate.py --events DIR/sfx/events.resolved.json --music DIR/bed.wav --mix DIR/mix.wav
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools')]
from gev2.pieces import shortroll as SR  # noqa: E402
from gev2.pieces import zb11 as ZB  # noqa: E402
from gev2.pieces import reads_audio as RA  # noqa: E402
from gev2.pieces.shortroll2_audio import curve  # noqa: E402
from gev2.pieces.tactical21 import clip_at  # noqa: E402

TRACK = 'music/cinematic/cine-05.mp3'          # licensed library track (music/cinematic)


def moments(r):
    sh = lambda k: r.shots[r.at[k]]
    at = lambda k, p: round(r.t(k) + clip_at(sh(k)['time'], p), 3)
    frz = lambda k: round(r.t(k) + next(u[0] for u, v in zip(sh(k)['time'], sh(k)['time'][1:]) if abs(v[1] - u[1]) < 0.01), 3)
    M, b, S = r.M, r.b, r.S
    return {'seal': at('seal', M['contact.seal']), 'read_freeze': frz('read'), 'pass': at('play', M['inside.release']), 'net': at('play', b.make),
            'replay': r.t('replay'), 'question': round(r.t('close') + S.get('question_in', 0.1), 3)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True, help='the raw take (wav), from 0 s of the film')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--cut', type=float, default=15.12, help='end of the master voice (in the silence after "glass.")')
    ap.add_argument('--under', type=float, default=None, help='dB of the music under the voice while somebody speaks (brief: at least 18)')
    ap.add_argument('--track', default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S, words = SR.load(a.story)
    words = [w for w in words if w['start'] < a.cut]
    r = ZB.Reel(S, a.anim, words)
    r.edit()
    end = S['cut']['last'] / SR.FPS
    m = moments(r)
    under = a.under if a.under is not None else S.get('sound', {}).get('under', 18.0)
    assert under >= 18.0, 'brief: the music sits at least 18 dB under the voice'
    v = RA.load(a.voice)
    i, f = min(int(a.cut * RA.SR), len(v)), int(0.03 * RA.SR)
    quiet = 20 * np.log10(float(np.sqrt(np.mean(v[i - int(0.05 * RA.SR):i + int(0.05 * RA.SR)] ** 2))) + 1e-9)
    assert quiet < -45, f'the cut of the master voice is not in a pause: {quiet:.1f} dB'
    v = v[:i].copy()
    v[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]
    RA.save(v, f'{a.out}/take_master.wav')
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    n_lines = len(json.load(open(os.path.join(ROOT, S['script'])))['lines'])
    RA.voice(f'{a.out}/take_master.wav', a.out, told, {'curve': curve(S, n_lines)}, end)      # continuous: no cut inside the master, no gap
    track = os.path.join(ROOT, a.track or S.get('sound', {}).get('track', TRACK))
    hits = [m['read_freeze'], m['net'], m['replay']]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits), '--end-card', round(end - 1.2, 2),
           '--match', track, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json')
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    k = min(len(V), len(B))
    s = RA.speech(words, k)
    trim = (RA.loud(V[:k][s]) - under) - RA.loud(B[:k][s])
    E = [dict(id='seal', type='SCREEN_IMPACT', t=m['seal'], rel_db=-15, visual='Four seals the dropping middle man (the contact of the screen)'),
         dict(id='read_freeze', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['read_freeze'], rel_db=-16, visual='"has to go around": the picture stops on X2 behind the screen, free floor at the block'),
         dict(id='pass', type='SPACE_REVEAL', t=m['pass'], rel_db=-17, visual='the bounce pass leaves the corner for the block'),
         dict(id='net', type='NET', t=m['net'], rel_db=-10, visual='the lay-up off the glass falls through the ring'),
         dict(id='replay', type='SECOND_READ', t=m['replay'], rel_db=-25, visual='cut to the REPLAY from above'),
         dict(id='question', type='FINAL_REVEAL', sound='resolve_sting_final', t=m['question'], rel_db=-12, visual='the question on screen (not voiced)')]
    json.dump({'version': S['id'], 'fps': SR.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 10, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1200:])
    music, music_db, lift = f'{a.out}/bed.wav', trim, S.get('sound', {}).get('outro_lift_db')
    if lift:
        # opt-in (story sound.outro_lift_db): once the last word has gone the music comes up (the replay and the question are not voiced) and goes back down
        # over the last frames, so the loop lands on the level of the hook. The trim goes INTO the bed first and the lift after, saved as 24-bit PCM with its
        # peak checked, so nothing clips on disk (the bed's float decode has overs); the mixer then gets --music-db 0.
        so = S['sound']
        Bm = RA.load(f'{a.out}/bed.wav', 2) * np.float32(10 ** (trim / 20))
        t = np.arange(len(Bm)) / RA.SR
        up0 = words[-1]['end'] + so.get('outro_after', 0.25)
        up1, dn0 = up0 + so.get('outro_ramp', 0.8), end - so.get('outro_fall', 0.6)
        g = float(lift) * np.clip((t - up0) / (up1 - up0), 0, 1) * np.clip((end - t) / (end - dn0), 0, 1)
        Bm = Bm * (10 ** (g / 20)).astype(np.float32)[:, None]
        assert float(np.abs(Bm).max()) < 0.99, f'the lifted bed would clip: peak {float(np.abs(Bm).max()):.3f}'
        music, music_db = f'{a.out}/bed_lifted.wav', 0.0
        RA.save(Bm, music)
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', music, '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', f'{music_db:.2f}').stdout[-800:])
    json.dump({'moments': m, 'music_trim_db': round(trim, 2), 'music_under_voice_db': under, 'music_file': music, 'outro_lift_db': lift, 'voice_cut_s': a.cut, 'voice_cut_level_db': round(quiet, 1),
               'voice': 'one continuous Nathaniel take, processed with voice-dynamics --preserve', 'track': json.load(open(f'{a.out}/music.report.json'))},
              open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
