import json, numpy as np, soundfile as sf
P = json.load(open('/tmp/ose4/analysis/pausemap_rest.json'))
HOP = 0.0025
for tk, o in P.items():
    x, sr = sf.read(f'/tmp/ose2/voice/rest/{o["name"]}.wav')
    h = int(HOP*sr); w = int(0.01*sr)
    fr = np.lib.stride_tricks.sliding_window_view(x, w)[::h]
    db = 10*np.log10((fr**2).mean(1)+1e-12)
    p95 = np.percentile(db, 95)
    res = {}
    for rel in (-35, -42, -48):
        a = np.where(db > p95+rel)[0]
        res[rel] = (round(a[0]*HOP, 4), round(a[-1]*HOP+0.01, 4))
    # tail region profile after last word
    print(tk, 'dur %.3f' % o['dur'], ' '.join('%d:%s' % (k, v) for k, v in res.items()), ' floor %.1f' % (np.percentile(db, 3)-p95))
