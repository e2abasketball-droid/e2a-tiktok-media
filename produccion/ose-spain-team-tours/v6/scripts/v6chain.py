"""V006 per-take voice chain candidates.
v6s: owner's isolated take (src) -> HPF, partial EQ match, de-ess, gentle comp, very light onset-protected de-reverb, no expander.
v6e: ElevenLabs isolation of the raw take (same performance) -> HPF, partial EQ match (restores the air the isolator dulls), de-ess, gentle comp.
Both end at -20 LUFS with short fades. No speed, pitch or timing change."""
import numpy as np, soundfile as sf, json, sys, os
sys.path.insert(0, '/tmp/ose2/scripts')
from vchain import hpf, ltas, eq_to, deess, compress, norm_lufs, fades, lrs2, metrics, SR
TAKES = ['01_Alfred_Hook','02_Adria_Basketball_Culture','03_Marcos_Team_Tours','04_Alfred_Experience','05_Adria_Custom_Program','06_Alfred_Better_Players','07_Adria_Better_Team','08_Marcos_Bring_Your_Team']
target = np.array(json.load(open('/tmp/ose2/voice/rest/restoration_report.json'))['target'])
def chain(x, kind, t):
    y = hpf(x, 80); cur = ltas(y)
    amt, mx = (0.6, 5.0) if kind == 's' else (0.7, 7.0)
    if t.startswith('07'): mx += 2
    y, g = eq_to(y, cur, cur + amt * (target - cur), maxdb=mx)
    y = norm_lufs(y, -20); y, _ = deess(y, thr_db=-6, maxred=5); y, _ = compress(y, thr_db=-21, ratio=1.6)
    if kind == 's': y = lrs2(y, SR, t60=0.5, floor_db=-4, over=0.5)
    return fades(norm_lufs(y, -20), 0.006, 0.060)
if __name__ == '__main__':
    rows = {}
    for kind, d in [('s', '/tmp/ose2/voice/src'), ('e', '/tmp/ose6/el/cmp/el')]:
        out = f'/tmp/ose6/voice/v6{kind}'; os.makedirs(out, exist_ok=True)
        for t in TAKES:
            x, sr = sf.read(f'{d}/{t}.wav'); x = x.mean(1) if x.ndim > 1 else x; assert sr == SR
            y = chain(x, kind, t); sf.write(f'{out}/{t}.wav', y.astype(np.float32), SR, subtype='FLOAT')
    for t in TAKES:
        line = []
        for name, d in [('src', '/tmp/ose2/voice/src'), ('rest', '/tmp/ose2/voice/rest'), ('varL', '/tmp/ose4/voice/var_L'), ('EL', '/tmp/ose6/el/cmp/el'), ('v6s', '/tmp/ose6/voice/v6s'), ('v6e', '/tmp/ose6/voice/v6e')]:
            x, _ = sf.read(f'{d}/{t}.wav'); x = x.mean(1) if x.ndim > 1 else x; m = metrics(x); line.append(f"{name} fl{m['floor']:6.1f} pk{m['peaky']:5.1f}")
        print(t[:10], ' | '.join(line))
