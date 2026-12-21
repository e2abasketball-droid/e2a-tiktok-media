#!/usr/bin/env python3
"""E2A Innovation Lab S2 (formatsfix): one COVER per Lab format, on a CLEAN frame (no video titles / subtitles / labels / logo
underneath the cover title, so the cover logo never sits on a caption).

Clean frame sources:
  FormatReel (iq / wrongright / three): the props with `clean: true` rendered as a Remotion still (text-free twin)
  Format2 (mind / detail / euro):        a frame of the CLEAN twin mp4 that build_format2.py --render already writes
Then the existing cover tooling: FactoryCover (template/src/lab/factory/entry.tsx: Anton auto-fit, IG reel + 4:5 / 3:4 grid safe
areas, 2026 logo) + run_production.cover_guides (safe-area QC sheet).

  python3 -I tools/lab/formats/make_format_covers.py --spec covers.json --out DIR
  spec: [{"name": "iq", "title": "...", "kicker": "...", "sub": "...", "t": 5.0, "props": "iq.json"}               (FormatReel)
         {"name": "mind", "title": "...", "t": 6.0, "clean_mp4": ".../X_CLEAN.mp4"}]                              (Format2)
All stills run under /tmp/lab/render.lock with --concurrency=2.
"""
import argparse
import base64
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(LAB))
TEMPLATE = os.path.join(REPO, 'template')
CHROME = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'
LOCK = '/tmp/lab/render.lock'


def still(entry, comp, out, props_path, frame=0):
    os.makedirs(os.path.dirname(LOCK), exist_ok=True)
    cmd = ['flock', LOCK, 'npx', 'remotion', 'still', entry, comp, out, f'--props={props_path}', f'--frame={frame}', '--gl=swangle',
           '--concurrency=2', '--timeout=240000', f'--browser-executable={CHROME}', '--log=error']
    return subprocess.run(cmd, cwd=TEMPLATE).returncode


def jpeg_uri(img_path):
    with tempfile.TemporaryDirectory() as td:
        jp = os.path.join(td, 'f.jpg')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', img_path, '-q:v', '3', jp], check=True)
        return 'data:image/jpeg;base64,' + base64.b64encode(open(jp, 'rb').read()).decode()


def clean_props(props):
    """FormatReel text-free twin: titles, captions, cards, countdown, lower thirds, labels and logo are not drawn"""
    p = dict(props)
    p['clean'] = True
    return p


def clean_frame(item, out_dir):
    """-> path of a 1080x1920 clean frame"""
    png = os.path.join(out_dir, f"{item['name']}_clean_frame.png")
    if item.get('clean_mp4'):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(item['t']), '-i', item['clean_mp4'], '-frames:v', '1', png], check=True)
        return png
    props = json.load(open(item['props']))
    pp = os.path.join(out_dir, f"{item['name']}_clean.props.json")
    json.dump(clean_props(props), open(pp, 'w'))
    rc = still('src/lab/formats/entry.tsx', 'FormatReel', png, pp, frame=int(round(item['t'] * props.get('fps', 30))))
    if rc:
        raise SystemExit(f"clean still failed for {item['name']} (rc {rc})")
    return png


def cover(item, out_dir):
    bg = clean_frame(item, out_dir)
    props = {'title': item['title'], 'kicker': item.get('kicker', 'E2A BASKETBALL IQ'), 'sub': item.get('sub', ''), 'bg': jpeg_uri(bg)}
    pp = os.path.join(out_dir, f"{item['name']}_cover.props.json")
    json.dump(props, open(pp, 'w'))
    png = os.path.join(out_dir, f"{item['name']}_cover.png")
    if still('src/lab/factory/entry.tsx', 'FactoryCover', png, pp):
        raise SystemExit(f"FactoryCover failed for {item['name']}")
    jpg = os.path.join(out_dir, f"{item['name']}_cover.jpg")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', png, '-q:v', '3', jpg], check=True)
    sys.path.insert(0, os.path.join(LAB, 'factory'))
    from run_production import cover_guides  # noqa: E402  (safe-area QC sheet: reel UI, 4:5, 3:4)
    guides = os.path.join(out_dir, f"{item['name']}_cover_safe_areas.jpg")
    cover_guides(png, guides)
    os.remove(png)
    return {'name': item['name'], 'cover': jpg, 'safe_areas': guides, 'clean_frame': bg}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--spec', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--only', help='comma list of names')
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    items = json.load(open(a.spec))
    if a.only:
        items = [i for i in items if i['name'] in a.only.split(',')]
    res = [cover(i, a.out) for i in items]
    print(json.dumps(res, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
