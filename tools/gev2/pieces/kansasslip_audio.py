#!/usr/bin/env python3
"""Sound of E2A Zone Busters 06, Kansas Slip (kansasslip.py): ONE continuous Nathaniel take (processed with voice-dynamics --preserve: never padded, moved or turned down; only the 0.05 s of
silence before the first breath is left out, so that the first word starts at 0.11 s), a licensed library track at least 18 dB under the voice, five sounds from the E2A library on frames
the film knows. No ball bounce, no shoes, no crowd (owner rule 18 Nov 2026; the brief's bounce and sneaker sounds are left out on purpose).

    python3 tools/gev2/pieces/kansasslip_audio.py tools/gev2/pieces/stories/kansas-slip.json --voice template/public/kansasslip/take-nathaniel.mp3 --anim DIR --out DIR   # -> DIR/mix.wav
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
from gev2.pieces import kansasslip as KS  # noqa: E402
from gev2.pieces import reads_audio as RA  # noqa: E402
from gev2.pieces import shortroll as SR  # noqa: E402


def moments(r):
    M, b = r.M, r.b
    rk = r.replay_K
    return {'screen': round(r.film('pin', M['contact.pin']), 3),                       # 5's screen hits the middle man on "screens"
            'decision': round(r.dec_film, 3),                                           # the picture stops on X4's choice
            'net': round(r.film('slip', b.make), 3),                                    # the lay-up falls on "give up the layup"
            'replay': round(r.t('replay'), 3),
            'other_read': round(r.t('replay') + rk[2][0], 3),                           # the replay stops: ONE dashed line 4 -> 2 on "corner"
            'question': r.q_time[0], 'rewind': round(r.t('back'), 3), 'end': round(r.t('last'), 3)}


def sentences(words):
    """the take's sentences as word lists (a sentence ends on . ? !)"""
    out, cur = [], []
    for w in words:
        cur.append(w)
        if w['word'].rstrip().endswith(('.', '?', '!')):
            out.append(cur)
            cur = []
    return out + ([cur] if cur else [])


def ride(V, B, words, speech, trim, R):
    """opt-in story sound.ride {min, ramp, pad}: the brief wants the music >= 18 dB under the voice in EVERY sentence, not only on
    average (the bed's hits on the decision / the make / the question lift it under the last sentences). Each sentence that sits less
    than `min` dB over the trimmed bed gets its own dip (flat from start-pad to end+pad, `ramp` s ramps; the deepest dip wins where
    two meet, so gaps are not pushed down twice); a few passes because a dip spills into its neighbours. Returns the bed and the dips."""
    k, SR_ = min(len(V), len(B)), RA.SR
    lo, ramp, pad = R.get('min', 19.0), R.get('ramp', 0.25), R.get('pad', 0.1)
    t = np.arange(len(B)) / SR_
    S_ = sentences(words)
    W = [np.clip(np.minimum((t - (c[0]['start'] - pad - ramp)) / ramp, ((c[-1]['end'] + pad + ramp) - t) / ramp), 0, 1) for c in S_]
    M = []
    for c in S_:
        m = np.zeros(k, bool)
        m[int(c[0]['start'] * SR_):int(c[-1]['end'] * SR_)] = True
        M.append(m & speech)
    D = np.zeros(len(S_))
    for _ in range(6):
        gdb = np.min([-d * w for d, w in zip(D, W)] + [np.zeros(len(B))], axis=0)
        Bt = B * (10 ** ((gdb + trim) / 20))[:, None].astype(np.float32)
        r = np.array([RA.loud(V[:k][m]) - RA.loud(Bt[:k][m]) for m in M])
        if (r >= lo - 0.05).all():
            break
        D += np.maximum(0, lo - r)
    return (B * (10 ** (gdb / 20))[:, None]).astype(np.float32), [round(float(d), 2) for d in D], [round(float(x), 1) for x in r]


