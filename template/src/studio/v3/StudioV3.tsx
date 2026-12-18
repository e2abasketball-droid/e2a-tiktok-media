// E2A CREATIVE STUDIO V3 "Make Your Game Seen" (owner Master Prompt V3, 18 Dec 2026). New props-driven 9:16 composition
// (V2 kept untouched in ../v2). Changes vs V2: large Reels-style opening card (video protagonist from frame 1) with an
// ILLUSTRATIVE engagement counter (0 -> 1,284 likes, sends and reposts in ~2.5 s, labelled as illustrative; the only real
// figures used anywhere are the owner-verified 70.3K followers), full-bleed showcases (footage 85-100% of the canvas),
// analysis freeze (0.25-0.55 s) with one circle + one direction arrow, "proof wall" of real E2A posts collapsing into the
// verified stat, concept identities as a transformation (crest reveal ~0.6 s -> applied identity on real/3D content), and a
// designed end card (no dimmed footage, no feed return: ONE cycle). Instagram safe zone: no critical text in the top 200 px,
// bottom 320 px or 120 px sides. Fonts: Barlow Condensed (impact) + Barlow Semi Condensed (subtitles), one direction.
import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {loadFont} from '@remotion/fonts';
import {LOGO} from '../../brand';

const F = (f: string) => staticFile(`fonts/e2a/${f}`);
loadFont({family: 'Barlow Condensed', url: F('BarlowCondensed-800.woff2'), weight: '800'});
loadFont({family: 'Barlow Condensed', url: F('BarlowCondensed-600.woff2'), weight: '600'});
loadFont({family: 'Barlow Semi Condensed', url: F('BarlowSemiCondensed-600.woff2'), weight: '600'});
loadFont({family: 'Barlow Semi Condensed', url: F('BarlowSemiCondensed-500.woff2'), weight: '500'});

const fps = 30;
const S = (s: number) => Math.round(s * fps);
const TITLE = "'Barlow Condensed', sans-serif";
const BODY = "'Barlow Semi Condensed', sans-serif";
const C = {navy: '#0B1C3D', ink: '#060B16', gold: '#C9A24D', off: '#F3EFE6'};
const ease = Easing.bezier(0.65, 0, 0.35, 1);
const out3 = Easing.out(Easing.cubic);
const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

export type Brand3 = {id: string; name: string; sub: string; handle: string; bg: string; fg: string; accent: string; crest: string; icon: string; lockup: string; word: string};
export type Ann = {circle?: [number, number, number]; arrow?: [number, number][]; tag?: {x: number; y: number; text: string}};
export type Seg3 = {
  from: number; to: number; kind: 'ig' | 'full' | 'wall' | 'reveal' | 'applied';
  src?: string; at?: number; rate?: number; label?: string; sub?: string;
  trans?: 'cut' | 'line' | 'mask' | 'push' | 'zoom'; under?: {src: string; at: number};
  grade?: 'natural' | 'cine' | 'mono' | 'warm';
  // ig opening
  variant?: 'A' | 'B' | 'C'; pushAt?: number; pushDur?: number; countDur?: number; caption?: string;
  // freeze-frame analysis
  freezeAt?: number; freezeDur?: number; ann?: Ann;
  // wall
  tiles?: {src: string; at: number}[]; statAt?: number;
  brand?: Brand3; overlay?: 'matchday' | 'breakdown' | 'training' | 'program'; concept?: boolean;
  internalTag?: string;
  // soft blur patches (x, y, w, h) that hide captions burned into a source clip (our own subtitles replace them)
  blur?: [number, number, number, number][];
};
export type Sub3 = {from: number; to: number; text: string; em?: string};
export type Title3 = {from: number; to: number; lines: string[]; accent?: number[]; color?: string; pos?: 'upper' | 'center' | 'lower'; size?: number};
export type V3Props = {duration: number; segs: Seg3[]; subs?: Sub3[]; titles?: Title3[]; cta?: {from: number; to: number; lines?: string[]; lineAt?: number[]; dmAt?: number}; internal?: string};

export const studioV3Duration = (p: V3Props) => S(p.duration);

const gradeOf = (g?: Seg3['grade']) => (g === 'cine' ? 'contrast(1.06) saturate(0.95) brightness(0.98)' : g === 'mono' ? 'grayscale(1) contrast(1.06)' : g === 'warm' ? 'contrast(1.04) saturate(1.05) sepia(0.06)' : 'contrast(1.03) saturate(1.03)');

