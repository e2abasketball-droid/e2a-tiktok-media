// E2A Weekly MG Library v1 — GEOGRAPHY components (3) on a dotted world map.
// Map data: worldDots.json = Natural Earth 1:110m land (public domain) rasterised to a 2° dot grid (lat 84°N..58°S, no Antarctica).
// Projection: equirectangular, optionally cropped to a view box [lonMin, latMin, lonMax, latMax].
import React from 'react';
import {useClock, C, comp, CompetitionId} from './theme';
import {Base, Pos, Label, Display} from './base';
import world from './worldDots.json';

type LonLat = [number, number];
/** basketball cities (lon, lat) — extend freely */
export const CITIES: Record<string, LonLat> = {
  MADRID: [-3.7, 40.4], BARCELONA: [2.17, 41.39], VALENCIA: [-0.38, 39.47], MALAGA: [-4.42, 36.72], VITORIA: [-2.67, 42.85],
  BELGRADE: [20.46, 44.82], ATHENS: [23.73, 37.98], PIRAEUS: [23.65, 37.94], ISTANBUL: [28.98, 41.01], KAUNAS: [23.9, 54.9],
  'TEL AVIV': [34.78, 32.08], MILAN: [9.19, 45.46], BOLOGNA: [11.34, 44.49], PARIS: [2.35, 48.86], MONACO: [7.42, 43.74], MUNICH: [11.58, 48.14],
  BERLIN: [13.4, 52.52], LJUBLJANA: [14.5, 46.05], ZAGREB: [15.98, 45.81], DUBAI: [55.27, 25.2],
  'NEW YORK': [-74.0, 40.71], BOSTON: [-71.06, 42.36], 'LOS ANGELES': [-118.24, 34.05], 'SAN FRANCISCO': [-122.42, 37.77], CHICAGO: [-87.63, 41.88],
  MIAMI: [-80.19, 25.76], DALLAS: [-96.8, 32.78], DENVER: [-104.99, 39.74], MILWAUKEE: [-87.91, 43.04], TORONTO: [-79.38, 43.65], 'MEXICO CITY': [-99.13, 19.43],
  MELBOURNE: [144.96, -37.81], SYDNEY: [151.21, -33.87], PERTH: [115.86, -31.95], BRISBANE: [153.03, -27.47], ADELAIDE: [138.6, -34.93], AUCKLAND: [174.76, -36.85],
  TOKYO: [139.69, 35.69], BEIJING: [116.4, 39.9], MANILA: [120.98, 14.6], DAKAR: [-17.47, 14.72], LAGOS: [3.38, 6.52], KIGALI: [30.06, -1.95], CAIRO: [31.24, 30.04],
  'BUENOS AIRES': [-58.38, -34.6], 'SAO PAULO': [-46.63, -23.55], 'SAN JUAN': [-66.1, 18.47],
};
const ll = (p: string | LonLat): LonLat => (typeof p === 'string' ? CITIES[p.toUpperCase()] ?? [0, 0] : p);
export const VIEWS: Record<string, [number, number, number, number]> = {
  WORLD: [-170, -50, 180, 78], EUROPE: [-12, 33, 42, 62], USA: [-128, 22, -64, 52], AUSTRALIA: [110, -46, 180, -8], AFRICA: [-20, -36, 52, 38],
  ATLANTIC: [-100, 0, 40, 62], PACIFIC: [100, -50, 260, 50],
};

const haversineKm = (a: LonLat, b: LonLat) => {
  const R = 6371, rad = Math.PI / 180;
  const dLat = (b[1] - a[1]) * rad, dLon = (b[0] - a[0]) * rad;
  const h = Math.sin(dLat / 2) ** 2 + Math.cos(a[1] * rad) * Math.cos(b[1] * rad) * Math.sin(dLon / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(h));
};

/** projector for a view box onto a width px canvas (height derived from the aspect) */
export const projector = (view: [number, number, number, number], width: number) => {
  const [x0, y0, x1, y1] = view;
  const sc = width / (x1 - x0);
  const height = (y1 - y0) * sc;
  return {width, height, sc, p: (q: LonLat): [number, number] => [(q[0] - x0) * sc, (y1 - q[1]) * sc]};
};

