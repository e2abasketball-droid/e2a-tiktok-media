#!/usr/bin/env python3
"""Side-by-side QA film: LEFT = the owner's reference, time-warped so its ten releases / catches land on the production
times; RIGHT = the E2A proof render. Internal QA only: the output contains third-party frames, so it is written to the
private project folder and NEVER committed to this public repo.
  python3 -I ref_compare.py <reference.mp4> <proof.mp4> <E2A_212_RotationEvents.json> <out.mp4>"""
import json, subprocess, sys
import numpy as np
ref, proof, evp, out = sys.argv[1:5]
ev = json.load(open(evp))["events"]
pts = [(0.0, 0.0)]
for e in ev:
    pts += [(e["production_release_s"], e["source_release_s"]), (e["production_catch_s"], e["source_catch_s"])]
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", proof], capture_output=True, text=True).stdout)
pts.append((dur, min(11.1, pts[-1][1] + (dur - pts[-1][0]) * 0.6)))
P, S = np.array(pts).T
W, H = 384, 848
rf = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", ref, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout, np.uint8).reshape(-1, H, W, 3)
PW, PH = 540, 960
pf = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", proof, "-vf", f"scale={PW}:{PH}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout, np.uint8).reshape(-1, PH, PW, 3)
OW = 434  # reference scaled to 960 high
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW + PW}x{PH}", "-r", "30", "-i", "-",
                        "-c:v", "libx264", "-crf", "24", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
idx = (np.arange(H * PH // PH) )
ys = (np.arange(PH) * H / PH).astype(int); xs = (np.arange(OW) * W / OW).astype(int)
for i in range(len(pf)):
    t = i / 30
    st = float(np.interp(t, P, S))
    r = rf[min(len(rf) - 1, int(round(st * 60)))][ys][:, xs]
    enc.stdin.write(np.concatenate([r, pf[i]], axis=1).tobytes())
enc.stdin.close(); enc.wait()
print("compare", out, len(pf), "frames")
