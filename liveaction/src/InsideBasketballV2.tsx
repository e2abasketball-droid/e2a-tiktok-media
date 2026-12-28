import React, {useMemo} from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame, interpolate, Easing} from 'remotion';
import {geoNaturalEarth1, geoPath, geoInterpolate} from 'd3-geo';
import {feature} from 'topojson-client';
import world from 'world-atlas/countries-110m.json';
import {WorldMap, MapProps} from './WorldMap';

// E2A Inside Basketball V2 — beat-cut live-action reel. All times in seconds on the master timeline (music starts at 0).
// Picture segments are graded files (EDL -> ffmpeg); graphics, Barcelona insert, map and end card are built here.
export type SegV2 = {id: string; file?: string; from: number; to: number};
export type CapV2 = {from: number; to: number; text: string; gold?: string[]; top?: number; hideAfter?: number};
export type TimelineV2 = {
  durationSec: number;
  segments: SegV2[];
  beats: number[]; // cut punches
  logo: {at: number; out: number};
  barcelona: {from: number; to: number; photo: string; city: string; country: string; credit: string};
  captions: CapV2[];
  title: {from: number; to: number; kicker: string; line1: string; line2: string};
  bigWords: {from: number; to: number; small: string; big: string}[];
  map: {from: number; props: MapProps};
  invite: {from: number; to: number; l1: string; l2: string};
  endCard: {from: number; l1: string; l2: string; handle: string; ask: string};
  flashes: number[];
};
const NAVY = '#0B1C3D', GOLD = '#C9A24D', WHITE = '#FFFFFF';
const ease = Easing.bezier(0.16, 1, 0.3, 1);
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const shadow = '0 4px 18px rgba(0,0,0,0.55), 0 2px 4px rgba(0,0,0,0.6)';
const F = (s: number) => Math.round(s * 30);

const Fonts: React.FC = () => (
  <style>{`
  @font-face{font-family:'Anton';src:url('${staticFile('anton.woff2')}') format('woff2');}
  @font-face{font-family:'InterV';src:url('${staticFile('inter.woff2')}') format('woff2');font-weight:100 900;}
  `}</style>
);

const Picture: React.FC<{tl: TimelineV2}> = ({tl}) => {
  const f = useCurrentFrame();
  return (
    <>
      {tl.segments.filter((s) => s.file).map((s) => {
        const a = F(s.from), d = F(s.to) - a;
        const l = f - a;
        const sc = l >= 0 && l < 8 && a > 0 ? interpolate(l, [0, 7], [1.06, 1], {...clamp, easing: ease}) : 1;
        return (
          <Sequence key={s.id} from={a} durationInFrames={d}>
            <AbsoluteFill style={{transform: `scale(${sc})`}}>
              <OffthreadVideo src={staticFile(s.file as string)} muted style={{width: 1080, height: 1920}} />
            </AbsoluteFill>
          </Sequence>
        );
      })}
    </>
  );
};

const Flash: React.FC<{at: number; strength?: number}> = ({at, strength = 0.45}) => {
  const f = useCurrentFrame(); const a = F(at); if (f < a || f >= a + 8) return null;
  return <AbsoluteFill style={{background: WHITE, opacity: interpolate(f - a, [0, 1, 7], [strength, strength, 0], clamp)}} />;
};

// Official logo pops in exactly on the spoken "E2A", top of frame (sky), never over the presenters' faces.
const LogoReveal: React.FC<{tl: TimelineV2}> = ({tl}) => {
  const f = useCurrentFrame(); const a = F(tl.logo.at), b = F(tl.logo.out); if (f < a - 1 || f > b) return null;
  const l = f - a;
  const p = interpolate(l, [0, 7], [0, 1], {...clamp, easing: Easing.bezier(0.34, 1.56, 0.64, 1)});
  const ring = interpolate(l, [0, 14], [0, 1], {...clamp, easing: ease});
  const out = interpolate(f, [b - 5, b], [1, 0], clamp);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 120, display: 'flex', justifyContent: 'center', opacity: out}}>
      <div style={{position: 'relative', width: 420, height: 420, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        <div style={{position: 'absolute', width: 420 * (0.6 + 0.6 * ring), height: 420 * (0.6 + 0.6 * ring), borderRadius: '50%',
          border: `5px solid ${GOLD}`, opacity: (1 - ring) * 0.9, boxShadow: `0 0 40px ${GOLD}`}} />
        <Img src={staticFile('e2a_logo_2026_color.png')} style={{width: 380, opacity: Math.min(1, p * 1.5), transform: `scale(${0.5 + 0.5 * p})`,
          filter: 'drop-shadow(0 8px 24px rgba(0,0,0,0.55))'}} />
      </div>
    </div>
  );
};

