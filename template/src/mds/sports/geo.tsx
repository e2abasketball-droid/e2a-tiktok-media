// MDS v1 · sports — maps: WorldMap (great-circle route arcs, travelling dot, city labels, distance count-up) and
// CityPin / LocationCard. Land = Natural Earth 1:50m (public domain) simplified to data/world-land.json (~150 KB),
// drawn with a Natural Earth I projection (same formula as d3-geo's geoNaturalEarth1) rotated to centre the route.
// Distances are computed (haversine on the given coordinates) — real values, no SAMPLE tag needed.
import React, {useMemo} from 'react';
import {useVideoConfig} from 'remotion';
import {DUR, FONT, SAFE_16x9, SAFE_9x16} from '../core/tokens';
import {clamp01, drawOn, ramp} from '../core/motion';
import {Card, enterStyle, Footer, Lbl, Name, Num, polyLen, pointAt, SportsBase, toPath, useSports} from './kit';
import {formatCoord, formatDistance, haversineKm} from './format';
import land from './data/world-land.json';

export type LonLat = [number, number];
const RAD = Math.PI / 180;
const RINGS = (land as {rings: number[][]}).rings;

/** a few cities (lon, lat) for convenience; pass any coordinates directly */
export const CITY: Record<string, LonLat> = {
  SYDNEY: [151.21, -33.87], MELBOURNE: [144.96, -37.81], BRISBANE: [153.03, -27.47], PERTH: [115.86, -31.95], ADELAIDE: [138.6, -34.93],
  BARCELONA: [2.17, 41.39], MADRID: [-3.7, 40.42], VALENCIA: [-0.38, 39.47], MALAGA: [-4.42, 36.72], VITORIA: [-2.67, 42.85],
  BELGRADE: [20.46, 44.82], ATHENS: [23.73, 37.98], ISTANBUL: [28.98, 41.01], MILAN: [9.19, 45.46], PARIS: [2.35, 48.86],
  'NEW YORK': [-74.0, 40.71], 'LOS ANGELES': [-118.24, 34.05], AUCKLAND: [174.76, -36.85], TOKYO: [139.69, 35.69], DUBAI: [55.27, 25.2],
};

// ------------------------------------------------------------------ projection
const ne1 = (lon: number, lat: number): [number, number] => {
  const l = lon * RAD, p = lat * RAD, p2 = p * p, p4 = p2 * p2;
  return [
    l * (0.8707 - 0.131979 * p2 + p4 * (-0.013791 + p4 * (0.003971 * p2 - 0.001529 * p4))),
    p * (1.007226 + p2 * (0.015085 + p4 * (-0.044475 + 0.028874 * p2 - 0.005916 * p4))),
  ];
};
const wrap = (x: number) => ((((x + 180) % 360) + 360) % 360) - 180;

export type Projection = {lon0: number; k: number; tx: number; ty: number; p: (q: LonLat) => [number, number]};

/** Fit `focus` points into `box` (px) with a Natural Earth projection centred on `lon0`. */
export const fitProjection = (focus: LonLat[], box: {x: number; y: number; w: number; h: number}, lon0?: number): Projection => {
  const c = lon0 ?? (() => {
    // circular mean of longitudes
    const sx = focus.reduce((s, q) => s + Math.cos(q[0] * RAD), 0), sy = focus.reduce((s, q) => s + Math.sin(q[0] * RAD), 0);
    return Math.atan2(sy, sx) / RAD;
  })();
  const raw = focus.map((q) => ne1(wrap(q[0] - c), q[1]));
  const xs = raw.map((r) => r[0]), ys = raw.map((r) => -r[1]);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const k = Math.min(box.w / Math.max(1e-6, x1 - x0), box.h / Math.max(1e-6, y1 - y0));
  const tx = box.x + box.w / 2 - ((x0 + x1) / 2) * k;
  const ty = box.y + box.h / 2 - ((y0 + y1) / 2) * k;
  return {lon0: c, k, tx, ty, p: (q) => { const r = ne1(wrap(q[0] - c), q[1]); return [tx + r[0] * k, ty - r[1] * k]; }};
};

