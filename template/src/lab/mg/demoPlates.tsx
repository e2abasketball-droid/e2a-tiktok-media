// Neutral demo plates for the MG gallery (no footage, no third-party images): a court-coloured half court with simple player
// discs that drift slowly (so freeze / slow-motion / match cuts are visible), plus generated "photo" and "cut-out" placeholders.
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {MG, useT} from './core';
import type {Pt} from './tactical';

const PX = 72; // px per metre (15 m court width = 1080 px)
const ENDLINE = 320;
/** court metres (x -7.5..7.5, y from endline) -> px in the 1080x1920 demo plate (basket-up) */
export const courtPx = (x: number, y: number): Pt => [540 + x * PX, ENDLINE + y * PX];
export const HOOP: Pt = courtPx(0, 1.575);

type Dot = {id: string; team: 'O' | 'X'; p: [number, number]; v: [number, number]};
export const DEMO_DOTS: Dot[] = [
  {id: '1', team: 'O', p: [0, 9.2], v: [0.25, -0.35]},
  {id: '2', team: 'O', p: [-5.2, 6.4], v: [0.15, -0.2]},
  {id: '3', team: 'O', p: [5.6, 6.2], v: [-0.1, -0.1]},
  {id: '4', team: 'O', p: [5.0, 1.9], v: [0, 0.1]},
  {id: '5', team: 'O', p: [1.6, 4.2], v: [-0.3, -0.15]},
  {id: '1', team: 'X', p: [0.2, 7.8], v: [0.25, -0.35]},
  {id: '2', team: 'X', p: [-4.4, 5.6], v: [0.15, -0.2]},
  {id: '3', team: 'X', p: [4.6, 5.4], v: [-0.1, -0.1]},
  {id: '4', team: 'X', p: [2.4, 2.8], v: [-0.2, 0]},
  {id: '5', team: 'X', p: [1.0, 3.2], v: [-0.3, -0.15]},
];
/** px of a demo disc at plate time t */
export const dotPx = (team: 'O' | 'X', id: string, t: number): Pt => {
  const d = DEMO_DOTS.find((q) => q.team === team && q.id === id)!;
  return courtPx(d.p[0] + d.v[0] * t, d.p[1] + d.v[1] * t);
};

export const CourtPlate: React.FC<{tone?: 'wood' | 'dark'; players?: boolean; tOffset?: number}> = ({tone = 'wood', players = true, tOffset = 0}) => {
  const t = useT() + tOffset;
  const line = tone === 'wood' ? 'rgba(255,255,255,0.85)' : 'rgba(255,255,255,0.35)';
  const [hx, hy] = HOOP;
  const arcR = 6.75 * PX;
  const cornerX = 6.6 * PX;
  const dy = Math.sqrt(arcR * arcR - cornerX * cornerX);
  return (
    <AbsoluteFill style={{background: tone === 'wood'
      ? 'linear-gradient(180deg, #B98A55 0%, #C99A62 45%, #B5844E 100%)'
      : `linear-gradient(180deg, ${MG.navyDeep} 0%, ${MG.navy} 100%)`}}>
      {tone === 'wood' ? (
        <AbsoluteFill style={{backgroundImage: 'repeating-linear-gradient(90deg, rgba(0,0,0,0.05) 0 2px, transparent 2px 68px)', opacity: 0.8}} />
      ) : null}
      <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>
        <g fill="none" stroke={line} strokeWidth={6}>
          <line x1={0} y1={ENDLINE} x2={1080} y2={ENDLINE} />
          <rect x={540 - 2.45 * PX} y={ENDLINE} width={4.9 * PX} height={5.8 * PX} fill={tone === 'wood' ? 'rgba(11,28,61,0.35)' : 'rgba(201,162,77,0.08)'} />
          <circle cx={540} cy={ENDLINE + 5.8 * PX} r={1.8 * PX} />
          <path d={`M${540 - cornerX},${ENDLINE} L${540 - cornerX},${hy + dy} A${arcR},${arcR} 0 0 0 ${540 + cornerX},${hy + dy} L${540 + cornerX},${ENDLINE}`} />
          <line x1={0} y1={ENDLINE + 14 * PX} x2={1080} y2={ENDLINE + 14 * PX} />
          <circle cx={540} cy={ENDLINE + 14 * PX} r={1.8 * PX} />
        </g>
        <line x1={540 - 0.9 * PX} y1={ENDLINE + 1.2 * PX} x2={540 + 0.9 * PX} y2={ENDLINE + 1.2 * PX} stroke={MG.white} strokeWidth={8} />
        <circle cx={hx} cy={hy} r={0.23 * PX} fill="none" stroke="#E06A2C" strokeWidth={7} />
        {players ? DEMO_DOTS.map((d, i) => {
          const [x, y] = dotPx(d.team, d.id, t);
          const o = d.team === 'O';
          return (
            <g key={i}>
              <ellipse cx={x} cy={y + 30} rx={34} ry={11} fill="rgba(0,0,0,0.25)" />
              <circle cx={x} cy={y} r={32} fill={o ? MG.navy : MG.white} stroke={o ? MG.gold : MG.navy} strokeWidth={5} />
              <text x={x} y={y + 13} textAnchor="middle" fontFamily={MG.body} fontWeight={900} fontSize={34} fill={o ? MG.white : MG.navy}>{d.id}</text>
            </g>
          );
        }) : null}
      </svg>
    </AbsoluteFill>
  );
};

const svgUri = (s: string) => `data:image/svg+xml;utf8,${encodeURIComponent(s)}`;
const SIL = 'M300,170 a70,70 0 1,1 0.1,0 Z M200,330 Q300,270 400,330 L440,640 L390,650 L370,470 L360,900 L310,900 L300,640 L290,900 L240,900 L230,470 L210,650 L160,640 Z';
/** generated duotone "archive photo" placeholder (no real person) */
export const DEMO_PHOTO = svgUri(`<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 600 1066">
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5b6b80"/><stop offset="1" stop-color="#1d2738"/></linearGradient>
<filter id="n"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 0.5 0 0 0 0 0.5 0 0 0 0 0.5 0 0 0 0.25 0"/></filter></defs>
<rect width="600" height="1066" fill="url(#g)"/><rect y="760" width="600" height="306" fill="#2b3646"/>
<path d="${SIL}" transform="translate(0,40)" fill="#121a26" opacity="0.92"/>
<rect width="600" height="1066" filter="url(#n)"/>
<text x="300" y="1030" text-anchor="middle" font-family="Inter, Arial" font-size="22" fill="#cfd6df" opacity="0.7">DEMO PLACEHOLDER</text></svg>`);
/** generated transparent "cut-out" placeholder (silhouette, no real person) */
export const DEMO_CUTOUT = svgUri(`<svg xmlns="http://www.w3.org/2000/svg" width="600" height="1000" viewBox="0 70 600 860">
<defs><linearGradient id="c" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2c4a7e"/><stop offset="1" stop-color="#0B1C3D"/></linearGradient></defs>
<path d="${SIL}" fill="url(#c)" stroke="#C9A24D" stroke-width="4"/></svg>`);
