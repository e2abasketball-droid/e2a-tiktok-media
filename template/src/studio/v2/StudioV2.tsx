// E2A CREATIVE STUDIO V2 "Make Your Game Seen" (owner brief 17 Dec 2026, complete redesign). One props-driven 9:16 composition
// built from small reusable segment components: InstagramOpening (+ engagement, + ScreenImmersion dolly), Full (showcases:
// documentary / training / analysis / 3D, with motivated transitions), PortfolioGallery, AudienceProof (profile header with
// VERIFIED numbers only), ClubIdentityReveal (court lines -> crest), BrandTransformation (same 3D frames, E2A kit -> concept
// kit), BrandedVideoMockup (fictional concept club post, labelled CONCEPT), CommercialCTA, CircularReturn (feed scroll back to
// the opening post). Owner rules: ONE SCREEN ONE FOCUS (one picture at a time, a feed card is one window), white minimal
// subtitles, no automatic zooms (the dolly is the one motivated camera move), max two type families (Barlow Condensed +
// Barlow Semi Condensed). Rendered muted; the audio mixes are muxed afterwards.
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
const C = {navy: '#0B1C3D', midnight: '#07111F', gold: '#C9A24D', off: '#F3EFE6', charcoal: '#1B1D21', steel: '#5E7891'};
const ease = Easing.bezier(0.65, 0, 0.35, 1);
const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

export type Brand = {id: string; name: string; handle: string; bg: string; fg: string; accent: string; crest: string; mono: string; word: string; kicker: string};
export type Seg = {
  from: number; to: number; kind: 'ig' | 'full' | 'gallery' | 'profile' | 'crest' | 'brandwipe' | 'mock' | 'return';
  src?: string; at?: number; rate?: number; src2?: string; at2?: number;
  label?: string; // small format chip (DOCUMENTARY, TRAINING, ...)
  trans?: 'cut' | 'line' | 'mask' | 'push' | 'fade';
  grade?: 'natural' | 'cine' | 'mono';
  pushAt?: number; pushDur?: number; // ig: dolly into the screen
  likes?: [number, number]; comments?: number; shares?: number; caption?: string; user?: string;
  cards?: {src: string; at: number; label: string}[];
  brand?: Brand; wipeAt?: number; arc?: boolean;
  next?: {src: string; at: number}; // return: the post that scrolls in
  under?: {src: string; at: number}; // the outgoing shot, kept under a line/mask/push transition (no black frames)
  overlay?: 'matchday' | 'training' | 'breakdown';
};
export type Sub = {from: number; to: number; text: string; low?: boolean};
export type Title = {from: number; to: number; lines: string[]; accent?: number[]; color?: string; pos?: 'top' | 'center' | 'lower'; size?: number};
export type V2Props = {duration: number; segs: Seg[]; subs?: Sub[]; titles?: Title[]; cta?: {from: number; to: number; top?: number; lineAt?: number[]; dmAt?: number}; poll?: {from: number; to: number}; internal?: string};

export const studioV2Duration = (p: V2Props) => S(p.duration);

const gradeOf = (g?: Seg['grade']) => (g === 'cine' ? 'contrast(1.06) saturate(0.92) brightness(0.97)' : g === 'mono' ? 'grayscale(1) contrast(1.05)' : 'none');

const Vid: React.FC<{src: string; at?: number; rate?: number; style?: React.CSSProperties}> = ({src, at = 0, rate, style}) => (
  <OffthreadVideo src={staticFile(src)} startFrom={S(at)} muted playbackRate={rate ?? 1} style={{width: '100%', height: '100%', objectFit: 'cover', ...style}} />
);

