// MDS v1 — SubtitleTrack: renders phrase groups from tools/mds/mds_subs.py in one of 8 styles (styles.ts).
// Position per group (never changes inside a group), in priority order:
//   1. `positions` prop (output of tools/mds/mds_subject_conflicts.py: Viterbi over groups, with hysteresis)
//   2. `slot` / `y` written into the group by the same tool (--write-into)
//   3. `subjects` prop: render-time avoidance with core/layout (sampled at start / middle / end of each group,
//      keeps the previous slot while it is clean, returns to the default slot when that is clean)
//   4. the style's default slot (bottom band, y 1290 at 1080x1920 = owner default)
// Deterministic: a pure function of the frame (no CSS animation, no random).
import React, {useMemo} from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {C, FONT, TRACK} from '../core/tokens';
import {ramp, clamp01} from '../core/motion';
import {Subject, conflicts, inside} from '../core/layout';
import {safeBox} from '../core/tokens';
import {SUB_MAX_W, SUB_SLOTS, SUB_STYLES, SubSlot, SubStyle, SubStyleId} from './styles';

export type SubWord = {text: string; start: number; end: number; emph?: boolean};
export type SubGroup = {
  id: number; start: number; end: number; lines: string[]; words: SubWord[]; text?: string;
  emphasis?: {index: number; word: string; kind: 'number' | 'name' | 'key_noun'} | null;
  slot?: SubSlot; y?: number; speaker?: string;
};
export type SubsData = {groups: SubGroup[]; meta?: Record<string, unknown>};
export type SubPosition = {id: number; slot: SubSlot; y?: number};
/** Same JSON as tools/mds/mds_subject_conflicts.py input: boxes in px, linear between keys. */
export type SubjectTrack = {id?: string; kind: Subject['kind']; keys: {t: number; x: number; y: number; w: number; h: number}[]; label?: string};

export const trackBoxAt = (tr: SubjectTrack, t: number) => {
  const ks = tr.keys;
  if (!ks.length || t < ks[0].t - 1e-9 || t > ks[ks.length - 1].t + 1e-9) return null;
  for (let i = 0; i < ks.length - 1; i++) {
    const a = ks[i], b = ks[i + 1];
    if (t >= a.t && t <= b.t) {
      const u = b.t === a.t ? 0 : (t - a.t) / (b.t - a.t);
      return {x: a.x + (b.x - a.x) * u, y: a.y + (b.y - a.y) * u, w: a.w + (b.w - a.w) * u, h: a.h + (b.h - a.h) * u};
    }
  }
  const l = ks[ks.length - 1];
  return {x: l.x, y: l.y, w: l.w, h: l.h};
};

const shapeOf = (w: number, h: number) => (h > w ? '9x16' : '16x9') as '9x16' | '16x9';

/** Auto font size (px, native frame) for a group: longest line must fit the max width; clamped to the style range. */
export const subFontSize = (st: SubStyle, lines: string[], w: number, h: number) => {
  const shape = shapeOf(w, h);
  const k = shape === '9x16' ? w / 1080 : (h / 1080) * 0.85;
  const longest = Math.max(1, ...lines.map((l) => l.length));
  const cw = st.charW * (st.upper ? 1.1 : 1);
  const fit = SUB_MAX_W[shape] / (longest * cw);
  return Math.max(st.size.min, Math.min(st.size.max, fit / (k || 1))) * k;
};

/** Estimated box of a group's text block (used for render-time avoidance and debug outlines). */
export const subBox = (st: SubStyle, g: SubGroup, y: number, w: number, h: number) => {
  const fs = subFontSize(st, g.lines, w, h);
  const longest = Math.max(1, ...g.lines.map((l) => l.length));
  const tw = Math.min(SUB_MAX_W[shapeOf(w, h)], longest * fs * st.charW * (st.upper ? 1.1 : 1)) + (st.plate ? 2 * st.plate.padX : 24);
  const th = g.lines.length * fs * st.lineHeight + (st.plate ? 2 * st.plate.padY : 12) + (st.speakerTag ? fs * 0.75 : 0);
  const x = st.align === 'left' ? (w - SUB_MAX_W[shapeOf(w, h)]) / 2 : (w - tw) / 2;
  return {x, y: y - (st.plate ? st.plate.padY : 6), w: tw, h: th};
};

