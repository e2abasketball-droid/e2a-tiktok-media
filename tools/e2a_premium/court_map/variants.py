"""Three composition tests for the court map (all rotation 0: true north toward the basket; similarity only)."""
import json, numpy as np, sys
sys.path.insert(0, '/tmp/ose7/scripts')
import court as C
GEO = json.load(open("/tmp/ose7/geo/court_geom.json")); C.RA_R, C.RA_C = GEO["ra_r"], GEO["ra_cy"]   # arc as painted on this court
import mapgeo as M, iberia as I
D = json.load(open(f"/tmp/ose7/geo/iberia_coast_ne{__import__('os').environ.get('E2A_NE_RES', '50m')}.json")); LL = np.array(D['lonlat'])
GIB = (-5.353, 36.14)
i_gib = int(np.argmin(np.hypot(LL[:, 0] - GIB[0], LL[:, 1] - GIB[1])))
def variant(name):
    if name == 'A':   # minimal: whole peninsula inside the key, attached directly at the Bidasoa and Portbou ends
        o = M.place(47); split = i_gib
    elif name == 'B': # larger: more readable on a phone, the west coast crosses the left lane line
        o = M.place(72); split = i_gib
    elif name == 'C': # organic: two short pieces of the French coast are what leaves the semicircle; closure lies in France
        st = [I.project(s) for s in I.french_stubs(43.7, 42.95)]
        o = M.place(52, st); split = len(st[0]) + i_gib
    o['split'] = split; o['name'] = name
    return o
if __name__ == '__main__':
    for n in 'ABC':
        o = variant(n); P = o['outline']
        print(n, 'km/m %.0f' % o['km_per_m'], 'x[%.2f,%.2f] y[%.2f,%.2f]' % (P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max()),
              'P1', o['P1'].round(2), 'P2', o['P2'].round(2), 'bcn', o['bcn'].round(2), 'gib', P[o['split']].round(2), 'n', len(P))
