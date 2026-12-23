"""Fast capsule-man contact sheets (Pillow): poses from any e2a.anim/v1 file or rotation set, front 3/4 view, left limbs blue, right limbs orange."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

COL = {'L': (60, 120, 230), 'R': (235, 120, 40), 'T': (90, 96, 110), 'H': (222, 184, 150), 'P': (60, 64, 78)}


def cam(yaw, pitch=0.16):
    """view basis: right, up, depth (towards the viewer)"""
    cy, sy = np.cos(yaw), np.sin(yaw)
    fwd = np.array([cy * np.cos(pitch), sy * np.cos(pitch), np.sin(pitch)])  # from the subject to the camera
    right = np.array([-sy, cy, 0.0])
    return right, np.cross(fwd, right), fwd


SEG = [('hipL', 'knL', .078, 'L'), ('knL', 'anL', .055, 'L'), ('heelL', 'toeL', .040, 'L'), ('toeL', 'tipL', .036, 'L'), ('anL', 'heelL', .036, 'L'), ('anL', 'toeL', .036, 'L'),
       ('shL', 'elL', .048, 'L'), ('elL', 'wrL', .038, 'L'), ('wrL', 'knkL', .034, 'L'), ('knkL', 'fingL', .020, 'L'), ('wrL', 'thumbL', .013, 'L'),
       ('hipR', 'knR', .078, 'R'), ('knR', 'anR', .055, 'R'), ('heelR', 'toeR', .040, 'R'), ('toeR', 'tipR', .036, 'R'), ('anR', 'heelR', .036, 'R'), ('anR', 'toeR', .036, 'R'),
       ('shR', 'elR', .048, 'R'), ('elR', 'wrR', .038, 'R'), ('wrR', 'knkR', .034, 'R'), ('knkR', 'fingR', .020, 'R'), ('wrR', 'thumbR', .013, 'R'),
       ('hipL', 'hipR', .095, 'P'), ('pelvis', 'spine', .125, 'P'), ('spine', 'chest', .13, 'T'), ('chest', 'neck', .125, 'T'), ('shL', 'shR', .062, 'T'), ('neck', 'head', .055, 'H')]


def draw(d, J, f, cx, cy, S, view, origin, ball=None, hl=None):
    r, u, w = view
    pr = lambda p: (cx + S * float((p - origin) @ r), cy - S * float((p - origin) @ u), float((p - origin) @ w))
    items = []
    # shadow
    for a, b, rad, c in SEG:
        if a not in J or b not in J:
            continue
        A, B = J[a][f] * [1, 1, 0], J[b][f] * [1, 1, 0]
        pa, pb = pr(A), pr(B)
        d.line([pa[:2], pb[:2]], fill=(196, 178, 150), width=max(1, int(S * rad * 1.2)))
    for a, b, rad, c in SEG:
        if a not in J or b not in J:
            continue
        pa, pb = pr(J[a][f]), pr(J[b][f])
        items.append((0.5 * (pa[2] + pb[2]), pa, pb, rad, COL[c]))
    hp = pr(0.5 * (J['head'][f] + J['headtop'][f]))
    items.append((hp[2] + 0.02, hp, None, .125, COL['H']))
    if 'nose' in J:
        nz = pr(J['nose'][f])
        items.append((nz[2] + 0.05, nz, None, .03, (170, 110, 80)))
    if ball is not None:
        b = pr(ball)
        items.append((b[2], b, None, .121, (214, 96, 26)))
    items.sort(key=lambda x: x[0])
    for z, a, b, rad, c in items:
        k = np.clip(0.80 + 0.35 * z, 0.62, 1.12)
        col = tuple(int(min(255, x * k)) for x in c)
        ed = tuple(int(x * 0.55) for x in col)
        R = S * rad
        if b is None:
            d.ellipse([a[0] - R - 1, a[1] - R - 1, a[0] + R + 1, a[1] + R + 1], fill=ed)
            d.ellipse([a[0] - R, a[1] - R, a[0] + R, a[1] + R], fill=col)
            continue
        for rr, cc in ((R + 1, ed), (R, col)):
            d.line([a[:2], b[:2]], fill=cc, width=max(1, int(round(2 * rr))))
            for p in (a, b):
                d.ellipse([p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr], fill=cc)


def font(sz):
    try:
        return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', sz)
    except OSError:
        return ImageFont.load_default()


def strip(J, frames, view_yaw=None, title='', cell=(118, 210), S=92, ball=None, track=False, labels=None, per_row=16, body_yaw=None):
    """one strip: the body is centred per cell (origin = pelvis on the floor). view_yaw: world yaw of the camera direction, default 3/4 front of the mean heading"""
    frames = list(frames)
    rows = int(np.ceil(len(frames) / per_row))
    W, H = cell[0] * min(per_row, len(frames)), (cell[1]) * rows + 18
    im = Image.new('RGB', (W, H), (236, 224, 202))
    d = ImageDraw.Draw(im)
    if view_yaw is None:
        view_yaw = (body_yaw if body_yaw is not None else -np.pi / 2) + 0.6
    for i, f in enumerate(frames):
        cx, cy = cell[0] * (i % per_row + 0.5), 18 + cell[1] * (i // per_row + 1) - 26
        yaw = view_yaw[i] if np.ndim(view_yaw) else view_yaw
        v = cam(yaw)
        o = J['pelvis'][f] * [1, 1, 0]
        # ground cross every half metre, fixed to the world: sliding feet are visible against it
        for gx in np.arange(np.floor((o[0] - .7) * 2) / 2, o[0] + .71, .5):
            for gy in np.arange(np.floor((o[1] - .7) * 2) / 2, o[1] + .71, .5):
                p = np.array([gx, gy, 0]) - o
                if np.hypot(p[0], p[1]) > .75:
                    continue
                a, b = cx + S * (p @ v[0]), cy - S * (p @ v[1])
                d.ellipse([a - 1.5, b - 1.5, a + 1.5, b + 1.5], fill=(150, 130, 100))
        draw(d, J, f, cx, cy, S, v, o, ball=None if ball is None or np.any(np.isnan(ball[f])) or np.hypot(*(ball[f] - o)[:2]) > 0.9 else ball[f])
        d.text((cell[0] * (i % per_row) + 3, 18 + cell[1] * (i // per_row) + 2), str(labels[i]) if labels else str(f), fill=(60, 50, 40), font=font(10))
    d.rectangle([0, 0, W, 17], fill=(11, 28, 61))
    d.text((4, 2), title, fill=(240, 220, 160), font=font(12))
    return im


def stack(ims, path=None, q=88):
    W = max(i.width for i in ims)
    out = Image.new('RGB', (W, sum(i.height for i in ims)), (236, 224, 202))
    y = 0
    for i in ims:
        out.paste(i, (0, y)); y += i.height
    if path:
        out.save(path, quality=q)
    return out
