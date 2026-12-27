"""Audio for Version A/B. usage: mix.py A|B voice  -> voice bus, words, music edit, ambience
                                 mix.py A|B final  -> sum (+ sfx_sum.wav if present), master -14 LUFS / TP <= -1.2 dBTP"""
import sys, os, json, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tl
SR = 48000; V, STAGE = sys.argv[1], sys.argv[2]
O = f'/tmp/ose6/mix/{V}'; os.makedirs(O, exist_ok=True)
DUR = tl.VERS[V][-1][2]; NS = int(round(DUR*SR))
def rd(p, af=None, ch=1):
    c = ['ffmpeg','-v','error','-i',p]+(['-af',af] if af else [])+['-ac',str(ch),'-ar',str(SR),'-f','f32le','-']
    x = np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.float32).copy()
    return x if ch == 1 else x.reshape(-1, ch)
def wr(x, p):
    x = np.asarray(x, np.float32); ch = 1 if x.ndim == 1 else x.shape[1]
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac',str(ch),'-i','-','-c:a','pcm_s24le',p],input=x.tobytes(),check=True)
def lufs(p):
    o = subprocess.run(['ffmpeg','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    I = float([l for l in o.splitlines() if l.strip().startswith('I:')][-1].split()[1])
    TP = float([l for l in o.splitlines() if l.strip().startswith('Peak:')][-1].split()[1]); return I, TP
def place(buf, x, t, a=0.015, b=0.06):
    x = x.copy(); na, nb = int(a*SR), int(b*SR)
    x[:na] *= np.linspace(0,1,na); x[-nb:] *= np.linspace(1,0,nb)
    i = int(round(t*SR)); j = min(len(buf), i+len(x)); buf[i:j] += x[:j-i]
C = '/tmp/ose6/aud/clean/'; NAT = '/tmp/ose6/voice/nathaniel_proc.wav'
FOUND = {'alfred': (C+'alfred_medium.wav', 0.6), 'adria': (C+'adria_medium.wav', 0.7)}
# voice events: (source, src_in, src_out, reel_t)  src times = original clip / take time
EV = {'A': [('adria', 1.50, 3.30, 0.93), ('alfred', 1.28, 5.26, 2.97), ('nat', 0.0, 26.32, tl.N_OFF_A)],
      'B': [('alfred', 1.28, 5.26, 0.27), ('nat', 4.70, 8.70, 4.47), ('nat', 10.85, 22.40, 8.49),
            ('adria', 1.50, 3.30, 20.23), ('nat', 24.55, 26.32, 22.24)]}[V]
MUS = {'A': [(0.00, 16.80, 0.00), (14.40, 29.43, 16.80), (45.93, 56.0, 31.83)],
       'B': [(0.00, 0.90, 0.00), (9.60, 30.60, 0.90), (37.87, 41.06, 21.90), (45.93, 56.0, 25.09)]}[V]
FADE_OUT = {'A': 1.4, 'B': 1.6}[V]
if STAGE == 'voice':
    if not os.path.exists(NAT):   # Nathaniel take: gentle HPF + light comp, same -20 LUFS reference as the founders
        subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/ose6/voice/nathaniel_take.wav','-af',
            'highpass=f=70,acompressor=threshold=-20dB:ratio=1.5:attack=10:release=150,loudnorm=I=-20:TP=-3:LRA=9:linear=true',
            '-ar',str(SR),'-ac','1','-c:a','pcm_s24le',NAT],check=True)
    vb = np.zeros(NS, np.float32); words = []
    wj = {'nat': '/tmp/ose6/voice/nathaniel_take.wav.large-v3.json', 'alfred': '/tmp/ose6/aud/alfred_L.wav.large-v3.json',
          'adria': '/tmp/ose6/aud/adria_L.wav.large-v3.json'}
    for s, a, b, t in EV:
        if s == 'nat': x = rd(NAT); off = 0.0
        else: x = rd(FOUND[s][0]); off = FOUND[s][1]
        seg = x[int((a-off)*SR):int((b-off)*SR)]
        g = 10**(0.5/20) if s == 'adria' else 1.0       # perceived-loudness match (handheld mic is slightly darker)
        place(vb, seg*g, t, 0.012, 0.05)
        for sg in json.load(open(wj[s]))['segments']:
            for w in sg['words']:
                if a - 0.25 <= (w['start']+w['end'])/2 < b:
                    words.append({'text': w['word'].strip(), 'start': round(w['start']-a+t, 3), 'end': round(w['end']-a+t, 3), 'spk': s, 'type': 'word'})
    words.sort(key=lambda w: w['start'])
    # founders: Whisper stretches the first word back over the pre-roll; clamp it to 0.45 s
    for i, w in enumerate(words):
        w['start'] = max(w['start'], 0.0)
        if w['end'] - w['start'] > 0.45 and (i == 0 or words[i-1]['spk'] != w['spk']): w['start'] = round(w['end'] - 0.42, 3)
    wr(vb, f'{O}/voice_bus.wav'); json.dump({'words': words}, open(f'{O}/words_reel.json','w'), indent=0)
    # music edit (downbeat splices, 40 ms equal-power crossfades)
    m = rd('/tmp/ose6/music/music_original.wav', ch=2); mb = np.zeros((NS, 2), np.float32); xf = int(0.04*SR)
    for a, b, t in MUS:
        seg = m[int(a*SR):min(int(b*SR)+xf, len(m))].copy(); i = int(round(t*SR))
        seg[:xf] *= np.sin(np.linspace(0, np.pi/2, xf))[:, None]
        if b < 55.9: seg[-xf:] *= np.cos(np.linspace(0, np.pi/2, xf))[:, None]
        j = min(NS, i+len(seg)); mb[i:j] += seg[:j-i]
    nf = int(FADE_OUT*SR); mb[-nf:] *= np.linspace(1, 0, nf)[:, None]**1.5
    wr(mb, f'{O}/music_edit.wav')
    # ambience: real production sound of the action shots (no founder shots, no slow-motion shots)
    am = np.zeros(NS, np.float32)
    for sid, a, b, src, si, sp, z, c, note in tl.VERS[V]:
        if src in ('ADRIA', 'ALFRED') or sp != 1.0: continue
        x = rd(tl.path(src), f'atrim=start={si}:end={si+(b-a)+0.05},asetpts=N/SR/TB,highpass=f=90,lowpass=f=12000')
        place(am, x[:int((b-a)*SR)+int(0.05*SR)], a, 0.03, 0.05)
    wr(am, f'{O}/amb_raw.wav'); print('voice stage done', len(words), 'words')
