#!/usr/bin/env python3
"""SRT from the REAL narration words (Scribe on the take, reel time), same blocks as the burned-in subtitles.
  python3 tactical/episodes/bsts/v3/_srt-bsts-v3.py OUT.srt"""
import importlib.util, json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[1]
spec = importlib.util.spec_from_file_location('g', os.path.join(D, '_gen-bsts-v3-reel.py')); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
W = g.words(); W[4] = dict(W[4], text='screener!')
ts = lambda t: f'{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round((t % 1) * 1000)) % 1000:03d}'
i, n, lines = 0, 1, []
for k in g.sub_groups3(W):
    seg = W[i:i + k]; i += k
    txt = ' '.join(w['text'] for w in seg).replace('defense', 'defence')
    end = seg[-1]['end'] + 0.08
    if i < len(W):
        end = min(end, W[i]['start'] - 0.01)
    lines.append(f"{n}\n{ts(seg[0]['start'])} --> {ts(max(end, seg[0]['start'] + 0.3))}\n{txt}\n"); n += 1
open(out, 'w').write('\n'.join(lines))
print(out, n - 1)
