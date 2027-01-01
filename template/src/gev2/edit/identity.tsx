// E2A Graphics Engine V2 · editing layer: identity. What makes a viewer say "E2A" within two seconds, always the same way: the 2026
// logo (never redrawn: the PNG is only uncovered), the gold thread, navy air, and the tactical pulse at the moment of insight.
import React from 'react';
import {Img, staticFile} from 'remotion';
import {LOGO, LOGO_ASPECT} from '../../brand.ts';
import {clamp, DUR, go, INK, LINE, mix, TYPE} from './design';
import type {LayerProps} from './titles';
import {abs, antonWidth, BODY, leave, Rise, Scrim, Thread} from './titles';

/** the logo uncovers itself: gold arcs first (upper from the left, lower from the right), then the letters behind a soft edge, then a gleam.
 *  s = seconds since the start, whole = 1.8 s */
export const LogoReveal: React.FC<{s: number; w: number; whole?: number; style?: React.CSSProperties}> = ({s, w, whole = DUR.logo, style}) => {
  const q = s / whole, h = w / LOGO_ASPECT, arcs = go(q, 0.0, 0.42, 'io'), wipe = go(q, 0.24, 0.42, 'io'), gleam = go(q, 0.56, 0.4, 'io'), src = staticFile(LOGO), cx = 49.5, cy = 50.7;
  const full: React.CSSProperties = {position: 'absolute', inset: 0, width: '100%', height: '100%'}, ring = `radial-gradient(circle at ${cx}% ${cy}%, transparent ${w * 0.366}px, #000 ${w * 0.3675}px)`;
  const arc = (from: number): React.CSSProperties => { const m = `${ring}, conic-gradient(from ${from}deg at ${cx}% ${cy}%, #000 ${arcs * 180}deg, transparent ${arcs * 180 + 3}deg 360deg)`; return {...full, maskImage: m, WebkitMaskImage: m, maskComposite: 'intersect', WebkitMaskComposite: 'source-in'}; };
  const soft = `linear-gradient(100deg, #000 ${wipe * 128 - 14}%, transparent ${wipe * 128}%)`, sheen = `linear-gradient(105deg, transparent ${gleam * 150 - 38}%, ${INK.goldLight} ${gleam * 150 - 20}%, ${INK.gold} ${gleam * 150 - 14}%, transparent ${gleam * 150}%)`;
  return (
    <div style={{position: 'relative', width: w, height: h, transform: `scale(${mix(1.07, 1, go(q, 0, 1))})`, ...style}}>
      <div style={{...full, clipPath: 'polygon(0 0, 100% 0, 100% 32.6%, 0 32.6%)'}}><Img src={src} style={arc(-90)} /></div>
      <div style={{...full, clipPath: 'polygon(0 73.2%, 100% 73.2%, 100% 100%, 0 100%)'}}><Img src={src} style={arc(90)} /></div>
      <Img src={src} style={{...full, maskImage: soft, WebkitMaskImage: soft, opacity: wipe > 0 ? 1 : 0}} />
      <div style={{...full, background: sheen, maskImage: `url(${src})`, WebkitMaskImage: `url(${src})`, maskSize: '100% 100%', WebkitMaskSize: '100% 100%', opacity: gleam > 0 && gleam < 1 ? 0.85 : 0}} />
    </div>
  );
};
/** navy with depth and the ghost of a court: the only full-screen ground of the brand */
export const NavyGround: React.FC<{u: number; W: number; H: number; k?: number}> = ({u, W, H, k = 1}) => (
  <div style={{position: 'absolute', inset: 0, background: `radial-gradient(120% 80% at 50% 42%, #15305F 0%, ${INK.navy} 46%, ${INK.night} 100%)`}}>
    <svg width={W} height={H} style={{position: 'absolute', inset: 0}} fill="none" stroke={INK.gold} strokeOpacity={0.16} strokeWidth={2.5 * u}>
      {[[W / 2, H * 1.02, 675], [W / 2, H * 1.02, 180], [W / 2, H * 0.44, 470], [W / 2, -H * 0.06, 520]].map(([x, y, r], i) => <circle key={i} cx={x} cy={y} r={r * u} strokeDasharray={`${2 * Math.PI * r * u * k} ${2 * Math.PI * r * u}`} transform={`rotate(-90 ${x} ${y})`} />)}
      <path d={`M ${W / 2 - 245 * u} ${H} V ${H - 580 * u * k} H ${W / 2 + 245 * u} V ${H}`} strokeOpacity={0.16 * k} />
    </svg>
  </div>
);
/** LOGO {w?, y?, ground?: true = on navy} : 1.8 s, then it stands */
const Logo: React.FC<LayerProps> = ({a, c}) => {
  const w = (a.w ?? 0.62) * Math.min(c.W, c.H * 0.9), h = w / LOGO_ASPECT;
  return <div style={{position: 'absolute', inset: 0, opacity: c.k}}>{a.ground ? <NavyGround u={c.u} W={c.W} H={c.H} k={go(c.since, 0, 1.4, 'io')} /> : <div style={{position: 'absolute', inset: 0, background: `radial-gradient(74% 46% at 50% ${(a.y ?? 0.42) * 100}%, rgba(5,13,31,.88), rgba(5,13,31,.62) 55%, rgba(5,13,31,.18))`, opacity: go(c.since, 0, 0.5)}} />}
    <LogoReveal s={c.since} w={w} style={{position: 'absolute', left: (c.W - w) / 2, top: (a.y ?? 0.42) * c.H - h / 2}} /></div>;
};
/** CLOSING {line?, sub?, motto?, ground?, w?, y?, pace?} : last card. Navy, logo, gold thread, MORE THAN A GAME. ground: false = over the running picture (a dark hall),
 *  w = width of the logo (share of the frame), y = its middle, pace = seconds are divided by it, cover = seconds the navy needs to rise over the picture, logoAt = second at which the logo starts to draw
 *  itself (default 0.22): before the navy has risen (also negative) it comes up printed on the navy, so there is never an empty frame */
