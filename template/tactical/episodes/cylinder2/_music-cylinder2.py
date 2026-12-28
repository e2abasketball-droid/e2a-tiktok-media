#!/usr/bin/env python3
"""THE CYLINDER PRINCIPLE music bed (adapted from the 2-1-2 DEFENSE tool): E2A's own cinematic library track cine-10 (ElevenLabs Music, E2A account, already in
music/cinematic/; no new purchase), extended to the 63 s episode by repeating 12 bars from its drop (bar-aligned
crossfade), then lined up / ducked / calibrated by music/e2a_cinematic.py exactly like the other episodes.
  python3 template/tactical/episodes/cylinder/_music-cylinder.py MODE DURATION PAYOFF DROP"""
import json, os, subprocess, sys, tempfile
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
sys.path.insert(0, os.path.join(R, "music"))
import e2a_cinematic as C  # noqa: E402
SR = 48000
BAR = 4 * 60 / 126
lib = json.load(open(C.LIB))
t = dict(next(x for x in lib["tracks"] if x["id"] == "cine-10"))
src = os.path.join(R, "music", "cinematic", t["file"])
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
N = 8
j = int(round((t["drop"] + N * BAR) * SR))
k = int(round(t["drop"] * SR))
xf = int(0.35 * SR)
w = np.linspace(0, 1, xf)[:, None]
y = np.concatenate([x[:j - xf], x[j - xf:j] * (1 - w) + x[k - xf:k] * w, x[k:]])
tmp = tempfile.mkdtemp()
out = os.path.join(tmp, "cine-10x.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", out], input=y.astype(np.float32).tobytes(), check=True)
t.update({"id": "cine-10", "file": out, "duration": round(len(y) / SR, 2), "drop": t["drop"], "climax": round(t["climax"] + N * BAR, 2)})
L2 = os.path.join(tmp, "library.json")
json.dump({**lib, "tracks": [t]}, open(L2, "w"))
C.LIB = L2
Z = os.path.join(R, "template")
M = sys.argv[1] if len(sys.argv) > 1 else "A"
sys.argv = ["e2a_cinematic.py", "--words", os.path.join(Z, f"tactical/episodes/cylinder2/cylinder2-{M}.words.json"), "--duration", sys.argv[2],
            "--voice", os.path.join(Z, f"public/cylinder2/voice-{M}.wav"), "--out", os.path.join(Z, f"public/cylinder2/music-{M}.mp3"),
            "--story", "tactical", "--track", "cine-10", "--payoff-at", sys.argv[3], "--drop-at", sys.argv[4]]
print("extended cine-10:", t["duration"], "s, climax", t["climax"])
C.main()
