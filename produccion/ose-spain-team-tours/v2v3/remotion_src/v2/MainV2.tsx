import React, {useEffect, useState} from 'react';
import {AbsoluteFill, continueRender, delayRender, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Cap2, Caption2} from './Caption2';
import {Presents, PresentsCue} from './Presents';
import {Program, ProgramCue} from './Program';
import {End2, End2Cue, FadeOut} from './End2';

export type V2Props = {cuesFile: string; pic: string; safe: boolean};
type Cue = Cap2 | PresentsCue | ProgramCue | End2Cue;
const fontCss = () => `@font-face{font-family:'MontserratVF';src:url('${staticFile('fonts/Montserrat-VF.ttf')}') format('truetype');font-weight:100 900;font-style:normal;font-display:block;}`;

export const MainV2: React.FC<V2Props> = ({cuesFile, pic, safe}) => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const now = frame / fps;
  const [data, setData] = useState<{cues: Cue[]; fade_t?: number} | null>(null);
  const [h1] = useState(() => delayRender('cues'));
  const [h2] = useState(() => delayRender('fonts'));
  useEffect(() => {fetch(staticFile(cuesFile)).then((r) => r.json()).then((d) => {setData(d); continueRender(h1);});}, [cuesFile, h1]);
  useEffect(() => {
    const st = document.createElement('style'); st.innerHTML = fontCss(); document.head.appendChild(st);
    Promise.all([400, 500, 600, 700, 800].map((w) => (document as any).fonts.load(`${w} 64px MontserratVF`))).then(() => continueRender(h2));
  }, [h2]);
  if (!data) return null;
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <OffthreadVideo src={staticFile(pic)} muted />
      {/* soft cinematic floor for the lower third: captions stay readable on bright parquet, IG UI sits on it */}
      <div style={{position: 'absolute', left: 0, top: 1060, width: 1080, height: 860,
        background: 'linear-gradient(180deg, rgba(0,0,0,0) 0%, rgba(0,0,0,0.2) 35%, rgba(0,0,0,0.38) 70%, rgba(0,0,0,0.46) 100%)'}} />
      {data.cues.map((c, i) => {
        if (c.kind === 'cap') return <Caption2 key={i} cue={c} now={now} />;
        if (c.kind === 'presents') return <Presents key={i} cue={c} now={now} />;
        if (c.kind === 'program') return <Program key={i} cue={c} now={now} />;
        if (c.kind === 'end') return <End2 key={i} cue={c} now={now} />;
        return null;
      })}
      {data.fade_t !== undefined && <FadeOut t={data.fade_t} end={durationInFrames / fps} now={now} />}
      {safe && (
        <AbsoluteFill>
          <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 250, background: 'rgba(255,0,0,0.18)'}} />
          <div style={{position: 'absolute', left: 0, bottom: 0, width: 1080, height: 420, background: 'rgba(255,0,0,0.18)'}} />
          <div style={{position: 'absolute', right: 0, top: 960, width: 140, height: 540, background: 'rgba(255,0,0,0.18)'}} />
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};
