#!/usr/bin/env python3
"""E2A Studio V3 technical QC of every delivered video: format, duration, loudness/true peak, black frames, STT of the clean masters (last 10 s)."""
import subprocess, json, glob, os, sys
sys.path.insert(0, '/tmp/studio')
D = os.environ.get('D', '/tmp/v3/deliv')
def probe(f):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,width,height,r_frame_rate,sample_rate:format=duration', '-of', 'json', f], capture_output=True, text=True).stdout)
    v = [s for s in j['streams'] if 'width' in s][0]; a = [s for s in j['streams'] if 'sample_rate' in s]
    return dict(duration=round(float(j['format']['duration']), 2), video=f"{v['codec_name']} {v['width']}x{v['height']} {v['r_frame_rate']}", audio=(a[0]['codec_name'] + ' ' + a[0]['sample_rate']) if a else None)
def loud(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-map', '0:a', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(r.split('I:')[-1].split('LUFS')[0]), float(r.split('Peak:')[-1].split('dBFS')[0])
def black(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-vf', 'blackdetect=d=0.25:pic_th=0.98', '-an', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return r.count('black_start')
import sherpa_onnx, numpy as np
d = '/tmp/studio/sherpa-onnx-whisper-small.en/'
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d + 'small.en-encoder.int8.onnx', decoder=d + 'small.en-decoder.int8.onnx', tokens=d + 'small.en-tokens.txt', num_threads=4)
def stt(f, ss, t):
    a = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), '-t', str(t), '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    s = rec.create_stream(); s.accept_waveform(16000, np.frombuffer(a, np.float32)); rec.decode_stream(s); return s.result.text.strip()
os.makedirs(f'{D}/04_QC', exist_ok=True)
out = {'generated': '2026-12-18', 'note': 'Signal-based checks only. Claude cannot listen: no listening test was done; an owner listening pass is still required.', 'files': {}}
for f in sorted(glob.glob(f'{D}/01_*/*.mp4')):
    k = os.path.basename(f); p = probe(f); r = {**p, 'size_mb': round(os.path.getsize(f)/1e6,1), 'bitrate_mbps': round(os.path.getsize(f)*8/1e6/p['duration'],1)}
    if p['audio']:
        I, P = loud(f); r['integrated_lufs'] = I; r['true_peak_dbfs'] = P; r['loudness_pass'] = (-15 <= I <= -13) and P <= -1.0
    r['black_segments_over_0_25s'] = black(f)
    if True:
        r['stt_first_6s'] = stt(f, 0, 6); r['stt_last_10s'] = stt(f, p['duration'] - 10, 10)
    r['format_pass'] = p['video'].startswith('h264 1080x1920 30/1')
    out['files'][k] = r; print(k, json.dumps(r)[:300])
json.dump(out, open(f'{D}/04_QC/E2A_Studio_V3_Quality_Control.json', 'w'), indent=1)
