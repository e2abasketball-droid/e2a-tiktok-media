#!/usr/bin/env python3
"""E2A Innovation Lab - Overlay flicker / blink detector (Project 04 Overlay Stability, 2026-12-20).

Measures, frame by frame, how much of a floor marker (ring) is actually visible in a rendered video, and flags
  - BLINK : coverage drops sharply for 1..N frames and comes back (the involuntary flicker the owner saw),
  - DIP   : a slow fade-out / fade-in inside a span where the marker should be fully on (e.g. at a shot cut),
  - JUMP  : the marker centre moves more than `jump_px` between consecutive frames inside one shot (only between frames
            whose coverage passes the jump coverage gate, see JUMP_MIN_REL; faint fading masks go to `jumps_gated`),
  - GONE  : the marker should be visible but coverage is ~0 (off-screen / unmounted / occluded).

Two modes:
  track : an expected screen track per marker (JSON from template/scripts/lab/overlay-ring-track.mts, computed with the
          engine's own camera/remap math): coverage is measured exactly in the projected ring annulus.
  auto  : no track: a colour mask inside a fixed ROI (x0,y0,x1,y1); the centroid gives the jump test.

  python3 tools/lab/qc/overlay_flicker.py track VIDEO.mp4 TRACK.json --player O4 [--color '#FFFFFF'] [--out rep.json]
  python3 tools/lab/qc/overlay_flicker.py auto  VIDEO.mp4 --color '#FFFFFF' --roi 0,700,260,1000 [--out rep.json]
  python3 tools/lab/qc/overlay_flicker.py track DIR_OF_PNGS TRACK.json --first 404       (still sequence + track)
  python3 tools/lab/qc/overlay_flicker.py frames DIR_OF_PNGS --color ... --roi ...       (still sequence, no track)
Exit code 1 when blinks or dropouts are found (usable as a QC gate). WEAK spans are warnings.
"""
import argparse, glob, json, os, subprocess, sys

import numpy as np


def hex2rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)


def colour_mask(rgb, target, tol=60.0, white_min=150):
    """pixels close to the marker colour. White is special: bright AND unsaturated (floor wood is warm)."""
    f = rgb.astype(np.float32)
    if target.min() >= 240:   # white marker
        mx, mn = f.max(axis=-1), f.min(axis=-1)
        # relative test so a white ring darkened by the vignette / grade at the frame edge still counts; wood is saturated
        return (mx >= white_min) & ((mx - mn) <= 0.2 * mx)
    d = np.sqrt(((f - target) ** 2).sum(axis=-1))
    return d <= tol


def read_frames(video, w=None, h=None):
    """yield RGB frames (uint8 HxWx3) from an mp4 via ffmpeg (streamed, full resolution)."""
    if w is None or h is None:
        out = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                                       '-of', 'csv=p=0', video]).decode().strip().split(',')
        w, h = int(out[0]), int(out[1])
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', video, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    n = w * h * 3
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        yield np.frombuffer(buf, np.uint8).reshape(h, w, 3)
    p.wait()


def annulus(shape, cx, cy, rx, ry, r_in=0.78, r_out=1.08):
    """boolean mask of the elliptic annulus of a projected floor ring (inner/outer as a fraction of the outer radius)."""
    H, W = shape
    x0, x1 = int(max(0, cx - rx * r_out - 2)), int(min(W, cx + rx * r_out + 3))
    y0, y1 = int(max(0, cy - ry * r_out - 2)), int(min(H, cy + ry * r_out + 3))
    if x1 <= x0 or y1 <= y0:
        return None, (0, 0, 0, 0), 0
    yy, xx = np.mgrid[y0:y1, x0:x1]
    q = ((xx - cx) / max(1e-6, rx)) ** 2 + ((yy - cy) / max(1e-6, ry)) ** 2
    m = (q >= r_in ** 2) & (q <= r_out ** 2)
    # the full (unclipped) expected annulus area, to know how much of the ring is off-screen
    full = np.pi * rx * ry * (r_out ** 2 - r_in ** 2)
    return m, (x0, y0, x1, y1), full


