#!/usr/bin/env python3
"""E2A Innovation Lab S2 / real3d - SEMI-AUTOMATIC court calibration for "real footage -> 3D" (Format C).

The operator gives 4+ court landmarks on ONE freeze frame (pixel clicks, JSON); this tool fits the floor homography,
solves the camera (focal length / fov, yaw, pitch, roll, position) in the engine's Cam3 convention (template/src/t3d/
camera3d.ts, projection = template/src/lab/project3d.ts), puts the players' foot points on the court and builds a
validated play snapshot (+ optional coach continuation through tools/lab/bbintel/text2play.py and the board_to_play
validators). Pure numpy (no OpenCV / scipy).

    python3 -I tools/lab/real3d/calibrate.py solve     --landmarks lm.json --out calib.json
    python3 -I tools/lab/real3d/calibrate.py snapshot  --calib calib.json --players players.json --out snapshot.json
    python3 -I tools/lab/real3d/calibrate.py reconstruct --snapshot snapshot.json --continuation "5 sets a ball screen for 1. ..." \
        --out-dir /tmp/lab/real3d/recon [--id lab-real3d-foo]
    python3 -I tools/lab/real3d/calibrate.py landmarks   # print the landmark catalogue (engine court coordinates)

Landmarks JSON (e2a.real3d.landmarks/v1):
    {"image": {"w": 720, "h": 1280}, "points": [{"name": "lane_ft_left", "px": [312.5, 840.0]}, {"court": [x, y], "px": [u, v]}, ...],
     "fov_hint": null}          # optional vertical fov in degrees when the phone's lens is known (then only R, t are solved)
Players JSON (e2a.real3d.players/v1):
    {"image": {"w": 720, "h": 1280}, "holder": "O1", "players": [{"id": "O1", "foot": [u, v]}, ...]}
    foot = floor contact point between the feet (manual click, or the ankle midpoint of tools/lab/research/pose_probe.py).

Coordinates: engine court frame, metres. x -7.5..7.5, y 0 at the endline (toward half court), z up, hoop (0, 1.575, 3.05).
Pixels: x right, y down, origin top-left. Camera model = the engine's: pinhole, square pixels, principal point at the centre.

IMAGE RIGHTS: frames of E2A's own footage with players are PRIVATE (authorisation pending). Never commit frames, clicks on
faces or derived media; only this code and synthetic tests are in the repo.
"""
import argparse
import copy
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'bbintel'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'playbook'))

# ------------------------------------------------------------------ FIBA court landmarks (engine frame, src/tactical/geometry.ts)
KEY_W, FT_Y, FT_R, THREE_R, CORNER_X, HALF_L, HALF_W, HOOP_Y, CENTRE_R = 2.45, 5.8, 1.8, 6.75, 6.6, 14.0, 7.5, 1.575, 1.8
THREE_CORNER_Y = HOOP_Y + math.sqrt(THREE_R ** 2 - CORNER_X ** 2)
LANDMARKS = {
    'baseline_corner_left': (-HALF_W, 0.0), 'baseline_corner_right': (HALF_W, 0.0),
    'lane_baseline_left': (-KEY_W, 0.0), 'lane_baseline_right': (KEY_W, 0.0),
    'lane_ft_left': (-KEY_W, FT_Y), 'lane_ft_right': (KEY_W, FT_Y),
    'ft_centre': (0.0, FT_Y), 'ft_circle_top': (0.0, FT_Y + FT_R),
    'three_baseline_left': (-CORNER_X, 0.0), 'three_baseline_right': (CORNER_X, 0.0),
    'three_break_left': (-CORNER_X, THREE_CORNER_Y), 'three_break_right': (CORNER_X, THREE_CORNER_Y),
    'three_top': (0.0, HOOP_Y + THREE_R),
    'halfcourt_left': (-HALF_W, HALF_L), 'halfcourt_right': (HALF_W, HALF_L), 'halfcourt_centre': (0.0, HALF_L),
    'centre_circle_front': (0.0, HALF_L - CENTRE_R),
}


class CalibError(ValueError):
    pass


