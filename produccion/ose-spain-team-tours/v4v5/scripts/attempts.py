import numpy as np, soundfile as sf, sys
import pyloudnorm as pyln
x, sr = sf.read('/tmp/ose2/rawwav/Marcos2_2.wav'); x = x[:, 0]
h = int(0.01*sr)
e = np.array([np.sqrt((x[i:i+2*h]**2).mean()+1e-12) for i in range(0, len(x)-2*h, h)]); db = 20*np.log10(e)
thr = max(np.percentile(db, 20)+10, db.max()-35); act = db > thr
segs = []; i = 0
while i < len(act):
    if act[i]:
        j = i
        while j < len(act) and (act[j] or act[j:j+30].any()): j += 1
        if (j-i) > 40: segs.append((i/100, j/100))
        i = j
    else: i += 1
def f0(y, sr):
    # simple autocorrelation pitch per 40 ms frame, 70-300 Hz
    out = []
    w = int(0.04*sr)
    for k in range(0, len(y)-w, int(0.01*sr)):
        fr = y[k:k+w]*np.hanning(w)
        if 20*np.log10(np.sqrt((fr**2).mean())+1e-9) < thr+3: continue
        ac = np.correlate(fr, fr, 'full')[w-1:]
        lo, hi = int(sr/300), int(sr/70)
        p = lo + np.argmax(ac[lo:hi])
        if ac[p] > 0.35*ac[0]: out.append(sr/p)
    return np.array(out)
meter = pyln.Meter(sr)
for a, b in segs:
    y = x[int(a*sr):int(b*sr)]
    p = f0(y, sr)
    if len(p) < 5: print("%5.2f-%5.2f dur %.2f (no pitch)" % (a,b,b-a)); continue
    L = meter.integrated_loudness(y) if len(y) > 0.5*sr else float('nan')
    print('%5.2f-%5.2f dur %.2f  LUFS %.1f peak %.1f  F0 med %.0f p10 %.0f p90 %.0f range %.1f st' % (a, b, b-a, L, 20*np.log10(np.abs(y).max()), np.median(p), np.percentile(p,10), np.percentile(p,90), 12*np.log2(np.percentile(p,90)/np.percentile(p,10))))
