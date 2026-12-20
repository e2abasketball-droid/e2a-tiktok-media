#!/usr/bin/env python3
"""E2A Research Lab, experiment B: motion-matching feasibility on the E2A mocap library.

Database: every frame of the E2A-owned mocap clips in template/src/t3d/clips (screen-roll-5452 + its mirror; 29.97 fps,
joint positions in rig units). Per frame we store a Clavet-style feature vector in the body's LOCAL frame (pelvis on the
floor, forward = from the hips line):
  future root offsets at +10/+20/+30 frames (6), future facing dirs (6), foot positions (4), foot velocities (4), root vel (2)
Query: a test trajectory = one player's TACTICAL root track of a play (engine dump scripts/lab-qc-motion-dump.mts, 30 Hz).
Matcher: brute-force nearest neighbour every SEARCH frames (or at clip end), with a small bias for continuing the current
clip. Output pose = DB local pose placed at the play root + facing (no root-motion warping: honest baseline).

Metrics (same definitions for the motion-matched output and for the CURRENT engine output, V3.3 procedural locomotion):
  skate_mps  mean horizontal speed of a foot while it is in contact (heel or toe below 3 cm), m/s  (lower = better)
  traj_err_m mean distance between the matched clip's future root offsets (scaled) and the desired ones
  jumps      number of database jumps; jump_pose_m mean joint displacement at a jump (pop)
  coverage   share of query frames whose speed lies inside the database speed range

  python3 tools/lab/research/motion_match.py --dump /tmp/horns_a.json --players O5 X5 X4 O1 --out /tmp/mm.json
"""
import argparse, json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
CLIPS = os.path.join(REPO, 'template', 'src', 't3d', 'clips')
OFFS = (10, 20, 30)
CONTACT_Z = 0.03
FPS = 30.0


def facing_from_hips(hipL, hipR):
    """forward = up x (R->L)... sign chosen so that forward agrees with the running direction (checked in self-test)."""
    a = hipL[:, :2] - hipR[:, :2]
    f = np.stack([a[:, 1], -a[:, 0]], 1)
    return f / np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-9)


def to_local(vec, fwd):
    """vec (n,2) world -> local (x = right, y = forward)."""
    right = np.stack([fwd[:, 1], -fwd[:, 0]], 1)
    return np.stack([(vec * right).sum(1), (vec * fwd).sum(1)], 1)


def from_local(loc, fwd):
    right = np.stack([fwd[:, 1], -fwd[:, 0]], 1)
    return loc[:, :1] * right + loc[:, 1:2] * fwd


def body_tracks(J, root):
    """J: dict joint -> (n,3) metres. Returns root (n,2), fwd (n,2), feet (n,2,3) [ankle], contact (n,2) bool."""
    fwd = facing_from_hips(J['hipL'], J['hipR'])
    feet = np.stack([J['ankleL'], J['ankleR']], 1)
    low = np.stack([np.minimum(J['heelL'][:, 2], J['toeL'][:, 2]), np.minimum(J['heelR'][:, 2], J['toeR'][:, 2])], 1)
    return root, fwd, feet, low < CONTACT_Z


def features(root, fwd, feet, idx_future):
    n = len(root); F = []
    for o in OFFS:
        j = np.minimum(np.arange(n) + o, n - 1)
        F.append(to_local(root[j] - root, fwd)); F.append(to_local(fwd[j], fwd))
    for k in range(2):
        F.append(to_local(feet[:, k, :2] - root, fwd))
    for k in range(2):
        v = np.gradient(feet[:, k, :2], axis=0) * FPS; F.append(to_local(v, fwd))
    F.append(to_local(np.gradient(root, axis=0) * FPS, fwd))
    return np.concatenate(F, 1)


def load_db():
    db = []
    for name in ('screen-roll-5452', 'screen-roll-5452m'):
        d = json.load(open(os.path.join(CLIPS, name + '.json')))
        rest_pelvis = d['restJoints']['pelvis'][2]
        J = {k: np.array(v, float) for k, v in d['joints'].items()}
        db.append({'name': name, 'J': J, 'rest_pelvis': rest_pelvis, 'fps': d['fps']})
    return db


