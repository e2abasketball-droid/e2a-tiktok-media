#!/usr/bin/env python3
"""E2A Lab S2 (formatskin): guard that the E2A look of FormatReel (no `skin` prop) stays PIXEL-IDENTICAL.

  python3 -I tools/lab/formats/e2a_identity.py check            # build the 3 episodes, render the frame list, compare md5
  python3 -I tools/lab/formats/e2a_identity.py record           # (after an INTENDED visual change) rewrite the manifest

Builds props with tools/lab/formats/episodes.sh (iq / wr / three) + a text-free wr twin, bundles src/lab/formats/entry.tsx once
and renders FRAMES as PNG stills (flock /tmp/lab/render.lock, swangle), then compares each md5 with e2a_identity.json.
Exit 0 = identical, 1 = a frame changed (paths printed), 2 = could not build / render.
md5 depends on the renderer (this container's chrome-headless-shell 1243 + swangle + bundled fonts): record and check on the same
machine. History: the formatskin port was proven with the pre-skin renderer on 19 frames (see manifest `proof`).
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


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('mode', choices=['check', 'record'])
    ap.add_argument('--keep', help='keep the stills in this folder')
    a = ap.parse_args(argv)
    tmp = a.keep or tempfile.mkdtemp(prefix='e2a_identity_', dir='/tmp/lab' if os.path.isdir('/tmp/lab') else None)
    os.makedirs(tmp, exist_ok=True)
    try:
        build_props(os.path.join(tmp, 'props'))
        got = render_frames(os.path.join(tmp, 'props'), tmp)
    except (RuntimeError, subprocess.CalledProcessError) as e:
        print('ERROR', e, file=sys.stderr)
        return 2
    finally:
        if not a.keep:
            shutil.rmtree(tmp, ignore_errors=True)
    man = json.load(open(MANIFEST)) if os.path.exists(MANIFEST) else {}
    if a.mode == 'record':
        man.update({'schema': 'e2a.lab.formats.e2a_identity/v1', 'renderer': 'remotion still, swangle, chrome-headless-shell 1243',
                    'props': 'tools/lab/formats/episodes.sh (+ wr clean twin)', 'frames': got})
        json.dump(man, open(MANIFEST, 'w'), indent=1)
        print(f'recorded {len(got)} frames -> {MANIFEST}')
        return 0
    ref = man.get('frames', {})
    bad = [k for k in got if ref.get(k) != got[k]]
    print(json.dumps({'frames': len(got), 'identical': len(got) - len(bad), 'changed': bad}, indent=1))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
