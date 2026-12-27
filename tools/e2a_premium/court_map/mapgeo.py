"""E2A 'The court becomes the destination': place the Natural Earth Iberian coast on a FIBA court so that its two land ends
leave the restricted-area semicircle at two points. Only a similarity (rotation + uniform scale + translation) is applied in the
court plane; the camera homography adds the perspective. The arc between the two points closes the outline (land side)."""
import json, os, numpy as np
import court as C
D = json.load(open(f"/tmp/ose7/geo/iberia_coast_ne{os.environ.get('E2A_NE_RES', '50m')}.json"))
COAST = np.array(D['xy_km']); BCN = np.array(D['barcelona_km'])
def arc_pt(a):                      # angle a (deg) from +y (apex toward midcourt) on the restricted arc, court metres
    r = np.radians(a); return np.array([C.RA_R * np.sin(r), C.RA_C + C.RA_R * np.cos(r)])
def similarity(A_km, B_km, PA, PB):
    """map km (x east, y north) -> court metres (x right, y toward midcourt = south): z' = s R z + t with A->PA, B->PB.
    north points to the basket (the camera looks at the basket), so the km y-axis is flipped before the similarity."""
    f = lambda p: np.array([p[0], -p[1]])
    a, b = f(A_km), f(B_km); va, vb = b - a, PB - PA
    za, zb = complex(*va), complex(*vb); k = zb / za
    def T(P):
        P = np.atleast_2d(P); z = (P[:, 0] - a[0]) + 1j * (-P[:, 1] - a[1]); w = k * z
        return np.column_stack([w.real + PA[0], w.imag + PA[1]])
    return T, abs(k), np.degrees(np.angle(k))
def place(delta, stubs=None, beta=None):
    """delta = angular span on the arc between the two attachment points. The bisector angle beta is chosen so that the map keeps
    true north toward the basket (rotation 0) unless given. Returns dict with court-metre polylines."""
    line = COAST if stubs is None else np.concatenate([stubs[0][::-1], COAST, stubs[1]])
    A, B = line[0], line[-1]
    v = np.array([B[0] - A[0], -(B[1] - A[1])])                     # chord direction in court axes
    tilt = np.degrees(np.arctan2(v[1], v[0]))                         # >0: east end closer to the camera
    if beta is None: beta = -tilt                                     # bisector of the attachment pair (deg from +y)
    a1, a2 = beta - delta / 2, beta + delta / 2
    P1, P2 = arc_pt(a1), arc_pt(a2)
    T, s, rot = similarity(A, B, P1, P2)
    out = dict(T=T, outline=T(line), bcn=T(BCN)[0], P1=P1, P2=P2, a1=a1, a2=a2, scale_m_per_km=s, km_per_m=1 / s, rot_deg=rot,
               closure=C.arc(0, C.RA_C, C.RA_R, a1, a2, 60))
    return out
