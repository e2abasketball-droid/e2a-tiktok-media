import React, {useMemo} from 'react';
import {AbsoluteFill, interpolate, Easing, useCurrentFrame, staticFile} from 'remotion';
import {geoNaturalEarth1, geoPath, geoGraticule10, geoInterpolate} from 'd3-geo';
import {feature} from 'topojson-client';
import world from 'world-atlas/countries-50m.json';

// E2A reusable world-map sequence: "THE WORLD IS OUR NEXT COURT".
// Geography: Natural Earth 1:50m (public domain) via world-atlas. Origin is a real city marker inside its country;
// destinations are PROSPECTIVE only ("TO BE UNLOCKED"), never shown as visited or partnered.
export type MapDestination = {id: string; name: string; lonlat: [number, number]; label?: string};
export type MapProps = {
  durationInFrames: number;
  origin: {city: string; country: string; countryId: string; lonlat: [number, number]};
  destinations: MapDestination[];
  title: [string, string]; // white part, gold part
  sub: string;
  routesNote?: string;
};
const NAVY = '#0B1C3D', GOLD = '#C9A24D';
const W = 1000, H = 520;
const ease = Easing.bezier(0.45, 0, 0.2, 1);
const out = Easing.bezier(0.16, 1, 0.3, 1);
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const geo: any = feature(world as any, (world as any).objects.countries);
const base = geoNaturalEarth1().fitExtent([[10, 10], [W - 10, H - 10]], {type: 'Sphere'} as any);
const S0 = base.scale(), T0 = base.translate();
const GRATG = geoGraticule10();
const PW = 3400, PH = 3400; // plane (bigger than the screen so tilted edges never show)

