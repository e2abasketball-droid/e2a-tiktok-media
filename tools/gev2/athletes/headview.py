"""E2A Graphics Engine V2.1 / athletes: portraits WITHOUT a browser and without the render lock (3 to 8 s): the real skin, eye and hair shaders of the engine on Mesa's
software rasteriser, lit by a key, a rim and the sky. For work on hair, beards, eyes and faces; the film look (shadows, AO, bloom, grade) only comes from the engine.

  python3 headview.py out.jpg c5 c2 c7 --turn 28 [--px 420] [--glb folder] [--light arena|studio] [--zoom 1] [--at x,y,z] [--set '{"cut": "afro"}'] [--face '{"to": null, "blink": 0.5, "narrow": 0.2}']
"""
import argparse
import ctypes as C
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(f'{HERE}/../../..'); sys.path.insert(0, HERE)
import glsl_check  # noqa: E402

LIGHT = {  # directions from the head to the lamp in the frame of the camera (x right, y up, z to the camera), linear colours
    'arena': dict(d=[(-0.55, 0.62, 0.56), (0.75, 0.45, -0.55)], c=[(3.3, 2.9, 2.45), (1.5, 1.6, 1.9)], sky=(0.26, 0.28, 0.34), ground=(0.20, 0.15, 0.10), env=(0.10, 0.11, 0.13), bg=(8, 11, 22)),
    'studio': dict(d=[(0.35, 0.55, 0.76), (-0.8, 0.35, -0.4)], c=[(2.3, 2.3, 2.3), (0.8, 0.85, 1.0)], sky=(0.75, 0.78, 0.85), ground=(0.42, 0.40, 0.38), env=(0.35, 0.36, 0.38), bg=(150, 160, 176))}


def persp(fov, asp, n=0.1, f=20.0):
    t = 1 / np.tan(np.radians(fov) / 2); return np.array([[t / asp, 0, 0, 0], [0, t, 0, 0], [0, 0, (f + n) / (n - f), 2 * f * n / (n - f)], [0, 0, -1, 0]])


