// E2A MG2: FOCUS / EMPHASIS layers. Screen-space, anchored with a Track (static point, keyframes or function of time) so they
// follow a moving player. Owner rules: gold = offence focus, white = defence, red ONLY for a defensive error; one idea at a time.
import React from 'react';
import {AbsoluteFill, useVideoConfig} from 'remotion';
import {MG, SHADOW, durationOf, inOut, prog, useT} from '../mg/core';
import {ptAt, pulseLevel, roleColour, tagSide} from './core2';
import type {Pt, Team, Track} from './core2';

// ---------------------------------------------------------------------------------------------- 1 player highlight
export type PlayerHighlightProps = {at: Track; team?: Team; error?: boolean; label?: string; radius?: number; squash?: number; delay?: number; lift?: number; duration?: number;
  /** opt-in label shift in px (default none = unchanged) */ labelShift?: [number, number]};
/** <PlayerHighlight at={feetTrack} team="O" label="SHOOTER"/> : floor ring at the player's FEET (ellipse squashed for the camera tilt),
 *  a one-shot pulse on entry, a slow rotating gold arc, optional chip above the head. Follows the track every frame. */
export const PlayerHighlight: React.FC<PlayerHighlightProps> = ({at, team = 'O', error = false, label, radius = 62, squash = 0.42, delay = 0, lift = 200, duration = 2.5, labelShift}) => {
  const t = useT();
  const a = inOut(t - delay, duration - delay, 0.15, 0.25);
  if (t < delay || a <= 0) return null;
  const [x, y] = ptAt(at, t);
  const col = roleColour(team, error);
  const e = prog(t, delay, delay + 0.35);
  const pulse = prog(t, delay, delay + 0.7);
  const rx = radius * (0.6 + 0.4 * e), ry = rx * squash;
  const rot = (t - delay) * 70;
  const C = 2 * Math.PI * rx;
  return (
    <AbsoluteFill style={{opacity: a}}>
      <svg width="100%" height="100%" style={{position: 'absolute', inset: 0}}>
        <ellipse cx={x} cy={y} rx={rx} ry={ry} fill={col} opacity={0.18} />
        <ellipse cx={x} cy={y} rx={rx * (1 + 0.9 * pulse)} ry={ry * (1 + 0.9 * pulse)} fill="none" stroke={col} strokeWidth={6} opacity={(1 - pulse) * 0.9} />
        <ellipse cx={x} cy={y} rx={rx + 4} ry={ry + 2} fill="none" stroke="rgba(6,15,34,0.6)" strokeWidth={12} />
        <ellipse cx={x} cy={y} rx={rx} ry={ry} fill="none" stroke={col} strokeWidth={7} />
        <g transform={`translate(${x} ${y}) scale(1 ${squash}) rotate(${rot})`}>
          <circle r={rx + 16} fill="none" stroke={col} strokeWidth={6 / squash * 0.6} strokeDasharray={`${C * 0.18} ${C * 0.32}`} strokeLinecap="round" opacity={0.85} />
        </g>
      </svg>
      {label ? (
        <div style={{position: 'absolute', left: x - 220 + (labelShift?.[0] ?? 0), width: 440, top: y - lift - 56 + (1 - e) * 20 + (labelShift?.[1] ?? 0), textAlign: 'center', opacity: e}}>
          <span style={{fontFamily: MG.body, fontWeight: 900, fontSize: 34, letterSpacing: 3, color: error ? MG.white : MG.navy, background: col, padding: '6px 16px', borderRadius: 8}}>{label}</span>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
export const playerHighlightDuration = (p: Partial<PlayerHighlightProps>, fps = 30) => durationOf(p, 2.5, fps);

// ---------------------------------------------------------------------------------------------- 2 ball highlight
export type BallHighlightProps = {track: Track; trail?: number; radius?: number; color?: string; delay?: number; duration?: number};
/** <BallHighlight track={ballTrack}/> : halo + soft comet trail behind the ball (trail = seconds of history sampled from the track). */
export const BallHighlight: React.FC<BallHighlightProps> = ({track, trail = 0.35, radius = 30, color = MG.gold, delay = 0, duration = 2.5}) => {
  const t = useT();
  const a = inOut(t - delay, duration - delay, 0.12, 0.2);
  if (t < delay || a <= 0) return null;
  const [x, y] = ptAt(track, t);
  const N = 12;
  const hist: Pt[] = Array.from({length: N}, (_, i) => ptAt(track, Math.max(delay, t - (trail * i) / (N - 1))));
  const breathe = 1 + 0.08 * Math.sin(t * 9);
  return (
    <AbsoluteFill style={{opacity: a}}>
      <svg width="100%" height="100%" style={{position: 'absolute', inset: 0}}>
        {hist.slice(1).map((p, i) => (
          <circle key={i} cx={p[0]} cy={p[1]} r={radius * 0.55 * (1 - i / N)} fill={color} opacity={0.32 * (1 - i / N)} />
        ))}
        <circle cx={x} cy={y} r={radius * 1.9 * breathe} fill={color} opacity={0.14} />
        <circle cx={x} cy={y} r={radius * breathe + 5} fill="none" stroke="rgba(6,15,34,0.6)" strokeWidth={10} />
        <circle cx={x} cy={y} r={radius * breathe} fill="none" stroke={color} strokeWidth={6} />
      </svg>
    </AbsoluteFill>
  );
};
export const ballHighlightDuration = (p: Partial<BallHighlightProps>, fps = 30) => durationOf(p, 2.5, fps);

// ---------------------------------------------------------------------------------------------- 3 screen pulse
export type ScreenPulseProps = {beats?: number[]; color?: string; strength?: number; width?: number; decay?: number; duration?: number};
/** <ScreenPulse beats={[0.4, 1.6]}/> : an inner-edge glow that hits on each beat (the exact word of the read) and decays.
 *  Frames the moment without covering the play. Use max 1-2 per reel. */
export const ScreenPulse: React.FC<ScreenPulseProps> = ({beats = [0.3], color = MG.gold, strength = 0.7, width = 70, decay = 0.5}) => {
  const t = useT();
  const k = pulseLevel(t, beats, decay) * strength;
  if (k < 0.01) return null;
  const hex = Math.round(k * 255).toString(16).padStart(2, '0');
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <AbsoluteFill style={{boxShadow: `inset 0 0 ${width}px ${width * 0.35}px ${color}${hex}`}} />
      <AbsoluteFill style={{border: `${Math.max(1, 8 * k)}px solid ${color}`, opacity: k * 0.9}} />
    </AbsoluteFill>
  );
};
export const screenPulseDuration = (p: {duration?: number}, fps = 30) => durationOf(p, 2.0, fps);

// ---------------------------------------------------------------------------------------------- 4 player spotlight
export type PlayerSpotlightProps = {at: Track; radius?: number; squash?: number; dim?: number; beam?: boolean; label?: string; team?: Team; delay?: number; duration?: number};
/** <PlayerSpotlight at={feetTrack} label="THE TRIGGER"/> : theatre spotlight: the frame dims, a soft pool of light at the feet and a faint
 *  beam from the top edge follow the player. Works over 3D plates (single overlay, no re-render of the plate). */
export const PlayerSpotlight: React.FC<PlayerSpotlightProps> = ({at, radius = 170, squash = 0.5, dim = 0.62, beam = true, label, team = 'O', delay = 0, duration = 2.5}) => {
  const t = useT();
  const {width} = useVideoConfig();
  const a = inOut(t - delay, duration - delay, 0.3, 0.3);
  if (t < delay || a <= 0) return null;
  const [x, y] = ptAt(at, t);
  const hy = y - radius * 1.4; // body centre above the feet
  const top = Math.max(0, x - radius * 0.35), topR = Math.min(width, x + radius * 0.35);
  return (
    <AbsoluteFill style={{opacity: a}}>
      <AbsoluteFill style={{background: `radial-gradient(ellipse ${radius * 1.2}px ${radius * 1.9}px at ${x}px ${hy}px, rgba(6,15,34,0) 45%, rgba(6,15,34,${dim}) 100%)`}} />
      {beam ? (
        <AbsoluteFill style={{clipPath: `polygon(${top}px 0px, ${topR}px 0px, ${x + radius}px ${y}px, ${x - radius}px ${y}px)`,
          background: 'linear-gradient(180deg, rgba(255,240,205,0.16) 0%, rgba(255,240,205,0.05) 100%)'}} />
      ) : null}
      <svg width="100%" height="100%" style={{position: 'absolute', inset: 0}}>
        <defs>
          <radialGradient id="spotPool"><stop offset="0" stopColor="rgba(255,236,190,0.55)" /><stop offset="1" stopColor="rgba(255,236,190,0)" /></radialGradient>
        </defs>
        <ellipse cx={x} cy={y} rx={radius} ry={radius * squash * 0.6} fill="url(#spotPool)" />
        <ellipse cx={x} cy={y} rx={radius * 0.55} ry={radius * squash * 0.33} fill="none" stroke={roleColour(team)} strokeWidth={5} opacity={0.9} />
      </svg>
      {label ? (
        <div style={{position: 'absolute', left: x - 260, width: 520, top: hy - radius * 1.1 - 70, textAlign: 'center', fontFamily: MG.display, fontSize: 62,
          color: MG.white, textShadow: SHADOW, opacity: prog(t, delay + 0.2, delay + 0.5)}}>{label}</div>
      ) : null}
    </AbsoluteFill>
  );
};
export const playerSpotlightDuration = (p: Partial<PlayerSpotlightProps>, fps = 30) => durationOf(p, 2.5, fps);

// ---------------------------------------------------------------------------------------------- 5 player isolation
export type PlayerIsolationProps = {children?: React.ReactNode; at: Track; radius?: number; squash?: number; desat?: number; dim?: number; blur?: number; delay?: number; ring?: boolean; duration?: number};
/** <PlayerIsolation at={bodyTrack}><Plate/></PlayerIsolation> : everything except the player turns grey, darker and slightly soft; the
 *  player keeps full colour inside a moving ellipse. Renders the children TWICE: use it on 2D boards / video, not on Tactical3D
 *  (two WebGL canvases) - for 3D use PlayerSpotlight. `at` = body centre. */
export const PlayerIsolation: React.FC<PlayerIsolationProps> = ({children, at, radius = 150, squash = 1.5, desat = 1, dim = 0.45, blur = 2, delay = 0, ring = true, duration = 2.5}) => {
  const t = useT();
  const k = inOut(t - delay, duration - delay, 0.35, 0.3) * (t >= delay ? 1 : 0);
  const [x, y] = ptAt(at, t);
  const rx = radius, ry = radius * squash;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{filter: k > 0 ? `grayscale(${desat * k}) brightness(${1 - dim * k}) blur(${blur * k}px)` : undefined}}>{children}</AbsoluteFill>
      {k > 0 ? <AbsoluteFill style={{clipPath: `ellipse(${rx}px ${ry}px at ${x}px ${y}px)`}}>{children}</AbsoluteFill> : null}
      {k > 0 && ring ? (
        <svg width="100%" height="100%" style={{position: 'absolute', inset: 0, opacity: k}}>
          <ellipse cx={x} cy={y} rx={rx} ry={ry} fill="none" stroke={MG.gold} strokeWidth={4} strokeDasharray="18 12" />
        </svg>
      ) : null}
    </AbsoluteFill>
  );
};
export const playerIsolationDuration = (p: Partial<PlayerIsolationProps>, fps = 30) => durationOf(p, 2.5, fps);

// ---------------------------------------------------------------------------------------------- 6 player tag (follow chip)
export type PlayerTagProps = {at: Track; number?: string; name?: string; team?: Team; error?: boolean; lift?: number; delay?: number; duration?: number};
/** <PlayerTag at={headTrack} number="4" name="SHOOTER"/> : compact number + role chip with a leader line; flips to the left of the player
 *  when the right side would leave the safe area (tagSide). `at` = top of the head. */
export const PlayerTag: React.FC<PlayerTagProps> = ({at, number, name, team = 'O', error = false, lift = 70, delay = 0, duration = 2.5}) => {
  const t = useT();
  const a = inOut(t - delay, duration - delay, 0.2, 0.25);
  if (t < delay || a <= 0) return null;
  const p = ptAt(at, t);
  const w = 60 + (name ? name.length * 22 + 30 : 0) + (number ? 60 : 0);
  const side = tagSide(p, w, 60);
  const ex = p[0] + (side === 'right' ? 60 : -60), ey = p[1] - lift;
  const col = roleColour(team, error);
  const e = prog(t, delay, delay + 0.3);
  return (
    <AbsoluteFill style={{opacity: a}}>
      <svg width="100%" height="100%" style={{position: 'absolute', inset: 0}}>
        <polyline points={`${p[0]},${p[1]} ${ex},${ey}`} fill="none" stroke={col} strokeWidth={4} />
        <circle cx={p[0]} cy={p[1]} r={7} fill={col} />
      </svg>
      <div style={{position: 'absolute', top: ey - 30, left: side === 'right' ? ex : undefined, right: side === 'left' ? 1080 - ex : undefined,
        display: 'flex', alignItems: 'center', height: 60, borderRadius: 10, overflow: 'hidden', transform: `scaleX(${e})`,
        transformOrigin: side === 'right' ? 'left center' : 'right center', boxShadow: '0 4px 14px rgba(0,0,0,.35)'}}>
        {number ? <div style={{background: col, color: error ? MG.white : MG.navy, fontFamily: MG.display, fontSize: 44, padding: '0 16px', height: 60, lineHeight: '60px'}}>{number}</div> : null}
        {name ? <div style={{background: 'rgba(11,28,61,0.92)', color: MG.white, fontFamily: MG.body, fontWeight: 800, fontSize: 32, letterSpacing: 2, padding: '0 18px', height: 60, lineHeight: '60px'}}>{name}</div> : null}
      </div>
    </AbsoluteFill>
  );
};
export const playerTagDuration = (p: Partial<PlayerTagProps>, fps = 30) => durationOf(p, 2.5, fps);
