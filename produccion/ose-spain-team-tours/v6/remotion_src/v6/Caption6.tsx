import React from 'react';
import {FONT_S as FONT} from './theme6';
import {Word2} from '../v2/Word2';

export type W2 = {text: string; t: number; c?: string};
export type L2 = {size: number; weight: number; track?: number; color?: string; gap?: number; words: W2[]};
export type Cap2 = {id: string; kind: 'cap'; start: number; end: number; y: number; lines: L2[]; exit?: number};

export const Caption6: React.FC<{cue: Cap2; now: number}> = ({cue, now}) => {
  // visible strictly inside [start, end): windows are snapped to the picture cuts
  if (now < cue.start || now >= cue.end) return null;
  const ex = cue.exit ?? 0.1;
  const exitP = Math.max(0, Math.min(1, (now - (cue.end - ex)) / ex));
  return (
    <div style={{position: 'absolute', left: 40, width: 1000, bottom: 1920 - cue.y, fontFamily: FONT, textAlign: 'center'}}>
      {cue.lines.map((l, i) => (
        <div key={i} style={{display: 'flex', justifyContent: 'center', alignItems: 'baseline', flexWrap: 'nowrap',
          columnGap: `${0.25 * l.size}px`, lineHeight: 1.08, marginTop: i ? (l.gap ?? 0.06 * l.size) : 0}}>
          {l.words.map((w, k) => (
            <Word2 key={k} text={w.text} t={w.t} now={now} size={l.size} weight={l.weight} track={l.track ?? 0}
              color={w.c ?? l.color ?? 'white'} exitP={exitP} />
          ))}
        </div>
      ))}
    </div>
  );
};
