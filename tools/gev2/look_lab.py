#!/usr/bin/env python3
"""GEV2 look lab: the SAME frame of a finished film under many lights, grades or floors. One world, one browser page, one picture per take: bodies,
camera and moment cannot differ, so a number that changes belongs to the take. Numbers: tools/gev2/legibility.py frame <picture> --mask <mask>.
  python3 tools/gev2/look_lab.py <edit.json> <shot> <frame in the shot> <takes.json> <folder> --serve <bundle> [--style socialV21] [--bare] [--px 0.5]
takes.json   [["name", {"light": "tacticalV21" or {...}, "grade": ..., "court": {...}}], ...]   an empty {} is the style as it is
A take that changes the light compiles the materials again (about 8 s of the lock on this machine); a floor or a grade costs one frame."""
import argparse
import json
import os
import pathlib
import subprocess
import sys

R = pathlib.Path(__file__).resolve().parents[2]
EXTRAS = ('fx', 'floor', 'labels', 'calm')      # graphics of the film that would change the picture under the light


def spec(edit, shot, frame, takes, style=None, bare=False, fps=30):
    """the shot of the film with one frame per take"""
    s = json.loads(json.dumps(edit['shots'][shot]))
    for k in ('cut', 'judge', *(EXTRAS if bare else ())): s.pop(k, None)
    if style: s['style'] = style
    s.update({'takes': {'at': frame / fps, 'list': [t for _, t in takes]}, 'duration': len(takes) / fps, 'id': 'look-lab'})
    return s


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('edit'); p.add_argument('shot', type=int); p.add_argument('frame', type=int); p.add_argument('takes'); p.add_argument('out')
    p.add_argument('--serve', required=True); p.add_argument('--style'); p.add_argument('--bare', action='store_true', help='without the graphics of the film')
    p.add_argument('--px', type=float, default=0.5); p.add_argument('--tier', default='PRODUCTION')
    a = p.parse_args()
    takes = json.load(open(a.takes)); out = pathlib.Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    s = {**spec(json.load(open(a.edit)), a.shot, a.frame, takes, a.style, a.bare), 'tier': a.tier}
    pick = {str(i): str(out / f'{n}.jpg') for i, (n, _) in enumerate(takes)}
    job = out / f'job{os.getpid()}.json'
    job.write_text(json.dumps({'serveUrl': a.serve, 'props': {'format': 'reel', 'fps': 30, 'tier': a.tier, 'cuts': [], 'layers': [], 'shots': [s], 'px': a.px},
                               'dir': str(out), 'ext': 'jpg', 'frames': 'jpeg', 'scale': 1, 'budget': 600, 'pick': pick}))
    r = subprocess.run([str(R / 'tools/gev2/lock.sh'), 'node', 'scripts/gev2-export.mjs', '--worker', str(job)], cwd=R / 'template')
    job.unlink()
    missing = [n for n, _ in takes if not (out / f'{n}.jpg').exists()]
    if r.returncode or missing: sys.exit(f'not rendered: {missing}')
    print('\n'.join(pick.values()))


if __name__ == '__main__':
    main()
