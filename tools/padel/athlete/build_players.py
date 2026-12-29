"""E2A Padel Studio / players: four padel bodies on the E2A 27-bone skeleton (Blender venv, headless).

    /opt/venv-bpy/bin/python tools/padel/athlete/build_players.py [S1 S2 R1 R2]

Same CC0 MakeHuman base and the same material names as the A4 athletes of the Graphics Engine (whose files are not touched), but:
  - padel proportions: 1.76 to 1.85 m, natural head and leg length, lean arms and legs (no basketball body made smaller)
  - the whole body stays under the clothes (it is what the cloth simulation collides with); arms, shoulders, hands and knees get one more
    step of subdivision, for close shots
  - hands with the solved grip (grip.py); its constants go into the rig file, where solver, renderer and quality control read them
Writes template/public/padel/athletes/: a4_<body>.glb, a4-<body>.rig.json (the engine recognises faces by <body>), body_<id>.npz (for the
clothes). Generated, not versioned.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grip as G  # noqa: E402  (puts the A4 builder on the path)
from a4lib import *  # noqa: E402,F403
import a4lib as L4  # noqa: E402
import a4parts as AP  # noqa: E402
import build_a4 as BA  # noqa: E402

OUT = os.path.join(ROOT, 'template', 'public', 'padel', 'athletes')
CAST = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'players.json')))
T0 = time.time()
log = lambda *x: print('[%.0fs]' % (time.time() - T0), *x, flush=True)


class PadelBody(L4.Body):
    """MakeHuman body with free height and proportions; joints stay where nature puts them"""

    def __init__(self, c):
        m, lo = c['macro'], {**{k: v for k, v in L4.COMMON.items() if 'hand' not in k}, **L4._lr(c['local'])}
        mh_body.MACRO.clear(); mh_body.MACRO.update({**{U + k: v for k, v in m.items()}, **ETH, L4.HT: c['tall'], L4.PR: c['ideal']})
        mh_body.LOCAL.clear(); mh_body.LOCAL.update(lo)
        b = mh_body.build(None)
        self.scale, self.B = b['scale'], b['B']
        self.sk = SK.build(b)
        self.V = self.sk['V'].copy()
        self.J, self.rest, self.lm = self.sk['J'], self.sk['rest'], self.sk['lm']
        self.F, self.FU, self.UV, self.reg = self.B['F'], self.B['FU'], self.B['UV'], self.B['regions']
        self.W = weights27(self.B)
        self.prof = c['body']


class T:
    pass


def topology(b):
    """visible skin (everything but mouth, eye sockets and what is inside the shoe), arms, neck, hands and knees refined once"""
    t = T()
    F, FU, UV, reg = b.F, b.FU, b.UV, b.reg
    V = b.V[:NBODY]
    t.Fb = tris_of(F); t.Ab = adjacency(t.Fb, NBODY)
    isl = BA.uv_islands(FU, UV)
    fl = np.isin(isl, [i for i in np.unique(isl) if BA.is_inner(F[isl == i], FU[isl == i], UV)])
    c = V[F].mean(1); t.SOCK_Z = 0.285
    fl |= (reg[F[:, 0]] == 9) | ((c[:, 2] < t.SOCK_Z - 0.05) & np.isin(reg[F[:, 0]], [8, 255]))
    Fk, FUk = F[~fl], FU[~fl]
    rf, ck = reg[Fk[:, 0]], V[Fk].mean(1)
    kz = b.J['lowerleg01.L____head'][2]
    sel = np.isin(rf, [4, 5, 6]) | ((rf == 1) & (ck[:, 2] < 1.80)) | (np.isin(rf, [7, 8, 255]) & (np.abs(ck[:, 2] - kz) < 0.16))
    T_, TU, C, UVr = BA.refine(Fk, FUk, UV, NBODY, sel)
    key = np.stack([T_.ravel(), TU.ravel()], 1)
    uq, inv = np.unique(key, axis=0, return_inverse=True)
    t.T = inv.ravel().reshape(-1, 3)
    t.src = uq[:, 0]
    t.UV = np.stack([UVr[uq[:, 1], 0], 1 - UVr[uq[:, 1], 1]], 1)
    t.S = C[t.src]
    t.weld = np.unique(t.src, return_inverse=True)[1]
    return t


def build(pid):
    c = CAST[pid]; name = c['body']; sc = c['height'] / 2.10
    b = PadelBody(c)
    face = AP.DEFAULT[name]['face']
    dF = {f: b.face_delta(f) for f in FACES}
    V_all = b.V + dF[face]
    fingers = finger_frames(b.J)
    V_all = V_all.copy()
    V_all[:NBODY], hands, info = G.shapes(b, V_all[:NBODY], fingers, sc, log)
    V = V_all[:NBODY]
    t = topology(b)
    W = BA.smooth_weights(b, t)
    for s in 'LR':
        for f in ('fingers1.', 'fingers2.', 'thumb.'):
            W[:, BI['hand.' + s]] += W[:, BI[f + s]]; W[:, BI[f + s]] = 0
    poses = BA.key_poses(b)
    corr, _ = BA.body_correctives(b, V, W, t.Ab, poses)
    faces = {f'face.{f}': (dF[f] - dF[face])[:NBODY] for f in FACES if f != face}
    Nb = vnormals(V, t.Fb)
    p = Part('E2A_Body', 'E2A_skin', t.S @ V, t.T, t.UV, t.S @ W, weld=t.weld)
    N0 = t.S @ Nb; p.N = N0 / np.linalg.norm(N0, axis=1, keepdims=True); p.morphN = {}
    for nm, d in {**corr, **faces, **hands}.items():
        p.morph[nm] = t.S @ d
        if np.abs(d).max() > 1e-5:
            n1 = t.S @ vnormals(V + d, t.Fb); n1 /= np.linalg.norm(n1, axis=1, keepdims=True)
            p.morphN[nm] = np.where(np.abs(p.morph[nm]).max(1, keepdims=True) > 5e-5, n1 - p.N, 0)
    parts = [p] + AP.socks(b, t, V, Nb, W, corr, '0') + AP.shoes(b, V, '0') + AP.eyes(b, V_all, {f'face.{f}': dF[f] - dF[face] for f in FACES if f != face}, '0')
    ears = AP.headband(b, _ref(), V, faces) if c.get('headband') else None
    if ears:
        parts.append(ears[0])
    if c.get('wristband'):
        s = c['wristband']; w, e = b.J[f'wrist.{s}____head'], b.J[f'lowerarm01.{s}____head']; d = (e - w) / np.linalg.norm(e - w)
        parts.append(AP.limb_part(f'E2A_Wristband_{s}', 'E2A_accessory', AP.limb_tube(V, b.F, AP.region_ids(b, [5, 6, 4], s), w + d * 0.036, w + d * 0.100, 6, 28, 0.0050, W)))
    for q in parts:
        if q.name == 'E2A_Eyes':
            q.color = AP.lid_shade(q.V[:, 2])
        else:
            q.color = np.ones(len(q.V))
    ao(parts, b)
    rig = rig_json(b, name, [dict(name=n, **poses[n]['meta']) for n in ('knee.L', 'elbow.L', 'knee.R', 'elbow.R', 'hip.L', 'hip.R', 'trunk', 'shoulder.L', 'shoulder.R')], AP.DEFAULT[name]) if name in PROFILES else None
    rig.update(version='e2a-padel-player', variant=pid, height_m=c['height'], source='MakeHuman base mesh and targets (ara3d-data 1.1.0, CC0-1.0) morphed by tools/padel/athlete/build_players.py')
    rig['grip'] = {k: {a: (np.round(v, 6).tolist() if isinstance(v, np.ndarray) else v) for a, v in q.items()} for k, q in info.items()}
    os.makedirs(OUT, exist_ok=True)
    json.dump(rig, open(os.path.join(OUT, f'a4-{name}.rig.json'), 'w'), separators=(',', ':'))
    mats, imgs = AP.gltf_materials(name)[:2]
    fn = os.path.join(OUT, f'a4_{name}.glb')
    sz = write_glb(fn, parts, b.rest, mats, ['../../gev2/athletes/' + i for i in imgs], extras={'player': pid, 'height_m': c['height'], 'licence': 'CC0-1.0 (MakeHuman base) + E2A own work'})
    np.savez_compressed(os.path.join(OUT, f'body_{pid}.npz'), V=V, F=b.F, W=W, N=Nb, reg=b.reg[:NBODY], corr=np.array([corr[n] for n in poses]), corr_names=np.array(list(poses)), pala=hands['pala.R'],
                        **{'J_' + k: np.asarray(v) for k, v in b.J.items()})
    h = lambda a, z: np.linalg.norm(b.rest[a]['head'] - b.rest[z]['head']) * sc
    hd = np.where(b.reg[:NBODY] == 0)[0]
    log(pid, name, '%.2f MB' % (sz / 1e6), {q.name: len(q.T) for q in parts}, 'shoulders %.2f arm %.2f thigh %.2f shin %.2f hips z %.2f head %.3f (1/%.1f)' % (
        2 * abs(b.rest['upperarm.L']['head'][0]) * sc, h('upperarm.L', 'forearm.L') + h('forearm.L', 'hand.L'), h('thigh.L', 'shin.L'), h('shin.L', 'foot.L'), b.rest['hips']['head'][2] * sc, np.ptp(V[hd, 2]) * sc, 2.1 / np.ptp(V[hd, 2])))


_r = {}


def _ref():
    if 'b' not in _r:
        _r['b'] = L4.Body('alero')
    return _r['b']


def ao(parts, b):
    """soft occlusion between the fingers, under the chin, in the arm pit: 0.55 .. 1, from the rest pose"""
    BA.vertex_ao([q for q in parts if q.name not in ('E2A_Eyes',)], rays=24, dist=0.10, lo=0.62)


if __name__ == '__main__':
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for pid in (sys.argv[1:] or list(CAST)):
        build(pid)