// Genuine Barcelona photograph (CC BY-SA 4.0) with a slow push + pan; the presenter's voice stays continuous under it.
const BarcelonaInsert: React.FC<{tl: TimelineV2}> = ({tl}) => {
  const f = useCurrentFrame(); const B = tl.barcelona; const a = F(B.from), b = F(B.to); if (f < a || f >= b) return null;
  const l = f - a, D = b - a;
  const wipeIn = interpolate(l, [0, 6], [100, 0], {...clamp, easing: ease});
  const wipeOut = interpolate(f, [b - 5, b], [0, 100], {...clamp, easing: Easing.in(Easing.cubic)});
  const k = interpolate(l, [0, D], [0, 1]);
  const scale = 1.16 - 0.1 * k, ty = -40 + 60 * k;
  const txt = interpolate(l, [3, 13], [0, 1], {...clamp, easing: ease});
  return (
    <AbsoluteFill style={{clipPath: `inset(${wipeOut}% 0 0 ${wipeIn}%)`, background: NAVY}}>
      <AbsoluteFill style={{transform: `translateY(${ty}px) scale(${scale})`}}>
        <Img src={staticFile(B.photo)} style={{width: 1080, height: 1920, objectFit: 'cover'}} />
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(5,12,28,0) 45%, rgba(5,12,28,0.72) 100%)'}} />
      <div style={{position: 'absolute', left: 80, bottom: 380}}>
        <div style={{width: interpolate(txt, [0, 1], [0, 140]), height: 7, background: GOLD, marginBottom: 16}} />
        <div style={{overflow: 'hidden'}}>
          <div style={{fontFamily: 'Anton', fontSize: 150, color: WHITE, letterSpacing: 4, lineHeight: 1, textShadow: shadow,
            transform: `translateY(${(1 - txt) * 105}%)`}}>{B.city}</div>
        </div>
        <div style={{fontFamily: 'InterV', fontWeight: 850, fontSize: 44, color: GOLD, letterSpacing: 16, marginTop: 14, opacity: txt}}>{B.country}</div>
      </div>
      <div style={{position: 'absolute', left: 80, bottom: 120, fontFamily: 'InterV', fontWeight: 600, fontSize: 19, color: 'rgba(255,255,255,0.75)', letterSpacing: 1}}>{B.credit}</div>
    </AbsoluteFill>
  );
};

const Captions: React.FC<{tl: TimelineV2}> = ({tl}) => {
  const f = useCurrentFrame(); const t = f / 30;
  const c = tl.captions.find((c) => t >= c.from - 0.05 && t <= (c.hideAfter ?? c.to + 0.3)); if (!c) return null;
  const words = c.text.split(' ');
  const total = words.reduce((n, w) => n + w.length + 1, 0); let acc = 0;
  const end = c.hideAfter ?? c.to + 0.3; const out = interpolate(t, [end - 0.12, end], [1, 0], clamp);
  return (
    <div style={{position: 'absolute', left: 90, right: 110, top: c.top ?? 1200, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '6px 16px', opacity: out}}>
      {words.map((w, i) => {
        const ws = c.from + (acc / total) * (c.to - c.from); acc += w.length + 1;
        const p = interpolate(t, [ws - 0.04, ws + 0.08], [0, 1], {...clamp, easing: ease});
        const gold = (c.gold || []).includes(w.replace(/[.,?!]/g, ''));
        return <span key={i} style={{fontFamily: 'InterV', fontWeight: 850, fontSize: 58, lineHeight: 1.12, textTransform: 'uppercase',
          color: gold ? GOLD : WHITE, opacity: 0.35 + 0.65 * p, transform: `scale(${0.94 + 0.06 * p})`, display: 'inline-block', textShadow: shadow, letterSpacing: -0.5}}>{w}</span>;
      })}
    </div>
  );
};

