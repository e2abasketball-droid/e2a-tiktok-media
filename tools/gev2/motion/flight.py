"""E2A Graphics Engine V3: nobody can brake, hang or drop in the air.

free_fall      the body of a layup between the release and the landing. The V3.3 layup lets him fall with gravity for 0.2 s and then pulls the whole body down by 7 cm in ONE frame (11 to
               13 g, in every layup of the engine: a hitch in the air). Here the hips fall on one parabola from the release to the foot that lands, and the legs take the speed of the fall in
               the first fifth of a second on the floor
check          vertical acceleration of the hips while no foot is on the floor: the hardest pull down and up, in g (python3 motion/flight.py file.anim.json ...)

GEV2_FALL=0 = the fall of V3.3."""
import os

import numpy as np

FPS, G = 60, 9.81
FALL = os.environ.get('GEV2_FALL', '1') != '0'
TAKE = 9                        # frames on the floor in which the knees take the rest of the fall


def free_fall(hips, feet, f0, take=TAKE):
    """hips (n, 3) and feet (n, 2, 4: x, y, yaw, planted) of a V3.3 bake, f0 = the frame of the release. Returns new hips (only z changes) and what it did, or the same hips and None when this
    is no fall from a jump"""
    n = len(hips)
    sup = feet[:, :, 3].max(1)
    f1 = f0 + 6
    while f1 < min(n - 2, f0 + 40) and sup[f1] < 0.01:                           # the first touch of the shoe, not the moment his weight is on it (5 frames later: he would sit down on one leg)
        f1 += 1
    T = (f1 - f0) / FPS
    if f1 >= min(n - 2, f0 + 40) or sup[f0] > 0.3 or f1 + take + 2 >= n:
        return hips, None
    z = hips[:, 2]
    v0 = (z[f0 + 1] - z[f0 - 1]) * FPS / 2
    g = 2 * (z[f0] + v0 * T - z[f1]) / T ** 2                                    # the pull that brings him to the floor at the same moment as before
    if not 0.6 * G < g < 1.45 * G:
        return hips, None
    t = np.arange(f1 - f0 + 1) / FPS
    new = z.copy()
    new[f0:f1 + 1] = z[f0] + v0 * t - g * t * t / 2
    late = (v0 - g * T) - (z[f1 + 1] - z[f1]) * FPS                              # he arrives faster than the old curve goes on: that speed runs out in the knees
    s = np.arange(take + 1) / take
    new[f1:f1 + take + 1] = z[f1:f1 + take + 1] + late * take / FPS * (s ** 3 - 2 * s ** 2 + s)
    out = hips.copy()
    out[:, 2] = new
    pull = lambda y: float(np.diff(y[f0 - 1:f1 + 2], 2).min() * FPS ** 2 / G)
    return out, {'from': f0, 'to': f1, 'g': round(g / G, 2), 'pull_before': round(-pull(z), 1), 'pull_after': round(-pull(new), 1), 'moved_cm': round(100 * float(np.abs(new - z).max()), 1)}


def check(A, up=0.03, least=9):
    """[(player, from s, to s, hardest pull down in g, hardest push up in g, where)] for every flight of a finished file"""
    out = []
    for i in A.players:
        J = {k: np.asarray(v) for k, v in A.joints(i).items()}
        low = np.min([J[k][:, 2] for k in ('toeL', 'heelL', 'toeR', 'heelR')], 0)
        z = J['pelvis'][:, 2]
        acc = np.zeros(len(z))
        acc[1:-1] = np.diff(z, 2) * A.fps ** 2 / G
        air = np.r_[False, low > up, False]
        for a, b in zip(np.where(air[1:] & ~air[:-1])[0], np.where(air[:-1] & ~air[1:])[0]):
            if b - a >= least and b - a > 4:
                k = np.arange(a + 1, b - 1)
                out.append((i, a / A.fps, b / A.fps, -float(acc[k].min()), float(acc[k].max()), (a + 1 + int(acc[k].argmin())) / A.fps))
    return out


if __name__ == '__main__':
    import pathlib
    import sys
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
    from anim import Anim
    for f in sys.argv[1:]:
        print(pathlib.Path(f).name)
        for i, a, b, dn, u, w in check(Anim.load(f)):
            print(f'  {i:3} {a:6.2f}-{b:6.2f} s  pulled down by up to {dn:4.1f} g at {w:.2f} s, pushed up by up to {u:4.1f} g' + ('   <- a hitch in the air' if dn > 4 else ''))