def detect(cov, spans=None, miss=0.35, max_len=4, min_ref=0.05, win=10, expect=0.0):
    """Missing frame = coverage below `miss` x the reference, where the reference is the 90th percentile of the coverage
    inside the steady span (track mode: frames where the scripted alpha is ~1, so the marker MUST be fully drawn) or a
    rolling 90th percentile over +-`win` frames (ROI mode). Runs of missing frames of length <= max_len with visible frames
    on both sides = BLINK; longer runs = DROPOUT. Periodic 1-of-N rendering (multi-tab render state bugs) shows up as
    many blinks in one span. Returns (blinks, dropouts)."""
    cov = np.asarray(cov, dtype=float)
    n = len(cov)
    if spans is None:
        spans = [(0, n)]
        ref = np.array([np.percentile(cov[max(0, k - win):min(n, k + win + 1)], 90) for k in range(n)])
    else:
        ref = np.zeros(n)
        # marker-level reference: when most frames of a span are broken (1-of-N rendering with N >= 10, or short
        # sequences) the span percentile is itself a broken frame; 60 % of the marker's p95 over all steady frames
        # keeps the bar where a drawn ring really is
        allst = np.concatenate([cov[a:b] for a, b in spans]) if spans else np.zeros(0)
        mref = 0.6 * float(np.percentile(allst, 95, method='higher')) if len(allst) else 0.0
        for a, b in spans:
            if b > a:
                # `expect` (0 by default here) = optional absolute floor for the reference
                p90 = float(np.percentile(cov[a:b], 90))
                ref[a:b] = max(p90, mref, expect)
    blinks, drops = [], []
    for a, b in spans:
        k = a
        while k < b:
            if ref[k] >= min_ref and cov[k] < miss * ref[k]:
                j = k
                while j < b and cov[j] < miss * ref[j]:
                    j += 1
                ev = {'start': k, 'len': j - k, 'ref': round(float(ref[k]), 4), 'min': round(float(cov[k:j].min()), 4)}
                bounded = k > a and j < b and float(np.percentile(cov[a:b], 90)) >= min_ref
                (blinks if (bounded and j - k <= max_len) else drops).append(ev)
                k = j
            else:
                k += 1
    return blinks, drops


# Jump coverage gate (Wave F, 2026-12-20). The centroid of an almost empty colour mask is noise: the last faint pixels of a
# fading ring, or another overlay entering the ROI, move it by tens of px. A frame takes part in the jump test only if its
# coverage is >= max(JUMP_MIN_COV, JUMP_MIN_REL x reference), reference = rolling 90th percentile of the coverage over
# +-JUMP_REF_WIN frames (1 s at 30 fps) (the coverage of the drawn marker). 0.25 = a quarter of the drawn ring; 0.0005 = 0.05 % of the ROI / annulus
# (~15 px in a 220x140 ROI) so a marker that is absent for a long time (reference ~0) never reports jumps. Jumps between
# two frames that pass the gate are unchanged; the gated ones are listed in `jumps_gated` (not an error). Blink / dropout
# detection does not use this gate.
JUMP_MIN_REL = 0.25
JUMP_MIN_COV = 0.0005
JUMP_REF_WIN = 30


def rolling_ref(cov, win=10, q=90):
    cov = np.asarray(cov, dtype=float)
    n = len(cov)
    return np.array([np.percentile(cov[max(0, k - win):min(n, k + win + 1)], q) for k in range(n)]) if n else np.zeros(0)


def jumps(cx, cy, shot_ids=None, jump_px=25.0, cov=None, min_rel=JUMP_MIN_REL, min_cov=JUMP_MIN_COV, gated=None):
    """centroid jumps > jump_px between consecutive frames of one shot. With `cov` (per-frame coverage), frames whose
    coverage is below the gate (see JUMP_MIN_REL) are skipped; skipped jumps are appended to `gated` when given."""
    out = []
    ok = None
    if cov is not None:
        c = np.array([0.0 if v is None else v for v in cov], dtype=float)
        ref = rolling_ref(c, win=JUMP_REF_WIN)
        thr = np.maximum(min_cov, min_rel * ref)
        ok = c >= thr
    for k in range(1, len(cx)):
        if cx[k] is None or cx[k - 1] is None:
            continue
        if shot_ids is not None and shot_ids[k] != shot_ids[k - 1]:
            continue
        d = float(np.hypot(cx[k] - cx[k - 1], cy[k] - cy[k - 1]))
        if d > jump_px:
            ev = {'frame': k, 'px': round(d, 1)}
            if ok is not None and not (ok[k] and ok[k - 1]):
                if gated is not None:
                    gated.append(dict(ev, cov=[round(float(c[k - 1]), 5), round(float(c[k]), 5)],
                                      min=round(float(max(thr[k - 1], thr[k])), 5)))
                continue
            out.append(ev)
    return out


