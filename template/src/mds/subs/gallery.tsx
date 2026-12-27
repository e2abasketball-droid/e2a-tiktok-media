// MDS v1 — subs module showcase compositions:
//   MdsSubtitleStyles    : the same real Twirl Action voice excerpt (Nathaniel, ~10 s) in all 8 styles, one after another
//   MdsSubtitleConflict  : fixed default position vs conflict-aware positions (tools/mds/mds_subject_conflicts.py)
//   MdsSubtitleLearn16x9 : educational style on a 16:9 frame (Learn masterclass check)
import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, FONT, TRACK} from '../core/tokens';
import {ramp} from '../core/motion';
import {Field, GalleryCaption, HalfCourtSVG, Hardwood} from '../core/primitives';
import {SubtitleTrack, SubsData, SubjectTrack, SubPosition, trackBoxAt, subBox} from './SubtitleTrack';
import {SUB_STYLES, SUB_STYLE_ORDER, SUB_SLOTS} from './styles';
import subsExcerpt from '../../../public/mds/audio/twirl_subs_excerpt.subs.json';
import scene from '../../../public/mds/audio/conflict_scene.subjects.json';
import conflictPos from '../../../public/mds/audio/conflict_positions.json';

const SUBS = subsExcerpt as unknown as SubsData;
const AUDIO = 'mds/audio/twirl_subs_excerpt_mix.m4a';
export const EXCERPT_S = 10.1;
const SEG = Math.round(EXCERPT_S * 30) + 12; // excerpt + a short breath between styles
export const SUBS_STYLES_FRAMES = SEG * SUB_STYLE_ORDER.length;

/** Procedural arena plate: dark graded hardwood + court lines. Bright enough in the centre to test contrast honestly. */
const ArenaPlate: React.FC<{tone?: number}> = ({tone = 0}) => (
  <AbsoluteFill>
    <Hardwood tone="#A87646" seed={5 + tone} />
    <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(6,17,42,0.78) 0%, rgba(6,17,42,0.25) 38%, rgba(6,17,42,0.18) 62%, rgba(6,17,42,0.7) 100%)'}} />
    <HalfCourtSVG stroke={C.white} opacity={0.55} width={0.06} style={{position: 'absolute', left: 60, top: 250, width: 960}} />
  </AbsoluteFill>
);

export const SubtitleStylesGallery: React.FC = () => (
  <AbsoluteFill style={{background: C.navy}}>
    {SUB_STYLE_ORDER.map((id, i) => {
      const st = SUB_STYLES[id];
      return (
        <Sequence key={id} from={i * SEG} durationInFrames={SEG} name={st.name}>
          <ArenaPlate tone={i % 3} />
          <Audio src={staticFile(AUDIO)} />
          <SubtitleTrack data={SUBS} styleId={id} speaker="E2A Narrator" />
          <StyleCaption name={st.name} note={st.note} />
        </Sequence>
      );
    })}
  </AbsoluteFill>
);

const StyleCaption: React.FC<{name: string; note: string}> = ({name, note}) => {
  const f = useCurrentFrame();
  const k = ramp(f, 0, 10, 'enter');
  return (
    <div style={{opacity: k}}>
      <GalleryCaption name={name} note={note} />
    </div>
  );
};

// ---------------------------------------------------------------- conflict demo
const TRACKS = (scene as unknown as {tracks: SubjectTrack[]}).tracks;
const POS = (conflictPos as unknown as {groups: SubPosition[]}).groups;

const CourtScene: React.FC<{t: number}> = ({t}) => (
  <AbsoluteFill>
    <Field color={C.navy} vignette={0.3} />
    <HalfCourtSVG stroke={C.white} opacity={0.38} width={0.05} style={{position: 'absolute', left: 0, top: 300, width: 1080}} />
    {TRACKS.map((tr) => {
      const b = trackBoxAt(tr, t);
      if (!b || tr.kind === 'rim') return null;
      const cx = b.x + b.w / 2, cy = b.y + b.h / 2;
      if (tr.kind === 'ball')
        return <div key={tr.id} style={{position: 'absolute', left: cx - 15, top: cy - 15, width: 30, height: 30, borderRadius: 15, background: C.gold, boxShadow: '0 0 0 3px rgba(6,17,42,0.9)', zIndex: 5}} />;
      return (
        <div key={tr.id} style={{position: 'absolute', left: cx - 30, top: cy - 30, width: 60, height: 60, borderRadius: 30, border: `4px solid ${C.white}`, background: C.navyLift,
          display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONT.display, fontWeight: 700, fontSize: 30, color: C.white}}>{tr.label}</div>
      );
    })}
  </AbsoluteFill>
);

