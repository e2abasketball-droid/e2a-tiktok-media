"""E2A Graphics Engine V2 / athletes: processor time per shaded pixel of the skin and the jersey, another state of the engine against this one. Mesa's software
rasteriser on one thread, no browser, no render lock (10 s); processor time, so other work on the machine hardly matters.

  python3 glsl_cost.py <git revision>          far = the knit is faded out (tactical camera), near = the knit is drawn
"""
import ctypes as C
import os
import re
import subprocess
import sys
import tempfile
import time

os.environ.update(LP_NUM_THREADS='0', MESA_SHADER_CACHE_DISABLE='1')
import numpy as np  # noqa: E402

import glsl_check  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(f'{HERE}/../../..'); N = 512
VARY = {'vMapUv': ('USE_MAP', 'q*{s}'), 'vNormalMapUv': ('USE_NORMALMAP', 'q*{s}'), 'vAoMapUv': ('USE_AOMAP', 'q*{s}'), 'vRoughnessMapUv': ('USE_ROUGHNESSMAP', 'q*{s}'), 'vColor': ('USE_COLOR_ALPHA', 'vec4(0.9)'),
        'vNormal': (None, 'normalize(vec3(q-0.5,0.8))'), 'vViewPosition': (None, 'vec3(q-0.5,3.0)'), 'vBind': (None, 'vec3(q,q.x*0.3)')}
VALUE = {'diffuse': (.8, .6, .5), 'roughness': (.8,), 'opacity': (1,), 'specularIntensity': (.6,), 'specularColor': (1, 1, 1), 'ior': (1.5,), 'clearcoat': (.22,), 'clearcoatRoughness': (.36,), 'sheen': (1,), 'sheenColor': (.3, .3, .35),
         'sheenRoughness': (.5,), 'normalScale': (1, 1), 'aoMapIntensity': (1,), 'envMapIntensity': (1,), 'uFill': (1,), 'uRimK': (.5,), 'uBounce': (.2, .15, .1), 'ambientLightColor': (.3, .3, .3)}


def program(gl, name, uv):
    """the real fragment shader behind a vertex shader that fills the picture"""
    v, f = open(f'{name}.vert').read(), open(f'{name}.frag').read(); have = set(re.findall(r'^\s*varying \w+ (\w+)', v, re.M)); add = ''
    for k, (guard, e) in VARY.items():
        if k in have:
            add += (f'\n#ifdef {guard}' if guard else '') + f'\n{k} = {e.format(s=uv)};' + ('\n#endif' if guard else '')
    i = v.rindex('}'); v = v[:i] + '\nvec2 q = vec2(gl_VertexID & 1, gl_VertexID >> 1); gl_Position = vec4(q*2.0-1.0,0.0,1.0);' + add + '\n}'; p = gl.glCreateProgram(); ok = C.c_int()
    for kind, s in ((0x8B31, v.encode()), (0x8B30, f.encode())):
        o = gl.glCreateShader(kind); gl.glShaderSource(o, 1, C.byref(C.c_char_p(s)), C.byref(C.c_int(len(s)))); gl.glCompileShader(o); gl.glAttachShader(p, o)
    gl.glLinkProgram(p); gl.glGetProgramiv(p, 0x8B82, C.byref(ok)); assert ok.value, name
    gl.glUseProgram(p); n, unit = C.c_int(), 0; gl.glGetProgramiv(p, 0x8B86, C.byref(n)); vec = lambda *x: (C.c_float * len(x))(*x)
    for i in range(n.value):
        b, size, ty = C.create_string_buffer(200), C.c_int(), C.c_uint(); gl.glGetActiveUniform(p, i, 200, None, C.byref(size), C.byref(ty), b); nm = b.value.decode(); loc = gl.glGetUniformLocation(p, b.value)
        val = (.4, .5, .77) if nm.lower().endswith('direction') else VALUE.get(nm, (.9, .9, .8) if nm.lower().endswith('color') else None)
        if ty.value in (0x8B5E, 0x8B62):
            for k in range(size.value):
                gl.glUniform1i(gl.glGetUniformLocation(p, nm.replace('[0]', f'[{k}]').encode()), unit % 16); unit += 1
        elif ty.value in (0x8B5B, 0x8B5C):
            m = 3 if ty.value == 0x8B5B else 4; getattr(gl, f'glUniformMatrix{m}fv')(loc, 1, 0, vec(*np.eye(m).ravel()))
        elif val and ty.value in (0x1406, 0x8B50, 0x8B51, 0x8B52):
            getattr(gl, f'glUniform{len(val)}fv')(loc, 1, vec(*val))
    return p


def main(rev):
    gl = glsl_check.context(); t, r, x = C.c_uint(), C.c_uint(), C.c_uint()
    if gl is None:
        sys.exit('no surfaceless GLES on this machine')
    gl.glGenTextures(1, C.byref(t)); gl.glBindTexture(0x0DE1, t); gl.glTexStorage2D(0x0DE1, 1, 0x8058, N, N); gl.glGenFramebuffers(1, C.byref(r)); gl.glBindFramebuffer(0x8D40, r); gl.glFramebufferTexture2D(0x8D40, 0x8CE0, 0x0DE1, t, 0)
    img = np.clip(np.random.default_rng(1).normal(150, 40, (256, 256, 4)), 1, 255).astype(np.uint8); gl.glGenTextures(1, C.byref(x))
    for u in range(16):
        gl.glActiveTexture(0x84C0 + u); gl.glBindTexture(0x0DE1, x)
    gl.glTexImage2D(0x0DE1, 0, 0x8058, 256, 256, 0, 0x1908, 0x1401, img.ctypes.data_as(C.c_void_p)); gl.glGenerateMipmap(0x0DE1); gl.glTexParameteri(0x0DE1, 0x2801, 0x2703); gl.glViewport(0, 0, N, N)
    with tempfile.TemporaryDirectory(prefix='gev2-cost-') as d:
        os.mkdir(f'{d}/src'); subprocess.run(f'git archive {rev} template/src | tar -x -C {d}/src', shell=True, cwd=ROOT, check=True)
        subprocess.run(['node', f'{HERE}/glsl_dump.mjs', d, 'old', f'{d}/src/template'], check=True); subprocess.run(['node', f'{HERE}/glsl_dump.mjs', d, 'now', f'{ROOT}/template'], check=True)
        for view, uv in (('far', '3.0'), ('near', '0.08')):
            P = {(m, w): program(gl, f'{d}/{m}_{w}', uv) for m in ('skin', 'cloth') for w in ('old', 'now')}; T = {k: [] for k in P}
            for turn in range(6):
                for k, p in P.items():
                    gl.glUseProgram(p); a = time.process_time(); [gl.glDrawArrays(5, 0, 4) for _ in range(2)]; gl.glFinish(); T[k].append((time.process_time() - a) / 2 / N / N * 1e9)
            B = {k: min(v[1:]) for k, v in T.items()}; print(f'{view:5s}' + ''.join(f'{m} {B[m, "old"]:4.0f} -> {B[m, "now"]:4.0f} ns per pixel ({100 * (B[m, "now"] / B[m, "old"] - 1):+.1f} %)   ' for m in ('skin', 'cloth')))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'HEAD')