export const WorldMap: React.FC<MapProps> = (p) => {
  const f = useCurrentFrame();
  const D = p.durationInFrames;
  const ob = base(p.origin.lonlat) as [number, number];
  // camera keyframes (fractions of the sequence so the template stretches to any length)
  const k1 = D * 0.27, k2 = D * 0.54;
  const zA = interpolate(f, [0, k1], [11, 8], {...clamp, easing: Easing.out(Easing.quad)});
  const pull = interpolate(f, [k1, k2], [0, 1], {...clamp, easing: ease});
  const zEnd = interpolate(f, [k2, D], [0.98, 1.1], clamp);
  const z = f < k2 ? Math.exp(Math.log(zA) * (1 - pull) + Math.log(0.98) * pull) : zEnd;
  const cx = ob[0] + (W * 0.5 - ob[0]) * pull, cy = ob[1] + (H * 0.47 - ob[1]) * pull; // camera centre in base px
  const tilt = interpolate(pull, [0, 1], [16, 26]);
  const SX = 540, SY = 960;
  // projection for this frame: base point (cx,cy) lands on the plane centre, scaled by z
  const Tx = PW / 2 - z * (cx - T0[0]), Ty = PH / 2 - z * (cy - T0[1]);
  const projection = geoNaturalEarth1().scale(S0 * z).translate([Tx, Ty]).clipExtent([[0, 0], [PW, PH]]);
  const path = useMemo(() => geoPath(projection), [z, Tx, Ty]);
  const COUNTRIES: {id: string; d: string}[] = useMemo(() => geo.features.map((g: any) => ({id: String(g.id), d: path(g) || ''})), [path]);
  const GRAT = path(GRATG) || '';
  const SPHERE = path({type: 'Sphere'} as any) || '';
  const o = projection(p.origin.lonlat) as [number, number];
  const pins = p.destinations.map((d, i) => ({...d, xy: projection(d.lonlat) as [number, number], t0: k2 - D * 0.08 + i * D * 0.065}));
  const titleIn = interpolate(f, [k1 + 4, k1 + 16], [0, 1], {...clamp, easing: out});
  const subIn = interpolate(f, [D * 0.76, D * 0.86], [0, 1], {...clamp, easing: out});
  const originLabel = interpolate(f, [4, 14, k1 + 6, k1 + 14], [0, 1, 1, 0], clamp);
  const spainDraw = interpolate(f, [0, 18], [0, 1], {...clamp, easing: out});
  const sw = 1; // strokes already in screen px
  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 52%, #163063 0%, ${NAVY} 55%, #050d1f 100%)`, overflow: 'hidden'}}>
      <style>{`@font-face{font-family:'Anton';src:url('${staticFile('anton.woff2')}') format('woff2');}
      @font-face{font-family:'InterV';src:url('${staticFile('inter.woff2')}') format('woff2');font-weight:100 900;}`}</style>
      <svg width={1080} height={1920} style={{position: 'absolute', opacity: 0.18, mixBlendMode: 'overlay'}}>
        <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={f % 7} /></filter>
        <rect width={1080} height={1920} filter="url(#grain)" />
      </svg>
      <div style={{position: 'absolute', inset: 0, perspective: 1500, perspectiveOrigin: `${SX}px ${SY - 200}px`}}>
        <div style={{position: 'absolute', left: SX - PW / 2, top: SY - PH / 2, width: PW, height: PH, transformOrigin: '50% 50%',
          transform: `rotateX(${tilt}deg)`}}>
          <svg width={PW} height={PH}>
            <defs>
              <radialGradient id="glow"><stop offset="0%" stopColor={GOLD} stopOpacity={0.9} /><stop offset="100%" stopColor={GOLD} stopOpacity={0} /></radialGradient>
            </defs>
            <path d={SPHERE} fill="rgba(40,80,160,0.10)" stroke="rgba(201,162,77,0.35)" strokeWidth={1.2} />
            <path d={GRAT} fill="none" stroke="rgba(201,162,77,0.08)" strokeWidth={0.5 * sw} />
            {COUNTRIES.map((c) => {
              const pin = pins.find((q) => q.id === c.id);
              const a = pin ? interpolate(f, [pin.t0, pin.t0 + 8], [0, 1], clamp) : 0;
              const isO = c.id === p.origin.countryId;
              return <path key={c.id} d={c.d}
                fill={isO ? mix('#1b3a78', GOLD, 0.62 * spainDraw) : a > 0 ? mix('#1b3a78', GOLD, 0.4 * a) : '#1b3a78'}
                stroke={isO ? GOLD : a > 0 ? `rgba(201,162,77,${0.35 + 0.4 * a})` : 'rgba(255,255,255,0.32)'}
                strokeWidth={(isO ? 1.6 : a > 0 ? 1.1 : 0.45) * sw}
                strokeDasharray={a > 0 && a < 1 ? `${4 * sw} ${3 * sw}` : undefined} />;
            })}
            {/* prospective routes: dashed, drawn progressively, labelled PROSPECTIVE in the header */}
            {pins.map((q, i) => {
              const a = interpolate(f, [q.t0 - 6, q.t0 + 8], [0, 1], {...clamp, easing: out});
              if (a <= 0) return null;
              const ip = geoInterpolate(p.origin.lonlat, q.lonlat);
              const pts = Array.from({length: 40}, (_, j) => projection(ip((j / 39) * a)) as [number, number]);
              const d = 'M' + pts.map((pt) => pt.join(',')).join('L');
              return <path key={i} d={d} fill="none" stroke="rgba(201,162,77,0.55)" strokeWidth={1.1 * sw} strokeDasharray={`${3 * sw} ${3 * sw}`} />;
            })}
            {/* origin marker */}
            {(() => {
              const pulse = (f % 24) / 24;
              return <g>
                <circle cx={o[0]} cy={o[1]} r={(10 + 26 * pulse) * sw} fill="none" stroke={GOLD} strokeWidth={1.4 * sw} opacity={1 - pulse} />
                <circle cx={o[0]} cy={o[1]} r={9 * sw} fill="url(#glow)" />
                <circle cx={o[0]} cy={o[1]} r={3.2 * sw} fill={GOLD} stroke="#fff" strokeWidth={0.8 * sw} />
              </g>;
            })()}
            {pins.map((q, i) => {
              const a = interpolate(f, [q.t0, q.t0 + 7], [0, 1], {...clamp, easing: out});
              if (a <= 0) return null;
              const pulse = ((f - q.t0) % 30) / 30;
              return <g key={i} transform={`translate(${q.xy[0]},${q.xy[1]}) scale(${sw * (0.6 + 0.4 * a)})`} opacity={a}>
                <circle r={6 + 14 * pulse} fill="none" stroke={GOLD} strokeWidth={1} opacity={0.6 * (1 - pulse)} />
                <circle r={5} fill={NAVY} stroke={GOLD} strokeWidth={1.4} />
                {/* lock glyph */}
                <rect x={-2.4} y={-1} width={4.8} height={3.8} rx={0.6} fill={GOLD} />
                <path d="M-1.5,-1 v-1.3 a1.5,1.5 0 0 1 3,0 v1.3" fill="none" stroke={GOLD} strokeWidth={0.9} />
              </g>;
            })}
          </svg>
        </div>
      </div>
      {/* screen-space labels (projected through the same camera so they stay attached but stay upright and sharp) */}
      {[{xy: o, l1: p.origin.city, l2: p.origin.country, a: originLabel, gold: true}, ...pins.filter((q) => q.label).map((q) => ({
        xy: q.xy, l1: q.label as string, l2: q.name, a: interpolate(f, [q.t0 + 2, q.t0 + 9, q.t0 + 30, q.t0 + 36], [0, 1, 1, 0], clamp), gold: false}))].map((L, i) => {
        if (L.a <= 0) return null;
        const s = project3d(L.xy, PW / 2, PH / 2, 1, tilt, SX, SY);
        return <div key={i} style={{position: 'absolute', left: s[0] + 16, top: s[1] - 44, opacity: L.a, transform: `translateY(${(1 - L.a) * 10}px)`}}>
          <div style={{fontFamily: 'Anton', fontSize: L.gold ? 46 : 30, color: L.gold ? '#fff' : GOLD, letterSpacing: 2, lineHeight: 1, textShadow: '0 2px 10px rgba(0,0,0,.6)'}}>{L.l1}</div>
          <div style={{fontFamily: 'InterV', fontWeight: 700, fontSize: L.gold ? 24 : 20, color: L.gold ? GOLD : 'rgba(255,255,255,.75)', letterSpacing: 4, marginTop: 6}}>{L.l2}</div>
        </div>;
      })}
      <div style={{position: 'absolute', top: 330, width: '100%', textAlign: 'center', opacity: titleIn, transform: `translateY(${(1 - titleIn) * 30}px)`}}>
        <div style={{fontFamily: 'InterV', fontWeight: 800, fontSize: 28, letterSpacing: 12, color: GOLD}}>E2A INSIDE BASKETBALL</div>
        <div style={{fontFamily: 'Anton', fontSize: 104, lineHeight: 1.04, color: '#fff', marginTop: 14}}>{p.title[0]}<br /><span style={{color: GOLD}}>{p.title[1]}</span></div>
      </div>
      <div style={{position: 'absolute', top: 1340, width: '100%', textAlign: 'center', opacity: subIn, transform: `translateY(${(1 - subIn) * 20}px)`}}>
        <div style={{display: 'inline-block', fontFamily: 'Anton', fontSize: 64, color: '#fff', letterSpacing: 2, padding: '10px 28px', borderTop: `3px solid ${GOLD}`, borderBottom: `3px solid ${GOLD}`}}>{p.sub}</div>
        {p.routesNote ? <div style={{fontFamily: 'InterV', fontWeight: 600, fontSize: 20, letterSpacing: 4, color: 'rgba(255,255,255,.6)', marginTop: 16}}>{p.routesNote}</div> : null}
      </div>
    </AbsoluteFill>
  );
};

// replicate CSS perspective(1500) rotateX(tilt) scale(z) around (cx,cy) placed at (SX,SY), perspective origin (SX, SY-200)
function project3d(pt: [number, number], cx: number, cy: number, z: number, tilt: number, SX: number, SY: number): [number, number] {
  const x = (pt[0] - cx) * z, y = (pt[1] - cy) * z; const t = (tilt * Math.PI) / 180;
  const y3 = y * Math.cos(t), z3 = y * Math.sin(t); // rotateX tilts the far side away
  const P = 1500, px = SX, py = SY - 200;
  const X = SX + x, Y = SY + y3; const k = P / (P + z3);
  return [px + (X - px) * k, py + (Y - py) * k];
}

function mix(a: string, b: string, t: number) {
  const h = (c: string) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
  const A = h(a), B = h(b);
  return `rgb(${A.map((v, i) => Math.round(v + (B[i] - v) * t)).join(',')})`;
}
