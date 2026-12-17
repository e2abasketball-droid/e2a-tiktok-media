// E2A STUDIO LAUNCH CAMPAIGN "Make Your Game Seen" (17 Dec 2026): one generic 9:16 reel/story composition driven by props.
// Owner rules applied: ONE SCREEN ONE FOCUS (one picture at a time; the phone frame shows ONE E2A reel, never two windows),
// E2A Minimal White Subtitles (white, no box, no karaoke), Barlow typography system B for titles, brand navy/gold/white,
// no automatic photo zooms. Rendered muted: the audio mixes (reference / clean) are muxed afterwards with ffmpeg.
import React from 'react';
import {AbsoluteFill, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {loadFont} from '@remotion/fonts';
import {LOGO, LOGO_ASPECT} from '../brand';

const F = (f: string) => staticFile(`fonts/e2a/${f}`);
loadFont({family: 'Barlow Condensed', url: F('BarlowCondensed-800.woff2'), weight: '800'});
loadFont({family: 'Barlow Condensed', url: F('BarlowCondensed-600.woff2'), weight: '600'});
loadFont({family: 'Barlow Semi Condensed', url: F('BarlowSemiCondensed-600.woff2'), weight: '600'});
loadFont({family: 'Barlow Semi Condensed', url: F('BarlowSemiCondensed-500.woff2'), weight: '500'});

const NAVY = '#0B1C3D';
const GOLD = '#C9A24D';
const WHITE = '#FFFFFF';
const TITLE = "'Barlow Condensed', sans-serif";
const BODY = "'Barlow Semi Condensed', sans-serif";

export type Shot = {
  from: number; to: number; // seconds on the timeline
  src?: string; // public/ path of a 1080x1920 video
  at?: number; // seconds into src
  mode?: 'full' | 'phone' | 'wipe' | 'navy';
  src2?: string; at2?: number; wipeAt?: number; wipeDur?: number; // wipe: src (real) -> src2 (digital)
  grade?: 'normal' | 'mono' | 'dim' | 'dark';
  tag?: string; // small capability label (e.g. TACTICAL ANIMATION)
  rate?: number;
};
export type Title = {from: number; to: number; lines: string[]; gold?: number[]; pos?: 'top' | 'center' | 'lower'; size?: number; kicker?: string};
export type Sub = {from: number; to: number; text: string};
export type StudioProps = {
  duration: number;
  shots: Shot[];
  titles?: Title[];
  subs?: Sub[];
  counter?: {from: number; to: number; value: number; countDur?: number; label: string; plus?: boolean};
  logo?: {from: number; to: number}[];
  cta?: {from: number; to: number; big?: boolean}[];
  concept?: {from: number; to: number; text: string}[];
  identity?: {from: number; to: number}[];
  pollSpace?: {from: number; to: number};
  watermark?: boolean;
};

const fps = 30;
const S = (s: number) => Math.round(s * fps);

const gradeFilter = (g?: Shot['grade']) =>
  g === 'mono' ? 'grayscale(1) contrast(1.05) brightness(0.8)' : g === 'dim' ? 'brightness(0.45) saturate(0.8)' : g === 'dark' ? 'brightness(0.28) saturate(0.6)' : 'none';

const Vid: React.FC<{src: string; at?: number; filter?: string; rate?: number}> = ({src, at = 0, filter, rate}) => (
  <OffthreadVideo src={staticFile(src)} startFrom={S(at)} muted playbackRate={rate ?? 1}
    style={{width: '100%', height: '100%', objectFit: 'cover', filter}} />
);

const NavyBg: React.FC = () => (
  <AbsoluteFill style={{background: `radial-gradient(120% 80% at 50% 35%, #15305f 0%, ${NAVY} 55%, #06101f 100%)`}}>
    <AbsoluteFill style={{opacity: 0.08, backgroundImage: `linear-gradient(${GOLD} 1px, transparent 1px), linear-gradient(90deg, ${GOLD} 1px, transparent 1px)`, backgroundSize: '90px 90px'}} />
  </AbsoluteFill>
);

const Phone: React.FC<{src: string; at?: number; dur: number}> = ({src, at, dur}) => {
  const f = useCurrentFrame();
  const inn = interpolate(f, [0, 8], [0, 1], {extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const W = 640, H = 1138;
  return (
    <AbsoluteFill>
      <NavyBg />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
        <div style={{width: W + 28, height: H + 28, borderRadius: 64, background: '#05080f', padding: 14,
          boxShadow: `0 40px 120px rgba(0,0,0,0.65), 0 0 0 2px ${GOLD}55`, transform: `translateY(${(1 - inn) * 60 - 70}px) scale(${0.96 + 0.04 * inn})`, opacity: inn}}>
          <div style={{width: W, height: H, borderRadius: 50, overflow: 'hidden', position: 'relative', background: '#000'}}>
            <Vid src={src} at={at} />
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Wipe: React.FC<{s: Shot}> = ({s}) => {
  const f = useCurrentFrame();
  const w0 = S((s.wipeAt ?? s.from) - s.from), wd = S(s.wipeDur ?? 1.2);
  const p = interpolate(f, [w0, w0 + wd], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
  const y = p * 1920;
  return (
    <AbsoluteFill>
      <Vid src={s.src!} at={s.at} filter={gradeFilter(s.grade)} />
      <AbsoluteFill style={{clipPath: `inset(0 0 ${1920 - y}px 0)`}}>
        <Vid src={s.src2!} at={(s.at2 ?? 0)} />
      </AbsoluteFill>
      {p > 0 && p < 1 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: y - 3, height: 6, background: GOLD, boxShadow: `0 0 40px 12px ${GOLD}88`}} />
      )}
    </AbsoluteFill>
  );
};

const Tag: React.FC<{text: string}> = ({text}) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 6], [0, 1], {extrapolateRight: 'clamp'});
  return (
    <div style={{position: 'absolute', top: 250, left: 70, opacity: o, display: 'flex', alignItems: 'center', gap: 18,
      transform: `translateX(${(1 - o) * -30}px)`}}>
      <div style={{width: 56, height: 5, background: GOLD}} />
      <div style={{fontFamily: TITLE, fontWeight: 800, fontSize: 46, letterSpacing: 4, color: WHITE, textShadow: '0 2px 14px rgba(0,0,0,0.7)'}}>{text}</div>
    </div>
  );
};

