// P05 CHAPTER RAIL (educational interface). Problem: the chapter tag is on screen ~90-95 % of the time (measured: 004 399 of
// 418 s) but only says WHICH chapter; WHERE the learner is in the lesson is shown by a 6 px progress line at the bottom
// (= 1.2 CSS px inline on a phone: invisible) and "how much of this part is left" by nothing. On a 7-8 minute lesson
// that is the information a learner uses to decide to keep watching.
// Solution: the tag upgraded into one top-left rail built from the episode's own 'chapter' items: number + title (Anton 34 px)
// + "n/total", and numbered segments (done = deep gold, current = gold filling with the chapter's progress, next = dim).
// 12 px segments (2.4 CSS px inline, 4.3 px landscape). Hidden under full-screen cards. Replaces 'tag' + 'progress'.
import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import type {LearnItem} from '../E2ALearn';
import {C, F, clamp, fade} from './tokens';

type Ch = Extract<LearnItem, {type: 'chapter'}>;
export type RailOpts = {left?: number; top?: number; segW?: number; segH?: number; titleSize?: number; layout?: 'h' | 'v'};

export const chapterSpans = (items: LearnItem[]) => {
  const ch = items.filter((s): s is Ch => s.type === 'chapter').sort((a, b) => a.from - b.from);
  const outro = items.find((s) => s.type === 'outro' || s.type === 'summary');
  const end = outro ? outro.from : Math.max(...items.map((s) => s.to));
  return ch.map((c, i) => ({n: c.n, total: c.total, title: c.title, from: c.from, to: i + 1 < ch.length ? ch[i + 1].from : end}));
};

export const ChapterRail: React.FC<{items: LearnItem[]; opts?: RailOpts}> = ({items, opts = {}}) => {
  const frame = useCurrentFrame();
  const {fps, width} = useVideoConfig();
  const t = frame / fps;
  const spans = React.useMemo(() => chapterSpans(items), [items]);
  if (!spans.length) return null;
  const k = spans.findIndex((s) => t >= s.from && t < s.to);
  if (k < 0) return null;
  const cur = spans[k];
  const full = items.some((s) => ['chapter', 'intro', 'table', 'diagram', 'summary', 'outro', 'thumb'].includes(s.type) && t >= s.from && t < s.to);
  // fade in after the chapter card leaves, out under full-screen cards
  const o = full ? 0 : fade(t - cur.from, cur.to - cur.from, 0.8, 0.3);
  if (o <= 0.001) return null;
  const v = (opts.layout ?? (width < 1200 ? 'v' : 'h')) === 'v';
  const total = Math.max(cur.total, spans.length);
  const segW = opts.segW ?? (v ? Math.floor(Math.min(80, 900 / total)) : 54), segH = opts.segH ?? 12;
  const prog = clamp((t - cur.from) / (cur.to - cur.from));
  return (
    <div data-qc="chapterRail" style={{position: 'absolute', left: opts.left ?? (v ? 60 : 64), top: opts.top ?? (v ? 150 : 50), opacity: o,
      background: `rgba(${C.navyRgb},0.82)`, padding: '14px 20px 16px', borderLeft: `6px solid ${C.gold}`}}>
      <div style={{display: 'flex', alignItems: 'baseline', gap: 14}}>
        <div style={{font: `400 ${(opts.titleSize ?? 34) + 10}px/1 ${F.display}`, color: C.gold, fontVariantNumeric: 'tabular-nums'}}>{String(cur.n).padStart(2, '0')}</div>
        <div style={{font: `400 ${opts.titleSize ?? 34}px/1 ${F.display}`, color: C.white, letterSpacing: 1.5, maxWidth: v ? 820 : 760, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>{cur.title}</div>
        <div style={{font: `700 20px/1 ${F.body}`, color: 'rgba(255,255,255,0.75)', letterSpacing: 3}}>{cur.n}/{total}</div>
      </div>
      <div style={{display: 'flex', gap: 6, marginTop: 12}}>
        {Array.from({length: total}, (_, i) => {
          const n = i + 1;
          const done = n < cur.n, now = n === cur.n;
          return (
            <div key={i} style={{width: segW, height: segH, background: done ? C.goldDeep : 'rgba(255,255,255,0.14)', boxShadow: now ? `inset 0 0 0 2px ${C.gold}` : undefined, position: 'relative'}}>
              {now && <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: `${prog * 100}%`, background: C.gold}} />}
            </div>
          );
        })}
      </div>
    </div>
  );
};
