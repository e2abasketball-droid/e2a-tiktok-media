#!/usr/bin/env python3
"""2D layer of E2A x iSPORTCOACH prototype 001 in the client's typography, laid over the 3D plate and encoded once.

    python3 tools/gev2/pieces/isportcoach_overlay.py plate.mp4 plan.json out.mp4 --logo template/public/brand/isportcoach-logo.png [--audio mix.wav] [--still 12.5,20]

plan.json comes from isportcoach.py --plan: subtitle groups (+ the voice words), titles, labels, world chips, the replay mark, the end.
What is drawn (and where: never over the players, the 3D cameras keep the top ~20 % and the bottom ~27 % of the picture free):
  - the client's logo, small, on a white rounded plate (its COACH blue is weak on dark), top right, the whole film until the card
  - a chip with the world (PARTIDO 3D, ANALISIS TACTICO, TECNIFICACION, REGRESO AL PARTIDO, REPETICION), top left
  - the titles: EL ARTE DE CREAR VENTAJAS + subtitle; DETENER EL BALON O PROTEGER EL ARO?; RECIBE · ORIENTA · DECIDE (the word of the moment in orange);
    ENTIENDE EL JUEGO. MEJORA TU JUEGO.
  - minimal white subtitles (no box, no coloured words), 1-2 lines, on the real voice
  - the card: white, the original logo, "3D Educational Concept — E2A Sports"
Display face Barlow Condensed 800 (template/public/barlow-condensed-800.ttf), text face Inter (fonts/Inter-Variable.ttf), both OFL.
"""
import argparse
import json
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
BARLOW = os.path.join(ROOT, 'template', 'public', 'barlow-condensed-800.ttf')
INTER = os.path.join(HERE, 'fonts', 'Inter-Variable.ttf')
ORANGE, PETROL, DEEP, WHITE, DARK = (254, 106, 0), (0, 104, 143), (3, 70, 95), (255, 255, 255), (10, 26, 36)
FADE = 0.28


def font(face, size, weight=None):
    f = ImageFont.truetype(face, int(round(size)))
    if weight:
        f.set_variation_by_name(weight)
    return f


