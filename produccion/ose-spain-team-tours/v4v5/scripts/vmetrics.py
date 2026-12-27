import numpy as np, soundfile as sf, sys
sys.path.insert(0, '/tmp/ose2/scripts')
from vchain import metrics, ltas
TAKES = ['01_Alfred_Hook','02_Adria_Basketball_Culture','03_Marcos_Team_Tours','04_Alfred_Experience','05_Adria_Custom_Program','06_Alfred_Better_Players','07_Adria_Better_Team','08_Marcos_Bring_Your_Team']
for t in TAKES:
    row = []
    for v, p in [('iso', f'/tmp/ose2/voice/src/{t}.wav'), ('V002', f'/tmp/ose2/voice/rest/{t}.wav'), ('L', f'/tmp/ose4/voice/var_L/{t}.wav'), ('M', f'/tmp/ose4/voice/var_M/{t}.wav')]:
        x, _ = sf.read(p); x = x.mean(1) if x.ndim > 1 else x
        m = metrics(x); row.append('%s floor %5.1f mod %4.1f peaky %4.1f' % (v, m['floor'], m['mod'], m['peaky']))
    print(t[:22].ljust(22), ' | '.join(row))
