"""V007 frame QC: black frames, frozen/duplicated frames (mean abs diff to previous < 0.15 on 135x240 luma), one-frame blinks
(luma jumps away and back by > 18 levels), plus the cut list for context. Writes qc/qc_frames.json."""
import sys, json, subprocess, numpy as np
f = sys.argv[1]; W, H = 135, 240
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'scale={W}:{H},format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
y = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.int16); n = len(y)
m = y.reshape(n, -1).mean(1); d = np.abs(np.diff(y, axis=0)).reshape(n - 1, -1).mean(1)
black = [int(i) for i in np.where(m < 12)[0]]
frozen = [int(i + 1) for i in np.where(d < 0.15)[0]]
blinks = [int(i) for i in range(1, n - 1) if abs(m[i] - m[i - 1]) > 18 and abs(m[i] - m[i + 1]) > 18 and abs(m[i - 1] - m[i + 1]) < 6]
R = dict(frames=n, black=black, frozen=frozen, blinks=blinks, min_luma=round(float(m.min()), 1), min_diff=round(float(d.min()), 3))
print(R); json.dump(R, open(sys.argv[2], 'w'))
