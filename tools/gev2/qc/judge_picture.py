"""E2A Graphics Engine V2 / QC: the rendered picture. Black, blank and repeated frames, flashes, flicker (tools/gev2/blink.py, only where the
camera stands still), clipped highlights, crushed blacks, the ball against its background, red that nobody asked for, and whether ball and
picture still read on a phone 360 px wide. Everything is measured on 360 x 640 pixels = what the phone shows."""
import subprocess

import numpy as np

from piece import find, runs          # first: it puts the folders of the other judges on the path

import blink
import judge_graphics as G

W, H = 360, 640
BLACK, FLAT = 6.0, 3.0                   # mean and spread of the brightness, 0..255
FREEZE = 3                               # so many equal frames in a row are a stutter
CLIP_WARN, CLIP_FAIL = 0.03, 0.10        # share of the frame that is pure white
CRUSH_WARN, CRUSH_FAIL = 0.50, 0.70      # share of the frame without any drawing in the dark
BALL_DE, BALL_PX = 14.0, 5.0             # colour distance ball - surroundings (CIELAB), diameter on the phone
STILL = 3e-5                             # camera movement per frame (frame heights) under which the camera stands
RED = 0.0015                             # share of the frame in saturated red


def frames(path, w=W, h=H, pix='rgb24', a=None, n=None):
    """decoded frames, one by one"""
    c = 3 if pix == 'rgb24' else 1
    cut = [] if a is None else ['-ss', f'{a:.4f}']
    p = subprocess.Popen(['ffmpeg', '-v', 'error', *cut, '-i', path, *([] if n is None else ['-frames:v', str(n)]), '-vf', f'scale={w}:{h}:flags=area', '-f', 'rawvideo', '-pix_fmt', pix, '-'], stdout=subprocess.PIPE)
    size = w * h * c
    try:
        while True:
            b = p.stdout.read(size)
            if len(b) < size:
                break
            yield np.frombuffer(b, np.uint8).reshape((h, w, 3) if c == 3 else (h, w))
    finally:
        p.stdout.close()
        p.wait()