def curve(S):
    """voice-dynamics lines: the hook and the read at full presence, the middle a little under"""
    A = [line for _, line in json.load(open(os.path.join(ROOT, S['script'])))['lines']]
    keep = S.get('sound', {}).get('presence', (0, 4, 5))
    out = []
    for i, block in enumerate(A):
        for s in [x.strip() + '.' for x in block.replace('?', '.').split('.') if x.strip()]:
            out.append([s, 1.0 if i in keep else 0.5, 'ABCDEFGH'[i]])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True, help='the raw take as generated (mp3 or wav)')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--under', type=float, default=None, help='dB of the music under the voice while somebody speaks (brief: at least 18)')
    ap.add_argument('--track', default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S, words = SR.load(a.story)
    lead = json.load(open(os.path.join(os.path.dirname(os.path.abspath(a.story)), S['words']))).get('lead_trim_s', 0.0)
    r = KS.Reel(S, a.anim, words)
    r.edit()
    end = r.cut['last'] / KS.FPS
    m = moments(r)
    under = a.under if a.under is not None else S.get('sound', {}).get('under', 19.0)
    assert under >= 18, 'brief: the music stays at least 18 dB under the voice'
    v = RA.load(os.path.join(ROOT, a.voice) if not os.path.isabs(a.voice) else a.voice)
    n0 = int(round(lead * RA.SR))
    head = 20 * np.log10(float(np.sqrt(np.mean(v[:max(1, n0)] ** 2))) + 1e-9)
    assert head < -45, f'the part left out before the first word is not silence: {head:.1f} dB'
    v = v[n0:].copy()
    assert len(v) / RA.SR <= end, 'the take is longer than the film'
    RA.save(v, f'{a.out}/take.wav')                                                     # the whole take, continuous (the words file has the same 0.05 s taken out)
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    RA.voice(f'{a.out}/take.wav', a.out, told, {'curve': curve(S)}, end)
    track = os.path.join(ROOT, a.track or S.get('sound', {}).get('track', 'music/cinematic/cine-05.mp3'))
    hits = [m['decision'], m['net'], m['replay'], m['question']]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits),
           '--end-card', round(end - 1.2, 2), '--match', track, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json')
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    snd = S.get('sound', {})
    k = min(len(V), len(B))
    s = RA.speech(words, k)
    trim = (RA.loud(V[:k][s]) - under) - RA.loud(B[:k][s])                              # on the bed as built (the outro lift starts after the last word)
    raw_peak = float(np.abs(B).max())
    # the trim goes INTO the bed file (mixed at 0 dB): the bed comes at full level, and the outro lift on top of it clipped at 1.0
    # when the file was written as 24-bit PCM (1 Jan 2027: 34k clipped samples under the question card)
    B = (B * np.float32(10 ** (trim / 20))).astype(np.float32)
    lift, fade = snd.get('outro_lift_db', 0.0), snd.get('loop_fade_db', 0.0)
    if lift or fade:                                                                    # after the last word the music carries the question, then it lets the loop start softly
        t = np.arange(len(B)) / RA.SR
        last = words[-1]['end']
        up = np.clip((t - (last + 0.15)) / 0.5, 0, 1)
        down = np.clip((t - m['rewind']) / (end - m['rewind']), 0, 1)
        g = 10 ** ((lift * (up - up * down) + fade * down) / 20)
        B = (B * g[:, None].astype(np.float32)).astype(np.float32)
    rode = None
    if snd.get('ride'):                                                                 # opt-in: >= min dB under the voice in every sentence
        B, dips, per = ride(V, B, words, s, 0.0, snd['ride'])
        rode = {'min_db': snd['ride'].get('min', 19.0), 'dips_db': dips, 'sentence_db': per}
        print('ride', rode)
    peak = float(np.abs(B).max())
    assert peak < 0.99, f'music bed would clip when written: peak {peak:.3f}'
    RA.save(B, f'{a.out}/bed.wav')
    print(f'bed: trim {trim:.2f} dB into the file, raw peak {raw_peak:.3f}, written peak {peak:.3f}')
    E = [dict(id='screen', type='SCREEN_IMPACT', t=m['screen'], rel_db=-15, visual='5 screens the middle defender: the bodies meet, the picture stops on the hit'),
         dict(id='decision', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['decision'], rel_db=-17, visual='the play stops on the choice of the low defender: 4 with the ball, free floor drawn round him'),
         dict(id='net', type='NET', t=m['net'], rel_db=-10, visual='the lay-up falls through the ring'),
         dict(id='other_read', type='SPACE_REVEAL', t=m['other_read'], rel_db=-17, visual='the replay stops on the choice: one dashed line 4 to the open corner is drawn'),
         dict(id='rewind', type='SECOND_READ', t=m['rewind'], rel_db=-19, visual='time runs back and the camera flies to the first picture (loop)')]
    json.dump({'version': S['id'], 'fps': KS.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 10, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1200:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2',
                 '--music-db', '0').stdout[-800:])
    json.dump({'moments': m, 'music_trim_db': round(trim, 2), 'music_trim_in_file': True, 'bed_peak': round(peak, 3), 'music_under_voice_db': under, 'outro_lift_db': lift, 'loop_fade_db': fade, 'lead_trim_s': lead, 'lead_level_db': round(head, 1), 'ride': rode,
               'voice': 'one continuous Nathaniel take (352 cr, never regenerated), processed with voice-dynamics --preserve', 'track': json.load(open(f'{a.out}/music.report.json'))},
              open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
