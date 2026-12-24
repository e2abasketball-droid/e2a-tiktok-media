#!/usr/bin/env python3
"""E2A Graphics Engine V2 - blind jury: nobody who gives marks knows whose picture it is.

    python3 tools/gev2/jury.py deal  --out DIR --key KEY.json --clip original=a.mp4 --clip signature=b.mp4 ... [--pairs CELLS] [--jurors 3]
    python3 tools/gev2/jury.py score --out DIR --key KEY.json [--also "performance:10=original:6,signature:5.5" ...] [--json out.json]
    ... deal --brief docs/graphics-engine-v2/kit/jurado-v21.md --weights motion:25,graphics:20,ball:15,clarity:15,light:10     other instructions, other criteria (kept in the key)

deal   one folder per juror (juror1, juror2 ...) with A.mp4, B.mp4 ... in an order of its own: picture only, the same encoder settings, no metadata.
       --pairs takes the cells of `compare.py stills` (old-<name>-*.jpg and new-<name>-*.jpg): pairs/01_left.jpg, 01_right.jpg ..., sides and order at
       random. The instructions (docs/graphics-engine-v2/kit/jurado.md) go to DIR/BRIEF.md. The key stays OUTSIDE of DIR; nobody opens it before the marks are in.
score  reads juror*/marks.json (format in the instructions), takes the letters off and prints tables: marks, details, pairs, order, matrix with weights.
A juror is a person or an agent that built nothing. Say in the report which of the two it was."""
import argparse
import glob
import json
import os
import pathlib
import random
import shutil
import statistics
import subprocess
import sys

BRIEF = pathlib.Path(__file__).resolve().parents[2] / 'docs/graphics-engine-v2/kit/jurado.md'
WEIGHTS = {'visual': 20, 'motion': 20, 'clarity': 20, 'physics': 15, 'identity': 10}      # of the brief of the owner; performance 10 and reuse 5 are measured
DETAILS = ('anatomy', 'materials', 'light', 'court', 'motion', 'ball', 'screens', 'defence', 'understanding', 'composition', 'type', 'effects', 'camera', 'one style')


