#!/usr/bin/env python3
"""Render passes of a finished edit: the same shots, cameras and seconds, but masks or depth instead of the picture. For work in another editor (a word behind a player, a different grade for one team, blur by distance).

  python3 tools/gev2/passes.py edit.json out_dir [--pass team,id,depth]           writes out_dir/<pass>.json
  cd template && node scripts/gev2-export.mjs out_dir/team.json film_team.mp4 --preset reel --serve <bundle>      frame n of the pass = frame n of the film

| pass | picture |
|---|---|
| team | red channel = attack, green = defence, blue = ball: three masks in one film, edges antialiased |
| id | one flat colour per player (PLAYER_ID in template/src/gev2/post.ts), ball white |
| depth | white at the lens, black at 40 m |

Words, sound and tactical graphics are left out: graphics are painted in the hall (players cover them, the floor mirrors them), so they cannot be lifted off; to change one, change the edit and export again,
the exporter draws only the frames that are different. Shots that are a picture from a file ("still") are left as they are, a transition shows both shots as in the film, and the passes have no motion blur."""
import argparse, copy, json, pathlib

PASSES = ('team', 'id', 'depth')


def passed(edit, name):
    """the edit of one pass"""
    if name not in PASSES:
        raise SystemExit(f'unknown pass {name}: {", ".join(PASSES)}')
    e = copy.deepcopy(edit)
    e['layers'], n = [], 0
    e.pop('audio', None)
    for s in e['shots']:
        if s.get('still'):
            n += 1
            continue
        s['debug'] = name
        for k in ('floor', 'fx', 'labels', 'calm'):
            s.pop(k, None)
    if n == len(e['shots']):
        raise SystemExit('nothing in this edit is drawn by the engine')
    return e, n


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('edit'), a.add_argument('out'), a.add_argument('--pass', dest='names', default=','.join(PASSES))
    a = a.parse_args()
    E, out = json.load(open(a.edit)), pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for name in a.names.split(','):
        e, n = passed(E, name)
        (out / f'{name}.json').write_text(json.dumps(e))
        print(f'{out / name}.json: {len(e["shots"])} shots' + (f', {n} of them pictures from a file: left as they are' if n else ''))
