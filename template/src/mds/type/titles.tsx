// MDS v1 · type — titles: ImpactTitle, WordReveal, LineReveal, MaskReveal, Lockup.
import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {C, DUR, E2A_PALETTE, FONT, Palette, Box} from '../core/tokens';
import type {Word} from '../core/motion';
import {insetReveal, ramp, stagger, life} from '../core/motion';
import {TypeBaseProps, typeMotion, typeStyle, rhythm, justify} from './style';
import {TextBox, fontCss, useTypeBlock} from './block';
import {fitBox, useFontsReady} from './fit';
import {defaultBox, usePlacement} from './place';

// --------------------------------------------------------------------------------------------- 1 ImpactTitle
export type ImpactTitleProps = TypeBaseProps & {
  text?: string;
  /** 'barlow' = Barlow Condensed 800 (default), 'anton' = Anton for a heavier hook word */
  face?: 'barlow' | 'anton';
  /** short gold rule drawn under the title once it lands */
  rule?: boolean;
};
/** Hook word / phrase. Decisive scale + mask entrance from the baseline, no wobble, no overshoot. */
export const ImpactTitle: React.FC<ImpactTitleProps> = ({text = 'Read the help', face = 'barlow', rule = true, ...p}) => {
  const b = useTypeBlock({...p, text}, {
    level: 1, intensity: 'punch', maxLines: 2,
    font: face === 'anton' ? {fontFamily: FONT.impact, fontWeight: 400, letterSpacing: '0.005em', lineHeight: 0.98} : undefined,
  });
  if (b.place.hidden) return null;
  const {fit, frame, mo, inAt, lf, align} = b;
  const n = fit.lines.length;
  const ruleK = ramp(frame, inAt + mo.inDur * 0.7, DUR.std, 'enter');
  const ruleW = Math.min(180, b.place.box.w * 0.22);
  return (
    <TextBox box={b.place.box} align={align} style={p.style}>
      {fit.lines.map((line, i) => {
        const k = ramp(frame, inAt + stagger(i, n, 3), mo.inDur, mo.ease);
        return (
          <div key={i} style={{overflow: 'hidden', padding: '0.05em 0.04em', margin: '-0.05em -0.04em'}}>
            <div style={{
              ...fontCss(b.st, fit.fontSize),
              transform: `translateY(${(1 - k) * 105 - lf.outK * 105}%) scale(${1 + 0.12 * (1 - k)})`,
              transformOrigin: align === 'left' ? '0% 100%' : align === 'right' ? '100% 100%' : '50% 100%',
            }}>{line}</div>
          </div>
        );
      })}
      {rule && (
        <div style={{marginTop: fit.fontSize * 0.16, height: Math.max(5, fit.fontSize * 0.05), width: ruleW * ruleK * (1 - lf.outK), background: b.palette.accent}} />
      )}
    </TextBox>
  );
};

// --------------------------------------------------------------------------------------------- 2 WordReveal
export type WordRevealProps = TypeBaseProps & {
  text?: string;
  /** narration timings in SECONDS relative to the component's Sequence (e.g. from Scribe). Wins over auto stagger. */
  words?: Word[];
  /** auto stagger step in frames (total stagger budget 15 frames, LottieFiles rule) */
  step?: number;
  /** editorial key words drawn in the accent colour (not karaoke: they stay accented) */
  highlight?: string[];
};
const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9%$€']/g, '');
/** Per-word reveal: each word rises 0.3 em and fades in at its spoken time (or an automatic stagger). */
export const WordReveal: React.FC<WordRevealProps> = ({text = 'The weak side decides the possession', words, step = 3, highlight = [], ...p}) => {
  const src = words && words.length ? words.map((w) => w.text).join(' ') : text;
  const b = useTypeBlock({...p, text: src}, {level: 2, intensity: 'standard', maxLines: 3});
  if (b.place.hidden) return null;
  const {fit, frame, fps, inAt, lf, align} = b;
  const total = fit.lines.reduce((s, l) => s + l.split(' ').length, 0);
  const hl = new Set(highlight.map(norm));
  const wd = Math.min(b.mo.inDur, 8);
  let idx = 0;
  return (
    <TextBox box={b.place.box} align={align} style={{...p.style, opacity: 1 - lf.outK, transform: `translateY(${-24 * lf.outK}px)`}}>
      {fit.lines.map((line, li) => (
        <div key={li} style={{...fontCss(b.st, fit.fontSize), display: 'flex', gap: '0.24em', justifyContent: justify(align)}}>
          {line.split(' ').map((w, wi) => {
            const i = idx++;
            const at = words && words[i] ? Math.round(words[i].start * fps) : inAt + stagger(i, total, step);
            const k = ramp(frame, at, wd, b.mo.ease);
            return (
              <span key={wi} style={{display: 'inline-block', opacity: k, transform: `translateY(${(1 - k) * 0.3}em)`, color: hl.has(norm(w)) ? b.palette.accent : undefined}}>{w}</span>
            );
          })}
        </div>
      ))}
    </TextBox>
  );
};

