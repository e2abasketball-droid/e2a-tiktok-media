import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame, interpolate, Easing} from 'remotion';
import track17 from './track_s17_rim.json';

// E2A Inside Basketball — live-action graphics layer. Picture comes pre-cut and graded (EDL → ffmpeg);
// everything here is driven by a timeline JSON so new episodes only need a new JSON.
export type Caption = {from: number; to: number; text: string; gold?: string[]; speaker?: string; showFrom?: number; hideAfter?: number};
export type Timeline = {
  fps: number; width: number; height: number; durationSec: number; picture: string; pictureFrames: number;
  segmentStarts: number[]; dropFrame: number;
  location?: {from: number; to: number; text: string; sub: string};
  captions: Caption[];
  bigWords?: {from: number; to: number; word: string}[];
  title?: {from: number; to: number; kicker: string; line1: string; line2: string};
  rimZoom?: {segFrom: number; zoomIn: [number, number]; scale: number; madeFlash: number; track: string};
  cta?: {from: number; to: number; lines: string[]; goldLine: number};
  endCard: {from: number; handle: string; ask: string; askAt: number; sign: string; signAt: number; tag: string};
};
const NAVY = '#0B1C3D', GOLD = '#C9A24D', WHITE = '#FFFFFF';
const TRACKS: Record<string, {f: number; x: number; y: number}[]> = {'track_s17_rim.json': track17 as any};
const ease = Easing.bezier(0.16, 1, 0.3, 1);
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const shadow = '0 4px 18px rgba(0,0,0,0.55), 0 2px 4px rgba(0,0,0,0.6)';

const Fonts: React.FC = () => (
  <style>{`
  @font-face{font-family:'Anton';src:url('${staticFile('anton.woff2')}') format('woff2');}
  @font-face{font-family:'InterV';src:url('${staticFile('inter.woff2')}') format('woff2');font-weight:100 900;}
  `}</style>
);

