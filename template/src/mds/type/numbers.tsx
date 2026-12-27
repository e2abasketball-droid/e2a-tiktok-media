// MDS v1 · type — figures and voice-driven type: CountUpNumber, VoiceScaledText.
import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {C, DUR, E2A_PALETTE, FONT, Palette} from '../core/tokens';
import type {Word} from '../core/motion';
import {ramp, life} from '../core/motion';
import {TypeBaseProps, typeMotion, typeStyle, justify} from './style';
import {TextBox, fontCss, useTypeBlock} from './block';
import {fitBox, useFontsReady} from './fit';
import {defaultBox, usePlacement} from './place';

// --------------------------------------------------------------------------------------------- 11 CountUpNumber
export type Currency = 'EUR' | 'USD' | 'AUD';
const CUR: Record<Currency, string> = {EUR: '€', USD: 'US$', AUD: 'A$'};

/** Format a number with fixed decimals and thousand separators (deterministic, no Intl locale surprises). */
export const formatNumber = (v: number, decimals = 0, thousands = ',', decimal = '.') => {
  const neg = v < 0;
  const [int, frac] = Math.abs(v).toFixed(decimals).split('.');
  const grouped = thousands ? int.replace(/\B(?=(\d{3})+(?!\d))/g, thousands) : int;
  return (neg ? '-' : '') + grouped + (frac ? decimal + frac : '');
};

export type CountUpNumberProps = Omit<TypeBaseProps, 'maxLines'> & {
  value?: number;
  decimals?: number;
  prefix?: string;
  suffix?: string;
  /** small unit after the figure (m, s, %, pts) */
  unit?: string;
  currency?: Currency;
  thousands?: string;
  decimalSep?: string;
  /** secondary line under the figure (what it is) */
  label?: string;
  /** REQUIRED for real data: where the figure comes from (shown as micro text) */
  source?: string;
  /** placeholder figure: shows a visible SAMPLE DATA tag */
  sample?: boolean;
  /** count duration in frames */
  dur?: number;
  /** optional magnitude bar: value / max of the bar width */
  bar?: {max: number; caption?: string};
};
/** Figure that counts up and lands EXACTLY on `value` (tabular numerals, no jitter: width is reserved for the final string). */
export const CountUpNumber: React.FC<CountUpNumberProps> = ({
  value = 6.75, decimals = 2, prefix = '', suffix = '', unit, currency, thousands = ',', decimalSep = '.', label, source, sample = false,
  dur = DUR.dramatic + 15, bar, ...p
}) => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const ok = useFontsReady();
  const palette: Palette = p.palette ?? E2A_PALETTE;
  const intensity = p.intensity ?? 'standard';
  const place = usePlacement(p, defaultBox(width, height, 'upper', 520));
  if (place.hidden) return null;
  const box = place.box;
  const inAt = p.inAt ?? 0;
  const mo = typeMotion(intensity, p.ease);
  const lf = life(frame, inAt, p.outAt ?? 1e9, mo.inDur, mo.outDur, mo.ease);
  const k = ramp(frame, inAt, dur, intensity === 'punch' ? 'punch' : 'enter');
  const shown = k >= 1 ? value : value * k;
  const pre = (currency ? CUR[currency] : '') + prefix;
  const finalStr = pre + formatNumber(value, decimals, thousands, decimalSep) + suffix;
  const nowStr = pre + formatNumber(shown, decimals, thousands, decimalSep) + suffix;
  const sN = typeStyle({level: 1, intensity, palette, size: p.size ?? 230, color: p.color});
  const unitSize = (p.size ?? 230) * 0.36;
  const tnum = 'tabular-nums lining-nums';
  const unitW = unit ? fitBox({text: unit, fontFamily: FONT.display, fontWeight: 700, maxSize: unitSize, width: box.w}, ok).width + unitSize * 0.25 : 0;
  const fN = fitBox({text: finalStr, fontFamily: sN.fontFamily, fontWeight: sN.fontWeight, letterSpacing: '0em', maxSize: sN.fontSize * (place.scale || 1), width: box.w - unitW, maxLines: 1, fontVariantNumeric: tnum}, ok);
  const align = p.align ?? 'left';
  const s2 = typeStyle({level: 2, intensity, palette});
  const fL = label ? fitBox({text: label.toUpperCase(), fontFamily: s2.fontFamily, fontWeight: s2.fontWeight, letterSpacing: s2.letterSpacing, maxSize: Math.min(56, fN.fontSize * 0.3), width: box.w, maxLines: 2, lineHeight: 1}, ok) : null;
  const kL = ramp(frame, inAt + 6, mo.inDur, mo.ease);
  return (
    <TextBox box={box} align={align} valign="top" style={{...p.style, opacity: Math.min(ramp(frame, inAt, 4, 'linear'), 1 - lf.outK)}}>
      <div style={{display: 'flex', alignItems: 'baseline', gap: unitSize * 0.2, transform: `translateY(${(1 - lf.inK) * 30}px)`}}>
        <div style={{...fontCss(sN, fN.fontSize), letterSpacing: '0em', fontVariantNumeric: tnum, width: ok ? fN.width + 2 : undefined, textAlign: 'right', lineHeight: 0.9}}>{nowStr}</div>
        {unit && <div style={{fontFamily: FONT.display, fontWeight: 700, fontSize: Math.min(unitSize, fN.fontSize * 0.36), color: palette.accent}}>{unit}</div>}
      </div>
      {fL && (
        <div style={{marginTop: 18, opacity: kL, transform: `translateY(${(1 - kL) * 14}px)`}}>
          {fL.lines.map((l, i) => <div key={i} style={{...fontCss(s2, fL.fontSize), lineHeight: 1.02}}>{l}</div>)}
        </div>
      )}
      {bar && (
        <div style={{marginTop: 26, width: box.w * 0.92, alignSelf: align === 'center' ? 'center' : align === 'right' ? 'flex-end' : 'flex-start'}}>
          <div style={{height: 10, background: C.hairline, position: 'relative'}}>
            <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: `${Math.min(1, shown / bar.max) * 100}%`, background: palette.accent}} />
          </div>
          {bar.caption && <div style={{marginTop: 10, fontFamily: FONT.sub, fontWeight: 500, fontSize: 26, color: C.mist}}>{bar.caption}</div>}
        </div>
      )}
      {(source || sample) && (
        <div style={{marginTop: 18, display: 'flex', gap: 16, alignItems: 'center', opacity: kL}}>
          {sample && <div style={{fontFamily: FONT.sub, fontWeight: 700, fontSize: 22, letterSpacing: '0.14em', color: C.navy, background: C.goldLight, padding: '4px 10px'}}>SAMPLE DATA</div>}
          {source && <div style={{fontFamily: FONT.sub, fontWeight: 500, fontSize: 24, color: C.haze}}>Source: {source}</div>}
        </div>
      )}
    </TextBox>
  );
};

