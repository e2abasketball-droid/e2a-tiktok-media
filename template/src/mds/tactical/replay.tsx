// MDS tactical — compositions: the overhead Twirl replay (MdsTacticalTwirl2D), the overlay gallery (MdsTacticalGallery)
// and DEMO B (MdsDemoBTactical: the approved render excerpt, then the SAME seconds as an overhead replay with MDS overlays).
import React from 'react';
import {AbsoluteFill, Audio, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, DUR, FONT, TRACK} from '../core/tokens';
import {Field, GalleryCaption, Logo, Tag} from '../core/primitives';
import {life, ramp} from '../core/motion';
import {Court2D, Players2D} from './Court2D';
import {OVERLAYS, OverlayName} from './overlays';
import {BranchData, Cue, TWIRL, TacticalStage, makeSpace} from './space';

const interpKnots = (knots: [number, number][], x: number) => {
  if (x <= knots[0][0]) return knots[0][1];
  for (let i = 0; i < knots.length - 1; i++) {
    const [a, pa] = knots[i], [b, pb] = knots[i + 1];
    if (x >= a && x <= b) return pa + ((pb - pa) * (x - a)) / Math.max(1e-9, b - a);
  }
  return knots[knots.length - 1][1];
};

/** visible overlays at a frame (the same rule every overlay applies: inAt <= f < outAt). Used by tests and QC. */
export const activeCues = (cues: Pick<Cue, 'in' | 'out'>[], f: number) => cues.filter((c) => f >= c.in && f < c.out);

const CueLayer: React.FC<{cues: Cue[]}> = ({cues}) => (
  <>
    {cues.map((c) => {
      const Comp = OVERLAYS[c.comp as OverlayName] as React.FC<Record<string, unknown>>;
      return Comp ? <Comp key={c.id ?? c.comp} {...c.props} inAt={c.in} outAt={c.out} /> : null;
    })}
  </>
);

