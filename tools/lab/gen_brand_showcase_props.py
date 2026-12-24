#!/usr/bin/env python3
"""E2A Lab P10 Brand Engine v2: props for LabBrandShowcase (intro -> LabBrand3D play -> outro) from ONE brand JSON.
Runs gen_brand3d_props.py (same validated play, same LabBrand3D props) and adds the v2 extras.
  python3 -I tools/lab/gen_brand_showcase_props.py <brand.json> <crest staticFile path> <out.json> [--play horns-rp-a-help]
The scoreboard state is FICTIONAL (neutral guest code, invented score); pass --no-score to hide the bug."""
import argparse, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
POINTS = {'horns-rp-a-help': ['Five rolls, Four pops', 'The helper tags the roll', 'Kick it to the pop for three']}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('brand'); ap.add_argument('crest'); ap.add_argument('out')
    ap.add_argument('--play', default='horns-rp-a-help'); ap.add_argument('--no-score', action='store_true')
    ap.add_argument('--score', default='58,55,Q3,252', help='home,away,period,clock_seconds (fictional)')
    a = ap.parse_args()
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'gen_brand3d_props.py'), a.brand, a.crest, a.out, '--play', a.play], check=True)
    p = json.load(open(a.out))
    h, w, per, clk = a.score.split(',')
    p['score'] = None if a.no_score else {'home': int(h), 'away': int(w), 'period': per, 'clock': float(clk)}
    p['points'] = POINTS.get(a.play, ['Read the help', 'Make the extra pass'])
    p['lower'] = {'title': p['title'], 'sub': p['kicker'], 'from': 0.9, 'to': 5.2}
    json.dump(p, open(a.out, 'w'))
    print(a.out, 'showcase props ok')

if __name__ == '__main__':
    main()
