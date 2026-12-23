#!/usr/bin/env python3
"""One 2000 px page per axis for the owner: every light, grade, floor or style from the same frame and camera, with names he can read
(Spanish titles, code names, the three looks in use in gold). Takes the frames `legibility.py <axis>` has rendered.

  tools/gev2/look_pages.py [lights grades floors styles] --frames /tmp/gev2/out/look/leg --out /tmp/gev2/out/look/sheets"""
import argparse, os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import legibility as L

PUB = os.path.join(L.ROOT, 'template', 'public'); NAVY, GOLD, WHITE, QUIET = '#0B1C3D', '#C9A24D', '#FFFFFF', '#9FB0CC'
TITLE = {'lights': ('LUCES', 'El mismo plano, el mismo suelo y el mismo color. Solo cambian las lámparas.', 'LAS TRES ELEGIDAS'),
         'grades': ('ACABADOS DE COLOR', 'El mismo plano y la misma luz. Solo cambia el color de la imagen.', ''),
         'floors': ('SUELOS', 'El mismo plano y la misma luz. Solo cambia la madera.', ''),
         'styles': ('ESTILOS', 'El mismo plano. Suelo, luz, pabellón, equipaciones y color cambian juntos.', 'LOS TRES ELEGIDOS')}
USE = {'signatureV2': 'principal', 'cinematic3d': 'cine', 'tacticalPro': 'explicar'}
FLOOR = {'clearMaple': 'principal', 'smokedOak': 'cine', 'mattMaple': 'explicar'}
BASE = {'lights': 'signatureV2', 'grades': 'signatureV2', 'floors': 'clearMaple'}          # the frame of the style itself stands in for these
LEGEND = {'styles': [('signatureV2', ['El principal. Para casi todos los reels:', 'ambiente de pabellón y todo se lee bien.']),
                     ('cinematic3d', ['Cine. Para ganchos y momentos de impacto,', 'no para explicar.']),
                     ('tacticalPro', ['Para explicar la jugada: sala tranquila,', 'la que mejor se lee en el móvil.'])],
          'lights': [('signatureV2', ['La principal: equilibrada, con', 'bordes dorados y azules.']), ('cinematic3d', ['Cine: un foco fuerte y', 'sombras largas.']),
                     ('tacticalPro', ['Para explicar: luz pareja,', 'sombras cortas.'])]}
LAYOUT = {'lights': (5, 0.10, 0.90), 'grades': (5, 0.10, 0.90), 'floors': (5, 0.10, 0.90), 'styles': (4, 0.14, 0.90)}      # columns, part of the height


def font(name, size, weight=None):
    f = ImageFont.truetype(os.path.join(PUB, name), size)
    if weight: f.set_variation_by_axes([weight])
    return f


def page(axis, frames, out, W=2000, m=44, g=20, head=190, label=58):
    cols, y0, y1 = LAYOUT[axis]; names = L.AXES[axis]; w = (W - 2 * m - (cols - 1) * g) // cols; mark = FLOOR if axis == 'floors' else USE
    anton = lambda s: font('anton.woff2', s); inter = lambda s, k: font('inter.woff2', s, k); pics = {}
    for n in names:
        f = os.path.join(frames, f'{axis}_{n}_tactical.jpg')
        if not os.path.exists(f) and BASE.get(axis) == n: f = os.path.join(frames, 'styles_signatureV2_tactical.jpg')
        if os.path.exists(f): pics[n] = Image.open(f).convert('RGB').resize((540, 960), Image.LANCZOS)
    a, b = round(960 * y0), round(960 * y1); h = round(w * (b - a) / 540); rows = -(-len(names) // cols)
    S = Image.new('RGB', (W, head + rows * (h + label + g) + 24), NAVY); d = ImageDraw.Draw(S); title, sub, chosen = TITLE[axis]
    d.text((m, 28), f'{len(names)} {title}', font=anton(84), fill=GOLD); d.text((m, 138), sub, font=inter(28, 500), fill=WHITE)
    logo = Image.open(os.path.join(PUB, 'brand', 'e2a-logo-2026.png')).convert('RGBA'); logo = logo.resize((round(logo.width * 130 / logo.height), 130), Image.LANCZOS)
    S.paste(logo, (W - m - logo.width, 26), logo); at = lambda i: (m + (i % cols) * (w + g), head + (i // cols) * (h + label + g))
    for i, n in enumerate(names):
        x, y = at(i)
        if n in pics: S.paste(pics[n].crop((0, a, 540, b)).resize((w, h), Image.LANCZOS), (x, y))
        d.text((x + 2, y + h + 8), n, font=inter(30, 700), fill=GOLD if n in mark else WHITE)
        if n in mark: q = inter(22, 500); d.text((x + w - 2 - d.textlength(mark[n], font=q), y + h + 15), mark[n], font=q, fill=QUIET)
    if len(names) % cols and axis in LEGEND:                                                            # the free field at the end: what the gold names are for
        x, y = at(len(names)); x += 6; y += 6; d.text((x, y), chosen, font=anton(38), fill=GOLD); y += 66
        for n, lines in LEGEND[axis]:
            d.text((x, y), n, font=inter(25, 700), fill=GOLD); y += 35
            for t in lines: d.text((x, y), t, font=inter(21, 500), fill=WHITE); y += 29
            y += 17
    os.makedirs(out, exist_ok=True); f = os.path.join(out, f'{len(names)}_{axis}.jpg'); S.save(f, quality=90); miss = [n for n in names if n not in pics]; print(f, S.size, 'missing:', miss or 'none')
    return S, miss


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('axes', nargs='*'); p.add_argument('--frames', default='/tmp/gev2/out/look/leg'); p.add_argument('--out', default='/tmp/gev2/out/look/sheets'); o = p.parse_args()
    for ax in o.axes or list(LAYOUT): page(ax, o.frames, o.out)
