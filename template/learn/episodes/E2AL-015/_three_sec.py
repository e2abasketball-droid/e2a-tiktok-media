#!/usr/bin/env python3
# E2AL-015 V2: local replica of the SYS-1 check (00_SISTEMICOS.md). Usage: python3 learn/episodes/E2AL-015/_three_sec.py "tactical/plays/e2al15-*.json"
"""SYS-1 metric (local replica): inside = |x|<=2.60 and y<=5.95 (coach/engine symmetric in |x|), sample 0.02 s,
counts while offense controls a live ball (0 .. first shot/layup release), paused while that player (or a teammate) is in a
shot/layup action (from catch-before-layup / shot gesture start to release); FAIL > 2.8 s."""
import json,sys,glob,bisect
def pos(tr,t):
    ts=[p[0] for p in tr]; i=bisect.bisect_right(ts,t)
    if i<=0: return tr[0][1:]
    if i>=len(tr): return tr[-1][1:]
    a,b=tr[i-1],tr[i]; f=(t-a[0])/(b[0]-a[0]) if b[0]>a[0] else 0
    return [a[1]+(b[1]-a[1])*f, a[2]+(b[2]-a[2])*f]
bad=0
for f in sorted(sum([glob.glob(g) for g in sys.argv[1:]],[])):
    d=json.load(open(f)); end=d['duration']; acts=[]
    for i,b in enumerate(d['ball']):
        if b['type'] in ('shot','layup'):
            rel=b.get('t0',b.get('from')); end=min(end,rel)
            # gesture start: the hold before the shot (catch) for layups, 0.6 s before release for shots
            st=rel-0.6
            if b['type']=='layup' and i>0 and d['ball'][i-1]['type']=='hold': st=d['ball'][i-1]['from']
            acts.append((st,rel))
    for pid,tr in d['tracks'].items():
        if pid[0]!='O': continue
        t=0;c=0;mx=(0,0,0);t0=None
        while t<=end+1e-9:
            x,y=pos(tr,t)
            inside=abs(x)<=2.60 and y<=5.95
            if not inside: c=0;t0=None
            elif any(a<=t<=b for a,b in acts): pass
            else:
                if t0 is None:t0=t
                c+=0.02
                if c>mx[0]: mx=(c,t0,t)
            t+=0.02
        if mx[0]>=2.3:
            fl='FAIL' if mx[0]>2.8 else 'ok  '
            bad+=fl=='FAIL'
            print(fl, f.split('/')[-1], pid, f"{mx[0]:.2f}s ({mx[1]:.2f}-{mx[2]:.2f}, possession end {end:.2f})")
print('FAIL count', bad)
