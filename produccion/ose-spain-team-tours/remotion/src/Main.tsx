import React, {useEffect, useState} from 'react';
import {AbsoluteFill, continueRender, delayRender, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {CueFile, CaptionCue, TitleCue, EndCue} from './types';
import {Caption} from './Caption';
import {Title} from './Title';
import {EndBackground, EndCard} from './EndCard';

export type MainProps = {cuesFile: string; pic: string; endVariant: 'footage' | 'dark'; e2aLogo: 'white' | 'color'; safe: boolean};

const fontCss = () => `@font-face{font-family:'MontserratVF';src:url('${staticFile('fonts/Montserrat-VF.ttf')}') format('truetype');font-weight:100 900;font-style:normal;font-display:block;}`;

export const Main: React.FC<MainProps> = ({cuesFile, pic, endVariant, e2aLogo, safe}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const now = frame / fps;
  const [data, setData] = useState<CueFile | null>(null);
  const [h1] = useState(() => delayRender('cues'));
  const [h2] = useState(() => delayRender('fonts'));
  useEffect(() => {
    fetch(staticFile(cuesFile)).then((r) => r.json()).then((d) => {setData(d); continueRender(h1);});
  }, [cuesFile, h1]);
  useEffect(() => {
    const st = document.createElement('style'); st.innerHTML = fontCss(); document.head.appendChild(st);
    Promise.all([300, 400, 500, 600, 700, 800].map((w) => (document as any).fonts.load(`${w} 64px MontserratVF`))).then(() => continueRender(h2));
  }, [h2]);
  if (!data) return null;
  const end = data.cues.find((c) => c.kind === 'end') as EndCue | undefined;
  const blurEnd = end && endVariant === 'footage' && now >= end.start ? Math.min(1, (now - end.start) / 0.6) * 7 : 0;
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <AbsoluteFill style={{filter: blurEnd > 0.05 ? `blur(${blurEnd.toFixed(2)}px)` : undefined, transform: blurEnd > 0 ? 'scale(1.02)' : undefined}}>
        <OffthreadVideo src={staticFile(pic)} muted />
      </AbsoluteFill>
      {end && <EndBackground cue={end} now={now} variant={endVariant} />}
      {data.cues.map((c) => {
        if (c.kind === 'caption') return <Caption key={c.id} cue={c as CaptionCue} now={now} />;
        if (c.kind === 'title') return <Title key={c.id} cue={c as TitleCue} now={now} e2a={e2aLogo} />;
        if (c.kind === 'end') return <EndCard key={c.id} cue={c as EndCue} now={now} e2a={e2aLogo} />;
        return null;
      })}
      {safe && (
        <AbsoluteFill style={{pointerEvents: 'none'}}>
          <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 250, background: 'rgba(255,0,0,0.18)'}} />
          <div style={{position: 'absolute', left: 0, bottom: 0, width: 1080, height: 420, background: 'rgba(255,0,0,0.18)'}} />
          <div style={{position: 'absolute', right: 0, top: 960, width: 140, height: 540, background: 'rgba(255,0,0,0.18)'}} />
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};
