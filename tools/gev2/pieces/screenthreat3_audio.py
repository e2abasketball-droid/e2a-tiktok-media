#!/usr/bin/env python3
"""Sound of the V003 edit (screenthreat3.py): ONE continuous Nathaniel take (voice-dynamics --preserve), the licensed track under it, a gain envelope
written by the brief (the music steps back while the help is explained, dips again on "Now, watch the screener", comes back on the second cut and the two reads),
sounds from the E2A Sound Design Library on the screen, the screener's turn, the 2 v 1, both passes and both makes. No ball bounce and no shoes (owner rule; gate G12).

    python3 tools/gev2/pieces/screenthreat2_audio.py tools/gev2/pieces/stories/ltu-double-cut-v003.json --voice take.wav --anim DIR --out DIR [--under 17]
    then: python3 tools/audio/e2a_audio_gate.py --events DIR/events.resolved.json --music DIR/bed.wav --mix DIR/mix.wav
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
from gev2.pieces import screenthreat3 as S2  # noqa: E402
from gev2.pieces.tactical21 import clip_at  # noqa: E402


def moments(r):
    sh = lambda k: r.shots[r.at[k]]
    at = lambda k, p: round(r.t(k) + clip_at(sh(k)['time'], p), 3)
    M, MB = r.M, r.MB
    return {'rewind': r.t('rewind'), 'screen': at('screen', M['contact.scr']), 'help': r.t('help'), 'watch': r.t('watch'),
            'turn': at('dive', M['dive.start']) if clip_at(sh('dive')['time'], M['dive.start']) > 0.05 else round(r.say('turns') - 0.05, 3),
            'dive_end': r.t('twovone'), 'twovone': round(r.say('one', a=r.t('twovone')) - 0.1, 3), 'opta': r.t('opta'),
            'feedA': at('opta', M['feed.release']), 'makeA': at('opta', r.A.make), 'rewind2': r.t('rewind2'),
            'feedB': at('optb', MB['feed.release']), 'makeB': at('optb', r.B.make), 'recap': r.t('recap'), 'end': round(r.say('differently.') + 0.3, 3)}


def curve(r):
    """voice-dynamics lines: hook and reveal at full presence, explanation a little under, the call to action calm"""
    S = json.load(open(os.path.join(ROOT, r.S['script'])))['lines']
    out = []
    for i, (_, block) in enumerate(S):
        for s in [x.strip() + '.' for x in block.replace('?', '.').split('.') if x.strip()]:
            out.append([s, 1.0 if i in (0, 2, 3, 5) else 0.6, 'ABCDEFGH'[i]])
    return out


def envelope(n, m, sr):
    """gain of the music bed (dB) along the film: the brief's dips and lift, 0.35 s ramps"""
    keys = [(0.0, 0.0), (m['help'] - 0.35, 0.0), (m['help'], -3.0), (m['watch'] - 0.1, -3.0), (m['watch'] + 0.25, -6.0), (m['turn'] - 0.2, -6.0),
            (m['turn'] + 0.3, 1.5), (m['dive_end'], 1.5), (m['dive_end'] + 0.4, -1.0), (m['opta'], -1.0), (m['opta'] + 0.4, 0.5), (m['recap'], 0.5), (m['recap'] + 0.4, 0.0), (n / sr, 0.0)]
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
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.voice, '-ac', '1', '-ar', '48000', raw], check=True)
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    RA.voice(raw, a.out, told, {'curve': curve(r)}, end)
    track = os.path.join(ROOT, a.track or S.get('sound', {}).get('track', 'music/cinematic/cine-10.mp3'))
    hits = [m['twovone'], m['rewind2'], m['end']]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits), '--end-card', round(end - 1.2, 2),
           '--match', track, '--out', f'{a.out}/bed0.wav', '--report', f'{a.out}/music.report.json', *(['--offset', a.offset] if a.offset is not None else []))
    B0 = RA.load(f'{a.out}/bed0.wav', 2)
    g, keys = envelope(len(B0), m, RA.SR)
    RA.save(B0 * g, f'{a.out}/bed.wav')
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    k = min(len(V), len(B))
    s = RA.speech(words, k)
    trim = (RA.loud(V[:k][s]) - a.under) - RA.loud(B0[:k][s])
    E = [dict(id='rewind', type='SECOND_READ', t=m['rewind'], rel_db=-19, visual='marked rewind to the Horns picture'),
         dict(id='screen', type='SCREEN_IMPACT', t=m['screen'], rel_db=-15, visual='the back screen meets #7'),
         dict(id='turn', type='PLAYER_HIGHLIGHT', sound='click_precise_a', t=m['turn'], rel_db=-18, visual='#8 turns to the rim'),
         dict(id='twovone', type='DECISION_FREEZE', t=m['twovone'], rel_db=-15, visual='2 VS 1: the picture nearly stops'),
         dict(id='feedA', type='PASS_REVEAL', sound='whoosh_quick_a', t=m['feedA'], rel_db=-16, visual='read A: the lob to #8'),
         dict(id='makeA', type='NET', t=round(m['makeA'] + 0.03, 3), rel_db=-17, visual='read A: the layup goes in'),
         dict(id='rewind2', type='SECOND_READ', t=m['rewind2'], rel_db=-19, visual='marked rewind to the same decision'),
         dict(id='feedB', type='PASS_REVEAL', sound='whoosh_quick_air', t=m['feedB'], rel_db=-16, visual='read B: the pass to #4'),
         dict(id='makeB', type='NET', t=round(m['makeB'] + 0.03, 3), rel_db=-17, visual='read B: the layup goes in'),
         dict(id='end', type='FINAL_REVEAL', sound='resolve_sting_final', t=m['end'], rel_db=-11, visual='after the last word: the logo')]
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
