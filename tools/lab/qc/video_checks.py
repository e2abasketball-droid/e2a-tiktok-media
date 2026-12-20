"""E2A QC V2 - editing / render checks on a finished MP4 (+ optional props and audio stems). Pure numpy on frames that
ffmpeg decodes to a small grey (and a small RGB) raster; never re-encodes, never writes next to the input.

Checks: BLACK_FRAMES, FROZEN_FRAMES, REPEAT / DOUBLE_LOOP (frame-signature autocorrelation), DURATION, DARK_FLOOR,
BRIGHT_DISC (ceiling-light blob), FLAT_OCCLUDER (camera inside an object), SAFE_AREA (props text boxes), LOUDNESS,
TRUE_PEAK, AUDIO_END_CUT, VOICE_TAIL, VOICE_SILENCE, VOICE_HARD_CUT.
"""
import json
import re
import subprocess

import numpy as np

from limits import LIMITS as L

GW, GH = 72, 128       # grey analysis raster (9:16)


def F(cls, check, t0, t1, value, limit, note=''):
    return {'cls': cls, 'check': check, 'player': None, 't0': round(float(t0), 3), 't1': round(float(t1), 3),
            'value': round(float(value), 3) if isinstance(value, (int, float, np.floating)) else value,
            'limit': limit, 'note': note, 'source': 'qc2'}


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height,r_frame_rate,nb_frames:format=duration',
                          '-of', 'json', path], capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    v = next(s for s in j['streams'] if s['codec_type'] == 'video')
    num, den = v['r_frame_rate'].split('/')
    return {'w': v['width'], 'h': v['height'], 'fps': float(num) / float(den), 'duration': float(j['format']['duration']),
            'audio': any(s['codec_type'] == 'audio' for s in j['streams'])}


def frames(path, w=GW, h=GH, pix='gray'):
    ch = 1 if pix == 'gray' else 3
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'scale={w}:{h}:flags=area', '-f', 'rawvideo', '-pix_fmt', pix, '-'],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8)
    n = len(a) // (w * h * ch)
    return a[:n * w * h * ch].reshape(n, h, w) if ch == 1 else a[:n * w * h * ch].reshape(n, h, w, 3)


def runs(mask, min_len=1):
    out, i, n = [], 0, len(mask)
    while i < n:
        if mask[i]:
            j = i
            while j + 1 < n and mask[j + 1]:
                j += 1
            if j - i + 1 >= min_len:
                out.append((i, j))
            i = j + 1
        else:
            i += 1
    return out


def black(G, fps):
    m = G.reshape(len(G), -1).mean(1)
    res = []
    for i0, i1 in runs(m < L['black_luma']):
        edge = i0 == 0 or i1 == len(G) - 1
        res.append(F('HEURISTIC' if edge else 'ERROR', 'BLACK_FRAMES', i0 / fps, i1 / fps, i1 - i0 + 1, 0,
                     f'{i1 - i0 + 1} black frame(s) (mean luma {m[i0:i1 + 1].min():.1f})' + (' at the video edge (fade? loop seam?)' if edge else '')))
    return res


def frozen(G, fps, planned=()):
    d = np.abs(np.diff(G.astype(np.int16), axis=0)).reshape(len(G) - 1, -1).mean(1)
    res = []
    for i0, i1 in runs(d < L['frozen_diff'], int(L['frozen_min'] * fps)):
        a, b = i0 / fps, (i1 + 1) / fps
        if any(pa - 0.1 <= a and b <= pb + 0.1 for pa, pb in planned):
            continue
        res.append(F('HEURISTIC', 'FROZEN_FRAMES', a, b, b - a, L['frozen_min'],
                     'identical frames: intended freeze or stuck render? (human: confirm it is planned)'))
    return res


