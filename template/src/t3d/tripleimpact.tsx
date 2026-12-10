// 2026-12-10 PROJECT TRIPLE IMPACT (2-3 vs 3-2 zone, three creative versions). Opt-in screen-space components for the
// Tactical3D engine. Episodes that do not list these items render exactly as before.
//
//   choice     E2A TACTICAL DECISION CHALLENGE: two broadcast choice cards (e.g. 2-3 / 3-2) with a sub line each; one
//              card can be picked at `pickAt` (gold fill, the other dims). Used by version B ("YOUR CALL").
//   blueprint  E2A TACTICAL BLUEPRINT MODE: a screen-space look over the live 3D view (navy tint, fine grid, corner
//              ticks, small mode label). It changes only the look, never the play. Used by version C.
//   labTable   E2A COMPARISON LAB table: two columns (e.g. 2-3 | 3-2) and up to 3 rows of values that are COMPUTED by the
//              episode generator from the validated play coordinates (geometric proximity, never invented stats).
//
// Palette: navy #0B1C3D, gold #C9A24D (amber for emphasis), white; Anton (display) + Inter (body).
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {T as BT} from './brandTheme';

const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eo = (u: number) => 1 - Math.pow(1 - clamp(u), 3);

export type ChoiceItem = {type: 'choice'; options: {label: string; sub?: string; mini?: '2-3' | '3-2'}[]; pickAt?: number; pick?: number; title?: string; y?: number; compact?: boolean};
// V2 (2026-12-10): `mini` draws a small formation silhouette (basket at the top, 5 dots in two lines); `compact` = smaller cards
const MINI: Record<string, [number, number][]> = {'2-3': [[-0.32, 0.72], [0.32, 0.72], [-0.62, 0.3], [0, 0.22], [0.62, 0.3]],
  '3-2': [[-0.62, 0.66], [0, 0.78], [0.62, 0.66], [-0.36, 0.26], [0.36, 0.26]]};
const Mini: React.FC<{z: string; col: string; w: number}> = ({z, col, w}) => {
  const h = w * 0.62;
  const P = MINI[z] ?? [];
  return (
    <svg width={w} height={h} viewBox="-1 0 2 1.24" style={{display: 'block', margin: '6px auto 0'}}>
      <path d="M -0.98 0.02 L 0.98 0.02 M -0.36 0.02 L -0.36 0.5 L 0.36 0.5 L 0.36 0.02 M -0.8 0.02 Q -0.8 0.95 0 0.95 Q 0.8 0.95 0.8 0.02" stroke={col} strokeOpacity={0.45} strokeWidth={0.025} fill="none" />
      <circle cx={0} cy={0.12} r={0.05} stroke={col} strokeWidth={0.025} fill="none" />
      {P.map(([x, y], i) => <circle key={i} cx={x} cy={y} r={0.085} fill={col} />)}
    </svg>
  );
};
export type BlueprintItem = {type: 'blueprint'; label?: string; strength?: number};
export type LabTableItem = {type: 'labTable'; cols: [string, string]; rows: {label: string; a: string; b: string; hi?: 'a' | 'b'}[]; y?: number; note?: string; rowAt?: number[]};

export const ChoiceCards: React.FC<{s: ChoiceItem; age: number; dur: number}> = ({s, age, dur}) => {
  const o = clamp(Math.min(age / 0.2, (dur - age) / 0.22));
  const y = s.y ?? 560;
  const pk = s.pickAt != null && s.pick != null ? eo((age - s.pickAt) / 0.28) : 0;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: o}}>
      {s.title && (
        <div style={{marginBottom: 22, padding: '6px 22px 4px', background: BT.amber, color: BT.navy, font: '400 64px Anton, Impact, sans-serif', letterSpacing: 4,
          transform: `translateY(${((1 - eo(age / 0.25)) * -24).toFixed(1)}px)`, boxShadow: '0 8px 24px rgba(0,0,0,0.5)'}}>{s.title}</div>
      )}
      <div style={{display: 'flex', gap: 40}}>
        {s.options.map((op, i) => {
          const enter = eo((age - 0.08 - i * 0.12) / 0.3);
          const on = s.pick === i ? pk : 0;
          const off = s.pick != null && s.pick !== i ? pk : 0;
          return (
            <div key={i} data-qc="stamp" style={{width: s.compact ? 250 : 330, padding: s.compact ? '10px 0 12px' : '18px 0 16px', borderRadius: 14, textAlign: 'center',
              background: on > 0 ? `rgba(${BT.goldRgb},${(0.2 + 0.75 * on).toFixed(3)})` : 'rgba(5,10,21,0.84)',
              border: `5px solid ${on > 0.5 ? BT.amber : 'rgba(255,255,255,0.85)'}`, opacity: enter * (1 - 0.55 * off),
              transform: `translateY(${((1 - enter) * 40).toFixed(1)}px) scale(${(1 + 0.06 * on - 0.04 * off).toFixed(3)})`,
              boxShadow: on > 0 ? `0 0 ${Math.round(34 * on)}px rgba(${BT.amberRgb},0.7)` : '0 10px 26px rgba(0,0,0,0.5)'}}>
              <div style={{font: `400 ${s.compact ? 96 : 132}px Anton, Impact, sans-serif`, lineHeight: 1, color: on > 0.5 ? BT.navy : '#FFFFFF', letterSpacing: 2}}>{op.label}</div>
              {op.mini && <Mini z={op.mini} col={on > 0.5 ? BT.navy : '#FFFFFF'} w={s.compact ? 150 : 190} />}
              {op.sub && <div style={{marginTop: 8, font: '800 30px Inter, sans-serif', letterSpacing: 2, color: on > 0.5 ? BT.navy : BT.amber}}>{op.sub}</div>}
            </div>
          );
        })}
      </div>
    </div>
  );
};