// ---------- Instagram-inspired chrome (generic icons drawn here; not Instagram's logo) ----------
const Heart: React.FC<{fill?: boolean; size?: number; color?: string}> = ({fill, size = 64, color = '#fff'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24"><path d="M12 21s-7.5-4.6-9.5-9.2C1.2 8.6 3.3 5 6.8 5c2.1 0 3.4 1.1 4.2 2.4C11.8 6.1 13.1 5 15.2 5c3.5 0 5.6 3.6 4.3 6.8C17.5 16.4 12 21 12 21z"
    fill={fill ? '#ED4956' : 'none'} stroke={fill ? '#ED4956' : color} strokeWidth={1.8} strokeLinejoin="round" /></svg>
);
const Bubble: React.FC<{size?: number}> = ({size = 60}) => (
  <svg width={size} height={size} viewBox="0 0 24 24"><path d="M20.5 11.5a8.5 8.5 0 0 1-12.4 7.6L3.5 20.5l1.4-4.4A8.5 8.5 0 1 1 20.5 11.5z" fill="none" stroke="#fff" strokeWidth={1.8} strokeLinejoin="round" /></svg>
);
const Plane: React.FC<{size?: number}> = ({size = 60}) => (
  <svg width={size} height={size} viewBox="0 0 24 24"><path d="M21 3 10 14M21 3l-7 18-4-7-7-4 18-7z" fill="none" stroke="#fff" strokeWidth={1.8} strokeLinejoin="round" /></svg>
);
const Repost: React.FC<{size?: number}> = ({size = 60}) => (
  <svg width={size} height={size} viewBox="0 0 24 24"><path d="M4 9V7a2 2 0 0 1 2-2h12l-3-3M20 15v2a2 2 0 0 1-2 2H6l3 3" fill="none" stroke="#fff" strokeWidth={1.8} strokeLinecap="round" strokeLinejoin="round" /></svg>
);
const Avatar: React.FC<{src?: string; size: number; ring?: string; bg?: string}> = ({src, size, ring = C.gold, bg = C.navy}) => (
  <div style={{width: size, height: size, borderRadius: '50%', padding: 3, background: ring}}>
    <div style={{width: '100%', height: '100%', borderRadius: '50%', background: bg, overflow: 'hidden', display: 'flex', alignItems: 'center', justifyContent: 'center', border: '3px solid #000'}}>
      {src && <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />}
    </div>
  </div>
);

// Card geometry: the post's 9:16 video card inside a dark feed screen
const CARD = {w: 900, h: 1600, x: 90, y: 150};

type CardProps = {children: React.ReactNode; t: number; user: string; avatar?: string; avatarBg?: string; likes?: number; comments?: number; shares?: number;
  caption?: string; push?: number; liked?: boolean; heartPop?: number; concept?: string; accent?: string};
// One feed post. push 0..1 = ScreenImmersion: the camera dollies into the card until it fills the frame (perspective settle,
// UI parallax, short motion blur at peak speed).
const FeedPost: React.FC<CardProps> = ({children, user, avatar, avatarBg, likes, comments, shares, caption, push = 0, liked, heartPop = -1, concept, accent = C.gold}) => {
  const p = ease(push);
  const sx = 1080 / CARD.w, sy = 1920 / CARD.h, s = 1 + (Math.max(sx, sy) - 1) * p;
  const cx = CARD.x + CARD.w / 2, cy = CARD.y + CARD.h / 2;
  const tx = (540 - cx) * p, ty = (960 - cy) * p;
  const vel = Math.sin(Math.PI * Math.min(1, Math.max(0, push)));
  const ui = 1 - Math.min(1, p * 1.8);
  const rot = 7 * (1 - p) * (push > 0 ? 1 : 0);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <AbsoluteFill style={{transform: `translateY(${-140 * p}px)`, opacity: ui}}>
        <div style={{position: 'absolute', left: CARD.x, top: 46, display: 'flex', alignItems: 'center', gap: 22}}>
          <Avatar src={avatar} size={78} ring={accent} bg={avatarBg} />
          <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 36, color: '#fff'}}>{user}</div>
          <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 30, color: '#fff', border: '2px solid #ffffff66', borderRadius: 14, padding: '6px 20px', marginLeft: 8}}>Follow</div>
        </div>
      </AbsoluteFill>
      <div style={{position: 'absolute', left: CARD.x, top: CARD.y, width: CARD.w, height: CARD.h, borderRadius: 26 * (1 - p), overflow: 'hidden',
        transform: `perspective(1800px) translate(${tx}px, ${ty}px) scale(${s}) rotateX(${rot}deg)`, transformOrigin: '50% 50%',
        filter: vel > 0.55 ? `blur(${(vel - 0.55) * 7}px)` : undefined, boxShadow: '0 30px 90px rgba(0,0,0,0.6)'}}>
        {children}
        {heartPop >= 0 && heartPop < 1 && (
          <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: interpolate(heartPop, [0, 0.15, 0.7, 1], [0, 1, 1, 0])}}>
            <div style={{transform: `scale(${interpolate(heartPop, [0, 0.2, 0.35], [0.3, 1.25, 1], cl)})`, filter: 'drop-shadow(0 8px 30px rgba(0,0,0,0.5))'}}><Heart fill size={260} /></div>
          </AbsoluteFill>
        )}
        {concept && (
          <div style={{position: 'absolute', top: 28, right: 28, fontFamily: TITLE, fontWeight: 600, fontSize: 26, letterSpacing: 4, color: '#fff',
            background: 'rgba(0,0,0,0.45)', padding: '8px 16px', borderRadius: 8, border: '1px solid #ffffff44'}}>{concept}</div>
        )}
      </div>
      <AbsoluteFill style={{transform: `translateY(${180 * p}px)`, opacity: ui}}>
        <div style={{position: 'absolute', left: CARD.x, top: CARD.y + CARD.h + 18, display: 'flex', alignItems: 'center', gap: 34}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 12}}><Heart fill={liked} size={62} />{likes !== undefined && <span style={{fontFamily: BODY, fontWeight: 600, fontSize: 32, color: '#fff'}}>{likes}</span>}</div>
          <div style={{display: 'flex', alignItems: 'center', gap: 12}}><Bubble size={58} />{comments !== undefined && <span style={{fontFamily: BODY, fontWeight: 600, fontSize: 32, color: '#fff'}}>{comments}</span>}</div>
          <Repost size={58} />
          <div style={{display: 'flex', alignItems: 'center', gap: 12}}><Plane size={56} />{shares !== undefined && <span style={{fontFamily: BODY, fontWeight: 600, fontSize: 32, color: '#fff'}}>{shares}</span>}</div>
        </div>
        {caption && <div style={{position: 'absolute', left: CARD.x, top: CARD.y + CARD.h + 100, width: CARD.w, fontFamily: BODY, fontWeight: 500, fontSize: 30, color: '#ddd', whiteSpace: 'nowrap', overflow: 'hidden'}}>
          <b style={{color: '#fff', fontWeight: 600}}>{user}</b>&nbsp; {caption}</div>}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------- segments ----------
