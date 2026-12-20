#!/usr/bin/env python3
"""E2A Research Lab, experiment A (part 2): can 2D foot keypoints be mapped to E2A court coordinates?

1) camera_motion(): ORB features + RANSAC homography between consecutive frames of a real clip -> how much the handheld
   phone moves (if it moves, ONE manual court calibration per clip is not enough; you need per-frame tracking of lines).
2) ground_error_mc(): pinhole Monte-Carlo. A phone at height h looks at the court; 4 court landmarks (lane corners / FT line
   ends) are clicked with sigma_click px of error, the ankle keypoint has sigma_kp px of noise (measured by pose_probe).
   We fit the image->court homography from the noisy clicks and report the metre error of a foot at several court spots.
Needs only numpy + opencv (lab venv).
"""
import argparse, json, subprocess
import numpy as np
import cv2


def frames(clip, start, n, width=720):
    p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                        '-of', 'csv=p=0', clip], capture_output=True, text=True).stdout.strip().split(',')
    w0, h0 = int(p[0]), int(p[1]); h = int(round(h0 * width / w0 / 2) * 2)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(start), '-i', clip, '-frames:v', str(n), '-vf',
                          f'scale={width}:-2', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, width)


def camera_motion(clip, start, n):
    fr = frames(clip, start, n); orb = cv2.ORB_create(1500); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    H, W = fr.shape[1:]; centre = np.array([[[W / 2, H / 2]]], np.float32)
    steps, cum = [], np.eye(3)
    kp0, d0 = orb.detectAndCompute(fr[0], None)
    for i in range(1, len(fr)):
        kp1, d1 = orb.detectAndCompute(fr[i], None)
        m = bf.match(d0, d1) if d0 is not None and d1 is not None else []
        if len(m) >= 12:
            a = np.float32([kp0[x.queryIdx].pt for x in m]); b = np.float32([kp1[x.trainIdx].pt for x in m])
            Hm, inl = cv2.findHomography(a, b, cv2.RANSAC, 3.0)
            if Hm is not None:
                c = cv2.perspectiveTransform(centre, Hm)[0, 0] - centre[0, 0]
                steps.append(float(np.linalg.norm(c))); cum = Hm @ cum
        kp0, d0 = kp1, d1
    drift = float(np.linalg.norm(cv2.perspectiveTransform(centre, cum)[0, 0] - centre[0, 0]))
    return {'clip': clip.split('/')[-1], 'frames': len(fr), 'median_step_px': float(np.median(steps)) if steps else None,
            'p90_step_px': float(np.percentile(steps, 90)) if steps else None, 'cum_drift_px': drift, 'width_px': W}


def project(K, R, t, P):
    X = (R @ P.T + t[:, None]); x = K @ X; return (x[:2] / x[2]).T


def ground_error_mc(cam_h=1.4, cam_back=9.0, cam_x=-3.0, fov_deg=65, W=720, H=1280, sigma_click=3.0, sigma_kp=6.0,
                    trials=2000, seed=0):
    rng = np.random.default_rng(seed)
    f = (W / 2) / np.tan(np.radians(fov_deg) / 2); K = np.array([[f, 0, W / 2], [0, f, H / 2], [0, 0, 1]])
    # court frame: x across (-7.5..7.5), y from the endline, z up. Camera behind half court looking at the basket area.
    C = np.array([cam_x, cam_back + 6.0, cam_h]); target = np.array([0, 4.0, 0.6])
    fwd = target - C; fwd /= np.linalg.norm(fwd); right = np.cross(fwd, [0, 0, 1]); right /= np.linalg.norm(right)
    down = np.cross(fwd, right); R = np.stack([right, down, fwd]); t = -R @ C
    lm = np.array([[-2.45, 0, 0], [2.45, 0, 0], [-2.45, 5.8, 0], [2.45, 5.8, 0]])  # FIBA lane corners
    spots = {'block': [1.8, 1.5, 0], 'ft_line': [0, 5.8, 0], 'wing_3pt': [5.0, 6.5, 0], 'top_3pt': [0, 8.3, 0],
             'corner': [6.6, 1.0, 0]}
    img_lm = project(K, R, t, lm); res = {}
    for name, s in spots.items():
        ip = project(K, R, t, np.array([s]))[0]; errs = []
        for _ in range(trials):
            Hm, _ = cv2.findHomography((img_lm + rng.normal(0, sigma_click, img_lm.shape)).astype(np.float32),
                                       lm[:, :2].astype(np.float32))
            q = cv2.perspectiveTransform(np.float32([[ip + rng.normal(0, sigma_kp, 2)]]), Hm)[0, 0]
            errs.append(np.linalg.norm(q - np.array(s[:2])))
        inside = bool(0 <= ip[0] <= W and 0 <= ip[1] <= H)
        res[name] = {'median_m': float(np.median(errs)), 'p90_m': float(np.percentile(errs, 90)), 'in_frame': inside}
    return {'params': dict(cam_h=cam_h, cam_back=cam_back, fov_deg=fov_deg, sigma_click=sigma_click, sigma_kp=sigma_kp),
            'spots': res}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--clips', nargs='*', default=[]); ap.add_argument('--out')
    a = ap.parse_args(); out = {'camera_motion': [], 'ground_error': []}
    for c in a.clips:
        path, start = c.rsplit(':', 1); out['camera_motion'].append(camera_motion(path, float(start), 60))
    for h, kp in [(1.4, 3.0), (1.4, 6.0), (1.4, 12.0), (4.0, 6.0), (8.0, 6.0)]:
        out['ground_error'].append(ground_error_mc(cam_h=h, sigma_kp=kp))
    s = json.dumps(out, indent=1); print(s)
    if a.out:
        open(a.out, 'w').write(s)