const Vid: React.FC<{src: string; at?: number; rate?: number; style?: React.CSSProperties}> = ({src, at = 0, rate, style}) => (
  <OffthreadVideo src={staticFile(src)} startFrom={S(at)} muted playbackRate={rate ?? 1} style={{width: '100%', height: '100%', objectFit: 'cover', ...style}} />
);

// ---------- icons (generic, drawn here; not Instagram's logo) ----------
const Heart: React.FC<{fill?: boolean; size?: number}> = ({fill, size = 64}) => (
  <svg width={size} height={size} viewBox="0 0 24 24"><path d="M12 21s-7.5-4.6-9.5-9.2C1.2 8.6 3.3 5 6.8 5c2.1 0 3.4 1.1 4.2 2.4C11.8 6.1 13.1 5 15.2 5c3.5 0 5.6 3.6 4.3 6.8C17.5 16.4 12 21 12 21z"
    fill={fill ? '#FF3B5C' : 'none'} stroke={fill ? '#FF3B5C' : '#fff'} strokeWidth={1.8} strokeLinejoin="round" /></svg>
);
const Plane: React.FC<{size?: number; on?: number}> = ({size = 60, on = 0}) => (
  <svg width={size} height={size} viewBox="0 0 24 24"><path d="M21 3 10 14M21 3l-7 18-4-7-7-4 18-7z" fill={`rgba(255,255,255,${0.18 * on})`} stroke="#fff" strokeWidth={1.8} strokeLinejoin="round" /></svg>
);
const Repost: React.FC<{size?: number; on?: number}> = ({size = 60, on = 0}) => (
  <svg width={size} height={size} viewBox="0 0 24 24"><path d="M4 9V7a2 2 0 0 1 2-2h12l-3-3M20 15v2a2 2 0 0 1-2 2H6l3 3" fill="none" stroke={on > 0.5 ? '#7CE0A3' : '#fff'} strokeWidth={1.9} strokeLinecap="round" strokeLinejoin="round" /></svg>
);

// Illustrative engagement curve (Master Prompt V3 table), scaled in time per version
const KEYS = [[0, 0, 0, 0], [0.25, 12, 0, 0], [0.5, 47, 3, 1], [0.85, 126, 12, 4], [1.2, 289, 27, 11], [1.55, 503, 49, 19], [1.9, 784, 75, 31], [2.2, 1036, 102, 45], [2.5, 1284, 138, 62]];
const countAt = (t: number, col: number, k: number) => {
  const T = KEYS.map((r) => r[0] * k), V = KEYS.map((r) => r[col]);
  return Math.round(interpolate(t, T, V, {...cl, easing: Easing.inOut(Easing.quad)}));
};
const fmt = (n: number) => n.toLocaleString('en-US');

