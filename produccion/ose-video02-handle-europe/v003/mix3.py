#!/usr/bin/env python3
"""V003 audio (same voice bus for A and B: V002A takes, +0.50 s). usage: mix2.py A|B voice  -> voice bus, words, music edit, ambience bed
                   mix2.py A|B final  -> ducking, stems, (+ sfx_sum.wav from e2a_sound_events.py), master -14 LUFS / TP <= -1
A = hybrid (restored founders cut only at real silences + Nathaniel); B = Nathaniel only, one continuous take."""
import sys, os, json, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tl3 as tl2
SR = 48000; V, STAGE = sys.argv[1], sys.argv[2]
O = f'/tmp/ose8/mix/{V}'; os.makedirs(O, exist_ok=True)
DUR = tl2.DUR[V]; NS = int(round(DUR * SR))
def rd(p, af=None, ch=1):
    c = ['ffmpeg', '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-']
    x = np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).copy()
    return x if ch == 1 else x.reshape(-1, ch)
def wr(x, p):
    x = np.asarray(x, np.float32); ch = 1 if x.ndim == 1 else x.shape[1]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', '-', '-c:a', 'pcm_s24le', p], input=x.tobytes(), check=True)
def lufs(p):
    o = subprocess.run(['ffmpeg', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float([l for l in o.splitlines() if l.strip().startswith('I:')][-1].split()[1])
    TP = float([l for l in o.splitlines() if l.strip().startswith('Peak:')][-1].split()[1]); return I, TP
def place(buf, x, t, a=0.015, b=0.06):
    x = x.copy(); na, nb = max(1, int(a * SR)), max(1, int(b * SR))
    x[:na] *= np.linspace(0, 1, na); x[-nb:] *= np.linspace(1, 0, nb)
    i = int(round(t * SR)); j = min(len(buf), i + len(x)); buf[i:j] += x[:j - i]
NAT = '/tmp/ose7/voice/nathaniel_proc.wav'
FOUND = {'alfred': '/tmp/ose7/aud/alfred_balanced.wav', 'adria': '/tmp/ose7/aud/adria_balanced.wav'}
# Alfred's lav is ~4.5 dB brighter than Adria / Nathaniel (spectral tilt): treble shelf to match the three voices
FOUND_AF = {'alfred': 'treble=g=-3.5:f=4500:t=s:w=0.7', 'adria': None}
FOUND_DB = {'alfred': 0.0, 'adria': 0.5}
EV = tl2.A_VOICE
# music edit: (file_in, file_out, reel_t). Splices on downbeats (0.75 + 2.5k s) or on the music's own hits.
# energetic open (drop at 3.25 = ball through the net), quiet bed under the narration, re-entry on "Together",
# full energy for the pillars, the file's last hit on "Take", resolution under the CTA
MUS = [(0.0, 3.25, 0.00), (23.25, 35.75, 3.25), (40.75, 45.75, 15.75), (10.75, 20.75, 20.75), (45.75, 55.0, 30.75)]
FADE_IN = 0.0; FADE_OUT = 1.6
if STAGE == 'voice':
    if not os.path.exists(NAT):   # one take, untouched words: HPF + light comp + the same -20 LUFS reference as the founders
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/ose7/voice/nathaniel_take.wav', '-af',
                        'highpass=f=70,acompressor=threshold=-20dB:ratio=1.5:attack=10:release=150,loudnorm=I=-20:TP=-3:LRA=9:linear=true',
                        '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_s24le', NAT], check=True)
    vb = np.zeros(NS, np.float32); words = []
    wj = json.load(open('/tmp/ose7/voice/nathaniel_take.wav.large-v3.json'))
    for s, a, b, t in EV:
        x = rd(NAT) if s == 'nat' else rd(FOUND[s], FOUND_AF[s])
        seg = x[int(a * SR):int(b * SR)] * (10 ** (FOUND_DB.get(s, 0) / 20))
        place(vb, seg, t, 0.03 if s != 'nat' else 0.012, 0.10 if s != 'nat' else 0.05)
        if s == 'nat':
            for sg in wj['segments']:
                for w in sg['words']:
                    if a - 0.1 <= (w['start'] + w['end']) / 2 < b:
                        words.append({'text': w['word'].strip(), 'start': round(w['start'] - a + t, 3), 'end': round(w['end'] - a + t, 3), 'type': 'word'})
    words.sort(key=lambda w: w['start'])
    wr(vb, f'{O}/voice_bus.wav'); json.dump({'words': words}, open(f'{O}/words_reel.json', 'w'), indent=0)
    m = rd('/tmp/ose7/music/music.mp3', ch=2); mb = np.zeros((NS, 2), np.float32); xf = int(0.04 * SR)
    for a, b, t in MUS:
        seg = m[int(a * SR):min(int(b * SR) + xf, len(m))].copy(); i = int(round(t * SR))
        if t > 0: seg[:xf] *= np.sin(np.linspace(0, np.pi / 2, xf))[:, None]
        if b < 54.9: seg[-xf:] *= np.cos(np.linspace(0, np.pi / 2, xf))[:, None]
        j = min(NS, i + len(seg)); mb[i:j] += seg[:j - i]
    if FADE_IN: nf = int(FADE_IN * SR); mb[:nf] *= np.linspace(0, 1, nf)[:, None] ** 2
    nf = int(FADE_OUT * SR); mb[-nf:] *= np.linspace(1, 0, nf)[:, None] ** 1.5
    wr(mb, f'{O}/music_edit.wav')
    # ambience bed: the real hall sound of each shot (1x, from the shot's own source); founder shots continue the
    # previous shot's room tone (never the founders' noisy camera mic). Transients (bounces, squeaks) are softened.
    am = np.zeros(NS, np.float32); prev = None
    for sid, f0, f1, src, si, sp, mode in tl2.frames(V):
        a, b = f0 / 30, f1 / 30; L = b - a + 0.08
        if src in ('ALFRED', 'ADRIA'):
            psrc, pin = prev; x = rd(tl2.SRC[psrc], f'atrim=start={pin}:end={pin + L},asetpts=N/SR/TB,highpass=f=120,lowpass=f=9000')
        else:
            x = rd(tl2.SRC[src], f'atrim=start={si}:end={si + L},asetpts=N/SR/TB,highpass=f=120,lowpass=f=9000'); prev = (src, si + (b - a))
        place(am, x, a, 0.04, 0.08)
    h1, h2 = int(0.004 * SR), int(0.35 * SR)
    fast = np.sqrt(np.convolve(am ** 2, np.ones(h1) / h1, 'same')) + 1e-6
    slow = np.sqrt(np.convolve(am ** 2, np.ones(h2) / h2, 'same')) + 1e-6
    g = np.minimum(1, 1.6 * slow / fast); g = np.convolve(g, np.ones(int(0.012 * SR)) / int(0.012 * SR), 'same')
    wr(am * g, f'{O}/amb_raw.wav'); print('voice stage done', len(words), 'words')
