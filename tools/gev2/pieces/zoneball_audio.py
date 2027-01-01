#!/usr/bin/env python3
"""Sound of the zone ball screen reel (zoneball.py, E2A-ZB-14): ONE continuous Nathaniel take (the take played at the tempo of the words file, processed with
voice-dynamics --preserve: never padded, cut or moved), a licensed E2A library track under it (story sound.under dB under the voice while somebody speaks,
brief: at least 18), a few sounds of the E2A Sound Design Library on frames the film knows. No ball bounce, no shoes, no crowd (owner rule 18 Nov 2026).

    python3 tools/gev2/pieces/zoneball_audio.py tools/gev2/pieces/stories/zb14-zone-ball-screen.json --voice template/public/zb14/take-nathaniel-t0962.flac --anim DIR --out DIR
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
from gev2.pieces import zoneball as ZB  # noqa: E402
from gev2.pieces import reads_audio as RA  # noqa: E402

TRACK = 'music/cinematic/cine-06.mp3'          # licensed E2A library track (music/cinematic, ElevenLabs Music on the E2A account)


def curve(S):
    """voice-dynamics lines: the hook and the read at full presence, the rest a little under"""
    A = [line for _, line in json.load(open(os.path.join(ROOT, S['script'])))['lines']]
    out = []
    for i, block in enumerate(A):
        for s in [x.strip() + '.' for x in block.replace('?', '.').split('.') if x.strip()]:
            out.append([s, 1.0 if i in S.get('sound', {}).get('presence', (0, len(A) - 1)) else 0.5, 'ABCDEFGH'[i]])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True, help='the take at the tempo of the words file (flac or wav), from 0 s of the film')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--under', type=float, default=None, help='dB of the music under the voice while somebody speaks (brief: 18 or more)')
    ap.add_argument('--track', default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S, words = SR.load(a.story)
    r = ZB.Reel(S, a.anim, words)
    r.edit()
    end = S['cut']['last'] / SR.FPS
    m = r.moments()
    under = a.under if a.under is not None else S.get('sound', {}).get('under', 19.0)
    assert under >= 18, 'brief: the music stays at least 18 dB under the voice'
    v = RA.load(a.voice)
    last = words[-1]['end']
    assert len(v) / RA.SR >= last, f'the take ({len(v) / RA.SR:.2f} s) ends before its last word ({last:.2f} s)'
    tail = 20 * np.log10(float(np.sqrt(np.mean(v[int((last + 0.08) * RA.SR):] ** 2))) + 1e-9) if len(v) > int((last + 0.12) * RA.SR) else -99
    RA.save(v, f'{a.out}/take_master.wav')                                   # the whole take, untouched: it ends after "pull-up." and nothing follows it
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    RA.voice(f'{a.out}/take_master.wav', a.out, told, {'curve': curve(S)}, end)   # continuous: no cut, no gap; padded with silence only after the take
    track = os.path.join(ROOT, a.track or S.get('sound', {}).get('track', TRACK))
    hits = [m['freeze'][0], m['net'], m['replay']]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits),
           '--end-card', round(m['replay_freeze'], 2), '--match', track, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json')
    lift, fade = float(S.get('sound', {}).get('outro_lift_db', 0.0)), float(S.get('sound', {}).get('loop_fade_db', 0.0))
    if lift or fade:
        # the question is not spoken: with the bed 19 dB under the voice the last seconds read as dead air on a phone (ZB-06). After the last word the bed comes
        # up `lift` dB in 0.5 s, then goes down `fade` dB in the last 1.2 s into the loop. The bed is scaled down first (never above the file as it was, no clip
        # in the 24-bit file); the trim below is measured on this bed, so the music stays exactly `under` dB under the voice while he speaks.
        B0 = RA.load(f'{a.out}/bed.wav', 2)
        t = np.arange(len(B0)) / RA.SR
        a0 = last + 0.15
        g = np.interp(t, [0, a0, a0 + 0.5, end - 1.2, end], [0, 0, lift, lift, lift - fade])
        Y = B0 * (10 ** ((g - max(0.0, float(g.max()))) / 20))[:, None]
        # tactical-music-bed.py writes MP3 inside the .wav (not PCM-limited: crests up to ~1.1) and RA.save writes 24-bit PCM, so the whole bed goes under
        # 0.98 first or every crest over 1.0 is hard-clipped in the file (ZB-06 / ZB-03 finding). The trim below is measured on the saved bed: mix level unchanged.
        pk = float(np.abs(Y).max())
        if pk > 0.98:
            Y = Y * (0.98 / pk)
        RA.save(Y, f'{a.out}/bed.wav')
        assert float(np.abs(RA.load(f'{a.out}/bed.wav', 2)).max()) < 0.99, 'bed clips in the file'
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    k = min(len(V), len(B))
    s = RA.speech(words, k)
    trim = (RA.loud(V[:k][s]) - under) - RA.loud(B[:k][s])
    # five purposeful events for 21.7 s (guide 5-10 per 37.5 s): the cut to the replay is marked by a hit of the music bed, not by a whoosh
    E = [dict(id='hook_screen', type='SCREEN_IMPACT', t=m['hook_contact'], rel_db=-17, visual='hook: the guard screen hits the top defender of the 1-3-1'),
         dict(id='screen', type='SCREEN_IMPACT', t=m['contact'], rel_db=-15, visual='the guard screen hits the top defender ("defender")'),
         dict(id='freeze', type='DECISION_FREEZE', t=m['freeze'][0], rel_db=-16, visual='the picture stops on the decision of the middle, the free floor is lit'),
         dict(id='net', type='NET', t=m['net'], rel_db=-10, visual='the pull-up falls through the ring'),
         dict(id='ask', type='FINAL_REVEAL', sound='resolve_sting_final', t=round(m['replay_freeze'] + S.get('ask_after', 0.15), 3), rel_db=-12, visual='the question on screen (not spoken)')]
    json.dump({'version': S['id'], 'fps': SR.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 10, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1200:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', f'{trim:.2f}').stdout[-800:])
    json.dump({'moments': m, 'music_trim_db': round(trim, 2), 'music_under_voice_db': under, 'outro_lift_db': lift, 'loop_fade_db': fade, 'take_tail_db': round(tail, 1),
               'voice': 'ONE continuous Nathaniel take (never regenerated), played at tempo 0.9624, processed with voice-dynamics --preserve', 'track': json.load(open(f'{a.out}/music.report.json'))},
              open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
