#!/usr/bin/env python3
"""research9: multi-object tracking bench on SYNTHETIC detections generated from E2A's own engine plays.

Ground truth = the engine frame dump (10 players). A pinhole camera (elevated endline view, like a fixed tripod at a
training session) projects each player into a 1920x1080 image as a box; a synthetic "detector" adds box jitter, misses,
occlusion drops (a nearer player covering >= 60 % of a farther one) and false positives. Trackers from the Roboflow
`trackers` package (Apache-2.0: ByteTrack, SORT, OC-SORT) and a greedy-IoU baseline are scored with py-motmetrics (MIT):
MOTA, IDF1, ID switches, ms/frame. No footage, no model weights. Throwaway venv only (see S2_TECH_RADAR.md).
Usage: /tmp/lab/research9/venv/bin/python -I tools/lab/research9/tracking_bench.py --dumps d1.json d2.json --out res.json
"""
import argparse
import json
import time
import warnings

import numpy as np

warnings.filterwarnings('ignore')

IMG_W, IMG_H, F = 1920, 1080, 1250.0
CAM = np.array([0.0, -7.0, 6.5])     # behind the endline, 6.5 m high (tripod on a balcony)
LOOK = np.array([0.0, 7.0, 0.0])


def cam_basis():
    fwd = LOOK - CAM
    fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 0, 1.0])
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    return fwd, right, up


FWD, RIGHT, UP = cam_basis()


def project(p):
    d = p - CAM
    z = d @ FWD
    return np.array([IMG_W / 2 + F * (d @ RIGHT) / z, IMG_H / 2 - F * (d @ UP) / z]), z


def gt_boxes(frame, height=1.95, half_w=0.3):
    out = {}
    for pid, s in frame['P'].items():
        x, y = s[0], s[1]
        foot, z = project(np.array([x, y, 0.0]))
        head, _ = project(np.array([x, y, height]))
        side, _ = project(np.array([x, y, 0.0]) + RIGHT * half_w)
        w = abs(side[0] - foot[0]) * 2
        out[pid] = (np.array([foot[0] - w / 2, head[1], foot[0] + w / 2, foot[1]]), z)
    return out


def iou_mat(a, b):
    if len(a) == 0 or len(b) == 0:
        return np.zeros((len(a), len(b)))
    x1 = np.maximum(a[:, None, 0], b[None, :, 0]); y1 = np.maximum(a[:, None, 1], b[None, :, 1])
    x2 = np.minimum(a[:, None, 2], b[None, :, 2]); y2 = np.minimum(a[:, None, 3], b[None, :, 3])
    inter = np.clip(x2 - x1, 0, None) * np.clip(y2 - y1, 0, None)
    aa = (a[:, 2] - a[:, 0]) * (a[:, 3] - a[:, 1]); bb = (b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1])
    return inter / (aa[:, None] + bb[None, :] - inter + 1e-9)


def coverage(far, near):
    x1, y1 = max(far[0], near[0]), max(far[1], near[1]); x2, y2 = min(far[2], near[2]), min(far[3], near[3])
    inter = max(0, x2 - x1) * max(0, y2 - y1)
    return inter / ((far[2] - far[0]) * (far[3] - far[1]) + 1e-9)


SCEN = {
    'clean': dict(jit=0.01, miss=0.0, occ_drop=0.0, fp=0.0),
    'realistic': dict(jit=0.03, miss=0.05, occ_drop=0.7, fp=0.3),
    'hard': dict(jit=0.06, miss=0.15, occ_drop=0.9, fp=1.0),
}


def detections(gt, sc, rng):
    ids = list(gt)
    boxes, confs, gid = [], [], []
    for pid in ids:
        b, z = gt[pid]
        occluded = any(coverage(b, gt[q][0]) >= 0.6 and gt[q][1] < z for q in ids if q != pid)
        if rng.random() < sc['miss'] or (occluded and rng.random() < sc['occ_drop']):
            continue
        h = b[3] - b[1]
        boxes.append(b + rng.normal(0, sc['jit'] * h, 4))
        confs.append(rng.uniform(0.35, 0.6) if occluded else rng.uniform(0.6, 0.95))
        gid.append(pid)
    for _ in range(rng.poisson(sc['fp'])):
        cx, cy, h = rng.uniform(200, 1700), rng.uniform(300, 900), rng.uniform(80, 220)
        boxes.append(np.array([cx - h * 0.2, cy - h, cx + h * 0.2, cy]))
        confs.append(rng.uniform(0.2, 0.75))
        gid.append(None)
    return np.array(boxes).reshape(-1, 4), np.array(confs), gid


