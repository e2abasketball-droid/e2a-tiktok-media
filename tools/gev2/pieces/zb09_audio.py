#!/usr/bin/env python3
"""Sound of E2A ZONE BUSTERS 09 · CORNER HIGH-LOW vs 3-2 (zb09.py): ONE continuous Nathaniel take, whole (nothing cut, padded, moved or turned down;
voice-dynamics --preserve), an original ElevenLabs Music track of the house library (music/cinematic) at least 18 dB under the voice while he speaks, and a
few sounds of the E2A Sound Design Library on frames the film knows. No ball bounce, no shoes (owner rule 18 Nov 2026). The brief also asks for a low rim
and crowd: the E2A library has neither (only net_swish), so they are left out and the delivery says so.

    python3 tools/gev2/pieces/zb09_audio.py tools/gev2/pieces/stories/zb09-corner-high-low.json --voice take.wav --anim DIR --out DIR     # -> DIR/mix.wav, DIR/sound.report.json
    (story `voice_tempo`: the raw take is slowed with ffmpeg atempo first; the story `words` must carry the same `tempo`)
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
from gev2.pieces import shortroll as V1  # noqa: E402
from gev2.pieces import zb09 as Z  # noqa: E402
from gev2.pieces import reads_audio as RA  # noqa: E402
from gev2.pieces.tactical21 import clip_at  # noqa: E402

TRACK = 'music/cinematic/cine-06.mp3'          # original track of the house library (ElevenLabs Music), tension, 135 bpm


def moments(r):
    sh = lambda k: r.shots[r.at[k]]
    at = lambda k, p: round(r.t(k) + clip_at(sh(k)['time'], p), 3)

    def frozen(k):
        """first frame of the shot that stands still (on the curve of the renderer; the time tables are dense, so a key step says nothing)"""
        v = Z.speeds(sh(k)['time'], r.d(k))
        return round(r.t(k) + next(i for i, q in enumerate(v) if q < 0.03) / Z.FPS, 3)
    M, b = r.M, r.b
    return {'read_freeze': frozen('read'), 'feed': at('read', M['feed.release']), 'net': at('finish', b.make), 'replay': r.t('replay'),
            'replay_freeze': frozen('replay'), 'question': round(r.q_at + 0.04, 3), 'mark': round(r.q_at + r.S['end'].get('mark_after', 0.35), 3)}


def curve(S):
    """voice-dynamics lines: the hook and the read at full presence (story sound.presence), the rest a little under"""
    A = [line for _, line in json.load(open(os.path.join(ROOT, S['script'])))['lines']]
    out = []
    for i, block in enumerate(A):
        for s in [x.strip() + '.' for x in block.replace('?', '.').split('.') if x.strip()]:
            out.append([s, 1.0 if i in S.get('sound', {}).get('presence', (0, 4)) else 0.5, 'ABCDEFGH'[i]])
    return out


def windows(V, B, speech, w=3.0, hop=0.25, least=1.5):
    """(start, voice minus music in LU) of every w-second window with at least `least` s of speech, measured on its speech samples only"""
    out, n, t = [], len(V), 0.0
    while (t + w) * RA.SR <= n:
        i, j = int(t * RA.SR), int((t + w) * RA.SR)
        m = speech[i:j]
        if m.sum() >= least * RA.SR:
            out.append((t, RA.loud(V[i:j][m]) - RA.loud(B[i:j][m])))
        t += hop
    return out


def sentences(words):
    """(start, end) of every sentence of the take, in film seconds"""
    out, a = [], None
    for w in words:
        a = w['start'] if a is None else a
        if w['word'].strip().endswith(('.', '?', '!')):
            out.append((a, w['end'])); a = None
    return out + ([(a, words[-1]['end'])] if a is not None else [])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True, help='the take (any format ffmpeg reads), from 0 s of the film')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--under', type=float, default=None, help='dB of the music under the voice while he speaks (brief: at least 18)')
    ap.add_argument('--track', default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S, words = V1.load(a.story)
    r = Z.Reel(S, a.anim, words)
    r.edit()
    end = S['cut']['last'] / Z.FPS
    m = moments(r)
    under = a.under if a.under is not None else S.get('sound', {}).get('under', 18.0)
    src, tempo = a.voice, S.get('voice_tempo')
    told_tempo = json.load(open(os.path.join(os.path.dirname(os.path.abspath(a.story)), S['words']))).get('tempo')
    assert told_tempo == tempo, f'the story words are on the clock of tempo {told_tempo}, the story asks voice_tempo {tempo}'
    if tempo:                                                                           # the SAME take, slower (brief: 165-180 wpm): ffmpeg atempo (WSOLA) over the whole take
        src = f'{a.out}/take_tempo.wav'                                                 # keeps pitch and level (rubberband: -3 dB, +4 Hz median pitch, smeared consonants)
        RA.run('ffmpeg', '-v', 'error', '-y', '-i', a.voice, '-af', f'atempo={tempo}', '-ar', RA.SR, '-ac', 1, '-c:a', 'pcm_s24le', src)
    v = RA.load(src)
    tail = 20 * np.log10(float(np.sqrt(np.mean(v[-int(0.1 * RA.SR):] ** 2))) + 1e-9)
    assert len(v) / RA.SR < end - 1.0, 'the take is longer than the film'
    RA.save(v, f'{a.out}/take.wav')
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    RA.voice(f'{a.out}/take.wav', a.out, told, {'curve': curve(S)}, end)                 # the whole take from 0 s, no cut, no gap
    track = os.path.join(ROOT, a.track or S.get('sound', {}).get('track', TRACK))
    hits = [m['read_freeze'], m['feed'], m['net'], m['replay']]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits),
           '--end-card', m['question'], '--match', track, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json')
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    k = min(len(V), len(B))
    s = RA.speech(words, k)
    trim = (RA.loud(V[:k][s]) - under) - RA.loud(B[:k][s])                              # measured while he speaks: the music stays `under` dB below the voice
    lift = S.get('sound', {}).get('after_voice_db', 10.0)                                # once the last word is said the replay has only the music: it comes up
    # the brief's "music at least 18 dB under the voice" holds SENTENCE BY SENTENCE, not only on average (cine-06 builds: the last two sentences were 17.0/17.1 dB
    # on an 18.0 average): the bed comes down until the worst sentence is `sentence_min` dB under; the lift after the last word stays the story's (the replay keeps
    # its contrast with the voiced part: unclipped, the lifted bed is ~1 dB louder than the clipped one was)
    spans = sentences(words)
    gap = [RA.loud(V[int(x * RA.SR):int(y * RA.SR)]) - RA.loud(B[int(x * RA.SR):int(y * RA.SR)]) for x, y in spans]   # voice over the untrimmed bed, per sentence
    wgap = windows(V[:k], B[:k], s)                                                      # and in every 3 s window (EBU short-term length), on the speech samples only
    so = S.get('sound', {})
    ride = max(0.0, so.get('sentence_min', 18.5) - (min(gap) - trim), so.get('window_min', 18.5) - (min(g for _, g in wgap) - trim) if wgap and 'window_min' in so else 0.0)
    trim -= ride
    # the trim goes INTO the bed before it is saved (24-bit): lifted first and trimmed in the mixer, the replay music was clipped on disk (67,291 samples, invisible to the gate)
    B = B * np.float32(10 ** (trim / 20))
    if lift:
        t0, r = words[-1]['end'] + 0.12, S.get('sound', {}).get('after_voice_ramp', 0.7)
        u = np.clip((np.arange(len(B)) / RA.SR - t0) / r, 0, 1)
        B = B * (10 ** (lift / 20 * u * u * (3 - 2 * u)))[:, None].astype(np.float32)
        assert not s[int(t0 * RA.SR):].any(), 'the music would come up under a word'
    assert float(np.abs(B).max()) < 0.99, f'the bed would clip on disk (peak {float(np.abs(B).max()):.3f})'
    RA.save(B, f'{a.out}/bed.wav')
    under_s = [round(g - trim, 1) for g in gap]
    under_w = round(min(g for _, g in wgap) - trim, 1) if wgap else None
    E = [dict(id='read_freeze', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['read_freeze'], rel_db=-17, visual='the picture stops as the low man runs out: his way ahead, the floor he leaves lit'),
         dict(id='feed', type='SPACE_REVEAL', t=m['feed'], rel_db=-17, visual='the bounce pass leaves the hands behind the low man (FEED THE POST)'),
         dict(id='net', type='NET', t=m['net'], rel_db=-10, visual='the lay-up off the glass falls through the ring'),
         dict(id='replay', type='SECOND_READ', t=m['replay'], rel_db=-18, visual='cut to the REPLAY from above'),
         dict(id='replay_freeze', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['replay_freeze'], rel_db=-18, visual='the decision frame: the short dashed shot line if X5 stays'),
         dict(id='question', type='FINAL_REVEAL', sound='resolve_sting_final', t=m['question'], rel_db=-12, visual='SHOOT IT OR BOUNCE IT INSIDE? (not voiced)')]
    for e in E:                                                                          # story sound.rel {event id: rel_db}: levels an effect needs to be heard (clearest 1/3-octave band, loudest 80 ms)
        e['rel_db'] = float(so.get('rel', {}).get(e['id'], e['rel_db']))
    json.dump({'version': S['id'], 'fps': Z.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 10, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1200:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', '0').stdout[-800:])
    json.dump({'moments': m, 'voice_tempo': tempo, 'music_trim_db': round(trim, 2), 'music_under_voice_db': under, 'sentence_ride_db': round(ride, 2), 'music_under_voice_by_sentence_db': under_s, 'music_under_voice_worst_3s_window_db': under_w, 'music_after_voice_db': round(lift, 2), 'take_tail_db': round(tail, 1),
               'voice': 'one continuous Nathaniel take, whole' + (f', slowed with ffmpeg atempo={tempo}' if tempo else '') + ', processed with voice-dynamics --preserve', 'not_in_library': ['rim', 'crowd'], 'excluded_by_owner_rule': ['ball bounce', 'sneakers'],
               'track': json.load(open(f'{a.out}/music.report.json'))},
              open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