else:
    vb = rd(f'{O}/voice_bus.wav'); mb = rd(f'{O}/music_edit.wav', ch=2); am = rd(f'{O}/amb_raw.wav')
    h = int(0.01 * SR); e = np.sqrt(np.convolve(vb ** 2, np.ones(h) / h, 'same')); act = (e > 10 ** (-45 / 20)).astype(float)
    k = int(0.15 * SR); act = np.convolve(act, np.ones(k), 'same') > 0
    env = np.zeros(NS); g = 0.0; aa, rr = 1 - np.exp(-1 / (0.06 * SR)), 1 - np.exp(-1 / (0.35 * SR))
    for i in range(0, NS, 48):
        tgt = 1.0 if act[i] else 0.0; g += ((aa if tgt > g else rr) * 48) * (tgt - g); env[i:i + 48] = min(max(g, 0), 1)
    mI, _ = lufs(f'{O}/music_edit.wav'); mg = 10 ** ((-19.0 - mI) / 20)
    fm = np.zeros(NS)
    for s_, a_, b_, t_ in EV:
        if s_ != 'nat': fm[int(t_ * SR):int((t_ + b_ - a_) * SR)] = 1
    fm = np.convolve(fm, np.ones(int(0.2 * SR)) / int(0.2 * SR), 'same')
    duck_db = 12 + 5 * fm
    # energy map: +2 dB lift under NEW OPPONENTS / PRESSURE, extra -4 dB space under Adria's question, +1.5 dB at the CTA
    auto = np.zeros(NS)
    def ramp(t0, t1, db, fi=0.4, fo=0.5):
        tt = np.arange(NS) / SR; g = np.clip(np.minimum((tt - t0) / fi + 1, (t1 - tt) / fo + 1), 0, 1); return g * db
    auto += ramp(9.30, 13.80, 2.0) + ramp(26.95, 28.75, -4.0, 0.35, 0.6) + ramp(32.70, 36.5, 1.5, 0.3, 0.01) + ramp(0, 3.9, 1.5, 0.01, 0.4)
    wr(mb, f'{O}/_m.wav')
    mc = rd(f'{O}/_m.wav', 'equalizer=f=2500:t=q:w=0.8:g=-6,equalizer=f=1000:t=q:w=1:g=-3', ch=2)[:NS]
    mb = mb * (1 - env)[:, None] + mc * env[:, None]
    music = mb * mg * (10 ** (auto / 20) * (1 - env * (1 - 10 ** (-duck_db / 20))))[:, None]
    wr(am, f'{O}/_a.wav'); aI, _ = lufs(f'{O}/_a.wav'); ag = 10 ** ((-35 - aI) / 20)
    hook = np.ones(NS)
    hook[:int(3.9 * SR)] = 10 ** (4 / 20)                      # real court sound a little up in the cold open
    amb = am * ag * hook * (1 - env * (1 - 10 ** (-6 / 20)))
    nf = int(1.5 * SR); amb[-nf:] *= np.linspace(1, 0, nf)
    sfx = rd(f'{O}/sfx/sfx_sum.wav', ch=2) if os.path.exists(f'{O}/sfx/sfx_sum.wav') else np.zeros((NS, 2), np.float32)
    sfx = np.pad(sfx, ((0, max(0, NS - len(sfx))), (0, 0)))[:NS]
    voice2 = np.repeat(vb[:, None], 2, 1); amb2 = np.repeat(amb[:, None], 2, 1)
    for n, x in [('stem_voice', voice2), ('stem_music', music), ('stem_amb', amb2), ('stem_sfx', sfx)]: wr(x, f'{O}/{n}.wav')
    def master(mix, name):
        wr(mix, f'{O}/_pre.wav'); I, _ = lufs(f'{O}/_pre.wav'); gdb = -14.0 - I
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{O}/_pre.wav', '-af',
                        f'volume={gdb:.2f}dB,aresample=192000,alimiter=limit=0.83:attack=1:release=60:level=disabled,aresample=48000',
                        '-c:a', 'pcm_s24le', f'{O}/{name}.wav'], check=True)
        return lufs(f'{O}/{name}.wav'), gdb
    print('master', master(voice2 + music + amb2 + sfx, 'master'))
    print('nomusic', master(voice2 + amb2 + sfx, 'master_nomusic'))
