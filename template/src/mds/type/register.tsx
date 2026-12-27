// MDS v1 — compositions of the 'type' module: MdsTypeGallery (all components in E2A contexts) + MdsTypeHierarchy (still).
import React from 'react';
import {AbsoluteFill, Composition, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Field, GalleryCaption, HalfCourtSVG, Tag} from '../core/primitives';
import {Box, C, FONT} from '../core/tokens';
import type {Subject} from '../core/layout';
import type {Word} from '../core/motion';
import {ramp} from '../core/motion';
import {ImpactTitle, WordReveal, LineReveal, MaskReveal, Lockup, DebugBox} from './titles';
import {DepthTitle, OccludedTitle, PathText, PhotoFillText, ClubColorText, ScenicType, arcPath} from './scenic';
import {CountUpNumber, VoiceScaledText} from './numbers';
import {placeText} from './place';
import {typeStyle} from './style';

const W = 1080;
const H = 1920;

// court drawn by HalfCourtSVG at left 90, width 900 -> 57.69 px per metre, basket-up
const COURT = {left: 90, top: 420, w: 900};
const PXM = COURT.w / 15.6;
const courtPx = (xm: number, ym: number) => ({x: COURT.left + (xm + 7.8) * PXM, y: COURT.top + (ym + 0.3) * PXM});

const Court: React.FC<{opacity?: number}> = ({opacity = 0.32}) => (
  <HalfCourtSVG opacity={opacity} style={{position: 'absolute', left: COURT.left, top: COURT.top, width: COURT.w}} />
);

const Photo: React.FC<{src: string; wash?: number}> = ({src, wash = 0.45}) => (
  <AbsoluteFill>
    <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
    <AbsoluteFill style={{background: C.navyDeep, opacity: wash}} />
  </AbsoluteFill>
);

const FadeTag: React.FC<{at: number; out: number; style: React.CSSProperties; children: React.ReactNode}> = ({at, out, style, children}) => {
  const f = useCurrentFrame();
  const k = Math.min(ramp(f, at, 10), 1 - ramp(f, out - 6, 6, 'exit'));
  return <Tag style={{...style, opacity: k, transform: `translateY(${(1 - k) * 10}px)`}}>{children}</Tag>;
};

// demo narration timings (seconds, relative to the WordReveal Sequence). Not real data: a timing example.
const DEMO_LINE: Word[] = [
  {text: 'The', start: 0.0, end: 0.12}, {text: 'weak', start: 0.14, end: 0.38}, {text: 'side', start: 0.4, end: 0.7},
  {text: 'decides', start: 0.78, end: 1.15}, {text: 'the', start: 1.17, end: 1.25}, {text: 'possession', start: 1.28, end: 1.9},
];

// founders' frames: protected subject boxes (measured on the 1080x1920 frames)
const ADRIA: Subject[] = [
  {kind: 'face', x: 540, y: 735, w: 150, h: 170},
  {kind: 'ball', x: 690, y: 930, w: 150, h: 150},
  {kind: 'player', x: 430, y: 720, w: 430, h: 960},
  {kind: 'rim', x: 330, y: 400, w: 220, h: 130},
];
const ALFRED: Subject[] = [
  {kind: 'face', x: 480, y: 745, w: 140, h: 160},
  {kind: 'player', x: 370, y: 740, w: 360, h: 960},
  {kind: 'rim', x: 330, y: 400, w: 220, h: 130},
];

