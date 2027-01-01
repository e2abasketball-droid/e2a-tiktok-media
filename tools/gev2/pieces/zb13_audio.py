#!/usr/bin/env python3
"""Sound of E2A-ZB-13-Slide (zb13.py): ONE continuous Nathaniel take (205 wpm as spoken: slowed once to 178 wpm with a formant-preserving time stretch, the brief
asks 165-180; its lead trimmed (story `voice_lead`) in the quiet dip just before the voicing of "One", so the voice starts in the first frame and "One" (real STT) at 0.12 s; processed with voice-dynamics --preserve: never padded, moved or cut inside), a licensed track at least 18 dB under the voice (brief),
five sounds from the E2A library on frames the film knows (the cut to the formation and the dashed 3 -> 1 line stay silent: the
voice carries the first, the replay whoosh 0.2 s earlier the second; 5 events in 21 s = the density guide of rule 12). No ball bounce, no shoes, no crowd (owner rule 18 Nov 2026; the brief's bounce/sneaker/crowd SFX are
left out on purpose); the net only because the library has it.

    python3 tools/gev2/pieces/zb13_audio.py tools/gev2/pieces/stories/zb13-slide.json --voice take-178.wav --anim DIR --plays DIR --out DIR     # -> DIR/mix.wav, DIR/sound.report.json
    then: python3 tools/audio/e2a_audio_gate.py --events DIR/events.resolved.json --music DIR/bed.wav --mix DIR/mix.wav

take-178.wav (committed as template/public/zb13slide/take-178.flac) = ffmpeg -i take-nathaniel.mp3 -af "aresample=48000,atempo=0.865" -c:a pcm_s24le
(WSOLA, as ZB-09 measured: level and pitch of the raw take kept; a rubberband stretch of this take lost 2.1 LU and 2.9 dB of peaks and read +2 % higher.
Same tempo, so the words file did not move: the two stretches line up within 10 ms over the whole take; the atempo take is trimmed at 0.086 s
instead of 0.108 s so no voicing is cut, which puts the heard voice 0.017 s (half a frame) after the words file that clocks the edit.)
The unvoiced end (replay + question, 5.6 s) lifts the bed (story sound.outro_lift_db, smoothstep 0.6 s from the last word + 0.12 s) so it does not read as dead air
(ZB-06 / ZB-09 finding); the music stays `under` dB below the voice wherever somebody speaks.
The bed is trimmed to its mix level BEFORE the ride and the lift and saved once (peak asserted < 0.99, mixer --music-db 0): ridden or lifted at the
full level of tactical-music-bed.py, its crests over 1.0 were hard-clipped in the 24-bit file under the replay and the question (ZB-06 / ZB-03 finding).
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools')]
from gev2.pieces import reads as RD  # noqa: E402
from gev2.pieces import reads_audio as RA  # noqa: E402
from gev2.pieces import shortroll as SR  # noqa: E402
from gev2.pieces import zb13 as Z  # noqa: E402
from gev2.pieces.tactical21 import clip_at  # noqa: E402



def moments(r):
    sh = lambda k: r.shots[r.at[k]]
    at = lambda k, p: round(r.t(k) + clip_at(sh(k)['time'], p), 3)
    M, b = r.M, r.b
    return {'formation': r.t('formation'), 'freeze': r.t('read'), 'pass': at('finish', M['feed.release']), 'net': at('finish', b.make),
            'replay': r.t('replay'), 'other_read': round(r.replay_hold[0] + 0.02, 3), 'ask': round(r.t('ask') + 0.02, 3)}


def sentences(words):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if w['word'].rstrip().endswith(('.', '?', '!')) or w is words[-1]:
            out.append(cur)
            cur = []
    return out


def curve(S):
    """voice-dynamics lines: the hook and the read at full presence, the rest a little under"""
    A = [line for _, line in json.load(open(os.path.join(ROOT, S['script'])))['lines']]
    pres = S.get('sound', {}).get('presence', (0, 3))
    return [[x.strip() + ('.' if not x.strip().endswith('.') else ''), 1.0 if i in pres else 0.5, 'ABCDEFGH'[i]] for i, x in enumerate(A)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True, help='the stretched take (wav)')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--plays')
    ap.add_argument('--out', required=True)
    ap.add_argument('--under', type=float, default=None, help='dB of the music under the voice while somebody speaks (brief: >= 18)')
    ap.add_argument('--track', default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    RD.FIRST = a.plays
    S, words = SR.load(a.story)
    r = Z.Reel(S, a.anim, words)
    r.edit()
    end = S['cut']['last'] / SR.FPS
    m = moments(r)
    under = a.under if a.under is not None else S.get('sound', {}).get('under', 18.5)
    LEAD = S.get('voice_lead', 0.10)                                   # seconds of the stretched take left out before the film starts
    v = RA.load(a.voice)
    i0 = int(round(LEAD * RA.SR))
    lead_db = 20 * np.log10(float(np.sqrt(np.mean(v[:i0] ** 2))) + 1e-9)
    w10 = int(0.01 * RA.SR)
    lead_peak = max(20 * np.log10(float(np.sqrt(np.mean(v[j:j + w10] ** 2))) + 1e-9) for j in range(0, i0 - w10 + 1, w10))
    assert lead_peak < -38, f'the trimmed lead holds more than the breath before "One": a 10 ms frame at {lead_peak:.1f} dB'   # speech frames sit at -15..-25 dB
    v = v[i0:].copy()
    f = int(0.005 * RA.SR)
    v[:f] *= np.linspace(0, 1, f, dtype=np.float32)[:, None]
    RA.save(v, f'{a.out}/take_master.wav')
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    RA.voice(f'{a.out}/take_master.wav', a.out, told, {'curve': curve(S)}, end)          # continuous: no cut inside the take, no gap
    track = os.path.join(ROOT, a.track or S.get('sound', {}).get('track', 'music/cinematic/cine-06.mp3'))
    hits = [m['freeze'], m['net'], m['replay']]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits),
           '--end-card', round(end - 1.2, 2), '--match', track, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json')
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    k = min(len(V), len(B))
    s = RA.speech(words, k)
    trim = (RA.loud(V[:k][s]) - under) - RA.loud(B[:k][s])
    B = (B * 10 ** (trim / 20)).astype(np.float32)                    # the bed at its MIX level from here on: tactical-music-bed.py hands it back at full level with
    rides = []                                                        # crests over 1.0, and a ride/lift saved as 24-bit PCM before the mixer's trim hard-clipped them (ZB-06 finding; 32k samples here)
    if S.get('sound', {}).get('ride', True):                           # the brief's 18 dB holds in EVERY sentence, not only on average: the track builds towards
        Bt, db = B[:k], np.zeros(len(B))                                # its end, so the last sentences get the bed ridden down by what they lack
        for ws in sentences(words):
            a0, b0 = ws[0]['start'], ws[-1]['end']
            seg = slice(int(a0 * RA.SR), int(b0 * RA.SR))
            d = RA.loud(V[seg]) - RA.loud(Bt[seg])
            if d < under:
                j = slice(int(max(0, a0 - 0.3) * RA.SR), int((b0 + 0.3) * RA.SR))
                db[j] = np.minimum(db[j], d - under)
                rides.append([round(a0, 2), round(b0, 2), round(d - under, 2)])
        box = int(0.3 * RA.SR)                                           # 0.3 s smoothstep-like fader move (box filter of the dB curve): full depth from 0.15 s before the sentence
        c = np.concatenate([[0.0], np.cumsum(np.pad(db, (box // 2, box - box // 2), mode='edge'))])
        db = (c[box:] - c[:-box])[:len(B)] / box
        B *= (10 ** (db / 20)).astype(np.float32)[:, None]
    lift = S.get('sound', {}).get('outro_lift_db', 0.0)
    if lift:                                                           # the unvoiced end: replay + question
        t0 = max(w['end'] for w in words) + 0.12
        t = np.arange(len(B)) / RA.SR
        u = np.clip((t - t0) / 0.6, 0, 1)
        B *= (10 ** (lift * (u * u * (3 - 2 * u)) / 20)).astype(np.float32)[:, None]
        assert not s[np.arange(k) / RA.SR >= t0].any(), 'the lift would reach speech'
    peak = float(np.abs(B).max())
    assert peak < 0.99, f'bed peak {peak:.3f}: it would clip on disk'
    RA.save(B, f'{a.out}/bed.wav')                                     # at mix level: the mixer gets --music-db 0 and the audio gate sees the bed as it is heard (ZB-10)
    rel = S.get('sound', {}).get('rel', {})                             # story sound.rel {event id: rel_db}: an effect measured as masked in its clearest band gets raised
    E = [dict(id='freeze', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['freeze'], rel_db=-16, visual='the picture stops on the runner\'s decision: WAIT'),
         dict(id='pass', type='SPACE_REVEAL', t=m['pass'], rel_db=-18, visual='the quick pass leaves the corner over the runner'),
         dict(id='net', type='NET', t=m['net'], rel_db=-10, visual='the bank layup falls through the ring'),
         dict(id='replay', type='SECOND_READ', t=m['replay'], rel_db=-19, visual='cut to the REPLAY from above'),
         dict(id='ask', type='FINAL_REVEAL', t=m['ask'], rel_db=-13, visual='the question appears over the runner\'s first step')]
    for ev in E:
        ev['rel_db'] = rel.get(ev['id'], ev['rel_db'])
    json.dump({'version': S['id'], 'fps': SR.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 10, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1400:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2',
                 '--music-db', '0').stdout[-900:])
    json.dump({'moments': m, 'music_trim_db': round(trim, 2), 'music_under_voice_db': under, 'voice_lead_trimmed_s': LEAD, 'voice_lead_level_db': round(lead_db, 1), 'voice_lead_peak_10ms_db': round(lead_peak, 1),
               'outro_lift_db': lift, 'bed_rides_db': rides, 'bed_file': 'at mix level (trim folded in before the ride and the lift)', 'bed_peak': round(peak, 3), 'voice_vs_words_file_s': round(0.108 - 0.005 - LEAD, 3),
               'voice': f"one continuous Nathaniel take (eleven_v4), time-stretched once (ffmpeg atempo {S.get('voice_tempo')}, WSOLA), processed with voice-dynamics --preserve",
               'track': json.load(open(f'{a.out}/music.report.json'))}, open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
