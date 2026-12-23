#!/usr/bin/env python3
"""E2A Graphics Engine: two engines beside each other, as a film. Same play, same camera, same second; real speed first, then a close-up at half speed.

    python3 tools/gev2/compare_film.py spec.json out.mp4 [--stills 0,90,300 --sheet sheet.jpg] [--poster DIR]

It draws nothing in 3D: it reads the frames that `scripts/gev2-export.mjs` left for each side (tools/gev2/pieces/bench21.py writes the two edits), so a comparison costs seconds, not render
time. Nothing in the picture is retouched: a frame is scaled, or cut out for the close-up with the SAME window on both sides.

spec = {"left": {"frames": DIR, "name": "V2"}, "right": {"frames": DIR, "name": "V2.1"}, "title": ["V2", "V2.1"], "sub": "...",
        "scenes": [{"title": "ONE ON ONE", "sub": "...", "range": [first, last + 1], "slow": {"range": [a, b], "times": 2, "box": [[cx, cy, w], [cx, cy, w]]},
                    "rows": [["Coach alerts", "8", "2", "better" | "worse" | ""], ...]}],
        "table": {"title": "...", "rows": [...], "note": "..."}, "music": {"src": "music/cinematic/cine-05.mp3", "from": 0}}
`box`: centre and width of the window (parts of the picture, always 9:16) at the first and at the last frame of the close-up. `worse` is written in words beside the figure, not in red.
"""
import argparse
import json
import pathlib
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

R = pathlib.Path(__file__).resolve().parents[2]
W, H, FPS = 1080, 1920, 30
NAVY, GOLD, WHITE, SOFT, QUIET = (11, 28, 61), (201, 162, 77), (255, 255, 255), (213, 220, 234), (159, 176, 204)
PW, PH, TOP, XL, XR = 522, 928, 398, 12, 546      # the two pictures: width, height, upper edge, left edges
TITLE, TABLE = 66, 180                            # frames of the first and of the last card


def font(name, px, weight=None):
    f = ImageFont.truetype(str(R / 'template/public' / f'{name}.woff2'), px)
    if weight:
        f.set_variation_by_axes([weight])
    return f


def ground():
    im = Image.new('RGB', (1, H))
    for y in range(H):
        k = y / H
        im.putpixel((0, y), tuple(round(a + (b - a) * k) for a, b in zip((15, 36, 76), (6, 16, 38))))
    return im.resize((W, H))


def logo(h):
    im = Image.open(R / 'template/public/brand/e2a-logo-2026.png').convert('RGBA')
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


def middle(d, y, text, f, fill, x=W / 2):
    d.text((x - d.textlength(text, font=f) / 2, y), text, font=f, fill=fill)


def rows(d, y, items, step=84):
    """name on the left, old figure, arrow, new figure; the arrow is drawn (Inter subset has no arrow)"""
    name, val, word = font('inter', 40, 600), font('inter', 46, 800), font('inter', 28, 700)
    for text, old, new, verdict in items:
        x = W - 56
        d.text((x - d.textlength(new, font=val), y - 5), new, font=val, fill=GOLD if verdict != 'worse' else WHITE)
        x -= d.textlength(new, font=val) + 26
        d.line([(x - 44, y + 25), (x, y + 25)], fill=QUIET, width=4)
        d.polygon([(x, y + 25), (x - 14, y + 16), (x - 14, y + 34)], fill=QUIET)
        x -= 70
        d.text((x - d.textlength(old, font=val), y - 5), old, font=val, fill=QUIET)
        tag = d.textlength('WORSE', font=word) + 16 if verdict == 'worse' else 0
        px, room = 40, x - d.textlength(old, font=val) - 24 - 56 - tag
        while px > 26 and d.textlength(text, font=name) > room:      # a long name gets smaller, it never runs into the figures
            px -= 1
            name = font('inter', px, 600)
        d.text((56, y + (40 - px) * 0.6), text, font=name, fill=WHITE)
        if tag:
            d.text((56 + d.textlength(text, font=name) + 16, y + 10), 'WORSE', font=word, fill=SOFT)
        name = font('inter', 40, 600)
        y += step
    return y


