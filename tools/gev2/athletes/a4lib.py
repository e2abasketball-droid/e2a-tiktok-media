"""E2A Graphics Engine V2 / athletes "A4": shared helpers (mesh maths, body profiles, rig, GLB in/out, posing).

numpy + scipy; runs in the Blender venv (/opt/venv-bpy/bin/python) and in the system Python. Body, morph targets and
joints: MakeHuman base mesh through the existing readers tools/blender/{mh_pack,mh_body,skeleton}.py (imported, not edited).
Space: play / Blender space, metres, z up, the rest body faces -y, his left side at +x. GLB = three.js space (x, z, -y).
"""
import json
import math
import os
import struct
import sys

if '/usr/local/lib/python3.13/site-packages' not in sys.path:
    sys.path.append('/usr/local/lib/python3.13/site-packages')  # PIL / scipy for the Blender venv (same Python 3.13)
import numpy as np
import scipy.sparse as sp
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
os.environ.setdefault('E2A_MH_ASSETS', '/tmp/gev2/mh/pkg/package/assets')
ASSETS = os.environ['E2A_MH_ASSETS']
sys.path.insert(0, os.path.join(ROOT, 'tools', 'blender'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'gev2'))
import mh_pack as M
import mh_body
import skeleton as SK
import anim as AN

SK.enable_fingers()
NBODY = mh_body.NBODY
NAMES = list(SK.NAMES)
BI = {n: i for i, n in enumerate(NAMES)}
OUTDIR = os.path.join(ROOT, 'template', 'public', 'gev2', 'athletes')
WORK = os.environ.get('E2A_A4_WORK', '/tmp/gev2/a4')
REF_RIG = os.path.join(ROOT, 'template/src/t3d/realism-v3-2/rigs/e2a-off-v32.rig.json')
smo = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))


# ------------------------------------------------------------------------------------------------ profiles and faces
def _lr(d):
    out = {}
    for k, v in d.items():
        if '#' in k:
            out[k.replace('#', 'l')] = v; out[k.replace('#', 'r')] = v
        else:
            out[k] = v
    return out


U = 'macrodetails/universal-male-young-'
HT = 'macrodetails/height/male-young-averagemuscle-averageweight-maxheight'
PR = 'macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions'
ETH = {'macrodetails/caucasian-male-young': 0.34, 'macrodetails/african-male-young': 0.5, 'macrodetails/asian-male-young': 0.16}
COMMON = _lr({'torso/torso-vshape-incr': 0.45, 'hip/hip-scale-horiz-decr': 0.45, 'hip/hip-scale-depth-decr': 0.2, 'stomach/stomach-tone-incr': 0.5,
              'buttocks/buttocks-volume-decr': 0.25, 'neck/neck-back-scale-depth-incr': 0.35, 'armslegs/#-lowerleg-muscle-incr': 0.55,
              'armslegs/#-lowerarm-muscle-incr': 0.45, 'armslegs/#-upperarm-shoulder-muscle-incr': 0.5, 'armslegs/#-hand-scale-incr': 0.12,
              'armslegs/#-hand-fingers-length-incr': 0.15})
