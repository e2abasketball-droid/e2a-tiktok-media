// E2A CREATIVE STUDIO V5 "Make Them Stop" (owner Master Prompt V5, 18 Dec 2026). New composition; V1-V4 stay untouched.
// RULES (V5 §1/§3): V3 is the reference for every real shot (source, in-point, order, framing). Real clips are 1080x1920
// and are shown 1:1 (objectFit cover at native size = no zoom, crop, stretch or reframe); their transforms are LOCKED:
// only UI, graphics, masks and 3D animate. The hook keeps the V3 Reels card geometry (940x1671 = the video at 0.87, no
// crop) and leaves by masks + element separation, then a clean cut (no push-in). Only one V3 piece changes: the B&W 1922
// photo (laieta4k@25.7) -> founders talking on the court (laieta4k@15.0). No blur patches over burned captions (V5 forbids
// hiding old text by blur/zoom/crop). Club transformation: two synchronised 3D renders (same play, camera, timing) E2A vs
// NORTHGATE concept, revealed by one coordinated court-line wipe, full screen, then player cam and tactical breakdown.
import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {loadFont} from '@remotion/fonts';
import {LOGO} from '../../brand';

const F = (f: string) => staticFile(`fonts/e2a/${f}`);
const F4 = (f: string) => staticFile(`fonts/studio4/${f}`);
loadFont({family: 'Barlow Condensed', url: F('BarlowCondensed-800.woff2'), weight: '800'});
loadFont({family: 'Barlow Condensed', url: F('BarlowCondensed-600.woff2'), weight: '600'});
loadFont({family: 'Barlow Semi Condensed', url: F('BarlowSemiCondensed-600.woff2'), weight: '600'});
loadFont({family: 'Barlow Semi Condensed', url: F('BarlowSemiCondensed-500.woff2'), weight: '500'});
loadFont({family: 'Big Shoulders Display', url: F4('BigShouldersDisplay-900.woff2'), weight: '900'});
loadFont({family: 'Kanit', url: F4('Kanit-800i.woff2'), weight: '800', style: 'italic'});

const fps = 30;
const S = (s: number) => Math.round(s * fps);
const TITLE = "'Barlow Condensed', sans-serif";
const BODY = "'Barlow Semi Condensed', sans-serif";
const BIG = "'Big Shoulders Display', sans-serif";
const KAN = "'Kanit', sans-serif";
const C = {navy: '#0B1C3D', ink: '#05080F', gold: '#C9A24D', warm: '#F6F1E7'};
const NG = {red: '#C8102E', ch: '#151517', off: '#F3EEE4'};
const VX = {lime: '#C6FF3D'};
const ease = Easing.bezier(0.65, 0, 0.35, 1);
const out3 = Easing.out(Easing.cubic);
const out5 = Easing.out(Easing.poly(5));
const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

export type Ann = {circle?: [number, number, number]; arrow?: [number, number][]};
export type Seg5 = {
  from: number; to: number; kind: 'hook' | 'full' | 'wall' | 'transform' | 'vertex' | 'cta';
  src?: string; at?: number; label?: string; sub?: string; key?: {text: string; at: number; y?: number};
  trans?: 'cut' | 'line' | 'mask'; under?: {src: string; at: number};
  freezeAt?: number; freezeDur?: number; ann?: Ann;
  tiles?: {src: string; at: number}[]; statAt?: number;
  // transform: absolute local times of each beat
  tf?: {w0: string; w2: string; p3: string; o2: string; lineAt: number; wipeAt: number; wipeDur: number; p3At: number; p3Src: number; o2At: number; o2Src: number;
    words: [string, number][]; tac: {from: number; ring: [number, number, number]; arrow: [number, number][]}};
};
export type Sub5 = {from: number; to: number; text: string; y?: number};
export type V5Props = {duration: number; segs: Seg5[]; subs?: Sub5[]; strokes?: number[]; flashes?: number[]; internal?: string};
export const studioV5Duration = (p: V5Props) => S(p.duration);

// Real clips: native 1080x1920 shown 1:1. No transform is ever applied to this element.
const Vid: React.FC<{src: string; at?: number; rate?: number; style?: React.CSSProperties}> = ({src, at = 0, rate, style}) => (
  <OffthreadVideo src={staticFile(src)} startFrom={S(at)} muted playbackRate={rate ?? 1} style={{width: '100%', height: '100%', objectFit: 'cover', ...style}} />
);
const GRADE = 'contrast(1.03) saturate(1.03)';

