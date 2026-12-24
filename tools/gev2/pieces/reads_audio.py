#!/usr/bin/env python3
"""Sound of a reel made with tools/gev2/pieces/reads.py: a voice take that exists, a licensed track, a few sounds on what the picture does. Everything comes from the block `sound` of the story file.

    python3 tools/gev2/pieces/reads_audio.py tools/gev2/pieces/stories/zone-212-two-screens.json --voice <the take, clean> --out /tmp/audio          # -> /tmp/audio/mix.wav, sound.report.json

 1 voice   nothing is generated here. `cut_at` + `gap` (optional): the take is opened once, in a pause, and the rest of the voice waits `gap` seconds (the words file has the times AFTER that).
           Then voice-dynamics --preserve with `curve`: same tone, no line is turned down.
 2 music   the track with tactical-music-bed: strongest hits on the actions, 4 dB softer under the voice. Its level is set by measuring: `under_voice_db` below the voice while somebody speaks.
 3 sounds  only from the E2A library, each one on a frame that the film knows (screens, stops, way back, the drawn ball in the net, the card). No ball bounce, no shoes, no crowd: rule of the owner.
 4 mix     e2a_sound_events.py mix: one gain to -14 LUFS, a limiter only for the true peak. Then run e2a_audio_gate.py.
The voice file is private material and stays outside of the repository.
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
from gev2.pieces import reads as R  # noqa: E402
from gev2.pieces.tactical21 import clip_at  # noqa: E402

SR = 48000


def run(*c, **k):
    p = subprocess.run([str(x) for x in c], capture_output=True, text=True, **k)
    if p.returncode:
        sys.exit(f'{os.path.basename(str(c[1]))}: {p.stderr[-1200:]}{p.stdout[-600:]}')
    return p


def load(p, ch=1):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], check=True, capture_output=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, ch).copy()


def save(x, p):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', '-c:a', 'pcm_s24le', p], input=x.astype(np.float32).tobytes(), check=True)


def loud(x):
    """integrated loudness, LUFS"""
    p = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', '-af', 'ebur128', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), capture_output=True)
    s = p.stderr.decode()
    return float(s[s.rfind('Summary'):].split('I:')[1].split()[0])


def voice(src, out, words, V, end):
    v = load(src)
    quiet = None
    if V.get('gap'):
        i, f = int(V['cut_at'] * SR), int(0.006 * SR)
        a, b = v[:i].copy(), v[i:].copy()
        quiet = 20 * np.log10(float(np.sqrt(np.mean(np.concatenate([a[-int(0.1 * SR):], b[:int(0.1 * SR)]]) ** 2))) + 1e-9)
        assert quiet < -55, f'the cut is not in a pause: {quiet:.1f} dB'
        ramp = np.linspace(1, 0, f, dtype=np.float32)[:, None]
        a[-f:] *= ramp
        b[:f] *= ramp[::-1]
        v = np.concatenate([a, np.zeros((int(V['gap'] * SR), 1), np.float32), b])
    n = int(round(end * SR))
    save(np.concatenate([v, np.zeros((max(0, n - len(v)), 1), np.float32)])[:n], f'{out}/voice.cut.wav')
    json.dump({'lines': V['curve']}, open(f'{out}/curve.json', 'w'))
    run('python3', f'{ROOT}/template/scripts/voice-dynamics.py', '--voice', f'{out}/voice.cut.wav', '--words', words, '--curve', f'{out}/curve.json', '--out', f'{out}/voice.wav', '--preserve', '--report', f'{out}/voice.report.json')
    return quiet


def speech(words, n):
    """true while somebody speaks (pauses under 0.35 s count as speech)"""
    m = np.zeros(n, bool)
    for w in words:
        m[int(max(0, w['start'] - 0.02) * SR):int((w['end'] + 0.02) * SR)] = True
    e = np.flatnonzero(np.diff(np.r_[1, m.view(np.int8), 1]))
    for a, b in zip(e[::2], e[1::2]):
        if b - a < 0.35 * SR:
            m[a:b] = True
    return m


def moments(film):
    """film seconds of what the picture does, from the time maps of the shots"""
    def at(shot, play_t):
        return round(film.t(shot) + clip_at(film.shots[film.at[shot]]['time'], play_t), 3)
    t, c = film.t, film.B[0]
    hit = [s['contact'] for s in c.play.get('screens', []) if 'contact' in s]
    m = {'hit': film.say(film.S['sound']['hit']), 'screen': at('setup', min(hit) if hit else 7.95), 'stop': film.stop1[0], 'card': t('card')}
    for i, (r, b) in enumerate(zip(film.R, film.B), 1):
        m[f'make{i}'] = at(f'finish{i}', b.make)
        if i > 1:
            m[f'back{i}'] = t(f'back{i}')
        if r['kind'] == 'comes':                                                              # in the recap the shot shows the face of the shooter, not the net
            m[f'net{i}'] = at(f'recap{i}', b.make)
    return m


def events(m, out, words, end, story):
    """what sounds and why; the picture decides the second. At most one thing at a time, nothing on a word that matters"""
    n = len(story['reads'])
    E = [
        dict(id='hit', type='HOOK_IMPACT', sound='impact_hook_sub_b', t=m['hit'], rel_db=-9, visual='the last line of the hook lands and the film cuts to the lay-up'),
        dict(id='screens', type='SCREEN_IMPACT', t=m['screen'], rel_db=-11, visual='two screens hit the two top defenders'),
        dict(id='stop', type='DECISION_FREEZE', t=m['stop'], rel_db=-13, visual='the play stops at the decision'),
    ]
    for i, r in enumerate(story['reads'], 1):
        if i > 1:
            E.append(dict(id=f'back{i}', type='SECOND_READ', t=m[f'back{i}'], rel_db=-12, visual='time runs back to the decision'))
        shot = r['kind'] == 'stays'
        E.append(dict(id=f'net{i}', type='NET', t=m[f'make{i}'], rel_db=-8 if shot else -9, visual='the three falls through the ring' if shot else 'the ball falls through the ring'))
    ends = [i for i in range(1, n + 1) if f'net{i}' in m]
    E += [dict(id=f'r{i}', type='NET', sound='net_swish_b', t=m[f'net{i}'], rel_db=-9, visual=f"{'first' if i == ends[0] else 'last'} basket of the recap") for i in sorted({ends[0], ends[-1]} if ends else ())]
    E.append(dict(id='card', type='FINAL_REVEAL', sound='resolve_sting_final', t=m['card'], rel_db=-9, visual='the last card rises with the logo'))
    json.dump({'version': story['id'], 'fps': R.FPS, 'voice': f'{out}/voice.wav', 'words': words, 'duration': end, 'density': {'max_events': 11, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E}, open(f'{out}/events.json', 'w'), indent=1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--plays', help='as in reads.py: folder whose plays win over the ones of the repository')
    ap.add_argument('--offset', type=float, help='second of the track at which the film begins (else: the best of all)')
    a = ap.parse_args()
    R.FIRST = a.plays
    os.makedirs(a.out, exist_ok=True)
    story, words = R.load(a.story)
    snd, end = story['sound'], story['cut']['end'] / R.FPS
    track, under = os.path.join(ROOT, snd['music']['track']), snd['music']['under_voice_db']
    told = f'{a.out}/words.json'                                                              # the audio tools call the word `text`
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    film = R.Film(story, a.anim, words)
    film.edit()
    m = moments(film)
    quiet = voice(a.voice, a.out, told, snd['voice'], end)
    hits = [m['hit'], m['screen'], m['stop'], *[m[f'make{i}'] for i in range(1, len(story['reads']) + 1)], m['card']]
    run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits), '--end-card', m['card'],
        '--match', track, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json', *(['--offset', a.offset] if a.offset is not None else []))
    V, B = load(f'{a.out}/voice.wav', 2), load(f'{a.out}/bed.wav', 2)
    n = min(len(V), len(B))
    s = speech(words, n)
    trim = (loud(V[:n][s]) - under) - loud(B[:n][s])
    events(m, a.out, told, end, story)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1500:])
    print(run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', f'{trim:.2f}').stdout[-800:])
    json.dump({'moments': m, 'pause_db': quiet and round(quiet, 1), 'music_trim_db': round(trim, 2), 'music_under_voice_db': under, 'track': json.load(open(f'{a.out}/music.report.json'))}, open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