# height_m is the real height: the engine scale is sc = height_m / 2.10 (every rig keeps H = 2.10 m, like e2a-off-v32)
PROFILES = {
    'base': dict(role='point guard', height_m=1.88, macro={U + 'averagemuscle-averageweight': 0.45, U + 'averagemuscle-minweight': 0.2, U + 'maxmuscle-averageweight': 0.35},
                 local={'torso/torso-scale-horiz-incr': 0.15, 'torso/torso-muscle-dorsi-incr': 0.2, 'neck/neck-scale-horiz-incr': 0.3, 'armslegs/#-upperarm-muscle-incr': 0.35,
                        'armslegs/#-upperleg-muscle-incr': 0.2, 'head/head-scale-vert-incr': 0.42, 'head/head-scale-horiz-incr': 0.38, 'head/head-scale-depth-incr': 0.36}),
    'escolta': dict(role='shooting guard', height_m=1.96, macro={U + 'averagemuscle-averageweight': 0.4, U + 'averagemuscle-minweight': 0.12, U + 'maxmuscle-averageweight': 0.48},
                    local={'torso/torso-scale-horiz-incr': 0.3, 'torso/torso-muscle-dorsi-incr': 0.3, 'neck/neck-scale-horiz-incr': 0.3, 'armslegs/#-upperarm-muscle-incr': 0.4,
                           'armslegs/#-upperleg-muscle-incr': 0.2, 'armslegs/#-lowerarm-scale-vert-incr': 0.12, 'head/head-scale-vert-incr': 0.32, 'head/head-scale-horiz-incr': 0.28,
                           'head/head-scale-depth-incr': 0.26}),
    'alero': dict(role='small forward', height_m=2.02, macro={U + 'averagemuscle-averageweight': 0.34, U + 'maxmuscle-minweight': 0.08, U + 'maxmuscle-averageweight': 0.58},
                  local={'torso/torso-scale-horiz-incr': 0.5, 'torso/torso-muscle-dorsi-incr': 0.4, 'torso/torso-muscle-pectoral-incr': 0.2, 'neck/neck-scale-horiz-incr': 0.35,
                         'armslegs/#-upperarm-muscle-incr': 0.5, 'armslegs/#-upperleg-muscle-incr': 0.25, 'armslegs/#-lowerarm-scale-vert-incr': 0.2, 'armslegs/#-upperarm-scale-vert-incr': 0.1,
                         'head/head-scale-vert-incr': 0.24, 'head/head-scale-horiz-incr': 0.2, 'head/head-scale-depth-incr': 0.18}),
    'ala-pivot': dict(role='power forward', height_m=2.07, macro={U + 'averagemuscle-averageweight': 0.2, U + 'averagemuscle-maxweight': 0.06, U + 'maxmuscle-averageweight': 0.74},
                      local={'torso/torso-scale-horiz-incr': 0.8, 'torso/torso-muscle-dorsi-incr': 0.5, 'torso/torso-muscle-pectoral-incr': 0.35, 'neck/neck-scale-horiz-incr': 0.55,
                             'armslegs/#-upperarm-muscle-incr': 0.65, 'armslegs/#-upperleg-muscle-incr': 0.35, 'armslegs/#-lowerarm-scale-vert-incr': 0.15, 'armslegs/#-upperarm-scale-vert-incr': 0.1,
                             'head/head-scale-vert-incr': 0.17, 'head/head-scale-horiz-incr': 0.14, 'head/head-scale-depth-incr': 0.12}),
    'pivot': dict(role='centre', height_m=2.13, macro={U + 'averagemuscle-averageweight': 0.12, U + 'averagemuscle-maxweight': 0.16, U + 'maxmuscle-averageweight': 0.72},
                  local={'torso/torso-scale-horiz-incr': 0.95, 'torso/torso-scale-depth-incr': 0.25, 'torso/torso-muscle-dorsi-incr': 0.55, 'torso/torso-muscle-pectoral-incr': 0.35,
                         'neck/neck-scale-horiz-incr': 0.65, 'armslegs/#-upperarm-muscle-incr': 0.6, 'armslegs/#-upperleg-muscle-incr': 0.45, 'armslegs/#-lowerleg-scale-horiz-incr': 0.15,
                         'armslegs/#-lowerarm-scale-vert-incr': 0.28, 'armslegs/#-upperarm-scale-vert-incr': 0.18, 'armslegs/#-hand-scale-incr': 0.22,
                         'head/head-scale-vert-incr': 0.1, 'head/head-scale-horiz-incr': 0.08, 'head/head-scale-depth-incr': 0.06}),
}
# fictional generic faces: weights over MakeHuman face targets, applied to the head only (never modelled after a person). V2.1: skull, nose, lips, jaw and eyes of
# every recipe differ on purpose (the first five shared them), and left and right are never quite the same. f6 and f7 are new; `zero` and what follows it are not
# faces but expressions, see face.ts: weight w of an expression together with -w of `zero` adds that expression to any mix of faces.
FACES = {
    'f1': {'macrodetails/african-male-young': 0.55, 'macrodetails/caucasian-male-young': -0.35, 'head/head-oval': 0.55, 'forehead/forehead-scale-vert-incr': 0.35, 'chin/chin-width-incr': 0.10, 'chin/chin-prominent-incr': 0.35, 'chin/chin-bones-incr': 0.35,
           'cheek/#-cheek-bones-incr': 0.55, 'nose/nose-width3-incr': 0.45, 'nose/nose-scale-vert-decr': 0.20, 'nose/nose-point-up': 0.15, 'mouth/mouth-lowerlip-volume-incr': 0.40, 'mouth/mouth-upperlip-volume-incr': 0.35, 'mouth/mouth-scale-vert-incr': 0.25,
           'eyes/#-eye-height2-decr': 0.2, 'eyebrows/eyebrows-trans-forward': 0.25, 'eyebrows/eyebrows-trans-up': 0.25, 'eyes/l-eye-corner2-up': 0.22, 'mouth/mouth-trans-in': 0.08},
    'f2': {'macrodetails/african-male-young': 0.40, 'macrodetails/caucasian-male-young': -0.25, 'head/head-square': 0.65, 'head/head-fat-incr': 0.18, 'chin/chin-width-incr': 0.75, 'chin/chin-bones-incr': 0.75, 'chin/chin-height-incr': 0.25,
           'nose/nose-width2-incr': 0.55, 'nose/nose-flaring-incr': 0.55, 'nose/nose-volume-incr': 0.30, 'forehead/forehead-nubian-decr': 0.35, 'eyebrows/eyebrows-trans-down': 0.45, 'eyebrows/eyebrows-trans-forward': 0.65, 'eyes/#-eye-scale-decr': 0.15,
           'eyes/#-eye-push2-in': 0.25, 'mouth/mouth-scale-horiz-incr': 0.25, 'mouth/mouth-lowerlip-volume-incr': 0.30, 'eyes/r-eye-corner1-down': 0.15, 'nose/nose-trans-in': 0.06},
    'f3': {'macrodetails/african-male-young': 0.10, 'macrodetails/caucasian-male-young': 0.15, 'macrodetails/asian-male-young': -0.1, 'head/head-rectangular': 0.60, 'head/head-fat-decr': 0.30, 'chin/chin-width-incr': 0.15, 'chin/chin-bones-incr': 0.50,
           'chin/chin-prominent-incr': 0.45, 'chin/chin-height-incr': 0.25, 'cheek/#-cheek-volume-decr': 0.60, 'nose/nose-scale-vert-incr': 0.35, 'nose/nose-hump-incr': 0.45, 'nose/nose-scale-depth-incr': 0.20, 'nose/nose-point-down': 0.20,
           'mouth/mouth-upperlip-volume-decr': 0.20, 'eyebrows/eyebrows-trans-forward': 0.35, 'eyebrows/eyebrows-angle-down': 0.40, 'eyes/#-eye-corner2-down': 0.25, 'cheek/l-cheek-bones-incr': 0.22, 'nose/nose-trans-out': 0.07},
    'f4': {'macrodetails/caucasian-male-young': 0.65, 'macrodetails/african-male-young': -0.50, 'macrodetails/asian-male-young': -0.1, 'head/head-rectangular': 0.15, 'head/head-square': 0.30, 'chin/chin-width-incr': 0.40, 'chin/chin-bones-incr': 0.65,
           'chin/chin-prominent-incr': 0.30, 'chin/chin-cleft-incr': 0.35, 'nose/nose-width2-decr': 0.25, 'nose/nose-width3-decr': 0.20, 'nose/nose-point-width-incr': 0.15, 'nose/nose-greek-incr': 0.25, 'eyebrows/eyebrows-trans-forward': 0.55,
           'eyebrows/eyebrows-trans-down': 0.35, 'mouth/mouth-scale-horiz-incr': 0.20, 'mouth/mouth-upperlip-height-decr': 0.25, 'eyes/#-eye-trans-in': 0.12, 'mouth/mouth-angles-down': 0.10, 'eyes/l-eye-height2-decr': 0.18},
    'f5': {'macrodetails/asian-male-young': 0.55, 'macrodetails/african-male-young': -0.35, 'macrodetails/caucasian-male-young': -0.15, 'head/head-oval': 0.10, 'head/head-diamond': 0.45, 'chin/chin-bones-incr': 0.30, 'chin/chin-width-decr': 0.15,
           'cheek/#-cheek-bones-incr': 0.60, 'cheek/#-cheek-volume-incr': 0.15, 'nose/nose-curve-concave': 0.25, 'nose/nose-point-up': 0.25, 'nose/nose-scale-depth-decr': 0.20, 'eyebrows/eyebrows-trans-forward': 0.20, 'eyebrows/eyebrows-trans-up': 0.20,
           'mouth/mouth-upperlip-volume-incr': 0.15, 'mouth/mouth-cupidsbow-incr': 0.30, 'eyes/r-eye-corner2-up': 0.20, 'chin/chin-prominent-decr': 0.10},
    # young, narrow chin, short wide nose, big lips, ears that stand out
    'f6': {'macrodetails/african-male-young': 0.30, 'macrodetails/asian-male-young': 0.10, 'macrodetails/caucasian-male-young': -0.25, 'head/head-invertedtriangular': 0.55, 'head/head-round': 0.20, 'forehead/forehead-nubian-incr': 0.35, 'chin/chin-width-decr': 0.35,
           'chin/chin-bones-incr': 0.20, 'chin/chin-height-decr': 0.20, 'nose/nose-scale-vert-decr': 0.30, 'nose/nose-width3-incr': 0.35, 'nose/nose-point-up': 0.30, 'mouth/mouth-lowerlip-volume-incr': 0.55, 'mouth/mouth-upperlip-volume-incr': 0.50,
           'mouth/mouth-scale-horiz-decr': 0.15, 'ears/#-ear-wing-incr': 0.45, 'ears/#-ear-scale-incr': 0.20, 'eyes/#-eye-corner2-up': 0.30, 'eyebrows/eyebrows-trans-up': 0.15, 'eyes/r-eye-height2-decr': 0.15},
    # the veteran: long jaw, a nose that was broken once, lines round mouth and eyes
    'f7': {'macrodetails/caucasian-male-young': 0.30, 'macrodetails/african-male-young': -0.05, 'head/head-rectangular': 0.30, 'head/head-age-incr': 0.30, 'forehead/forehead-temple-decr': 0.30, 'chin/chin-width-incr': 0.60, 'chin/chin-bones-incr': 0.60,
           'chin/chin-jaw-drop-incr': 0.25, 'nose/nose-hump-incr': 0.55, 'nose/nose-width2-incr': 0.30, 'nose/nose-trans-in': 0.16, 'nose/nose-volume-incr': 0.25, 'mouth/mouth-laugh-lines-in': 0.45, 'mouth/mouth-upperlip-volume-decr': 0.15,
           'eyes/#-eye-bag-incr': 0.35, 'eyebrows/eyebrows-trans-forward': 0.60, 'eyebrows/eyebrows-trans-down': 0.30, 'cheek/#-cheek-inner-decr': 0.30, 'ears/#-ear-lobe-incr': 0.30, 'eyes/r-eye-corner2-down': 0.20},
    'zero': {},
    # breathing hard: the mouth stands open a little, the nostrils wide; focus: brows down and together
    'breathe': {'expression/units/caucasian/mouth-open': 0.34, 'expression/units/caucasian/nose-left-dilatation': 0.40, 'expression/units/caucasian/nose-right-dilatation': 0.40},
    'focus': {'expression/units/caucasian/eyebrows-left-down': 0.75, 'expression/units/caucasian/eyebrows-right-down': 0.70, 'expression/units/caucasian/mouth-compression': 0.15},
}
FACES = {k: _lr(v) for k, v in FACES.items()}

