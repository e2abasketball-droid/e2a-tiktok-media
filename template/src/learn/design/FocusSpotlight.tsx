// P02 AUTO FOCUS SPOTLIGHT (comprehension, cinematic lighting, depth). Problem: in a 10-player wide shot the eye does not know
// where to look; the gold 3D ring that marks the key player is small at phone size. Solution: a soft screen-space light falloff
// centred on the player the edit ALREADY marks (the live `ring` overlays of the shot), sized from the player's projected
// height, so the periphery drops ~35-45 % in luminance and the ringed player becomes the brightest area. Zero new data:
// the target comes from the shot's own ov3; it reuses the engine's FocusVignette (src/t3d/screen3d.tsx, unchanged).
// Not a tactical overlay (it adds no shape), so it does not count toward the "max 2 tactical overlays" rule.
import React from 'react';
import {FocusVignette} from '../../t3d/screen3d';
import {playerScreen, useLearnClock} from './clock';
import type {EpisodeLike} from './clock';
import {spotTarget} from './pure';
import type {SpotlightOpts} from './pure';
export {spotTarget} from './pure';
export type {SpotlightOpts} from './pure';


export const FocusSpotlight: React.FC<{episode: EpisodeLike; opts?: SpotlightOpts}> = ({episode, opts = {}}) => {
  const ck = useLearnClock(episode);
  let tgt: {player: string; from: number; to: number} | null = null;
  if (opts.manual) {
    const m = opts.manual.find((x) => ck.t >= x.from && ck.t < x.to);
    if (m) tgt = {player: m.player, from: m.from - ck.laid.start, to: m.to - ck.laid.start};
  } else tgt = spotTarget(ck.laid.shot, ck.lt, ck.toLocal, ck.laid.end - ck.laid.start, opts);
  if (!tgt || ck.laid.shot.split) return null;
  const c = playerScreen(ck.project, ck.play, tgt.player, ck.pt, 1.0);
  const top = playerScreen(ck.project, ck.play, tgt.player, ck.pt, 2.0);
  const bot = playerScreen(ck.project, ck.play, tgt.player, ck.pt, 0.0);
  if (!c || !c.visible || !top || !bot) return null;
  const hPx = Math.max(60, Math.abs(bot.y - top.y));
  return <FocusVignette x={c.x} y={c.y} age={ck.lt - tgt.from} dur={tgt.to - tgt.from} r={hPx * (opts.radiusK ?? 1.0)} strength={opts.strength ?? 0.4} />;
};
