// E2A MG library: INTROS (hook openers). Each one is a full-frame 2D layer; pass `children` or put it over any plate.
// Time = seconds since the enclosing <Sequence> started. One visual idea per intro; text stays inside SAFE.
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {MG, SAFE, SHADOW, clamp01, durationOf, inOut, lerp, prog, useT} from './core';

// ---------------------------------------------------------------------------------------------- shared title pieces
/** words rise through a mask, one after another (no bounce). `gold` = indexes of words in gold. */
export const MaskWords: React.FC<{text: string; t: number; at?: number; size?: number; gold?: number[]; color?: string; stagger?: number; font?: string}> = ({
  text, t, at = 0, size = 120, gold = [], color = MG.white, stagger = 0.07, font = MG.display,
}) => (
  <div style={{display: 'flex', flexWrap: 'wrap', justifyContent: 'center', columnGap: size * 0.24}}>
    {text.split(' ').map((w, i) => {
      const p = prog(t, at + i * stagger, at + i * stagger + 0.42);
      return (
        <div key={i} style={{overflow: 'hidden', height: size * 1.12}}>
          <div style={{fontFamily: font, fontSize: size, lineHeight: 1.12, color: gold.includes(i) ? MG.gold : color, textTransform: 'uppercase',
            transform: `translateY(${(1 - p) * size * 1.15}px)`, textShadow: SHADOW}}>{w}</div>
        </div>
      );
    })}
  </div>
);

const Rule: React.FC<{p: number; w?: number; color?: string; h?: number}> = ({p, w = 220, color = MG.gold, h = 6}) => (
  <div style={{width: w * p, height: h, background: color, margin: '0 auto'}} />
);

// ---------------------------------------------------------------------------------------------- 1 IQ challenge
export type IQChallengeProps = {kicker?: string; title?: string; question: string; seconds?: number; duration?: number; y?: number};
/** <IQChallengeIntro question="Where does the ball go?" seconds={3}/> : "BASKETBALL IQ CHALLENGE" opener with a gold countdown ring. */
export const IQChallengeIntro: React.FC<IQChallengeProps> = ({kicker = 'BASKETBALL IQ', title = 'CHALLENGE', question, seconds = 3, duration = 2.6, y = 330}) => {
  const t = useT();
  const a = inOut(t, duration, 0.12, 0.25);
  const ringP = clamp01((t - 0.5) / Math.max(0.5, duration - 0.8));
  const left = Math.max(0, Math.ceil(seconds * (1 - ringP)));
  const R = 86, C = 2 * Math.PI * R;
  return (
    <AbsoluteFill style={{opacity: a}}>
      <div style={{position: 'absolute', top: y, left: 0, right: 0, textAlign: 'center'}}>
        <div style={{fontFamily: MG.body, fontWeight: 800, fontSize: 36, letterSpacing: 10, color: MG.gold, opacity: prog(t, 0, 0.3)}}>{kicker}</div>
        <MaskWords text={title} t={t} at={0.08} size={150} />
        <div style={{marginTop: 16}}><Rule p={prog(t, 0.3, 0.7)} /></div>
        <div style={{marginTop: 36, fontFamily: MG.body, fontWeight: 700, fontSize: 52, color: MG.white, padding: '0 90px', textShadow: SHADOW,
          opacity: prog(t, 0.45, 0.8), transform: `translateY(${(1 - prog(t, 0.45, 0.8)) * 20}px)`}}>{question}</div>
      </div>
      <svg width={220} height={220} style={{position: 'absolute', left: 430, top: y + 520, opacity: prog(t, 0.5, 0.8)}}>
        <circle cx={110} cy={110} r={R} fill="rgba(11,28,61,0.7)" stroke="rgba(255,255,255,0.18)" strokeWidth={10} />
        <circle cx={110} cy={110} r={R} fill="none" stroke={MG.gold} strokeWidth={10} strokeLinecap="round"
          strokeDasharray={C} strokeDashoffset={C * ringP} transform="rotate(-90 110 110)" />
        <text x={110} y={140} textAnchor="middle" fontFamily={MG.display} fontSize={90} fill={MG.white}>{left}</text>
      </svg>
    </AbsoluteFill>
  );
};
export const iqChallengeDuration = (p: Partial<IQChallengeProps>, fps = 30) => durationOf(p, 2.6, fps);

