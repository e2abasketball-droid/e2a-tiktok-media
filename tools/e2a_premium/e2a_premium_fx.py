"""E2A premium real-footage FX library (from OSE Spain Team Tours V003 -> V006 Signature Campaign).
Plane tracking (KLT + RANSAC homographies on wall/floor texture, people excluded), person occlusion mattes
(MediaPipe selfie-multiclass + guided-filter refine), text/graphics warped onto the plane with motion blur, per-word reveals,
dashed routes. See tools/e2a_premium/README.md for the technique catalogue and the rules learned on V006.
Paths: set E2A_FONT_DIR (Barlow TTFs), E2A_MONTSERRAT_VF and E2A_SEG_MODEL; defaults are the cloud work dirs."""
import numpy as np, cv2, subprocess, json, sys, os
from PIL import Image, ImageDraw, ImageFont
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
FONT = os.environ.get('E2A_MONTSERRAT_VF', '/tmp/ose2/rm/public/fonts/Montserrat-VF.ttf')
ORANGE = (243, 130, 15); WHITE = (246, 246, 244)
W, H = 1080, 1920

def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).copy()

def save(frames, path):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                          '-c:v', 'libx264', '-crf', '12', '-preset', 'medium', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()

_seg = None
def person_masks(frames, cache):
    global _seg
    if os.path.exists(cache): return np.load(cache)['m']
    if _seg is None:
        _seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
            base_options=BaseOptions(model_asset_path=os.environ.get('E2A_SEG_MODEL', '/tmp/ose2/models/selfie_multiclass_256x256.tflite')), output_confidence_masks=True))
    out = []
    for f in frames:
        r = _seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(f)))
        p = 1 - r.confidence_masks[0].numpy_view()
        out.append(cv2.resize(p.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR))
    m = (np.stack(out) * 255).astype(np.uint8); np.savez_compressed(cache, m=m); return m

def guided(I, p, r=8, eps=2e-3):
    mean = lambda x: cv2.boxFilter(x, -1, (2 * r + 1, 2 * r + 1))
    mI, mp_ = mean(I), mean(p); a = (mean(I * p) - mI * mp_) / (mean(I * I) - mI * mI + eps); b = mp_ - a * mI
    return mean(a) * I + mean(b)

def refine(frame, m8):
    p = np.clip((m8.astype(np.float32) / 255 - 0.3) / 0.35, 0, 1)
    small = cv2.resize(frame, (W // 2, H // 2)); g = cv2.cvtColor(small, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    q = guided(g, cv2.resize(p, (W // 2, H // 2)), 6, 1e-3)
    return np.clip(cv2.resize(q, (W, H)), 0, 1)

def track(frames, ref, region, masks, step_detect=1):
    """H[t] maps frame t -> ref frame (planar). region: polygon (ref coords) where the plane's texture is."""
    N = len(frames); Hs = [None] * N; Hs[ref] = np.eye(3)
    gray = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in frames]
    poly = np.array(region, np.float32).reshape(-1, 1, 2)
    stats = []
    for d in (1, -1):
        i = ref
        while 0 <= i + d < N:
            j = i + d
            pi = cv2.perspectiveTransform(poly, np.linalg.inv(Hs[i])).astype(np.int32)
            m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [pi], 255)
            m[cv2.dilate((masks[i] > 70).astype(np.uint8), np.ones((25, 25), np.uint8)) > 0] = 0
            p0 = cv2.goodFeaturesToTrack(gray[i], 900, 0.005, 9, mask=m, blockSize=7)
            p1, st, _ = cv2.calcOpticalFlowPyrLK(gray[i], gray[j], p0, None, winSize=(31, 31), maxLevel=4)
            pb, st2, _ = cv2.calcOpticalFlowPyrLK(gray[j], gray[i], p1, None, winSize=(31, 31), maxLevel=4)
            ok = (st[:, 0] == 1) & (st2[:, 0] == 1) & (np.linalg.norm((p0 - pb)[:, 0], axis=1) < 0.8)
            Hji, inl = cv2.findHomography(p1[ok], p0[ok], cv2.RANSAC, 1.5)
            Hs[j] = Hs[i] @ Hji; Hs[j] /= Hs[j][2, 2]
            stats.append(int(inl.sum()) if inl is not None else 0)
            i = j
    return Hs, stats

_FD = os.environ.get('E2A_FONT_DIR', '/tmp/ose6/fonts')   # TTF copies of template/public/fonts/e2a/*.woff2 (fontTools + brotli)
BARLOW = {800: f'{_FD}/BarlowCondensed-800.ttf', 700: f'{_FD}/BarlowCondensed-700.ttf', 600: f'{_FD}/BarlowCondensed-600.ttf',
          'semi600': f'{_FD}/BarlowSemiCondensed-600.ttf', 'semi700': f'{_FD}/BarlowSemiCondensed-700.ttf'}