// Reels-style opening: a large 9:16 card (the real E2A reel plays from frame 1), header + right action rail, then the camera
// pushes into the card until it is full bleed; UI leaves by opacity + small coordinated offsets; the footage never restarts.
const IgOpening: React.FC<{s: Seg3}> = ({s}) => {
  const t = useCurrentFrame() / fps; const d = s.to - s.from; const v = s.variant ?? 'A';
  const k = (s.countDur ?? 2.5) / 2.5;
  const pushAt = s.pushAt ?? d - 0.9, pushDur = s.pushDur ?? 0.8;
  const p = ease(interpolate(t, [pushAt, pushAt + pushDur], [0, 1], cl));
  const card = v === 'C' ? {w: 900, h: 1600, x: 90, y: 150} : {w: 940, h: 1671, x: 70, y: 128};
  const intro = v === 'C' ? interpolate(t, [0, 0.5], [0.94, 1], {...cl, easing: out3}) : 1;
  const sc = 1 + (Math.max(1080 / card.w, 1920 / card.h) - 1) * p;
  const tx = (540 - (card.x + card.w / 2)) * p, ty = (960 - (card.y + card.h / 2)) * p;
  const ui = 1 - Math.min(1, p * 2.2);
  const likes = countAt(t, 1, k), sends = countAt(t, 2, k), reps = countAt(t, 3, k);
  const liked = t > 0.25 * k;
  const pulse = interpolate(t - 0.25 * k, [0, 0.12, 0.3], [1, 1.28, 1], cl);
  const sendOn = interpolate(t, [0.5 * k, 0.7 * k], [0, 1], cl), repOn = interpolate(t, [0.5 * k, 0.7 * k], [0, 1], cl);
  const comm = v === 'B' ? interpolate(t, [2.55 * k, 2.95 * k], [0, 1], {...cl, easing: out3}) : 0;
  const Stat: React.FC<{icon: React.ReactNode; n: number}> = ({icon, n}) => (
    <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6}}>
      {icon}
      <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 34, color: '#fff', fontVariantNumeric: 'tabular-nums', width: 120, textAlign: 'center', textShadow: '0 2px 8px rgba(0,0,0,0.8)'}}>{fmt(n)}</div>
    </div>
  );
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <div style={{position: 'absolute', left: card.x, top: card.y, width: card.w, height: card.h, overflow: 'hidden', borderRadius: 30 * (1 - p),
        transform: `translate(${tx}px, ${ty}px) scale(${sc * intro})`, transformOrigin: '50% 50%'}}>
        <Vid src={s.src!} at={s.at} style={{filter: gradeOf(s.grade)}} />
        <AbsoluteFill style={{opacity: ui, background: 'linear-gradient(180deg, rgba(0,0,0,0.38) 0%, rgba(0,0,0,0) 16%, rgba(0,0,0,0) 70%, rgba(0,0,0,0.5) 100%)'}} />
      </div>
      {/* header */}
      <div style={{position: 'absolute', left: card.x + 34, top: card.y + 34, display: 'flex', alignItems: 'center', gap: 18, opacity: ui, transform: `translateY(${-60 * p}px)`}}>
        <div style={{width: 74, height: 74, borderRadius: '50%', padding: 3, background: C.gold}}>
          <div style={{width: '100%', height: '100%', borderRadius: '50%', background: C.navy, overflow: 'hidden', border: '3px solid #000'}}><Img src={staticFile(LOGO)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /></div>
        </div>
        <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 36, color: '#fff', textShadow: '0 2px 8px rgba(0,0,0,0.7)'}}>e2a_basketball</div>
      </div>
      {/* right action rail */}
      <div style={{position: 'absolute', right: 1080 - (card.x + card.w) + 24, top: card.y + card.h - 690, display: 'flex', flexDirection: 'column', gap: 30, alignItems: 'center',
        opacity: ui * (1 - comm), transform: `translateX(${80 * p}px)`}}>
        <Stat icon={<div style={{transform: `scale(${liked ? pulse : 1})`}}><Heart fill={liked} size={76} /></div>} n={likes} />
        <Stat icon={<Plane size={68} on={sendOn} />} n={sends} />
        <Stat icon={<Repost size={70} on={repOn} />} n={reps} />
      </div>
      {/* illustrative label: legible, inside the card, top right under the header */}
      <div style={{position: 'absolute', left: card.x + 34, top: card.y + 128, opacity: ui * (1 - comm), fontFamily: BODY, fontWeight: 600, fontSize: 26, letterSpacing: 3, color: '#fff',
        background: 'rgba(0,0,0,0.5)', border: '1px solid #ffffff55', borderRadius: 8, padding: '6px 14px'}}>ILLUSTRATIVE ENGAGEMENT</div>
      {s.caption && <div style={{position: 'absolute', left: card.x + 34, top: card.y + card.h - 150, width: card.w - 230, opacity: ui, fontFamily: BODY, fontWeight: 500, fontSize: 30, color: '#eee', textShadow: '0 2px 8px #000'}}>
        <b style={{fontWeight: 600, color: '#fff'}}>e2a_basketball</b>&nbsp; {s.caption}</div>}
      {/* B: the illustrative counter hands over to the REAL, verified community figure */}
      {comm > 0 && (
        <div style={{position: 'absolute', left: 0, width: 1080, top: 1150, textAlign: 'center', opacity: comm * ui, transform: `translateY(${(1 - comm) * 30}px)`}}>
          <div style={{display: 'inline-block', background: 'rgba(6,11,22,0.78)', border: `2px solid ${C.gold}`, borderRadius: 12, padding: '18px 40px'}}>
            <div style={{fontFamily: TITLE, fontWeight: 800, fontSize: 120, lineHeight: 1, color: C.gold}}>70.3K</div>
            <div style={{fontFamily: TITLE, fontWeight: 600, fontSize: 36, letterSpacing: 8, color: '#fff'}}>OUR COMMUNITY</div>
            <div style={{fontFamily: BODY, fontWeight: 500, fontSize: 22, color: '#ffffffaa', marginTop: 4}}>Instagram followers · 17 Dec 2026</div>
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

const Chip: React.FC<{text: string; t: number; sub?: string}> = ({text, t, sub}) => {
  const a = interpolate(t, [0.05, 0.35], [0, 1], {...cl, easing: out3});
  return (
    <div style={{position: 'absolute', left: 120, top: 232, opacity: a, transform: `translateX(${(1 - a) * -24}px)`}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 16}}>
        <div style={{width: 40, height: 5, background: C.gold}} />
        <div style={{fontFamily: TITLE, fontWeight: 800, fontSize: 46, letterSpacing: 6, color: '#fff', textShadow: '0 2px 14px rgba(0,0,0,0.8)'}}>{text}</div>
      </div>
      {sub && <div style={{marginLeft: 56, fontFamily: BODY, fontWeight: 600, fontSize: 26, letterSpacing: 3, color: '#ffffffcc', textShadow: '0 2px 10px #000'}}>{sub}</div>}
    </div>
  );
};

const transStyle = (tr: Seg3['trans'], t: number): React.CSSProperties => {
  const k = interpolate(t, [0, 0.3], [0, 1], {...cl, easing: ease});
  if (tr === 'mask') return {clipPath: `circle(${k * 120}% at 50% 55%)`};
  if (tr === 'line') return {clipPath: `polygon(0 0, ${k * 140}% 0, ${k * 140 - 40}% 100%, 0 100%)`};
  if (tr === 'push') return {transform: `translateY(${(1 - k) * 1920}px)`};
  if (tr === 'zoom') {const z = interpolate(t, [0, 0.3], [1.12, 1], {...cl, easing: out3}); return {transform: `scale(${z})`};}
  return {};
};
const LineEdge: React.FC<{t: number}> = ({t}) => {
  const k = interpolate(t, [0, 0.3], [0, 1], {...cl, easing: ease});
  if (k >= 1 || k <= 0) return null;
  return <div style={{position: 'absolute', left: k * 1512 - 435, top: -100, width: 6, height: 2200, background: C.gold, transform: 'rotate(12.7deg)', transformOrigin: 'top'}} />;
};

// Analysis annotation: one circle + one direction line, drawn on during the freeze, anchored to the frozen frame
const AnnView: React.FC<{a: Ann; k: number}> = ({a, k}) => {
  const L = 1600;
  const pts = a.arrow ?? [];
  const d = pts.length > 1 ? `M ${pts[0][0]} ${pts[0][1]} ` + (pts.length === 3 ? `Q ${pts[1][0]} ${pts[1][1]} ${pts[2][0]} ${pts[2][1]}` : pts.slice(1).map((p) => `L ${p[0]} ${p[1]}`).join(' ')) : '';
  const end = pts[pts.length - 1], prev = pts[pts.length - 2];
  const ang = end && prev ? Math.atan2(end[1] - prev[1], end[0] - prev[0]) : 0;
  const ak = interpolate(k, [0.55, 0.75], [0, 1], cl);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      {a.circle && <circle cx={a.circle[0]} cy={a.circle[1]} r={a.circle[2]} fill="none" stroke={C.gold} strokeWidth={7} strokeDasharray={2 * Math.PI * a.circle[2]} strokeDashoffset={2 * Math.PI * a.circle[2] * (1 - interpolate(k, [0, 0.35], [0, 1], cl))} />}
      {d && <path d={d} fill="none" stroke="#fff" strokeWidth={9} strokeLinecap="round" strokeDasharray={L} strokeDashoffset={L * (1 - interpolate(k, [0.2, 0.7], [0, 1], cl))} />}
      {end && <path d="M -26 -18 L 6 0 L -26 18" transform={`translate(${end[0]} ${end[1]}) rotate(${(ang * 180) / Math.PI})`} fill="none" stroke="#fff" strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" opacity={ak} />}
      {a.tag && <text x={a.tag.x} y={a.tag.y} fontFamily="Barlow Condensed" fontWeight={800} fontSize={44} letterSpacing={3} fill={C.gold} opacity={interpolate(k, [0.3, 0.5], [0, 1], cl)}>{a.tag.text}</text>}
    </svg>
  );
};

const Full: React.FC<{s: Seg3}> = ({s}) => {
  const t = useCurrentFrame() / fps; const d = s.to - s.from;
  const fa = s.freezeAt, fd = s.freezeDur ?? 0.45;
  const at = s.at ?? 0;
  let video: React.ReactNode;
  if (fa !== undefined) {
    // play -> hold (0.25-0.55 s, annotation draws on the still frame) -> continue at natural speed; annotation stays briefly
    video = (
      <>
        <Sequence durationInFrames={S(fa)}><Vid src={s.src!} at={at} style={{filter: gradeOf(s.grade)}} /></Sequence>
        <Sequence from={S(fa)} durationInFrames={S(fd)}><Vid src={s.src!} at={at + fa} rate={0.004} style={{filter: gradeOf(s.grade) + ' brightness(0.92)'}} /></Sequence>
        <Sequence from={S(fa + fd)}><Vid src={s.src!} at={at + fa} style={{filter: gradeOf(s.grade)}} /></Sequence>
      </>
    );
  } else video = <Vid src={s.src!} at={at} rate={s.rate} style={{filter: gradeOf(s.grade)}} />;
  const annK = fa !== undefined ? interpolate(t, [fa, fa + fd], [0, 1], cl) : 0;
  const annO = fa !== undefined ? interpolate(t, [fa + fd + 0.35, fa + fd + 0.6], [1, 0], cl) : 0;
  return (
    <AbsoluteFill>
      {s.under && t < 0.32 && <AbsoluteFill><Vid src={s.under.src} at={s.under.at} /></AbsoluteFill>}
      <AbsoluteFill style={transStyle(s.trans, t)}>
        {video}
        <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.30) 0%, rgba(0,0,0,0) 20%, rgba(0,0,0,0) 62%, rgba(0,0,0,0.42) 100%)'}} />
        {(s.blur ?? []).map(([x, y, w, h], i) => (
          <div key={'b' + i} style={{position: 'absolute', left: x, top: y, width: w, height: h, backdropFilter: 'blur(18px) brightness(0.9)', WebkitBackdropFilter: 'blur(18px) brightness(0.9)',
            maskImage: 'radial-gradient(closest-side, #000 72%, transparent 100%)', WebkitMaskImage: 'radial-gradient(closest-side, #000 72%, transparent 100%)'}} />
        ))}
        {s.ann && fa !== undefined && t >= fa && <AbsoluteFill style={{opacity: annO}}><AnnView a={s.ann} k={annK} /></AbsoluteFill>}
        {s.brand && s.overlay && <BrandOverlay s={s} t={t} d={d} />}
        {s.label && <Chip text={s.label} sub={s.sub} t={t} />}
        {s.internalTag && <div style={{position: 'absolute', left: 120, top: 330, fontFamily: BODY, fontWeight: 600, fontSize: 24, color: '#ffde59', letterSpacing: 2}}>{s.internalTag}</div>}
      </AbsoluteFill>
      {s.trans === 'line' && <LineEdge t={t} />}
    </AbsoluteFill>
  );
};

