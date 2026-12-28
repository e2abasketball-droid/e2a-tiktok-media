#!/usr/bin/env python3
"""EuroLeague new fouls V02: automated BLACK-FLOOR detection (owner repair brief 2026-12-05, Phase 2).
Two independent checks:
 1) GEOMETRY (props): for every shot (and split view) the feet of every player, at every remapped play time of the shot,
    must lie on the parquet the court mode draws: half court (default) = y in [-1.5, 15.5] (Court3D SPAN), full court
    (play.court == 'full') = the whole floor. A player outside it stands on the dark apron (#070D1A): that is the V01 bug.
 2) PIXELS (rendered video): every frame, the lower floor region of interest (y 45-95 % of the frame, minus the subtitle
    band) is scanned for APRON-coloured pixels (the dark #070D1A beyond the parquet as rendered); only those connected
    to the frame edge count (a hole runs off the frame; shoes / shadows do not); a frame FAILS when they cover > 1 %
    of the ROI. V01 fast break: 2-21 % from 10.6 s to 12.7 s. Reports runs of failing frames with timestamps.
usage: nf-floor-qc.py --props props.json [--video out.mp4] [--json report.json]"""
import argparse, json, subprocess, sys
import numpy as np

HALF = (-1.5, 15.5)


def remap_times(rm, d, n=40):
    out = []
    for i in range(n + 1):
        t = d * i / n
        k = 0
        while k + 1 < len(rm) and rm[k + 1][0] <= t:
            k += 1
        if k + 1 >= len(rm):
            out.append(rm[-1][1]); continue
        (a, pa), (b, pb) = rm[k][:2], rm[k + 1][:2]
        out.append(pa + (pb - pa) * (t - a) / max(1e-9, b - a))
    return out


def pos_at(track, t):
    if t <= track[0][0]: return track[0][1:3]
    for p, q in zip(track, track[1:]):
        if p[0] <= t <= q[0]:
            u = (t - p[0]) / max(1e-9, q[0] - p[0])
            return [p[1] + (q[1] - p[1]) * u, p[2] + (q[2] - p[2]) * u]
    return track[-1][1:3]


def geometry(props):
    ep = props['episode']; plays = ep['plays']; shots = ep['shots']; bad = []
    ats = [s['at'] for s in shots] + [None]
    for i, s in enumerate(shots):
        d = (shots[i + 1]['at'] if i + 1 < len(shots) else s['at'] + 4) - s['at']
        for view, pk, rm in [('main', s['play'], s['remap'])] + ([('split', s['split']['play'], s['split']['remap'])] if s.get('split') else []):
            pl = plays[pk]
            if pl.get('court') == 'full':
                continue
            worst = None
            for t in remap_times(rm, d):
                for pid, tr in pl['tracks'].items():
                    y = pos_at(tr, t)[1]
                    if y < HALF[0] or y > HALF[1]:
                        out = HALF[0] - y if y < HALF[0] else y - HALF[1]
                        if not worst or out > worst[2]:
                            worst = (pid, round(t, 2), round(out, 2))
            if worst:
                bad.append({'shot': s['id'], 'view': view, 'play': pl['id'], 'player': worst[0], 'playTime': worst[1], 'metresOffParquet': worst[2]})
    return bad


def edge_dark(roi):
    """fraction of the ROI covered by APRON-coloured pixels connected to the frame edge (left / right / bottom)"""
    luma = 0.2126 * roi[..., 0] + 0.7152 * roi[..., 1] + 0.0722 * roi[..., 2]
    R, G, B = roi[..., 0], roi[..., 1], roi[..., 2]
    # the APRON colour as rendered (#070D1A under the arena light: RGB ~ (18, 21, 30), std ~3, measured on the V01 hole);
    # navy kits are bluer (B ~40, B-R ~29); shoes / shadows are smaller and not edge-connected
    dark = (np.abs(R - 18) < 10) & (np.abs(G - 21) < 10) & (np.abs(B - 30) < 11) & (B - R < 19)
    seed = np.zeros_like(dark)
    seed[:, :, 0] = dark[:, :, 0]; seed[:, :, -1] = dark[:, :, -1]; seed[:, -1, :] = dark[:, -1, :]
    for _ in range(400):
        g = seed.copy()
        g[:, 1:, :] |= seed[:, :-1, :]; g[:, :-1, :] |= seed[:, 1:, :]; g[:, :, 1:] |= seed[:, :, :-1]; g[:, :, :-1] |= seed[:, :, 1:]
        g &= dark
        if (g == seed).all():
            break
        seed = g
    return seed.mean(axis=(1, 2)), np.median(luma.reshape(len(luma), -1), axis=1)


