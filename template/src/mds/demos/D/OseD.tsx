// MDS DEMO D — "E2A × OSE Barcelona" short documentary motion test (9:16, 17.3 s = V004 0.000-17.300 s).
// Picture + audio = the EXISTING V004 master (local copy, gitignored; founders' real voices, existing mix). MDS adds:
// founder lower thirds (ty.lockup placed with core/layout via `subjects`), a Sydney -> Barcelona world-map insert with the
// computed great-circle distance (sp.world-map, replaces the 5.27-7.47 s wide game shot), a Barcelona location card
// (sp.location-card) and one premium transition (tr.light-reveal) back to footage. V004's own burnt-in titles and
// subtitles stay as they are (subtitle approach = V004's); the insert re-draws V004's caption for its span.
// The whiteboard with minors' names (22.3-23.8 s) is outside this span. No split-screen.
// Subject boxes (px @1080x1920) measured on full-res stills of the master (grid sheets in the README).
import React from 'react';
import {AbsoluteFill, Audio, OffthreadVideo, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {C} from '../../core/tokens';
import {placeAvoiding, Subject} from '../../core/layout';
import {ramp} from '../../core/motion';
import {ImpactTitle, Lockup} from '../../type';
import {CITY, LocationCard, WorldMap} from '../../sports';
import {AbsSeries, Boundary, F, SceneDef} from '../series';

export const DEMO_D_FRAMES = 519; // 17.300 s: "...E2A Spain Team Tours." ends 17.05 s, next word 17.36 s
const SRC = staticFile('mds/demos/D/ose_v004.mp4');

// ---------------------------------------------------------------- protected subjects per shot (measured)
const V004_CAPTION: Subject = {kind: 'text', id: 'v004-caption', x: 120, y: 1420, w: 840, h: 130};
export const SUBJECTS = {
  alfred: [{kind: 'face', id: 'alfred-face', x: 430, y: 756, w: 300, h: 351}, {kind: 'text', id: 'v004-title', x: 180, y: 252, w: 720, h: 330}, V004_CAPTION] as Subject[],
  adria: [{kind: 'face', id: 'adria-face', x: 500, y: 715, w: 215, h: 285}, {kind: 'logo', id: 'banner', x: 690, y: 620, w: 110, h: 300}, V004_CAPTION] as Subject[],
  team: [{kind: 'player', id: 'heads-standing', x: 120, y: 690, w: 900, h: 600}, {kind: 'logo', id: 'banner', x: 175, y: 525, w: 125, h: 215}, {kind: 'rim', id: 'rim', x: 525, y: 715, w: 150, h: 95}, V004_CAPTION] as Subject[],
  marcos: [{kind: 'face', id: 'marcos-face', x: 462, y: 812, w: 100, h: 178}, {kind: 'ball', id: 'ball', x: 400, y: 1150, w: 200, h: 210},
    {kind: 'text', id: 'v004-spain', x: 120, y: 260, w: 840, h: 430}, V004_CAPTION] as Subject[],
};
// candidate boxes for a lower third, in order of preference (core/type placement picks the first clean one)
const LT_SLOTS = [
  {x: 70, y: 1000, w: 320, h: 190}, // left of the speaker's face, well above V004's caption band (y 1420)
  {x: 70, y: 1170, w: 270, h: 180}, // narrow lower-left (seated shot: left of the ball)
  {x: 70, y: 300, w: 380, h: 190}, // top-left
];

// location card (560 x ~390 px) over the team shots 11.0-13.1 s: first clean candidate wins
export const CARD_PLACE = placeAvoiding([
  {x: 380, y: 250, w: 560, h: 390}, // top-right wall
  {x: 70, y: 250, w: 560, h: 390}, // top-left (banner)
  {x: 260, y: 250, w: 560, h: 390},
], SUBJECTS.team, 1080, 1920);

const Footage: React.FC<{t0: number}> = ({t0}) => <OffthreadVideo src={SRC} startFrom={t0} muted style={{width: '100%', height: '100%'}} />;

const LowerThird: React.FC<{name: string; inAt: number; outAt: number; subjects: Subject[]}> = ({name, inAt, outAt, subjects}) => (
  <Lockup title={name} secondary="E2A co-founder" tag="" size={78} slots={LT_SLOTS} subjects={subjects} inAt={inAt} outAt={outAt} intensity="calm"
    style={{textShadow: '0 1px 2px rgba(0,0,0,0.55), 0 2px 12px rgba(0,0,0,0.45)'}} />
);

/** V004 caption look (white, Inter 600, 56 px, y 1440) for the span the map insert covers */
const V004Cap: React.FC<{text: string; from: number; to: number}> = ({text, from, to}) => {
  const f = useCurrentFrame();
  if (f < from || f >= to) return null;
  const k = Math.min(ramp(f, from, 2, 'linear'), 1 - ramp(f, to - 3, 3, 'linear'));
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 1440, textAlign: 'center', opacity: k, fontFamily: '"Inter", sans-serif', fontWeight: 600, fontSize: 56,
      color: C.white, textShadow: '0 1px 2px rgba(0,0,0,0.55), 0 2px 10px rgba(0,0,0,0.35)'}}>{text}</div>
  );
};