// ---------- engagement counter (owner table V5 §5.3, ILLUSTRATIVE) : monotone cubic (Fritsch-Carlson) ----------
const KT = [0, 0.25, 0.55, 0.85, 1.15, 1.45, 1.75, 2.05, 2.35, 2.6];
const KV = [[0, 34, 210, 780, 1650, 3240, 5900, 8020, 9452, 10000], [0, 2, 13, 40, 93, 178, 330, 465, 574, 620], [0, 0, 3, 12, 25, 49, 87, 130, 176, 201]];
const monotone = (xs: number[], ys: number[]) => {
  const n = xs.length, d = [] as number[], m = [] as number[];
  for (let i = 0; i < n - 1; i++) d.push((ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]));
  m[0] = d[0]; m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) m[i] = 0;
  for (let i = 1; i < n - 1; i++) {if (d[i - 1] * d[i] > 0) {const w1 = 2 * (xs[i + 1] - xs[i]) + (xs[i] - xs[i - 1]), w2 = (xs[i + 1] - xs[i]) + 2 * (xs[i] - xs[i - 1]); m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i]);}}
  m[n - 1] = 0; // decelerate into 10,000
  return (x: number) => {
    if (x <= xs[0]) return ys[0]; if (x >= xs[n - 1]) return ys[n - 1];
    let i = 0; while (x > xs[i + 1]) i++;
    const h = xs[i + 1] - xs[i], t = (x - xs[i]) / h, t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h * m[i + 1];
  };
};
const CURVES = KV.map((v) => monotone(KT, v));
const countAt = (t: number, k: number) => Math.min(KV[k][9], Math.max(0, Math.round(CURVES[k](t))));
const fmt = (n: number) => n.toLocaleString('en-US');
const crossT = (v: number) => {let lo = 0, hi = 2.6; for (let i = 0; i < 30; i++) {const m = (lo + hi) / 2; if (CURVES[0](m) < v) lo = m; else hi = m;} return hi;};
const MILESTONES = [1000, 5000, 10000].map(crossT);

const Heart: React.FC<{fill?: boolean; size?: number}> = ({fill, size = 64}) => (
  <svg width={size} height={size} viewBox="0 0 24 24"><path d="M12 21s-7.5-4.6-9.5-9.2C1.2 8.6 3.3 5 6.8 5c2.1 0 3.4 1.1 4.2 2.4C11.8 6.1 13.1 5 15.2 5c3.5 0 5.6 3.6 4.3 6.8C17.5 16.4 12 21 12 21z"
    fill={fill ? '#FF3B5C' : 'none'} stroke={fill ? '#FF3B5C' : '#fff'} strokeWidth={1.8} strokeLinejoin="round" /></svg>
);
const Plane: React.FC<{size?: number; on?: number}> = ({size = 60, on = 0}) => (
  <svg width={size} height={size} viewBox="0 0 24 24"><path d="M21 3 10 14M21 3l-7 18-4-7-7-4 18-7z" fill={`rgba(255,255,255,${0.22 * on})`} stroke="#fff" strokeWidth={1.8} strokeLinejoin="round" /></svg>
);
const Repost: React.FC<{size?: number; on?: number}> = ({size = 60, on = 0}) => (
  <svg width={size} height={size} viewBox="0 0 24 24"><path d="M4 9V7a2 2 0 0 1 2-2h12l-3-3M20 15v2a2 2 0 0 1-2 2H6l3 3" fill="none" stroke={on > 0.5 ? '#7CE0A3' : '#fff'} strokeWidth={1.9} strokeLinecap="round" strokeLinejoin="round" /></svg>
);