_cache = {}


def base_pack():
    if 'B' not in _cache:
        _cache['B'] = M.base(os.path.join(ASSETS, 'base.pack'))
    if 'T' not in _cache:
        _cache['T'] = M.Targets(os.path.join(ASSETS, 'targets.pack'))
    return _cache['B'], _cache['T']


_base0 = M.base


def _base_cached(p):
    if 'B' not in _cache:
        _cache['B'] = _base0(p)
    return _cache['B']


M.base = _base_cached  # the pack is parsed once per process
# mh_body.curl_fingers bends the fingers about the PALM NORMAL (sideways): middle and ring finger cross over the index, the "claw" of every
# earlier mesh. A4 starts from the straight MakeHuman hand and poses it in a4hands.py.
mh_body.curl_fingers = lambda P, B, J: P


class Body:
    """one profile: V (19158, 3) with helpers, J joints, rest bones, W (19158, 27) skin weights, faces / uv of the base mesh"""

    def __init__(self, prof, extra=None, align=True):
        P = PROFILES[prof]
        mh_body.MACRO.clear(); mh_body.MACRO.update({**P['macro'], **ETH, HT: 0.75, PR: 0.8})
        mh_body.LOCAL.clear()
        for k, v in {**COMMON, **_lr(P['local'])}.items():
            mh_body.LOCAL[k] = v
        b = mh_body.build(extra)
        self.scale, self.B = b['scale'], b['B']
        if align:
            # same joint heights for hips / knees / ankles as e2a-off-v32: planted feet of the existing baked animations stay planted
            ref = json.load(open(REF_RIG))['restJoints']
            jz = lambda k: b['J'][k][2]
            from scipy.interpolate import PchipInterpolator
            top = mh_body.H_BODY
            kn = [(-1.0, -1.0), (0.0, 0.0), (jz('foot.L____head'), ref['ankleL'][2] - SK.SOLE), (jz('lowerleg01.L____head'), ref['kneeL'][2] - SK.SOLE),
                  (jz('upperleg01.L____head'), ref['hipL'][2] - SK.SOLE), (top, top), (top + 1, top + 1)]
            f = PchipInterpolator([k[0] for k in kn], [k[1] for k in kn])
            b['V'][:, 2] = f(b['V'][:, 2])
            for k in b['J']:
                b['J'][k] = np.array([b['J'][k][0], b['J'][k][1], float(f(b['J'][k][2]))])
        self.sk = SK.build(b)
        self.V = self.sk['V'].copy()  # all vertices incl. helpers, soles 2 cm up
        self.J, self.rest, self.lm = self.sk['J'], self.sk['rest'], self.sk['lm']
        self.F, self.FU, self.UV, self.reg = self.B['F'], self.B['FU'], self.B['UV'], self.B['regions']
        self.W = weights27(self.B)
        self.prof = prof

    def face_delta(self, face, amount=1.0):
        """(19158, 3) play-space displacement of one face recipe, masked to the head (fades out down the neck)"""
        _, T = base_pack()
        n = len(self.V)
        D = np.zeros((n, 3))
        for k, w in FACES[face].items():
            if k not in T.meta['targets']:
                print('missing target', k); continue
            D += w * T.delta(k, n)
        D = np.stack([D[:, 0], -D[:, 2], D[:, 1]], 1) * self.scale * amount
        if 'headmask' not in _cache:
            hw = self.W[:, BI['head']].copy()
            _cache['headmask'] = smo((hw - 0.25) / 0.7)
        m = _cache['headmask']
        # the macro targets also move the whole head (longer / shorter neck): not a face feature, the head stays on its joint
        hd = np.where(self.reg[:NBODY] == 0)[0]
        D = D - np.median(D[hd], 0)
        return D * m[:, None]