def prep_db(db, scale_to_pelvis):
    """scale rig units to the target body (pelvis height ratio), floor at the lowest toe/heel."""
    rows, poses, meta = [], [], []
    for c in db:
        s = scale_to_pelvis / c['rest_pelvis']
        J = {k: v * s for k, v in c['J'].items()}
        # mocap planted feet sit 3-4 cm above the absolute minimum (one toe dip): floor = 10th percentile of the
        # lowest foot point, so a planted foot reads as 'in contact' with the same 3 cm rule as the engine
        low = np.concatenate([np.minimum(J['heel' + s_][:, 2], J['toe' + s_][:, 2]) for s_ in 'LR'])
        floor = float(np.percentile(low, 10))
        for k in J:
            J[k] = J[k] - np.array([0, 0, floor])
        root = J['pelvis'][:, :2]
        r, f, feet, con = body_tracks(J, root)
        F = features(r, f, feet, None)
        n = len(r)
        for i in range(n):
            loc = {k: np.r_[to_local((J[k][i:i + 1, :2] - r[i:i + 1]), f[i:i + 1])[0], J[k][i, 2]] for k in J}
            poses.append(loc); meta.append((c['name'], i, n))
        rows.append(F)
    F = np.concatenate(rows)
    sp = np.linalg.norm(F[:, -2:], axis=1)
    return F, poses, meta, (float(sp.min()), float(sp.max()))


def group_weights(F):
    groups = [(0, 2), (2, 4), (4, 6), (6, 8), (8, 10), (10, 12), (12, 16), (16, 20), (20, 22)]
    w = np.ones(F.shape[1]); sd = F.std(0) + 1e-6
    gw = [1.0, 0.6, 1.0, 0.6, 1.0, 0.6, 0.8, 0.5, 0.7]
    for (a, b), g in zip(groups, gw):
        w[a:b] = g / sd[a:b].mean()
    return w


def run_match(Fdb, poses, meta, root, fwd, search=5, bias=0.15):  # noqa: C901
    n = len(root)
    Fq = features(root, fwd, np.zeros((n, 2, 3)), None)  # trajectory part only; pose part comes from the current frame
    w = group_weights(Fdb)
    traj = slice(0, 12); cur = None; out_idx = []; jumps = []
    for i in range(n):
        need = cur is None or i % search == 0 or meta[cur][1] + 1 >= meta[cur][2]
        nxt = cur + 1 if cur is not None and meta[cur][1] + 1 < meta[cur][2] else None
        if need:
            q = Fdb[nxt].copy() if nxt is not None else (Fdb[cur].copy() if cur is not None else Fdb.mean(0))
            q[traj] = Fq[i, traj]; q[20:22] = Fq[i, 20:22]
            cost = (((Fdb - q) * w) ** 2).sum(1)
            # do not pick the last 2 frames of a clip (no future)
            cost[[k for k, m in enumerate(meta) if m[1] >= m[2] - 2]] = np.inf
            best = int(np.argmin(cost))
            if nxt is not None and cost[nxt] <= cost[best] + bias:
                best = nxt
            if cur is not None and best != nxt:
                jumps.append(i)
            cur = best
        else:
            cur = nxt
        out_idx.append(cur)
    # synthesize world joints
    W = {k: np.zeros((n, 3)) for k in poses[0]}
    for i, k in enumerate(out_idx):
        for j, v in poses[k].items():
            W[j][i, :2] = root[i] + from_local(v[None, :2], fwd[i:i + 1])[0]; W[j][i, 2] = v[2]
    te = np.linalg.norm((Fdb[out_idx][:, traj] - Fq[:, traj]).reshape(n, -1, 2)[:, ::2], axis=2).mean()
    jp = [np.mean([np.linalg.norm(W[j][i] - W[j][i - 1]) for j in W]) for i in jumps if i > 0]
    return W, out_idx, jumps, float(te), float(np.mean(jp)) if jp else 0.0


def skate(J, moving_mask=None):
    """Horizontal speed of the LOWEST point of each foot (heel or toe) while it is below 3 cm. Using the lowest point and
    not the ankle avoids counting a normal heel-to-toe roll as skating."""
    out = []
    for s in 'LR':
        h, t = J['heel' + s], J['toe' + s]
        use_t = t[:, 2] < h[:, 2]
        pt = np.where(use_t[:, None], t, h)
        low = pt[:, 2] < CONTACT_Z
        vh = np.linalg.norm(np.gradient(h[:, :2], axis=0), axis=1) * FPS
        vt = np.linalg.norm(np.gradient(t[:, :2], axis=0), axis=1) * FPS
        v = np.where(use_t, vt, vh)
        m = low if moving_mask is None else (low & moving_mask)
        out.append(v[m])
    v = np.concatenate(out)
    return float(v.mean()) if len(v) else 0.0, float(np.percentile(v, 90)) if len(v) else 0.0