def ring_keys(track):
    ks = []
    for fr in track['frames']:
        for r in fr['rings']:
            k = (r['player'], (r['color'] or '').upper())
            if k not in ks:
                ks.append(k)
    return ks


def measure(frames_iter, track, keys, tol=60.0, fps=30.0):
    """one pass over the video: per (player, colour) key, per frame: scripted alpha, measured annulus coverage, centroid"""
    frames = track['frames']
    out = {k: [] for k in keys}
    for k, img in enumerate(frames_iter):
        if k >= len(frames):
            break
        fr = frames[k]
        for key in keys:
            rows = out[key]
            rs = [r for r in fr['rings'] if r['player'] == key[0] and (r['color'] or '').upper() == key[1]]
            if not rs:
                rows.append({'f': k, 't': round(k / fps, 3), 'shot': fr['shot'], 'on': False})
                continue
            r = rs[0]
            m, (x0, y0, x1, y1), full = annulus(img.shape[:2], r['cx'], r['cy'], r['rx'], r['ry'])
            if m is None:
                rows.append({'f': k, 't': round(k / fps, 3), 'shot': fr['shot'], 'on': True, 'alpha': r['alpha'], 'cov': 0.0, 'onscreen': 0.0})
                continue
            hit = colour_mask(img[y0:y1, x0:x1], hex2rgb(key[1] or '#FFFFFF'), tol) & m
            ys, xs = np.nonzero(hit)
            rows.append({'f': k, 't': round(k / fps, 3), 'shot': fr['shot'], 'on': True, 'alpha': r['alpha'],
                         'cov': round(float(hit.sum()) / max(1.0, float(m.sum())), 4), 'onscreen': round(float(m.sum()) / max(1.0, full), 3),
                         'cx': r['cx'], 'cy': r['cy'], 'mx': float(xs.mean() + x0) if len(xs) else None, 'my': float(ys.mean() + y0) if len(ys) else None})
    return out


def analyse(rows, steady_alpha=0.9, expect=0.2):
    cov = [r.get('cov', 0.0) if r['on'] else 0.0 for r in rows]
    # steady spans: consecutive frames where the scripted alpha is ~1 (the marker MUST be fully drawn) and it is on screen
    spans, a = [], None
    for k, r in enumerate(rows + [{'on': False}]):
        ok = r.get('on') and r.get('alpha', 0) >= steady_alpha * 0.95 and r.get('onscreen', 0) > 0.6
        if ok and a is None:
            a = k
        if not ok and a is not None:
            spans.append((a, k))
            a = None
    bl, dr = detect(cov, spans)
    # WEAK span: the marker never reaches the coverage of a drawn ring in a whole steady span: never drawn (every frame
    # broken), or heavily occluded / clipped. A warning to look at, not counted as missing frames.
    weak = []
    for a, b in spans:
        p90 = float(np.percentile(cov[a:b], 90))
        if p90 < expect:
            weak.append({'start': a, 'len': b - a, 't': rows[a]['t'], 'shot': rows[a]['shot'], 'p90': round(p90, 4)})
    cuts = []
    for k in range(1, len(rows)):
        r0, r1 = rows[k - 1], rows[k]
        if r0.get('on') and r1.get('on') and r0['shot'] != r1['shot']:
            cuts.append({'frame': k, 't': r1['t'], 'cut': f"{r0['shot']}->{r1['shot']}", 'alpha_before': r0.get('alpha'), 'alpha_after': r1.get('alpha')})
    jg = []
    jp = jumps([r.get('mx') for r in rows], [r.get('my') for r in rows], [r['shot'] for r in rows], cov=cov, gated=jg)
    for b in bl + dr:
        b['t'] = rows[b['start']]['t']
        b['shot'] = rows[b['start']]['shot']
    missing = sum(e['len'] for e in bl + dr)
    steady = sum(b - a for a, b in spans)
    return {'steady_frames': steady, 'missing_frames': missing, 'missing_pct': round(100.0 * missing / max(1, steady), 1),
            'blinks': bl, 'dropouts': dr, 'weak_spans': weak, 'cut_redraws': cuts, 'jumps': jp[:100], 'jumps_gated': jg[:100]}


