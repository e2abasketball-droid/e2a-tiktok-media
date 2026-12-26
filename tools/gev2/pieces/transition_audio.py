#!/usr/bin/env python3
"""Sound of DEFENSIVE TRANSITION (transition.py): ONE continuous Nathaniel take (voice-dynamics --preserve: never cut inside, padded, moved or turned down), a licensed track
from the E2A library under it (14-20 dB under the voice while he speaks, ducking from tactical-music-bed.py), a few sounds from the E2A Sound Design Library on the frames
the film knows. No ball bounce and no shoes: owner rules (18 Nov 2026 no bounce, 15 Dec no artificial sneaker SFX) and the library has neither.

The take carries, after the call to action, two alternative hooks (hook tests, trial). The master keeps the take up to the silence after "E2A." (`--cut`, measured on the
waveform, faded in 25 ms): the voice before it is untouched.

    python3 tools/gev2/pieces/transition_audio.py tools/gev2/pieces/stories/defensive-transition.json --voice take_raw.wav --anim DIR --out DIR [--under 17] [--cut 109.15]
    then: python3 tools/audio/e2a_audio_gate.py --events DIR/events.resolved.json --music DIR/bed.wav --mix DIR/mix.wav
"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools')]
from gev2.pieces import offball as O  # noqa: E402
from gev2.pieces import reads_audio as RA  # noqa: E402
from gev2.pieces import transition as TR  # noqa: E402
from gev2.pieces.tactical21 import clip_at  # noqa: E402


def moments(r):
    sh = lambda k: r.shots[r.at[k]]
    at = lambda k, p: round(r.t(k) + clip_at(sh(k)['time'], p), 3)
    hook = sh('hook')['time']
    return {'hook_freeze': round(r.t('hook') + hook[-2][0], 3), 'error': r.t('error'), 'pov_turn': round(r.say('When', a=20) + 0.05, 3), 'first': r.t('first'), 'rewind': r.t('rewind'),
            'rim': r.t('rim'), 'ball': r.t('ball'), 'middle': r.t('middle'), 'numbers': r.t('numbers'), 'split': at('flat', r.m('dt-flat', 'split')), 'tandem': r.t('tandem'),
            'contact': at('foul', r.m('dt-foul', 'contact')), 'card': round(r.say('is', a=85.3) - 0.1, 3), 'replay': r.t('replay'), 'recap': r.t('recap'),
            'end': round(r.S['end']['mark'], 3)}


def curve(r):
    """voice-dynamics lines: one per sentence of the script; hook, rules and the 3 v 2 at full presence, explanations a little under, the call to action calm"""
    S = json.load(open(os.path.join(ROOT, r.S['script'])))['lines']
    out = []
    for i, line in enumerate(S[:12]):
        block = line[1] if isinstance(line, list) else line.get('text', '')
        for s in [x.strip() for x in block.replace('?', '.').replace('!', '.').split('.') if x.strip()]:
            out.append([s + '.', 1.0 if i in (0, 4, 6, 8, 10) else 0.7, 'ABCDEFGHIJKL'[i]])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True, help='the raw take (wav), from 0 s of the film')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--under', type=float, default=17.0, help='dB of the music under the voice while somebody speaks (brief: 14-20)')
    ap.add_argument('--cut', type=float, default=109.15, help='second of the take where the master voice ends (inside the silence after the call to action)')
    ap.add_argument('--track', default=None)
    ap.add_argument('--offset', type=float)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S, words = O.load(a.story)
    r = TR.Reel(S, a.anim, words)
    r.edit()
    end = S['cut']['last'] / TR.FPS
    words = [w for w in words if w['start'] < a.cut]
    r.words = words
    m = moments(r)
    raw = f'{a.out}/take_master.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.voice, '-t', f'{a.cut:.3f}', '-af', f'afade=t=out:st={a.cut - 0.025:.3f}:d=0.025', '-ac', '1', '-ar', '48000', raw], check=True)
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    RA.voice(raw, a.out, told, {'curve': curve(r)}, end)
    track = os.path.join(ROOT, a.track or S.get('sound', {}).get('track', 'music/cinematic/cine-06.mp3'))
    hits = [m['hook_freeze'], m['contact'], m['replay'], m['end']]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits), '--end-card', round(end - 1.6, 2),
           '--match', track, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json', *(['--offset', a.offset] if a.offset is not None else []))
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    k = min(len(V), len(B))
    s = RA.speech(words, k)
    trim = (RA.loud(V[:k][s]) - a.under) - RA.loud(B[:k][s])
    E = [dict(id='hook_freeze', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['hook_freeze'], rel_db=-15, visual='number two frozen while the break has gone past him'),
         dict(id='pov_turn', type='SECOND_READ', t=m['pov_turn'], rel_db=-17, visual='first person: he turns round and the runners are already gone'),
         dict(id='rewind', type='SECOND_READ', t=m['rewind'], rel_db=-19, visual='time runs back to before the shot'),
         dict(id='rim', type='PLAYER_HIGHLIGHT', sound='click_precise_a', t=m['rim'], rel_db=-18, visual='rule 1 appears: protect the rim'),
         dict(id='numbers', type='PLAYER_HIGHLIGHT', sound='click_precise_a', t=m['numbers'] + 0.3, rel_db=-18, visual='3 v 2: the numbers counter appears'),
         dict(id='split', type='SPACE_REVEAL', t=m['split'], rel_db=-16, visual='the ball splits the two defenders standing side by side'),
         dict(id='contact', type='DECISION_FREEZE', t=m['contact'], rel_db=-13, visual='frozen at the contact of the grab'),
         dict(id='replay', type='SECOND_READ', t=m['replay'], rel_db=-20, visual='the same play, done right'),
         dict(id='end', type='FINAL_REVEAL', sound='resolve_sting_final', t=m['end'], rel_db=-11, visual='after the last word: the logo')]
    json.dump({'version': S['id'], 'fps': TR.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 10, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1200:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', f'{trim:.2f}').stdout[-800:])
    json.dump({'moments': m, 'music_trim_db': round(trim, 2), 'music_under_voice_db': a.under, 'voice_cut_s': a.cut, 'voice': 'one continuous Nathaniel take, processed with voice-dynamics --preserve', 'track': json.load(open(f'{a.out}/music.report.json'))},
              open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
