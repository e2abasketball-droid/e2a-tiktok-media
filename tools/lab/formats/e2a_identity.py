#!/usr/bin/env python3
"""E2A Lab S2 (formatskin): guard that the E2A look of FormatReel (no `skin` prop) stays PIXEL-IDENTICAL.

  python3 -I tools/lab/formats/e2a_identity.py check            # build the 3 episodes, render the frame list, compare md5
  python3 -I tools/lab/formats/e2a_identity.py record           # (after an INTENDED visual change) rewrite the manifest
  python3 -I tools/lab/formats/e2a_identity.py check --target format2|all   # format2skin: also the 3D formats (Format2 stills)

Builds props with tools/lab/formats/episodes.sh (iq / wr / three) + a text-free wr twin, bundles src/lab/formats/entry.tsx once
and renders FRAMES as PNG stills (flock /tmp/lab/render.lock, swangle), then compares each md5 with e2a_identity.json.
Exit 0 = identical, 1 = a frame changed (paths printed), 2 = could not build / render.
md5 depends on the renderer (this container's chrome-headless-shell 1243 + swangle + bundled fonts): record and check on the same
machine. History: the formatskin port was proven with the pre-skin renderer on 19 frames (see manifest `proof`).
format2skin (2026-12-21): --target format2 renders FRAMES2 of Format2 (mind / detail / euro props from build_format2 + text-free
twins) over DETERMINISTIC placeholder plates (format2_fixture.py: no 3D render, no /tmp plates); manifest key `format2_frames`.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TEMPLATE = os.path.join(REPO, 'template')
MANIFEST = os.path.join(HERE, 'e2a_identity.json')
CHROME = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'
LOCK = '/tmp/lab/render.lock'
# hook, cards + countdown, cards highlight, best read; compare wrong / hold / rewind / right; coverage lower thirds, rewind fx;
# question; clean twin (no text)
FRAMES = [('iq', 30), ('iq', 170), ('iq', 300), ('iq', 480), ('iq', 570), ('wr', 30), ('wr', 140), ('wr', 200), ('wr', 225),
          ('wr', 300), ('wr', 420), ('three', 30), ('three', 130), ('three', 230), ('three', 270), ('three', 300), ('three', 650),
          ('wr_clean', 40), ('wr_clean', 200)]
# Format2 (30 fps): open card, LOOK 1 freeze (title + ring + pass + tag), slow motion, layer still + readout, end card (logo);
# detail: subtitle, rewind, tactical zoom + readout + freeze, GAP tape + red ring, end; euro: cinematic over a still, lower card +
# zone + ring, 2D board + arrow, board + pass, still + distance + readout, end; clean twins (end card background + logo stay)
FRAMES2 = [('mind', 45), ('mind', 170), ('mind', 280), ('mind', 340), ('mind', 520), ('detail', 100), ('detail', 200), ('detail', 270),
           ('detail', 400), ('detail', 560), ('euro', 60), ('euro', 140), ('euro', 300), ('euro', 400), ('euro', 480), ('euro', 560),
           ('detail_clean', 270), ('euro_clean', 300), ('euro_clean', 560)]


def md5(path):
    return hashlib.md5(open(path, 'rb').read()).hexdigest()


def build_props(out):
    r = subprocess.run(['bash', os.path.join(HERE, 'episodes.sh')], env=dict(os.environ, OUT=out), cwd=REPO, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError('episodes.sh failed: ' + r.stdout[-600:] + r.stderr[-600:])
    p = json.load(open(os.path.join(out, 'wr.json')))
    p['clean'] = True
    json.dump(p, open(os.path.join(out, 'wr_clean.json'), 'w'))


def render_frames(pdir, sdir, frames=FRAMES):
    bdir = os.path.join(sdir, '_bundle')
    subprocess.run(['npx', 'remotion', 'bundle', 'src/lab/formats/entry.tsx', '--out-dir', bdir], cwd=TEMPLATE, check=True, capture_output=True)
    os.makedirs(os.path.dirname(LOCK), exist_ok=True)
    out = {}
    for name, f in frames:
        png = os.path.join(sdir, f'{name}_{f}.png')
        r = subprocess.run(['flock', LOCK, 'npx', 'remotion', 'still', bdir, 'FormatReel', png, f'--frame={f}', f'--props={os.path.join(pdir, name + ".json")}',
                            '--gl=swangle', '--concurrency=2', '--timeout=240000', f'--browser-executable={CHROME}', '--log=error'],
                           cwd=TEMPLATE, capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(f'still {name}@{f} failed: {r.stderr[-600:]}')
        out[f'{name}_{f}'] = md5(png)
    shutil.rmtree(bdir, ignore_errors=True)
    return out


def build_props2(out, sdir):
    """Format2 props (+ clean twins) and ONE public dir with placeholder plates; returns the bundle dir"""
    sys.path.insert(0, HERE)
    import format2_fixture as fx
    pr = fx.plans()
    pr.update({f'{k}_clean': dict(pr[k], clean=True) for k in ('detail', 'euro')})
    pr = fx.make_pub(os.path.join(sdir, '_pub2'), pr)
    os.makedirs(out, exist_ok=True)
    for n, p in pr.items():
        json.dump(p, open(os.path.join(out, n + '.json'), 'w'))
    return os.path.join(sdir, '_pub2')


def render_frames2(pdir, sdir, pub, frames=FRAMES2, comp='Format2', entry='src/lab/formats2/entry.tsx'):
    bdir = os.path.join(sdir, '_bundle2')
    subprocess.run(['npx', 'remotion', 'bundle', entry, '--out-dir', bdir, f'--public-dir={pub}'], cwd=TEMPLATE, check=True, capture_output=True)
    os.makedirs(os.path.dirname(LOCK), exist_ok=True)
    out = {}
    for name, f in frames:
        png = os.path.join(sdir, f'f2_{name}_{f}.png')
        r = subprocess.run(['flock', LOCK, 'npx', 'remotion', 'still', bdir, comp, png, f'--frame={f}', f'--props={os.path.join(pdir, name + ".json")}',
                            '--gl=swangle', '--concurrency=2', '--timeout=240000', f'--browser-executable={CHROME}', '--log=error'],
                           cwd=TEMPLATE, capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(f'still {name}@{f} failed: {r.stderr[-600:]}')
        out[f'{name}_{f}'] = md5(png)
    shutil.rmtree(bdir, ignore_errors=True)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('mode', choices=['check', 'record'])
    ap.add_argument('--keep', help='keep the stills in this folder')
    ap.add_argument('--target', choices=['reel', 'format2', 'all'], default='reel', help='reel = FormatReel (default, as before); format2 = Format2')
    a = ap.parse_args(argv)
    tmp = a.keep or tempfile.mkdtemp(prefix='e2a_identity_', dir='/tmp/lab' if os.path.isdir('/tmp/lab') else None)
    os.makedirs(tmp, exist_ok=True)
    got, got2 = {}, {}
    try:
        if a.target in ('reel', 'all'):
            build_props(os.path.join(tmp, 'props'))
            got = render_frames(os.path.join(tmp, 'props'), tmp)
        if a.target in ('format2', 'all'):
            pub = build_props2(os.path.join(tmp, 'props2'), tmp)
            got2 = render_frames2(os.path.join(tmp, 'props2'), tmp, pub)
    except (RuntimeError, subprocess.CalledProcessError) as e:
        print('ERROR', e, file=sys.stderr)
        return 2
    finally:
        if not a.keep:
            shutil.rmtree(tmp, ignore_errors=True)
    man = json.load(open(MANIFEST)) if os.path.exists(MANIFEST) else {}
    if a.mode == 'record':
        man.update({'schema': 'e2a.lab.formats.e2a_identity/v1', 'renderer': 'remotion still, swangle, chrome-headless-shell 1243',
                    'props': 'tools/lab/formats/episodes.sh (+ wr clean twin)'})
        if got:
            man['frames'] = got
        if got2:
            man['format2_props'] = 'format2_fixture.plans() (build_format2 mind/detail/euro + detail/euro clean twins), placeholder plates'
            man['format2_frames'] = got2
        json.dump(man, open(MANIFEST, 'w'), indent=1)
        print(f'recorded {len(got)} FormatReel + {len(got2)} Format2 frames -> {MANIFEST}')
        return 0
    ref, ref2 = man.get('frames', {}), man.get('format2_frames', {})
    bad = [k for k in got if ref.get(k) != got[k]] + ['format2:' + k for k in got2 if ref2.get(k) != got2[k]]
    n = len(got) + len(got2)
    print(json.dumps({'frames': n, 'identical': n - len(bad), 'changed': bad}, indent=1))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