def lab(rgb):
    c = np.asarray(rgb, float) / 255
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    x = c @ np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]).T / np.array([0.9505, 1.0, 1.089])
    f = np.where(x > 0.008856, np.cbrt(x), 7.787 * x + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def ball_contrast(im, x, y, r):
    """colour distance between the ball and the ring around it; x, y, r in pixels. None when the ball is not in the frame"""
    R = max(r, 1.2)
    k = int(np.ceil(R * 2.4)) + 1
    cx, cy = int(round(x)), int(round(y))
    if cx - k < 0 or cy - k < 0 or cx + k >= im.shape[1] or cy + k >= im.shape[0]:
        return None
    p = lab(im[cy - k:cy + k + 1, cx - k:cx + k + 1])
    yy, xx = np.mgrid[-k:k + 1, -k:k + 1]
    d = np.hypot(xx + cx - x, yy + cy - y)
    i, o = d <= 0.75 * R, (d >= 1.35 * R) & (d <= 2.3 * R)
    if i.sum() < 1 or o.sum() < 4:
        return None
    return float(np.linalg.norm(p[i].mean(0) - np.median(p[o], 0)))


def red_share(im):
    """share of brand red (#FF3B3B, also dimmed by light): green and blue are equal, which leaves the orange ball and warm skin out"""
    r, g, b = (im[..., i].astype(np.int32) for i in range(3))
    return float(((r > 130) & (r * 10 > 22 * np.maximum(g, b)) & (np.abs(g - b) * 100 < 12 * r)).mean())


def stats(seq):
    """one row per frame: mean, spread, share clipped, share crushed, mean and spread of the change to the frame before, share of red"""
    S, last = [], None
    for im in seq:
        y = im @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        d = None if last is None else np.abs(y - last)
        S.append((y.mean(), y.std(), float((im.min(-1) >= 252).mean()), float((y <= 2.5).mean()), 9.0 if d is None else float(d.mean()), 1.0 if d is None else float((d > 1.5).mean()), red_share(im)))
        last = y
    return np.array(S)


def judge_stats(S, fps, cuts=(), holds=(), fades=(), red_ok=()):
    """findings from the numbers of the frames. cuts: seconds of the hard cuts and transitions; holds: [(a, b)] in which time stands still on
    purpose; fades: [(a, b)] in which a dark or plain frame is part of the design; red_ok: [(a, b)] in which an error is shown"""
    out, n = [], len(S)
    into = lambda t, L, m=0.0: any(a - m <= t <= b + m for a, b in L)        # noqa: E731
    near = lambda t: any(abs(t - c) <= 1.6 / fps for c in cuts)              # noqa: E731
    for a, b in runs(S[:, 0] < BLACK):
        edge = a == 0 or b == n
        lv = 'INFO' if into(a / fps, fades, 0.1) else 'WARN' if edge and b - a <= 3 else 'FAIL'
        out.append(find('picture', lv, 'black', f'{b - a} black frame{"s" if b - a > 1 else ""}', t=a / fps, t1=b / fps, value=S[a:b, 0].min()))
    for a, b in runs((S[:, 1] < FLAT) & (S[:, 0] >= BLACK)):
        out.append(find('picture', 'INFO' if into(a / fps, fades, 0.1) else 'FAIL', 'blank', f'{b - a} frame{"s" if b - a > 1 else ""} with nothing on {"it" if b - a == 1 else "them"}', t=a / fps, t1=b / fps, value=S[a:b, 1].min()))
    same = (S[:, 4] < 0.03) & (S[:, 5] < 2e-4) & (S[:, 0] >= BLACK) & (S[:, 1] >= FLAT)
    for a, b in runs(same):
        if b - a >= FREEZE and not (into(a / fps, holds, 0.05) and into((b - 1) / fps, holds, 0.05)):
            out.append(find('picture', 'FAIL', 'repeated', f'the picture stands still for {b - a} frames ({(b - a) / fps:.2f} s)', t=a / fps, t1=b / fps, value=b - a))
    m = S[:, 0]
    for k in range(1, n - 1):
        if abs(m[k - 1] - m[k + 1]) < 2.0 and abs(m[k] - (m[k - 1] + m[k + 1]) / 2) > 4.0 and m[k] >= BLACK and S[k, 1] >= FLAT and not into(k / fps, fades):
            out.append(find('picture', 'FAIL', 'flash', f'one frame is {abs(m[k] - m[k - 1]):.0f} levels {"brighter" if m[k] > m[k - 1] else "darker"} than its neighbours', t=k / fps, value=m[k] - m[k - 1]))
    step = np.abs(np.diff(m))
    for k in np.where(step > 12)[0]:
        t = (k + 1) / fps
        if not near(t) and not into(t, fades, 0.1) and m[k] >= BLACK and m[k + 1] >= BLACK and not any(f['code'] == 'flash' and abs(f['t'] - t) < 1.6 / fps for f in out):
            out.append(find('picture', 'WARN', 'brightness jump', f'brightness changes by {step[k]:.0f} levels in one frame, away from any cut', t=t, value=step[k]))
    for j, code, w, f, txt in ((2, 'clipped highlights', CLIP_WARN, CLIP_FAIL, 'is pure white'), (3, 'crushed blacks', CRUSH_WARN, CRUSH_FAIL, 'is black without drawing')):
        bad = (S[:, j] > w) & (S[:, 0] >= BLACK) & (S[:, 1] >= FLAT)
        for a, b in runs(bad):
            if (b - a) / fps >= 0.2 or b - a == n:
                v = float(S[a:b, j].max())
                out.append(find('picture', 'FAIL' if v > f and not into(a / fps, fades, 0.1) else 'WARN', code, f'{100 * v:.0f} % of the frame {txt} for {(b - a) / fps:.1f} s', t=a / fps, t1=b / fps, value=v))
    for a, b in runs([x > RED and not into(k / fps, red_ok, 0.3) for k, x in enumerate(S[:, 6])]):
        if (b - a) / fps >= 0.2:
            out.append(find('picture', 'WARN', 'red', f'{100 * S[a:b, 6].max():.1f} % of the picture is red for {(b - a) / fps:.1f} s and no overlay names an error', t=a / fps, t1=b / fps, value=S[a:b, 6].max()))
    return out


def judge_flicker(a, fps, t0=0.0, max_share=0.8, max_static=0.05):
    """frames (n, h, w) of a still camera -> (findings, numbers)"""
    share, n, _ = blink.measure(a)
    static = float((n >= max(3, len(a) // 4)).mean() * 100)
    k = int(share.argmax())
    num = {'from': round(t0, 2), 'seconds': round(len(a) / fps, 2), 'blinking_%': round(float(share.mean()), 3), 'worst_%': round(float(share.max()), 3), 'always_%': round(static, 4)}
    if share.mean() <= max_share and static <= max_static:
        return [], num
    y, x = np.unravel_index(int(n.argmax()), n.shape)
    return [find('picture', 'FAIL', 'flicker', f'{share.mean():.2f} % of the pixels blink on average, {static:.3f} % all the time (worst spot {100 * x / n.shape[1]:.0f} % from the left, {100 * y / n.shape[0]:.0f} % from the top)', t=t0 + (k + 1) / fps, value=share.mean())], num


def judge_ball(D, fps):
    """D: [(t, contrast or None, diameter in phone pixels)] of the frames in which the ball is free to see"""
    out, C = [], [d for d in D if d[1] is not None]
    if not C:
        return out, {}
    low = [d[1] < BALL_DE for d in C]
    small = [d[2] < BALL_PX for d in C]
    sh, sm = float(np.mean(low)), float(np.mean(small))
    med = float(np.median([d[1] for d in C]))
    if sh > 0.15:
        a, b = max(runs(low), key=lambda r: r[1] - r[0])
        out.append(find('picture', 'FAIL' if sh > 0.5 else 'WARN', 'ball contrast', f'the ball is hard to tell from what is behind it in {100 * sh:.0f} % of the frames in which it is free (median distance {med:.0f}, at least {BALL_DE:.0f})', t=C[a][0], value=med))
    if sm > 0.3:
        a = small.index(True)
        out.append(find('picture', 'FAIL' if sm > 0.8 and np.median([d[2] for d in C]) < 3.5 else 'WARN', 'small ball', f'the ball is under {BALL_PX:.0f} px on a phone in {100 * sm:.0f} % of the frames (median {np.median([d[2] for d in C]):.1f} px)', t=C[a][0], value=float(np.median([d[2] for d in C]))))
    return out, {'ball_contrast_median': round(med, 1), 'ball_px_on_phone': round(float(np.median([d[2] for d in C])), 1), 'frames_with_free_ball': len(C)}


def judge(piece, video):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', video], capture_output=True, text=True).stdout.strip().strip(',')
    fps = float(r.split('/')[0]) / float(r.split('/')[1]) if '/' in r else piece.fps
    items = G.items_of(piece)
    red_ok = [q for x in items if (x['it'].get('args') or {}).get('error') or G.is_red((x['it'].get('args') or {}).get('color')) for q in x['runs']]
    cuts = [s.start for s in piece.shots[1:]]
    fades = [(piece.shots[c['after'] + 1].start - 0.05, piece.shots[c['after'] + 1].start + float(c.get('frames') or 8) / piece.fps + 0.05) for c in piece.cuts if c.get('type') not in (None, 'cut', 'hard') and c['after'] + 1 < len(piece.shots)]
    fades += [q for x in items if x['kind'] == 'layer' and x['name'] in ('logo', 'closing', 'goldReveal') for q in x['runs']]
    # what the shots say about every frame of the video
    holds, still = [], []
    for s, g in zip(piece.shots, piece.geo):
        F = g['frames']
        if s.still:
            holds.append((s.start, s.start + s.seconds))
            continue
        quiet = [f['move'] < STILL for f in F]
        for a, b in runs(quiet):
            if b - a >= 12:
                still.append((s.start + F[max(a, 1)]['c'], s.start + F[b - 1]['c']))
        for a, b in runs([k > 0 and abs(f['t'] - F[k - 1]['t']) < 1e-4 and quiet[k] for k, f in enumerate(F)]):
            holds.append((s.start + F[a]['c'] - 1 / fps, s.start + F[b - 1]['c']))
    D, asp = [], piece.geo[0]['aspect']

    def tap():
        for k, im in enumerate(frames(video)):
            t = k / fps
            s, c = piece.shot_at(t)
            F = piece.geo[s.i]['frames']
            f = F[min(len(F) - 1, max(0, int(round(c * piece.geo[s.i]['fps']))))]
            if f['ball'] and not f['ball'][3] and 0 < f['ball'][0] < 1 and 0 < f['ball'][1] < 1:
                x, y, rad = f['ball'][0] * W, f['ball'][1] * H, f['ball'][2] * H
                D.append((t, ball_contrast(im, x - 0.5, y - 0.5, rad), 2 * rad))
            yield im
    S = stats(tap())
    if not len(S):
        return [find('picture', 'FAIL', 'no picture', 'the video has no frames')], {}
    out = judge_stats(S, fps, cuts, holds, fades, red_ok)
    b, info = judge_ball(D, fps)
    out += b
    if abs(len(S) / fps - piece.seconds) > 0.15:
        out.append(find('picture', 'WARN', 'length', f'the video lasts {len(S) / fps:.2f} s, the spec {piece.seconds:.2f} s: ball and flicker may be measured at the wrong moment'))
    flick = []
    for a, e in still:
        n = int((e - a) * fps)
        A = np.stack(list(frames(video, blink.W, blink.H, 'gray', a, min(n, 300)))).astype(np.float32) if n >= 8 else []
        if len(A) >= 8:
            f, num = judge_flicker(A, fps, a)
            out += f
            flick.append(num)
    info |= {'frames': len(S), 'fps': round(fps, 3), 'aspect': asp, 'brightness_mean': round(float(S[:, 0].mean()), 1), 'clipped_max_%': round(100 * float(S[:, 2].max()), 2), 'crushed_max_%': round(100 * float(S[:, 3].max()), 2),
             'flicker': flick or 'not measured: the camera never stands still for 12 frames'}
    return out, info
