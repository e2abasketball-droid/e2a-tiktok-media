#!/usr/bin/env python3
"""debug: positions (coach frame) of every player at given times / marks: _peek.py <play> t|mark ..."""
import json, sys, math, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from validate import pos
pl = json.load(open(sys.argv[1]))
print('marks', {k: v for k, v in pl['marks'].items()})
for a in sys.argv[2:]:
    t = pl['marks'][a] if a in pl['marks'] else float(a)
    P = {k: pos(pl, k, t) for k in pl['tracks']}
    print(f'-- {a} t={t:.2f}', '  '.join(f"{k}({-P[k][0]:.2f},{P[k][1]:.2f})" for k in sorted(P)))
    for o in ['O1', 'O2', 'O3', 'O4', 'O5']:
        d = sorted((math.dist(P[o], P[x]), x) for x in P if x[0] == 'X')[0]
        print(f'   {o} nearest {d[1]} {d[0]:.2f}')