/** project a continuous lon/lat polyline (unwrapped across the cut meridian) */
const projectLine = (pr: Projection, pts: LonLat[], shift = 0): [number, number][] => {
  let prev = 0;
  return pts.map((q, i) => {
    let l = wrap(q[0] - pr.lon0);
    if (i) { while (l - prev > 180) l -= 360; while (l - prev < -180) l += 360; }
    prev = l;
    const r = ne1(l + shift, q[1]);
    return [pr.tx + r[0] * pr.k, pr.ty - r[1] * pr.k];
  });
};

/** land as one SVG path string (rings crossing the cut meridian are drawn twice, shifted by ±360°) */
export const landPath = (pr: Projection): string => {
  const out: string[] = [];
  for (const ring of RINGS) {
    const pts: LonLat[] = [];
    for (let i = 0; i < ring.length; i += 2) pts.push([ring[i], ring[i + 1]]);
    let prev = 0, mn = 999, mx = -999;
    const un = pts.map((q, i) => {
      let l = wrap(q[0] - pr.lon0);
      if (i) { while (l - prev > 180) l -= 360; while (l - prev < -180) l += 360; }
      prev = l; mn = Math.min(mn, l); mx = Math.max(mx, l);
      return [l, q[1]] as LonLat;
    });
    const shifts = [0];
    if (mx > 180) shifts.push(-360);
    if (mn < -180) shifts.push(360);
    for (const sh of shifts) {
      let d = '';
      for (let i = 0; i < un.length; i++) {
        const r = ne1(un[i][0] + sh, un[i][1]);
        d += `${i ? 'L' : 'M'}${(pr.tx + r[0] * pr.k).toFixed(1)} ${(pr.ty - r[1] * pr.k).toFixed(1)}`;
      }
      out.push(d + 'Z');
    }
  }
  return out.join('');
};

const graticule = (pr: Projection, step = 30): string => {
  const d: string[] = [];
  for (let lon = -180; lon < 180; lon += step) {
    const pts: LonLat[] = [];
    for (let lat = -80; lat <= 80; lat += 4) pts.push([pr.lon0 + lon, lat]);
    d.push(toPath(projectLine(pr, pts)));
  }
  for (let lat = -60; lat <= 60; lat += step) {
    const pts: LonLat[] = [];
    for (let lon = -180; lon <= 180; lon += 4) pts.push([pr.lon0 + lon, lat]);
    d.push(toPath(projectLine(pr, pts)));
  }
  return d.join(' ');
};

/** great-circle samples between two points (slerp on the unit sphere) */
export const greatCircle = (a: LonLat, b: LonLat, n = 72): LonLat[] => {
  const v = (q: LonLat) => [Math.cos(q[1] * RAD) * Math.cos(q[0] * RAD), Math.cos(q[1] * RAD) * Math.sin(q[0] * RAD), Math.sin(q[1] * RAD)];
  const A = v(a), B = v(b);
  const dot = Math.max(-1, Math.min(1, A[0] * B[0] + A[1] * B[1] + A[2] * B[2]));
  const w = Math.acos(dot);
  if (w < 1e-9) return [a, b];
  const out: LonLat[] = [];
  for (let i = 0; i <= n; i++) {
    const f = i / n, s1 = Math.sin((1 - f) * w) / Math.sin(w), s2 = Math.sin(f * w) / Math.sin(w);
    const x = s1 * A[0] + s2 * B[0], y = s1 * A[1] + s2 * B[1], z = s1 * A[2] + s2 * B[2];
    out.push([Math.atan2(y, x) / RAD, Math.asin(Math.max(-1, Math.min(1, z))) / RAD]);
  }
  return out;
};