// ---------- HOOK: V3 card geometry, thin frame, live counter, mask exit, clean cut ----------
const CARD = {w: 940, h: 1671, x: 70, y: 128};
const Hook: React.FC<{s: Seg5}> = ({s}) => {
  const t = useCurrentFrame() / fps; const d = s.to - s.from;
  const ex = interpolate(t, [d - 0.32, d - 0.04], [0, 1], {...cl, easing: ease}); // exit 0 -> 1 (elements separate)
  const likes = countAt(t, 0), sends = countAt(t, 1), reps = countAt(t, 2);
  const pulse = Math.max(1, ...MILESTONES.map((m, i) => interpolate(t - m, [-0.01, 0.07, 0.24], [1, i === 2 ? 1.3 : 1.2, 1], cl)));
  const sp = Math.max(1, interpolate(t - 1.15, [0, 0.06, 0.2], [1, 1.12, 1], cl), interpolate(t - 2.05, [0, 0.06, 0.2], [1, 1.12, 1], cl));
  const liked = t > 0.2;
  const intro = interpolate(t, [0, 0.35], [0, 1], {...cl, easing: out3});
  const Stat: React.FC<{icon: React.ReactNode; n: number; w: number}> = ({icon, n, w}) => (
    <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 4}}>
      {icon}
      <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 33, color: '#fff', fontVariantNumeric: 'tabular-nums', width: w, textAlign: 'center', textShadow: '0 2px 8px rgba(0,0,0,0.85)'}}>{fmt(n)}</div>
    </div>
  );
  // hook words (kinetic, synced to the voice: What makes you stop scrolling? 0.09-1.93)
  const words: [string, number][] = [['WHAT', 0.06], ['MAKES', 0.3], ['YOU', 0.55], ['STOP', 0.78], ['SCROLLING?', 1.1]];
  return (
    <AbsoluteFill style={{background: `radial-gradient(120% 80% at 50% 40%, #0E2147 0%, ${C.ink} 70%)`}}>
      {/* the card: video 1:1 inside (940x1671 = 0.87 of 1080x1920, same as V3); never scaled during the hook */}
      <div style={{position: 'absolute', left: CARD.x, top: CARD.y, width: CARD.w, height: CARD.h, overflow: 'hidden', borderRadius: 30}}>
        <Vid src={s.src!} at={s.at} style={{filter: GRADE}} />
        <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.36) 0%, rgba(0,0,0,0) 15%, rgba(0,0,0,0) 72%, rgba(0,0,0,0.42) 100%)', opacity: 1 - ex}} />
      </div>
      {/* thin frame + discreet gold corner ticks, drawn off by a mask at the exit */}
      <svg width={1080} height={1920} style={{position: 'absolute', clipPath: `inset(0 0 ${ex * 100}% 0)`}}>
        <rect x={CARD.x - 1} y={CARD.y - 1} width={CARD.w + 2} height={CARD.h + 2} rx={31} fill="none" stroke="rgba(246,241,231,0.38)" strokeWidth={2} />
        {[[CARD.x - 1, CARD.y + 60, 0, -1], [CARD.x + CARD.w + 1, CARD.y + CARD.h - 60, 0, 1]].map(([x, y], i) => (
          <line key={i} x1={x} y1={y} x2={x} y2={y + (i ? -120 : 120) * intro} stroke={C.gold} strokeWidth={4} strokeLinecap="round" />
        ))}
      </svg>
      {/* header */}
      <div style={{position: 'absolute', left: CARD.x + 34, top: CARD.y + 32, display: 'flex', alignItems: 'center', gap: 16, opacity: 1 - ex, transform: `translateY(${-70 * ex}px)`}}>
        <div style={{width: 70, height: 70, borderRadius: '50%', padding: 3, background: C.gold}}>
          <div style={{width: '100%', height: '100%', borderRadius: '50%', background: C.navy, overflow: 'hidden', border: '3px solid #000'}}><Img src={staticFile(LOGO)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /></div>
        </div>
        <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 35, color: '#fff', textShadow: '0 2px 8px rgba(0,0,0,0.7)'}}>e2a_basketball</div>
      </div>
      <div style={{position: 'absolute', left: CARD.x + 34, top: CARD.y + 122, opacity: 1 - ex, transform: `translateY(${-70 * ex}px)`, fontFamily: BODY, fontWeight: 600, fontSize: 24, letterSpacing: 3,
        color: '#fff', background: 'rgba(0,0,0,0.5)', border: '1px solid #ffffff55', borderRadius: 8, padding: '5px 13px'}}>ILLUSTRATIVE ENGAGEMENT</div>
      {/* right rail (V3 position), reserved widths so nothing shifts */}
      <div style={{position: 'absolute', right: 1080 - (CARD.x + CARD.w) + 14, top: CARD.y + CARD.h - 700, display: 'flex', flexDirection: 'column', gap: 26, alignItems: 'center',
        opacity: 1 - ex, transform: `translateX(${110 * ex}px)`}}>
        <Stat icon={<div style={{transform: `scale(${liked ? pulse : 1})`}}><Heart fill={liked} size={76} /></div>} n={likes} w={140} />
        <Stat icon={<div style={{transform: `scale(${sp})`}}><Plane size={66} on={interpolate(t, [0.25, 0.5], [0, 1], cl)} /></div>} n={sends} w={140} />
        <Stat icon={<Repost size={68} on={interpolate(t, [0.55, 0.8], [0, 1], cl)} />} n={reps} w={140} />
      </div>
      {/* the hook question: left middle (trees / crowd), never over the Sagrada, the face or the ball */}
      <div style={{position: 'absolute', left: CARD.x + 40, top: 1290, width: 640, transform: `translateX(${-140 * ex}px)`, opacity: 1 - ex}}>
        {words.map(([w, at], i) => {
          const k = interpolate(t, [at, at + 0.2], [0, 1], {...cl, easing: out5});
          return <React.Fragment key={i}>{i === 3 && <br />}<div style={{overflow: 'hidden', display: 'inline-block', marginRight: 18}}>
            <span style={{display: 'inline-block', fontFamily: TITLE, fontWeight: 800, fontSize: i === 4 ? 96 : 84, lineHeight: 0.98, color: i >= 3 ? C.gold : '#fff',
              transform: `translateY(${(1 - k) * 105}%)`, textShadow: '0 4px 22px rgba(0,0,0,0.65)'}}>{w}</span></div></React.Fragment>;
        })}
      </div>
    </AbsoluteFill>
  );
};

