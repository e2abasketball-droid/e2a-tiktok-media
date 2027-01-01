#!/usr/bin/env python3
"""Sound of E2A-ZB-13-Slide (zb13.py): ONE continuous Nathaniel take (205 wpm as spoken: slowed once to 178 wpm with a formant-preserving time stretch, the brief
asks 165-180; its lead trimmed (story `voice_lead`) so "One" starts at 0.10 s; processed with voice-dynamics --preserve: never padded, moved or cut inside), a licensed track at least 18 dB under the voice (brief),
five sounds from the E2A library on frames the film knows (the cut to the formation and the dashed 3 -> 1 line stay silent: the
voice carries the first, the replay whoosh 0.2 s earlier the second; 5 events in 21 s = the density guide of rule 12). No ball bounce, no shoes, no crowd (owner rule 18 Nov 2026; the brief's bounce/sneaker/crowd SFX are
left out on purpose); the net only because the library has it.

    python3 tools/gev2/pieces/zb13_audio.py tools/gev2/pieces/stories/zb13-slide.json --voice take-178.wav --anim DIR --plays DIR --out DIR     # -> DIR/mix.wav, DIR/sound.report.json
    then: python3 tools/audio/e2a_audio_gate.py --events DIR/events.resolved.json --music DIR/bed.wav --mix DIR/mix.wav

take-178.wav (committed as template/public/zb13slide/take-178.flac) = ffmpeg -i take-nathaniel.mp3 -af "aresample=48000,rubberband=tempo=0.865:transients=mixed:detector=soft:formant=preserved:pitchq=quality:window=standard" -c:a pcm_s24le
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools')]
from gev2.pieces import reads as RD  # noqa: E402
from gev2.pieces import reads_audio as RA  # noqa: E402
from gev2.pieces import shortroll as SR  # noqa: E402
from gev2.pieces import zb13 as Z  # noqa: E402
from gev2.pieces.tactical21 import clip_at  # noqa: E402



def moments(r):
    sh = lambda k: r.shots[r.at[k]]
    at = lambda k, p: round(r.t(k) + clip_at(sh(k)['time'], p), 3)
    M, b = r.M, r.b
    return {'formation': r.t('formation'), 'freeze': r.t('read'), 'pass': at('finish', M['feed.release']), 'net': at('finish', b.make),
            'replay': r.t('replay'), 'other_read': round(r.replay_hold[0] + 0.02, 3), 'ask': round(r.t('ask') + 0.02, 3)}


def curve(S):
    """voice-dynamics lines: the hook and the read at full presence, the rest a little under"""
    A = [line for _, line in json.load(open(os.path.join(ROOT, S['script'])))['lines']]
    pres = S.get('sound', {}).get('presence', (0, 3))
    return [[x.strip() + ('.' if not x.strip().endswith('.') else ''), 1.0 if i in pres else 0.5, 'ABCDEFGH'[i]] for i, x in enumerate(A)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True, help='the stretched take (wav)')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--plays')
    ap.add_argument('--out', required=True)
    ap.add_argument('--under', type=float, default=None, help='dB of the music under the voice while somebody speaks (brief: >= 18)')
    ap.add_argument('--track', default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    RD.FIRST = a.plays
    S, words = SR.load(a.story)
    r = Z.Reel(S, a.anim, words)
    r.edit()
    end = S['cut']['last'] / SR.FPS
    m = moments(r)
    under = a.under if a.under is not None else S.get('sound', {}).get('under', 18.5)
    LEAD = S.get('voice_lead', 0.10)                                   # seconds of the stretched take left out before the film starts
    v = RA.load(a.voice)
    i0 = int(round(LEAD * RA.SR))
    lead_db = 20 * np.log10(float(np.sqrt(np.mean(v[:i0] ** 2))) + 1e-9)
    assert lead_db < -45, f'the trimmed lead is not silence: {lead_db:.1f} dB'
    v = v[i0:].copy()
    f = int(0.005 * RA.SR)
    v[:f] *= np.linspace(0, 1, f, dtype=np.float32)[:, None]
    RA.save(v, f'{a.out}/take_master.wav')
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    RA.voice(f'{a.out}/take_master.wav', a.out, told, {'curve': curve(S)}, end)          # continuous: no cut inside the take, no gap
    track = os.path.join(ROOT, a.track or S.get('sound', {}).get('track', 'music/cinematic/cine-06.mp3'))
    hits = [m['freeze'], m['net'], m['replay']]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits),
           '--end-card', round(end - 1.2, 2), '--match', track, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json')
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    k = min(len(V), len(B))
    s = RA.speech(words, k)
    trim = (RA.loud(V[:k][s]) - under) - RA.loud(B[:k][s])
    E = [dict(id='freeze', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['freeze'], rel_db=-16, visual='the picture stops on the runner\'s decision: WAIT'),
         dict(id='pass', type='SPACE_REVEAL', t=m['pass'], rel_db=-18, visual='the quick pass leaves the corner over the runner'),
         dict(id='net', type='NET', t=m['net'], rel_db=-10, visual='the bank layup falls through the ring'),
         dict(id='replay', type='SECOND_READ', t=m['replay'], rel_db=-19, visual='cut to the REPLAY from above'),
         dict(id='ask', type='FINAL_REVEAL', t=m['ask'], rel_db=-13, visual='the question appears over the runner\'s first step')]
    json.dump({'version': S['id'], 'fps': SR.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 10, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1400:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2',
                 '--music-db', f'{trim:.2f}').stdout[-900:])
    json.dump({'moments': m, 'music_trim_db': round(trim, 2), 'music_under_voice_db': under, 'voice_lead_trimmed_s': LEAD, 'voice_lead_level_db': round(lead_db, 1),
               'voice': f"one continuous Nathaniel take (eleven_v4), time-stretched once (rubberband tempo {S.get('voice_tempo')}, formant preserved), processed with voice-dynamics --preserve",
               'track': json.load(open(f'{a.out}/music.report.json'))}, open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
