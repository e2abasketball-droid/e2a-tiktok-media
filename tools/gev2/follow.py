#!/usr/bin/env python3
"""E2A Graphics Engine V2 · movement strip: one player of a finished edit cut out of its drawn pictures, step by step and always at the same scale.

  python3 tools/gev2/follow.py edit.json film.mp4 out.jpg O1 7.0 8.6 [--step 0.1] [--reach 1.35] [--high 520] [--rows 2] [--vs edit2.json film2.mp4]

`film.mp4` may be the finished film or the folder with the pictures of the exporter (film.mp4.frames), also while it is still drawing.
Who: a player (O1, X3 ...), `ball`, or several joined with + (O2+X1: what lies between them stays in the middle). Seconds are seconds of the film.
--vs puts the same moments of another version below (V2.1 and V3 of one play). What to look at: does the foot stand still while it carries the body,
does the hand meet the ball, does the trunk lean into the change of direction, does the head keep its height. GEV2_ANIM = folder with the bodies.
"""
import argparse, functools, json, os, subprocess, sys, tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
from anim import Anim                                                                      # noqa: E402
from gev2.pieces import tactical as T                                                      # noqa: E402

R = Path(__file__).resolve().parents[2]
BODY = ('head', 'heelL', 'heelR', 'toeL', 'toeR', 'palmL', 'palmR')


@functools.lru_cache(8)
def bodies(play):
    return Anim.load(os.environ.get('GEV2_ANIM', '/tmp/gev2/anim') + f'/{play}.anim.json')


def shot_at(e, sec):
    t = 0
    for s in e['shots']:
        if sec < t + s['duration'] - 1e-6: return s, sec - t
        t += s['duration']
    raise SystemExit(f'{sec} s is behind the end of the film ({t:.2f} s)')


def box(e, sec, who, reach):
    """centre and half height of the cut-out in shares of the picture height, and the second of the play"""
    s, c = shot_at(e, sec); an = bodies(s['play']['id']); t = T.play_at(s['time'], c); f = min(an.n - 1, int(round(t * an.fps)))
    r = min(s['camera'], key=lambda k: abs(k['at'] - c))['rig']; P = []
    for i in who.split('+'):
        P += [an.ball.pos[f]] if i == 'ball' else [an.joints(i)[b][f] for b in BODY]
    x0, y0, x1, y1 = T.bounds(r, P); m = np.mean([np.min(P, 0), np.max(P, 0)], 0)
    fw, _, _ = T.axes(r['yaw'], r['pitch']); d = float((m - (np.array(r['target']) - fw * r['dist'])) @ fw)
    return (x0 + x1) / 2, (y0 + y1) / 2, reach / (2 * d * np.tan(np.radians(r['fov']) / 2)), t


def picture(film, sec, fps):
    if os.path.isdir(film): return Image.open(f'{film}/f{int(round(sec * fps)):05d}.jpg').convert('RGB')
    with tempfile.NamedTemporaryFile(suffix='.png') as o:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{sec + 0.5 / fps:.4f}', '-i', film, '-frames:v', '1', o.name], check=True)
        return Image.open(o.name).convert('RGB')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('edit'); ap.add_argument('film'); ap.add_argument('out'); ap.add_argument('who'); ap.add_argument('start', type=float); ap.add_argument('end', type=float)
    ap.add_argument('--step', type=float, default=0.1); ap.add_argument('--reach', type=float, default=1.35, help='metres shown above and below the middle of the body')
    ap.add_argument('--wide', type=float, default=0.62, help='width of a cut-out in shares of its height'); ap.add_argument('--high', type=int, default=520)
    ap.add_argument('--rows', type=int, default=1); ap.add_argument('--vs', nargs=2, metavar=('EDIT', 'FILM'))
    a = ap.parse_args(); films = [(json.load(open(a.edit)), a.film)] + ([(json.load(open(a.vs[0])), a.vs[1])] if a.vs else [])
    S = np.arange(a.start, a.end + 1e-6, a.step); per = -(-len(S) // a.rows); w, h = round(a.high * a.wide), a.high; bar = 22
    sheet = Image.new('RGB', (per * w, a.rows * len(films) * (h + bar)), (11, 28, 61)); d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(str(R / 'template/public/inter.woff2'), 15); font.set_variation_by_axes([600])
    for n, sec in enumerate(S):
        for v, (e, film) in enumerate(films):
            im = picture(film, sec, e.get('fps', 30)); W, H = im.size; cx, cy, k, t = box(e, sec, a.who, a.reach)
            x, y, hh = cx * W, cy * H, k * H; hw = hh * a.wide; cut = im.crop(tuple(round(q) for q in (x - hw, y - hh, x + hw, y + hh))).resize((w, h), Image.LANCZOS)
            X, Y = (n % per) * w, ((n // per) * len(films) + v) * (h + bar); sheet.paste(cut, (X, Y + bar))
            d.text((X + 6, Y + 3), f'{sec:.2f} s · play {t:.2f}', font=font, fill=(232, 200, 120) if v == 0 else (255, 255, 255))
    sheet.save(a.out, quality=90); print(a.out, sheet.size, f'{len(S)} moments')


if __name__ == '__main__':
    main()