// Proof wall: six REAL published E2A pieces fill the screen, then collapse into the verified community figure
const Wall: React.FC<{s: Seg3}> = ({s}) => {
  const t = useCurrentFrame() / fps; const tiles = s.tiles ?? []; const sa = s.statAt ?? 1.6;
  const col = interpolate(t, [sa, sa + 0.45], [0, 1], {...cl, easing: ease});
  const num = interpolate(t, [sa + 0.15, sa + 0.9], [0, 70.3], {...cl, easing: out3});
  const W = 540, H = 640;
  return (
    <AbsoluteFill style={{background: C.ink}}>
      {tiles.slice(0, 6).map((c, i) => {
        const r = Math.floor(i / 2), q = i % 2;
        const k = interpolate(t, [i * 0.03, 0.18 + i * 0.03], [0.35, 1], {...cl, easing: out3});
        const x = q * W, y = r * H;
        const cx = 540 - (x + W / 2), cy = 960 - (y + H / 2);
        return (
          <div key={i} style={{position: 'absolute', left: x, top: y, width: W, height: H, overflow: 'hidden', border: '3px solid #000',
            opacity: k * (1 - col), transform: `translate(${cx * col}px, ${cy * col}px) scale(${(0.9 + 0.1 * k) * (1 - 0.7 * col)})`}}>
            <Vid src={c.src} at={c.at} />
          </div>
        );
      })}
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: col}}>
        <div style={{textAlign: 'center', marginTop: -120}}>
          <div style={{fontFamily: TITLE, fontWeight: 800, fontSize: 260, lineHeight: 0.9, color: '#fff', fontVariantNumeric: 'tabular-nums'}}>{num.toFixed(1)}<span style={{color: C.gold}}>K</span></div>
          <div style={{fontFamily: TITLE, fontWeight: 600, fontSize: 52, letterSpacing: 12, color: C.gold, marginTop: 10}}>PEOPLE FOLLOW E2A</div>
          <div style={{fontFamily: BODY, fontWeight: 500, fontSize: 26, color: '#ffffff99', marginTop: 18}}>@e2a_basketball · Instagram followers as of 17 Dec 2026</div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// Identity reveal (~0.6 s crest on a controlled background, then the lockup) -> followed by an applied segment