// --------------------------------------------------------------------------------------------- 12 VoiceScaledText
export type VoiceScaledTextProps = TypeBaseProps & {
  /** narration timings in SECONDS relative to the Sequence */
  words?: Word[];
  /** words to emphasise (matched case/punctuation-insensitive) or word indices */
  emphasis?: (string | number)[];
  /** optional per-word energy 0..1 (e.g. RMS of the voice at that word): scales the emphasis amplitude */
  energy?: number[];
  /** max extra scale for an emphasised word at energy 1 */
  maxScale?: number;
  /** words not yet spoken: 'hidden' (appear when spoken) or 'dim' (visible at low opacity) */
  pending?: 'hidden' | 'dim';
};
const nrm = (s: string) => s.toLowerCase().replace(/[^a-z0-9%$€']/g, '');
const DEMO_WORDS: Word[] = [
  {text: "Don't", start: 0.0, end: 0.22}, {text: 'help', start: 0.24, end: 0.5}, {text: 'off', start: 0.52, end: 0.7},
  {text: 'the', start: 0.72, end: 0.8}, {text: 'corner', start: 0.82, end: 1.2}, {text: 'shooter', start: 1.24, end: 1.75},
];
/** Key words scale and weight up exactly when spoken. Width is reserved at the heavy weight, so lines never reflow. */
export const VoiceScaledText: React.FC<VoiceScaledTextProps> = ({words = DEMO_WORDS, emphasis = ['corner', 'shooter'], energy, maxScale = 0.16, pending = 'dim', ...p}) => {
  const text = words.map((w) => w.text).join(' ');
  const b = useTypeBlock({...p, text}, {level: 2, intensity: 'standard', maxLines: 3, font: {fontWeight: 800}});
  if (b.place.hidden) return null;
  const {fit, frame, fps, lf, align, palette} = b;
  const emph = new Set(emphasis.map((e) => (typeof e === 'number' ? `#${e}` : nrm(e))));
  let idx = 0;
  return (
    <TextBox box={b.place.box} align={align} style={{...p.style, opacity: 1 - lf.outK}}>
      {fit.lines.map((line, li) => (
        <div key={li} style={{display: 'flex', gap: '0.26em', justifyContent: justify(align), ...fontCss(b.st, fit.fontSize), lineHeight: 1.12}}>
          {line.split(' ').map((w, wi) => {
            const i = idx++;
            const wd = words[i];
            const at = wd ? Math.round(wd.start * fps) : 0;
            const isE = emph.has(`#${i}`) || emph.has(nrm(w));
            const e = energy?.[i] ?? 1;
            const appear = ramp(frame, at, 3, 'linear');
            const hit = ramp(frame, at, DUR.micro + 2, 'settle');
            const relax = ramp(frame, at + 8, DUR.std, 'calm');
            const sc = isE ? 1 + maxScale * e * hit - maxScale * e * 0.45 * relax : 1;
            const spoken = frame >= at;
            const op = pending === 'dim' ? 0.32 + 0.68 * appear : appear;
            return (
              <span key={wi} style={{display: 'inline-grid', padding: isE ? `0 ${(1.6 * maxScale * e).toFixed(3)}em` : undefined}}>
                <span style={{gridArea: '1 / 1', visibility: 'hidden', fontWeight: 800}}>{w}</span>
                <span style={{
                  gridArea: '1 / 1', opacity: op, fontWeight: isE && spoken ? 800 : 600, color: isE && spoken ? palette.accent : undefined,
                  transform: `scale(${sc})`, transformOrigin: '50% 80%', textAlign: 'center',
                }}>{w}</span>
              </span>
            );
          })}
        </div>
      ))}
    </TextBox>
  );
};
