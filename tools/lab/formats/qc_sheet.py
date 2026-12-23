#!/usr/bin/env python3
"""E2A Lab formats QC helpers: phone-size (360x640) contact sheet of an MP4 and an SRT from FormatReel props captions.
  python3 -I tools/lab/formats/qc_sheet.py sheet VIDEO.mp4 OUT.jpg [--n 12]
  python3 -I tools/lab/formats/qc_sheet.py srt PROPS.json OUT.srt
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile


def duration(mp4):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp4], capture_output=True, text=True)
    return float(out.stdout.strip())


def sheet(mp4, out, n=12, cols=6):
    d = duration(mp4)
    times = [round(d * (i + 0.5) / n, 2) for i in range(n)]
    with tempfile.TemporaryDirectory() as td:
        shots = []
        for i, t in enumerate(times):
            fp = os.path.join(td, f'{i:02d}.jpg')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', mp4, '-frames:v', '1', '-vf', 'scale=360:640', fp], check=True)
            shots.append(fp)
        rows = (n + cols - 1) // cols
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *sum([['-i', s] for s in shots], []), '-filter_complex',
                        ''.join(f'[{i}:v]' for i in range(n)) + f'xstack=inputs={n}:layout=' +
                        '|'.join(f'{(i % cols) * 360}_{(i // cols) * 640}' for i in range(n)) + ':fill=black[v]', '-map', '[v]', '-q:v', '4', out],
                       check=True)
    return times


def srt(props, out):
    def ts(x):
        ms = int(round(x * 1000))
        return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
    caps = sorted(props['captions'], key=lambda c: c['start'])
    with open(out, 'w') as f:
        for i, c in enumerate(caps, 1):
            f.write(f"{i}\n{ts(c['start'])} --> {ts(c['end'])}\n{c['text']}\n\n")


def main(argv=None):
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    a1 = sp.add_parser('sheet'); a1.add_argument('mp4'); a1.add_argument('out'); a1.add_argument('--n', type=int, default=12)
    a2 = sp.add_parser('srt'); a2.add_argument('props'); a2.add_argument('out')
    a = ap.parse_args(argv)
    if a.cmd == 'sheet':
        print(json.dumps(sheet(a.mp4, a.out, a.n)))
    else:
        srt(json.load(open(a.props)), a.out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
