// E2A documentary kit (2026-12-07, THE EUROPEAN WAY V02). Reusable, data-driven pieces for documentary reels:
//   StopHook        red STOP opener, two concepts: 'A' kinetic red typography (punch-in) / 'B' octagon sign that becomes the word
//   PlayerCut       background-removed player photo (rembg cut-out) with parallax, rim light and entrance
//   PortraitCard    masked portrait card (year, name, flag, state: european / neutral)
//   Spotlight       "E2A Player Spotlight": cut-out + flag band + name + country + club + stat lines + optional map inset
//   LeagueMark      official league mark entrance (logo file untouched: only its container animates; editorial use)
//   FlagSweep       country transition: the flag's colour bands sweep across the frame
//   PathTracker     A -> B -> C progress tracker (e.g. MADRID -> EUROPEAN SUCCESS -> NBA)
//   AwardIcon / GlobeTrophy / CupTrophy   generic icons (not replicas of any real trophy)
//   PhotoCredit     the CC BY / CC BY-SA attribution line every photo needs on screen
// Red is reserved for STOP. Everything else: navy / white / gold + flag colours + the NBA's own mark.
import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {BODY} from '../theme';
import {DISPLAY, Flag, GOLD, GOLD_DEEP, NAVY, NAVY2, WHITE, GREY, clamp, eo, eio} from './EuropeanWay';

export const STOP_RED = '#E1252B';
export const STOP_RED_DARK = '#9E1218';

// ------------------------------------------------------------------------------------------------ STOP hook
/** t = seconds since composition start, at = STOP word start. Draws only the STOP word/sign (lines below come from the caller). */
export const StopHook: React.FC<{t: number; at: number; variant: 'A' | 'B'; y?: number}> = ({t, at, variant, y = 430}) => {
  const u = t - at + 0.03;
  if (u < 0) return null;
  if (variant === 'A') {
    // A: the word punches in from 2.2x with motion blur, overshoots, then breathes; red slab wipes under it
    const k = eo(u / 0.14);
    const sc = u < 0.14 ? 2.2 - 1.2 * k : 1 + 0.035 * Math.exp(-(u - 0.14) * 9) * Math.cos((u - 0.14) * 40) + 0.02 * clamp((u - 0.4) / 2.5);
    const blur = u < 0.14 ? 14 * (1 - k) : 0;
    const slab = eio((u - 0.08) / 0.22);
    return (
      <div style={{position: 'absolute', left: 0, right: 0, top: y, height: 380, display: 'flex', justifyContent: 'center', alignItems: 'center'}}>
        <div style={{position: 'absolute', left: 70, right: 70, top: 352, height: 22, background: STOP_RED, transformOrigin: 'left', transform: `scaleX(${slab})`, boxShadow: `0 0 40px rgba(225,37,43,0.6)`}} />
        <div style={{fontFamily: DISPLAY, fontSize: 360, lineHeight: 1, color: STOP_RED, letterSpacing: 10, transform: `scale(${sc})`, filter: blur ? `blur(${blur}px)` : undefined,
          textShadow: '0 6px 0 rgba(0,0,0,0.35), 0 0 60px rgba(225,37,43,0.45), 0 14px 40px rgba(0,0,0,0.6)', opacity: clamp(u / 0.05)}}>
          STOP
        </div>
      </div>
    );
  }
  // B: a red octagon sign slams in (rotating 12 deg -> 0), holds, then its corners straighten and it stretches into a red
  // banner; the word stays put, so the sign "becomes" the type
  const slam = eo(u / 0.16);
  const morph = eio((u - 0.42) / 0.3);
  const W0 = 540, W1 = 920;
  const w = W0 + (W1 - W0) * morph;
  const h = W0 + (270 - W0) * morph;
  const cut = (0.293 * Math.min(w, h)) * (1 - morph);
  const rot = (1 - slam) * -12;
  const sc = 1.5 - 0.5 * slam + 0.03 * Math.exp(-(u - 0.16) * 10) * (u > 0.16 ? Math.cos((u - 0.16) * 38) : 0);
  const poly = (ww: number, hh: number, c: number, inset = 0) => {
    const x0 = inset, y0 = inset, x1 = ww - inset, y1 = hh - inset, cc = Math.max(0, c - inset * 0.41);
    return `${x0 + cc},${y0} ${x1 - cc},${y0} ${x1},${y0 + cc} ${x1},${y1 - cc} ${x1 - cc},${y1} ${x0 + cc},${y1} ${x0},${y1 - cc} ${x0},${y0 + cc}`;
  };
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y + 190 - h / 2, height: h, display: 'flex', justifyContent: 'center', opacity: clamp(u / 0.05)}}>
      <div style={{position: 'relative', width: w, height: h, transform: `rotate(${rot}deg) scale(${sc})`, filter: 'drop-shadow(0 18px 40px rgba(0,0,0,0.6))'}}>
        <svg width={w} height={h} style={{position: 'absolute', inset: 0}}>
          <polygon points={poly(w, h, cut)} fill={WHITE} />
          <polygon points={poly(w, h, cut, 12)} fill={STOP_RED} />
          <polygon points={poly(w, h, cut, 22)} fill="none" stroke="rgba(255,255,255,0.9)" strokeWidth={4 * (1 - morph)} />
        </svg>
        <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: DISPLAY, fontSize: 190 + 30 * morph, color: WHITE, letterSpacing: 6 + 6 * morph, lineHeight: 1}}>
          STOP
        </div>
      </div>
    </div>
  );
};