/** dotted land layer for a given projector; dot radius scales with zoom, clipped to the view */
export const DotMap: React.FC<{view: [number, number, number, number]; width: number; color?: string; highlight?: [number, number, number, number]; hl?: string; reveal?: number}> =
  ({view, width, color = 'rgba(255,255,255,0.28)', highlight, hl, reveal = 1}) => {
  const pr = projector(view, width);
  const m = world as {step: number; lat0: number; lon0: number; rows: string[]};
  const dots: React.ReactNode[] = [];
  const r = Math.max(1.6, Math.min(pr.sc * m.step * 0.36, 9));
  // when the view wraps past 180° (PACIFIC), draw a second copy shifted by 360°
  const shifts = view[2] > 180 ? [0, 360] : [0];
  m.rows.forEach((row, iy) => {
    const lat = m.lat0 - m.step / 2 - iy * m.step;
    if (lat < view[1] - 2 || lat > view[3] + 2) return;
    for (let ix = 0; ix < row.length; ix++) {
      if (row[ix] !== '1') continue;
      for (const sh of shifts) {
        const lon = m.lon0 + m.step / 2 + ix * m.step + sh;
        if (lon < view[0] - 2 || lon > view[2] + 2) continue;
        const [px, py] = pr.p([lon, lat]);
        if (px / width > reveal) continue;
        const inHl = highlight && lon >= highlight[0] && lon <= highlight[2] && lat >= highlight[1] && lat <= highlight[3];
        dots.push(<circle key={`${ix}-${iy}-${sh}`} cx={px} cy={py} r={r} fill={inHl ? hl : color} />);
      }
    }
  });
  return <svg width={pr.width} height={pr.height} style={{position: 'absolute', left: 0, top: 0, overflow: 'hidden'}}>{dots}</svg>;
};

/**
 * WorldMapPing — dotted map with staggered location pings (ripple + label).
 * @param pings [{at: 'MADRID' | [lon,lat], label?}] · @param view preset name (VIEWS) or box · @param title · @param width (940)
 * @example <WorldMapPing view="EUROPE" pings={[{at:'MADRID'},{at:'BELGRADE'},{at:'ATHENS'}]} title="EUROLEAGUE NIGHT"/>
 */
export type Ping = {at: string | LonLat; label?: string};
export type WorldMapPingProps = Base & {pings: Ping[]; view?: keyof typeof VIEWS | [number, number, number, number]; title?: string; width?: number};
export const WorldMapPing: React.FC<WorldMapPingProps> = ({pings, view = 'WORLD', title, width = 940, at = 0, x, y = 520, scale, style}) => {
  const {look, P, t, s} = useClock(at);
  const box = typeof view === 'string' ? VIEWS[view] : view;
  const pr = projector(box, width);
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{width}}>
        {title && <div style={{opacity: P(0, 0.3), marginBottom: 20}}><Label size={22} color={look.accent}>LOCATOR</Label><Display size={60}>{title}</Display></div>}
        <div style={{position: 'relative', width, height: pr.height, borderTop: look.id === 'global' ? `1px solid ${look.rule}` : undefined, borderBottom: look.id === 'global' ? `1px solid ${look.rule}` : undefined}}>
          <DotMap view={box} width={width} reveal={P(0, 0.8, (z) => z) * 1.05} color={look.id === 'global' ? 'rgba(255,255,255,0.32)' : 'rgba(255,255,255,0.22)'} />
          <svg width={width} height={pr.height} style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
            {pings.map((pg, i) => {
              const [px, py] = pr.p(ll(pg.at));
              const st = at + (0.5 + i * 0.22) / s;
              const k = Math.max(0, Math.min(1, (t - st) * 4));
              const ring = ((t - st) % 1.2) / 1.2;
              const lbl = pg.label ?? (typeof pg.at === 'string' ? pg.at : '');
              const right = px < width - 220;
              return (
                <g key={i} opacity={k}>
                  {t > st && <circle cx={px} cy={py} r={10 + ring * 46} fill="none" stroke={look.accent} strokeWidth={3} opacity={1 - ring} />}
                  <circle cx={px} cy={py} r={look.id === 'global' ? 8 : 12} fill={look.accent} stroke={C.navy} strokeWidth={3} />
                  {lbl && <text x={px + (right ? 22 : -22)} y={py + 9} textAnchor={right ? 'start' : 'end'} fill={look.ink} fontFamily={look.body} fontWeight={800}
                    fontSize={26} letterSpacing={2} stroke={C.navyDeep} strokeWidth={6} paintOrder="stroke">{lbl}</text>}
                </g>
              );
            })}
          </svg>
        </div>
      </div>
    </Pos>
  );
};

