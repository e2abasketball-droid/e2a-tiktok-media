// E2A Learn 2D layer for the Graphics Engine (bridge tools/gev2/learn/bridge.py, docs/graphics-engine-v2/LEARN_BRIDGE.md).
// Copy of the LearnLayer of src/learn/E2ALearn.tsx (union of the corrected versions: SYS-4/5 of 13 Dec + caption pos/top/bottom of
// E2AL-001 V4), without the Tactical3D engine. Same items, same timing (seconds of the episode = seconds of the piece).
// E2A LEARN (premium 16:9 masterclass library), 2026-12-08, pilot E2AL-001 "How to Attack a 2-3 Zone Defense".
// Additive composition: the unchanged Tactical3D engine (court, players, ball, 3D telestration, voice) underneath, and the
// reusable E2A Learn graphic layer on top (intro, chapter cards, chapter tag, key-point panel, captions, mode badges,
// summary, end card, legend, chapter progress). Nothing here changes Tactical3D defaults or the social-media pipeline.
// All times are GLOBAL seconds (the episode generator resolves them from the narration word timings).
import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import '../../theme';
import {LOGO, LOGO_ASPECT} from '../../brand';

const NAVY = '#0B1C3D';
const NAVY_RGB = '11,28,61';
const GOLD = '#C9A24D';
const RED = '#E5483A';
const WHITE = '#FFFFFF';
const ANTON = 'Anton, Impact, sans-serif';
const INTER = 'Inter, sans-serif';

type Timed = {from: number; to: number};
type Pt = {text: string; at: number; tone?: 'gold' | 'white' | 'red'};
export type LearnItem = Timed &
  (
    | {type: 'intro'; kicker: string; title: string[]; sub: string; code: string}
    | {type: 'chapter'; n: number; total: number; title: string; sub?: string}
    | {type: 'tag'; n: number; title: string}
    | {type: 'point'; heading: string; items: Pt[]; side?: 'right' | 'left'}
    /** pos 'top' (opt-in, 13 Dec audit SYS-3) ; top / bottom px (opt-in, E2AL-001 V4) */
    | {type: 'caption'; text: string; tone?: 'gold' | 'white' | 'red'; sub?: string; pos?: 'bottom' | 'top'; top?: number; bottom?: number}
    | {type: 'badge'; text: string; tone?: 'gold' | 'white' | 'red'}
    /** Common Mistakes verdict (9 Dec, owner review of E2AL-002): a 2-3 word stamp when a mistake or its correct version
     *  starts ("MISTAKE #3", "THE RIGHT WAY"); big at the top for `hold` s, then it settles into the top-right badge
     *  for the rest of the clip. Red = mistake, gold = correct. Reusable in any Learn "wrong, then right" section. */
    | {type: 'verdict'; kind: 'mistake' | 'correct'; label: string; hold?: number}
    | {type: 'summary'; heading: string; items: Pt[]}
    | {type: 'outro'; line1: string; line2: string}
    /** labels (2026-12-08 E2AL-003, opt-in): [offense, defense]; default = the E2AL-001 zone labels */
    | {type: 'legend'; labels?: [string, string]}
    /** freeze stamp (E2AL-059 gev2): gold corner brackets + small gold tag; the motion freeze is in shot.remap */
    | {type: 'freeze'; label?: string; /** E2AL-038 V2 (C-038-3 S-CONTRAST): navy plate + white text + gold edge */ tone?: 'navy'; labelTop?: number}
    | {type: 'progress'; marks: number[]; end: number}
    | {type: 'bug'}
    /** thumbnail overlay (render one still with only this item) */
    | {type: 'thumb'; kicker: string; badge: string; title: string[]; sub: string}
    /** 2026-12-08 E2AL-004 (additive): legend with custom labels (man-to-man lessons: 'MAN DEFENSE') */
    | {type: 'legend2'; off: string; def: string}
    /** 2026-12-08 E2AL-004: professional comparison table. Columns revealed at col.at, rows at row.at, `hi` = highlighted column */
    | {type: 'table'; heading: string; cols: {text: string; at: number}[]; rows: {label: string; at: number; cells: string[]}[]; hi?: number[]; full?: boolean}
    /** 2026-12-08 E2AL-004: side-by-side 2D tactical diagrams drawn from the episode's own play JSON (same tracks as the 3D),
     *  each panel animates play time t0 -> t1 across the item; tone red = incorrect, gold = correct / coverage */
    | {type: 'diagram'; heading?: string; panels: DiagramPanel[]; dim?: boolean;
       /** panels per row (wraps; default all in one row) */ cols?: number;
       /** closing line under the panels, shown from `noteAge` seconds into the item */ note?: string; noteSub?: string; noteAge?: number}
    /** 2026-12-08 E2AL-004: big coverage name card over the court (lower-left), e.g. DROP / HEDGE */
    | {type: 'name'; text: string; sub?: string; tone?: 'gold' | 'white' | 'red'; kicker?: string}
    /** 2026-12-10 E2AL-034 (additive): temporary numerical advantage chip (top centre), e.g. "4 v 3". A gold bar drains from
     *  `from` to `gone` (GLOBAL s); at `gone` the chip turns red and reads `goneLabel` (the advantage has disappeared).
     *  Without `gone` it stays gold for the whole item. */
    | {type: 'adv'; big: string; label: string; gone?: number; goneLabel?: string}
  );
export type DiagramPanel = {play: string; t0: number; t1: number; label: string; sub?: string; tone?: 'gold' | 'white' | 'red';
  /** players to ring (e.g. ['X5']) */ ring?: string[]; /** seconds of trail behind each player */ trail?: number};
