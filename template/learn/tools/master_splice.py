#!/usr/bin/env python3
"""Frame-exact partial re-render of an E2A Learn master: replace whole GOPs of the master's video stream with freshly
rendered frames, copy every other video packet and the ORIGINAL audio stream bit for bit.

Masters are Remotion renders (x264 crf 16, keyint 250, closed GOP, yuvj420p), usually concatenated from chunks, so every
keyframe is an IDR that starts an independent GOP. A changed frame range [a, b] is widened to [K0, K1) = the keyframes
around it; Remotion renders exactly those frames (same codec flags as the master chunks), the master is cut at its
keyframes with the segment muxer (stream copy) and the pieces are concatenated (stream copy). Nothing outside [K0, K1)
is re-encoded.

  plan:    python3 learn/tools/master_splice.py plan   MASTER.mp4 --ranges 4986-5266,6000-6010     -> JSON windows
  render:  python3 learn/tools/master_splice.py render MASTER.mp4 --ranges ... --props P.json --work W \
               --template <checkout>/template --public-dir PUB [--chunk 225] [--conc 2]   (each chunk under flock)
  splice:  python3 learn/tools/master_splice.py splice MASTER.mp4 --ranges ... --work W --out NEW.mp4
  verify:  python3 learn/tools/master_splice.py verify MASTER.mp4 NEW.mp4 --ranges ...      (frame count, framemd5 of every
               frame outside the windows identical, audio packets identical, stream params identical)
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys

HS = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'
LOCK = '/tmp/e2a_render.lock'


def sh(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw).stdout


def probe(mp4):
    j = json.loads(sh(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', mp4]))
    v = next(s for s in j['streams'] if s['codec_type'] == 'video')
    num, den = map(int, v['r_frame_rate'].split('/'))
    return j, v, num / den


def keyframes(mp4):
    """frame indices (presentation order) of the keyframes"""
    _, v, fps = probe(mp4)
    out = sh(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'packet=pts_time,flags', '-of', 'csv=p=0', mp4])
    st = float(v.get('start_time', 0) or 0)
    ks = []
    for ln in out.split():
        t, fl = ln.split(',')[:2]
        if 'K' in fl:
            ks.append(round((float(t) - st) * fps))
    return sorted(set(ks)), int(v['nb_frames']), fps


def windows(mp4, ranges):
    ks, n, fps = keyframes(mp4)
    win = []
    for a, b in sorted(ranges):
        a, b = max(0, a), min(n - 1, b)
        k0 = max(k for k in ks if k <= a)
        k1 = min([k for k in ks if k > b] or [n])
        if win and k0 <= win[-1][1]:
            win[-1][1] = max(win[-1][1], k1)
        else:
            win.append([k0, k1])
    return {'frames': n, 'fps': fps, 'keyframes': ks, 'windows': win}


def parse_ranges(s):
    return [tuple(map(int, r.split('-'))) for r in s.split(',') if r]


def cmd_plan(a):
    w = windows(a.master, parse_ranges(a.ranges))
    print(json.dumps({k: v for k, v in w.items() if k != 'keyframes'}))
    return w


def cmd_render(a):
    w = windows(a.master, parse_ranges(a.ranges))
    os.makedirs(a.work, exist_ok=True)
    for k0, k1 in w['windows']:
        for c0 in range(k0, k1, a.chunk):
            c1 = min(k1, c0 + a.chunk) - 1
            f = os.path.join(a.work, f'w{k0:06d}_{c0:06d}-{c1:06d}.mp4')
            if os.path.exists(f) and os.path.getsize(f) > 0:
                continue
            # --bundle: a pre-built serve URL (npx remotion bundle ...): no 2 GB public-dir copy per chunk (V005)
            src = [a.bundle, a.comp] if a.bundle else [a.comp]
            pub = [] if a.bundle else [f'--public-dir={a.public_dir}']
            cmd = ['flock', LOCK, 'timeout', '1190', 'npx', 'remotion', 'render'] + src + [f + '.part.mp4', f'--props={a.props}',
                   f'--frames={c0}-{c1}'] + pub + ['--gl=swangle', f'--browser-executable={HS}',
                   f'--concurrency={a.conc}', '--timeout=240000', '--log=error', '--muted', '--codec=h264', '--crf=16',
                   '--pixel-format=yuv420p']
            subprocess.run(cmd, check=True, cwd=a.template)
            os.replace(f + '.part.mp4', f)
            print('rendered', c0, c1, flush=True)
    return w


def cmd_splice(a):
    w = windows(a.master, parse_ranges(a.ranges))
    fps, n = w['fps'], w['frames']
    seg_dir = os.path.join(a.work, 'seg')
    os.makedirs(seg_dir, exist_ok=True)
    cuts = sorted({k for win in w['windows'] for k in win if 0 < k < n})
    times = ','.join(f'{(k - 0.5) / fps:.6f}' for k in cuts)   # half a frame early: the cut lands on keyframe k
    for f in os.listdir(seg_dir):
        os.remove(os.path.join(seg_dir, f))
    tb = int(probe(a.master)[1]['time_base'].split('/')[1])
    sh(['ffmpeg', '-v', 'error', '-i', a.master, '-map', '0:v', '-c', 'copy', '-f', 'segment', '-segment_times', times,
        '-reset_timestamps', '1', '-segment_format_options', f'video_track_timescale={tb}', os.path.join(seg_dir, 's%04d.mp4')])
    segs = sorted(os.listdir(seg_dir))
    bounds = [0] + cuts + [n]
    assert len(segs) == len(bounds) - 1, (len(segs), bounds)
    lst = []
    for i, s in enumerate(segs):
        s0, s1 = bounds[i], bounds[i + 1]
        cnt = int(sh(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets',
                      '-of', 'csv=p=0', os.path.join(seg_dir, s)]).strip().strip(','))
        assert cnt == s1 - s0, ('segment frame count', s, cnt, s0, s1)
        if any(k0 == s0 and k1 == s1 for k0, k1 in w['windows']):
            parts = sorted(f for f in os.listdir(a.work) if f.startswith(f'w{s0:06d}_') and f.endswith('.mp4') and '.part' not in f and '.tb' not in f)
            tot = 0
            for p in parts:
                tot += int(sh(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries',
                               'stream=nb_read_packets', '-of', 'csv=p=0', os.path.join(a.work, p)]).strip().strip(','))
                lst.append(os.path.join(a.work, p))
            assert tot == s1 - s0, ('render frame count', s0, s1, tot)
        else:
            lst.append(os.path.join(seg_dir, s))
    with open(os.path.join(a.work, 'concat.txt'), 'w') as f:
        f.writelines(f"file '{p}'\n" for p in lst)
    # pieces have different MP4 time bases (master 1/90000, Remotion files 1/15360): every rendered piece is remuxed
    # (stream copy) to the master's track timescale first, then the concat demuxer joins them without touching packets
    fixed = []
    for p in lst:
        if p.startswith(seg_dir):
            fixed.append(p)
            continue
        q = p[:-4] + f'.tb{tb}.mp4'
        sh(['ffmpeg', '-v', 'error', '-y', '-i', p, '-map', '0:v', '-c', 'copy', '-video_track_timescale', str(tb), q])
        fixed.append(q)
    with open(os.path.join(a.work, 'concat.txt'), 'w') as f:
        f.writelines(f"file '{p}'\n" for p in fixed)
    vid = os.path.join(a.work, 'video.mp4')
    sh(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(a.work, 'concat.txt'), '-c', 'copy', vid])
    sh(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-i', a.master, '-map', '0:v', '-map', '1:a', '-c', 'copy',
        '-movflags', '+faststart', a.out])
    print('spliced', a.out, 'windows', w['windows'])


def framemd5(mp4):
    out = sh(['ffmpeg', '-v', 'error', '-i', mp4, '-map', '0:v', '-f', 'framemd5', '-'])
    return [ln.split(',')[-1].strip() for ln in out.splitlines() if ln and not ln.startswith('#')]


def amd5(mp4):
    return sh(['ffmpeg', '-v', 'error', '-i', mp4, '-map', '0:a', '-c', 'copy', '-f', 'md5', '-']).strip()


def cmd_verify(a):
    w = windows(a.master, parse_ranges(a.ranges))
    jm, vm, _ = probe(a.master)
    jn, vn, _ = probe(a.new)
    keys = ('codec_name', 'profile', 'level', 'pix_fmt', 'width', 'height', 'r_frame_rate', 'color_range', 'color_space')
    rep = {'windows': w['windows'], 'params_equal': {k: vm.get(k) == vn.get(k) for k in keys}}
    fm, fn = framemd5(a.master), framemd5(a.new)
    rep['frames'] = [len(fm), len(fn)]
    inside = set()
    for k0, k1 in w['windows']:
        inside.update(range(k0, k1))
    diff_out = [i for i in range(min(len(fm), len(fn))) if i not in inside and fm[i] != fn[i]]
    rep['outside_frames_checked'] = len(fm) - len(inside)
    rep['outside_frames_different'] = len(diff_out)
    rep['inside_frames_changed'] = sum(1 for i in inside if i < len(fn) and fm[i] != fn[i])
    rep['audio_md5'] = [amd5(a.master), amd5(a.new)]
    rep['audio_identical'] = rep['audio_md5'][0] == rep['audio_md5'][1]
    pts = [hashlib.md5(sh(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'frame=pts', '-of', 'csv=p=0', f]).encode()).hexdigest()
           for f in (a.master, a.new)]
    rep['video_pts_identical'] = pts[0] == pts[1]
    rep['duration'] = [float(jm['format']['duration']), float(jn['format']['duration'])]
    rep['ok'] = (len(fm) == len(fn) and not diff_out and rep['audio_identical'] and rep['video_pts_identical'] and all(rep['params_equal'].values()))
    print(json.dumps(rep, indent=1))
    if a.json:
        json.dump(rep, open(a.json, 'w'), indent=1)
    return rep


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['plan', 'render', 'splice', 'verify'])
    ap.add_argument('master')
    ap.add_argument('new', nargs='?')
    ap.add_argument('--ranges', required=True)
    ap.add_argument('--props')
    ap.add_argument('--work')
    ap.add_argument('--out')
    ap.add_argument('--template')
    ap.add_argument('--public-dir')
    ap.add_argument('--comp', default='E2ALearn')
    ap.add_argument('--bundle', help='render from this pre-built bundle (serve URL) instead of bundling per chunk')
    ap.add_argument('--chunk', type=int, default=225)
    ap.add_argument('--conc', type=int, default=2)
    ap.add_argument('--json')
    a = ap.parse_args(argv)
    return {'plan': cmd_plan, 'render': cmd_render, 'splice': cmd_splice, 'verify': cmd_verify}[a.cmd](a)


if __name__ == '__main__':
    main()
