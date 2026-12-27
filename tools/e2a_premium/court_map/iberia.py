"""E2A reusable cartography: Iberian Peninsula continental outline from Natural Earth 10m (admin-0 countries, public domain).
Spain + Portugal + Gibraltar dissolved (no internal borders), mainland only (no islands), open at the French land border:
the coast runs from the Bidasoa mouth (Hendaye/Irun) around Galicia, Portugal, Gibraltar and the Mediterranean to Portbou/Cerbere.
Projected with Lambert azimuthal equal-area centred on the peninsula (40N, 3.5W), units km. Barcelona from its real coordinates."""
import json, os, numpy as np
from shapely.geometry import shape, Point, LineString
from shapely.ops import unary_union
from pyproj import Transformer
RES = os.environ.get('E2A_NE_RES', '50m')       # 50m = Natural Earth 1:50 million, the right scale for a map ~3 cm wide on a phone
SRC = f'/tmp/ose7/geo/dl/ne_{RES}_admin_0_countries.geojson'
BCN = (2.1734, 41.3851)          # Barcelona, Placa de Catalunya (WGS84)
LAEA = '+proj=laea +lat_0=40 +lon_0=-3.5 +x_0=0 +y_0=0 +ellps=WGS84 +units=km +no_defs'
def build():
    F = json.load(open(SRC))['features']
    g = {f['properties']['ADM0_A3']: shape(f['geometry']) for f in F if f['properties']['ADM0_A3'] in ('ESP', 'PRT', 'GIB', 'FRA', 'AND')}
    ib = unary_union([g[k] for k in ('ESP', 'PRT', 'GIB') if k in g])     # Gibraltar is only a separate feature at 10m
    main = max(ib.geoms, key=lambda p: p.area) if ib.geom_type == 'MultiPolygon' else ib
    ring = np.array(main.exterior.coords)
    land_nb = unary_union([g['FRA'], g['AND']]).boundary
    on_border = np.array([land_nb.distance(Point(p)) < 2e-3 for p in ring])        # ~200 m
    # coast = longest contiguous run of ring vertices not on the French/Andorran border (ring is closed: rotate to start on border)
    n = len(ring) - 1; r = ring[:-1]; b = on_border[:-1]
    k0 = int(np.argmax(b)); r = np.roll(r, -k0, 0); b = np.roll(b, -k0)
    runs = []; i = 0
    while i < n:
        if not b[i]:
            j = i
            while j < n and not b[j]: j += 1
            runs.append((i, j)); i = j
        else: i += 1
    i, j = max(runs, key=lambda x: x[1] - x[0])
    coast = r[max(i - 1, 0):min(j + 1, n)]          # include the two border vertices where the coast meets France
    return coast, main, ring, on_border
def project(lonlat):
    T = Transformer.from_crs('EPSG:4326', LAEA, always_xy=True)
    x, y = T.transform(lonlat[:, 0], lonlat[:, 1]); return np.column_stack([x, y])
if __name__ == '__main__':
    coast, main, ring, ob = build()
    if coast[0, 1] < coast[-1, 1]: coast = coast[::-1]          # start at the Atlantic end (Bidasoa, north) -> ends at Portbou
    print('mainland ring pts', len(ring), 'border pts', int(ob.sum()), 'coast pts', len(coast))
    print('coast starts', coast[0], 'ends', coast[-1])
    P = project(coast); B = project(np.array([BCN]))[0]
    L = np.sum(np.linalg.norm(np.diff(P, axis=0), axis=1))
    print('projected extent km x', P[:, 0].min().round(1), P[:, 0].max().round(1), 'y', P[:, 1].min().round(1), P[:, 1].max().round(1), 'coast length km', round(L))
    print('BCN km', B.round(2), 'start->end chord km', round(float(np.linalg.norm(P[-1] - P[0])), 1))
    json.dump(dict(source=f'Natural Earth {RES} admin-0 countries (v5.x, public domain) ESP+PRT+GIB dissolved, mainland exterior ring, French/Andorran land border removed',
                   projection=LAEA, units='km', lonlat=coast.round(6).tolist(), xy_km=P.round(3).tolist(), barcelona_lonlat=BCN, barcelona_km=B.round(3).tolist()),
              open(f'/tmp/ose7/geo/iberia_coast_ne{RES}.json', 'w'))

def french_stubs(lat_atl=43.65, lat_med=42.92):
    """short pieces of the French coast (Natural Earth 10m FRA): Bidasoa mouth north to lat_atl (Landes),
    Portbou/Cerbere north to lat_med (Roussillon). Returned in lon/lat, each starting at the Spanish border."""
    F = json.load(open(SRC))['features']
    g = {f['properties']['ADM0_A3']: shape(f['geometry']) for f in F if f['properties']['ADM0_A3'] in ('FRA', 'ESP', 'AND')}
    fr = max(g['FRA'].geoms, key=lambda p: p.area); ring = np.array(fr.exterior.coords)[:-1]
    es = unary_union([g['ESP'], g['AND']]).boundary
    onb = np.array([es.distance(Point(p)) < 2e-3 for p in ring])
    out = []
    for (lon0, lat0), latmax in (((-1.79, 43.37), lat_atl), ((3.17, 42.43), lat_med)):
        k = int(np.argmin(np.hypot(ring[:, 0] - lon0, ring[:, 1] - lat0)))
        n = len(ring)
        # walk away from the border along the coast: the coast runs north from both border points, the land border does not
        gain = {st: ring[(k + st * 40) % n, 1] - ring[k, 1] for st in (1, -1)}
        step = max(gain, key=gain.get)
        pts = [ring[k]]; j = k
        while True:
            j = (j + step) % n; p = ring[j]
            if p[1] >= latmax:
                q = pts[-1]; t = (latmax - q[1]) / (p[1] - q[1]); pts.append(q + t * (p - q)); break
            pts.append(p)
        out.append(np.array(pts))
    return out
