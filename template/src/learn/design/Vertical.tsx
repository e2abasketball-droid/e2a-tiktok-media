// P12 VERTICAL (9:16) LEARN LAYER pieces: a slim title band (2026 logo, never redrawn) and full-height chapter cards.
// Everything sits inside the IG/TikTok safe box: top 0-16 % (title band + chapter rail), bottom 26 % kept for captions/UI.
import React from 'react';
import {Img, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {LOGO, LOGO_ASPECT} from '../../brand';
import type {LearnItem} from '../E2ALearn';
import type {EpisodeLike} from './clock';
import {C, F, easeOut, fade} from './tokens';

/* eslint-disable @typescript-eslint/no-explicit-any */
export const VerticalTitle: React.FC<{episode: EpisodeLike; learn: LearnItem[]}> = ({episode}) => {
  const title = String((episode as any).title ?? '');
  const m = title.match(/LEARN\s+(\d+)\s*-\s*(.*)$/i);
  const code = m ? `E2A LEARN ${m[1]}` : 'E2A LEARN';
  const name = (m ? m[2] : title).toUpperCase();
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 132, background: `linear-gradient(180deg, rgba(${C.navyRgb},0.96) 0%, rgba(${C.navyRgb},0.82) 75%, rgba(${C.navyRgb},0) 100%)`,
      display: 'flex', alignItems: 'center', gap: 22, padding: '0 60px'}}>
      <Img src={staticFile(LOGO)} style={{height: 84, width: 84 * LOGO_ASPECT}} />
      <div>
        <div style={{font: `800 22px/1 ${F.body}`, letterSpacing: 6, color: C.gold}}>{code}</div>
        <div style={{font: `400 40px/1.05 ${F.display}`, color: C.white, letterSpacing: 1, marginTop: 6, maxWidth: 820, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>{name}</div>
      </div>
    </div>
  );
};

export const VerticalChapterCard: React.FC<{learn: LearnItem[]}> = ({learn}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const s = learn.find((x): x is Extract<LearnItem, {type: 'chapter'}> => x.type === 'chapter' && t >= x.from && t < x.to);
  if (!s) return null;
  const age = t - s.from, dur = s.to - s.from;
  const o = fade(age, dur, 0.35, 0.45);
  const u = easeOut((age - 0.1) / 0.6);
  return (
    <div style={{position: 'absolute', inset: 0, background: `linear-gradient(180deg, rgba(${C.navyRgb},0.55) 0%, rgba(${C.navyRgb},0.95) 30%, rgba(${C.navyRgb},0.95) 70%, rgba(${C.navyRgb},0.55) 100%)`, opacity: o}}>
      <div style={{position: 'absolute', left: 80, right: 80, top: 600}}>
        <div style={{font: `400 260px/0.9 ${F.display}`, color: C.gold, opacity: u, transform: `translateY(${(1 - u) * 30}px)`}}>{String(s.n).padStart(2, '0')}</div>
        <div style={{font: `800 30px ${F.body}`, letterSpacing: 9, color: 'rgba(255,255,255,0.8)', marginTop: 10}}>CHAPTER {s.n} / {s.total}</div>
        <div style={{height: 6, width: 300 * easeOut((age - 0.3) / 0.6), background: C.gold, margin: '30px 0'}} />
        <div style={{font: `400 112px/1.02 ${F.display}`, color: C.white, letterSpacing: 2}}>{s.title}</div>
        {s.sub && <div style={{font: `600 40px/1.3 ${F.body}`, color: 'rgba(255,255,255,0.85)', marginTop: 26}}>{s.sub}</div>}
      </div>
    </div>
  );
};
