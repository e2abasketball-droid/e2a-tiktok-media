#!/usr/bin/env python3
"""E2A Graphics Engine V2: one command for the whole quality control of a shot or an edit.

  python3 tools/gev2/qc/run.py --spec <spec.json | edit.json> [--video x.mp4] [--out dir] [--only camera,graphics] [--all]

bodies    feet that slide, sink or float, joint limits, jumps, bodies through each other
ball      physics, hands, travel, dribble (tools/gev2/ball/validate.py)
tactics   movement, legal screens, spacing, events that are true (tools/gev2/tactics)
basketball  the game: possession, ball carried, lines of the court, foot on the three-point line, impossible passes, helpers and close-outs, rings that shake
camera    essential players, ball, references, cuts, movement (src/gev2/cam/check.ts)
graphics  two overlays at most, reading time, safe area, words on each other, red only for an error
picture   needs --video: black, blank, repeated frames, flashes, flicker, clipped, crushed, ball contrast, size on a phone

Writes <out>/qc.json, <out>/qc.md and <out>/qc.jpg (the moments of the findings) and prints the table. Exit code 1 when something FAILs, 2 when a judge could not run.
A PASS is NOT an approval for publishing: people look at the picture and the owner decides."""
import argparse
import json
import os
import sys
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evidence  # noqa: E402
import judge_basketball21  # noqa: E402
import judge_bodies  # noqa: E402
import judge_camera  # noqa: E402
import judge_game  # noqa: E402
import judge_graphics  # noqa: E402
import judge_picture  # noqa: E402
from piece import Piece, find  # noqa: E402

NOTE = 'A PASS here is NOT an approval for publishing. It only says that no judge found a fault it knows; people look at the picture and the owner decides.'
JUDGES = {'bodies': judge_bodies.judge, 'ball': judge_game.ball, 'tactics': judge_game.tactics, 'basketball': judge_basketball21.judge, 'camera': judge_camera.judge, 'graphics': judge_graphics.judge}
ORDER = {'FAIL': 0, 'WARN': 1, 'INFO': 2}


def verdict(F):
    L = {f['level'] for f in F}
    return 'FAIL' if 'FAIL' in L else 'WARN' if 'WARN' in L else 'PASS'


def run(spec, video=None, only=None, piece=None):
    p, F, info, secs, broken = piece or Piece(spec), [], {}, {}, []
    J = dict(JUDGES)
    if video:
        J['picture'] = lambda q: judge_picture.judge(q, video)
    for name, j in J.items():
        if only and name not in only:
            continue
        t = time.time()
        try:
            f, info[name] = j(p)
        except Exception as e:                                    # a judge that breaks is not a PASS
            f, info[name] = [find(name, 'WARN', 'not judged', f'{type(e).__name__}: {str(e)[:300]}')], {'trace': traceback.format_exc()[-1500:]}
            broken.append(name)
        F += f
        secs[name] = round(time.time() - t, 2)
    F.sort(key=lambda f: (ORDER[f['level']], f.get('t', 1e9), f['cat']))
    return {'schema': 'e2a.gev2.qc/v1', 'note': NOTE, 'spec': os.path.abspath(spec), 'video': video and os.path.abspath(video), 'seconds': round(p.seconds, 3), 'shots': len(p.shots), 'plays': sorted({s.id for s in p.shots}),
            'verdict': verdict(F), 'judges': {k: {'verdict': verdict([f for f in F if f['cat'] == k]), **{lv: sum(f['cat'] == k and f['level'] == lv for f in F) for lv in ORDER}, 'seconds': secs[k]} for k in secs},
            'not_run': [k for k in ('bodies', 'ball', 'tactics', 'basketball', 'camera', 'graphics', 'picture') if k not in secs], 'broken': broken, 'findings': F, 'measured': info}


def table(r, most=30):
    """short Markdown"""
    cell = lambda s: str(s).replace('|', '/').replace('\n', ' ')              # noqa: E731
    L = [f"# QC {os.path.basename(r['spec'])}: {r['verdict']}", '', f"{r['shots']} shot{'s' if r['shots'] != 1 else ''}, {r['seconds']:.1f} s, {', '.join(r['plays'])}" + (f", video {os.path.basename(r['video'])}" if r['video'] else ''), '',
         f"> {r['note']}", '', '| judge | verdict | FAIL | WARN |', '|---|---|---|---|']
    L += [f"| {k} | {v['verdict']} | {v['FAIL']} | {v['WARN']} |" for k, v in r['judges'].items()]
    L += [f'| {k} | not run | | |' for k in r['not_run']]
    F = [f for f in r['findings'] if f['level'] != 'INFO']
    if F:
        L += ['', '| | time | shot | play | judge | what | reason |', '|---|---|---|---|---|---|---|']
        L += [f"| {f['level']} | {'%.2f s' % f['t'] if 't' in f else ''} | {f.get('shot', '')} | {'%.2f' % f['play_t'] if 'play_t' in f else ''} | {f['cat']} | {f['code']} | {cell(f['text'])} |" for f in F[:most]]
        if len(F) > most:
            L += ['', f'{len(F) - most} more in qc.json']
    return '\n'.join(L) + '\n'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--spec', required=True)
    ap.add_argument('--video')
    ap.add_argument('--out', help='folder for qc.json and qc.md')
    ap.add_argument('--only', help='judges, separated by commas')
    ap.add_argument('--all', action='store_true', help='print every finding')
    a = ap.parse_args()
    p = Piece(a.spec)
    r = run(a.spec, a.video, a.only.split(',') if a.only else None, p)
    md = table(r, 10 ** 6 if a.all else 30)
    if a.out:
        os.makedirs(a.out, exist_ok=True)
        json.dump(r, open(os.path.join(a.out, 'qc.json'), 'w'), indent=1)
        open(os.path.join(a.out, 'qc.md'), 'w').write(table(r, 10 ** 6))
        try:
            evidence.sheet(p, r['findings'], os.path.join(a.out, 'qc.jpg'), a.video)
        except Exception as e:                                    # the pictures are a help, the verdict stands without them
            print(f'no qc.jpg: {type(e).__name__}: {str(e)[:200]}')
    print(md)
    print(f"{r['verdict']}. {NOTE}")
    sys.exit(1 if r['verdict'] == 'FAIL' else 2 if r['broken'] else 0)


if __name__ == '__main__':
    main()