def signatures(G):
    """16x9-ish block means, zero-mean per frame (robust to global fades)"""
    n = len(G)
    s = G.reshape(n, 16, GH // 16, 8, GW // 8).mean((2, 4)).reshape(n, -1).astype(np.float32)
    return s - s.mean(1, keepdims=True)


def repeats(G, fps):
    """Autocorrelation of frame signatures: for every lag >= 1 s, the longest run of frames i whose signature matches
    frame i+lag while the content moves. A run covering >= 40 % of the video at a lag near half the length is a
    double-loop file (ERROR); any other moving repeat >= 2 s is HEURISTIC (replays can be intentional)."""
    S = signatures(G)
    n = len(S)
    h = max(1, int(0.5 * fps))       # content must change within half a second (a freeze matching itself is not a repeat)
    idx = np.minimum(np.arange(n) + h, n - 1)
    moving = np.abs(S[idx] - S).mean(1) > 1.0
    best = []
    for lag in range(int(fps), n - int(L['repeat_min'] * fps)):
        d = np.abs(S[lag:] - S[:-lag]).mean(1)
        m = (d < 1.5) & moving[:n - lag]
        if m.sum() < L['repeat_min'] * fps * 0.6:
            continue
        # allow 2-frame holes inside a run (encoder noise)
        rr = runs(m)
        merged = []
        for a, b in rr:
            if merged and a - merged[-1][1] <= 3:
                merged[-1] = (merged[-1][0], b)
            else:
                merged.append((a, b))
        for a, b in merged:
            if (b - a + 1) >= L['repeat_min'] * fps:
                best.append((b - a + 1, lag, a))
    best.sort(reverse=True)
    res, used = [], []
    for ln, lag, a in best:
        if any(abs(lag - l2) < fps and abs(a - a2) < ln for l2, a2 in used):
            continue
        used.append((lag, a))
        share = ln / n
        dbl = share >= L['double_loop_share'] and abs(lag - n / 2) <= 0.1 * n
        res.append(F('ERROR' if dbl else 'HEURISTIC', 'DOUBLE_LOOP' if dbl else 'REPEAT', a / fps, (a + ln) / fps, ln / fps, L['repeat_min'],
                     f'{ln / fps:.1f} s at {a / fps:.1f} s repeat {lag / fps:.1f} s later ({share * 100:.0f} % of the video)'
                     + (': the file contains the edit twice (single-cycle FINAL rule, 17 Dec)' if dbl else ' (replay? check intent)')))
        if len(res) >= 5:
            break
    return res


def duration(info, target=None, tol=0.5, rng=None):
    d = info['duration']
    if rng:
        lo, hi = rng
        ok = lo - 1e-3 <= d <= hi + 1e-3
        return [] if ok else [F('ERROR', 'DURATION', 0, d, d, f'{lo}-{hi} s', f'duration {d:.2f} s outside the brief range')]
    if target is None:
        return [F('HUMAN', 'DURATION', 0, d, d, None, f'duration {d:.2f} s: no target given, confirm against the brief')]
    return [] if abs(d - target) <= tol else [F('ERROR', 'DURATION', 0, d, d, f'{target}+-{tol}', f'duration {d:.2f} s vs target {target} s')]


def render_artifacts(RGB, fps, step=None):
    """DARK_FLOOR (court band dark while the frame is not black), BRIGHT_DISC (a big round near-white blob in the top band:
    the ceiling-light disc artefact), FLAT_OCCLUDER (most of the frame without texture: camera inside the backboard /
    an object). All HEURISTIC: graphics plates and title cards can trigger them, a human confirms."""
    n = len(RGB)
    step = step or max(1, int(fps / 3))
    res = []
    dark, disc, flat = [], [], []
    for i in range(0, n, step):
        f = RGB[i].astype(np.float32)
        y = 0.2126 * f[..., 0] + 0.7152 * f[..., 1] + 0.0722 * f[..., 2]
        h, w = y.shape
        if y.mean() < L['black_luma']:
            continue
        band = y[int(0.30 * h):int(0.70 * h)]
        if band.mean() < 28 and y[:int(0.2 * h)].mean() > 40:
            dark.append(i)
        top = y[:int(0.35 * h)]
        sat = f[:int(0.35 * h)].max(-1) - f[:int(0.35 * h)].min(-1)
        m = (top > 235) & (sat < 25)
        if m.mean() > 0.02:
            ys, xs = np.nonzero(m)
            # largest blob = the connected component of the brightest-centred bounding box, approx via fill ratio
            bh, bw = ys.max() - ys.min() + 1, xs.max() - xs.min() + 1
            fill = m.sum() / (bh * bw)
            if 0.55 < fill < 0.95 and 0.5 < bw / bh < 2.0 and m.sum() > 0.02 * top.size:
                disc.append(i)
        gy = np.abs(np.diff(y, axis=0))[:, :-1] + np.abs(np.diff(y, axis=1))[:-1]
        hh, ww = (gy.shape[0] // 8) * 8, (gy.shape[1] // 8) * 8
        blocks = gy[:hh, :ww].reshape(hh // 8, 8, ww // 8, 8).mean((1, 3))
        if (blocks < 1.0).mean() > 0.6:
            flat.append(i)
    for name, idx, note in (('DARK_FLOOR', dark, 'court band almost black while the frame is lit (black floor / missing texture?)'),
                            ('BRIGHT_DISC', disc, 'large round near-white blob in the top band (ceiling light disc artefact?)'),
                            ('FLAT_OCCLUDER', flat, 'most of the frame has no texture (camera inside the backboard / an object? or a plain card)')):
        if not idx:
            continue
        groups = []
        for i in idx:
            if groups and i - groups[-1][1] <= step:
                groups[-1][1] = i
            else:
                groups.append([i, i])
        for a, b in groups:
            res.append(F('HEURISTIC', name, a / fps, (b + step) / fps, (b - a + step) / fps, None, note))
    return res


# ------------------------------------------------------------------ props: text boxes vs safe area
def text_boxes(props, W=1080, H=1920):
    """best effort: every dict with a numeric 'y' and text ('text' or 'lines'); height = lines * size * 1.05 (+ kicker),
    width estimated from the longest line (Anton ~0.5 em per char, Inter ~0.55). Subtitles (subsV4) use props.subY."""
    boxes = []

    def walk(o, path):
        if isinstance(o, dict):
            txt = o.get('lines') or ([o['text']] if isinstance(o.get('text'), str) else None)
            if txt and isinstance(o.get('y'), (int, float)):
                size = float(o.get('size', 48))
                nlines = len(txt)
                hgt = nlines * size * 1.05 + (size * 0.45 if o.get('kicker') else 0)
                wid = max(len(s) for s in txt) * size * 0.52
                x = o.get('x')
                x0 = (W - wid) / 2 if x is None else float(x) - wid / 2
                boxes.append({'path': path, 'from': o.get('from'), 'to': o.get('to'), 'text': ' / '.join(txt)[:60],
                              'y0': float(o['y']), 'y1': float(o['y']) + hgt, 'x0': x0, 'x1': x0 + wid})
            for k, v in o.items():
                walk(v, f'{path}.{k}')
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, f'{path}[{i}]')

    walk(props, 'props')
    sy = props.get('subY') if isinstance(props, dict) else None
    for i, s in enumerate((props.get('subsV4') or []) if isinstance(props, dict) else []):
        if sy and isinstance(s.get('text'), str):
            size = 56.0
            nl = 2 if len(s['text']) > 26 else 1
            boxes.append({'path': f'props.subsV4[{i}]', 'from': s.get('from'), 'to': s.get('to'), 'text': s['text'][:60],
                          'y0': float(sy) - size * nl / 2, 'y1': float(sy) + size * nl / 2, 'x0': (W - len(s['text']) * 30) / 2,
                          'x1': (W + len(s['text']) * 30) / 2})
    return boxes


def safe_area(props, W=1080, H=1920):
    res = []
    for b in text_boxes(props, W, H):
        why = []
        if b['y0'] < L['safe_top']:
            why.append(f'top {b["y0"]:.0f} px < {L["safe_top"]}')
        if b['y1'] > L['safe_bottom']:
            why.append(f'bottom {b["y1"]:.0f} px > {L["safe_bottom"]}')
        if b['x0'] < L['safe_side'] or b['x1'] > W - L['safe_side']:
            why.append(f'x {b["x0"]:.0f}-{b["x1"]:.0f} px beyond the {L["safe_side"]} px side margin (estimated width)')
        if why:
            res.append(F('HEURISTIC', 'SAFE_AREA', b['from'] or 0, b['to'] or 0, b['y0'], f'{L["safe_top"]}-{L["safe_bottom"]}',
                         f'"{b["text"]}" {"; ".join(why)} ({b["path"]}; box estimated from props, check the frame)'))
    return res


# ------------------------------------------------------------------ audio
def loudness(path):
    p = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-filter_complex', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True)
    tail = p.stderr[p.stderr.rfind('Summary:'):]
    I = re.search(r'I:\s+(-?[\d.]+) LUFS', tail)
    TP = re.search(r'Peak:\s+(-?[\d.]+|-inf) dBFS', tail)
    if not I:
        return [F('HUMAN', 'LOUDNESS', 0, 0, 0, None, 'loudness could not be measured')], None
    i, tp = float(I.group(1)), float(TP.group(1)) if TP and TP.group(1) != '-inf' else -99.0
    res = []
    if abs(i - L['lufs_target']) > L['lufs_tol'] + 1e-6:
        res.append(F('ERROR', 'LOUDNESS', 0, 0, i, f'{L["lufs_target"]}+-{L["lufs_tol"]}', 'integrated LUFS (owner rule 10)'))
    if tp > L['true_peak_max']:
        res.append(F('ERROR', 'TRUE_PEAK', 0, 0, tp, L['true_peak_max'], 'dBTP (owner rule 10)'))
    return res, {'lufs': i, 'true_peak': tp}


def pcm(path, sr=16000):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0, sr


def rms_db(x, sr, win=0.01):
    n = int(sr * win)
    m = len(x) // n
    r = np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(1) + 1e-12)
    return 20 * np.log10(r), win


def audio_end(path):
    x, sr = pcm(path)
    if len(x) == 0:
        return []
    db, win = rms_db(x, sr)
    last = db[-3:].max()
    if last > -35:
        return [F('HEURISTIC', 'AUDIO_END_CUT', len(x) / sr - 0.03, len(x) / sr, last, -35,
                  'audio still loud in the last 30 ms: word / music cut by the end of the file? (fade or tail missing)')]
    return []


def voice(path, program_dur=None):
    """VOICE_TAIL (ERROR), VOICE_SILENCE (> 2.9 s, HEURISTIC), VOICE_HARD_CUT (speech level falls > 30 dB in 10 ms
    = a splice through a word, HEURISTIC) on the dry/processed voice stem."""
    x, sr = pcm(path)
    db, win = rms_db(x, sr)
    act = db > -40
    res = []
    if not act.any():
        return [F('ERROR', 'VOICE_TAIL', 0, 0, 0, None, 'voice stem is silent')]
    last = (np.nonzero(act)[0][-1] + 1) * win
    end = program_dur or len(x) / sr
    if end - last < L['voice_tail']:
        res.append(F('ERROR', 'VOICE_TAIL', last, end, end - last, L['voice_tail'], 'last word ends too close to the program end (clipped word)'))
    first = np.nonzero(act)[0][0] * win
    for i0, i1 in runs(~act[int(first / win):int(last / win)]):
        dur = (i1 - i0 + 1) * win
        if dur > L['silence_max']:
            res.append(F('HEURISTIC', 'VOICE_SILENCE', first + i0 * win, first + (i1 + 1) * win, dur, L['silence_max'], 'no voice'))
    for i in range(1, len(db)):
        if db[i - 1] > -24 and db[i] < -60:
            res.append(F('HEURISTIC', 'VOICE_HARD_CUT', i * win, i * win, db[i - 1] - db[i], 30, 'speech stops in 10 ms (splice through a word?)'))
    return res
