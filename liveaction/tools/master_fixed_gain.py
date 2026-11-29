#!/usr/bin/env python3
"""E2A master (owner rule 2026-11-29): reach target LUFS with ONE fixed gain + true-peak limiter. No loudnorm, no bus compression.
Usage: master_fixed_gain.py in.wav out.wav [target=-14] [tp=-1.0]. Reports gain, limiter gain reduction and final I/TP."""
import sys,subprocess,re,numpy as np
inp,out=sys.argv[1],sys.argv[2]; T=float(sys.argv[3]) if len(sys.argv)>3 else -14.0; TP=float(sys.argv[4]) if len(sys.argv)>4 else -1.0
def meas(f):
    r=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    s=r[r.rfind('Summary'):]; I=float(re.search(r'I:\s+(-?[\d.]+)',s).group(1)); P=float(re.search(r'Peak:\s+(-?[\d.]+)',s).group(1)); return I,P
I0,P0=meas(inp); g=T-I0
lim=10**((TP-0.3)/20)
af=f"volume={g:.2f}dB,aresample=192000,alimiter=limit={lim:.4f}:attack=1:release=60:level=false,aresample=48000"
subprocess.run(['ffmpeg','-v','error','-y','-i',inp,'-af',af,'-c:a','pcm_s24le',out],check=True)
I1,P1=meas(out)
def load(f):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32)
a=load(inp)*10**(g/20); b=load(out); n=min(len(a),len(b)); a,b=a[:n],b[:n]
w=4800; ga=[]
for i in range(0,n-w,w):
    ra=np.sqrt(np.mean(a[i:i+w]**2))+1e-9; rb=np.sqrt(np.mean(b[i:i+w]**2))+1e-9; ga.append(20*np.log10(rb/ra))
ga=np.array(ga); print(f"in I={I0} TP={P0} | gain {g:+.2f} dB | limiter GR per 100ms: max {(-ga).max():.2f} dB, >1dB in {(ga<-1).sum()} of {len(ga)} windows | out I={I1} TP={P1}")