def weights27(B):
    if 'W27' in _cache:
        return _cache['W27'].copy()
    bones = [b['name'] for b in B['meta']['bones']]
    m = np.array([BI[SK.mh2e2a(b)] for b in bones])
    W = np.zeros((len(B['P']), len(NAMES)))
    for i, (bi, bv) in enumerate(B['W']):
        np.add.at(W[i], m[bi], bv)
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    _cache['W27'] = W
    return W.copy()


# ------------------------------------------------------------------------------------------------ mesh maths
def tris_of(faces):
    out = []
    for f in faces:
        for k in range(1, len(f) - 1):
            out.append((f[0], f[k], f[k + 1]))
    return np.array(out, int)


def adjacency(T, n):
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    e = np.concatenate([e, e[:, ::-1]])
    A = sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)).tocsr()
    A.data[:] = 1
    d = np.maximum(np.asarray(A.sum(1)).ravel(), 1)
    return sp.diags(1 / d) @ A  # row-normalised


def smooth(A, X, iters, lam=0.5, mask=None, mu=None):
    X = np.array(X, float)
    one = X.ndim == 1
    if one:
        X = X[:, None]
    m = np.ones(len(X))[:, None] if mask is None else np.asarray(mask, float)[:, None]
    for _ in range(iters):
        X += lam * m * (A @ X - X)
        if mu:
            X += mu * m * (A @ X - X)
    return X[:, 0] if one else X


def vnormals(P, T, n=None):
    n = n or len(P)
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    N = np.zeros((n, 3))
    for k in range(3):
        # angle weights
        a = P[T[:, (k + 1) % 3]] - P[T[:, k]]; b = P[T[:, (k + 2) % 3]] - P[T[:, k]]
        ang = np.arccos(np.clip((a * b).sum(1) / np.maximum(np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1), 1e-12), -1, 1))
        np.add.at(N, T[:, k], fn / np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12) * ang[:, None])
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


