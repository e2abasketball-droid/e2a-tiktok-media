// MDS v1 · type — shared plumbing of every type component: hierarchy style + placement + fit + life cycle.
import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {Box, E2A_PALETTE, Level} from '../core/tokens';
import {life} from '../core/motion';
import {Intensity, TypeBaseProps, justify, typeMotion, typeStyle} from './style';
import {useFit} from './fit';
import {defaultBox, usePlacement} from './place';

export type FontOverride = Partial<{fontFamily: string; fontWeight: number; letterSpacing: string; lineHeight: number; textTransform: 'uppercase' | 'none'}>;

export const useTypeBlock = (
  p: TypeBaseProps & {text: string},
  d: {level?: Level; intensity?: Intensity; maxLines?: number; band?: 'top' | 'upper' | 'middle' | 'lower'; bandH?: number; font?: FontOverride; fallbackBox?: Box},
) => {
  const frame = useCurrentFrame();
  const {width, height, fps} = useVideoConfig();
  const level = p.level ?? d.level ?? 1;
  const intensity = p.intensity ?? d.intensity ?? 'standard';
  const palette = p.palette ?? E2A_PALETTE;
  const st = {...typeStyle({level, intensity, palette, size: p.size, color: p.color}), ...(d.font ?? {})};
  const upper = st.textTransform === 'uppercase';
  const text = upper ? p.text.toUpperCase() : p.text;
  const place = usePlacement(p, d.fallbackBox ?? defaultBox(width, height, d.band ?? 'upper', d.bandH ?? 360));
  const fit = useFit({
    text, fontFamily: st.fontFamily, fontWeight: st.fontWeight, letterSpacing: st.letterSpacing,
    maxSize: st.fontSize * (place.scale || 1), minSize: st.fontSize * 0.4, width: place.box.w, height: place.box.h,
    maxLines: p.maxLines ?? d.maxLines ?? (level === 1 ? 2 : 2), lineHeight: st.lineHeight,
  });
  const mo = typeMotion(intensity, p.ease);
  const inAt = p.inAt ?? 0;
  const lf = life(frame, inAt, p.outAt ?? 1e9, mo.inDur, mo.outDur, mo.ease, 'exit');
  const align = p.align ?? 'center';
  return {frame, fps, width, height, level, intensity, palette, st, text, place, fit, mo, lf, inAt, align};
};

/** Absolutely positioned box; content stacked vertically, aligned per `align`, centred vertically by default. */
export const TextBox: React.FC<{box: Box; align: 'left' | 'center' | 'right'; valign?: 'top' | 'center' | 'bottom'; children: React.ReactNode; style?: React.CSSProperties}> = ({box, align, valign = 'center', children, style}) => (
  <div style={{
    position: 'absolute', left: box.x, top: box.y, width: box.w, height: box.h, display: 'flex', flexDirection: 'column',
    alignItems: justify(align), justifyContent: valign === 'top' ? 'flex-start' : valign === 'bottom' ? 'flex-end' : 'center',
    textAlign: align, ...style,
  }}>
    {children}
  </div>
);

/** font CSS of a block at its fitted size (text is already upper-cased by useTypeBlock, so no textTransform). */
export const fontCss = (st: {fontFamily: string; fontWeight: number | string; lineHeight: number; letterSpacing: string; color?: string; textShadow?: string}, size: number): React.CSSProperties => ({
  fontFamily: st.fontFamily, fontWeight: st.fontWeight, fontSize: size, lineHeight: st.lineHeight, letterSpacing: st.letterSpacing,
  color: st.color, textShadow: st.textShadow, whiteSpace: 'nowrap',
});

export const hexMix = (a: string, b: string, t: number) => {
  const pa = parseInt(a.slice(1), 16), pb = parseInt(b.slice(1), 16);
  const ch = (s: number) => Math.round(((pa >> s) & 255) + ((((pb >> s) & 255) - ((pa >> s) & 255)) * t));
  return `#${((ch(16) << 16) | (ch(8) << 8) | ch(0)).toString(16).padStart(6, '0')}`;
};
