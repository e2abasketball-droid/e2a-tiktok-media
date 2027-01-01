#!/usr/bin/env python3
"""Sound of ZONE BUSTERS 12 · Corner Overload 32 (zb12.py): ONE continuous Nathaniel take from 0 s of the film (processed with voice-dynamics --preserve: never padded, moved, cut or turned
down), an original E2A track (music/cinematic, made once with the E2A ElevenLabs Music account) at least 18 dB under the voice while he speaks (up by `sound.tail.db` after the
last word, so the replay and the question are not left in near silence), and a few sounds of the E2A library on frames the
film knows. No ball bounce, no shoes, no crowd (owner rule 18 Nov 2026; the brief asked for them, the standing rule wins).

    python3 tools/gev2/pieces/zb12_audio.py tools/gev2/pieces/stories/zb12-corner-overload.json --voice take.wav --anim DIR --out DIR      # -> DIR/mix.wav, DIR/sound.report.json
    (take.wav = the raw take, 48 kHz; story sound.tempo / sound.lead_trim slow it to the brief's 165-180 words a minute, the words file has the times after that)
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
from gev2.pieces import zb12 as Z  # noqa: E402
from gev2.pieces import reads_audio as RA  # noqa: E402

TRACK = 'music/cinematic/cine-09.mp3'


def moments(r):
    M, b, A = r.M, r.b, r.A
    hit = next(k for k in ('screen', 'finish') if r.p0(k) <= M['contact.pin'] <= r.p1(k))           # the shot that shows X4 running into 4
    return {'freeze': round(A['freeze'], 3), 'space': round(r.say('with') + 0.05, 3), 'contact': round(r.film(hit, M['contact.pin']), 3), 'net': round(r.film('finish', b.make), 3),
            'replay': round(r.t('replay'), 3), 'question': round(r.t('last') + 0.1, 3), 'end': round(r.t('end'), 3)}


def curve(S):
    """voice-dynamics lines: the hook line and the screen line at full presence, the rest a little under"""
    A = [line for _, line in json.load(open(os.path.join(ROOT, S['script'])))['lines']]
    out = []
    for i, block in enumerate(A):
        for s in [x.strip() + '.' for x in block.replace('?', '.').split('.') if x.strip()]:
            out.append([s, 1.0 if i in S.get('sound', {}).get('presence', (0, 4)) else 0.5, 'ABCDEFGH'[i]])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--voice', required=True, help='the raw take (wav), from 0 s of the film')
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--under', type=float, default=None, help='dB of the music under the voice while he speaks (brief: at least 18)')
    ap.add_argument('--track', default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S, words = SR.load(a.story)
    r = Z.Reel(S, a.anim, words)
    r.edit()
    end = S['cut']['end'] / SR.FPS
    m = moments(r)
    under = a.under if a.under is not None else S.get('sound', {}).get('under', 19.0)
    assert under >= 18.0, 'the brief wants the music at least 18 dB under the voice'
    told = f'{a.out}/words.json'
    json.dump([{**w, 'text': w['word']} for w in words], open(told, 'w'))
    snd, voice_in = S.get('sound', {}), a.voice
    if snd.get('tempo'):                                                                       # the brief wants 165-180 words a minute: the ONE take is slowed (never regenerated), pitch kept
        voice_in = f'{a.out}/take.tempo.wav'
        # atempo (WSOLA) by default: measured on this take at 0.935 it keeps pitch (169.0 Hz = raw), level (+0.2 LU) and the attacks of the consonants (onsets -1 %);
        # rubberband (formant preserved) lost 0.9 LU, +1.2 Hz and 18 % of the onset sharpness (ZB-09 found the same at 0.87). Both follow the same time line within 6 ms
        algo = snd.get('tempo_filter', 'atempo')
        filt = f"atempo={snd['tempo']}" if algo == 'atempo' else f"rubberband=tempo={snd['tempo']}:formant=preserved"
        RA.run('ffmpeg', '-v', 'error', '-y', '-i', a.voice, '-af', f"{filt},atrim=start={snd.get('lead_trim', 0.0)},asetpts=PTS-STARTPTS",
               '-ar', str(RA.SR), '-ac', '1', '-c:a', 'pcm_s24le', voice_in)
    RA.voice(voice_in, a.out, told, {'curve': curve(S)}, end)                                  # continuous: no cut, no gap
    track = os.path.join(ROOT, a.track or S.get('sound', {}).get('track', TRACK))
    RA.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', track, '--voice', f'{a.out}/voice.wav', '--duration', end,
           '--events', ','.join(f'{m[k]:.2f}' for k in ('freeze', 'net', 'replay')), '--end-card', round(m['question'], 2),
           '--match', track, '--out', f'{a.out}/bed.wav', '--report', f'{a.out}/music.report.json')
    V, B = RA.load(f'{a.out}/voice.wav', 2), RA.load(f'{a.out}/bed.wav', 2)
    T0 = S.get('sound', {}).get('tail', {'db': 8.0, 'ramp': 0.6})                          # after the last word the music carries the replay and the question: up by `db`
    t0 = max(w['end'] for w in words) + T0.get('after', 0.05)
    if T0.get('db'):
        x = np.arange(len(B)) / RA.SR
        g = 10 ** (T0['db'] * np.clip((x - t0) / T0['ramp'], 0, 1) / 20)
        B = (B * g[:, None]).astype(np.float32)                                        # kept in float: tactical-music-bed writes crests over 1.0 and the lift adds
        # 8 dB, so saving the lifted bed here (24-bit) clipped 28,599 samples under the replay and the question (ZB-06/03/14): saved below, at its mix level
    k = min(len(V), len(B))
    s = RA.speech(words, k)
    trim = (RA.loud(V[:k][s]) - under) - RA.loud(B[:k][s])
    # the brief: music at least 18 dB under the voice. Checked PER SENTENCE as well (in other reels an average of 19 dB hid sentences at 15.7-17.8 dB):
    # the bed goes down by what the worst sentence lacks from `sentence_min_db`
    target, sent, cur = S.get('sound', {}).get('sentence_min_db', 18.5), [], []
    for w in words:
        cur.append(w)
        if w['word'].rstrip().endswith(('.', '?', '!')) or w is words[-1]:
            sent.append((cur[0]['start'], cur[-1]['end'], ' '.join(x['word'] for x in cur)))
            cur = []
    gaps = lambda tr: [(txt, round(RA.loud(V[int(a0 * RA.SR):int(a1 * RA.SR)]) - RA.loud(B[int(a0 * RA.SR):int(a1 * RA.SR)] * 10 ** (tr / 20)), 2)) for a0, a1, txt in sent]
    per = gaps(trim)
    low_db = min(g for _, g in per)
    if low_db < target:
        trim -= target - low_db
        per = gaps(trim)
    # ... and in every 3 s window of speech (the EBU short-term length; speech samples only): sentences >= 18.5 still left a window that straddles
    # "defenders. / One has to close out" at 17.2 dB (ZB-05 found the same). The bed goes down by what the worst window lacks from `window_min_db`
    wtarget = S.get('sound', {}).get('window_min_db', 18.2)
    def windows(tr):
        out, t, G = [], words[0]['start'], 10 ** (tr / 20)
        while t + 3.0 <= words[-1]['end'] + 1e-9:
            i0, i1 = int(t * RA.SR), int((t + 3.0) * RA.SR)
            sm = s[i0:i1]
            if sm.sum() > RA.SR * 0.5:
                out.append((round(t, 2), round(RA.loud(V[i0:i1][sm]) - RA.loud(B[i0:i1][sm] * G), 2)))
            t += 0.1
        return out
    win = windows(trim)
    wlow = min(g for _, g in win)
    if wlow < wtarget:
        trim -= wtarget - wlow
        per, win = gaps(trim), windows(trim)
    wmin = min(win, key=lambda x: x[1])
    print('music under the voice per sentence (dB):', per)
    print(f'music under the voice, worst 3 s window of speech: {wmin[1]} dB at {wmin[0]} s; over all speech {RA.loud(V[:k][s]) - RA.loud(B[:k][s] * 10 ** (trim / 20)):.2f} dB')
    B = (B * 10 ** (trim / 20)).astype(np.float32)                                     # the bed AT ITS MIX LEVEL: nothing clips on disk, and the gate (G5b) sees the real bed
    peak = float(np.abs(B).max())
    assert peak < 0.99, f'the bed peaks at {peak:.3f} at its mix level: it would clip on disk'
    RA.save(B, f'{a.out}/bed.wav')
    E = [dict(id='freeze', type='DECISION_FREEZE', sound='shutter_soft_b', t=m['freeze'], rel_db=-16, visual='the picture stops at X4\'s decision, the bar of the screen'),
         dict(id='space', type='SPACE_REVEAL', t=m['space'], rel_db=-18, visual='the free floor at the right block lights up'),
         dict(id='contact', type='SCREEN_IMPACT', t=m['contact'], rel_db=-17, visual='X4 runs into 4 as the picture runs again'),
         dict(id='net', type='NET', t=m['net'], rel_db=-10, visual='the lay-up falls through the ring'),
         dict(id='replay', type='SECOND_READ', t=m['replay'], rel_db=-19, visual='cut to the REPLAY from above'),
         dict(id='end', type='FINAL_REVEAL', sound='resolve_sting_final', t=round(S['end']['mark'], 3), rel_db=-12, visual='the question and the logo')]
    # story sound.rel {id: rel_db} overrides the levels above. Check audibility in each effect's CLEAREST 1/3-octave band over its loudest 80 ms against
    # voice + bed (a 0.5 s broadband window reads 10-20 dB too low, ZB-13): with these levels, on the bed at its mix level, the effects sit +1 to +12 dB
    # there; the net is the subtlest (-1.5 dB under "to the rim"), raise it here if a listener misses it
    for e in E:
        e['rel_db'] = S.get('sound', {}).get('rel', {}).get(e['id'], e['rel_db'])
    json.dump({'version': S['id'], 'fps': SR.FPS, 'voice': f'{a.out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 10, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': E},
              open(f'{a.out}/events.json', 'w'), indent=1)
    T = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(RA.run('python3', T, 'render', f'{a.out}/events.json', '--out', f'{a.out}/sfx').stdout[-1200:])
    print(RA.run('python3', T, 'mix', '--voice', f'{a.out}/voice.wav', '--music', f'{a.out}/bed.wav', '--sfx', f'{a.out}/sfx/sfx_sum.wav', '--out', f'{a.out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', '0').stdout[-800:])
    json.dump({'moments': m, 'music_trim_db': round(trim, 2), 'music_trim_in_bed': True, 'bed_peak': round(peak, 4), 'music_under_voice_db': under,
               'music_under_voice_per_sentence_db': per, 'sentence_min_db': target, 'music_under_voice_worst_3s_window_db': list(wmin), 'window_min_db': wtarget, 'music_tail': {**T0, 'from_s': round(t0, 3)},
               'voice': 'one continuous Nathaniel take (flow PNLf2IWqHGbl4KznCLxo, generation AHQpSCYHM1PnxNcGF55d)' + (f", slowed to tempo {snd['tempo']} (ffmpeg {snd.get('tempo_filter', 'atempo')}), first {snd.get('lead_trim', 0.0)} s of silence cut" if snd.get('tempo') else '') + ', processed with voice-dynamics --preserve', 'track': json.load(open(f'{a.out}/music.report.json'))},
              open(f'{a.out}/sound.report.json', 'w'), indent=1)
    print(json.dumps(m))


if __name__ == '__main__':
    main()
