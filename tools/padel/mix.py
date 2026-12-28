"""E2A Padel Studio: sound of a film. Everything the picture does is heard on its frame.

    python3 tools/padel/mix.py <id>.audio.json <audio dir> <out.wav> [--stems dir]

<audio dir>: voice-raw.mp3, music.mp3, hits.mp3, bounce.mp3, glass.mp3, steps.mp3, room.mp3 (ElevenLabs, generated for this project).
Voice: one take, cut only between sentences (edit001.py VOICE), never stretched. Ball bounces are allowed in this film by the
owner's brief of 2026-12-28 (exception to the rule of the E2A basketball reels). -14 LUFS, true peak <= -1 dBTP.
"""
import argparse
import json
import os
import subprocess

import numpy as np

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, '..', '..', 'template', 'public', 'sfx', 'e2a')
rng = np.random.default_rng(7)
db = lambda x: 10 ** (x / 20)
VOICE_TONE = 'highpass=f=85,equalizer=f=280:t=q:w=1.0:g=-2,equalizer=f=3000:t=q:w=1.2:g=3,equalizer=f=7500:t=q:w=1.5:g=-1,deesser=i=0.35,acompressor=threshold=-20dB:ratio=2:attack=8:release=140:makeup=1.5'


def dec(path, af=None, ch=2):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, *(['-af', af] if af else []), '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, ch).astype(np.float64).copy()


def enc(x, path, af=None):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', *(['-af', af] if af else []), '-c:a', 'pcm_s24le', '-ar', str(SR), path], input=x.astype(np.float32).tobytes(), check=True)


def loud(path):
    s = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    s = s[s.rfind('Summary:'):]
    v = lambda k: float(s.split(k)[1].split()[0])
    return {'I': v('I:'), 'LRA': v('LRA:'), 'TP': v('Peak:')}


def smooth(x, ms):
    n = max(1, int(SR * ms / 1000))
    k = np.hanning(n + 2)[1:-1]
    return np.convolve(np.pad(x, n, mode='edge'), k / k.sum(), mode='same')[n:-n]


def fades(x, a, b):
    x = x.copy()
    n, m = int(a * SR), int(b * SR)
    if n:
        x[:n] *= np.linspace(0, 1, n)[:, None]
    if m:
        x[-m:] *= np.linspace(1, 0, m)[:, None] ** 1.5
    return x


def slow(x, r):
    """the same sound played slower and lower"""
    n = int(len(x) / r)
    i = np.arange(n) * r
    return np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in range(x.shape[1])], -1)


def lowpass(x, f):
    X = np.fft.rfft(x, axis=0)
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / (1 + (fr / f) ** 4)[:, None] ** 0.5, len(x), axis=0)


class Bus:
    def __init__(self, dur):
        self.x = np.zeros((int(dur * SR), 2))

    def add(self, s, t, g=1.0, pan=0.0):
        i = int(round(t * SR))
        if i < 0:
            s, i = s[-i:], 0
        n = min(len(s), len(self.x) - i)
        if n > 0:
            self.x[i:i + n] += s[:n] * g * np.array([min(1, 1 - pan), min(1, 1 + pan)])


def takes(d):
    """single sounds cut out of the generated clips: (file, onset, length)"""
    cut = lambda f, t, L, pre=0.004: fades(dec(os.path.join(d, f))[int((t - pre) * SR):int((t - pre + L) * SR)], 0.002, L * 0.45)
    onset = lambda f, t: refine(dec(os.path.join(d, f), ch=1)[:, 0], t)
    norm = lambda x: x / np.abs(x).max()
    return {'hit': [norm(cut('hits.mp3', onset('hits.mp3', t), 0.42)) for t in (1.5, 4.1)], 'bounce': [norm(cut('bounce.mp3', onset('bounce.mp3', t), 0.30)) for t in (0.81, 1.73, 2.39)],
            'glass': [norm(cut('glass.mp3', onset('glass.mp3', 0.78), 0.75))], 'step': [norm(cut('steps.mp3', onset('steps.mp3', t), 0.24)) for t in (1.0, 1.63, 2.36, 3.51, 4.11, 5.88, 6.94)]}


def refine(x, t):
    """first sample over 12 % of the peak around the coarse onset"""
    a, b = int((t - 0.05) * SR), int((t + 0.12) * SR)
    e = np.abs(x[max(0, a):b])
    return (max(0, a) + int(np.argmax(e > 0.12 * e.max()))) / SR


def hall(x, t60=0.55, wet=-15):
    """a short, dark room around the sounds of the court"""
    n = int(t60 * 1.2 * SR)
    ir = rng.standard_normal((n, 2)) * np.exp(-6.9 * np.arange(n) / (t60 * SR))[:, None]
    ir = lowpass(ir, 3200)
    ir[:int(0.012 * SR)] = 0
    ir /= np.sqrt((ir ** 2).sum(0))
    L = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, L, axis=0) * np.fft.rfft(ir, L, axis=0), L, axis=0)[:len(x)]
    return x + y * db(wet)


