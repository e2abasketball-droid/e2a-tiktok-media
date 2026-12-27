import numpy as np, soundfile as sf, glob, os
for p in sorted(glob.glob('/tmp/ose2/voice/src/*.wav')):
    x,sr=sf.read(p); x=x.mean(1) if x.ndim>1 else x
    h=int(0.01*sr); n=len(x)//h; e=10*np.log10((x[:n*h].reshape(n,h)**2).mean(1)+1e-14)
    # first/last 100 ms levels, min level, % frames below -60
    print(f'{os.path.basename(p)[:28]:28s} min {e.min():6.1f}  p2 {np.percentile(e,2):6.1f}  <-60dB {100*(e<-60).mean():4.1f}%  start10 {e[:3].mean():6.1f} end10 {e[-3:].mean():6.1f}  last50ms->{e[-5:].round(0)}')