// ---------- real shots ----------
const Chip: React.FC<{text: string; t: number; sub?: string}> = ({text, t, sub}) => {
  const a = interpolate(t, [0.04, 0.3], [0, 1], {...cl, easing: out3});
  return (
    <div style={{position: 'absolute', left: 110, top: 226, opacity: a}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 16}}>
        <div style={{width: 46 * a, height: 4, background: C.gold}} />
        <div style={{overflow: 'hidden'}}><div style={{fontFamily: TITLE, fontWeight: 800, fontSize: 44, letterSpacing: 6, color: '#fff', textShadow: '0 2px 14px rgba(0,0,0,0.85)', transform: `translateY(${(1 - a) * 100}%)`}}>{text}</div></div>
      </div>
      {sub && <div style={{marginLeft: 62, fontFamily: BODY, fontWeight: 600, fontSize: 25, letterSpacing: 3, color: '#ffffffd0', textShadow: '0 2px 10px #000'}}>{sub}</div>}
    </div>
  );
};
const KeyWord: React.FC<{text: string; t: number; y?: number}> = ({text, t, y = 360}) => {
  const k = interpolate(t, [0, 0.22], [0, 1], {...cl, easing: out5});
  return <div style={{position: 'absolute', left: 110, top: y, overflow: 'hidden'}}>
    <div style={{fontFamily: TITLE, fontWeight: 800, fontSize: 96, lineHeight: 1, color: C.warm, transform: `translateY(${(1 - k) * 100}%)`, textShadow: '0 4px 24px rgba(0,0,0,0.6)'}}>{text}</div>
  </div>;
};

const AnnView: React.FC<{a: Ann; k: number}> = ({a, k}) => {
  const L = 1600; const pts = a.arrow ?? [];
  const d = pts.length > 1 ? `M ${pts[0][0]} ${pts[0][1]} ` + (pts.length === 3 ? `Q ${pts[1][0]} ${pts[1][1]} ${pts[2][0]} ${pts[2][1]}` : pts.slice(1).map((p) => `L ${p[0]} ${p[1]}`).join(' ')) : '';
  const end = pts[pts.length - 1], prev = pts[pts.length - 2];
  const ang = end && prev ? Math.atan2(end[1] - prev[1], end[0] - prev[0]) : 0;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      {a.circle && <circle cx={a.circle[0]} cy={a.circle[1]} r={a.circle[2]} fill="none" stroke={C.gold} strokeWidth={7} strokeDasharray={2 * Math.PI * a.circle[2]} strokeDashoffset={2 * Math.PI * a.circle[2] * (1 - interpolate(k, [0, 0.35], [0, 1], cl))} />}
      {d && <path d={d} fill="none" stroke="#fff" strokeWidth={9} strokeLinecap="round" strokeDasharray={L} strokeDashoffset={L * (1 - interpolate(k, [0.2, 0.7], [0, 1], cl))} />}
      {end && <path d="M -26 -18 L 6 0 L -26 18" transform={`translate(${end[0]} ${end[1]}) rotate(${(ang * 180) / Math.PI})`} fill="none" stroke="#fff" strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" opacity={interpolate(k, [0.55, 0.75], [0, 1], cl)} />}
    </svg>
  );
};

const Full: React.FC<{s: Seg5}> = ({s}) => {
  const t = useCurrentFrame() / fps; const at = s.at ?? 0;
  const fa = s.freezeAt, fd = s.freezeDur ?? 0.45;
  let video: React.ReactNode;
  if (fa !== undefined) {
    video = (<>
      <Sequence durationInFrames={S(fa)}><Vid src={s.src!} at={at} style={{filter: GRADE}} /></Sequence>
      <Sequence from={S(fa)} durationInFrames={S(fd)}><Vid src={s.src!} at={at + fa} rate={0.004} style={{filter: GRADE + ' brightness(0.92)'}} /></Sequence>
      <Sequence from={S(fa + fd)}><Vid src={s.src!} at={at + fa} style={{filter: GRADE}} /></Sequence>
    </>);
  } else video = <Vid src={s.src!} at={at} style={{filter: GRADE}} />;
  const k = interpolate(t, [0, 0.3], [0, 1], {...cl, easing: ease});
  const clip = s.trans === 'line' ? `polygon(0 0, ${k * 140}% 0, ${k * 140 - 40}% 100%, 0 100%)` : s.trans === 'mask' ? `inset(${(1 - k) * 50}% 0 ${(1 - k) * 50}% 0)` : undefined;
  const annK = fa !== undefined ? interpolate(t, [fa, fa + fd], [0, 1], cl) : 0;
  const annO = fa !== undefined ? interpolate(t, [fa + fd + 0.35, fa + fd + 0.6], [1, 0], cl) : 0;
  return (
    <AbsoluteFill>
      {s.under && k < 1 && <AbsoluteFill><Vid src={s.under.src} at={s.under.at} style={{filter: GRADE}} /></AbsoluteFill>}
      <AbsoluteFill style={{clipPath: clip}}>
        {video}
        <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.28) 0%, rgba(0,0,0,0) 18%, rgba(0,0,0,0) 64%, rgba(0,0,0,0.36) 100%)'}} />
        {s.ann && fa !== undefined && t >= fa && <AbsoluteFill style={{opacity: annO}}><AnnView a={s.ann} k={annK} /></AbsoluteFill>}
        {s.label && <Chip text={s.label} sub={s.sub} t={t} />}
        {s.key && t >= s.key.at && <Sequence from={S(s.key.at)} layout="none"><KeyWord text={s.key.text} t={t - s.key.at} y={s.key.y} /></Sequence>}
      </AbsoluteFill>
      {s.trans === 'line' && k > 0 && k < 1 && <div style={{position: 'absolute', left: k * 1512 - 435, top: -100, width: 5, height: 2200, background: C.gold, transform: 'rotate(12.7deg)', transformOrigin: 'top', boxShadow: `0 0 18px ${C.gold}`}} />}
    </AbsoluteFill>
  );
};

