import json, numpy as np
from scipy.optimize import linear_sum_assignment
raw=json.load(open('raw.json'))
def run(key, init, names):
    prev=np.array(init,float); tr={n:[] for n in names}; miss={n:0 for n in names}
    for fr in raw:
        det=np.array([[b[0],b[1]] for b in fr[key] if b[1]>140 and b[2]>=300],float).reshape(-1,2)
        cur=prev.copy(); got=[False]*len(names)
        if len(det):
            C=np.linalg.norm(prev[:,None]-det[None],axis=2)
            r,c=linear_sum_assignment(C)
            for i,j in zip(r,c):
                if C[i,j]<25: cur[i]=det[j]; got[i]=True
        for i,n in enumerate(names):
            tr[n].append([round(cur[i,0],1),round(cur[i,1],1),got[i]])
        prev=cur
    return tr
D=run('red',[[163.9,388],[191.6,508],[256.9,409],[343.3,486],[343.8,332]],['X1','X2','X3','X4','X5'])
O=run('grn',[[72.6,410],[163.5,209.6],[159.1,594.8],[362.4,164],[350.6,659]],['O1','O2','O3','O4','O5'])
ball=[]
pb=[96.8,409.3]
for fr in raw:
    c=[b for b in fr['ball'] if b[1]>140]
    if c:
        b=min(c,key=lambda b:np.hypot(b[0]-pb[0],b[1]-pb[1])-b[2]*0.05)
        pb=[b[0],b[1]]; ball.append([b[0],b[1],True])
    else: ball.append([pb[0],pb[1],False])
json.dump({'D':D,'O':O,'ball':ball},open('tracks.json','w'))
for n in D: print(n, sum(not x[2] for x in D[n]),'missing')
for n in O: print(n, sum(not x[2] for x in O[n]),'missing')
print('ball missing',sum(not x[2] for x in ball))
for f in range(0,669,30):
    print(f, round(f/60,2),'ball',ball[f][:2],' '.join(f"{n}:{D[n][f][0]:.0f},{D[n][f][1]:.0f}" for n in D))