const solveRenderTime = (groups: SubGroup[], subjects: SubjectTrack[], st: SubStyle, w: number, h: number) => {
  const slots = SUB_SLOTS[shapeOf(w, h)];
  const order: SubSlot[] = ['bottom', 'top', 'mid'];
  const safe = safeBox(w, h);
  const cost = (g: SubGroup, s: SubSlot) => {
    const b = subBox(st, g, slots[s], w, h);
    let worst = 0;
    for (const t of [g.start, (g.start + g.end) / 2, g.end, g.start + (g.end - g.start) * 0.25, g.start + (g.end - g.start) * 0.75]) {
      const subs: Subject[] = subjects.map((tr) => {
        const bb = trackBoxAt(tr, t);
        return bb ? ({...bb, kind: tr.kind, id: tr.id} as Subject) : null;
      }).filter(Boolean) as Subject[];
      const c = conflicts(b, subs).reduce((a, x) => a + x.overlap * (x.subject.kind === 'ball' ? 4 : x.subject.kind === 'face' ? 3 : 2), 0);
      worst = Math.max(worst, c);
    }
    return worst + (inside(b, safe, 4) ? 0 : 5);
  };
  const out: Record<number, SubSlot> = {};
  let prev: SubSlot = 'bottom';
  for (const g of groups) {
    const cs = order.map((s) => ({s, c: cost(g, s)}));
    const clean = (s: SubSlot) => cs.find((x) => x.s === s)!.c === 0;
    let pick: SubSlot;
    if (clean('bottom')) pick = 'bottom';
    else if (clean(prev)) pick = prev;
    else pick = cs.reduce((a, b) => (b.c < a.c ? b : a)).s;
    out[g.id] = pick;
    prev = pick;
  }
  return out;
};

export type SubtitleTrackProps = {
  data: SubsData;
  styleId?: SubStyleId;
  style?: SubStyle;
  positions?: SubPosition[];
  subjects?: SubjectTrack[];
  /** seconds added to the Sequence time before lookup (to reuse a subs file on a shifted timeline) */
  offset?: number;
  speaker?: string;
  /** hairline outline of the text block (review / demos only) */
  debugBoxes?: boolean;
};

const lineWords = (g: SubGroup) => {
  // map each display line to its words (lines are joins of the words in order)
  const res: SubWord[][] = [];
  let wi = 0;
  for (const l of g.lines) {
    const n = l.split(' ').filter(Boolean).length;
    res.push(g.words.slice(wi, wi + n));
    wi += n;
  }
  return res;
};

