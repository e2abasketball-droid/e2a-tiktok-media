// E2A_ContentServicesCTA: a short, visual-only B2B call-to-action ("WANT VIDEOS LIKE THIS FOR YOUR ACADEMY OR BRAND?"
// / "DM US 'CONTENT'") that sits over the final moving shot of an E2A video, after the educational payoff.
//
// Two variants:
//   - 'minimal'     (DEFAULT, Version A): headline + gold action directly over the footage, soft navy scrim for contrast.
//   - 'lowerThird'  (Version B): branded lower third (E2A SPORTS eyebrow, gold accent rule, navy plate).
//
// Rules this component enforces by construction:
//   - Visual only (no audio). Never add narration for it.
//   - It lives inside the platform safe area (pro/brand.ts SAFE) and above the subtitle line, never over the IG/TikTok UI.
//   - Gentle motion only (fade + short rise or a clean wipe). No flashing, no scale pops, no long static end card.
//   - It is placed with `from` (seconds) per video: put it AFTER the last tactical payoff, during the outro/replay.
//
// Config lives in config/content-services-cta.json (`contentServicesCTA.*`). Episodes and the overlay composition both
// read it through resolveCTA(), so copy tests (headline/action) never require editing this file.
import React from 'react';
import {AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {BODY, DISPLAY, GOLD, NAVY, SAFE, WHITE} from '../pro/brand';

export type CTAVariant = 'minimal' | 'lowerThird';
export type CTAAnimation = 'fadeRise' | 'slide' | 'fade';

export type ContentServicesCTAProps = {
  enabled?: boolean;
  variant?: CTAVariant;
  /** Main line (white). Use `\n` to force a line break; otherwise it is balanced automatically. */
  headline?: string;
  /** Action line (gold). */
  action?: string;
  /** Small eyebrow for the lower third (brand identity). */
  eyebrow?: string;
  /** Start time in seconds (composition time). */
  from?: number;
  /** Visible time in seconds (including the in-animation). If it runs past the end of the video it is simply cut there. */
  duration?: number;
  animation?: CTAAnimation;
  /** 0..1 opacity of the navy scrim / plate. */
  backgroundOpacity?: number;
  /** 'lower' = bottom edge of the block sits on `bottomY`; 'upper' = top edge sits on `topY`. */
  placement?: 'lower' | 'upper';
  bottomY?: number;
  topY?: number;
  align?: 'left' | 'center';
  colors?: {navy?: string; gold?: string; text?: string};
  /** Multiplies every font size (1 = 1080x1920 defaults). */
  fontScale?: number;
  safe?: {left?: number; right?: number; top?: number; bottom?: number};
};

export const CTA_DEFAULTS: Required<Omit<ContentServicesCTAProps, 'colors' | 'safe'>> & {
  colors: {navy: string; gold: string; text: string};
  safe: {left: number; right: number; top: number; bottom: number};
} = {
  enabled: true,
  variant: 'minimal',
  headline: 'WANT VIDEOS LIKE THIS\nFOR YOUR ACADEMY OR BRAND?',
  action: 'DM US ‘CONTENT’',
  eyebrow: 'E2A SPORTS',
  from: 0,
  duration: 2.6,
  animation: 'fadeRise',
  backgroundOpacity: 0.6,
  placement: 'lower',
  bottomY: 1490,
  topY: 760,
  align: 'center',
  colors: {navy: NAVY, gold: GOLD, text: WHITE},
  fontScale: 1,
  safe: {left: SAFE.left, right: 1080 - SAFE.right, top: SAFE.top, bottom: 1920 - SAFE.bottom},
};

export const resolveCTA = (p: ContentServicesCTAProps = {}) => ({
  ...CTA_DEFAULTS,
  ...p,
  colors: {...CTA_DEFAULTS.colors, ...(p.colors ?? {})},
  safe: {...CTA_DEFAULTS.safe, ...(p.safe ?? {})},
});

const hexA = (hex: string, a: number) => {
  const h = hex.replace('#', '');
  const n = parseInt(h.length === 3 ? h.split('').map((c) => c + c).join('') : h, 16);
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
};

const ease = Easing.bezier(0.22, 1, 0.36, 1); // easeOutQuint-like: fast settle, no bounce

export const E2A_ContentServicesCTA: React.FC<ContentServicesCTAProps> = (props) => {
  const c = resolveCTA(props);
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  if (!c.enabled) return null;

  const f0 = Math.round(c.from * fps);
  const f1 = f0 + Math.round(c.duration * fps);
  const t = frame - f0;
  if (frame < f0 || frame >= f1) return null;

  const IN = 11; // frames
  const OUT = 8;
  const endsWithVideo = f1 >= durationInFrames; // last shot: no exit, the video ends on the readable CTA
  const pin = interpolate(t, [0, IN], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease});
  const pAct = interpolate(t, [5, 5 + IN], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease});
  const pRule = interpolate(t, [3, 3 + 14], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease});
  const pout = endsWithVideo ? 1 : interpolate(frame, [f1 - OUT, f1], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const alpha = Math.min(pin, pout);

  const s = c.fontScale;
  const left = c.safe.left;
  const width = 1080 - c.safe.left - c.safe.right;
  const lines = c.headline.split('\n');
  const isLower = c.placement === 'lower';
  const anchor: React.CSSProperties = isLower ? {bottom: 1920 - c.bottomY} : {top: c.topY};
  const center = c.align === 'center';

  const rise = c.animation === 'fadeRise' ? (1 - pin) * 26 : 0;
  const slideX = c.animation === 'slide' ? (1 - pin) * -60 : 0;

  if (c.variant === 'lowerThird') {
    // VERSION B: branded lower third. Navy plate + gold accent rule; the plate wipes open from the rule.
    const wipe = c.animation === 'fade' ? 1 : pin;
    return (
      <AbsoluteFill style={{pointerEvents: 'none'}}>
        <div style={{position: 'absolute', left, ...anchor, maxWidth: width, opacity: pout, display: 'flex', alignItems: 'stretch'}}>
          <div style={{width: 8 * s, background: c.colors.gold, transform: `scaleY(${pRule})`, transformOrigin: 'bottom', borderRadius: 2}} />
          <div
            style={{
              clipPath: `inset(0 ${(1 - wipe) * 100}% 0 0)`,
              background: `linear-gradient(90deg, ${hexA(c.colors.navy, c.backgroundOpacity + 0.12)} 0%, ${hexA(c.colors.navy, c.backgroundOpacity)} 100%)`,
              padding: `${18 * s}px ${30 * s}px ${20 * s}px ${26 * s}px`,
              boxShadow: '0 10px 30px rgba(0,0,0,0.35)',
            }}
          >
            <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 22 * s, letterSpacing: 5 * s, color: c.colors.gold, opacity: pAct}}>
              {c.eyebrow}
            </div>
            <div style={{fontFamily: DISPLAY, fontSize: 60 * s, lineHeight: 1.04, color: c.colors.text, marginTop: 6 * s, whiteSpace: 'pre'}}>
              {c.headline}
            </div>
            <div style={{fontFamily: DISPLAY, fontSize: 52 * s, lineHeight: 1.05, color: c.colors.gold, marginTop: 6 * s, opacity: pAct, transform: `translateX(${(1 - pAct) * 14}px)`}}>
              {c.action}
            </div>
          </div>
        </div>
      </AbsoluteFill>
    );
  }

  // VERSION A (default): minimal overlay over the footage. A soft navy scrim (radial, no hard box) keeps contrast on
  // any floor colour; the gold rule echoes the E2A title underline.
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <div
        style={{
          position: 'absolute',
          left: center ? 0 : left - 34 * s,
          right: center ? 0 : undefined,
          ...(isLower ? {bottom: 1920 - c.bottomY - 30 * s} : {top: c.topY - 30 * s}),
          width: center ? undefined : width + 60 * s,
          height: 250 * s,
          opacity: alpha * c.backgroundOpacity,
          background: center
            ? `radial-gradient(ellipse 60% 55% at 50% 55%, ${hexA(c.colors.navy, 0.95)} 0%, ${hexA(c.colors.navy, 0.55)} 55%, ${hexA(c.colors.navy, 0)} 100%)`
            : `radial-gradient(ellipse 62% 62% at 34% 55%, ${hexA(c.colors.navy, 0.95)} 0%, ${hexA(c.colors.navy, 0.6)} 52%, ${hexA(c.colors.navy, 0)} 100%)`,
          filter: 'blur(6px)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: center ? 0 : left,
          right: center ? 0 : undefined,
          ...anchor,
          maxWidth: center ? undefined : width,
          textAlign: center ? 'center' : 'left',
          opacity: alpha,
          transform: `translate(${slideX}px, ${rise}px)`,
          textShadow: '0 3px 14px rgba(0,0,0,0.55)',
        }}
      >
        <div style={{fontFamily: DISPLAY, fontSize: 56 * s, lineHeight: 1.06, color: c.colors.text, letterSpacing: 0.4 * s}}>
          {lines.map((l, i) => (
            <div key={i}>{l}</div>
          ))}
        </div>
        <div
          style={{
            height: 5 * s,
            width: 120 * s,
            background: c.colors.gold,
            margin: center ? `${12 * s}px auto ${10 * s}px` : `${12 * s}px 0 ${10 * s}px`,
            transform: `scaleX(${pRule})`,
            transformOrigin: center ? 'center' : 'left',
          }}
        />
        <div
          style={{
            fontFamily: DISPLAY,
            fontSize: 64 * s,
            lineHeight: 1.0,
            color: c.colors.gold,
            letterSpacing: 0.8 * s,
            opacity: pAct,
            transform: `translateY(${(1 - pAct) * 12}px)`,
          }}
        >
          {c.action}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// Transparent overlay composition: lets the pipeline burn the CTA onto an already-rendered master with ffmpeg
// (tools/apply_content_cta.py) without touching the 3D render, the narration or the music.
export const ContentServicesCTAOverlay: React.FC<ContentServicesCTAProps> = (p) => (
  <AbsoluteFill style={{backgroundColor: 'transparent'}}>
    <E2A_ContentServicesCTA {...p} />
  </AbsoluteFill>
);
