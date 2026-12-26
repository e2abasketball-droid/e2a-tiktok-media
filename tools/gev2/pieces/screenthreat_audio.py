#!/usr/bin/env python3
"""Sound of THE SCREENER BECOMES THE THREAT (screenthreat.py): ONE continuous Nathaniel take (voice-dynamics --preserve: never cut inside, padded, moved or turned down), a licensed
track under it with dips and lifts on the frames the film knows, a few sounds from the E2A Sound Design Library. No ball bounce and no shoes (owner rule 18 Nov 2026; the library has none).

The take carries, after the call to action, two alternative hooks and a second reading of the main hook (hook tests, trial version). The master keeps the take up to the
silence after "differently." (`--cut`, found on the waveform, faded in 25 ms): the voice before it is untouched.

    python3 tools/gev2/pieces/screenthreat_audio.py tools/gev2/pieces/stories/ltu-double-cut.json --voice take_raw.wav --anim DIR --out DIR [--under 17] [--cut 32.88]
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
from gev2.pieces import screenthreat as ST  # noqa: E402
from gev2.pieces.tactical21 import clip_at  # noqa: E402


def moments(r):
    sh = lambda k: r.shots[r.at[k]]
    at = lambda k, p: round(r.t(k) + clip_at(sh(k)['time'], p), 3)
    M = r.M
    hook = sh('hook')['time']
    last = [w for w in r.words if w['word'] == 'differently.'][0]
    return {'first': round(r.say('first') - 0.05, 3), 'second': round(r.say('The', a=2.0) - 0.04, 3), 'hook_freeze': round(r.t('hook') + hook[-2][0], 3), 'rewind': r.t('rewind'),
            'entry': at('pass', M['entry.release']), 'screen': at('screen', M['contact.scr']), 'react': r.t('react'), 'freeze': r.t('freeze'),
            'reveal': r.t('reveal'), 'replay': r.t('replay'), 'feed': at('window', M['feed.release']), 'payoff_stop': r.t('recap'), 'recap': r.t('recap'), 'end': round(min(last['end'], 32.7) + 0.3, 3)}


def curve(r):
    """voice-dynamics lines: hook and reveal at full presence, explanation a little under, the call to action calm"""
    S = json.load(open(os.path.join(ROOT, r.S['script'])))['lines'][:5]
    out = []
    for i, (_, block) in enumerate(S):
        for s in [x.strip() + '.' for x in block.replace('?', '.').split('.') if x.strip()]:
            out.append([s, 1.0 if i in (0, 2, 3) else 0.55, 'ABCDE'[i]])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True, help='the raw take (wav), from 0 s of the film')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--under', type=float, default=17.0, help='dB of the music under the voice while somebody speaks (brief: 14-20)')
    ap.add_argument('--cut', type=float, default=32.88, help='second of the take where the master voice ends (inside the silence after the call to action)')
    ap.add_argument('--track', default=None)
    ap.add_argument('--offset', type=float)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S, words = O.load(a.story)
    r = ST.Reel(S, a.anim, words)
    r.edit()
    end = S['cut']['last'] / ST.FPS
    words = [w for w in words if w['start'] < a.cut]
    r.words = words
    m = moments(r)
    raw = f'{a.out}/take_master.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.voice, '-t', f'{a.cut:.3f}', '-af', f'afade=t=out:st={a.cut - 0.025:.3f}:d=0.025', '-ac', '1', '-ar', '48000', raw], check=True)
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    RA.voice(raw, a.out, told, {'curve': curve(r)}, end)
    track = os.path.join(ROOT, a.track or S.get('sound', {}).get('track', 'music/cinematic/cine-10.mp3'))
    hits = [m['hook_freeze'], m['freeze'], m['feed'], m['end']]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits), '--end-card', round(end - 1.2, 2),
           '--match', track, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json', *(['--offset', a.offset] if a.offset is not None else []))
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    k = min(len(V), len(B))
    s = RA.speech(words, k)
    trim = (RA.loud(V[:k][s]) - a.under) - RA.loud(B[:k][s])
    E = [dict(id='second', type='PLAYER_HIGHLIGHT', sound='click_precise_a', t=m['second'], rel_db=-18, visual='the light jumps from the first cutter to the screener'),
         dict(id='hook_freeze', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['hook_freeze'], rel_db=-15, visual='frozen on the window before the pass (tension)'),
         dict(id='rewind', type='SECOND_READ', t=m['rewind'], rel_db=-19, visual='time runs back to the Horns picture'),
         dict(id='entry', type='PASS_REVEAL', sound='whoosh_quick_air', t=m['entry'], rel_db=-19, visual='the entry pass to the big'),
         dict(id='screen', type='SCREEN_IMPACT', t=m['screen'], rel_db=-15, visual='the back screen meets the point guard\'s defender'),
         dict(id='freeze', type='DECISION_FREEZE', t=m['freeze'], rel_db=-13, visual='"But watch the screener": micro freeze, the picture calms down'),
         dict(id='replay', type='SECOND_READ', t=m['replay'], rel_db=-20, visual='tactical replay from above'),
         dict(id='feed', type='SPACE_REVEAL', t=m['feed'], rel_db=-16, visual='the window opens and the ball goes'),
         dict(id='end', type='FINAL_REVEAL', sound='resolve_sting_final', t=m['end'], rel_db=-11, visual='after the last word: the logo')]
    json.dump({'version': S['id'], 'fps': ST.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 10, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1200:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', f'{trim:.2f}').stdout[-800:])
    json.dump({'moments': m, 'music_trim_db': round(trim, 2), 'music_under_voice_db': a.under, 'voice_cut_s': a.cut, 'voice': 'one continuous Nathaniel take, processed with voice-dynamics --preserve', 'track': json.load(open(f'{a.out}/music.report.json'))},
              open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