def weld_ids(P, eps=1e-5):
    _, inv = np.unique(np.round(P / eps).astype(np.int64), axis=0, return_inverse=True)
    return inv.ravel()


class Part:
    """one drawable: V (n,3), T (m,3), UV (n,2; v down, glTF convention), W (n,27), morph {name: (n,3)}, attr {name: (n,)}"""

    def __init__(self, name, material, V, T, UV=None, W=None, morph=None, attr=None, weld=None, color=None, optional=False):
        self.name, self.material = name, material
        self.V, self.T = np.asarray(V, float), np.asarray(T, int)
        self.UV = None if UV is None else np.asarray(UV, float)
        self.W = W
        self.morph = dict(morph or {})
        self.attr = dict(attr or {})
        self.weld = weld if weld is not None else weld_ids(self.V)
        self.color = color
        self.optional = optional
        self.N = None

    def normals(self, V=None):
        V = self.V if V is None else V
        nw = self.weld.max() + 1
        Pw = np.zeros((nw, 3)); Pw[self.weld] = V
        return vnormals(Pw, self.weld[self.T], nw)[self.weld]

    def compact(self):
        used = np.unique(self.T)
        r = -np.ones(len(self.V), int); r[used] = np.arange(len(used))
        self.V, self.T = self.V[used], r[self.T]
        for k in ('UV', 'W', 'color'):
            v = getattr(self, k)
            if v is not None:
                setattr(self, k, v[used])
        self.morph = {k: v[used] for k, v in self.morph.items()}
        self.attr = {k: v[used] for k, v in self.attr.items()}
        _, self.weld = np.unique(self.weld[used], return_inverse=True)
        return self


def top4(W):
    o = np.argsort(-W, axis=1)[:, :4]
    w = np.take_along_axis(W, o, 1)
    w[w < 1e-3] = 0
    w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
    # exact u8 weights summing to 255
    q = np.floor(w * 255 + 1e-6).astype(int)
    rem = 255 - q.sum(1)
    q[:, 0] += rem
    o = np.where(q > 0, o, 0)
    return o.astype(np.uint8), q.astype(np.uint8)


# ------------------------------------------------------------------------------------------------ GLB
def to3(v):
    v = np.asarray(v, float)
    return np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1)


def from3(v):
    v = np.asarray(v, float)
    return np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1)


def rot_to_quat(R):
    t = np.trace(R)
    if t > 0:
        s = math.sqrt(t + 1) * 2
        q = [(R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s, 0.25 * s]
    else:
        i = int(np.argmax(np.diag(R))); j, k = (i + 1) % 3, (i + 2) % 3
        s = math.sqrt(max(1e-12, 1 + R[i, i] - R[j, j] - R[k, k])) * 2
        q = [0, 0, 0, 0]
        q[i] = 0.25 * s; q[j] = (R[j, i] + R[i, j]) / s; q[k] = (R[k, i] + R[i, k]) / s; q[3] = (R[k, j] - R[j, k]) / s
    q = np.array(q)
    return q / np.linalg.norm(q)


def quat3(q):
    return np.array([q[0], q[2], -q[1], q[3]])


def qmat(q):
    x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0)
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1),
                     np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
                     np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)


