#!/usr/bin/env python3
"""Mix presenter + VO phrases + edited music from a JSON plan.
Usage: mix_audio.py plan.json out.wav
plan: {duration, presenter:{src,in,out,at,fade_out}, vo:{src, phrases:[{in,out,at}]},
       music:{src, pieces:[[in,out]], at, xfade, gain_db, duck_db, duck:[[t0,t1]], fade_out:[t0,t1]},
       target_lufs, tp}"""
import json, subprocess, sys, numpy as np
SR = 48000
def load(src, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', src]
    if af: cmd += ['-af', af]
    cmd += ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def ramp(n, a, b): return np.linspace(a, b, max(n, 1), dtype=np.float32)[:, None]
def db(x): return 10 ** (x / 20)
p = json.load(open(sys.argv[1])); out = sys.argv[2]
N = int(p['duration'] * SR); mix = np.zeros((N, 2), np.float32)
def place(buf, at, gain=1.0):
    i = int(round(at * SR)); j = min(N, i + len(buf))
    if j > i: mix[i:j] += buf[:j - i] * gain
# presenter (real voice, untouched words)
if 'presenter' in p:
    pr = p['presenter']
    x = load(pr['src'], 'highpass=f=80,afftdn=nr=8:nf=-45,acompressor=threshold=-18dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-2:LRA=9')
    x = x[int(pr['in'] * SR):int(pr['out'] * SR)]
    fo = int(pr.get('fade_out', 0.15) * SR); x[-fo:] *= ramp(fo, 1, 0); fi = int(0.02 * SR); x[:fi] *= ramp(fi, 0, 1)
    place(x, pr['at'], db(pr.get('gain_db', 0)))
# VO (one take, phrase placement only)
vo = p['vo']; v = load(vo['src'], 'highpass=f=70,acompressor=threshold=-20dB:ratio=2.2:attack=6:release=150,loudnorm=I=-16:TP=-2:LRA=8')
voice_spans = []
for ph in vo['phrases']:
    x = v[int(ph['in'] * SR):int(ph['out'] * SR)].copy(); f = int(0.03 * SR)
    x[:f] *= ramp(f, 0, 1); x[-f:] *= ramp(f, 1, 0)
    place(x, ph['at'], db(vo.get('gain_db', 0))); voice_spans.append((ph['at'], ph['at'] + (ph['out'] - ph['in'])))
# music edit
m = p['music']; src = load(m['src']); xf = int(m.get('xfade', 0.03) * SR); mus = None
for a, b in m['pieces']:
    seg = src[int(a * SR):int(b * SR)].copy()
    if mus is None: mus = seg
    else:
        seg[:xf] *= ramp(xf, 0, 1); mus[-xf:] *= ramp(xf, 1, 0)
        mus = np.concatenate([mus[:-xf], mus[-xf:] + seg[:xf], seg[xf:]])
g = np.full((len(mus), 1), db(m.get('gain_db', 0)), np.float32)
# ducking under any voice (presenter + VO), 120 ms attack / 250 ms release
spans = list(voice_spans) + [tuple(s) for s in m.get('duck', [])]
env = np.ones(len(mus), np.float32); d = db(m.get('duck_db', -9))
for t0, t1 in spans:
    i0 = int((t0 - m['at'] - 0.12) * SR); i1 = int((t1 - m['at'] + 0.25) * SR)
    a0, a1 = max(0, i0), min(len(env), i1)
    if a1 <= a0: continue
    seg = np.full(a1 - a0, d, np.float32)
    r = min(int(0.12 * SR), len(seg)); seg[:r] = np.linspace(1, d, r) if i0 >= 0 else seg[:r]
    rr = min(int(0.25 * SR), len(seg)); seg[-rr:] = np.linspace(d, 1, rr)
    env[a0:a1] = np.minimum(env[a0:a1], seg)
mus *= g * env[:, None]
if 'fade_out' in m:
    t0, t1 = m['fade_out']; i0 = int((t0 - m['at']) * SR); i1 = int((t1 - m['at']) * SR)
    if i0 < len(mus):
        mus[i0:min(i1, len(mus))] *= ramp(min(i1, len(mus)) - i0, 1, 0); mus[i1:] = 0
if 'fade_in' in m:
    fi = int(m['fade_in'] * SR); mus[:fi] *= ramp(fi, 0, 1)
place(mus, m['at'])
tmp = out + '.raw.wav'
if p.get('no_norm'):
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s16le',out],input=mix.tobytes(),check=True); sys.exit(0)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', tmp], input=mix.tobytes(), check=True)
I, TP = p.get('target_lufs', -16), p.get('tp', -1.5)
r = subprocess.run(['ffmpeg', '-i', tmp, '-af', f'loudnorm=I={I}:TP={TP}:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
js = json.loads(r[r.rfind('{'):r.rfind('}') + 1])
af = (f"loudnorm=I={I}:TP={TP}:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
      f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,aresample=48000,alimiter=limit={db(TP-0.3):.4f}:level=false")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', af, '-c:a', 'pcm_s16le', out], check=True)
print('mixed', out, 'measured', js['input_i'])
