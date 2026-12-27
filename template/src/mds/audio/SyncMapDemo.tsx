// MDS v1 — MdsSyncMapDemo: every visual event lands on a cue of the syncmap (real Twirl Action voice, 0-15 s).
// Nothing is timed by hand: title, screen marks, stat, curl path, defender highlight and logo read useSyncCue().
import React from 'react';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame} from 'remotion';
import {C, FONT, TRACK, DUR} from '../core/tokens';
import {ramp, life, drawOn, insetReveal, countUp} from '../core/motion';
import {Field, HalfCourtSVG, Logo} from '../core/primitives';
import {SyncMapView} from './SyncMapView';
import {SyncMap, useSyncCue} from './useSyncCue';
import {SubtitleTrack, SubsData} from '../subs/SubtitleTrack';
import syncmapJson from '../../../public/mds/audio/twirl_sync_excerpt.syncmap.json';
import subsJson from '../../../public/mds/audio/twirl_sync_excerpt.subs.json';

const SM = syncmapJson as unknown as SyncMap;
const SUBS = subsJson as unknown as SubsData;
export const SYNC_DEMO_FRAMES = Math.round(SM.meta.duration * 30);

// court: HalfCourtSVG placed at left 60, top 250, width 960 -> 61.5 px per metre, basket-up (half line ends at y ~1148,
// clear of the subtitle band at 1290)
const PXM = 960 / 15.6;
const P = (xm: number, ym: number) => ({x: 540 + xm * PXM, y: 250 + (ym + 0.3) * PXM});
const RIM = P(0, 1.575);
const SPOTS = {
  cutter: P(-1.2, 0.9), s1: P(-3.3, 2.9), s2: P(-4.6, 5.6), handler: P(2.6, 8.0), x1: P(-2.2, 4.0), x2: P(-2.4, 1.1),
};

const Token: React.FC<{x: number; y: number; label: string; defence?: boolean; k?: number}> = ({x, y, label, defence, k = 1}) => (
  <div style={{position: 'absolute', left: x - 30, top: y - 30, width: 60, height: 60, borderRadius: 30, opacity: k,
    border: defence ? `3px solid ${C.mist}` : `4px solid ${C.white}`, background: defence ? 'transparent' : C.navyLift,
    display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONT.display, fontWeight: 700, fontSize: defence ? 26 : 30, color: defence ? C.mist : C.white}}>{label}</div>
);

/** gold ring that lands on a cue frame (scale settles, then fades) */
const HitRing: React.FC<{x: number; y: number; at: number | null; r?: number}> = ({x, y, at, r = 46}) => {
  const f = useCurrentFrame();
  if (at === null || f < at - 2) return null;
  const k = ramp(f, at - 2, DUR.quick, 'settle');
  const fade = 1 - ramp(f, at + 30, DUR.slow, 'exit');
  return <div style={{position: 'absolute', left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: r, border: `4px solid ${C.gold}`,
    transform: `scale(${0.6 + 0.4 * k})`, opacity: Math.min(k, fade)}} />;
};