def run_track(video, track, player='ALL', color=None, tol=60.0, fps=30.0, keep_rows=False, frames_iter=None, steady_alpha=0.9, expect=0.2):
    T = json.load(open(track)) if isinstance(track, str) else track
    keys = [k for k in ring_keys(T) if (player == 'ALL' or k[0] == player) and (color is None or k[1] == color.upper())]
    data = measure(frames_iter if frames_iter is not None else read_frames(video), T, keys, tol, fps)
    rep = {'video': video, 'markers': {}}
    for k, rows in data.items():
        an = analyse(rows, steady_alpha, expect)
        if keep_rows:
            an['rows'] = rows
        rep['markers'][f'{k[0]}{k[1]}'] = an
    rep['blinks'] = [dict(b, marker=m) for m, an in rep['markers'].items() for b in an['blinks']]
    rep['dropouts'] = [dict(b, marker=m) for m, an in rep['markers'].items() for b in an['dropouts']]
    return rep


def run_roi(frames_iter, color, roi, tol=60.0, fps=30.0):
    x0, y0, x1, y1 = roi
    col = hex2rgb(color)
    cov, cx, cy = [], [], []
    for img in frames_iter:
        sub = img[y0:y1, x0:x1]
        m = colour_mask(sub, col, tol)
        cov.append(float(m.mean()))
        ys, xs = np.nonzero(m)
        cx.append(float(xs.mean() + x0) if len(xs) else None)
        cy.append(float(ys.mean() + y0) if len(ys) else None)
    bl, dr = detect(cov)
    for b in bl + dr:
        b['t'] = round(b['start'] / fps, 3)
    jg = []
    jp = jumps(cx, cy, cov=cov, gated=jg)
    return {'frames': len(cov), 'blinks': bl, 'dropouts': dr, 'jumps': jp, 'jumps_gated': jg, 'cov': [round(c, 5) for c in cov]}


def png_frames(d):
    from PIL import Image
    for p in sorted(glob.glob(os.path.join(d, '*.png'))):
        yield np.asarray(Image.open(p).convert('RGB'))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sp = ap.add_subparsers(dest='mode', required=True)
    a = sp.add_parser('track')
    a.add_argument('video')
    a.add_argument('track')
    a.add_argument('--player', default='ALL', help="player id or ALL (every ring in the track)")
    a.add_argument('--color')
    a.add_argument('--steady-alpha', type=float, default=0.9, help='scripted alpha above which the marker must be fully drawn')
    a.add_argument('--expect', type=float, default=0.2, help='annulus coverage below which a whole steady span is reported WEAK')
    a.add_argument('--first', type=int, default=0, help='when VIDEO is a directory of PNG stills: absolute frame of the first PNG')
    for name in ('auto', 'frames'):
        b = sp.add_parser(name)
        b.add_argument('src')
        b.add_argument('--color', required=True)
        b.add_argument('--roi', required=True, help='x0,y0,x1,y1 in pixels')
    for s in sp.choices.values():
        s.add_argument('--tol', type=float, default=60.0)
        s.add_argument('--fps', type=float, default=30.0)
        s.add_argument('--out')
        s.add_argument('--rows', action='store_true', help='keep per-frame rows in the JSON report')
    o = ap.parse_args(argv)
    if o.mode == 'track':
        T = json.load(open(o.track))
        it = None
        if os.path.isdir(o.video):
            pngs = sorted(glob.glob(os.path.join(o.video, '*.png')))
            T = dict(T, frames=T['frames'][o.first:o.first + len(pngs)])
            it = png_frames(o.video)
        rep = run_track(o.video, T, o.player, o.color, o.tol, o.fps, keep_rows=o.rows, frames_iter=it, steady_alpha=o.steady_alpha, expect=o.expect)
        for m, an in rep['markers'].items():
            print(f"{m:10s} steady {an['steady_frames']:4d}  missing {an['missing_frames']:4d} ({an['missing_pct']}%)  blinks {len(an['blinks'])}  dropouts {len(an['dropouts'])}  weak {len(an['weak_spans'])}  cut_redraws {len(an['cut_redraws'])}")
    else:
        roi = tuple(int(v) for v in o.roi.split(','))
        it = read_frames(o.src) if o.mode == 'auto' else png_frames(o.src)
        rep = run_roi(it, o.color, roi, o.tol, o.fps)
        if not o.rows:
            rep.pop('cov')
    s = json.dumps(rep, indent=1)
    if o.out:
        open(o.out, 'w').write(s)
    summ = {k: (len(v) if isinstance(v, (list, dict)) else v) for k, v in rep.items() if k != 'rows'}
    print(json.dumps(summ))
    for b in rep['blinks'][:40]:
        print('BLINK', b)
    return 1 if (rep['blinks'] or rep.get('dropouts')) else 0


if __name__ == '__main__':
    sys.exit(main())
