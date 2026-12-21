// MG2Gallery: plays every MG2 component (29 new + 2 improved from ../mg) on neutral generated plates, with name + family.
// Demo props live in MG2_ITEMS[i].props so the selftest validates them against specs.ts. No footage, no real data.
import React from 'react';
import {AbsoluteFill, Composition, Img, Sequence} from 'remotion';
import {MG, SHADOW} from '../mg/core';
import {CourtPlate, DEMO_CUTOUT, DEMO_PHOTO, HOOP, courtPx, dotPx} from '../mg/demoPlates';
import {FreezeWrap} from '../mg/tactical';
import {TwoReadsIntro} from '../mg/intros';
import {BallHighlight, PlayerHighlight, PlayerIsolation, PlayerSpotlight, PlayerTag, ScreenPulse} from './focus';
import {AdvantageMeter, BallTrajectory, CourtZone, DistanceIndicator, MatchupLinks, MovementArrow, NumbersAdvantage, PassLine} from './court';
import {CorrectWrong, GhostCompare} from './compare';
import {DepthOfField, ParallaxStack, SlowMoTreatment, TacticalZoom} from './time';
import {BloomDissolve, ChevronWipe, LetterboxSlit, RealToAnimation, StreakWipe} from './transitions2';
import {ParticleBurst, ParticleField, ScoreBug, SportsLowerThird} from './broadcast';
import type {Family} from './specs';
import type {Pt} from './core2';

type Team = 'O' | 'X';
const centre = (team: Team, id: string) => (t: number) => dotPx(team, id, t);
const feet = (team: Team, id: string) => (t: number): Pt => { const p = dotPx(team, id, t); return [p[0], p[1] + 32]; };
const head = (team: Team, id: string) => (t: number): Pt => { const p = dotPx(team, id, t); return [p[0], p[1] - 34]; };
const dim = <AbsoluteFill style={{background: 'rgba(6,15,34,0.55)'}} />;
const plate = (extra?: React.ReactNode, dark = false) => (<><CourtPlate />{dark ? dim : null}{extra}</>);

/** stand-in for REAL footage (no third-party video in a public repo): the court plate re-framed 1.18x, graded and grained */
const REAL_S = 1.18, REAL_C: Pt = [540, 960];
export const realPt = (p: Pt): Pt => [REAL_C[0] + (p[0] - REAL_C[0]) * REAL_S, REAL_C[1] + (p[1] - REAL_C[1]) * REAL_S];
const FakeFootage: React.FC = () => (
  <AbsoluteFill style={{overflow: 'hidden'}}>
    <AbsoluteFill style={{transform: `scale(${REAL_S})`, transformOrigin: `${REAL_C[0]}px ${REAL_C[1]}px`, filter: 'saturate(0.7) contrast(1.1) sepia(0.25) blur(0.6px)'}}><CourtPlate /></AbsoluteFill>
    <AbsoluteFill style={{backgroundImage: 'repeating-radial-gradient(circle at 30% 40%, rgba(255,255,255,0.05) 0 1px, transparent 1px 3px)', mixBlendMode: 'overlay'}} />
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.45) 100%)'}} />
    <div style={{position: 'absolute', right: 170, top: 236, fontFamily: MG.body, fontWeight: 800, fontSize: 22, letterSpacing: 3, color: 'rgba(255,255,255,0.7)'}}>DEMO PLATE · NOT FOOTAGE</div>
  </AbsoluteFill>
);

// demo ball: O1 dribbles, passes to O4 at 1.0 s (flight 0.6 s)
const ballTrack = (t: number): Pt => {
  const a = dotPx('O', '1', t), b = dotPx('O', '4', t);
  if (t < 1.0) return [a[0] + 20, a[1] + 10 + 18 * Math.abs(Math.sin(t * 7))];
  const k = Math.min(1, (t - 1.0) / 0.6);
  const a1 = dotPx('O', '1', 1.0);
  return [a1[0] + 20 + (b[0] - a1[0] - 20) * k, a1[1] + 10 + (b[1] - a1[1] - 10) * k];
};
const X_ALL = ['1', '2', '3', '4', '5'].map((id) => centre('X', id));
const O_PTS = ['1', '2', '3', '4', '5'].map((id) => dotPx('O', id, 0));
const X_PTS = ['1', '2', '3', '4', '5'].map((id) => dotPx('X', id, 0));
const RIGHT_LOW: Pt[] = [courtPx(3.0, 0), courtPx(7.5, 0), courtPx(7.5, 7.2), courtPx(3.0, 7.2)];