const TitleView: React.FC<{t: Title}> = ({t}) => {
  const f = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const size = t.size ?? 118;
  const top = t.pos === 'center' ? 760 : t.pos === 'lower' ? 1080 : 300;
  const out = interpolate(f, [S(t.to - t.from) - 5, S(t.to - t.from)], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  void durationInFrames;
  return (
    <div style={{position: 'absolute', top, left: 70, right: 70, opacity: out}}>
      {t.kicker && <div style={{fontFamily: TITLE, fontWeight: 600, fontSize: 40, letterSpacing: 8, color: GOLD, marginBottom: 14}}>{t.kicker}</div>}
      {t.lines.map((l, i) => {
        const d = i * 4;
        const p = interpolate(f, [d, d + 7], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
        return (
          <div key={i} style={{overflow: 'hidden', lineHeight: 0.98}}>
            <div style={{fontFamily: TITLE, fontWeight: 800, fontSize: size, color: t.gold?.includes(i) ? GOLD : WHITE, textTransform: 'uppercase',
              transform: `translateY(${(1 - p) * 100}%)`, textShadow: '0 4px 30px rgba(0,0,0,0.55)'}}>{l}</div>
          </div>
        );
      })}
    </div>
  );
};

const SubView: React.FC<{text: string; dur: number}> = ({text, dur}) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 3, S(dur) - 2, S(dur)], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div style={{position: 'absolute', left: 90, right: 90, top: 1390, textAlign: 'center', opacity: o}}>
      <span style={{fontFamily: BODY, fontWeight: 600, fontSize: 60, lineHeight: 1.18, color: '#FAFAFA',
        textShadow: '0 2px 10px rgba(0,0,0,0.75), 0 0 2px rgba(0,0,0,0.6)'}}>{text}</span>
    </div>
  );
};

