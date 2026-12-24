#!/usr/bin/env python3
"""Before/after player size (on-screen height %, feet->head of a 1.95 m body through the real camera maths of smart_camera /
tactical_framing) for the overhead shots: wave 5 showcase props vs this episode's props, at the moments that matter.

  python3 -I tools/lab/right3d/size_report.py BEFORE_showcase.props.json AFTER_episode.props.json
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import read_camera  # noqa: E402,F401  (sys.path for smart_camera)
import smart_camera as sc  # noqa: E402
from tactical_framing import body_pts, cam_at, remap_pt  # noqa: E402

READ = ['O2', 'X3', 'X4', 'O3', 'O4']
ALL = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']


def at_play(props, shot_ids, pt_want, ids):
    ep = props['episode']
    for s in ep['shots']:
        if s['id'] not in shot_ids and s['id'].replace('s0', 's1') not in shot_ids:   # wave 5 ids s0a/s0b
            continue
        rm = s['remap']; dur = rm[-1][0]
        play = ep['plays'][s['play']]
        trk = sc.Track(sc.dump_frames(sc.load_play(play['id'])[1]))
        for k in range(int(dur * 30) + 1):
            lt = k / 30; pt = remap_pt(rm, lt)
            if abs(pt - pt_want) < 0.012:
                o = cam_at(play, s['camera'], lt, pt)
                hs = sc.player_h(o, [(i, body_pts(trk.pos(i, pt), 1.95)) for i in ids], 1080 / 1920)
                return round(100 * sorted(hs)[len(hs) // 2], 2), round(100 * min(hs), 2)
    return None


def main():
    before, after = (json.load(open(p)) for p in sys.argv[1:3])
    rows = []
    for label, pt, bs, as_ in (('hook start (play 0.3)', 0.3, ['s1a'], ['s1a']), ('drive (play 1.5)', 1.5, ['s1a'], ['s1a']),
                               ('FORK / guess (2.429)', 2.429, ['s1a'], ['s1a']), ('catch (3.904)', 3.904, ['s1b'], ['s1b']),
                               ('right: closeout set (4.579)', 4.579, [], ['s4']), ('right: low man home (5.674)', 5.674, [], ['s4'])):
        b = at_play(before, bs, pt, READ) if bs else None
        a = at_play(after, as_, pt, READ)
        b10 = at_play(before, bs, pt, ALL) if bs else None
        rows.append({'moment': label, 'before_read_median_min': b, 'after_read_median_min': a, 'before_all10': b10,
                     'after_all10': at_play(after, as_, pt, ALL)})
    print(json.dumps(rows, indent=1))


if __name__ == '__main__':
    main()