def lib(name):
    for k in os.listdir(LIB):
        p = os.path.join(LIB, k, name + '.flac')
        if os.path.exists(p):
            return dec(p)
    raise SystemExit(name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('spec')
    ap.add_argument('dir')
    ap.add_argument('out')
    ap.add_argument('--stems')
    a = ap.parse_args()
    S = json.load(open(a.spec))
    D = S['duration']
    # voice
    raw = dec(os.path.join(a.dir, 'voice-raw.mp3'), VOICE_TONE)
    V = Bus(D)
    on = np.zeros(int(D * SR))
    for v in S['voice']:
        r0, r1 = v['raw']
        s = fades(raw[int(r0 * SR):int(r1 * SR)], 0.012, 0.05)
        V.add(s, v['at'])
        on[int(v['at'] * SR):int((v['at'] + r1 - r0) * SR)] = 1
    tmp = os.path.join('/tmp', f'mix-{os.getpid()}.wav')
    enc(V.x, tmp)
    V.x *= db(-16 - loud(tmp)['I'])
    # the court
    T = takes(a.dir)
    C = Bus(D)
    level = {'hit': -5.5, 'bounce': -8.5, 'glass': -6.0, 'net': -14, 'step': -20, 'tap': -10}
    seen = {k: 0 for k in T}
    log = []
    for e in S['sounds']:
        k, rate = e['kind'], e['rate']
        if k == 'step' and (rate < 0.3 or e['dist'] > 9):
            continue
        if k == 'bounce' and e['play'] > S['dead']:     # the ball rolls away after the point: not part of the story
            continue
        src = {'net': 'bounce', 'tap': 'hit'}.get(k, k)
        s = T[src][seen[src] % len(T[src])]
        seen[src] += 1
        g = db(level[k]) * (0.35 + 0.65 * e['gain'])
        if rate < 0.6:                                  # slowed picture: the same sound, lower and longer, a little further away
            s = lowpass(slow(s, 0.62 if rate > 0.12 else 0.5), 3800 if rate > 0.12 else 2200)
            g *= db(-2.0 if rate > 0.12 else -5.0)
        if k == 'net':
            s = lowpass(slow(s, 0.8), 1500)
        g *= 1 / (1 + max(0, e['dist'] - 3) * 0.05)
        C.add(s, e['t'], g)
        log.append((e['t'], k, round(20 * np.log10(g), 1), rate, e['shot']))
    C.x = hall(C.x)
    room = dec(os.path.join(a.dir, 'room.mp3'))
    room = np.concatenate([room] * (int(D / (len(room) / SR)) + 1))[:len(C.x)]
    end = S['end']['card']
    t = np.arange(len(C.x)) / SR
    room *= (np.clip(t / 0.4, 0, 1) * np.clip((end + 0.6 - t) / 1.2, 0, 1))[:, None] * db(-9)
    # graphics and cuts: E2A sound library, few and quiet
    G = Bus(D)
    peak = lambda s: np.argmax(np.abs(smooth(np.abs(s).max(1), 8))) / SR
    put = lambda name, t0, lv, at='onset': (lambda s: G.add(s / np.abs(s).max(), t0 - (peak(s) if at == 'peak' else 0), db(lv)))(lib(name))
    for c in S.get('fx', []):
        put(*c)
    # music, its pieces joined on beats with short crossfades, under the voice
    M = Bus(D)
    if os.path.exists(os.path.join(a.dir, 'music.mp3')):
        m = dec(os.path.join(a.dir, 'music.mp3'))
        P = S.get('music') or [(0, 0)]                  # (video second, music second) of each piece
        for i, (tv, tm) in enumerate(P):
            tn = P[i + 1][0] if i + 1 < len(P) else D
            s = m[int(max(0, tm - 0.03) * SR):int((tm + tn - tv + 0.03) * SR)]
            M.add(fades(s, 0.03 if tm > 0 else 0.002, 0.03), tv - (0.03 if tm > 0 else 0))
        enc(M.x, tmp)
        M.x *= db(-19.5 - loud(tmp)['I'])
        duck = smooth(np.maximum.reduce([on, np.roll(on, -int(0.10 * SR)), np.roll(on, int(0.12 * SR))]), 260)
        M.x *= db(-9.0 * duck)[:, None]
        M.x *= np.clip((D - 0.05 - t) / 1.4, 0, 1)[:, None] ** 0.8
    if a.stems:
        os.makedirs(a.stems, exist_ok=True)
        for n, x in (('voice', V.x), ('court', C.x), ('music', M.x), ('graphics', G.x), ('room', room)):
            enc(x, os.path.join(a.stems, n + '.wav'))
    mix = V.x + C.x + room + G.x + M.x
    mix[-int(0.02 * SR):] *= np.linspace(1, 0, int(0.02 * SR))[:, None]
    g = 0.0
    for _ in range(4):                                  # static gain, then a limiter that only catches the hits
        enc(mix * db(g), tmp, 'aresample=192000,alimiter=limit=-1.6dB:attack=3:release=60:level=false,aresample=48000')
        L = loud(tmp)
        if abs(L['I'] + 14) < 0.15:
            break
        g += -14 - L['I']
    os.replace(tmp, a.out)
    vs, bed = V.x[on > 0], (mix - V.x)[on > 0]
    print(json.dumps({'loudness': L, 'gain_db': round(g, 2), 'voice_over_bed_db': round(float(20 * np.log10(np.sqrt((vs ** 2).mean()) / np.sqrt((bed ** 2).mean()))), 1), 'court': log}, ensure_ascii=False, default=float))


if __name__ == '__main__':
    main()
