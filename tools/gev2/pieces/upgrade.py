#!/usr/bin/env python3
"""Give a finished edit another look without touching its story: same shots, times, cameras, texts and sound.
  python3 tools/gev2/pieces/upgrade.py edit.json new.json --look v3                      the values of looks.json, shot by shot, by the style the shot already has
  python3 tools/gev2/pieces/upgrade.py edit.json new.json --look v3 --tier ULTRA         final quality with motion blur
  python3 tools/gev2/pieces/upgrade.py edit.json new.json --look v3 --shots 4,7,10       only these shots (0 = the first)
  python3 tools/gev2/pieces/upgrade.py edit.json new.json --plays DIR                    the same film on plays that were generated again (DIR/<id>.json and <id>.intel.json; the bodies come
                                                                                         from GEV2_ANIM when the bundle is built). Look at the framing of every shot whose players moved
What a shot says itself stays: the look comes UNDER its own overrides, except for the keys the look names."""
import argparse, copy, json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
LOOKS = json.loads((HERE / 'looks.json').read_text())


def deep(a, b):
    """b over a, key by key"""
    o = dict(a)
    for k, v in b.items():
        o[k] = deep(o[k], v) if isinstance(v, dict) and isinstance(o.get(k), dict) else v
    return o


def upgrade(edit, look, shots=None, tier=None):
    """a new edit; the one that comes in is not changed. Returns it with the numbers of the shots that got the look"""
    table, e, done = LOOKS[look]['styles'], copy.deepcopy(edit), []
    for i, s in enumerate(e['shots']):
        if tier:
            s['tier'] = tier
        if (shots is not None and i not in shots) or 'play' not in s or s.get('style') not in table:
            continue
        s['overrides'] = deep(s.get('overrides', {}), table[s['style']])
        done.append(i)
    if tier:
        e['tier'] = tier
    e['lookName'] = look
    return e, done


def replay(edit, folder):
    """a new edit with the plays of `folder` in every shot that shows one of them; times, cameras, texts and floor graphics stay. Returns it with the ids it replaced"""
    e, done = copy.deepcopy(edit), set()
    for s in e['shots']:
        name = pathlib.Path(s.get('anim', '')).name.replace('.anim.json', '')
        f = pathlib.Path(folder) / f'{name}.json'
        if 'play' not in s or not f.exists():
            continue
        s['play'] = json.loads(f.read_text())
        if 'intel' in s:
            s['intel'] = json.loads(f.with_suffix('.intel.json').read_text())
        done.add(name)
    return e, sorted(done)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('edit'), p.add_argument('out'), p.add_argument('--look', choices=sorted(LOOKS)), p.add_argument('--tier'), p.add_argument('--shots'), p.add_argument('--plays')
    a = p.parse_args()
    if not (a.look or a.plays):
        p.error('nothing to do: --look, --plays or both')
    e, said = json.load(open(a.edit)), []
    if a.look:
        e, done = upgrade(e, a.look, {int(x) for x in a.shots.split(',')} if a.shots else None, a.tier)
        if not done:
            sys.exit(f'no shot of this edit has a style that the look {a.look} knows: {", ".join(LOOKS[a.look]["styles"])}')
        said.append(f'look {a.look} on shots {", ".join(map(str, done))}' + (f', tier {a.tier}' if a.tier else ''))
    if a.plays:
        e, done = replay(e, a.plays)
        if not done:
            sys.exit(f'{a.plays} has none of the plays of this edit')
        said.append(f'plays {", ".join(done)} from {a.plays}')
    json.dump(e, open(a.out, 'w'))
    print(f'{a.out}: ' + '; '.join(said))


if __name__ == '__main__':
    main()