const IgOpening: React.FC<{s: Seg}> = ({s}) => {
  const f = useCurrentFrame(); const t = f / fps; const d = s.to - s.from;
  const pushAt = s.pushAt ?? d - 1.2, pushDur = s.pushDur ?? 1.0;
  const push = interpolate(t, [pushAt, pushAt + pushDur], [0, 1], cl);
  const [l0, l1] = s.likes ?? [0, 0];
  const likes = Math.round(interpolate(t, [0.25, 1.6], [l0, l1], {...cl, easing: Easing.out(Easing.cubic)}));
  return (
    <FeedPost t={t} user={s.user ?? 'e2a_basketball'} avatar={LOGO} likes={s.likes ? likes : undefined} comments={s.comments} shares={s.shares}
      caption={s.caption} push={push} liked={t > 0.9} heartPop={(t - 0.85) / 1.0}>
      <Vid src={s.src!} at={s.at} rate={s.rate} />
    </FeedPost>
  );
};

const Chip: React.FC<{text: string; t: number; color?: string}> = ({text, t, color = C.gold}) => {
  const a = interpolate(t, [0.1, 0.45], [0, 1], cl);
  return (
    <div style={{position: 'absolute', left: 64, top: 120, display: 'flex', alignItems: 'center', gap: 16, opacity: a}}>
      <div style={{width: 46 * a, height: 4, background: color}} />
      <div style={{fontFamily: TITLE, fontWeight: 600, fontSize: 34, letterSpacing: 7, color: '#fff', textShadow: '0 2px 12px rgba(0,0,0,0.75)'}}>{text}</div>
    </div>
  );
};

const transStyle = (tr: Seg['trans'], t: number): React.CSSProperties => {
  const k = interpolate(t, [0, 0.4], [0, 1], {...cl, easing: ease});
  if (tr === 'mask') return {clipPath: `circle(${k * 120}% at 50% 55%)`};
  if (tr === 'line') return {clipPath: `polygon(0 0, ${k * 140}% 0, ${k * 140 - 40}% 100%, 0 100%)`};
  if (tr === 'push') return {transform: `translateX(${(1 - k) * 1080}px)`, filter: k < 0.9 ? `blur(${(1 - k) * 6}px)` : undefined};
  if (tr === 'fade') return {opacity: k};
  return {};
};
const LineEdge: React.FC<{t: number}> = ({t}) => {
  const k = interpolate(t, [0, 0.4], [0, 1], {...cl, easing: ease});
  if (k >= 1) return null;
  const x = k * 1512; // matches the clip polygon's moving edge
  return <div style={{position: 'absolute', left: x - 432 - 3, top: -100, width: 6, height: 2200, background: C.gold, transform: 'rotate(12.7deg)', transformOrigin: 'top', boxShadow: `0 0 24px ${C.gold}`}} />;
};

