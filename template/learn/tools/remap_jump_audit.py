#!/usr/bin/env python3
"""E2A Learn edit audit (2026-12-15, E2AL-003 V4): teleports made by the EDIT. For every shot of an E2ALearn props file,
every video frame (30 fps): the shot's remap gives the play time; a player whose track position moves more than 0.30 m
between two consecutive video frames of the same shot (9 m/s on screen: a fast-forward or a remap jump) is reported, and
so is any remap segment faster than 1.6x real time. Detects, never edits.
  python3 learn/tools/remap_jump_audit.py props.json [--json out.json]
"""
import json, math, sys

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from ballhandling_audit import pos  # noqa: E402


def remap_at(rm, lt):
    if lt <= rm[0][0]:
        return rm[0][1]
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if lt <= b:
            return pa + (lt - a) / max(1e-9, b - a) * (pb - pa)
    return rm[-1][1]


def main():
    props = json.load(open(sys.argv[1]))
    ep = props['episode']
    shots = ep['shots']
    out = []
    for i, s in enumerate(shots):
        end = shots[i + 1]['at'] if i + 1 < len(shots) else s['at'] + 10
        play = ep['plays'][s['play']]
        rm = s['remap']
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            if b - a > 1e-6 and (pb - pa) / (b - a) > 1.6:
                out.append({'shot': s['id'], 'kind': 'FAST', 't': round(s['at'] + a, 3), 'v': round((pb - pa) / (b - a), 2)})
        n = int(round((end - s['at']) * 30))
        prev = None
        for k in range(n):
            pt = min(play['duration'], remap_at(rm, k / 30))
            cur = {pid: pos(tr, pt) for pid, tr in play['tracks'].items()}
            if prev:
                for pid, p in cur.items():
                    d = math.dist(p, prev[pid])
                    if d > 0.3:
                        out.append({'shot': s['id'], 'kind': 'JUMP', 't': round(s['at'] + k / 30, 3), 'id': pid, 'v': round(d, 3)})
            prev = cur
    for r in out:
        print(r)
    print('TOTAL', len(out))
    if '--json' in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)


main()
