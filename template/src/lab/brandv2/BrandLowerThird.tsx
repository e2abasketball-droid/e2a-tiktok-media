// E2A Lab P10 Brand Engine v2: lower third (concept name + the read), styled to match the brand's scoreboard family.
import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import type {BrandConfig} from '../brandkit';
import {brandLook, easeOut} from './look';
import {loadBrandFonts} from './fonts';

export type BrandLowerThirdProps = {brand: BrandConfig; crest: string; title: string; sub?: string; bottom?: number};

export const BrandLowerThird: React.FC<BrandLowerThirdProps> = ({brand, crest, title, sub, bottom = 250}) => {
  loadBrandFonts();
  const frame = useCurrentFrame(); const {fps} = useVideoConfig(); const s = frame / fps;
  const L = brandLook(brand, crest);
  const e = easeOut(s / 0.45); const e2 = easeOut((s - 0.2) / 0.45);
  const st = L.scoreboard;
  const light = st === 'pill' || st === 'minimal';
  const plate = light ? '#FFFFFF' : st === 'slash' ? '#0A0A0A' : L.identity;
  const ink = light ? L.ink : st === 'slash' ? '#FFFFFF' : L.onIdentity;
  const radius = st === 'pill' ? 28 : 0;
  return (
    <div style={{position: 'absolute', left: 64, right: 64, bottom, transform: `${st === 'slash' ? 'skewX(-8deg) ' : ''}translateX(${(1 - e) * -80}px)`, opacity: e}}>
      <div style={{display: 'inline-block', background: plate, borderRadius: radius, padding: '22px 34px', borderLeft: `${st === 'minimal' ? 6 : 14}px solid ${L.accent}`,
        boxShadow: '0 10px 30px rgba(0,0,0,0.35)'}}>
        <div style={{fontFamily: L.type.display, fontWeight: L.type.displayW, fontSize: 58, lineHeight: 1.05, color: ink, textTransform: st === 'minimal' ? 'none' : 'uppercase'}}>{title}</div>
        {sub && <div style={{fontFamily: L.type.body, fontWeight: L.type.bodyW, fontSize: 34, color: ink, opacity: 0.85 * e2, marginTop: 8}}>{sub}</div>}
      </div>
    </div>
  );
};
