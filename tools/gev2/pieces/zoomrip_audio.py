#!/usr/bin/env python3
"""Sound of ZOOM RIP ACTION (zoomrip.py): ONE continuous Nathaniel take (voice-dynamics --preserve), the licensed track under it, a gain envelope written by
the owner's brief (hook louder, explanation lower, a lift before the reveal, a hit on the rip screen, energy on the finish), sounds from the E2A Sound
Design Library only (handoff, both screens, the pass, the net). The library has no ball bounce and no shoes, and the owner rule forbids bounces: none are added.

    python3 tools/gev2/pieces/zoomrip_audio.py tools/gev2/pieces/stories/zoom-rip.json --voice take.wav --anim DIR --out DIR [--under 17]
    then: python3 tools/audio/e2a_audio_gate.py --events DIR/sfx/events.resolved.json --music DIR/bed.wav --mix DIR/mix.wav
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
from gev2.pieces import offball as O  # noqa: E402
from gev2.pieces import reads_audio as RA  # noqa: E402
from gev2.pieces import zoomrip as S2  # noqa: E402
from gev2.pieces.tactical21 import clip_at  # noqa: E402


def moments(r):
    sh = lambda k: r.shots[r.at[k]]
    at = lambda k, p: round(r.t(k) + clip_at(sh(k)['time'], p), 3)
    M = r.M
    hook = sh('hook')['time']
    return {'light': round(r.say('and') - 0.05, 3), 'hook_freeze': round(r.t('hook') + hook[-2][0], 3), 'rewind': r.t('rewind'),
            'pin': at('pin', M['contact.pin']), 'dho': at('handoff', M['dho.catch']), 'explain': round(r.say('The', a=8.0) - 0.3, 3),
            'watch': round(r.say('but') - 0.15, 3), 'rip': at('rip', M['contact.rip']), 'cut': r.t('cut'), 'feed': at('cut', M['feed.release']),
            'catch': at('payoff', M['feed.catch']), 'make': at('payoff', M['finish.make']), 'rewind2': r.t('rewind2'), 'recap': r.t('recap'),
            'end': round(r.say('ball.', a=25.0) + 0.3, 3)}


def curve(r):
    """voice-dynamics lines: the hook and the payoff at full presence, the explanation a little under"""
    S = json.load(open(os.path.join(ROOT, r.S['script'])))['lines']
    out = []
    for i, line in enumerate(S[:r.S.get('master_lines', 6)]):            # lines after these are the alternative hooks
        text = (line['text'] if isinstance(line, dict) else line[1]).replace('pindown', 'pin down')   # the STT writes it as two words
        for s in [x.strip() + '.' for x in text.replace('?', '.').split('.') if x.strip()]:
            out.append([s, 1.0 if i == 0 or 'finishes' in text or 'Zoom Rip.' in text else 0.6, 'ABCDEFGHI'[i % 9]])
    return out


def envelope(n, m, sr):
    """gain of the music bed (dB): hook full, explanation -3, "but watch" -6, a lift into the rip (hit at the contact), energy on the finish, recap calm"""
    keys = [(0.0, 1.5), (m['rewind'], 1.5), (m['rewind'] + 0.4, -1.5), (m['explain'], -1.5), (m['explain'] + 0.35, -3.0), (m['watch'], -3.0), (m['watch'] + 0.35, -6.0),
            (m['rip'] - 1.6, -6.0), (m['rip'] - 0.05, 0.5), (m['rip'] + 0.6, -1.0), (m['feed'] - 0.3, -1.0), (m['feed'], 1.5), (m['make'] + 0.6, 1.5),
            (m['rewind2'], 0.0), (m['recap'] + 0.3, -2.0), (m['end'] - 0.3, -2.0), (m['end'] + 0.3, 0.5), (n / sr, 0.5)]
    t = np.arange(n) / sr
    x = [k[0] for k in keys]
    assert all(b >= a for a, b in zip(x, x[1:])), keys
    return (10 ** (np.interp(t, x, [k[1] for k in keys]) / 20)).astype(np.float32)[:, None], keys


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True, help='the raw take (wav), from 0 s of the film')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--under', type=float, default=17.0)
    ap.add_argument('--track', default=None)
    ap.add_argument('--offset', type=float)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S, words = O.load(a.story)
    r = S2.Reel(S, a.anim, words)
    r.edit()
    end = S['cut']['last'] / S2.FPS
    m = moments(r)
    raw = f'{a.out}/take_master.wav'
    cut = S.get('voice_cut', 26.05)                                       # master = the take up to "...without the ball."; the alt hooks after it are for tests
    words = [w for w in words if w['end'] <= cut]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.voice, '-t', str(cut), '-af', f'afade=t=out:st={cut - 0.12}:d=0.12', '-ac', '1', '-ar', '48000', raw], check=True)
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    RA.voice(raw, a.out, told, {'curve': curve(r)}, end)
    track = os.path.join(ROOT, a.track or S.get('sound', {}).get('track', 'music/cinematic/cine-10.mp3'))
    hits = [m['hook_freeze'], m['rip'], m['feed'], m['end']]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits), '--end-card', round(end - 1.2, 2),
           '--match', track, '--out', f'{a.out}/bed0.wav', '--report', f'{a.out}/music.report.json', *(['--offset', a.offset] if a.offset is not None else []))
    B0 = RA.load(f'{a.out}/bed0.wav', 2)
    g, keys = envelope(len(B0), m, RA.SR)
    RA.save(B0 * g, f'{a.out}/bed.wav')
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    k = min(len(V), len(B))
    s = RA.speech(words, k)
    trim = (RA.loud(V[:k][s]) - a.under) - RA.loud(B0[:k][s])
    E = [dict(id='light', type='PLAYER_HIGHLIGHT', sound='click_precise_a', t=m['light'], rel_db=-18, visual='the light leaves the ball and finds the first screener'),
         dict(id='hook_freeze', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['hook_freeze'], rel_db=-15, visual='the hook stops as the pass leaves, before the catch'),
         dict(id='rewind', type='SECOND_READ', t=m['rewind'], rel_db=-19, visual='marked rewind to the first picture'),
         dict(id='pin', type='SCREEN_IMPACT', t=m['pin'], rel_db=-20, visual='the pindown meets the wing\'s defender (soft contact)'),
         dict(id='dho', type='PASS_REVEAL', sound='whoosh_quick_air', t=m['dho'], rel_db=-20, visual='the handoff'),
         dict(id='watch', type='DECISION_FREEZE', t=m['watch'], rel_db=-15, visual='"but watch the first screener": near stop, spotlight'),
         dict(id='rip', type='SCREEN_IMPACT', t=m['rip'], rel_db=-14, visual='the rip screen: the defender runs into it (hit)'),
         dict(id='feed', type='PASS_REVEAL', sound='whoosh_quick_a', t=m['feed'], rel_db=-16, visual='the pass leaves over the top'),
         dict(id='make', type='NET', t=round(m['make'] + 0.05, 3), rel_db=-17, visual='the lay-up goes in'),
         dict(id='end', type='FINAL_REVEAL', sound='resolve_sting_final', t=m['end'], rel_db=-12, visual='after the last word: ZOOM RIP ACTION and the logo')]
    json.dump({'version': S['id'], 'fps': S2.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 10, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1200:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', f'{trim:.2f}').stdout[-800:])
    json.dump({'moments': m, 'bed_envelope_db': keys, 'music_trim_db': round(trim, 2), 'music_under_voice_db': a.under, 'voice': 'one continuous Nathaniel take, processed with voice-dynamics --preserve',
               'track': json.load(open(f'{a.out}/music.report.json'))}, open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