const SeriesTitle: React.FC<{tl: TimelineV2}> = ({tl}) => {
  const f = useCurrentFrame(); const T = tl.title; const a = F(T.from), b = F(T.to); if (f < a || f >= b) return null;
  const l = f - a; const p = (d: number, len = 10) => interpolate(l, [d, d + len], [0, 1], {...clamp, easing: ease});
  const out = interpolate(f, [b - 6, b], [1, 0], clamp);
  return (
    <AbsoluteFill style={{opacity: out}}>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,28,61,0.82) 0%, rgba(11,28,61,0.55) 30%, rgba(11,28,61,0) 52%)', opacity: p(0, 6)}} />
      <div style={{position: 'absolute', top: 230, width: '100%', textAlign: 'center'}}>
        <Img src={staticFile('e2a_logo_2026_color.png')} style={{width: 200, opacity: p(0, 8), transform: `scale(${0.7 + 0.3 * p(0, 8)})`}} />
        <div style={{overflow: 'hidden', marginTop: 6}}>
          <div style={{fontFamily: 'Anton', fontSize: 200, lineHeight: 1.02, color: WHITE, letterSpacing: 8, textShadow: shadow, transform: `translateY(${(1 - p(3, 12)) * 105}%)`}}>{T.line1}</div>
        </div>
        <div style={{height: 7, background: GOLD, width: interpolate(p(8, 12), [0, 1], [0, 700]), margin: '6px auto 12px'}} />
        <div style={{overflow: 'hidden'}}>
          <div style={{fontFamily: 'Anton', fontSize: 104, lineHeight: 1.05, color: GOLD, letterSpacing: 8, textShadow: shadow, transform: `translateY(${(1 - p(10, 12)) * 105}%)`}}>{T.line2}</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

const BigWords: React.FC<{tl: TimelineV2}> = ({tl}) => {
  const f = useCurrentFrame(); const t = f / 30;
  const w = tl.bigWords.find((w) => t >= w.from && t < w.to); if (!w) return null;
  const l = (t - w.from) * 30; const p = interpolate(l, [0, 6], [0, 1], {...clamp, easing: ease});
  const out = interpolate(t, [w.to - 0.12, w.to], [1, 0], clamp);
  return (
    <div style={{position: 'absolute', top: 250, width: '100%', textAlign: 'center', opacity: p * out, transform: `scale(${1.18 - 0.18 * p})`}}>
      <div style={{fontFamily: 'InterV', fontWeight: 850, fontSize: 44, letterSpacing: 16, color: GOLD, textShadow: shadow}}>{w.small}</div>
      <div style={{fontFamily: 'Anton', fontSize: 190, lineHeight: 1, color: WHITE, letterSpacing: 4, textShadow: shadow}}>{w.big}</div>
    </div>
  );
};

const MapSeq: React.FC<{tl: TimelineV2}> = ({tl}) => {
  const f = useCurrentFrame(); const a = F(tl.map.from), D = tl.map.props.durationInFrames;
  if (f < a || f >= a + D) return null;
  const l = f - a;
  const inP = interpolate(l, [0, 6], [0, 1], {...clamp, easing: ease});
  const out = interpolate(l, [D - 4, D], [1, 0], clamp);
  return (
    <AbsoluteFill style={{opacity: Math.min(inP, out), transform: `scale(${1.15 - 0.15 * inP})`}}>
      <Sequence from={a} durationInFrames={D} layout="none">
        <WorldMap {...tl.map.props} />
      </Sequence>
    </AbsoluteFill>
  );
};

const Invite: React.FC<{tl: TimelineV2}> = ({tl}) => {
  const f = useCurrentFrame(); const I = tl.invite; const a = F(I.from), b = F(I.to); if (f < a || f >= b) return null;
  const l = f - a; const p = (d: number) => interpolate(l, [d, d + 10], [0, 1], {...clamp, easing: ease});
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,28,61,0.78) 0%, rgba(11,28,61,0.35) 34%, rgba(11,28,61,0) 55%)', opacity: p(0)}} />
      <div style={{position: 'absolute', top: 300, width: '100%', textAlign: 'center'}}>
        <div style={{overflow: 'hidden'}}><div style={{fontFamily: 'Anton', fontSize: 170, lineHeight: 1.04, color: WHITE, letterSpacing: 4, textShadow: shadow, transform: `translateY(${(1 - p(1)) * 105}%)`}}>{I.l1}</div></div>
        <div style={{overflow: 'hidden'}}><div style={{fontFamily: 'Anton', fontSize: 132, lineHeight: 1.06, color: GOLD, letterSpacing: 4, textShadow: shadow, transform: `translateY(${(1 - p(6)) * 105}%)`}}>{I.l2}</div></div>
      </div>
    </AbsoluteFill>
  );
};