// ---------------------------------------------------------------------------------------------- 2 one screen, two reads
export type TwoReadsProps = {title?: string; left?: string; right?: string; leftContent?: React.ReactNode; rightContent?: React.ReactNode; duration?: number;
  /** 'split' (DEFAULT, the original session-1 half/half layout, byte-identical) or 'sequential' (explicit OPT-IN, MG2 2026-12-21):
   *  read 1 full frame, a gold bar wipes to read 2 full frame (owner rule: no split-screen GAMEPLAY -> pass mode="sequential" for
   *  gameplay content). qcfix 2026-12-21: the default was briefly 'sequential' (wave 1), which silently changed the session-1 MG
   *  gallery; restored to 'split' because defaults never change silently. */
  mode?: 'sequential' | 'split'; switchAt?: number;
  /** sequential only. true (default) = the whole layer, gameplay content included, fades in/out with the intro (frame 0 is empty:
   *  a 1-frame navy hole when it follows a cut from gameplay). false = content is solid from frame 0 and only the title / labels /
   *  wipe bar fade (use when cutting in from another shot; MG2Gallery item 31 uses it). */
  contentFade?: boolean};
/** <TwoReadsIntro left="HELP" right="STAY" leftContent={<A/>} rightContent={<B/>}/> : split 9:16 screen, a gold divider draws, two read
 *  labels (default). <TwoReadsIntro mode="sequential" .../> : read 1 full frame, gold bar wipe, read 2 full frame (gameplay content). */
export const TwoReadsIntro: React.FC<TwoReadsProps> = ({title = 'ONE SCREEN. TWO READS.', left = 'READ 1', right = 'READ 2', leftContent, rightContent, duration = 2.6, mode = 'split', switchAt, contentFade = true}) => {
  const t = useT();
  const a = inOut(t, duration, 0.1, 0.25);
  if (mode === 'sequential') {
    const sw = switchAt ?? duration * 0.5;
    const w = prog(t, sw - 0.15, sw + 0.25, (x) => x * x * (3 - 2 * x));
    const label = (txt: string, k: number, n: string) => (
      <div style={{position: 'absolute', bottom: 1920 - SAFE.bottom + 40, left: 0, right: 0, textAlign: 'center', opacity: k}}>
        <div style={{fontFamily: MG.body, fontWeight: 900, fontSize: 30, letterSpacing: 6, color: MG.gold, textShadow: SHADOW}}>{n}</div>
        <span style={{fontFamily: MG.display, fontSize: 96, color: MG.white, textShadow: SHADOW}}>{txt}</span>
      </div>
    );
    const content = (
      <>
        <AbsoluteFill>{leftContent}</AbsoluteFill>
        {w > 0 ? <AbsoluteFill style={{clipPath: `inset(0 0 0 ${(1 - w) * 100}%)`}}>{rightContent}</AbsoluteFill> : null}
      </>
    );
    const overlay = (
      <>
        {w > 0 && w < 1 ? <div style={{position: 'absolute', top: 0, bottom: 0, width: 12, left: 1080 * (1 - w) - 6, background: MG.gold, boxShadow: `0 0 24px ${MG.gold}`}} /> : null}
        {label(left, prog(t, 0.45, 0.75) * (1 - prog(t, sw - 0.2, sw)), 'READ 1')}
        {label(right, prog(t, sw + 0.2, sw + 0.5), 'READ 2')}
        <div style={{position: 'absolute', top: SAFE.top + 40, left: 0, right: 0}}>
          <MaskWords text={title} t={t} at={0.2} size={96} gold={[title.split(' ').length - 1]} />
        </div>
      </>
    );
    if (!contentFade) return (<AbsoluteFill>{content}<AbsoluteFill style={{opacity: a}}>{overlay}</AbsoluteFill></AbsoluteFill>);
    return (<AbsoluteFill style={{opacity: a}}>{content}{overlay}</AbsoluteFill>);
  }
  const d = prog(t, 0.1, 0.6);
  const half = (content: React.ReactNode, side: 'l' | 'r', label: string, at: number) => (
    <div style={{position: 'absolute', top: 0, bottom: 0, width: 540, left: side === 'l' ? 0 : 540, overflow: 'hidden'}}>
      <div style={{position: 'absolute', inset: 0, transform: `translateX(${(1 - prog(t, 0, 0.5)) * (side === 'l' ? -60 : 60)}px)`}}>{content}</div>
      <div style={{position: 'absolute', bottom: 1920 - SAFE.bottom + 40, left: 0, right: 0, textAlign: 'center', opacity: prog(t, at, at + 0.3)}}>
        <span style={{fontFamily: MG.display, fontSize: 84, color: MG.white, textShadow: SHADOW}}>{label}</span>
      </div>
    </div>
  );
  return (
    <AbsoluteFill style={{opacity: a}}>
      {half(leftContent, 'l', left, 0.55)}
      {half(rightContent, 'r', right, 0.75)}
      <div style={{position: 'absolute', left: 537, width: 6, top: 960 - 960 * d, height: 1920 * d, background: MG.gold}} />
      <div style={{position: 'absolute', top: SAFE.top + 40, left: 0, right: 0}}>
        <MaskWords text={title} t={t} at={0.2} size={96} gold={[title.split(' ').length - 1]} />
      </div>
    </AbsoluteFill>
  );
};
export const twoReadsDuration = (p: Partial<TwoReadsProps>, fps = 30) => durationOf(p, 2.6, fps);