const Full: React.FC<{s: Seg}> = ({s}) => {
  const t = useCurrentFrame() / fps;
  return (
    <AbsoluteFill>
      {s.under && t < 0.45 && <AbsoluteFill><Vid src={s.under.src} at={s.under.at} /></AbsoluteFill>}
      <AbsoluteFill style={transStyle(s.trans, t)}>
        <Vid src={s.src!} at={s.at} rate={s.rate} style={{filter: gradeOf(s.grade)}} />
        <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.35) 0%, rgba(0,0,0,0) 18%, rgba(0,0,0,0) 62%, rgba(0,0,0,0.45) 100%)'}} />
        {s.label && <Chip text={s.label} t={t} />}
      </AbsoluteFill>
      {s.trans === 'line' && <LineEdge t={t} />}
    </AbsoluteFill>
  );
};

const Gallery: React.FC<{s: Seg}> = ({s}) => {
  const t = useCurrentFrame() / fps; const d = s.to - s.from; const n = s.cards!.length;
  const W = 520, H = 924, gap = 56;
  const pos = interpolate(t, [0, d], [-0.35, n - 0.65], {easing: Easing.bezier(0.3, 0, 0.7, 1)});
  return (
    <AbsoluteFill style={{background: `radial-gradient(110% 70% at 50% 45%, #13284a 0%, ${C.midnight} 70%)`}}>
      {s.cards!.map((c, i) => {
        const dx = (i - pos) * (W + gap);
        const foc = Math.max(0, 1 - Math.abs(i - pos));
        return (
          <div key={i} style={{position: 'absolute', left: 540 - W / 2 + dx, top: 780 - H / 2, width: W, height: H,
            transform: `perspective(2000px) rotateY(${Math.max(-25, Math.min(25, -(i - pos) * 18))}deg) scale(${0.86 + 0.14 * foc})`,
            opacity: 0.35 + 0.65 * foc}}>
            <div style={{width: W, height: H, borderRadius: 22, overflow: 'hidden', boxShadow: '0 30px 80px rgba(0,0,0,0.6)', border: `2px solid ${foc > 0.6 ? C.gold : '#ffffff22'}`}}>
              <Vid src={c.src} at={c.at} />
            </div>
            <div style={{marginTop: 26, textAlign: 'center', fontFamily: TITLE, fontWeight: 800, fontSize: 46, letterSpacing: 6, color: foc > 0.6 ? '#fff' : '#ffffff88'}}>{c.label}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// AudienceProof: profile header with the owner-verified numbers (screenshot 17 Dec 2026: 50 posts, 70.3K followers)
const Profile: React.FC<{s: Seg}> = ({s}) => {
  const t = useCurrentFrame() / fps;
  const a = interpolate(t, [0, 0.3], [0.55, 1], {...cl, easing: ease});
  const tiles = s.cards ?? [];
  return (
    <AbsoluteFill style={{background: '#000', opacity: a}}>
      <div style={{position: 'absolute', left: 60, top: 170, display: 'flex', alignItems: 'center', gap: 44, transform: `translateY(${(1 - a) * 40}px)`}}>
        <Avatar src={LOGO} size={200} />
        <div style={{display: 'flex', gap: 54}}>
          {[['50', 'posts'], ['70.3K', 'followers'], ['104', 'following']].map(([n, l], i) => (
            <div key={i} style={{textAlign: 'center'}}>
              <div style={{fontFamily: BODY, fontWeight: 600, fontSize: i === 1 ? 64 : 52, color: i === 1 ? C.gold : '#fff'}}>{n}</div>
              <div style={{fontFamily: BODY, fontWeight: 500, fontSize: 30, color: '#ccc'}}>{l}</div>
            </div>
          ))}
        </div>
      </div>
      <div style={{position: 'absolute', left: 60, top: 410, fontFamily: BODY, fontWeight: 600, fontSize: 38, color: '#fff'}}>E2A</div>
      <div style={{position: 'absolute', left: 60, top: 460, fontFamily: BODY, fontWeight: 500, fontSize: 30, color: '#ccc'}}>Connecting Europe &amp; Australia through basketball</div>
      <div style={{position: 'absolute', left: 0, top: 560, width: 1080, display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 4}}>
        {tiles.slice(0, 6).map((c, i) => {
          const k = interpolate(t, [i * 0.05, 0.3 + i * 0.05], [0.25, 1], cl);
          return (<div key={i} style={{height: 640, overflow: 'hidden', opacity: k, transform: `translateY(${(1 - k) * 30}px)`}}><Vid src={c.src} at={c.at} /></div>);
        })}
      </div>
      <div style={{position: 'absolute', left: 60, bottom: 70, fontFamily: BODY, fontWeight: 500, fontSize: 22, color: '#ffffff77'}}>@e2a_basketball · Instagram figures as of 17 Dec 2026</div>
    </AbsoluteFill>
  );
};

// ClubIdentityReveal: court lines draw, converge, and become the concept club's crest (then wordmark + concept label)
const Crest: React.FC<{s: Seg}> = ({s}) => {
  const t = useCurrentFrame() / fps; const b = s.brand!; const d = s.to - s.from;
  const draw = interpolate(t, [0, 0.9], [0, 1], {...cl, easing: ease});
  const conv = interpolate(t, [0.8, 1.35], [0, 1], {...cl, easing: ease});
  const crest = interpolate(t, [1.1, 1.6], [0, 1], {...cl, easing: Easing.out(Easing.cubic)});
  const word = interpolate(t, [1.5, 2.0], [0, 1], cl);
  const out = interpolate(t, [d - 0.35, d], [1, 0], cl);
  const L = 2400;
  return (
    <AbsoluteFill style={{background: `radial-gradient(90% 60% at 50% 42%, ${b.bg} 0%, #050608 100%)`, opacity: out}}>
      {s.src && <AbsoluteFill style={{opacity: 0.22 * (1 - conv)}}><Vid src={s.src} at={s.at} style={{filter: 'grayscale(1)'}} /></AbsoluteFill>}
      <svg width={1080} height={1920} style={{position: 'absolute', opacity: 1 - crest, transform: `scale(${1 - 0.45 * conv})`, transformOrigin: '540px 860px'}}>
        <g fill="none" stroke={b.accent} strokeWidth={6} strokeDasharray={L} strokeDashoffset={L * (1 - draw)}>
          <rect x={140} y={300} width={800} height={1120} />
          <line x1={140} y1={860} x2={940} y2={860} />
          <circle cx={540} cy={860} r={170} />
          <rect x={390} y={300} width={300} height={360} />
          <path d="M 300 300 A 240 240 0 0 0 780 300" />
        </g>
      </svg>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
        <Img src={staticFile(b.crest)} style={{width: 560, marginTop: -260, opacity: crest, transform: `scale(${0.7 + 0.3 * crest})`, filter: `drop-shadow(0 0 60px ${b.accent}55) drop-shadow(0 20px 40px rgba(0,0,0,0.5))`}} />
        <Img src={staticFile(b.word)} style={{width: 900, marginTop: 30, opacity: word, transform: `translateY(${(1 - word) * 30}px)`}} />
      </AbsoluteFill>
      <div style={{position: 'absolute', bottom: 120, width: 1080, textAlign: 'center', fontFamily: TITLE, fontWeight: 600, fontSize: 28, letterSpacing: 6, color: b.fg, opacity: word * 0.85}}>
        CONCEPT IDENTITY BY E2A · FICTIONAL CLUB</div>
    </AbsoluteFill>
  );
};

// BrandTransformation: the same 3D frames in the E2A kit (src) and in the concept club's kit (src2); a diagonal mask in the
// club accent colour sweeps across, then the club typography lands.
const BrandWipe: React.FC<{s: Seg}> = ({s}) => {
  const t = useCurrentFrame() / fps; const b = s.brand!; const w0 = s.wipeAt ?? 0.6;
  const k = interpolate(t, [w0, w0 + 0.7], [0, 1], {...cl, easing: ease});
  const x = -400 + k * 1900;
  const word = interpolate(t, [w0 + 0.6, w0 + 1.1], [0, 1], cl);
  return (
    <AbsoluteFill>
      <Vid src={s.src!} at={s.at} />
      <AbsoluteFill style={{clipPath: `polygon(0 0, ${x}px 0, ${x - 500}px 100%, 0 100%)`}}><Vid src={s.src2!} at={s.at2 ?? s.at} /></AbsoluteFill>
      {k > 0 && k < 1 && <div style={{position: 'absolute', left: x - 250 - 5, top: -200, width: 10, height: 2400, background: b.accent, transform: 'rotate(14.6deg)', boxShadow: `0 0 30px ${b.accent}`}} />}
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.4) 0%, rgba(0,0,0,0) 25%)'}} />
      <div style={{position: 'absolute', top: 140, left: 0, width: 1080, display: 'flex', justifyContent: 'center', opacity: word, transform: `translateY(${(1 - word) * -20}px)`}}>
        <div style={{background: b.bg, padding: '14px 30px', borderRadius: 6, display: 'flex', alignItems: 'center', gap: 20}}>
          <Img src={staticFile(b.mono)} style={{width: 72, height: 72}} />
          <div style={{fontFamily: TITLE, fontWeight: 800, fontSize: 52, letterSpacing: 6, color: b.fg}}>{b.name}</div>
        </div>
      </div>
      <div style={{position: 'absolute', bottom: 90, right: 60, fontFamily: TITLE, fontWeight: 600, fontSize: 24, letterSpacing: 5, color: '#fff', opacity: 0.8 * word}}>CONCEPT · FICTIONAL CLUB</div>
    </AbsoluteFill>
  );
};

const BrandOverlay: React.FC<{s: Seg; t: number}> = ({s, t}) => {
  const b = s.brand!; const a = interpolate(t, [0.2, 0.6], [0, 1], cl);
  if (s.overlay === 'training') return (
    <AbsoluteFill style={{opacity: a}}>
      <div style={{position: 'absolute', left: 40, bottom: 160, background: b.accent, padding: '10px 22px', fontFamily: TITLE, fontWeight: 800, fontStyle: 'italic', fontSize: 54, color: '#0C0C0D', letterSpacing: 2}}>TRAINING LAB</div>
      <div style={{position: 'absolute', left: 40, bottom: 100, fontFamily: BODY, fontWeight: 600, fontSize: 34, color: '#fff', textShadow: '0 2px 10px #000'}}>Strength for the game · Day 01</div>
      <div style={{position: 'absolute', right: 40, top: 110, width: 120, height: 120}}><Img src={staticFile(b.mono)} style={{width: 120}} /></div>
    </AbsoluteFill>
  );
  if (s.overlay === 'breakdown') return (
    <AbsoluteFill style={{opacity: a}}>
      <div style={{position: 'absolute', left: 0, top: 100, width: 900, textAlign: 'center'}}>
        <div style={{display: 'inline-block', background: b.bg, padding: '10px 26px', fontFamily: TITLE, fontWeight: 800, fontSize: 56, color: b.fg, letterSpacing: 4}}>THE BREAKDOWN</div>
        <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 32, color: '#fff', marginTop: 12, textShadow: '0 2px 10px #000'}}>Two screens. One read.</div>
      </div>
      <svg width={900} height={1600} style={{position: 'absolute'}}>
        <path d="M 250 1180 C 330 980 560 960 640 760" fill="none" stroke={b.fg} strokeWidth={9} strokeDasharray="1000" strokeDashoffset={1000 * (1 - interpolate(t, [0.5, 1.6], [0, 1], cl))} strokeLinecap="round" />
      </svg>
      <Img src={staticFile(b.mono)} style={{position: 'absolute', right: 36, bottom: 36, width: 110}} />
    </AbsoluteFill>
  );
  return (
    <AbsoluteFill style={{opacity: a}}>
      <AbsoluteFill style={{background: `linear-gradient(0deg, ${b.bg}EE 0%, ${b.bg}00 30%)`}} />
      <div style={{position: 'absolute', left: 50, bottom: 110}}>
        <div style={{fontFamily: TITLE, fontWeight: 600, fontSize: 32, letterSpacing: 8, color: b.accent}}>MATCHDAY</div>
        <div style={{fontFamily: TITLE, fontWeight: 800, fontSize: 92, lineHeight: 0.95, color: b.fg}}>VALLENCOURT<br />VS NORTHGATE</div>
        <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 30, color: b.fg, opacity: 0.85, marginTop: 10}}>Saturday · 19:30 · Home court</div>
      </div>
      <Img src={staticFile(b.crest)} style={{position: 'absolute', right: 40, top: 100, width: 130}} />
    </AbsoluteFill>
  );
};

