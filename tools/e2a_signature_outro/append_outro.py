#!/usr/bin/env python3
"""Append E2A_SIGNATURE_OUTRO to a finished H.264 video WITHOUT re-encoding the original.

How it stays lossless:
  * Video: the original H.264 packets 0..cut are copied byte-for-byte (stream copy). This is only
    legal when the source has no B-frames (nothing after the cut is referenced) — checked here.
    The outro is encoded with x264 using its OWN SPS/PPS ids (sps-id = 1), same profile/level,
    so both parameter sets live side by side in the MP4 avcC; the decoder switches at the
    outro's IDR. Decoded body frames are verified bit-identical (framemd5).
  * Audio: the original AAC packets are copied untouched; only digital silence (same codec,
    rate, layout) is appended so the audio track covers the outro. Verified sample-identical
    over the original length.

Cut point: --cut-frame N keeps frames 0..N-1. Without it, the script finds where the final
fade has reached black (first frame of the trailing run with YMAX <= --black-ymax).

Usage:
  python3 append_outro.py --src IN.mp4 --out OUT.mp4 [--cut-frame N] [--work DIR] [--start black]
"""
import argparse, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import outro as O  # noqa: E402


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw)


def probe(src):
    j = json.loads(run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', src]).stdout)
    v = next(s for s in j['streams'] if s['codec_type'] == 'video')
    a = next((s for s in j['streams'] if s['codec_type'] == 'audio'), None)
    return v, a


def detect_black_start(src, n_frames, fps, ymax=20, tail_s=4.0):
    out = run(['ffmpeg', '-v', 'error', '-sseof', f'-{tail_s}', '-i', src, '-vf',
               'signalstats,metadata=print:key=lavfi.signalstats.YMAX:file=-', '-f', 'null', '-']).stdout
    vals = [float(m) for m in re.findall(r'YMAX=([\d.]+)', out)]
    first = n_frames - len(vals)
    k = len(vals)
    while k > 0 and vals[k - 1] <= ymax:
        k -= 1
    return first + k  # index of first black frame of the trailing run


def framemd5(src, n, extra=()):
    out = run(['ffmpeg', '-v', 'error', '-i', src, *extra, '-map', '0:v', '-frames:v', str(n), '-f', 'framemd5', '-']).stdout
    return [l.split(',')[-1].strip() for l in out.splitlines() if l and not l.startswith('#')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--cut-frame', type=int); ap.add_argument('--black-ymax', type=float, default=20)
    ap.add_argument('--work', default='/tmp/e2a_outro_work'); ap.add_argument('--start', default='black')
    ap.add_argument('--preset', default=os.path.join(HERE, 'preset.json'))
    ap.add_argument('--crf', type=float, default=10)
    a = ap.parse_args()
    os.makedirs(a.work, exist_ok=True)
    v, au = probe(a.src)
    W, H = int(v['width']), int(v['height'])
    num, den = map(int, v['r_frame_rate'].split('/')); fps = num / den
    nfr = int(v.get('nb_frames') or 0)
    assert v['codec_name'] == 'h264', 'source must be H.264 for the lossless splice'
    assert int(v.get('has_b_frames', 0)) == 0, 'source has B-frames: lossless cut not possible, re-encode instead'
    assert v['pix_fmt'] == 'yuv420p'
    cut = a.cut_frame if a.cut_frame is not None else detect_black_start(a.src, nfr, fps, a.black_ymax)
    print(f'source {W}x{H} @ {fps:g} fps, {nfr} frames; keeping 0..{cut - 1} ({cut / fps:.3f} s)')

    # 1) body: original packets, byte-for-byte, Annex B
    body = os.path.join(a.work, 'body.h264')
    run(['ffmpeg', '-v', 'error', '-y', '-i', a.src, '-map', '0:v', '-c', 'copy', '-frames:v', str(cut),
         '-bsf:v', 'h264_mp4toannexb', '-f', 'h264', body])

    # 2) outro with its own SPS/PPS id, same profile/level as the source
    prof = {'Main': 'main', 'High': 'high', 'Constrained Baseline': 'baseline', 'Baseline': 'baseline'}[v['profile']]
    lvl = int(v['level']); level = f'{lvl // 10}.{lvl % 10}'
    outro_h264 = os.path.join(a.work, 'outro.h264')
    ns = argparse.Namespace(w=W, h=H, fps=fps, out=outro_h264, preset=a.preset, start=a.start, duration=None,
                            png_dir=os.path.join(a.work, 'outro_png'), crf=a.crf, splice_sps_id=1, profile=prof, level=level)
    n_out = O.render(ns)

    # 3) put the outro's SPS/PPS next to the source's in the first access unit -> both end up in avcC
    bb = open(body, 'rb').read(); ob = open(outro_h264, 'rb').read()
    nals = lambda b: [m.start() for m in re.finditer(b'\x00\x00\x01', b)]
    def nal_type(b, i): return b[i + 3] & 0x1f
    starts = nals(ob)
    ps = b''
    for i, s in enumerate(starts):
        t = nal_type(ob, s)
        if t in (7, 8):
            e = starts[i + 1] if i + 1 < len(starts) else len(ob)
            ps += b'\x00' + ob[s:e].rstrip(b'\x00')
        if t in (1, 5):
            break
    bstarts = nals(bb)
    first_slice = next(s for s in bstarts if nal_type(bb, s) in (1, 5))
    if first_slice > 0 and bb[first_slice - 1] == 0:
        first_slice -= 1
    spliced = os.path.join(a.work, 'spliced.h264')
    with open(spliced, 'wb') as f:
        f.write(bb[:first_slice] + ps + bb[first_slice:] + ob)

    # 4) audio: original packets + appended digital silence
    total = (cut + n_out) / fps
    vmux = os.path.join(a.work, 'video.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-framerate', f'{num}/{den}', '-i', spliced, '-c', 'copy',
         '-video_track_timescale', str(num * 1000 // den if den == 1 else num), vmux])
    inputs, maps = ['-i', vmux], ['-map', '0:v']
    if au:
        a_orig = os.path.join(a.work, 'a_orig.m4a'); a_sil = os.path.join(a.work, 'a_sil.m4a')
        run(['ffmpeg', '-v', 'error', '-y', '-i', a.src, '-map', '0:a', '-c', 'copy', a_orig])
        adur = float(au['duration'])
        pad = max(0.0, total - adur) + 0.05
        lay = 'stereo' if int(au['channels']) == 2 else 'mono'
        run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'anullsrc=r={au["sample_rate"]}:cl={lay}', '-t', f'{pad:.3f}',
             '-c:a', 'aac', '-b:a', str(au.get('bit_rate', '320000')), a_sil])
        lst = os.path.join(a.work, 'alist.txt')
        open(lst, 'w').write(f"file '{a_orig}'\nfile '{a_sil}'\n")
        a_cat = os.path.join(a.work, 'a_cat.m4a')
        run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', a_cat])
        inputs += ['-i', a_cat]; maps += ['-map', '1:a']
    run(['ffmpeg', '-v', 'error', '-y', *inputs, *maps, '-c', 'copy', '-t', f'{total:.6f}', '-movflags', '+faststart', a.out])

    # 5) verification
    rep = {'cut_frame': cut, 'body_seconds': cut / fps, 'outro_frames': n_out, 'total_seconds': total}
    o_md5 = framemd5(a.src, cut); n_md5 = framemd5(a.out, cut)
    rep['body_frames_identical'] = o_md5 == n_md5
    run(['ffmpeg', '-v', 'error', '-xerror', '-i', a.out, '-f', 'null', '-'])
    rep['decode_errors'] = 0
    if au:
        import hashlib
        def pcm(src, dur):
            return subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-map', '0:a', '-t', f'{dur:.6f}',
                                   '-f', 's16le', '-'], check=True, capture_output=True).stdout
        d = float(au['duration']) - 0.05
        p0, p1 = pcm(a.src, d), pcm(a.out, d)
        rep['audio_identical_until_s'] = d
        rep['audio_identical'] = hashlib.sha256(p0).hexdigest() == hashlib.sha256(p1).hexdigest()
    print(json.dumps(rep, indent=2))
    json.dump(rep, open(os.path.join(a.work, 'splice_report.json'), 'w'), indent=2)
    if not rep['body_frames_identical']:
        sys.exit('BODY CHANGED — do not deliver')


if __name__ == '__main__':
    main()
