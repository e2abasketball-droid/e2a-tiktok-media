#!/usr/bin/env python3
"""bi3r V02 audio (copy of _mix-bi3r.py): music bed (cine-10x isolated 52.6 s extension, premix) + editorial SFX accents (E2A-generated one-shots in public/sfx, no bounce,
no squeak) placed on the edit events from the generator meta, then the standard voice-dynamics mix at -14 LUFS.
  python3 _mix-bi3r.py --meta meta.json --music music.mp3 --out bed.wav"""
import argparse, json, os, subprocess
T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
MAP = {"impact": ("impact", -9.0), "whoosh": ("whoosh", -13.0), "swish": ("swish", -12.0), "tick": ("tick", -15.0), "rewind": ("whip", -15.0)}
ap = argparse.ArgumentParser(); ap.add_argument("--meta"); ap.add_argument("--music"); ap.add_argument("--out"); a = ap.parse_args()
ev = json.load(open(a.meta))["sfx"]
ins, fl = ["-i", a.music], []
for i, e in enumerate(ev):
    name, db = MAP[e["name"]]
    ins += ["-i", os.path.join(T, "public", "sfx", name + ".mp3")]
    ms = int(round(e["t"] * 1000))
    fl.append(f"[{i + 1}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={db + 20 * __import__('math').log10(e['vol']):.2f}dB,adelay={ms}|{ms}[e{i}]")
fl.append("[0:a]aformat=sample_rates=48000:channel_layouts=stereo[m];[m]" + "".join(f"[e{i}]" for i in range(len(ev))) + f"amix=inputs={len(ev) + 1}:normalize=0:duration=first[o]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fl), "-map", "[o]", "-c:a", "pcm_s24le", a.out], check=True)
print(json.dumps([[e["t"], MAP[e["name"]][0]] for e in ev]))
