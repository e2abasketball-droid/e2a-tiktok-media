#!/usr/bin/env python3
"""BOX SCREEN-THE-SCREENER - own tactical reconstruction diagram (brief sec. 5), drawn FROM the validated play file
(tactical/plays/bsts.json), basket at the top, picture-left = diagram x < 0 (engine x is flipped back here).
Four phase panels: 1 box + two cross screens, 2 wing entry + handoff, 3 clear + O5 re-screens, 4 screen the screener + lob.
  python3 tactical/episodes/bsts/_diagram-bsts.py out.png   (run from template/)"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont

T = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
P = json.load(open(os.path.join(T, 'tactical', 'plays', 'bsts.json')))
M = P['marks']
NAVY, GOLD, WHITE, RED, YEL, CYAN = (11, 28, 61), (201, 162, 77), (255, 255, 255), (214, 69, 65), (245, 208, 66), (90, 200, 230)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
f = lambda s: ImageFont.truetype(FONT, s) if os.path.exists(FONT) else ImageFont.load_default()
PW, PH, S = 1000, 900, 62.0          # panel size, px per metre
OX, OY = PW / 2, 70                    # baseline at OY, centre x


def at(w, t):
    if t <= w[0][0]:
        return (-w[0][1], w[0][2])
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            return (-(a[1] + u * (b[1] - a[1])), a[2] + u * (b[2] - a[2]))
    return (-w[-1][1], w[-1][2])


px = lambda p: (OX + p[0] * S, OY + p[1] * S)


def court(d):
    d.rectangle([OX - 7.5 * S, OY, OX + 7.5 * S, OY + 13.5 * S], outline=WHITE, width=3)
    d.rectangle([OX - 2.45 * S, OY, OX + 2.45 * S, OY + 5.8 * S], outline=WHITE, width=3)
    r = 1.8 * S; c = px((0, 5.8)); d.arc([c[0] - r, c[1] - r, c[0] + r, c[1] + r], 0, 180, fill=WHITE, width=3)
    rim = px((0, 1.575)); d.ellipse([rim[0] - 14, rim[1] - 14, rim[0] + 14, rim[1] + 14], outline=GOLD, width=4)
    d.line([px((-0.9, 1.2)), px((0.9, 1.2))], fill=WHITE, width=5)
    r = 6.75 * S
    a0 = math.degrees(math.asin(min(1, 6.6 / 6.75)))
    d.arc([rim[0] - r, rim[1] - r, rim[0] + r, rim[1] + r], 90 - a0, 90 + a0, fill=WHITE, width=3)
    yc = 1.575 + 6.75 * math.cos(math.radians(a0))
    for sx in (-1, 1):
        d.line([px((sx * 6.6, 0)), px((sx * 6.6, yc))], fill=WHITE, width=3)


def path(d, k, t0, t1, col, w=6, dash=False):
    pts = [px(at(P['tracks'][k], t0 + (t1 - t0) * i / 40)) for i in range(41)]
    if dash:
        for i in range(0, 40, 2):
            d.line([pts[i], pts[i + 1]], fill=col, width=w)
    else:
        d.line(pts, fill=col, width=w, joint='curve')
    a, b = pts[-3], pts[-1]
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    d.polygon([b, (b[0] - 22 * math.cos(ang - 0.45), b[1] - 22 * math.sin(ang - 0.45)), (b[0] - 22 * math.cos(ang + 0.45), b[1] - 22 * math.sin(ang + 0.45))], fill=col)


def screen_mark(d, k, t, toward):
    p = px(at(P['tracks'][k], t)); q = px(at(P['tracks'][toward], t))
    ang = math.atan2(q[1] - p[1], q[0] - p[0])
    c = (p[0] + 34 * math.cos(ang), p[1] + 34 * math.sin(ang))
    n = (-math.sin(ang), math.cos(ang))
    d.line([p, c], fill=GOLD, width=6)
    d.line([(c[0] - 26 * n[0], c[1] - 26 * n[1]), (c[0] + 26 * n[0], c[1] + 26 * n[1])], fill=GOLD, width=8)


def pass_line(d, a, b, t0, t1):
    p, q = px(at(P['tracks'][a], t0)), px(at(P['tracks'][b], t1))
    n = int(math.dist(p, q) / 16)
    for i in range(0, n, 2):
        d.line([(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n), (p[0] + (q[0] - p[0]) * (i + 1) / n, p[1] + (q[1] - p[1]) * (i + 1) / n)], fill=WHITE, width=5)


def players(d, t, hi=(), dim=False):
    for k in P['tracks']:
        p = px(at(P['tracks'][k], t)); off = k[0] == 'O'
        col = (GOLD if k in hi else WHITE) if off else ((150, 60, 60) if dim else RED)
        r = 24 if off else 20
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=NAVY if off else col, outline=col, width=5)
        d.text(p, k[1] if off else 'X' + k[1], fill=col if off else WHITE, font=f(26 if off else 20), anchor='mm')


def panel(title, sub, t_show, draw):
    im = Image.new('RGB', (PW, PH), (24, 44, 84)); d = ImageDraw.Draw(im)
    court(d); draw(d); players(d, t_show, hi=('O5',))
    d.rectangle([0, PH - 120, PW, PH], fill=NAVY)
    d.text((30, PH - 105), title, fill=GOLD, font=f(40)); d.text((30, PH - 52), sub, fill=WHITE, font=f(26))
    return im


ps = [
    panel('1  BOX SET + TWO CROSS SCREENS', 'O2 screens X4 (low)  ·  O5 screens X3 (FT line)', 0.0,
          lambda d: (path(d, 'O4', M['o4go'], M['o4wing'], YEL), path(d, 'O3', M['o3go'], M['o3wing'], YEL),
                     path(d, 'O2', 0.3, M['scr1Set'], GOLD, 4), path(d, 'O5', 0.6, M['scr2Set'], GOLD, 4),
                     screen_mark(d, 'O2', M['scr1Hit'], 'X4'), screen_mark(d, 'O5', M['scr2Hit'], 'X3'),
                     path(d, 'X4', M['o4go'], M['o4wing'], RED, 3, True), path(d, 'X3', M['o3go'], M['o3wing'], RED, 3, True))),
    panel('2  WING ENTRY + HANDOFF', 'O1 -> O4, one dribble back, HANDOFF to O1 · O5 slides to the slot', M['pass1'] - 0.3,
          lambda d: (pass_line(d, 'O1', 'O4', M['pass1'], M['catch1']), path(d, 'O4', M['catch1'], M['hoT0'], YEL, 5),
                     path(d, 'O1', M['pass1'], M['o1wing'], YEL), path(d, 'O5', M['o5slide'], M['o5slot'], GOLD, 5))),
    panel('3  CLEAR THE STRONG SIDE', 'O4 clears left off O5\'s screen · O3 lifts to the corner', M['o4clear'],
          lambda d: (path(d, 'O4', M['o4clear'], M['o4slot'], YEL), screen_mark(d, 'O5', M['scr3Hit'], 'X4'),
                     path(d, 'O3', M['hoT0'], M['o3corner'], YEL), path(d, 'X4', M['o4clear'], M['o4slot'], RED, 3, True))),
    panel('4  SCREEN THE SCREENER', 'O2 back-screens X5 · O5 cuts · LOB · finish  (O2 pops)', M['o5cut'],
          lambda d: (path(d, 'O2', M['bsSet'] - 1.2, M['bsSet'], GOLD, 4), screen_mark(d, 'O2', M['bsHit'], 'X5'),
                     path(d, 'O5', M['o5cut'], M['catch5'], GOLD, 8), path(d, 'X5', M['o5cut'], M['catch5'], RED, 3, True),
                     path(d, 'O2', M['o2pop'], M['o2top'], YEL, 4), pass_line(d, 'O1', 'O5', M['lob'], M['catch5']),
                     path(d, 'X3', M['lob'], M['release'], RED, 3, True)))]
W = Image.new('RGB', (PW * 2, PH * 2 + 110), NAVY)
d = ImageDraw.Draw(W)
d.text((30, 25), 'E2A BOX SCREEN-THE-SCREENER · tactical reconstruction (from the validated play file)', fill=GOLD, font=f(44))
for i, im in enumerate(ps):
    W.paste(im, ((i % 2) * PW, 110 + (i // 2) * PH))
W.save(sys.argv[1] if len(sys.argv) > 1 else '/tmp/bsts/diagram.png')
print('ok')