// --------------------------------------------------------------------------------------------- 3 LineReveal
export type LineRevealProps = TypeBaseProps & {
  text?: string;
  /** explicit line breaks (editorial); otherwise the fitter breaks the text */
  lines?: string[];
};
/** Per-line mask from the baseline: each line slides up out of its own clip, staggered (documentary titles). */
export const LineReveal: React.FC<LineRevealProps> = ({text = 'From Spain to Australia', lines, ...p}) => {
  const src = lines && lines.length ? lines.join(' ') : text;
  const b = useTypeBlock({...p, text: src, maxLines: p.maxLines ?? (lines ? lines.length : 3)}, {level: 1, intensity: 'calm', maxLines: 3});
  if (b.place.hidden) return null;
  const {fit, frame, inAt, mo, align} = b;
  // explicit lines keep the editorial break; their size is the fitted size of the longest line
  let rows = fit.lines;
  let size = fit.fontSize;
  if (lines && lines.length) {
    const up = b.st.textTransform === 'uppercase';
    rows = lines.map((l) => (up ? l.toUpperCase() : l));
    const longest = rows.reduce((a, c) => (c.length > a.length ? c : a), '');
    size = fitBox({text: longest, fontFamily: b.st.fontFamily, fontWeight: b.st.fontWeight, letterSpacing: b.st.letterSpacing, maxSize: b.st.fontSize, width: b.place.box.w, height: b.place.box.h / rows.length / b.st.lineHeight, maxLines: 1}, true).fontSize;
  }
  const n = rows.length;
  return (
    <TextBox box={b.place.box} align={align} style={p.style}>
      {rows.map((line, i) => {
        const k = ramp(frame, inAt + stagger(i, n, 5), mo.inDur, mo.ease);
        const o = ramp(frame, (p.outAt ?? 1e9) - mo.outDur - stagger(n - 1 - i, n, 2), mo.outDur, 'exit');
        return (
          <div key={i} style={{overflow: 'hidden', padding: '0.04em 0.03em', margin: '-0.04em -0.03em'}}>
            <div style={{...fontCss(b.st, size), transform: `translateY(${(1 - k) * 110 - o * 110}%)`}}>{line}</div>
          </div>
        );
      })}
    </TextBox>
  );
};

// --------------------------------------------------------------------------------------------- 4 MaskReveal
export type MaskRevealProps = TypeBaseProps & {
  text?: string;
  /** direction the reveal travels */
  direction?: 'up' | 'down' | 'left' | 'right';
  /** thin gold line riding the mask edge, fades when the reveal completes */
  leadingLine?: boolean;
};
/** Clip-path reveal of the whole block in one direction, with an optional thin gold leading line. */
export const MaskReveal: React.FC<MaskRevealProps> = ({text = 'Pick and roll', direction = 'right', leadingLine = true, ...p}) => {
  const b = useTypeBlock({...p, text}, {level: 1, intensity: 'standard', maxLines: 2});
  if (b.place.hidden) return null;
  const {fit, frame, inAt, lf, mo, align} = b;
  const dur = Math.round(mo.inDur * 1.6);
  const k = ramp(frame, inAt, dur, mo.ease);
  const outClip = lf.outK > 0 ? insetReveal(1 - lf.outK, direction) : insetReveal(k, direction);
  const lineO = leadingLine ? Math.min(ramp(frame, inAt, 3, 'linear'), 1 - ramp(frame, inAt + dur - 4, 8, 'exit')) : 0;
  const horiz = direction === 'left' || direction === 'right';
  const edge = direction === 'right' ? k : direction === 'left' ? 1 - k : direction === 'up' ? 1 - k : k;
  return (
    <TextBox box={b.place.box} align={align} style={p.style}>
      <div style={{position: 'relative', display: 'inline-block'}}>
        <div style={{clipPath: outClip}}>
          {fit.lines.map((l, i) => <div key={i} style={fontCss(b.st, fit.fontSize)}>{l}</div>)}
        </div>
        {lineO > 0 && (
          <div style={horiz
            ? {position: 'absolute', top: '-6%', bottom: '-6%', width: 3, left: `calc(${edge * 100}% - 1px)`, background: b.palette.accent, opacity: lineO}
            : {position: 'absolute', left: '-3%', right: '-3%', height: 3, top: `calc(${edge * 100}% - 1px)`, background: b.palette.accent, opacity: lineO}} />
        )}
      </div>
    </TextBox>
  );
};