type PlayLite = {duration: number; tracks: Record<string, [number, number, number][]>;
  ball: {type: string; player?: string; from?: string | number; to?: string | number; t0?: number; t1?: number}[]};
export type LearnEpisode = {episode: Record<string, unknown>; learn: LearnItem[]};

const clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const easeOut = (u: number) => 1 - Math.pow(1 - clamp(u), 3);
const fade = (age: number, dur: number, i = 0.35, o = 0.35) => clamp(Math.min(age / i, (dur - age) / o));
const toneCol = (t?: string) => (t === 'red' ? RED : t === 'white' ? WHITE : GOLD);

const Logo: React.FC<{h: number; style?: React.CSSProperties}> = ({h, style}) => (
  <Img src={staticFile(LOGO)} style={{height: h, width: h * LOGO_ASPECT, ...style}} />
);

const Intro: React.FC<{s: Extract<LearnItem, {type: 'intro'}>; age: number; dur: number}> = ({s, age, dur}) => {
  const out = clamp((dur - age) / 0.7);
  const rule = easeOut((age - 0.35) / 0.8);
  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse at 30% 40%, #13295A 0%, ${NAVY} 62%, #060F22 100%)`, opacity: out}}>
      <Logo h={150} style={{position: 'absolute', left: 150, top: 150, opacity: easeOut(age / 0.6)}} />
      <div style={{position: 'absolute', left: 150, top: 360, width: 1500}}>
        <div style={{font: `700 30px ${INTER}`, letterSpacing: 10, color: GOLD, opacity: easeOut((age - 0.2) / 0.5)}}>{s.kicker}</div>
        <div style={{height: 4, width: 220 * rule, background: GOLD, margin: '26px 0 30px'}} />
        {s.title.map((l, k) => (
          <div key={k} style={{overflow: 'hidden'}}>
            <div style={{font: `400 ${k === 0 ? 118 : 118}px/1.08 ${ANTON}`, color: k === s.title.length - 1 ? GOLD : WHITE, letterSpacing: 2,
              transform: `translateY(${(1 - easeOut((age - 0.45 - 0.15 * k) / 0.6)) * 110}%)`}}>{l}</div>
          </div>
        ))}
        <div style={{font: `500 34px ${INTER}`, color: 'rgba(255,255,255,0.82)', marginTop: 30, letterSpacing: 1, opacity: easeOut((age - 1.1) / 0.5)}}>{s.sub}</div>
      </div>
      <div style={{position: 'absolute', right: 150, bottom: 120, font: `600 26px ${INTER}`, letterSpacing: 6, color: 'rgba(255,255,255,0.55)', opacity: easeOut((age - 1.3) / 0.5)}}>{s.code}</div>
    </AbsoluteFill>
  );
};