// ------------------------------------------------------------------ tactical scene data (protected boxes drawn faintly)
const TAC_PLAYERS = [
  {x: 0, y: 7.6, o: true}, {x: -4.6, y: 5.2, o: true}, {x: 5.6, y: 1.2, o: true}, {x: -6.6, y: 0.9, o: true}, {x: 1.2, y: 3.6, o: true},
  {x: 0.4, y: 6.6, o: false}, {x: -3.9, y: 4.5, o: false}, {x: 4.1, y: 2.1, o: false}, {x: -2.6, y: 1.8, o: false}, {x: 1.6, y: 2.4, o: false},
];
const TAC_SUBJECTS: Subject[] = [
  ...TAC_PLAYERS.map((p, i) => {
    const c = courtPx(p.x, p.y);
    return {kind: 'player' as const, id: `p${i}`, x: c.x - 30, y: c.y - 30, w: 60, h: 60};
  }),
  (() => { const c = courtPx(0.45, 7.25); return {kind: 'ball' as const, x: c.x - 16, y: c.y - 16, w: 32, h: 32}; })(),
  (() => { const c = courtPx(0, 1.575); return {kind: 'rim' as const, x: c.x - 30, y: c.y - 30, w: 60, h: 60}; })(),
];
const TAC_SLOTS: Box[] = [
  {x: 110, y: 700, w: 820, h: 130}, // middle of the action: collides
  {x: 110, y: 820, w: 820, h: 130}, // ball area: collides
  {x: 110, y: 1265, w: 820, h: 120}, // below the court: clean
];
const CROWD_SLOTS: Box[] = [{x: 300, y: 560, w: 480, h: 110}];

const TacticalScene: React.FC = () => {
  const f = useCurrentFrame();
  const pl = placeText(TAC_SLOTS, TAC_SUBJECTS, W, H);
  const crowd = placeText(CROWD_SLOTS, TAC_SUBJECTS, W, H);
  const k = ramp(f, 4, 14, 'enter');
  return (
    <Field>
      <Court opacity={0.4} />
      {TAC_PLAYERS.map((p, i) => {
        const c = courtPx(p.x, p.y);
        return <div key={i} style={{position: 'absolute', left: c.x - 22, top: c.y - 22, width: 44, height: 44, borderRadius: 22, opacity: k,
          background: p.o ? C.gold : 'transparent', border: p.o ? 'none' : `5px solid ${C.white}`, boxSizing: 'border-box'}} />;
      })}
      {(() => { const c = courtPx(0.45, 7.25); return <div style={{position: 'absolute', left: c.x - 13, top: c.y - 13, width: 26, height: 26, borderRadius: 13, background: '#E0782F', opacity: k}} />; })()}
      {TAC_SUBJECTS.map((s, i) => <DebugBox key={i} box={s} color="rgba(255,255,255,0.28)" dashed opacity={k} />)}
      {pl.rejected.map((b, i) => <DebugBox key={`r${i}`} box={b} color="rgba(255,255,255,0.35)" label="rejected slot" opacity={ramp(f, 18, 10)} />)}
      {crowd.hidden && <DebugBox box={CROWD_SLOTS[0]} color="rgba(255,255,255,0.35)" label="no clean slot: hidden" opacity={ramp(f, 18, 10)} />}
      <DebugBox box={pl.box} color={C.gold} dashed={false} opacity={0.5 * ramp(f, 26, 10)} />
      <ImpactTitle text="Tag the roller" level={2} intensity="standard" rule={false} inAt={30} slots={TAC_SLOTS} subjects={TAC_SUBJECTS} />
      <ImpactTitle text="Hidden label" level={2} intensity="standard" rule={false} inAt={30} slots={CROWD_SLOTS} subjects={TAC_SUBJECTS} />
    </Field>
  );
};

