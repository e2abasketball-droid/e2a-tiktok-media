#!/usr/bin/env python3
"""MDS DEMO E — shared audio for the three skins (music + 7 SFX), -14 LUFS / TP <= -1 dBTP.

  python3 template/src/mds/demos/E/audio_demoE.py      (writes template/public/mds/demos/E/demoE_mix.wav, gitignored)

Music: music/e2a_music.py, track drive_a (style 'drive': four-on-the-floor kick, clap, snare, hats -> the drum kit has no
ball-bounce sample; the bounce one-shot defined in the kit is never placed by any style), --no-sfx (no squeak / swish /
crowd), --no-duck (no voice), --history '' (rotation log untouched). No voice in this demo.
SFX: only template/public/sfx/e2a/ (owner library). Times come from timeline.json (same scene math as DemoE.tsx).
Mix: sum, ONE fixed gain to -14 LUFS (ebur128 measurement), then a true-peak limiter; no compression.
"""
import json, os, subprocess, tempfile, re
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
PUB = os.path.join(ROOT, 'template', 'public')
OUTDIR = os.path.join(PUB, 'mds', 'demos', 'E')
SR = 48000

tl = json.load(open(os.path.join(HERE, 'timeline.json')))
FPS, TR = tl['fps'], tl['transition']['dur']
starts, at = {}, 0
for s in tl['scenes']:
    starts[s['id']] = at
    at += s['dur'] - (TR if s['transitionAfter'] else 0)
TOTAL = at / FPS
sec = lambda f: f / FPS
tr_mid = [sec(starts[n] + TR / 2) for n in ('team', 'stats', 'cta')]  # TransitionSeries: the transition spans starts[n]..starts[n]+TR; stripes cover the frame at mid

# 7 events (profile creative-studio: 5-10 per 40 s, <= 2 strong impacts, <= 2 risers)
EVENTS = [
    {'sound': 'whoosh_quick_a', 'anchor': 'peak', 't': tr_mid[0], 'rel': -14, 'visual': 'team-colour stripes cross (hook -> team intro)'},
    {'sound': 'whoosh_quick_a', 'anchor': 'peak', 't': tr_mid[1], 'rel': -14, 'visual': 'team-colour stripes (result -> stat bars)'},
    {'sound': 'whoosh_quick_a', 'anchor': 'peak', 't': tr_mid[2], 'rel': -14, 'visual': 'team-colour stripes (match-day -> CTA)'},
    {'sound': 'click_precise_a', 'anchor': 'onset', 't': sec(starts['stats'] + 8), 'rel': -18, 'visual': 'highlighted bar starts growing'},
    {'sound': 'click_precise_a', 'anchor': 'onset', 't': sec(starts['standings'] + 24), 'rel': -18, 'visual': 'club row highlight lands'},
    {'sound': 'reveal_bloom', 'anchor': 'onset', 't': sec(starts['matchday'] + 4), 'rel': -12, 'visual': 'MATCHDAY title rises'},
    {'sound': 'impact_reveal_tail', 'anchor': 'onset', 't': sec(starts['cta'] + 40), 'rel': -6, 'visual': 'BUILT BY E2A STUDIO lands'},
]


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw)


def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64).reshape(-1, 2)


def save(path, x):
    with tempfile.NamedTemporaryFile(suffix='.f32') as t:
        x.astype(np.float32).tofile(t.name)
        run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', t.name, '-c:a', 'pcm_s24le', path])


def ebur(path):
    out = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', out)[-1])
    tp = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', out)[-1])
    return I, tp


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    # placeholder "words": no narration; they only mark the end of the piece for the music plan (final hit on the CTA)
    words = [{'text': 'Intro.', 'start': 0.3, 'end': 0.8}, {'text': 'Cards.', 'start': 8.0, 'end': 8.5},
             {'text': 'Matchday.', 'start': 19.0, 'end': 19.5}, {'text': 'End.', 'start': TOTAL - 2.4, 'end': TOTAL - 1.9}]
    wpath = os.path.join(OUTDIR, 'music_words.json')
    json.dump(words, open(wpath, 'w'))
    music = os.path.join(OUTDIR, 'music_drive_a.mp3')
    info = run(['python3', os.path.join(ROOT, 'music', 'e2a_music.py'), '--words', wpath, '--story', 'tactical', '--track', 'drive_a',
                '--out', music, '--duration', f'{TOTAL:.3f}', '--drop-at', f'{sec(starts["team"]):.2f}', '--payoff-at', f'{sec(starts["cta"]):.2f}',
                '--history', '', '--no-duck', '--no-sfx']).stdout
    m = load(music)
    n = int(round(TOTAL * SR))
    m = np.pad(m, ((0, max(0, n - len(m))), (0, 0)))[:n]
    mI, _ = ebur(music)
    lib = {s['id']: s for s in json.load(open(os.path.join(PUB, 'sfx', 'e2a', 'library.json')))['sounds']}
    sfx = np.zeros_like(m)
    placed = []
    for e in EVENTS:
        s = lib[e['sound']]
        x = load(os.path.join(PUB, 'sfx', 'e2a', s['file']))
        off = s['measured']['peak_at_s'] if e['anchor'] == 'peak' else (s['duration_s'] if e['anchor'] == 'end' else 0.0)
        t0 = e['t'] - off
        # level: loudest 100 ms of the SFX relative to the music bed (library rel dB is vs a voice ~6 dB above the bed)
        g = 10 ** ((mI + e['rel'] + 6 - s['measured']['k_loud_db']) / 20)
        i0 = int(round(t0 * SR))
        a, b = max(0, i0), min(n, i0 + len(x))
        sfx[a:b] += x[a - i0:b - i0] * g
        placed.append({**e, 'start_s': round(t0, 3), 'gain_db': round(20 * np.log10(g), 2), 'file': 'template/public/sfx/e2a/' + s['file']})
    mix = m + sfx
    tmp = os.path.join(OUTDIR, 'mix_pre.wav')
    save(tmp, mix)
    I, tp = ebur(tmp)
    gain = -14.0 - I
    out = os.path.join(OUTDIR, 'demoE_mix.wav')
    # one fixed gain + true-peak limiter (ceiling -2.0 dBFS, 4x oversampled measurement by ebur128 afterwards)
    run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-af', f'volume={gain:.2f}dB,alimiter=limit={10 ** (-2.0 / 20):.4f}:level=false:attack=5:release=60',
         '-ar', str(SR), '-c:a', 'pcm_s24le', out])
    I2, tp2 = ebur(out)
    report = {'music': json.loads(info), 'events': placed, 'n_events': len(placed), 'total_s': round(TOTAL, 3),
              'pre_gain_I': I, 'gain_db': round(gain, 2), 'final_I_lufs': I2, 'final_tp_dbtp': tp2, 'out': out}
    json.dump(report, open(os.path.join(OUTDIR, 'audio_report.json'), 'w'), indent=1)
    os.remove(tmp)
    print(json.dumps({k: report[k] for k in ('n_events', 'total_s', 'gain_db', 'final_I_lufs', 'final_tp_dbtp')}, indent=1))


if __name__ == '__main__':
    main()