// ------------------------------------------------------------------------------------------------ photo pieces
export type Photo = {cut: string; photo?: string; credit: string};

/** background-removed cut-out, bottom-anchored at (x centre, bottom), height h. enter 0..1, drift = parallax px */
export const PlayerCut: React.FC<{src: string; x: number; bottom: number; h: number; a?: number; enter?: number; drift?: number; from?: 'left' | 'right' | 'bottom'; rim?: boolean; grey?: boolean; flip?: boolean}> = ({
  src, x, bottom, h, a = 1, enter = 1, drift = 0, from = 'bottom', rim = true, grey = false, flip = false,
}) => {
  if (a <= 0) return null;
  const e = eo(enter);
  const off = (1 - e) * (from === 'left' ? -260 : from === 'right' ? 260 : 0);
  const offY = from === 'bottom' ? (1 - e) * 140 : 0;
  return (
    <div style={{position: 'absolute', left: x, bottom: 1920 - bottom, height: h, transform: `translate(-50%, 0) translate(${off + drift}px, ${offY}px) scaleX(${flip ? -1 : 1})`, opacity: a * clamp(enter * 2.5)}}>
      <Img src={staticFile(src)} style={{height: h, display: 'block', filter: `${grey ? 'grayscale(1) brightness(0.8) ' : ''}${rim ? 'drop-shadow(0 0 2px rgba(201,162,77,0.9)) drop-shadow(0 24px 40px rgba(0,0,0,0.55))' : ''}`}} />
    </div>
  );
};

export const PhotoCredit: React.FC<{text: string; a?: number; y?: number; align?: 'left' | 'right'}> = ({text, a = 1, y = 1868, align = 'left'}) =>
  a <= 0 ? null : (
    <div style={{position: 'absolute', [align]: 30, top: y, fontFamily: BODY, fontWeight: 600, fontSize: 17, color: 'rgba(255,255,255,0.62)', letterSpacing: 0.3, opacity: a, textShadow: '0 1px 3px rgba(0,0,0,0.8)'}}>
      {text}
    </div>
  );

export type FlagCode = 'GRC' | 'SRB' | 'FRA' | 'DEU' | 'SVN';
export const FLAG_BANDS: Record<FlagCode, {cols: string[]; vertical: boolean}> = {
  GRC: {cols: ['#0D5EAF', WHITE, '#0D5EAF', WHITE, '#0D5EAF'], vertical: false},
  SRB: {cols: ['#C6363C', '#0C4076', WHITE], vertical: false},
  FRA: {cols: ['#0055A4', WHITE, '#EF4135'], vertical: true},
  DEU: {cols: ['#000000', '#DD0000', '#FFCE00'], vertical: false},
  SVN: {cols: [WHITE, '#0000FF', '#FF0000'], vertical: false},
};

