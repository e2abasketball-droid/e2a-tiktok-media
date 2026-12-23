// E2A MG library: DOCUMENTARY pieces (photos, people, history, places, numbers, titles).
// Owner rules: no automatic photo zooms (PhotoEntry allows ONE motivated push, capped at 6 %), photo credits on screen when the
// licence asks for it, legible at phone size, minimal white text, gold accents.
import React from 'react';
import {AbsoluteFill, Img} from 'remotion';
import {MG, SAFE, SHADOW, clamp01, durationOf, inOut, lerp, prog, useT} from './core';

const Pic: React.FC<{src: string; fit?: 'cover' | 'contain'; style?: React.CSSProperties}> = ({src, fit = 'cover', style}) => (
  <Img src={src} style={{width: '100%', height: '100%', objectFit: fit, display: 'block', ...style}} />
);

// ---------------------------------------------------------------------------------------------- 20 photo entry
export type PhotoMask = 'wipe' | 'iris' | 'bars' | 'fade';
export type PhotoPush = {from: number; to: number; scale?: number; focus?: [number, number]};
export type PhotoEntryProps = {src: string; mask?: PhotoMask; enter?: number; push?: PhotoPush; credit?: string; caption?: string; tint?: number; box?: {x: number; y: number; w: number; h: number}; duration?: number};
export const MAX_PUSH = 1.06;
/** <PhotoEntry src={staticFile('x.jpg')} mask="wipe" push={{from:1,to:2.4,scale:1.04}} credit="Photo: ..."/> : photo enters by a mask
 *  (no zoom). At most ONE motivated push, only if `push` is given, scale capped at 1.06. `box` places it as a framed panel. */
export const PhotoEntry: React.FC<PhotoEntryProps> = ({src, mask = 'wipe', enter = 0.5, push, credit, caption, tint = 0.18, box, duration = 2.5}) => {
  const t = useT();
  const a = inOut(t, duration, mask === 'fade' ? enter : 0.05, 0.25);
  const p = prog(t, 0, enter, (x) => 1 - Math.pow(1 - x, 3));
  const clip = mask === 'wipe' ? `inset(0 ${(1 - p) * 100}% 0 0)` : mask === 'iris' ? `circle(${p * 75}% at 50% 45%)` : mask === 'bars' ? `inset(${(1 - p) * 50}% 0 ${(1 - p) * 50}% 0)` : undefined;
  const sc = push ? lerp(1, Math.min(MAX_PUSH, push.scale ?? 1.04), prog(t, push.from, push.to, (x) => x * x * (3 - 2 * x))) : 1;
  const origin = push?.focus ? `${push.focus[0]}% ${push.focus[1]}%` : '50% 45%';
  const frame: React.CSSProperties = box ? {position: 'absolute', left: box.x, top: box.y, width: box.w, height: box.h, overflow: 'hidden', border: `4px solid ${MG.gold}`} : {position: 'absolute', inset: 0, overflow: 'hidden'};
  return (
    <AbsoluteFill style={{opacity: a}}>
      <div style={{...frame, clipPath: clip}}>
        <div style={{position: 'absolute', inset: 0, transform: `scale(${sc})`, transformOrigin: origin}}><Pic src={src} /></div>
        {tint > 0 ? <div style={{position: 'absolute', inset: 0, background: MG.navy, mixBlendMode: 'multiply', opacity: tint}} /> : null}
      </div>
      {caption ? <div style={{position: 'absolute', left: 80, right: 150, top: box ? box.y + box.h + 24 : SAFE.bottom - 260, fontFamily: MG.body, fontWeight: 700, fontSize: 40,
        color: MG.white, textShadow: SHADOW, opacity: prog(t, enter, enter + 0.3)}}>{caption}</div> : null}
      {credit ? <div style={{position: 'absolute', left: 60, bottom: 52, fontFamily: MG.body, fontWeight: 500, fontSize: 20, color: 'rgba(255,255,255,0.75)', textShadow: SHADOW}}>{credit}</div> : null}
    </AbsoluteFill>
  );
};
export const photoEntryDuration = (p: Partial<PhotoEntryProps>, fps = 30) => durationOf(p, 2.5, fps);

