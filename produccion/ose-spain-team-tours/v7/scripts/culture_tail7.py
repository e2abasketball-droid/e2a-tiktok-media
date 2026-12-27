"""V007: give Adria's "...a new basketball CULTURE" its real ending back (no synthesis, no time stretch).
V006's phrase (v6e2 = ElevenLabs Voice Isolator run on Adria's ORIGINAL recording + V006 chain) ended at 5.803 s with the chain's
60 ms cos^2 fade, which ate the last vowel of "cul-TURE" (the vowel runs to ~5.82 s in the recording).
Fix, all from the same recording:
  0 .. 5.743 s   V006 samples, untouched (bit-identical)
  5.743 .. 5.793 the same V006 samples with the chain's own end fade divided out (exact inverse of float samples: x2.8 at 5.778 s, <= x3.7 once weighted by the crossfade)
  5.778 .. 5.793 15 ms equal-power crossfade into
  5.793 .. 5.95  the longer isolation of the same take (02_el_full, offset 4.746 s in Adria1_3), processed with the closest
                 match of the V006 chain (grid-searched: HPF 80, EQ match 0.6 / max 6 dB, -20 LUFS, de-ess 5 dB, comp -21 dB 1.4:1,
                 -20 LUFS; residual vs v6e2 -37.7 dB) and aligned on the vowel (isolation delayed 18 samples, gain 0.823, r = 0.81).
The voice EDL then ends the phrase with a 40 ms fade over the natural decay (5.80-5.84 s); beyond 5.84 s the isolation holds only
hall noise, so +90 ms of real vowel is all the recording has (the 100-300 ms the brief suggested testing would only add noise)."""
import sys, json, numpy as np, soundfile as sf
sys.path.insert(0, '/tmp/ose2/scripts')
from vchain import hpf, ltas, eq_to, deess, compress, norm_lufs, SR
V6 = '/tmp/ose6/voice/v6e2/02_Adria_Basketball_Culture.wav'; EL = '/tmp/ose6/el/cmp/el/02_el_full.wav'
OUT = '/tmp/ose7/audio/v7e2/02_Adria_Basketball_Culture.wav'
OFF, G_EXT, LEN = 227797, 0.6352194609942514, 5.95
T_UNDO, T_XF, XF, LAG, G_AL = 5.743, 5.778, 0.015, 18, 0.823   # LAG: the isolation runs 18 samples early, so it is delayed by 18
target = np.array(json.load(open('/tmp/ose2/voice/rest/restoration_report.json'))['target'])

def near_chain(x):
    y = hpf(x, 80); cur = ltas(y); y, _ = eq_to(y, cur, cur + 0.6 * (target - cur), maxdb=6.0)
    y = norm_lufs(y, -20); y, _ = deess(y, thr_db=-6, maxred=5); y, _ = compress(y, thr_db=-21, ratio=1.4)
    return norm_lufs(y, -20)

def build(lag=LAG):
    v6, _ = sf.read(V6); el, _ = sf.read(EL); el = el.mean(1) if el.ndim > 1 else el
    n = int(round(LEN * SR)); ext = el[OFF:OFF + n + 4000] * G_EXT
    e = near_chain(ext); e = np.roll(e, lag)[:n] * G_AL
    b = int(0.060 * SR); f0 = len(v6) - b; fade = np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    v = v6.copy(); u0, u1 = f0, int(round(T_XF * SR))          # undo starts where the 60 ms fade starts (5.7427 s)
    x1 = u1 + int(round(XF * SR)); w = np.linspace(0, np.pi / 2, x1 - u1)
    v[u0:x1] = v6[u0:x1] / fade[u0 - f0:x1 - f0]                   # the crossfade also uses the un-faded V006 samples
    y = np.zeros(n); y[:u1] = v[:u1]
    y[u1:x1] = v[u1:x1] * np.cos(w) + e[u1:x1] * np.sin(w); y[x1:] = e[x1:]
    return y

if __name__ == '__main__':
    y = build()
    if len(sys.argv) > 1 and sys.argv[1] == 'check':
        ref, _ = sf.read(OUT); m = min(len(ref), len(y)); d = ref[:m] - y[:m]
        print('len', len(ref), len(y), 'max abs diff', np.abs(d).max(), 'rms diff dB', 20 * np.log10(np.sqrt(np.mean(d ** 2)) + 1e-12),
              'identical to V006 before the fade (5.7427 s):', bool(np.array_equal(ref[:275649], sf.read(V6)[0][:275649])))
    else:
        sf.write(OUT, y.astype(np.float32), SR, subtype='FLOAT'); print('wrote', OUT, len(y) / SR)
