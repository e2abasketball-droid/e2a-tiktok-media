import React, {useEffect, useState} from 'react';
import {AbsoluteFill, continueRender, delayRender, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Cap2} from '../v2/Caption2';
import {Caption6} from './Caption6';
import {Title6} from './Title6';
import {TitleCue, Scrim, ScrimCue, Flare, FlareCue} from '../v4/Title4';
import {End6, End6Cue} from './End6';

export type V6Props = {cuesFile: string; pic: string; safe: boolean; overlay?: string};
type Cue = Cap2 | TitleCue | ScrimCue | End6Cue | FlareCue;
const FACES: [string, string, number][] = [['BarlowC', 'BarlowCondensed-600', 600], ['BarlowC', 'BarlowCondensed-700', 700], ['BarlowC', 'BarlowCondensed-800', 800],
  ['BarlowSC', 'BarlowSemiCondensed-500', 500], ['BarlowSC', 'BarlowSemiCondensed-600', 600], ['BarlowSC', 'BarlowSemiCondensed-700', 700]];
const fontCss = () => FACES.map(([fam, file, w]) => `@font-face{font-family:'${fam}';src:url('${staticFile(`fonts/${file}.woff2`)}') format('woff2');font-weight:${w};font-style:normal;font-display:block;}`).join('');

export const MainV6: React.FC<V6Props> = ({cuesFile, pic, safe}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const now = frame / fps;
  const [data, setData] = useState<{cues: Cue[]} | null>(null);
  const [h1] = useState(() => delayRender('cues'));
  const [h2] = useState(() => delayRender('fonts'));
  useEffect(() => {fetch(staticFile(cuesFile)).then((r) => r.json()).then((d) => {setData(d); continueRender(h1);});}, [cuesFile, h1]);
  useEffect(() => {
    const st = document.createElement('style'); st.innerHTML = fontCss(); document.head.appendChild(st);
    Promise.all(FACES.map(([fam, , w]) => (document as any).fonts.load(`${w} 64px ${fam}`))).then(() => continueRender(h2));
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
        if (c.kind === 'cap') return <Caption6 key={i} cue={c} now={now} />;
        if (c.kind === 'title') return <Title6 key={i} cue={c} now={now} />;
        if (c.kind === 'end6') return <End6 key={i} cue={c} now={now} />;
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
