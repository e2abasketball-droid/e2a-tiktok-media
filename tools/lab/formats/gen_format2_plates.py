#!/usr/bin/env python3
"""E2A Lab S2 (format2skin): render ONLY the 3D plates that some Format2 stills need, optionally WHITE-LABEL (brand3d court + kits).

  python3 -I tools/lab/formats/gen_format2_plates.py <Format2 props.json> --frames 270,480 --out PLATES_DIR \
      [--brand template/src/lab/brands/<ID>.json --crest lab/brands/<ID>_crest.png]

Format2 shows, at comp frame f, one plate: a frame of the pre-rendered image sequence (index from the segment's play-time mapping,
same maths as template/src/lab/formats2/geom.ts segPt / Format2 seqFrame) or a named still, plus a cross-faded layer still on
freeze moments. This tool lists those plates for the requested frames and renders them as ONE gallery (F2PlateGallery,
template/src/lab/formats2/plates_entry.tsx = the vis3 render + optional brand3d: brandDerive kits / theme / court look, club crest at
centre court, vis3 floor-layer tokens in the club accent) under the render lock, concurrency 2. Output PLATES_DIR/seq/fNNN.jpeg +
PLATES_DIR/stills/<name>.jpeg = the layout format2_fixture.make_pub(plates=...) and build_format2's public dir expect.
Slow-motion segments repeat / echo neighbouring sequence frames: frames inside them are refused (pick another frame).
No video render: stills only (cost ~ 1 gallery frame per plate).
"""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TEMPLATE = os.path.join(REPO, 'template')
CHROME = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'
LOCK = '/tmp/lab/render.lock'
FPS = 30
BUNDLE = '/tmp/lab/format2skin/bundle_plates'


def seg_at(props, t):
    return next((s for s in props['segs'] if s['t0'] <= t < s['t1']), props['segs'][-1])


def seg_pt(s, t):
    """geom.ts segPt (slow segments are refused by plates_for, so only the linear / frozen mapping is needed here)"""
    if s['t1'] <= s['t0'] or s['pt1'] == s['pt0']:
        return s['pt0']
    return s['pt0'] + (t - s['t0']) / (s['t1'] - s['t0']) * (s['pt1'] - s['pt0'])


def seq_index(seq, pt):
    return max(0, min(seq["n"] - 1, int(math.floor((pt - seq["t0"]) * FPS + 0.5))))


def _fade(t, a, b, k):
    return max(0.0, min(1.0, (t - a) / k, (b - t) / k))


def plates_for(props, frame):
    """-> list of plate keys for comp frame `frame`: ('seq', index) | ('still', name). ValueError inside a slow-motion segment."""
    t = frame / FPS
    s = seg_at(props, t)
    if s.get('slow'):
        raise ValueError(f'frame {frame} (t {t:.2f} s) is in a slow-motion segment: it shows repeated / echo frames, pick another frame')
    out = []
    if s['plate'] == 'seq':
        out.append(('seq', seq_index(props['seq'], seg_pt(s, t))))
    elif s['plate'] == 'still':
        out.append(('still', s['still']))
    if s.get('layerStill') and _fade(t, s.get('layerIn', s['t0']), s.get('layerOut', s['t1']), 0.3) > 0:
        out.append(('still', s['layerStill']))
    return out


def jobs_for(props, keys):
    play = props['play']
    jobs, dst = [], []
    for kind, v in keys:
        if kind == 'seq':
            sq = props['seq']
            pt = sq['t0'] + v / FPS
            jobs.append({'playId': play['id'], 't0': pt, 't1': pt, 'rate': 0, 'cams': sq['cams'], 'layers': []})
            dst.append(os.path.join(sq['dir'].split('/')[-1], (sq.get('pattern') or 'f[frame].jpeg').replace('[frame]', f'{v:03d}')))
        else:
            st = props['stills'][v]
            j = {'playId': play['id'], 't0': st['pt'], 't1': st['pt'], 'rate': 0, 'cams': st['cams'], 'layers': st.get('layers', [])}
            if st.get('variant'):
                j['variant'] = st['variant']
            jobs.append(j)
            dst.append(st['src'].split('/', 1)[1] if st['src'].count('/') > 1 else st['src'])
    return jobs, dst


def bundle(out=BUNDLE):
    if not os.path.exists(os.path.join(out, 'index.html')):
        subprocess.run(['npx', 'remotion', 'bundle', 'src/lab/formats2/plates_entry.tsx', '--out-dir', out], cwd=TEMPLATE, check=True, capture_output=True)
    return out


def render(props, frames, out, brand=None, crest=None, bdir=BUNDLE):
    """-> {'plates': [...], 'seconds': render time, 'dir': out}"""
    import time
    keys = []
    for f in frames:
        for k in plates_for(props, f):
            if k not in keys:
                keys.append(k)
    jobs, dst = jobs_for(props, keys)
    todo = [(j, d) for j, d in zip(jobs, dst) if not os.path.exists(os.path.join(out, d))]
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    if todo:
        gp = os.path.join(out, '_gallery.json')
        g = {'plays': {props['play']['id']: props['play']}, 'jobs': [j for j, _ in todo]}
        if brand:
            g['brand3d'] = {'brand': brand, 'crest': crest}
        json.dump(g, open(gp, 'w'))
        gd = os.path.join(out, '_gallery')
        os.makedirs(os.path.dirname(LOCK), exist_ok=True)
        r = subprocess.run(['flock', LOCK, 'npx', 'remotion', 'render', bundle(bdir), 'F2PlateGallery', gd, f'--props={gp}', '--sequence',
                            '--image-format=jpeg', '--jpeg-quality=90', '--image-sequence-pattern=g[frame].[ext]', '--gl=swangle',
                            '--concurrency=2', '--timeout=240000', f'--browser-executable={CHROME}', '--log=error'],
                           cwd=TEMPLATE, capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError('plate gallery failed: ' + r.stderr[-800:])
        files = sorted(f for f in os.listdir(gd) if f.endswith('.jpeg'))
        for (j, d), f in zip(todo, files):
            os.makedirs(os.path.dirname(os.path.join(out, d)), exist_ok=True)
            shutil.move(os.path.join(gd, f), os.path.join(out, d))
        shutil.rmtree(gd, ignore_errors=True)
    return {'plates': dst, 'rendered': len(todo), 'seconds': round(time.time() - t0, 1), 'dir': out, 'brand3d': bool(brand)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('props'); ap.add_argument('--frames', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--brand'); ap.add_argument('--crest')
    a = ap.parse_args(argv)
    props = json.load(open(a.props))
    brand = json.load(open(a.brand)) if a.brand else None
    if brand and not brand.get('is_demo', True):
        print('ERROR: FICTIONAL demo brands only (is_demo true)', file=sys.stderr)
        return 2
    crest = a.crest or (f"lab/brands/{brand['client_id']}_crest.png" if brand else None)
    try:
        rep = render(props, [int(x) for x in a.frames.split(',')], a.out, brand, crest)
    except ValueError as e:
        print('ERROR', e, file=sys.stderr)
        return 2
    print(json.dumps(rep, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