// ---------- social proof: V3 wall of real posts -> own panel 70,000+ FOLLOWERS (verified 70.3K, 17 Dec 2026) ----------
const Wall: React.FC<{s: Seg5}> = ({s}) => {
  const t = useCurrentFrame() / fps; const tiles = s.tiles ?? []; const sa = s.statAt ?? 1.3;
  const col = interpolate(t, [sa, sa + 0.42], [0, 1], {...cl, easing: ease});
  const pan = interpolate(t, [sa + 0.15, sa + 0.55], [0, 1], {...cl, easing: out5});
  const num = Math.round(interpolate(t, [sa + 0.2, sa + 1.15], [0, 70000], {...cl, easing: out3}) / 100) * 100;
  const W = 540, H = 640;
  return (
    <AbsoluteFill style={{background: C.ink}}>
      {tiles.slice(0, 6).map((c, i) => {
        const r = Math.floor(i / 2), q = i % 2;
        const k = interpolate(t, [i * 0.03, 0.18 + i * 0.03], [0, 1], {...cl, easing: out3});
        const x = q * W, y = r * H;
        return (
          <div key={i} style={{position: 'absolute', left: x, top: y, width: W, height: H, overflow: 'hidden', border: '3px solid #000',
            clipPath: `inset(${(1 - k) * 50}% 0 ${(1 - k) * 50}% 0)`, opacity: 1 - col * 0.75}}>
            <Vid src={c.src} at={c.at} />
          </div>
        );
      })}
      <AbsoluteFill style={{background: `rgba(5,8,15,${0.78 * col})`}} />
      {pan > 0 && (
        <div style={{position: 'absolute', left: 90, top: 560, width: 900, height: 700, borderRadius: 28, background: `linear-gradient(160deg, #12284F 0%, ${C.navy} 55%, #081530 100%)`,
          border: `2px solid ${C.gold}`, boxShadow: '0 30px 80px rgba(0,0,0,0.6)', clipPath: `inset(${(1 - pan) * 50}% 0 ${(1 - pan) * 50}% 0 round 28px)`}}>
          <div style={{position: 'absolute', left: 60, top: 54, display: 'flex', alignItems: 'center', gap: 18}}>
            <div style={{width: 64, height: 64, borderRadius: '50%', overflow: 'hidden', border: `3px solid ${C.gold}`}}><Img src={staticFile(LOGO)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /></div>
            <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 36, color: '#fff'}}>@e2a_basketball</div>
          </div>
          {/* activity dots: a live community, not the reel counter */}
          <div style={{position: 'absolute', right: 60, top: 76, display: 'flex', gap: 12}}>
            {[0, 1, 2, 3, 4].map((i) => {const ph = ((t * 2.2 + i * 0.22) % 1); return <div key={i} style={{width: 14, height: 14, borderRadius: 7, background: C.gold, opacity: 0.3 + 0.7 * Math.max(0, Math.sin(ph * Math.PI))}} />;})}
          </div>
          <div style={{position: 'absolute', left: 0, width: 900, top: 190, textAlign: 'center', fontFamily: TITLE, fontWeight: 800, fontSize: 230, lineHeight: 1, color: '#fff', fontVariantNumeric: 'tabular-nums'}}>
            {fmt(num)}<span style={{color: C.gold}}>+</span></div>
          <div style={{position: 'absolute', left: 0, width: 900, top: 438, textAlign: 'center', fontFamily: TITLE, fontWeight: 800, fontSize: 70, letterSpacing: 16, color: C.gold}}>FOLLOWERS</div>
          <div style={{position: 'absolute', left: 0, width: 900, top: 560, textAlign: 'center', fontFamily: BODY, fontWeight: 500, fontSize: 25, color: '#ffffff99'}}>Instagram · 70.3K verified on 17 Dec 2026</div>
        </div>
      )}
    </AbsoluteFill>
  );
};