// ---------------------------------------------------------------------------------------------- 21 person cut-out frame
export type CutoutFrameProps = {src: string; name?: string; tag?: string; frame?: 'ring' | 'rect'; x?: number; y?: number; h?: number; credit?: string; duration?: number};
/** <CutoutFrame src={staticFile('cut.png')} name="PLAYER NAME" tag="POINT GUARD"/> : transparent cut-out that breaks out of a gold frame
 *  (ring or rectangle) for depth, name plate under it. Rises in, no zoom. */
export const CutoutFrame: React.FC<CutoutFrameProps> = ({src, name, tag, frame = 'ring', x = 540, y = 1000, h = 760, credit, duration = 2.5}) => {
  const t = useT();
  const a = inOut(t, duration, 0.15, 0.25);
  const f = prog(t, 0, 0.45);
  const c = prog(t, 0.15, 0.65);
  const R = h * 0.36;
  const cw = h * 0.62;
  const base = frame === 'ring' ? y + R * 0.75 : y; // frame bottom edge
  const shape = frame === 'ring'
    ? <div style={{position: 'absolute', left: x - R, top: y - R * 1.25, width: R * 2, height: R * 2, borderRadius: '50%', border: `10px solid ${MG.gold}`, background: 'rgba(11,28,61,0.85)', transform: `scale(${lerp(0.7, 1, f)})`, opacity: f}} />
    : <div style={{position: 'absolute', left: x - R, top: y - R * 1.9, width: R * 2, height: R * 1.9, border: `10px solid ${MG.gold}`, background: 'rgba(11,28,61,0.85)', opacity: f, clipPath: `inset(${(1 - f) * 100}% 0 0 0)`}} />;
  return (
    <AbsoluteFill style={{opacity: a}}>
      {shape}
      {/* the cut-out stands on the frame's bottom edge; head and shoulders break out of the top for depth */}
      <div style={{position: 'absolute', left: x - cw / 2, top: base - h + (1 - c) * 60, width: cw, height: h, opacity: c, filter: 'drop-shadow(0 18px 30px rgba(0,0,0,0.5))'}}>
        <Pic src={src} fit="contain" style={{objectPosition: '50% 100%'}} />
      </div>
      {name ? (
        <div style={{position: 'absolute', left: 0, right: 0, top: base + 24, textAlign: 'center', opacity: prog(t, 0.5, 0.8)}}>
          <div style={{fontFamily: MG.display, fontSize: 92, color: MG.white, textShadow: SHADOW, lineHeight: 1.05}}>{name}</div>
          {tag ? <div style={{fontFamily: MG.body, fontWeight: 800, fontSize: 32, letterSpacing: 8, color: MG.gold}}>{tag}</div> : null}
        </div>
      ) : null}
      {credit ? <div style={{position: 'absolute', left: 60, bottom: 52, fontFamily: MG.body, fontSize: 20, color: 'rgba(255,255,255,0.75)'}}>{credit}</div> : null}
    </AbsoluteFill>
  );
};
export const cutoutFrameDuration = (p: Partial<CutoutFrameProps>, fps = 30) => durationOf(p, 2.5, fps);

// ---------------------------------------------------------------------------------------------- 22 historical timeline
export type TimelineItem = {year: string; label: string};
export type HistoricalTimelineProps = {items: TimelineItem[]; title?: string; focus?: number; y?: number; travel?: number; duration?: number};
/** <HistoricalTimeline items={[{year:'1992',label:'...'},...]} focus={2}/> : vertical rail (phone-first) that draws top-down; each year lights
 *  as the gold marker reaches it; `focus` keeps one item highlighted at the end. */
