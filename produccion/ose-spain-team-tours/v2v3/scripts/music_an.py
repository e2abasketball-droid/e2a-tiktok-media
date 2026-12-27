import numpy as np, subprocess, sys, json
sr=22050
src=sys.argv[1]
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
x=np.frombuffer(raw,np.float32)
N=1024;hop=128;fps=sr/hop
frames=np.lib.stride_tricks.sliding_window_view(x,N)[::hop]*np.hanning(N)
F=np.abs(np.fft.rfft(frames,axis=1)); fq=np.fft.rfftfreq(N,1/sr)
S=np.log(F+1e-4)
fl=np.diff(S,axis=0); fl[fl<0]=0; env=fl.sum(1)
envd=env-np.convolve(env,np.ones(64)/64,'same'); envd[envd<0]=0
# low band (kick) flux
lo=(fq<160); flo=np.diff(np.log(F[:,lo]+1e-4),axis=0); flo[flo<0]=0; elo=flo.sum(1)
def bpm_scan(e):
    e=e-e.mean(); ac=np.correlate(e,e,'full')[len(e)-1:]
    res=[]
    for bpm in np.arange(70,180,0.1):
        lag=60/bpm*fps; i=int(round(lag)); j=int(round(2*lag))
        if j<len(ac): res.append((ac[i]+0.5*ac[j],bpm))
    res.sort(reverse=True); return [round(b,1) for _,b in res[:6]]
for a,b in [(1,6.5),(9,24),(24,46),(9,46)]:
    print('bpm',(a,b),bpm_scan(envd[int(a*fps):int(b*fps)]))
# peaks (onsets) above adaptive threshold
def peaks(e,thr_k=2.5,mind=0.09):
    med=np.convolve(e,np.ones(200)/200,'same'); sd=np.sqrt(np.convolve((e-med)**2,np.ones(200)/200,'same'))
    out=[]; last=-1
    for i in range(1,len(e)-1):
        if e[i]>med[i]+thr_k*sd[i] and e[i]>=e[i-1] and e[i]>=e[i+1]:
            t=i/fps
            if t-last>mind: out.append((round(t,3),round(float(e[i]),1))); last=t
    return out
pk=peaks(env); pl=peaks(elo,3.0,0.15)
print('n onsets',len(pk))
print('strong onsets (top 40 by strength):')
for t,v in sorted(sorted(pk,key=lambda z:-z[1])[:40]): print(f'  {t:6.3f}  {v}')
print('low-band hits:')
print(' '.join(f'{t:.2f}' for t,v in pl))
json.dump({'onsets':pk,'low':pl},open('/tmp/ose2/music/onsets.json','w'))