// --------------------------------------------------------------------------------------------- 13 Lockup
export type LockupProps = Omit<TypeBaseProps, 'level' | 'maxLines'> & {
  title?: string;
  secondary?: string;
  /** auxiliary tag (level 4): source, series, role. Goes UNDER the block (never an eyebrow above the title). */
  tag?: string;
  /** short gold rule between secondary and tag */
  rule?: boolean;
};
/** Title (1) + secondary line (2) + auxiliary tag (4) with the MDS spacing rhythm: the standard way to show main + secondary info. */
export const Lockup: React.FC<LockupProps> = ({title = 'Weak side help', secondary = 'Help, then recover in two steps', tag = 'Coaching Lab', rule = true, ...p}) => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const ok = useFontsReady();
  const palette: Palette = p.palette ?? E2A_PALETTE;
  const intensity = p.intensity ?? 'standard';
  const place = usePlacement(p, defaultBox(width, height, 'upper', 420));
  if (place.hidden) return null;
  const box = place.box;
  const s1 = typeStyle({level: 1, intensity, palette, size: p.size, color: p.color});
  const s2 = typeStyle({level: 2, intensity, palette});
  const s4 = typeStyle({level: 4, intensity, palette});
  const sc = place.scale || 1;
  const f1 = fitBox({text: title.toUpperCase(), fontFamily: s1.fontFamily, fontWeight: s1.fontWeight, letterSpacing: s1.letterSpacing, maxSize: s1.fontSize * sc, width: box.w, maxLines: 2, lineHeight: s1.lineHeight}, ok);
  // secondary never outranks the title: at most 62 % of the fitted title size
  const f2 = secondary ? fitBox({text: secondary.toUpperCase(), fontFamily: s2.fontFamily, fontWeight: s2.fontWeight, letterSpacing: s2.letterSpacing, maxSize: Math.min(s2.fontSize * sc, f1.fontSize * 0.62), width: box.w, maxLines: 2, lineHeight: s2.lineHeight}, ok) : null;
  const f4 = tag ? fitBox({text: tag.toUpperCase(), fontFamily: s4.fontFamily, fontWeight: s4.fontWeight, letterSpacing: s4.letterSpacing, maxSize: Math.min(s4.fontSize, (f2?.fontSize ?? f1.fontSize) * 0.6), width: box.w, maxLines: 1}, ok) : null;
  const mo = typeMotion(intensity, p.ease);
  const inAt = p.inAt ?? 0;
  const out = life(frame, inAt, p.outAt ?? 1e9, mo.inDur, mo.outDur).outK;
  const align = p.align ?? 'left';
  const kT = (i: number) => ramp(frame, inAt + stagger(i, f1.lines.length, 3), mo.inDur, mo.ease);
  const k2 = ramp(frame, inAt + 5, mo.inDur, mo.ease);
  const kR = ramp(frame, inAt + 8, DUR.std, 'enter');
  const k4 = ramp(frame, inAt + 10, DUR.quick, 'enter');
  return (
    <TextBox box={box} align={align} style={{...p.style, opacity: 1 - out, transform: `translateY(${-20 * out}px)`}}>
      {f1.lines.map((l, i) => (
        <div key={i} style={{overflow: 'hidden', padding: '0.05em 0.03em', margin: '-0.05em -0.03em'}}>
          <div style={{...fontCss(s1, f1.fontSize), transform: `translateY(${(1 - kT(i)) * 108}%)`}}>{l}</div>
        </div>
      ))}
      {f2 && (
        <div style={{marginTop: rhythm(1, f1.fontSize), opacity: k2, transform: `translateY(${(1 - k2) * 0.4}em)`}}>
          {f2.lines.map((l, i) => <div key={i} style={{...fontCss(s2, f2.fontSize), color: palette.textSoft === E2A_PALETTE.textSoft ? 'rgba(255,255,255,0.86)' : palette.textSoft}}>{l}</div>)}
        </div>
      )}
      {f4 && (
        <div style={{marginTop: rhythm(2, f2?.fontSize ?? f1.fontSize), display: 'flex', alignItems: 'center', gap: 16, flexDirection: align === 'right' ? 'row-reverse' : 'row'}}>
          {rule && <div style={{width: 44 * kR, height: 3, background: palette.accent}} />}
          <div style={{...fontCss(s4, f4.fontSize), opacity: k4}}>{f4.lines[0]}</div>
        </div>
      )}
    </TextBox>
  );
};

/** helper for galleries/tests: faint outline of a protected or candidate box */
export const DebugBox: React.FC<{box: Box; color?: string; dashed?: boolean; label?: string; opacity?: number}> = ({box, color = C.haze, dashed = true, label, opacity = 1}) => (
  <div style={{position: 'absolute', left: box.x, top: box.y, width: box.w, height: box.h, border: `2px ${dashed ? 'dashed' : 'solid'} ${color}`, opacity}}>
    {label && <div style={{position: 'absolute', left: 8, top: 6, fontFamily: FONT.sub, fontWeight: 600, fontSize: 22, letterSpacing: '0.1em', color, textTransform: 'uppercase'}}>{label}</div>}
  </div>
);