def _font(L, scale, wdef):
    """V006: E2A typography system (Barlow Condensed 800 = L1, Barlow Semi Condensed = L3) unless a line asks for the legacy VF."""
    if L.get('font') == 'mont':
        f = ImageFont.truetype(FONT, int(L['size'] * scale)); f.set_variation_by_axes([L.get('weight', wdef)]); return f
    key = L.get('font') or L.get('weight', wdef)
    return ImageFont.truetype(BARLOW.get(key, BARLOW[800]), int(L['size'] * scale))
def render_lines(lines, scale=2):
    """lines: [{text,size,color|colors,weight,track,lh,times}] or [{image,size(height px),times:[t]}], stacked & centred.
    Returns RGBA float image (text space, straight alpha) + per-word boxes (normalised) with their reveal times."""
    items = []
    for L in lines:
        if 'row' in L:                                    # e.g. official lock-up: [E2A logo] x [OSE logo], each element with its own reveal time
            els = []
            for e in L['row']:
                if 'image' in e:
                    im = Image.open(e['image']).convert('RGBA'); h = int(e['size'] * scale); w = int(im.width * h / im.height)
                    els.append(dict(kind='img', im=im.resize((w, h), Image.LANCZOS), w=w, h=h, e=e))
                else:
                    f = _font(e, scale, 500)
                    bb = f.getbbox(e['text']); els.append(dict(kind='txt', f=f, w=bb[2] - bb[0], h=bb[3] - bb[1], bb=bb, e=e))
            gap = L.get('gap_px', 20) * scale
            items.append(dict(kind='row', els=els, gap=gap, w=sum(x['w'] for x in els) + gap * (len(els) - 1), h=max(x['h'] for x in els), L=L))
            continue
        if 'image' in L:
            im = Image.open(L['image']).convert('RGBA'); h = int(L['size'] * scale); w = int(im.width * h / im.height)
            items.append(dict(kind='img', im=im.resize((w, h), Image.LANCZOS), w=w, h=h, L=L))
            continue
        f = _font(L, scale, 800)
        words = L['text'].split(' '); sp = L['gap_px'] * scale if 'gap_px' in L else f.getlength(' ') * 0.9; tr = L.get('track', 0.0) * L['size'] * scale
        wl = [sum(f.getlength(ch) for ch in w) + tr * (len(w) - 1) for w in words]; tw = sum(wl) + sp * (len(words) - 1)
        asc, desc = f.getmetrics()
        items.append(dict(kind='txt', f=f, words=words, wl=wl, sp=sp, tr=tr, w=tw, h=(asc + desc) * L.get('lh', 1.02), asc=asc, desc=desc, L=L))
    pad = int(20 * scale)
    TW = int(max(i['w'] for i in items) + 2 * pad); TH = int(sum(i['h'] + i['L'].get('gap', 0) * scale for i in items) + 2 * pad)
    img = Image.new('RGBA', (TW, TH), (0, 0, 0, 0)); d = ImageDraw.Draw(img); boxes = []; y = pad
    for it in items:
        L = it['L']; x = (TW - it['w']) / 2
        if it['kind'] == 'row':
            for e in it['els']:
                ey = y + (it['h'] - e['h']) / 2
                if e['kind'] == 'img': img.alpha_composite(e['im'], (int(x), int(ey)))
                else: d.text((x - e['bb'][0], ey - e['bb'][1]), e['e']['text'], font=e['f'], fill=tuple(e['e']['color']) + (255,))
                boxes.append(dict(word='<row>', x0=x / TW, x1=(x + e['w']) / TW, y0=ey / TH, y1=(ey + e['h']) / TH, t=e['e']['t'], dur=e['e'].get('dur')))
                x += e['w'] + it['gap']
        elif it['kind'] == 'img':
            img.alpha_composite(it['im'], (int(x), int(y)))
            boxes.append(dict(word='<img>', x0=x / TW, x1=(x + it['w']) / TW, y0=y / TH, y1=(y + it['h']) / TH, t=L['times'][0], dur=L.get('dur')))
        else:
            cols = L.get('colors') or [L['color']] * len(it['words'])
            for k, (w, ww) in enumerate(zip(it['words'], it['wl'])):
                cx = x
                for ch in w:
                    d.text((cx, y), ch, font=it['f'], fill=tuple(cols[k]) + (255,)); cx += it['f'].getlength(ch) + it['tr']
                boxes.append(dict(word=w, x0=x / TW, x1=(x + ww) / TW, y0=y / TH, y1=(y + it['asc'] + it['desc']) / TH, t=L['times'][k], dur=L.get('dur')))
                x += ww + it['sp']
        y += it['h'] + L.get('gap', 0) * scale
    return np.asarray(img).astype(np.float32) / 255, boxes