# ------------------------------------------------------------------ homography (normalised DLT)
def _norm_T(p):
    c = p.mean(axis=0)
    d = np.sqrt(((p - c) ** 2).sum(axis=1)).mean() or 1.0
    s = math.sqrt(2) / d
    return np.array([[s, 0, -s * c[0]], [0, s, -s * c[1]], [0, 0, 1.0]])


def check_geometry(world):
    w = np.asarray(world, float)
    if len(w) < 4:
        raise CalibError(f'need at least 4 landmarks, got {len(w)}')
    # no 3 of the first 4 collinear and the set spans 2D
    c = w - w.mean(axis=0)
    sv = np.linalg.svd(c, compute_uv=False)
    if sv[-1] < 1e-3 * max(sv[0], 1e-9) or sv[-1] < 0.5:
        raise CalibError('landmarks are (nearly) collinear on the court: pick points that span the floor (e.g. 2 lane corners + 2 baseline points)')


def homography(world, img):
    """H (3x3) with img ~ H @ [x, y, 1] for floor points (z = 0)."""
    w = np.asarray(world, float); m = np.asarray(img, float)
    if w.shape != m.shape or w.shape[1] != 2:
        raise CalibError('world and image point lists must be N x 2 and the same length')
    check_geometry(w)
    Tw, Tm = _norm_T(w), _norm_T(m)
    wn = (Tw @ np.c_[w, np.ones(len(w))].T).T
    mn = (Tm @ np.c_[m, np.ones(len(m))].T).T
    A = []
    for (X, Y, _), (u, v, _) in zip(wn, mn):
        A.append([-X, -Y, -1, 0, 0, 0, u * X, u * Y, u])
        A.append([0, 0, 0, -X, -Y, -1, v * X, v * Y, v])
    _, _, Vt = np.linalg.svd(np.asarray(A))
    Hn = Vt[-1].reshape(3, 3)
    H = np.linalg.inv(Tm) @ Hn @ Tw
    return H / H[2, 2]


def apply_h(H, pts):
    p = np.c_[np.asarray(pts, float), np.ones(len(pts))] @ H.T
    return p[:, :2] / p[:, 2:3]


# ------------------------------------------------------------------ camera from homography (zero skew, square pixels, centred pp)
def _rodrigues(r):
    th = np.linalg.norm(r)
    if th < 1e-12:
        return np.eye(3)
    k = r / th
    Kx = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(th) * Kx + (1 - math.cos(th)) * Kx @ Kx


def _rot_to_vec(R):
    c = max(-1.0, min(1.0, (np.trace(R) - 1) / 2))
    th = math.acos(c)
    if th < 1e-9:
        return np.zeros(3)
    if abs(th - math.pi) < 1e-6:
        w, V = np.linalg.eigh((R + R.T) / 2)
        return V[:, np.argmax(w)] * th
    return th / (2 * math.sin(th)) * np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])


def project_cv(f, R, t, W, Hh, P):
    """OpenCV-style pinhole (x right, y down, z forward) -> pixels. P: N x 3 world points."""
    Pc = (R @ np.asarray(P, float).T).T + t
    return np.c_[f * Pc[:, 0] / Pc[:, 2] + W / 2, f * Pc[:, 1] / Pc[:, 2] + Hh / 2], Pc[:, 2]


def focal_from_h(H, W, Hh):
    T = np.array([[1, 0, -W / 2], [0, 1, -Hh / 2], [0, 0, 1.0]])
    h = T @ H
    h1, h2 = h[:, 0], h[:, 1]
    a = np.array([h1[0] * h2[0] + h1[1] * h2[1], h1[0] ** 2 + h1[1] ** 2 - h2[0] ** 2 - h2[1] ** 2])
    b = np.array([h1[2] * h2[2], h1[2] ** 2 - h2[2] ** 2])
    den = float(a @ a)
    if den < 1e-18:
        raise CalibError('focal length not observable (fronto-parallel view): give fov_hint')
    w = -float(a @ b) / den        # w = 1 / f^2
    if w <= 0:
        raise CalibError('focal length solve failed (inconsistent landmarks or names swapped?): check the clicks or give fov_hint')
    return 1 / math.sqrt(w)


