// E2A MDS — transitions registry. 30 purposeful transitions as custom @remotion/transitions presentations.
// Usage:
//   <TransitionSeries.Transition presentation={T('tr.ball-wipe').make({direction: 'right'})} timing={T('tr.ball-wipe').timing()} />
// Every presentation applies its own easing internally, so timing() is linear; durations are frames at 30 fps.
import {linearTiming} from '@remotion/transitions';
import type {TransitionPresentation, TransitionTiming} from '@remotion/transitions';
import * as W from './p-wipes';
import * as M from './p-masks';
import * as K from './p-camera';
import * as E from './p-editorial';

// eslint-disable-next-line @typescript-eslint/no-explicit-any
type AnyProps = any;
export type TransitionDef = {
  name: string;
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  make: (props?: AnyProps) => TransitionPresentation<any>;
  timing: (dur?: number) => TransitionTiming;
  defaultDur: number;
  purpose: string;
};

const def = (name: string, make: TransitionDef['make'], defaultDur: number, purpose: string): TransitionDef => ({
  name,
  make,
  defaultDur,
  purpose,
  timing: (dur?: number) => linearTiming({durationInFrames: Math.max(2, Math.round(dur ?? defaultDur))}),
});

export const TRANSITIONS: Record<string, TransitionDef> = {
  'tr.ball-wipe': def('Ball wipe', W.ballWipe, 22, 'Same action, next moment: pass -> catch, shot -> result.'),
  'tr.ball-match-cut': def('Ball match cut', M.ballMatchCut, 26, 'One object, two moments: the ball in scene A becomes the ball in scene B.'),
  'tr.through-player': def('Through player', W.throughPlayer, 18, 'A body crossing the lens hides the cut: change angle or place without a visible edit.'),
  'tr.court-lines': def('Court lines', M.courtLines, 30, 'Concept -> court: the idea becomes a place on the floor.'),
  'tr.object-wipe': def('Object wipe', W.objectWipe, 20, 'A recurring object (marker, ball, prop) carries the viewer to the next point.'),
  'tr.shape-morph': def('Shape morph', M.shapeMorph, 26, 'Detail -> context: a small focus grows into the full scene.'),
  'tr.animated-mask': def('Animated mask', W.animatedMask, 24, 'Chapter change: a clean editorial break between sections.'),
  'tr.speed-ramp': def('Speed ramp', K.speedRamp, 20, 'Energy change: calm explanation -> fast action.'),
  'tr.whip-pan': def('Whip pan', K.whipPan, 12, 'Same location, new angle or the next beat; keeps momentum.'),
  'tr.type-wipe': def('Type wipe', W.typeWipe, 30, 'A key word opens the next idea (hook -> explanation).'),
  'tr.real-to-3d': def('Real to 3D', E.realTo3d, 26, 'Real footage <-> 3D/diagram: the scan says "now we analyse it".'),
  'tr.photo-to-video': def('Photo to video', E.photoToVideo, 30, 'Memory -> present: an archive still comes alive.'),
  'tr.tactical-to-real': def('Tactical to real', E.tacticalToReal, 34, 'Diagram -> footage: the drawn read stays over the real play, then fades.'),
  'tr.parallax': def('Parallax', K.parallax, 24, 'Step deeper into the topic: depth push between related scenes.'),
  'tr.layer-slide': def('Layer slide', W.layerSlide, 22, 'Brand beat between segments (weekly news items, list items).'),
  'tr.camera-3d': def('Camera 3D', K.camera3d, 20, 'Turn the page to a parallel point: option A -> option B.'),
  'tr.seamless-zoom': def('Seamless zoom', K.seamlessZoom, 24, 'Go inside a detail: from the whole to the part (court -> player -> decision).'),
  'tr.split-reveal': def('Split reveal', M.splitReveal, 13, 'Open a new section with a short door reveal (0.3-0.5 s). Never during gameplay.'),
  'tr.light-reveal': def('Light reveal', M.lightReveal, 26, 'Spotlight a protagonist, an award or a reveal moment.'),
  'tr.scoreboard-flip': def('Scoreboard flip', E.scoreboardFlip, 24, 'Results, scores and numbers: data update feel.'),
  'tr.team-color': def('Team colour', W.teamColor, 18, 'Switch team, side or club identity (palette via props).'),
  'tr.logo-reveal': def('Logo reveal', M.logoReveal, 30, 'Brand moments only: intro, outro, sponsor/partner beat.'),
  'tr.silhouette': def('Silhouette', M.silhouette, 30, 'Introduce a person: from the idea of a player to the player.'),
  'tr.map-to-place': def('Map to place', M.mapToPlace, 42, 'Travel / location change (Australia <-> Spain, team tours).'),
  'tr.perspective-3d': def('Perspective flip', K.perspective3d, 20, 'Other side of the story: myth -> fact, before -> after.'),
  'tr.type-match-cut': def('Type match cut', E.typeMatchCut, 30, 'One concept across contexts: the word stays, the world changes.'),
  'tr.freeze-frame': def('Freeze frame', E.freezeFrame, 34, 'Stop and mark the key moment before moving on.'),
  'tr.light-sweep': def('Light sweep', W.lightSweep, 20, 'Premium polish between product/brand cards; light, not loud.'),
  'tr.texture-wipe': def('Texture wipe', W.textureWipe, 22, 'Tactile, floor-level change: back to the hardwood, practice segments.'),
  'tr.loop-circle': def('Loop circle', M.loopCircle, 24, 'Close a loop: last frame of a reel matches the first.'),
};

/** Baselines (not counted in the 30): use them by default; reach for a designed transition only with a narrative reason. */
export const BASELINES: Record<string, TransitionDef> = {
  'tr.cut': def('Cut', E.cut, 2, 'Default. Most edits should be cuts.'),
  'tr.crossfade': def('Crossfade', E.crossfade, 12, 'Time passing, soft mood change.'),
};

export const TRANSITION_IDS = Object.keys(TRANSITIONS);

/** Lookup helper: T('tr.ball-wipe').make({...}) / .timing(). Throws on unknown ids so typos fail loudly. */
export const T = (id: string): TransitionDef => {
  const d = TRANSITIONS[id] ?? BASELINES[id];
  if (!d) throw new Error(`Unknown MDS transition id: ${id}`);
  return d;
};

export * from './p-wipes';
export * from './p-masks';
export * from './p-camera';
export * from './p-editorial';
