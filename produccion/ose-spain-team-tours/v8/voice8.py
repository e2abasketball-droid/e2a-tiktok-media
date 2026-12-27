"""V008 voice: Adria's new take (Adria2_2, lav = left channel; right channel is ~-66 dB, unused). Local chain, real voice only,
no timing/pitch change:
  HPF 80 -> stationary spectral noise reduction (noise print = the take's own silences, 'Yeah' excluded)
  -> light onset-protected late-reverb suppression -> V006/V007 Adria chain (partial EQ match to the reel voice target,
  -20 LUFS, de-ess, gentle 1.4:1 comp) -> residual EQ match to the V007 A05 take (same speaker, same mic set-up) -> -20 LUFS.
Variants are written for comparison; 'final' is chosen by the metrics + STT in compare()."""
import sys, json, numpy as np, soundfile as sf, noisereduce as nr
sys.path.insert(0, '/tmp/ose2/scripts')
from vchain import hpf, ltas, eq_to, deess, compress, norm_lufs, fades, lrs2, metrics, expander, SR
target = np.array(json.load(open('/tmp/ose2/voice/rest/restoration_report.json'))['target'])
OLD_A05 = '/tmp/ose6/voice/v6e2/05_Adria_Custom_Program.wav'
NOISE = [(0.02, 0.36), (1.00, 1.38), (5.40, 5.98)]              # take seconds without speech ('Yeah' 0.40-0.90 excluded)
def load():
    x, sr = sf.read('/tmp/ose8/src/adria2_2.wav'); assert sr == SR; return x[:, 0].astype(np.float64)
def mono(p):
    x, _ = sf.read(p); return x.mean(1) if x.ndim > 1 else x
def bb(l):                                                         # LTAS re-referenced to its 250-4000 Hz mean (not one band)
    from vchain import THIRD
    k = (THIRD >= 250) & (THIRD <= 4000); return l - l[k].mean()
def match_resid(y, ref, amt=0.9, maxdb=6.0, iters=3):
    """Iterative residual EQ towards ref (broadband-referenced), light smoothing; returns the EQ'd signal."""
    for _ in range(iters):
        cur = bb(ltas(y[int(1.40 * SR):int(4.80 * SR)])); y, _ = eq_to(y, cur, cur + amt * (bb(ref) - cur), maxdb=maxdb)
    return y
def chain(x, nr_amt=0.75, t60=0.5, floor_db=-4, resid=0.9, exp=True, fs_hz=1200, tm_ms=150):
    y = hpf(x, 80)
    noise = np.concatenate([y[int(a * SR):int(b * SR)] for a, b in NOISE])
    if nr_amt > 0:
        y = nr.reduce_noise(y=y, sr=SR, y_noise=noise, stationary=True, prop_decrease=nr_amt, n_std_thresh_stationary=1.5,
                            freq_mask_smooth_hz=fs_hz, time_mask_smooth_ms=tm_ms, n_fft=2048)
    if t60: y = lrs2(y, SR, t60=t60, floor_db=floor_db, over=0.5)
    seg = y[int(1.40 * SR):int(4.80 * SR)]                        # the phrase only, for spectral measurements
    cur = ltas(seg); y, _ = eq_to(y, cur, cur + 0.6 * (target - cur), maxdb=6.0)
    y = norm_lufs(y, -20); y, _ = deess(y, thr_db=-6, maxred=5); y, _ = compress(y, thr_db=-21, ratio=1.4)
    if resid: y = match_resid(y, ltas(mono(OLD_A05)), amt=resid)
    if exp: y = expander(y, ratio=1.4, maxred=6.0)
    return norm_lufs(y, -20)
VARIANTS = dict(raw=dict(nr_amt=0, t60=0, resid=0, exp=False), F=dict(), G=dict(nr_amt=0.6), H=dict(t60=0), I=dict(exp=False),
                J=dict(nr_amt=0.85))
if __name__ == '__main__':
    x = load(); ref = ltas(mono(OLD_A05))
    for k, kw in VARIANTS.items():
        y = chain(x, **kw); sf.write(f'/tmp/ose8/voice/take_{k}.wav', y.astype(np.float32), SR, subtype='FLOAT')
        ph = y[int(1.40 * SR):int(4.80 * SR)]; m = metrics(ph)
        gap = 20 * np.log10(np.sqrt(np.mean(y[int(1.05 * SR):int(1.35 * SR)] ** 2)) + 1e-12)
        tail = 20 * np.log10(np.sqrt(np.mean(y[int(5.4 * SR):int(5.9 * SR)] ** 2)) + 1e-12)
        d = bb(ltas(ph)) - bb(ref)
        print(f'{k:4s} floor {m["floor"]:6.1f} peaky {m["peaky"]:5.1f} mod {m["mod"]:5.1f} | silence {gap:6.1f} dBFS tail {tail:6.1f} | LTAS vs old A05 rms {np.sqrt(np.mean(d**2)):.1f} dB max {np.abs(d).max():.1f}')
    for name, p in (('oldA05', OLD_A05), ('oldA02', '/tmp/ose6/voice/v6e2/02_Adria_Basketball_Culture.wav'), ('oldA07', '/tmp/ose6/voice/v6e2/07_Adria_Better_Team.wav')):
        z = mono(p); m = metrics(z); print(f'{name} floor {m["floor"]:6.1f} peaky {m["peaky"]:5.1f} mod {m["mod"]:5.1f} | head {20*np.log10(np.sqrt(np.mean(z[:int(0.08*SR)]**2))+1e-12):6.1f}')