def plate(S, scene, n, total, tag):
    """everything of a scene that does not move, drawn once"""
    im = S['ground'].copy()
    d = ImageDraw.Draw(im)
    im.paste(S['logo'], (W - 40 - S['logo'].width, 44), S['logo'])
    d.text((56, 52), f'{n} / {total}', font=font('inter', 34, 700), fill=GOLD)
    d.text((54, 92), scene['title'], font=font('anton', 118), fill=WHITE)
    d.text((56, 256), scene.get('sub', ''), font=font('inter', 38, 500), fill=SOFT)
    for x, side, c in ((XL, 'left', QUIET), (XR, 'right', GOLD)):
        d.text((x + 6, TOP - 60), S['spec'][side]['name'], font=font('inter', 42, 800), fill=c)
        d.rectangle([x, TOP - 8, x + PW - 1, TOP - 4], fill=c)
    f = font('inter', 34, 800)
    w = d.textlength(tag, font=f)
    d.text((W - 24 - w, TOP - 54), tag, font=f, fill=WHITE)
    rows(d, TOP + PH + 52, scene.get('rows', []))
    foot(d, S)
    return im


def foot(d, S):
    middle(d, H - 74, S['spec'].get('foot', 'E2A Innovation Lab. Internal test, not for publication.'), font('inter', 28, 500), QUIET)


def picture(folder, f, box=None):
    im = Image.open(pathlib.Path(folder) / f'f{f:05d}.jpg')
    if box is None:
        im.draft('RGB', (PW, PH))
        return im.convert('RGB').resize((PW, PH), Image.LANCZOS)
    cx, cy, w = box
    w = min(w, 1.0)
    x = min(max(cx - w / 2, 0), 1 - w) * im.width
    y = min(max(cy - w / 2, 0), 1 - w) * im.height
    return im.convert('RGB').resize((PW, PH), Image.LANCZOS, box=(x, y, x + w * im.width, y + w * im.height))


def ease(k):
    return k * k * (3 - 2 * k)


def timeline(spec):
    """list of (kind, scene index, source frame, place inside the part 0..1)"""
    T = [('title', None, 0, i / TITLE) for i in range(TITLE)]
    for i, s in enumerate(spec['scenes']):
        a, b = s['range']
        T += [('real', i, f, (f - a) / max(1, b - a - 1)) for f in range(a, b)]
        q = s.get('slow')
        if q:
            a, b = q['range']
            T += [('slow', i, f, (f - a) / max(1, b - a - 1)) for f in range(a, b) for _ in range(q.get('times', 2))]
    if spec.get('table'):
        T += [('table', None, 0, i / TABLE) for i in range(TABLE)]
    return T


