#!/usr/bin/env python3
"""BALL / 2D strips (Pillow) to LOOK at a ball path: side view that follows the owner (stick arms, legs, ball trail), height and
palm-gap curves, state band and floor contacts.

  python3 tools/gev2/ball/strip.py --out strip.png [--t0 0 --t1 2.4] [--cells 14] before.anim.json after.anim.json
  ... --hands       close-up of both hands on the ball (side and front of the player)
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')))      # tools/: these modules are the package gev2.ball (tools/lab has its own `common` and `states`)
from gev2.ball import states as ST  # noqa: E402
from gev2.ball.common import BOARD_Y, BOARD_Z, R, RIM, Anim, Rig, chest_frame, hands  # noqa: E402

NAVY, GOLD, DEEP, WHITE, GREY, ORANGE = (11, 28, 61), (201, 162, 77), (169, 132, 47), (255, 255, 255), (120, 134, 160), (232, 120, 48)
COL = {'none': (90, 90, 90), 'controlled': GOLD, 'dribble_down': (70, 130, 220), 'dribble_up': (120, 180, 250), 'pass': (80, 190, 120), 'reception': (240, 210, 120), 'shot': ORANGE, 'rim': (230, 60, 60),
       'board': (230, 60, 200), 'rebound': (160, 110, 220), 'dead': (60, 70, 90), None: (0, 0, 0)}


def font(s):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/dejavu/DejaVuSans.ttf'):
        if os.path.exists(p):
            return ImageFont.truetype(p, s)
    return ImageFont.load_default(s)


def data(A):
    if A.ball.state_rle:
        st, ow = ST.expand(A.ball.state_rle, A.n), ST.expand(A.ball.holder_rle, A.n)
    else:
        st, ow = ST.label(A)
    return st, ow


def cell_view(A, J, H, f, who, size, trail=16, ax=None, scale=150, near=()):
    """side view: horizontal axis `ax` (unit, plan), centred on `who`"""
    W, Ht = size
    im = Image.new('RGB', size, NAVY)
    d = ImageDraw.Draw(im)
    c = J[who]['pelvis'][f] if who else A.ball.pos[f]
    lim = max(0.0, W / 2 - 1.6 * R * scale) / scale
    dx = float(np.dot(A.ball.pos[f][:2] - c[:2], ax))
    if abs(dx) > lim:               # keep the ball in the cell
        c = c + np.array([ax[0], ax[1], 0.0]) * (dx - np.sign(dx) * lim)
    base = Ht - 14

    def P(p):
        return (W / 2 + float(np.dot(p[:2] - c[:2], ax)) * scale, base - float(p[2]) * scale)
    d.line([(0, base), (W, base)], fill=GREY, width=1)
    r0, r1 = P(RIM - np.array([ax[0], ax[1], 0]) * 0.225), P(RIM + np.array([ax[0], ax[1], 0]) * 0.225)
    d.line([r0, r1], fill=(230, 90, 60), width=3)
    b0, b1 = P(np.array([0, BOARD_Y, BOARD_Z[0]])), P(np.array([0, BOARD_Y, BOARD_Z[1]]))
    d.line([b0, b1], fill=GREY, width=2)
    for k in near:                  # whoever is close to the ball, thin
        j = J[k]
        for a, b in (('pelvis', 'chest'), ('chest', 'head'), ('hipL', 'knL'), ('knL', 'anL'), ('hipR', 'knR'), ('knR', 'anR'), ('shL', 'elL'), ('elL', 'wrL'), ('shR', 'elR'), ('elR', 'wrR'), ('wrL', 'palmL'), ('wrR', 'palmR')):
            d.line([P(j[a][f]), P(j[b][f])], fill=(90, 70, 110), width=2)
    if who:
        j = J[who]
        for a, b in (('pelvis', 'chest'), ('chest', 'head'), ('hipL', 'knL'), ('knL', 'anL'), ('anL', 'toeL'), ('hipR', 'knR'), ('knR', 'anR'), ('anR', 'toeR')):
            d.line([P(j[a][f]), P(j[b][f])], fill=GREY if b[-1] == 'L' else WHITE, width=3)
        for s in 'LR':
            col = (150, 165, 195) if s == 'L' else WHITE
            d.line([P(j['sh' + s][f]), P(j['el' + s][f]), P(j['wr' + s][f]), P(H[who][s].palm[f]), P(H[who][s].tip[f])], fill=col, width=3)
            x, y = P(H[who][s].palm[f])
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=GOLD)
        x, y = P(j['head'][f] + [0, 0, 0.08])
        d.ellipse([x - 14, y - 16, x + 14, y + 16], outline=WHITE, width=2)
    for k in range(max(0, f - trail), f):
        x, y = P(A.ball.pos[k])
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=DEEP)
    x, y = P(A.ball.pos[f])
    q = R * scale
    d.ellipse([x - q, y - q, x + q, y + q], outline=ORANGE, width=3)
    if A.ball.spin is not None:       # a seam point shows the spin
        from gev2.ball.common import qrot
        m = qrot(A.ball.spin[f], np.array([0, 0, R * 0.8]))
        x2, y2 = P(A.ball.pos[f] + m)
        d.ellipse([x2 - 3, y2 - 3, x2 + 3, y2 + 3], fill=ORANGE)
    return im


def hand_view(A, f, who, view, size=230, scale=430):
    """close-up of both hands on the ball: view = plan direction (unit) of the horizontal axis"""
    im = Image.new('RGB', (size, size), NAVY)
    d = ImageDraw.Draw(im)
    p = A.players[who]
    r = Rig.get(p.rig)
    q, hp = p.q[f:f + 1], p.hips[f:f + 1]
    H = r.fk(q, hp, p.sc)
    c = A.ball.pos[f]
    dep = np.array([-view[1], view[0], 0.0])

    def P(x):
        return (size / 2 + float(np.dot(x[:2] - c[:2], view)) * scale, size / 2 - float(x[2] - c[2]) * scale)
    items = [(float(np.dot(c, dep)), 'ball', None)]
    for s, col in (('L', (150, 165, 195)), ('R', WHITE)):
        fi = r.fingers[s]

        def pt(bone, x):
            return r.point(q, H, p.sc, f'{bone}.{s}', np.asarray(fi[x], float))[0]
        el, wr = H[0, r.index[f'forearm.{s}']], H[0, r.index[f'hand.{s}']]
        K, M, T, TB, TT = pt('hand', 'K'), pt('fingers1', 'M'), pt('fingers2', 'T'), pt('hand', 'TB'), pt('thumb', 'TT')
        items.append((float(np.dot(K, dep)), 'hand', (col, el, wr, K, M, T, TB, TT)))
    ch, hd = H[0, r.index['chest']], H[0, r.index['head']]
    items.append((float(np.dot(ch, dep)), 'trunk', (H[0, r.index['hips']], ch, H[0, r.index['neck']], hd)))
    for _, k, v in sorted(items, key=lambda x: -x[0]):
        if k == 'ball':
            x, y = P(c)
            e = R * scale
            d.ellipse([x - e, y - e, x + e, y + e], fill=(150, 80, 36), outline=ORANGE, width=2)
        elif k == 'trunk':
            d.line([P(x) for x in v], fill=(52, 72, 112), width=int(0.24 * scale), joint='curve')
            x, y = P(v[3] + np.array([0, 0, 0.09]))
            e = 0.10 * scale
            d.ellipse([x - e, y - e * 1.2, x + e, y + e * 1.2], fill=(66, 88, 132))
        else:
            col, el, wr, K, M, T, TB, TT = v
            d.line([P(el), P(wr)], fill=col, width=int(0.05 * scale))
            d.line([P(wr), P(K)], fill=col, width=int(0.06 * scale))
            d.line([P(K), P(M), P(T)], fill=GOLD, width=int(0.045 * scale), joint='curve')
            d.line([P(wr + (K - wr) * 0.3), P(TB), P(TT)], fill=DEEP, width=int(0.02 * scale), joint='curve')
    return im


def hands_sheet(paths, out, times, who=None):
    """one row per file and view (side, front): both hands on the ball at the given times"""
    rows = []
    for p in paths:
        A = Anim.load(p)
        st, ow = data(A)
        for view in ('side', 'front'):
            row = []
            for t in times:
                f = min(A.n - 1, int(round(t * A.fps)))
                o = who or ow[f] or next((x for x in ow[f::-1] if x), None) or next(x for x in ow if x)
                fw = chest_frame(A, o)[0][f]
                v = fw[:2] if view == 'side' else np.array([-fw[1], fw[0]])
                im = hand_view(A, f, o, v / np.linalg.norm(v))
                ImageDraw.Draw(im).text((4, 3), f'{f / A.fps:.3f} {st[f]} {o} {view}', fill=WHITE, font=font(11))
                row.append(im)
            rows.append((f'{A.play} {A.engine}', row))
    w = rows[0][1][0].width
    sheet = Image.new('RGB', ((w + 3) * len(times), (w + 18) * len(rows)), (30, 40, 60))
    d = ImageDraw.Draw(sheet)
    for i, (n, row) in enumerate(rows):
        d.text((4, i * (w + 18) + 2), n, fill=GOLD, font=font(12))
        for j, im in enumerate(row):
            sheet.paste(im, (j * (w + 3), i * (w + 18) + 16))
    sheet.save(out)
    return out


def curves(A, st, ow, H, t0, t1, W, h=150):
    im = Image.new('RGB', (W, h + 26), NAVY)
    d = ImageDraw.Draw(im)
    f0, f1 = int(t0 * A.fps), min(A.n - 1, int(t1 * A.fps))
    X = lambda f: (f - f0) / max(1, f1 - f0) * (W - 1)
    for f in range(f0, f1):
        d.rectangle([X(f), h + 4, X(f + 1), h + 20], fill=COL.get(st[f], (255, 0, 0)))
    zmax = max(2.0, A.ball.pos[f0:f1 + 1, 2].max() + 0.2)
    Y = lambda z: h - z / zmax * (h - 6)
    for z in range(0, int(zmax) + 1):
        d.line([(0, Y(z)), (W, Y(z))], fill=(30, 48, 88))
    d.line([(X(f), Y(A.ball.pos[f, 2])) for f in range(f0, f1 + 1)], fill=ORANGE, width=2)
    for f in range(f0 + 1, f1):
        o = ow[f]
        if o:
            g = [np.linalg.norm(H(o)[s].palm[f] - A.ball.pos[f]) - R for s in 'LR']
            y = h - min(max(min(g), 0), 0.3) / 0.3 * 50
            d.line([(X(f), h), (X(f), y)], fill=(90, 60, 60) if min(g) > 0.04 else (60, 110, 80))
        z = A.ball.pos[:, 2]
        if z[f] < 0.2 and z[f] <= z[f - 1] and z[f] < z[f + 1]:
            d.line([(X(f), 0), (X(f), h)], fill=GREY)
            d.text((X(f) + 2, 2), f'{f / A.fps:.2f}', fill=GREY, font=font(11))
    return im


def strip(paths, out, t0=0.0, t1=None, cells=14, times=None, who=None, axis=None, cw=170, ch=330, scale=140):
    rows = []
    for p in paths:
        A = Anim.load(p)
        st, ow = data(A)
        Hc, Jc = {}, {}
        T1 = min(t1 if t1 is not None else A.duration, A.duration)

        def H(k):
            if k not in Hc:
                Hc[k] = hands(A, k)
            return Hc[k]
        fr = [int(round(x * A.fps)) for x in (times or np.linspace(t0, T1, cells))]
        top = max(1.95, float(A.ball.pos[max(0, min(fr)):max(fr) + 1, 2].max()) + 0.2)
        sc = min(scale, (ch - 18) / top)        # shots: zoom out until the arc fits
        im = Image.new('RGB', (cw * len(fr), ch + 200), NAVY)
        d = ImageDraw.Draw(im)
        last = who
        for i, f in enumerate(fr):
            f = min(f, A.n - 1)
            o = who or ow[f] or last or next((x for x in ow[f:] if x), None)
            last = o
            if o:
                if o not in Jc:
                    Jc[o] = A.joints(o)
                H(o)
            v = axis
            if v is None:
                a, b = A.ball.pos[max(0, f - 25)], A.ball.pos[min(A.n - 1, f + 25)]
                v = (b - a)[:2]
                v = v / np.linalg.norm(v) if np.linalg.norm(v) > 0.4 else np.array([1.0, 0.0])
            near = [k for k in A.players if k != o and np.linalg.norm(A.players[k].hips[f][:2] - A.ball.pos[f][:2]) < 1.3]
            for k in near:
                if k not in Jc:
                    Jc[k] = A.joints(k)
            c = cell_view(A, Jc, Hc, f, o, (cw, ch), ax=np.asarray(v, float), scale=sc, near=near)
            im.paste(c, (i * cw, 20))
            d.text((i * cw + 4, 3), f'{f / A.fps:.3f} {st[f]} {o or ""}', fill=WHITE, font=font(11))
        im.paste(curves(A, st, ow, H, t0, T1, im.width), (0, ch + 22))
        d.text((6, ch + 24), f'{A.play}  {A.engine}', fill=GOLD, font=font(14))
        rows.append(im)
    W = max(r.width for r in rows)
    sheet = Image.new('RGB', (W, sum(r.height for r in rows) + 8 * (len(rows) - 1)), WHITE)
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height + 8
    sheet.save(out)
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='+'); ap.add_argument('--out', required=True)
    ap.add_argument('--t0', type=float, default=0.0); ap.add_argument('--t1', type=float); ap.add_argument('--cells', type=int, default=14)
    ap.add_argument('--who'); ap.add_argument('--axis', type=float, help='view direction angle in degrees (plan) of the horizontal axis')
    ap.add_argument('--hands', action='store_true', help='close-up of the hands on the ball instead of the strip')
    a = ap.parse_args()
    ax = None if a.axis is None else np.array([np.cos(np.radians(a.axis)), np.sin(np.radians(a.axis))])
    if a.hands:
        print(hands_sheet(a.files, a.out, np.linspace(a.t0, a.t1 if a.t1 is not None else a.t0 + 1, a.cells), a.who))
    else:
        print(strip(a.files, a.out, a.t0, a.t1, a.cells, who=a.who, axis=ax))