def write_glb(path, parts, rest, materials, images=(), extras=None):
    """materials: list of glTF material dicts (by name; textures by image index = position in `images`, external relative URIs)"""
    js = {'asset': {'version': '2.0', 'generator': 'E2A tools/gev2/athletes'}, 'scene': 0, 'scenes': [{'nodes': [0], 'name': 'E2A'}], 'nodes': [], 'meshes': [], 'skins': [],
          'accessors': [], 'bufferViews': [], 'materials': materials, 'buffers': [{}]}
    if extras:
        js['asset']['extras'] = extras
    if images:
        js['images'] = [{'uri': u, 'mimeType': 'image/png' if u.endswith('.png') else 'image/jpeg'} for u in images]
        js['samplers'] = [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 10497}]
        js['textures'] = [{'source': i, 'sampler': 0} for i in range(len(images))]
    ext = sorted({e for m in materials for e in m.get('extensions', {})})
    if ext:
        js['extensionsUsed'] = ext
    buf = bytearray()

    def view(a, target=None):
        while len(buf) % 4:
            buf.append(0)
        v = {'buffer': 0, 'byteOffset': len(buf), 'byteLength': a.nbytes}
        if target:
            v['target'] = target
        buf.extend(a.tobytes())
        js['bufferViews'].append(v)
        return len(js['bufferViews']) - 1

    CT = {'f4': 5126, 'u1': 5121, 'u2': 5123, 'u4': 5125}
    TY = {1: 'SCALAR', 2: 'VEC2', 3: 'VEC3', 4: 'VEC4', 16: 'MAT4'}

    def acc(a, dt, target=None, mm=False, normalized=False):
        a = np.ascontiguousarray(np.asarray(a, '<' + dt if dt != 'u1' else 'u1'))
        if a.ndim == 1:
            a = a[:, None]
        d = {'bufferView': view(a, target), 'componentType': CT[dt], 'count': len(a), 'type': TY[a.shape[1]]}
        if mm:
            d['min'] = a.min(0).tolist(); d['max'] = a.max(0).tolist()
        if normalized:
            d['normalized'] = True
        js['accessors'].append(d)
        return len(js['accessors']) - 1

    def sparse(a, eps):
        idx = np.where(np.abs(a).max(1) > eps)[0]
        d = {'componentType': 5126, 'count': len(a), 'type': 'VEC3'}
        if len(idx):
            v = np.ascontiguousarray(a[idx].astype('<f4'))
            d['sparse'] = {'count': len(idx), 'indices': {'bufferView': view(np.ascontiguousarray(idx.astype('<u2'))), 'componentType': 5123},
                           'values': {'bufferView': view(v)}}
            d['min'] = np.minimum(v.min(0), 0).tolist(); d['max'] = np.maximum(v.max(0), 0).tolist()
        else:
            d['min'] = [0.0] * 3; d['max'] = [0.0] * 3
        js['accessors'].append(d)
        return len(js['accessors']) - 1

    # nodes: 0 = E2A_Rig, 1.. = bones, then meshes
    js['nodes'].append({'name': 'E2A_Rig', 'children': []})
    R3 = {n: qmat(quat3(rot_to_quat(rest[n]['R']))) for n in NAMES}
    H3 = {n: to3(rest[n]['head']) for n in NAMES}
    nid = {n: i + 1 for i, n in enumerate(NAMES)}
    for n in NAMES:
        p = rest[n]['parent']
        if p is None:
            Rl, t = R3[n], H3[n]
        else:
            Rl, t = R3[p].T @ R3[n], R3[p].T @ (H3[n] - H3[p])
        js['nodes'].append({'name': n, 'translation': [round(float(x), 7) for x in t], 'rotation': [round(float(x), 8) for x in rot_to_quat(Rl)]})
    for n in NAMES:
        p = rest[n]['parent']
        js['nodes'][nid[p] if p else 0].setdefault('children', []).append(nid[n])
    ibm = np.zeros((len(NAMES), 16))
    for i, n in enumerate(NAMES):
        A = np.eye(4); A[:3, :3] = R3[n].T; A[:3, 3] = -R3[n].T @ H3[n]
        ibm[i] = A.T.ravel()
    js['skins'].append({'joints': [nid[n] for n in NAMES], 'skeleton': nid['hips'], 'inverseBindMatrices': acc(ibm, 'f4'), 'name': 'E2A_Rig'})
    mi = {m['name']: i for i, m in enumerate(materials)}
    for p in parts:
        N = p.N if p.N is not None else p.normals()
        o, w = top4(p.W)
        at = {'POSITION': acc(to3(p.V), 'f4', 34962, mm=True), 'NORMAL': acc(to3(N), 'f4', 34962)}
        if p.UV is not None:
            at['TEXCOORD_0'] = acc(p.UV, 'f4', 34962)
        if p.color is not None:
            c = np.clip(np.asarray(p.color, float), 0, 1)
            c = np.c_[np.repeat(c[:, None], 3, 1), np.ones(len(c))] if c.ndim == 1 else c
            at['COLOR_0'] = acc(np.round(c * 255), 'u1', 34962, normalized=True)
        at['JOINTS_0'] = acc(o, 'u1', 34962); at['WEIGHTS_0'] = acc(w, 'u1', 34962, normalized=True)
        for k, v in p.attr.items():
            at[k] = acc(v, 'f4', 34962)
        pr = {'attributes': at, 'indices': acc(p.T.ravel(), 'u2' if len(p.V) < 65535 else 'u4', 34963), 'material': mi[p.material]}
        me = {'name': p.name, 'primitives': [pr]}
        if p.morph:
            pr['targets'] = []
            for k, dl in p.morph.items():
                dN = p.morphN.get(k, dl * 0) if getattr(p, 'morphN', None) is not None else p.normals(p.V + dl) - p.normals()
                pr['targets'].append({'POSITION': sparse(to3(dl), 5e-5), 'NORMAL': sparse(to3(dN), 0.02)})
            me['extras'] = {'targetNames': list(p.morph)}
            me['weights'] = [0.0] * len(p.morph)
        js['meshes'].append(me)
        node = {'name': p.name, 'mesh': len(js['meshes']) - 1, 'skin': 0}
        if p.optional:
            node['extras'] = {'optional': True}
        js['nodes'].append(node)
        js['nodes'][0]['children'].append(len(js['nodes']) - 1)
    while len(buf) % 4:
        buf.append(0)
    js['buffers'][0]['byteLength'] = len(buf)
    j = json.dumps(js, separators=(',', ':')).encode()
    j += b' ' * (-len(j) % 4)
    with open(path, 'wb') as f:
        f.write(struct.pack('<4sII', b'glTF', 2, 12 + 8 + len(j) + 8 + len(buf)))
        f.write(struct.pack('<II', len(j), 0x4E4F534A)); f.write(j)
        f.write(struct.pack('<II', len(buf), 0x004E4942)); f.write(bytes(buf))
    return os.path.getsize(path)