// ---------- HERO: E2A -> NORTHGATE (club concept) ----------
const Transform: React.FC<{s: Seg5}> = ({s}) => {
  const t = useCurrentFrame() / fps; const f = s.tf!;
  const wipe = interpolate(t, [f.wipeAt, f.wipeAt + f.wipeDur], [0, 1], {...cl, easing: ease});
  const line = interpolate(t, [f.lineAt, f.lineAt + 0.85], [0, 1], {...cl, easing: ease});
  // court-line wipe: a diagonal edge rising from the baseline to the top (the edge follows the court's perspective)
  const yEdge = 2050 - wipe * 2400; const tilt = 260;
  const clipNG = `polygon(0 ${yEdge + tilt}px, 1080px ${yEdge}px, 1080px 1920px, 0 1920px)`;
  const inP3 = t >= f.p3At && t < f.o2At, inO2 = t >= f.o2At;
  const flash = Math.max(interpolate(t - (f.wipeAt + f.wipeDur), [0, 0.04, 0.12], [0, 0.32, 0], cl), interpolate(t - f.p3At, [0, 0.03, 0.1], [0, 0.18, 0], cl));
  const concept = interpolate(t, [f.wipeAt + 0.3, f.wipeAt + 0.6], [0, 1], cl);
  const tacK = interpolate(t, [f.tac.from, f.tac.from + 0.55], [0, 1], cl);
  const idK = interpolate(t, [f.o2At + 0.05, f.o2At + 0.4], [0, 1], {...cl, easing: out5});
  const word = [...f.words].reverse().find(([, a]) => t >= a);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {!inP3 && !inO2 && <>
        <AbsoluteFill><Vid src={f.w0} at={0} /></AbsoluteFill>
        {wipe > 0 && <AbsoluteFill style={{clipPath: clipNG}}><Vid src={f.w2} at={0} /></AbsoluteFill>}
        {wipe > 0 && wipe < 1 && <svg width={1080} height={1920} style={{position: 'absolute'}}>
          <line x1={0} y1={yEdge + tilt} x2={1080} y2={yEdge} stroke={NG.off} strokeWidth={6} />
          <line x1={0} y1={yEdge + tilt + 14} x2={1080} y2={yEdge + 14} stroke={NG.red} strokeWidth={10} opacity={0.9} />
        </svg>}
        {/* build: one gold court line runs across the parquet before the wipe */}
        {line > 0 && line < 1 && <svg width={1080} height={1920} style={{position: 'absolute'}}>
          <path d="M -40 1500 L 1120 1210" stroke={C.gold} strokeWidth={6} strokeLinecap="round" fill="none" strokeDasharray={1300} strokeDashoffset={1300 * (1 - line)} style={{filter: `drop-shadow(0 0 10px ${C.gold})`}} />
        </svg>}
      </>}
      {inP3 && <Sequence from={S(f.p3At)} layout="none"><AbsoluteFill><Vid src={f.p3} at={f.p3Src} /></AbsoluteFill></Sequence>}
      {inO2 && <Sequence from={S(f.o2At)} layout="none"><AbsoluteFill><Vid src={f.o2} at={f.o2Src} /></AbsoluteFill></Sequence>}
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.35) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 70%, rgba(0,0,0,0.3) 100%)'}} />
      {/* identity tactical layer (overhead): ring + route, club-branded */}
      {inO2 && <svg width={1080} height={1920} style={{position: 'absolute'}}>
        <ellipse cx={f.tac.ring[0]} cy={f.tac.ring[1]} rx={f.tac.ring[2]} ry={f.tac.ring[2] * 0.42} fill="none" stroke={NG.red} strokeWidth={8} strokeDasharray={800} strokeDashoffset={800 * (1 - tacK)} />
        <path d={`M ${f.tac.arrow.map((p) => p.join(' ')).join(' L ')}`} fill="none" stroke={NG.off} strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={1400} strokeDashoffset={1400 * (1 - interpolate(tacK, [0.25, 1], [0, 1], cl))} />
      </svg>}
      {inO2 && <div style={{position: 'absolute', left: 90, top: 196, width: 900, opacity: idK, transform: `translateY(${(1 - idK) * -30}px)`}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 22, background: 'rgba(21,21,23,0.9)', borderLeft: `10px solid ${NG.red}`, padding: '18px 28px'}}>
          <Img src={staticFile('studio4/brands/northgate_crest.png')} style={{width: 96}} />
          <div>
            <div style={{fontFamily: BIG, fontWeight: 900, fontSize: 58, lineHeight: 1, color: NG.off, letterSpacing: 2}}>NORTHGATE <span style={{color: NG.red}}>GAME BREAKDOWN</span></div>
            <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 28, color: '#ffffffb8', marginTop: 6, letterSpacing: 2}}>YOUR IDENTITY · CLUB CONCEPT · ILLUSTRATIVE</div>
          </div>
        </div>
      </div>}
      {/* kinetic key words (no subtitles duplicate them) */}
      {word && word[0] && !inO2 && (() => {
        const k = interpolate(t, [word[1], word[1] + 0.2], [0, 1], {...cl, easing: out5});
        const [a, b] = word[0].split(' ');
        return <div style={{position: 'absolute', left: 60, top: 200, overflow: 'hidden'}}>
          <div style={{transform: `translateY(${(1 - k) * 100}%)`, textShadow: '0 6px 30px rgba(0,0,0,0.6)'}}>
            <div style={{fontFamily: BIG, fontWeight: 900, fontSize: 62, lineHeight: 1, color: NG.off, letterSpacing: 3}}>{a}</div>
            <div style={{fontFamily: BIG, fontWeight: 900, fontSize: 100, lineHeight: 0.95, color: NG.red}}>{b}</div>
          </div>
          <div style={{height: 7, width: 200 * k, background: NG.red, marginTop: 6}} />
        </div>;
      })()}
      {/* concept label: stays through the transformation and the result */}
      <div style={{position: 'absolute', right: 70, top: 200, opacity: inO2 ? 0 : concept, fontFamily: BODY, fontWeight: 600, fontSize: 24, letterSpacing: 3, color: '#fff',
        background: 'rgba(0,0,0,0.55)', border: '1px solid #ffffff55', borderRadius: 8, padding: '6px 14px'}}>CLUB CONCEPT · FICTIONAL IDENTITY</div>
      <AbsoluteFill style={{background: '#fff', opacity: flash}} />
    </AbsoluteFill>
  );
};

