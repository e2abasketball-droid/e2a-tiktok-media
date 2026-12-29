// E2A Padel Studio: what lies on the picture and not in the scene: titles, subtitles, the brand, the studio signature and the end card.
// Titles are left-aligned inside the safe area and leave the corner of the logo free. The logo is the file of the client in its own proportions.
import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Film, Title} from './spec';
import {project, shotAt} from './spec';

const ORANGE = '#FE6A00', PETROL = '#00688F', DEEP = '#03465F', INK = '#0A1A24', LOGO = 'padel/brand/client-logo.png', AR = 643 / 737;
const COND = '"Barlow Condensed", Inter, sans-serif', BODY = 'Inter, sans-serif', OUT = Easing.bezier(0.16, 1, 0.3, 1);
const ease = (t: number, a: number, d: number) => interpolate(t, [a, a + d], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: OUT});
const fade = (t: number, a: number, b: number, i = 0.12, o = 0.18) => Math.min(interpolate(t, [a, a + i], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}), interpolate(t, [b - o, b], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
const SHADE = '0 2px 10px rgba(2,18,26,.55), 0 0 34px rgba(2,18,26,.45)';
/** a ">" in a key line is a sign of the brand, not a letter */
const rich = (s: string) => s.split(/(>)/).map((q, i) => (q === '>' ? <span key={i} style={{color: ORANGE, margin: '0 .04em'}}>&gt;</span> : <React.Fragment key={i}>{q}</React.Fragment>));

const Lines: React.FC<{t: number; t0: number; text: string; size: number; accent?: number}> = ({t, t0, text, size, accent}) => (
  <>{text.split('\n').map((l, i) => { const k = ease(t, t0 + i * 0.1, 0.55); return (
    <div key={i} style={{overflow: 'hidden', height: size * 0.98, marginBottom: -size * 0.02}}>
      <div style={{fontFamily: COND, fontWeight: 800, fontSize: size, lineHeight: `${size}px`, letterSpacing: '.005em', color: accent === i ? ORANGE : '#FFF', transform: `translateY(${(1 - k) * 105}%)`, whiteSpace: 'nowrap', textShadow: SHADE}}>{rich(l)}</div>
    </div>); })}</>
);
const Block: React.FC<{q: Title; t: number; film: Film; k: number}> = ({q, t, film, k}) => {
  const {safe, width: W, height: H} = film, size = (q.size ?? 96) * k, a = fade(t, q.t0, q.t1, 0.05, 0.22), base: React.CSSProperties = {position: 'absolute', left: safe.side, top: q.y ?? safe.top + 56 * k, opacity: a, width: W - 2 * safe.side};
  if (q.kind === 'title') return (
    <div style={base}>
      <Lines t={t} t0={q.t0} text={q.text} size={size} />
      <div style={{height: 9 * k, width: 250 * k * ease(t, q.t0 + 0.25, 0.6), background: ORANGE, margin: `${20 * k}px 0 ${20 * k}px`}} />
      <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 38 * k, color: '#FFF', opacity: ease(t, q.t0 + 0.4, 0.5), textShadow: SHADE, whiteSpace: 'pre-line', lineHeight: 1.25}}>{q.sub}</div>
    </div>);
  if (q.kind === 'list') {
    const i = q.index ?? 1, u = ease(t, q.t0, 0.5), y = (q.y ?? safe.top + 56 * k) + (i - 1) * size * 1.22;
    return (
      <div style={{...base, top: y, display: 'flex', alignItems: 'center', gap: size * 0.3}}>
        <div style={{width: size * 0.92, height: size * 0.92, borderRadius: size * 0.2, background: ORANGE, color: '#FFF', fontFamily: COND, fontWeight: 800, fontSize: size * 0.8, lineHeight: `${size * 0.9}px`, textAlign: 'center', transform: `scale(${0.6 + 0.4 * u})`, opacity: u}}>{i}</div>
        <div style={{overflow: 'hidden'}}><div style={{fontFamily: COND, fontWeight: 700, fontSize: size, lineHeight: `${size * 1.02}px`, color: '#FFF', transform: `translateX(${(1 - u) * -40}px)`, opacity: u, whiteSpace: 'nowrap', textShadow: SHADE}}>{q.text}</div></div>
      </div>);
  }
  if (q.kind === 'tag' && q.p) {
    const s = shotAt(film, t), p = project(s, t, q.p, W, H), u = ease(t, q.t0, 0.45);
    return (
      <div style={{position: 'absolute', left: p[0], top: p[1], transform: `translate(${q.x ?? -50}%, -50%) scale(${0.8 + 0.2 * u})`, opacity: a * u, display: 'flex', alignItems: 'center', gap: size * 0.28, whiteSpace: 'nowrap', background: 'rgba(3,38,52,.86)', borderRadius: size * 0.34, padding: `${size * 0.16}px ${size * 0.42}px ${size * 0.16}px ${size * 0.2}px`}}>
        {q.index ? <span style={{width: size, height: size, borderRadius: size * 0.24, background: ORANGE, color: '#FFF', fontFamily: COND, fontWeight: 800, fontSize: size * 0.86, lineHeight: `${size * 0.97}px`, textAlign: 'center'}}>{q.index}</span> : null}
        <span style={{fontFamily: COND, fontWeight: 700, fontSize: size, lineHeight: 1, color: '#FFF'}}>{q.text}</span>
      </div>);
  }
  return (
    <div style={base}>
      <Lines t={t} t0={q.t0} text={q.text} size={size} accent={q.kind === 'close' ? 1 : undefined} />
      {q.kind === 'key' ? <div style={{height: 8 * k, width: 190 * k * ease(t, q.t0 + 0.2, 0.55), background: ORANGE, marginTop: 16 * k}} /> : null}
    </div>);
};
/** the client's logo on a white plate, always in the same corner */
const Corner: React.FC<{film: Film; t: number; k: number}> = ({film, t, k}) => {
  const {safe} = film, h = 112 * k, p = 13 * k, a = 1;
  return (
    <>
      <div style={{position: 'absolute', right: safe.side, top: safe.top, opacity: 0.96 * a, background: '#FFF', borderRadius: 18 * k, padding: p, width: h * AR, height: h, boxSizing: 'content-box'}}><Img src={staticFile(LOGO)} style={{width: h * AR, height: h, display: 'block'}} /></div>
      <div style={{position: 'absolute', left: safe.side, top: safe.top, opacity: 0.72 * a, display: 'flex', alignItems: 'center', gap: 12 * k, fontFamily: BODY, fontWeight: 600, fontSize: 21 * k, letterSpacing: '.14em', color: '#FFF', textShadow: SHADE}}><span style={{width: 5 * k, height: 22 * k, background: ORANGE}} />E2A SPORTS</div>
    </>);
};
const End: React.FC<{film: Film; t: number; k: number}> = ({film, t, k}) => {
  const e = film.end!, w = ease(t, e.card - 0.28, 0.6), l = ease(t, e.logo, 0.7), c = ease(t, e.credit, 0.6), h = Math.min(film.width, film.height) * 0.46, sk = film.height * 0.32;
  if (t < e.card - 0.3) return null;
  // an orange and a petrol sheet cross the picture and leave the white of the logo's own background
  const sheet = (lag: number) => { const u = ease(t, e.card - 0.28 + lag, 0.62), x = -sk + (film.width + 2 * sk) * u; return `polygon(0 0, ${x + sk * 0.5}px 0, ${x - sk * 0.5}px 100%, 0 100%)`; };
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: ORANGE, clipPath: sheet(0)}} />
      <AbsoluteFill style={{background: PETROL, clipPath: sheet(0.07)}} />
      <AbsoluteFill style={{background: '#FFF', clipPath: sheet(0.15), opacity: w > 0 ? 1 : 0}} />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', flexDirection: 'column'}}>
        <Img src={staticFile(LOGO)} style={{height: h, width: h * AR, opacity: l, transform: `scale(${0.94 + 0.06 * l})`}} />
        <div style={{height: 6 * k, width: 150 * k * c, background: ORANGE, margin: `${46 * k}px 0 ${34 * k}px`}} />
        <div style={{fontFamily: BODY, fontWeight: 500, fontSize: 37 * k, color: DEEP, opacity: c}}>3D Educational Concept — E2A Sports</div>
        <div style={{fontFamily: BODY, fontWeight: 500, fontSize: 25 * k, color: INK, opacity: 0.55 * c, marginTop: 18 * k}}>Prototipo privado</div>
      </AbsoluteFill>
    </AbsoluteFill>);
};
export const Overlay: React.FC<{film: Film}> = ({film}) => {
  const frame = useCurrentFrame(), {fps} = useVideoConfig(), t = frame / fps, k = Math.min(film.width, film.height) / 1080, end = film.end ? film.end.card : Infinity, sub = film.subs.find((s) => t >= s.t0 && t < s.t1);
  return (
    <AbsoluteFill>
      {t < end ? (
        <>
          <Corner film={film} t={t} k={k} />
          {film.titles.filter((q) => t >= q.t0 && t < q.t1).map((q) => <Block key={`${q.t0}${q.text}`} q={q} t={t} film={film} k={k} />)}
          {sub ? <div style={{position: 'absolute', left: film.safe.side, right: film.safe.side, bottom: film.safe.bottom, textAlign: 'center', fontFamily: BODY, fontWeight: 700, fontSize: (film.subSize ?? 52) * k, lineHeight: 1.18, color: '#FFF', opacity: fade(t, sub.t0, sub.t1, 0.07, 0.07), textShadow: '0 2px 6px rgba(0,0,0,.75), 0 0 22px rgba(0,0,0,.55)', textWrap: 'balance' as never}}>{sub.text}</div> : null}
        </>
      ) : null}
      {film.end ? <End film={film} t={t} k={k} /> : null}
    </AbsoluteFill>
  );
};