def read_glb(path):
    with open(path, 'rb') as f_:
        b = f_.read()
    assert b[:4] == b'glTF', path
    off, js, bin_ = 12, None, b''
    while off < len(b):
        ln, ty = struct.unpack('<II', b[off:off + 8])
        d = b[off + 8:off + 8 + ln]
        if ty == 0x4E4F534A:
            js = json.loads(d)
        elif ty == 0x004E4942:
            bin_ = d
        off += 8 + ln
    CT = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
    NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

    def raw(bv, ct, n, nc, o=0):
        v = js['bufferViews'][bv]
        st = v.get('byteStride', 0)
        dt = np.dtype(CT[ct]); base = v.get('byteOffset', 0) + o
        if st and st != dt.itemsize * nc:
            return np.stack([np.frombuffer(bin_, dt, nc, base + i * st) for i in range(n)])
        return np.frombuffer(bin_, dt, n * nc, base).reshape(n, nc)

    def acc(i):
        a = js['accessors'][i]
        nc = NC[a['type']]
        x = raw(a['bufferView'], a['componentType'], a['count'], nc, a.get('byteOffset', 0)).astype(float).copy() if 'bufferView' in a else np.zeros((a['count'], nc))
        s = a.get('sparse')
        if s:
            ii = raw(s['indices']['bufferView'], s['indices']['componentType'], s['count'], 1, s['indices'].get('byteOffset', 0)).ravel().astype(int)
            x[ii] = raw(s['values']['bufferView'], a['componentType'], s['count'], nc, s['values'].get('byteOffset', 0))
        if a.get('normalized'):
            x = x / {5121: 255, 5123: 65535, 5120: 127, 5122: 32767}[a['componentType']]
        return x

    nodes = js['nodes']
    W = [None] * len(nodes)
    par = [-1] * len(nodes)

    def local(n):
        if 'matrix' in n:
            return np.array(n['matrix'], float).reshape(4, 4).T
        A = np.eye(4)
        A[:3, :3] = qmat(np.array(n.get('rotation', [0, 0, 0, 1]), float)) * np.array(n.get('scale', [1, 1, 1]), float)
        A[:3, 3] = n.get('translation', [0, 0, 0])
        return A

    def walk(i, Mp, p):
        W[i] = Mp @ local(nodes[i]); par[i] = p
        for c in nodes[i].get('children', []):
            walk(c, W[i], i)
    for r in js['scenes'][js.get('scene', 0)]['nodes']:
        walk(r, np.eye(4), -1)
    prims = []
    for i, n in enumerate(nodes):
        if 'mesh' not in n or 'skin' not in n:
            continue
        me = js['meshes'][n['mesh']]
        tn = me.get('extras', {}).get('targetNames', [])
        sk = js['skins'][n['skin']]
        for pr in me['primitives']:
            at = pr['attributes']
            q = {'name': me.get('name', n.get('name')), 'node': n.get('name'), 'material': js['materials'][pr['material']]['name'] if 'material' in pr else '', 'pos': acc(at['POSITION']),
                 'nor': acc(at['NORMAL']), 'uv': acc(at['TEXCOORD_0']) if 'TEXCOORD_0' in at else None, 'joints': acc(at['JOINTS_0']).astype(int), 'weights': acc(at['WEIGHTS_0']),
                 'color': acc(at['COLOR_0']) if 'COLOR_0' in at else None, 'tris': acc(pr['indices']).astype(int).reshape(-1, 3), 'skin': n['skin'],
                 'morph': {(tn[k] if k < len(tn) else str(k)): (acc(t['POSITION']), acc(t['NORMAL']) if 'NORMAL' in t else None) for k, t in enumerate(pr.get('targets', []))}}
            prims.append(q)
    skins = [{'joints': s['joints'], 'names': [nodes[j]['name'] for j in s['joints']], 'ibm': acc(s['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)} for s in js['skins']]
    return {'js': js, 'nodes': nodes, 'world': W, 'parent': par, 'prims': prims, 'skins': skins}


def pose_glb(G, rig, q, hips, sc=1.0, morph=None):
    """exactly SkinnedAthlete.tsx: world rotation of each bone = d * rest3 with d = q * R_rest^-1 (play -> three), hips position,
    child translations from the GLB, linear blend skinning, morph targets first. Returns [(prim, P (n,3) play space, N)]."""
    nodes, W0 = G['nodes'], G['world']
    ids = {n.get('name'): i for i, n in enumerate(nodes)}
    Rw = {}
    for b in rig.bones:
        i = ids[b['name']]
        k = rig.index[b['name']]
        d = qmat(quat3(q[k])) @ qmat(quat3(rig.R[k])).T
        R0 = W0[i][:3, :3] / np.linalg.norm(W0[i][:3, :3], axis=0, keepdims=True)
        Rw[i] = d @ R0
    A = {}

    def mat(i):
        if i in A:
            return A[i]
        X = np.eye(4)
        if i in Rw:
            X[:3, :3] = Rw[i]
            p = G['parent'][i]
            if nodes[i]['name'] == rig.names[0]:
                X[:3, 3] = to3(np.asarray(hips) / sc)
            else:
                t = np.array(nodes[i].get('translation', [0, 0, 0]), float)
                Mp = mat(p)
                X[:3, 3] = Mp[:3, 3] + Mp[:3, :3] @ t
        else:
            X = W0[i]
        A[i] = X
        return X
    out = []
    for pr in G['prims']:
        sk = G['skins'][pr['skin']]
        B = np.stack([mat(j) @ sk['ibm'][k] for k, j in enumerate(sk['joints'])])
        P, N = pr['pos'].copy(), pr['nor'].copy()
        for nm, w in (morph or {}).items():
            if w and nm in pr['morph']:
                dp, dn = pr['morph'][nm]
                P += w * dp
                if dn is not None:
                    N += w * dn
        Mx = np.einsum('nk,nkij->nij', pr['weights'], B[pr['joints']])
        Pw = np.einsum('nij,nj->ni', Mx[:, :3, :3], P) + Mx[:, :3, 3]
        Nw = np.einsum('nij,nj->ni', Mx[:, :3, :3], N)
        Nw /= np.maximum(np.linalg.norm(Nw, axis=1, keepdims=True), 1e-9)
        out.append((pr, from3(Pw) * sc, from3(Nw)))
    return out


# ------------------------------------------------------------------------------------------------ rig JSON
def finger_frames(J):
    """hand landmarks of the rig JSON (palm point and direction = where tools/gev2/ball puts the ball)"""
    fing = {}
    for s_ in 'LR':
        g_ = lambda k: np.asarray(J[k.replace('#', s_)], float)
        K_, M_, T_ = g_('finger3-1.#____head'), g_('finger3-2.#____head'), g_('finger3-3.#____tail')
        TB, TT, W_ = g_('finger1-2.#____head'), g_('finger1-3.#____tail'), g_('wrist.#____head')
        seg = (M_ - K_) / np.linalg.norm(M_ - K_)
        pn = (T_ - M_) - seg * ((T_ - M_) @ seg)
        if np.linalg.norm(pn) < 1e-4 or pn @ (TT - K_) < 0:
            pn = (TT - K_) - seg * ((TT - K_) @ seg)
        pn /= np.linalg.norm(pn)
        ax = np.cross(seg, pn); ax /= np.linalg.norm(ax)
        tseg = (TT - TB) / np.linalg.norm(TT - TB)
        tax = np.cross(tseg, pn); tax /= np.linalg.norm(tax)
        palm = (W_ + K_) / 2 + pn * 0.012
        fing[s_] = {k: np.round(v, 5).tolist() for k, v in (('K', K_), ('M', M_), ('T', T_), ('TB', TB), ('TT', TT), ('W', W_), ('palm', palm), ('axis', ax), ('thumbAxis', tax), ('palmN', pn))}
    return fing


def rig_json(body, prof, correctives, kit=None):
    rest, lm, J = body.rest, body.lm, body.J
    rj = {'pelvis': rest['hips']['head'], 'chest': rest['neck']['head'], 'head': rest['head']['head'] + np.array([0, -0.06, 0.07])}
    for s_ in 'LR':
        rj.update({'hip' + s_: rest['thigh.' + s_]['head'], 'knee' + s_: rest['shin.' + s_]['head'], 'ankle' + s_: rest['foot.' + s_]['head'],
                   'toe' + s_: rest['toe.' + s_]['tail'], 'shoulder' + s_: rest['upperarm.' + s_]['head'], 'elbow' + s_: rest['forearm.' + s_]['head'],
                   'wrist' + s_: rest['hand.' + s_]['head'], 'hand' + s_: lm['handtip' + s_],
                   'ball' + s_: np.array([lm['ball' + s_][0], lm['ball' + s_][1], 0.0]), 'heel' + s_: np.array([lm['heel' + s_][0], lm['heel' + s_][1], 0.0])})
    fing = finger_frames(J)
    return {'version': 'e2a-athlete-a4', 'variant': prof, 'H': 2.1, 'height_m': PROFILES[prof]['height_m'], 'role': PROFILES[prof]['role'],
            'source': 'MakeHuman base mesh and targets (ara3d-data 1.1.0, CC0-1.0) morphed by tools/gev2/athletes/build_a4.py',
            'kit': kit or {}, 'bones': [{'name': b, 'parent': rest[b]['parent'], 'head': np.round(rest[b]['head'], 5).tolist(), 'tail': np.round(rest[b]['tail'], 5).tolist(),
                                         'R': rot_to_quat(rest[b]['R']).round(6).tolist()} for b in NAMES],
            'restJoints': {k: np.round(np.asarray(v, float), 5).tolist() for k, v in rj.items()}, 'fingers': fing, 'correctives': correctives}


if __name__ == '__main__':
    import time
    ref = json.load(open(REF_RIG))
    for p in PROFILES:
        t = time.time(); b = Body(p)
        L = lambda a, c: np.linalg.norm(b.rest[a]['head'] - b.rest[c]['head'])
        rb = {x['name']: np.array(x['head']) for x in ref['bones']}
        Lr = lambda a, c: np.linalg.norm(rb[a] - rb[c])
        print(p, 'shoulder half %.3f (ref %.3f)' % (b.rest['upperarm.L']['head'][0], rb['upperarm.L'][0]), 'arm %.3f (ref %.3f)' % (L('upperarm.L', 'forearm.L') + L('forearm.L', 'hand.L'), Lr('upperarm.L', 'forearm.L') + Lr('forearm.L', 'hand.L')),
              'thigh %.3f/%.3f shin %.3f/%.3f' % (L('thigh.L', 'shin.L'), Lr('thigh.L', 'shin.L'), L('shin.L', 'foot.L'), Lr('shin.L', 'foot.L')), 'hipx %.3f/%.3f' % (b.rest['thigh.L']['head'][0], rb['thigh.L'][0]),
              'sh z %.3f/%.3f' % (b.rest['upperarm.L']['head'][2], rb['upperarm.L'][2]), '%.1fs' % (time.time() - t))