// ---------------------------------------------------------------------------------------------- 3 series opener (Art / Deadliest)
export type SeriesPreset = 'art' | 'deadliest';
export type SeriesOpenerProps = {preset?: SeriesPreset; series?: string; title?: string; episode?: string; duration?: number; y?: number};
/** <SeriesOpener preset="art" title="The Back Door"/> : series identity opener. 'art' = THE ART OF BASKETBALL (slow, framed, elegant);
 *  'deadliest' = THE DEADLIEST PLAY (hard cut-in, tight tracking, deep-gold bar). Red is NOT used (not a defensive error). */
export const SeriesOpener: React.FC<SeriesOpenerProps> = ({preset = 'art', series, title = 'THE BACK DOOR', episode, duration = 2.6, y = 520}) => {
  const t = useT();
  const a = inOut(t, duration, preset === 'art' ? 0.35 : 0.04, 0.3);
  if (preset === 'art') {
    const f = prog(t, 0.1, 0.9);
    const s = series ?? 'THE ART OF BASKETBALL';
    return (
      <AbsoluteFill style={{opacity: a}}>
        <div style={{position: 'absolute', left: 110, right: 110, top: y, height: 560, border: `3px solid ${MG.gold}`, opacity: f,
          clipPath: `inset(0 ${(1 - f) * 50}% 0 ${(1 - f) * 50}%)`}} />
        <div style={{position: 'absolute', top: y + 70, left: 0, right: 0, textAlign: 'center'}}>
          <div style={{fontFamily: MG.body, fontWeight: 300, fontSize: 38, letterSpacing: lerp(4, 14, prog(t, 0, 2)), color: MG.goldLight, opacity: prog(t, 0.2, 0.7)}}>{s}</div>
          <div style={{marginTop: 70}}><MaskWords text={title} t={t} at={0.45} size={130} stagger={0.12} /></div>
          {episode ? <div style={{marginTop: 50, fontFamily: MG.body, fontWeight: 600, fontSize: 32, letterSpacing: 8, color: MG.muted, opacity: prog(t, 1, 1.4)}}>{episode}</div> : null}
        </div>
      </AbsoluteFill>
    );
  }
  const s = series ?? 'THE DEADLIEST PLAY';
  const hit = prog(t, 0, 0.12);
  return (
    <AbsoluteFill style={{opacity: a}}>
      <div style={{position: 'absolute', left: 0, top: y + 40, height: 190, width: 1080 * prog(t, 0.08, 0.3), background: MG.goldDeep}} />
      <div style={{position: 'absolute', top: y + 40, left: 0, right: 0, height: 190, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        <div style={{fontFamily: MG.display, fontSize: 132, color: MG.navy, letterSpacing: lerp(30, 2, hit), opacity: prog(t, 0.12, 0.22), transform: `scale(${lerp(1.12, 1, hit)})`}}>{s}</div>
      </div>
      <div style={{position: 'absolute', top: y + 290, left: 0, right: 0, textAlign: 'center'}}>
        <MaskWords text={title} t={t} at={0.35} size={104} />
        {episode ? <div style={{marginTop: 24, fontFamily: MG.body, fontWeight: 800, fontSize: 34, letterSpacing: 8, color: MG.gold, opacity: prog(t, 0.8, 1.1)}}>{episode}</div> : null}
      </div>
    </AbsoluteFill>
  );
};
export const seriesOpenerDuration = (p: Partial<SeriesOpenerProps>, fps = 30) => durationOf(p, 2.6, fps);

// ---------------------------------------------------------------------------------------------- 4 mistake vs correction
export type MistakeVsCorrectionProps = {mistake?: string; correction?: string; defensive?: boolean; duration?: number; y?: number};
/** <MistakeVsCorrection mistake="BALL WATCHING" correction="SEE MAN AND BALL" defensive/> : two stacked verdict rows; red cross only when the
 *  mistake is a DEFENSIVE error (`defensive`), otherwise a white cross (owner rule: red only for defence errors). */
export const MistakeVsCorrection: React.FC<MistakeVsCorrectionProps> = ({mistake = 'BALL WATCHING', correction = 'SEE MAN AND BALL', defensive = true, duration = 2.6, y = 560}) => {
  const t = useT();
  const a = inOut(t, duration, 0.12, 0.25);
  const bad = defensive ? MG.red : MG.white;
  const row = (icon: string, label: string, text: string, col: string, at: number, strike: boolean) => {
    const p = prog(t, at, at + 0.35);
    return (
      <div style={{display: 'flex', alignItems: 'center', gap: 34, margin: '0 90px', padding: '28px 0', borderBottom: `2px solid rgba(255,255,255,0.18)`,
        opacity: p, transform: `translateX(${(1 - p) * -50}px)`}}>
        <div style={{width: 110, height: 110, borderRadius: 55, border: `6px solid ${col}`, display: 'flex', alignItems: 'center', justifyContent: 'center',
          fontFamily: MG.body, fontWeight: 900, fontSize: 64, color: col, flex: 'none'}}>{icon}</div>
        <div>
          <div style={{fontFamily: MG.body, fontWeight: 800, fontSize: 30, letterSpacing: 7, color: col}}>{label}</div>
          <div style={{position: 'relative', fontFamily: MG.display, fontSize: 82, color: MG.white, lineHeight: 1.05, textShadow: SHADOW}}>
            {text}
            {strike ? <div style={{position: 'absolute', left: 0, top: '52%', height: 6, width: `${prog(t, at + 0.9, at + 1.2) * 100}%`, background: col}} /> : null}
          </div>
        </div>
      </div>
    );
  };
  return (
    <AbsoluteFill style={{opacity: a}}>
      <div style={{position: 'absolute', top: y, left: 0, right: 0}}>
        {row('✕', 'MISTAKE', mistake, bad, 0.05, true)}
        {row('✓', 'CORRECTION', correction, MG.gold, 0.7, false)}
      </div>
    </AbsoluteFill>
  );
};
export const mistakeVsCorrectionDuration = (p: Partial<MistakeVsCorrectionProps>, fps = 30) => durationOf(p, 2.6, fps);

// ---------------------------------------------------------------------------------------------- 5 visual question
export type VisualQuestionProps = {question: string; options?: string[]; reveal?: number; duration?: number; y?: number};
/** <VisualQuestion question="Who is open?" options={['CORNER','WING','DUNKER']} reveal={1}/> : big gold "?" + question + options;
 *  `reveal` (index) lights the right answer in the last third. Omit `reveal` to keep the question open (hook). */
export const VisualQuestion: React.FC<VisualQuestionProps> = ({question, options = [], reveal, duration = 2.6, y = 360}) => {
  const t = useT();
  const a = inOut(t, duration, 0.12, 0.25);
  const q = prog(t, 0, 0.35);
  const rv = reveal !== undefined ? prog(t, duration * 0.66, duration * 0.66 + 0.25) : 0;
  return (
    <AbsoluteFill style={{opacity: a}}>
      <div style={{position: 'absolute', top: y, left: 0, right: 0, textAlign: 'center'}}>
        <div style={{fontFamily: MG.display, fontSize: 300, lineHeight: 1, color: MG.gold, transform: `scale(${lerp(0.6, 1, q)}) rotate(${(1 - q) * -12}deg)`, opacity: q}}>?</div>
        <div style={{marginTop: 10, padding: '0 90px', fontFamily: MG.body, fontWeight: 800, fontSize: 64, color: MG.white, textShadow: SHADOW, opacity: prog(t, 0.2, 0.5)}}>{question}</div>
        <div style={{marginTop: 50, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 22}}>
          {options.map((o, i) => {
            const p = prog(t, 0.5 + i * 0.12, 0.8 + i * 0.12);
            const win = reveal === i;
            const dim = reveal !== undefined && !win ? 1 - rv * 0.6 : 1;
            return (
              <div key={i} style={{width: 640, padding: '18px 0', borderRadius: 14, border: `4px solid ${win && rv > 0 ? MG.gold : 'rgba(255,255,255,0.45)'}`,
                background: win ? `rgba(201,162,77,${0.9 * rv})` : 'rgba(11,28,61,0.55)', fontFamily: MG.display, fontSize: 56,
                color: win && rv > 0.5 ? MG.navy : MG.white, opacity: p * dim, transform: `translateY(${(1 - p) * 30}px) scale(${win ? 1 + 0.05 * rv : 1})`}}>
                {String.fromCharCode(65 + i)} · {o}
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};
export const visualQuestionDuration = (p: Partial<VisualQuestionProps>, fps = 30) => durationOf(p, 2.6, fps);

// ---------------------------------------------------------------------------------------------- 6 concept reveal
export type ConceptRevealProps = {label?: string; concept: string; definition?: string; duration?: number; y?: number};
/** <ConceptReveal concept="ZIPPER CUT" definition="A cut up the lane to catch at the top"/> : a gold bar wipes across and leaves the
 *  concept word behind it, then a one-line definition. */
export const ConceptReveal: React.FC<ConceptRevealProps> = ({label = 'THE CONCEPT', concept, definition, duration = 2.6, y = 700}) => {
  const t = useT();
  const a = inOut(t, duration, 0.08, 0.25);
  const bar = prog(t, 0.1, 0.45);
  const out = prog(t, 0.45, 0.8);
  return (
    <AbsoluteFill style={{opacity: a}}>
      <div style={{position: 'absolute', top: y - 70, left: 0, right: 0, textAlign: 'center', fontFamily: MG.body, fontWeight: 800, fontSize: 32, letterSpacing: 10,
        color: MG.gold, opacity: prog(t, 0, 0.3)}}>{label}</div>
      <div style={{position: 'absolute', top: y, left: 0, right: 0, height: 170, overflow: 'hidden'}}>
        <div style={{position: 'absolute', inset: 0, display: 'flex', justifyContent: 'center', alignItems: 'center', fontFamily: MG.display, fontSize: 150,
          color: MG.white, textShadow: SHADOW, clipPath: `inset(0 ${(1 - bar) * 100}% 0 0)`}}>{concept}</div>
        <div style={{position: 'absolute', top: 0, bottom: 0, background: MG.gold, left: `${bar < 1 ? 0 : out * 100}%`,
          width: `${bar < 1 ? bar * 100 : (1 - out) * 100}%`}} />
      </div>
      {definition ? (
        <div style={{position: 'absolute', top: y + 200, left: 100, right: 100, textAlign: 'center', fontFamily: MG.body, fontWeight: 600, fontSize: 44, color: MG.soft,
          textShadow: SHADOW, opacity: prog(t, 0.8, 1.1)}}>{definition}</div>
      ) : null}
    </AbsoluteFill>
  );
};
export const conceptRevealDuration = (p: Partial<ConceptRevealProps>, fps = 30) => durationOf(p, 2.6, fps);

// ---------------------------------------------------------------------------------------------- 7 surprise comparison
export type SurpriseComparisonProps = {a: {label: string; value: string}; b: {label: string; value: string}; winner?: 'a' | 'b'; kicker?: string; duration?: number; y?: number};
/** <SurpriseComparison a={{label:'3 PASSES',value:'1.1 PPP'}} b={{label:'0 PASSES',value:'0.8 PPP'}} winner="a"/> : two facts side by side,
 *  a "VS" beat, then the surprising one grows and turns gold. Values must be real/verified numbers. */
export const SurpriseComparison: React.FC<SurpriseComparisonProps> = ({a: A, b: B, winner = 'b', kicker = 'GUESS WHICH ONE', duration = 2.6, y = 640}) => {
  const t = useT();
  const al = inOut(t, duration, 0.1, 0.25);
  const rv = prog(t, 1.2, 1.55);
  const card = (c: {label: string; value: string}, side: 'a' | 'b', at: number) => {
    const p = prog(t, at, at + 0.35);
    const win = side === winner;
    return (
      <div style={{width: 400, padding: '40px 0', textAlign: 'center', borderRadius: 18, background: win ? `rgba(201,162,77,${0.95 * rv})` : 'rgba(11,28,61,0.72)',
        border: `4px solid ${win ? MG.gold : 'rgba(255,255,255,0.35)'}`, opacity: p * (win ? 1 : 1 - 0.45 * rv),
        transform: `translateY(${(1 - p) * 40}px) scale(${win ? 1 + 0.08 * rv : 1 - 0.04 * rv})`}}>
        <div style={{fontFamily: MG.body, fontWeight: 800, fontSize: 32, letterSpacing: 4, color: win && rv > 0.5 ? MG.navy : MG.muted}}>{c.label}</div>
        <div style={{fontFamily: MG.display, fontSize: 110, color: win && rv > 0.5 ? MG.navy : MG.white}}>{c.value}</div>
      </div>
    );
  };
  return (
    <AbsoluteFill style={{opacity: al}}>
      <div style={{position: 'absolute', top: y - 120, left: 0, right: 0, textAlign: 'center', fontFamily: MG.body, fontWeight: 800, fontSize: 36, letterSpacing: 8,
        color: MG.gold, opacity: prog(t, 0, 0.3) * (1 - rv)}}>{kicker}</div>
      <div style={{position: 'absolute', top: y, left: 0, right: 0, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 40}}>
        {card(A, 'a', 0.1)}
        <div style={{position: 'absolute', fontFamily: MG.display, fontSize: 70, color: MG.gold, opacity: prog(t, 0.5, 0.7) * (1 - rv), textShadow: SHADOW}}>VS</div>
        {card(B, 'b', 0.3)}
      </div>
    </AbsoluteFill>
  );
};
export const surpriseComparisonDuration = (p: Partial<SurpriseComparisonProps>, fps = 30) => durationOf(p, 2.6, fps);