else:
    vb = rd(f'{O}/voice_bus.wav'); mb = rd(f'{O}/music_edit.wav', ch=2); am = rd(f'{O}/amb_raw.wav')
    # voice activity -> ducking envelopes (attack 60 ms, release 350 ms, hold 150 ms)
    h = int(0.01*SR); e = np.sqrt(np.convolve(vb**2, np.ones(h)/h, 'same')); act = (e > 10**(-45/20)).astype(float)
    act = np.maximum.accumulate(act[::-1])[::-1] * 0 + act
    k = int(0.15*SR); act = np.convolve(act, np.ones(k), 'same') > 0
    env = np.zeros(NS); g = 0.0; aa, rr = 1-np.exp(-1/(0.06*SR)), 1-np.exp(-1/(0.35*SR))
    for i in range(0, NS, 48):
        tgt = 1.0 if act[i] else 0.0; g += ((aa if tgt > g else rr)*48)*(tgt-g); env[i:i+48] = min(max(g, 0), 1)
    mI, _ = lufs(f'{O}/music_edit.wav'); mg = 10**((-19.0-mI)/20)          # music bed -19 LUFS before master gain
    fm = np.zeros(NS)                                                      # founders' camera-mic voices need more room than the TTS
    for s_, a_, b_, t_ in EV:
        if s_ != 'nat': fm[int(t_*SR):int((t_+b_-a_)*SR)] = 1
    fm = np.convolve(fm, np.ones(int(0.2*SR))/int(0.2*SR), 'same')
    duck_db = 13 + 5*fm                                                    # 13 dB under narrator, 18 dB under Adria / Alfred
    wr(mb, f'{O}/_m.wav')                                                  # voice-band carve of the music while someone speaks
    mc = rd(f'{O}/_m.wav', 'equalizer=f=2500:t=q:w=0.8:g=-6,equalizer=f=1000:t=q:w=1:g=-3', ch=2)[:NS]
    mb = mb*(1-env)[:, None] + mc*env[:, None]
    music = mb*mg*(1-env*(1-10**(-duck_db/20)))[:, None]
    wr(am, f'{O}/_a.wav'); aI, _ = lufs(f'{O}/_a.wav'); ag = 10**((-33-aI)/20)
    hook = np.ones(NS); hook[:int(1.0*SR)] = 10**(5/20)                       # real court sound up in the hook
    amb = am*ag*hook*(1-env*(1-10**(-8/20)))
    sfx = rd(f'{O}/sfx_sum.wav', ch=2) if os.path.exists(f'{O}/sfx_sum.wav') else np.zeros((NS, 2), np.float32)
    sfx = np.pad(sfx, ((0, max(0, NS-len(sfx))), (0, 0)))[:NS]
    voice2 = np.repeat(vb[:, None], 2, 1); amb2 = np.repeat(amb[:, None], 2, 1)
    for n, x in [('stem_voice', voice2), ('stem_music', music), ('stem_amb', amb2), ('stem_sfx', sfx)]: wr(x, f'{O}/{n}.wav')
    def master(mix, name):
        wr(mix, f'{O}/_pre.wav'); I, _ = lufs(f'{O}/_pre.wav'); gdb = -14.0 - I
        subprocess.run(['ffmpeg','-v','error','-y','-i',f'{O}/_pre.wav','-af',
            f'volume={gdb:.2f}dB,aresample=192000,alimiter=limit=0.83:attack=1:release=60:level=disabled,aresample=48000',
            '-c:a','pcm_s24le',f'{O}/{name}.wav'],check=True)
        return lufs(f'{O}/{name}.wav'), gdb
    r = master(voice2+music+amb2+sfx, 'master'); print('master', r)
    print('nomusic', master(voice2+amb2+sfx, 'master_nomusic'))
