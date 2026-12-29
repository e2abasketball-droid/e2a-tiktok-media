#!/usr/bin/env python3
"""THE HYBRID REEL, real half: the real play, cut from a reference clip and explained with E2A graphics (owner brief 25 Dec 2026,
Milan reels from IG reference DhYKYC7xBO4). The 3D half is tools/gev2/pieces/hybrid.py; both are timed on ONE voice take.

    python3 -I tools/gev2/pieces/hybrid_real.py spec.json --src ref.mp4 --out real.mp4 [--stills DIR]

The reference clip is third-party footage: it is read from outside the repository and NEVER committed (CLAUDE.md §1).
Layout 1080x1920: navy stage, the footage as a full-width band in the middle (soft edges), editorial title and match chip above it,
E2A minimal white subtitles under it (rule 13), the 2026 logo. Graphics on the footage are drawn on FREEZES only (no tracking):
ring under the feet + name, dashed gold arrow = what the defence expects, solid gold = what really happens, red ring = the defender
who loses his place.

SPEC  {"dur": s, "fps": 30, "words": "take words.json", "band": {"crop": [x, y, w, h], "y": 520},
       "segs": [{"in": s, "out": s, "speed": 0.5} | {"freeze": s, "dur": s}, ...]      (the last one stretches to `dur`)
       "rings": [{"t0", "t1", "at": [x, y], "text", "color": "gold|red|white", "side": "up|down|left|right"}],
       "arrows": [{"t0", "t1", "a": [x, y], "b": [x, y], "dash": true, "color"}], "boxes": [{"t0", "t1", "at": [x, y], "h"}],
       "titles": [{"t0", "t1", "lines": ["*GOLD* WHITE"]}], "chip": {"t0", "t1", "text"}, "subs": [[first, last, text], ...]}
       times are seconds of the take or "w:<word>" / "e:<word>"; positions are pixels of the SOURCE frame.
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
W, H = 1080, 1920
NAVY, GOLD, WHITE, RED = (11, 28, 61), (201, 162, 77), (255, 255, 255), (229, 72, 77)
COL = {'gold': GOLD, 'red': RED, 'white': WHITE}
LOGO = os.path.join(ROOT, 'template', 'public', 'brand', 'e2a-logo-2026.png')


def font_paths():
    """Anton + Inter from the repository's woff2 (converted once to /tmp)"""
    out = {}
    for n in ('anton', 'inter'):
        p = f'/tmp/e2a_fonts/{n}.ttf'
        if not os.path.exists(p):
            from fontTools.ttLib import TTFont
            os.makedirs('/tmp/e2a_fonts', exist_ok=True)
            f = TTFont(os.path.join(ROOT, 'template', 'public', f'{n}.woff2'))
            f.flavor = None
            f.save(p)
        out[n] = p
    return out


FP = font_paths()


def inter(size, weight=600):
    f = ImageFont.truetype(FP['inter'], size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def anton(size):
    return ImageFont.truetype(FP['anton'], size)


class Words:
    def __init__(self, path):
        w = json.load(open(path))
        self.w = w['words'] if isinstance(w, dict) else w

    def at(self, x, a=0.0):
        if isinstance(x, (int, float)):
            return float(x)
        m = re.fullmatch(r'([we]):(.+?)(?:@([+-][\d.]+))?', x)
        first = m.group(2).split()
        i = next(i for i, q in enumerate(self.w) if q['start'] >= a and q['word'] == first[0] and (len(first) == 1 or self.w[i + 1]['word'] == first[1]))
        t = self.w[i]['start'] if m.group(1) == 'w' else self.w[i + len(first) - 1]['end']
        return t + float(m.group(3) or 0)

    def span(self, first, last, a=0.0):
        t0 = self.at('w:' + first, a)
        i = next(i for i, q in enumerate(self.w) if abs(q['start'] - t0) < 1e-6)
        t1 = next(q['end'] for q in self.w[i:] if q['word'] == last)
        return t0, t1


def read_frames(src, t0, t1, crop):
    x, y, w, h = crop
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-i', src, '-t', f'{t1 - t0 + 0.08:.3f}', '-vf', f'crop={w}:{h}:{x}:{y}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                       capture_output=True, check=True).stdout
    a = np.frombuffer(p, np.uint8).reshape(-1, h, w, 3)
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip()
    n, _, d = r.partition('/')
    fps = float(n) / float(d or 1)
    return a, fps


