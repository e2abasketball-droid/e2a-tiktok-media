// E2A LEARN (premium 16:9 masterclass library), 2026-12-08, pilot E2AL-001 "How to Attack a 2-3 Zone Defense".
// Additive composition: the unchanged Tactical3D engine (court, players, ball, 3D telestration, voice) underneath, and the
// reusable E2A Learn graphic layer on top (intro, chapter cards, chapter tag, key-point panel, captions, mode badges,
// summary, end card, legend, chapter progress). Nothing here changes Tactical3D defaults or the social-media pipeline.
// All times are GLOBAL seconds (the episode generator resolves them from the narration word timings).
import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import '../theme';
import {LOGO, LOGO_ASPECT} from '../brand';
import {Tactical3D} from '../t3d/Tactical3D';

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
    | {type: 'caption'; text: string; tone?: 'gold' | 'white' | 'red'; sub?: string}
    | {type: 'badge'; text: string; tone?: 'gold' | 'white' | 'red'}
    /** Common Mistakes verdict (9 Dec, owner review of E2AL-002): a 2-3 word stamp when a mistake or its correct version
     *  starts ("MISTAKE #3", "THE RIGHT WAY"); big at the top for `hold` s, then it settles into the top-right badge
     *  for the rest of the clip. Red = mistake, gold = correct. Reusable in any Learn "wrong, then right" section. */
    | {type: 'verdict'; kind: 'mistake' | 'correct'; label: string; hold?: number}
    | {type: 'summary'; heading: string; items: Pt[]}
    | {type: 'outro'; line1: string; line2: string}
    /** labels (2026-12-08 E2AL-003, opt-in): [offense, defense]; default = the E2AL-001 zone labels */
    | {type: 'legend'; labels?: [string, string]}
    | {type: 'progress'; marks: number[]; end: number}
    | {type: 'bug'}
    /** thumbnail overlay (render one still with only this item) */
    | {type: 'thumb'; kicker: string; badge: string; title: string[]; sub: string}
  );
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
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 92, display: 'flex', justifyContent: 'center', opacity: o, transform: `translateY(${(1 - easeOut(age / 0.35)) * 16}px)`}}>
      <div style={{display: 'flex', alignItems: 'stretch', boxShadow: '0 8px 30px rgba(0,0,0,0.35)'}}>
        <div style={{width: 8, background: c}} />
        <div style={{background: `rgba(${NAVY_RGB},0.9)`, padding: '16px 30px 14px'}}>
          <div style={{font: `400 46px/1 ${ANTON}`, color: WHITE, letterSpacing: 2}}>{s.text}</div>
          {s.sub && <div style={{font: `600 22px ${INTER}`, color: c, letterSpacing: 4, marginTop: 8, textTransform: 'uppercase'}}>{s.sub}</div>}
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

export const LearnLayer: React.FC<{items: LearnItem[]}> = ({items}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  // draw order: in-court graphics first, full-screen cards last
  const rank: Record<string, number> = {progress: 0, bug: 1, legend: 1, tag: 2, badge: 2, verdict: 3, point: 3, caption: 3, summary: 4, chapter: 5, intro: 6, outro: 7, thumb: 8};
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
          default: return null;
        }
      })}
    </AbsoluteFill>
  );
};

export const E2ALearn: React.FC<LearnEpisode & {qcProbe?: boolean}> = ({episode, learn, qcProbe}) => (
  <AbsoluteFill style={{background: NAVY}}>
    {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
    <Tactical3D episode={episode as any} qcProbe={qcProbe} />
    <LearnLayer items={learn} />
  </AbsoluteFill>
);
