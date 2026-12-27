import sys, os, json, numpy as np, cv2
sys.path.insert(0, '/tmp/ose2/v3'); sys.path.insert(0, '/tmp/ose2/edit')
import v3fx as V, tl3
P3 = '/tmp/ose2/pic3'
SH = {s[0]: s for s in tl3.shots()}

def sheet(frames, name, idx=None, extra=None):
    idx = idx or list(np.linspace(0, len(frames) - 1, 8).astype(int))
    row = [cv2.resize(frames[i], (270, 480)) for i in idx]
    im = np.hstack(row)
    cv2.imwrite(f'/tmp/ose2/sheets/fx_{name}.jpg', cv2.cvtColor(im, cv2.COLOR_RGB2BGR))

def run(cfg):
    sid = cfg['shot']; _, a, b, *_ = SH[sid]
    frames = V.load(f'{P3}/{sid}.mp4'); assert len(frames) == b - a, (len(frames), b - a)
    masks = V.person_masks(frames, f'/tmp/ose2/v3/mask_{sid}.npz')
    ref = cfg['ref']
    Hs, st = V.track(frames, ref, cfg['region'], masks)
    print(sid, 'inliers min/med', min(st), int(np.median(st)))
    layer0, _ = V.render_lines(cfg['lines'])
    if 'quad' in cfg: quad = cfg['quad']
    elif 'world' in cfg:                          # floor: text rectangle in court metres, projected with the fitted homography
        Hw = np.load(cfg['world']['H']); ha, wy0 = cfg['world']['a'], cfg['world']['y0']; wy1 = wy0 + 2 * ha * layer0.shape[0] / layer0.shape[1]
        cxw = cfg['world'].get('x0', 0)
        P = np.array([[-ha + cxw, wy0], [ha + cxw, wy0], [ha + cxw, wy1], [-ha + cxw, wy1]])
        q = np.c_[P, np.ones(4)] @ Hw.T; quad = (q[:, :2] / q[:, 2:3]).tolist()
    elif 'cx' in cfg or 'x0' in cfg:              # wall at 1:1 scale (layer is 2x): left edge or centre, top y, slope from the band edge
        s = V.band_edge(frames[ref], *cfg['edge_search'])[0] if 'edge_search' in cfg else cfg.get('slope', 0.0)
        wq, hq = layer0.shape[1] / 2 * cfg.get('k', 1.0), layer0.shape[0] / 2 * cfg.get('k', 1.0)
        x0 = cfg['x0'] if 'x0' in cfg else cfg['cx'] - wq / 2; x1 = x0 + wq; t0 = cfg['top']
        quad = [[x0, t0], [x1, t0 + s * wq], [x1, t0 + s * wq + hq], [x0, t0 + hq]]
        print(sid, 'slope %.4f quad' % s, np.round(quad).astype(int).tolist())
    else:                                         # wall: text block sits under the brick/padding edge, following its slope
        s, b0, ninl, nx = V.band_edge(frames[ref], *cfg['edge_search'])
        print(sid, 'band edge slope %.4f y0 %.1f (%d/%d)' % (s, b0, ninl, nx))
        x0, x1 = cfg['x']; top = cfg.get('below_edge', 18)
        layer_probe, _ = V.render_lines(cfg['lines'])
        hgt = (x1 - x0) * layer_probe.shape[0] / layer_probe.shape[1]
        y0l, y1r = s * x0 + b0 + top, s * x1 + b0 + top
        quad = [[x0, y0l], [x1, y1r], [x1, y1r + hgt], [x0, y0l + hgt]]
    layer, boxes = V.render_lines(cfg['lines'])
    times = [(a + i) / 30 for i in range(len(frames))]
    out, cs = V.composite(frames, masks, Hs, layer, boxes, quad, times, cfg)
    V.save(out, f'{P3}/fx_{sid}.mp4')
    sheet(out, sid, cfg.get('sheet_idx'))
    json.dump(dict(cfg=cfg, quad=[list(map(float, p)) for p in quad], inliers=st), open(f'/tmp/ose2/v3/fx_{sid}.json', 'w'), indent=0)
    return out

if __name__ == '__main__':
    cfgs = json.load(open(sys.argv[1]))
    for c in cfgs:
        if len(sys.argv) > 2 and c['shot'] not in sys.argv[2:]: continue
        run(c)
