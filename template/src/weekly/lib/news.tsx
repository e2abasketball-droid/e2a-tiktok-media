// E2A Weekly MG Library v1 — NEWS components (8).
import React from 'react';
import {useClock, C, W, H, comp, CompetitionId} from './theme';
import {Base, Pos, Label, Display, PatternFill} from './base';

/**
 * Headline — big multi-line headline with per-line mask reveal; optional kicker and gold-highlighted word(s).
 * @param lines string[] (1–4, keep each ≤ 14 chars at size 120) · @param kicker small line above · @param hl words to colour gold
 * @param size px (120) · @param align 'left' | 'center' · @example <Headline kicker="NBA" lines={['$15M FINE','FOR TANKING']} hl={['$15M']}/>
 */
export type HeadlineProps = Base & {lines: string[]; kicker?: string; hl?: string[]; size?: number; align?: 'left' | 'center'; kickerColor?: string};
export const Headline: React.FC<HeadlineProps> = ({lines, kicker, hl = [], size = 120, align = 'left', kickerColor, at = 0, x = 70, y = 600, scale, style}) => {
  const {look, P} = useClock(at);
  const word = (w: string, i: number) => <span key={i} style={{color: hl.includes(w) ? look.accent : undefined}}>{w}{' '}</span>;
  return (
    <Pos x={align === 'center' ? undefined : x} y={y} scale={scale} style={style}>
      <div style={{width: 940, textAlign: align}}>
        {kicker && (
          <div style={{display: 'flex', alignItems: 'center', gap: 14, marginBottom: 16, justifyContent: align === 'center' ? 'center' : 'flex-start', opacity: P(0, 0.3)}}>
            <div style={{width: 40 * P(0, 0.4), height: look.ruleW, background: kickerColor ?? look.accent}} />
            <Label size={28} color={kickerColor ?? look.accent}>{kicker}</Label>
          </div>
        )}
        {lines.slice(0, 4).map((l, i) => {
          const p = P(0.08 + i * 0.1, 0.4);
          return (
            <div key={i} style={{overflow: 'hidden', paddingBottom: 6}}>
              <div style={{transform: `translateY(${(1 - p) * 110}%)`}}>
                <Display size={size} style={{textShadow: look.id === 'premium' ? '0 4px 24px rgba(0,0,0,0.5)' : undefined}}>{l.split(' ').map(word)}</Display>
              </div>
            </div>
          );
        })}
      </div>
    </Pos>
  );
};

/**
 * BreakingBanner — slab banner with label + scrolling-free headline (static text for legibility), slides in from left.
 * @param label ('BREAKING') — use only for confirmed news · @param text · @example <BreakingBanner label="OFFICIAL" text="Club signs guard until 2028"/>
 */
export type BreakingBannerProps = Base & {label?: string; text: string};
export const BreakingBanner: React.FC<BreakingBannerProps> = ({label = 'BREAKING', text, at = 0, x = 0, y = 1000, scale, style}) => {
  const {look, P, t} = useClock(at);
  const p = P(0, 0.35);
  const q = P(0.15, 0.35);
  const blink = 0.55 + 0.45 * Math.abs(Math.sin((t - at) * 4));
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{width: W, display: 'flex', alignItems: 'stretch', transform: `translateX(${(1 - p) * -W}px)`}}>
        <div style={{background: look.accent, padding: '14px 26px 14px 70px', display: 'flex', alignItems: 'center', gap: 14,
          clipPath: look.cut || look.id === 'premium' ? 'polygon(0 0, 100% 0, calc(100% - 30px) 100%, 0 100%)' : undefined}}>
          <div style={{width: 18, height: 18, borderRadius: 9, background: C.navy, opacity: blink}} />
          <Display size={56} color={C.navy} noSkew>{label}</Display>
        </div>
        <div style={{flex: 1, background: look.id === 'global' ? 'rgba(7,18,38,0.85)' : C.white, display: 'flex', alignItems: 'center', padding: '0 30px',
          borderTop: look.id === 'global' ? `1px solid ${look.rule}` : undefined, borderBottom: look.id === 'global' ? `1px solid ${look.rule}` : undefined,
          clipPath: `inset(0 ${(1 - q) * 100}% 0 0)`}}>
          <div style={{fontFamily: look.body, fontWeight: 800, fontSize: 34, color: look.id === 'global' ? C.white : C.navy, lineHeight: 1.1, maxWidth: 620}}>{text}</div>
        </div>
      </div>
    </Pos>
  );
};

