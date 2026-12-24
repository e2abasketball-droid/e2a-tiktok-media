#!/usr/bin/env python3
"""E2A Graphics Engine V2 / tactics: top-down contact sheet of a play (coach view: basket at the top, screen x = -engine x).

  python3 tools/gev2/tactics/strip.py gev2-spain [--out DIR] [--times 1.0,1.5,...] [--n 12] [--intel] [--gif]
Every panel: court, numbers, last second of every path, ball, body heading of the travel, distance of the nearest defender to the ball,
and (with --intel) the events that are true at that moment.
"""
import argparse
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from geo import HOOP, PLAYS, REPO, seg  # noqa: E402
from spacing import State  # noqa: E402

NAVY, GOLD, DEEP, WHITE, FLOOR, RED = (11, 28, 61), (201, 162, 77), (169, 132, 47), (255, 255, 255), (238, 232, 220), (192, 40, 40)
SS = 2


def font(sz, bold=True):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
              '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


class Panel:
    def __init__(self, w=360, ymax=10.6):
        self.w, self.ymax = w * SS, ymax
        self.k = self.w / 15.4
        self.h = int((ymax + 0.5) * self.k)
        self.im = Image.new('RGB', (self.w, self.h + 44 * SS), FLOOR)
        self.d = ImageDraw.Draw(self.im)

    def px(self, p):
        return (self.w / 2 - p.real * self.k, (p.imag + 0.4) * self.k)

    def court(self):
        d, k = self.d, self.k
        lw = max(1, int(0.06 * k))
        q = lambda x, y: self.px(complex(x, y))
        d.rectangle([q(2.45, 0), q(-2.45, 5.8)], fill=(222, 212, 192), outline=NAVY, width=lw)
        d.line([q(7.5, 0), q(-7.5, 0)], fill=NAVY, width=lw * 2)
        for s in (1, -1):
            d.line([q(7.5 * s, 0), q(7.5 * s, 14)], fill=NAVY, width=lw)
            d.line([q(6.6 * s, 0), q(6.6 * s, 2.99)], fill=NAVY, width=lw)
        cx, cy = self.px(HOOP)
        a0 = math.degrees(math.atan2(2.99 - 1.575, 6.6))
        d.arc([cx - 6.75 * k, cy - 6.75 * k, cx + 6.75 * k, cy + 6.75 * k], a0, 180 - a0, fill=NAVY, width=lw)
        d.arc([cx - 1.25 * k, cy - 1.25 * k, cx + 1.25 * k, cy + 1.25 * k], 0, 180, fill=NAVY, width=lw)
        fx, fy = q(0, 5.8)
        d.arc([fx - 1.8 * k, fy - 1.8 * k, fx + 1.8 * k, fy + 1.8 * k], 0, 180, fill=NAVY, width=lw)
        d.line([q(0.9, 1.2), q(-0.9, 1.2)], fill=NAVY, width=lw * 2)
        d.ellipse([cx - 0.23 * k, cy - 0.23 * k, cx + 0.23 * k, cy + 0.23 * k], outline=DEEP, width=lw * 2)

    def path(self, pts, col, w=2, dash=False):
        q = [self.px(p) for p in pts]
        for i in range(len(q) - 1):
            if dash and (i // 3) % 2:
                continue
            self.d.line([q[i], q[i + 1]], fill=col, width=w * SS)

    def player(self, p, name, off, v=0j, ring=None):
        x, y = self.px(p)
        r = 0.36 * self.k
        if ring:
            self.d.ellipse([x - r * 1.45, y - r * 1.45, x + r * 1.45, y + r * 1.45], outline=ring, width=2 * SS)
        if abs(v) > 0.6:
            q = self.px(p + v / abs(v) * (0.45 + 0.16 * abs(v)))
            self.d.line([(x, y), q], fill=GOLD if off else NAVY, width=3 * SS)
        self.d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD if off else NAVY, outline=NAVY if off else WHITE, width=SS)
        f = font(int(r * 1.15))
        t = name[1:]
        b = self.d.textbbox((0, 0), t, font=f)
        self.d.text((x - (b[2] + b[0]) / 2, y - (b[3] + b[1]) / 2), t, fill=NAVY if off else WHITE, font=f)

    def text(self, xy, s, col=NAVY, sz=12, bold=True):
        self.d.text((xy[0] * SS, xy[1] * SS), s, fill=col, font=font(sz * SS, bold))

    def done(self):
        return self.im.resize((self.w // SS, self.im.height // SS), Image.LANCZOS)


def ball_at(S, k):
    e = S.flight[k]
    if S.holder[k]:
        h = S.holder[k]
        return S.P[h][k] + (0.42 + 0j) * (-1 if S.P[h][k].real > 0 else 1) * 0 + (HOOP - S.P[h][k]) / max(1e-6, abs(HOOP - S.P[h][k])) * 0.42
    if e:
        u = (S.t[k] - e['t0']) / max(1e-6, e['t1'] - e['t0'])
        a = S.P[e.get('from', e.get('player'))][S.k(e['t0'])]
        b = S.P[e['to']][S.k(e['t1'])] if e['type'] == 'pass' else HOOP
        return a + (b - a) * u
    return HOOP


def draw(S, k, title, lines=(), w=360, marks=None):
    P = Panel(w)
    P.court()
    a = max(0, k - int(1.0 * S.hz))
    for i in S.P:
        off = i in S.off
        P.path(S.P[i][a:k + 1], GOLD if off else (120, 135, 165), 2)
    for s in S.play.get('gev2', {}).get('screens', []):
        if s['set'] <= S.t[k] <= s['end']:
            x, y = P.px(S.P[s['who']][k])
            P.d.ellipse([x - 0.62 * P.k, y - 0.62 * P.k, x + 0.62 * P.k, y + 0.62 * P.k], outline=DEEP, width=2 * SS)
    e = S.flight[k]
    if e and e['type'] == 'pass':
        P.path([S.P[e['from']][S.k(e['t0'])], S.P[e['to']][S.k(e['t1'])]], DEEP, 2, False)
    for i in S.deff:
        P.player(S.P[i][k], i, False, S.V[i][k])
    for i in S.off:
        P.player(S.P[i][k], i, True, S.V[i][k], ring=RED if S.holder[k] == i else None)
    b = ball_at(S, k)
    x, y = P.px(b)
    P.d.ellipse([x - 0.17 * P.k, y - 0.17 * P.k, x + 0.17 * P.k, y + 0.17 * P.k], fill=(214, 110, 40), outline=NAVY, width=SS)
    h = S.holder[k]
    base = P.h / SS + 3
    info = ''
    if h:
        d = min((abs(S.P[x][k] - S.P[h][k]), x) for x in S.deff)
        info = f'{h} {abs(S.V[h][k]):.1f} m/s   nearest {d[1]} {d[0]:.1f} m'
    P.text((6, base), title, NAVY, 13)
    P.text((6, base + 19), info, DEEP, 11)
    for i, l in enumerate(lines[:7]):
        P.text((6, 6 + (base - 26 - 14 * min(7, len(lines))) + 14 * i), l, RED if l.startswith('!') else NAVY, 10)
    return P.done()


def sheet(play, times, titles, out, lines=None, cols=4, w=360):
    S = State(play)
    ims = [draw(S, S.k(t), ti, (lines or {}).get(i, ()), w) for i, (t, ti) in enumerate(zip(times, titles))]
    W, H = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    im = Image.new('RGB', (cols * W + (cols + 1) * 6, rows * (H + 6) + 6 + 26), NAVY)
    ImageDraw.Draw(im).text((10, 5), f"{play['id']}   {play.get('title', '')}", fill=GOLD, font=font(16))
    for i, a in enumerate(ims):
        im.paste(a, (6 + (i % cols) * (W + 6), 32 + (i // cols) * (H + 6)))
    im.save(out, quality=88)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('play', nargs='+')
    ap.add_argument('--out', default='/tmp/gev2/out/tactics')
    ap.add_argument('--times')
    ap.add_argument('--n', type=int, default=12)
    ap.add_argument('--cols', type=int, default=4)
    ap.add_argument('--w', type=int, default=360)
    ap.add_argument('--intel', action='store_true')
    ap.add_argument('--gif', action='store_true')
    ap.add_argument('--suffix', default='')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for f in a.play:
        p = f if os.path.exists(f) else os.path.join(PLAYS, f + '.json')
        play = json.load(open(p))
        dur = play['duration']
        S = State(play)
        t1 = min(dur, S.t[S.end_k] + 0.5)
        ts = [float(x) for x in a.times.split(',')] if a.times else [t1 * i / (a.n - 1) for i in range(a.n)]
        near = lambda t: [n for n, v in play['marks'].items() if n.isupper() and abs(v - t) < t1 / a.n / 2]
        titles = [f"{t:.2f} s  {' '.join(near(t))[:34]}" for t in ts]
        lines = {}
        ip = p[:-5] + '.intel.json'
        if a.intel and os.path.exists(ip):
            I = json.load(open(ip))
            for i, t in enumerate(ts):
                lines[i] = [e['short'] for e in I['events'] if e['t0'] <= t <= e['t1'] and e['score'] >= 0.35][:7]
        print(sheet(play, ts, titles, os.path.join(a.out, play['id'] + a.suffix + '.jpg'), lines, a.cols, a.w))
        if a.gif:
            fr = [draw(S, k, f'{S.t[k]:.2f} s', (), 420) for k in range(0, S.n, 5)]
            fr[0].save(os.path.join(a.out, play['id'] + '.gif'), save_all=True, append_images=fr[1:], duration=100, loop=0)


if __name__ == '__main__':
    main()