export const SyncMapDemo: React.FC = () => {
  const f = useCurrentFrame();
  const hitShooter = useSyncCue(SM, 'visual_hit', 0);
  const scene1 = useSyncCue(SM, 'scene_change', 0, 72)!;
  const titleIn = useSyncCue(SM, 'title_in', 0, 145)!;
  const screen = useSyncCue(SM, 'screen', 0, 237)!;
  const stat = useSyncCue(SM, 'stat_reveal', 0, 274)!;
  const basket = useSyncCue(SM, 'basket', 0, 342)!;
  const scene2 = useSyncCue(SM, 'scene_change', 1, 375)!;
  const hitDef = useSyncCue(SM, 'visual_hit', 1);
  const logoIn = useSyncCue(SM, 'logo_in', 0, 422)!;
  const logoOut = useSyncCue(SM, 'logo_out', 0, 448)!;

  // scene 1 -> 2: tokens settle into the stagger set on the first scene change
  const set = ramp(f, scene1, DUR.slow, 'move');
  const cut = SPOTS.cutter;
  const title = life(f, titleIn, scene2 + 4, DUR.std);
  const statL = life(f, stat, scene2 + 4, DUR.quick);
  const marks = (i: number) => ramp(f, screen - 6 + i * 3, DUR.std, 'enter');
  // curl path: drawn over the 40 frames BEFORE the basket cue, lands on the rim exactly at the cue
  const pathK = ramp(f, basket - 40, 40, 'calm');
  const rimHit = ramp(f, basket, DUR.quick, 'settle') * (1 - ramp(f, basket + 24, DUR.std, 'exit'));
  const dimEnd = ramp(f, logoIn - 4, DUR.std, 'calm');
  const logo = life(f, logoIn, logoOut + 8, DUR.std);
  // twirl: the cutter goes up to the first screener, wraps around him and curls back to the rim
  const curl = `M ${cut.x} ${cut.y} C ${cut.x - 40} ${cut.y + 60}, ${SPOTS.s1.x + 40} ${SPOTS.s1.y - 10}, ${SPOTS.s1.x - 22} ${SPOTS.s1.y + 58} C ${SPOTS.s1.x + 30} ${SPOTS.s1.y + 130}, ${RIM.x - 40} ${RIM.y + 140}, ${RIM.x} ${RIM.y + 6}`;

  return (
    <AbsoluteFill style={{background: C.navy}}>
      <Field color={C.navy} vignette={0.32} />
      <AbsoluteFill style={{opacity: 1 - 0.75 * dimEnd}}>
        <HalfCourtSVG stroke={C.white} opacity={0.3 + 0.1 * set} width={0.05} style={{position: 'absolute', left: 60, top: 250, width: 960}} />
        <div style={{position: 'absolute', left: RIM.x - 22, top: RIM.y - 22, width: 44, height: 44, borderRadius: 22, border: `3px solid ${C.gold}`, opacity: rimHit,
          transform: `scale(${1 + 0.5 * rimHit})`}} />
        <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
          <path d={curl} fill="none" stroke={C.gold} strokeWidth={6} strokeLinecap="round" pathLength={1} {...drawOn(pathK, 1)} opacity={pathK > 0 ? 1 : 0} />
          {[SPOTS.s1, SPOTS.s2].map((s, i) => (
            <g key={i} opacity={marks(i)} transform={`translate(${s.x} ${s.y + 38}) scale(${0.6 + 0.4 * marks(i)})`}>
              <line x1={-26} x2={26} y1={0} y2={0} stroke={C.gold} strokeWidth={6} strokeLinecap="round" />
              <line x1={0} x2={0} y1={0} y2={-12} stroke={C.gold} strokeWidth={6} strokeLinecap="round" />
            </g>
          ))}
        </svg>
        <Token x={SPOTS.handler.x} y={SPOTS.handler.y} label="1" />
        <Token x={cut.x} y={cut.y} label="2" />
        <Token x={SPOTS.s1.x} y={SPOTS.s1.y} label="4" k={set} />
        <Token x={SPOTS.s2.x} y={SPOTS.s2.y} label="5" k={set} />
        <Token x={SPOTS.x1.x} y={SPOTS.x1.y} label="X4" defence k={set} />
        <Token x={SPOTS.x2.x} y={SPOTS.x2.y} label="X2" defence />
        <HitRing x={cut.x} y={cut.y} at={hitShooter} />
        <HitRing x={SPOTS.x1.x} y={SPOTS.x1.y} at={hitDef} />
      </AbsoluteFill>

      {/* main information: title lands on title_in, stat chip on stat_reveal */}
      <div style={{position: 'absolute', left: 64, top: 975, opacity: title.k}}>
        <div style={{clipPath: insetReveal(title.inK, 'up'), fontFamily: FONT.display, fontWeight: 800, fontSize: 124, lineHeight: 0.95, color: C.white,
          letterSpacing: TRACK.display, textTransform: 'uppercase', transform: `translateY(${(1 - title.inK) * 30}px)`}}>Twirl action</div>
        <div style={{height: 5, width: 300, background: C.gold, marginTop: 14, transformOrigin: '0 50%', transform: `scaleX(${ramp(f, titleIn + 4, DUR.std, 'enter')})`}} />
        <div style={{marginTop: 26, display: 'flex', alignItems: 'baseline', gap: 14, opacity: statL.k, transform: `translateY(${(1 - statL.inK) * 16}px)`}}>
          <span style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 86, color: C.gold, lineHeight: 1}}>{countUp(f, stat, DUR.quick, 2)}</span>
          <span style={{fontFamily: FONT.sub, fontWeight: 600, fontSize: 40, color: C.white, letterSpacing: TRACK.caps, textTransform: 'uppercase'}}>screens</span>
        </div>
      </div>

      <SubtitleTrack data={SUBS} styleId="sports-minimal" />

      <SyncMapView syncmap={SM} y={1500} h={130} title="Sync map · review layer" />

      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: logo.k}}>
        <div style={{transform: `scale(${0.96 + 0.04 * logo.inK})`}}><Logo h={300} /></div>
      </AbsoluteFill>
      <Audio src={staticFile('mds/audio/twirl_sync_excerpt_mix.m4a')} />

    </AbsoluteFill>
  );
};