const Counter: React.FC<{c: NonNullable<StudioProps['counter']>}> = ({c}) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [0, S(c.countDur ?? 1.6)], [0, 1], {extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const v = Math.round(c.value * p);
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
      <div style={{textAlign: 'center', marginTop: -180}}>
        <div style={{fontFamily: TITLE, fontWeight: 800, fontSize: 250, color: WHITE, letterSpacing: 2, textShadow: '0 8px 50px rgba(0,0,0,0.6)'}}>
          {v.toLocaleString('en-US')}{c.plus && p >= 1 ? <span style={{color: GOLD}}>+</span> : null}
        </div>
        <div style={{fontFamily: TITLE, fontWeight: 600, fontSize: 58, letterSpacing: 12, color: GOLD, marginTop: -10}}>{c.label}</div>
      </div>
    </AbsoluteFill>
  );
};

const LogoView: React.FC<{dur: number}> = ({dur}) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [0, 12], [0, 1], {extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const sweep = interpolate(f, [6, 30], [-0.3, 1.3], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const w = 560;
  void dur;
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
      <div style={{position: 'relative', width: w, height: w / LOGO_ASPECT, opacity: p, transform: `scale(${0.92 + 0.08 * p})`, marginTop: -160}}>
        <Img src={staticFile(LOGO)} style={{width: '100%', height: '100%'}} />
        <div style={{position: 'absolute', inset: 0, background: `linear-gradient(100deg, transparent ${sweep * 100 - 12}%, rgba(255,255,255,0.35) ${sweep * 100}%, transparent ${sweep * 100 + 12}%)`,
          mixBlendMode: 'screen', WebkitMaskImage: `url(${staticFile(LOGO)})`, WebkitMaskSize: '100% 100%'}} />
      </div>
    </AbsoluteFill>
  );
};

const CTA: React.FC<{big?: boolean}> = ({big}) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [0, 9], [0, 1], {extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: big ? 'center' : 'flex-start'}}>
      <div style={{marginTop: big ? -220 : 1130, textAlign: 'center', opacity: p, transform: `translateY(${(1 - p) * 30}px)`}}>
        <div style={{fontFamily: TITLE, fontWeight: 600, fontSize: big ? 52 : 40, letterSpacing: 10, color: WHITE, opacity: 0.9}}>SEND US A DM</div>
        <div style={{display: 'inline-block', marginTop: 14, padding: big ? '18px 54px' : '12px 40px', border: `4px solid ${GOLD}`, borderRadius: 14,
          fontFamily: TITLE, fontWeight: 800, fontSize: big ? 130 : 84, letterSpacing: 6, color: GOLD}}>“CONTENT”</div>
        {big && <div style={{fontFamily: BODY, fontWeight: 500, fontSize: 40, color: WHITE, marginTop: 26, opacity: 0.85}}>Clubs · Academies · Federations · Sports brands</div>}
      </div>
    </AbsoluteFill>
  );
};

const Concept: React.FC<{text: string}> = ({text}) => (
  <div style={{position: 'absolute', top: 120, right: 60, padding: '8px 18px', border: '2px solid rgba(255,255,255,0.7)', borderRadius: 8,
    fontFamily: TITLE, fontWeight: 600, fontSize: 30, letterSpacing: 4, color: WHITE, background: 'rgba(11,28,61,0.55)'}}>{text}</div>
);

