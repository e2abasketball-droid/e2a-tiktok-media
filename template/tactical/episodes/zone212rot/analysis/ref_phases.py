import json,numpy as np
t=json.load(open('tracks.json'));D=t['D']
PX=30.0; BX,BY=339.0,412.5
def court(p):  # metres: x lateral (+ = upper side of source -> we decide later), y = distance from baseline-ish along court
    return [round((p[1]-BY)/PX,2), round((BX-p[0])/PX,2)]
phases=[(0,37,'O1'),(66,91,'O2'),(116,146,'O4'),(169,200,'O2'),(225,256,'O1'),(279,310,'O3'),(331,360,'O5'),(393,416,'O2'),(441,466,'O4'),(501,524,'O3'),(549,634,'O1')]
for a,b,o in phases:
    print(f'{a/60:5.2f}-{b/60:5.2f} ball@{o}:',' '.join(f"{n}({D[n][b][0]:.0f},{D[n][b][1]:.0f})" for n in D))
# motion onset/stop per defender
for n in D:
    p=np.array([x[:2] for x in D[n]]); v=np.r_[0,np.hypot(*np.diff(p,axis=0).T)]
    v=np.convolve(v,np.ones(5)/5,'same'); mv=v>0.6
    segs=[];s=None
    for f,m in enumerate(mv):
        if m and s is None: s=f
        if not m and s is not None:
            if f-s>4: segs.append((s,f-1))
            s=None
    print(n,[(round(a/60,2),round(b/60,2)) for a,b in segs])
