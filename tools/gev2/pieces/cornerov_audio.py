#!/usr/bin/env python3
"""Sound of the Zone Buster reel made with cornerov.py (E2A_ZB_07_Corner_Overload_23): ONE continuous Nathaniel take (the stretched take the words file was
measured on; processed with voice-dynamics --preserve: never cut, padded, moved or turned down), a licensed track at least 18 dB under the voice (brief), a few
sounds from the E2A library on frames the film knows. No ball bounce, no shoes, no crowd (owner rule 18 Nov 2026 + brief).

    python3 tools/gev2/pieces/cornerov_audio.py tools/gev2/pieces/stories/zb07-corner-overload.json --voice take_stretched.wav --anim DIR --out DIR     # -> DIR/mix.wav, DIR/sound.report.json
    then: python3 tools/audio/e2a_audio_gate.py --events DIR/sfx/events.resolved.json --music DIR/bed.wav --mix DIR/mix.wav
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools')]
from gev2.pieces import cornerov as CO  # noqa: E402
from gev2.pieces import shortroll as V1  # noqa: E402
from gev2.pieces import reads_audio as RA  # noqa: E402
from gev2.pieces.tactical21 import clip_at  # noqa: E402

TRACK = 'music/cinematic/cine-05.mp3'          # licensed library track (music/cinematic)


def moments(r):
    """film seconds of what the picture does (time maps of the shots)"""
    at = lambda k, p: round(r.t(k) + clip_at(r.shots[r.at[k]]['time'], p), 3)
    M, b = r.M, r.b
    xs = r.say(r.S['anchors']['screens'][0], a=r.freeze3[1])
    return {'hook_cut': r.t('formation'), 'draw': round(r.freeze3[0], 3), 'screen': round(xs - 0.1, 3), 'feed': at('cut', r.mk('feed', 'release')),
            'net': at('cut', b.make), 'replay': r.t('replay'), 'decision': round(r.t('replay') + clip_at(r.shots[r.at['replay']]['time'], r.mk('feed', 'release') - 0.02), 3),
            'ask': r.t('ask'), 'end': r.cut['end'] / CO.FPS}


def curve(S):
    """voice-dynamics lines: the hook line and the payoff at full presence, the rest a little under"""
    A = [line for _, line in json.load(open(os.path.join(ROOT, S['script'])))['lines']]
    out = []
    for i, block in enumerate(A):
        for s in [x.strip() + '.' for x in block.replace('?', '.').split('.') if x.strip()]:
            out.append([s, 1.0 if i in S.get('sound', {}).get('presence', (0, 5)) else 0.5, 'ABCDEFGH'[i]])
    return out


FLOOR = 18.5                                                                   # dB of music under the voice in the worst sentence (brief: at least 18, + a margin)


def sentence_gaps(V, B, words, trim):
    """[(start, end, text, dB of music under the voice)] for every sentence of the take (integrated loudness of the voice stem minus the trimmed bed inside it)"""
    out, cur = [], []
    for w in words:
        cur.append(w)
        if w['word'].rstrip().endswith(('.', '?', '!')) or w is words[-1]:
            i, j = int(cur[0]['start'] * RA.SR), int(cur[-1]['end'] * RA.SR)
            out.append((cur[0]['start'], cur[-1]['end'], ' '.join(x['word'] for x in cur), RA.loud(V[i:j]) - RA.loud(B[i:j] * 10 ** (trim / 20))))
            cur = []
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True, help='the stretched take (wav) the words file was measured on, from 0 s of the film')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--under', type=float, default=None, help='dB of the music under the voice while somebody speaks (brief: at least 18)')
    ap.add_argument('--track', default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S, words = V1.load(a.story)
    r = CO.Reel(S, a.anim, words)
    r.edit()
    m = moments(r)
    end = m['end']
    snd = S.get('sound', {})
    under = a.under if a.under is not None else snd.get('under', 19.5)
    assert under >= 18, 'brief: music at least 18 dB under the voice'
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    RA.voice(a.voice, a.out, told, {'curve': curve(S)}, end)                  # continuous: no cut, no gap
    track = os.path.join(ROOT, a.track or snd.get('track', TRACK))
    hits = [m['hook_cut'], m['draw'], m['net'], m['replay']]
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end, '--events', ','.join(f'{x:.2f}' for x in hits),
           '--end-card', m['ask'], '--match', track, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json')
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    k = min(len(V), len(B))
    s = RA.speech(words, k)
    trim = (RA.loud(V[:k][s]) - under) - RA.loud(B[:k][s])
    gaps = sentence_gaps(V[:k], B[:k], words, trim)                             # the brief's 18 dB holds for EVERY sentence, not only on average (ZB-04/ZB-03)
    low = min(g for *_, g in gaps)
    if low < FLOOR:
        trim -= FLOOR - low
        gaps = sentence_gaps(V[:k], B[:k], words, trim)
    for a0, a1, text, g in gaps:
        print(f'  {a0:6.2f}-{a1:6.2f}  music {g:4.1f} dB under the voice  {text}')
    E = [dict(id='hook_cut', type='HOOK_IMPACT', sound='impact_hook_sub_b', t=m['hook_cut'], rel_db=snd.get('hook_db', -14), visual='the hook stops before the outcome: cut to the formation from above'),
         dict(id='draw', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['draw'], rel_db=-17, visual='the picture stops as the bottom defender leaves the block (DRAW HIM OUT, the empty block lit)'),
         dict(id='screen', type='SCREEN_IMPACT', t=m['screen'], rel_db=-16, visual='"Five screens the middle": the screen bar appears on the middle man'),
         dict(id='net', type='NET', t=m['net'], rel_db=-10, visual='the lay-up falls through the ring'),
         dict(id='replay', type='SECOND_READ', t=m['replay'], rel_db=-18, visual='cut to the REPLAY from higher on the same side'),
         dict(id='ask', type='FINAL_REVEAL', sound='resolve_sting_final', t=m['ask'], rel_db=-12, visual='the question over the first picture of the hook')]
    json.dump({'version': S['id'], 'fps': CO.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 8, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1200:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2',
                 '--music-db', f'{trim:.2f}').stdout[-800:])
    json.dump({'moments': m, 'music_trim_db': round(trim, 2), 'music_under_voice_db': under, 'music_under_per_sentence_db': [[round(a0, 2), round(a1, 2), t, round(g, 1)] for a0, a1, t, g in gaps], 'voice': 'one continuous Nathaniel take (time-stretched 0.86, never regenerated), voice-dynamics --preserve',
               'track': json.load(open(f'{a.out}/music.report.json'))}, open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