type Item = {name: string; family: Family; seconds?: number; props: Record<string, unknown>; render: (p: Record<string, unknown>) => React.ReactNode};
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const R = (C: React.FC<any>, wrap?: (n: React.ReactNode) => React.ReactNode) => (p: Record<string, unknown>) => (wrap ? wrap(<C {...p} />) : <C {...p} />);
const onPlate = (dark = false) => (n: React.ReactNode) => plate(n, dark);

export const MG2_ITEMS: Item[] = [
  {name: 'PlayerHighlight', family: 'FOCUS', props: {at: feet('O', '4'), team: 'O', label: 'SHOOTER'}, render: R(PlayerHighlight, onPlate())},
  {name: 'BallHighlight', family: 'FOCUS', props: {track: ballTrack, trail: 0.35}, render: R(BallHighlight, onPlate())},
  {name: 'ScreenPulse', family: 'FOCUS', props: {beats: [0.4, 1.5]}, render: R(ScreenPulse, onPlate())},
  {name: 'PlayerSpotlight', family: 'FOCUS', props: {at: feet('O', '5'), label: 'THE ROLLER'}, render: R(PlayerSpotlight, onPlate())},
  {name: 'PlayerIsolation', family: 'FOCUS', props: {at: centre('O', '2'), radius: 110, squash: 1.4}, render: (p) => <PlayerIsolation {...(p as {at: Pt})}><CourtPlate /></PlayerIsolation>},
  {name: 'PlayerTag', family: 'FOCUS', props: {at: head('O', '3'), number: '3', name: 'SHOOTER'}, render: (p) => plate(<><PlayerTag {...(p as {at: Pt})} /><PlayerTag at={head('O', '2')} number="2" name="CUTTER" delay={0.3} /></>)},
  {name: 'MovementArrow', family: 'COURT', props: {points: [dotPx('O', '1', 0), courtPx(1.2, 7.4), courtPx(0.8, 4.2), courtPx(0.3, 2.4)], kind: 'drive', label: 'DRIVE'}, render: (p) => plate(<>
    <MovementArrow {...(p as {points: Pt[]})} />
    <MovementArrow points={[dotPx('O', '2', 0), courtPx(-6.2, 4.0), courtPx(-6.6, 1.2)]} kind="relocate" at={0.4} /></>)},
  {name: 'PassLine', family: 'COURT', props: {from: centre('O', '1'), to: centre('O', '2'), defenders: X_ALL, at: 0.6}, render: R(PassLine, onPlate())},
  {name: 'BallTrajectory', family: 'COURT', props: {from: [dotPx('O', '3', 0)[0], dotPx('O', '3', 0)[1] - 40], to: HOOP, lift: 300, result: 'make', label: 'CASH'}, render: R(BallTrajectory, onPlate())},
  {name: 'DistanceIndicator', family: 'COURT', props: {a: centre('O', '4'), b: centre('X', '4'), tone: 'space', label: 'CLOSEOUT'}, render: R(DistanceIndicator, onPlate())},
  {name: 'AdvantageMeter', family: 'COURT', props: {from: 0, to: 1.5, label: 'ADVANTAGE'}, render: R(AdvantageMeter, onPlate(true))},
  {name: 'NumbersAdvantage', family: 'COURT', props: {zone: RIGHT_LOW, offence: O_PTS, defence: X_PTS, chipY: 1180}, render: R(NumbersAdvantage, onPlate())},
  {name: 'CourtZone', family: 'COURT', props: {shape: {kind: 'ellipse', c: courtPx(3.6, 2.2), rx: 120, ry: 70}, style: 'hatch', label: 'GAP'}, render: R(CourtZone, onPlate())},
  {name: 'MatchupLinks', family: 'COURT', props: {pairs: ['1', '2', '3', '4', '5'].map((id) => ({o: centre('O', id), x: centre('X', id)})), maxGapM: 2.5}, render: R(MatchupLinks, onPlate())},
  {name: 'GhostCompare', family: 'COMPARE', seconds: 4.2, props: {
    a: plate(<MovementArrow points={[dotPx('O', '1', 0), courtPx(0.6, 6), courtPx(0.4, 3.2)]} kind="drive" label="FORCE IT" duration={1.6} />),
    ghostLayer: <MovementArrow points={[dotPx('O', '1', 0), courtPx(0.6, 6), courtPx(0.4, 3.2)]} kind="drive" label="FORCE IT" duration={2.4} />,
    b: plate(<PassLine from={centre('O', '1')} to={centre('O', '3')} defenders={X_ALL} at={0.4} duration={2.4} />),
    switchAt: 1.3, labels: ['OPTION A', 'OPTION B']}, render: R(GhostCompare)},
  {name: 'CorrectWrong', family: 'COMPARE', seconds: 4.2, props: {
    wrong: plate(<MovementArrow points={[dotPx('O', '1', 0), courtPx(0.6, 6), courtPx(0.4, 3.4)]} kind="drive" duration={1.5} />),
    right: plate(<PassLine from={centre('O', '1')} to={centre('O', '3')} defenders={X_ALL} at={0.3} duration={2.2} />),
    switchAt: 1.0, why: 'Two defenders wait inside: move it.'}, render: R(CorrectWrong)},
  {name: 'SlowMoTreatment', family: 'TIME', props: {rate: 0.4}, render: (p) => <SlowMoTreatment {...p}><CourtPlate /></SlowMoTreatment>},
  {name: 'TacticalZoom', family: 'TIME', props: {focus: centre('O', '4'), scale: 1.35, label: 'THE READ'}, render: (p) => <TacticalZoom {...(p as {focus: Pt})}><CourtPlate /></TacticalZoom>},
  {name: 'DepthOfField', family: 'TIME', props: {focusY: dotPx('O', '1', 0)[1], rackTo: dotPx('O', '4', 1)[1], rackAt: 1.0}, render: (p) => <DepthOfField {...p}><CourtPlate /></DepthOfField>},
  {name: 'ParallaxStack', family: 'TIME', props: {layers: [
    {node: <CourtPlate tone="dark" players={false} />, depth: 0.2},
    {node: <Img src={DEMO_CUTOUT} style={{position: 'absolute', left: 300, top: 560, height: 900}} />, depth: 0.6},
    {node: <div style={{position: 'absolute', top: 1260, left: 0, right: 0, textAlign: 'center', fontFamily: MG.display, fontSize: 120, color: MG.white, textShadow: SHADOW}}>THE GENERAL</div>, depth: 1},
  ]}, render: R(ParallaxStack)},
  {name: 'StreakWipe', family: 'TRANSITION', props: {a: <CourtPlate tone="dark" />, b: <CourtPlate />, at: 1.0}, render: R(StreakWipe)},
  {name: 'ChevronWipe', family: 'TRANSITION', props: {a: <CourtPlate tone="dark" />, b: <CourtPlate />, at: 1.0, dir: 'up'}, render: R(ChevronWipe)},
  {name: 'BloomDissolve', family: 'TRANSITION', props: {a: <Img src={DEMO_PHOTO} style={{width: 1080, height: 1920}} />, b: <CourtPlate />, at: 0.9}, render: R(BloomDissolve)},
  {name: 'LetterboxSlit', family: 'TRANSITION', props: {a: <CourtPlate />, b: <CourtPlate tone="dark" />, at: 0.6, title: 'CHAPTER 2'}, render: R(LetterboxSlit)},
  {name: 'RealToAnimation', family: 'TRANSITION', props: {real: <FakeFootage />, anim: <CourtPlate tone="dark" />, at: 1.0,
    anchors: [{real: realPt(dotPx('O', '1', 1.2)), anim: dotPx('O', '1', 1.2), label: '1'}, {real: realPt(dotPx('O', '4', 1.2)), anim: dotPx('O', '4', 1.2), label: '4'}]}, render: R(RealToAnimation)},
  {name: 'SportsLowerThird', family: 'BROADCAST', props: {variant: 'topic', kicker: 'KEY CONCEPT', title: 'WEAK-SIDE TAG', sub: 'Who helps the helper?'}, render: R(SportsLowerThird, onPlate())},
  {name: 'ScoreBug', family: 'BROADCAST', props: {home: {abbr: 'E2A', score: 62, events: [{t: 1.1, pts: 3}], accent: true}, away: {abbr: 'DEMO', score: 63}, period: 'Q4', clock: 58.4, shotClock: 14, possession: 'home'}, render: R(ScoreBug, onPlate())},
  {name: 'ParticleField', family: 'PARTICLES', props: {kind: 'dust', count: 46, seed: 7}, render: (p) => <><CourtPlate tone="dark" players={false} /><ParticleField {...p} />
    <div style={{position: 'absolute', top: 820, left: 0, right: 0, textAlign: 'center', fontFamily: MG.display, fontSize: 130, color: MG.white, textShadow: SHADOW}}>MORE THAN A GAME</div></>},
  {name: 'ParticleBurst', family: 'PARTICLES', props: {at: HOOP, time: 0.4}, render: (p) => plate(<><ParticleBurst {...(p as {at: Pt})} /><ParticleBurst at={dotPx('O', '4', 1.5)} time={1.5} seed={9} count={20} /></>)},
  {name: 'FreezeWrap+ (improved)', family: 'TIME', props: {freezeAt: 0.6, hold: 1.5, focus: dotPx('O', '4', 0.6), push: 1.06, flash: true, desaturate: 0.8}, render: (p) => <FreezeWrap {...(p as {freezeAt: number})}><CourtPlate /></FreezeWrap>},
  {name: 'TwoReadsIntro (sequential)', family: 'COMPARE', props: {left: 'HELP', right: 'STAY', leftContent: <CourtPlate />, rightContent: <CourtPlate tone="dark" />, mode: 'sequential', contentFade: false}, render: R(TwoReadsIntro)},
];
/** spec name of a gallery item (strip the "(improved)" suffixes) */
export const specName = (n: string) => n.replace(/\+? ?\(.*\)$/, '').replace(/\+$/, '').trim();