/** Protection zones (hairline) so the reviewer sees what the tool protects. */
const Zones: React.FC<{t: number}> = ({t}) => (
  <AbsoluteFill>
    {TRACKS.map((tr) => {
      const b = trackBoxAt(tr, t);
      if (!b) return null;
      const m = tr.kind === 'ball' ? 40 : tr.kind === 'rim' ? 24 : 12;
      return <div key={tr.id} style={{position: 'absolute', left: b.x - m, top: b.y - m, width: b.w + 2 * m, height: b.h + 2 * m, border: `1.5px solid ${tr.kind === 'ball' ? C.goldLight : C.hairline}`, borderRadius: 8}} />;
    })}
  </AbsoluteFill>
);

const coversBall = (t: number, y: number) => {
  const g = SUBS.groups.find((x) => t >= x.start && t < x.end);
  if (!g) return false;
  const tb = subBox(SUB_STYLES['sports-minimal'], g, y, 1080, 1920);
  const bt = TRACKS.find((x) => x.kind === 'ball');
  const b = bt ? trackBoxAt(bt, t) : null;
  if (!b) return false;
  const m = 40;
  return tb.x < b.x + b.w + m && tb.x + tb.w > b.x - m && tb.y < b.y + b.h + m && tb.y + tb.h > b.y - m;
};

const Panel: React.FC<{mode: 'fixed' | 'aware'}> = ({mode}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  const g = SUBS.groups.find((x) => t >= x.start && t < x.end);
  const pos = mode === 'aware' && g ? POS.find((p) => p.id === g.id) : undefined;
  const y = SUB_SLOTS['9x16'][pos?.slot ?? 'bottom'];
  const hit = coversBall(t, y);
  return (
    <AbsoluteFill>
      <CourtScene t={t} />
      <Zones t={t} />
      <Audio src={staticFile(AUDIO)} />
      <SubtitleTrack data={SUBS} styleId="sports-minimal" positions={mode === 'aware' ? POS : undefined} debugBoxes />
      <div style={{position: 'absolute', left: 64, top: 236, display: 'flex', gap: 18, alignItems: 'baseline'}}>
        <span style={{fontFamily: FONT.display, fontWeight: 700, fontSize: 44, color: C.white, letterSpacing: TRACK.caps, textTransform: 'uppercase'}}>
          {mode === 'fixed' ? 'Fixed position' : 'Conflict-aware'}
        </span>
        <span style={{fontFamily: FONT.sub, fontWeight: 600, fontSize: 30, color: hit ? C.goldLight : C.mist}}>
          {g ? (hit ? 'text covers the ball' : `slot: ${pos?.slot ?? 'bottom'} · ball clear`) : ''}
        </span>
      </div>
      <GalleryCaption name="Subtitle conflict detector" note={mode === 'fixed' ? 'Default band, no subject check' : 'mds_subject_conflicts.py: one stable slot per group'} />
    </AbsoluteFill>
  );
};

export const CONFLICT_FRAMES = Math.round(EXCERPT_S * 30) * 2 + 12;
export const SubtitleConflictDemo: React.FC = () => {
  const half = Math.round(EXCERPT_S * 30);
  return (
    <AbsoluteFill style={{background: C.navy}}>
      <Sequence durationInFrames={half + 6} name="fixed"><Panel mode="fixed" /></Sequence>
      <Sequence from={half + 12} durationInFrames={half} name="aware"><Panel mode="aware" /></Sequence>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 16:9 check
export const SubtitleLearn16x9: React.FC = () => (
  <AbsoluteFill style={{background: C.navy}}>
    <Hardwood tone="#A87646" seed={7} />
    <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(6,17,42,0.6), rgba(6,17,42,0.2) 50%, rgba(6,17,42,0.7))'}} />
    <Audio src={staticFile(AUDIO)} />
    <SubtitleTrack data={SUBS} styleId="educational" />
  </AbsoluteFill>
);
