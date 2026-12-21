#!/usr/bin/env python3
"""E2A Lab S2 (format2skin): deterministic fixture for STILLS of the 3D formats (Format2: mind | detail | euro) without 3D renders.

Format2 composites PRE-RENDERED plates (vis3 image sequence + stills). The md5 identity guard (e2a_identity.py --target format2)
and the white-label preview stills must not depend on /tmp plates that come and go, so this module:
  plans(out)                -> {fmt: props} built exactly like build_format2.main (facts -> plan -> probe -> place_labels), no render
  synthetic_plate(path, i)  -> a deterministic placeholder plate (dark floor gradient + court lines, frame-index band), Pillow JPEG
  make_pub(pub, props_by_name, plates=None, extra=())
                            -> a small public dir: fonts (Anton / Inter + the bundled club fonts), the 2026 E2A logo (the E2A look
                               needs it), every plate each props file references (prefixed per props name so several formats share
                               one bundle), optionally REAL plates copied from `plates` {name: pub dir}; returns the rewritten props
The plates are placeholders: they prove the COMPOSITE (titles, subtitles, overlays, cards, board, logo / crest, disclaimer), not the
3D look. Real plates: build_format2.render_plates (or gen_format2_plates.py for the brand3d court / kits).
"""
import copy
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
PUBLIC = os.path.join(REPO, 'template', 'public')
sys.path.insert(0, HERE)
import build_format2 as B  # noqa: E402

FONTS = ['anton.woff2', 'inter.woff2'] + [os.path.join('fonts', 'e2a', f) for f in
                                           ('BarlowCondensed-600.woff2', 'BarlowCondensed-700.woff2', 'BarlowCondensed-800.woff2',
                                            'BarlowSemiCondensed-500.woff2', 'BarlowSemiCondensed-600.woff2', 'BarlowSemiCondensed-700.woff2',
                                            'Archivo-var.woff2', 'ArchivoBlack-400.woff2', 'InterTight-var.woff2')]


def plan_props(fmt, play_id=None):
    play, path = B.load_play(play_id or B.DEFAULT_PLAY[fmt])
    plan = B.build_plan(fmt, play, B.facts(fmt, path))
    B.place_labels(plan, B.probe(plan))
    return B.props_of(plan)


def plans():
    return {f: plan_props(f) for f in ('mind', 'detail', 'euro')}


def synthetic_plate(path, i=0, seq=True):
    """deterministic placeholder plate 1080x1920: warm floor gradient, white court lines, a band whose height encodes the index"""
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (1080, 1920))
    d = ImageDraw.Draw(im)
    for y in range(1920):
        k = y / 1919
        d.line([(0, y), (1079, y)], fill=(int(70 + 110 * k), int(52 + 70 * k), int(36 + 40 * k)))
    d.rectangle([140, 520, 940, 1500], outline=(235, 235, 230), width=6)
    d.rectangle([360, 520, 720, 980], outline=(235, 235, 230), width=6)
    d.ellipse([440, 880, 640, 1080], outline=(235, 235, 230), width=6)
    d.ellipse([500, 560, 580, 600], outline=(230, 120, 60), width=6)
    if seq:
        d.rectangle([0, 1900, int(1080 * (i % 150) / 149), 1919], fill=(120, 120, 120))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, quality=85)
    return path


def _copy(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not os.path.exists(dst):
        shutil.copy(src, dst)


def make_pub(pub, props_by_name, plates=None, extra=()):
    """-> {name: props rewritten to the per-name plate paths}. plates: {name: dir with seq/ + stills/ (real plates)} (optional)."""
    os.makedirs(pub, exist_ok=True)
    for f in FONTS:
        if os.path.exists(os.path.join(PUBLIC, f)):
            _copy(os.path.join(PUBLIC, f), os.path.join(pub, f))
    _copy(os.path.join(PUBLIC, 'brand', 'e2a-logo-2026.png'), os.path.join(pub, 'brand', 'e2a-logo-2026.png'))
    for rel in extra:            # crests etc. (staticFile paths under template/public)
        _copy(os.path.join(PUBLIC, rel), os.path.join(pub, rel))
    out = {}
    proto = os.path.join(pub, '_plate_proto.jpeg')
    if not os.path.exists(proto):
        synthetic_plate(proto, 0, seq=False)
    for name, p in props_by_name.items():
        P = copy.deepcopy(p)
        real = (plates or {}).get(name)
        if P.get('seq'):
            sq = P['seq']
            d = f'{name}/{sq["dir"]}'
            pat = sq.get('pattern', 'f[frame].jpeg')
            for i in range(sq['n']):
                fn = pat.replace('[frame]', f'{i:03d}')
                dst = os.path.join(pub, d, fn)
                if os.path.exists(dst):
                    continue
                src = os.path.join(real, sq['dir'], fn) if real else None
                if src and os.path.exists(src):
                    _copy(src, dst)
                else:
                    synthetic_plate(dst, i)
            sq['dir'] = d
        for k, s in (P.get('stills') or {}).items():
            dst = os.path.join(pub, name, s['src'])
            src = os.path.join(real, s['src']) if real else None
            if src and os.path.exists(src):
                _copy(src, dst)
            elif not os.path.exists(dst):
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                os.link(proto, dst)
            s['src'] = f'{name}/{s["src"]}'
        out[name] = P
    return out


CHROME = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'
LOCK = '/tmp/lab/render.lock'


def stills(props_by_name, frames, out, plates=None, extra=(), keep_bundle=False):
    """render Format2 STILLS (no video): one public dir + one bundle, `frames` = [(name, frame)], under the render lock.
    -> {f'{name}_{frame}': png path}. plates: {name: dir with seq/ + stills/} of real plates (else placeholders)."""
    import subprocess
    os.makedirs(out, exist_ok=True)
    pub = os.path.join(out, '_pub')
    pr = make_pub(pub, props_by_name, plates, extra)
    pdir = os.path.join(out, '_props')
    os.makedirs(pdir, exist_ok=True)
    for n, p in pr.items():
        json.dump(p, open(os.path.join(pdir, n + '.json'), 'w'))
    bdir = os.path.join(out, '_bundle')
    subprocess.run(['npx', 'remotion', 'bundle', 'src/lab/formats2/entry.tsx', '--out-dir', bdir, f'--public-dir={pub}'],
                   cwd=os.path.join(REPO, 'template'), check=True, capture_output=True)
    os.makedirs(os.path.dirname(LOCK), exist_ok=True)
    res = {}
    for name, f in frames:
        png = os.path.join(out, f'{name}_{f}.png')
        r = subprocess.run(['flock', LOCK, 'npx', 'remotion', 'still', bdir, 'Format2', png, f'--frame={f}', f'--props={os.path.join(pdir, name + ".json")}',
                            '--gl=swangle', '--concurrency=2', '--timeout=240000', f'--browser-executable={CHROME}', '--log=error'],
                           cwd=os.path.join(REPO, 'template'), capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(f'still {name}@{f} failed: {r.stderr[-600:]}')
        res[f'{name}_{f}'] = png
    if not keep_bundle:
        shutil.rmtree(bdir, ignore_errors=True)
        shutil.rmtree(pub, ignore_errors=True)
    return res


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    pr = make_pub(os.path.join(a.out, 'pub'), plans())
    for n, p in pr.items():
        json.dump(p, open(os.path.join(a.out, f'{n}.json'), 'w'))
    print('wrote', sorted(pr), '->', a.out)