export const HistoricalTimeline: React.FC<HistoricalTimelineProps> = ({items, title, focus, y = 380, travel = 1.6, duration = 2.6}) => {
  const t = useT();
  const a = inOut(t, duration, 0.12, 0.25);
  const n = items.length;
  const gap = Math.min(230, (SAFE.bottom - 120 - y) / Math.max(1, n - 1));
  const k = prog(t, 0.1, 0.1 + travel, (x) => x);
  const pos = k * (n - 1);
  const X = 260;
  return (
    <AbsoluteFill style={{opacity: a}}>
      {title ? <div style={{position: 'absolute', top: y - 150, left: 80, fontFamily: MG.body, fontWeight: 800, fontSize: 34, letterSpacing: 8, color: MG.gold}}>{title}</div> : null}
      <div style={{position: 'absolute', left: X - 3, top: y, width: 6, height: gap * (n - 1), background: 'rgba(255,255,255,0.22)'}} />
      <div style={{position: 'absolute', left: X - 3, top: y, width: 6, height: gap * pos, background: MG.gold}} />
      <div style={{position: 'absolute', left: X - 18, top: y + gap * pos - 18, width: 36, height: 36, borderRadius: 18, background: MG.gold, boxShadow: `0 0 24px ${MG.gold}`}} />
      {items.map((it, i) => {
        const lit = clamp01((pos - i) * 3 + 1);
        const foc = focus === i ? prog(t, 0.2 + travel, 0.5 + travel) : 0;
        return (
          <React.Fragment key={i}>
            <div style={{position: 'absolute', left: 60, width: X - 100, top: y + gap * i - 40, textAlign: 'right', fontFamily: MG.display, fontSize: 64,
              color: foc > 0 ? MG.gold : MG.white, opacity: 0.35 + 0.65 * lit}}>{it.year}</div>
            <div style={{position: 'absolute', left: X + 50, right: 150, top: y + gap * i - 28, fontFamily: MG.body, fontWeight: 700, fontSize: 40, color: MG.white,
              textShadow: SHADOW, opacity: lit * (focus !== undefined && focus !== i ? 1 - 0.5 * prog(t, 0.2 + travel, 0.5 + travel) : 1),
              transform: `translateX(${(1 - lit) * 30}px)`}}>{it.label}</div>
          </React.Fragment>
        );
      })}
    </AbsoluteFill>
  );
};
export const historicalTimelineDuration = (p: Partial<HistoricalTimelineProps>, fps = 30) => durationOf(p, 2.6, fps);

// ---------------------------------------------------------------------------------------------- 23 map pin
export type MapPinItem = {x: number; y: number; label: string; sub?: string};
export type MapPinProps = {pins: MapPinItem[]; map?: React.ReactNode; route?: boolean; stagger?: number; duration?: number};
/** <MapPin pins={[{x:300,y:700,label:'MADRID'},{x:760,y:1200,label:'SYDNEY'}]} route/> : pins drop one by one with a ripple and a label;
 *  `route` draws a gold arc from pin to pin. Pass `map` (your own map image/SVG) or get the neutral dot grid. */
export const MapPin: React.FC<MapPinProps> = ({pins, map, route = true, stagger = 0.55, duration = 2.6}) => {
  const t = useT();
  const a = inOut(t, duration, 0.12, 0.25);
  const arc = (p: MapPinItem, q: MapPinItem) => {
    const mx = (p.x + q.x) / 2, my = (p.y + q.y) / 2 - Math.hypot(q.x - p.x, q.y - p.y) * 0.3;
    return `M${p.x},${p.y} Q${mx},${my} ${q.x},${q.y}`;
  };
  return (
    <AbsoluteFill style={{opacity: a}}>
      {map ?? (
        <svg width="100%" height="100%" style={{position: 'absolute', inset: 0}}>
          {Array.from({length: 27}, (_, i) => Array.from({length: 48}, (_, j) => <circle key={`${i}-${j}`} cx={20 + i * 40} cy={20 + j * 40} r={3} fill="rgba(255,255,255,0.12)" />))}
        </svg>
      )}
      <svg width="100%" height="100%" style={{position: 'absolute', inset: 0}}>
        {route ? pins.slice(1).map((q, i) => {
          const k = prog(t, (i + 1) * stagger - 0.25, (i + 1) * stagger + 0.1);
          return k > 0 ? <path key={i} d={arc(pins[i], q)} fill="none" stroke={MG.gold} strokeWidth={6} strokeDasharray="2000" strokeDashoffset={2000 * (1 - k)} pathLength={2000} /> : null;
        }) : null}
        {pins.map((p, i) => {
          const at = i * stagger;
          const d = prog(t, at, at + 0.3, (x) => 1 - Math.pow(1 - x, 3));
          const rp = clamp01((t - at - 0.25) / 0.6);
          if (t < at) return null;
          return (
            <g key={i}>
              {rp > 0 && rp < 1 ? <circle cx={p.x} cy={p.y} r={14 + 70 * rp} fill="none" stroke={MG.gold} strokeWidth={4} opacity={1 - rp} /> : null}
              <g transform={`translate(${p.x} ${p.y - (1 - d) * 120})`} opacity={d}>
                <path d="M0,0 C-14,-26 -30,-38 -30,-62 A30,30 0 1 1 30,-62 C30,-38 14,-26 0,0 Z" fill={MG.gold} stroke={MG.navy} strokeWidth={4} />
                <circle cx={0} cy={-62} r={11} fill={MG.navy} />
              </g>
            </g>
          );
        })}
      </svg>
      {pins.map((p, i) => (
        <div key={i} style={{position: 'absolute', left: Math.min(Math.max(p.x - 200, SAFE.left), SAFE.right - 400), width: 400, top: p.y + 14, textAlign: 'center', opacity: prog(t, i * stagger + 0.2, i * stagger + 0.45)}}>
          <div style={{fontFamily: MG.display, fontSize: 56, color: MG.white, textShadow: SHADOW}}>{p.label}</div>
          {p.sub ? <div style={{fontFamily: MG.body, fontWeight: 700, fontSize: 28, letterSpacing: 4, color: MG.gold}}>{p.sub}</div> : null}
        </div>
      ))}
    </AbsoluteFill>
  );
};
export const mapPinDuration = (p: Partial<MapPinProps>, fps = 30) => durationOf(p, 2.6, fps);

