#!/usr/bin/env python3
"""SRT of the EuroLeague vs NBA rim rule master: same sense units as the burned-in subtitles (SUBS of _gen-rimrule.py)."""
import importlib.util, json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('g', os.path.join(os.path.dirname(D), '_gen-rimrule.py'))
g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
w = json.load(open(os.path.join(D, 'words.json')))
ts = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t % 3600 // 60, int(t % 60), round((t % 1) * 1000) % 1000)
out, k = [], 0
for i, n in enumerate(g.SUBS):
    seg = w[k:k + n]; k += n
    a, b = seg[0]['start'] - 0.05, seg[-1]['end'] + 0.25
    if k < len(w):
        b = min(b, w[k]['start'] - 0.06)
    out.append(f"{i + 1}\n{ts(a)} --> {ts(b)}\n{' '.join(x['text'] for x in seg)}\n")
open(sys.argv[1], 'w').write('\n'.join(out))
