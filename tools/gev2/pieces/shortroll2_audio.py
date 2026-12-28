#!/usr/bin/env python3
"""Sound of the short roll reel V002 (shortroll2.py; shortroll_audio.py stays for V001): ONE continuous Nathaniel take (processed with voice-dynamics --preserve: never padded, moved or turned down; only the alternative hook
after the last word of the master is left out), a licensed track under it, a few sounds from the E2A library on frames the film knows. No ball bounce, no shoes, no crowd (owner rule 18 Nov 2026).

    python3 tools/gev2/pieces/shortroll2_audio.py tools/gev2/pieces/stories/short-roll-cut-v2.json --voice take_raw.wav --anim DIR --out DIR --cut 21.55      # -> DIR/mix.wav, DIR/sound.report.json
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
from gev2.pieces import shortroll as SR  # noqa: E402
from gev2.pieces import shortroll2 as SR2  # noqa: E402
from gev2.pieces import reads_audio as RA  # noqa: E402
from gev2.pieces.tactical21 import clip_at  # noqa: E402

TRACK = 'music/cinematic/cine-09.mp3'          # licensed library track (music/cinematic)


def moments(r):
    sh = lambda k: r.shots[r.at[k]]
    at = lambda k, p: round(r.t(k) + clip_at(sh(k)['time'], p), 3)
    frz = lambda k: round(r.t(k) + next(u[0] for u, v in zip(sh(k)['time'], sh(k)['time'][1:]) if abs(v[1] - u[1]) < 0.01), 3)
    M, b = r.M, r.b
    last = [w for w in r.words if w['word'].strip('.').lower() == 'rim'][-1]
    return {'hook_freeze': frz('hook') if 'hook' in r.at else None, 'rewind': r.t('rewind') if 'rewind' in r.cut else None, 'screen': at('setup', M['contact.pnr']),
            'roll_freeze': frz('roll'), 'read_freeze': frz('read'), 'pass': at('play', M['extra.release']),
            'net': at('play', b.make), 'lesson': r.t('lesson'), 'replay': r.t('replay') if 'replay' in r.at else None, 'end': round(last['end'] + 0.3, 3)}


def curve(S, upto):
    """voice-dynamics lines: the hook and the help at full presence, the rest a little under (master lines only; a trial names its own lines
    in story `voice_lines`, e.g. [6, 1, 2, 3, 4, 5] = the alternative hook first)"""
    A = [line for _, line in json.load(open(os.path.join(ROOT, S['script'])))['lines']]
    L = [A[k] for k in S.get('voice_lines', range(upto))]
    out = []
    for i, block in enumerate(L):
        for s in [x.strip() + '.' for x in block.replace('?', '.').split('.') if x.strip()]:
            out.append([s, 1.0 if i in S.get('sound', {}).get('presence', (0, 3)) else 0.5, 'ABCDEFGH'[i]])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True, help='the raw take (wav), from 0 s of the film')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--cut', type=float, default=21.55, help='end of the master voice (inside the pause before the alternative hook)')
    ap.add_argument('--under', type=float, default=None, help='dB of the music under the voice while somebody speaks (brief: 14-20)')
    ap.add_argument('--track', default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S, words = SR.load(a.story)
    words = [w for w in words if w['start'] < a.cut]
    r = SR2.Reel(S, a.anim, words)
    r.edit()
    end = S['cut']['last'] / SR.FPS
    m = moments(r)
    under = a.under if a.under is not None else S.get('sound', {}).get('under', 16.5)
    v = RA.load(a.voice)
    i, f = int(a.cut * RA.SR), int(0.03 * RA.SR)
    quiet = 20 * np.log10(float(np.sqrt(np.mean(v[i - int(0.05 * RA.SR):i + int(0.05 * RA.SR)] ** 2))) + 1e-9)
    assert quiet < -45, f'the cut of the master voice is not in a pause: {quiet:.1f} dB'
    v = v[:i].copy()
    v[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]
    RA.save(v, f'{a.out}/take_master.wav')
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    RA.voice(f'{a.out}/take_master.wav', a.out, told, {'curve': curve(S, 7)}, end)      # continuous: no cut inside the master, no gap
    track = os.path.join(ROOT, a.track or S.get('sound', {}).get('track', TRACK))
    hits = [x for x in (m['hook_freeze'], m['read_freeze'], m['net'], m['replay']) if x is not None]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits), '--end-card', round(end - 1.2, 2),
           '--match', track, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json')
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    k = min(len(V), len(B))
    s = RA.speech(words, k)
    trim = (RA.loud(V[:k][s]) - under) - RA.loud(B[:k][s])
    E = [*([dict(id='hook_freeze', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['hook_freeze'], rel_db=S.get('sound', {}).get('hook_freeze_db', -15), visual='the short roll frozen, the cutter alone behind the help')] if m['hook_freeze'] is not None else []),
         *([dict(id='rewind', type='SECOND_READ', t=m['rewind'], rel_db=-19, visual='time runs back to the start of the play')] if m['rewind'] is not None else []),
         dict(id='screen', type='SCREEN_IMPACT', t=m['screen'], rel_db=-15, visual='the ball screen hits the ball defender'),
         dict(id='roll_freeze', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['roll_freeze'], rel_db=-17, visual='frozen off the screen: the roll and the cut are drawn'),
         dict(id='read_freeze', type='DECISION_FREEZE', t=m['read_freeze'], rel_db=-16, visual='"the defense collapses": the picture stops on the help, free floor for the cutter'),
         dict(id='pass', type='SPACE_REVEAL', t=m['pass'], rel_db=-17, visual='the extra pass leaves the hands over the help'),
         dict(id='net', type='NET', t=m['net'], rel_db=-10, visual='the lay-up falls through the ring'),
         *([dict(id='replay', type='SECOND_READ', t=m['replay'], rel_db=-18, visual='cut to the cinematic REPLAY')] if m['replay'] is not None else []),
         dict(id='end', type='FINAL_REVEAL', sound='resolve_sting_final', t=round(S['end']['mark'], 3), rel_db=-11, visual='the logo')]
    json.dump({'version': S['id'], 'fps': SR.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 10, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1200:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', f'{trim:.2f}').stdout[-800:])
    json.dump({'moments': m, 'music_trim_db': round(trim, 2), 'music_under_voice_db': under, 'voice_cut_s': a.cut, 'voice_cut_level_db': round(quiet, 1),
               'voice': 'one continuous Nathaniel take, processed with voice-dynamics --preserve (alternative hook after the master left out)', 'track': json.load(open(f'{a.out}/music.report.json'))},
              open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
