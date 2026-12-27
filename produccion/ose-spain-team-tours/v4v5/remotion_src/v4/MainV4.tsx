import React, {useEffect, useState} from 'react';
import {AbsoluteFill, continueRender, delayRender, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Cap2, Caption2} from '../v2/Caption2';
import {Presents, PresentsCue} from '../v2/Presents';
import {Title4, TitleCue, Scrim, ScrimCue, Flare, FlareCue} from './Title4';
import {End4, End4Cue} from './End4';

export type V4Props = {cuesFile: string; pic: string; safe: boolean; overlay?: string};
type Cue = Cap2 | PresentsCue | TitleCue | ScrimCue | End4Cue | FlareCue;
const fontCss = () => `@font-face{font-family:'MontserratVF';src:url('${staticFile('fonts/Montserrat-VF.ttf')}') format('truetype');font-weight:100 900;font-style:normal;font-display:block;}`;

export const MainV4: React.FC<V4Props> = ({cuesFile, pic, safe}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const now = frame / fps;
  const [data, setData] = useState<{cues: Cue[]} | null>(null);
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
      {/* soft lower floor: subtitles stay readable on bright parquet; no box or plate */}
      <div style={{position: 'absolute', left: 0, top: 1120, width: 1080, height: 800,
        background: 'linear-gradient(180deg, rgba(0,0,0,0) 0%, rgba(0,0,0,0.18) 32%, rgba(0,0,0,0.34) 62%, rgba(0,0,0,0.42) 100%)'}} />
      {data.cues.map((c, i) => {
        if (c.kind === 'scrim') return <Scrim key={i} cue={c} now={now} />;
        if (c.kind === 'cap') return <Caption2 key={i} cue={c} now={now} />;
        if (c.kind === 'presents') return <Presents key={i} cue={c} now={now} />;
        if (c.kind === 'title') return <Title4 key={i} cue={c} now={now} />;
        if (c.kind === 'end4') return <End4 key={i} cue={c} now={now} />;
        if (c.kind === 'flare') return <Flare key={i} cue={c} now={now} />;
        return null;
      })}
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
