import numpy as np, subprocess, sys
sr=22050; src=sys.argv[1]
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
x=np.frombuffer(raw,np.float32)
N=1024;hop=64;fps=sr/hop
fr=np.lib.stride_tricks.sliding_window_view(x,N)[::hop]*np.hanning(N)
S=np.log(np.abs(np.fft.rfft(fr,axis=1))+1e-4)
fl=np.diff(S,axis=0); fl[fl<0]=0; env=fl.sum(1); env=env-np.convolve(env,np.ones(128)/128,'same'); env[env<0]=0
env=np.convolve(env,np.hanning(7)/3,'same')
def score(bpm,ph,a,b):
    beat=60/bpm; ks=np.arange(np.ceil((a-ph)/beat),np.floor((b-ph)/beat)+1)
    idx=((ph+ks*beat)*fps).astype(int); return env[idx].mean()
for (a,b) in [(1.5,5.8),(8.8,46.0),(8.8,25),(25,46),(47.4,51.5)]:
    best=(0,0,0)
    for bpm in np.arange(150,172,0.05):
        beat=60/bpm
        for ph in np.arange(0,beat,0.004):
            s=score(bpm,ph,a,b)
            if s>best[0]: best=(s,bpm,ph)
    s,bpm,ph=best; beat=60/bpm
    # first grid beat >= a
    k0=np.ceil((a-ph)/beat); first=ph+k0*beat
    print(f'section {a}-{b}: bpm {bpm:.2f} beat {beat:.4f}s first beat {first:.3f} score {s:.2f} (mean env {env[int(a*fps):int(b*fps)].mean():.2f})')
