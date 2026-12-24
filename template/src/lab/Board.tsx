// E2A INNOVATION LAB (2026-12-19) - 2D tactical board driven by the CANONICAL sampler (src/tactical/play.ts): the
// same positions the 3D engine and the validators use, so overlays can be anchored to real players. Pure SVG.
import React from 'react';
import {sample} from '../tactical/play.ts';
import type {Play} from '../tactical/play.ts';
import type {BrandConfig} from './brandkit';

export const COURT = {w: 15, h: 14};
export const toPx = (size: number) => (x: number, y: number): [number, number] => [((x + 7.5) / 15) * size, (y / 14) * size * (14 / 15)];

export type Overlay = (ctx: {px: (x: number, y: number) => [number, number]; s: number; f: ReturnType<typeof sample>}) => React.ReactNode;

export const Board: React.FC<{play: Play; t: number; size: number; brand: BrandConfig; dimExcept?: string[]; dim?: number;
  under?: Overlay; over?: Overlay}> = ({play, t, size, brand, dimExcept, dim = 0, under, over}) => {
  const f = sample(play, t);
  const px = toPx(size);
  const s = size / 15;                                   // px per metre
  const H = size * (14 / 15);
  const line = brand.ink;
  const team = Object.fromEntries(play.players.map((p) => [p.id, p.team]));
  const [hx, hy] = px(0, 1.575);
  const jy = 1.575 + Math.sqrt(6.75 ** 2 - 6.6 ** 2);
  const arc = `M ${px(-6.6, 0)[0]} 0 L ${px(-6.6, jy)[0]} ${px(-6.6, jy)[1]} A ${6.75 * s} ${6.75 * s} 0 0 0 ${px(6.6, jy)[0]} ${px(6.6, jy)[1]} L ${px(6.6, 0)[0]} 0`;
  const order = Object.keys(f.players).sort((a, b) => Number(team[a] === 'O') - Number(team[b] === 'O'));
  return (
    <svg width={size} height={H} viewBox={`0 0 ${size} ${H}`} style={{display: 'block'}}>
      <rect width={size} height={H} fill={brand.primary} />
      <g stroke={line} strokeOpacity={0.45} strokeWidth={3} fill="none">
        <rect x={1.5} y={1.5} width={size - 3} height={H - 3} />
        <rect x={px(-2.45, 0)[0]} y={0} width={4.9 * s} height={5.8 * s} />
        <path d={`M ${px(-1.8, 5.8)[0]} ${px(0, 5.8)[1]} A ${1.8 * s} ${1.8 * s} 0 0 0 ${px(1.8, 5.8)[0]} ${px(0, 5.8)[1]}`} />
        <path d={arc} />
        <path d={`M ${px(-1.8, 14)[0]} ${H} A ${1.8 * s} ${1.8 * s} 0 0 1 ${px(1.8, 14)[0]} ${H}`} />
      </g>
      <line x1={px(-0.9, 1.2)[0]} x2={px(0.9, 1.2)[0]} y1={px(0, 1.2)[1]} y2={px(0, 1.2)[1]} stroke={line} strokeWidth={6} />
      <circle cx={hx} cy={hy} r={0.23 * s} stroke={brand.secondary} strokeWidth={4} fill="none" />
      {under?.({px, s, f})}
      {order.map((id) => {
        const p = f.players[id];
        const [x, y] = px(p.pos[0], p.pos[1]);
        const off = team[id] === 'O';
        const faded = dim > 0 && dimExcept && !dimExcept.includes(id);
        const r = 0.42 * s;
        const col = off ? brand.secondary : brand.defence;
        return (
          <g key={id} opacity={faded ? 1 - 0.7 * dim : 1}>
            <line x1={x} y1={y} x2={x + Math.cos(p.facing) * 0.78 * s} y2={y + Math.sin(p.facing) * 0.78 * s} stroke={col} strokeWidth={5} />
            <circle cx={x} cy={y} r={r} fill={off ? col : brand.primary} stroke={col} strokeWidth={4} />
            <text x={x} y={y + r * 0.34} textAnchor="middle" fontFamily={brand.body} fontWeight={800} fontSize={r * 0.95}
              fill={off ? brand.primary : col}>{id}</text>
          </g>
        );
      })}
      {(() => {
        const [bx, by] = px(f.ball.pos[0], f.ball.pos[1]);
        const br = 0.17 * s * (1 + Math.min(f.ball.pos[2], 4) * 0.12);
        return <circle cx={bx} cy={by} r={br} fill="#E07B39" stroke={brand.primary} strokeWidth={2} />;
      })()}
      {over?.({px, s, f})}
    </svg>
  );
};
