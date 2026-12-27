import numpy as np, soundfile as sf, glob, os, sys
from scipy.signal import butter, sosfiltfilt
paths=sys.argv[1:] or sorted(glob.glob('/tmp/ose2/voice/src/*.wav'))
for p in paths:
    x,sr=sf.read(p); x=x.mean(1) if x.ndim>1 else x
    sos=butter(4,[300,4000],btype='band',fs=sr,output='sos'); y=sosfiltfilt(sos,x)
    hop=int(0.005*sr); win=int(0.02*sr)
    e=np.array([np.mean(y[i:i+win]**2) for i in range(0,len(y)-win,hop)])+1e-12
    db=10*np.log10(e); pk=np.percentile(db,97)
    # find offsets: local max followed by monotone-ish fall of >=18 dB within 200ms, and no rise >6dB in next 150 ms
    slopes=[];tails=[]
    i=0; n=len(db)
    while i<n-60:
        if db[i]>pk-12 and db[i]>=db[max(0,i-4):i+5].max():
            seg=db[i:i+60]  # 300 ms
            j=np.argmax(seg<db[i]-25) if (seg<db[i]-25).any() else None
            mn=np.minimum.accumulate(seg)
            rise=(seg-mn).max()
            if j and rise<6:
                # time from -5 dB to -25 dB
                a=np.argmax(seg<db[i]-5); b=j
                if b>a:
                    slopes.append(20/((b-a)*0.005))  # dB/s
                    tails.append(db[i+min(20,59)]-db[i])  # level at +100ms
                i+=60; continue
        i+=1
    if slopes:
        s=np.median(slopes); print(f'{os.path.basename(p)[:28]:28s} offsets {len(slopes):2d}  decay {s:6.0f} dB/s  -> T60~{60/s*1000:5.0f} ms   level@+100ms {np.median(tails):6.1f} dB')
    else: print(os.path.basename(p),'no clean offsets')
