"""QC of a 9:16 launch cut (reuses template/scripts/qc-video.py: probe, loudness, transients, cuts, flat_band, contact sheet).

  python3 -m tools.learn_launch.qc <cut dir>  -> <cut dir>/qc.json + contact-sheet.png

FAIL checks: 1080x1920, >= 30 fps, h264 + aac, -14 LUFS +-1, true peak <= -1 dBTP, duration 20-48 s, the in/out points are not
inside a word, captions = the narration words, no decoder short frames, end card present (last 2 s differ from the clip).
WARN: transients (1-3 frame pops), flat bands, silences > 2.9 s inside the clip part.
Automatic QC is not owner/coach approval and is not a listening test.
"""
import importlib.util
import json
import os
import re
import subprocess
import sys

import numpy as np

from . import props_io as P
from . import reframe as R

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.dirname(os.path.dirname(HERE))
_spec = importlib.util.spec_from_file_location('qcv', os.path.join(WT, 'template', 'scripts', 'qc-video.py'))
QCV = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(QCV)


def silences(mp4, clip_s, thr_db=-45, min_s=2.9):
    e = subprocess.run(['ffmpeg', '-nostats', '-i', mp4, '-vn', '-af', 'silencedetect=n=%ddB:d=%.2f' % (thr_db, min_s), '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: (-?[\d.]+)', e)]
    return [round(s, 2) for s in st if s < clip_s - 0.5]


def dropouts(mp4, t1, thr_db=-55.0, min_ms=40):
    """digital dropouts in the voiced part [0.05, t1]: runs of 10 ms windows below thr_db lasting >= min_ms (same
    criterion as template/learn/tools/mix_dropout_audit.py: < -55 dBFS, >= 40 ms)"""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp4, '-vn', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32)
    win = 480
    n = len(a) // win
    rms = np.sqrt((a[:n * win].reshape(n, win) ** 2).mean(axis=1) + 1e-12)
    db = 20 * np.log10(rms)
    out, run = [], 0
    for i in range(int(0.05 * 100), min(n, int(t1 * 100))):
        if db[i] < thr_db:
            run += 1
        else:
            if run * 10 >= min_ms:
                out.append(round((i - run) / 100, 2))
            run = 0
    if run * 10 >= min_ms:
        out.append(round((min(n, int(t1 * 100)) - run) / 100, 2))
    return out


def run_qc(cut_dir):
    meta = json.load(open([os.path.join(cut_dir, f) for f in os.listdir(cut_dir) if f.endswith('.cut.json')][0]))
    mp4 = meta['mp4']
    tech = QCV.probe(mp4)
    I, TP = QCV.loudness(mp4)
    F = QCV.frames_gray(mp4)
    fps = tech['fps']
    tr, fb = QCV.transients(F, fps), QCV.flat_band(F, fps)
    n = int(meta['episode'].split('-')[1])
    ep, _ = P.load_props(n)
    bound = R.boundary_check(ep, meta['in'], meta['out'])
    clip_n = int(round(meta['clip_s'] * fps))
    end_diff = float(np.abs(F[-5] - F[max(0, clip_n - 5)]).mean()) if len(F) > clip_n else 0.0
    sil = silences(mp4, meta['clip_s'])
    drop = dropouts(mp4, meta['audio']['fade_start'])
    checks = {
        'format': {'pass': tech['width'] == 1080 and tech['height'] == 1920 and tech['fps'] >= 29.9 and tech['vcodec'] == 'h264'
                   and tech['acodec'] == 'aac', **tech},
        'loudness': {'pass': abs(I + 14) <= 1 and TP <= -1, 'I': I, 'TP': TP},
        'duration': {'pass': 20 <= tech['duration'] <= 48, 'clip_s': meta['clip_s'], 'total_s': round(tech['duration'], 2)},
        'no_mid_word_cut': {'pass': not bound, 'problems': bound},
        'captions_match_words': {'pass': not meta['caption_errors'], 'errors': meta['caption_errors']},
        'decoder_complete': {'pass': meta.get('decoder_short_frames', 0) == 0, 'short_frames': meta.get('decoder_short_frames', 0)},
        'no_audio_dropout': {'pass': not drop, 'at_s': drop},
        'end_card_present': {'pass': end_diff > 3.0, 'mean_luma_diff': round(end_diff, 1)},
    }
    warnings = []
    if tr:
        warnings.append({'check': 'transient', 'items': tr})
    if fb:
        warnings.append({'check': 'flat_band', 'items': fb})
    if sil:
        warnings.append({'check': 'silence>2.9s', 'items': sil})
    dur = tech['duration']
    items = [{'t': round(t, 2), 'label': 'clip %.1fs' % t, 'prio': 1} for t in np.linspace(0.4, meta['clip_s'] - 0.3, 11)]
    items.append({'t': round(dur - 1.0, 2), 'label': 'end card', 'prio': 1})
    sheet = os.path.join(cut_dir, 'contact-sheet.png')
    QCV.sheet(mp4, items, sheet)
    rep = {'id': meta['id'], 'result': 'PASS' if all(c['pass'] for c in checks.values()) else 'FAIL', 'checks': checks,
           'warnings': warnings, 'contact_sheet': sheet, 'crop': meta['crop'],
           'not_checked': ['human listening (voice continuity, music level, no bounce SFX)', 'phone-size viewing by a person',
                           'coach review of the teaching claim']}
    json.dump(rep, open(os.path.join(cut_dir, 'qc.json'), 'w'), indent=1)
    return rep


if __name__ == '__main__':
    for d in sys.argv[1:]:
        r = run_qc(d)
        print(json.dumps({'id': r['id'], 'result': r['result'], 'I': r['checks']['loudness']['I'], 'TP': r['checks']['loudness']['TP'],
                          'dur': r['checks']['duration']['total_s'], 'fail': [k for k, c in r['checks'].items() if not c['pass']],
                          'warn': [(w['check'], len(w['items'])) for w in r['warnings']]}))