def footlock_stretch(J):
    """Pin each foot's ankle (xy) at the start of every contact segment; return mean / p90 of the distance between the
    pinned and the unpinned ankle = how far a foot-lock IK would have to pull the leg (> ~0.10 m breaks the knee)."""
    d = []
    for s in 'LR':
        low = np.minimum(J['heel' + s][:, 2], J['toe' + s][:, 2]) < CONTACT_Z
        a = np.where((J['toe' + s][:, 2] < J['heel' + s][:, 2])[:, None], J['toe' + s], J['heel' + s])[:, :2]; pin = None
        for i in range(len(a)):
            if low[i]:
                pin = a[i] if pin is None else pin; d.append(np.linalg.norm(a[i] - pin))
            else:
                pin = None
    d = np.array(d)
    return (float(d.mean()), float(np.percentile(d, 90))) if len(d) else (0.0, 0.0)


def engine_joints(frames):
    m = {'pelvis': 'pelvis', 'hipL': 'hipL', 'hipR': 'hipR', 'ankleL': 'anL', 'ankleR': 'anR', 'heelL': 'heelL',
         'heelR': 'heelR', 'toeL': 'toeL', 'toeR': 'toeR'}
    return {k: np.array([f['J'][v] for f in frames], float) for k, v in m.items()}


def self_test():
    """Query = the mocap clip's OWN root track (scaled to a 1.0 m pelvis). A correct matcher must replay the clip:
    trajectory error ~0, few jumps, skate equal to the mocap's own skate."""
    db = load_db(); Fdb, poses, meta, _ = prep_db(db, 1.0)
    c = db[0]; s = 1.0 / c['rest_pelvis']; J = {k: v * s for k, v in c['J'].items()}
    root = J['pelvis'][:, :2]; fwd = facing_from_hips(J['hipL'], J['hipR'])
    W, idx, jumps, te, jp = run_match(Fdb, poses, meta, root, fwd)
    # facing sign: forward must agree with the running direction in the approach (first 0.5 s)
    v = np.gradient(root, axis=0)[:15]; agree = float(np.mean((v * fwd[:15]).sum(1) > 0))
    ix = np.array(idx)
    low = np.concatenate([np.minimum(J['heel' + q][:, 2], J['toe' + q][:, 2]) for q in 'LR'])
    for k in J:
        J[k] = J[k] - np.array([0, 0, float(np.percentile(low, 10))])
    r = {'traj_err_m': te, 'jumps': len(jumps), 'contiguous_share': float(np.mean(ix[1:] == ix[:-1] + 1)),
         'mm_skate_mps': skate(W)[0], 'source_skate_mps': skate(J)[0],
         'facing_agrees_with_run': agree}
    print('SELFTEST', json.dumps(r)); return r


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--dump')
    ap.add_argument('--players', nargs='+'); ap.add_argument('--out'); ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--bias', type=float, default=0.15); ap.add_argument('--search', type=int, default=5)
    a = ap.parse_args()
    if a.selftest:
        return self_test()
    d = json.load(open(a.dump)); db = load_db(); res = {}
    for pid in a.players:
        fr = d['players'][pid]['frames']
        E = engine_joints(fr)
        root = np.array([f['root'] for f in fr], float)
        speed = np.linalg.norm(np.gradient(root, axis=0), axis=1) * FPS
        moving = speed > 0.3
        Fdb, poses, meta, (smin, smax) = prep_db(db, float(np.median(E['pelvis'][:, 2])))
        fwd = facing_from_hips(E['hipL'], E['hipR'])  # engine facing (so both use the same heading)
        W, idx, jumps, te, jp = run_match(Fdb, poses, meta, root, fwd, a.search, a.bias)
        r = {'frames': len(fr), 'moving_frames': int(moving.sum()), 'max_speed': float(speed.max()),
             'db_speed_range': [smin, smax], 'coverage': float(((speed >= smin) & (speed <= smax)).mean()),
             'coverage_moving': float(((speed >= smin) & (speed <= smax))[moving].mean()) if moving.any() else None,
             'engine_skate_mps': skate(E, moving), 'mm_skate_mps': skate(W, moving),
             'engine_skate_all': skate(E), 'mm_skate_all': skate(W),
             'engine_footlock_stretch_m': footlock_stretch(E), 'mm_footlock_stretch_m': footlock_stretch(W),
             'mm_traj_err_m': te, 'mm_jumps': len(jumps), 'mm_jump_pose_m': jp,
             'db_frames_used': len(set(idx))}
        res[pid] = r
        print(pid, json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}))
    if a.out:
        json.dump(res, open(a.out, 'w'), indent=1)


if __name__ == '__main__':
    main()
