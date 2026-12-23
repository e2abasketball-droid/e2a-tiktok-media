"""E2A Graphics Engine V2 / Cycles: the same frame rendered by the three.js engine, for comparisons.
  python3 gl.py <spec.json> <out.jpg> [tier PRODUCTION | CINEMATIC_GL | DEVELOPMENT] [frame] [scale]        bundle: $SERVE (scripts/gev2-bundle.sh)"""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))


def spec_of(path):
    s = json.load(open(path))
    if isinstance(s.get('play'), str) and '/' not in s['play']:
        s['play'] = json.load(open(os.path.join(ROOT, 'template/tactical/plays', s['play'] + '.json')))
    return s


def gl(spec, out, tier='PRODUCTION', frame=0, scale=1.0):
    s = {**spec_of(spec), 'tier': tier}
    with tempfile.TemporaryDirectory() as d:
        json.dump({'serveUrl': os.environ.get('SERVE', '/tmp/gev2/bundle/v2'), 'comp': 'Gev2Still', 'scale': scale, 'jobs': [{'props': {'spec': s}, 'frame': frame, 'out': os.path.abspath(out)}]}, open(f'{d}/j.json', 'w'))
        r = subprocess.run([os.path.join(ROOT, 'tools/gev2/lock.sh'), 'nice', '-n', '10', 'node', 'scripts/gev2-stills.mjs', f'{d}/j.json', f'{d}/t.json'], cwd=os.path.join(ROOT, 'template'), capture_output=True, text=True)
        if not os.path.exists(f'{d}/t.json'):
            raise SystemExit(r.stdout + r.stderr)
        return json.load(open(f'{d}/t.json'))[0]


if __name__ == '__main__':
    a = sys.argv[1:]
    print(gl(a[0], a[1], a[2] if len(a) > 2 else 'PRODUCTION', int(a[3]) if len(a) > 3 else 0, float(a[4]) if len(a) > 4 else 1.0))
