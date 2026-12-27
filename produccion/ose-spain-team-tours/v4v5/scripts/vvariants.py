"""Moderate restoration variants (for the takes where the V002 chain cost intelligibility). Same chain as V002 minus/lighter late-reverb suppression."""
import numpy as np, soundfile as sf, json, sys, os
sys.path.insert(0, '/tmp/ose2/scripts')
from vchain import *
TAKES = ['01_Alfred_Hook','02_Adria_Basketball_Culture','03_Marcos_Team_Tours','04_Alfred_Experience','05_Adria_Custom_Program','06_Alfred_Better_Players','07_Adria_Better_Team','08_Marcos_Bring_Your_Team']
rep = json.load(open('/tmp/ose2/voice/rest/restoration_report.json')); target = np.array(rep['target'])
VAR = {'M': dict(derev=None, xrat=1.5, xmax=5.0), 'L': dict(derev=(0.6, -5, 0.6), xrat=1.7, xmax=6.0)}
for v, cfg in VAR.items():
    out = f'/tmp/ose4/voice/var_{v}'; os.makedirs(out, exist_ok=True)
    for t in TAKES:
        x, _ = sf.read(f'/tmp/ose2/voice/src/{t}.wav'); x = x.mean(1) if x.ndim > 1 else x
        y = hpf(x, 80); cur = ltas(y)
        y2, g = eq_to(y, cur, cur + 0.6 * (target - cur), maxdb=7.0 if t.startswith('07') else 5.0)
        y2 = norm_lufs(y2, -20)
        y3, red = deess(y2, thr_db=-6, maxred=5)
        y4, gr = compress(y3, thr_db=-21, ratio=1.6)
        if cfg['derev']: y4 = lrs2(y4, SR, t60=cfg['derev'][0], floor_db=cfg['derev'][1], over=cfg['derev'][2])
        y5 = y4 if t.startswith('08') else expander(y4, ratio=cfg['xrat'], maxred=cfg['xmax'], rel_db=24)
        y6 = fades(norm_lufs(y5, -20), 0.006, 0.060)
        sf.write(f'{out}/{t}.wav', y6.astype(np.float32), SR, subtype='FLOAT')
    print('done', v)
