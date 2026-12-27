import cv2, numpy as np, subprocess, json, sys
N=np.load('/tmp/efes/work/N.npy')
orb=cv2.ORB_create(4000)
def blur(a): return cv2.GaussianBlur(a,(0,0),3)
NF=[orb.detectAndCompute(f,None) for f in N]
bf=cv2.BFMatcher(cv2.NORM_HAMMING)
def ref(t):
    p=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i','/tmp/ref1/ref.mp4','-frames:v','1','-vf','crop=1080:740:0:560','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
    return np.frombuffer(p,np.uint8).reshape(740,1080)
out={}
for tr in [float(x) for x in sys.argv[1:]]:
    R=ref(tr); kr,dr=orb.detectAndCompute(R,None)
    best=None
    for k,(kn,dn) in enumerate(NF):
        if dn is None: continue
        m=bf.knnMatch(dr,dn,k=2)
        g=[a for a,b in (x for x in m if len(x)==2) if a.distance<0.75*b.distance]
        if len(g)<25: continue
        H,mask=cv2.findHomography(np.float32([kr[a.queryIdx].pt for a in g]),np.float32([kn[a.trainIdx].pt for a in g]),cv2.RANSAC,4.0)
        if H is None or mask.sum()<20: continue
        Wr=cv2.warpPerspective(R,H,(N.shape[2],N.shape[1]))
        M=cv2.warpPerspective(np.ones_like(R)*255,H,(N.shape[2],N.shape[1]))>0
        M[:,:]&= True
        if M.sum()<20000: continue
        d=np.abs(blur(Wr).astype(int)-blur(N[k]).astype(int))[M].mean()
        if best is None or d<best[0]: best=(d,k,int(mask.sum()),H.tolist())
    out[tr]=best
    print(tr, best[:3] if best else None, flush=True)
json.dump(out,open('/tmp/efes/work/map_%s.json'%sys.argv[1],'w'))