/**
 * CountryHop — arc between two places with a travelling dot, end labels and the great-circle distance.
 * @param from/to city name or [lon,lat] · @param fromLabel/toLabel · @param view (auto-fits both points) · @param showKm (true)
 * @example <CountryHop from="MELBOURNE" to="MADRID" fromLabel="NBL" toLabel="ACB"/>
 */
export type CountryHopProps = Base & {from: string | LonLat; to: string | LonLat; fromLabel?: string; toLabel?: string; view?: [number, number, number, number]; showKm?: boolean; width?: number};
export const CountryHop: React.FC<CountryHopProps> = ({from, to, fromLabel, toLabel, view, showKm = true, width = 940, at = 0, x, y = 560, scale, style}) => {
  const {look, P} = useClock(at);
  const A = ll(from), B = ll(to);
  const box: [number, number, number, number] = view ?? (() => {
    const lo = Math.min(A[0], B[0]) - 25, hi = Math.max(A[0], B[0]) + 25;
    const la = Math.min(A[1], B[1]) - 18, ha = Math.max(A[1], B[1]) + 18;
    // keep a pleasant aspect (≈ 2:1 max)
    const wDeg = hi - lo, hDeg = Math.max(ha - la, wDeg / 2.2);
    const mid = (la + ha) / 2;
    return [lo, Math.max(-58, mid - hDeg / 2), hi, Math.min(84, mid + hDeg / 2)];
  })();
  const pr = projector(box, width);
  const a = pr.p(A), b = pr.p(B);
  const lift = Math.min(260, Math.hypot(b[0] - a[0], b[1] - a[1]) * 0.35);
  const c: [number, number] = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - lift];
  const k = P(0.35, 1.2);
  const N = 60;
  const pts = Array.from({length: N + 1}).map((_, i) => {
    const u = (i / N) * k, w = 1 - u;
    return [w * w * a[0] + 2 * w * u * c[0] + u * u * b[0], w * w * a[1] + 2 * w * u * c[1] + u * u * b[1]] as [number, number];
  });
  const head = pts[pts.length - 1];
  const km = Math.round(haversineKm(A, B) / 10) * 10;
  const lbl = (p: [number, number], txt: string | undefined, sub: string, op: number) => txt || sub ? (
    <g opacity={op}>
      <text x={p[0]} y={p[1] + 52} textAnchor="middle" fill={look.ink} fontFamily={look.display} fontSize={40} stroke={C.navyDeep} strokeWidth={6} paintOrder="stroke">{txt ?? sub}</text>
      {txt && <text x={p[0]} y={p[1] + 82} textAnchor="middle" fill={look.muted} fontFamily={look.body} fontWeight={700} fontSize={20} letterSpacing={2} stroke={C.navyDeep} strokeWidth={5} paintOrder="stroke">{sub}</text>}
    </g>
  ) : null;
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{width}}>
        <div style={{position: 'relative', width, height: pr.height}}>
          <DotMap view={box} width={width} />
          <svg width={width} height={pr.height} style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
            <path d={pts.map((p, i) => `${i ? 'L' : 'M'} ${p[0]} ${p[1]}`).join(' ')} fill="none" stroke={look.accent} strokeWidth={look.id === 'global' ? 3 : 6}
              strokeDasharray={look.id === 'global' ? '8 8' : undefined} strokeLinecap="round" />
            <circle cx={a[0]} cy={a[1]} r={12} fill={C.white} opacity={P(0, 0.3)} />
            <circle cx={b[0]} cy={b[1]} r={14} fill={look.accent} opacity={k > 0.98 ? 1 : 0.25} />
            {k > 0.01 && k < 0.995 && <circle cx={head[0]} cy={head[1]} r={11} fill={look.accent} stroke={C.white} strokeWidth={3} />}
            {lbl(a, fromLabel, typeof from === 'string' ? from : '', P(0.1, 0.3))}
            {lbl(b, toLabel, typeof to === 'string' ? to : '', P(1.3, 0.3))}
          </svg>
        </div>
        {showKm && <div style={{textAlign: 'center', marginTop: 34, opacity: P(1.4, 0.3)}}><Display size={84} color={look.accent}>{km.toLocaleString('en-US')} KM</Display><Label size={22}>GREAT-CIRCLE DISTANCE</Label></div>}
      </div>
    </Pos>
  );
};