def pose_from_h(H, f, W, Hh):
    K = np.array([[f, 0, W / 2], [0, f, Hh / 2], [0, 0, 1.0]])
    M = np.linalg.inv(K) @ H
    lam = 2 / (np.linalg.norm(M[:, 0]) + np.linalg.norm(M[:, 1]))
    r1, r2, t = lam * M[:, 0], lam * M[:, 1], lam * M[:, 2]
    if t[2] < 0:                    # the court must be in front of the camera
        r1, r2, t = -r1, -r2, -t
    R = np.c_[r1, r2, np.cross(r1, r2)]
    U, _, Vt = np.linalg.svd(R)
    R = U @ Vt
    if np.linalg.det(R) < 0:
        R = U @ np.diag([1, 1, -1]) @ Vt
    return R, t


def refine(world, img, f, R, t, W, Hh, fix_f=False, iters=60):
    """Levenberg-Marquardt on (log f, rvec, t) minimising pixel reprojection error of the floor landmarks."""
    P = np.c_[np.asarray(world, float), np.zeros(len(world))]
    m = np.asarray(img, float)
    x = np.r_[math.log(f), _rot_to_vec(R), t]

    def res(x):
        uv, z = project_cv(math.exp(x[0]), _rodrigues(x[1:4]), x[4:7], W, Hh, P)
        r = (uv - m).ravel()
        return np.where(np.repeat(z, 2) > 0, r, 1e4)

    lam = 1e-3
    r = res(x)
    for _ in range(iters):
        J = np.zeros((len(r), 7))
        for k in range(7):
            if fix_f and k == 0:
                continue
            d = np.zeros(7); d[k] = 1e-6 * max(1.0, abs(x[k]))
            J[:, k] = (res(x + d) - r) / d[k]
        A = J.T @ J
        g = J.T @ r
        while True:
            step = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), -g)
            xn = x + step
            rn = res(xn)
            if rn @ rn < r @ r:
                x, r, lam = xn, rn, max(lam / 3, 1e-9)
                break
            lam *= 4
            if lam > 1e8:
                break
        if lam > 1e8 or np.linalg.norm(step) < 1e-10:
            break
    return math.exp(x[0]), _rodrigues(x[1:4]), x[4:7]


# ------------------------------------------------------------------ engine camera (Cam3) <-> OpenCV pose
def cam3_from_pose(f, R, t, W, Hh):
    C = -R.T @ t
    fwd = R.T @ np.array([0, 0, 1.0])
    up = R.T @ np.array([0, -1.0, 0])
    if fwd[2] < -1e-6:
        dist = -C[2] / fwd[2]       # where the optical axis meets the floor
    else:
        dist = 10.0
    target = C + fwd * dist
    fov = math.degrees(2 * math.atan((Hh / 2) / f))
    # orbit form (camera3d.ts fromPosTarget) + the roll that reproduces `up` with cameraBasis(): roll = atan2(-u.x0, u.y0)
    d = C - target
    pitch = math.degrees(math.acos(max(-1, min(1, d[2] / np.linalg.norm(d)))))
    yaw = math.degrees(math.atan2(-d[0], d[1]))
    z = d / np.linalg.norm(d)
    x0 = np.cross([0, 0, 1.0], z); x0 /= np.linalg.norm(x0)
    y0 = np.cross(z, x0)
    roll = math.degrees(math.atan2(-float(up @ x0), float(up @ y0)))
    r = lambda v: [round(float(a), 5) for a in v]  # noqa: E731
    return {'pos': r(C), 'target': r(target), 'up': r(up), 'fov': round(fov, 4),
            'orbit': {'target': r(target), 'dist': round(float(np.linalg.norm(d)), 5), 'pitch': round(pitch, 4),
                      'yaw': round(yaw, 4), 'fov': round(fov, 4), 'roll': round(roll, 4)}}


