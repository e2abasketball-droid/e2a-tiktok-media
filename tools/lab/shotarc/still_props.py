#!/usr/bin/env python3
"""Lab shotarc: props for the ShotArcStill composition (template/src/lab/shotarc/entry.tsx), side view of a play's shot.

Measures the shot flight from an engine dump (scripts/dump-play-frames.mts, 240 Hz): apex, entry angle at the rim, mean
vertical acceleration; places a camera perpendicular to the shot line (side view) and writes the props JSON.
  python3 -I tools/lab/shotarc/still_props.py --play spain-b-pop-garc --ghost spain-b-pop --out /tmp/p.json \
      --title "GRAVITY-TRUE ARC" [--label ...] [--ghost-label ...] [--to-extra 0] [--t T]
"""
import argparse
import json
import math
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TEMPLATE = os.path.join(ROOT, 'template')
RIM = (0.0, 1.575, 3.05)


def play_path(pid):
    return os.path.abspath(pid) if pid.endswith('.json') else os.path.join(TEMPLATE, 'tactical', 'plays', pid + '.json')


def dump(pid, hz=240):
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, 'd.json')
        subprocess.run(['node', '--experimental-strip-types', 'scripts/dump-play-frames.mts', play_path(pid), out, str(hz)],
                       cwd=TEMPLATE, check=True, capture_output=True)
        return json.load(open(out))


def flight_metrics(pid):
    """apex, entry angle (deg below horizontal at the last in-flight frame), mean a_z of the first shot of the play"""
    p = json.load(open(play_path(pid)))
    e = next(b for b in p['ball'] if b['type'] == 'shot')
    d = dump(pid)
    fr = [f for f in d['frames'] if e['t0'] - 1e-9 <= f['t'] < e['t1'] - 1e-9]
    zs = [f['B'][2] for f in fr]
    dt = 1 / d['fps']
    acc = [(zs[i + 1] - 2 * zs[i] + zs[i - 1]) / dt ** 2 for i in range(1, len(zs) - 1)]
    a, b = fr[-2]['B'], fr[-1]['B']
    vz = (b[2] - a[2]) / dt
    vh = math.hypot(b[0] - a[0], b[1] - a[1]) / dt
    return {'event': e, 'apex': max(zs), 'entry_deg': math.degrees(math.atan2(-vz, vh)), 'az': sum(acc) / len(acc),
            'r0': fr[0]['B'], 'r1': b}


def side_cam(r0, r1, dist=12.5, side=1):
    mx, my = (r0[0] + r1[0]) / 2, (r0[1] + r1[1]) / 2
    dx, dy = r1[0] - r0[0], r1[1] - r0[1]
    n = math.hypot(dx, dy) or 1
    px, py = -dy / n * side, dx / n * side
    return {'pos': [mx + px * dist, my + py * dist, 2.6], 'target': [mx, my, 3.0], 'up': [0, 0, 1], 'fov': 50}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--play', required=True)
    ap.add_argument('--ghost')
    ap.add_argument('--out', required=True)
    ap.add_argument('--title', required=True)
    ap.add_argument('--label')
    ap.add_argument('--ghost-label')
    ap.add_argument('--t', type=float, help='freeze time (default: mid-flight)')
    ap.add_argument('--to-extra', type=float, default=0.0, help='draw the path this many s after the shot ends')
    ap.add_argument('--side', type=int, default=1)
    ap.add_argument('--dist', type=float, default=7.5)
    ap.add_argument('--line', action='append', default=[], help='extra caption line (repeatable)')
    a = ap.parse_args()
    m = flight_metrics(a.play)
    e = m['event']
    lines = [f"apex {m['apex']:.2f} m · entry {m['entry_deg']:.0f}° · a_z {m['az']:.1f} m/s²"]
    if a.ghost:
        g = flight_metrics(a.ghost)
        lines.append(f"dashed: apex {g['apex']:.2f} m · entry {g['entry_deg']:.0f}° · a_z {g['az']:.1f} m/s²")
    lines.append(f"same release {e['t0']:.2f} s and rim arrival {e['t1']:.2f} s (flight {e['t1'] - e['t0']:.2f} s)")
    lines += a.line
    props = {'play': json.load(open(play_path(a.play))), 't': a.t if a.t is not None else (e['t0'] + e['t1']) / 2,
             'from': e['t0'], 'to': e['t1'] + a.to_extra, 'cam': side_cam(m['r0'], RIM, a.dist, a.side), 'title': a.title, 'lines': lines,
             'label': a.label or a.play}
    if a.ghost:
        props['ghost'] = json.load(open(play_path(a.ghost)))
        props['ghostLabel'] = a.ghost_label or a.ghost
    json.dump(props, open(a.out, 'w'))
    print(json.dumps({'out': a.out, 'lines': lines}, ensure_ascii=False))


if __name__ == '__main__':
    sys.exit(main())
