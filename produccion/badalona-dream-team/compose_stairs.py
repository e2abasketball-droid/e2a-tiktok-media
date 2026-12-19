# Compose two takes of the same locked-off shot: left half from A, right half from B.
import cv2,numpy as np,subprocess,sys,json
A,B=sys.argv[1],sys.argv[2]; a0,b0,dur=float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]); out=sys.argv[6]
xcut=int(sys.argv[7]) if len(sys.argv)>7 else 545; feather=int(sys.argv[8]) if len(sys.argv)>8 else 70
fps=30; W,H=1080,1920; n=int(round(dur*fps))
def reader(p,t0):
    cmd=['ffmpeg','-v','error','-ss',str(t0),'-i',p,'-frames:v',str(n),'-f','rawvideo','-pix_fmt','bgr24','-']
    pr=subprocess.Popen(cmd,stdout=subprocess.PIPE)
    while True:
        b=pr.stdout.read(W*H*3)
        if len(b)<W*H*3: return
        yield np.frombuffer(b,np.uint8).reshape(H,W,3)
fa=list(reader(A,a0)); fb=list(reader(B,b0)); n=min(len(fa),len(fb))
gm=np.zeros((H,W),np.uint8); gm[:860]=1; gm[1550:]=1
def warp_of(ia,ib):
    w=np.eye(2,3,dtype=np.float32)
    try: _,w=cv2.findTransformECC(cv2.cvtColor(ia,cv2.COLOR_BGR2GRAY).astype(np.float32),cv2.cvtColor(ib,cv2.COLOR_BGR2GRAY).astype(np.float32),w,cv2.MOTION_AFFINE,(3,80,1e-5),gm,5)
    except cv2.error: pass
    return w
keys=list(range(0,n,10))+[n-1]; ws={k:warp_of(fa[k],fb[k]) for k in keys}
def interp(i):
    k0=max(k for k in keys if k<=i); k1=min(k for k in keys if k>=i)
    if k0==k1: return ws[k0]
    t=(i-k0)/(k1-k0); return ws[k0]*(1-t)+ws[k1]*t
# smooth seam mask (vertical)
x=np.arange(W,dtype=np.float32); m=np.clip((x-(xcut-feather/2))/feather,0,1); m=m*m*(3-2*m)
M=np.repeat(m[None,:],H,0)[...,None]
# colour match region: stairs strip around seam
reg=(slice(900,1500),slice(xcut-200,xcut+200))
proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
gains=[]
for i in range(n):
    a=fa[i]; b=cv2.warpAffine(fb[i],interp(i),(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    g=(a[reg].reshape(-1,3).mean(0)+1)/(b[reg].reshape(-1,3).mean(0)+1); gains.append(g)
    gs=np.mean(gains[-15:],0)
    b=np.clip(b.astype(np.float32)*gs,0,255)
    o=a.astype(np.float32)*(1-M)+b*M
    proc.stdin.write(o.astype(np.uint8).tobytes())
proc.stdin.close(); proc.wait()
print(json.dumps({'frames':n,'gain_mean':np.mean(gains,0).round(3).tolist()}))