// ---------- quick alternative identity on the V3 strength clip (no static card, no blur, no duplicate headline) ----------
const Vertex: React.FC<{s: Seg5}> = ({s}) => {
  const t = useCurrentFrame() / fps;
  const k = interpolate(t, [0, 0.22], [0, 1], {...cl, easing: out5});
  const reps = Math.min(8, Math.floor(interpolate(t, [0.1, 0.9], [1, 8.99], cl)));
  return (
    <AbsoluteFill>
      <Vid src={s.src!} at={s.at} style={{filter: GRADE}} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.35) 0%, rgba(0,0,0,0) 24%)'}} />
      <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, clipPath: `polygon(0 0, ${k * 120}% 0, ${k * 120 - 30}% 100%, 0 100%)`}}>
        <div style={{position: 'absolute', left: 90, top: 230, display: 'flex', alignItems: 'center', gap: 18}}>
          <Img src={staticFile('studio4/brands/vertexp_mark.png')} style={{width: 84}} />
          <div style={{fontFamily: KAN, fontWeight: 800, fontStyle: 'italic', fontSize: 50, color: VX.lime, letterSpacing: 1, textShadow: '0 2px 12px rgba(0,0,0,0.6)'}}>VERTEX PERFORMANCE</div>
        </div>
        <div style={{position: 'absolute', right: 90, top: 330, textAlign: 'right'}}>
          <div style={{fontFamily: KAN, fontWeight: 800, fontStyle: 'italic', fontSize: 130, lineHeight: 1, color: VX.lime, fontVariantNumeric: 'tabular-nums', textShadow: '0 4px 18px rgba(0,0,0,0.5)'}}>{String(reps).padStart(2, '0')}</div>
          <div style={{fontFamily: TITLE, fontWeight: 600, fontSize: 28, letterSpacing: 6, color: '#fff'}}>REPS</div>
        </div>
        <div style={{position: 'absolute', left: 90, top: 330, fontFamily: BODY, fontWeight: 600, fontSize: 22, letterSpacing: 3, color: '#fff', background: 'rgba(0,0,0,0.5)', padding: '5px 12px', borderRadius: 6}}>CONCEPT IDENTITY</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- CTA: one visual call to action, held to the last frame ----------
