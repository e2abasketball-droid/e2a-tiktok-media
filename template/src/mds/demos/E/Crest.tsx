// MDS DEMO E — club crest: simple SVG monogram (shield / roundel) in the skin palette, or the authorised E2A logo.
// Fictional crests are original geometric marks drawn here; never a real club identity.
import React from 'react';
import {Img, staticFile} from 'remotion';
import {FONT} from '../../core/tokens';
import {LOGO_ASPECT} from '../../../brand';
import {ClubSkin} from './skins';

export const Crest: React.FC<{skin: ClubSkin; size: number; k?: number; style?: React.CSSProperties}> = ({skin, size, k = 1, style}) => {
  const p = skin.palette;
  if (skin.crest === 'logo' && skin.crestImage) {
    return <Img src={staticFile(skin.crestImage)} style={{height: size, width: size * LOGO_ASPECT, objectFit: 'contain', opacity: k, ...style}} />;
  }
  const letters = skin.short;
  if (skin.crest === 'shield') {
    // flat-top shield, double outline, monogram
    const d = 'M 10 8 L 90 8 L 90 52 C 90 78 70 94 50 102 C 30 94 10 78 10 52 Z';
    return (
      <svg viewBox="0 0 100 110" width={size * (100 / 110)} height={size} style={{opacity: k, overflow: 'visible', ...style}}>
        <path d={d} fill={p.surface} stroke={p.text} strokeWidth={3.2} strokeLinejoin="round" />
        <path d="M 17 15 L 83 15 L 83 52 C 83 73 66 87 50 94 C 34 87 17 73 17 52 Z" fill="none" stroke={p.accent} strokeWidth={1.6} strokeLinejoin="round" />
        <line x1={24} y1={30} x2={76} y2={30} stroke={p.accent} strokeWidth={1.6} />
        <text x={50} y={70} textAnchor="middle" fontFamily={FONT.display} fontWeight={800} fontSize={36} letterSpacing="0.02em" fill={p.text}>{letters}</text>
      </svg>
    );
  }
  // roundel: outer ring, inner ring, monogram, two small stars
  return (
    <svg viewBox="0 0 100 100" width={size} height={size} style={{opacity: k, overflow: 'visible', ...style}}>
      <circle cx={50} cy={50} r={46} fill={p.surface} stroke={p.accent} strokeWidth={3.2} />
      <circle cx={50} cy={50} r={37} fill="none" stroke={p.text} strokeWidth={1.4} strokeOpacity={0.7} />
      <text x={50} y={63} textAnchor="middle" fontFamily={FONT.display} fontWeight={800} fontSize={36} letterSpacing="0.02em" fill={p.text}>{letters}</text>
      {[-1, 1].map((s) => (
        <path key={s} transform={`translate(${50 + s * 26} 50) scale(0.42)`} d="M 0 -9 L 2.6 -2.8 L 9 -2.8 L 3.9 1.2 L 5.6 8 L 0 4 L -5.6 8 L -3.9 1.2 L -9 -2.8 L -2.6 -2.8 Z" fill={p.accent} />
      ))}
    </svg>
  );
};
