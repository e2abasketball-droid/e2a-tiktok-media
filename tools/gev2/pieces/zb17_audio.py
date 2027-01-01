#!/usr/bin/env python3
"""Sound of Zone Busters 17, SEAN MILLER MISMATCH vs 1-3-1 (zb17.py). ONE continuous Nathaniel take (never regenerated): stretched once and evenly to
the pace of the brief (rubberband, story `voice_tempo` 0.935 = 179 words a minute, formants kept) and opened so that the first word starts inside 0.12 s
(story `voice_lead`), then voice-dynamics --preserve (never padded, moved or turned down). The licensed track (story sound.track, generated once with
the E2A ElevenLabs music account) sits `sound.under` dB (brief: 18 or more) under the voice while he speaks. Six sounds from the E2A library, each one
on a frame that the film knows. No ball bounce, no shoes, no crowd (owner rule 18 Nov 2026): the brief's bounce / sneaker / crowd bed is left out on purpose.

    python3 tools/gev2/pieces/zb17_audio.py tools/gev2/pieces/stories/zb17-sean-miller.json --anim DIR --out DIR      # -> DIR/mix.wav, DIR/sound.report.json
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
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools'), HERE]
import zb17 as Z  # noqa: E402
from gev2.pieces import reads_audio as RA  # noqa: E402

TAKE = 'template/public/zb17/take-nathaniel.mp3'      # the one take (flow VLPUCvjKJAkzTX2ad6Pj, generation 2epPuJ4Pw8f0yXijXFp1)


def moments(r):
    """film seconds of what the sounds sit on"""
    M, b = r.M, r.b
    hold = lambda k: round(r.t(k) + next(u[0] for u, v in zip(r.shots[r.at[k]]['time'], r.shots[r.at[k]]['time'][1:]) if abs(v[1] - u[1]) < 0.01), 3)
    rings = next(f for f in r.shots[r.at['rim']].get('floor', []) if f['painter'] == 'mismatch')
    mark = next(L for L in r.layers() if L['type'] == 'mark')
    return {'read_freeze': hold('read'), 'mismatch': round(r.t('rim') + rings['clip'][0], 3), 'net': round(r.film('finish', b.make), 3),
            'replay': round(r.t('replay'), 3), 'alternative': hold('replay'), 'logo': round(mark['t0'], 3), 'feed': round(r.film('finish', M['feed.release']), 3)}


def curve(S):
    """voice-dynamics lines: the question and the read at full presence (story sound.presence), the rest a little under"""
    A = [line for _, line in json.load(open(os.path.join(ROOT, S['script'])))['lines']]
    pres = S.get('sound', {}).get('presence', (0, 4))
    return [[s.strip() + ('?' if s.strip().startswith('How') else '.'), 1.0 if i in pres else 0.5, 'ABCDEFGH'[i]]
            for i, block in enumerate(A) for s in block.replace('?', '.').split('.') if s.strip()]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--voice', default=None, help='the raw take (default: ' + TAKE + ')')
    ap.add_argument('--under', type=float, default=None, help='dB of the music under the voice while he speaks (brief: 18 or more)')
    ap.add_argument('--track', default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S, words = Z.load(a.story)
    r = Z.Reel(S, a.anim, words)
    r.edit()
    end = S['cut']['last'] / Z.FPS
    m = moments(r)
    under = a.under if a.under is not None else S.get('sound', {}).get('under', 18.5)
    assert under >= 18, 'the brief asks the music at least 18 dB under the voice'
    # 1 voice: one even stretch of the whole take (no word moved against another), then the lead is opened
    k, lead = S.get('voice_tempo', 1.0), S.get('voice_lead', 0.0)
    src = os.path.join(ROOT, a.voice or TAKE)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', f'rubberband=tempo={k}:transients=mixed:formant=preserved:pitchq=quality:window=standard',
                    '-ar', str(RA.SR), '-ac', '1', '-c:a', 'pcm_s24le', f'{a.out}/take_tempo.wav'], check=True)
    v = RA.load(f'{a.out}/take_tempo.wav')
    i = int(round(lead * RA.SR))
    opened = 20 * np.log10(float(np.sqrt(np.mean(v[:i] ** 2))) + 1e-9) if i else -120.0
    assert opened < -45, f'the lead that is cut is not silence: {opened:.1f} dB'
    v = v[i:]
    RA.save(v, f'{a.out}/take_master.wav')
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    assert words[0]['start'] <= 0.12, f'first word at {words[0]["start"]} s (brief: within 0.12 s)'
    RA.voice(f'{a.out}/take_master.wav', a.out, told, {'curve': curve(S)}, end)
    # 2 music
    track = os.path.join(ROOT, a.track or S.get('sound', {}).get('track', 'music/cinematic/cine-10.mp3'))
    hits = [m['read_freeze'], m['net'], m['replay']]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits),
           '--end-card', round(end - 1.2, 2), '--match', track, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json')
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    n = min(len(V), len(B))
    s = RA.speech(words, n)
    trim = (RA.loud(V[:n][s]) - under) - RA.loud(B[:n][s])
    # 3 sounds: six, each on a frame of the film (no bounce, no shoes, no crowd)
    E = [dict(id='read_freeze', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['read_freeze'], rel_db=-16, visual='"stays with Three": the picture stops on X5 with the shooter, free floor around Five'),
         dict(id='mismatch', type='SPACE_REVEAL', t=m['mismatch'], rel_db=-17, visual='"under the rim": the size rings open under Five and the smaller defender'),
         dict(id='net', type='NET', t=m['net'], rel_db=-10, visual='the short finish falls through the ring'),
         dict(id='replay', type='SECOND_READ', t=m['replay'], rel_db=-18, visual='cut to the REPLAY from above, same side'),
         dict(id='alternative', type='OPTION_ACCENT', t=m['alternative'], rel_db=-16, visual='held catch: the one dashed line of the other read, Five to Three at the elbow'),
         dict(id='logo', type='FINAL_REVEAL', sound='resolve_sting_final', t=m['logo'], rel_db=-11, visual='the E2A mark under the final question')]
    json.dump({'version': S['id'], 'fps': Z.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 10, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1200:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', f'{trim:.2f}').stdout[-800:])
    wpm = len(words) / (words[-1]['end'] - words[0]['start']) * 60
    json.dump({'moments': m, 'music_trim_db': round(trim, 2), 'music_under_voice_db': under, 'voice_tempo': k, 'voice_lead_s': lead, 'lead_level_db': round(opened, 1),
               'words': len(words), 'words_per_minute': round(wpm, 1), 'first_word_s': words[0]['start'], 'last_word_end_s': words[-1]['end'],
               'voice': 'one continuous Nathaniel take, one even rubberband stretch, voice-dynamics --preserve', 'track': json.load(open(f'{a.out}/music.report.json'))},
              open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m), f'{wpm:.1f} wpm')


if __name__ == '__main__':
    main()
