// E2A Weekly V4 (EP001 V004 premium sports media upgrade, 22 Dec 2026). Same props format as V3 (build_v3.py).
// Props from tools/weekly/build_v3.py: scenes[] {type, variant, start, end, cues (absolute s), tin {type, dur, color, x, y}},
// captions[] (real STT words), assets (photo / cut-out table). Scenes overlap only during their entry transition.
import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig} from 'remotion';
import {W, H, BODY, PAL, p01, lerp, easeInOut, Asset} from '../v3/kit3';
import {SCENES} from './scenes4';

export type SceneSpec = {id: string; type: string; variant?: string; start: number; end: number; light?: boolean; accent?: string;
  cues: Record<string, number>; tin?: {type: string; dur: number; color?: string; x?: number; y?: number}; data?: any; quiet?: [string, string][]};
export type WeeklyV4Props = {episode: any; fps: number; durationSec: number; scenes: SceneSpec[]; captions: any[];
  assets: Record<string, Asset>; showCaptions?: boolean};

// ------------------------------------------------------------------ entry transitions (never black, never repeated back-to-back)
const Entry: React.FC<{tin?: SceneSpec['tin']; p: number; children: React.ReactNode}> = ({tin, p, children}) => {
  if (!tin || tin.type === 'cut' || p >= 1) return <AbsoluteFill>{children}</AbsoluteFill>;
  const e = easeInOut(p);
  switch (tin.type) {
    case 'panel': {   // colour panel sweeps across and leaves the new scene behind it
      const pw = 300, x0 = lerp(-pw, W, e);
      return (
        <AbsoluteFill>
          <AbsoluteFill style={{clipPath: `polygon(0 0, ${x0}px 0, ${x0}px 100%, 0 100%)`}}>{children}</AbsoluteFill>
          <div style={{position: 'absolute', left: x0, top: 0, width: pw, height: H, background: tin.color ?? '#fff'}} />
        </AbsoluteFill>
      );
    }
    case 'panelUp': {
      const ph = 420, y0 = lerp(H, -ph, e);
      return (
        <AbsoluteFill>
          <AbsoluteFill style={{clipPath: `polygon(0 ${y0 + ph}px, 100% ${y0 + ph}px, 100% 100%, 0 100%)`}}>{children}</AbsoluteFill>
          <div style={{position: 'absolute', left: 0, top: y0, width: W, height: ph, background: tin.color ?? '#fff'}} />
        </AbsoluteFill>
      );
    }
    case 'iris':
      return <AbsoluteFill style={{clipPath: `circle(${e * 125}% at ${tin.x ?? 50}% ${tin.y ?? 45}%)`}}>{children}</AbsoluteFill>;
    case 'bloom':   // light burst from the subject: dark → light surprise
      return (
        <AbsoluteFill>
          <AbsoluteFill style={{clipPath: `circle(${e * 130}% at ${tin.x ?? 50}% ${tin.y ?? 40}%)`}}>{children}</AbsoluteFill>
          <AbsoluteFill style={{background: `radial-gradient(circle at ${tin.x ?? 50}% ${tin.y ?? 40}%, rgba(255,255,255,${0.9 * (1 - p)}) 0%, rgba(255,255,255,0) ${20 + e * 90}%)`}} />
        </AbsoluteFill>
      );
    case 'push':
      return <AbsoluteFill style={{transform: `translateY(${(1 - e) * H}px)`}}>{children}</AbsoluteFill>;
    case 'slide':
      return <AbsoluteFill style={{transform: `translateX(${(1 - e) * W}px)`, filter: `blur(${Math.sin(Math.PI * p) * 8}px)`}}>{children}</AbsoluteFill>;
    case 'diagonal': {   // full-screen diagonal mask in the incoming team colour (never mixes fragments of both stories)
      const x = lerp(-70, 170, e);
      return (
        <AbsoluteFill>
          <AbsoluteFill style={{clipPath: `polygon(0 0, ${x - 40}% 0, ${x - 70}% 100%, 0 100%)`}}>{children}</AbsoluteFill>
          <AbsoluteFill style={{background: tin.color ?? '#fff', clipPath: `polygon(${x - 40}% 0, ${x}% 0, ${x - 30}% 100%, ${x - 70}% 100%)`}} />
        </AbsoluteFill>
      );
    }
    case 'split':   // two halves close in from top and bottom
      return <AbsoluteFill style={{clipPath: `inset(${(1 - e) * 50}% 0 ${(1 - e) * 50}% 0)`}}>{children}</AbsoluteFill>;
    default:
      return <AbsoluteFill>{children}</AbsoluteFill>;
  }
};

