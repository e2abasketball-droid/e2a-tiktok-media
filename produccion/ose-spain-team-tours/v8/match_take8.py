"""V008: normalise Adria's new take (Adria2_2) to the old A05 source so the V006/V007 A05 grade (A05.cube + face lift) applies 1:1.
Same camera position (background similarity fit: scale 1.0027, rot 0.12 deg, shift 8/-7 px) but a darker auto-exposure, so:
  1. warp the new frames onto the old framing (similarity from ORB background matches, people masked),
  2. per-channel tone curves new -> old fitted on the static background only (temporal medians, people masked by the
     MediaPipe selfie segmenter, dilated), monotonic, from many thousand pixel pairs,
  3. write a 1080x1920 59.94p tv-range clip covering the whole take (video time = take time, lip-sync safe)."""
import sys, subprocess, numpy as np, cv2, json
sys.path.insert(0, '/tmp/ose6/scripts'); import v6fx as V
NEW = '/mnt/project-files/Adria2_2.MP4'; OLD = '/tmp/ose/voice_src/05_Adria_Custom_Program.mp4'
OUT = '/tmp/ose8/src/05_Adria_Custom_Program_V8.mp4'; W, H = 1080, 1920
A = np.load('/tmp/ose8/src/A_new2old.npy')

def frames_at(p, times, vf=''):
    out = []
    for t in times:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', p, '-frames:v', '1'] + (['-vf', vf] if vf else []) +
                             ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        out.append(np.frombuffer(raw, np.uint8).reshape(H, W, 3))
    return np.stack(out)

def bg_median(fr, masks, warp=None):
    if warp is not None:
        fr = np.stack([cv2.warpAffine(f, warp, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT) for f in fr])
        masks = np.stack([cv2.warpAffine(m, warp, (W, H), flags=cv2.INTER_LINEAR, borderValue=255) for m in masks])
    k = np.ones((61, 61), np.uint8); person = np.stack([cv2.dilate((m > 40).astype(np.uint8), k) for m in masks]).astype(bool)
    f = fr.astype(np.float32); f[person] = np.nan
    return np.nanmedian(f, axis=0), person.all(0)

def curves(new_bg, old_bg, valid, pn, po):
    """Mid/high tones from the static background (same pixels, both takes); the shadows below ~32 from quantile matching of
    the same black jacket/hair (person core pixels), because the background has no true blacks. Monotone PCHIP through both."""
    from scipy.interpolate import PchipInterpolator
    C = []
    for c in range(3):
        x = new_bg[..., c][valid]; y = old_bg[..., c][valid]
        bins = np.arange(32, 257, 6); xs, ys = [], []
        for a, b in zip(bins[:-1], bins[1:]):
            s = (x >= a) & (x < b)
            if s.sum() > 400: xs.append(np.median(x[s])); ys.append(np.median(y[s]))
        q = np.array([1, 3, 6, 10, 15, 20, 25, 30, 35, 40])
        qx = np.percentile(pn[:, c], q); qy = np.percentile(po[:, c], q); keep = qx < 30
        X = np.r_[0, qx[keep], xs, 255]; Y = np.r_[0, qy[keep], ys, 255]
        o = np.argsort(X); X, Y = X[o], np.maximum.accumulate(Y[o]); u = np.r_[True, np.diff(X) > 1.5]; X, Y = X[u], Y[u]
        lut = PchipInterpolator(X, Y)(np.arange(256))
        lut = np.convolve(np.pad(lut, 4, mode='edge'), np.ones(9) / 9, 'valid')
        C.append(np.clip(np.maximum.accumulate(lut), 0, 255))
    return np.stack(C)

if __name__ == '__main__':
    old = frames_at(OLD, [0.3, 0.9, 1.5, 2.1, 2.7, 3.3])
    new = frames_at(NEW, [1.6, 2.2, 2.8, 3.4, 4.0, 4.6])
    mo = V.person_masks(old, '/tmp/ose8/src/mask_old.npz'); mn = V.person_masks(new, '/tmp/ose8/src/mask_new.npz')
    ob, op = bg_median(old, mo); nb, npm = bg_median(new, mn, A)
    valid = ~np.isnan(ob).any(-1) & ~np.isnan(nb).any(-1)
    valid[:40] = valid[-40:] = False; valid[:, :40] = valid[:, -40:] = False
    k = np.ones((15, 15), np.uint8); core = lambda mm: np.stack([cv2.erode((x > 200).astype(np.uint8), k) for x in mm]).astype(bool)
    L = curves(nb, ob, valid, new[core(mn)].astype(np.float32), old[core(mo)].astype(np.float32)); np.save('/tmp/ose8/src/curves_new2old.npy', L)
    d0 = np.abs(nb[valid] - ob[valid]).mean(0); nm = np.stack([L[c][np.clip(np.nan_to_num(nb[..., c]), 0, 255).astype(int)] for c in range(3)], -1)
    print('background pixels', int(valid.sum()), 'mean abs diff before', d0.round(1), 'after', np.abs(nm[valid] - ob[valid]).mean(0).round(1))
    print('curve samples (in->out R,G,B):', [(v, *L[:, v].round(0)) for v in (16, 64, 128, 192, 235)])
    lut = L.astype(np.uint8)
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', NEW, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '60000/1001', '-i', '-',
                            '-vf', 'scale=out_range=tv:out_color_matrix=bt601,format=yuv420p', '-c:v', 'libx264', '-crf', '10', '-preset', 'medium',
                            '-color_range', 'tv', '-colorspace', 'smpte170m', '-an', OUT], stdin=subprocess.PIPE)
    n = 0
    while True:
        b = dec.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        f = cv2.warpAffine(np.frombuffer(b, np.uint8).reshape(H, W, 3), A, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
        f = np.stack([lut[c][f[..., c]] for c in range(3)], -1); enc.stdin.write(f.tobytes()); n += 1
    enc.stdin.close(); enc.wait(); print('frames', n, '->', OUT)
