#!/usr/bin/env python3
"""Package an audio-only candidate version of an E2A Learn master (V005, 21 Dec 2026). 0 credits.

Two ways to get the new audio:
  remux   the new audio stream already exists (e.g. a V004 A-DROPOUT fix built on the SAME audio as the current version):
          new MP4 = current video stream (copy) + that audio stream (copy). Before muxing it PROVES the premise: the
          current version's audio must null against the fixed audio outside the fixed windows (codec-noise level, lag 0)
          and have the same length, otherwise it refuses.
  wav     a fixed PCM (mix_dropout_fix.py / any splice/limiter output) is AAC-encoded once (same rate/channels) and muxed
          with the current video stream (copy), trimmed to the current audio stream duration.

Then for both: video md5 in == out, loudness / true peak before/after, A-DROPOUT audit before/after (mix_dropout_audit),
null SNR outside the windows, sha256 of the produced file, byte parts (<= 400 MiB) when > 400 MiB + JOIN_PARTS.txt +
.sha256, a before/after listening clip (MP3, 10-20 s, before then 1 s of silence then after), evidence.json.

  python3 learn/tools/audio_candidate.py remux --current SRC --audio-from FIXED.mp4|concat:... --windows 10.17-10.39,...
      --out-dir /mnt/.../E2AL-050_.../V4 --name E2AL-050_..._V4.mp4 [--start 2 --end 400]
  python3 learn/tools/audio_candidate.py wav --current SRC --wav fixed.wav --windows ... --out-dir ... --name ...
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mix_dropout_audit import load, env_db, find_dropouts, SR  # noqa: E402
from mix_dropout_master import loudness, stream_md5, probe, sha256  # noqa: E402

PART = 400 * 1024 * 1024


def run(cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True)


def parse_windows(s):
    out = []
    for w in (s or '').split(','):
        if w.strip():
            a, b = w.split('-')
            out.append((float(a), float(b)))
    return out


def null_outside(x0, x1, windows, pad=0.1):
    """SNR (dB) of x0 vs x1 outside the windows, best lag within +-2000 samples, and the lag."""
    n = min(len(x0), len(x1))
    seg = slice(int(20 * SR), min(n, int(80 * SR)))
    a0, a1 = x0[seg].astype(np.float64), x1[seg].astype(np.float64)
    L = 1 << int(np.ceil(np.log2(len(a0) * 2)))
    cc = np.fft.irfft(np.fft.rfft(a1, L) * np.conj(np.fft.rfft(a0, L)), L)   # cc[k] = sum x1[i+k] x0[i]
    lags = np.r_[0:2001, -2000:0]
    lag = int(lags[np.argmax(cc[lags])])
    d = x1[:n].astype(np.float64) - x0[:n].astype(np.float64)
    for a, b in windows:
        d[max(0, int((a - pad) * SR)):int((b + pad) * SR)] = 0
    snr = 10 * np.log10((x0[:n].astype(np.float64) ** 2).sum() / ((d ** 2).sum() + 1e-12))
    return round(float(snr), 1), lag, len(x0), len(x1)


def split_parts(src, final_path):
    parts, h = [], hashlib.sha256()
    with open(src, 'rb') as f:
        k = 0
        while True:
            b = f.read(PART)
            if not b:
                break
            pp = f'{final_path}.part{k:02d}'
            with open(pp, 'wb') as g:
                g.write(b)
            parts.append(os.path.basename(pp))
            k += 1
    for pp in parts:
        with open(os.path.join(os.path.dirname(final_path), pp), 'rb') as g:
            for b in iter(lambda: g.read(1 << 20), b''):
                h.update(b)
    return parts, h.hexdigest()


def listening_clip(before, after, t, out_mp3, pre=4.5, post=4.5):
    """before (pre+post s) + 1 s silence + after (same span) = 19 s by default, MP3 192k mono."""
    s = max(0.0, t - pre)
    L = pre + post
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f'{s:.3f}', '-t', f'{L:.3f}', '-i', before,
         '-ss', f'{s:.3f}', '-t', f'{L:.3f}', '-i', after,
         '-filter_complex', '[0:a]aresample=48000,aformat=channel_layouts=mono[a];[1:a]aresample=48000,aformat=channel_layouts=mono[b];'
         'anullsrc=r=48000:cl=mono,atrim=0:1[s];[a][s][b]concat=n=3:v=0:a=1[o]', '-map', '[o]', '-c:a', 'libmp3lame', '-b:a', '192k', out_mp3])
    return {'file': os.path.basename(out_mp3), 'span_s': [round(s, 2), round(s + L, 2)], 'layout': f'{L:.0f} s BEFORE + 1 s silence + {L:.0f} s AFTER'}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mode', choices=['remux', 'wav'])
    ap.add_argument('--current', required=True, help='current version master (file or concat:part0|part1...)')
    ap.add_argument('--audio-from', help='remux: file whose audio stream is copied')
    ap.add_argument('--wav', help='wav: fixed PCM to encode')
    ap.add_argument('--windows', default='', help='changed audio windows a-b,c-d (s)')
    ap.add_argument('--clip-at', type=float, nargs='*', help='listening clip centres (default: first window)')
    ap.add_argument('--words', help='props / words JSON: the audit span = first word - 0.2 .. last word + 0.2 (as mix_dropout_audit)')
    ap.add_argument('--start', type=float, default=1.0, help='audit start (s) when no --words')
    ap.add_argument('--end', type=float, help='audit end (s)')
    ap.add_argument('--min-snr', type=float, default=30.0)
    ap.add_argument('--bitrate', default='320k')
    ap.add_argument('--out-dir', required=True)
    ap.add_argument('--name', required=True)
    ap.add_argument('--work', default='/tmp/libfix/cand')
    a = ap.parse_args()
    os.makedirs(a.work, exist_ok=True)
    os.makedirs(a.out_dir, exist_ok=True)
    win = parse_windows(a.windows)
    pin = probe(a.current)
    ast = [s for s in pin['streams'] if s['codec_type'] == 'audio'][0]
    x0 = load(a.current)
    ev = {'mode': a.mode, 'current': a.current, 'windows': win}
    if a.mode == 'remux':
        xf = load(a.audio_from)
        snr, lag, n0, n1 = null_outside(x0, xf, win)
        ev['premise_null_snr_db'], ev['premise_lag'], ev['premise_len'] = snr, lag, [n0, n1]
        if snr < a.min_snr or lag != 0 or abs(n0 - n1) > 2048:
            ev['refused'] = 'current audio does not match the fixed audio outside the windows'
            print(json.dumps(ev, indent=1))
            sys.exit(2)
    out_local = os.path.join(a.work, a.name)
    if a.mode == 'remux':
        run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', a.current, '-i', a.audio_from, '-map', '0:v:0', '-map', '1:a:0',
             '-c', 'copy', '-map_metadata', '0', '-movflags', '+faststart', out_local])
    else:
        run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', a.current, '-t', str(ast['duration']), '-i', a.wav, '-map', '0:v:0', '-map', '1:a:0',
             '-c:v', 'copy', '-c:a', 'aac', '-b:a', a.bitrate, '-ar', str(ast['sample_rate']), '-ac', str(ast['channels']),
             '-map_metadata', '0', '-movflags', '+faststart', out_local])
    x1 = load(out_local)
    snr, lag, n0, n1 = null_outside(x0, x1, win)
    pout = probe(out_local)
    end = a.end if a.end is not None else len(x0) / SR - 3.0
    if a.words:
        from mix_dropout_audit import words_of
        w = words_of(a.words)
        a.start, end = w[0]['start'] - 0.2, w[-1]['end'] + 0.2
    d0 = find_dropouts(env_db(x0), start_s=a.start, end_s=end)
    d1 = find_dropouts(env_db(x1), start_s=a.start, end_s=end)
    ev.update({
        'name': a.name, 'sha256_out': sha256(out_local),
        'video_md5_in': stream_md5(a.current, 'v:0'), 'video_md5_out': stream_md5(out_local, 'v:0'),
        'audio_md5_out': stream_md5(out_local, 'a:0'),
        'duration_in': float(pin['format']['duration']), 'duration_out': float(pout['format']['duration']),
        'frames_in': next(s.get('nb_frames') for s in pin['streams'] if s['codec_type'] == 'video'),
        'frames_out': next(s.get('nb_frames') for s in pout['streams'] if s['codec_type'] == 'video'),
        'loudness_in': loudness(a.current), 'loudness_out': loudness(out_local),
        'null_snr_outside_windows_db': snr, 'lag_out_vs_in': lag,
        'dropouts_before': d0, 'dropouts_after': d1, 'audit_span': [a.start, round(end, 2)],
    })
    if a.mode == 'remux':
        ev['audio_md5_source'] = stream_md5(a.audio_from, 'a:0')
        ev['audio_stream_copied'] = ev['audio_md5_source'] == ev['audio_md5_out']
    ev['video_stream_identical'] = ev['video_md5_in'] == ev['video_md5_out']
    centres = a.clip_at or ([win[0][0]] if win else [])
    ev['clips'] = []
    for t in centres:
        tag = f"{int(t // 60)}m{t % 60:04.1f}s".replace('.', '_')
        ev['clips'].append(listening_clip(a.current, out_local, t, os.path.join(a.out_dir, f'listen_{tag}_before_after.mp3')))
    final = os.path.join(a.out_dir, a.name)
    if os.path.getsize(out_local) <= PART:
        shutil.copyfile(out_local, final)
        ev['delivered_parts'] = None
        ev['sha256_delivered_copy'] = sha256(final)
    else:
        parts, h = split_parts(out_local, final)
        ev['delivered_parts'] = parts
        ev['sha256_delivered_copy'] = h
        open(os.path.join(a.out_dir, 'JOIN_PARTS.txt'), 'w').write(
            f"cat {' '.join(parts)} > {a.name}\nsha256sum {a.name}   # expected {ev['sha256_out']}\n")
        open(final + '.sha256', 'w').write(f"{ev['sha256_out']}  {a.name}\n")
    ev['delivered_copy_ok'] = ev['sha256_delivered_copy'] == ev['sha256_out']
    json.dump(ev, open(os.path.join(a.out_dir, 'evidence_v005.json'), 'w'), indent=1)
    if ev['delivered_copy_ok']:
        os.remove(out_local)
    keys = ('name', 'video_stream_identical', 'audio_stream_copied', 'delivered_copy_ok', 'duration_in', 'duration_out', 'frames_in',
            'frames_out', 'loudness_in', 'loudness_out', 'null_snr_outside_windows_db', 'lag_out_vs_in', 'premise_null_snr_db')
    print(json.dumps({k: ev.get(k) for k in keys}, indent=1))
    print('dropouts before', len(d0), 'after', len(d1))


if __name__ == '__main__':
    main()
