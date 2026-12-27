"""Render the composition tests (plate + painted map) for the new s2b: 64 frames, plate frames W0..W0+63, reel 5.333-7.467 s."""
import sys, json, numpy as np, cv2, os
sys.path.insert(0, '/tmp/ose7/scripts'); sys.path.insert(0, '/tmp/ose6/scripts')
import variants as VA, court as C, v6fx as V, court_map_fx as F, clean_floor as CF
W0, N, T0 = 172, 64, 160 / 30
ORANGE = (243, 130, 15); LINE = (4, 2, 2)
TL = dict(g0=5.50, g1=6.40, r0=6.40, r1=6.97, p_dur=0.45)   # outline 0.90 s, route 0.57 s landing on the 6.97 s music accent, hold to the cut
ROUTE_KM = [(-1400, -50), (-700, 120), (-50, 260)]
def state_at(t, tl=TL):
    s = dict(grow=float(F.ease_sine((t - tl['g0']) / (tl['g1'] - tl['g0']))), route=float(F.ease_out((t - tl['r0']) / (tl['r1'] - tl['r0']))))
    x = (t - tl['r1']) / (3 / 30)
    if x > 0: s['dot'] = float(np.clip(x, 0, 1)); s['dot_s'] = 0.6 + 0.4 * float(F.ease_out(x))
    y = (t - tl['r1']) / tl['p_dur']
    if 0 < y < 1: s['pulse_r'] = 0.08 + 0.22 * float(F.ease_out(y)); s['pulse_a'] = 0.75 * (1 - y) ** 1.5
    return s
REF = 221          # landing frame: the route is designed on screen here, then projected onto the floor (so it stays painted and tracked)
def route_floor(H, bcn, start_dx=405, start_dy=250, bulge=80):
    """thin air-route arc entering from beyond the right edge over the empty half of the key and landing on Barcelona from the sea side."""
    E = C.proj(H, np.array([bcn]))[0]; S = E + np.array([start_dx, start_dy]); ch = E - S; perp = np.array([ch[1], -ch[0]]) / np.linalg.norm(ch)
    if perp[1] > 0: perp = -perp                                   # bulge up and to the right on screen
    pts = F.bezier(S, S + ch / 3 + bulge * perp, S + 2 * ch / 3 + bulge * perp, E, 300)
    q = np.column_stack([pts, np.ones(len(pts))]) @ np.linalg.inv(H).T; P = q[:, :2] / q[:, 2:3]; P[-1] = bcn
    return P
def courtmap(name, Hw=None):
    o = VA.variant(name)
    if Hw is None: Hw = np.load('/tmp/ose7/track/Hwin_170_255.npy')
    return o, F.CourtMap(o['outline'], o['split'], o['bcn'], route_floor(Hw[REF - 170], o['bcn']))
CLEAN = np.load('/tmp/ose7/track/clean_floor.npy')
def render(name, out_mp4, fr, Hw, masks, w0=W0, tl=TL):
    o, cm = courtmap(name, Hw); frames = []
    for k in range(N):
        i = w0 + k; t = T0 + k / 30; H = Hw[i - 170]
        Hp, Hn_ = Hw[max(i - 1, 170) - 170], Hw[min(i + 1, 255) - 170]
        c = np.array([[-0.8, 3.4]]); mv = (C.proj(Hn_, c) - C.proj(Hp, c))[0] / 2
        roi = (0, 640, 1080, 1700); mt = F.tight_matte(fr[i], masks[i], roi)
        occ, _ = CF.occluder(fr[i], H, CLEAN, roi); mt[640:1700] = np.maximum(mt[640:1700], occ)
        img, _, _ = F.paint(fr[i], H, cm, roi, state_at(t, tl), mt, LINE, ORANGE, motion=mv)
        frames.append(img)
    V.save(frames, out_mp4); return frames
if __name__ == '__main__':
    fr = V.load('/tmp/ose7/plate/g4382_full30.mp4'); Hw = np.load('/tmp/ose7/track/Hwin_170_255.npy')
    masks = np.load('/tmp/ose7/track/g4382_full_masks.npz')['m']; os.makedirs('/tmp/ose7/fx/tests', exist_ok=True)
    for n in sys.argv[1]:
        render(n, f'/tmp/ose7/fx/tests/fx_{n}.mp4', fr, Hw, masks); print('done', n)