def anonymous(src, dst):
    """picture only, the same settings for everybody, nothing that names the program that made it"""
    subprocess.run(['nice', '-n', '19', 'ffmpeg', '-y', '-v', 'error', '-threads', '1', '-i', str(src), '-an', '-map_metadata', '-1', '-fflags', '+bitexact', '-c:v', 'libx264',
                    '-threads', '1', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', str(dst)], check=True)


def deal(a):
    out, key = pathlib.Path(a.out), pathlib.Path(a.key).resolve()
    if out.resolve() in key.parents:
        sys.exit('the key has to stay outside of the folder of the jurors')
    clips = dict(c.split('=', 1) for c in a.clip)
    work = key.parent / 'jury_clips'
    work.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    for name, src in clips.items():
        copy = work / f'{name}.mp4'
        if not copy.exists() or copy.stat().st_mtime < os.path.getmtime(src):
            anonymous(src, copy)
    cells = {}
    if a.pairs:
        from PIL import Image
        newest = lambda side, n: max(glob.glob(f'{glob.escape(a.pairs)}/{side}-{n}-*.jpg'), key=os.path.getmtime, default=None)     # noqa: E731
        names = a.cells.split(',') if a.cells else sorted({pathlib.Path(f).name[4:].rsplit('-', 1)[0] for f in glob.glob(f'{glob.escape(a.pairs)}/old-*.jpg')})
        cells = {n: (newest('old', n), newest('new', n)) for n in names}
        cells = {n: c for n, c in cells.items() if all(c)}
    R, K = random.SystemRandom(), {'clips': {}, 'pairs': {}}
    for j in range(1, a.jurors + 1):
        d, order = out / f'juror{j}', list(clips)
        d.mkdir(exist_ok=True)
        R.shuffle(order)
        K['clips'][str(j)] = dict(zip('ABCDEFGH', order))
        for letter, name in K['clips'][str(j)].items():
            shutil.copyfile(work / f'{name}.mp4', d / f'{letter}.mp4')
        K['pairs'][str(j)] = {}
        names = list(cells)
        R.shuffle(names)
        for i, n in enumerate(names, 1):
            sides = [('old', cells[n][0]), ('new', cells[n][1])]
            R.shuffle(sides)
            (d / 'pairs').mkdir(exist_ok=True)
            for where, (_, f) in zip(('left', 'right'), sides):
                Image.open(f).convert('RGB').save(d / 'pairs' / f'{i:02d}_{where}.jpg', quality=93)
            K['pairs'][str(j)][f'{i:02d}'] = {'cell': n, 'left': sides[0][0], 'right': sides[1][0]}
    if a.weights:
        K['weights'] = {c: float(w) for c, w in (x.split(':') for x in a.weights.split(','))}
    brief = pathlib.Path(a.brief) if a.brief else BRIEF
    if brief.exists():
        shutil.copyfile(brief, out / 'BRIEF.md')
    key.write_text(json.dumps(K, indent=1))
    print(f'{a.jurors} jurors, {len(clips)} clips, {len(cells)} pairs in {out}; key in {key}')


def collect(out, key):
    """{system: {criterion: [marks], 'details': [[marks] x 14], 'best' 'worst' 'errors' 'why': [...]}}, pairs, orders"""
    K, S, P, O = json.loads(pathlib.Path(key).read_text()), {}, [], []
    W = K.get('weights') or WEIGHTS
    for f in sorted(pathlib.Path(out).glob('juror*/marks.json')):
        j, M = f.parent.name[5:], json.loads(f.read_text())
        for letter, name in K['clips'][j].items():
            s = S.setdefault(name, {**{c: [] for c in W}, 'details': [[] for _ in DETAILS], 'why': [], 'best': [], 'worst': [], 'errors': []})
            m = M[letter]
            for c in W:
                s[c].append(float(m[c]))
            for i, v in enumerate((m.get('details') or [])[:len(DETAILS)]):
                if v is not None:
                    s['details'][i].append(float(v))
            s['why'].append(m['why'])
            s['best'].append(m.get('best'))
            s['worst'].append(m.get('worst'))
            s['errors'].append(m.get('errors', []))
        for n, p in K['pairs'][j].items():
            side, why = (M['pairs'].get(n) or ['same', ''])[:2]
            P.append({'juror': j, 'cell': p['cell'], 'better': p.get(side, 'same'), 'why': why})
        O.append({'juror': j, **{o: [K['clips'][j].get(x, x) for x in M.get(o, [])] for o in ('order_daily', 'order_promo')}})
    return S, P, O


def matrix(S, also=(), weights=None):
    """rows (criterion, weight, {system: mark}) and {system: total out of 10}; also = measured criteria: name, weight, {system: mark}"""
    rows = [(c, w, {n: statistics.mean(s[c]) for n, s in S.items()}) for c, w in (weights or WEIGHTS).items()] + list(also)
    weight = sum(w for _, w, _ in rows)
    return rows, {n: sum(w * m[n] for _, w, m in rows) / weight for n in S}


def score(a):
    S, P, O = collect(a.out, a.key)
    if not S:
        sys.exit('no marks.json yet')
    K = json.loads(pathlib.Path(a.key).read_text())
    names, W = list(K['clips']['1'].values()), K.get('weights') or WEIGHTS
    names = a.order.split(',') if a.order else sorted(names)
    also = []
    for x in a.also or []:
        head, marks = x.split('=', 1)
        c, w = head.split(':')
        also.append((c, float(w), {k: float(v) for k, v in (m.split(':') for m in marks.split(','))}))
    rows, total = matrix(S, also, W)
    line = '|' + '---|' * (len(names) + 2)
    each = lambda v: ' '.join(f'{x:g}' for x in v)                                          # noqa: E731
    print('| criterion | weight | ' + ' | '.join(names) + ' |\n' + line)
    for c, w, m in rows:
        print(f'| {c} | {w:g} % | ' + ' | '.join(f'{m[n]:.1f}' + (f' ({each(S[n][c])})' if c in W else '') for n in names) + ' |')
    print(f'| **total** | {sum(w for _, w, _ in rows):g} % | ' + ' | '.join(f'**{total[n]:.2f}**' for n in names) + ' |')
    print('\n| detail | | ' + ' | '.join(names) + ' |\n' + line)
    for i, d in enumerate(DETAILS):
        print(f'| {i + 1} | {d} | ' + ' | '.join(f'{statistics.mean(v):.1f} ({each(v)})' if (v := S[n]['details'][i]) else '-' for n in names) + ' |')
    if P:
        print('\n| pair | new better | old better | same |\n|---|---|---|---|')
        for c in sorted({p['cell'] for p in P}):
            q = [p['better'] for p in P if p['cell'] == c]
            print(f"| {c} | {q.count('new')} | {q.count('old')} | {q.count('same')} |")
        q = [p['better'] for p in P]
        print(f"| **all** | {q.count('new')} | {q.count('old')} | {q.count('same')} |")
    for o in O:
        print(f"\njuror {o['juror']}: every day {' > '.join(o['order_daily'])}; promotion {' > '.join(o['order_promo'])}", end='')
    print()
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps({'systems': S, 'pairs': P, 'orders': O, 'matrix': [[c, w, m] for c, w, m in rows], 'total': total}, indent=1, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='what', required=True)
    for n in ('deal', 'score'):
        q = sub.add_parser(n)
        q.add_argument('--out', required=True, help='folder of the jurors')
        q.add_argument('--key', required=True, help='who is who; outside of --out')
        if n == 'deal':
            q.add_argument('--clip', action='append', required=True, help='name=file.mp4, once per system')
            q.add_argument('--pairs', help='folder with old-<cell>-*.jpg and new-<cell>-*.jpg')
            q.add_argument('--cells', help='only these, comma separated')
            q.add_argument('--jurors', type=int, default=3)
            q.add_argument('--brief', help='instructions of the jurors (default: docs/graphics-engine-v2/kit/jurado.md)')
            q.add_argument('--weights', help='criteria and weights of these instructions: motion:25,graphics:20,...')
        else:
            q.add_argument('--also', action='append', help='a measured criterion: "performance:10=original:6,signature:5.5"')
            q.add_argument('--order', help='order of the columns, comma separated')
            q.add_argument('--json')
    a = p.parse_args()
    (deal if a.what == 'deal' else score)(a)


if __name__ == '__main__':
    main()