const FPS = 30;
export const itemFrames = (it: Item) => Math.round((it.seconds ?? 2.6) * FPS);
export const MG2_STARTS = MG2_ITEMS.reduce<number[]>((acc, it, i) => (acc.push(i ? acc[i - 1] + itemFrames(MG2_ITEMS[i - 1]) : 0), acc), []);
export const MG2_TOTAL = MG2_STARTS[MG2_STARTS.length - 1] + itemFrames(MG2_ITEMS[MG2_ITEMS.length - 1]);

const Label: React.FC<{i: number; item: Item}> = ({i, item}) => (
  <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 300, background: 'linear-gradient(180deg, rgba(6,15,34,0) 0%, rgba(6,15,34,0.92) 45%)'}}>
    <div style={{position: 'absolute', left: 60, bottom: 150, fontFamily: MG.body, fontWeight: 800, fontSize: 30, letterSpacing: 6, color: MG.gold}}>
      MG2 {String(i + 1).padStart(2, '0')} / {MG2_ITEMS.length} · {item.family}
    </div>
    <div style={{position: 'absolute', left: 60, bottom: 76, fontFamily: MG.display, fontSize: 64, color: MG.white}}>{item.name}</div>
  </div>
);

export const MG2Gallery: React.FC = () => (
  <AbsoluteFill style={{background: MG.navyDeep}}>
    {MG2_ITEMS.map((it, i) => (
      <Sequence key={i} from={MG2_STARTS[i]} durationInFrames={itemFrames(it)} name={it.name}>
        <AbsoluteFill>{it.render(it.props)}</AbsoluteFill>
        <Label i={i} item={it} />
      </Sequence>
    ))}
  </AbsoluteFill>
);
/** single component preview: <MG2One index={n}/> */
export const MG2One: React.FC<{index: number}> = ({index}) => {
  const i = Math.max(0, Math.min(MG2_ITEMS.length - 1, index));
  const it = MG2_ITEMS[i];
  return <AbsoluteFill style={{background: MG.navyDeep}}><AbsoluteFill>{it.render(it.props)}</AbsoluteFill><Label i={i} item={it} /></AbsoluteFill>;
};

export const MG2Compositions: React.FC = () => (
  <>
    <Composition id="MG2Gallery" component={MG2Gallery} durationInFrames={MG2_TOTAL} fps={FPS} width={1080} height={1920} />
    <Composition id="MG2One" component={MG2One} durationInFrames={Math.round(4.2 * FPS)} fps={FPS} width={1080} height={1920} defaultProps={{index: 0}} />
  </>
);