def bezier(p0, p1, p2, n=200):
    t = np.linspace(0, 1, n)[:, None]; p0, p1, p2 = map(np.float32, (p0, p1, p2))
    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2

def draw_path(P, t, cfg):
    """route line in ref-frame space: dashed draw-on between t0..t1, small ring at the end. Returns (rgb premult, alpha)."""
    pts = bezier(*P['ctrl']); seg = np.linalg.norm(np.diff(pts, axis=0), axis=1); L = np.concatenate([[0], np.cumsum(seg)])
    p = np.clip((t - P['t0']) / (P['t1'] - P['t0']), 0, 1); p = 1 - (1 - p) ** 2
    A = np.zeros((H, W), np.uint8)
    if p > 0:
        upto = p * L[-1]; on, off = P.get('dash', (26, 16))
        for k in range(len(pts) - 1):
            if L[k] > upto: break
            if (L[k] % (on + off)) < on:
                cv2.line(A, tuple(np.int32(pts[k] * 4)), tuple(np.int32(pts[k + 1] * 4)), 255, P.get('width', 6), cv2.LINE_AA, shift=2)
        if p >= 1:
            q = np.clip((t - P['t1']) / 0.25, 0, 1); r = int(P.get('ring', 18) * (0.4 + 0.6 * q))
            c = tuple(np.int32(pts[-1] * 4))
            cv2.circle(A, c, r * 4, 255, P.get('width', 6), cv2.LINE_AA, shift=2)
            cv2.circle(A, c, max(1, r // 3) * 4, 255, -1, cv2.LINE_AA, shift=2)
    a = A.astype(np.float32) / 255
    col = np.float32(P.get('color', ORANGE)) / 255
    return a[..., None] * col, a

def word_alpha(shape, boxes, t, style='rise', dur=0.16):
    """per-pixel animation alpha in text space at time t."""
    Ht, Wt = shape[:2]; A = np.zeros((Ht, Wt), np.float32); dy = np.zeros((Ht, Wt), np.float32)
    for b in boxes:
        x0, x1, y0, y1 = max(0, int(b['x0'] * Wt) - 4), min(Wt, int(b['x1'] * Wt) + 4), max(0, int(b['y0'] * Ht) - 6), min(Ht, int(b['y1'] * Ht) + 6)
        p = np.clip((t - (b['t'] - 0.03)) / (b.get('dur') or dur), 0, 1); p = 1 - (1 - p) ** 3
        if p <= 0: continue
        if style == 'rise':                                     # wipe up from the word's baseline (rises from behind)
            cut = y1 - (y1 - y0) * p
            yy = np.arange(y0, y1)[:, None]; m = np.clip((yy - cut) / 10 + 1, 0, 1)
            A[y0:y1, x0:x1] = np.maximum(A[y0:y1, x0:x1], m * min(1, p * 1.6))
        else:                                                   # wipe along the reading direction
            cut = x0 + (x1 - x0) * p
            xx = np.arange(x0, x1)[None, :]; m = np.clip((cut - xx) / 14 + 1, 0, 1)
            A[y0:y1, x0:x1] = np.maximum(A[y0:y1, x0:x1], m * min(1, p * 1.4))
    return A

def line_kernel(v, L):
    k = int(max(3, round(L))) | 1; K = np.zeros((k, k), np.float32); c = k // 2
    u = v / (np.linalg.norm(v) + 1e-9)
    for s in np.linspace(-c, c, 4 * k):
        K[int(round(c + s * u[1])), int(round(c + s * u[0]))] = 1
    return K / K.sum()

def composite(frames, masks, Hs, layer, boxes, quad_ref, times, cfg):
    """layer: RGBA text image (text space). quad_ref: 4 corners in ref frame (tl,tr,br,bl). times: reel time of each frame."""
    Ht, Wt = layer.shape[:2]
    src = np.float32([[0, 0], [Wt, 0], [Wt, Ht], [0, Ht]])
    q = np.float32(quad_ref).reshape(-1, 1, 2)
    corners = np.stack([cv2.perspectiveTransform(q, np.linalg.inv(Hm))[:, 0] for Hm in Hs])     # N x 4 x 2
    # temporal smoothing of the projected corners (removes tracking jitter, keeps the camera move)
    from scipy.ndimage import gaussian_filter1d
    cs = gaussian_filter1d(corners, cfg.get('smooth', 1.0), axis=0, mode='nearest')
    out = []
    fade_in, fade_out = cfg.get('fade_in'), cfg.get('fade_out')
    for i, f in enumerate(frames):
        t = times[i]
        A = word_alpha(layer.shape, boxes, t, cfg.get('anim', 'rise'), cfg.get('anim_dur', 0.16))
        g = 1.0
        if fade_out: g *= np.clip((fade_out[1] - t) / (fade_out[1] - fade_out[0]), 0, 1)
        if fade_in: g *= np.clip((t - fade_in[0]) / (fade_in[1] - fade_in[0]), 0, 1)
        Mr = cv2.getPerspectiveTransform(np.float32(quad_ref), cs[i].astype(np.float32))      # ref frame -> frame i
        has_path = 'path' in cfg and t >= cfg['path']['t0']
        if (g <= 0 or A.max() <= 0) and not has_path: out.append(f); continue
        pre = layer[..., :3] * (layer[..., 3] * A * g)[..., None]; al = layer[..., 3] * A * g
        M = cv2.getPerspectiveTransform(src, cs[i].astype(np.float32))
        rgb = cv2.warpPerspective(pre, M, (W, H), flags=cv2.INTER_LINEAR)
        a = cv2.warpPerspective(al, M, (W, H), flags=cv2.INTER_LINEAR)
        if has_path:
            prgb, pa = draw_path(cfg['path'], t, cfg)
            prgb = cv2.warpPerspective(prgb * g, Mr, (W, H), flags=cv2.INTER_LINEAR); pa = cv2.warpPerspective(pa * g, Mr, (W, H), flags=cv2.INTER_LINEAR)
            rgb = rgb * (1 - pa[..., None]) + prgb; a = a + pa * (1 - a)
        v = (cs[min(i + 1, len(cs) - 1)] - cs[max(i - 1, 0)]).mean(0) / 2          # px per frame
        L = 0.5 * np.linalg.norm(v)
        if L > 1.5:
            K = line_kernel(v, L); rgb = cv2.filter2D(rgb, -1, K); a = cv2.filter2D(a, -1, K)
        a = cv2.GaussianBlur(a, (0, 0), cfg.get('soft', 0.6)); rgb = cv2.GaussianBlur(rgb, (0, 0), cfg.get('soft', 0.6))
        occ = refine(f, masks[i]) if cfg.get('behind', True) else np.zeros((H, W), np.float32)
        if cfg.get('occluders'):                                   # static scene objects in front of the plane (hoop poles)
            om = np.zeros((H, W), np.uint8)
            for poly in cfg['occluders']:
                pp = cv2.perspectiveTransform(np.float32(poly).reshape(-1, 1, 2), Mr)
                cv2.fillPoly(om, [np.int32(pp * 4)], 255, cv2.LINE_AA, shift=2)
            occ = np.maximum(occ, cv2.GaussianBlur(om.astype(np.float32) / 255, (0, 0), 1.2))
        k = a * (1 - occ) * cfg.get('opacity', 0.96)
        ff = f.astype(np.float32) / 255
        col = rgb / np.maximum(a[..., None], 1e-4)
        if cfg.get('texture'):                                     # let the surface's own texture show through the paint
            hp = ff - cv2.GaussianBlur(ff, (0, 0), 5)
            col = col + hp.mean(2, keepdims=True) * cfg['texture']
        if cfg.get('floor'):                                       # painted look: follow the floor's light, keep a little grain
            lum = ff.mean(2, keepdims=True); shade = np.clip(lum / max(1e-3, float(np.median(lum))), 0.7, 1.2) ** 0.6
            col = col * shade * 0.9 + ff * 0.1
        o = ff * (1 - k[..., None]) + col * k[..., None]
        out.append((np.clip(o, 0, 1) * 255 + 0.5).astype(np.uint8))
    return out, cs

def band_edge(frame, x0, x1, y0, y1):
    """y of the light-brick / black-padding boundary per column (robust line fit) -> (slope, intercept)."""
    g = cv2.GaussianBlur(cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 2)
    gy = g[y0 + 1:y1] - g[y0:y1 - 1]                     # bright above -> dark below = negative step
    xs = np.arange(x0, x1, 8); ys = y0 + np.argmin(gy[:, xs], axis=0)
    best = None
    for _ in range(300):
        i, j = np.random.choice(len(xs), 2, replace=False)
        if xs[i] == xs[j]: continue
        s = (ys[j] - ys[i]) / (xs[j] - xs[i]); b = ys[i] - s * xs[i]; inl = np.abs(ys - (s * xs + b)) < 4
        if best is None or inl.sum() > best[0]: best = (inl.sum(), inl)
    s, b = np.polyfit(xs[best[1]], ys[best[1]], 1)
    return float(s), float(b), int(best[0]), len(xs)