def cam3_basis(cam):
    """camera basis exactly like project3d.ts cameraBasis (three.js lookAt + rotateZ(roll))."""
    pos, tg, up = (np.asarray(cam[k], float) for k in ('pos', 'target', 'up'))
    z = pos - tg; z /= np.linalg.norm(z)
    x = np.cross(up, z); x /= np.linalg.norm(x)
    y = np.cross(z, x)
    if cam.get('roll'):
        a = math.radians(cam['roll']); c, s = math.cos(a), math.sin(a)
        x, y = x * c + y * s, -x * s + y * c
    return x, y, z


def project_cam3(cam, P, W, Hh):
    """court points (N x 3) -> pixels, identical to project3d.ts makeProjector().project."""
    x, y, z = cam3_basis(cam)
    ty = math.tan(math.radians(cam['fov']) / 2); tx = ty * W / Hh
    d = np.asarray(P, float) - np.asarray(cam['pos'], float)
    xc, yc, depth = d @ x, d @ y, -(d @ z)
    nx, ny = xc / (depth * tx), yc / (depth * ty)
    return np.c_[(nx + 1) / 2 * W, (1 - ny) / 2 * Hh], depth


def unproject_cam3(cam, px, W, Hh, zp=0.0):
    """pixels (N x 2) -> court points on the plane z = zp (project3d.ts unproject)."""
    x, y, z = cam3_basis(cam)
    ty = math.tan(math.radians(cam['fov']) / 2); tx = ty * W / Hh
    out = []
    for u, v in np.asarray(px, float):
        nx, ny = u / W * 2 - 1, 1 - v / Hh * 2
        d = -z + x * nx * tx + y * ny * ty
        if abs(d[2]) < 1e-9:
            out.append(None); continue
        s = (zp - cam['pos'][2]) / d[2]
        out.append(None if s <= 0 else [float(cam['pos'][0] + d[0] * s), float(cam['pos'][1] + d[1] * s)])
    return out


def cam3_to_pose(cam, W, Hh):
    """Cam3 -> (f, R, t) in the OpenCV convention (used by the synthetic tests)."""
    x, y, z = cam3_basis(cam)
    R = np.vstack([x, -y, -z])     # rows = camera axes (x right, y down, z forward) in world coords
    C = np.asarray(cam['pos'], float)
    f = (Hh / 2) / math.tan(math.radians(cam['fov']) / 2)
    return f, R, -R @ C


# ------------------------------------------------------------------ solve
def parse_landmarks(lm):
    world, img, names = [], [], []
    for i, p in enumerate(lm['points']):
        if 'court' in p:
            c = p['court']; nm = p.get('name', f'pt{i}')
        else:
            if p.get('name') not in LANDMARKS:
                raise CalibError(f"unknown landmark name {p.get('name')!r}: use one of {sorted(LANDMARKS)} or give 'court': [x, y]")
            c = LANDMARKS[p['name']]; nm = p['name']
        world.append([float(c[0]), float(c[1])]); img.append([float(p['px'][0]), float(p['px'][1])]); names.append(nm)
    return np.asarray(world), np.asarray(img), names


def solve(lm):
    W, Hh = float(lm['image']['w']), float(lm['image']['h'])
    world, img, names = parse_landmarks(lm)
    H = homography(world, img)
    h_err = np.linalg.norm(apply_h(H, world) - img, axis=1)
    fov_hint = lm.get('fov_hint')
    if fov_hint:
        f0 = (Hh / 2) / math.tan(math.radians(fov_hint) / 2)
    else:
        f0 = focal_from_h(H, W, Hh)
    R0, t0 = pose_from_h(H, f0, W, Hh)
    f, R, t = refine(world, img, f0, R0, t0, W, Hh, fix_f=bool(fov_hint))
    cam = cam3_from_pose(f, R, t, W, Hh)
    uv, depth = project_cam3(cam, np.c_[world, np.zeros(len(world))], W, Hh)
    c_err = np.linalg.norm(uv - img, axis=1)
    diag = math.hypot(W, Hh)
    rms = float(np.sqrt((c_err ** 2).mean()))
    dof = 2 * len(world) - 7
    quality = 'OK' if rms < 0.004 * diag else ('WARN' if rms < 0.012 * diag else 'FAIL')
    warnings = []
    if len(world) < 5:
        warnings.append('only 4 landmarks: the fit is exact by construction (0 px error proves nothing); click 5+ to measure the error')
    if cam['pos'][2] < 2.5:
        warnings.append(f"camera height {cam['pos'][2]:.2f} m: eye-level view, expect 0.5-2 m floor error far from the camera (research A)")
    return {
        'schema': 'e2a.real3d.calib/v1', 'image': {'w': W, 'h': Hh}, 'H': [[float(v) for v in row] for row in H],
        'f_px': round(f, 3), 'fov_hint': fov_hint, 'cam': cam,
        'reprojection': {'homography_rms_px': round(float(np.sqrt((h_err ** 2).mean())), 3),
                         'camera_rms_px': round(rms, 3), 'camera_max_px': round(float(c_err.max()), 3),
                         'camera_rms_pct_diag': round(100 * rms / diag, 4), 'redundancy_dof': dof,
                         'per_point': [{'name': n, 'err_px': round(float(e), 3)} for n, e in zip(names, c_err)]},
        'quality': quality, 'warnings': warnings,
    }