// ------------------------------------------------------------------ gallery scenes
type Scene = {name: string; note: string; dur: number; el: React.ReactNode};
const SCENES: Scene[] = [
  {name: 'ImpactTitle', note: 'Hook card · punch · scale + mask, no wobble', dur: 100, el: (
    <Field><Court opacity={0.18} /><ImpactTitle text="Read the help" inAt={6} outAt={96} box={{x: 80, y: 560, w: 850, h: 420}} /></Field>
  )},
  {name: 'WordReveal', note: 'Words land on narration timings (Scribe seconds)', dur: 110, el: (
    <Field><Court opacity={0.18} />
      <Sequence from={10} layout="none"><WordReveal words={DEMO_LINE} highlight={['weak', 'side']} size={100} box={{x: 80, y: 600, w: 850, h: 360}} outAt={96} /></Sequence>
    </Field>
  )},
  {name: 'LineReveal', note: 'Documentary title · calm · per-line baseline mask', dur: 115, el: (
    <Field vignette={0.5}>
      <LineReveal lines={['From Spain', 'to Australia']} inAt={8} outAt={110} align="left" box={{x: 80, y: 560, w: 850, h: 330}} />
      <FadeTag at={30} out={104} style={{position: 'absolute', left: 80, top: 920}}>E2A Stories · episode title</FadeTag>
    </Field>
  )},
  {name: 'MaskReveal', note: 'Clip reveal with a thin gold leading line', dur: 95, el: (
    <Field><Court opacity={0.18} /><MaskReveal text="Pick and roll" direction="right" inAt={6} outAt={92} box={{x: 80, y: 620, w: 850, h: 300}} /></Field>
  )},
  {name: 'DepthTitle', note: 'Perspective + stacked extrusion (deep gold to navy)', dur: 110, el: (
    <Field><Court opacity={0.14} /><DepthTitle text="Euro step" inAt={6} outAt={106} box={{x: 90, y: 600, w: 820, h: 380}} /></Field>
  )},
  {name: 'OccludedTitle', note: 'Text behind the subject: plate, type, cut-out', dur: 120, el: (
    <OccludedTitle text="Coaching" inAt={8} outAt={116} box={{x: 64, y: 600, w: W - 64 - 150, h: 360}} />
  )},
  {name: 'PathText', note: 'Type rides the 3-point arc as it draws', dur: 115, el: (
    <Field><Court opacity={0.3} />
      <PathText text="THREE-POINT LINE  ·  6.75 m" caps={false} d={arcPath(courtPx(0, 1.575).x, courtPx(0, 1.575).y, 6.75 * PXM, 168, 12)} inAt={8} outAt={112} offset={50} lift={-22} size={50} />
    </Field>
  )},
  {name: 'PhotoFillText', note: 'Outline draws, photo fills from the baseline', dur: 110, el: (
    <Field><PhotoFillText text="Europe" inAt={6} outAt={106} box={{x: 64, y: 640, w: 866, h: 380}} /></Field>
  )},
  {name: 'ClubColorText', note: 'Two-tone · stripe · outline (concept palettes)', dur: 120, el: (
    <Field>
      <ClubColorText text="Home" mode="twoTone" size={210} inAt={4} outAt={116} box={{x: 80, y: 330, w: 850, h: 230}} />
      <ClubColorText text="Club A" mode="stripe" size={210} colors={{primary: '#2F6FBF', secondary: C.white}} inAt={10} outAt={116} box={{x: 80, y: 600, w: 850, h: 230}} />
      <ClubColorText text="Club B" mode="outline" size={210} colors={{primary: '#E8D9B0', secondary: '#7A1F2B'}} inAt={16} outAt={116} box={{x: 80, y: 870, w: 850, h: 230}} />
      <Tag style={{position: 'absolute', left: 80, right: 230, top: 1150, textAlign: 'center'}} color={C.haze} size={24}>Concept palettes · not real clubs</Tag>
    </Field>
  )},
  {name: 'ScenicType', note: 'Floor-painted type on a perspective court plane', dur: 120, el: (
    <AbsoluteFill><ScenicType text="More than a game" inAt={6} outAt={116} />
      {/* gallery only: shade under the caption so it reads on the floor */}
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 360, background: 'linear-gradient(rgba(6,17,42,0), rgba(6,17,42,0.78))'}} />
    </AbsoluteFill>
  )},
  {name: 'CountUpNumber', note: 'Lands exactly · tabular · units · money · bar', dur: 135, el: (
    <Field><Court opacity={0.1} />
      <CountUpNumber value={6.75} decimals={2} unit="m" label="FIBA three-point distance" source="FIBA Official Basketball Rules"
        bar={{max: 7.24, caption: 'vs 7.24 m at the top of the NBA arc'}} inAt={6} outAt={132} box={{x: 80, y: 300, w: 850, h: 520}} />
      <CountUpNumber value={1250.5} decimals={2} currency="AUD" size={150} label="Camp fee example" sample inAt={34} outAt={132} box={{x: 80, y: 900, w: 850, h: 360}} />
    </Field>
  )},
  {name: 'VoiceScaledText', note: 'Key words scale + weight up when spoken', dur: 100, el: (
    <Field><Court opacity={0.14} />
      <Sequence from={10} layout="none"><VoiceScaledText size={100} emphasis={['corner', 'shooter']} energy={[0.4, 0.6, 0.3, 0.2, 0.9, 1]} box={{x: 80, y: 620, w: 850, h: 360}} outAt={86} /></Sequence>
    </Field>
  )},
  {name: 'Lockup', note: 'Main + secondary + auxiliary, clear of the face', dur: 115, el: (
    <AbsoluteFill><Photo src="mds/type/alfred_court.jpg" wash={0.42} />
      <Lockup title="Weak side help" secondary="Help early, recover on the catch" tag="Coaching Lab" inAt={8} outAt={112}
        slots={[{x: 80, y: 300, w: 850, h: 400}, {x: 80, y: 1000, w: 850, h: 380}, {x: 560, y: 260, w: 370, h: 440}]} subjects={ALFRED} align="left" />
    </AbsoluteFill>
  )},
  {name: 'Placement', note: 'Avoids players, ball, rim · no clean slot = hidden', dur: 140, el: <TacticalScene />},
];
export const TYPE_GALLERY_FRAMES = SCENES.reduce((s, x) => s + x.dur, 0);

