#!/usr/bin/env python3
"""Sound of the Kansas High-Low reel (kansas.py, E2A-ZB-02-Kansas-High-Low): ONE continuous Nathaniel take, never regenerated.
The take was read at ~205 wpm; the brief asks for 165-180, so the WHOLE take is slowed once with ffmpeg atempo (WSOLA: same pitch, pauses
scale with it, nothing cut, padded or moved), then the silence before the first word is trimmed so "Want" lands inside the first 0.12 s.
The word times of the story (stories/zb02-kansas.words.json) are the real Scribe STT of the take mapped through the same tempo and trim.
Then voice-dynamics --preserve, an original ElevenLabs Music track (music/cinematic) under it, and a few purposeful sounds from the E2A
library on frames the film knows. No ball bounce, no shoes, no crowd (owner rule 18 Nov 2026).

    python3 tools/gev2/pieces/kansas_audio.py tools/gev2/pieces/stories/zb02-kansas.json --take template/public/zb02/take-nathaniel.mp3 --anim DIR --out DIR
    then: python3 tools/audio/e2a_audio_gate.py --events DIR/sfx/events.resolved.json --music DIR/bed.wav --mix DIR/mix.wav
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
from gev2.pieces import shortroll as SR  # noqa: E402
from gev2.pieces import kansas as KZ  # noqa: E402
from gev2.pieces import reads_audio as RA  # noqa: E402

TRACK = 'music/cinematic/cine-05.mp3'          # original ElevenLabs Music track of the library (music/cinematic)


def film_take(src, tempo, trim, out):
    """the take on the film clock: atempo over the whole take, then the silence before the first word trimmed"""
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-af', f'atempo={tempo}', '-ac', '1', '-ar', str(RA.SR), '-f', 'f32le', '-'], check=True, capture_output=True).stdout
    v = np.frombuffer(b, np.float32).reshape(-1, 1).copy()
    n = int(round(trim * RA.SR))
    head = 20 * np.log10(float(np.sqrt(np.mean(v[:n] ** 2))) + 1e-9) if n else -120.0
    assert head < -45, f'the trimmed head is not silence: {head:.1f} dB'
    v = v[n:]
    f = int(0.004 * RA.SR)
    v[:f] *= np.linspace(0, 1, f, dtype=np.float32)[:, None]
    RA.save(v, out)
    return round(len(v) / RA.SR, 3), round(head, 1)


def moments(r):
    M, b = r.M, r.b
    rep = r.t('replay')
    q0 = rep + r.replay_run + r.S.get('question_delay', 0.25)
    return {'formation': r.t('setup'), 'freeze': round(r.F0, 3), 'seal': round(r.say('Four'), 3), 'lob': round(r.film('seal', M['lob.release']), 3),
            'net': round(r.film('seal', b.make), 3), 'replay': round(rep, 3), 'jumper': round(rep + r.replay_run + 0.1, 3), 'question': round(q0, 3),
            'mark': round(q0 + r.S['end'].get('mark_after_question', 0.35), 3)}


def curve(S):
    """voice-dynamics lines: the hook, the middle defender stepping up and the payoff at full presence, the rest a little under"""
    A = [line for _, line in json.load(open(os.path.join(ROOT, S['script'])))['lines']]
    out = []
    for i, block in enumerate(A):
        for s in [x.strip() + '.' for x in block.replace('?', '.').split('.') if x.strip()]:
            out.append([s, 1.0 if i in S.get('sound', {}).get('presence', (0, 3, 5)) else 0.5, 'ABCDEFGH'[i]])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--take', required=True, help='the original take (mp3) exactly as ElevenLabs returned it')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--under', type=float, default=None, help='dB of the music under the voice while somebody speaks (brief: at least 18)')
    ap.add_argument('--track', default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S, words = SR.load(a.story)
    W = json.load(open(os.path.join(os.path.dirname(os.path.abspath(a.story)), S['words'])))
    tempo, trim = W['tempo'], W['trim']
    r = KZ.Reel(S, a.anim, words)
    r.edit()
    end = S['cut']['last'] / SR.FPS
    m = moments(r)
    under = a.under if a.under is not None else S.get('sound', {}).get('under', 19.0)
    dur, head = film_take(a.take, tempo, trim, f'{a.out}/take_film.wav')
    assert dur < end, (dur, end)
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    RA.voice(f'{a.out}/take_film.wav', a.out, told, {'curve': curve(S)}, end)      # continuous: no cut, no gap
    track = os.path.join(ROOT, a.track or S.get('sound', {}).get('track', TRACK))
    hits = [m['freeze'], m['net'], m['replay']]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits), '--end-card', round(end - 1.2, 2),
           '--match', track, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json')
    B = RA.load(f'{a.out}/bed.wav', 2)
    swell = S.get('sound', {}).get('swell', 6.0)                          # no voice after "layup": the music comes up for the replay and the question (never under speech)
    if swell:
        t0 = words[-1]['end'] + 0.1
        g = np.ones(len(B), np.float32)
        i0, i1 = int(t0 * RA.SR), int((t0 + 0.6) * RA.SR)
        g[i0:i1] = 10 ** (swell / 20 * np.linspace(0, 1, i1 - i0, dtype=np.float32))
        g[i1:] = 10 ** (swell / 20)
        B = B * g[:, None]
        B *= min(1.0, 0.9 / float(np.abs(B).max()))                      # headroom for the 24-bit file; the trim below puts the music back 'under' dB under the voice
        RA.save(B, f'{a.out}/bed.wav')
    V = RA.load(f'{a.out}/voice.wav', 2)
    k = min(len(V), len(B))
    s = RA.speech(words, k)
    trim_db = (RA.loud(V[:k][s]) - under) - RA.loud(B[:k][s])
    E = [dict(id='formation', type='FORMATION_REVEAL', t=m['formation'], rel_db=-19, visual='cut from the hook to the high formation shot: the 2-3 drawn faintly'),
         dict(id='freeze', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['freeze'], rel_db=-16, visual='"Look at the middle defender stepping up": the picture stops on X5 at the elbow'),
         dict(id='seal', type='SPACE_REVEAL', t=m['seal'], rel_db=-17, visual='"Four already has inside position": SEAL, free floor behind X5'),
         dict(id='net', type='NET', t=m['net'], rel_db=-10, visual='the lay-up off the glass falls through the ring'),
         dict(id='replay', type='SECOND_READ', t=m['replay'], rel_db=-18, visual='cut to the overhead REPLAY of the decision'),
         dict(id='mark', type='FINAL_REVEAL', sound='resolve_sting_final', t=m['mark'], rel_db=-12, visual='the question on screen, the small E2A mark')]
    json.dump({'version': S['id'], 'fps': SR.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 8, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1200:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', f'{trim_db:.2f}').stdout[-800:])
    json.dump({'moments': m, 'music_trim_db': round(trim_db, 2), 'music_under_voice_db': under, 'music_swell_after_voice_db': swell, 'tempo': tempo, 'trim_s': trim, 'trim_level_db': head, 'voice_s': dur,
               'voice': f'one continuous Nathaniel take, atempo {tempo} over the whole take, {trim} s of silence trimmed at the head, voice-dynamics --preserve', 'track': json.load(open(f'{a.out}/music.report.json'))},
              open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
