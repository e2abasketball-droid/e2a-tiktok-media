import React from 'react';
import {CaptionCue, Line} from './types';
import {AnimatedWord} from './AnimatedWord';
import {easeInOut, FONT} from './theme';

const Row: React.FC<{line: Line; now: number; align: string; exitP: number; sheenT?: number}> = ({line, now, align, exitP, sheenT}) => {
  const items: {w: any; l: Line}[] = line.words.map((w) => ({w, l: line}));
  if (line.tail) line.tail.words.forEach((w) => items.push({w, l: line.tail as Line}));
  return (
    <div style={{display: 'flex', flexWrap: 'nowrap', alignItems: 'baseline', justifyContent: align === 'center' ? 'center' : 'flex-start',
      lineHeight: line.lh, columnGap: `${0.24 * line.size}px`}}>
      {items.map(({w, l}, i) => (
        <AnimatedWord key={i} text={w.text} t={w.t} now={now} size={l.size} weight={l.weight} color={w.color ?? l.color}
          track={l.track} upper={l.upper} exitP={exitP} sheenT={(w.color ?? l.color) === 'orange' ? sheenT : undefined} />
      ))}
    </div>
  );
};

export const Caption: React.FC<{cue: CaptionCue; now: number}> = ({cue, now}) => {
  // Visible strictly inside the cue window, which is snapped to the same frames as the picture cuts,
  // so a caption never leaks one frame onto the neighbouring shot.
  if (now < cue.start || now >= cue.end) return null;
  let exitP = 0;
  if (cue.exit === 'fade') exitP = Math.max(0, (now - (cue.end - 0.22)) / 0.22);
  let y = cue.y;
  if (cue.move && now > cue.move.t) y = cue.y + (cue.move.y - cue.y) * easeInOut((now - cue.move.t) / cue.move.dur);
  const pos: React.CSSProperties = {position: 'absolute', fontFamily: FONT, width: 1000,
    left: cue.align === 'center' ? cue.x - 500 : cue.x, ...(cue.anchor === 'top' ? {top: y} : {bottom: 1920 - y})};
  const scrimA = cue.scrim ? cue.scrim * Math.min(1, (now - cue.start) / 0.18) * (1 - exitP) : 0;
  return (
    <>
    {scrimA > 0 && <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1100, opacity: scrimA,
      background: 'linear-gradient(180deg, rgba(0,0,0,0.0) 0%, rgba(0,0,0,0.85) 22%, rgba(0,0,0,0.6) 45%, rgba(0,0,0,0) 72%)'}} />}
    <div style={pos}>
      {cue.lines.map((l, i) => <Row key={i} line={l} now={now} align={cue.align} exitP={exitP} sheenT={cue.sheen_t} />)}
    </div>
    </>
  );
};