# ------------------------------------------------------------------ snapshot (players on the court) + reconstruction
def ranked_spots(board_xy):
    """text2play spot words (board frame: +x = coach's right) sorted by distance: [(phrase, (x, y), distance m)]."""
    import text2play as t2p
    c = []
    for w, (sx, sy) in t2p.SIDED.items():
        for sg, side in ((1, 'right'), (-1, 'left')):
            c.append((f'the {side} {w}', (sx * sg, sy)))
    for w, (sx, sy) in t2p.CENTER.items():
        c.append((f'the {w}', (sx, sy)))
    r = [(ph, xy, math.hypot(board_xy[0] - xy[0], board_xy[1] - xy[1])) for ph, xy in c]
    return sorted(r, key=lambda e: e[2])


def nearest_spot(board_xy):
    ph, _, d = ranked_spots(board_xy)[0]
    return ph, round(d, 3)


def snapshot(calib, players):
    W, Hh = calib['image']['w'], calib['image']['h']
    sx = W / players['image']['w']; sy = Hh / players['image']['h']
    out = []
    for p in players['players']:
        u, v = p['foot'][0] * sx, p['foot'][1] * sy
        c = unproject_cam3(calib['cam'], [[u, v]], W, Hh)[0]
        if c is None:
            raise CalibError(f"{p['id']}: foot point above the horizon")
        team = p.get('team') or ('O' if p['id'].startswith('O') else 'X')
        warn = []
        if not (-HALF_W - 0.5 <= c[0] <= HALF_W + 0.5 and -0.5 <= c[1] <= HALF_L + 0.5):
            warn.append('outside the court')
        board = [-c[0], c[1]]
        spot, d = nearest_spot(board)
        out.append({'id': p['id'], 'team': team, 'foot_px': [u, v], 'court': [round(c[0], 3), round(c[1], 3)],
                    'board': [round(board[0], 3), round(board[1], 3)], 'spot': spot, 'spot_dist_m': d, 'warnings': warn})
    return {'schema': 'e2a.real3d.snapshot/v1', 'holder': players.get('holder'), 'players': out, 'cam': calib['cam'],
            'image': calib['image'], 'note': 'PRIVATE if built from E2A footage (image authorisation pending)'}


def setup_text(snap):
    """text2play setup sentences for the offence from the measured spots (defence is overridden later)."""
    # unique spots >= 1.2 m apart (text2play refuses two players on one spot); the exact start is restored in reconstruct()
    s, used = [], []
    for p in snap['players']:
        if p['team'] != 'O':
            continue
        ph, xy = next(((ph, xy) for ph, xy, _ in ranked_spots(p['board']) if all(math.hypot(xy[0] - u[0], xy[1] - u[1]) >= 1.2 for u in used)))
        used.append(xy)
        n = p['id'][1:]
        s.append(f"{n} has the ball at {ph}." if p['id'] == snap.get('holder') else f"{n} is at {ph}.")
    return ' '.join(s)