def pixels(video, fps=30, skip=(), stacked=()):
    W, H = 270, 480
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', video, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32)
    y0, y1 = int(H * 0.45), int(H * 0.95)
    sub0, sub1 = int(H * 1270 / 1920), int(H * 1440 / 1920)     # subtitle band (y 1290) excluded
    rows = [r for r in range(y0, y1) if not (sub0 <= r < sub1)]
    # stacked split shots: each panel has its own floor = the LOWER half of each panel (the upper half of the bottom
    # panel is its arena seating, dark by design and not floor)
    rows2 = [r for r in list(range(int(H * 0.25), int(H * 0.5))) + list(range(int(H * 0.75), y1)) if not (sub0 <= r < sub1)]
    tt0 = np.arange(len(fr)) / fps
    st = np.zeros(len(fr), bool)
    for a0, b0 in stacked:
        st |= (tt0 >= a0) & (tt0 < b0)
    frac = np.zeros(len(fr)); lit = np.zeros(len(fr))
    for sel, rr in ((~st, rows), (st, rows2)):
        if sel.any():
            f_, l_ = edge_dark(fr[sel][:, rr, :, :])
            frac[sel] = f_; lit[sel] = l_
    tt = np.arange(len(frac)) / fps
    masked = np.zeros(len(frac), bool)
    for a0, b0 in skip:                 # scrimmed shots (dark overlay >= 0.4): judged by the geometry check instead
        masked |= (tt >= a0) & (tt < b0)
    fails = np.where((frac > 0.01) & ~masked)[0]
    runs = []
    for f in fails:
        if runs and f == runs[-1][1] + 1:
            runs[-1][1] = f
        else:
            runs.append([f, f])
    runs = [r for r in runs if r[1] - r[0] + 1 >= 3]     # >= 3 frames (0.1 s): single-frame flashes are not floor
    return frac, lit, [{'from': round(a / fps, 2), 'to': round((b + 1) / fps, 2), 'frames': int(b - a + 1), 'maxDark': round(float(frac[a:b + 1].max()), 3)} for a, b in runs]


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--props'); ap.add_argument('--video'); ap.add_argument('--json')
    a = ap.parse_args()
    rep = {}
    if a.props:
        rep['geometry'] = geometry(json.load(open(a.props)))
        print('GEOMETRY', 'PASS' if not rep['geometry'] else 'FAIL', json.dumps(rep['geometry']))
    if a.video:
        skip = []
        if a.props:
            sh = json.load(open(a.props))['episode']['shots']
            for i, x in enumerate(sh):
                if any(it.get('type') == 'scrim' and it.get('opacity', 0) >= 0.4 for it in x.get('screen', [])):
                    skip.append((x['at'], sh[i + 1]['at'] if i + 1 < len(sh) else 1e9))
        stacked = []
        if a.props:
            for i, x in enumerate(sh):
                if x.get('split') and x['split'].get('dir') != 'h':
                    stacked.append((x['at'], sh[i + 1]['at'] if i + 1 < len(sh) else 1e9))
        frac, lit, runs = pixels(a.video, skip=skip, stacked=stacked)
        rep['stackedSplitROI'] = stacked
        rep['pixelsSkipped'] = skip
        rep['pixels'] = {'frames': int(len(frac)), 'maxDarkFrac': round(float(frac.max()), 3), 'maxAt': round(float(frac.argmax()) / 30, 2), 'failRuns': runs}
        print('PIXELS', 'PASS' if not runs else 'FAIL', json.dumps(rep['pixels']))
    if a.json:
        json.dump(rep, open(a.json, 'w'), indent=1)
    sys.exit(1 if rep.get('geometry') or (rep.get('pixels') or {}).get('failRuns') else 0)
