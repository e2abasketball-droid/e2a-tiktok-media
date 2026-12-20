// E2A Innovation Lab, Wave C "factory2" (2026-12-20): own Remotion entry for the Automated Video Factory (Root.tsx untouched).
//   FactoryCover : cover still (1080x1920), Anton title auto-fit, IG 9:16 + 4:5 / 3:4 grid-crop safe areas, background = a clean
//                  VILab3D frame (hud:false -> no double title) or an image (data URI / staticFile path).
//   FactoryMG    : one MG intro/outro from template/src/lab/mg/intros.tsx over a navy plate or a dimmed frame of the candidate.
//   FactoryPlate : (Wave F polishmg) one CLEAN VILab3D frame (hud:false, frozen) used as the FactoryMG plate, so the clip's own
//                  HUD title is not seen twice behind the MG card. `blur` (px) softens an image plate (brand3d candidates).
//   npx remotion still  src/lab/factory/entry.tsx FactoryCover cover.png --props=cover.json ...
//   npx remotion render src/lab/factory/entry.tsx FactoryMG    intro.mp4 --props=mg.json --muted ...
import React from 'react';
import {AbsoluteFill, Composition, Img, continueRender, delayRender, registerRoot, staticFile} from 'remotion';
import '../../theme'; // Anton + Inter from template/public (anton.woff2, inter.woff2): offline, no network font
import {LOGO, LOGO_ASPECT} from '../../brand';
import {VILab3D} from '../vi/VILab3D';
import type {VILab3DProps} from '../vi/VILab3D';
import {ConceptReveal, IQChallengeIntro, MistakeVsCorrection, SeriesOpener, SurpriseComparison, VisualQuestion, conceptRevealDuration,
  iqChallengeDuration, mistakeVsCorrectionDuration, seriesOpenerDuration, surpriseComparisonDuration, visualQuestionDuration} from '../mg/intros';

const NAVY = '#0B1C3D';
const GOLD = '#C9A24D';
const W = 1080;
const H = 1920;

/** safe areas in a 1080x1920 frame. reel = IG/TikTok UI (top bar, caption + buttons at the bottom, icon column right);
 *  grid45 = the centred 4:5 crop IG shows in the profile grid (1080x1350), grid34 = the newer 3:4 grid crop (1080x1440). */
export const COVER_SAFE = {
  reel: {top: 220, bottom: H - 420, left: 60, right: W - 150},
  grid45: {top: (H - 1350) / 2, bottom: (H + 1350) / 2},
  grid34: {top: (H - 1440) / 2, bottom: (H + 1440) / 2},
};
/** text must sit inside BOTH: the reel UI safe area and the 4:5 crop (with a 60 px margin) */
export const TEXT_BOX = {top: COVER_SAFE.grid45.top + 60, bottom: Math.min(COVER_SAFE.grid45.bottom - 60, COVER_SAFE.reel.bottom), left: 80, right: W - 150};

export type FactoryCoverProps = {
  title: string; kicker?: string; sub?: string;
  scene?: VILab3DProps;           // clean 3D background (rendered with hud:false, frozen)
  bg?: string;                    // or an image: data URI, https URL or staticFile path
  maxSize?: number; minSize?: number; guides?: boolean;
};

const measure = (text: string, font: string) => {
  const c = document.createElement('canvas').getContext('2d');
  if (!c) return text.length * 0.5;
  c.font = font;
  return c.measureText(text).width;
};

/** title auto-fit: one line if it fits at >= `twoLineBelow` px, else two balanced lines; the size is the largest that fits
 *  `maxW` on every line, clamped to [minSize, maxSize]. Pure apart from the measure function (unit-testable). */
export const fitTitle = (title: string, maxW: number, meas: (t: string, size: number) => number, maxSize = 190, minSize = 84, twoLineBelow = 150) => {
  const fit = (t: string) => Math.max(minSize, Math.min(maxSize, Math.floor((maxW / Math.max(1, meas(t, 100))) * 100)));
  const one = fit(title);
  const words = title.split(/\s+/).filter(Boolean);
  if (one >= twoLineBelow || words.length < 2) return {lines: [title], size: one};
  let best = {lines: [title], size: one};
  for (let k = 1; k < words.length; k++) {
    const a = words.slice(0, k).join(' ');
    const b = words.slice(k).join(' ');
    const s = Math.min(fit(a), fit(b));
    if (s > best.size) best = {lines: [a, b], size: s};
  }
  return best;
};

