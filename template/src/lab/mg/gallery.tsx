// MGGallery: plays every E2A MG component for ~2.6 s on a neutral court plate with its name (Innovation Lab project 06).
import React from 'react';
import {AbsoluteFill, Composition, Sequence} from 'remotion';
import {MG} from './core';
import {CourtPlate, DEMO_CUTOUT, DEMO_PHOTO, HOOP, dotPx} from './demoPlates';
import {ConceptReveal, IQChallengeIntro, MistakeVsCorrection, SeriesOpener, SurpriseComparison, TwoReadsIntro, VisualQuestion} from './intros';
import {AdvantageBadge, BeforeAfterWipe, DecisionComparison, DefensiveErrorStamp, FreezeWrap, OpenPlayerCallout, PathReveal} from './tactical';
import {CourtLineWipe, MatchCut, ReplayBadge, SlowMoRamp, TypeTransition} from './transitions';
import {CinematicTitle, CutoutFrame, HistoricalTimeline, MapPin, PhotoEntry, PlayerLowerThird, StatCounter} from './documentary';

const D = 2.6;
const dim = <AbsoluteFill style={{background: 'rgba(6,15,34,0.55)'}} />;
const plate = (extra?: React.ReactNode, dark = false) => (<><CourtPlate />{dark ? dim : null}{extra}</>);

type Item = {name: string; family: 'INTRO' | 'TACTICAL' | 'TRANSITION' | 'DOCUMENTARY'; node: React.ReactNode};
const o4 = dotPx('O', '4', 0.6), x4 = dotPx('X', '4', 0.6), x5 = dotPx('X', '5', 0.4), o5 = dotPx('O', '5', 0.4);
export const MG_ITEMS: Item[] = [
  {name: 'IQChallengeIntro', family: 'INTRO', node: plate(<IQChallengeIntro question="X4 helps on the drive. Where does the ball go?" />, true)},
  {name: 'TwoReadsIntro', family: 'INTRO', node: <TwoReadsIntro left="HELP" right="STAY" leftContent={<CourtPlate />} rightContent={<CourtPlate tone="dark" />} />},
  {name: 'SeriesOpener · art', family: 'INTRO', node: plate(<SeriesOpener preset="art" title="THE BACK DOOR" episode="EPISODE 01" />, true)},
  {name: 'SeriesOpener · deadliest', family: 'INTRO', node: plate(<SeriesOpener preset="deadliest" title="HORNS ROLL" episode="EPISODE 04" />, true)},
  {name: 'MistakeVsCorrection', family: 'INTRO', node: plate(<MistakeVsCorrection mistake="BALL WATCHING" correction="SEE MAN AND BALL" />, true)},
  {name: 'VisualQuestion', family: 'INTRO', node: plate(<VisualQuestion question="Who is open?" options={['CORNER', 'WING', 'DUNKER']} reveal={0} />, true)},
  {name: 'ConceptReveal', family: 'INTRO', node: plate(<ConceptReveal concept="ZIPPER CUT" definition="A cut up the lane to catch the ball at the top." />, true)},
  {name: 'SurpriseComparison', family: 'INTRO', node: plate(<SurpriseComparison a={{label: 'DEMO A', value: '0.8'}} b={{label: 'DEMO B', value: '1.2'}} winner="b" kicker="DEMO VALUES" />, true)},
  {name: 'FreezeWrap', family: 'TACTICAL', node: <FreezeWrap freezeAt={0.7} hold={1.3} focus={o4}><CourtPlate /></FreezeWrap>},
  {name: 'PathReveal', family: 'TACTICAL', node: plate(<>
    <PathReveal points={[dotPx('O', '2', 0), [300, 760], [430, 560], [500, 470]]} kind="cut" label="BACK CUT" draw={1.0} />
    <PathReveal points={[dotPx('O', '1', 0), [370, 820], dotPx('O', '2', 0)]} kind="pass" at={1.1} draw={0.5} /></>)},
  {name: 'DecisionComparison', family: 'TACTICAL', node: plate(<DecisionComparison prompt="X4 HELPS. NOW?" options={[{label: 'FORCE THE DRIVE', good: false, why: 'Two defenders waiting'}, {label: 'SKIP TO THE CORNER', good: true, why: 'Corner left open'}]} />, true)},
  {name: 'BeforeAfterWipe', family: 'TACTICAL', node: <BeforeAfterWipe before={<CourtPlate tone="dark" />} after={<CourtPlate />} at={0.7} />},
  {name: 'DefensiveErrorStamp', family: 'TACTICAL', node: plate(<DefensiveErrorStamp at={x4} text="LATE CLOSEOUT" sub="Red = defensive error only" />)},
  {name: 'AdvantageBadge', family: 'TACTICAL', node: plate(<AdvantageBadge at={o5} value="4 v 3" />)},
  {name: 'OpenPlayerCallout', family: 'TACTICAL', node: plate(<OpenPlayerCallout at={o4} nearest={x4} metres={Math.hypot(o4[0] - x4[0], o4[1] - x4[1]) / 72} />)},
  {name: 'MatchCut', family: 'TRANSITION', node: <MatchCut a={plate()} b={<CourtPlate tone="dark" tOffset={2} />} cutAt={1.1} anchorA={dotPx('O', '1', 1.1)} anchorB={dotPx('O', '1', 3.1)} flash />},
  {name: 'CourtLineWipe', family: 'TRANSITION', node: <CourtLineWipe a={<CourtPlate tone="dark" />} b={<CourtPlate />} origin={HOOP} at={0.6} wipe={0.9} />},
  {name: 'TypeTransition', family: 'TRANSITION', node: <TypeTransition a={<CourtPlate tone="dark" />} b={<CourtPlate />} word="READ" at={0.3} />},
  {name: 'SlowMoRamp', family: 'TRANSITION', node: <SlowMoRamp rampAt={0.6} rate={0.25} slowFor={1.0}><CourtPlate /></SlowMoRamp>},
  {name: 'ReplayBadge', family: 'TRANSITION', node: plate(<><ReplayBadge mode="replay" duration={1.3} /><Sequence from={39}><ReplayBadge mode="realtime" duration={1.3} /></Sequence></>)},
  {name: 'PhotoEntry', family: 'DOCUMENTARY', node: <PhotoEntry src={DEMO_PHOTO} mask="wipe" push={{from: 0.9, to: 2.4, scale: 1.04}} caption="One motivated push, max 6 %." credit="Demo placeholder (generated)" />},
  {name: 'CutoutFrame', family: 'DOCUMENTARY', node: plate(<CutoutFrame src={DEMO_CUTOUT} name="PLAYER NAME" tag="POINT GUARD" />, true)},
  {name: 'HistoricalTimeline', family: 'DOCUMENTARY', node: plate(<HistoricalTimeline title="DEMO TIMELINE" items={[{year: '1990', label: 'Milestone one'}, {year: '2001', label: 'Milestone two'}, {year: '2014', label: 'Milestone three'}, {year: '2026', label: 'Milestone four'}]} focus={3} />, true)},
  {name: 'MapPin', family: 'DOCUMENTARY', node: <AbsoluteFill style={{background: MG.navy}}><MapPin pins={[{x: 330, y: 620, label: 'MADRID', sub: 'SPAIN'}, {x: 760, y: 1250, label: 'SYDNEY', sub: 'AUSTRALIA'}]} /></AbsoluteFill>},
  {name: 'StatCounter', family: 'DOCUMENTARY', node: plate(<StatCounter value={41.3} decimals={1} suffix="%" label="DEMO STAT" bar={{max: 50, compare: {value: 33.8, label: 'DEMO COMPARE'}}} source="Demo values, not real data" />, true)},
  {name: 'PlayerLowerThird', family: 'DOCUMENTARY', node: plate(<PlayerLowerThird name="ALEX MORENO" number="7" position="POINT GUARD" team="DEMO ACADEMY" />)},
  {name: 'CinematicTitle', family: 'DOCUMENTARY', node: plate(<CinematicTitle kicker="CHAPTER 2" title="THE EUROPEAN WAY" sub="A demo chapter card" />, true)},
];

