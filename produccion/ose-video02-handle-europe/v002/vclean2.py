#!/usr/bin/env python3
"""V002 founder voice restoration: declip -> DeepFilterNet3 (neural speech enhancement, atten limit per variant)
-> HPF/LPF -> corrective EQ -> gentle comp -> de-ess -> loudness -20 LUFS. Run with the venv that has deepfilternet.
usage: vclean2.py name in_L.wav outdir"""
import sys, subprocess, numpy as np, torch
from scipy.io import wavfile
from df.enhance import enhance, init_df
name, src, out = sys.argv[1:4]
VAR = {'natural': 12, 'balanced': 18, 'max': None}
subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-af','adeclip=w=55:o=75',f'{out}/{name}_declip.wav'],check=True)
sr, a = wavfile.read(f'{out}/{name}_declip.wav'); a = a.astype(np.float32) / 32768
a = a[:, 0] if a.ndim > 1 else a
model, st, _ = init_df(model_base_dir='/tmp/dfm/DeepFilterNet3')
# per-founder corrective EQ (measured: Alfred lav brighter/boxier at 400 Hz, Adria handheld darker)
EQ = {'alfred': 'equalizer=f=420:t=q:w=1.2:g=-3,equalizer=f=3000:t=q:w=1.0:g=1.0,equalizer=f=7500:t=q:w=1.5:g=-1.5',
      'adria':  'equalizer=f=250:t=q:w=1.2:g=-1.5,equalizer=f=3200:t=q:w=1.0:g=2.0,equalizer=f=7000:t=q:w=1.5:g=-0.5'}[name]
for v, lim in VAR.items():
    o = enhance(model, st, torch.from_numpy(a)[None], atten_lim_db=lim)[0].numpy()
    wavfile.write(f'{out}/{name}_dfn_{v}.wav', 48000, o)
    chain = (f'highpass=f=85,lowpass=f=14500,{EQ},deesser=i=0.35,'
             'acompressor=threshold=-24dB:ratio=2:attack=8:release=120:makeup=2,loudnorm=I=-20:TP=-3:LRA=7')
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{out}/{name}_dfn_{v}.wav','-af',chain,'-ar','48000',
                    f'{out}/{name}_{v}.wav'],check=True)
print('done', name)