// "Your identity": a neutral concept crest that cycles through placeholder club colour sets (clearly labelled CONCEPT, no real club).
const Identity: React.FC = () => {
  const f = useCurrentFrame();
  const sets = [['#0B1C3D', '#C9A24D'], ['#7a0f1c', '#f2f2f2'], ['#0f5132', '#f5c400'], ['#1c1c1c', '#e85d04']];
  const k = Math.floor(f / 9) % sets.length;
  const [a, b] = sets[k];
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
      <svg width={420} height={560} viewBox="0 0 420 560" style={{marginTop: -200}}>
        <path d="M210 10 L400 70 L380 300 Q350 410 210 470 Q70 410 40 300 L20 70 Z" fill={a} stroke={b} strokeWidth={18} />
        <circle cx={210} cy={240} r={92} fill="none" stroke={b} strokeWidth={14} />
        <path d="M118 240 H302 M210 148 V332" stroke={b} strokeWidth={10} />
        <text x={210} y={545} textAnchor="middle" fontFamily={TITLE} fontWeight={800} fontSize={54} fill={WHITE}>YOUR CLUB</text>
      </svg>
    </AbsoluteFill>
  );
};

export const studioDuration = (p: StudioProps) => S(p.duration);

export const StudioReel: React.FC<StudioProps> = (p) => (
  <AbsoluteFill style={{background: NAVY}}>
    {p.shots.map((s, i) => (
      <Sequence key={`s${i}`} from={S(s.from)} durationInFrames={Math.max(1, S(s.to) - S(s.from))}>
        {s.mode === 'phone' ? <Phone src={s.src!} at={s.at} dur={s.to - s.from} />
          : s.mode === 'wipe' ? <Wipe s={s} />
          : s.mode === 'navy' || !s.src ? <NavyBg />
          : <Vid src={s.src} at={s.at} filter={gradeFilter(s.grade)} rate={s.rate} />}
        <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(5,10,20,0.35) 0%, transparent 22%, transparent 62%, rgba(5,10,20,0.55) 100%)'}} />
        {s.tag && <Tag text={s.tag} />}
      </Sequence>
    ))}
    {(p.identity ?? []).map((c, i) => <Sequence key={`id${i}`} from={S(c.from)} durationInFrames={S(c.to) - S(c.from)}><Identity /></Sequence>)}
    {p.counter && <Sequence from={S(p.counter.from)} durationInFrames={S(p.counter.to) - S(p.counter.from)}><Counter c={p.counter} /></Sequence>}
    {(p.logo ?? []).map((l, i) => <Sequence key={`l${i}`} from={S(l.from)} durationInFrames={S(l.to) - S(l.from)}><LogoView dur={l.to - l.from} /></Sequence>)}
    {(p.titles ?? []).map((t, i) => <Sequence key={`t${i}`} from={S(t.from)} durationInFrames={S(t.to) - S(t.from)}><TitleView t={t} /></Sequence>)}
    {(p.cta ?? []).map((c, i) => <Sequence key={`c${i}`} from={S(c.from)} durationInFrames={S(c.to) - S(c.from)}><CTA big={c.big} /></Sequence>)}
    {(p.concept ?? []).map((c, i) => <Sequence key={`k${i}`} from={S(c.from)} durationInFrames={S(c.to) - S(c.from)}><Concept text={c.text} /></Sequence>)}
    {(p.subs ?? []).map((s, i) => <Sequence key={`u${i}`} from={S(s.from)} durationInFrames={Math.max(1, S(s.to) - S(s.from))}><SubView text={s.text} dur={s.to - s.from} /></Sequence>)}
    {p.pollSpace && (
      <Sequence from={S(p.pollSpace.from)} durationInFrames={S(p.pollSpace.to) - S(p.pollSpace.from)}>
        <div style={{position: 'absolute', left: 140, right: 140, top: 1020, height: 330, border: '3px dashed rgba(255,255,255,0.0)'}} />
      </Sequence>
    )}
  </AbsoluteFill>
);