const Label: React.FC<{i: number; item: Item}> = ({i, item}) => (
  <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 300, background: 'linear-gradient(180deg, rgba(6,15,34,0) 0%, rgba(6,15,34,0.92) 45%)'}}>
    <div style={{position: 'absolute', left: 60, bottom: 150, fontFamily: MG.body, fontWeight: 800, fontSize: 26, letterSpacing: 6, color: MG.gold}}>
      MG {String(i + 1).padStart(2, '0')} / {MG_ITEMS.length} · {item.family}
    </div>
    <div style={{position: 'absolute', left: 60, bottom: 80, fontFamily: MG.display, fontSize: 60, color: MG.white}}>{item.name}</div>
  </div>
);

export const MG_ITEM_FRAMES = Math.round(D * 30);
export const MGGallery: React.FC = () => (
  <AbsoluteFill style={{background: MG.navyDeep}}>
    {MG_ITEMS.map((it, i) => (
      <Sequence key={i} from={i * MG_ITEM_FRAMES} durationInFrames={MG_ITEM_FRAMES} name={it.name}>
        <AbsoluteFill>{it.node}</AbsoluteFill>
        <Label i={i} item={it} />
      </Sequence>
    ))}
  </AbsoluteFill>
);
/** single component preview: <MGOne index={n}/> */
export const MGOne: React.FC<{index: number}> = ({index}) => {
  const it = MG_ITEMS[Math.max(0, Math.min(MG_ITEMS.length - 1, index))];
  return <AbsoluteFill style={{background: MG.navyDeep}}><AbsoluteFill>{it.node}</AbsoluteFill><Label i={index} item={it} /></AbsoluteFill>;
};

export const MGCompositions: React.FC = () => (
  <>
    <Composition id="MGGallery" component={MGGallery} durationInFrames={MG_ITEMS.length * MG_ITEM_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="MGOne" component={MGOne} durationInFrames={MG_ITEM_FRAMES} fps={30} width={1080} height={1920} defaultProps={{index: 0}} />
  </>
);