/** masked portrait card for timelines (photo = cut-out over a navy field) */
export const PortraitCard: React.FC<{src: string; x: number; y: number; w: number; h: number; year: string; name: string; flag?: FlagCode; state: 'neutral' | 'euro' | 'out'; a: number; enter: number; focus?: number; tag?: string; objY?: number}> = ({
  src, x, y, w, h, year, name, flag, state, a, enter, focus = 0, tag, objY = 0,
}) => {
  if (a <= 0) return null;
  const e = eo(enter);
  const euro = state === 'euro';
  const out = state === 'out';
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w, height: h, opacity: a * clamp(enter * 3), transform: `translateY(${(1 - e) * 60}px) scale(${(0.92 + 0.08 * e) * (1 + 0.05 * focus)})`,
      borderRadius: 18, overflow: 'hidden', background: `linear-gradient(180deg, ${NAVY2}, ${NAVY})`,
      border: `4px solid ${euro ? GOLD : out ? 'rgba(138,148,168,0.6)' : 'rgba(255,255,255,0.25)'}`,
      boxShadow: euro ? `0 0 ${18 + 30 * focus}px rgba(201,162,77,${0.35 + 0.4 * focus}), 0 16px 30px rgba(0,0,0,0.5)` : '0 16px 30px rgba(0,0,0,0.5)'}}>
      <Img src={staticFile(src)} style={{position: 'absolute', left: '50%', top: 14 + objY, width: w * 1.55, transform: 'translateX(-50%)', filter: out ? 'grayscale(1) brightness(0.62)' : undefined}} />
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: h * 0.42, background: 'linear-gradient(180deg, rgba(11,28,61,0), rgba(11,28,61,0.96) 55%)'}} />
      <div style={{position: 'absolute', left: 16, top: 10, fontFamily: DISPLAY, fontSize: 54, color: euro ? GOLD : out ? GREY : WHITE, textShadow: '0 3px 10px rgba(0,0,0,0.8)'}}>{year}</div>
      {flag && <div style={{position: 'absolute', right: 14, top: 18, opacity: euro ? 1 : 0.4}}><Flag c={flag} w={58} /></div>}
      <div style={{position: 'absolute', left: 0, right: 0, bottom: tag ? 44 : 16, textAlign: 'center', fontFamily: DISPLAY, fontSize: 44, color: out ? GREY : WHITE, letterSpacing: 1}}>{name}</div>
      {tag && <div style={{position: 'absolute', left: 0, right: 0, bottom: 14, textAlign: 'center', fontFamily: BODY, fontWeight: 800, fontSize: 17, color: GREY, letterSpacing: 1.5}}>{tag}</div>}
    </div>
  );
};

/** flag colour bands sweeping across the frame (country transition). p 0..1 in, then out */
export const FlagSweep: React.FC<{c: FlagCode; p: number; dir?: 1 | -1}> = ({c, p, dir = 1}) => {
  if (p <= 0 || p >= 1) return null;
  const {cols, vertical} = FLAG_BANDS[c];
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      {cols.map((col, i) => {
        const d = i * 0.08;
        const u = clamp((p - d) / (1 - 0.08 * (cols.length - 1)));
        // each band crosses the frame: -100% -> +100%
        const pos = (-1 + 2 * eio(u)) * 100 * dir;
        const size = 100 / cols.length;
        return vertical ? (
          <div key={i} style={{position: 'absolute', left: `${i * size}%`, width: `${size + 0.3}%`, top: 0, bottom: 0, background: col, transform: `translateY(${pos}%)`}} />
        ) : (
          <div key={i} style={{position: 'absolute', top: `${i * size}%`, height: `${size + 0.3}%`, left: 0, right: 0, background: col, transform: `translateX(${pos}%)`}} />
        );
      })}
    </AbsoluteFill>
  );
};

