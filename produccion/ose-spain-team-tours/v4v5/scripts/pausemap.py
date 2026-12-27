import json, numpy as np, soundfile as sf, sys
from PIL import Image, ImageDraw, ImageFont
W = json.load(open('/tmp/ose/edit/words.json'))
STARTS = dict(A01=0, A02=5.00, A03=11.05, A04=16.00, A05=20.07, A06=23.59, A07=27.59, A08=30.25)
NAMES = ['01_Alfred_Hook','02_Adria_Basketball_Culture','03_Marcos_Team_Tours','04_Alfred_Experience',
         '05_Adria_Custom_Program','06_Alfred_Better_Players','07_Adria_Better_Team','08_Marcos_Bring_Your_Team']
HOP = 0.005
def env(x, sr, win=0.02):
    h = int(HOP*sr); w = int(win*sr)
    n = 1 + (len(x)-w)//h
    fr = np.lib.stride_tricks.sliding_window_view(x, w)[::h][:n]
    rms = np.sqrt((fr**2).mean(1)+1e-12)
    return 20*np.log10(rms+1e-9)
def hf_ratio(x, sr, win=0.02):
    # energy above 3 kHz / total, per frame (breath = noisy, HF-rich, low level)
    h = int(HOP*sr); w = int(win*sr)
    fr = np.lib.stride_tricks.sliding_window_view(x, w)[::h]
    F = np.abs(np.fft.rfft(fr*np.hanning(w), axis=1))**2
    f = np.fft.rfftfreq(w, 1/sr)
    return F[:, f > 3000].sum(1)/(F.sum(1)+1e-12), F[:, (f>300)&(f<3000)].sum(1)/(F.sum(1)+1e-12)
out = {}
font = ImageFont.load_default()
for i, nm in enumerate(NAMES):
    tk = 'A%02d' % (i+1)
    src = sys.argv[1] if len(sys.argv) > 1 else 'rest'
    path = f'/tmp/ose2/voice/{src}/{nm}.wav'
    x, sr = sf.read(path)
    if x.ndim > 1: x = x.mean(1)
    e = env(x, sr); hf, mid = hf_ratio(x, sr)
    hf = hf[:len(e)]; mid = mid[:len(e)]
    p95 = np.percentile(e, 95); floor = np.percentile(e, 5)
    thr = max(floor + 8, p95 - 32)
    low = e < thr
    words = [w for w in W if w['take'] == tk]
    for w in words: w['ts'] = round(w['start']-STARTS[tk], 3); w['te'] = round(w['end']-STARTS[tk], 3)
    # segments of low energy
    segs = []; j = 0; n = len(e)
    while j < n:
        if low[j]:
            k = j
            while k < n and low[k]: k += 1
            t0, t1 = j*HOP + 0.01, k*HOP + 0.01
            if t1 - t0 >= 0.045:
                seg = e[j:k]
                # breath: level above floor+4 dB for >=60 ms and HF-rich
                br = (seg > floor + 5) & (hf[j:k] > 0.25)
                segs.append(dict(t0=round(t0,3), t1=round(t1,3), dur=round(t1-t0,3),
                                 min_db=round(float(seg.min()-p95),1), mean_db=round(float(seg.mean()-p95),1),
                                 breath_ms=int(br.sum()*HOP*1000)))
            j = k
        else: j += 1
    dur = len(x)/sr
    for s in segs:
        prev = [w for w in words if w['ts'] <= s['t0']+0.05]
        nxt = [w for w in words if w['ts'] >= s['t0']-0.02]
        s['after'] = prev[-1]['text'] if prev else '^'
        s['before'] = nxt[0]['text'] if nxt else '$'
        s['kind'] = 'lead' if s['t0'] < 0.03 else ('tail' if s['t1'] > dur-0.03 else 'gap')
    # speech on/offsets
    sp = np.where(~low)[0]
    out[tk] = dict(name=nm, dur=round(dur,3), p95=round(float(p95),1), floor=round(float(floor),1), thr=round(float(thr),1),
                   speech_on=round(sp[0]*HOP+0.01,3), speech_off=round(sp[-1]*HOP+0.03,3), gaps=segs,
                   words=[dict(t=w['text'], s=w['ts'], e=w['te']) for w in words])
    # plot
    Wd, Hh = 1800, 300
    im = Image.new('RGB', (Wd, Hh), (14,14,18)); d = ImageDraw.Draw(im)
    px = lambda t: int(t/dur*(Wd-20))+10
    for s in segs:
        col = (60,20,20) if s['kind']=='gap' else (30,30,50)
        d.rectangle([px(s['t0']), 20, px(s['t1']), 220], fill=col)
    # waveform
    step = max(1, len(x)//(Wd-20))
    for c in range(Wd-20):
        seg = x[c*step:(c+1)*step]
        if len(seg)==0: break
        a = float(np.abs(seg).max()); d.line([c+10, 120-a*95, c+10, 120+a*95], fill=(150,200,255))
    # env
    pts = [(px(k*HOP+0.01), 220 - max(0,(v-(p95-50)))/50*200) for k, v in enumerate(e)]
    d.line(pts, fill=(255,190,60), width=1)
    d.line([10, 220-(thr-(p95-50))/50*200, Wd-10, 220-(thr-(p95-50))/50*200], fill=(255,80,80))
    for w in words:
        d.line([px(w['ts']), 225, px(w['ts']), 240], fill=(255,255,255))
        d.text((px(w['ts'])+2, 242 + (12 if words.index(w)%2 else 0)), w['text'], fill=(255,255,255), font=font)
    for s in segs:
        d.text((px(s['t0'])+1, 4), f"{int(s['dur']*1000)}", fill=(255,120,120), font=font)
    for t in np.arange(0, dur, 0.5):
        d.text((px(t), 285), f'{t:.1f}', fill=(120,120,120), font=font)
    im.save(f'/tmp/ose4/analysis/wave_{src}_{tk}.png')
json.dump(out, open(f'/tmp/ose4/analysis/pausemap_{src}.json','w'), indent=1)
for tk, o in out.items():
    print(tk, o['name'], 'dur', o['dur'], 'on', o['speech_on'], 'off', o['speech_off'], 'thr', o['thr'])
    for s in o['gaps']:
        print('   %-4s %5.3f-%5.3f %4d ms  [%s | %s] min %5.1f breath %d' % (s['kind'], s['t0'], s['t1'], s['dur']*1000, s['after'], s['before'], s['min_db'], s['breath_ms']))