class GL:
    def __init__(s, W, H, samples=4):
        s.g = g = glsl_check.context(); assert g is not None, 'no surfaceless GLES on this machine'
        s.W, s.H, s.tex, s.prog = W, H, {}, {}
        u = C.c_uint
        s.fb, s.fr, c, d, r = u(), u(), u(), u(), u()
        g.glGenFramebuffers(1, C.byref(s.fb)); g.glGenFramebuffers(1, C.byref(s.fr))
        for b in (c, d, r): g.glGenRenderbuffers(1, C.byref(b))
        g.glBindFramebuffer(0x8D40, s.fb)
        for b, fmt, att in ((c, 0x8058, 0x8CE0), (d, 0x81A6, 0x8D00)):
            g.glBindRenderbuffer(0x8D41, b); g.glRenderbufferStorageMultisample(0x8D41, samples, fmt, W, H); g.glFramebufferRenderbuffer(0x8D40, att, 0x8D41, b)
        g.glBindFramebuffer(0x8D40, s.fr); g.glBindRenderbuffer(0x8D41, r); g.glRenderbufferStorage(0x8D41, 0x8058, W, H); g.glFramebufferRenderbuffer(0x8D40, 0x8CE0, 0x8D41, r)
        g.glBindFramebuffer(0x8D40, s.fb); g.glViewport(0, 0, W, H); g.glEnable(0x0B71); g.glEnable(0x0B44); g.glClearColor.argtypes = [C.c_float] * 4

    def texture(s, key, img=None, fmt=None):
        if key in s.tex: return s.tex[key]
        g, t = s.g, C.c_uint(); g.glGenTextures(1, C.byref(t)); g.glActiveTexture(0x84C0 + 15); g.glBindTexture(0x0DE1, t)
        if fmt == 'f32':
            a = np.ascontiguousarray(img, np.float32); g.glTexImage2D(0x0DE1, 0, 0x8814, a.shape[1], a.shape[0], 0, 0x1908, 0x1406, a.ctypes.data_as(C.c_void_p)); g.glTexParameteri(0x0DE1, 0x2801, 0x2600); g.glTexParameteri(0x0DE1, 0x2800, 0x2600)
        else:
            a = np.ascontiguousarray(img, np.uint8); g.glTexImage2D(0x0DE1, 0, 0x8C43 if fmt == 'srgb' else 0x8058, a.shape[1], a.shape[0], 0, 0x1908, 0x1401, a.ctypes.data_as(C.c_void_p)); g.glGenerateMipmap(0x0DE1)
            g.glTexParameteri(0x0DE1, 0x2801, 0x2703); g.glTexParameteri(0x0DE1, 0x2800, 0x2601)
        s.tex[key] = t; return t

    def program(s, name):
        if name in s.prog: return s.prog[name]
        g, p = s.g, s.g.glCreateProgram(); ok = C.c_int(); log = C.create_string_buffer(3000)
        for kind, e in ((0x8B31, 'vert'), (0x8B30, 'frag')):
            src = open(f'{name}.{e}', 'rb').read(); o = g.glCreateShader(kind); g.glShaderSource(o, 1, C.byref(C.c_char_p(src)), C.byref(C.c_int(len(src)))); g.glCompileShader(o); g.glGetShaderiv(o, 0x8B81, C.byref(ok))
            if not ok.value:
                g.glGetShaderInfoLog(o, 3000, None, log); t = log.value.decode(); m = re.search(r'0:(\d+)', t); sys.exit(f'{name}.{e}: {t[:600]}\n{src.decode().splitlines()[int(m.group(1)) - 1] if m else ""}')
            g.glAttachShader(p, o)
        g.glLinkProgram(p); g.glGetProgramiv(p, 0x8B82, C.byref(ok))
        if not ok.value:
            g.glGetProgramInfoLog(p, 3000, None, log); sys.exit(f'{name}: {log.value.decode()[:600]}')
        s.prog[name] = p; return p

    def draw(s, d, m, U, tex):
        g, p, n = s.g, s.program(f'{d}/{m["prog"]}'), C.c_int(); g.glUseProgram(p); g.glGetProgramiv(p, 0x8B86, C.byref(n)); vec = lambda x: (C.c_float * len(x))(*[float(q) for q in x]); unit = 0; V = {**m['uni'], **U}
        for i in range(n.value):
            b, size, ty = C.create_string_buffer(200), C.c_int(), C.c_uint(); g.glGetActiveUniform(p, i, 200, None, C.byref(size), C.byref(ty), b); nm = b.value.decode(); loc = g.glGetUniformLocation(p, b.value); v = V.get(nm, V.get(nm.replace('[0]', '')))
            if ty.value in (0x8B5E, 0x8B62, 0x8DC1, 0x8B60):
                for k in range(size.value):
                    if ty.value in (0x8B5E, 0x8B62): t = tex(v['tex'] if isinstance(v, dict) else '@white'); g.glActiveTexture(0x84C0 + unit); g.glBindTexture(0x0DE1, t)
                    g.glUniform1i(g.glGetUniformLocation(p, nm.replace('[0]', f'[{k}]').encode()), unit); unit += 1
            elif v is None or isinstance(v, dict): continue
            elif ty.value in (0x8B5B, 0x8B5C): k = 3 if ty.value == 0x8B5B else 4; getattr(g, f'glUniformMatrix{k}fv')(loc, 1, 0, vec(np.asarray(v, float).ravel()))
            elif ty.value == 0x1404 or ty.value == 0x8B56: g.glUniform1i(loc, int(np.ravel(v)[0]))
            elif ty.value in (0x1406, 0x8B50, 0x8B51, 0x8B52): v = np.ravel(v); getattr(g, f'glUniform{len(v)}fv')(loc, 1, vec(v)) if len(v) in (1, 2, 3, 4) and size.value == 1 else getattr(g, 'glUniform1fv')(loc, size.value, vec(v))
        vao = C.c_uint(); g.glGenVertexArrays(1, C.byref(vao)); g.glBindVertexArray(vao)
        for a, (f, k) in m['attr'].items():
            loc = g.glGetAttribLocation(p, a.encode())
            if loc < 0: continue
            x = np.fromfile(f'{d}/{f}', np.float32); b = C.c_uint(); g.glGenBuffers(1, C.byref(b)); g.glBindBuffer(0x8892, b); g.glBufferData(0x8892, C.c_ssize_t(x.nbytes), x.ctypes.data_as(C.c_void_p), 0x88E4); g.glVertexAttribPointer(loc, k, 0x1406, 0, 0, None); g.glEnableVertexAttribArray(loc)
        x = np.fromfile(f'{d}/{m["index"]}', np.uint32); b = C.c_uint(); g.glGenBuffers(1, C.byref(b)); g.glBindBuffer(0x8893, b); g.glBufferData(0x8893, C.c_ssize_t(x.nbytes), x.ctypes.data_as(C.c_void_p), 0x88E4)
        (g.glEnable if m['a2c'] else g.glDisable)(0x809E); (g.glDisable if m['double'] else g.glEnable)(0x0B44); (g.glEnable if m['blend'] else g.glDisable)(0x0BE2); (g.glEnable if m['blend'] else g.glDisable)(0x8037); g.glDepthMask(0 if m['blend'] else 1); g.glBlendFuncSeparate(0x0302, 0x0303, 1, 0x0303); g.glPolygonOffset(C.c_float(-1), C.c_float(-2))
        g.glDrawElementsInstanced(4, len(x), 0x1405, None, max(1, m['inst']))

    def read(s):
        g = s.g; g.glBindFramebuffer(0x8CA8, s.fb); g.glBindFramebuffer(0x8CA9, s.fr); g.glBlitFramebuffer(0, 0, s.W, s.H, 0, 0, s.W, s.H, 0x4000, 0x2600); g.glBindFramebuffer(0x8CA8, s.fr); a = np.zeros((s.H, s.W, 4), np.uint8); g.glReadPixels(0, 0, s.W, s.H, 0x1908, 0x1401, a.ctypes.data_as(C.c_void_p)); g.glBindFramebuffer(0x8D40, s.fb); return a[::-1, :, :3]