const Chapter: React.FC<{s: Extract<LearnItem, {type: 'chapter'}>; age: number; dur: number}> = ({s, age, dur}) => {
  const o = fade(age, dur, 0.4, 0.5);
  const u = easeOut((age - 0.15) / 0.6);
  return (
    <AbsoluteFill style={{background: `linear-gradient(90deg, rgba(${NAVY_RGB},0.97) 0%, rgba(${NAVY_RGB},0.9) 55%, rgba(${NAVY_RGB},0.55) 100%)`, opacity: o}}>
      <div style={{position: 'absolute', left: 150, top: 330}}>
        <div style={{display: 'flex', alignItems: 'baseline', gap: 28}}>
          <div style={{font: `400 210px/0.9 ${ANTON}`, color: GOLD, opacity: u, transform: `translateX(${(1 - u) * -40}px)`}}>{String(s.n).padStart(2, '0')}</div>
          <div style={{font: `700 28px ${INTER}`, letterSpacing: 9, color: 'rgba(255,255,255,0.7)'}}>CHAPTER {s.n} / {s.total}</div>
        </div>
        <div style={{height: 4, width: 640 * easeOut((age - 0.3) / 0.7), background: GOLD, margin: '30px 0 34px'}} />
        <div style={{overflow: 'hidden'}}>
          <div style={{font: `400 104px/1.05 ${ANTON}`, color: WHITE, letterSpacing: 2, maxWidth: 1500, transform: `translateY(${(1 - easeOut((age - 0.35) / 0.6)) * 105}%)`}}>{s.title}</div>
        </div>
        {s.sub && <div style={{font: `500 32px ${INTER}`, color: 'rgba(255,255,255,0.78)', marginTop: 22, opacity: easeOut((age - 0.8) / 0.5)}}>{s.sub}</div>}
        <div style={{display: 'flex', gap: 14, marginTop: 56}}>
          {Array.from({length: s.total}, (_, k) => (
            <div key={k} style={{width: 64, height: 6, background: k + 1 === s.n ? GOLD : k + 1 < s.n ? 'rgba(201,162,77,0.45)' : 'rgba(255,255,255,0.2)'}} />
          ))}
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Tag: React.FC<{s: Extract<LearnItem, {type: 'tag'}>; age: number; dur: number}> = ({s, age, dur}) => {
  const o = fade(age, dur, 0.4, 0.3);
  return (
    <div style={{position: 'absolute', left: 64, top: 54, display: 'flex', alignItems: 'stretch', opacity: o, transform: `translateX(${(1 - easeOut(age / 0.45)) * -30}px)`}}>
      <div style={{background: GOLD, color: NAVY, font: `400 34px/1 ${ANTON}`, padding: '12px 16px 10px', letterSpacing: 1}}>{String(s.n).padStart(2, '0')}</div>
      <div style={{background: `rgba(${NAVY_RGB},0.86)`, color: WHITE, font: `700 22px/1 ${INTER}`, letterSpacing: 4, padding: '18px 22px 0', textTransform: 'uppercase'}}>{s.title}</div>
    </div>
  );
};

const Point: React.FC<{s: Extract<LearnItem, {type: 'point'}>; t: number; age: number; dur: number}> = ({s, t, age, dur}) => {
  const o = fade(age, dur, 0.45, 0.4);
  const right = (s.side ?? 'right') === 'right';
  return (
    <div style={{position: 'absolute', [right ? 'right' : 'left']: 64, top: 170, width: 520, opacity: o,
      transform: `translateX(${(1 - easeOut(age / 0.5)) * (right ? 40 : -40)}px)`}}>
      <div style={{background: `rgba(${NAVY_RGB},0.88)`, borderTop: `4px solid ${GOLD}`, padding: '30px 34px 16px'}}>
        <div style={{font: `700 22px ${INTER}`, letterSpacing: 6, color: GOLD, marginBottom: 18, textTransform: 'uppercase'}}>{s.heading}</div>
        {s.items.map((it, k) => {
          const a = t - it.at;
          if (a < 0) return null;
          const u = easeOut(a / 0.4);
          return (
            <div key={k} style={{display: 'flex', gap: 16, alignItems: 'flex-start', marginBottom: 18, opacity: u, transform: `translateY(${(1 - u) * 12}px)`}}>
              <div style={{width: 12, height: 12, marginTop: 13, background: toneCol(it.tone), flex: 'none', transform: 'rotate(45deg)'}} />
              <div style={{font: `600 34px/1.25 ${INTER}`, color: WHITE}}>{it.text}</div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

const Caption: React.FC<{s: Extract<LearnItem, {type: 'caption'}>; age: number; dur: number}> = ({s, age, dur}) => {
  const o = fade(age, dur, 0.3, 0.3);
  const c = toneCol(s.tone);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, ...(s.pos === 'top' ? {top: s.top ?? 140} : {bottom: s.bottom ?? 112}), display: 'flex', justifyContent: 'center', opacity: o, transform: `translateY(${(1 - easeOut(age / 0.35)) * (s.pos === 'top' ? -16 : 16)}px)`}}>{/* SYS-4 (13-12): 112, clear of the legend */}
      <div style={{display: 'flex', alignItems: 'stretch', boxShadow: '0 8px 30px rgba(0,0,0,0.35)'}}>
        <div style={{width: 8, background: c}} />
        <div style={{background: `rgba(${NAVY_RGB},0.9)`, padding: '16px 30px 14px'}}>
          <div style={{font: `400 46px/1 ${ANTON}`, color: WHITE, letterSpacing: 2}}>{s.text}</div>
          {/* SYS-5 (owner 13-12): bold 22 px = WCAG large text (3:1), same colour */}
          {s.sub && <div style={{font: `700 22px ${INTER}`, color: c, letterSpacing: 4, marginTop: 8, textTransform: 'uppercase'}}>{s.sub}</div>}
        </div>
      </div>
    </div>
  );
};

const Badge: React.FC<{s: Extract<LearnItem, {type: 'badge'}>; age: number; dur: number}> = ({s, age, dur}) => {
  const o = fade(age, dur, 0.3, 0.3);
  const c = toneCol(s.tone);
  return (
    <div style={{position: 'absolute', right: 64, top: 54, opacity: o, display: 'flex', alignItems: 'center', gap: 12, background: `rgba(${NAVY_RGB},0.86)`, padding: '14px 22px 12px', border: `2px solid ${c}`}}>
      <div style={{width: 12, height: 12, borderRadius: 6, background: c, opacity: 0.55 + 0.45 * Math.abs(Math.sin(age * 3))}} />
      <div style={{font: `700 22px/1 ${INTER}`, letterSpacing: 5, color: WHITE}}>{s.text}</div>
    </div>
  );
};

const Verdict: React.FC<{s: Extract<LearnItem, {type: 'verdict'}>; age: number; dur: number}> = ({s, age, dur}) => {
  const bad = s.kind === 'mistake';
  const c = bad ? RED : GOLD;
  const hold = Math.min(s.hold ?? 1.5, Math.max(0.6, dur - 0.8));
  const out = clamp((dur - age) / 0.3);
  // big stamp: wipe + settle in 0.3 s, holds, then lifts and shrinks away while the compact badge takes its place
  const inU = easeOut(age / 0.3);
  const leave = easeOut((age - hold) / 0.35);
  const bigO = Math.min(clamp(age / 0.12), 1 - leave) * out;
  const icon = (size: number, col: string) => (
    <svg width={size} height={size} viewBox="0 0 40 40" style={{display: 'block'}}>
      {bad ? <path d="M11 11 L29 29 M29 11 L11 29" stroke={col} strokeWidth={6} strokeLinecap="square" />
        : <path d="M9 21 L17 29 L32 12" stroke={col} strokeWidth={6} strokeLinecap="square" fill="none" />}
    </svg>
  );
  const smallU = easeOut((age - hold - 0.1) / 0.35);
  return (
    <>
      {bigO > 0.001 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: 118, display: 'flex', justifyContent: 'center', opacity: bigO,
          transform: `translateY(${-leave * 40}px) scale(${(1.1 - 0.1 * inU) * (1 - 0.25 * leave)})`}}>
          <div style={{display: 'flex', alignItems: 'stretch', boxShadow: '0 10px 40px rgba(0,0,0,0.45)',
            clipPath: `inset(0 ${(1 - inU) * 100}% 0 0)`}}>
            <div style={{background: c, width: 104, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{icon(58, bad ? WHITE : NAVY)}</div>
            <div style={{background: `rgba(${NAVY_RGB},0.94)`, borderTop: `3px solid ${c}`, borderBottom: `3px solid ${c}`, padding: '20px 40px 14px',
              font: `400 76px/1 ${ANTON}`, color: WHITE, letterSpacing: 3}}>{s.label}</div>
          </div>
        </div>
      )}
      {smallU > 0.001 && (
        <div style={{position: 'absolute', right: 64, top: 54, opacity: smallU * out, transform: `translateY(${(1 - smallU) * -10}px)`,
          display: 'flex', alignItems: 'center', gap: 12, background: `rgba(${NAVY_RGB},0.9)`, padding: '10px 20px 8px 12px', border: `2px solid ${c}`}}>
          <div style={{background: c, width: 30, height: 30, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{icon(22, bad ? WHITE : NAVY)}</div>
          <div style={{font: `400 30px/1 ${ANTON}`, letterSpacing: 2, color: WHITE}}>{s.label}</div>
        </div>
      )}
    </>
  );
};

const Summary: React.FC<{s: Extract<LearnItem, {type: 'summary'}>; t: number; age: number; dur: number}> = ({s, t, age, dur}) => {
  const o = fade(age, dur, 0.5, 0.5);
  return (
    <AbsoluteFill style={{background: `linear-gradient(90deg, rgba(${NAVY_RGB},0.96) 0%, rgba(${NAVY_RGB},0.9) 50%, rgba(${NAVY_RGB},0.35) 100%)`, opacity: o}}>
      <div style={{position: 'absolute', left: 150, top: 150, width: 1100}}>
        <div style={{font: `700 28px ${INTER}`, letterSpacing: 9, color: GOLD}}>{s.heading}</div>
        <div style={{height: 4, width: 220 * easeOut(age / 0.7), background: GOLD, margin: '24px 0 40px'}} />
        {s.items.map((it, k) => {
          const a = t - it.at;
          const u = easeOut(a / 0.45);
          return (
            <div key={k} style={{display: 'flex', alignItems: 'center', gap: 30, marginBottom: 26, opacity: a < 0 ? 0.18 : 0.18 + 0.82 * u}}>
              <div style={{width: 64, height: 64, border: `3px solid ${GOLD}`, display: 'flex', alignItems: 'center', justifyContent: 'center', font: `400 36px/1 ${ANTON}`,
                color: a >= 0 ? NAVY : GOLD, background: a >= 0 ? `rgba(201,162,77,${u})` : 'transparent'}}>{k + 1}</div>
              <div style={{font: `400 54px/1.1 ${ANTON}`, color: WHITE, letterSpacing: 1.5, transform: `translateX(${a < 0 ? 0 : (1 - u) * 18}px)`}}>{it.text}</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

const Outro: React.FC<{s: Extract<LearnItem, {type: 'outro'}>; age: number}> = ({s, age}) => {
  const o = clamp(age / 0.6);
  const u = easeOut((age - 0.2) / 0.8);
  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 45%, #13295A 0%, ${NAVY} 60%, #060F22 100%)`, opacity: o, alignItems: 'center', justifyContent: 'center'}}>
      <Logo h={300} style={{opacity: u, transform: `scale(${0.92 + 0.08 * u})`}} />
      <div style={{font: `400 92px/1 ${ANTON}`, color: WHITE, letterSpacing: 8, marginTop: 40, opacity: easeOut((age - 0.6) / 0.6)}}>{s.line1}</div>
      <div style={{height: 3, width: 160 * easeOut((age - 0.9) / 0.6), background: GOLD, margin: '26px 0'}} />
      <div style={{font: `500 36px ${INTER}`, color: GOLD, letterSpacing: 6, opacity: easeOut((age - 1.1) / 0.6)}}>{s.line2}</div>
    </AbsoluteFill>
  );
};

const Legend: React.FC<{age: number; dur: number; labels?: [string, string]}> = ({age, dur, labels}) => {
  const o = fade(age, dur, 0.4, 0.4);
  const dot = (fill: string, ring: string, dash: boolean): React.CSSProperties => ({width: 22, height: 22, borderRadius: '50%', border: `3px ${dash ? 'dashed' : 'solid'} ${ring}`, background: fill, boxSizing: 'border-box'});
  return (
    <div style={{position: 'absolute', left: 64, bottom: 56, display: 'flex', gap: 30, opacity: o * 0.92, background: `rgba(${NAVY_RGB},0.7)`, padding: '12px 20px'}}>
      {([['rgba(201,162,77,0.25)', GOLD, false, labels?.[0] ?? 'OFFENSE 1–5'], ['rgba(255,255,255,0.08)', WHITE, true, labels?.[1] ?? 'ZONE DEFENSE']] as const).map(([f, r, d, l]) => (
        <div key={l} style={{display: 'flex', alignItems: 'center', gap: 10}}>
          <span style={dot(f, r, d)} />
          <span style={{font: `700 18px ${INTER}`, letterSpacing: 3, color: WHITE}}>{l}</span>
        </div>
      ))}
    </div>
  );
};

const Progress: React.FC<{s: Extract<LearnItem, {type: 'progress'}>; t: number; age: number; dur: number}> = ({s, t, age, dur}) => {
  const o = fade(age, dur, 0.5, 0.5);
  const x = (v: number) => `${(100 * clamp((v - s.from) / (s.end - s.from)))}%`;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 6, background: 'rgba(255,255,255,0.12)', opacity: o}}>
      <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: x(t), background: GOLD}} />
      {s.marks.map((m, k) => (
        <div key={k} style={{position: 'absolute', left: x(m), top: 0, bottom: 0, width: 3, background: NAVY}} />
      ))}
    </div>
  );
};

const Bug: React.FC<{age: number; dur: number}> = ({age, dur}) => (
  <div style={{position: 'absolute', right: 64, bottom: 44, display: 'flex', alignItems: 'center', gap: 12, opacity: 0.85 * fade(age, dur, 0.6, 0.5)}}>
    <Logo h={58} />
    <span style={{font: `700 18px ${INTER}`, letterSpacing: 5, color: 'rgba(255,255,255,0.85)'}}>E2A LEARN</span>
  </div>
);


const Thumb: React.FC<{s: Extract<LearnItem, {type: 'thumb'}>}> = ({s}) => (
  <AbsoluteFill>
    <AbsoluteFill style={{background: `linear-gradient(90deg, rgba(${NAVY_RGB},0.97) 0%, rgba(${NAVY_RGB},0.9) 38%, rgba(${NAVY_RGB},0.25) 62%, rgba(${NAVY_RGB},0) 80%)`}} />
    <Logo h={120} style={{position: 'absolute', left: 90, top: 80}} />
    <div style={{position: 'absolute', left: 90, top: 250, width: 1000}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 18}}>
        <div style={{background: GOLD, color: NAVY, font: `400 44px/1 ${ANTON}`, padding: '10px 16px 6px'}}>{s.badge}</div>
        <div style={{font: `800 32px ${INTER}`, letterSpacing: 8, color: GOLD}}>{s.kicker}</div>
      </div>
      <div style={{height: 26}} />
      {s.title.map((l, k) => (
        <div key={k} style={{font: `400 150px/1.0 ${ANTON}`, color: k === s.title.length - 1 ? GOLD : WHITE, letterSpacing: 2, textShadow: '0 6px 30px rgba(0,0,0,0.45)'}}>{l}</div>
      ))}
      <div style={{font: `700 40px ${INTER}`, color: 'rgba(255,255,255,0.92)', marginTop: 26, letterSpacing: 1}}>{s.sub}</div>
    </div>
  </AbsoluteFill>
);

const Legend2: React.FC<{s: Extract<LearnItem, {type: 'legend2'}>; age: number; dur: number}> = ({s, age, dur}) => {
  const o = fade(age, dur, 0.4, 0.4);
  const dot = (fill: string, ring: string, dash: boolean): React.CSSProperties => ({width: 22, height: 22, borderRadius: '50%', border: `3px ${dash ? 'dashed' : 'solid'} ${ring}`, background: fill, boxSizing: 'border-box'});
  return (
    <div style={{position: 'absolute', left: 64, bottom: 56, display: 'flex', gap: 30, opacity: o * 0.92, background: `rgba(${NAVY_RGB},0.7)`, padding: '12px 20px'}}>
      {([['rgba(201,162,77,0.25)', GOLD, false, s.off], ['rgba(255,255,255,0.08)', WHITE, true, s.def]] as const).map(([f, r, d, l]) => (
        <div key={l} style={{display: 'flex', alignItems: 'center', gap: 10}}>
          <span style={dot(f, r, d)} />
          <span style={{font: `700 18px ${INTER}`, letterSpacing: 3, color: WHITE}}>{l}</span>
        </div>
      ))}
    </div>
  );
};

const Adv: React.FC<{s: Extract<LearnItem, {type: 'adv'}>; t: number; age: number; dur: number}> = ({s, t, age, dur}) => {
  const o = fade(age, dur, 0.3, 0.35);
  const isGone = s.gone !== undefined && t >= s.gone;
  const c = isGone ? RED : GOLD;
  const span = s.gone !== undefined ? Math.max(0.1, s.gone - s.from) : dur;
  const left = isGone ? 0 : clamp(1 - (t - s.from) / span);
  const pop = 0.9 + 0.1 * easeOut(age / 0.35) + (isGone ? 0.06 * clamp(1 - (t - (s.gone as number)) / 0.3) : 0);
  return (
    <div style={{position: 'absolute', left: 960, top: 46, transform: `translateX(-50%) scale(${pop})`, opacity: o, display: 'flex', alignItems: 'center', gap: 22,
      background: `rgba(${NAVY_RGB},0.9)`, padding: '12px 30px 14px', border: `3px solid ${c}`, boxShadow: '0 10px 40px rgba(0,0,0,0.45)'}}>
      <div style={{font: `400 64px/1 ${ANTON}`, color: c, letterSpacing: 2, textDecoration: isGone ? 'line-through' : 'none'}}>{s.big}</div>
      <div style={{display: 'flex', flexDirection: 'column', gap: 10}}>
        <div style={{font: `800 24px/1 ${INTER}`, letterSpacing: 5, color: WHITE}}>{isGone ? (s.goneLabel ?? 'ADVANTAGE GONE') : s.label}</div>
        <div style={{width: 260, height: 8, background: 'rgba(255,255,255,0.18)'}}>
          <div style={{width: `${left * 100}%`, height: 8, background: c}} />
        </div>
      </div>
    </div>
  );
};

const Name: React.FC<{s: Extract<LearnItem, {type: 'name'}>; age: number; dur: number}> = ({s, age, dur}) => {
  const o = fade(age, dur, 0.35, 0.4);
  const u = easeOut(age / 0.5);
  const c = toneCol(s.tone);
  return (
    <div style={{position: 'absolute', left: 64, top: 150, opacity: o, transform: `translateX(${(1 - u) * -40}px)`}}>
      <div style={{font: `700 20px ${INTER}`, letterSpacing: 8, color: c, marginBottom: 6}}>{s.kicker ?? 'COVERAGE'}</div>
      <div style={{font: `400 112px/0.95 ${ANTON}`, color: WHITE, letterSpacing: 3, textShadow: '0 6px 26px rgba(0,0,0,0.5)'}}>{s.text}</div>
      <div style={{height: 4, width: 180 * easeOut((age - 0.2) / 0.6), background: c, margin: '14px 0 10px'}} />
      {s.sub && <div style={{font: `600 26px ${INTER}`, color: 'rgba(255,255,255,0.9)', letterSpacing: 1, maxWidth: 640, textShadow: '0 2px 10px rgba(0,0,0,0.6)'}}>{s.sub}</div>}
    </div>
  );
};

const Table: React.FC<{s: Extract<LearnItem, {type: 'table'}>; t: number; age: number; dur: number}> = ({s, t, age, dur}) => {
  const o = fade(age, dur, 0.5, 0.5);
  const n = s.cols.length;
  const lw = 330, cw = Math.floor((1700 - lw) / n);
  const vis = (at: number) => easeOut((t - at) / 0.4);
  return (
    <AbsoluteFill style={{background: s.full === false ? 'transparent' : `rgba(${NAVY_RGB},0.93)`, opacity: o}}>
      <div style={{position: 'absolute', left: 110, top: 136, width: 1700}}>
        <div style={{font: `700 26px ${INTER}`, letterSpacing: 9, color: GOLD}}>{s.heading}</div>
        <div style={{height: 4, width: 220 * easeOut(age / 0.7), background: GOLD, margin: '18px 0 26px'}} />
        <div style={{display: 'flex'}}>
          <div style={{width: lw}} />
          {s.cols.map((c, k) => (
            <div key={k} style={{width: cw, textAlign: 'center', font: `400 46px/1 ${ANTON}`, letterSpacing: 2, padding: '14px 0 12px', opacity: vis(c.at),
              color: (s.hi ?? []).includes(k) ? NAVY : WHITE, background: (s.hi ?? []).includes(k) ? GOLD : `rgba(255,255,255,0.06)`, borderLeft: '2px solid rgba(11,28,61,1)'}}>{c.text}</div>
          ))}
        </div>
        {s.rows.map((r, i) => {
          const v = vis(r.at);
          return (
            <div key={i} style={{display: 'flex', borderTop: '1px solid rgba(255,255,255,0.14)', opacity: 0.12 + 0.88 * v}}>
              <div style={{width: lw, font: `700 22px/1.25 ${INTER}`, letterSpacing: 3, color: GOLD, padding: '17px 16px 15px 0', textTransform: 'uppercase'}}>{r.label}</div>
              {r.cells.map((c, k) => (
                <div key={k} style={{width: cw, textAlign: 'center', font: `600 25px/1.25 ${INTER}`, color: WHITE, padding: '16px 12px 14px', opacity: Math.min(1, vis(s.cols[k].at) + 0.15),
                  background: (s.hi ?? []).includes(k) ? 'rgba(201,162,77,0.14)' : 'transparent', borderLeft: '2px solid rgba(11,28,61,1)'}}>{c}</div>
              ))}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 2D diagram (coach view: basket at the top)
const trackAt = (tr: [number, number, number][], t: number): [number, number] => {
  if (t <= tr[0][0]) return [tr[0][1], tr[0][2]];
  for (let i = 1; i < tr.length; i++) {
    if (tr[i][0] >= t) {
      const a = tr[i - 1], b = tr[i];
      const f = (t - a[0]) / Math.max(1e-9, b[0] - a[0]);
      return [a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f];
    }
  }
  const l = tr[tr.length - 1];
  return [l[1], l[2]];
};
const ballAt = (pl: PlayLite, t: number): [number, number] | null => {
  for (const e of pl.ball) {
    if (e.type === 'pass' && (e.t0 as number) <= t && t <= (e.t1 as number)) {
      const a = trackAt(pl.tracks[e.from as string], e.t0 as number), b = trackAt(pl.tracks[e.to as string], e.t1 as number);
      const f = (t - (e.t0 as number)) / Math.max(1e-6, (e.t1 as number) - (e.t0 as number));
      return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f];
    }
    if ((e.type === 'shot' || e.type === 'layup') && (e.t0 as number) <= t && t <= (e.t1 as number)) {
      const a = trackAt(pl.tracks[e.player as string], e.t0 as number);
      const f = (t - (e.t0 as number)) / Math.max(1e-6, (e.t1 as number) - (e.t0 as number));
      return [a[0] * (1 - f), a[1] + (1.575 - a[1]) * f];
    }
    if (e.type === 'hold' && (e.from as number) <= t && t <= (e.to as number)) return trackAt(pl.tracks[e.player as string], t);
  }
  return null;
};

const MiniCourt: React.FC<{pl: PlayLite; t: number; w: number; ring?: string[]; trail: number; tone: string}> = ({pl, t, w, ring = [], trail, tone}) => {
  const S = w / 15.6;
  const h = S * 11.4;
  const X = (ex: number) => w / 2 + -ex * S;   // engine x -> coach x (right positive)
  const Y = (y: number) => (y + 0.3) * S;
  const arc: string[] = [];
  for (let i = 0; i <= 60; i++) {
    const a = -Math.PI / 2 * 0.985 + (Math.PI * 0.985 * i) / 60;
    arc.push(`${(w / 2 + 6.75 * Math.sin(a) * S).toFixed(1)},${Y(1.575 + 6.75 * Math.cos(a)).toFixed(1)}`);
  }
  const ids = Object.keys(pl.tracks).sort();
  const b = ballAt(pl, t);
  const line = 'rgba(255,255,255,0.55)';
  return (
    <svg width={w} height={h} style={{display: 'block'}}>
      <rect x={0} y={0} width={w} height={h} fill="#13295A" />
      <rect x={X(2.45)} y={Y(0)} width={4.9 * S} height={5.8 * S} fill="rgba(11,28,61,0.55)" stroke={line} strokeWidth={2} />
      <polyline points={arc.join(' ')} fill="none" stroke={line} strokeWidth={2} />
      <line x1={X(6.6)} y1={Y(0)} x2={X(6.6)} y2={Y(2.99)} stroke={line} strokeWidth={2} />
      <line x1={X(-6.6)} y1={Y(0)} x2={X(-6.6)} y2={Y(2.99)} stroke={line} strokeWidth={2} />
      <line x1={X(0.9)} y1={Y(1.2)} x2={X(-0.9)} y2={Y(1.2)} stroke="white" strokeWidth={3} />
      <circle cx={X(0)} cy={Y(1.575)} r={0.23 * S} fill="none" stroke="#E87A2A" strokeWidth={3} />
      {ids.map((k) => {
        const tr = pl.tracks[k];
        const pts: string[] = [];
        for (let i = 0; i <= 14; i++) {
          const p = trackAt(tr, Math.max(0, t - trail + (trail * i) / 14));
          pts.push(`${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`);
        }
        return <polyline key={k + 'tr'} points={pts.join(' ')} fill="none" stroke={k[0] === 'O' ? GOLD : WHITE} strokeOpacity={0.55} strokeWidth={3} strokeDasharray={k[0] === 'O' ? undefined : '6 5'} />;
      })}
      {ids.map((k) => {
        const p = trackAt(pl.tracks[k], t);
        const r = Math.max(0.36 * S, 15);   // (2026-12-13, audit S-READ) labels >= 18 px in 3-panel diagrams (were 15 px)
        const off = k[0] === 'O';
        return (
          <g key={k}>
            {ring.includes(k) && <circle cx={X(p[0])} cy={Y(p[1])} r={r + 8} fill="none" stroke={tone} strokeWidth={4} />}
            <circle cx={X(p[0])} cy={Y(p[1])} r={r} fill={off ? GOLD : NAVY} stroke={off ? GOLD : WHITE} strokeWidth={3} />
            <text x={X(p[0])} y={Y(p[1]) + r * 0.42} textAnchor="middle" style={{font: `800 ${Math.max(18, Math.round(r * 1.15))}px ${INTER}`, fill: off ? NAVY : WHITE}}>{k[1]}</text>
          </g>
        );
      })}
      {b && <circle cx={X(b[0])} cy={Y(b[1])} r={0.17 * S} fill="#F08A24" stroke="#5a2a00" strokeWidth={1.5} />}
    </svg>
  );
};

const Diagram: React.FC<{s: Extract<LearnItem, {type: 'diagram'}>; age: number; dur: number; plays: Record<string, PlayLite>}> = ({s, age, dur, plays}) => {
  const o = fade(age, dur, 0.4, 0.4);
  const n = s.panels.length;
  const gap = 30;
  const cols = Math.max(1, Math.min(n, s.cols ?? n));
  const rows = Math.ceil(n / cols);
  // width bound by the row width and, with several rows, by the height (court aspect 11.4 / 15.6 + label + border)
  const wByH = rows > 1 ? Math.floor(((s.note ? 800 : 880) / rows - 70) * 15.6 / 11.4) : 9999;
  const w = Math.min(820, wByH, Math.floor((1760 - gap * (cols - 1)) / cols));
  const no = s.note ? easeOut((age - (s.noteAge ?? 0)) / 0.5) : 0;
  const u = clamp((age - 0.5) / Math.max(0.5, dur - 1.3));
  return (
    <AbsoluteFill style={{background: s.dim === false ? 'transparent' : `rgba(${NAVY_RGB},0.94)`, opacity: o}}>
      {s.heading && <div style={{position: 'absolute', left: 80, top: 60, font: `700 26px ${INTER}`, letterSpacing: 9, color: GOLD}}>{s.heading}</div>}
      <div style={{position: 'absolute', left: 0, right: 0, top: s.heading ? (rows > 1 ? 120 : 140) : 110, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', columnGap: gap, rowGap: rows > 1 ? 18 : gap, padding: `0 ${Math.max(0, (1920 - cols * w - (cols - 1) * gap) / 2 - 1)}px`}}>
        {s.panels.map((p, k) => {
          const pl = plays[p.play];
          const c = toneCol(p.tone);
          if (!pl) return null;
          const tt = p.t0 + (p.t1 - p.t0) * u;
          return (
            <div key={k} style={{width: w, opacity: easeOut((age - 0.1 * k) / 0.4)}}>
              <div style={{display: 'flex', alignItems: 'center', gap: 12, marginBottom: 12}}>
                <div style={{width: 10, height: 34, background: c}} />
                <div style={{font: `400 ${n > 3 ? 34 : 44}px/1 ${ANTON}`, color: WHITE, letterSpacing: 2}}>{p.label}</div>
              </div>
              <div style={{border: `3px solid ${c}`}}>
                <MiniCourt pl={pl} t={tt} w={w - 6} ring={p.ring} trail={p.trail ?? 1.6} tone={c} />
              </div>
              {p.sub && <div style={{font: `700 ${n > 3 ? 20 : 24}px/1.3 ${INTER}`, color: c, letterSpacing: 2, marginTop: 12, textTransform: 'uppercase'}}>{p.sub}</div>}
            </div>
          );
        })}
      </div>
      {s.note && no > 0 && (
        <div style={{position: 'absolute', left: 0, right: 0, bottom: 44, textAlign: 'center', opacity: no, transform: `translateY(${(1 - no) * 14}px)`}}>
          <div style={{font: `400 56px/1 ${ANTON}`, color: WHITE, letterSpacing: 3}}>{s.note}</div>
          {s.noteSub && <div style={{font: `700 22px ${INTER}`, color: GOLD, letterSpacing: 6, marginTop: 10, textTransform: 'uppercase'}}>{s.noteSub}</div>}
        </div>
      )}
    </AbsoluteFill>
  );
};


/** freeze stamp (E2AL-059 gev2, from t3d/screen3d FreezeFrame landscape mode): thin gold corner brackets + "PAUSE" tag, no flash */
const Freeze: React.FC<{label?: string; tone?: 'navy'; labelTop?: number; age: number; dur: number}> = ({label = 'FREEZE', tone, labelTop, age, dur}) => {
  const k = (x: number) => 1 - Math.pow(1 - Math.max(0, Math.min(1, x)), 3);
  const a = Math.min(k(age / 0.15), k((dur - age) / 0.15));
  const L = 70, M = 40, TOP = 50, BOT = 50;
  const corner = (st: React.CSSProperties) => <div style={{position: 'absolute', width: L, height: L, borderColor: GOLD, borderStyle: 'solid', borderWidth: 0, opacity: a, ...st}} />;
  return (
    <>
      {corner({left: M, top: TOP, borderLeftWidth: 5, borderTopWidth: 5})}
      {corner({right: M, top: TOP, borderRightWidth: 5, borderTopWidth: 5})}
      {corner({left: M, bottom: BOT, borderLeftWidth: 5, borderBottomWidth: 5})}
      {corner({right: M, bottom: BOT, borderRightWidth: 5, borderBottomWidth: 5})}
      {label ? <div data-qc="freeze" style={{position: 'absolute', left: '50%', top: labelTop ?? TOP + 14, transform: 'translateX(-50%)', fontFamily: INTER, fontWeight: 900, fontSize: 26, letterSpacing: 5, color: tone === 'navy' ? WHITE : NAVY, background: tone === 'navy' ? `rgba(${NAVY_RGB},0.9)` : GOLD, border: tone === 'navy' ? `2px solid ${GOLD}` : undefined, padding: '4px 14px', borderRadius: 6, opacity: a, whiteSpace: 'nowrap'}}>❚❚ {label}</div> : null}
    </>
  );
};

export const LearnLayer: React.FC<{items: LearnItem[]; plays?: Record<string, PlayLite>}> = ({items, plays = {}}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  // draw order: in-court graphics first, full-screen cards last
  const rank: Record<string, number> = {progress: 0, freeze: 1, bug: 1, legend: 1, legend2: 1, name: 2, tag: 2, badge: 2, verdict: 3, point: 3, caption: 3, diagram: 4, table: 4, summary: 4, chapter: 5, intro: 6, outro: 7, thumb: 8};
  const live = items
    .filter((s) => t >= s.from && t < s.to)
    .sort((a, b) => rank[a.type] - rank[b.type]);
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      {live.map((s, i) => {
        const age = t - s.from, dur = s.to - s.from;
        switch (s.type) {
          case 'intro': return <Intro key={i} s={s} age={age} dur={dur} />;
          case 'chapter': return <Chapter key={i} s={s} age={age} dur={dur} />;
          case 'tag': return <Tag key={i} s={s} age={age} dur={dur} />;
          case 'freeze': return <Freeze key={i} label={s.label} tone={s.tone} labelTop={s.labelTop} age={age} dur={dur} />;
          case 'point': return <Point key={i} s={s} t={t} age={age} dur={dur} />;
          case 'caption': return <Caption key={i} s={s} age={age} dur={dur} />;
          case 'badge': return <Badge key={i} s={s} age={age} dur={dur} />;
          case 'verdict': return <Verdict key={i} s={s} age={age} dur={dur} />;
          case 'summary': return <Summary key={i} s={s} t={t} age={age} dur={dur} />;
          case 'outro': return <Outro key={i} s={s} age={age} />;
          case 'legend': return <Legend key={i} age={age} dur={dur} labels={s.labels} />;
          case 'progress': return <Progress key={i} s={s} t={t} age={age} dur={dur} />;
          case 'bug': return <Bug key={i} age={age} dur={dur} />;
          case 'thumb': return <Thumb key={i} s={s} />;
          case 'legend2': return <Legend2 key={i} s={s} age={age} dur={dur} />;
          case 'name': return <Name key={i} s={s} age={age} dur={dur} />;
          case 'adv': return <Adv key={i} s={s} t={t} age={age} dur={dur} />;
          case 'table': return <Table key={i} s={s} t={t} age={age} dur={dur} />;
          case 'diagram': return <Diagram key={i} s={s} age={age} dur={dur} plays={plays} />;
          default: return null;
        }
      })}
    </AbsoluteFill>
  );
};
