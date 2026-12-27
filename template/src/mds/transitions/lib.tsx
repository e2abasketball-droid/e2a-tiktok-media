// MDS transitions — shared helpers: types, frame metrics, ids, SVG filters, easing of progress.
import React, {useId} from 'react';
import {AbsoluteFill, useVideoConfig} from 'remotion';
import type {TransitionPresentation, TransitionPresentationComponentProps} from '@remotion/transitions';
import {clamp01} from '../core/motion';

export type Dir = 'left' | 'right' | 'up' | 'down';
export type P = Record<string, unknown>;
export type PC<T extends P> = React.FC<TransitionPresentationComponentProps<T>>;
/**
 * Wrap a presentation so it is an exact identity outside its active window: exiting at p<=0 and entering at p>=1 render
 * the plain scene. Essential because TransitionSeries nests a scene inside BOTH its entering and exiting presentations:
 * a backdrop or a multi-copy effect drawn at rest would cover or duplicate the neighbouring scene.
 */
const cache = new WeakMap<object, unknown>();
export const present = <T extends P>(component: PC<T>, props: T): TransitionPresentation<T> => {
  let wrapped = cache.get(component) as PC<T> | undefined;
  if (!wrapped) {
    const Inner = component;
    const W: PC<T> = (pr) => {
      const rest = (pr.presentationDirection === 'exiting' && pr.presentationProgress <= 0) || (pr.presentationDirection === 'entering' && pr.presentationProgress >= 1);
      if (rest) return <AbsoluteFill>{pr.children}</AbsoluteFill>;
      return <Inner {...pr} />;
    };
    W.displayName = `Mds(${component.displayName ?? component.name ?? 'transition'})`;
    cache.set(component, W);
    wrapped = W;
  }
  return {component: wrapped, props};
};

/** Frame metrics: width, height, portrait flag, diagonal, short side. */
export const useDims = () => {
  const {width: w, height: h} = useVideoConfig();
  return {w, h, portrait: h > w, diag: Math.hypot(w, h), short: Math.min(w, h), long: Math.max(w, h)};
};

/** Stable, CSS-safe id for SVG <clipPath>/<filter> references (React useId contains colons). */
export const useSafeId = (prefix: string) => prefix + useId().replace(/[^a-zA-Z0-9_-]/g, '');

/** progress window: maps p in [a,b] -> 0..1 (clamped) */
export const seg = (p: number, a: number, b: number) => clamp01((p - a) / Math.max(1e-6, b - a));

/** unit vector for a travel direction */
export const dirVec = (d: Dir) => (d === 'right' ? [1, 0] : d === 'left' ? [-1, 0] : d === 'down' ? [0, 1] : [0, -1]) as [number, number];

/** Fill wrapper with optional style. Every presentation renders its scene through this. */
export const Layer: React.FC<{style?: React.CSSProperties; children?: React.ReactNode}> = ({style, children}) => (
  <AbsoluteFill style={style}>{children}</AbsoluteFill>
);

/** Inline SVG holding defs (clipPaths/filters) used by CSS url(#id) references; takes no space. */
export const Defs: React.FC<{children: React.ReactNode}> = ({children}) => (
  <svg width={0} height={0} style={{position: 'absolute'}} aria-hidden>
    <defs>{children}</defs>
  </svg>
);

/** Directional (one-axis) gaussian blur filter. Use with style={{filter:`url(#id)`}}. */
export const DirBlur: React.FC<{id: string; x: number; y?: number}> = ({id, x, y = 0}) => (
  <filter id={id} x="-20%" y="-20%" width="140%" height="140%" colorInterpolationFilters="sRGB">
    <feGaussianBlur stdDeviation={`${Math.max(0, x).toFixed(2)} ${Math.max(0, y).toFixed(2)}`} edgeMode="duplicate" />
  </filter>
);

/** bell curve 0 -> 1 -> 0 over p (peak at `at`) */
export const bell = (p: number, at = 0.5) => (p < at ? p / at : (1 - p) / (1 - at));
/** smoothstep */
export const smooth = (t: number) => {
  const x = clamp01(t);
  return x * x * (3 - 2 * x);
};