def ease(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def env(t, t0, t1, fin=FADE, fout=FADE):
    """0..1: in, hold, out"""
    if t < t0 or t > t1:
        return 0.0
    return min(ease((t - t0) / fin), ease((t1 - t) / fout))


class Layer:
    def __init__(self, W, H, logo, plan):
        self.W, self.H, self.plan = W, H, plan
        self.land = W > H
        self.s = (H / 1080 * 0.78) if self.land else W / 1080            # text scale
        self.cache = {}
        self.logo = Image.open(logo).convert('RGBA')
        s = self.s
        self.f_title = font(BARLOW, 112 * s)
        self.f_title2 = font(BARLOW, 132 * s)
        self.f_chip = font(BARLOW, 36 * s)
        self.f_tri = font(BARLOW, 96 * s)
        self.f_sub = font(INTER, 50 * s, 'SemiBold')
        self.f_small = font(INTER, 38 * s, 'Medium')
        self.f_sign = font(INTER, 34 * s, 'Medium')
        self.f_s_title = font(BARLOW, 78 * s)
        self.f_s_sub = font(INTER, 58 * s, 'Bold')
        self.subs = self.groups(plan['words'], plan['subs'])

    # ------------------------------------------------------------------ pieces (drawn once, cached)
    def text(self, key, lines, f, colors, gap=0.02, shadow=0.5, align='center', stroke=0):
        """RGBA picture of lines [[(word-run, color), ...], ...] with a soft drop shadow"""
        if key in self.cache:
            return self.cache[key]
        d = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
        sizes = []
        for line in lines:
            w = sum(d.textlength(run, font=f) for run, _ in line)
            a, b = f.getmetrics()
            sizes.append((w, a + b))
        pad = int(30 * self.s)
        W = int(max(w for w, _ in sizes)) + 2 * pad
        lh = [h for _, h in sizes]
        H = int(sum(lh) * (1 + gap)) + 2 * pad
        im = Image.new('RGBA', (W, H))
        dr = ImageDraw.Draw(im)
        y = pad
        for line, (w, h) in zip(lines, sizes):
            x = pad + ((W - 2 * pad - w) / 2 if align == 'center' else 0)
            for run, c in line:
                dr.text((x, y), run, font=f, fill=c + (255,), **({'stroke_width': max(1, int(stroke * self.s)), 'stroke_fill': (8, 18, 38, 255)} if stroke else {}))
                x += dr.textlength(run, font=f)
            y += h * (1 + gap)
        if shadow:
            a = im.getchannel('A').filter(ImageFilter.GaussianBlur(10 * self.s)).point(lambda v: int(v * shadow))
            sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
            sh.putalpha(a)
            sh = sh.transform(sh.size, Image.AFFINE, (1, 0, 0, 0, 1, -int(4 * self.s)))
            im = Image.alpha_composite(sh, im)
        self.cache[key] = im
        return im

    def plate_logo(self):
        if 'logo' not in self.cache:
            w = int(92 * self.s)
            lg = self.logo.resize((w, int(w * self.logo.height / self.logo.width)), Image.LANCZOS)
            p = int(12 * self.s)
            im = Image.new('RGBA', (lg.width + 2 * p, lg.height + 2 * p))
            ImageDraw.Draw(im).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=int(16 * self.s), fill=(255, 255, 255, 235))
            im.alpha_composite(lg, (p, p))
            self.cache['logo'] = im
        return self.cache['logo']

    def chip(self, label):
        key = ('chip', label)
        if key not in self.cache:
            d = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
            tw = d.textlength(label, font=self.f_chip)
            a, b = self.f_chip.getmetrics()
            p, bar = int(16 * self.s), int(8 * self.s)
            im = Image.new('RGBA', (int(tw) + 2 * p + bar + p // 2, a + b + p))
            dr = ImageDraw.Draw(im)
            dr.rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=int(10 * self.s), fill=DARK + (170,))
            dr.rectangle([0, int(6 * self.s), bar, im.height - int(6 * self.s)], fill=ORANGE + (255,))
            dr.text((bar + p, p // 2 - int(2 * self.s)), label, font=self.f_chip, fill=WHITE + (255,))
            self.cache[key] = im
        return self.cache[key]

    def card(self):
        if 'card' not in self.cache:
            im = Image.new('RGBA', (self.W, self.H), (255, 255, 255, 255))
            w = int((0.40 if not self.land else 0.18) * self.W)
            lg = self.logo.resize((w, int(w * self.logo.height / self.logo.width)), Image.LANCZOS)
            y = int(self.H * 0.40 - lg.height / 2)
            im.alpha_composite(lg, ((self.W - w) // 2, y))
            sig = self.text('sig', [[('3D Educational Concept — E2A Sports', (90, 102, 112))]], self.f_sign, None, shadow=0)
            im.alpha_composite(sig, ((self.W - sig.width) // 2, int(self.H * 0.86)))
            self.cache['card'] = im
        return self.cache['card']

    # ------------------------------------------------------------------ subtitles
    @staticmethod
    def groups(words, subs):
        out, i = [], 0
        for first, last, text in subs:
            n = lambda x: re.sub(r'[^\w]', '', x).lower()
            i = next(k for k in range(i, len(words)) if n(words[k]['word']) == n(first))
            j = next(k for k in range(i, len(words)) if n(words[k]['word']) == n(last))
            out.append([words[i]['start'] - 0.05, words[j]['end'], text])
            i = j + 1
        for k in range(len(out)):                                   # each group stays until the next one (if the pause is short) or 0.5 s after its last word
            nxt = out[k + 1][0] if k + 1 < len(out) else 1e9
            out[k][1] = nxt - 0.02 if nxt - out[k][1] < 0.7 else out[k][1] + 0.5
        return out

    # ------------------------------------------------------------------ one frame
    def put(self, base, im, x, y, a):
        if a <= 0.003:
            return
        if a < 0.997:
            im = im.copy()
            im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
        base.alpha_composite(im, (int(x), int(y)))

    # ------------------------------------------------------------------ V002 social (plan['style'] == 'social2'): keyword subtitles, no card
    @staticmethod
    def runs(line):
        """'El *bloqueo* crea' -> [('El ', WHITE), ('bloqueo', ORANGE), (' crea', WHITE)]: the words between stars in the client's orange"""
        out = []
        for i, part in enumerate(line.split('*')):
            if part:
                out.append((part, ORANGE if i % 2 else WHITE))
        return out

    def frame_social(self, t):
        P, W, H, s = self.plan, self.W, self.H, self.s
        L = Image.new('RGBA', (W, H))
        T = {x['kind']: x for x in P['titles']}
        end = P['end']
        logo0 = end - 1.05                                              # the last second: the logo, big, over the picture, and the signature
        top = H * 0.075
        a = env(t, 0.0, logo0, 0.01, 0.3)
        lg = self.plate_logo()
        self.put(L, lg, W - lg.width - 42 * s, 58 * s, a * 0.97)
        h = T['hook']                                                   # the title rides on the action, small, from the first frame
        a = env(t, h['t0'], h['t1'], 0.25, 0.35)
        if a:
            u = ease((t - h['t0']) / 0.45)
            im = self.text('s_hook', [[('EL ARTE DE ', WHITE), ('CREAR VENTAJAS', ORANGE)]], self.f_s_title, None, stroke=3)
            self.put(L, im, (W - im.width) / 2 - (1 - u) * 60 * s, top + 70 * s, a)
        tech, labs = T['tech'], P['labels']                             # RECIBE · ORIENTA · DECIDE: the word being done in orange, a small pop when it changes
        t_end = labs[-1]['t1'] if labs else tech['t1']
        a = env(t, tech['t0'], t_end, 0.25, 0.25)
        if a:
            cur = next((i for i, l in enumerate(labs) if l['t0'] - 0.02 <= t <= l['t1'] + 0.02), None)
            run = []
            for i, w in enumerate(['RECIBE', 'ORIENTA', 'DECIDE']):
                c = ORANGE if cur == i else (WHITE if cur is None else (190, 198, 205))
                run += [(w, c)] + ([('  ·  ', WHITE)] if i < 2 else [])
            im = self.text(('s_tri', cur), [run], self.f_tri, None, stroke=3)
            if cur is not None:
                k = 1 + 0.06 * max(0.0, 1 - (t - labs[cur]['t0']) / 0.22)
                if k > 1.001:
                    im = im.resize((int(im.width * k), int(im.height * k)), Image.BICUBIC)
            self.put(L, im, (W - im.width) / 2, top + 80 * s - (im.height - self.cache[('s_tri', cur)].height) / 2, a)
        c = T['close']                                                  # the closing line over the celebration
        a = env(t, c['t0'], logo0 + 0.15, 0.3, 0.25)
        if a:
            u = ease((t - c['t0']) / 0.4)
            im = self.text('s_close', [[('ENTIENDE EL JUEGO.', WHITE)], [('MEJORA TU JUEGO.', ORANGE)]], self.f_title, None, gap=-0.04, stroke=3)
            self.put(L, im, (W - im.width) / 2, H * 0.27 + (1 - u) * 30 * s, a)
        a = ease((t - logo0) / 0.3) if t >= logo0 else 0.0
        if a:
            if 'bigLogo' not in self.cache:
                w = int(0.34 * W)
                g = self.logo.resize((w, int(w * self.logo.height / self.logo.width)), Image.LANCZOS)
                p = int(26 * s)
                im = Image.new('RGBA', (g.width + 2 * p, g.height + 2 * p))
                ImageDraw.Draw(im).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=int(34 * s), fill=(255, 255, 255, 240))
                im.alpha_composite(g, (p, p))
                self.cache['bigLogo'] = im
            im = self.cache['bigLogo']
            self.put(L, im, (W - im.width) / 2, H * 0.36, a)
            sig = self.text('s_sig', [[('3D Educational Concept — E2A Sports', WHITE)]], self.f_sign, None, shadow=0.8)
            self.put(L, sig, (W - sig.width) / 2, H * 0.36 + im.height + 30 * s, a)
        for g0, g1, text in self.subs:                                  # keyword subtitles: short groups, keywords orange, a quick rise in
            if g0 > logo0:
                continue
            a = env(t, g0, min(g1, logo0), 0.08, 0.1)
            if a:
                im = self.text(('s_sub', text), [self.runs(x) for x in text.split('\n')], self.f_s_sub, None, gap=0.02, shadow=0.9, stroke=4)
                u = ease((t - g0) / 0.16)
                self.put(L, im, (W - im.width) / 2, H * 0.695 - im.height / 2 + (1 - u) * 14 * s, a)
        return L

    def frame(self, t):
        if self.plan.get('style') == 'social2':
            return self.frame_social(t)
        P, W, H, s = self.plan, self.W, self.H, self.s
        L = Image.new('RGBA', (W, H))
        T = {x['kind']: x for x in P['titles']}
        end = P['end']
        card0 = end - 2.4
        cx = lambda im: (W - im.width) / 2 if not self.land else 70 * s
        top = H * (0.085 if not self.land else 0.06)
        # logo + world chip (not during the close)
        close0 = T['close']['t0']
        a = env(t, 0.15, close0, 0.4, 0.4)
        lg = self.plate_logo()
        self.put(L, lg, W - lg.width - 42 * s, 52 * s, a * 0.97)
        W_ = [w for w in P['worlds'] if w[0] <= t]
        if W_ and W_[-1][1]:
            w0, lab = W_[-1]
            nxt = next((w[0] for w in P['worlds'] if w[0] > t), end)
            self.put(L, self.chip(lab), 42 * s, 60 * s, env(t, w0, nxt - 0.05, 0.3, 0.2) * 0.95)
        # hook title
        h = T['hook']
        a = env(t, h['t0'], h['t1'], 0.45, 0.35)
        if a:
            u = ease((t - h['t0']) / 0.6)
            t1 = self.text('hook1', [[('EL ARTE DE', WHITE)], [('CREAR VENTAJAS', ORANGE)]], self.f_title2, None, gap=-0.06)
            st = self.text('hook2', [[('Short roll, lectura defensiva y pase extra.', WHITE)]], self.f_small, None)
            y = top + 120 * s + (1 - u) * 26 * s
            self.put(L, t1, cx(t1), y, a)
            self.put(L, st, cx(st), y + t1.height - 34 * s, env(t, h['t0'] + 0.5, h['t1'], 0.4, 0.35))
        # the question
        q = T['decision']
        a = env(t, q['t0'], q['t1'], 0.3, 0.3)
        if a:
            im = self.text('q', [[('¿DETENER EL BALÓN', WHITE)], [('O ', WHITE), ('PROTEGER EL ARO?', ORANGE)]], self.f_title, None, gap=-0.06)
            self.put(L, im, cx(im), top + 90 * s, a)
        # RECIBE · ORIENTA · DECIDE (the word of the moment in orange, its line below)
        tech = T['tech']
        labs = P['labels']
        t_end = labs[-1]['t1'] if labs else tech['t1']
        a = env(t, tech['t0'], t_end, 0.35, 0.3)
        if a:
            cur = next((i for i, l in enumerate(labs) if l['t0'] - 0.1 <= t <= l['t1'] + 0.1), None)
            words = ['RECIBE', 'ORIENTA', 'DECIDE']
            run = []
            for i, w in enumerate(words):
                c = ORANGE if cur == i else (WHITE if cur is None else (200, 208, 214))
                run += [(w, c)] + ([('  ·  ', WHITE)] if i < 2 else [])
            im = self.text(('tri', cur), [run], self.f_tri, None)
            self.put(L, im, cx(im), top + 90 * s, a)
            if cur is not None and labs[cur].get('sub'):
                l = labs[cur]
                sb = self.text(('labsub', cur), [[(l['sub'], WHITE)]], self.f_small, None)
                self.put(L, sb, cx(sb), top + 90 * s + im.height - 30 * s, env(t, l['t0'], l['t1'], 0.25, 0.2) * a)
        # close line
        c = T['close']
        a = env(t, c['t0'] + 0.2, card0 + 0.3, 0.45, 0.3)
        if a:
            im = self.text('close', [[('ENTIENDE EL JUEGO.', WHITE)], [('MEJORA TU JUEGO.', ORANGE)]], self.f_title, None, gap=-0.04)
            self.put(L, im, cx(im), H * (0.30 if not self.land else 0.32), a)
        # subtitles
        for g0, g1, text in self.subs:
            a = env(t, g0, g1, 0.12, 0.12)
            if a:
                lines = [[(x, WHITE)] for x in text.split('\n')]
                im = self.text(('sub', text), lines, self.f_sub, None, gap=0.04, shadow=0.75)
                y = H * (0.765 if not self.land else 0.80) - im.height / 2 if not self.land else H * 0.86 - im.height / 2
                self.put(L, im, (W - im.width) / 2, y, a)
        # the card
        a = ease((t - card0) / 0.5) if t >= card0 else 0.0
        if a:
            self.put(L, self.card(), 0, 0, a)
        return L


def probe(path):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate,nb_frames', '-of', 'json', path], capture_output=True, text=True)
    s = json.loads(o.stdout)['streams'][0]
    n, d = s['r_frame_rate'].split('/')
    return int(s['width']), int(s['height']), int(n) / int(d)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('plate')
    ap.add_argument('plan')
    ap.add_argument('out')
    ap.add_argument('--logo', default=os.path.join(ROOT, 'template', 'public', 'brand', 'isportcoach-logo.png'))
    ap.add_argument('--audio')
    ap.add_argument('--still', help='only these seconds, as PNG next to out')
    ap.add_argument('--crf', default='16')
    a = ap.parse_args()
    plan = json.load(open(a.plan))
    W, H, fps = probe(a.plate)
    lay = Layer(W, H, a.logo, plan)
    if a.still:
        for t in [float(x) for x in a.still.split(',')]:
            raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', a.plate, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
            im = Image.frombytes('RGB', (W, H), raw).convert('RGBA')
            im.alpha_composite(lay.frame(t))
            im.convert('RGB').save(f'{os.path.splitext(a.out)[0]}_{t:06.2f}.png')
        return
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', a.plate, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc_cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', f'{fps}', '-i', '-']
    if a.audio:
        enc_cmd += ['-i', a.audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-shortest']
    enc_cmd += ['-c:v', 'libx264', '-preset', 'slow', '-crf', a.crf, '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709',
                '-color_trc', 'bt709', '-movflags', '+faststart', a.out]
    enc = subprocess.Popen(enc_cmd, stdin=subprocess.PIPE)
    n, size = 0, W * H * 3
    while True:
        raw = dec.stdout.read(size)
        if len(raw) < size:
            break
        t = n / fps
        L = lay.frame(t)
        if L.getbbox():
            im = Image.frombytes('RGB', (W, H), raw).convert('RGBA')
            im.alpha_composite(L)
            raw = im.convert('RGB').tobytes()
        enc.stdin.write(raw)
        n += 1
    enc.stdin.close()
    enc.wait()
    dec.wait()
    print(f'{a.out}: {n} frames, {n / fps:.2f} s')
    sys.exit(enc.returncode)


if __name__ == '__main__':
    main()
