#!/usr/bin/env python3
"""E2A Research Lab, experiment A: 2D pose estimation on E2A's OWN training footage (feasibility probe).

Runs MediaPipe Pose Landmarker (Apache-2.0 code + model card) in VIDEO mode on N contiguous frames of a clip and measures
  - speed per frame on this CPU, detection rate, mean landmark visibility
  - jitter: median |2nd difference| of each keypoint (px at 720 wide), on the subset of "rigid-ish" joints; a smooth human
    motion at 30 fps has small 2nd differences, detector noise shows up as large ones
  - an annotated contact sheet (PRIVATE: faces appear; never commit the sheet)

Runs in a throwaway venv (see docs/innovation-lab/research/A-pose-estimation.md). Not a repo dependency.
  python tools/lab/research/pose_probe.py --clip IMG_3122.mp4 --start 12.95 --frames 60 --model models/pose_landmarker_full.task --out /tmp/x
"""
import argparse, json, os, subprocess, time
import numpy as np
import cv2
import mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision

EDGES = [(11, 12), (11, 13), (13, 15), (12, 14), (14, 16), (11, 23), (12, 24), (23, 24), (23, 25), (25, 27), (24, 26),
         (26, 28), (27, 31), (28, 32), (0, 11), (0, 12)]
JOINTS = {'l_shoulder': 11, 'r_shoulder': 12, 'l_hip': 23, 'r_hip': 24, 'l_knee': 25, 'r_knee': 26, 'l_ankle': 27,
          'r_ankle': 28, 'l_wrist': 15, 'r_wrist': 16}


def read_frames(clip, start, n, width=720):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start), '-i', clip, '-frames:v', str(n), '-vf', f'scale={width}:-2',
           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                            '-of', 'csv=p=0', clip], capture_output=True, text=True).stdout.strip().split(',')
    w0, h0 = int(probe[0]), int(probe[1])
    h = int(round(h0 * width / w0 / 2) * 2)
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    arr = np.frombuffer(raw, np.uint8).reshape(-1, h, width, 3)
    return arr


def run(clip, start, n, model, num_poses=2):
    frames = read_frames(clip, start, n)
    opts = vision.PoseLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path=model),
                                        running_mode=vision.RunningMode.VIDEO, num_poses=num_poses,
                                        min_pose_detection_confidence=0.4, min_tracking_confidence=0.4)
    lm = vision.PoseLandmarker.create_from_options(opts)
    H, W = frames.shape[1:3]
    kps, times = [], []
    for i, fr in enumerate(frames):
        img = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(fr))
        t0 = time.perf_counter()
        res = lm.detect_for_video(img, int(i * 1000 / 30))
        times.append(time.perf_counter() - t0)
        poses = [np.array([[p.x * W, p.y * H, p.visibility] for p in pose]) for pose in res.pose_landmarks]
        kps.append(poses)
    lm.close()
    return frames, kps, np.array(times)


def track_main(kps):
    """Greedy track of the pose closest (hip centre) to the previous one; returns (n,33,3) with NaN where missing."""
    n = len(kps); out = np.full((n, 33, 3), np.nan); prev = None
    for i, poses in enumerate(kps):
        if not poses:
            continue
        if prev is None:
            best = max(poses, key=lambda p: np.ptp(p[:, 1]))  # biggest person
        else:
            best = min(poses, key=lambda p: np.linalg.norm(p[[23, 24], :2].mean(0) - prev))
        out[i] = best; prev = best[[23, 24], :2].mean(0)
    return out


def metrics(track, times, H):
    det = ~np.isnan(track[:, 0, 0])
    m = {'frames': len(track), 'detect_rate': float(det.mean()), 'ms_per_frame_median': float(np.median(times) * 1000),
         'ms_per_frame_p90': float(np.percentile(times, 90) * 1000)}
    vis = track[det][:, list(JOINTS.values()), 2]
    m['mean_visibility'] = float(np.nanmean(vis)) if vis.size else None
    jit = {}
    body_h = np.nanmedian(np.ptp(track[det][:, :, 1], axis=1)) if det.any() else np.nan
    for name, j in JOINTS.items():
        xy = track[:, j, :2]
        d2 = xy[2:] - 2 * xy[1:-1] + xy[:-2]
        mag = np.linalg.norm(d2, axis=1)
        jit[name] = float(np.nanmedian(mag)) if np.isfinite(mag).any() else None
    m['jitter_px_median_2nd_diff'] = jit
    m['body_height_px'] = float(body_h)
    vals = [v for v in jit.values() if v is not None]
    m['jitter_pct_body_height'] = float(np.median(vals) / body_h * 100) if vals and body_h > 0 else None
    # ankle visibility matters most for court mapping (feet = floor contact)
    m['ankle_visibility'] = float(np.nanmean(track[det][:, [27, 28], 2])) if det.any() else None
    return m


def draw(frame, poses):
    im = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR).copy()
    for k, p in enumerate(poses):
        col = (77, 162, 201) if k == 0 else (61, 28, 11)
        for a, b in EDGES:
            if p[a, 2] > 0.3 and p[b, 2] > 0.3:
                cv2.line(im, tuple(map(int, p[a, :2])), tuple(map(int, p[b, :2])), col, 3)
        for j in range(33):
            if p[j, 2] > 0.3:
                cv2.circle(im, tuple(map(int, p[j, :2])), 4, (255, 255, 255), -1)
    return im


def sheet(frames, kps, path, cols=6, every=10, width=240):
    sel = list(range(0, len(frames), every))
    tiles = []
    for i in sel:
        im = draw(frames[i], kps[i])
        h = int(im.shape[0] * width / im.shape[1])
        im = cv2.resize(im, (width, h))
        cv2.putText(im, f'f{i}', (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        tiles.append(im)
    while len(tiles) % cols:
        tiles.append(np.zeros_like(tiles[0]))
    rows = [np.hstack(tiles[r:r + cols]) for r in range(0, len(tiles), cols)]
    cv2.imwrite(path, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 80])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--clip', required=True); ap.add_argument('--start', type=float, default=0)
    ap.add_argument('--frames', type=int, default=60); ap.add_argument('--model', required=True)
    ap.add_argument('--out', required=True); ap.add_argument('--sheet', action='store_true')
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    frames, kps, times = run(a.clip, a.start, a.frames, a.model)
    tr = track_main(kps)
    m = metrics(tr, times, frames.shape[1])
    m.update({'clip': os.path.basename(a.clip), 'start': a.start, 'model': os.path.basename(a.model),
              'persons_per_frame_mean': float(np.mean([len(p) for p in kps]))})
    tag = f"{os.path.splitext(os.path.basename(a.clip))[0]}_{os.path.splitext(os.path.basename(a.model))[0]}"
    json.dump(m, open(os.path.join(a.out, tag + '.json'), 'w'), indent=1)
    np.save(os.path.join(a.out, tag + '_track.npy'), tr)
    if a.sheet:
        sheet(frames, kps, os.path.join(a.out, tag + '_sheet.jpg'))
    print(json.dumps(m))


if __name__ == '__main__':
    main()
