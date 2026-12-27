import numpy as np, soundfile as sf, json
x, sr = sf.read('/tmp/ose2/music/ref.wav'); m = x.mean(1)
hop = 480; w = 2048
fr = np.lib.stride_tricks.sliding_window_view(np.pad(m, (w//2, w//2)), w)[::hop]
S = np.abs(np.fft.rfft(fr*np.hanning(w), axis=1)); f = np.fft.rfftfreq(w, 1/sr)
# log-mel-ish bands
edges = np.geomspace(40, 16000, 41)
B = np.stack([S[:, (f >= edges[i]) & (f < edges[i+1])].sum(1) for i in range(40)], 1)
L = np.log(B + 1e-6)
flux = np.maximum(0, np.diff(L, axis=0)).sum(1); flux = np.concatenate([[0], flux])
fps = sr/hop
on = (flux - np.convolve(flux, np.ones(31)/31, 'same')); on = np.maximum(on, 0)
# tempo via autocorrelation around 150-170 bpm
ac = np.correlate(on, on, 'full')[len(on)-1:]
lags = np.arange(len(ac))/fps
cand = (60/lags[1:] > 140) & (60/lags[1:] < 180)
lag = 1 + np.argmax(ac[1:][cand] * 1.0 + 0) if False else None
best = None
for bpm in np.arange(150, 170, 0.01):
    p = fps*60/bpm
    # comb score
    idx = (np.arange(1, 40)*p).astype(int); idx = idx[idx < len(ac)]
    sc = ac[idx].sum()
    if best is None or sc > best[0]: best = (sc, bpm)
bpm = best[1]; period = 60/bpm
# phase: best offset maximizing onset sum on grid over whole file
best_ph = None
for ph in np.arange(0, period, 0.002):
    t = np.arange(ph, len(m)/sr, period); idx = (t*fps).astype(int); idx = idx[idx < len(on)]
    sc = on[idx].sum()
    if best_ph is None or sc > best_ph[0]: best_ph = (sc, ph)
ph = best_ph[1]
beats = np.arange(ph, len(m)/sr, period)
# downbeat: which of 4 phases has strongest low-frequency onsets
lowflux = np.maximum(0, np.diff(L[:, :8], axis=0)).sum(1); lowflux = np.concatenate([[0], lowflux])
sc4 = [lowflux[(beats[k::4]*fps).astype(int)].sum() for k in range(4)]
db0 = int(np.argmax(sc4)); downbeats = beats[db0::4]
print('bpm %.3f period %.4f phase %.3f downbeat phase %d scores %s' % (bpm, period, ph, db0, np.round(sc4, 1)))
# energy per bar (RMS dB) and low-band
rms = lambda a, b: 20*np.log10(np.sqrt((m[int(a*sr):int(b*sr)]**2).mean())+1e-9)
for i, d in enumerate(downbeats[:-1]):
    print('bar %2d  %6.3f  rms %5.1f' % (i, d, rms(d, d+4*period)), end='   ' if i % 3 != 2 else '\n')
json.dump(dict(bpm=bpm, period=period, beats=list(np.round(beats, 4)), downbeats=list(np.round(downbeats, 4))), open('/tmp/ose4/analysis/music_beats.json', 'w'))
np.save('/tmp/ose4/analysis/music_L.npy', L)