def reconstruct(snap, continuation, out_dir, play_id=None, name=None, run_engine=True):
    """measured snapshot (+ coach continuation) -> text2play board with the EXACT measured start -> board_to_play + validators."""
    import text2play as t2p
    import board_to_play as b2p
    text = (setup_text(snap) + ' ' + (continuation or '')).strip()
    pid = play_id or 'lab-real3d-recon'
    pb = t2p.text_to_board(text, play_id=pid, name=name or 'real3d reconstruction')
    measured = {p['id']: [p['board'][0], p['board'][1]] for p in snap['players']}
    snapped = {}
    for b in pb['branches']:
        if 'start' in b:
            for k, v in measured.items():
                if k in b['start']:
                    snapped[k] = round(math.hypot(b['start'][k][0] - v[0], b['start'][k][1] - v[1]), 3)
                    b['start'][k] = [round(v[0], 3), round(v[1], 3)]
    pb.setdefault('review_notes', [])
    if isinstance(pb['review_notes'], list):
        pb['review_notes'].append('real3d: start positions measured from a calibrated freeze frame (calibrate.py), continuation from text')
    os.makedirs(out_dir, exist_ok=True)
    bpath = os.path.join(out_dir, pid + '.playbook.json')
    json.dump(pb, open(bpath, 'w'), indent=1)
    rep = b2p.convert(pb, out_dir, run_engine=run_engine)
    return {'text': text, 'board': bpath, 'start_override_m': snapped, 'report': rep}


# ------------------------------------------------------------------ CLI
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('solve'); a.add_argument('--landmarks', required=True); a.add_argument('--out', required=True)
    b = sub.add_parser('snapshot'); b.add_argument('--calib', required=True); b.add_argument('--players', required=True); b.add_argument('--out', required=True)
    c = sub.add_parser('reconstruct'); c.add_argument('--snapshot', required=True); c.add_argument('--continuation', default='')
    c.add_argument('--out-dir', required=True); c.add_argument('--id'); c.add_argument('--no-engine', action='store_true')
    sub.add_parser('landmarks')
    args = ap.parse_args(argv)
    try:
        if args.cmd == 'landmarks':
            for k, v in LANDMARKS.items():
                print(f'{k:24s} {v[0]:7.3f} {v[1]:7.3f}')
            return 0
        if args.cmd == 'solve':
            res = solve(json.load(open(args.landmarks)))
            json.dump(res, open(args.out, 'w'), indent=1)
            r = res['reprojection']
            print(f"calib {res['quality']}: fov {res['cam']['fov']:.2f} deg, cam pos {res['cam']['pos']}, yaw {res['cam']['orbit']['yaw']:.1f}, "
                  f"pitch {res['cam']['orbit']['pitch']:.1f}, roll {res['cam']['orbit']['roll']:.2f}; reproj rms {r['camera_rms_px']} px "
                  f"(max {r['camera_max_px']}, homography {r['homography_rms_px']}); {' | '.join(res['warnings'])}")
            return 0 if res['quality'] != 'FAIL' else 1
        if args.cmd == 'snapshot':
            res = snapshot(json.load(open(args.calib)), json.load(open(args.players)))
            json.dump(res, open(args.out, 'w'), indent=1)
            for p in res['players']:
                print(f"{p['id']}: court {p['court']} ~ {p['spot']} ({p['spot_dist_m']} m) {' '.join(p['warnings'])}")
            return 0
        if args.cmd == 'reconstruct':
            res = reconstruct(json.load(open(args.snapshot)), args.continuation, args.out_dir, args.id, run_engine=not args.no_engine)
            print('text:', res['text'])
            b2p_ok = res['report']['ok']
            for br in res['report']['branches']:
                print(f"  {br.get('id')}: ok={br['ok']} structure={br.get('structure_errors')} human_fail={br.get('human_fail')} "
                      f"test_play={br.get('test_play', {}).get('rc')} ball_suite={br.get('ball_suite', {}).get('rc')}")
            json.dump(res, open(os.path.join(args.out_dir, 'reconstruct_report.json'), 'w'), indent=1, default=str)
            return 0 if b2p_ok else 1
    except CalibError as e:
        print('CALIB ERROR:', e, file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