const Picture: React.FC<{tl: Timeline}> = ({tl}) => {
  const f = useCurrentFrame();
  let transform = '', origin = '50% 50%';
  // beat punch on every cut after the music drop (and a lighter one before)
  const starts = tl.segmentStarts.filter((s) => s <= f);
  const last = starts.length ? starts[starts.length - 1] : 0;
  const strong = last >= tl.dropFrame;
  let s = last > 0 ? interpolate(f - last, [0, 7], [strong ? 1.075 : 1.03, 1], {...clamp, easing: ease}) : 1;
  let dx = 0, dy = 0;
  const rz = tl.rimZoom;
  if (rz && f >= rz.segFrom && f < rz.segFrom + 60) {
    const tr = TRACKS[rz.track]; const l = f - rz.segFrom; const p = tr[Math.min(l, tr.length - 1)];
    const k = interpolate(l, rz.zoomIn, [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
    s = s * (1 + (rz.scale - 1) * k);
    dx = (540 - p.x) * k * 0.9; dy = (860 - p.y) * k * 0.9; origin = `${p.x}px ${p.y}px`;
  }
  transform = `translate(${dx}px, ${dy}px) scale(${s})`;
  return (
    <AbsoluteFill style={{transform, transformOrigin: origin}}>
      <OffthreadVideo src={staticFile(tl.picture)} muted style={{width: 1080, height: 1920}} />
    </AbsoluteFill>
  );
};

const RimRing: React.FC<{tl: Timeline}> = ({tl}) => {
  const f = useCurrentFrame(); const rz = tl.rimZoom; if (!rz) return null;
  const l = f - rz.segFrom - rz.madeFlash; if (l < 0 || l > 16) return null;
  const tr = TRACKS[rz.track]; const p = tr[Math.min(rz.madeFlash + l, tr.length - 1)];
  const s = rz.scale; // fully zoomed at this point
  const x = p.x + (540 - p.x) * 0.9, y = p.y + (860 - p.y) * 0.9 + 18 * s;
  const r = interpolate(l, [0, 16], [36 * s, 120 * s], {easing: ease});
  const o = interpolate(l, [0, 3, 16], [0, 1, 0], clamp);
  return <div style={{position: 'absolute', left: x - r, top: y - r * 0.42, width: r * 2, height: r * 0.84, borderRadius: '50%',
    border: `${6}px solid ${GOLD}`, opacity: o, boxShadow: `0 0 30px ${GOLD}`}} />;
};

const Flash: React.FC<{at: number; strength?: number}> = ({at, strength = 0.55}) => {
  const f = useCurrentFrame(); const o = interpolate(f - at, [0, 1, 7], [strength, strength, 0], clamp);
  return f >= at && f < at + 8 ? <AbsoluteFill style={{background: WHITE, opacity: o}} /> : null;
};

const Location: React.FC<{tl: Timeline}> = ({tl}) => {
  const f = useCurrentFrame(); const L = tl.location; if (!L) return null;
  const a = L.from * 30, b = L.to * 30; if (f < a || f > b) return null;
  const inP = interpolate(f, [a, a + 12], [0, 1], {...clamp, easing: ease}); const out = interpolate(f, [b - 8, b], [1, 0], clamp);
  return (
    <div style={{position: 'absolute', left: 90, top: 270, opacity: out}}>
      <div style={{width: interpolate(inP, [0, 1], [0, 120]), height: 6, background: GOLD, marginBottom: 14}} />
      <div style={{overflow: 'hidden'}}>
        <div style={{fontFamily: 'Anton', fontSize: 78, color: WHITE, letterSpacing: 3, lineHeight: 1, textShadow: shadow,
          transform: `translateY(${(1 - inP) * 100}%)`}}>{L.text}</div>
      </div>
      <div style={{fontFamily: 'InterV', fontWeight: 800, fontSize: 30, color: WHITE, letterSpacing: 5, marginTop: 12, opacity: inP, padding: '6px 12px', background: 'rgba(11,28,61,0.72)', borderLeft: `5px solid ${GOLD}`}}>{L.sub}</div>
    </div>
  );
};

const Captions: React.FC<{tl: Timeline}> = ({tl}) => {
  const f = useCurrentFrame(); const t = f / 30;
  const c = tl.captions.find((c) => t >= (c.showFrom ?? c.from - 0.05) && t <= (c.hideAfter ?? c.to + 0.35)); if (!c) return null;
  const words = c.text.split(' ');
  const total = words.reduce((n, w) => n + w.length + 1, 0); let acc = 0;
  const end = c.hideAfter ?? c.to + 0.35; const out = interpolate(t, [end - 0.15, end], [1, 0], clamp);
  return (
    <div style={{position: 'absolute', left: 100, right: 120, top: 1180, display: 'flex', flexWrap: 'wrap', justifyContent: 'center',
      gap: '6px 16px', opacity: out}}>
      {words.map((w, i) => {
        const ws = c.from + (acc / total) * (c.to - c.from); acc += w.length + 1;
        const p = interpolate(t, [ws - 0.04, ws + 0.1], [0, 1], {...clamp, easing: ease});
        const gold = (c.gold || []).includes(w);
        return <span key={i} style={{fontFamily: 'InterV', fontWeight: 850, fontSize: 56, lineHeight: 1.12, textTransform: 'uppercase',
          color: gold ? GOLD : WHITE, opacity: p, transform: `translateY(${(1 - p) * 18}px) scale(${0.92 + 0.08 * p})`,
          display: 'inline-block', textShadow: shadow, letterSpacing: -0.5}}>{w}</span>;
      })}
    </div>
  );
};

const BigWords: React.FC<{tl: Timeline}> = ({tl}) => {
  const f = useCurrentFrame(); const t = f / 30;
  const w = (tl.bigWords || []).find((w) => t >= w.from && t < w.to); if (!w) return null;
  const l = (t - w.from) * 30; const p = interpolate(l, [0, 6], [0, 1], {...clamp, easing: ease});
  const [small, big] = [w.word.split(' ')[0], w.word.split(' ').slice(1).join(' ')];
  return (
    <AbsoluteFill style={{background: 'rgba(5,12,28,0.28)', alignItems: 'center', justifyContent: 'center'}}>
      <div style={{textAlign: 'center', transform: `scale(${1.22 - 0.22 * p})`, opacity: p, marginTop: -120}}>
        <div style={{fontFamily: 'InterV', fontWeight: 800, fontSize: 40, letterSpacing: 14, color: GOLD, textShadow: shadow}}>{small}</div>
        <div style={{fontFamily: 'Anton', fontSize: 210, lineHeight: 1, color: WHITE, letterSpacing: 4, textShadow: shadow}}>{big}</div>
      </div>
    </AbsoluteFill>
  );
};

const Title: React.FC<{tl: Timeline}> = ({tl}) => {
  const f = useCurrentFrame(); const T = tl.title; if (!T) return null;
  const a = T.from * 30, b = T.to * 30; if (f < a || f >= b) return null;
  const l = f - a; const p = (d: number, len = 12) => interpolate(l, [d, d + len], [0, 1], {...clamp, easing: ease});
  const out = interpolate(f, [b - 5, b], [1, 0], clamp);
  return (
    <AbsoluteFill style={{opacity: out}}>
      <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 45%, rgba(11,28,61,0.55) 0%, rgba(11,28,61,0.78) 70%)`, opacity: p(0, 8)}} />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
        <div style={{textAlign: 'center', marginTop: -160}}>
          <div style={{fontFamily: 'InterV', fontWeight: 800, fontSize: 34, letterSpacing: 16, color: GOLD, opacity: p(2)}}>{T.kicker}</div>
          <div style={{overflow: 'hidden', marginTop: 8}}>
            <div style={{fontFamily: 'Anton', fontSize: 290, lineHeight: 1.02, color: WHITE, letterSpacing: 8,
              transform: `translateY(${(1 - p(4, 14)) * 105}%)`}}>{T.line1}</div>
          </div>
          <div style={{height: 7, background: GOLD, width: interpolate(p(10, 14), [0, 1], [0, 760]), margin: '10px auto 18px'}} />
          <div style={{overflow: 'hidden'}}>
            <div style={{fontFamily: 'Anton', fontSize: 112, lineHeight: 1.05, color: GOLD, letterSpacing: 6,
              transform: `translateY(${(1 - p(14, 14)) * 105}%)`}}>{T.line2}</div>
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const CTA: React.FC<{tl: Timeline}> = ({tl}) => {
  const f = useCurrentFrame(); const C = tl.cta; if (!C) return null;
  const a = C.from * 30, b = C.to * 30; if (f < a || f >= b) return null;
  const l = f - a; const p = (d: number) => interpolate(l, [d, d + 12], [0, 1], {...clamp, easing: ease});
  return (
    <AbsoluteFill style={{background: `rgba(11,28,61,${0.62 * p(0)})`, alignItems: 'center', justifyContent: 'center'}}>
      <div style={{textAlign: 'center', marginTop: -140}}>
        {C.lines.map((ln, i) => (
          <div key={i} style={{overflow: 'hidden'}}>
            <div style={{fontFamily: 'Anton', fontSize: i === C.goldLine ? 150 : 118, lineHeight: 1.08, letterSpacing: 3,
              color: i === C.goldLine ? GOLD : WHITE, transform: `translateY(${(1 - p(2 + i * 5)) * 110}%)`, textShadow: shadow}}>{ln}</div>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

const EndCard: React.FC<{tl: Timeline}> = ({tl}) => {
  const f = useCurrentFrame(); const E = tl.endCard; const a = E.from * 30; if (f < a) return null;
  const l = f - a; const p = (d: number, len = 12) => interpolate(l, [d, d + len], [0, 1], {...clamp, easing: ease});
  const askP = interpolate(f, [E.askAt * 30, E.askAt * 30 + 10], [0, 1], {...clamp, easing: ease});
  const signP = interpolate(f, [E.signAt * 30, E.signAt * 30 + 12], [0, 1], {...clamp, easing: ease});
  const glow = 0.5 + 0.5 * Math.sin(l / 9);
  return (
    <AbsoluteFill style={{transform: `translateY(${(1 - p(0, 9)) * 100}%)`, background: NAVY}}>
      <AbsoluteFill style={{background: `radial-gradient(circle at 50% 40%, rgba(201,162,77,${0.16 + 0.05 * glow}) 0%, rgba(11,28,61,0) 55%)`}} />
      <svg width={1080} height={1920} style={{position: 'absolute', opacity: 0.1}}>
        <circle cx={540} cy={1920} r={620} stroke={GOLD} strokeWidth={4} fill="none" />
        <circle cx={540} cy={1920} r={260} stroke={GOLD} strokeWidth={4} fill="none" />
        <line x1={0} y1={1660} x2={1080} y2={1660} stroke={GOLD} strokeWidth={4} />
      </svg>
      <div style={{position: 'absolute', top: 360, width: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <Img src={staticFile('e2a_logo_2026_color.png')} style={{width: 360, opacity: p(4), transform: `scale(${0.85 + 0.15 * p(4)})`}} />
        <div style={{fontFamily: 'InterV', fontWeight: 800, fontSize: 30, letterSpacing: 10, color: GOLD, marginTop: 30, opacity: p(8)}}>WANT YOUR CLUB FEATURED?</div>
        <div style={{overflow: 'hidden', marginTop: 18}}>
          <div style={{fontFamily: 'Anton', fontSize: 104, color: WHITE, letterSpacing: 2, lineHeight: 1.1,
            transform: `translateY(${(1 - p(10, 14)) * 110}%)`}}>{E.handle}</div>
        </div>
        <div style={{height: 6, background: GOLD, width: interpolate(p(16, 14), [0, 1], [0, 700]), marginTop: 6}} />
        <div style={{marginTop: 44, padding: '20px 36px', border: `4px solid ${GOLD}`, borderRadius: 14, background: 'rgba(201,162,77,0.10)',
          opacity: askP, transform: `scale(${0.9 + 0.1 * askP})`}}>
          <div style={{fontFamily: 'InterV', fontWeight: 850, fontSize: 46, color: GOLD, letterSpacing: 1.5}}>{E.ask}</div>
        </div>
        <div style={{fontFamily: 'Anton', fontSize: 70, color: WHITE, letterSpacing: 3, marginTop: 50, opacity: signP,
          transform: `translateY(${(1 - signP) * 24}px)`}}>{E.sign}</div>
        <div style={{fontFamily: 'InterV', fontWeight: 600, fontSize: 24, color: 'rgba(255,255,255,0.7)', letterSpacing: 4, marginTop: 40, opacity: p(20)}}>{E.tag}</div>
      </div>
    </AbsoluteFill>
  );
};

export const InsideBasketball: React.FC<{tl: Timeline}> = ({tl}) => {
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Fonts />
      <Sequence durationInFrames={tl.pictureFrames + 12}>
        <Picture tl={tl} />
        <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.28) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 52%, rgba(0,0,0,0.45) 78%, rgba(0,0,0,0.2) 100%)'}} />
        <RimRing tl={tl} />
      </Sequence>
      <Flash at={tl.dropFrame} />
      {tl.title ? <Flash at={Math.round(tl.title.from * 30)} strength={0.35} /> : null}
      <Location tl={tl} />
      <BigWords tl={tl} />
      <Title tl={tl} />
      <Captions tl={tl} />
      <CTA tl={tl} />
      <EndCard tl={tl} />
    </AbsoluteFill>
  );
};