/**
 * NewsCounter — "01/08" story counter + pips (the Weekly chrome, standalone and themed).
 * @param n current story · @param total (8) · @param big (false: compact chrome size) · @example <NewsCounter n={3} total={8} big/>
 */
export type NewsCounterProps = Base & {n: number; total?: number; big?: boolean; label?: string};
export const NewsCounter: React.FC<NewsCounterProps> = ({n, total = 8, big = false, label, at = 0, x, y = 700, scale, style}) => {
  const {look, P} = useClock(at);
  const sz = big ? 300 : 64;
  const p = P(0, 0.35);
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{display: 'flex', flexDirection: 'column', alignItems: big ? 'center' : 'flex-end'}}>
        {label && <Label size={big ? 30 : 18} color={look.accent} style={{marginBottom: 10, opacity: p}}>{label}</Label>}
        <div style={{display: 'flex', alignItems: 'baseline', gap: 8, overflow: 'hidden'}}>
          <div style={{transform: `translateY(${(1 - p) * 100}%)`}}><Display size={sz} color={look.accent}>{String(n).padStart(2, '0')}</Display></div>
          <Display size={sz * 0.5} color={look.muted}>/{String(total).padStart(2, '0')}</Display>
        </div>
        <div style={{display: 'flex', gap: big ? 12 : 6, marginTop: big ? 24 : 8}}>
          {Array.from({length: total}).map((_, i) => {
            const on = i < n ? P(0.15 + i * 0.05, 0.2) : 0;
            return <div key={i} style={{width: big ? 70 : 18, height: big ? 12 : 5, background: on > 0.5 ? look.accent : 'rgba(255,255,255,0.25)',
              transform: look.skew ? `skewX(${look.skew * 2}deg)` : undefined, borderRadius: look.id === 'premium' ? 3 : 0}} />;
          })}
        </div>
      </div>
    </Pos>
  );
};

/**
 * ProgressBar — episode/segment progress: thin line with optional chapter ticks; value 0..1 or driven by frame over `dur`.
 * @param value fixed 0..1 (optional) · @param dur seconds to fill if value omitted (2.2) · @param ticks chapter count · @param y (8 = top of frame)
 * @example <ProgressBar ticks={8} dur={2.4}/>
 */
export type ProgressBarProps = Base & {value?: number; dur?: number; ticks?: number; thick?: number; label?: string};
export const ProgressBar: React.FC<ProgressBarProps> = ({value, dur = 2.2, ticks = 0, thick, label, at = 0, x = 0, y = 0, scale, style}) => {
  const {look, t} = useClock(at);
  const v = value ?? Math.max(0, Math.min(1, (t - at) / dur));
  const h = thick ?? (look.id === 'global' ? 4 : look.id === 'fastbreak' ? 14 : 8);
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{width: W, position: 'relative'}}>
        <div style={{width: W, height: h, background: 'rgba(255,255,255,0.12)'}} />
        <div style={{position: 'absolute', left: 0, top: 0, width: W * v, height: h, background: look.accent}} />
        {Array.from({length: ticks}).map((_, i) => i > 0 && (
          <div key={i} style={{position: 'absolute', top: 0, left: (W * i) / ticks - 1, width: 3, height: h, background: C.navyDeep}} />
        ))}
        {label && <div style={{position: 'absolute', right: 70, top: h + 10}}><Label size={20}>{label}</Label></div>}
      </div>
    </Pos>
  );
};