/** Overhead replay: court + players + cues, play time = f(frame) */
export const TwirlReplay: React.FC<{br: BranchData; alt?: BranchData; playAt: (f: number) => number; cues?: Cue[]; trail?: number}> = ({br, alt, playAt, cues = [], trail = 1}) => {
  const f = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const space = makeSpace(br, playAt(f), {alt});
  return (
    <TacticalStage space={space}>
      <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`} style={{position: 'absolute', inset: 0}}>
        <Court2D />
        <Players2D trail={trail} />
        <CueLayer cues={cues} />
      </svg>
    </TacticalStage>
  );
};

/** minimal white subtitles (owner standard: white only, no box, phrase groups synced to the real voice) */
const Subs: React.FC<{subs: {start: number; end: number; text: string}[]; y?: number}> = ({subs, y = 1320}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  const cur = subs.find((s) => t >= s.start && t < s.end);
  if (!cur) return null;
  const k = Math.min(ramp(t * fps, cur.start * fps, 4), 1 - ramp(t * fps, cur.end * fps - 3, 3));
  return (
    <div style={{position: 'absolute', left: 96, right: 170, top: y, textAlign: 'center', fontFamily: FONT.sub, fontWeight: 600, fontSize: 56, lineHeight: 1.15, color: C.white, opacity: k, textShadow: '0 2px 10px rgba(6,17,42,0.85)'}}>
      {cur.text}
    </div>
  );
};

// ------------------------------------------------------------------------------------------- MdsTacticalTwirl2D
export const MdsTacticalTwirl2D: React.FC<{branch?: 'A' | 'B'; speed?: number}> = ({branch = 'A', speed = 1}) => {
  const br = TWIRL.branches[branch];
  const {fps} = useVideoConfig();
  return (
    <Field vignette={0.3}>
      <TwirlReplay br={br} alt={TWIRL.branches[branch === 'A' ? 'B' : 'A']} playAt={(f) => Math.min(br.duration, (f / fps) * speed)} />
      <Tag style={{position: 'absolute', left: 64, top: 160}} size={26}>{`THE TWIRL ACTION · ${br.label} BRANCH · TOP VIEW`}</Tag>
    </Field>
  );
};

// ------------------------------------------------------------------------------------------- MdsTacticalGallery
export const GALLERY_FRAMES = TWIRL.gallery.reduce((a, g) => a + g.frames, 0);
export const MdsTacticalGallery: React.FC = () => {
  let at = 0;
  return (
    <Field vignette={0.3}>
      {TWIRL.gallery.map((g) => {
        const from = at;
        at += g.frames;
        const br = TWIRL.branches[g.branch];
        const [t0, t1] = g.window;
        return (
          <Sequence key={g.index} from={from} durationInFrames={g.frames} name={g.comp}>
            <TwirlReplay br={br} alt={TWIRL.branches[g.branch === 'A' ? 'B' : 'A']} playAt={(f) => t0 + ((t1 - t0) * f) / g.frames} cues={[{...g, id: g.comp}]} />
            <Tag style={{position: 'absolute', left: 64, top: 160}} size={24} color={C.mist}>{`TWIRL ACTION · ${br.label} · PLAY ${t0.toFixed(1)}–${t1.toFixed(1)} S`}</Tag>
            <GalleryCaption index={g.index} name={g.name} note={g.note} />
          </Sequence>
        );
      })}
    </Field>
  );
};

// ------------------------------------------------------------------------------------------- MdsDemoBTactical
const D = TWIRL.demoB;
export const DEMO_B = {before: D.frames, card: 30, after: D.frames};
export const DEMO_B_FRAMES = DEMO_B.before + DEMO_B.card + DEMO_B.after;

const Slate: React.FC<{text: string; sub: string; inAt?: number; outAt: number}> = ({text, sub, inAt = 0, outAt}) => {
  const f = useCurrentFrame();
  const {k} = life(f, inAt, outAt, DUR.quick);
  return (
    <div style={{position: 'absolute', left: 64, top: 150, opacity: k, display: 'flex', alignItems: 'baseline', gap: 14}}>
      <span style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 44, color: C.gold, letterSpacing: TRACK.caps}}>{text}</span>
      <span style={{fontFamily: FONT.sub, fontWeight: 600, fontSize: 26, color: C.white, letterSpacing: TRACK.label, textTransform: 'uppercase', textShadow: '0 2px 8px rgba(6,17,42,0.9)'}}>{sub}</span>
    </div>
  );
};

const Card: React.FC = () => {
  const f = useCurrentFrame();
  const k = Math.min(ramp(f, 0, DUR.std), 1 - ramp(f, DEMO_B.card - 8, 8, 'exit'));
  return (
    <Field vignette={0.35}>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: 18, opacity: k}}>
        <div style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 86, color: C.white, letterSpacing: TRACK.caps}}>SAME 11 SECONDS</div>
        <div style={{width: 120 * k, height: 3, background: C.gold}} />
        <div style={{fontFamily: FONT.sub, fontWeight: 600, fontSize: 34, color: C.mist, letterSpacing: TRACK.label}}>TOP VIEW · MDS OVERLAYS</div>
      </AbsoluteFill>
    </Field>
  );
};

export const MdsDemoBTactical: React.FC<{beforeSrc?: string; showBefore?: boolean}> = ({beforeSrc = 'twirl/mds/twirl_v2_before_9.9-20.9.mp4', showBefore = true}) => {
  const {fps} = useVideoConfig();
  const A = TWIRL.branches.A;
  const playAt = (f: number) => interpKnots(D.timemap, D.excerpt[0] + f / fps);
  const off = showBefore ? DEMO_B.before + DEMO_B.card : 0;
  return (
    <AbsoluteFill style={{background: C.navy}}>
      {showBefore && (
        <Sequence durationInFrames={DEMO_B.before} name="BEFORE approved render">
          <OffthreadVideo src={staticFile(beforeSrc)} />
          <Slate text="BEFORE" sub="approved V2 render" outAt={DEMO_B.before} />
        </Sequence>
      )}
      {showBefore && (
        <Sequence from={DEMO_B.before} durationInFrames={DEMO_B.card} name="card">
          <Card />
        </Sequence>
      )}
      <Sequence from={off} durationInFrames={DEMO_B.after} name="AFTER MDS overlays">
        <Field vignette={0.3}>
          <TwirlReplay br={A} alt={TWIRL.branches.B} playAt={playAt} cues={D.cues} />
          <Slate text="AFTER" sub="same seconds · top view" outAt={DEMO_B.after} />
          <Subs subs={D.subtitles} />
          <Logo h={54} style={{position: 'absolute', right: 170, top: 146, opacity: 0.9}} />
        </Field>
        {showBefore && <Audio src={staticFile(beforeSrc)} />}
      </Sequence>
    </AbsoluteFill>
  );
};

