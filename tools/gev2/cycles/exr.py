"""minimal reader for the uncompressed scanline OpenEXR files that render.py writes (numpy only, no OpenEXR module needed)"""
import struct

import numpy as np


def read_exr(path, only=None):
    """{channel name: (h, w) float32}, row 0 = top; Blender writes one part per pass. only = keep channels whose name ends so"""
    b = open(path, 'rb').read()
    assert b[:4] == b'\x76\x2f\x31\x01', path
    multi, i, parts = bool(struct.unpack('<I', b[4:8])[0] & 0x1000), 8, []

    def zstr(i):
        j = b.index(b'\0', i)
        return b[i:j].decode(), j + 1
    while b[i]:
        A = {}
        while b[i]:
            n, i = zstr(i)
            _, i = zstr(i)
            s = struct.unpack('<i', b[i:i + 4])[0]
            A[n] = b[i + 4:i + 4 + s]
            i += 4 + s
        parts.append(A)
        i += 1
        if not multi:
            break
    i += multi          # an empty header closes the list
    out, lead = {}, 12 if multi else 8
    for A in parts:
        assert A['compression'] == b'\0', 'only uncompressed files'
        x0, y0, x1, y1 = struct.unpack('<4i', A['dataWindow'])
        w, h, ch, c, j = x1 - x0 + 1, y1 - y0 + 1, [], A['channels'], 0
        while c[j]:
            k = c.index(b'\0', j)
            ch.append((c[j:k].decode(), {0: '<u4', 1: '<f2', 2: '<f4'}[struct.unpack('<i', c[k + 1:k + 5])[0]]))
            j = k + 17
        start = struct.unpack('<Q', b[i:i + 8])[0]
        i += 8 * h
        size = sum(np.dtype(t).itemsize for _, t in ch) * w
        R = np.frombuffer(b, 'u1', h * (size + lead), start).reshape(h, size + lead)
        at = lead
        for n, t in ch:
            k = np.dtype(t).itemsize * w
            if only is None or n.endswith(tuple(only)):
                out[n] = np.ascontiguousarray(R[:, at:at + k]).view(t).astype(np.float32)
            at += k
    return out