/**
 * StoryTransition — full-frame transition between stories: 'wipe' (diagonal accent slab), 'slam' (number slam + flash), 'bars' (venetian bars).
 * Cover lasts ~0.7 s: place it centred on the cut. @param mode · @param n story number shown on 'slam' · @param competition accent/pattern
 * @example <StoryTransition mode="slam" n={4} competition="FIBA"/>
 */
export type StoryTransitionProps = Base & {mode?: 'wipe' | 'slam' | 'bars'; n?: number; competition?: CompetitionId; dur?: number};
export const StoryTransition: React.FC<StoryTransitionProps> = ({mode = 'wipe', n, competition, dur = 0.8, at = 0, style}) => {
  const {look, t, s} = useClock(at);
  const cm = comp(competition);
  const d = dur / s;
  const u = (t - at) / d; // 0..1 across the transition
  if (u < 0 || u > 1) return null;
  const inP = Math.min(1, u * 2), outP = Math.max(0, u * 2 - 1);
  const ease = (z: number) => 1 - Math.pow(1 - z, 3);
  if (mode === 'bars') {
    return (
      <div style={{position: 'absolute', inset: 0, ...style}}>
        {Array.from({length: 8}).map((_, i) => {
          const k = Math.max(0, Math.min(1, inP * 1.4 - i * 0.05)) - Math.max(0, Math.min(1, outP * 1.4 - i * 0.05));
          return <div key={i} style={{position: 'absolute', left: 0, right: 0, top: (i * H) / 8, height: (H / 8) * ease(Math.max(0, k)) + 1, background: i % 2 ? look.bgDeep : look.bg}} />;
        })}
      </div>
    );
  }
  if (mode === 'slam') {
    const k = ease(inP), o = 1 - outP;
    return (
      <div style={{position: 'absolute', inset: 0, background: look.bgDeep, opacity: o, ...style}}>
        <PatternFill pattern={cm.pattern} color={cm.accent} opacity={0.18} id="slam" />
        <div style={{position: 'absolute', inset: 0, background: '#fff', opacity: Math.max(0, 0.7 - inP * 2.2)}} />
        <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${2.2 - 1.2 * k})`}}>
          <Display size={520} color={look.accent}>{n !== undefined ? String(n).padStart(2, '0') : 'E2A'}</Display>
        </div>
      </div>
    );
  }
  // wipe: diagonal slab enters from the left, covers, exits right
  const ang = look.id === 'global' ? 0 : -14;
  const x0 = -1.6 * W + ease(inP) * 1.6 * W + ease(outP) * 1.6 * W;
  return (
    <div style={{position: 'absolute', inset: 0, overflow: 'hidden', ...style}}>
      <div style={{position: 'absolute', top: -400, height: H + 800, left: x0 - 200, width: W * 1.4, background: look.accent, transform: `rotate(${ang}deg)`}} />
      <div style={{position: 'absolute', top: -400, height: H + 800, left: x0 - 60, width: W * 1.4 - 280, background: look.bgDeep, transform: `rotate(${ang}deg)`}}>
        <PatternFill pattern={cm.pattern} color={cm.accent} opacity={0.12} id="wipe" w={W * 1.4} h={H + 800} />
      </div>
    </div>
  );
};

/**
 * CategoryChip — small rounded/slanted chip with competition accent or custom text (e.g. TRADE, INJURY UPDATE, RECORD).
 * @param text · @param competition (colours the chip; text defaults to the competition label) · @param color override
 * @example <CategoryChip competition="EUROLEAGUE"/>  <CategoryChip text="RECORD"/>
 */
export type CategoryChipProps = Base & {text?: string; competition?: CompetitionId; color?: string; size?: number};
export const CategoryChip: React.FC<CategoryChipProps> = ({text, competition, color, size = 30, at = 0, x, y = 820, scale, style}) => {
  const {look, P} = useClock(at);
  const cm = comp(competition);
  const bg = color ?? (competition ? cm.accent : look.accent);
  const p = P(0, 0.25);
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{opacity: p, transform: `scale(${0.85 + 0.15 * p})`, display: 'inline-flex', alignItems: 'center', gap: 10, padding: `${size * 0.3}px ${size * 0.8}px`,
        background: look.id === 'global' ? 'transparent' : bg, border: `2px solid ${bg}`, borderRadius: look.id === 'premium' ? 60 : 0,
        clipPath: look.id === 'fastbreak' ? 'polygon(10% 0, 100% 0, 90% 100%, 0 100%)' : undefined}}>
        {look.id === 'global' && <div style={{width: 10, height: 10, background: bg}} />}
        <span style={{fontFamily: look.body, fontWeight: 900, fontSize: size, letterSpacing: 3, color: look.id === 'global' ? C.white : C.navy}}>{text ?? cm.label}</span>
      </div>
    </Pos>
  );
};

/**
 * DateStamp — week/date stamp: big day range + month/year, typewriter-free reveal. Pass already-formatted strings (no Date()).
 * @param main ('DEC 14–20') · @param sub ('2026 · WEEK 51') · @example <DateStamp main="DEC 14–20" sub="2026"/>
 */
export type DateStampProps = Base & {main: string; sub?: string};
export const DateStamp: React.FC<DateStampProps> = ({main, sub, at = 0, x, y = 820, scale, style}) => {
  const {look, P} = useClock(at);
  const p = P(0, 0.4);
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{display: 'flex', alignItems: 'center', gap: 20, padding: '14px 26px', border: look.id === 'fastbreak' ? undefined : `${look.id === 'global' ? 1 : 3}px solid ${look.accent}`,
        background: look.id === 'fastbreak' ? look.accent : undefined, transform: look.skew ? `skewX(${look.skew}deg)` : `rotate(${look.id === 'premium' ? -3 : 0}deg)`,
        clipPath: `inset(0 ${(1 - p) * 100}% 0 0)`}}>
        <svg width={50} height={50} viewBox="0 0 50 50"><rect x={4} y={8} width={42} height={38} fill="none" stroke={look.id === 'fastbreak' ? C.navy : look.accent} strokeWidth={4} />
          <line x1={4} y1={18} x2={46} y2={18} stroke={look.id === 'fastbreak' ? C.navy : look.accent} strokeWidth={4} /><line x1={15} y1={3} x2={15} y2={12} stroke={look.id === 'fastbreak' ? C.navy : look.accent} strokeWidth={4} />
          <line x1={35} y1={3} x2={35} y2={12} stroke={look.id === 'fastbreak' ? C.navy : look.accent} strokeWidth={4} /></svg>
        <div>
          <Display size={64} color={look.id === 'fastbreak' ? C.navy : look.ink} noSkew>{main}</Display>
          {sub && <Label size={22} color={look.id === 'fastbreak' ? C.navy : look.accent}>{sub}</Label>}
        </div>
      </div>
    </Pos>
  );
};

/**
 * SourceLine — discreet source / licence credit (honest attribution: "Source: league release · Photo: Author, CC BY 4.0").
 * Default position = Weekly credit slot (y 1318, inside the safe zone, above captions). @param text · @example <SourceLine text="Source: official box score"/>
 */
export type SourceLineProps = Base & {text: string};
export const SourceLine: React.FC<SourceLineProps> = ({text, at = 0, x = 70, y = 1318, scale, style}) => {
  const {look, P} = useClock(at);
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{display: 'flex', alignItems: 'center', gap: 10, opacity: P(0.1, 0.3) * 0.85, maxWidth: 900}}>
        <div style={{width: 3, height: 22, background: look.accent}} />
        <span style={{fontFamily: look.body, fontWeight: 500, fontSize: 20, letterSpacing: 0.4, color: 'rgba(255,255,255,0.72)', textShadow: '0 1px 4px rgba(0,0,0,0.8)'}}>{text}</span>
      </div>
    </Pos>
  );
};
