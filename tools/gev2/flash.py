#!/usr/bin/env python3
"""E2A Graphics Engine V2: does a clip strobe? Counts large brightness changes of the whole screen (docs/graphics-engine-v2/EDIT.md, rule Light).

  python3 tools/gev2/flash.py clip.mp4 [--limit 3] [--json]        exit code 0 = PASS, 1 = FAIL
The picture is divided into 6 x 10 blocks (mean relative luminance, sRGB decoded). A block changes when it moves by 0.10 or more away from its last
extreme and the darker state is below 0.80 (the thresholds of the WCAG 2 flash rule). The screen has changed once when, within 5 frames, the blocks that
go one way outnumber those that go the other way by a quarter of the screen: bright letters or a white line that travel through the picture darken
one place and light another one, that is movement and not a flash. Limit: 3 changes in any second (WCAG allows three flashes = six changes).
"""
import json, subprocess, sys
import numpy as np

COLS, ROWS, STEP, DARK, AREA, JOIN = 6, 10, 0.10, 0.80, 0.25, 5


def blocks(path):
    """mean relative luminance per block, frame by frame, and the frame rate"""
    p = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'json', path], capture_output=True, text=True, check=True).stdout)
    a, b = map(int, p['streams'][0]['r_frame_rate'].split('/'))
    w, h = COLS * 12, ROWS * 12
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'scale={w}:{h}:flags=area,format=rgb24', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    return grid(np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)), a / b


def grid(rgb):
    """(frames, 120, 72, 3) bytes -> (frames, blocks) luminance"""
    v = rgb.astype(np.float32) / 255
    lin = np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
    y = lin @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    return y.reshape(len(y), ROWS, 12, COLS, 12).mean((2, 4)).reshape(len(y), -1)


def changes(y):
    """[(frame, direction)] of the changes of the whole screen in a (frames, blocks) array"""
    n, m = y.shape
    ref, way, marks = y[0].copy(), np.zeros(m), np.zeros((n, 2, m), bool)
    for f in range(1, n):
        v = y[f]
        up, dn = v - ref >= STEP, ref - v >= STEP
        up &= np.minimum(v, ref) < DARK
        dn &= np.minimum(v, ref) < DARK
        marks[f, 0], marks[f, 1] = up & (way <= 0), dn & (way >= 0)     # a new direction (or the first one)
        way = np.where(up, 1, np.where(dn, -1, way))
        ref = np.where(up | dn, v, np.where(way > 0, np.maximum(ref, v), np.where(way < 0, np.minimum(ref, v), ref)))
    out = []
    for d in (0, 1):
        last = -JOIN
        for f in range(n):
            a = max(0, f - JOIN + 1)
            if f - last >= JOIN and marks[a:f + 1, d].any(0).mean() - marks[a:f + 1, 1 - d].any(0).mean() >= AREA:
                out.append((f, 'up' if d == 0 else 'down'))
                last = f
                marks[a:f + 1, d] = False
    return sorted(out)


def worst(ch, fps):
    """largest number of changes inside one second, and the frame where it starts"""
    f = [c[0] for c in ch]
    best = (0, 0)
    for i, a in enumerate(f):
        k = sum(1 for b in f[i:] if b - a < fps)
        if k > best[0]:
            best = (k, a)
    return best


if __name__ == '__main__':
    arg = sys.argv[1:]
    if not arg:
        sys.exit(__doc__)
    limit = int(arg[arg.index('--limit') + 1]) if '--limit' in arg else 3
    y, fps = blocks(arg[0])
    ch = changes(y)
    k, at = worst(ch, fps)
    r = {'file': arg[0], 'frames': len(y), 'fps': fps, 'changes': [[round(f / fps, 2), d] for f, d in ch], 'most_in_one_second': k, 'from_s': round(at / fps, 2), 'limit': limit, 'pass': k <= limit}
    print(json.dumps(r) if '--json' in arg else f"{'PASS' if r['pass'] else 'FAIL'}  at most {k} large brightness changes in one second (from {r['from_s']} s), limit {limit}; all: {r['changes']}")
    sys.exit(0 if r['pass'] else 1)