const Mock: React.FC<{s: Seg}> = ({s}) => {
  const t = useCurrentFrame() / fps; const b = s.brand!;
  const a = interpolate(t, [0, 0.35], [0, 1], {...cl, easing: ease});
  return (
    <AbsoluteFill style={{opacity: s.trans === 'cut' ? 1 : a}}>
      <FeedPost t={t} user={b.handle} avatar={b.mono} avatarBg={b.bg} accent={b.accent} concept="CONCEPT">
        <Vid src={s.src!} at={s.at} rate={s.rate} />
        <BrandOverlay s={s} t={t} />
      </FeedPost>
    </AbsoluteFill>
  );
};

// CircularReturn: the concept post shrinks back into the feed and the feed scrolls to the next post: E2A's opening post
const Return: React.FC<{s: Seg}> = ({s}) => {
  const t = useCurrentFrame() / fps; const d = s.to - s.from; const b = s.brand;
  const back = 1 - interpolate(t, [0, 0.6], [0, 1], {...cl, easing: ease});
  const scroll = interpolate(t, [d - 0.75, d], [0, 1], {...cl, easing: Easing.bezier(0.5, 0, 0.2, 1)});
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <AbsoluteFill style={{transform: `translateY(${-1920 * scroll}px)`}}>
        <FeedPost t={t} user={b ? b.handle : 'e2a_basketball'} avatar={b ? b.mono : LOGO} avatarBg={b?.bg} accent={b?.accent} push={back} concept={b ? 'CONCEPT' : undefined}>
          <Vid src={s.src!} at={s.at} />
          {b && s.overlay && <BrandOverlay s={s} t={t + 2} />}
        </FeedPost>
      </AbsoluteFill>
      {s.next && scroll > 0 && (
        <AbsoluteFill style={{transform: `translateY(${1920 * (1 - scroll)}px)`}}>
          <FeedPost t={0} user="e2a_basketball" avatar={LOGO}>
            <Vid src={s.next.src} at={s.next.at} />
          </FeedPost>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

const SegView: React.FC<{s: Seg}> = ({s}) => {
  switch (s.kind) {
    case 'ig': return <IgOpening s={s} />;
    case 'gallery': return <Gallery s={s} />;
    case 'profile': return <Profile s={s} />;
    case 'crest': return <Crest s={s} />;
    case 'brandwipe': return <BrandWipe s={s} />;
    case 'mock': return <Mock s={s} />;
    case 'return': return <Return s={s} />;
    default: return <Full s={s} />;
  }
};

// ---------- overlays ----------
const SubView: React.FC<{s: Sub}> = ({s}) => {
  const f = useCurrentFrame(); const a = interpolate(f, [0, 3], [0, 1], cl);
  return (
    <AbsoluteFill style={{alignItems: 'center'}}>
      <div style={{position: 'absolute', top: s.low ? 1560 : 1400, width: 900, textAlign: 'center', opacity: a}}>
        <span style={{fontFamily: BODY, fontWeight: 600, fontSize: 60, lineHeight: 1.16, color: '#FAFAFA', textShadow: '0 2px 4px rgba(0,0,0,0.9), 0 0 24px rgba(0,0,0,0.65)'}}>{s.text}</span>
      </div>
    </AbsoluteFill>
  );
};

const TitleView: React.FC<{t: Title}> = ({t}) => {
  const f = useCurrentFrame(); const d = S(t.to - t.from);
  const size = t.size ?? 130;
  const top = t.pos === 'top' ? 230 : t.pos === 'lower' ? 1180 : 760;
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', top, width: 1080, textAlign: 'center'}}>
        {t.lines.map((l, i) => {
          const k = interpolate(f, [i * 4, i * 4 + 9], [0, 1], {...cl, easing: Easing.out(Easing.cubic)});
          const o = interpolate(f, [d - 6, d], [1, 0], cl);
          return (
            <div key={i} style={{overflow: 'hidden', height: size * 1.0}}>
              <div style={{fontFamily: TITLE, fontWeight: 800, fontSize: size, lineHeight: 1, textTransform: 'uppercase', letterSpacing: 2,
                color: t.accent?.includes(i) ? (t.color ?? C.gold) : '#fff', transform: `translateY(${(1 - k) * 100}%)`, opacity: o,
                textShadow: '0 6px 30px rgba(0,0,0,0.55)'}}>{l}</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

const CTA: React.FC<{dur: number; top?: number; lineAt?: number[]; dmAt?: number}> = ({dur, top = 640, lineAt = [0.1, 0.32, 0.54], dmAt = 0.9}) => {
  const f = useCurrentFrame(); const t = f / fps;
  const a = interpolate(t, [0, 0.4], [0, 1], cl); const o = interpolate(t, [dur - 0.3, dur], [1, 0], cl);
  const lines = ['YOUR SPORT.', 'YOUR IDENTITY.', 'OUR CREATIVITY.'];
  return (
    <AbsoluteFill style={{opacity: o}}>
      <AbsoluteFill style={{background: 'rgba(7,17,31,0.62)', opacity: a}} />
      <div style={{position: 'absolute', top, width: 1080, textAlign: 'center'}}>
        {lines.map((l, i) => {
          const k = interpolate(t, [lineAt[i], lineAt[i] + 0.3], [0, 1], {...cl, easing: Easing.out(Easing.cubic)});
          return <div key={i} style={{fontFamily: TITLE, fontWeight: 800, fontSize: 96, lineHeight: 1.02, color: i === 2 ? C.gold : '#fff', opacity: k, transform: `translateY(${(1 - k) * 30}px)`}}>{l}</div>;
        })}
        {(() => {
          const k = interpolate(t, [dmAt, dmAt + 0.4], [0, 1], {...cl, easing: Easing.out(Easing.cubic)});
          return (
            <div style={{marginTop: 46, opacity: k, transform: `scale(${0.94 + 0.06 * k})`}}>
              <div style={{fontFamily: TITLE, fontWeight: 600, fontSize: 40, letterSpacing: 10, color: '#fff'}}>WORK WITH E2A</div>
              <div style={{display: 'inline-flex', alignItems: 'center', gap: 22, marginTop: 18, border: `3px solid ${C.gold}`, padding: '14px 36px', borderRadius: 8}}>
                <span style={{fontFamily: TITLE, fontWeight: 600, fontSize: 44, letterSpacing: 6, color: '#fff'}}>DM</span>
                <span style={{fontFamily: TITLE, fontWeight: 800, fontSize: 66, letterSpacing: 4, color: C.gold}}>“CONTENT”</span>
              </div>
            </div>
          );
        })()}
      </div>
    </AbsoluteFill>
  );
};

export const StudioV2: React.FC<V2Props> = (p) => (
  <AbsoluteFill style={{background: '#000'}}>
    {p.segs.map((s, i) => (
      <Sequence key={`s${i}`} from={S(s.from)} durationInFrames={Math.max(1, S(s.to) - S(s.from))}><SegView s={s} /></Sequence>
    ))}
    {(p.titles ?? []).map((t, i) => (
      <Sequence key={`t${i}`} from={S(t.from)} durationInFrames={Math.max(1, S(t.to) - S(t.from))}><TitleView t={t} /></Sequence>
    ))}
    {p.cta && <Sequence from={S(p.cta.from)} durationInFrames={S(p.cta.to) - S(p.cta.from)}><CTA dur={p.cta.to - p.cta.from} top={p.cta.top} lineAt={p.cta.lineAt} dmAt={p.cta.dmAt} /></Sequence>}
    {(p.subs ?? []).map((s, i) => (
      <Sequence key={`u${i}`} from={S(s.from)} durationInFrames={Math.max(1, S(s.to) - S(s.from))}><SubView s={s} /></Sequence>
    ))}
    {p.poll && (
      <Sequence from={S(p.poll.from)} durationInFrames={S(p.poll.to) - S(p.poll.from)}>
        <div style={{position: 'absolute', left: 140, top: 1180, width: 800, height: 360, border: '3px dashed #ffffff55', borderRadius: 30}} />
      </Sequence>
    )}
    {p.internal && (
      <div style={{position: 'absolute', top: 24, left: 0, width: 1080, textAlign: 'center', fontFamily: BODY, fontWeight: 600, fontSize: 22, letterSpacing: 2, color: '#ffde59'}}>{p.internal}</div>
    )}
  </AbsoluteFill>
);
