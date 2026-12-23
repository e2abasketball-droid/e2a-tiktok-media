#!/usr/bin/env python3
"""Sound of the E2A ZONE OFFENSE REMASTER (tools/gev2/pieces/zone_offense.py): the voice take of 4 December, the same licensed track, a few sounds on what the picture does.

    python3 tools/gev2/pieces/zone_offense_audio.py --voice <voice-A.flac of the V3 master> --out /tmp/gev2/w6/audio          # -> /tmp/gev2/w6/audio/mix.wav, sound.report.json

 1 voice   nothing is generated again. One cut, in the pause between "answers." and "Follow": the last phrase waits GAP seconds for the last card (the three baskets need the time). Then voice-dynamics
           --preserve with the curve of the first master: same tone, no line is turned down.
 2 music   cine-10 (E2A library, the track of the first master) with tactical-music-bed: strongest hits on the actions, 4 dB softer under the voice. Its level is set by measuring: UNDER dB below the voice
           while somebody speaks.
 3 sounds  only from the E2A library, each one on a frame that the film knows (screens, stops, way back, the drawn ball in the net, the card). No ball bounce, no shoes, no crowd: rule of the owner.
 4 mix     e2a_sound_events.py mix: one gain to -14 LUFS, a limiter only for the true peak. Then e2a_audio_gate.py.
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
from gev2.pieces import zone_offense as Z  # noqa: E402
from gev2.pieces.tactical21 import clip_at  # noqa: E402

SR = 48000
#: second of the take in the middle of the last pause, seconds of silence that go in there
CUT_AT, GAP = 32.73, 0.78
TRACK = os.path.join(ROOT, 'music', 'cinematic', 'cine-10.mp3')
#: music below the voice while somebody speaks, dB (the brief: 12 to 18)
UNDER = 14.5
#: lines of the voice with their offset (the curve of the first master)
CURVE = [('This play makes zone defenses look USELESS.', 1.0, 'A'), ('Two screens. THREE ways to score.', 1.0, 'A'), ('Watch the two screeners.', 0.5, 'B'),
         ('They move up to screen both top defenders... opening a gap for the ball-handler.', 0.5, 'B'), ('If the low defender steps up...', 0.5, 'C'), ('the corner player cuts BEHIND him.', 1.0, 'C'),
         ("That's an easy finish.", 0.5, 'C'), ('But what if the defense stays home?', 0.5, 'D'), ('The ball-handler has a WIDE-OPEN three.', 1.0, 'D'), ('And if the MIDDLE defender steps out?', 0.5, 'E'),
         ('The screener dives into the space he leaves behind.', 1.0, 'E'), ('Same play. Three different answers.', 1.0, 'F'), ('Follow for more European basketball.', 0.5, 'F')]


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


def voice(src, out, words):
    v = load(src)
    i, f = int(CUT_AT * SR), int(0.006 * SR)
    a, b = v[:i].copy(), v[i:].copy()
    quiet = 20 * np.log10(float(np.sqrt(np.mean(np.concatenate([a[-int(0.1 * SR):], b[:int(0.1 * SR)]]) ** 2))) + 1e-9)
    assert quiet < -55, f'the cut is not in a pause: {quiet:.1f} dB'
    ramp = np.linspace(1, 0, f, dtype=np.float32)[:, None]
    a[-f:] *= ramp
    b[:f] *= ramp[::-1]
    n = int(round(Z.CUT['end'] / Z.FPS * SR))
    w = np.concatenate([a, np.zeros((int(GAP * SR), 1), np.float32), b])
    w = np.concatenate([w, np.zeros((max(0, n - len(w)), 1), np.float32)])[:n]
    save(w, f'{out}/voice.cut.wav')
    json.dump({'lines': [list(x) for x in CURVE]}, open(f'{out}/curve.json', 'w'))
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
    B, t = film.B, film.t
    c = B['cut']
    return {'useless': film.say('USELESS.'), 'screen': at('setup', min(s['contact'] for s in c.play['screens']) if c.play.get('screens') and 'contact' in c.play['screens'][0] else 7.95),
            'stop1': film.stop1[0], 'pass1': at('setup', c.feed['t0']), 'make1': at('finish1', c.make), 'back2': t('back2'), 'three': film.off, 'make2': at('finish2', B['three'].make),
            'back3': t('back3'), 'pass3': at('read3', B['inside'].feed['t0']), 'make3': at('finish3', B['inside'].make), **{f'net{i}': at(f'recap{i}', B[k].make) for i, k in ((1, 'cut'), (3, 'inside'))},
            'tab1': t('finish1') + 0.12, 'tab2': t('finish2') + 0.12, 'tab3': t('finish3') + 0.12, 'card': t('card')}


def events(m, out, words, end):
    """what sounds and why; the picture decides the second. At most one thing at a time, nothing on a word that matters"""
    E = [
        dict(id='useless', type='HOOK_IMPACT', sound='impact_hook_sub_b', t=m['useless'], rel_db=-9, visual='the third line of the hook lands and the film cuts to the lay-up'),
        dict(id='screens', type='SCREEN_IMPACT', t=m['screen'], rel_db=-11, visual='two screens hit the two top defenders'),
        dict(id='stop1', type='DECISION_FREEZE', t=m['stop1'], rel_db=-13, visual='the play stops at the decision'),
        dict(id='net1', type='NET', t=m['make1'], rel_db=-9, visual='the ball falls through the ring'),
        dict(id='back2', type='SECOND_READ', t=m['back2'], rel_db=-12, visual='time runs back to the decision'),
        dict(id='net2', type='NET', t=m['make2'], rel_db=-8, visual='the three falls through the ring'),
        dict(id='back3', type='SECOND_READ', t=m['back3'], rel_db=-12, visual='time runs back to the decision'),
        dict(id='net3', type='NET', t=m['make3'], rel_db=-9, visual='the ball falls through the ring'),
        dict(id='r1', type='NET', sound='net_swish_b', t=m['net1'], rel_db=-9, visual='first basket of the recap'),
        dict(id='r3', type='NET', sound='net_swish_b', t=m['net3'], rel_db=-9, visual='last basket of the recap'),
        dict(id='card', type='FINAL_REVEAL', sound='resolve_sting_final', t=m['card'], rel_db=-9, visual='the last card rises with the logo'),
    ]
    json.dump({'version': 'zone-offense-remaster-v001', 'fps': Z.FPS, 'voice': f'{out}/voice.wav', 'words': words, 'duration': end, 'density': {'max_events': 11, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E}, open(f'{out}/events.json', 'w'), indent=1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--voice', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--words', default=os.path.join(HERE, 'zone_offense.words.json'))
    ap.add_argument('--offset', type=float, help='second of the track at which the film begins (else: the best of all)')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    words, end = json.load(open(a.words)), Z.CUT['end'] / Z.FPS
    told = f'{a.out}/words.json'                                                              # the audio tools call the word `text`
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    film = Z.Film(a.anim, words)
    film.edit()
    m = moments(film)
    quiet = voice(a.voice, a.out, told)
    hits = [m[k] for k in ('useless', 'screen', 'stop1', 'make1', 'make2', 'make3', 'card')]
    run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', TRACK, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits), '--end-card', m['card'],
        '--match', TRACK, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json', *(['--offset', a.offset] if a.offset is not None else []))
    V, B = load(f'{a.out}/voice.wav', 2), load(f'{a.out}/bed.wav', 2)
    n = min(len(V), len(B))
    s = speech(words, n)
    trim = (loud(V[:n][s]) - UNDER) - loud(B[:n][s])
    events(m, a.out, told, end)
    R = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(run('python3', R, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1500:])
    print(run('python3', R, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', f'{trim:.2f}').stdout[-800:])
    json.dump({'moments': m, 'pause_db': round(quiet, 1), 'music_trim_db': round(trim, 2), 'music_under_voice_db': UNDER, 'track': json.load(open(f'{a.out}/music.report.json'))}, open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
