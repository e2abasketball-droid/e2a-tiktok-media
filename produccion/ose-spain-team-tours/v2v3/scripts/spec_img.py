import numpy as np, subprocess, sys
from PIL import Image, ImageDraw
sr=22050; src=sys.argv[1]; out=sys.argv[2]; t0=float(sys.argv[3]); t1=float(sys.argv[4])
raw=subprocess.run(['ffmpeg','-v','error','-ss',str(t0),'-t',str(t1-t0),'-i',src,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
x=np.frombuffer(raw,np.float32)
N=2048;hop=int(sr*(t1-t0)/1800)
fr=np.lib.stride_tricks.sliding_window_view(x,N)[::hop]*np.hanning(N)
F=20*np.log10(np.abs(np.fft.rfft(fr,axis=1))+1e-6)
fq=np.fft.rfftfreq(N,1/sr)
# log freq axis 30..11000 -> 400 px
ys=np.geomspace(30,11000,400); idx=np.searchsorted(fq,ys)
img=F[:,idx].T[::-1]; img=np.clip((img-(img.max()-80))/80,0,1)
im=Image.fromarray((img*255).astype(np.uint8)).convert('RGB').resize((1800,400))
H=560; canvas=Image.new('RGB',(1800,H),(10,10,10)); canvas.paste(im,(0,0))
d=ImageDraw.Draw(canvas)
# rms
seg=int(sr*0.05); n=len(x)//seg; r=np.array([np.sqrt(np.mean(x[i*seg:(i+1)*seg]**2))+1e-9 for i in range(n)]); db=20*np.log10(r)
pts=[(int(i*1800/n), 550-int(max(0,(v+60))*2.4)) for i,v in enumerate(db)]
d.line(pts,fill=(255,200,0),width=2)
for tt in np.arange(np.ceil(t0),t1,1.0):
    X=int((tt-t0)/(t1-t0)*1800); d.line([(X,400),(X,410 if tt%5 else 425)],fill=(255,255,255)); 
    if tt%2==0: d.text((X+2,412),f'{tt:.0f}',fill=(255,255,255))
for f in [100,1000,5000]:
    Y=399-int(np.searchsorted(ys,f)); d.text((2,Y),f'{f}',fill=(0,255,0))
canvas.save(out)
