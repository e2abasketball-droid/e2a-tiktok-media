import subprocess,numpy as np,sys
W=1080
def scan(src,s0,dur,rows=260):
    p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(s0),'-i',src,'-t',str(dur),'-vf',f'crop=1080:{rows}:0:{1920-rows}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    out=[];i=0
    while True:
        b=p.stdout.read(W*rows*3)
        if len(b)<W*rows*3: break
        a=np.frombuffer(b,np.uint8).reshape(rows,W,3).astype(int)
        m=(a[...,0]>120)&(a[...,0]-a[...,1]>25)&(a[...,0]-a[...,2]>35)
        r=np.where(m.sum(1)>3)[0]
        out.append((s0+i/30, rows-r.min() if len(r) else 0)); i+=1
    return out
