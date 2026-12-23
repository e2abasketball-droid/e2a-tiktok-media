"""characters and hairline shared by the geometry (a4parts.py) and the painted scalp (textures.py); no Blender import"""
from a4lib import np

# default character of each profile (fictional): face recipe, skin tone 1 (light) .. 6 (deep), hair, beard
DEFAULT = {
    'base': dict(char='c1', face='f1', tone=5, hair='twists', beard='goatee'),
    'escolta': dict(char='c2', face='f4', tone=1, hair='curls', beard='stubble'),
    'alero': dict(char='c3', face='f3', tone=3, hair='buzz', beard='none'),
    'ala-pivot': dict(char='c4', face='f2', tone=6, hair='fade', beard='short'),
    'pivot': dict(char='c5', face='f2', tone=4, hair='afro', beard='goatee'),
}
CHAR6 = dict(char='c6', face='f5', tone=2, hair='curls', beard='none')
# second half of the squad (painted scalp, beard and brows; the engine mixes the face recipes, see cast.ts). ink = hair colour, freckles 0..1
MORE = [dict(char='c7', face='f4', tone=2, hair='crop', beard='full', ink='#3A281B', brow='eyebrow001'), dict(char='c8', face='f1', tone=6, hair='shaved', beard='full', brow='eyebrow010'),
        dict(char='c9', face='f3', tone=4, hair='cornrows', beard='chinstrap', brow='eyebrow006'), dict(char='c10', face='f5', tone=1, hair='crop', beard='none', ink='#8A6238', brow='eyebrow002', freckles=0.8),
        dict(char='c11', face='f5', tone=3, hair='bun', beard='moustache', ink='#17100C', brow='eyebrow009'), dict(char='c12', face='f2', tone=5, hair='hightop', beard='stubble', brow='eyebrow004')]


CHARS = list(DEFAULT.values()) + [CHAR6] + MORE


HL = np.array([(-0.40, 2.058), (-0.150, 2.056), (-0.128, 2.050), (-0.117, 2.040), (-0.107, 2.010), (-0.096, 1.997), (-0.080, 1.990), (-0.072, 1.958), (-0.058, 1.958), (-0.054, 1.986), (-0.038, 2.006), (-0.018, 2.000),
               (-0.008, 1.970), (0.006, 1.930), (0.030, 1.908), (0.40, 1.905), (0.40, 2.40), (-0.40, 2.40)])


def poly_sd(P, Q):
    """signed distance to the polygon Q (positive inside), points P (n,2)"""
    R = np.roll(Q, -1, 0)
    d = np.full(len(P), 1e9); c = np.zeros(len(P), bool)
    for a, b in zip(Q, R):
        e = b - a; t = np.clip(((P - a) @ e) / (e @ e), 0, 1)
        d = np.minimum(d, np.linalg.norm(P - a - t[:, None] * e, axis=1))
        m = (a[1] > P[:, 1]) != (b[1] > P[:, 1])
        xi = np.where(m, (b[0] - a[0]) * (P[:, 1] - a[1]) / np.where(m, b[1] - a[1], 1) + a[0], 0)
        c ^= m & (P[:, 0] < xi)
    return np.where(c, d, -d)


def hair_sd(P):
    """signed distance (m) inside the hairline; P = positions on the reference head (alero, neutral face)"""
    d = poly_sd(np.stack([P[:, 1], P[:, 2]], 1), HL)
    ear = (np.abs(P[:, 0]) > 0.0825) & (P[:, 2] < 2.018) & (P[:, 1] > -0.075) & (P[:, 1] < 0.025)      # the ears are not scalp
    return np.where(ear, -0.02, d)


def noise3(P, seed=0, f=1.0):
    """smooth value noise in 3-D"""
    rng = np.random.default_rng(seed); g = rng.random((24, 24, 24))
    q = P * f; i = np.floor(q).astype(int); t = q - i; t = t * t * (3 - 2 * t)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (t[:, 0] if dx else 1 - t[:, 0]) * (t[:, 1] if dy else 1 - t[:, 1]) * (t[:, 2] if dz else 1 - t[:, 2])
                out = out + w * g[(i[:, 0] + dx) % 24, (i[:, 1] + dy) % 24, (i[:, 2] + dz) % 24]
    return out