export const FactoryCover: React.FC<FactoryCoverProps> = ({title, kicker = 'E2A BASKETBALL IQ', sub, scene, bg, maxSize = 190, minSize = 84, guides = false}) => {
  const [h] = React.useState(() => delayRender('cover-fonts'));
  const [ready, setReady] = React.useState(false);
  React.useEffect(() => {
    Promise.all([document.fonts.load('400 100px Anton'), document.fonts.load('600 40px Inter'), document.fonts.load('800 30px Inter')]).then(() => {
      setReady(true);
      continueRender(h);
    });
  }, [h]);
  const T = title.toUpperCase();
  const maxW = TEXT_BOX.right - TEXT_BOX.left;
  const fitted = ready ? fitTitle(T, maxW, (t, s) => measure(t, `400 ${s}px Anton`), maxSize, minSize) : {lines: [T], size: minSize};
  const lineH = fitted.size * 1.02;
  const subSize = 46;
  const subOk = sub && ready && measure(sub, `600 ${subSize}px Inter`) <= maxW * 2;   // max 2 lines, never cut mid-word
  const src = bg ? (bg.startsWith('data:') || bg.startsWith('http') ? bg : staticFile(bg)) : undefined;
  const logoW = 190;
  return (
    <AbsoluteFill style={{background: NAVY}}>
      {scene ? <VILab3D {...scene} rate={0} t1={scene.t0} hud={false} /> : null}
      {src ? <Img src={src} style={{position: 'absolute', inset: 0, width: W, height: H, objectFit: 'cover'}} /> : null}
      {/* legibility: navy gradient behind the text block only (top of the 4:5 crop) and under the logo */}
      <AbsoluteFill style={{background: `linear-gradient(180deg, rgba(11,28,61,0.92) 0%, rgba(11,28,61,0.78) ${((TEXT_BOX.top + 2 * lineH + 260) / H) * 100}%, rgba(11,28,61,0) ${((TEXT_BOX.top + 2 * lineH + 520) / H) * 100}%, rgba(11,28,61,0) 72%, rgba(11,28,61,0.7) 100%)`}} />
      <div data-qc="cover-text" style={{position: 'absolute', top: TEXT_BOX.top, left: TEXT_BOX.left, width: maxW}}>
        <div style={{font: '800 30px Inter, sans-serif', letterSpacing: 8, color: GOLD}}>{kicker}</div>
        <div style={{width: 120, height: 6, background: GOLD, margin: '18px 0 22px'}} />
        {fitted.lines.map((l, i) => (
          <div key={i} style={{fontFamily: 'Anton, Impact, sans-serif', fontSize: fitted.size, lineHeight: `${lineH}px`, color: '#FFFFFF', whiteSpace: 'nowrap',
            textShadow: '0 2px 4px rgba(0,0,0,0.45), 0 6px 24px rgba(0,0,0,0.35)'}}>{l}</div>
        ))}
        {subOk ? <div style={{font: `600 ${subSize}px Inter, sans-serif`, lineHeight: 1.2, color: '#FAFAF7', marginTop: 24, textShadow: '0 1px 2px rgba(0,0,0,.55)'}}>{sub}</div> : null}
      </div>
      <Img src={staticFile(LOGO)} style={{position: 'absolute', width: logoW, height: logoW / LOGO_ASPECT, left: (W - logoW) / 2, top: TEXT_BOX.bottom - logoW / LOGO_ASPECT}} />
      {guides ? (
        <>
          {[['reel UI', COVER_SAFE.reel.top, COVER_SAFE.reel.bottom, '#00E0FF'], ['4:5 grid', COVER_SAFE.grid45.top, COVER_SAFE.grid45.bottom, '#FF3D7F'], ['3:4 grid', COVER_SAFE.grid34.top, COVER_SAFE.grid34.bottom, '#7CFF6B']].map(([n, a, b, c]) => (
            <div key={n as string} style={{position: 'absolute', left: 4, right: 4, top: a as number, height: (b as number) - (a as number), border: `4px dashed ${c}`}}>
              <div style={{font: '700 26px monospace', color: c as string, background: 'rgba(0,0,0,0.6)', display: 'inline-block', padding: '2px 8px'}}>{n as string}</div>
            </div>
          ))}
          <div style={{position: 'absolute', left: TEXT_BOX.left, top: TEXT_BOX.top, width: maxW, height: TEXT_BOX.bottom - TEXT_BOX.top, border: '3px solid #FFE600'}} />
          <div style={{position: 'absolute', left: COVER_SAFE.reel.right, top: COVER_SAFE.reel.top, right: 0, bottom: H - COVER_SAFE.reel.bottom, background: 'rgba(0,224,255,0.18)'}} />
        </>
      ) : null}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------------------------------------ MG intro / outro
const MG_COMPONENTS = {
  IQChallengeIntro: [IQChallengeIntro, iqChallengeDuration],
  SeriesOpener: [SeriesOpener, seriesOpenerDuration],
  MistakeVsCorrection: [MistakeVsCorrection, mistakeVsCorrectionDuration],
  VisualQuestion: [VisualQuestion, visualQuestionDuration],
  ConceptReveal: [ConceptReveal, conceptRevealDuration],
  SurpriseComparison: [SurpriseComparison, surpriseComparisonDuration],
} as unknown as Record<string, [React.FC<Record<string, unknown>>, (p: Record<string, unknown>, fps?: number) => number]>;
export const FACTORY_MG_NAMES = Object.keys(MG_COMPONENTS);

export type FactoryMGProps = {component: string; props: Record<string, unknown>; plate?: string; dim?: number; blur?: number};
export const FactoryMG: React.FC<FactoryMGProps> = ({component, props, plate, dim = 0.62, blur = 0}) => {
  const entry = MG_COMPONENTS[component];
  if (!entry) throw new Error(`FactoryMG: unknown component ${component} (known: ${FACTORY_MG_NAMES.join(', ')})`);
  const [C] = entry;
  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 35%, #14305F 0%, ${NAVY} 60%, #060F22 100%)`}}>
      {plate ? (
        <>
          <Img src={plate} style={{position: 'absolute', inset: 0, width: W, height: H, objectFit: 'cover',
            ...(blur > 0 ? {filter: `blur(${blur}px)`, transform: 'scale(1.06)'} : {})}} />
          <AbsoluteFill style={{background: `rgba(11,28,61,${dim})`}} />
        </>
      ) : null}
      <C {...props} />
    </AbsoluteFill>
  );
};
/** clean plate for FactoryMG: the candidate's VILab3D scene frozen at t0, HUD off (no title / note / debug line) */
export const FactoryPlate: React.FC<{scene: VILab3DProps}> = ({scene}) => <VILab3D {...scene} rate={0} t1={scene.t0} hud={false} />;

const mgFrames = (p: FactoryMGProps) => {
  const e = MG_COMPONENTS[p.component];
  return e ? e[1](p.props ?? {}, 30) : 1;
};

export const FactoryCompositions: React.FC = () => (
  <>
    <Composition id="FactoryCover" component={FactoryCover as unknown as React.FC<Record<string, unknown>>} durationInFrames={1} fps={30} width={W} height={H}
      defaultProps={{title: 'THE SPLIT'} as unknown as Record<string, unknown>} />
    <Composition id="FactoryMG" component={FactoryMG as unknown as React.FC<Record<string, unknown>>} durationInFrames={78} fps={30} width={W} height={H}
      defaultProps={{component: 'ConceptReveal', props: {concept: 'THE SPLIT'}} as unknown as Record<string, unknown>}
      calculateMetadata={({props}) => ({durationInFrames: mgFrames(props as unknown as FactoryMGProps)})} />
    <Composition id="FactoryPlate" component={FactoryPlate as unknown as React.FC<Record<string, unknown>>} durationInFrames={1} fps={30} width={W} height={H}
      defaultProps={{} as unknown as Record<string, unknown>} />
  </>
);
registerRoot(FactoryCompositions);