const Reveal: React.FC<{s: Seg3}> = ({s}) => {
  const t = useCurrentFrame() / fps; const b = s.brand!; const d = s.to - s.from;
  const c = interpolate(t, [0, 0.45], [0, 1], {...cl, easing: out3});
  const w = interpolate(t, [0.35, 0.75], [0, 1], {...cl, easing: out3});
  return (
    <AbsoluteFill style={{background: `radial-gradient(80% 55% at 50% 42%, ${b.bg} 0%, #040507 100%)`}}>
      {s.src && <AbsoluteFill style={{opacity: 0.10}}><Vid src={s.src} at={s.at} style={{filter: 'grayscale(1) blur(6px)'}} /></AbsoluteFill>}
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
        <div style={{clipPath: `circle(${c * 75}% at 50% 50%)`, transform: `scale(${0.92 + 0.08 * c})`}}>
          <Img src={staticFile(b.crest)} style={{width: 470, marginTop: -200}} />
        </div>
        <Img src={staticFile(b.word)} style={{width: 820, marginTop: 30, opacity: w, transform: `translateY(${(1 - w) * 24}px)`}} />
      </AbsoluteFill>
      {s.concept !== false && <div style={{position: 'absolute', bottom: 360, width: 1080, textAlign: 'center', fontFamily: BODY, fontWeight: 600, fontSize: 26, letterSpacing: 4, color: '#ffffffaa', opacity: w}}>CONCEPT DESIGN · FICTIONAL CLUB</div>}
    </AbsoluteFill>
  );
};

