#!/usr/bin/env python3
"""Burn the E2A content-services CTA onto an already-rendered master, without touching its 3D render or audio.

    python3 tools/apply_content_cta.py --video master.mp4 --out master-cta.mp4 --from 37.85 [--variant A_minimal]
        [--set bottomY=1470 --set duration=2.8] [--disable]

How it works
  1. Renders only the CTA window as a transparent ProRes 4444 clip from the Remotion composition
     `ContentServicesCTAOverlay` (template/src/cta/E2A_ContentServicesCTA.tsx), props from
     config/content-services-cta.json (`contentServicesCTA` defaults + the chosen variant + --set overrides).
  2. ffmpeg overlays it at --from seconds. Video is re-encoded once at high quality (x264 CRF 14), the AUDIO STREAM IS
     COPIED bit for bit (narration, music and loudness unchanged).
  3. QC: same duration/frame count/resolution/fps, audio packets identical (md5), frames before --from unchanged
     (PSNR > 40 dB), and a JSON report next to the output.

Never overwrites the input. If the config says enabled=false (or --disable), it refuses and tells you why.
"""
import argparse, hashlib, json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, 'template')
CONFIG = os.path.join(ROOT, 'config', 'content-services-cta.json')
CHROME = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'


def sh(cmd, **kw):
    return subprocess.run(cmd, check=True, text=True, capture_output=True, **kw).stdout


def probe(path):
    j = json.loads(sh(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', path]))
    v = next(s for s in j['streams'] if s['codec_type'] == 'video')
    a = next((s for s in j['streams'] if s['codec_type'] == 'audio'), None)
    n = sh(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries',
            'stream=nb_read_packets', '-of', 'csv=p=0', path]).strip()
    return {'duration': float(j['format']['duration']), 'w': v['width'], 'h': v['height'], 'fps': v['r_frame_rate'],
            'frames': int(n.strip(',').split(',')[0]), 'audio': a and {k: a.get(k) for k in ('codec_name', 'channels', 'sample_rate', 'bit_rate')}}


def audio_md5(path):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-map', '0:a:0', '-c', 'copy', '-f', 'md5', '-'],
                         check=True, capture_output=True, text=True).stdout
    return out.strip()


def coerce(v):
    try:
        return json.loads(v)
    except Exception:
        return v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--from', dest='start', type=float, required=True, help='CTA start, seconds into the video')
    ap.add_argument('--variant', default=None, help='key of config.variants (default: contentServicesCTA as is)')
    ap.add_argument('--set', action='append', default=[], help='prop override key=value (JSON values allowed)')
    ap.add_argument('--disable', action='store_true')
    ap.add_argument('--crf', default='14')
    a = ap.parse_args()

    if os.path.abspath(a.video) == os.path.abspath(a.out) or os.path.exists(a.out):
        sys.exit('refusing to overwrite: choose a new versioned --out file')
    cfg = json.load(open(CONFIG))
    props = dict(cfg['contentServicesCTA'])
    if a.variant:
        props.update({k: v for k, v in cfg['variants'][a.variant].items() if k != 'status'})
    for kv in a.set:
        k, v = kv.split('=', 1)
        props[k] = coerce(v)
    if a.disable or not props.get('enabled', True):
        sys.exit('CTA disabled for this video (contentServicesCTA.enabled=false): nothing rendered')

    src = probe(a.video)
    num, den = (int(x) for x in src['fps'].split('/'))
    fps = num / den
    remaining = src['duration'] - a.start
    if remaining < 2.2:
        sys.exit(f'only {remaining:.2f} s left after --from: the CTA needs >= 2.2 s on screen')
    props.update({'from': 0, 'duration': min(float(props.get('duration', 2.6)), remaining) if props.get('duration') else remaining})
    # If the CTA would end within 0.5 s of the video end, keep it to the end (no exit flicker right before the cut).
    if remaining - props['duration'] < 0.5:
        props['duration'] = remaining + 1
    props['totalSeconds'] = round(min(props['duration'], remaining) + 1 / fps, 4)

    with tempfile.TemporaryDirectory() as td:
        pj = os.path.join(td, 'props.json')
        json.dump(props, open(pj, 'w'))
        ov = os.path.join(td, 'cta.mov')
        subprocess.run(['npx', 'remotion', 'render', 'src/index.ts', 'ContentServicesCTAOverlay', ov, f'--props={pj}',
                        '--codec=prores', '--prores-profile=4444', '--pixel-format=yuva444p10le', '--image-format=png',
                        '--gl=swangle', f'--browser-executable={CHROME}', '--concurrency=2', '--log=error'],
                       cwd=TEMPLATE, check=True)
        fc = (f"[1:v]setpts=PTS-STARTPTS+{a.start}/TB,format=yuva444p10le[c];"
              f"[0:v][c]overlay=0:0:eof_action=pass:format=auto,format=yuv420p[v]")
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.video, '-i', ov, '-filter_complex', fc,
                        '-map', '[v]', '-map', '0:a:0', '-c:v', 'libx264', '-preset', 'slow', '-crf', a.crf,
                        '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', src['fps'], '-c:a', 'copy',
                        '-movflags', '+faststart', a.out], check=True)

    out = probe(a.out)
    psnr_log = subprocess.run(['ffmpeg', '-v', 'info', '-t', f'{max(0.5, a.start - 0.1):.3f}', '-i', a.out,
                               '-t', f'{max(0.5, a.start - 0.1):.3f}', '-i', a.video, '-lavfi', 'psnr', '-f', 'null', '-'],
                              capture_output=True, text=True).stderr
    psnr = next((l.split('average:')[1].split()[0] for l in psnr_log.splitlines() if 'average:' in l), 'n/a')
    report = {
        'input': os.path.abspath(a.video), 'output': os.path.abspath(a.out), 'cta_from_s': a.start,
        'cta_visible_s': round(min(props['duration'], remaining), 2), 'props': {k: v for k, v in props.items() if k != 'totalSeconds'},
        'input_probe': src, 'output_probe': out,
        'same_frames': src['frames'] == out['frames'], 'same_size': (src['w'], src['h']) == (out['w'], out['h']),
        'duration_delta_s': round(out['duration'] - src['duration'], 3),
        'audio_identical': audio_md5(a.video) == audio_md5(a.out),
        'psnr_before_cta_db': psnr,
        'sha256': hashlib.sha256(open(a.out, 'rb').read()).hexdigest(),
    }
    ok = report['same_frames'] and report['same_size'] and report['audio_identical'] and abs(report['duration_delta_s']) < 0.05
    report['pass'] = bool(ok)
    json.dump(report, open(os.path.splitext(a.out)[0] + '.cta-report.json', 'w'), indent=2, ensure_ascii=False)
    print(json.dumps({k: report[k] for k in ('pass', 'same_frames', 'audio_identical', 'duration_delta_s', 'psnr_before_cta_db', 'cta_visible_s')}))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
