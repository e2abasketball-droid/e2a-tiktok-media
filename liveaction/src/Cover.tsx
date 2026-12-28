import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
const NAVY = '#0B1C3D', GOLD = '#C9A24D';
// Reel cover: real frame from the shoot + campaign line. Text kept inside the 1080x1350 (4:5) grid crop.
export const Cover: React.FC<{frame: string}> = ({frame}) => (
  <AbsoluteFill style={{background: NAVY}}>
    <style>{`@font-face{font-family:'Anton';src:url('${staticFile('anton.woff2')}') format('woff2');}
    @font-face{font-family:'InterV';src:url('${staticFile('inter.woff2')}') format('woff2');font-weight:100 900;}`}</style>
    <Img src={staticFile(frame)} style={{width: 1080, height: 1920, objectFit: 'cover'}} />
    <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,28,61,0.15) 0%, rgba(11,28,61,0) 35%, rgba(11,28,61,0.55) 55%, rgba(11,28,61,0.92) 80%)'}} />
    <div style={{position: 'absolute', top: 1010, width: '100%', textAlign: 'center'}}>
      <div style={{fontFamily: 'InterV', fontWeight: 800, fontSize: 34, letterSpacing: 14, color: GOLD}}>E2A INSIDE BASKETBALL</div>
      <div style={{fontFamily: 'Anton', fontSize: 132, lineHeight: 1.04, color: '#fff', marginTop: 14, textShadow: '0 4px 20px rgba(0,0,0,0.5)'}}>WE WANT TO<br /><span style={{color: GOLD}}>VISIT YOUR CLUB</span></div>
      <div style={{height: 6, width: 520, background: GOLD, margin: '22px auto 0'}} />
    </div>
    <Img src={staticFile('e2a_logo_2026_color.png')} style={{position: 'absolute', top: 300, left: 90, width: 170}} />
  </AbsoluteFill>
);