// ------------------------------------------------------------------ WorldMap
export type Stop = {name: string; at: LonLat; /** small line under the name ("AUSTRALIA") */ sub?: string};
export type WorldMapProps = SportsBase & {
  stops: Stop[];
  /** component box height in px (width = `width`) */
  height?: number;
  /** box (px, inside the component) the route must fit in; defaults to the middle of the component */
  fitBox?: {x: number; y: number; w: number; h: number};
  /** extra points to keep in frame (context), lon/lat */
  extraFocus?: LonLat[];
  /** frames per leg for the arc to draw */
  legDur?: number;
  /** distance readout: 'card' (below the route), 'none' */
  readout?: 'card' | 'none';
  unit?: 'km' | 'mi';
  /** the readout line, default "GREAT-CIRCLE DISTANCE" */
  readoutLabel?: string;
  graticule?: boolean;
  /** [minX, maxX] px for labels; defaults to the frame safe zone when the map is full-frame */
  labelBounds?: [number, number];
};

/** World map with great-circle route arcs drawn on, travelling dot, city pins + labels and a computed distance count-up. */
export const WorldMap: React.FC<WorldMapProps> = (p) => {
  const vc = useVideoConfig();
  const {pal, width, L, t, W, H} = useSports({...p, width: p.width ?? vc.width}, 1080, DUR.slow);
  const height = p.height ?? (width * H) / W;
  // type scale follows the short side, so 9:16 and 16:9 read the same
  const u = Math.min(width, height) / 1080;
  const {stops, legDur = 44, readout = 'card', unit = 'km', readoutLabel = 'GREAT-CIRCLE DISTANCE'} = p;
  const box = p.fitBox ?? {x: width * 0.12, y: height * 0.3, w: width * 0.72, h: height * 0.3};
  const key = JSON.stringify([stops.map((s) => s.at), box, width, height, p.extraFocus]);
  const geo = useMemo(() => {
    const legs = stops.slice(1).map((s, i) => greatCircle(stops[i].at, s.at));
    const focus = [...stops.map((s) => s.at), ...legs.flat().filter((_, i) => i % 12 === 0), ...(p.extraFocus ?? [])];
    const pr = fitProjection(focus, box);
    return {pr, land: landPath(pr), grat: graticule(pr), legs: legs.map((g) => projectLine(pr, g)), pins: stops.map((s) => pr.p(s.at))};
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);
  const total = stops.slice(1).reduce((s, st, i) => s + haversineKm(stops[i].at, st.at), 0);
  const mapK = ramp(t, 0, DUR.slow, 'calm');
  const legStart = (i: number) => 14 + i * (legDur + 10);
  const endAt = legStart(stops.length - 1) - 10;
  const distK = ramp(t, 14, endAt - 14 + 6, 'move');
  // label placement: beside the pin (away from the previous/next stop); if it would leave the safe bounds, below the pin, clamped
  const full = Math.abs(width - W) < 1 && Math.abs(height - H) < 1;
  const sz = H > W ? SAFE_9x16 : SAFE_16x9;
  const bounds = p.labelBounds ?? (full ? [sz.left, width - sz.right] : [16 * u, width - 16 * u]);
  const labelFor = (i: number) => {
    const [x, y] = geo.pins[i];
    const s = stops[i];
    const other = geo.pins[i === 0 ? 1 : i - 1] ?? [x - 1, y];
    const right = x >= other[0];
    const w = Math.max(s.name.length * 0.5 * 50 * u, (s.sub ?? '').length * 0.62 * 22 * u);
    const sideX = x + (right ? 28 : -28) * u;
    const fits = right ? sideX + w <= bounds[1] : sideX - w >= bounds[0];
    if (fits) return {x, y, tx: sideX, ty: y + 14 * u, anchor: (right ? 'start' : 'end') as 'start' | 'end'};
    const tx = Math.max(bounds[0], Math.min(bounds[1] - w, x - w / 2));
    return {x, y, tx, ty: y + 76 * u, anchor: 'start' as 'start' | 'end'};
  };
  return (
    <div style={{position: 'relative', width, height, overflow: 'hidden', background: pal.bg, opacity: 1 - L.outK, ...p.style}}>
      <svg width={width} height={height} style={{position: 'absolute', inset: 0}}>
        <g opacity={mapK}>
          {p.graticule !== false && <path d={geo.grat} fill="none" stroke={pal.text} strokeWidth={1} opacity={0.05} />}
          <path d={geo.land} fill={pal.surface} stroke={pal.line} strokeWidth={1.2 * u} strokeLinejoin="round" />
        </g>
        {geo.legs.map((pts, i) => {
          const k = ramp(t, legStart(i), legDur, 'move');
          const len = polyLen(pts);
          const head = pointAt(pts, k);
          return (
            <g key={i}>
              <path d={toPath(pts)} fill="none" stroke={pal.accent} strokeWidth={2 * u} strokeDasharray={`${3 * u} ${10 * u}`} opacity={0.35 * mapK} strokeLinecap="round" />
              <path d={toPath(pts)} fill="none" stroke={pal.accent} strokeWidth={6 * u} strokeLinecap="round" style={drawOn(k, len)} />
              {k > 0 && k < 1 && <circle cx={head[0]} cy={head[1]} r={11 * u} fill={pal.text} stroke={pal.accent} strokeWidth={5 * u} />}
            </g>
          );
        })}
        {stops.map((s, i) => {
          const at = i === 0 ? 8 : legStart(i - 1) + legDur - 2;
          const k = ramp(t, at, DUR.std, 'settle');
          const ring = ramp(t, at, DUR.slow + 6, 'enter');
          const {x, y, tx, ty, anchor} = labelFor(i);
          return (
            <g key={i} opacity={clamp01(k * 2)}>
              {ring < 1 && <circle cx={x} cy={y} r={(12 + 46 * ring) * u} fill="none" stroke={pal.accent} strokeWidth={3 * u} opacity={1 - ring} />}
              <circle cx={x} cy={y} r={14 * u * k} fill={pal.accent} stroke={pal.bg} strokeWidth={4 * u} />
              <g transform={`translate(${tx} ${ty})`} opacity={ramp(t, at + 4, DUR.std)}>
                <text textAnchor={anchor} fill={pal.text} fontFamily={FONT.display} fontWeight={700} fontSize={50 * u} letterSpacing="0.03em" stroke={pal.bg} strokeWidth={8 * u} paintOrder="stroke">{s.name.toUpperCase()}</text>
                {s.sub && <text y={34 * u} textAnchor={anchor} fill={pal.textSoft} fontFamily={FONT.sub} fontWeight={700} fontSize={22 * u} letterSpacing="0.12em" stroke={pal.bg} strokeWidth={6 * u} paintOrder="stroke">{s.sub.toUpperCase()}</text>}
              </g>
            </g>
          );
        })}
      </svg>
      {readout === 'card' && stops.length > 1 && (
        <div style={{position: 'absolute', left: box.x, width: box.w, top: box.y + box.h + 110 * u, display: 'flex', flexDirection: 'column', alignItems: 'flex-start', opacity: ramp(t, 14, DUR.std)}}>
          <Num size={120 * u} color={pal.accent} weight={800}>{formatDistance(distK >= 1 ? total : total * distK, {unit})}</Num>
          <div style={{marginTop: 10 * u}}><Lbl size={30 * u} color={pal.textSoft}>{`${stops.map((s) => s.name).join(' → ')} · ${readoutLabel}`}</Lbl></div>
          <Footer u={u} pal={pal} source={p.source} sample={p.sample} style={{width: box.w}} />
        </div>
      )}
    </div>
  );
};

// ------------------------------------------------------------------ CityPin / LocationCard
export type LocationCardProps = SportsBase & {
  name: string;
  at: LonLat;
  country?: string;
  /** label/value facts — only real ones, or mark the card `sample` */
  facts?: {label: string; value: string}[];
  /** half-span in degrees of longitude shown around the city */
  span?: number;
  mapHeight?: number;
};

/** Location card: regional map crop, pin drops and lands with one ripple, city name, country, coordinates, facts. */
export const LocationCard: React.FC<LocationCardProps> = (p) => {
  const {pal, width, u, L, t} = useSports(p, 820, DUR.std);
  const {name, at, country, facts = [], span = 14} = p;
  const mw = width - 72 * u, mh = (p.mapHeight ?? 440) * u;
  const key = JSON.stringify([at, span, mw, mh]);
  const geo = useMemo(() => {
    const focus: LonLat[] = [[at[0] - span, at[1] - span * 0.55], [at[0] + span, at[1] + span * 0.55]];
    const pr = fitProjection(focus, {x: 0, y: 0, w: mw, h: mh}, at[0]);
    return {land: landPath(pr), pin: pr.p(at)};
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);
  const drop = ramp(t, 10, DUR.std, 'settle');
  const ring = ramp(t, 10 + DUR.std - 2, DUR.slow + 6, 'enter');
  const [px, py] = geo.pin;
  const pinH = 64 * u;
  return (
    <div style={{...enterStyle(L, u), ...p.style}}>
      <Card u={u} pal={pal} width={width}>
        <div style={{position: 'relative', width: mw, height: mh, borderRadius: 8 * u, overflow: 'hidden', background: pal.bg}}>
          <svg width={mw} height={mh} style={{position: 'absolute', inset: 0}}>
            <path d={geo.land} fill={pal.surface} stroke={pal.line} strokeWidth={1.5 * u} opacity={0.4 + 0.6 * ramp(t, 0, DUR.slow, 'calm')} />
            {t > 10 + DUR.std - 2 && ring < 1 && <circle cx={px} cy={py} r={(8 + 60 * ring) * u} fill="none" stroke={pal.accent} strokeWidth={3 * u} opacity={1 - ring} />}
            <ellipse cx={px} cy={py} rx={12 * u * drop} ry={4 * u * drop} fill="rgba(0,0,0,0.45)" />
            <g transform={`translate(${px} ${py - (1 - drop) * 120 * u})`} opacity={clamp01(drop * 3)}>
              <path d={`M 0 0 C ${-6 * u} ${-pinH * 0.35} ${-22 * u} ${-pinH * 0.5} ${-22 * u} ${-pinH * 0.72} A ${22 * u} ${22 * u} 0 1 1 ${22 * u} ${-pinH * 0.72} C ${22 * u} ${-pinH * 0.5} ${6 * u} ${-pinH * 0.35} 0 0 Z`} fill={pal.accent} stroke={pal.bg} strokeWidth={3 * u} />
              <circle cy={-pinH * 0.72} r={8 * u} fill={pal.bg} />
            </g>
          </svg>
        </div>
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', marginTop: 26 * u, opacity: ramp(t, 16, DUR.std), transform: `translateY(${(1 - ramp(t, 16, DUR.std)) * 18 * u}px)`}}>
          <div>
            <Name size={72 * u} color={pal.text} weight={800}>{name}</Name>
            {country && <div style={{marginTop: 8 * u}}><Lbl size={30 * u} color={pal.accent}>{country}</Lbl></div>}
          </div>
          <span style={{fontFamily: FONT.sub, fontWeight: 600, fontSize: 26 * u, color: pal.textSoft, fontVariantNumeric: 'tabular-nums'}}>{formatCoord(at[1], at[0])}</span>
        </div>
        {facts.length > 0 && (
          <div style={{display: 'flex', marginTop: 24 * u, borderTop: `1px solid ${pal.line}`}}>
            {facts.map((f, i) => (
              <div key={i} style={{flex: 1, paddingTop: 18 * u, borderLeft: i ? `1px solid ${pal.line}` : 'none', paddingLeft: i ? 20 * u : 0, opacity: ramp(t, 22 + i * 3, DUR.std)}}>
                <Num size={44 * u} color={pal.text}>{f.value}</Num>
                <div style={{marginTop: 6 * u}}><Lbl size={22 * u} color={pal.textSoft}>{f.label}</Lbl></div>
              </div>
            ))}
          </div>
        )}
        <Footer u={u} pal={pal} source={p.source} sample={p.sample} />
      </Card>
    </div>
  );
};
/** alias */
export const CityPin = LocationCard;