// Applied identity overlays (concept clubs). Every one carries a discreet CONCEPT DESIGN tag.
const BrandOverlay: React.FC<{s: Seg3; t: number; d: number}> = ({s, t}) => {
  const b = s.brand!; const a = interpolate(t, [0.1, 0.45], [0, 1], {...cl, easing: out3});
  const tag = <div style={{position: 'absolute', right: 140, top: 236, fontFamily: BODY, fontWeight: 600, fontSize: 22, letterSpacing: 3, color: '#fff', background: 'rgba(0,0,0,0.45)', padding: '6px 12px', borderRadius: 6}}>CONCEPT DESIGN</div>;
  if (s.overlay === 'training' || s.overlay === 'program') {
    const reps = Math.min(8, Math.floor(interpolate(t, [0.5, 2.6], [1, 8.99], cl)));
    return (
      <AbsoluteFill style={{opacity: a}}>
        <Img src={staticFile(b.icon)} style={{position: 'absolute', left: 120, top: 236, width: 120}} />
        <div style={{position: 'absolute', left: 260, top: 252, fontFamily: BODY, fontWeight: 600, fontSize: 22, letterSpacing: 3, color: '#fff', background: 'rgba(0,0,0,0.45)', padding: '6px 12px', borderRadius: 6}}>CONCEPT DESIGN</div>
        <div style={{position: 'absolute', left: 120, top: 380, transform: `translateX(${(1 - a) * -40}px)`}}>
          <div style={{display: 'inline-block', background: b.accent, padding: '8px 22px', fontFamily: TITLE, fontWeight: 800, fontStyle: 'italic', fontSize: 64, color: '#0C0C0D', letterSpacing: 2}}>{s.overlay === 'program' ? 'POWER PROGRAM' : 'SLED PUSH'}</div>
          <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 36, color: '#fff', marginTop: 10, textShadow: '0 2px 10px #000'}}>{s.overlay === 'program' ? 'Week 03 · Explosive first step' : '3 × 8 · drive through the hips'}</div>
        </div>
        {s.overlay === 'training' && <div style={{position: 'absolute', right: 140, top: 300, textAlign: 'right'}}>
          <div style={{fontFamily: TITLE, fontWeight: 800, fontSize: 120, lineHeight: 1, color: b.accent, fontVariantNumeric: 'tabular-nums'}}>{String(reps).padStart(2, '0')}</div>
          <div style={{fontFamily: TITLE, fontWeight: 600, fontSize: 28, letterSpacing: 6, color: '#fff'}}>REPS</div>
        </div>}
      </AbsoluteFill>
    );
  }
  if (s.overlay === 'breakdown') return (
    <AbsoluteFill style={{opacity: a}}>
      {tag}
      <div style={{position: 'absolute', left: 120, top: 300}}>
        <Img src={staticFile(b.icon)} style={{width: 110}} />
        <div style={{fontFamily: TITLE, fontWeight: 800, fontSize: 104, lineHeight: 0.92, color: '#fff', marginTop: 14, textShadow: '0 4px 24px rgba(0,0,0,0.6)'}}>GAME<br /><span style={{color: b.accent}}>BREAKDOWN</span></div>
        <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 32, color: '#fff', marginTop: 12, textShadow: '0 2px 10px #000'}}>Ep. 07 · How we beat the switch</div>
      </div>
    </AbsoluteFill>
  );
  // matchday lower third
  return (
    <AbsoluteFill style={{opacity: a}}>
      {tag}
      <div style={{position: 'absolute', left: 120, top: 300, display: 'flex', alignItems: 'center', gap: 26, transform: `translateY(${(1 - a) * -30}px)`}}>
        <Img src={staticFile(b.crest)} style={{width: 150}} />
        <div>
          <div style={{fontFamily: TITLE, fontWeight: 600, fontSize: 30, letterSpacing: 8, color: b.accent}}>MATCHDAY · HOME</div>
          <div style={{fontFamily: TITLE, fontWeight: 800, fontSize: 86, lineHeight: 0.95, color: '#fff', textShadow: '0 4px 20px rgba(0,0,0,0.6)'}}>{b.name}</div>
          <div style={{height: 5, width: 300, background: b.accent, marginTop: 8}} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

const SegView: React.FC<{s: Seg3}> = ({s}) => {
  switch (s.kind) {
    case 'ig': return <IgOpening s={s} />;
    case 'wall': return <Wall s={s} />;
    case 'reveal': return <Reveal s={s} />;
    default: return <Full s={s} />;
  }
};

// ---------- overlays ----------
const SubView: React.FC<{s: Sub3}> = ({s}) => {
  const f = useCurrentFrame(); const a = interpolate(f, [0, 3], [0, 1], cl);
  const parts = s.em ? s.text.split(s.em) : [s.text];
  return (
    <AbsoluteFill style={{alignItems: 'center'}}>
      <div style={{position: 'absolute', top: 1290, width: 820, left: 130, textAlign: 'center', opacity: a}}>
        <span style={{fontFamily: BODY, fontWeight: 600, fontSize: 62, lineHeight: 1.14, color: '#FAFAFA', textShadow: '0 2px 4px rgba(0,0,0,0.9), 0 0 26px rgba(0,0,0,0.7)'}}>
          {parts[0]}{s.em && <span style={{color: C.gold}}>{s.em}</span>}{parts[1]}</span>
      </div>
    </AbsoluteFill>
  );
};

const TitleView: React.FC<{t: Title3}> = ({t}) => {
  const f = useCurrentFrame(); const d = S(t.to - t.from); const size = t.size ?? 136;
  const top = t.pos === 'upper' ? 300 : t.pos === 'lower' ? 1050 : 700;
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', top, width: 1080, textAlign: 'center'}}>
        {t.lines.map((l, i) => {
          const k = interpolate(f, [i * 3, i * 3 + 8], [0, 1], {...cl, easing: out3});
          const o = interpolate(f, [d - 5, d], [1, 0], cl);
          return (
            <div key={i} style={{overflow: 'hidden', height: size}}>
              <div style={{fontFamily: TITLE, fontWeight: 800, fontSize: size, lineHeight: 1, letterSpacing: 2, color: t.accent?.includes(i) ? (t.color ?? C.gold) : '#fff',
                transform: `translateY(${(1 - k) * 100}%)`, opacity: o, textShadow: '0 6px 30px rgba(0,0,0,0.55)'}}>{l}</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// End card: designed, solid, high contrast (no dimmed footage). Logo, three lines, DM "CONTENT". Holds to the last frame.
const EndCard: React.FC<{lines?: string[]; lineAt?: number[]; dmAt?: number}> = ({lines: L, lineAt = [0.15, 0.4, 0.65], dmAt = 0.95}) => {
  const t = useCurrentFrame() / fps;
  const bg = interpolate(t, [0, 0.25], [0, 1], {...cl, easing: ease});
  const lg = interpolate(t, [0.05, 0.4], [0, 1], {...cl, easing: out3});
  const lines = L ?? ['YOUR SPORT.', 'YOUR IDENTITY.', 'OUR CREATIVITY.'];
  const dm = interpolate(t, [dmAt, dmAt + 0.35], [0, 1], {...cl, easing: out3});
  return (
    <AbsoluteFill style={{clipPath: `inset(${(1 - bg) * 50}% 0 ${(1 - bg) * 50}% 0)`, background: `radial-gradient(90% 60% at 50% 40%, #12284F 0%, ${C.navy} 45%, ${C.ink} 100%)`}}>
      <svg width={1080} height={1920} style={{position: 'absolute', opacity: 0.08}}>
        <g fill="none" stroke="#fff" strokeWidth={3}><circle cx={540} cy={1920} r={360} /><line x1={0} y1={1920} x2={1080} y2={1920} /><circle cx={540} cy={1920} r={720} /></g>
      </svg>
      <Img src={staticFile(LOGO)} style={{position: 'absolute', left: 540 - 130, top: 300, width: 260, opacity: lg, transform: `scale(${0.9 + 0.1 * lg})`}} />
      <div style={{position: 'absolute', top: 640, width: 1080, textAlign: 'center'}}>
        {lines.map((l, i) => {
          const k = interpolate(t, [lineAt[i], lineAt[i] + 0.25], [0, 1], {...cl, easing: out3});
          return <div key={i} style={{fontFamily: TITLE, fontWeight: 800, fontSize: 112, lineHeight: 1.0, color: i === lines.filter(Boolean).length - 1 ? C.gold : '#fff', opacity: k, transform: `translateY(${(1 - k) * 26}px)`}}>{l}</div>;
        })}
      </div>
      <div style={{position: 'absolute', top: 1080, width: 1080, textAlign: 'center', opacity: dm, transform: `scale(${0.95 + 0.05 * dm})`}}>
        <div style={{fontFamily: TITLE, fontWeight: 600, fontSize: 40, letterSpacing: 12, color: '#fff'}}>WORK WITH E2A</div>
        <div style={{display: 'inline-flex', alignItems: 'baseline', gap: 24, marginTop: 20, background: C.gold, padding: '16px 44px', borderRadius: 10}}>
          <span style={{fontFamily: TITLE, fontWeight: 600, fontSize: 50, letterSpacing: 6, color: C.ink}}>DM</span>
          <span style={{fontFamily: TITLE, fontWeight: 800, fontSize: 84, letterSpacing: 4, color: C.ink}}>“CONTENT”</span>
        </div>
        <div style={{fontFamily: BODY, fontWeight: 500, fontSize: 30, color: '#ffffffb0', marginTop: 22}}>Clubs · Academies · Federations · Sports brands</div>
      </div>
    </AbsoluteFill>
  );
};

export const StudioV3: React.FC<V3Props> = (p) => (
  <AbsoluteFill style={{background: '#000'}}>
    {p.segs.map((s, i) => (
      <Sequence key={`s${i}`} from={S(s.from)} durationInFrames={Math.max(1, S(s.to) - S(s.from))}><SegView s={s} /></Sequence>
    ))}
    {(p.titles ?? []).map((t, i) => (
      <Sequence key={`t${i}`} from={S(t.from)} durationInFrames={Math.max(1, S(t.to) - S(t.from))}><TitleView t={t} /></Sequence>
    ))}
    {p.cta && <Sequence from={S(p.cta.from)} durationInFrames={S(p.cta.to) - S(p.cta.from)}><EndCard lines={p.cta.lines} lineAt={p.cta.lineAt} dmAt={p.cta.dmAt} /></Sequence>}
    {(p.subs ?? []).map((s, i) => (
      <Sequence key={`u${i}`} from={S(s.from)} durationInFrames={Math.max(1, S(s.to) - S(s.from))}><SubView s={s} /></Sequence>
    ))}
    {p.internal && <div style={{position: 'absolute', top: 24, left: 0, width: 1080, textAlign: 'center', fontFamily: BODY, fontWeight: 600, fontSize: 22, letterSpacing: 2, color: '#ffde59'}}>{p.internal}</div>}
  </AbsoluteFill>
);
