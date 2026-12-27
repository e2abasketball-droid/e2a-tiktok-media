// MDS v1 · type — hierarchy styles and motion presets for kinetic typography.
// Four levels, never more: 1 main information > 2 secondary > 3 subtitles > 4 auxiliary (tags, sources).
// Intensity changes rhythm and scale, never the hierarchy: a 'punch' level-2 line is still smaller than a 'calm' level 1.
import type React from 'react';
import {C, DUR, E2A_PALETTE, EaseName, FONT, Level, Palette, TRACK, TYPE, exitOf} from '../core/tokens';
import type {Box} from '../core/tokens';
import type {Subject} from '../core/layout';

export type Intensity = 'calm' | 'standard' | 'punch';
export type Align = 'left' | 'center' | 'right';

/** Props shared by every type component. Timing is in frames relative to the component's own <Sequence>. */
export type TypeBaseProps = {
  /** frame where the entrance starts (default 0) */
  inAt?: number;
  /** frame where the element is fully gone (exit ends here). Omit to stay until the Sequence ends. */
  outAt?: number;
  intensity?: Intensity;
  level?: Level;
  palette?: Palette;
  /** fixed box for the text (px in the composition). Wins over `slots`. */
  box?: Box;
  /** candidate boxes, in order of preference; the first one clear of `subjects` is used */
  slots?: Box[];
  /** protected areas (ball, players, rim, faces, advantage): text never covers them */
  subjects?: Subject[];
  /** respect the 9:16 / 16:9 UI safe zone when choosing a slot (default true) */
  respectSafe?: boolean;
  /** override the MDS ease picked by `intensity` */
  ease?: EaseName;
  align?: Align;
  /** override the text colour (default palette.text, level 4 palette.accent) */
  color?: string;
  /** override the maximum font size in px (the fitter may still shrink it) */
  size?: number;
  /** max lines the fitter may use (default 1 for level 1 impact words, 2 otherwise) */
  maxLines?: number;
  style?: React.CSSProperties;
};

const INTENSITY_SCALE: Record<Intensity, Record<Level, number>> = {
  calm: {1: 0.86, 2: 0.94, 3: 1, 4: 1},
  standard: {1: 1, 2: 1, 3: 1, 4: 1},
  punch: {1: 1.42, 2: 1.04, 3: 1, 4: 1},
};

/** CSS for one hierarchy level. Pure, so it is safe to call in render. */
export const typeStyle = ({
  level = 1,
  intensity = 'standard',
  palette = E2A_PALETTE,
  size,
  color,
}: {level?: Level; intensity?: Intensity; palette?: Palette; size?: number; color?: string} = {}): React.CSSProperties & {fontSize: number; fontFamily: string; fontWeight: number; lineHeight: number; letterSpacing: string} => {
  const k = INTENSITY_SCALE[intensity][level];
  switch (level) {
    case 1:
      return {
        fontFamily: FONT.display, fontWeight: 800, fontSize: size ?? Math.round(TYPE.h1 * k), lineHeight: 0.9,
        letterSpacing: TRACK.display, textTransform: 'uppercase', color: color ?? palette.text,
      };
    case 2:
      return {
        fontFamily: FONT.display, fontWeight: 600, fontSize: size ?? Math.round(72 * k), lineHeight: 1.0,
        letterSpacing: '0.01em', textTransform: 'uppercase', color: color ?? palette.text,
      };
    case 3:
      return {
        fontFamily: FONT.sub, fontWeight: 600, fontSize: size ?? TYPE.sub, lineHeight: 1.12,
        letterSpacing: '0em', textTransform: 'none', color: color ?? C.white,
        textShadow: '0 2px 10px rgba(6,17,42,0.55)',
      };
    default:
      return {
        fontFamily: FONT.sub, fontWeight: 700, fontSize: size ?? 32, lineHeight: 1.1,
        letterSpacing: TRACK.label, textTransform: 'uppercase', color: color ?? palette.accent,
      };
  }
};

/** Rhythm per intensity: entrance duration, ease, exit duration and travel (px) of the reveal. */
export const typeMotion = (intensity: Intensity = 'standard', ease?: EaseName) => {
  const m = {
    calm: {inDur: DUR.slow, ease: 'calm' as EaseName, travel: 0.35},
    standard: {inDur: DUR.std, ease: 'enter' as EaseName, travel: 0.6},
    punch: {inDur: DUR.quick + 2, ease: 'punch' as EaseName, travel: 1},
  }[intensity];
  return {...m, ease: ease ?? m.ease, outDur: exitOf(m.inDur)};
};

/** Vertical rhythm for stacked levels (Lockup): gap after a line of `size` px of the given level. */
export const rhythm = (level: Level, size: number) => Math.round(size * (level === 1 ? 0.16 : level === 2 ? 0.34 : 0.4));

export const justify = (a: Align) => (a === 'left' ? 'flex-start' : a === 'right' ? 'flex-end' : 'center');