/** official mark entrance: the PNG is shown unmodified (no recolour, no crop, no effects on the mark); only the container moves */
export const LeagueMark: React.FC<{src: string; x: number; y: number; h: number; t: number; at: number; a?: number; plate?: boolean}> = ({src, x, y, h, t, at, a = 1, plate = true}) => {
  const u = t - at;
  if (u < 0 || a <= 0) return null;
  const e = eo(u / 0.3);
  const sc = 0.7 + 0.3 * e + 0.05 * Math.exp(-u * 8) * Math.sin(u * 30);
  const sweep = clamp((u - 0.15) / 0.45);
  return (
    <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%, -50%) scale(${sc})`, opacity: a * clamp(u / 0.12)}}>
      <div style={{position: 'relative', padding: plate ? h * 0.08 : 0, borderRadius: h * 0.08, background: plate ? 'rgba(255,255,255,0.96)' : undefined, boxShadow: plate ? '0 12px 30px rgba(0,0,0,0.45)' : undefined, overflow: 'hidden'}}>
        <Img src={staticFile(src)} style={{height: h, display: 'block'}} />
        {plate && sweep > 0 && sweep < 1 && <div style={{position: 'absolute', top: 0, bottom: 0, width: '40%', left: `${-40 + 140 * sweep}%`, background: 'linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.55), rgba(255,255,255,0))'}} />}
      </div>
    </div>
  );
};

// ------------------------------------------------------------------------------------------------ icons (generic)
export const AwardIcon: React.FC<{size: number; color?: string}> = ({size, color = GOLD}) => (
  <svg width={size} height={size} viewBox="0 0 100 100">
    <path d="M50 8l11 22 24 3-18 17 5 24-22-12-22 12 5-24-18-17 24-3z" fill={color} />
    <rect x={30} y={80} width={40} height={10} rx={2} fill={GOLD_DEEP} />
  </svg>
);
export const GlobeTrophy: React.FC<{size: number}> = ({size}) => (
  <svg width={size} height={size} viewBox="0 0 100 100">
    <circle cx={50} cy={34} r={24} fill={GOLD} />
    <path d="M26 34h48M50 10c-10 8-10 40 0 48M50 10c10 8 10 40 0 48" stroke={GOLD_DEEP} strokeWidth={3} fill="none" />
    <path d="M38 58h24l-4 16H42z" fill={GOLD} />
    <rect x={30} y={76} width={40} height={12} rx={2} fill={GOLD_DEEP} />
  </svg>
);
export const CupTrophy: React.FC<{size: number}> = ({size}) => (
  <svg width={size} height={size} viewBox="0 0 100 100">
    <path d="M28 12h44v18c0 16-9 27-22 29-13-2-22-13-22-29z" fill={GOLD} />
    <path d="M28 18H14c0 14 7 22 16 24M72 18h14c0 14-7 22-16 24" fill="none" stroke={GOLD} strokeWidth={6} />
    <rect x={45} y={58} width={10} height={16} fill={GOLD} />
    <rect x={32} y={74} width={36} height={8} rx={2} fill={GOLD} />
    <rect x={26} y={82} width={48} height={8} rx={2} fill={GOLD_DEEP} />
  </svg>
);

// ------------------------------------------------------------------------------------------------ path tracker
export const PathTracker: React.FC<{steps: {label: string; lit: number}[]; y: number; a: number; markSrc?: string; markLit?: number}> = ({steps, y, a, markSrc, markLit = 0}) => {
  if (a <= 0) return null;
  const X0 = 120, X1 = 960;
  const xs = steps.map((_, i) => X0 + ((X1 - X0) * i) / (steps.length - 1));
  const prog = steps.reduce((acc, s, i) => (i === 0 ? s.lit : acc + clamp(s.lit) * 0), 0);
  void prog;
  let line = 0;
  for (let i = 1; i < steps.length; i++) line += clamp(steps[i].lit) * (xs[i] - xs[i - 1]);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y, height: 130, opacity: a}}>
      <div style={{position: 'absolute', left: X0, width: X1 - X0, top: 28, height: 6, borderRadius: 3, background: 'rgba(255,255,255,0.2)'}} />
      <div style={{position: 'absolute', left: X0, width: line, top: 28, height: 6, borderRadius: 3, background: GOLD, boxShadow: '0 0 14px rgba(201,162,77,0.8)'}} />
      {steps.map((s, i) => {
        const l = clamp(s.lit);
        const isMark = markSrc && i === steps.length - 1;
        return (
          <div key={s.label} style={{position: 'absolute', left: xs[i] - 150, width: 300, top: 0, textAlign: 'center'}}>
            {isMark ? (
              <div style={{margin: '0 auto', width: 62, height: 62, marginTop: 0, display: 'flex', justifyContent: 'center', opacity: 0.4 + 0.6 * markLit}}>
                <div style={{background: WHITE, borderRadius: 8, padding: 4, boxShadow: markLit > 0.5 ? '0 0 22px rgba(201,162,77,0.9)' : undefined}}>
                  <Img src={staticFile(markSrc)} style={{height: 52, display: 'block'}} />
                </div>
              </div>
            ) : (
              <div style={{margin: '12px auto 0', width: 38, height: 38, borderRadius: 19, background: l > 0.5 ? GOLD : NAVY2, border: `5px solid ${GOLD}`, transform: `scale(${1 + 0.25 * Math.sin(Math.PI * clamp(l * 1.0))})`, boxShadow: l > 0.5 ? '0 0 24px rgba(201,162,77,0.9)' : undefined}} />
            )}
            <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 24, letterSpacing: 2, marginTop: isMark ? 8 : 14, color: l > 0.5 ? WHITE : 'rgba(255,255,255,0.45)'}}>{s.label}</div>
          </div>
        );
      })}
    </div>
  );
};

/** Spotlight text block (name, country + flag, club lines). Positioned by the caller. */
export const SpotText: React.FC<{name: string; country: string; flag: FlagCode; lines: string[]; x: number; y: number; align: 'left' | 'right'; t: number; at: number; size?: number}> = ({name, country, flag, lines, x, y, align, t, at, size = 104}) => {
  const k = (d: number) => eo((t - at - d) / 0.3);
  const off = (d: number) => (1 - k(d)) * (align === 'left' ? -40 : 40);
  const words = name.split(' ');
  return (
    <div style={{position: 'absolute', [align]: x, top: y, textAlign: align, width: 620}}>
      <div style={{display: 'flex', gap: 16, alignItems: 'center', justifyContent: align === 'left' ? 'flex-start' : 'flex-end', opacity: k(0), transform: `translateX(${off(0)}px)`}}>
        {align === 'left' && <Flag c={flag} w={78} />}
        <span style={{fontFamily: DISPLAY, fontSize: 58, color: GOLD, letterSpacing: 4}}>{country}</span>
        {align === 'right' && <Flag c={flag} w={78} />}
      </div>
      {words.map((w, i) => (
        <div key={i} style={{fontFamily: DISPLAY, fontSize: size, color: WHITE, lineHeight: 1.0, letterSpacing: 2, opacity: k(0.08 + i * 0.06), transform: `translateX(${off(0.08 + i * 0.06)}px)`, textShadow: '0 6px 24px rgba(0,0,0,0.6)'}}>{w}</div>
      ))}
      <div style={{height: 4, width: 140, background: GOLD, margin: align === 'left' ? '16px 0 14px' : '16px 0 14px auto', transform: `scaleX(${k(0.2)})`, transformOrigin: align}} />
      {lines.map((l, i) => (
        <div key={l} style={{fontFamily: BODY, fontWeight: 800, fontSize: 30, color: i === 0 ? WHITE : 'rgba(255,255,255,0.8)', letterSpacing: 2, lineHeight: 1.45, opacity: k(0.3 + i * 0.12), transform: `translateX(${off(0.3 + i * 0.12)}px)`, textShadow: '0 3px 12px rgba(0,0,0,0.7)'}}>{l}</div>
      ))}
    </div>
  );
};

/** Flag with a simplified Slovenian coat of arms (white-blue-red alone would read as another country's flag);
 *  every other code delegates to the V01 geometry flags. */
export const FlagX: React.FC<{c: FlagCode; w?: number}> = ({c, w = 84}) => {
  if (c !== 'SVN') return <Flag c={c} w={w} />;
  const h = (w * 2) / 3;
  const s = h / 3;
  // shield: blue with a red rim, white three-peak mountain and wavy lines (simplified, not the official artwork)
  const sx = w * 0.18, sy = h * 0.14, sw = h * 0.36, sh = h * 0.46;
  return (
    <svg width={w} height={h} style={{borderRadius: 4, boxShadow: '0 4px 14px rgba(0,0,0,0.45)', display: 'block'}}>
      <rect x={0} y={0} width={w} height={s + 0.5} fill={WHITE} />
      <rect x={0} y={s} width={w} height={s + 0.5} fill="#0000FF" />
      <rect x={0} y={2 * s} width={w} height={s + 0.5} fill="#FF0000" />
      <path d={`M${sx},${sy} h${sw} v${sh * 0.6} q0,${sh * 0.4} ${-sw / 2},${sh * 0.4} q${-sw / 2},0 ${-sw / 2},${-sh * 0.4} z`} fill="#005CE5" stroke="#FF0000" strokeWidth={Math.max(1, w * 0.012)} />
      <path d={`M${sx + sw * 0.1},${sy + sh * 0.62} L${sx + sw * 0.3},${sy + sh * 0.38} L${sx + sw * 0.5},${sy + sh * 0.2} L${sx + sw * 0.7},${sy + sh * 0.38} L${sx + sw * 0.9},${sy + sh * 0.62} Z`} fill={WHITE} />
      <circle cx={sx + sw * 0.3} cy={sy + sh * 0.12} r={sw * 0.05} fill="#FFDD00" />
      <circle cx={sx + sw * 0.5} cy={sy + sh * 0.08} r={sw * 0.05} fill="#FFDD00" />
      <circle cx={sx + sw * 0.7} cy={sy + sh * 0.12} r={sw * 0.05} fill="#FFDD00" />
    </svg>
  );
};