// ---------------------------------------------------------------------------------------------- 24 stat counter / bar
export type StatBar = {max: number; compare?: {value: number; label: string}};
export type StatCounterProps = {value: number; decimals?: number; prefix?: string; suffix?: string; label: string; source?: string; bar?: StatBar; count?: number; y?: number; duration?: number};
/** <StatCounter value={41.3} decimals={1} suffix="%" label="3PT ON CATCH" bar={{max:50, compare:{value:33.8,label:'OFF DRIBBLE'}}}/> :
 *  a number that counts up (ease-out, lands once) + optional bar against a comparison. Only verified numbers; `source` prints the origin. */
export const StatCounter: React.FC<StatCounterProps> = ({value, decimals = 0, prefix = '', suffix = '', label, source, bar, count = 1.1, y = 620, duration = 2.6}) => {
  const t = useT();
  const a = inOut(t, duration, 0.1, 0.25);
  const k = prog(t, 0.1, 0.1 + count, (x) => 1 - Math.pow(1 - x, 4));
  const land = prog(t, 0.1 + count - 0.1, 0.1 + count + 0.15);
  const fmt = (v: number) => `${prefix}${v.toFixed(decimals)}${suffix}`;
  const barRow = (v: number, lbl: string, col: string, at: number) => (
    <div style={{marginTop: 26}}>
      <div style={{display: 'flex', justifyContent: 'space-between', fontFamily: MG.body, fontWeight: 800, fontSize: 30, letterSpacing: 3, color: MG.white}}>
        <span>{lbl}</span><span>{fmt(v)}</span>
      </div>
      <div style={{height: 26, background: 'rgba(255,255,255,0.14)', borderRadius: 13, marginTop: 8, overflow: 'hidden'}}>
        <div style={{height: '100%', width: `${(v / (bar?.max || 1)) * 100 * prog(t, at, at + count, (x) => 1 - Math.pow(1 - x, 3))}%`, background: col, borderRadius: 13}} />
      </div>
    </div>
  );
  return (
    <AbsoluteFill style={{opacity: a}}>
      <div style={{position: 'absolute', top: y, left: 100, right: 150 - 50, textAlign: 'center'}}>
        <div style={{fontFamily: MG.display, fontSize: 260, lineHeight: 1, color: MG.gold, textShadow: SHADOW, transform: `scale(${1 + 0.04 * Math.sin(land * Math.PI)})`}}>{fmt(value * k)}</div>
        <div style={{fontFamily: MG.body, fontWeight: 800, fontSize: 40, letterSpacing: 6, color: MG.white, marginTop: 6}}>{label}</div>
        {bar ? <div style={{textAlign: 'left', marginTop: 40}}>
          {barRow(value, label, MG.gold, 0.2)}
          {bar.compare ? barRow(bar.compare.value, bar.compare.label, 'rgba(255,255,255,0.6)', 0.35) : null}
        </div> : null}
        {source ? <div style={{marginTop: 26, fontFamily: MG.body, fontSize: 22, color: MG.muted}}>{source}</div> : null}
      </div>
    </AbsoluteFill>
  );
};
export const statCounterDuration = (p: Partial<StatCounterProps>, fps = 30) => durationOf(p, 2.6, fps);

