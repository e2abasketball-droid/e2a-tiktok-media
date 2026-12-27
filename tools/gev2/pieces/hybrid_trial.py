#!/usr/bin/env python3
"""TRIAL edit of a hybrid reel (owner rule 20 Dec 2026: a trial reel is a DIFFERENT EDIT, not a filter): same voice take, other order.

    python3 tools/gev2/pieces/hybrid_trial.py trial.json --out TRIAL.mp4

  1. hook  = the 3D payoff first: plate frames (no titles) of one stretch of the 3D film, slowed to the alternative hook line, with its own
             big centred titles over the stands (never on players);
  2. real  = the real half rendered again by hybrid_real.py with the trial layout (zoomed footage, titles under it, logo left, warmer look);
  3. 3D    = the master's 3D half (with its titles) re-framed ("zoom" > 1 punch-in, < 1 smaller on a navy stage) and re-graded;
  4. sound = hybrid_audio.py with "splice" (alternative hook from the take's tail + the body of the same take).

trial.json {"plate": "frames dir (fNNNNN.jpg)", "from": s, "to": s (3D-film seconds), "hook": s, "titles": [{"t0", "t1", "lines"}],
            "subs": [[t0, t1, text]], "real": "trial real mp4", "three": "master 3D mp4", "audio": "mix.wav", "end": s,
            "zoom": 1.12, "grade": "ffmpeg eq/colorbalance filter", "hook_scale": 0.78 (opt-in: smaller film, titles in a band above; title "y")}
"""
import argparse
import json
import os
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hybrid_real as HR  # noqa: E402

W, H = HR.W, HR.H


class Hook:
    def __init__(self, T):
        self.T = T
        self.dummy = HR.Real.__new__(HR.Real)          # only its drawing helpers

    def frame(self, t):
        T = self.T
        n = round(T['from'] * 30 + (t / T['hook']) * (T['to'] - T['from']) * 30)
        im = Image.open(os.path.join(T['plate'], f'f{n:05d}.jpg')).convert('RGB').resize((W, H), Image.LANCZOS).convert('RGBA')
        sh_h = 820
        if T.get('hook_scale'):
            # opt-in (Virtus reel, 27 Dec 2026): when the follow camera lifts the rim into the title zone, shrink the film and
            # sit it on the bottom edge; the titles get a navy band of their own above it (blurred film at the sides)
            k = float(T['hook_scale'])
            sw, shh = int(W * k) // 2 * 2, int(H * k) // 2 * 2
            bg = im.resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(3)).resize((W, H))
            bg = Image.blend(bg, Image.new('RGBA', (W, H), (*HR.NAVY, 255)), 0.55)
            bg.alpha_composite(im.resize((sw, shh), Image.LANCZOS), ((W - sw) // 2, H - shh))
            im, sh_h = bg, H - shh + 60
        # a navy sky over the stands: the titles sit there, never on players, ball or rim (placement rule 14)
        g = Image.new('L', (1, sh_h))
        for y in range(sh_h):
            g.putpixel((0, y), int(235 * (1 - y / (sh_h - 1)) ** 1.3))
        shade = Image.new('RGBA', (W, sh_h), (*HR.NAVY, 255))
        shade.putalpha(g.resize((W, sh_h)))
        im.alpha_composite(shade, (0, 0))
        for ti in T['titles']:
            a = HR.Real.fade(t, ti['t0'], ti['t1'], 0.15, 0.12)
            if a <= 0:
                continue
            y = ti.get('y', 330)
            for line in ti['lines']:
                f = HR.anton(ti.get('size', 104))
                parts = [p for p in re.split(r'(\*[^*]+\*)', line) if p]
                wsum = sum(f.getlength(p.strip('*')) for p in parts)
                x = (W - wsum) / 2
                for p in parts:
                    self.dummy.shadow_text(im, (x, y), p.strip('*'), f, HR.GOLD if p.startswith('*') else HR.WHITE, alpha=a, blur=8)
                    x += f.getlength(p.strip('*'))
                y += int(ti.get('size', 104) * 1.05)
        for t0, t1, text in T['subs']:
            if t0 <= t < t1:
                for i, line in enumerate(text.split('\n')):
                    self.dummy.shadow_text(im, (W / 2, 1500 + i * 62), line, HR.inter(46, 600), HR.WHITE, anchor='mt', blur=5, sh=0.85)
        im.alpha_composite(self.logo(), (72, 150))
        return im.convert('RGB')

    def logo(self):
        if not hasattr(self, '_logo'):
            self._logo = HR.Real.make_logo(self.dummy)
        return self._logo

    def render(self, out):
        n = round(self.T['hook'] * 30)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                              '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out],
                             stdin=subprocess.PIPE)
        for i in range(n):
            p.stdin.write(self.frame(i / 30).tobytes())
        p.stdin.close()
        p.wait()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('spec')
    ap.add_argument('--out', required=True)
    ap.add_argument('--still-at', type=float, nargs='*')
    a = ap.parse_args()
    T = json.load(open(a.spec))
    hk = Hook(T)
    if a.still_at:
        for t in a.still_at:
            hk.frame(t).save(f'{os.path.splitext(a.out)[0]}_hook_{t:05.2f}.png')
        return
    hook = a.out + '.hook.mp4'
    hk.render(hook)
    z = T.get('zoom', 1.12)
    cw, ch = int(W / z) // 2 * 2, int(H / z) // 2 * 2
    grade = T.get('grade', 'eq=saturation=1.1:contrast=1.05,colorbalance=rs=0.04:bs=-0.04')
    if z >= 1:      # punch in (titles near the edges can be cut: check stills)
        three = f"crop={cw}:{ch}:{(W - cw) // 2}:{int((H - ch) * 0.42)},scale={W}:{H}:flags=lanczos"
    else:           # step back: the whole 3D frame, titles intact, smaller on a navy stage
        sw, sh = int(W * z) // 2 * 2, int(H * z) // 2 * 2
        three = f"scale={sw}:{sh}:flags=lanczos,pad={W}:{H}:{(W - sw) // 2}:{int((H - sh) * 0.4)}:color=0x0B1C3D"
    fc = (f"[0:v]setsar=1[h];[1:v]setsar=1[r];[2:v]{three},{grade},setsar=1[d];"
          f"[h][r][d]concat=n=3:v=1:a=0,format=yuv420p[v]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', hook, '-i', T['real'], '-i', T['three'], '-i', T['audio'], '-filter_complex', fc,
                    '-map', '[v]', '-map', '3:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-maxrate', '16M', '-bufsize', '32M', '-profile:v', 'high',
                    '-g', '60', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', str(T['end']), '-movflags', '+faststart',
                    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', a.out], check=True)
    os.remove(hook)
    print(a.out)


if __name__ == '__main__':
    main()