/**
 * CompetitionLocator — competition chip + region map with its region highlighted in the competition accent and venue pings.
 * @param competition CompetitionId · @param view preset (auto from competition) · @param venues city names · @example <CompetitionLocator competition="NBL" venues={['MELBOURNE','SYDNEY','PERTH']}/>
 */
export type CompetitionLocatorProps = Base & {competition: CompetitionId; view?: keyof typeof VIEWS; venues?: string[]; width?: number};
const COMP_VIEW: Record<CompetitionId, keyof typeof VIEWS> = {NBA: 'USA', WNBA: 'USA', NCAA: 'USA', EUROLEAGUE: 'EUROPE', ACB: 'EUROPE', FIBA: 'WORLD', NBL: 'AUSTRALIA', OTHER: 'WORLD'};
const COMP_HL: Record<CompetitionId, [number, number, number, number]> = {
  NBA: [-125, 24, -66, 50], WNBA: [-125, 24, -66, 50], NCAA: [-125, 24, -66, 50], EUROLEAGUE: [-10, 30, 45, 60], ACB: [-10, 35.5, 4, 44],
  FIBA: [-180, -60, 180, 85], NBL: [112, -44, 156, -10], OTHER: [-180, -60, 180, 85],
};
export const CompetitionLocator: React.FC<CompetitionLocatorProps> = ({competition, view, venues = [], width = 940, at = 0, x, y = 500, scale, style}) => {
  const {look, P, t, s} = useClock(at);
  const cm = comp(competition);
  const box = VIEWS[view ?? COMP_VIEW[competition]];
  const pr = projector(box, width);
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{width}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 20, marginBottom: 26, opacity: P(0, 0.3)}}>
          <div style={{padding: '8px 20px', background: cm.accent, transform: look.skew ? `skewX(${look.skew}deg)` : undefined, borderRadius: look.id === 'premium' ? 6 : 0}}>
            <Display size={52} color={C.navy} noSkew>{cm.label}</Display>
          </div>
          <Label size={26} color={look.ink}>{cm.region}</Label>
        </div>
        <div style={{position: 'relative', width, height: pr.height}}>
          <DotMap view={box} width={width} highlight={COMP_HL[competition]} hl={cm.accent} reveal={P(0.1, 0.7, (z) => z) * 1.05} />
          <svg width={width} height={pr.height} style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
            {venues.map((v, i) => {
              const [px, py] = pr.p(ll(v));
              const st = at + (0.7 + i * 0.18) / s;
              const k = Math.max(0, Math.min(1, (t - st) * 5));
              return (
                <g key={i} opacity={k}>
                  <circle cx={px} cy={py} r={11} fill={look.accent} stroke={C.navy} strokeWidth={3} />
                  <text x={px} y={py - 22} textAnchor="middle" fill={look.ink} fontFamily={look.body} fontWeight={800} fontSize={22} letterSpacing={1.5}
                    stroke={C.navyDeep} strokeWidth={5} paintOrder="stroke">{v}</text>
                </g>
              );
            })}
          </svg>
        </div>
      </div>
    </Pos>
  );
};