// ---------------------------------------------------------------------------------------------- 25 player ID lower third
export type LowerThirdProps = {name: string; number?: string; position?: string; team?: string; accent?: string; y?: number; duration?: number};
/** <PlayerLowerThird name="ALEX MORENO" number="7" position="POINT GUARD" team="E2A ACADEMY"/> : number block + name bar + detail line,
 *  sits ABOVE the subtitle line (default y 1080) and inside the right safe margin. `accent` = team colour stripe (default gold). */
export const PlayerLowerThird: React.FC<LowerThirdProps> = ({name, number, position, team, accent = MG.gold, y = 1080, duration = 2.5}) => {
  const t = useT();
  const a = inOut(t, duration, 0.05, 0.25);
  const bar = prog(t, 0, 0.35);
  const txt = prog(t, 0.2, 0.5);
  const det = prog(t, 0.35, 0.65);
  const W = SAFE.right - 60;
  return (
    <AbsoluteFill style={{opacity: a}}>
      <div style={{position: 'absolute', left: 60, top: y, width: W, height: 150, display: 'flex', clipPath: `inset(0 ${(1 - bar) * 100}% 0 0)`}}>
        {number ? <div style={{width: 150, background: accent, color: MG.navy, fontFamily: MG.display, fontSize: 110, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{number}</div> : null}
        <div style={{flex: 1, background: 'rgba(11,28,61,0.92)', display: 'flex', alignItems: 'center', paddingLeft: 30, borderTop: `5px solid ${accent}`}}>
          <div style={{fontFamily: MG.display, fontSize: 84, color: MG.white, opacity: txt, transform: `translateY(${(1 - txt) * 20}px)`, whiteSpace: 'nowrap'}}>{name}</div>
        </div>
      </div>
      {position || team ? (
        <div style={{position: 'absolute', left: 60 + (number ? 150 : 0), top: y + 150, background: MG.white, color: MG.navy, padding: '8px 22px', fontFamily: MG.body,
          fontWeight: 800, fontSize: 30, letterSpacing: 4, opacity: det, clipPath: `inset(0 0 ${(1 - det) * 100}% 0)`}}>
          {[position, team].filter(Boolean).join('  ·  ')}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
export const playerLowerThirdDuration = (p: Partial<LowerThirdProps>, fps = 30) => durationOf(p, 2.5, fps);

// ---------------------------------------------------------------------------------------------- 26 cinematic title
export type CinematicTitleProps = {title: string; kicker?: string; sub?: string; bars?: boolean; y?: number; duration?: number};
/** <CinematicTitle kicker="CHAPTER 2" title="THE EUROPEAN WAY" sub="Belgrade, 1995"/> : letterbox bars close in, the title fades up with a
 *  slow tracking drift (type only), kicker + subtitle in Inter. For documentary chapter cards. */
export const CinematicTitle: React.FC<CinematicTitleProps> = ({title, kicker, sub, bars = true, y = 820, duration = 2.6}) => {
  const t = useT();
  const a = inOut(t, duration, 0.4, 0.35);
  const b = prog(t, 0, 0.6);
  const track = lerp(2, 8, clamp01(t / duration)); // slow drift, sized so the line never re-wraps mid-shot
  return (
    <AbsoluteFill>
      {bars ? <>
        <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 180 * b, background: '#000'}} />
        <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 180 * b, background: '#000'}} />
      </> : null}
      <div style={{position: 'absolute', top: y, left: 60, right: 60, textAlign: 'center', opacity: a}}>
        {kicker ? <div style={{fontFamily: MG.body, fontWeight: 600, fontSize: 30, letterSpacing: 12, color: MG.gold, marginBottom: 18}}>{kicker}</div> : null}
        <div style={{fontFamily: MG.display, fontSize: 104, letterSpacing: track, color: MG.white, textShadow: '0 4px 30px rgba(0,0,0,0.6)', lineHeight: 1.05, whiteSpace: 'nowrap'}}>{title}</div>
        {sub ? <div style={{marginTop: 22, fontFamily: MG.body, fontWeight: 300, fontSize: 40, letterSpacing: 3, color: MG.soft, fontStyle: 'italic', opacity: prog(t, 0.6, 1.1)}}>{sub}</div> : null}
      </div>
    </AbsoluteFill>
  );
};
export const cinematicTitleDuration = (p: Partial<CinematicTitleProps>, fps = 30) => durationOf(p, 2.6, fps);