const Gallery: React.FC = () => {
  let at = 0;
  return (
    <AbsoluteFill style={{background: C.navy}}>
      {SCENES.map((s, i) => {
        const from = at;
        at += s.dur;
        return (
          <Sequence key={s.name} from={from} durationInFrames={s.dur} name={s.name}>
            {s.el}
            <GalleryCaption index={i + 1} name={s.name} note={s.note} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ hierarchy still
const Annot: React.FC<{y: number; n: number; label: string}> = ({y, n, label}) => (
  <div style={{position: 'absolute', left: 940, top: y, width: 120, display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 4}}>
    <div style={{fontFamily: FONT.display, fontWeight: 700, fontSize: 34, color: C.gold}}>{n}</div>
    <div style={{fontFamily: FONT.sub, fontWeight: 600, fontSize: 18, letterSpacing: '0.12em', color: C.haze, textTransform: 'uppercase'}}>{label}</div>
  </div>
);
const Hierarchy: React.FC = () => {
  const {width} = useVideoConfig();
  const s3 = typeStyle({level: 3});
  return (
    <Field>
      <Court opacity={0.16} />
      <Lockup title="Weak side help" secondary="Help early, recover on the catch" tag="Coaching Lab · rules" inAt={-40} box={{x: 80, y: 300, w: 820, h: 420}} />
      <div style={{position: 'absolute', left: 80, width: width - 230, top: 1290, textAlign: 'center', fontFamily: s3.fontFamily, fontWeight: s3.fontWeight, fontSize: s3.fontSize, lineHeight: s3.lineHeight, color: s3.color, textShadow: s3.textShadow as string}}>
        When the ball swings,<br />sprint back to your man.
      </div>
      <Annot y={330} n={1} label="main" />
      <Annot y={520} n={2} label="secondary" />
      <Annot y={1295} n={3} label="subtitle" />
      <Annot y={640} n={4} label="aux tag" />
      <div style={{position: 'absolute', left: 64, top: 1600, right: 64, fontFamily: FONT.sub, fontWeight: 500, fontSize: 26, color: C.haze}}>
        MDS type hierarchy · 1 main · 2 secondary · 3 subtitles · 4 auxiliary. Safe zone 9:16: top 230, bottom 470, right 150.
      </div>
    </Field>
  );
};

export const TypeCompositions: React.FC = () => (
  <>
    <Composition id="MdsTypeGallery" component={Gallery} durationInFrames={TYPE_GALLERY_FRAMES} fps={30} width={W} height={H} />
    <Composition id="MdsTypeHierarchy" component={Hierarchy} durationInFrames={1} fps={30} width={W} height={H} />
  </>
);
