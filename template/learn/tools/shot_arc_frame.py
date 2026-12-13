#!/usr/bin/env python3
"""SYS-9 (13 Dec 2026, E2AL-050 V2 / C-050-4): a shot arc must stay inside the frame. For every shot / layup / miss the
edit shows, the V3.3 ball (dumped by learn/tools/shot_ball_dump.mts) is projected with the shot's own camera
(scripts/tactical_framing.py, the render's orbit maths); reports the frames where the ball leaves the top (or any edge).

  python3 learn/tools/shot_arc_frame.py props.json shots.json [--margin 0.02]
"""
import bisect, json, os, sys

T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import project, remap_pt, cam_at  # noqa: E402


def main():
    props, dump = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
    margin = float(sys.argv[sys.argv.index('--margin') + 1]) if '--margin' in sys.argv else 0.02
    ep = props['episode']
    shots = sorted(ep['shots'], key=lambda s: s['at'])
    ends = [s['at'] for s in shots[1:]] + [ep.get('duration', 1e9)]
    bad = {}
    for s, end in zip(shots, ends):
        rows = dump.get(s['play']) or dump.get(ep['plays'].get(s['play'], {}).get('id', '')) or []
        if not rows:
            continue
        play = ep['plays'][s['play']]
        ts = [r[0] for r in rows]
        lt = 0.0
        while s['at'] + lt < end - 1e-6:
            pt = remap_pt(s['remap'], lt)
            i = bisect.bisect_left(ts, pt - 1e-3)
            if i < len(rows) and abs(rows[i][0] - pt) <= 1 / 30 + 1e-3:
                cam = cam_at(play, s['camera'], lt, pt)
                nx, ny, d = project(cam, tuple(rows[i][1:4]), 16 / 9)
                if d > 0 and (ny > 1 - margin or abs(nx) > 1 - margin):
                    bad.setdefault(s['id'], []).append((round(s['at'] + lt, 2), round(ny, 3), rows[i][3]))
            lt += 1 / 30
    for sid, v in bad.items():
        print(f"OUT {sid:16} {len(v):3} frames  {v[0][0]:.2f}-{v[-1][0]:.2f}s  max ny {max(x[1] for x in v):.2f}  ball z {max(x[2] for x in v):.2f} m")
    print(len(bad), 'shots with the ball out of frame')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
