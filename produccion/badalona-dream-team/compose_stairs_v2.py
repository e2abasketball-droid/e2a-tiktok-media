# V002 stairs: left Adria = IMG_1108 (ball spin) with one 0.262 s jump-cut that removes the flubbed word "game"
# (3-frame dissolve on the left layer only); right Adria = IMG_1113 exactly as V001 (src 3.71).
import cv2, numpy as np, subprocess, sys, json
A, B, out = '/tmp/bdl/mez/IMG_1108.mp4', '/tmp/bdl/mez/IMG_1113.mp4', sys.argv[1]
A0, CUT_IN, CUT_OUT, B0, DUR = 0.95, 3.668, 3.93, 3.71, 10.6
xcut, feather = 545, 70; fps = 30; W, H = 1080, 1920; n = int(round(DUR * fps)); XF = 3
def reader(p, t0, cnt):
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(t0), '-i', p, '-frames:v', str(cnt), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    fr = []
    while True:
        b = pr.stdout.read(W * H * 3)
        if len(b) < W * H * 3: return fr
        fr.append(np.frombuffer(b, np.uint8).reshape(H, W, 3))
n1 = int(round((CUT_IN - A0) * fps))
s1 = reader(A, A0, n1 + XF); s2 = reader(A, CUT_OUT, n - n1)
fa = s1[:n1] + s2
for k in range(XF):
    t = (k + 1) / (XF + 1)
    fa[n1 + k] = (s1[n1 + k].astype(np.float32) * (1 - t) + s2[k].astype(np.float32) * t).astype(np.uint8)
del s1
fb = reader(B, B0, n); n = min(len(fa), len(fb))
gm = np.zeros((H, W), np.uint8); gm[:860] = 1; gm[1550:] = 1
def warp_of(ia, ib):
    w = np.eye(2, 3, dtype=np.float32)
    try: _, w = cv2.findTransformECC(cv2.cvtColor(ia, cv2.COLOR_BGR2GRAY).astype(np.float32), cv2.cvtColor(ib, cv2.COLOR_BGR2GRAY).astype(np.float32), w, cv2.MOTION_AFFINE, (3, 80, 1e-5), gm, 5)
    except cv2.error: pass
    return w
keys = list(range(0, n, 10)) + [n - 1]; ws = {k: warp_of(fa[k], fb[k]) for k in keys}
def interp(i):
    k0 = max(k for k in keys if k <= i); k1 = min(k for k in keys if k >= i)
    if k0 == k1: return ws[k0]
    t = (i - k0) / (k1 - k0); return ws[k0] * (1 - t) + ws[k1] * t
x = np.arange(W, dtype=np.float32); m = np.clip((x - (xcut - feather / 2)) / feather, 0, 1); m = m * m * (3 - 2 * m)
M = np.repeat(m[None, :], H, 0)[..., None]
reg = (slice(900, 1500), slice(xcut - 200, xcut + 200))
proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out], stdin=subprocess.PIPE)
gains = []
for i in range(n):
    a = fa[i]; b = cv2.warpAffine(fb[i], interp(i), (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    g = (a[reg].reshape(-1, 3).mean(0) + 1) / (b[reg].reshape(-1, 3).mean(0) + 1); gains.append(g)
    b = np.clip(b.astype(np.float32) * np.mean(gains[-15:], 0), 0, 255)
    proc.stdin.write((a.astype(np.float32) * (1 - M) + b * M).astype(np.uint8).tobytes())
proc.stdin.close(); proc.wait()
print(json.dumps({'frames': n, 'cut_frame': n1, 'gain_mean': np.mean(gains, 0).round(3).tolist(), 'shift_keys': {k: ws[k][:, 2].round(2).tolist() for k in keys[::8]}}))
