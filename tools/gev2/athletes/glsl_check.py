"""E2A Graphics Engine V2: do all shaders of the athletes, the stands and the floor compile and link? Mesa's GLES compiler, no browser, no render lock (6 s).

  python3 glsl_check.py [folder with NAME.vert / NAME.frag]        without a folder: every character in every finish + a full house, through glsl_dump.mjs
"""
import ctypes as C
import glob
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def context():
    """GLES 3 without a window (EGL_MESA_platform_surfaceless); None when the machine has no Mesa"""
    try:
        egl, gl = C.CDLL('libEGL.so.1'), C.CDLL('libGLESv2.so.2')
    except OSError:
        return None
    egl.eglGetProcAddress.restype = C.c_void_p; f = egl.eglGetProcAddress(b'eglGetPlatformDisplayEXT')
    if not f:
        return None
    dpy = C.CFUNCTYPE(C.c_void_p, C.c_uint, C.c_void_p, C.c_void_p)(f)(0x31DD, None, None); ints = lambda *v: (C.c_int * len(v))(*v); n, cfg = C.c_int(), C.c_void_p()
    egl.eglInitialize.argtypes = [C.c_void_p] * 3; egl.eglChooseConfig.argtypes = [C.c_void_p] * 3 + [C.c_int, C.c_void_p]
    egl.eglCreateContext.argtypes = [C.c_void_p] * 4; egl.eglCreateContext.restype = C.c_void_p; egl.eglMakeCurrent.argtypes = [C.c_void_p] * 4
    if not dpy or not egl.eglInitialize(dpy, None, None):
        return None
    egl.eglBindAPI(0x30A0); egl.eglChooseConfig(dpy, ints(0x3040, 0x40, 0x3038), C.byref(cfg), 1, C.byref(n)); ctx = egl.eglCreateContext(dpy, cfg, None, ints(0x3098, 3, 0x3038))
    return gl if ctx and egl.eglMakeCurrent(dpy, None, None, ctx) else None


def check(folder, gl):
    """list of error texts for all programs in the folder, number of programs"""
    bad, files = [], sorted(glob.glob(f'{folder}/*.frag'))

    def shader(kind, path):
        s = gl.glCreateShader(kind); src = open(path, 'rb').read(); ok, log = C.c_int(), C.create_string_buffer(4000)
        gl.glShaderSource(s, 1, C.byref(C.c_char_p(src)), C.byref(C.c_int(len(src)))); gl.glCompileShader(s); gl.glGetShaderiv(s, 0x8B81, C.byref(ok)); gl.glGetShaderInfoLog(s, 4000, None, log)
        if not ok.value:
            t = log.value.decode(); line = t.split(':')[1].split('(')[0] if ':' in t else ''
            bad.append(f'{os.path.basename(path)}: {t.strip()[:300]}\n    {src.decode().splitlines()[int(line) - 1].strip()[:200] if line.isdigit() else ""}')
        return s if ok.value else None
    for f in files:
        S = [shader(0x8B31, f[:-5] + '.vert'), shader(0x8B30, f)]
        if None in S:
            continue
        p = gl.glCreateProgram(); [gl.glAttachShader(p, s) for s in S]; gl.glLinkProgram(p); ok, log = C.c_int(), C.create_string_buffer(4000); gl.glGetProgramiv(p, 0x8B82, C.byref(ok))
        if not ok.value:
            gl.glGetProgramInfoLog(p, 4000, None, log); bad.append(f'{os.path.basename(f)}: link: {log.value.decode()[:300]}')
    return bad, len(files)


def athletes():
    """(errors, programs) for all characters and finishes; None without Mesa"""
    gl = context()
    if gl is None:
        return None
    with tempfile.TemporaryDirectory(prefix='gev2-glsl-') as d:
        subprocess.run(['node', f'{HERE}/glsl_dump.mjs', d], check=True)
        return check(d, gl)


if __name__ == '__main__':
    r = check(sys.argv[1], context()) if len(sys.argv) > 1 else athletes()
    if r is None:
        sys.exit('no surfaceless GLES on this machine')
    print('\n'.join(r[0] + [f'{r[1]} programs, {len(r[0])} errors'])); sys.exit(bool(r[0]))
