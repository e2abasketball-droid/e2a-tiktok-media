#!/usr/bin/env python3
"""E2A Lab S2 studio3 (6.1): render the key stills of N club identities applied to the SAME source and build a side-by-side
sheet (Pillow). Stills go through the shared render lock; 3D costs one still per identity (the play frame).
  python3 -I tools/lab/studio/identity_sheet.py DIR1 DIR2 DIR3 --out sheet.jpg [--bundle /tmp/b] [--skip-render]
Each DIR is a club_identity.py output (props.json + identity.json). Frames: intro, transition, play, end screen."""
import argparse
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TEMPLATE = os.path.join(REPO, 'template')
CHROME = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'
LOCK = '/tmp/lab/render.lock'


def frames_for(props):
    iF = props.get('introFrames', 75)
    words = props['episode']['words']
    pF = int(-(-(words[-1]['end'] + props['episode'].get('tail', 0)) * 30 // 1))
    tr = props['identity']['transition']['frames']
    return {'intro': max(1, iF - 25), 'transition': iF - 1, 'play': iF + min(pF - 1, 100), 'end': iF + pF + 60}


def bundle(out_dir):
    if not os.path.exists(os.path.join(out_dir, 'index.html')):
        subprocess.run(['npx', 'remotion', 'bundle', 'src/lab/studio/entry.tsx', '--out-dir', out_dir], cwd=TEMPLATE, check=True,
                       capture_output=True)
    return out_dir


def still(bdir, props_path, frame, out_png):
    os.makedirs(os.path.dirname(LOCK), exist_ok=True)
    cmd = ['flock', LOCK, 'npx', 'remotion', 'still', bdir, 'LabClubIdentity', out_png, f'--props={props_path}', f'--frame={frame}',
           '--gl=swangle', '--timeout=240000', f'--browser-executable={CHROME}']
    r = subprocess.run(cmd, cwd=TEMPLATE, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-500:])


def font(size, bold=True):
    f = ImageFont.truetype(os.path.join(TEMPLATE, 'public', 'inter.woff2'), size)
    try:
        f.set_variation_by_name('Bold' if bold else 'Regular')
    except Exception:
        pass
    return f


ROWS = ['intro', 'transition', 'play', 'end']


def sheet(dirs, out, rows=None, title='Club Identity Generator · same play, three visual languages'):
    rows = rows or ROWS
    tw, th = 300, 533
    pad, head, rowlab, foot = 24, 230, 120, 70
    W = rowlab + len(dirs) * (tw + pad) + pad
    H = head + len(rows) * (th + pad) + foot
    im = Image.new('RGB', (W, H), '#F6F5F2')
    d = ImageDraw.Draw(im)
    d.text((pad, 18), title, font=font(30), fill='#17191D')
    for j, dd in enumerate(dirs):
        I = json.load(open(os.path.join(dd, 'identity.json')))
        x = rowlab + pad + j * (tw + pad)
        d.text((x, 66), (I['name'] + ('' if I.get('is_demo', True) else ' (standard)'))[:26], font=font(19), fill='#17191D')
        k = I['kits']
        lines = [f"{I['layout']} · {I['transition']['style']} · {I['scoreboard']}", f"{I['fonts']['display']} / {I['fonts']['body']}",
                 f"floor {I['court']['floor']} · kit {I['kit_style']}", f"QC {I['status']}"]
        for i, t in enumerate(lines):
            d.text((x, 92 + i * 22), t, font=font(15, False), fill='#5E636B')
        sw = [('home', k['O']['jersey']), ('shorts', k['O']['shorts']), ('trim', k['O']['trim']), ('guest', k['X']['jersey']), ('ring', I['graphics']['overlay_accent'])]
        for i, (lab, c) in enumerate(sw):
            d.rectangle([x + i * 58, 186, x + i * 58 + 50, 210], fill=c, outline='#999999')
            d.text((x + i * 58, 212), lab, font=font(11, False), fill='#5E636B')
        for r, row in enumerate(rows):
            y = head + r * (th + pad) + 20
            p = os.path.join(dd, f'{row}.png')
            if os.path.exists(p):
                im.paste(Image.open(p).convert('RGB').resize((tw, th), Image.LANCZOS), (x, y))
            else:
                d.rectangle([x, y, x + tw, y + th], outline='#999999')
    for r, row in enumerate(rows):
        d.text((pad, head + r * (th + pad) + 20 + th // 2), row, font=font(18), fill='#17191D')
    d.text((pad, H - 50), 'Client identities shown are FICTIONAL concept demos (not real clubs, academies, federations or brands). '
                          'Lab prototype, not an offer.', font=font(15, False), fill='#5E636B')
    im.save(out, quality=88)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument('dirs', nargs='+'); ap.add_argument('--out', required=True)
    ap.add_argument('--bundle', default='/tmp/lab/studio3/bundle'); ap.add_argument('--skip-render', action='store_true')
    ap.add_argument('--rows', default=','.join(ROWS))
    a = ap.parse_args(argv)
    if not a.skip_render:
        b = bundle(a.bundle)
        for dd in a.dirs:
            P = json.load(open(os.path.join(dd, 'props.json')))
            for row, fr in frames_for(P).items():
                if row in a.rows.split(','):
                    still(b, os.path.join(os.path.abspath(dd), 'props.json'), fr, os.path.join(os.path.abspath(dd), f'{row}.png'))
                    print(dd, row, fr, 'ok', flush=True)
    print(sheet(a.dirs, a.out, [r for r in ROWS if r in a.rows.split(',')] if a.skip_render else None))
    return 0


if __name__ == '__main__':
    sys.exit(main())