class Real:
    def __init__(self, S, src):
        self.S, self.src = S, src
        self.fps = S.get('fps', 30)
        self.words = Words(S['words'])
        self.dur = float(S['dur'])
        self.crop = S['band']['crop']          # default source crop; a segment may give its own (same aspect)
        self.by = S['band']['y']
        self.bh = int(round(self.crop[3] * W / self.crop[2]))
        # segments -> output timeline (the last one takes what is left)
        segs, t = [], 0.0
        for i, s in enumerate(S['segs']):
            d = s['dur'] if 'freeze' in s else (s['out'] - s['in']) / s.get('speed', 1.0)
            if i == len(S['segs']) - 1:
                d = self.dur - t
                if 'freeze' not in s:
                    s = {**s, 'speed': (s['out'] - s['in']) / d}
            segs.append({**s, 'a': t, 'z': t + d})
            t += d
        self.segs = segs
        self.cache = {}
        for s in segs:
            lo, hi = (s['freeze'], s['freeze'] + 0.05) if 'freeze' in s else (s['in'], s['out'])
            s['crop'] = s.get('crop', self.crop)
            key = (round(lo, 3), round(hi, 3), tuple(s['crop']))
            if key not in self.cache:
                self.cache[key] = read_frames(src, lo, hi, s['crop'])
            s['key'] = key
        self.stage = self.make_stage()
        self.masks = {self.bh: self.make_mask()}
        self.logo = self.make_logo()

    # ---- static layers
    def make_stage(self):
        y = np.linspace(0, 1, H)[:, None]
        top, bot = np.array(NAVY, float), np.array((5, 13, 30), float)
        g = (top * (1 - y) + bot * y)[:, None, :]
        r = np.sqrt(((np.arange(W)[None, :] - W / 2) / W) ** 2 + ((np.arange(H)[:, None] - H * 0.45) / H) ** 2)
        g = g * (1.05 - 0.35 * np.clip(r, 0, 1))[..., None]
        return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8), 'RGB')

    def make_mask(self, bh=None):
        bh = bh or self.bh
        m = np.ones((bh, W), np.float32)
        e = 70
        ramp = np.linspace(0, 1, e)
        m[:e] *= ramp[:, None]
        m[-e:] *= ramp[::-1][:, None]
        return Image.fromarray((m * 255).astype(np.uint8), 'L')

    def make_logo(self):
        im = Image.open(LOGO).convert('RGBA')
        s = 120 / im.width
        return im.resize((120, int(im.height * s)), Image.LANCZOS)

    # ---- time
    def T(self, x):
        return self.words.at(x)

    def seg(self, t):
        return next((q for q in self.segs if q['a'] <= t < q['z']), self.segs[-1])

    def src_frame(self, t):
        s = self.seg(t)
        a, fps = self.cache[s['key']]
        if 'freeze' in s:
            return a[0]
        u = s['in'] + (t - s['a']) * s.get('speed', 1.0) - s['in']
        f = u * fps
        return a[min(int(round(f)), len(a) - 1)]   # nearest frame: blending two moving frames leaves ghosts

    def backdrop(self, t):
        """another stage for another edit (trial reels): the same footage, blurred and darkened, fills the screen behind the band"""
        f = Image.fromarray(self.grade(self.src_frame(t)), 'RGB')
        w, h = f.size
        k = max(108 / w, 192 / h)
        small = f.resize((max(108, int(w * k)), max(192, int(h * k))), Image.BILINEAR)
        small = small.crop(((small.width - 108) // 2, (small.height - 192) // 2, (small.width - 108) // 2 + 108, (small.height - 192) // 2 + 192))
        small = small.filter(ImageFilter.GaussianBlur(4))
        a = np.asarray(small).astype(np.float32) * 0.3 + np.array(NAVY, np.float32) * 0.5
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB').resize((W, H), Image.BICUBIC).convert('RGBA')

    def grade(self, f):
        """optional look for another edit (trial reels): {"sat", "contrast", "warm"}"""
        g = self.S.get('grade')
        if not g:
            return f
        x = f.astype(np.int16)
        m = x.mean(2, keepdims=True)
        x = m + (x - m) * g.get('sat', 1.0)
        x = 128 + (x - 128) * g.get('contrast', 1.0)
        w = g.get('warm', 0)
        x = x + np.array([w, w * 0.3, -w], np.float32)
        return np.clip(x, 0, 255).astype(np.uint8)

    def P(self, xy):
        """source pixel -> output pixel, through the crop of the segment on screen"""
        c = self.seg(self.now)['crop']
        k = W / c[2]
        return ((xy[0] - c[0]) * k, (xy[1] - c[1]) * k + self.band_y(c))

    def band_y(self, c):
        """a segment with another aspect keeps the band's centre"""
        return int(self.by + self.bh / 2 - round(c[3] * W / c[2]) / 2)

    # ---- drawing
    @staticmethod
    def fade(t, t0, t1, i=0.25, o=0.2):
        if t < t0 or t > t1:
            return 0.0
        return max(0.0, min(1.0, (t - t0) / i, (t1 - t) / o if o else 1.0))

    def shadow_text(self, base, xy, text, font, fill, anchor='la', blur=6, alpha=1.0, sh=0.75):
        """text with a soft drop shadow, drawn on a local tile (no full-frame blur)"""
        l, t, r, b = ImageDraw.Draw(base).textbbox(xy, text, font=font, anchor=anchor)
        m = blur * 3 + 6
        ox, oy = int(l) - m, int(t) - m
        tile = Image.new('RGBA', (int(r - l) + 2 * m, int(b - t) + 2 * m), (0, 0, 0, 0))
        d = ImageDraw.Draw(tile)
        d.text((xy[0] - ox + 2, xy[1] - oy + 3), text, font=font, fill=(0, 0, 0, int(255 * sh * alpha)), anchor=anchor)
        tile = tile.filter(ImageFilter.GaussianBlur(blur))
        ImageDraw.Draw(tile).text((xy[0] - ox, xy[1] - oy), text, font=font, fill=(*fill, int(255 * alpha)), anchor=anchor)
        base.alpha_composite(tile, (max(0, ox), max(0, oy)), (max(0, -ox), max(0, -oy)))

    def ring(self, lay, at, color, a, k):
        x, y = self.P(at)
        z = W / self.seg(self.now)['crop'][2]
        rx, ry = 48 * z * (0.85 + 0.15 * k), 18 * z * (0.85 + 0.15 * k)
        d = ImageDraw.Draw(lay)
        m = 30
        glow = Image.new('RGBA', (int(2 * (rx + m)), int(2 * (ry + m))), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([m - 6, m - 4, 2 * rx + m + 6, 2 * ry + m + 4], outline=(*color, int(120 * a)), width=10)
        lay.alpha_composite(glow.filter(ImageFilter.GaussianBlur(6)), (int(x - rx - m), int(y - ry - m)))
        d.ellipse([x - rx, y - ry, x + rx, y + ry], outline=(*color, int(255 * a)), width=7)

    def spot(self, band, t, by):
        """opt-in "ring_style": "spot" (owner 29 Dec 2026): instead of a ring under the feet, the WHOLE player and the floor around him are lit
        by a coloured spotlight from above, and the rest of the picture steps back. A ring may set "h" (player height, source px, 190)"""
        live = []
        for r in self.S.get('rings', []):
            t0, t1 = self.T(r['t0']), self.T(r['t1'])
            a = self.fade(t, t0, t1, 0.35, 0.3)
            if a > 0:
                live.append((r, a))
        if not live:
            return band
        z = W / self.seg(self.now)['crop'][2]
        f = np.asarray(band).astype(np.float32)
        hh, ww = f.shape[:2]
        yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
        light = np.zeros((hh, ww), np.float32)
        tint = np.zeros((hh, ww, 3), np.float32)
        dark = 0.0
        for r, a in live:
            x, y = self.P(r['at'])
            y -= by
            h = r.get('h', 190) * z
            cx, cy, rx, ry = x, y - 0.45 * h, 0.42 * h, 0.78 * h          # body + a little floor around the feet
            d2 = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
            m = np.clip(1.0 - (np.sqrt(d2) - 0.55) / 0.6, 0, 1) ** 1.6 * a
            col = np.array(COL[r.get('color', 'gold')], np.float32) / 255.0
            tint = np.where(m[..., None] > light[..., None], col, tint)
            light = np.maximum(light, m)
            dark = max(dark, a)
        k = (1.0 - 0.4 * dark) * (1.0 - light) + 1.06 * light            # the room steps back, the player keeps (a bit more) light
        f = f * k[..., None]
        L = light[..., None]
        f = f * (1.0 - 0.45 * L) + f * tint * (0.45 * L) * 1.15            # the light takes the colour (multiply), detail kept
        f = f + (255.0 - f) * (L * 0.22) * tint                            # and a little coloured glow (screen)
        return Image.fromarray(np.clip(f, 0, 255).astype(np.uint8), 'RGB')

    def arrow(self, lay, a, b, color, alpha, prog, dash):
        (x0, y0), (x1, y1) = self.P(a), self.P(b)
        n = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / n, (y1 - y0) / n
        L = n * prog
        d = ImageDraw.Draw(lay)
        col = (*color, int(255 * alpha))
        if dash:
            s = 0.0
            while s < L - 26:
                e = min(s + 26, L - 26)
                d.line([(x0 + ux * s, y0 + uy * s), (x0 + ux * e, y0 + uy * e)], fill=col, width=7)
                s += 44
        else:
            d.line([(x0, y0), (x0 + ux * (L - 22), y0 + uy * (L - 22))], fill=col, width=8)
        if prog > 0.98:
            tx, ty = x0 + ux * L, y0 + uy * L
            px, py = -uy, ux
            d.polygon([(tx, ty), (tx - ux * 34 + px * 17, ty - uy * 34 + py * 17), (tx - ux * 34 - px * 17, ty - uy * 34 - py * 17)], fill=col)

    def frame(self, t):
        S = self.S
        self.now = t
        im = self.backdrop(t) if S.get('backdrop') == 'blur' else self.stage.copy().convert('RGBA')
        c = self.seg(t)['crop']
        bh = int(round(c[3] * W / c[2]))
        if bh not in self.masks:
            self.masks[bh] = self.make_mask(bh)
        band = Image.fromarray(self.grade(self.src_frame(t)), 'RGB').resize((W, bh), Image.LANCZOS)
        if S.get('ring_style') == 'spot':
            band = self.spot(band, t, self.band_y(c))
        im.paste(band, (0, self.band_y(c)), self.masks[bh])
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        for r in S.get('rings', []):
            t0, t1 = self.T(r['t0']), self.T(r['t1'])
            a = self.fade(t, t0, t1)
            if a <= 0:
                continue
            col = COL[r.get('color', 'gold')]
            if S.get('ring_style') != 'spot':
                self.ring(lay, r['at'], col, a, min(1.0, (t - t0) / 0.3))
            if r.get('text'):
                x, y = self.P(r['at'])
                side = r.get('side', 'up')
                if S.get('ring_style') == 'spot' and side != 'down':      # the label hangs from the head, not through the lit body
                    y -= r.get('h', 190) * (W / self.seg(self.now)['crop'][2]) * 0.85
                off = {'up': (0, -118), 'down': (0, 70), 'left': (-60, -100), 'right': (60, -100)}[side]
                lx, ly = x + off[0], y + off[1]
                ImageDraw.Draw(lay).line([(x, y - 16), (lx, ly + 24)], fill=(255, 255, 255, int(200 * a)), width=3)
                anc = {'up': 'mb', 'down': 'mt', 'left': 'rb', 'right': 'lb'}[side]
                self.shadow_text(lay, (lx, ly + 20), r['text'], inter(44, 800), WHITE, anchor=anc, blur=5, alpha=a)
        for b in S.get('boxes', []):
            t0, t1 = self.T(b['t0']), self.T(b['t1'])
            a = self.fade(t, t0, t1)
            if a <= 0:
                continue
            x, y = self.P(b['at'])
            h = b.get('h', 190) * (W / self.seg(self.now)['crop'][2])
            w = h * 0.42
            ImageDraw.Draw(lay).rectangle([x - w / 2, y - h, x + w / 2, y], outline=(*GOLD, int(255 * a)), width=5)
            ImageDraw.Draw(lay).rectangle([x - w / 2, y - h, x + w / 2, y], fill=(*GOLD, int(40 * a)))
        for r in S.get('arrows', []):
            t0, t1 = self.T(r['t0']), self.T(r['t1'])
            a = self.fade(t, t0, t1)
            if a <= 0:
                continue
            self.arrow(lay, r['a'], r['b'], COL[r.get('color', 'gold')], a, min(1.0, (t - t0) / r.get('draw', 0.45)), r.get('dash', False))
        im.alpha_composite(lay)
        # titles (top), chip, logo
        ch = S.get('chip')
        if ch:
            a = self.fade(t, self.T(ch['t0']), self.T(ch['t1']), 0.3, 0.3)
            if a > 0:
                self.shadow_text(im, tuple(ch.get('at', (72, 214))), ch['text'], inter(34, 700), GOLD, alpha=a, blur=4)
        for ti in S.get('titles', []):
            a = self.fade(t, self.T(ti['t0']), self.T(ti['t1']), 0.18, 0.15)
            if a <= 0:
                continue
            y = S.get('layout', {}).get('title_y', 262)
            for line in ti['lines']:
                x = 72
                for part in re.split(r'(\*[^*]+\*)', line):
                    if not part:
                        continue
                    gold = part.startswith('*')
                    txt = part.strip('*')
                    f = anton(ti.get('size', 96))
                    self.shadow_text(im, (x, y), txt, f, GOLD if gold else WHITE, alpha=a, blur=7)
                    x += f.getlength(txt)
                if ti.get('strike') and self.T(ti['strike']) <= t:
                    k = min(1.0, (t - self.T(ti['strike'])) / 0.25)
                    ImageDraw.Draw(im).line([(64, y + 66), (64 + (x - 56) * k, y + 50)], fill=(*RED, int(255 * a)), width=12)
                y += int(ti.get('size', 96) * 1.08)
        L = S.get('layout', {})
        im.alpha_composite(self.logo, (L.get('logo_x', W - 72 - self.logo.width), L.get('logo_y', 150)))
        # subtitles (rule 13: white, no box, soft shadow, 1-2 lines)
        for c in self.cues:
            if c['t0'] <= t < c['t1']:
                lines = c['text'].split('\n')
                y0 = S.get('layout', {}).get('sub_y', self.by + self.bh + 40)
                for i, line in enumerate(lines):
                    self.shadow_text(im, (W / 2, y0 + i * 62), line, inter(46, 600), WHITE, anchor='mt', blur=5, sh=0.85)
        return im.convert('RGB')

    @property
    def cues(self):
        if not hasattr(self, '_cues'):
            out, a = [], 0.0
            for first, last, text in self.S['subs']:
                t0, t1 = self.words.span(first, last, a)
                out.append({'t0': max(0.0, t0 - 0.05), 't1': min(self.dur, t1 + 0.15), 'text': text})
                a = t1 - 0.01
            for p, q in zip(out, out[1:]):
                p['t1'] = min(p['t1'], q['t0'])
            self._cues = out
        return self._cues

    def render(self, out, stills=None):
        n = int(round(self.dur * self.fps))
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(self.fps), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out], stdin=subprocess.PIPE)
        for i in range(n):
            t = i / self.fps
            f = self.frame(t)
            if stills and i % 15 == 0:
                os.makedirs(stills, exist_ok=True)
                f.resize((360, 640)).save(f'{stills}/s{i:04d}.jpg', quality=85)
            p.stdin.write(f.tobytes())
        p.stdin.close()
        p.wait()
        return n


def srt(cues):
    ts = lambda s: f'{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d},{int(round((s % 1) * 1000)) % 1000:03d}'
    return ''.join(f"{i}\n{ts(c['t0'])} --> {ts(c['t1'])}\n{c['text']}\n\n" for i, c in enumerate(cues, 1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('spec')
    ap.add_argument('--src', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--stills')
    ap.add_argument('--srt')
    ap.add_argument('--still-at', type=float, nargs='*', help='only write these seconds as PNG next to --out (quick check)')
    a = ap.parse_args()
    S = json.load(open(a.spec))
    if not os.path.isabs(S['words']):
        S['words'] = os.path.join(os.path.dirname(os.path.abspath(a.spec)), S['words'])
    R = Real(S, a.src)
    print('SEGMENTS', [(round(s['a'], 2), round(s['z'], 2), s.get('freeze', s.get('in'))) for s in R.segs])
    if a.still_at:
        for t in a.still_at:
            R.frame(t).save(f'{os.path.splitext(a.out)[0]}_{t:05.2f}.png')
        return
    n = R.render(a.out, a.stills)
    if a.srt:
        open(a.srt, 'w').write(srt(R.cues))
    print(f'{a.out}: {n} frames, {n / R.fps:.2f} s')


if __name__ == '__main__':
    main()