const scenes: SceneDef[] = [
  {id: 'open-alfred', from: 0, to: 158, render: (t0) => (
    <AbsoluteFill>
      <Footage t0={t0} />
      <LowerThird name="Alfred" inAt={86 - t0} outAt={156 - t0} subjects={SUBJECTS.alfred} />
    </AbsoluteFill>
  )},
  {id: 'map-insert', from: 158, to: 228, render: (t0) => (
    <AbsoluteFill style={{background: C.navy}}>
      <WorldMap stops={[{name: 'Sydney', at: CITY.SYDNEY, sub: 'Australia'}, {name: 'Barcelona', at: CITY.BARCELONA, sub: 'Spain'}]}
        inAt={158 - t0} legDur={22} fitBox={{x: 110, y: 600, w: 820, h: 380}} source="computed great-circle distance (haversine)" />
      <ImpactTitle text="Thousands of kilometers" inAt={F(5.3) - t0} box={{x: 100, y: 285, w: 880, h: 240}} align="center" />
    </AbsoluteFill>
  )},
  {id: 'adria-to-marcos', from: 228, to: DEMO_D_FRAMES, render: (t0) => (
    <AbsoluteFill>
      <Footage t0={t0} />
      <LowerThird name="Adrià" inAt={238 - t0} outAt={273 - t0} subjects={SUBJECTS.adria} />
      <div style={{position: 'absolute', left: CARD_PLACE.box.x, top: CARD_PLACE.box.y}}>
        <LocationCard name="BARCELONA" country="SPAIN · OSE" at={CITY.BARCELONA} width={560} mapHeight={250} span={9} inAt={332 - t0} outAt={393 - t0} />
      </div>
      <LowerThird name="Marcos" inAt={452 - t0} outAt={514 - t0} subjects={SUBJECTS.marcos} />
    </AbsoluteFill>
  )},
];
// hard cut into the map on the music hit ("thousands", 5.27 s: 2 frames before V004's own cut so its THOUSANDS title never flashes); light reveal back to the founder (Adrià's face)
const cuts: Boundary[] = [null, {id: 'tr.light-reveal', dur: 16, props: {x: 0.56, y: 0.44}}];

const Tail: React.FC = () => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{background: C.ink, opacity: interpolate(f, [DEMO_D_FRAMES - 8, DEMO_D_FRAMES - 1], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}} />;
};

export const MdsDemoDOse: React.FC = () => (
  <AbsoluteFill style={{background: C.ink}}>
    <AbsSeries scenes={scenes} cuts={cuts} />
    <V004Cap text="away from home?" from={F(6.535)} to={221} />
    <Tail />
    <Audio src={SRC} volume={(f) => interpolate(f, [DEMO_D_FRAMES - 9, DEMO_D_FRAMES - 1], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})} />
  </AbsoluteFill>
);
