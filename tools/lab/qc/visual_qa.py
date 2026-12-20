#!/usr/bin/env python3
"""E2A Visual QA on a rendered MP4 (Innovation Lab S2, team H qa3). ONE streamed decode (540x960 RGB) of the video, and
optionally of its CLEAN twin (same edit without subtitles / titles), measures:

  LOCAL_BLINK         track-free overlay flicker: a screen tile whose marker pixels (white or saturated colour) appear or
                      vanish for ONE frame, >= 3 times in 1 s. Period-locked runs (same interval, >= 6 events, e.g. the
                      1-of-4 render-tab pattern of THE LAST MAN V002) = ERROR; other runs = HEURISTIC. No ring track needed
                      (overlay_flicker.py track remains the exact tool when a track exists).
  LOCAL_DROPOUT       a marker tile that loses > 70 % of its pixels for 2-10 frames and comes back to the same level (HEURISTIC)
  GLITCH_FRAME        a single frame that differs from both neighbours while they match each other (ERROR: a flash frame)
  CUTS                measured hard cuts; with --cuts (planned edit points) an unplanned cut = HEURISTIC UNPLANNED_CUT
  SOFT_SPAN           sharpness (Laplacian variance) < 45 % of the reel median for > 1 s: excessive zoom / resolution loss
  BLACK / FROZEN      reused from video_checks.py on the same decode (no second pass)
  with --clean (burned-in text = MASTER - CLEAN, OCR-free):
  SUB_TOO_SHORT       a text group on screen < 0.7 s                                 HEURISTIC
  SUB_TOO_SMALL       text line height < 2.0 % of the frame height (< 38 px at 1920) HEURISTIC
  SUB_CUT             text pixels touching the frame edge (clipped) = ERROR; within 1 % of the edge = HEURISTIC
  SUB_SAFE_AREA       text inside the platform UI bands (top 6 %, bottom 14 %, right 12 % of the lower half)   HEURISTIC
  SUB_CONTRAST        WCAG ratio text vs the clean pixels it covers < 3:1 for a text group (large-text AA)    HEURISTIC
  with --srt:         SRT_CUE_SHORT (< 0.7 s), SRT_READING_SPEED (> 20 chars/s)      HEURISTIC

  python3 -I tools/lab/qc/visual_qa.py MASTER.mp4 [--clean CLEAN.mp4] [--srt S.srt] [--cuts 8.25 13.1 ...] --out rep.json
Exit code 1 when an ERROR is found.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import video_checks as VC  # noqa: E402

SRC = 'visual_qa.py'
W, H, T = 540, 960, 30          # analysis raster (half of 1080x1920) and blink tile size
RY = np.linspace(0, H // 4 - 1, VC.GH).round().astype(int)   # video_checks grey raster (72x128) sampled from a 4x box mean
RX = np.linspace(0, W // 4 - 1, VC.GW).round().astype(int)


def X(cls, check, note, t0=0, t1=0, value=None, limit=None):
    return {'cls': cls, 'check': check, 'player': None, 't0': round(float(t0), 3), 't1': round(float(t1), 3), 'value': value,
            'limit': limit, 'note': note, 'source': SRC}


def stream(path, w=W, h=H):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'scale={w}:{h}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         stdout=subprocess.PIPE)
    n = w * h * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    p.wait()


def marker_masks(f):
    """white (bright, unsaturated) and saturated-colour (coral / gold / cyan rings) pixel masks"""
    g = f.astype(np.int16)
    mx, mn = g.max(-1), g.min(-1)
    white = (mx >= 150) & ((mx - mn) <= 0.2 * mx)
    colour = (mx >= 120) & ((mx - mn) >= 0.55 * mx)
    return white, colour


def lum(f):
    """relative luminance (WCAG) of uint8 RGB"""
    c = f.astype(np.float32) / 255.0
    c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def lap_var(gray):
    g = gray.astype(np.float32)
    L = 4 * g[1:-1, 1:-1] - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
    return float(L.var())


def measure(path, clean=None):
    """one pass: per-frame series + text stats (if clean)"""
    it_c = stream(clean) if clean else None
    tw, tc, small, sharp, txt = [], [], [], [], []
    for f in stream(path):
        wm, cm = marker_masks(f)
        tw.append(wm.reshape(H // T, T, W // T, T).sum((1, 3)).astype(np.float32))
        tc.append(cm.reshape(H // T, T, W // T, T).sum((1, 3)).astype(np.float32))
        gray = (0.299 * f[..., 0] + 0.587 * f[..., 1] + 0.114 * f[..., 2])
        small.append(gray.reshape(H // 4, 4, W // 4, 4).mean((1, 3))[np.ix_(RY, RX)].astype(np.uint8))
        sharp.append(lap_var(gray))
        if it_c is not None:
            c = next(it_c, None)
            if c is None:
                txt.append(None)
                continue
            d = np.abs(f.astype(np.int16) - c.astype(np.int16)).max(-1) > 60
            n = int(d.sum())
            if n < 40:
                txt.append({'n': n})
                continue
            rows = np.nonzero(d.sum(1) >= 3)[0]
            cols = np.nonzero(d.sum(0) >= 2)[0]
            if len(rows) == 0 or len(cols) == 0:
                txt.append({'n': n})
                continue
            # text lines = runs of rows with ink (gap > 4 rows splits lines)
            lines, s0 = [], rows[0]
            for a, b in zip(rows[:-1], rows[1:]):
                if b - a > 4:
                    lines.append((s0, a))
                    s0 = b
            lines.append((s0, rows[-1]))
            lines = [(a, b) for a, b in lines if b - a >= 3]
            lm, lc = lum(f[d]), lum(c[d])
            top = lm >= np.median(lm)                       # the text body (brightest half: outline/shadow excluded)
            ratio = (float(lm[top].mean()) + 0.05) / (float(lc[top].mean()) + 0.05) if top.any() else None
            if ratio is not None and ratio < 1:
                ratio = 1 / ratio
            dark = lm < 0.8 * lc                              # shadow / outline pixels drawn darker than the floor
            r_out = ((float(lm[top].mean()) + 0.05) / (float(lm[dark].mean()) + 0.05)) if dark.mean() > 0.15 and top.any() else None
            sig = d[::8, ::8]
            txt.append({'n': n, 'y0': int(rows[0]), 'y1': int(rows[-1]), 'x0': int(cols[0]), 'x1': int(cols[-1]),
                        'line_h': [int(b - a + 1) for a, b in lines], 'contrast': ratio, 'contrast_outline': r_out, 'sig': np.packbits(sig).tobytes().hex(),
                        'edge': bool(d[:, 0].any() or d[:, -1].any() or d[-1, :].any() or d[0, :].any())})
    return {'tw': np.array(tw), 'tc': np.array(tc), 'small': np.array(small), 'sharp': np.array(sharp), 'txt': txt}


# ------------------------------------------------------------------ overlay flicker without a track
def spikes(S, amin=25, rel=0.5):
    a, p, n = S[1:-1], S[:-2], S[2:]
    hi, lo = np.maximum(p, n), np.minimum(p, n)
    up = (a - hi > amin) & (a - hi > rel * a)
    dn = (lo - a > amin) & (lo - a > rel * lo)
    E = np.zeros(S.shape, bool)
    E[1:-1] = up | dn
    return E


def local_blink(M, fps, cuts_f=()):
    out, spans_all = [], []
    for name, S in (('white', M['tw']), ('colour', M['tc'])):
        E = spikes(S)
        for c in cuts_f:                                    # a hard cut makes every tile step: not a blink
            E[max(0, c - 1):c + 2] = False
        ev = defaultdict(list)
        for f, y, x in zip(*np.nonzero(E)):
            ev[(int(y), int(x))].append(int(f))
        hits = []                                           # (frame, tile) of every event inside a >=3-in-1-s window
        for k, v in ev.items():
            v = np.array(v)
            keep = set()
            for i in range(len(v)):
                j = np.searchsorted(v, v[i] + int(fps))
                if j - i >= 3:
                    keep.update(v[i:j].tolist())
            hits += [(f, k) for f in sorted(keep)]
        hits.sort()
        spans = []
        for f, k in hits:
            if spans and f - spans[-1]['f1'] <= fps:
                s = spans[-1]
                s['f1'] = f
                s['frames'].append(f)
                s['tiles'].add(k)
            else:
                spans.append({'f0': f, 'f1': f, 'frames': [f], 'tiles': {k}})
        for s in spans:
            fr = sorted(set(s['frames']))
            iv = np.diff(fr)
            dom, share = (int(np.bincount(iv).argmax()), float((iv == np.bincount(iv).argmax()).mean())) if len(iv) else (0, 0.0)
            periodic = len(fr) >= 6 and share >= 0.6 and 2 <= dom <= 8
            cls = 'ERROR' if periodic else 'HEURISTIC'
            tiles = sorted(s['tiles'])
            cx = np.mean([k[1] for k in tiles]) * T * 2 + T
            cy = np.mean([k[0] for k in tiles]) * T * 2 + T
            note = (f'{name} marker pixels blink in {len(fr)} frames f{fr[0]}-f{fr[-1]} around ({cx:.0f},{cy:.0f}) px of 1080x1920; '
                    f'dominant interval {dom} frames ({share:.0%})' + (' = period-locked (render-tab pattern)' if periodic else ''))
            if len(fr) >= 4 or periodic:
                out.append(X(cls, 'LOCAL_BLINK', note, fr[0] / fps, fr[-1] / fps, len(fr), 3))
            spans_all.append({'mask': name, 'f0': fr[0], 'f1': fr[-1], 'n': len(fr), 'interval': dom, 'share': round(share, 2),
                              'periodic': periodic, 'reported': len(fr) >= 4 or periodic})
    return out, spans_all


def local_dropout(M, fps, cuts_f=(), kmin=2, kmax=10):
    out = []
    S = M['tc']
    n = len(S)
    base = S.reshape(n, -1)
    for j in range(base.shape[1]):
        if j // (W // T) < int(0.2 * (H // T)):
            continue                                        # top band: stands and animated titles, not floor markers
        s = base[:, j]
        i = 3
        while i < n - 3:
            pre = s[i - 3:i].mean()
            if pre < 40 or s[i] > 0.3 * pre:
                i += 1
                continue
            k = i
            while k < n and s[k] <= 0.3 * pre and k - i <= kmax:
                k += 1
            if kmin <= k - i <= kmax and k + 3 <= n:
                post = s[k:k + 3].mean()
                if 0.6 <= post / pre <= 1.6 and not any(i - 2 <= c <= k + 2 for c in cuts_f):
                    out.append(X('HEURISTIC', 'LOCAL_DROPOUT', f'colour marker tile {divmod(j, W // T)} loses {1 - s[i:k].mean() / pre:.0%} '
                                 f'of its pixels for {k - i} frames (f{i}-f{k - 1}) and comes back', i / fps, (k - 1) / fps, k - i, kmin))
            i = k + 1
    # merge same-time tiles
    merged = []
    for f in sorted(out, key=lambda r: r['t0']):
        if merged and abs(f['t0'] - merged[-1]['t0']) < 0.1:
            continue
        merged.append(f)
    return merged


# ------------------------------------------------------------------ cuts, glitches, sharpness
def temporal(M, fps, planned=None):
    G = M['small'].astype(np.float32)
    d1 = np.abs(np.diff(G, axis=0)).mean((1, 2))            # d1[i] = |f[i+1]-f[i]|
    out, cuts = [], []
    med = np.median(d1) + 0.5
    for i in range(1, len(d1) - 1):
        a, b = d1[i - 1], d1[i]                            # frame i vs its neighbours
        skip = float(np.abs(G[i + 1] - G[i - 1]).mean())
        if a > 10 and b > 10 and skip < 0.3 * min(a, b):
            out.append(X('ERROR', 'GLITCH_FRAME', f'frame {i} differs from both neighbours ({a:.1f}, {b:.1f}) while they match ({skip:.1f}): '
                         'one-frame flash', i / fps, i / fps, round(min(a, b), 1), 10))
    for i in range(len(d1)):
        lo, hi = max(0, i - 8), min(len(d1), i + 9)
        loc = np.median(np.r_[d1[lo:i], d1[i + 1:hi]]) if hi - lo > 1 else med
        if d1[i] > max(18.0, 5 * loc):
            cuts.append(round((i + 1) / fps, 3))
    if planned is not None:
        for c in cuts:
            if not any(abs(c - p) <= 0.1 for p in planned):
                out.append(X('HEURISTIC', 'UNPLANNED_CUT', f'hard cut at {c:.2f} s not in the edit plan', c, c))
    sh = M['sharp']
    medv = float(np.median(sh))
    for i0, i1 in VC.runs(sh < 0.45 * medv, int(fps)):
        out.append(X('HEURISTIC', 'SOFT_SPAN', f'sharpness {np.median(sh[i0:i1 + 1]):.0f} < 45 % of the reel median {medv:.0f} for '
                     f'{(i1 - i0 + 1) / fps:.1f} s (zoom / resolution loss / blur)', i0 / fps, i1 / fps, round(float(np.median(sh[i0:i1 + 1])), 1),
                     round(0.45 * medv, 1)))
    return out, cuts, {'sharpness_median': round(medv, 1), 'sharpness_p10': round(float(np.percentile(sh, 10)), 1),
                       'frame_diff_median': round(float(np.median(d1)), 2)}


# ------------------------------------------------------------------ burned-in text
def text_groups(txt, fps):
    """group consecutive text frames with the same layout signature (a phrase on screen)"""
    groups, cur = [], None
    for i, s in enumerate(txt):
        has = s is not None and 'y0' in s
        if not has:
            if cur:
                groups.append(cur)
                cur = None
            continue
        sig = np.unpackbits(np.frombuffer(bytes.fromhex(s['sig']), np.uint8))
        if cur is not None:
            inter = (sig & cur['sig']).sum()
            uni = (sig | cur['sig']).sum()
            if uni and inter / uni >= 0.5:
                cur['f1'] = i
                cur['rows'].append(s)
                cur['sig'] = sig
                continue
            groups.append(cur)
        cur = {'f0': i, 'f1': i, 'rows': [s], 'sig': sig}
    if cur:
        groups.append(cur)
    # fade-in / fade-out / word-by-word frames make 1-3 frame groups: merge them into the touching group (same phrase)
    merged = []
    for g in groups:
        if merged and g['f0'] == merged[-1]['f1'] + 1 and (g['f1'] - g['f0'] < 4 or merged[-1]['f1'] - merged[-1]['f0'] < 4):
            merged[-1]['f1'] = g['f1']
            merged[-1]['rows'] += g['rows']
        else:
            merged.append(g)
    return merged


def text_checks(txt, fps, short=0.7, min_h=0.02):
    out = []
    groups = text_groups(txt, fps)
    Hfull = 1920
    for g in groups:
        dur = (g['f1'] - g['f0'] + 1) / fps
        rows = g['rows']
        t0, t1 = g['f0'] / fps, (g['f1'] + 1) / fps
        if dur < short and 0 < g['f0'] and g['f1'] < len(txt) - 1:
            out.append(X('HEURISTIC', 'SUB_TOO_SHORT', f'text group on screen {dur:.2f} s (< {short} s): unreadable', t0, t1, round(dur, 2), short))
        lh = [h for r in rows for h in r['line_h']]
        g['line_h'] = float(np.median(lh)) / H if lh else None
        cr = [max(r['contrast'] or 0, r.get('contrast_outline') or 0) for r in rows if r.get('contrast')]
        g['contrast'] = float(np.median(cr)) if cr else None
        if any(r['edge'] for r in rows):
            out.append(X('ERROR', 'SUB_CUT', 'burned-in text touches the frame edge (clipped)', t0, t1))
        else:
            x0, x1 = min(r['x0'] for r in rows), max(r['x1'] for r in rows)
            y0, y1 = min(r['y0'] for r in rows), max(r['y1'] for r in rows)
            if x0 < 0.01 * W or x1 > 0.99 * W or y1 > 0.99 * H:
                out.append(X('HEURISTIC', 'SUB_CUT', f'text within 1 % of the edge (x {x0}-{x1}, y {y0}-{y1} of {W}x{H})', t0, t1))
            ui = y0 < 0.06 * H or y1 > 0.86 * H or (x1 > 0.88 * W and y0 > 0.5 * H)
            if ui:
                out.append(X('HEURISTIC', 'SUB_SAFE_AREA', f'text box x {2 * x0}-{2 * x1}, y {2 * y0}-{2 * y1} px enters the platform UI bands '
                             '(top 6 %, bottom 14 %, right 12 % of the lower half)', t0, t1))
    small = [g for g in groups if g.get('line_h') and g['line_h'] < min_h]
    if small:
        out.append(X('HEURISTIC', 'SUB_TOO_SMALL', f'{len(small)}/{len(groups)} text groups with a median line height < {min_h * Hfull:.0f} px of 1920 '
                     f'(smallest {min(g["line_h"] for g in small) * Hfull:.0f} px)', small[0]['f0'] / fps, (small[-1]['f1'] + 1) / fps,
                     round(min(g['line_h'] for g in small) * Hfull), round(min_h * Hfull)))
    low = [g for g in groups if g.get('contrast') and g['contrast'] < 3.0]
    if low:
        out.append(X('HEURISTIC', 'SUB_CONTRAST', f'{len(low)}/{len(groups)} text groups below WCAG 3:1 (large-text AA) against the pixels they '
                     f'cover or their own outline (median {np.median([g["contrast"] for g in low]):.2f}:1)', low[0]['f0'] / fps,
                     (low[-1]['f1'] + 1) / fps, round(float(np.median([g['contrast'] for g in low])), 2), 3.0))
    stats = {'text_groups': len(groups), 'text_frames': sum(g['f1'] - g['f0'] + 1 for g in groups),
             'median_line_px_1920': round(float(np.median([h for g in groups for r in g['rows'] for h in r['line_h']])) * 2, 1) if groups else None,
             'median_contrast': round(float(np.median([g['contrast'] for g in groups if g.get('contrast')])), 2) if groups else None,
             'groups': [{'t0': round(g['f0'] / fps, 2), 't1': round((g['f1'] + 1) / fps, 2), 'line_px': round(g['line_h'] * 1920) if g.get('line_h') else None,
                         'contrast': round(g['contrast'], 2) if g.get('contrast') else None} for g in groups]}
    return out, stats


def srt_checks(path, short=0.7, cps=20.0):
    txt = open(path, encoding='utf-8-sig').read()
    out, n = [], 0
    for m in re.finditer(r'(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)\s*\n(.*?)(?:\n\s*\n|\Z)', txt, re.S):
        g = [int(x) for x in m.groups()[:8]]
        a = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        b = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        text = ' '.join(m.group(9).split())
        n += 1
        if b - a < short:
            out.append(X('HEURISTIC', 'SRT_CUE_SHORT', f'cue "{text}" lasts {b - a:.2f} s', a, b, round(b - a, 2), short))
        if b > a and len(text) / (b - a) > cps:
            out.append(X('HEURISTIC', 'SRT_READING_SPEED', f'cue "{text}" {len(text) / (b - a):.1f} chars/s', a, b, round(len(text) / (b - a), 1), cps))
    return out, n


def run(mp4, clean=None, srt=None, cuts=None, fps=None):
    info = VC.probe(mp4)
    fps = fps or info['fps']
    M = measure(mp4, clean)
    planned_f = [int(round(c * fps)) for c in (cuts or [])]
    F = []
    r, cuts_m, meas = temporal(M, fps, cuts)
    cut_f = sorted(set(planned_f + [int(round(c * fps)) for c in cuts_m]))
    b, spans = local_blink(M, fps, cut_f)
    F += b + local_dropout(M, fps, cut_f) + r
    F += VC.black(M['small'], fps) + VC.frozen(M['small'], fps)
    meas.update({'frames': int(len(M['sharp'])), 'fps': fps, 'cuts_measured': cuts_m, 'blink_spans': spans})
    if clean:
        r, st = text_checks(M['txt'], fps)
        F += r
        meas['text'] = st
    if srt:
        r, n = srt_checks(srt)
        F += r
        meas['srt_cues'] = n
    return F, meas


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mp4')
    ap.add_argument('--clean')
    ap.add_argument('--srt')
    ap.add_argument('--cuts', type=float, nargs='*')
    ap.add_argument('--out')
    a = ap.parse_args()
    F, meas = run(a.mp4, a.clean, a.srt, a.cuts)
    counts = {c: sum(f['cls'] == c for f in F) for c in ('ERROR', 'HEURISTIC', 'HUMAN')}
    if a.out:
        json.dump({'mp4': a.mp4, 'clean': a.clean, 'counts': counts, 'findings': F, 'measures': meas}, open(a.out, 'w'), indent=1, default=float)
    print(json.dumps({'counts': counts, 'cuts': meas['cuts_measured'][:20], 'sharp': meas['sharpness_median']}))
    for f in F:
        print(f"{f['cls']:9s} {f['check']:18s} {f['t0']:7.2f}-{f['t1']:<7.2f} {f['note'][:140]}")
    sys.exit(1 if counts['ERROR'] else 0)


if __name__ == '__main__':
    main()