const Closing: React.FC<LayerProps> = ({a, c}) => {
  const over = a.ground === false, w = (a.w ?? 0.60) * Math.min(c.W, c.H * 0.92), h = w / LOGO_ASPECT, wide = c.W > c.H, cy = c.H * (a.y ?? (wide ? 0.36 : 0.40)), motto = String(a.motto ?? 'MORE THAN A GAME'), S = 40 * c.u, y = cy + h / 2 + (wide ? 34 : over ? 40 : 70) * c.u;
  const s = c.since * (a.pace ?? 1), open = go(s, 0, a.cover ?? 0.34, 'io');
  return (
    <div style={{position: 'absolute', inset: 0, opacity: c.left < 0.02 ? 0 : 1}}>
      {over ? <div style={{position: 'absolute', inset: 0, opacity: go(s, 0, 0.5), background: `radial-gradient(82% 40% at 50% ${((cy + 0.06 * c.H) / c.H) * 100}%, rgba(3,8,20,.93), rgba(3,8,20,.74) 52%, rgba(3,8,20,0))`}} /> : <>
        <div style={{position: 'absolute', inset: 0, clipPath: `inset(${(1 - open) * 100}% 0 0 0)`}}><NavyGround u={c.u} W={c.W} H={c.H} k={go(s, 0.2, 1.4, 'io')} /></div>
        <div style={{position: 'absolute', left: 0, right: 0, top: (1 - open) * c.H, height: LINE.bold * c.u, background: INK.goldLight, opacity: 1 - go(s, (a.cover ?? 0.34) - 0.06, 0.12)}} /></>}
      <div style={{position: 'absolute', inset: 0, clipPath: a.logoAt !== undefined && !over ? `inset(${(1 - open) * 100}% 0 0 0)` : undefined}}><LogoReveal s={s - (a.logoAt ?? 0.22)} w={w} style={{position: 'absolute', left: (c.W - w) / 2, top: cy - h / 2, opacity: s < (a.logoAt ?? 0.22) ? 0 : 1}} /></div>
      <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <Thread k={go(s, 0.9, 0.6, 'io')} from="center" w={300 * c.u} h={LINE.hair * c.u} />
        <Rise k={go(s, 1.05, DUR.in)} size={S} font={BODY} weight={700} track={0.24} style={{marginTop: 30 * c.u}}><span style={{marginRight: '-.24em'}}>{motto.toUpperCase()}</span></Rise>
        {a.line ? <Rise k={go(s, 1.2, DUR.in)} size={TYPE.callout * (over ? 1.25 : 1) * c.u} color={INK.goldLight} style={{marginTop: (over ? 26 : 44) * c.u}}>{String(a.line).toUpperCase()}</Rise> : null}
        {a.sub ? <Rise k={go(s, 1.3, DUR.in)} size={TYPE.label * c.u} font={BODY} weight={600} track={0} style={{marginTop: 14 * c.u}}>{a.sub}</Rise> : null}
      </div>
    </div>
  );
};
/** MARK {w?} : small logo in the upper right corner of the safe area */
/** MARK {w?, y?, x?}: the small logo; x (opt-in, ZB-01) = left edge as a share of the width, for pieces that keep the right side free */
const Mark: React.FC<LayerProps> = ({a, c}) => { const w = (a.w ?? 0.13) * c.W; return <Img src={staticFile(LOGO)} style={{position: 'absolute', left: a.x !== undefined ? a.x * c.W : c.safe.x1 - w, top: a.y !== undefined ? a.y * c.H : c.safe.y0, width: w, opacity: 0.95 * go(c.since, 0, 0.4) * c.k, filter: 'drop-shadow(0 2px 8px rgba(3,8,20,.6))'}} />; };
/** GOLDREVEAL : a gold thread crosses navy, splits and opens the picture. First second of a piece */
const GoldReveal: React.FC<LayerProps> = ({a, c}) => {
  const d = a.d ?? 0.95, k = go(c.since, 0, d * 0.38, 'io'), o = go(c.since, d * 0.36, d * 0.64, 'io'), y = (a.y ?? 0.46) * c.H, t = y * (1 - o), b = c.H - (c.H - y) * (1 - o), L = LINE.bold * c.u;
  if (o >= 1) return null;
  const pan = (top: number, h: number, key: string) => <div key={key} style={{position: 'absolute', left: 0, right: 0, top, height: Math.max(0, h), overflow: 'hidden'}}><div style={{position: 'absolute', left: 0, top: -top, width: c.W, height: c.H}}><NavyGround u={c.u} W={c.W} H={c.H} /></div></div>;
  return <>{pan(0, t, 't')}{pan(b, c.H - b, 'b')}
    <div style={{position: 'absolute', left: 0, right: 0, top: t - L / 2, height: L, background: INK.goldLight, transform: `scaleX(${k})`, transformOrigin: 'left', boxShadow: `0 0 ${26 * c.u}px rgba(235,203,131,.55)`}} />
    <div style={{position: 'absolute', left: 0, right: 0, top: b - L / 2, height: L, background: INK.goldLight, transform: `scaleX(${k})`, transformOrigin: 'left', opacity: o > 0 ? 1 : 0}} /></>;
};
/** PULSE {on?: player | 'ball' | point, z?} : the E2A tactical pulse, 0.46 s. One thin gold ring and a breath of navy at the edges. Only at the moment of insight */
const Pulse: React.FC<LayerProps> = ({a, c}) => {
  const q = c.since / DUR.pulse;
  if (q >= 1) return null;
  const p = a.on ? c.shot.px(c.shot.at(a.on, a.z ?? 1.0)) : {x: c.W / 2, y: c.H * 0.45}, e = go(q, 0, 1), v = q < 0.25 ? q / 0.25 : 1 - go(q, 0.25, 0.75, 'io');
  const ring = (d: number, R: number, w: number) => { const g = clamp((q - d) / (1 - d)), x = go(g, 0, 1); return g <= 0 ? null : <circle cx={p.x} cy={p.y} r={mix(34, R, x) * c.u} fill="none" stroke={INK.goldLight} strokeWidth={mix(w, 2.4, x) * c.u} opacity={(1 - g) ** 0.6} />; };
  return (
    <>
      <div style={{position: 'absolute', inset: 0, opacity: v, background: `radial-gradient(circle at ${p.x}px ${p.y}px, rgba(5,13,31,0) ${c.W * 0.20}px, rgba(5,13,31,.30) ${c.W * 0.55}px, rgba(5,13,31,.72) ${c.H * 0.62}px)`}} />
      <svg style={{position: 'absolute', inset: 0, width: '100%', height: '100%', filter: `drop-shadow(0 0 ${9 * c.u}px rgba(235,203,131,.65))`}}>{ring(0, a.r ?? 330, 16)}{ring(0.16, (a.r ?? 330) * 0.72, 8)}</svg>
      {void e}
    </>
  );
};
/** TRACK {on: 'ball' | player, seconds?, z?} : the signature tracking line. The path really travelled, fading to nothing, tied to the floor and the air of the scene */
const Track: React.FC<LayerProps> = ({a, c}) => {
  const s = c.shot, on = a.on ?? 'ball', sec = a.seconds ?? 0.8, N = 34, pts = Array.from({length: N + 1}, (_, i) => { const t = Math.max(0, s.pt - (sec * i) / N); return s.px(s.at(on, a.z ?? 0.04, t)); }), k = go(c.since, 0, 0.25) * c.k, w = (a.w ?? 12) * c.u;
  return (
    <svg style={{position: 'absolute', inset: 0, width: '100%', height: '100%', filter: `drop-shadow(0 0 ${7 * c.u}px rgba(235,203,131,.45))`}}>
      {pts.slice(0, -1).map((p, i) => { const q = pts[i + 1], f = 1 - i / N; return p.visible && q.visible ? <line key={i} x1={p.x} y1={p.y} x2={q.x} y2={q.y} stroke={INK.goldLight} strokeWidth={Math.max(0.6, w * f ** 0.8)} strokeLinecap="round" opacity={k * f ** 0.9} /> : null; })}
      {on === 'ball' ? null : <circle cx={pts[0].x} cy={pts[0].y} r={11 * c.u} fill={INK.goldLight} opacity={k} />}
    </svg>
  );
};
/** DECISION {title?, choice?, event?, lock?} : the frame around the moment of decision. Thin gold corners close in, the world outside gets quiet, then the choice */
const Decision: React.FC<LayerProps> = ({a, c}) => {
  const k = go(c.since, 0, 0.5, 'io'), out = leave(c), lock = a.lock ?? 0.8, q = go(c.since, lock, 0.4), {x0, y0, y1} = c.safe, x1 = c.safe.x1, m = 34 * c.u * (1 - k) - 8 * c.u * q * (1 - go(c.since, lock + 0.12, 0.3)), L = 150 * c.u, e = a.event ? c.shot.event(a.event) : undefined;
  const pick = a.choice ?? (e?.geometry?.taken as string | undefined)?.replace(/\b[OX]\d\b/g, (id) => c.shot.num(id)).replace(/^pass (\d+)$/i, 'pass to $1') ?? '', S = Math.min(TYPE.chapter * 1.35 * c.u, ((x1 - x0) * 0.8) / Math.max(1, antonWidth(pick)));
  const X0 = x0 - m, X1 = x1 + m, Y0 = y0 - m, Y1 = y1 + m, corners = [[X0, Y0, 1, 1], [X1, Y0, -1, 1], [X1, Y1, -1, -1], [X0, Y1, 1, -1]] as const;
  return (
    <>
      <div style={{position: 'absolute', inset: 0, opacity: k * (1 - out), background: `radial-gradient(75% 46% at 50% 52%, rgba(5,13,31,0) 40%, rgba(5,13,31,.62) 100%)`}} />
      <svg style={{position: 'absolute', inset: 0, width: '100%', height: '100%'}} fill="none" stroke={INK.goldLight} strokeWidth={4 * c.u} opacity={1 - out}>
        {corners.map(([x, y, sx, sy], i) => <path key={i} d={`M ${x + sx * L * k} ${y} H ${x} V ${y + sy * L * k}`} />)}
      </svg>
      <div style={abs(c.W / 2, y0 + 26 * c.u, {transform: 'translateX(-50%)', textAlign: 'center'})}><Rise k={go(c.since, 0.18, DUR.in)} out={out} size={TYPE.label * c.u} font={BODY} weight={700} color={INK.goldLight} track={0.2}>{String(a.title ?? 'The read').toUpperCase()}</Rise>
        {pick ? <Rise k={q} out={out} size={S} style={{marginTop: 10 * c.u}}>{pick.toUpperCase()}</Rise> : null}</div>
    </>
  );
};
export const IDENTITY: Record<string, React.FC<LayerProps>> = {logo: Logo, closing: Closing, mark: Mark, goldReveal: GoldReveal, pulse: Pulse, track: Track, decision: Decision};
void Scrim;
