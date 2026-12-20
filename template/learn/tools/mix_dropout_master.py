#!/usr/bin/env python3
"""Rebuild a master MP4 with its A-DROPOUT points filled (mix_dropout_fix.py). Video stream copied bit for bit, audio
re-encoded once (AAC-LC, same rate / channels, 320 kb/s: 256 kb/s raised the true peak of 018 from -1.6 to -1.0 dBTP), same duration. Writes the evidence a reviewer needs:

  <out_dir>/<new mp4>                     the candidate master (new version)
  <out_dir>/evidence.json                 audit before/after, fixes, loudness/true peak before/after, stream hashes
  <out_dir>/clips/<t>_before.wav|_after.wav   8 s around each fix for the human listening gate

  python3 learn/tools/mix_dropout_master.py --master in.mp4 --music public/e2alNNN/music.mp3 --props props.json \
      --out-dir /mnt/.../E2AL-NNN --name E2AL-NNN_..._V3.mp4 [--work /tmp/w]
"""
import argparse, hashlib, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mix_dropout_audit import load, env_db, find_dropouts, words_of, SR  # noqa: E402

TOOLS = os.path.dirname(os.path.abspath(__file__))


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw)


def loudness(path):
    err = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', path, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    tail = err[err.rfind('Summary:'):]
    g = lambda k: float(re.search(k + r':\s+(-?[\d.]+|-inf)', tail).group(1))
    return {'I_lufs': g('I'), 'LRA_lu': g('LRA'), 'TP_dbtp': g('Peak')}


def stream_md5(path, sel):
    return run(['ffmpeg', '-nostdin', '-v', 'error', '-i', path, '-map', f'0:{sel}', '-c', 'copy', '-f', 'md5', '-']).stdout.strip()


def probe(path):
    j = json.loads(run(['ffprobe', '-v', 'error', '-show_entries',
                        'stream=index,codec_type,codec_name,sample_rate,channels,nb_frames,duration:format=duration',
                        '-of', 'json', path]).stdout)
    return j


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--master', required=True)
    ap.add_argument('--music', required=True)
    ap.add_argument('--props', required=True)
    ap.add_argument('--out-dir', required=True)
    ap.add_argument('--name', required=True)
    ap.add_argument('--work', default='/tmp/mix_dropout_work')
    ap.add_argument('--bitrate', default='320k')
    a = ap.parse_args()
    os.makedirs(a.work, exist_ok=True)
    os.makedirs(os.path.join(a.out_dir, 'clips'), exist_ok=True)
    W = lambda f: os.path.join(a.work, f)
    py = sys.executable
    run([py, os.path.join(TOOLS, 'mix_dropout_audit.py'), a.master, '--music', a.music, '--props', a.props, '--json', W('audit_before.json')])
    run([py, os.path.join(TOOLS, 'mix_dropout_fix.py'), '--master', a.master, '--music', a.music, '--audit', W('audit_before.json'),
         '--out', W('fixed.wav'), '--report', W('fix.json')])
    fixrep = json.load(open(W('fix.json')))
    pin = probe(a.master)
    ast = [s for s in pin['streams'] if s['codec_type'] == 'audio'][0]
    out_mp4 = os.path.join(a.out_dir, a.name)
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', a.master, '-i', W('fixed.wav'), '-map', '0:v:0', '-map', '1:a:0',
         '-c:v', 'copy', '-c:a', 'aac', '-b:a', a.bitrate, '-ar', str(ast['sample_rate']), '-ac', str(ast['channels']),
         '-map_metadata', '0', '-movflags', '+faststart', out_mp4])
    run([py, os.path.join(TOOLS, 'mix_dropout_audit.py'), out_mp4, '--props', a.props, '--json', W('audit_after.json')])
    pout = probe(out_mp4)
    # sample alignment of the new audio vs the old one (outside the fixed windows they must null to codec noise)
    import numpy as np
    x0, x1 = load(a.master), load(out_mp4)
    n = min(len(x0), len(x1))
    seg = slice(int(20 * SR), int(80 * SR))
    c = np.correlate(x1[seg][2000:-2000].astype(np.float64), x0[seg].astype(np.float64), 'valid')
    lag = int(np.argmax(c)) - 2000
    d = x1[:n].astype(np.float64) - x0[:n].astype(np.float64)
    for f in fixrep['fixes']:
        if f['status'] == 'filled':
            d[int(f['window'][0] * SR):int(f['window'][1] * SR)] = 0
    snr = 10 * np.log10((x0[:n].astype(np.float64) ** 2).sum() / ((d ** 2).sum() + 1e-12))
    clips = []
    for f in fixrep['fixes']:
        t = max(0.0, f['t'] - 4.0)
        tag = f"{int(f['t'] // 60)}m{f['t'] % 60:05.2f}s".replace('.', '_')
        for src, lab in ((a.master, 'before'), (out_mp4, 'after')):
            p = os.path.join(a.out_dir, 'clips', f'{tag}_{lab}.wav')
            run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-t', '8', '-i', src, '-vn', '-c:a', 'pcm_s16le', p])
            clips.append(os.path.relpath(p, a.out_dir))
    ev = {
        'master_in': os.path.basename(a.master), 'master_out': a.name, 'sha256_out': sha256(out_mp4),
        'video_md5_in': stream_md5(a.master, 'v:0'), 'video_md5_out': stream_md5(out_mp4, 'v:0'),
        'duration_in': float(pin['format']['duration']), 'duration_out': float(pout['format']['duration']),
        'audio_in': ast, 'audio_out': [s for s in pout['streams'] if s['codec_type'] == 'audio'][0],
        'loudness_in': loudness(a.master), 'loudness_out': loudness(out_mp4),
        'audio_lag_samples_out_vs_in': lag, 'null_snr_outside_fixes_db': round(float(snr), 1),
        'audit_before': json.load(open(W('audit_before.json')))['dropouts'],
        'audit_after': json.load(open(W('audit_after.json')))['dropouts'],
        'fix': fixrep, 'clips': clips,
    }
    ev['video_stream_identical'] = ev['video_md5_in'] == ev['video_md5_out']
    json.dump(ev, open(os.path.join(a.out_dir, 'evidence.json'), 'w'), indent=1)
    print(json.dumps({k: ev[k] for k in ('master_out', 'video_stream_identical', 'duration_in', 'duration_out', 'loudness_in',
                                          'loudness_out', 'audio_lag_samples_out_vs_in', 'null_snr_outside_fixes_db')}, indent=1))
    print('dropouts before', len(ev['audit_before']), 'after', len(ev['audit_after']))


if __name__ == '__main__':
    main()
