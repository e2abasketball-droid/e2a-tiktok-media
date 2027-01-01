#!/usr/bin/env python3
"""Sound of E2A Zone Busters 16, Skip Pass vs 1-3-1 (skippass.py): ONE continuous Nathaniel take from the first frame (processed with voice-dynamics
--preserve: never padded inside, moved or turned down), a licensed library track at least 18 dB under the voice (it comes up after the last word,
story sound.lift_after_voice), five events of the E2A Sound Design Library on moments the film knows (the net = the brief's "aro").
OPT-IN court layer (story sound.court = its level in dB against the voice, null = off; the delivered reel has it OFF, like the rest of the Zone
Busters series and the E2A Sound Design Standard, which keeps crowd and sneakers out of new reels): a discreet crowd that dips under the analysis,
the ball into the hands on the catches, two sneaker plants, the house getting up on the make (the E2A library's 11_court files, ElevenLabs sound
effects made for E2A, licence in library.json). NO ball bounce ever: the owner's standing rule (18 Nov 2026, kept on 29 Dec) wins over the brief.

    python3 tools/gev2/pieces/skippass_audio.py tools/gev2/pieces/stories/zb16-skip-pass.json --anim DIR --out DIR      # -> DIR/mix.wav, DIR/sound.report.json
    then: python3 tools/audio/e2a_audio_gate.py --events DIR/sfx/events.resolved.json --music DIR/music_in_mix.wav --mix DIR/mix.wav
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools'), HERE]
from gev2.pieces import shortroll as V1  # noqa: E402
from gev2.pieces import reads_audio as RA  # noqa: E402
from gev2.pieces.tactical21 import clip_at  # noqa: E402
from skippass import Reel  # noqa: E402

TRACK = 'music/cinematic/cine-09.mp3'          # licensed library track (ElevenLabs Music, E2A account: docs/e2a-video-memory/07-music-audio.md)
COURT = os.path.join(ROOT, 'template', 'public', 'sfx', 'e2a', '11_court')
SR = RA.SR


def db(x):
    return 10 ** (x / 20)


def moments(r):
    """film seconds of what the sound follows"""
    M, b = r.M, r.b
    sh = lambda k: r.shots[r.at[k]]['time']
    at = lambda k, p: round(r.t(k) + clip_at(sh(k), p), 3)
    read, rep = r.t('read'), r.t('replay')
    return {'hook_catch': at('hook', M['skip.catch']), 'hook_close': at('hook', M['skip.catch'] + 0.35), 'read': read,
            'p12_catch': at('read', M['p12.catch']), 'p23_catch': at('read', M['p23.catch']), 'cut4': at('read', M['cut4.start']),
            'freeze': round(read + r.f0, 3), 'room': round(read + r.f0 + 0.05, 3), 'resume': round(read + r.f1, 3), 'skip': round(read + r.rel, 3),
            'finish': r.t('finish'), 'catch': at('finish', M['skip.catch']), 'close': at('finish', M['three.release'] - 0.25), 'shot': at('finish', M['three.release']),
            'net': at('finish', b.make), 'replay': rep, 'alt0': round(rep + r.alt[0], 3), 'alt1': round(rep + r.alt[1], 3), 'end': round(r.S['cut']['last'] / V1.FPS, 3)}


def curve(S):
    """voice-dynamics lines (one per sentence of the script): the hook and the read at full presence, the rest a little under"""
    L = [line for _, line in json.load(open(os.path.join(ROOT, S['script'])))['lines']]
    out = []
    for i, block in enumerate(L):
        for s in [x.strip() + '.' for x in block.replace('?', '.').split('.') if x.strip()]:
            out.append([s, 1.0 if i in S.get('sound', {}).get('presence', (0, 4, 5)) else 0.6, 'ABCDEFGH'[i]])
    return out


def place(bed, clip, t, gain_db, fade_in=0.0, fade_out=0.0):
    x = clip.copy() * db(gain_db)
    if fade_in:
        n = min(len(x), int(fade_in * SR))
        x[:n] *= np.linspace(0, 1, n)[:, None]
    if fade_out:
        n = min(len(x), int(fade_out * SR))
        x[-n:] *= np.linspace(1, 0, n)[:, None]
    i = int(round(t * SR))
    if i >= len(bed):
        return
    j = min(len(bed), i + len(x))
    bed[i:j] += x[:j - i]


def court_layer(m, end, out):
    """the game world, low: crowd loop (dips under the analysis and the replay, rises with the make; no fade to silence at the end, the reel loops),
    the ball into the hands on the catches, two sneaker plants (the cut behind the zone, the point's close-out), the net + the house on the make"""
    n = int(round(end * SR))
    L = np.zeros((n, 2), np.float32)
    amb = RA.load(f'{COURT}/crowd_ambience.flac', 2)
    a, b = amb[:int(7.9 * SR)], amb[int(9.8 * SR):]                # two shouts at 8.1 / 9.5 s are left out (they read as a hit; isportcoach_social_audio.py)
    k = int(0.4 * SR)
    a[-k:] *= np.linspace(1, 0, k)[:, None]
    b[:k] *= np.linspace(0, 1, k)[:, None]
    loop = np.concatenate([a[:-k], a[-k:] + b[:k], b[k:]])
    while len(loop) < n:
        loop = np.concatenate([loop, loop])
    keys = [(0, -1), (m['read'] - 0.05, -1), (m['read'] + 0.5, -7), (m['finish'] - 0.3, -7), (m['finish'] + 0.2, -2), (m['net'] - 0.1, -2), (m['net'] + 1.2, 1),
            (m['replay'] - 0.1, 0), (m['replay'] + 0.6, -8), (end - 1.0, -8), (end, -3)]           # ends where the hook starts (-1): the loop has no hole
    ks = sorted(keys)
    t = np.arange(n) / SR
    L += loop[:n] * db(np.interp(t, [q[0] for q in ks], [q[1] for q in ks]))[:, None]
    f = int(0.02 * SR)
    L[:f] *= np.linspace(0, 1, f)[:, None]
    L[-f:] *= np.linspace(1, 0, f)[:, None]
    cheer, catch, squeak = (RA.load(f'{COURT}/{x}.flac', 2) for x in ('crowd_cheer', 'ball_catch', 'sneaker_squeak'))
    place(L, cheer, m['net'] - 0.12, 0, fade_in=0.05, fade_out=0.8)
    for t_, g in ((m['hook_catch'], 6), (m['p12_catch'], 2), (m['p23_catch'], 2), (m['catch'], 6)):
        place(L, catch, t_ - 0.02, g)
    for t_, g in ((m['cut4'] + 0.05, 4), (m['close'], 6)):
        place(L, squeak, t_, g, fade_out=0.3)
    RA.save(L, f'{out}/court.wav')
    return L


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--voice', default=None, help='the raw take (default: the story sound.voice), from 0 s of the film')
    ap.add_argument('--under', type=float, default=None, help='dB of the music under the voice while somebody speaks (brief: at least 18)')
    ap.add_argument('--court', type=float, default=None, help='LUFS-relative level of the court layer against the voice while it speaks (dB; default story sound.court or -22)')
    ap.add_argument('--track', default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S, words = V1.load(a.story)
    r = Reel(S, a.anim, words)
    r.edit()
    m = moments(r)
    end = m['end']
    snd = S.get('sound', {})
    under = a.under if a.under is not None else snd.get('under', 20.0)
    a.court = a.court if a.court is not None else snd.get('court', -22.0)          # story "court": null = no court layer
    assert under >= 18, 'the brief wants the music at least 18 dB under the voice'
    v = RA.load(os.path.join(ROOT, a.voice or snd['voice']))
    assert words[0]['start'] <= 0.12, f"first word at {words[0]['start']} s (brief: within 0.12 s)"
    RA.save(v, f'{a.out}/take_film.wav')
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    RA.voice(f'{a.out}/take_film.wav', a.out, told, {'curve': curve(S)}, end)      # continuous: no cut, no gap; padded with silence after the last word
    track = os.path.join(ROOT, a.track or snd.get('track', TRACK))
    tail = 0.8                                                                     # the bed tool fades its last 0.7 s: render longer and cut, so the loop does not dip
    hits = [m['read'], m['freeze'], m['net'], m['replay']]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', round(end + tail, 3), '--events', ','.join(f'{x:.2f}' for x in hits),
           '--end-card', round(end, 2), '--match', track, '--out', f'{a.out}/bed_long.mp3', '--report', f'{a.out}/music.report.json')
    B = RA.load(f'{a.out}/bed_long.mp3', 2)[:int(round(end * SR))].copy()
    f = int(0.03 * SR)
    B[-f:] *= np.linspace(1, 0, f)[:, None]
    lift = snd.get('lift_after_voice', 12.0)                            # after the last word nobody speaks for ~8 s (finish + replay): the track comes up so the reel does not drop
    t = np.arange(len(B)) / SR
    t0 = words[-1]['end'] + 0.35
    u = np.clip((t - t0) / 1.0, 0, 1)
    B *= db(lift * (u * u * (3 - 2 * u) - 1))[:, None].astype(np.float32)       # smoothstep, no bump; the part under the voice goes DOWN by `lift` and the end keeps the file level:
    pk = float(np.abs(B).max())                                                   # a lift upwards clipped the 24-bit bed (ZB-10 found the same); the trim below absorbs both scalings
    if pk > 0.89:
        B *= 0.89 / pk                                                            # -1 dBFS of headroom in the file
    RA.save(B, f'{a.out}/bed.wav')
    V = RA.load(f'{a.out}/voice.wav', 2)
    k = min(len(V), len(B))
    sp = RA.speech(words, k)
    trim = (RA.loud(V[:k][sp]) - under) - RA.loud(B[:k][sp])          # measured while he speaks: the brief's 18 dB hold there
    RA.save(B * db(trim), f'{a.out}/music_in_mix.wav')                 # the bed at its level in the mix (the audio gate reads --music at file level: ZB-10)
    rr = lambda x: round(float(x), 3)
    # no effect on the cut hook -> read: it falls inside "layup." (the take is continuous) and the standard bans effects over words
    E = [dict(id='room', type='SPACE_REVEAL', t=rr(m['room']), rel_db=-17, visual='the picture stops on X2 in the paint: the free floor around One lights up'),
         dict(id='net', type='NET', t=rr(m['net']), rel_db=-11, visual='the three through the net'),
         dict(id='replay', type='SECOND_READ', t=rr(m['replay']), rel_db=snd.get('replay_db', -15), visual='cut to the REPLAY from above'),
         dict(id='alt', type='OPTION_ACCENT', sound='accent_option_1', t=rr(m['alt0']), rel_db=snd.get('tail_fx_db', -11), visual='if X2 stays up: the short pass to Four, one dashed line'),
         dict(id='skip', type='OPTION_ACCENT', sound='accent_option_2', t=rr(m['alt1'] - 0.1), rel_db=snd.get('tail_fx_db', -11), visual='he dropped: the route over the help, then the question')]   # after the lift the tail effects sit higher against the voice ref, or the music buries them (ZB-10: about -10 / -6)
    json.dump({'version': S['id'], 'fps': V1.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 8, 'max_impacts': 2, 'merge_window_s': 0.6}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-900:])
    X = RA.load(f'{a.out}/sfx/sfx_sum.wav', 2)
    gain = None
    if a.court is not None:                                                         # opt-in court layer (story sound.court = dB vs the voice; null = off)
        C = court_layer(m, end, a.out)
        gain = (RA.loud(V[:k][sp]) + a.court) - RA.loud(C[:k])
        n = max(len(X), len(C))
        pad = lambda x: np.concatenate([x, np.zeros((n - len(x), 2), np.float32)])
        X = pad(X) + pad(C) * db(gain)
    RA.save(X, f'{a.out}/sfx_court_sum.wav')
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx_court_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2',
                 '--music-db', f'{trim:.2f}').stdout[-800:])
    json.dump({'moments': m, 'music_trim_db': round(trim, 2), 'music_under_voice_db': under, 'music_lift_after_voice_db': lift, 'court_gain_db': None if gain is None else round(float(gain), 2), 'court_vs_voice_lufs': a.court, 'track': a.track or snd.get('track', TRACK),
               'voice': 'one continuous Nathaniel take from 0 s, processed with voice-dynamics --preserve', 'no_bounce': True,
               'court': None if gain is None else ['crowd_ambience (loop, dips under the analysis)', 'crowd_cheer on the make', 'ball_catch x4 (catches)', 'sneaker_squeak x2 (cut plant, close-out)'],
               'music': json.load(open(f'{a.out}/music.report.json'))}, open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