def cards(S):
    spec = S['spec']
    a = S['ground'].copy()
    d = ImageDraw.Draw(a)
    big = S['big']
    a.paste(big, ((W - big.width) // 2, 330), big)
    f = font('anton', 250)
    l, r = spec['title']
    gap, ww = 150, d.textlength(l, font=f) + d.textlength(r, font=f)
    x = (W - ww - gap) / 2
    d.text((x, 760), l, font=f, fill=QUIET)
    x += d.textlength(l, font=f)
    d.line([(x + 34, 942), (x + gap - 40, 942)], fill=GOLD, width=10)
    d.polygon([(x + gap - 24, 942), (x + gap - 58, 920), (x + gap - 58, 964)], fill=GOLD)
    d.text((x + gap, 760), r, font=f, fill=WHITE)
    y = 1130
    for line in spec['sub'].split('\n'):
        middle(d, y, line, font('inter', 52, 600), SOFT)
        y += 72
    foot(d, S)
    S['title'] = a
    if spec.get('table'):
        t = spec['table']
        b = S['ground'].copy()
        d = ImageDraw.Draw(b)
        b.paste(S['logo'], (W - 40 - S['logo'].width, 44), S['logo'])
        y = 150
        for line in t['title'].split('\n'):
            d.text((54, y), line, font=font('anton', 118), fill=WHITE)
            y += 146
        y += 30
        d.text((56, y), t.get('sub', ''), font=font('inter', 36, 500), fill=SOFT)
        y = rows(d, y + 100, t['rows'], step=t.get('step', 92))
        f = font('inter', 36, 500)
        for line in t.get('note', '').split('\n'):
            d.text((56, y + 26), line, font=f, fill=SOFT)
            y += 52
        foot(d, S)
        S['table'] = b


def make(spec):
    S = {'spec': spec, 'ground': ground(), 'logo': logo(150), 'big': logo(330), 'plates': {}}
    cards(S)
    return S


def draw(S, item):
    kind, i, f, k = item
    if kind in ('title', 'table'):
        return S[kind]
    spec, scene = S['spec'], S['spec']['scenes'][i]
    if (kind, i) not in S['plates']:
        S['plates'][kind, i] = plate(S, scene, i + 1, len(spec['scenes']), 'REAL SPEED' if kind == 'real' else 'HALF SPEED' if scene['slow'].get('times', 2) == 2 else 'SLOW')
    im = S['plates'][kind, i].copy()
    box = None
    if kind == 'slow':
        a, b = scene['slow']['box']
        box = [p + (q - p) * ease(k) for p, q in zip(a, b)]
    for side, x in (('left', XL), ('right', XR)):
        im.paste(picture(spec[side]['frames'], f, box), (x, TOP))
    return im


def main():
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    P.add_argument('spec'), P.add_argument('out')
    P.add_argument('--stills'), P.add_argument('--sheet')
    P.add_argument('--poster', help='folder: one still per scene (the frame in the middle of the close-up) as JPG')
    a = P.parse_args()
    spec = json.loads(pathlib.Path(a.spec).read_text())
    S, T = make(spec), timeline(spec)
    print(f'{len(T)} frames, {len(T) / FPS:.2f} s')
    if a.stills:
        ims = [draw(S, T[min(int(v), len(T) - 1)]).resize((360, 640), Image.LANCZOS) for v in a.stills.split(',')]
        cols = min(6, len(ims))
        sheet = Image.new('RGB', (cols * 360, -(-len(ims) // cols) * 640))
        for n, im in enumerate(ims):
            sheet.paste(im, (n % cols * 360, n // cols * 640))
        sheet.save(a.sheet or 'sheet.jpg', quality=88)
        return
    if a.poster:
        folder = pathlib.Path(a.poster)
        folder.mkdir(parents=True, exist_ok=True)
        for i, s in enumerate(spec['scenes']):
            slow = [t for t in T if t[0] == 'slow' and t[1] == i] or [t for t in T if t[1] == i]
            draw(S, slow[len(slow) // 2]).save(folder / f'{i + 1:02d}_{s["title"].lower().replace(" ", "_")}.jpg', quality=90)
        draw(S, T[-1]).save(folder / 'table.jpg', quality=90)
        return
    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        silent = pathlib.Path(tmp) / 'v.mp4'
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17',
                              '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-movflags', '+faststart', str(silent)], stdin=subprocess.PIPE)
        last, data = None, b''
        for item in T:
            key = (item[0], item[1], item[2]) if item[0] != 'slow' else item
            if key != last:
                last, data = key, draw(S, item).tobytes()
            p.stdin.write(data)
        p.stdin.close()
        if p.wait():
            sys.exit('ffmpeg failed')
        if spec.get('music'):
            sys.path.insert(0, str(R / 'tools/gev2'))
            from audio_finish import finish
            m, dur, wav = spec['music'], len(T) / FPS, str(pathlib.Path(tmp) / 'a.wav')
            finish({'duration': dur, 'lufs': -14, 'tp': -1.5, 'tracks': [{'src': str(R / m['src']), 'from': m.get('from', 0), 'at': 0, 'fadeIn': 0.03, 'fadeOut': 0.8}]}, wav)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(silent), '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', str(out)], check=True)
        else:
            subprocess.run(['cp', str(silent), str(out)], check=True)
    print(out, f'{out.stat().st_size / 1e6:.1f} MB')


if __name__ == '__main__':
    main()
