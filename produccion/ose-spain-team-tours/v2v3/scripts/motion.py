import cv2, numpy as np, glob, os, json
res={}
for p in sorted(glob.glob('/tmp/ose2/proxy/*.mp4')):
    b=os.path.basename(p)[:-4]; cap=cv2.VideoCapture(p); fr=[]
    i=0
    while True:
        ok,f=cap.read()
        if not ok: break
        if i%6==0: fr.append(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32))
        i+=1
    sh=[]
    for a,c in zip(fr[:-1],fr[1:]):
        (dx,dy),r=cv2.phaseCorrelate(a,c); sh.append(np.hypot(dx,dy))
    sh=np.array(sh) if sh else np.zeros(1)
    # per 0.2 s shift in proxy px (270 wide); static if median < 0.3
    res[b]=dict(dur=round(i/30,1),med=round(float(np.median(sh)),2),p90=round(float(np.percentile(sh,90)),2))
json.dump(res,open('/tmp/ose2/proxy/motion.json','w'),indent=0)
st=[k for k,v in res.items() if v['p90']<0.5]
print('STATIC (p90<0.5px/0.2s):',st)
print('NEAR-STATIC:',[k for k,v in res.items() if 0.5<=v['p90']<1.2])
