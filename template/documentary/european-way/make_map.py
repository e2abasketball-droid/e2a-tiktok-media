#!/usr/bin/env python3
"""Europe + North Atlantic map data for THE EUROPEAN WAY (public-domain Natural Earth 1:50m admin-0 countries).
Mercator, k units per degree; output = SVG path per country + named points, in map units (y down).
  python3 -I documentary/european-way/make_map.py <ne_50m_admin_0_countries.geojson> src/documentary/europeanWayMap.json"""
import json, math, sys
K = 20.0
LON0, LAT0 = 10.0, 48.0


def proj(lon, lat):
    lat = max(-80, min(80, lat))
    y = math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))
    y0 = math.degrees(math.log(math.tan(math.pi / 4 + math.radians(LAT0) / 2)))
    return ((lon - LON0) * K, -(y - y0) * K)


def thin(ring, tol=1.2):
    out = [ring[0]]
    for p in ring[1:]:
        if math.dist(p, out[-1]) >= tol:
            out.append(p)
    return out


def area(r):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1]))) / 2


def main(src, dst):
    g = json.load(open(src))
    out = []
    for f in g['features']:
        pr = f['properties']
        iso = pr.get('ADM0_A3') or pr.get('ISO_A3')
        geom = f['geometry']
        polys = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
        d = []
        for poly in polys:
            ring = poly[0]
            if not any(-135 <= lon <= 65 and 12 <= lat <= 78 for lon, lat in ring):
                continue
            pts = thin([proj(lon, lat) for lon, lat in ring])
            if len(pts) < 4 or area(pts) < 30:
                continue
            d.append('M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + 'Z')
        if d:
            out.append({'iso': iso, 'name': pr.get('NAME'), 'continent': pr.get('CONTINENT'), 'd': ''.join(d)})
    pts = {'madrid': (-3.70, 40.42), 'belgrade': (20.45, 44.79), 'athens': (23.73, 37.98), 'nanterre': (2.21, 48.89),
           'villeurbanne': (4.88, 45.77), 'ljubljana': (14.51, 46.05), 'berlin': (13.40, 52.52), 'paris': (2.35, 48.86),
           'nba': (-95.0, 39.0), 'newyork': (-74.0, 40.7), 'europe': (12.0, 48.5)}
    json.dump({'k': K, 'countries': out, 'points': {k: [round(c, 1) for c in proj(*v)] for k, v in pts.items()}},
              open(dst, 'w'), separators=(',', ':'))
    print(len(out), 'countries', sum(len(c['d']) for c in out) // 1024, 'KB')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
