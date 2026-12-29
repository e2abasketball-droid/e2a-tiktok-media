#!/usr/bin/env python3
"""Sound of iSportCoach V002 SOCIAL (isportcoach_social.py): one continuous take from the first frame, the library track under it (no musical intro: it starts
with the voice), E2A Sound Design Library events on the moments the film knows, and a COURT LAYER (V002, owner brief 29 Dec 2026): the arena's crowd in the
game world, the quiet room tone of the training zone, the crowd getting up on the basket, sneakers, the screen contact and the catch. The court sounds are
ElevenLabs sound effects made for E2A (template/public/sfx/e2a/11_court/, library.json entries, licence noted there). No ball bounce (owner rule) unless the
owner orders one for this video (--bounce, not implemented until then).

    python3 tools/gev2/pieces/isportcoach_social_audio.py STORY --voice take.mp3 --anim DIR --out DIR      # -> DIR/mix.wav
    python3 tools/audio/e2a_audio_gate.py --events DIR/sfx/events.resolved.json --music DIR/bed.wav --mix DIR/mix.wav
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools'), HERE]
from gev2.pieces import reads_audio as RA  # noqa: E402
from isportcoach import load  # noqa: E402
from isportcoach_social import Social  # noqa: E402

TRACK = 'music/cinematic/cine-09-cl001-ext.mp3'
COURT = os.path.join(ROOT, 'template', 'public', 'sfx', 'e2a', '11_court')
SR = RA.SR


def curve(words):
    out, cur, k = [], [], 0
    for w in words:
        cur.append(w['word'])
        if w['word'][-1] in '.?!:':
            out.append([' '.join(cur), 1.0 if k in (0, 1, 4, 7) else 0.75, chr(65 + k)])
            cur, k = [], k + 1
    if cur:
        out.append([' '.join(cur), 1.0, chr(65 + k)])
    return out


def db(x):
    return 10 ** (x / 20)


def place(bed, clip, t, gain_db, fade_in=0.0, fade_out=0.0):
    x = clip[:, :1].copy() * db(gain_db) if clip.shape[1] == 1 else clip.copy() * db(gain_db)
    if fade_in:
        n = min(len(x), int(fade_in * SR))
        x[:n] *= np.linspace(0, 1, n)[:, None]
    if fade_out:
        n = min(len(x), int(fade_out * SR))
        x[-n:] *= np.linspace(1, 0, n)[:, None]
    i = int(t * SR)
    if i >= len(bed):
        return
    j = min(len(bed), i + len(x))
    bed[i:j] += x[:j - i]


def envelope(n, keys):
    """gain over time from [(t, dB)] keys, linear in dB"""
    t = np.arange(n) / SR
    ks = sorted(keys)
    return db(np.interp(t, [k[0] for k in ks], [k[1] for k in ks]))[:, None]


def court_layer(spec, end, out):
    """the court layer from a spec: train (t0, t1) = the training zone (the house fades out, room tone in), dip [(t0, t1)] = the house a little lower
    (the analysis), swell = second the house gets up (the make), cheers / thuds / catches / squeaks = [(t, gain dB)]"""
    n = int(round(end * SR))
    L = np.zeros((n, 2), np.float32)
    amb = RA.load(f'{COURT}/crowd_ambience.flac', 2)
    a, b = amb[:int(7.9 * SR)], amb[int(9.8 * SR):]                # two shouts at 8.1 / 9.5 s are left out (they read as a hit)
    k = int(0.4 * SR)
    a[-k:] *= np.linspace(1, 0, k)[:, None]
    b[:k] *= np.linspace(0, 1, k)[:, None]
    loop = np.concatenate([a[:-k], a[-k:] + b[:k], b[k:]])
    while len(loop) < n:
        loop = np.concatenate([loop, loop])
    loop = loop[:n]
    keys = [(0, -2)]
    for d0, d1 in spec.get('dip', []):
        keys += [(d0 - 0.1, -2), (d0 + 0.3, -9), (d1 - 0.2, -9), (d1 + 0.1, -2)]
    tr0, tr1 = spec['train']
    keys += [(tr0, -2), (tr0 + 0.9, -60), (tr1 - 0.1, -60), (tr1 + 0.8, -1)]
    if spec.get('swell'):
        keys += [(spec['swell'] - 0.2, -1), (spec['swell'] + 2.0, 1)]
    keys += [(end - 0.6, -3), (end, -40)]
    L += loop * envelope(n, keys)
    room = RA.load(f'{COURT}/gym_roomtone.flac', 2)
    room = np.concatenate([room] * (1 + int((tr1 - tr0 + 2) / (len(room) / SR))))
    place(L, room[:int((tr1 - tr0 + 1.4) * SR)].copy(), tr0 - 0.2, 6, fade_in=0.8, fade_out=0.8)
    for name, key, fi, fo in (('crowd_cheer', 'cheers', 0.05, 0.8), ('screen_contact', 'thuds', 0, 0), ('ball_catch', 'catches', 0, 0), ('sneaker_squeak', 'squeaks', 0, 0)):
        x = RA.load(f'{COURT}/{name}.flac', 2)
        for t, g in spec.get(key, []):
            place(L, x, t, g, fade_in=fi, fade_out=fo)
    RA.save(L, f'{out}/court.wav')
    return L


def add_court(V, words, spec, end, out, sfx_sum, rel):
    """court layer at rel dB (integrated) under the voice while it speaks, summed with the library effects -> out/sfx_court_sum.wav"""
    C = court_layer(spec, end, out)
    k = min(len(V), len(C))
    sp = RA.speech(words, k)
    gain = (RA.loud(V[:k][sp]) + rel) - RA.loud(C[:k])
    X = RA.load(sfx_sum, 2)
    n = max(len(X), len(C))
    pad = lambda x: np.concatenate([x, np.zeros((n - len(x), 2), np.float32)])
    RA.save(pad(X) + pad(C) * db(gain), f'{out}/sfx_court_sum.wav')
    return float(gain)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True)
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--under', type=float, default=15.0)
    ap.add_argument('--court', type=float, default=-21.0, help='LUFS-relative level of the court layer against the voice (dB)')
    ap.add_argument('--track', default=TRACK)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S, words = load(a.story)
    f = Social(S, a.anim, words)
    f.edit()
    m, end = f.moments, f.end
    v = RA.load(a.voice)
    RA.save(v, f'{a.out}/take_film.wav')
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    RA.voice(f'{a.out}/take_film.wav', a.out, told, {'curve': curve(words)}, end)
    track = os.path.join(ROOT, a.track)
    hits = [m['shift1'], m['mc'], m['net'], end - 1.05]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits),
           '--end-card', round(end - 1.05, 2), '--match', track, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json')
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    k = min(len(V), len(B))
    sp = RA.speech(words, k)
    trim = (RA.loud(V[:k][sp]) - a.under) - RA.loud(B[:k][sp])
    r = lambda x: round(float(x), 3)
    E = [dict(id='screenA', type='SCREEN_IMPACT', t=r(m['screen_a']), rel_db=-15, visual='first frame: the screen hits, slow'),
         dict(id='hookB', type='SECOND_READ', t=r(1.75), rel_db=-19, visual='flash-forward to the extra pass'),
         dict(id='netB', type='NET', t=r(m['net_b']), rel_db=-12, visual='the lay-up of the flash-forward'),
         dict(id='shift1', type='TACTICAL_TRANSITION', t=r(m['shift1']), rel_db=-17, visual='cut to the analysis from above'),
         dict(id='mc', type='TACTICAL_TRANSITION', sound='whoosh_deep_b', t=r(m['mc']), rel_db=-16, visual='match cut: the training zone grows out of the roller'),
         dict(id='release', type='DECISION_FREEZE', t=r(m['release'] - 0.05), rel_db=-19, visual='DECIDE: the pass leaves before the help'),
         dict(id='shift3', type='SPACE_REVEAL', t=r(m['shift3']), rel_db=-17, visual='the house returns while the ball flies'),
         dict(id='net', type='NET', sound='net_swish_b', t=r(m['net']), rel_db=-10, visual='the lay-up through the ring'),
         dict(id='end', type='FINAL_REVEAL', sound='resolve_sting_final', t=r(end - 1.05), rel_db=-12, visual='the logo over the picture')]
    json.dump({'version': S['id'], 'fps': 30, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 10, 'max_impacts': 2, 'merge_window_s': 0.6}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-900:])
    spec = {'train': (m['mc'] + 0.4, m['shift3'] + 0.25), 'dip': [(m['shift1'], m['mc'])], 'swell': m['net'],
            'cheers': [(m['net_b'] - 0.12, -1), (m['net'] - 0.12, 2)], 'thuds': [(m['screen_a'] - 0.03, 8), (m['screen'] - 0.03, 8)],
            'catches': [(m['catch'] - 0.02, 8), (m['catch_t1'] - 0.02, 10)], 'squeaks': [(m['screen'] + 0.35, 12), (m['catch'] - 0.55, 10), (m['release'] - 0.25, 12)]}
    gain = add_court(V, words, spec, end, a.out, f'{a.out}/sfx/sfx_sum.wav', a.court)
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx_court_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2',
                 '--music-db', f'{trim:.2f}').stdout[-800:])
    json.dump({'moments': {k: r(x) for k, x in m.items()}, 'music_trim_db': round(trim, 2), 'court_gain_db': round(float(gain), 2), 'track': a.track, 'no_bounce': True,
               'court': ['crowd_ambience', 'gym_roomtone', 'crowd_cheer x2', 'screen_contact x2', 'ball_catch x2', 'sneaker_squeak x3']}, open(f'{a.out}/sound.report.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