class GreedyIoU:
    """baseline: match each frame to the last box of every track by IoU, no motion model"""
    def __init__(self, thr=0.3, keep=10):
        self.tracks, self.next, self.thr, self.keep = {}, 1, thr, keep

    def update(self, boxes, confs):
        ids = [-1] * len(boxes)
        tids = list(self.tracks)
        if tids and len(boxes):
            M = iou_mat(boxes, np.array([self.tracks[t][0] for t in tids]))
            for _ in range(min(M.shape)):
                i, j = np.unravel_index(np.argmax(M), M.shape)
                if M[i, j] < self.thr:
                    break
                ids[i] = tids[j]; self.tracks[tids[j]] = (boxes[i], 0)
                M[i, :] = -1; M[:, j] = -1
        for i in range(len(boxes)):
            if ids[i] < 0 and confs[i] >= 0.5:
                ids[i] = self.next; self.tracks[self.next] = (boxes[i], 0); self.next += 1
        for t in list(self.tracks):
            if t not in ids:
                b, age = self.tracks[t]
                if age + 1 > self.keep:
                    del self.tracks[t]
                else:
                    self.tracks[t] = (b, age + 1)
        return ids


def run(dump, scen, tracker_name, seed=0, hz=30):
    import motmetrics as mm
    import supervision as sv
    import trackers as T
    d = json.load(open(dump))
    step = max(1, round(d['fps'] / hz))
    frames = d['frames'][::step]
    rng = np.random.default_rng(seed)
    if tracker_name == 'greedy-iou':
        tr = GreedyIoU()
    else:
        tr = {'bytetrack': T.ByteTrackTracker, 'sort': T.SORTTracker, 'ocsort': T.OCSORTTracker}[tracker_name](frame_rate=hz)
    acc = mm.MOTAccumulator(auto_id=True)
    t_ms = 0.0
    for fr in frames:
        gt = gt_boxes(fr)
        boxes, confs, _ = detections(gt, SCEN[scen], rng)
        t0 = time.perf_counter()
        if tracker_name == 'greedy-iou':
            ids = tr.update(boxes, confs); out_b = boxes; out_id = ids
        else:
            det = sv.Detections(xyxy=boxes.astype(float), confidence=confs.astype(float), class_id=np.zeros(len(boxes), int))
            res = tr.update(det)
            keep = res.tracker_id is not None and len(res) > 0
            out_b = res.xyxy if keep else np.zeros((0, 4)); out_id = list(res.tracker_id) if keep else []
            sel = [k for k, v in enumerate(out_id) if v is not None and v >= 0]
            out_b = out_b[sel] if len(sel) else np.zeros((0, 4)); out_id = [out_id[k] for k in sel]
        t_ms += (time.perf_counter() - t0) * 1000
        gids = list(gt)
        gb = np.array([gt[g][0] for g in gids])
        valid = [k for k, v in enumerate(out_id) if v is not None and v >= 0]
        hb = np.array([out_b[k] for k in valid]).reshape(-1, 4)
        dist = 1 - iou_mat(gb, hb)
        dist[dist > 0.5] = np.nan
        acc.update([sorted(fr['P']).index(g) + 1 for g in gids], [int(out_id[k]) for k in valid], dist)
    mh = mm.metrics.create()
    s = mh.compute(acc, metrics=['mota', 'idf1', 'num_switches', 'num_fragmentations', 'mostly_tracked', 'num_unique_objects'], name='x')
    r = s.iloc[0].to_dict()
    return {'dump': dump.split('/')[-1], 'scenario': scen, 'tracker': tracker_name, 'frames': len(frames),
            'MOTA': round(float(r['mota']), 3), 'IDF1': round(float(r['idf1']), 3), 'IDsw': int(r['num_switches']),
            'frag': int(r['num_fragmentations']), 'ms_per_frame': round(t_ms / len(frames), 2)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dumps', nargs='+', required=True)
    ap.add_argument('--out', default='/tmp/lab/research9/tracking.json')
    ap.add_argument('--seeds', type=int, default=3)
    a = ap.parse_args()
    rows = []
    for dmp in a.dumps:
        for sc in SCEN:
            for trn in ['greedy-iou', 'sort', 'bytetrack', 'ocsort']:
                rs = [run(dmp, sc, trn, seed=s) for s in range(a.seeds)]
                agg = dict(rs[0])
                for k in ['MOTA', 'IDF1', 'IDsw', 'frag', 'ms_per_frame']:
                    agg[k] = round(float(np.mean([r[k] for r in rs])), 3)
                rows.append(agg)
                print(json.dumps(agg))
    json.dump({'camera': {'pos': CAM.tolist(), 'look': LOOK.tolist(), 'f_px': F}, 'scenarios': SCEN, 'rows': rows}, open(a.out, 'w'), indent=1)


if __name__ == '__main__':
    main()
