// MDS photo — gallery composition (9:16, ~41 s). INTERNAL DEMO: uses founders' frames and the owner-uploaded 1922
// archive photo from the project folder, rebuilt locally by `python3 -I tools/mds/photo_layers.py demo-assets`
// (gitignored: people / archive images are not committed to the public repo). Never publish this gallery.
import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame} from 'remotion';
import {C, DUR, FONT, TRACK, TYPE} from '../core/tokens';
import {ramp} from '../core/motion';
import {Field, GalleryCaption, Logo, Tag} from '../core/primitives';
import {layersFromStem, PhotoLayers} from './layers';
import {
  ArchivePhoto,
  Collage,
  EditorialPhoto,
  FocusPull,
  GraphicsAroundSubject,
  LightSweepPhoto,
  ParallaxPhoto,
  PhotoCompare,
  PhotoStack,
  PhotoTransition,
  PortraitSwap,
} from './components';

const DIR = 'mds/photo/local';
// values copied from the <name>.json files written by photo_layers.py
export const DEMO_A: PhotoLayers = layersFromStem(DIR, 'founder-a', {aspect: 0.5625, subjectBox: [0.3407, 0.3833, 0.2769, 0.4932], headBox: [0.3407, 0.3833, 0.2769, 0.0693]});
export const DEMO_B: PhotoLayers = layersFromStem(DIR, 'founder-b', {aspect: 0.5625, subjectBox: [0.4074, 0.4021, 0.4065, 0.4964], headBox: [0.4074, 0.4021, 0.4065, 0.0693]});
export const DEMO_ARCHIVE: PhotoLayers = layersFromStem(DIR, 'archive-1922', {aspect: 1200 / 675, subjectBox: [0.02, 0.4133, 0.9125, 0.5481]});
export const ARCHIVE_CREDIT = 'Archive photo, 1922 · owner upload · rights unverified';

const FA = {scale: 1.3, cx: 0.48, cy: 0.6};
const FB = {scale: 1.25, cx: 0.6, cy: 0.62};

export const PHOTO_SEG = 95;
const INTRO = 45;
const OUTRO = 45;

type Seg = {name: string; note: string; el: React.ReactNode};
const SEGS: Seg[] = [
  {name: 'Parallax photo', note: 'plate, subject and blur at different depths; no zoom', el: <ParallaxPhoto photo={DEMO_A} framing={FA} drift={{x: 44, y: -10}} dof={4} />},
  {name: 'Light sweep', note: 'warm light crosses plate, rim light on the cutout', el: <LightSweepPhoto photo={DEMO_B} framing={FB} at={10} sweepDur={60} />},
  {name: 'Editorial photo', note: 'type behind the subject, rule and caption in front', el: <EditorialPhoto photo={DEMO_A} framing={{scale: 1.3, cx: 0.3, cy: 0.6}} word="FOUNDERS" />},
  {name: 'Graphics around subject', note: 'rings pass behind and in front of the cutout', el: <GraphicsAroundSubject photo={DEMO_B} framing={FB} />},
  {name: 'Focus pull · layers', note: 'rack focus from the court to the coach', el: <FocusPull photo={DEMO_A} framing={FA} from="background" at={30} pullDur={24} />},
  {name: 'Focus pull · regions', note: 'sharp window travels between two points', el: <FocusPull photo={DEMO_B} framing={FB} mode="regions" regions={[{x: 0.42, y: 0.2, r: 0.3}, {x: 0.6, y: 0.5, r: 0.42}]} at={28} pullDur={26} />},
  {name: 'Portrait swap', note: 'diagonal mask between two portraits', el: <PortraitSwap a={DEMO_A} b={DEMO_B} framingA={FA} framingB={FB} at={34} />},
  {name: 'Photo transition', note: 'depth-split push: plates first, subjects last', el: <PhotoTransition a={DEMO_B} b={DEMO_A} framingA={FB} framingB={FA} at={36} />},
  {
    name: 'Photo stack',
    note: 'prints land and settle',
    el: <PhotoStack photos={[{file: DEMO_A.full!, aspect: 0.5625}, {file: DEMO_B.full!, aspect: 0.5625}, {file: DEMO_ARCHIVE.full!, aspect: DEMO_ARCHIVE.aspect, caption: '1922'}]} />,
  },
  {name: 'Collage', note: 'asymmetric grid built with mask reveals', el: <Collage files={[DEMO_ARCHIVE.full!, DEMO_A.full!, DEMO_B.full!]} layout="asym3" />},
  {name: 'Photo compare', note: 'slider between two photos (photos only, never gameplay)', el: <PhotoCompare a={{file: DEMO_A.full!, label: 'Photo A'}} b={{file: DEMO_B.full!, label: 'Photo B'}} />},
  {name: 'Archive photo', note: 'tone, grain, paper, caption and mandatory credit', el: <ArchivePhoto photo={DEMO_ARCHIVE} year="1922" caption="Basketball in Catalonia, played outdoors on dirt" credit={ARCHIVE_CREDIT} />},
];

export const PHOTO_GALLERY_FRAMES = INTRO + SEGS.length * PHOTO_SEG + OUTRO;

const Card: React.FC<{title: string; sub: string; inAt?: number}> = ({title, sub, inAt = 0}) => {
  const f = useCurrentFrame();
  const k = ramp(f, inAt, DUR.slow, 'enter');
  return (
    <Field>
      <div style={{position: 'absolute', left: 64, right: 150, top: 760, opacity: k, transform: `translateY(${(1 - k) * 24}px)`}}>
        <Tag>Motion Design System v1</Tag>
        <div style={{fontFamily: FONT.display, fontWeight: 800, fontSize: TYPE.h1, lineHeight: 0.92, color: C.white, marginTop: 18, letterSpacing: TRACK.display}}>{title}</div>
        <div style={{fontFamily: FONT.sub, fontWeight: 500, fontSize: 34, color: C.mist, marginTop: 22}}>{sub}</div>
      </div>
      <div style={{position: 'absolute', left: 64, top: 250, opacity: k}}>
        <Logo h={120} />
      </div>
    </Field>
  );
};

export const MdsPhotoGallery: React.FC = () => (
  <AbsoluteFill style={{background: C.navy}}>
    <Sequence durationInFrames={INTRO}>
      <Card title="PHOTO ANIMATION" sub="Layers, light, focus and masks. No zooms." />
    </Sequence>
    {SEGS.map((s, i) => (
      <Sequence key={s.name} from={INTRO + i * PHOTO_SEG} durationInFrames={PHOTO_SEG} name={s.name}>
        {s.el}
        <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(6,17,42,0) 72%, rgba(6,17,42,0.85) 100%)'}} />
        <GalleryCaption name={s.name} note={s.note} />
        <Tag color={C.haze} size={22} style={{position: 'absolute', right: 40, top: 60}}>Internal demo</Tag>
      </Sequence>
    ))}
    <Sequence from={INTRO + SEGS.length * PHOTO_SEG} durationInFrames={OUTRO}>
      <Card title="MDS · PHOTO" sub="11 components · template/src/mds/photo" />
    </Sequence>
  </AbsoluteFill>
);

/** start frame of segment i (for stills / QC) */
export const photoSegStart = (i: number) => INTRO + i * PHOTO_SEG;
