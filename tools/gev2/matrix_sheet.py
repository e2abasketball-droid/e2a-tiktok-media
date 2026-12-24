#!/usr/bin/env python3
"""One sheet with the marks of a jury and the picture behind each mark: a row per criterion, a column per film, the same crop for all.

  python3 tools/gev2/matrix_sheet.py spec.json --name 13_matriz          # GEV2_FINAL = folder of the sheets

spec.json: {"n": "13", "title": "La matriz en imágenes", "sub": "...", "clips": [["ANTES", "old.mp4"], ["SIGNATURE", "a.mp4"], ...],
            "rows": [{"title": "Calidad visual · 20 %", "why": "...", "at": [26, 1.0, 5.2, 3.6], "marks": [3.7, 7.2, 7.7, 5.8]}, ...],
            "box": [0, 0.08, 1, 0.86], "notes": [["Total", "..."], ["Cómo se hizo", "..."]]}
The pictures are single frames of the films that the jurors saw, never re-rendered; "ANTES" in a name keeps the old engine quiet, as in the other sheets."""
import argparse, json, pathlib, subprocess, sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from gev2 import compare_final as C  # noqa: E402


def frame(film, t, width=720):
    """the picture of a film at second t"""
    h = round(width * 16 / 9)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', str(film), '-frames:v', '1', '-vf', f'scale={width}:{h}:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    if len(raw) != width * h * 3:
        raise SystemExit(f'{film}: no picture at {t} s')
    return Image.fromarray(np.frombuffer(raw, np.uint8).reshape(h, width, 3))


def sheet(S, name, take=frame):
    names, films = zip(*S['clips'])
    P, box = C.Page(S['n'], S['title'], S['sub']), S.get('box', [0, 0, 1, 1])
    for r in S['rows']:
        if not len(r['at']) == len(r['marks']) == len(films):
            raise SystemExit(f"{r['title']}: {len(films)} films, {len(r['at'])} times and {len(r['marks'])} marks")
        P.text(P.m, P.y, r['title'], 54, 800, C.WHITE)
        y, f = P.y + 68 * P.u, C.font('inter', round(40 * P.u), 500)
        for line in C.wrap(r['why'], f, P.W - 2 * P.m):
            P.d.text((P.m, y), line, font=f, fill=C.SOFT)
            y += 52 * P.u
        P.y = round(y + 16 * P.u)
        pics = []
        for n, film, t, k in zip(names, films, r['at'], r['marks']):
            im = take(film, t)
            pics.append((f'{n}  {C.es(k, digits=1)}', im.crop(tuple(round(v * s) for v, s in zip(box, (im.width, im.height) * 2)))))
        P.row([('', pics)], gap=24)
        P.y += round(34 * P.u)
    P.notes(*map(tuple, S['notes']))
    P.save(name, most=S.get('most', 1_900_000))


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('spec'), a.add_argument('--name', required=True)
    a = a.parse_args()
    sheet(json.load(open(a.spec)), a.name)