export const SubtitleTrack: React.FC<SubtitleTrackProps> = ({data, styleId = 'sports-minimal', style, positions, subjects, offset = 0, speaker, debugBoxes}) => {
  const frame = useCurrentFrame();
  const {fps, width: W, height: H} = useVideoConfig();
  const st = style ?? SUB_STYLES[styleId];
  const t = frame / fps + offset;
  const shape = shapeOf(W, H);
  const slots = SUB_SLOTS[shape];
  const rt = useMemo(() => (subjects && !positions ? solveRenderTime(data.groups, subjects, st, W, H) : null), [data, subjects, positions, st, W, H]);
  const g = data.groups.find((x) => t >= x.start && t < x.end);
  if (!g) return null;
  const pos = positions?.find((p) => p.id === g.id);
  const slot: SubSlot = pos?.slot ?? g.slot ?? rt?.[g.id] ?? 'bottom';
  // positions / slots are authored at 1080 px (short side); scale to the real frame
  const unit = shape === '9x16' ? W / 1080 : H / 1080;
  const fs = subFontSize(st, g.lines, W, H);
  // a speaker tag sits ABOVE the slot line so the text keeps the same baseline band as the other styles
  const y = (pos?.y ?? g.y ?? slots[slot]) * unit - (st.speakerTag && (speaker ?? g.speaker) ? fs * 0.68 : 0);
  const f = frame + offset * fps;
  const f0 = g.start * fps, f1 = g.end * fps;
  const outK = 1 - ramp(f, f1 - st.exitFrames, st.exitFrames, 'exit');
  const lw = lineWords(g);
  const maxW = SUB_MAX_W[shape] * unit;
  const emphKind = g.emphasis?.kind;

  const lineStyle = (i: number): React.CSSProperties => {
    const s0 = f0 + (st.enter.stagger ?? 0) * i;
    const k = st.enter.kind === 'slow-fade' ? ramp(f, s0, st.enter.frames, 'calm') : ramp(f, s0, st.enter.frames, 'enter');
    switch (st.enter.kind) {
      case 'rise': return {opacity: k, transform: `translateY(${(1 - k) * 14}px)`};
      case 'mask': return {transform: `translateY(${(1 - k) * 72}%)`};
      case 'blur': return {opacity: k, filter: `blur(${(1 - k) * 8}px)`};
      case 'slow-fade': return {opacity: k};
      case 'punch': return {};
      default: return {opacity: k};
    }
  };
  const blockK = st.enter.kind === 'punch' ? ramp(f, f0, st.enter.frames, 'punch') : 1;
  const blockStyle: React.CSSProperties = st.enter.kind === 'punch'
    ? {transform: `scale(${1.07 - 0.07 * blockK})`, opacity: clamp01(ramp(f, f0, 2, 'linear'))}
    : st.enter.kind === 'blur' ? {} : {};

  const wordEl = (w: SubWord, i: number, last: boolean) => {
    const isE = !!w.emph && st.emphasis !== 'none' && (st.emphasis !== 'gold' || emphKind === 'number');
    const txt = w.text + (last ? '' : ' ');
    if (!isE) return <span key={i}>{txt}</span>;
    // emphasis applies to the word, not to its trailing punctuation
    const m = /^(.*?)([.,;:!?\u2026"')\]]*)$/.exec(w.text);
    const core = m ? m[1] : w.text, punct = m ? m[2] : '';
    const tail = punct + (last ? '' : ' ');
    if (st.emphasis === 'weight') return <span key={i}><span style={{fontWeight: st.emphWeight ?? 700}}>{core}</span>{tail}</span>;
    if (st.emphasis === 'gold') return <span key={i}><span style={{color: C.gold}}>{core}</span>{tail}</span>;
    if (st.emphasis === 'scale-gold') {
      const k = ramp(f, f0 + 2, 6, 'settle');
      return (
        <span key={i}>
          <span style={{display: 'inline-block', color: C.gold, transform: `scale(${1 + 0.1 * k})`, transformOrigin: '50% 80%', margin: `0 ${0.08 * fs * k}px`}}>{core}</span>
          {tail}
        </span>
      );
    }
    // underline: gold bar draws in under the key term (education)
    const k = ramp(f, f0 + 4, 9, 'enter');
    return (
      <span key={i}>
        <span style={{position: 'relative', display: 'inline-block'}}>
          {core}
          <span style={{position: 'absolute', left: 0, right: 0, bottom: -fs * 0.13, height: Math.max(3, fs * 0.06), background: C.gold, transformOrigin: '0 50%', transform: `scaleX(${k})`, borderRadius: 2}} />
        </span>
        {tail}
      </span>
    );
  };

  const box = subBox(st, g, y, W, H);
  const left = st.align === 'left';
  return (
    <>
      {debugBoxes && <div style={{position: 'absolute', left: box.x, top: box.y, width: box.w, height: box.h, border: `2px dashed ${C.haze}`, borderRadius: 6}} />}
      <div style={{position: 'absolute', top: y, left: left ? (W - maxW) / 2 : 0, right: left ? undefined : 0, width: left ? maxW : undefined,
        display: 'flex', justifyContent: left ? 'flex-start' : 'center', opacity: outK, zIndex: 40}}>
        <div style={{position: 'relative', maxWidth: maxW, textAlign: st.align, ...blockStyle,
          ...(st.plate ? {background: st.plate.bg, padding: `${st.plate.padY}px ${st.plate.padX}px`, borderRadius: st.plate.radius, borderLeft: st.plate.rule ? `3px solid ${st.plate.rule}` : undefined} : {}),
          ...(st.rule ? {paddingLeft: 26, borderLeft: `3px solid ${C.gold}`} : {})}}>
          {st.speakerTag && (speaker ?? g.speaker) && (
            <div style={{fontFamily: FONT.sub, fontWeight: 700, fontSize: fs * 0.5, letterSpacing: TRACK.label, textTransform: 'uppercase', color: C.gold,
              marginBottom: fs * 0.18, opacity: ramp(f, f0, 6, 'enter'), textShadow: '0 1px 6px rgba(0,0,0,0.5)'}}>{speaker ?? g.speaker}</div>
          )}
          {lw.map((ws, i) => (
            <div key={i} style={{overflow: st.enter.kind === 'mask' ? 'hidden' : 'visible', paddingBottom: st.enter.kind === 'mask' ? fs * 0.06 : 0}}>
              <div style={{fontFamily: st.font, fontWeight: st.weight, fontSize: fs, lineHeight: st.lineHeight, letterSpacing: st.tracking,
                textTransform: st.upper ? 'uppercase' : 'none', color: st.color, textShadow: st.shadow, whiteSpace: 'nowrap', ...lineStyle(i)}}>
                {ws.map((w, j) => wordEl(w, j, j === ws.length - 1))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </>
  );
};