export const Blueprint: React.FC<{s: BlueprintItem; age: number; dur: number}> = ({s, age, dur}) => {
  const a = clamp(Math.min(age / 0.35, (dur - age) / 0.3)) * (s.strength ?? 1);
  const grid = 'rgba(160,205,255,0.10)';
  return (
    <AbsoluteFill style={{pointerEvents: 'none', opacity: a}}>
      <AbsoluteFill style={{background: 'rgba(11,28,61,0.20)', mixBlendMode: 'multiply'}} />
      <AbsoluteFill style={{backgroundImage: `linear-gradient(${grid} 1px, transparent 1px), linear-gradient(90deg, ${grid} 1px, transparent 1px)`, backgroundSize: '60px 60px'}} />
      {[[40, 40, 1, 1], [1040, 40, -1, 1], [40, 1880, 1, -1], [1040, 1880, -1, -1]].map(([x, y, sx, sy], i) => (
        <div key={i} style={{position: 'absolute', left: Math.min(x, x + 70 * sx), top: Math.min(y, y + 70 * sy), width: 70, height: 70,
          borderLeft: sx > 0 ? '3px solid rgba(255,255,255,0.7)' : undefined, borderRight: sx < 0 ? '3px solid rgba(255,255,255,0.7)' : undefined,
          borderTop: sy > 0 ? '3px solid rgba(255,255,255,0.7)' : undefined, borderBottom: sy < 0 ? '3px solid rgba(255,255,255,0.7)' : undefined}} />
      ))}
      {s.label && (
        <div style={{position: 'absolute', left: 70, top: 64, color: 'rgba(255,255,255,0.85)', font: '700 26px Inter, sans-serif', letterSpacing: 5}}>
          <span style={{display: 'inline-block', width: 12, height: 12, borderRadius: 6, background: BT.amber, marginRight: 12, transform: 'translateY(-2px)'}} />{s.label}
        </div>
      )}
    </AbsoluteFill>
  );
};

export const LabTable: React.FC<{s: LabTableItem; age: number; dur: number}> = ({s, age, dur}) => {
  const o = clamp(Math.min(age / 0.2, (dur - age) / 0.22));
  const y = s.y ?? 1180;
  const cell = (txt: string, hi: boolean, u: number) => (
    <div style={{width: 230, textAlign: 'center', font: '400 78px Anton, Impact, sans-serif', lineHeight: 1.05, color: hi ? BT.amber : '#FFFFFF',
      opacity: u, transform: `scale(${(0.85 + 0.15 * u).toFixed(3)})`, textShadow: hi ? `0 0 22px rgba(${BT.amberRgb},0.55)` : 'none'}}>{txt}</div>
  );
  return (
    <div style={{position: 'absolute', left: 60, right: 60, top: y, opacity: o, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
      <div data-qc="stamp" style={{background: 'rgba(5,10,21,0.86)', borderRadius: 16, border: `3px solid rgba(${BT.goldRgb},0.85)`, padding: '14px 22px 12px', boxShadow: '0 10px 28px rgba(0,0,0,0.5)'}}>
        <div style={{display: 'flex', alignItems: 'center', borderBottom: '2px solid rgba(255,255,255,0.25)', paddingBottom: 6}}>
          <div style={{width: 380}} />
          {s.cols.map((c, i) => (
            <div key={i} style={{width: 230, textAlign: 'center', font: '400 58px Anton, Impact, sans-serif', color: BT.amber, letterSpacing: 2}}>{c}</div>
          ))}
        </div>
        {s.rows.map((r, i) => {
          const u = eo((age - (s.rowAt?.[i] ?? 0.15 + i * 0.25)) / 0.28);
          return (
            <div key={i} style={{display: 'flex', alignItems: 'center', paddingTop: 8}}>
              <div style={{width: 380, font: '800 28px Inter, sans-serif', letterSpacing: 1.5, color: '#FFFFFF', opacity: u, lineHeight: 1.15}}>{r.label}</div>
              {cell(r.a, r.hi === 'a', u)}
              {cell(r.b, r.hi === 'b', u)}
            </div>
          );
        })}
        {s.note && <div style={{marginTop: 8, font: '600 22px Inter, sans-serif', color: 'rgba(255,255,255,0.7)', letterSpacing: 1, textAlign: 'center'}}>{s.note}</div>}
      </div>
    </div>
  );
};