// End card with a world-map motif: Barcelona origin + dashed prospective arcs (no visited/partner claims).
const geo110: any = feature(world as any, (world as any).objects.countries);
const EndCard: React.FC<{tl: TimelineV2}> = ({tl}) => {
  const f = useCurrentFrame(); const E = tl.endCard; const a = F(E.from);
  const proj = useMemo(() => geoNaturalEarth1().fitExtent([[-160, 1080], [1240, 1820]], {type: 'Sphere'} as any), []);
  const path = useMemo(() => geoPath(proj), [proj]);
  const countries = useMemo(() => geo110.features.map((g: any) => path(g) || ''), [path]);
  if (f < a) return null;
  const l = f - a; const p = (d: number, len = 9) => interpolate(l, [d, d + len], [0, 1], {...clamp, easing: ease});
  const bcn: [number, number] = [2.17, 41.39];
  const dests: [number, number][] = tl.map.props.destinations.map((d) => d.lonlat);
  const o = proj(bcn) as [number, number];
  const pulse = (l % 24) / 24;
  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 40%, #163063 0%, ${NAVY} 60%, #050d1f 100%)`, opacity: p(0, 5)}}>
      <svg width={1080} height={1920} style={{position: 'absolute', opacity: 0.55}}>
        {countries.map((d: string, i: number) => <path key={i} d={d} fill="#1b3a78" stroke="rgba(255,255,255,0.18)" strokeWidth={0.6} />)}
        {dests.map((q, i) => {
          const k = interpolate(l, [4 + i * 2, 20 + i * 2], [0, 1], {...clamp, easing: ease}); if (k <= 0) return null;
          const ip = geoInterpolate(bcn, q);
          const pts = Array.from({length: 30}, (_, j) => proj(ip((j / 29) * k)) as [number, number]);
          return <path key={i} d={'M' + pts.map((t) => t.join(',')).join('L')} fill="none" stroke={GOLD} strokeWidth={1.6} strokeDasharray="4 4" opacity={0.8} />;
        })}
        <circle cx={o[0]} cy={o[1]} r={8 + 22 * pulse} fill="none" stroke={GOLD} strokeWidth={2} opacity={1 - pulse} />
        <circle cx={o[0]} cy={o[1]} r={5} fill={GOLD} stroke="#fff" strokeWidth={1.2} />
      </svg>
      <div style={{position: 'absolute', top: 250, width: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <Img src={staticFile('e2a_logo_2026_color.png')} style={{width: 240, opacity: p(1), transform: `scale(${0.8 + 0.2 * p(1)})`}} />
        <div style={{overflow: 'hidden', marginTop: 30}}><div style={{fontFamily: 'Anton', fontSize: 112, lineHeight: 1.04, color: WHITE, letterSpacing: 3, textAlign: 'center', transform: `translateY(${(1 - p(3)) * 105}%)`}}>{E.l1}</div></div>
        <div style={{overflow: 'hidden'}}><div style={{fontFamily: 'Anton', fontSize: 112, lineHeight: 1.04, color: WHITE, letterSpacing: 3, textAlign: 'center', transform: `translateY(${(1 - p(6)) * 105}%)`}}>{E.l2}</div></div>
        <div style={{marginTop: 40, padding: '18px 40px', border: `4px solid ${GOLD}`, borderRadius: 14, background: 'rgba(201,162,77,0.14)', opacity: p(10), transform: `scale(${0.9 + 0.1 * p(10)})`}}>
          <div style={{fontFamily: 'Anton', fontSize: 84, color: GOLD, letterSpacing: 2}}>{E.handle}</div>
        </div>
        <div style={{fontFamily: 'InterV', fontWeight: 800, fontSize: 36, color: WHITE, letterSpacing: 8, marginTop: 30, opacity: p(16)}}>{E.ask}</div>
      </div>
    </AbsoluteFill>
  );
};

export const InsideBasketballV2: React.FC<{tl: TimelineV2}> = ({tl}) => (
  <AbsoluteFill style={{background: '#000'}}>
    <Fonts />
    <Picture tl={tl} />
    <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.25) 0%, rgba(0,0,0,0) 20%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.42) 80%, rgba(0,0,0,0.15) 100%)'}} />
    <LogoReveal tl={tl} />
    <BarcelonaInsert tl={tl} />
    <SeriesTitle tl={tl} />
    <BigWords tl={tl} />
    <MapSeq tl={tl} />
    <Invite tl={tl} />
    <Captions tl={tl} />
    <EndCard tl={tl} />
    {tl.flashes.map((t) => <Flash key={t} at={t} strength={0.35} />)}
  </AbsoluteFill>
);