// ------------------------------------------------------------------ captions: max 2 lines, white (navy on light scenes), accent on names/numbers
// Trial edits (episode.edit): different subtitle look and camera language from the same voice take and plates.
const capStyle = (k: string | undefined, light: boolean): React.CSSProperties => {
  if (k === 'plate') return {fontFamily: BODY, fontWeight: 800, fontSize: 46, lineHeight: 1.2, textAlign: 'center', maxWidth: 880, color: '#fff',
    background: 'rgba(11,28,61,0.88)', padding: '10px 22px 12px', borderRadius: 10};
  if (k === 'caps') return {fontFamily: 'Anton, Impact, sans-serif', fontSize: 66, lineHeight: 1.05, letterSpacing: 1, textTransform: 'uppercase', textAlign: 'center',
    maxWidth: 900, color: '#fff', textShadow: '0 3px 0 rgba(0,0,0,0.55), 0 0 18px rgba(0,0,0,0.5)'};
  return {fontFamily: BODY, fontWeight: 800, fontSize: 52, lineHeight: 1.18, textAlign: 'center', maxWidth: 880,
    color: light ? '#0E1E3F' : '#fff', textShadow: light ? 'none' : '0 2px 14px rgba(0,0,0,0.55)'};
};
const camera = (k: string | undefined, lt: number, len: number, i: number): React.CSSProperties => {
  if (k === 'push') { const q = Math.min(1, Math.max(0, lt / Math.max(1, len))); return {transform: `scale(${lerp(1.0, 1.045, q)})`, transformOrigin: i % 2 ? '35% 45%' : '65% 45%'}; }
  if (k === 'punch') { const q = easeInOut(Math.min(1, Math.max(0, lt / 0.7))); const d = Math.min(1, Math.max(0, lt / Math.max(1, len)));
    return {transform: `scale(${lerp(1.06, 1.0, q)}) translateX(${(i % 2 ? -1 : 1) * 14 * d}px)`, transformOrigin: '50% 40%'}; }
  return {};
};

const Captions: React.FC<{p: WeeklyV4Props; t: number}> = ({p, t}) => {
  const cap = p.captions.find((x) => t >= x.start && t < x.end);
  if (!cap) return null;
  const sc = [...p.scenes].reverse().find((s) => t >= s.start - (s.tin?.dur ?? 0) * 0.5) ?? p.scenes[0];
  // quiet windows: while a giant figure says the same thing, the screen stays clean (owner §19)
  for (const [qa, qb] of (sc.quiet ?? [])) if (t >= (sc.cues[qa] ?? 1e9) && t < (sc.cues[qb] ?? -1)) return null;
  const light = !!sc.light;
  const acc = sc.accent ?? PAL.e2a.acc;
  const a = p01(t, cap.start, cap.start + 0.12);
  return (
    <div style={{position: 'absolute', left: 80, right: 80, top: 1372, display: 'flex', justifyContent: 'center', opacity: a,
      transform: `translateY(${(1 - a) * 10}px)`}}>
      <div style={capStyle(p.episode?.edit?.captions, light)}>
        {cap.words.map((w: any, i: number) => (
          <span key={i} style={{color: w.hl ? acc : undefined}}>{w.t}{i < cap.words.length - 1 ? ' ' : ''}</span>
        ))}
      </div>
    </div>
  );
};

export const WeeklyV4: React.FC<WeeklyV4Props> = (p) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {p.scenes.map((s) => {
        const td = s.tin?.dur ?? 0;
        const from = Math.max(0, Math.round((s.start - td) * fps));
        const to = Math.round(s.end * fps);
        if (to <= from) return null;
        const C = SCENES[s.type];
        const lt = t - s.start;
        const cues: Record<string, number> = {};
        for (const [k, v] of Object.entries(s.cues ?? {})) cues[k] = v - s.start;
        const pIn = td > 0 ? p01(t, s.start - td, s.start, (x) => x) : 1;
        return (
          <Sequence key={s.id} from={from} durationInFrames={to - from} layout="none">
            <Entry tin={s.tin} p={pIn}>
              <AbsoluteFill style={camera(p.episode?.edit?.camera, lt, s.end - s.start, p.scenes.indexOf(s))}>
              <C t={lt} c={cues} A={p.assets} v={s.variant ?? ''} d={{...(p.episode?.data ?? {}), ...(s.data ?? {}), period: p.episode?.period}} len={s.end - s.start} />
              </AbsoluteFill>
            </Entry>
          </Sequence>
        );
      })}
      {p.showCaptions !== false && <Captions p={p} t={t} />}
    </AbsoluteFill>
  );
};
