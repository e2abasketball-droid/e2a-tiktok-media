// E2A Lab S2 (format2skin, 2026-12-21): WHITE-LABEL 3D plates for Format2 (Lab only, own entry plates_entry.tsx, Root.tsx untouched).
// Format2 composites plates rendered by the vis3 comps VIS3Lab / VIS3Gallery, which force the E2A theme (applyBrandTheme(undefined))
// and the E2A court logo. F2PlateLab / F2PlateGallery are the SAME render (Scene3D v33, cinema env, VIS3D layers, same props) plus
// an optional `brand3d` = {brand: BrandConfig, crest}: the D02 derivation (brandDerive.deriveBrand3D, as LabBrand3D) registers the
// club kits + engine theme in the engine's opt-in registries (KITS_BRAND / THEMES), sets play.kitSet + courtLook (key paint, floor
// stain, apron ink), paints the club crest at centre court and recolours the vis3 floor-layer tokens (C3) to the club accent.
// Without brand3d it renders like VIS3Lab (E2A). Engine files are NOT edited: only their existing opt-in registries are used.
import React from 'react';
import {AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import '../../theme';
import type {Play} from '../../tactical/play.ts';
import {Scene3D} from '../../t3d/Scene';
import type {PlayWithActions} from '../../t3d/rig.ts';
import {camera3At} from '../../t3d/camera3d.ts';
import {KITS_BRAND} from '../../t3d/Athlete';
import {THEMES, applyBrandTheme} from '../../t3d/brandTheme';
import {LOGO} from '../../brand';
import type {BrandConfig} from '../brandkit';
import {deriveBrand3D} from '../brandDerive';
import {C3, VIS3D} from '../vis3/VIS3D';
import type {VIS3LabProps} from '../vis3/VIS3Lab';

export type Brand3D = {brand: BrandConfig; crest: string};
export type F2PlateProps = VIS3LabProps & {brand3d?: Brand3D | null};

const C3_E2A = {...C3};
const C3T = C3 as unknown as Record<string, string>;

/** logo (E2A or the club crest) + Anton, released only after the commit that uses it (same fix as stable/useAssetsCommitted) */
const useLogo = (src: string) => {
  const [logo, setLogo] = React.useState<HTMLImageElement | undefined>();
  const [h] = React.useState(() => delayRender('plate logo'));
  React.useEffect(() => {
    let live = true;
    const img = new Image();
    img.src = staticFile(src);
    Promise.all([new Promise((r) => (img.onload = r)), document.fonts.load('150px Anton')]).then(() => { if (live) setLogo(img); });
    return () => { live = false; };
  }, [src]);
  React.useEffect(() => { if (logo) continueRender(h); }, [logo, h]);
  return logo;
};

/** registers the derived club kits + theme (idempotent), returns the re-skinned play; null brand = E2A (theme / C3 restored) */
export const brandPlay = (play: Play, b: Brand3D | null | undefined): Play => {
  if (!b) {
    applyBrandTheme(undefined);
    Object.assign(C3T, C3_E2A);
    return play;
  }
  const d = deriveBrand3D(b.brand, b.crest);
  KITS_BRAND[d.id] = d.kits;
  THEMES[d.id] = d.theme;
  applyBrandTheme(d.id);
  // vis3 floor layers (open space, screen wedge, labels): club accent instead of E2A gold; plate navy -> the club's deep colour
  Object.assign(C3T, C3_E2A, {gold: d.theme.gold3, deepGold: d.theme.gold, navy: d.theme.pro.NAVY_DEEP});
  const cl = (play as {courtLook?: object}).courtLook;
  return {...play, kitSet: d.id, courtLook: {...cl, ...d.courtLook}} as unknown as Play;
};

export const F2PlateLab: React.FC<F2PlateProps> = ({play: play0, t0, t1, rate, cams, layers, variant, spot, pair, focus, scale = 1.3, yaw, deoverlap, avoidPlayers, brand3d}) => {
  const play = React.useMemo(() => brandPlay(play0, brand3d), [play0, brand3d]);
  brandPlay(play0, brand3d);        // theme / C3 are module state: set them on every render (cheap, idempotent)
  const f = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const logo = useLogo(brand3d ? brand3d.crest : LOGO);
  const pt = Math.min(t1, t0 + (f / fps) * rate);
  const cam = camera3At(play, cams, pt, pt);
  if (!logo) return null;
  const y = yaw ?? (Math.atan2(-(cam.pos[0] - cam.target[0]), cam.pos[1] - cam.target[1]) * 180) / Math.PI;
  const bg = brand3d ? (THEMES[`lab_${brand3d.brand.client_id.toLowerCase()}`]?.bg ?? '#050A15') : '#050A15';
  return (
    <AbsoluteFill style={{background: bg}}>
      <Scene3D play={play as PlayWithActions} pt={pt} cam={cam} W={width} H={height} logo={logo} env="cinema" athleteRenderer="v33">
        <VIS3D play={play} pt={pt} layers={layers} variant={variant} yaw={y} scale={scale} cam={cam} viewW={width} viewH={height} spot={spot} pair={pair} focus={focus} deoverlap={deoverlap} avoidPlayers={avoidPlayers} />
      </Scene3D>
    </AbsoluteFill>
  );
};

/** gallery: frame i = job i (frozen at its t0), plays shared by id; one brand3d for every job */
type GalleryJob = Omit<VIS3LabProps, 'play'> & {playId: string};
export const F2PlateGallery: React.FC<{plays: Record<string, Play>; jobs: GalleryJob[]; brand3d?: Brand3D | null}> = ({plays, jobs, brand3d}) => {
  const f = useCurrentFrame();
  const j = jobs[Math.min(jobs.length - 1, f)];
  return j ? <F2PlateLab key={f} {...j} play={plays[j.playId]} rate={0} brand3d={brand3d} /> : null;
};