const Cta: React.FC<{under?: {src: string; at: number}}> = ({under}) => {
  const t = useCurrentFrame() / fps;
  const bg = interpolate(t, [0, 0.28], [0, 1], {...cl, easing: ease});
  const lg = interpolate(t, [0.1, 0.45], [0, 1], {...cl, easing: out3});
  const dm = interpolate(t, [0.38, 0.62], [0, 1], {...cl, easing: out5});
  const ct = interpolate(t, [0.5, 0.78], [0, 1], {...cl, easing: out5});
  const hd = interpolate(t, [0.8, 1.05], [0, 1], {...cl, easing: out3});
  const sweep = interpolate(t, [0.85, 1.25], [-0.3, 1.3], cl);
  return (
    <AbsoluteFill>
    {under && bg < 1 && <AbsoluteFill><Vid src={under.src} at={under.at} style={{filter: GRADE}} /></AbsoluteFill>}
    <AbsoluteFill style={{clipPath: `inset(${(1 - bg) * 50}% 0 ${(1 - bg) * 50}% 0)`, background: `radial-gradient(90% 60% at 50% 45%, #12284F 0%, ${C.navy} 48%, ${C.ink} 100%)`}}>
      <svg width={1080} height={1920} style={{position: 'absolute', opacity: 0.07}}>
        <g fill="none" stroke="#fff" strokeWidth={3}><circle cx={540} cy={1920} r={360} /><circle cx={540} cy={1920} r={720} /><line x1={0} y1={1920} x2={1080} y2={1920} /></g>
      </svg>
      <Img src={staticFile(LOGO)} style={{position: 'absolute', left: 540 - 110, top: 330, width: 220, borderRadius: 18, opacity: lg, transform: `scale(${0.92 + 0.08 * lg})`}} />
      <div style={{position: 'absolute', top: 690, width: 1080, textAlign: 'center'}}>
        <div style={{overflow: 'hidden'}}><div style={{fontFamily: TITLE, fontWeight: 800, fontSize: 120, letterSpacing: 10, color: '#fff', lineHeight: 1, transform: `translateY(${(1 - dm) * 100}%)`}}>DM US</div></div>
        <div style={{position: 'relative', display: 'inline-block', marginTop: 18, overflow: 'hidden'}}>
          <div style={{fontFamily: TITLE, fontWeight: 800, fontSize: 210, lineHeight: 1, color: C.gold, transform: `scale(${0.9 + 0.1 * ct})`, opacity: ct}}>“CONTENT”</div>
          <div style={{position: 'absolute', top: 0, bottom: 0, left: `${sweep * 100}%`, width: 120, background: 'linear-gradient(90deg, transparent, rgba(255,255,255,0.45), transparent)', transform: 'skewX(-18deg)'}} />
        </div>
        <div style={{height: 4, width: 520 * hd, background: C.gold, margin: '26px auto 0'}} />
        <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 52, color: '#fff', marginTop: 26, opacity: hd}}>@e2a_basketball</div>
        <div style={{fontFamily: BODY, fontWeight: 500, fontSize: 30, color: '#ffffffa8', marginTop: 16, opacity: hd}}>Clubs · Academies · Federations · Sports brands</div>
      </div>
    </AbsoluteFill>
    </AbsoluteFill>
  );
};

const SegView: React.FC<{s: Seg5}> = ({s}) => {
  switch (s.kind) {
    case 'hook': return <Hook s={s} />;
    case 'wall': return <Wall s={s} />;
    case 'transform': return <Transform s={s} />;
    case 'vertex': return <Vertex s={s} />;
    case 'cta': return <Cta under={s.under} />;
    default: return <Full s={s} />;
  }
};

// E2A Minimal White subtitles: white, no box, 2-6 words, inside the essential zone (y <= 1490)
const SubView: React.FC<{s: Sub5}> = ({s}) => {
  const f = useCurrentFrame(); const a = interpolate(f, [0, 3], [0, 1], cl);
  return (
    <div style={{position: 'absolute', top: s.y ?? 1300, width: 860, left: 110, textAlign: 'center', opacity: a}}>
      <span style={{fontFamily: BODY, fontWeight: 600, fontSize: 60, lineHeight: 1.12, color: '#FAFAFA', textShadow: '0 2px 4px rgba(0,0,0,0.9), 0 0 22px rgba(0,0,0,0.6)'}}>{s.text}</span>
    </div>
  );
};

// thin gold stroke carried across a cut (V5 §5.4)
const Stroke: React.FC = () => {
  const t = useCurrentFrame() / fps; const k = interpolate(t, [0, 0.36], [0, 1], {...cl, easing: ease});
  return <svg width={1080} height={1920} style={{position: 'absolute'}}>
    <line x1={-80 + 1240 * Math.max(0, k - 0.35)} y1={1180 - 360 * Math.max(0, k - 0.35)} x2={-80 + 1240 * k} y2={1180 - 360 * k} stroke={C.gold} strokeWidth={5} strokeLinecap="round" style={{filter: `drop-shadow(0 0 8px ${C.gold})`}} />
  </svg>;
};

export const StudioV5: React.FC<V5Props> = (p) => (
  <AbsoluteFill style={{background: '#000'}}>
    {p.segs.map((s, i) => (
      <Sequence key={`s${i}`} from={S(s.from)} durationInFrames={Math.max(1, S(s.to) - S(s.from))}><SegView s={s} /></Sequence>
    ))}
    {(p.strokes ?? []).map((a, i) => <Sequence key={`k${i}`} from={S(a)} durationInFrames={S(0.4)}><Stroke /></Sequence>)}
    {(p.subs ?? []).map((s, i) => (
      <Sequence key={`u${i}`} from={S(s.from)} durationInFrames={Math.max(1, S(s.to) - S(s.from))}><SubView s={s} /></Sequence>
    ))}
    {p.internal && <div style={{position: 'absolute', top: 24, left: 0, width: 1080, textAlign: 'center', fontFamily: BODY, fontWeight: 600, fontSize: 22, letterSpacing: 2, color: '#ffde59'}}>{p.internal}</div>}
  </AbsoluteFill>
);
