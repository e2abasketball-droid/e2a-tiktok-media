#!/usr/bin/env python3
"""Give a finished edit another look without touching its story: same shots, times, cameras, texts and sound.
  python3 tools/gev2/pieces/upgrade.py edit.json new.json --look v3                      the values of looks.json, shot by shot, by the style the shot already has
  python3 tools/gev2/pieces/upgrade.py edit.json new.json --look v3 --tier ULTRA         final quality with motion blur
  python3 tools/gev2/pieces/upgrade.py edit.json new.json --look v3 --shots 4,7,10       only these shots (0 = the first)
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


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('edit'), p.add_argument('out'), p.add_argument('--look', choices=sorted(LOOKS), required=True), p.add_argument('--tier'), p.add_argument('--shots')
    a = p.parse_args()
    e, done = upgrade(json.load(open(a.edit)), a.look, {int(x) for x in a.shots.split(',')} if a.shots else None, a.tier)
    if not done:
        sys.exit(f'no shot of this edit has a style that the look {a.look} knows: {", ".join(LOOKS[a.look]["styles"])}')
    json.dump(e, open(a.out, 'w'))
    print(f'{a.out}: look {a.look} on shots {", ".join(map(str, done))}' + (f', tier {a.tier}' if a.tier else ''))


if __name__ == '__main__':
    main()