def heads(items, glb, px=420, turn=28.0, light='arena', zoom=1.0, at=(0, 1.985, 0.05), up=4.0, layers=None, exposure=1.0):
    """[(name, character overrides, face)] -> list of pictures (uint8, px x px)"""
    d = tempfile.mkdtemp(prefix='gev2-head-'); mk = np.asarray(Image.open(f'{ROOT}/template/public/gev2/athletes/tex/layers_buzz.png').convert('RGBA')).copy(); mk[..., 3] = 255; mk.tofile(f'{d}/mask.raw')
    json.dump({'out': d, 'glb': glb, 'mask': {'n': mk.shape[0], 'file': f'{d}/mask.raw'}, 'heads': [{'cast': n, 'character': c or {}, **({'face': f} if f else {})} for n, c, f in items]}, open(f'{d}/job.json', 'w'))
    r = subprocess.run(['node', f'{HERE}/headview.mjs', f'{d}/job.json'], capture_output=True, text=True)
    if r.returncode: sys.exit((r.stdout + r.stderr)[-3000:])
    if r.stdout.strip(): print(r.stdout.strip()[:600])
    G = GL(px, px); L = LIGHT[light]; g = G.g; flat = lambda c: np.tile(np.array([*[int(min(1, q) * 255) for q in c], 255], np.uint8), (8, 8, 1)); bones = np.tile(np.eye(4), (36, 1)).reshape(12, 12, 4)

    def tex(k):
        if k in G.tex: return G.tex[k]
        if k == '@mask': return G.texture(k, mk)
        if k == '@env': return G.texture(k, flat(L['env']))
        if k == '@bones': return G.texture(k, bones, 'f32')
        if k.startswith('tex/'): return G.texture(k, np.asarray(Image.open(f'{ROOT}/template/public/gev2/athletes/{k}').convert('RGBA')), 'srgb' if '/skin_c' in k or 'eye' in k else None)
        return G.texture('@white', flat((1, 1, 1)))
    dist = 1.9; fov = 2 * np.degrees(np.arctan(0.165 / zoom / dist)); PJ = persp(fov, 1.0); out = []
    a, e = np.radians(turn), np.radians(up); f = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)]); r_ = np.cross([0, 1, 0], f); r_ /= np.linalg.norm(r_); u = np.cross(f, r_); V = np.eye(4); V[:3, :3] = [r_, u, f]; V[:3, 3] = -V[:3, :3] @ (np.array(at) + f * dist)
    N = lambda v: (np.asarray(v, float) / np.linalg.norm(v)).tolist(); I = np.eye(4)
    U = {'modelViewMatrix': V.T, 'viewMatrix': V.T, 'modelMatrix': I, 'projectionMatrix': PJ.T, 'normalMatrix': V[:3, :3].T, 'bindMatrix': I, 'bindMatrixInverse': I, 'boneTexture': {'tex': '@bones'}, 'envMap': {'tex': '@env'}, 'envMapIntensity': [1], 'envMapRotation': np.eye(3), 'ambientLightColor': [0, 0, 0],
         'cameraPosition': (np.array(at) + f * dist).tolist(), 'isOrthographic': [0], 'receiveShadow': [1], 'morphTargetBaseInfluence': [1], 'uFill': [1], 'uBounce': [q * 0.9 for q in L['ground']], 'uRimK': [0.55], 'uFlag': [0], 'uEye': [0], 'uCalm': [0], 'uCalmK': [0.6, 0.55], 'hemisphereLights[0].direction': (V[:3, :3] @ [0, 1, 0]).tolist(),
         'hemisphereLights[0].skyColor': L['sky'], 'hemisphereLights[0].groundColor': L['ground'], 'directionalLightShadows[0].shadowIntensity': [0], 'directionalLightShadows[0].shadowMapSize': [2048, 2048], 'directionalLightShadows[0].shadowRadius': [1], 'directionalLightShadows[0].shadowBias': [0], 'directionalShadowMatrix': I}
    for i in range(2): U[f'directionalLights[{i}].direction'] = N(L['d'][i]); U[f'directionalLights[{i}].color'] = L['c'][i]
    for H in json.load(open(f'{d}/heads.json')):
        g.glClearColor(*[q / 255 for q in L['bg']], 1.0); g.glDepthMask(1); g.glClear(0x4100)
        for m in H:
            if layers and m['inst']: m['inst'] = min(m['inst'], layers) if m['inst'] > 1 else m['inst']
            G.draw(d, m, {**U, **({'uShells': [m['inst']]} if m['inst'] else {})}, tex)
        out.append(G.read())
    subprocess.run(['rm', '-rf', d]); return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('who', nargs='+'); ap.add_argument('--turn', default='28'); ap.add_argument('--px', type=int, default=420); ap.add_argument('--glb', default=f'{ROOT}/template/public/gev2/athletes'); ap.add_argument('--light', default='arena'); ap.add_argument('--zoom', type=float, default=1.0)
    ap.add_argument('--at', default='0,1.985,0.05'); ap.add_argument('--set'); ap.add_argument('--face'); ap.add_argument('--layers', type=int); ap.add_argument('--up', type=float, default=4.0); a = ap.parse_args(); rows = []
    for t in a.turn.split(','):
        rows.append(np.concatenate(heads([(w, json.loads(a.set) if a.set else None, json.loads(a.face) if a.face else None) for w in a.who], a.glb, a.px, float(t), a.light, a.zoom, [float(q) for q in a.at.split(',')], a.up, a.layers), 1))
    Image.fromarray(np.concatenate(rows)).save(a.out, quality=93); print(a.out)
